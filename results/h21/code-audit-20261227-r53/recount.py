"""Code audit r53: an independent recount of D59, D56's and D57's own-shape nulls with each pair's seed copies counted once.

Written from docs/research/experiments/d59-collapsed-size-null/protocol.md (666146c8) and docs/prereg-views.md. It imports
no code from D59, D57, D56, D55, D54 or D26. From the committed scorer (results/h21/rescore-final/score_views.py) it takes
only the loaders (load_model, read_axes), the prereg units rule and pair_key; the metric is checked against that scorer's
model_row_scores, run_unit_scores and rank_averaged_best_match on the real rows and the first draws of every row. The
membership classes, within-seed shuffle, any-copy collapse, first-distinct rule, matrix Jaccard, readings and words are its
own. Post hoc, descriptive; it cannot change H27's locked no_conclusion. It reads no H28 file.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python \
        results/h21/code-audit-20261227-r53/recount.py --seed 53
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
import score_views as locked  # noqa: E402  (loaders, units rule, pair key; the metric cross-check only)

H21B, H27 = REPO / "results/h21/h21b", REPO / "results/h27"
ROWS5 = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
ROWS7 = ROWS5 | {"query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
POOLS = {
    "h21b": {"res": H21B, "axes": H21B / "axes", "rows": ROWS5, "named_from": H21B / "report-m23.json",
             "sets": ("primary", "named"), "d26": "h21b"},
    "two_seed": {"res": H27, "axes": H27 / "axes", "rows": ROWS7, "named_from": None, "sets": ("primary",), "d26": None},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "axes": H27 / "axes3", "rows": ROWS7, "named_from": None,
                   "sets": ("primary",), "d26": "h27"},
}
D56 = REPO / "results/h21/d56-h21b-size-null/results.json"
D57 = REPO / "results/h21/d57-h27-size-null/results.json"
D26 = REPO / "results/h21/pair-collapsed-rescore/results.json"
LEVELS = ("route", "any")
METRICS = ("rank_averaged", "top10")
QUANTILES = ("0.5", "2.5", "5", "25", "50", "75", "95", "97.5", "99.5")
BUDGET, EPS, TIE, TOL, BAND, ALPHA = 10, 1e-12, 1e-9, 1e-9, 0.01, 0.025
NULL_DRAWS, CROSS_CHECK_DRAWS, BATCH = 10_000, 200, 500
SUFFIX_SEED = re.compile(r"-s(\d+)$")
ABOVE = "the row scores above its own group sizes"
NOT_APART = "the row is not told apart from its own group sizes"


class GateFailed(Exception):
    pass


# ---------- pool ----------

class Pool:
    """Scored routes in manifest order; the failing ones indexed 0..F-1 in that order; per level, failing route -> item."""

    def __init__(self, name: str):
        cfg = POOLS[name]
        self.name = name
        self.model = locked.load_model(name, cfg["res"] / "manifest.json", cfg["res"] / "routes.jsonl", None)
        self.routes = [r | {"seed": self.seed_of(name, r)} for r in self.model.routes]
        self.failing = [r for r in self.routes if r["failed"]]
        self.position = {r["id"]: i for i, r in enumerate(self.failing)}
        self.seed = np.array([r["seed"] for r in self.failing])
        self.seeds = sorted(set(self.seed.tolist()))
        self.by_seed = {s: np.flatnonzero(self.seed == s) for s in self.seeds}
        named = json.loads(cfg["named_from"].read_text())["gaps"] if cfg["named_from"] else []
        sets = locked.unit_sets(locked.units_rule(self.model)["admitted"], list(named))
        self.units = {s: sets[s] for s in cfg["sets"]}
        self.items, self.item_of, self.unit_matrix = {}, {}, {}
        for level in LEVELS:
            keys = [self.key(level, r) for r in self.failing]
            index = {k: i for i, k in enumerate(dict.fromkeys(keys))}
            self.items[level] = len(index)
            self.item_of[level] = np.array([index[k] for k in keys])
            self.unit_matrix[level] = {s: self.unit_rows(level, units) for s, units in self.units.items()}

    @staticmethod
    def seed_of(name: str, route: dict) -> int:
        """H21b: the -sNN suffix of base_id, else 24, checked against the manifest seed; H27: the manifest seed."""
        if name != "h21b":
            return route["seed"]
        match = SUFFIX_SEED.search(route["base_id"])
        seed = int(match.group(1)) if match else 24
        if route.get("seed", seed) != seed:
            raise GateFailed(f"{route['id']}: manifest seed {route['seed']} against suffix seed {seed}")
        return seed

    @staticmethod
    def key(level: str, route: dict):
        """An item: the route itself (collapsing off) or (pair without -sNN, role) under the any-copy rule."""
        return route["id"] if level == "route" else (locked.pair_key(route), route["role"])

    def unit_rows(self, level: str, units: list[str]) -> np.ndarray:
        """unit x item: an item fails a unit when any of its copies is a failing slice route of that unit."""
        out = np.zeros((len(units), self.items[level]), dtype=bool)
        for u, unit in enumerate(units):
            for r in self.failing:
                if r["role"] == "pilot_slice" and unit in r["practice_gaps"]:
                    out[u, self.item_of[level][self.position[r["id"]]]] = True
        return out


class Row:
    """One stored run as membership classes: each failing route's class (its set of group places), -1 for none."""

    def __init__(self, pool: Pool, run: list[list[str]]):
        self.stored = [frozenset(axis) for axis in run]
        places: dict[int, list[int]] = {}
        for g, axis in enumerate(self.stored):
            for r in axis:
                if r not in pool.position:
                    raise GateFailed(f"{r} is not a failing route of {pool.name}")
                places.setdefault(pool.position[r], []).append(g)
        patterns = sorted({tuple(p) for p in places.values()})
        number = {p: c for c, p in enumerate(patterns)}
        self.class_of = np.full(len(pool.failing), -1)
        for i, p in places.items():
            self.class_of[i] = number[tuple(p)]
        self.class_groups = np.zeros((len(patterns) + 1, len(self.stored)), dtype=bool)  # last row: no group
        for p, c in number.items():
            self.class_groups[c, list(p)] = True

    def shuffled(self, pool: Pool, rng: np.random.Generator) -> np.ndarray:
        """Each seed's failing routes, in pool order, get that seed's class labels in a random order (seeds ascending)."""
        moved = self.class_of.copy()
        for s in pool.seeds:
            where = pool.by_seed[s]
            moved[where] = rng.permutation(self.class_of[where])
        return moved

    def groups(self, labels: np.ndarray, pool: Pool) -> list[frozenset]:
        return [frozenset(pool.failing[i]["id"] for i in np.flatnonzero(self.class_groups[labels, g]))
                for g in range(len(self.stored))]


# ---------- scoring ----------

def collapsed(row: Row, labels: np.ndarray, pool: Pool, level: str) -> np.ndarray:
    """(draws, groups, items): a group holds an item when it holds any copy; labels is (draws, failing routes)."""
    route_groups = row.class_groups[labels].astype(np.float32)  # (draws, failing, groups)
    one_hot = np.zeros((len(pool.failing), pool.items[level]), dtype=np.float32)
    one_hot[np.arange(len(pool.failing)), pool.item_of[level]] = 1
    return np.einsum("dfg,fi->dgi", route_groups, one_hot) > 0


def kept_groups(groups: np.ndarray) -> np.ndarray:
    """(draws, groups): non-empty, not equal to an earlier group, and among the first BUDGET such groups."""
    nonempty = groups.any(axis=2)
    n = groups.shape[1]
    same = (groups[:, :, None, :] == groups[:, None, :, :]).all(axis=3)
    earlier = np.tril(np.ones((n, n), dtype=bool), k=-1)
    kept = nonempty & ~(same & earlier).any(axis=2)
    return kept & (np.cumsum(kept, axis=1) <= BUDGET)


def unit_scores(groups: np.ndarray, units: np.ndarray) -> dict[str, np.ndarray]:
    """(draws, units) per metric: rank-averaged best match over k = 1..10 kept groups, and the best of the first 10."""
    kept = kept_groups(groups)
    g, u = groups.astype(np.float64), units.astype(np.float64)
    inter = g @ u.T
    union = g.sum(axis=2)[:, :, None] + u.sum(axis=1)[None, None, :] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    best = np.maximum.accumulate(np.where(kept[:, :, None], jac, 0.0), axis=1)
    count = kept.sum(axis=1)
    rank_averaged = ((kept[:, :, None] * best).sum(axis=1) + (BUDGET - count)[:, None] * best[:, -1, :]) / BUDGET
    return {"rank_averaged": rank_averaged, "top10": best[:, -1, :]}


def held(groups: np.ndarray) -> np.ndarray:
    """Items summed over the kept groups (output 6)."""
    return (groups.sum(axis=2) * kept_groups(groups)).sum(axis=1)


def item_sizes(groups: np.ndarray) -> list[int]:
    """The kept groups' item counts, in order, for one draw."""
    return [int(n) for n, k in zip(groups[0].sum(axis=1), kept_groups(groups)[0]) if k]


def score_labels(row: Row, labels: np.ndarray, pool: Pool) -> dict:
    """level -> {'units': set -> metric -> (draws, units), 'held': (draws,)}, in batches."""
    out = {lv: {"units": {s: {m: [] for m in METRICS} for s in pool.units}, "held": []} for lv in LEVELS}
    for start in range(0, len(labels), BATCH):
        part = labels[start:start + BATCH]
        for lv in LEVELS:
            groups = collapsed(row, part, pool, lv)
            out[lv]["held"].append(held(groups))
            for s in pool.units:
                for m, x in unit_scores(groups, pool.unit_matrix[lv][s]).items():
                    out[lv]["units"][s][m].append(x)
    return {lv: {"units": {s: {m: np.concatenate(x) for m, x in d.items()} for s, d in v["units"].items()},
                 "held": np.concatenate(v["held"])} for lv, v in out.items()}


# ---------- cross-checks against the committed scorer ----------

def locked_check(pool: Pool, row: Row, labels: np.ndarray, mine: dict) -> float:
    """Largest gap between this scorer and score_views on the given draws: route level through model_row_scores, any-copy
    through rank_averaged_best_match and jaccard on plain sets (first distinct non-empty groups)."""
    point = np.ones((1, len(pool.model.ids)))
    item = {r["id"]: Pool.key("any", r) for r in pool.failing}
    gap = 0.0
    for d, lab in enumerate(labels):
        groups = row.groups(lab, pool)
        for s, units in pool.units.items():
            ref = locked.model_row_scores(pool.model, point, [[list(a) for a in groups]], units)
            mapped = locked.first_distinct([a for a in (frozenset(item[r] for r in grp) for grp in groups) if a])
            for m in METRICS:
                gap = max(gap, float(np.abs(ref[m]["per_run_point"][0] - mine["route"]["units"][s][m][d]).max()))
                for k, unit in enumerate(units):
                    gold = frozenset(item[r] for r in pool.model.failing_slice(unit))
                    want = (locked.rank_averaged_best_match(mapped, gold) if m == "rank_averaged"
                            else max((locked.jaccard(a, gold) for a in mapped), default=0.0))
                    gap = max(gap, abs(want - mine["any"]["units"][s][m][d, k]))
    return gap


# ---------- readings ----------

def distribution(x: np.ndarray) -> dict:
    return {"mean": float(x.mean()), "sd": float(x.std()), "min": float(x.min()), "max": float(x.max()),
            "quantiles": {q: float(np.percentile(x, float(q))) for q in QUANTILES}}


def place_word(p: float) -> str:
    if p == 0:
        return "above every null draw"
    if p < ALPHA:
        return "in the null's top tail"
    return "inside the null" if p <= 1 - ALPHA else "below the null"


def answer_word(p: float) -> str:
    return ABOVE if p < ALPHA else NOT_APART


def margin_word(d: float) -> str:
    if abs(d) < BAND:
        return "about the same margin"
    return "m23's margin is the larger" if d > 0 else "B3-behaviour's margin is the larger"


def reading(real: float, null: np.ndarray) -> dict:
    at_or_above = int(np.sum(null >= real - EPS))
    p = at_or_above / len(null)
    median = float(np.percentile(null, 50))
    dist = distribution(null)
    return {"null": dist, "real": real, "count": at_or_above, "p": p,
            "strictly_above": int(np.sum(null > real + EPS)), "ties_1e9": int(np.sum(np.abs(null - real) <= TIE)),
            "place": place_word(p), "answer": answer_word(p), "margin": real - median, "times_null": real / median,
            "margin_over_sd": (real - median) / dist["sd"], "mc_se_p": float(np.sqrt(p * (1 - p) / len(null)))}


def compared(m23: dict, behaviour: dict) -> dict:
    d = m23["margin"] - behaviour["margin"]
    lead = m23["real"] - behaviour["real"]
    gap = m23["null"]["quantiles"]["50"] - behaviour["null"]["quantiles"]["50"]
    if abs(lead - (d + gap)) > EPS:
        raise GateFailed("lead does not split into d and the null-median gap")
    return {"d": d, "word": margin_word(d), "lead": lead, "gap": gap}


# ---------- gate (protocol gates 1 to 3, against the committed files) ----------

def committed(pool: str) -> dict:
    if pool == "h21b":
        ref = json.loads(D56.read_text())
        return {k: ref[k] for k in ("routes", "failing", "failing_by_seed", "units")} | {
            "rows": ref["gate"]["rows"], "real_units": ref["gate"]["real_units"], "readings": ref["readings"],
            "comparison": ref["comparison"]}
    ref = json.loads(D57.read_text())["pools"][pool]
    wrap = lambda x: {row: {"primary": v} for row, v in x.items()}  # noqa: E731
    return {"routes": ref["routes"], "failing": ref["failing"], "failing_by_seed": ref["failing_by_seed"],
            "units": {"primary": ref["units"]}, "rows": wrap(ref["gate"]["rows"]), "real_units": wrap(ref["gate"]["real_units"]),
            "readings": wrap(ref["readings"]), "comparison": {"primary": ref["comparison"]}}


def gate(pool: Pool, rows: dict[str, Row], real: dict) -> dict:
    """Layout and units as D56/D57; route-level real points and per-unit points equal theirs; the any-copy points and unit
    item counts equal D26's committed ones where D26 has them. Raises GateFailed; returns the checked differences."""
    ref = committed(pool.name)
    by_seed = {str(s): c for s, c in sorted(Counter(pool.seed.tolist()).items())}
    layout = (len(pool.routes), len(pool.failing), by_seed, pool.units)
    if layout != (ref["routes"], ref["failing"], ref["failing_by_seed"], ref["units"]):
        raise GateFailed(f"{pool.name}: layout {layout}")
    for name, row in rows.items():
        rebuilt = row.groups(row.class_of, pool)
        if rebuilt != row.stored:
            raise GateFailed(f"{pool.name}: {name} does not rebuild its stored groups from its classes")
    checks = {}
    for name in rows:
        for s, units in pool.units.items():
            x = real[name]["route"]["units"][s]
            checks |= {f"{name} {s} {m} route": (float(x[m][0].mean()), ref["rows"][name][s][m]) for m in METRICS}
            checks |= {f"{name} {s} {u} route unit": (float(x["rank_averaged"][0, k]), ref["real_units"][name][s][k])
                       for k, u in enumerate(units)}
    d26_points = 0
    if POOLS[pool.name]["d26"]:
        cells = json.loads(D26.read_text())["pools"][POOLS[pool.name]["d26"]]["cells"]
        for s, units in pool.units.items():
            items = {u: int(pool.unit_matrix["any"][s][k].sum()) for k, u in enumerate(units)}
            if items != cells[s]["rank_averaged"]["any"]["unit_items"]:
                raise GateFailed(f"{pool.name}: {s} unit items {items}")
            for m in METRICS:
                for name, c in cells[s][m]["any"]["rows"].items():
                    if name in rows:
                        x = real[name]["any"]["units"][s][m][0]
                        checks[f"{name} {s} {m} any (D26)"] = (float(x.mean()), c["score"])
                        checks |= {f"{name} {s} {m} {u} any unit (D26)": (float(x[k]), c["per_unit"][u])
                                   for k, u in enumerate(units)}
                        d26_points += 1
    gaps = {k: abs(a - b) for k, (a, b) in checks.items()}
    failed = [k for k, v in gaps.items() if v > TOL]
    if failed:
        raise GateFailed(f"{pool.name}: {failed}")
    return {"values_checked": len(gaps), "largest_difference": max(gaps.values()), "d26_points": d26_points}


# ---------- one pool ----------

def load(name: str) -> tuple[Pool, dict[str, Row]]:
    pool = Pool(name)
    rows = {}
    for row, stem in POOLS[name]["rows"].items():
        runs = locked.read_axes(POOLS[name]["axes"] / f"{stem}.json")
        if len(runs) != 1:
            raise GateFailed(f"{name}: {row} has {len(runs)} runs")
        rows[row] = Row(pool, runs[0])
    return pool, rows


def recount_pool(name: str, rng: np.random.Generator, draws: int) -> tuple[dict, dict]:
    pool, rows = load(name)
    real = {row: score_labels(r, r.class_of[None, :], pool) for row, r in rows.items()}
    checked = gate(pool, rows, real)
    labels = {row: np.empty((draws, len(pool.failing)), dtype=int) for row in rows}
    for d in range(draws):
        for row, r in rows.items():
            labels[row][d] = r.shuffled(pool, rng)
    null = {row: score_labels(r, labels[row], pool) for row, r in rows.items()}
    first = {row: np.vstack([r.class_of[None, :], labels[row][:CROSS_CHECK_DRAWS]]) for row, r in rows.items()}
    checked["locked_scorer_gap"] = max(locked_check(pool, r, first[row], score_labels(r, first[row], pool))
                                       for row, r in rows.items())
    if checked["locked_scorer_gap"] > TOL:
        raise GateFailed(f"{name}: scorer differs from score_views by {checked['locked_scorer_gap']}")
    cells, raw = {}, {}
    for s, units in pool.units.items():
        for m in METRICS:
            cell = {}
            for row in rows:
                cell[row] = {}
                for lv in LEVELS:
                    series = null[row][lv]["units"][s][m].mean(axis=1)
                    raw[f"{s}/{m}/{row}/{lv}"] = series
                    cell[row][lv] = reading(float(real[row][lv]["units"][s][m][0].mean()), series)
            cell["comparison"] = {lv: compared(cell["m23"][lv], cell["B3_behaviour"][lv]) for lv in LEVELS}
            cells.setdefault(s, {})[m] = cell
    per_unit = {s: {row: {u: {"real": float(real[row]["any"]["units"][s]["rank_averaged"][0, k]),
                              "null_mean": float(null[row]["any"]["units"][s]["rank_averaged"][:, k].mean())}
                          for k, u in enumerate(units)} for row in rows} for s, units in pool.units.items()}
    structure = {"failing_items": pool.items["any"],
                 "unit_items": {s: {u: int(x.sum()) for u, x in zip(units, pool.unit_matrix["any"][s])}
                                for s, units in pool.units.items()},
                 "rows": {row: {"route_sizes": [len(a) for a in r.stored],
                                "item_sizes": item_sizes(collapsed(r, r.class_of[None, :], pool, "any")),
                                "items_held": int(real[row]["any"]["held"][0]),
                                "null_items_held_median": float(np.median(null[row]["any"]["held"])),
                                "null_items_held_range": [int(null[row]["any"]["held"].min()),
                                                          int(null[row]["any"]["held"].max())]}
                          for row, r in rows.items()}}
    by_seed = {str(s): c for s, c in sorted(Counter(pool.seed.tolist()).items())}
    return ({"routes": len(pool.routes), "failing": len(pool.failing), "failing_by_seed": by_seed, "units": pool.units,
             "gate": checked, "cells": cells, "per_unit_any": per_unit, "structure": structure}, raw)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--draws", type=int, default=NULL_DRAWS)
    parser.add_argument("--pools", nargs="+", default=list(POOLS))
    args = parser.parse_args()
    start = time.time()
    rng = np.random.default_rng(args.seed)
    out, raw = {"seed": args.seed, "draws": args.draws, "pools": {}}, {}
    for name in args.pools:
        out["pools"][name], pool_raw = recount_pool(name, rng, args.draws)
        raw |= {f"{name}/{k}": v for k, v in pool_raw.items()}
        g = out["pools"][name]["gate"]
        print(f"{name}: gate passed, {g['values_checked']} values (largest {g['largest_difference']:.1e}; "
              f"{g['d26_points']} D26 points), scorer gap {g['locked_scorer_gap']:.1e}", flush=True)
        for s, metrics in out["pools"][name]["cells"].items():
            for m, cell in metrics.items():
                for row, c in cell.items():
                    if row == "comparison":
                        continue
                    a = c["any"]
                    print(f"  {s} {m} {row}: any {a['real']:.4f} med {a['null']['quantiles']['50']:.4f} "
                          f"count {a['count']} ({a['place']}); route count {c['route']['count']}", flush=True)
                cmp = cell["comparison"]["any"]
                print(f"  {s} {m} d {cmp['d']:+.4f} ({cmp['word']})", flush=True)
    out["seconds"] = round(time.time() - start, 1)
    (HERE / f"recount-seed{args.seed}.json").write_text(json.dumps(out, indent=1) + "\n")
    np.savez_compressed(HERE / f"null-seed{args.seed}.npz", **raw)
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
