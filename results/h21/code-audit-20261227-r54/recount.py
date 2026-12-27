"""Code audit r54: an independent recount of D60, the pair-bootstrap interval of d (m23's own-shape null margin minus a rival's).

Written from docs/research/experiments/d60-margin-d-interval/protocol.md (88d22a58). It imports no code from D60, D59, D57,
D56, D55, D54 or D26. From the locked scorer (results/h21/rescore-final/score_views.py) it takes the loaders (load_model,
read_axes), the units rule, pair_key and build_pool (the outer draws); the scorer itself (run_unit_scores, model_row_scores)
is used only to cross-check this file's own vectorised scorer. The membership classes, within-seed shuffle, any-copy collapse,
first-distinct rule, weighted Jaccard over all outer draws at once, medians, intervals and words are its own.
Post hoc, descriptive; it cannot change H27's locked no_conclusion. It opens no H28 file.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python \
        results/h21/code-audit-20261227-r54/recount.py --seed 54
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
import score_views as locked  # noqa: E402  (loaders, units rule, pair key, build_pool; the scorer as a cross-check only)

H21B, H27, H21 = REPO / "results/h21/h21b", REPO / "results/h27", REPO / "results/h21"
ROWS = {"m23": "m23", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
RIVALS = ("B3_behaviour", "B3_infraction")
POOLS = {
    "h21b": {"res": H21B, "axes": H21B / "axes", "named": H21B / "report-m23.json"},
    "two_seed": {"res": H27, "axes": H27 / "axes", "named": None},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "axes": H27 / "axes3", "named": None},
}
D56 = H21 / "d56-h21b-size-null/results.json"
D57 = H21 / "d57-h27-size-null/results.json"
D59 = H21 / "d59-collapsed-size-null/results.json"
D26 = H21 / "pair-collapsed-rescore/results.json"
SCORE_SEED0 = H21 / "rescore-final/h21b-check/score-seed0.json"
TOP10 = H21 / "top10-secondary/top10.json"
READS = {"two_seed": H27 / "read.json", "three_seed": H27 / "read3.json"}
LEVELS = ("route", "any")
METRICS = ("rank_averaged", "top10")
OUTER, OUTER_SEED, PAIRS, BUDGET = 2000, 0, 100, 10
INNER, COMMITTED_INNER, BATCH = 10_000, 10_000, 40
TOL, TIE, Z = 1e-9, 1e-12, 1.96
SUFFIX_SEED = re.compile(r"-s(\d+)$")


class GateFailed(Exception):
    pass


# ---------- pool and rows ----------

class Pool:
    """Scored routes in manifest order; failing routes indexed in that order; per level, each failing route's item, the
    unit x item failure matrix and the item x outer-draw weights (each item weighs its pair's draw count)."""

    def __init__(self, name: str):
        cfg = POOLS[name]
        self.name = name
        self.model = locked.load_model(name, cfg["res"] / "manifest.json", cfg["res"] / "routes.jsonl", None)
        self.routes = [r | {"seed": self.seed_of(name, r)} for r in self.model.routes]
        self.failing = [r for r in self.routes if r["failed"]]
        self.position = {r["id"]: i for i, r in enumerate(self.failing)}
        seeds = np.array([r["seed"] for r in self.failing])
        self.by_seed = {s: np.flatnonzero(seeds == s) for s in sorted(set(seeds.tolist()))}
        named = list(json.loads(cfg["named"].read_text())["gaps"]) if cfg["named"] else []
        self.units = locked.unit_sets(locked.units_rule(self.model)["admitted"], named)["primary"]
        drawn = locked.build_pool({name: self.model}, OUTER, OUTER_SEED)
        self.n_pairs, route_weights = drawn.n_pairs, drawn.weights[name]  # (outer draws + 1, routes)
        column = {r["id"]: i for i, r in enumerate(self.model.routes)}
        self.item_of, self.weights, self.unit_matrix, self.items = {}, {}, {}, {}
        for level in LEVELS:
            keys = [self.key(level, r) for r in self.failing]
            index = {k: i for i, k in enumerate(dict.fromkeys(keys))}
            self.items[level] = len(index)
            self.item_of[level] = np.array([index[k] for k in keys])
            weights = np.zeros((len(index), route_weights.shape[0]))
            for k, r in zip(keys, self.failing):
                w = route_weights[:, column[r["id"]]]
                if weights[index[k]].any() and not np.array_equal(weights[index[k]], w):
                    raise GateFailed(f"{name}: item {k} has copies with different weights")
                weights[index[k]] = w
            self.weights[level] = weights
            fails = np.zeros((len(self.units), len(index)), dtype=bool)
            for u, unit in enumerate(self.units):
                for r in self.failing:
                    if r["role"] == "pilot_slice" and unit in r["practice_gaps"]:
                        fails[u, self.item_of[level][self.position[r["id"]]]] = True
            self.unit_matrix[level] = fails

    @staticmethod
    def seed_of(name: str, route: dict) -> int:
        """H21b: the -sNN suffix of base_id, else 24, checked against any manifest seed; H27: the manifest seed."""
        if name != "h21b":
            return route["seed"]
        match = SUFFIX_SEED.search(route["base_id"])
        seed = int(match.group(1)) if match else 24
        if route.get("seed", seed) != seed:
            raise GateFailed(f"{route['id']}: manifest seed {route['seed']} against suffix seed {seed}")
        return seed

    @staticmethod
    def key(level: str, route: dict):
        return route["id"] if level == "route" else (locked.pair_key(route), route["role"])


class Row:
    """One stored run as membership classes: each failing route's class (its sorted group places), -1 for none."""

    def __init__(self, pool: Pool, run: list[list[str]]):
        self.stored = [frozenset(axis) for axis in run]
        places: dict[int, list[int]] = {}
        for g, axis in enumerate(run):
            for r in axis:
                if r not in pool.position:
                    raise GateFailed(f"{r} is not a failing route of {pool.name}")
                places.setdefault(pool.position[r], []).append(g)
        patterns = sorted({tuple(p) for p in places.values()})
        number = {p: c for c, p in enumerate(patterns)}
        self.class_of = np.full(len(pool.failing), -1)
        for i, p in places.items():
            self.class_of[i] = number[tuple(p)]
        self.class_groups = np.zeros((len(patterns) + 1, len(run)), dtype=bool)  # last row: no group
        for p, c in number.items():
            self.class_groups[c, list(p)] = True

    def shuffled(self, pool: Pool, rng: np.random.Generator) -> np.ndarray:
        """Each seed's failing routes, in pool order, take that seed's class labels in a random order, seeds ascending."""
        moved = self.class_of.copy()
        for where in pool.by_seed.values():
            moved[where] = rng.permutation(self.class_of[where])
        return moved

    def groups(self, labels: np.ndarray, pool: Pool) -> list[frozenset]:
        return [frozenset(pool.failing[i]["id"] for i in np.flatnonzero(self.class_groups[labels, g]))
                for g in range(len(self.stored))]


# ---------- scoring: every outer draw at once ----------

def item_groups(row: Row, labels: np.ndarray, pool: Pool, level: str) -> np.ndarray:
    """(draws, groups, items): a group holds an item when it holds any failing copy of it."""
    route_groups = row.class_groups[labels].transpose(0, 2, 1).astype(np.float32)  # (draws, groups, failing)
    one_hot = np.zeros((len(pool.failing), pool.items[level]), dtype=np.float32)
    one_hot[np.arange(len(pool.failing)), pool.item_of[level]] = 1
    return (route_groups @ one_hot) > 0


def kept_groups(groups: np.ndarray) -> np.ndarray:
    """(draws, groups): non-empty, unequal to every earlier group, and among the first BUDGET such groups."""
    n = groups.shape[1]
    same = (groups[:, :, None, :] == groups[:, None, :, :]).all(axis=3)
    kept = groups.any(axis=2) & ~(same & np.tril(np.ones((n, n), dtype=bool), k=-1)).any(axis=2)
    return kept & (np.cumsum(kept, axis=1) <= BUDGET)


def scores(groups: np.ndarray, units: np.ndarray, weights: np.ndarray) -> dict[str, np.ndarray]:
    """(draws, outer draws) per metric: the mean over units of the weighted rank-averaged and top-10 best match."""
    kept = kept_groups(groups)
    g = (groups & kept[:, :, None]).astype(np.float64)
    d, n, i = g.shape
    both = (g[:, :, None, :] * units[None, None, :, :]).reshape(-1, i)
    inter = (both @ weights).reshape(d, n, len(units), -1)
    union = (g.reshape(-1, i) @ weights).reshape(d, n, 1, -1) + (units.astype(np.float64) @ weights)[None, None] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    best = np.maximum.accumulate(jac, axis=1)
    count = kept.sum(axis=1)
    rank_averaged = ((kept[:, :, None, None] * best).sum(axis=1) + (BUDGET - count)[:, None, None] * best[:, -1]) / BUDGET
    return {"rank_averaged": rank_averaged.mean(axis=1), "top10": best[:, -1].mean(axis=1)}


def score_labels(row: Row, labels: np.ndarray, pool: Pool, level: str) -> dict[str, np.ndarray]:
    parts = {m: [] for m in METRICS}
    for start in range(0, len(labels), BATCH):
        part = scores(item_groups(row, labels[start:start + BATCH], pool, level), pool.unit_matrix[level], pool.weights[level])
        for m in METRICS:
            parts[m].append(part[m])
    return {m: np.concatenate(x) for m, x in parts.items()}


# ---------- cross-check against the locked scorer ----------

def locked_check(pool: Pool, row: Row, labels: np.ndarray) -> float:
    """Largest gap to score_views on the given groupings over all 2,001 outer draws: route level through model_row_scores
    on the pool's own routes and weights; any-copy through run_unit_scores on plain item sets built here a second way."""
    route_w = locked.build_pool({pool.name: pool.model}, OUTER, OUTER_SEED).weights[pool.name]
    item = {r["id"]: Pool.key("any", r) for r in pool.routes}
    items = list(dict.fromkeys(item.values()))
    index = {k: i for i, k in enumerate(items)}
    first = {}
    for i, r in enumerate(pool.routes):
        first.setdefault(item[r["id"]], i)
    item_w = route_w[:, [first[k] for k in items]]
    gaps = locked.membership([frozenset(item[r] for r in pool.model.failing_slice(u)) for u in pool.units], index)
    gap = 0.0
    for lab in labels:
        groups = row.groups(lab, pool)
        mine = {lv: score_labels(row, lab[None, :], pool, lv) for lv in LEVELS}
        ref = locked.model_row_scores(pool.model, route_w, [[sorted(a) for a in groups]], pool.units)
        mapped = locked.first_distinct([a for a in (frozenset(item[r] for r in grp) for grp in groups) if a])
        collapsed = locked.run_unit_scores(locked.membership(mapped, index), gaps, item_w)
        for m in METRICS:
            gap = max(gap, float(np.abs(ref[m]["score"] - mine["route"][m][0]).max()),
                      float(np.abs(collapsed[m].mean(axis=0) - mine["any"][m][0]).max()))
    return gap


# ---------- committed values (gates) ----------

def committed_points(pool: str) -> dict:
    """(level, metric, row) -> committed real point, null median and margin: D56/D57 at route level, D59 collapsed."""
    if pool == "h21b":
        ref = json.loads(D56.read_text())
        rows = {row: ref["gate"]["rows"][row]["primary"] for row in ROWS}
        reads = {row: ref["readings"][row]["primary"] for row in ROWS}
    else:
        ref = json.loads(D57.read_text())["pools"][pool]
        rows, reads = ref["gate"]["rows"], ref["readings"]
    cells = json.loads(D59.read_text())["pools"][pool]["cells"]["primary"]
    out = {}
    for m in METRICS:
        for row in ROWS:
            out[("route", m, row)] = {"real": rows[row][m], "median": reads[row][m]["null"]["quantiles"]["50"],
                                      "margin": reads[row][m]["margin"]}
            c = cells[m]["rows"][row]["any"]
            out[("any", m, row)] = {"real": c["real"]["value"], "median": c["null"]["quantiles"]["50"], "margin": c["margin"]}
    return out


def committed_leads(pool: str) -> dict:
    """(level, metric, rival, source) -> committed m23-minus-rival [point, low, high], read from the files the protocol names."""
    out = {}
    if pool == "h21b":
        x = json.loads(SCORE_SEED0.read_text())["unit_sets"]["primary"]["rows"]["m23"]["minus_B3_behaviour"]
        out[("route", "rank_averaged", "B3_behaviour", "score-seed0")] = [x["delta"], *x["interval"]]
    if pool in READS:
        x = json.loads(READS[pool].read_text())["scores"]["rows"]["m23"]["minus_B3_behaviour"]
        out[("route", "rank_averaged", "B3_behaviour", READS[pool].name)] = [x["delta"], *x["interval"]]
    top10_key = {"h21b": "h21b", "two_seed": "h27"}.get(pool)
    if top10_key:
        for p in json.loads(TOP10.read_text())[top10_key]["pairs"]:
            if p["a"] == "m23" and p["b"] in RIVALS:
                for m in METRICS:
                    out[("route", m, p["b"], "top10")] = [p[m]["delta"], *p[m]["interval"]]
    d26_key = {"h21b": "h21b", "three_seed": "h27"}.get(pool)
    if d26_key:
        cells = json.loads(D26.read_text())["pools"][d26_key]["cells"]["primary"]
        for m in METRICS:
            for lv in LEVELS:
                for rival in RIVALS:
                    v = cells[m][lv]["rows"][rival]["vs_m23"]
                    out[(lv, m, rival, "D26")] = [-v["delta"], -v["interval"][1], -v["interval"][0]]
    return out


def percentile_interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x[1:], 2.5)), float(np.percentile(x[1:], 97.5))]


def gate(pool: Pool, real: dict) -> dict:
    """Protocol gates 1 to 3: layout as D59 committed it, real points at the identity, every committed lead interval."""
    ref = json.loads(D59.read_text())["pools"][pool.name]
    by_seed = {str(s): len(w) for s, w in pool.by_seed.items()}
    layout = (len(pool.routes), len(pool.failing), by_seed, pool.units, pool.n_pairs)
    if layout != (ref["routes"], ref["failing"], ref["failing_by_seed"], ref["units"]["primary"], PAIRS):
        raise GateFailed(f"{pool.name}: layout {layout}")
    if not all(np.array_equal(pool.weights[lv][:, 0], np.ones(pool.items[lv])) for lv in LEVELS):
        raise GateFailed(f"{pool.name}: outer draw 0 is not the identity")
    checks = {f"{lv} {m} {row} real": (float(real[row][lv][m][0]), want["real"])
              for (lv, m, row), want in committed_points(pool.name).items()}
    for (lv, m, rival, source), want in committed_leads(pool.name).items():
        lead = real["m23"][lv][m] - real[rival][lv][m]
        got = [float(lead[0]), *percentile_interval(lead)]
        checks |= {f"{lv} {m} m23-{rival} {k} ({source})": (a, b) for k, a, b in zip(("point", "low", "high"), got, want)}
    gaps = {k: abs(a - b) for k, (a, b) in checks.items()}
    failed = [k for k, v in gaps.items() if v > TOL]
    if failed:
        raise GateFailed(f"{pool.name}: {failed}")
    return {"values_checked": len(gaps), "largest_difference": max(gaps.values()),
            "lead_intervals": len(committed_leads(pool.name))}


def mid_rank_share(null: np.ndarray, value: float) -> float:
    return float((np.sum(null < value - TIE) + np.sum(np.abs(null - value) <= TIE) / 2) / len(null))


# ---------- summaries and words (protocol, "How each outcome is described") ----------

def rank_pair(n: int, p: float) -> tuple[int, int]:
    half = Z * math.sqrt(n * p * (1 - p))
    return max(1, math.floor(n * p - half)), min(n, math.ceil(n * p + half))


def end_errors(x: np.ndarray) -> list[float]:
    ordered, n = np.sort(x[1:]), len(x) - 1
    lo = rank_pair(n, 0.025)
    hi = (n + 1 - lo[1], n + 1 - lo[0])
    return [float(ordered[r[1] - 1] - ordered[r[0] - 1]) / (2 * Z) for r in (lo, hi)]


def zero_word(interval: list[float]) -> str:
    return "above 0" if interval[0] > 0 else "below 0" if interval[1] < 0 else "interval includes 0"


def width_word(ratio: float) -> str:
    if ratio >= 1.1:
        return "wider than the lead's interval"
    return "narrower than the lead's interval" if ratio <= 0.9 else "about as wide as the lead's interval"


def describe(x: np.ndarray) -> dict:
    interval, ses = percentile_interval(x), end_errors(x)
    nearer = 0 if abs(interval[0]) <= abs(interval[1]) else 1
    return {"point": float(x[0]), "interval": interval, "width": interval[1] - interval[0], "end_se": ses,
            "word": zero_word(interval), "on_edge": bool(abs(interval[nearer]) < 2 * ses[nearer]),
            "nearer_end_in_ses": abs(interval[nearer]) / ses[nearer]}


def null_summary(null: np.ndarray) -> dict:
    """null: (inner draws, outer draws). The median per outer draw, its order-statistic error, each half's median."""
    n = len(null)
    lo, hi = rank_pair(n, 0.5)
    ordered = np.sort(null, axis=0)
    return {"median": np.median(null, axis=0), "se": (ordered[hi - 1] - ordered[lo - 1]) / (2 * Z),
            "halves": [np.median(null[: n // 2], axis=0), np.median(null[n // 2:], axis=0)], "identity": null[:, 0].copy()}


def contrast(real: dict, nulls: dict, rival: str, committed: dict, inner: int) -> dict:
    d = (real["m23"] - nulls["m23"]["median"]) - (real[rival] - nulls[rival]["median"])
    lead, gap = real["m23"] - real[rival], nulls["m23"]["median"] - nulls[rival]["median"]
    if np.abs(d - (lead - gap)).max() > TIE:
        raise GateFailed("d does not equal the lead minus the gap")
    out = {"d": describe(d), "lead": describe(lead), "gap": describe(gap)}
    ratio = out["d"]["width"] / out["lead"]["width"]
    worst = {row: float(nulls[row]["se"].max()) for row in ("m23", rival)}
    halves = [percentile_interval(real["m23"] - nulls["m23"]["halves"][h] - real[rival] + nulls[rival]["halves"][h])
              for h in (0, 1)]
    se0 = math.sqrt((nulls["m23"]["se"][0] ** 2 + nulls[rival]["se"][0] ** 2) * (1 + inner / COMMITTED_INNER))
    committed_d = committed["m23"]["margin"] - committed[rival]["margin"]
    return out | {"width_ratio": ratio, "width_word": width_word(ratio), "same_word_as_lead": out["d"]["word"] == out["lead"]["word"],
                  "mc": {"largest_median_se": worst, "limit": 0.1 * out["d"]["width"],
                         "passes": max(worst.values()) < 0.1 * out["d"]["width"]},
                  "split_half": {"first_half": halves[0], "second_half": halves[1],
                                 "half_end_differences": [abs(a - b) / 2 for a, b in zip(*halves)]},
                  "identity": {"d": float(d[0]), "committed_d": committed_d, "difference": float(d[0]) - committed_d,
                               "se": se0}}


# ---------- one pool ----------

def load(name: str) -> tuple[Pool, dict[str, Row]]:
    pool = Pool(name)
    rows = {}
    for row, stem in ROWS.items():
        runs = locked.read_axes(POOLS[name]["axes"] / f"{stem}.json")
        if len(runs) != 1:
            raise GateFailed(f"{name}: {row} has {len(runs)} runs")
        rows[row] = Row(pool, runs[0])
        if rows[row].groups(rows[row].class_of, pool) != rows[row].stored:
            raise GateFailed(f"{name}: {row} does not rebuild its stored groups from its classes")
    return pool, rows


def recount_pool(name: str, rng: np.random.Generator, inner: int, cross_check: int) -> dict:
    pool, rows = load(name)
    real = {row: {lv: score_labels(r, r.class_of[None, :], pool, lv) for lv in LEVELS} for row, r in rows.items()}
    real = {row: {lv: {m: x[m][0] for m in METRICS} for lv, x in v.items()} for row, v in real.items()}
    checked = gate(pool, real)
    nulls, first = {}, {}
    for row, r in rows.items():  # protocol order: rows m23, B3-behaviour, B3-infraction; inside a row, draws 0 to N-1
        labels = np.stack([r.shuffled(pool, rng) for _ in range(inner)])
        first[row] = np.vstack([r.class_of[None, :], labels[:cross_check]])
        nulls[row] = {lv: {m: null_summary(x) for m, x in score_labels(r, labels, pool, lv).items()} for lv in LEVELS}
    checked["locked_scorer_gap"] = max(locked_check(pool, r, first[row]) for row, r in rows.items())
    if checked["locked_scorer_gap"] > TOL:
        raise GateFailed(f"{name}: scorer differs from score_views by {checked['locked_scorer_gap']}")
    points = committed_points(name)
    band = 4 * 0.5 * math.sqrt(1 / inner + 1 / COMMITTED_INNER)
    shares = {f"{lv} {m} {row}": mid_rank_share(nulls[row][lv][m]["identity"], want["median"])
              for (lv, m, row), want in points.items()}
    checked["median_gate"] = {"band": [0.5 - band, 0.5 + band], "shares": shares,
                              "passes": all(abs(v - 0.5) <= band for v in shares.values())}
    cells = {}
    for lv in LEVELS:
        for m in METRICS:
            here = {row: real[row][lv][m] for row in ROWS}
            by_row = {row: nulls[row][lv][m] for row in ROWS}
            committed = {row: points[(lv, m, row)] for row in ROWS}
            cells.setdefault(lv, {})[m] = {
                "rows": {row: {"real": describe(here[row]), "null_median": describe(by_row[row]["median"]),
                               "margin": describe(here[row] - by_row[row]["median"]),
                               "median_se_largest": float(by_row[row]["se"].max())} for row in ROWS},
                "contrasts": {rival: contrast(here, by_row, rival, committed, inner) for rival in RIVALS}}
    return {"routes": len(pool.routes), "failing": len(pool.failing), "units": pool.units, "gate": checked, "cells": cells}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--inner", type=int, default=INNER)
    parser.add_argument("--cross-check", type=int, default=3)
    parser.add_argument("--pools", nargs="+", default=list(POOLS))
    args = parser.parse_args()
    start = time.time()
    rng = np.random.default_rng(args.seed)
    out = {"seed": args.seed, "inner": args.inner, "pools": {}}
    for name in args.pools:
        out["pools"][name] = p = recount_pool(name, rng, args.inner, args.cross_check)
        g = p["gate"]
        print(f"{name}: gates 1-3 {g['values_checked']} values (largest {g['largest_difference']:.1e}, "
              f"{g['lead_intervals']} lead intervals); scorer gap {g['locked_scorer_gap']:.1e}; median gate "
              f"{'passed' if g['median_gate']['passes'] else 'FAILED'} ({time.time() - start:.0f} s)", flush=True)
        for lv, metrics in p["cells"].items():
            for m, c in metrics.items():
                for rival, x in c["contrasts"].items():
                    d = x["d"]
                    print(f"  {lv} {m} m23 vs {rival}: d {d['point']:+.4f} [{d['interval'][0]:+.4f}, {d['interval'][1]:+.4f}] "
                          f"{d['word']}{' (on the edge)' if d['on_edge'] else ''}; ratio {x['width_ratio']:.3f}; "
                          f"MC {'passes' if x['mc']['passes'] else 'FAILS'}", flush=True)
    out["seconds"] = round(time.time() - start, 1)
    (HERE / f"recount-seed{args.seed}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
