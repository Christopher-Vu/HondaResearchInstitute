"""Pair influence with refitting, and seed-copy drops of f2d-86, on H21b and H27 (protocol.md, committed first).
Post hoc, exploratory, descriptive: frozen rows only, nothing selected.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pair-influence-refit/run.py \
        > results/h21/pair-influence-refit/run.log
"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
import sys
from functools import lru_cache
from itertools import combinations, zip_longest
from pathlib import Path

import numpy as np

from harness.scoring import jaccard

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
METHODS = REPO / "docs/research/experiments/f2d-dev-simlingo"
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import (Model, first_distinct, load_model, membership, pair_key, read_axes,  # noqa: E402
                         run_unit_scores, unit_sets, units_rule)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_methods = load_module("cache_methods", METHODS / "cache_methods.py")
b3_behaviour = load_module("b3_behaviour", METHODS / "b3_behaviour.py")
fixed_study = load_module("pair_influence_fixed", REPO / "results/h21/pair-influence/run.py")
quantities, order, band, flips, pair_number = (fixed_study.quantities, fixed_study.order, fixed_study.band,
                                               fixed_study.flips, fixed_study.pair_number)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/pair-influence-refit/protocol.md"
TOL = 1e-9
KS = (1, 2, 3)
METRICS = ("rank_averaged", "top10")
MODES = ("fixed", "refit")
FOCUS = "f2d-86"
FOCUS_UNIT = "F2D_PedestriansOnRoad"
VERDICT = {"V1": "contrast:m23-B3_behaviour:rank_averaged", "V2": "contrast:m23-B3_behaviour:top10"}
SEEDS = (24, 25, 26)
BASE_SEED = 24
SEED_SUFFIX = re.compile(r"-s(\d+)$")
SITE = "driving_queries"
BUDGET = 10
POOL_OVERLAP = 0.8
# source name: (cache file, layer, summary, PCA dimensions); the recipes of the stored files' `settings`
SOURCES = {"m15-source": ("cache-w50", 8, "window", 32), "route-L8": ("cache", 8, "route", 32),
           "m39-source": ("cache-w50", 8, "window", 64), "route-L20": ("cache", 20, "route", 32)}
POOLED = {"m23": ("m15-source", "route-L8"), "m40": ("m39-source", "route-L20")}
ROWS = ("m23", "m40", "B3_behaviour", "B3_infraction")
REFIT_M_ROWS = ("m23", "m40")
STEMS = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "cache": REPO / "results/savio/f2d-h21b/pool",
             "axes": REPO / "results/h21/h21b/axes", "routes": 593, "failing": 174},
    "h27": {"res": REPO / "results/savio/f2d-h27/res", "cache": REPO / "results/savio/f2d-h27/pooled",
            "axes": REPO / "results/h27/axes", "routes": 393, "failing": 126},
}
STORED = {"top10": REPO / "results/h21/top10-secondary/top10.json", "read": REPO / "results/h27/read.json",
          "decomp": REPO / "results/h21/h27-unit-decomp/decomp.json"}
FIXED_LOPO = REPO / "results/h21/pair-influence/lopo.csv"


# ---------- the frozen recipes, restated where they live only in main() ----------

def pool_round_robin(sources: list[list[frozenset]]) -> list[frozenset]:
    """pool_axes.py: round-robin over the sources' distinct first-10 axes; an empty axis or one whose Jaccard with a
    kept axis is at least 0.8 is skipped; stop at 10."""
    ranked = [first_distinct(axes, BUDGET) for axes in sources]
    kept: list[frozenset] = []
    for layer in zip_longest(*ranked):
        for axis in layer:
            if axis and len(kept) < BUDGET and all(jaccard(axis, k) < POOL_OVERLAP for k in kept):
                kept.append(axis)
    return kept


def b3_infraction_axes(ids: list[str], meta: list[dict]) -> list[frozenset]:
    """b3_infractions.py: one axis per infraction type over the failing routes, plus no_recorded_infraction; by size
    then name."""
    groups: dict[str, set[str]] = {}
    for route, m in zip(ids, meta):
        if m["success"]:
            continue
        for kind in [k for k, v in m["infractions"].items() if v] or ["no_recorded_infraction"]:
            groups.setdefault(kind, set()).add(route)
    return [frozenset(g) for _, g in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))]


def b3_behaviour_axes(kinematics: list[list], ids: list[str], meta: list[dict], failing: np.ndarray) -> list[frozenset]:
    """b3_behaviour.py on the given routes: kinematics plus one count per infraction kind seen among them."""
    kinds = sorted({k for m in meta for k in m["infractions"]})
    features = np.array([kin + [float(m["infractions"].get(k, 0) or 0) for k in kinds]
                         for kin, m in zip(kinematics, meta)])
    features = (features - features.mean(0)) / np.where(features.std(0) > 0, features.std(0), 1.0)
    axes = cache_methods.axes_from(features, failing, ids, "behaviour", "ward", b3_behaviour.CUTS)[:BUDGET]
    return [frozenset(a["rollouts"]) for a in axes]


def source_axes(block: np.ndarray, layer: int, summary: str, dims: int, failing: np.ndarray, ids: list[str],
                name: str) -> list[frozenset]:
    """cache_methods.py --method m03 on one site, layer and summary."""
    x = cache_methods.activations({SITE: block}, SITE, [layer], summary)
    features = cache_methods.standardise(cache_methods.embed("m03", x, failing, dims, 16, 0))
    return [frozenset(a["rollouts"]) for a in cache_methods.axes_from(features, failing, ids, name)[:BUDGET]]


# ---------- one pool ----------

def route_seed(entry: dict) -> int | None:
    match = SEED_SUFFIX.search(entry["pair"])
    return int(match.group(1)) if match else None


class Pool:
    """A pool's routes, caches and stored axes; reduced pools keyed by the set of route ids removed."""

    def __init__(self, name: str):
        cfg = POOLS[name]
        self.name = name
        self.model = load_model(name, cfg["res"] / "manifest.json", cfg["res"] / "routes.jsonl", None)
        self.units = unit_sets(units_rule(self.model)["admitted"], [])["primary"]
        self.pairs = sorted({pair_key(r) for r in self.model.routes}, key=pair_number)
        self.route_pair = {r["id"]: pair_key(r) for r in self.model.routes}
        self.route_seed = {r["id"]: route_seed(r) or BASE_SEED for r in self.model.routes}
        self.stored = {row: [frozenset(a) for a in read_axes(cfg["axes"] / f"{stem}.json")[0]]
                       for row, stem in STEMS.items()}
        self.stored_sources = {s: [frozenset(a) for a in read_axes(cfg["axes"] / f"{s}.json")[0]] for s in SOURCES}
        with np.load(cfg["cache"] / "cache.npz") as cache, np.load(cfg["cache"] / "cache-w50.npz") as w50:
            self.ids = np.array(cache["route_id"].tolist(), dtype=object)
            self.meta = [json.loads(m) for m in cache["meta"]]
            self.w50_layout = (w50["route_id"].tolist(), w50["meta"].tolist(), cache["meta"].tolist())
            self.blocks = {"cache": cache[SITE], "cache-w50": w50[SITE]}
            self.kinematics = [b3_behaviour.kinematics(cache["ego_speed"][i], cache["step"][i], m["failure_step"])
                               for i, m in enumerate(self.meta)]
        self.failing = np.array([not m["success"] for m in self.meta])
        self._refit = lru_cache(maxsize=None)(self._fit)
        self._rows = lru_cache(maxsize=None)(self._row_scores)

    def pair_routes(self, pairs) -> frozenset:
        pairs = set(pairs)
        return frozenset(r for r, p in self.route_pair.items() if p in pairs)

    def seed_routes(self, pair: str, seeds) -> frozenset:
        return frozenset(r for r, p in self.route_pair.items() if p == pair and self.route_seed[r] in set(seeds))

    def _fit(self, removed: frozenset) -> tuple[dict, dict]:
        keep = np.array([r not in removed for r in self.ids])
        ids, failing = self.ids[keep].tolist(), self.failing[keep]
        meta = [m for m, k in zip(self.meta, keep) if k]
        sources = {name: source_axes(self.blocks[which][keep], layer, summary, dims, failing, ids, name)
                   for name, (which, layer, summary, dims) in SOURCES.items()}
        rows = {row: pool_round_robin([sources[a], sources[b]]) for row, (a, b) in POOLED.items()}
        rows["B3_behaviour"] = b3_behaviour_axes([k for k, kp in zip(self.kinematics, keep) if kp], ids, meta, failing)
        rows["B3_infraction"] = b3_infraction_axes(ids, meta)
        return sources, rows

    def axes(self, removed: frozenset, mode: str) -> dict[str, list[frozenset]]:
        return self._refit(removed)[1] if mode == "refit" else self.stored

    def _row_scores(self, removed: frozenset, mode: str) -> dict:
        pool = Model(self.name, [r for r in self.model.routes if r["id"] not in removed])
        index = {r: i for i, r in enumerate(pool.ids)}
        gaps = membership([pool.failing_slice(u) for u in self.units], index)
        ones = np.ones((1, len(index)))
        out = {}
        for row, run in self.axes(removed, mode).items():
            kept = first_distinct([frozenset(r for r in axis if r in index) for axis in run])
            per_unit = run_unit_scores(membership(kept, index), gaps, ones)
            out[row] = {m: {"score": float(per_unit[m][:, 0].mean()),
                            "per_unit": dict(zip(self.units, per_unit[m][:, 0].tolist()))} for m in METRICS}
        return out

    def values(self, removed: frozenset = frozenset(), mode: str = "fixed") -> dict[str, float]:
        """Every quantity on the pool without `removed`. mode refit_m: m23 and m40 refit, B3 rows fixed."""
        if mode == "refit_m":
            refit, fixed = self._rows(removed, "refit"), self._rows(removed, "fixed")
            rows = {row: (refit if row in REFIT_M_ROWS else fixed)[row] for row in ROWS}
        else:
            rows = self._rows(removed, mode)
        return quantities({"rows": rows}, per_unit=True)


# ---------- influence ----------

def retention(d_fixed: float, d_refit: float, noise: float) -> dict:
    """Locked rule (a): r = refit delta / fixed delta when the fixed delta is positive."""
    if d_fixed <= 0:
        return {"r": None, "label": "no fixed leverage", "within_noise": abs(d_refit) <= noise}
    r = d_refit / d_fixed
    label = "persists" if r >= 0.75 else "attenuated" if r >= 0.25 else "rebuilt"
    return {"r": r, "label": label, "within_noise": abs(d_refit) <= noise}


def shared_label(labels: dict[str, str]) -> str:
    first, second = labels.values()
    return first if first == second else "mixed"


def topk(pool: Pool, mode: str, quantity: str, full: float, ranked: list[str]) -> dict:
    out = {}
    for k in KS:
        without = pool.values(pool.pair_routes(ranked[:k]), mode)[quantity]
        cell = {"pairs": ranked[:k], "without": without, "drop": full - without,
                "share": (full - without) / full if full > 0 else None}
        if quantity.startswith("contrast:"):
            cell["flips"] = flips(full, without)
        out[str(k)] = cell
    return out


def summarize(pool: Pool, mode: str, quantity: str, deltas: dict[str, float], fixed_ranked: list[str]) -> dict:
    full = pool.values()[quantity]
    ranked = order(deltas, largest=True)
    top = topk(pool, mode, quantity, full, ranked)
    out = {"full": full, "top_pair": ranked[0], "top_delta": deltas[ranked[0]], "focus_delta": deltas[FOCUS],
           "focus_rank": ranked.index(FOCUS) + 1, "nonzero": sum(abs(d) > 1e-12 for d in deltas.values()),
           "top": top, "band": band({k: top[str(k)]["share"] for k in KS})}
    if mode == "refit":
        out["fixed_top_refit"] = topk(pool, mode, quantity, full, fixed_ranked)
    if quantity.startswith("contrast:"):
        out["single_flips"] = sorted((p for p in pool.pairs if flips(full, full - deltas[p])), key=pair_number)
    return out


def lopo(pool: Pool) -> tuple[dict, list[list]]:
    """Leave-one-pair-out deltas in both modes, every quantity."""
    full = pool.values()
    deltas = {mode: {q: {} for q in full} for mode in MODES}
    rows = []
    for mode in MODES:
        for p in pool.pairs:
            without = pool.values(pool.pair_routes([p]), mode)
            for q, value in full.items():
                deltas[mode][q][p] = value - without[q]
                rows.append([pool.name, mode, q, p, value, without[q], deltas[mode][q][p]])
    return deltas, rows


def noise_yardstick(pool: Pool, deltas: dict) -> dict:
    """Per quantity: the largest |refit delta| over pairs with no failing route (whose fixed delta is exactly 0)."""
    quiet = [p for p in pool.pairs if not any(r["failed"] for r in pool.model.routes if pair_key(r) == p)]
    for q in deltas["fixed"]:
        assert all(deltas["fixed"][q][p] == 0 for p in quiet), f"{pool.name}: quiet pair moved fixed {q}"
    return {"pairs": quiet, "max_abs_refit": {q: max(abs(deltas["refit"][q][p]) for p in quiet) for q in deltas["refit"]}}


def top10_table(deltas: dict, noise: dict, quantity: str) -> list[dict]:
    ranked = order(deltas["fixed"][quantity], largest=True)[:10]
    return [{"pair": p, "fixed": deltas["fixed"][quantity][p], "refit": deltas["refit"][quantity][p],
             **retention(deltas["fixed"][quantity][p], deltas["refit"][quantity][p], noise["max_abs_refit"][quantity])}
            for p in ranked]


def focus_retention(deltas: dict, noise: dict) -> dict:
    return {q: retention(deltas["fixed"][q][FOCUS], deltas["refit"][q][FOCUS], noise["max_abs_refit"][q])
            for q in deltas["fixed"]}


# ---------- mechanism and seed copies ----------

def best_axis(pool: Pool, removed: frozenset, unit: str) -> dict:
    """m23's refit axis that best matches the unit's failing slice routes in the reduced pool (first at the max)."""
    reduced = Model(pool.name, [r for r in pool.model.routes if r["id"] not in removed])
    target = reduced.failing_slice(unit)
    axes = first_distinct(pool.axes(removed, "refit")["m23"])
    scores = [jaccard(a, target) for a in axes]
    i = int(np.argmax(scores))
    members = sorted(axes[i])
    return {"rank": i + 1, "size": len(members), "jaccard": scores[i], "in_unit": len(axes[i] & target),
            "unit_size": len(target), "pairs": tally(pool, members)}


def tally(pool: Pool, members: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in members:
        out[pool.route_pair[r]] = out.get(pool.route_pair[r], 0) + 1
    return dict(sorted(out.items(), key=lambda kv: pair_number(kv[0])))


def mechanism(pool: Pool) -> dict:
    removed = pool.pair_routes([FOCUS])
    rows = {mode: pool._rows(removed, mode) for mode in MODES}
    split = {}
    for m in METRICS:
        change = {u: (rows["refit"]["m23"][m]["per_unit"][u] - rows["refit"]["B3_behaviour"][m]["per_unit"][u]
                      - rows["fixed"]["m23"][m]["per_unit"][u] + rows["fixed"]["B3_behaviour"][m]["per_unit"][u])
                  / len(pool.units) for u in pool.units}
        split[m] = {"per_unit": change, "largest": max(change, key=lambda u: abs(change[u]))}
    full_t10 = pool.values()[f"unit:m23:top10:{FOCUS_UNIT}"]
    refit_t10 = rows["refit"]["m23"]["top10"]["per_unit"][FOCUS_UNIT]
    return {"split": split, "full_pool_axis": best_axis(pool, frozenset(), FOCUS_UNIT),
            "refit_axis_without_focus": best_axis(pool, removed, FOCUS_UNIT),
            "m23_unit_top10": {"full": full_t10, "fixed_without": rows["fixed"]["m23"]["top10"]["per_unit"][FOCUS_UNIT],
                               "refit_without": refit_t10},
            "equivalent_axis_rebuilt": refit_t10 >= full_t10 - TOL}


def seed_subsets() -> list[tuple[int, ...]]:
    return [c for k in (1, 2, 3) for c in combinations(SEEDS, k)]


def seed_label(drops: dict[tuple, float]) -> dict:
    """Locked rule (b) on one quantity: drops keyed by seed subset."""
    l3 = drops[SEEDS]
    if l3 <= 0:
        return {"L3": l3, "label": "no leverage"}
    shares = {s: drops[(s,)] / l3 for s in SEEDS}
    heavy = [s for s in SEEDS if shares[s] >= 0.5]
    label = "copies together" if not heavy else f"one rollout (s{heavy[0]})" if len(heavy) == 1 else "any single copy"
    return {"L3": l3, "single_shares": {f"s{s}": v for s, v in shares.items()},
            "sum_single_shares": sum(shares.values()),
            "two_seed_shares": {"+".join(f"s{s}" for s in c): drops[c] / l3 for c in combinations(SEEDS, 2)},
            "label": label}


def seed_copies(pool: Pool) -> tuple[dict, list[list]]:
    full = pool.values()
    rows, out = [], {}
    for mode in (*MODES, "refit_m"):
        drops = {}
        for subset in seed_subsets():
            without = pool.values(pool.seed_routes(FOCUS, subset), mode)
            drops[subset] = {q: full[q] - without[q] for q in full}
            rows += [[mode, q, "+".join(map(str, subset)), full[q], without[q], drops[subset][q]] for q in full]
        labels = {v: seed_label({s: drops[s][q] for s in drops}) for v, q in VERDICT.items()}
        unit = {q: seed_label({s: drops[s][q] for s in drops})
                for q in (f"unit:m23:{m}:{FOCUS_UNIT}" for m in METRICS)}
        out[mode] = {"verdict_quantities": labels, "m23_unit": unit,
                     "verdict": shared_label({v: c["label"] for v, c in labels.items()})}
    return out, rows


# ---------- gate ----------

def close(a: float, b: float, what: str) -> None:
    assert abs(a - b) <= TOL, f"gate: {what}: {a} != {b}"


def gate_layout(pool: Pool) -> dict:
    cfg = POOLS[pool.name]
    failing = sum(r["failed"] for r in pool.model.routes)
    assert all(fixed_study.PAIR_FORMAT.match(p) for p in pool.pairs), "gate: pair format"
    assert (len(pool.pairs), len(pool.model.routes), failing) == (100, cfg["routes"], cfg["failing"]), \
        f"gate: {pool.name} layout"
    outcome = {r["id"]: r["failed"] for r in pool.model.routes}
    assert set(pool.ids) == set(outcome), "gate: cache ids differ from scored ids"
    assert all(outcome[r] == (not m["success"]) for r, m in zip(pool.ids, pool.meta)), "gate: cache success"
    w50_ids, w50_meta, meta = pool.w50_layout
    assert w50_ids == pool.ids.tolist() and w50_meta == meta, "gate: window cache rows differ"
    if pool.name == "h21b":
        for r in pool.model.routes:
            prefix = int(r["id"][:2]) if len(r["id"]) == 7 else BASE_SEED
            assert pool.route_seed[r["id"]] == r.get("seed", BASE_SEED) == prefix, f"gate: seed of {r['id']}"
        copies = sorted((pool.route_seed[r["id"]], r["role"]) for r in pool.model.routes if pair_key(r) == FOCUS)
        assert copies == sorted((s, role) for s in SEEDS for role in ("pilot_neighbourhood", "pilot_slice")), \
            "gate: f2d-86 copies"
        assert pool.seed_routes(FOCUS, SEEDS) == pool.pair_routes([FOCUS]), "gate: all copies differ from the pair"
    return {"pairs": len(pool.pairs), "routes": len(pool.model.routes), "failing": failing}


def gate_axes(pool: Pool) -> int:
    sources, rows = pool._refit(frozenset())
    for name, axes in sources.items():
        assert axes == pool.stored_sources[name], f"gate: {pool.name} refit {name} differs from stored"
    for row, axes in rows.items():
        assert axes == pool.stored[row], f"gate: {pool.name} refit {row} differs from stored"
    return len(sources) + len(rows)


def gate_scores(pool: Pool, stored: dict) -> int:
    fixed, refit = pool.values(), pool.values(frozenset(), "refit")
    checks = 0
    for q, v in fixed.items():
        close(refit[q], v, f"{pool.name} refit vs fixed {q}")
        checks += 1
    top10, decomp = stored["top10"][pool.name], stored["decomp"]["pools"][pool.name]["rows"]
    assert pool.units == top10["units"], f"gate: {pool.name} units"
    for row in ROWS:
        for m in METRICS:
            close(fixed[f"score:{row}:{m}"], top10["rows"][row][m]["score"], f"{pool.name} {row} {m}")
            if pool.name == "h27":
                close(fixed[f"score:{row}:{m}"], stored["read"]["scores"]["rows"][row][m], f"read.json {row} {m}")
            for u in pool.units:
                close(fixed[f"unit:{row}:{m}:{u}"], decomp[row]["units"][u][m], f"{pool.name} {row} {m} {u}")
            checks += 2 + len(pool.units)
    for m in METRICS:
        close(fixed[VERDICT["V1" if m == "rank_averaged" else "V2"]],
              top10["rows"]["m23"][m]["minus_B3_behaviour"]["delta"], f"{pool.name} lead {m}")
    return checks + len(METRICS)


def gate_fixed_lopo(rows: list[list]) -> int:
    """Fixed-mode leave-one-out values equal the previous study's mode F rows, wherever both have the quantity."""
    ours = {(r[0], r[2], r[3]): r[5] for r in rows if r[1] == "fixed"}
    checks = 0
    with open(FIXED_LOPO) as handle:
        for rec in csv.DictReader(handle):
            key = (rec["pool"], rec["quantity"], rec["pair"])
            if rec["mode"] == "F" and key in ours:
                close(ours[key], float(rec["without"]), f"previous lopo {key}")
                checks += 1
    assert checks == len(ours), f"gate: {len(ours) - checks} fixed values have no previous row"
    return checks


# ---------- main ----------

def analyse(pool: Pool) -> tuple[dict, list[list]]:
    deltas, rows = lopo(pool)
    noise = noise_yardstick(pool, deltas)
    summaries = {mode: {q: summarize(pool, mode, q, deltas[mode][q], order(deltas["fixed"][q], largest=True))
                        for q in deltas[mode]} for mode in MODES}
    focus = focus_retention(deltas, noise)
    cell = {"units": pool.units, "quiet_pairs": len(noise["pairs"]), "noise": noise["max_abs_refit"],
            "summaries": summaries, "focus_retention": focus,
            "top10": {v: top10_table(deltas, noise, q) for v, q in VERDICT.items()},
            "focus_refit_m": {v: pool.values()[q] - pool.values(pool.pair_routes([FOCUS]), "refit_m")[q]
                              for v, q in VERDICT.items()}}
    labels = {v: focus[q]["label"] for v, q in VERDICT.items()}
    cell["verdict_a"] = {"labels": labels, "verdict": shared_label(labels),
                         "scope": "answers (a)" if pool.name == "h21b" else "descriptive"}
    if pool.name == "h21b":
        cell["mechanism"] = mechanism(pool)
    return cell, rows


def run() -> tuple[dict, list[list], list[list]]:
    stored = {k: json.loads(p.read_text()) for k, p in STORED.items()}
    pools = {name: Pool(name) for name in POOLS}
    result = {"label": LABEL, "gate": {"tolerance": TOL}, "pools": {}}
    lopo_rows: list[list] = []
    for name, pool in pools.items():
        result["gate"][name] = {**gate_layout(pool), "units": pool.units, "axes_equal": gate_axes(pool),
                                "score_checks": gate_scores(pool, stored)}
        cell, rows = analyse(pool)
        result["pools"][name] = cell
        lopo_rows += rows
    result["gate"]["previous_fixed_lopo_checks"] = gate_fixed_lopo(lopo_rows)
    seeds, seed_rows = seed_copies(pools["h21b"])
    result["seed_copies_h21b"] = seeds
    return result, lopo_rows, seed_rows


def write_csv(path: Path, header: list[str], rows: list[list], floats: int) -> None:
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows([*r[:-floats], *map(repr, r[-floats:])] for r in rows)


def fmt(x) -> str:
    return "n/a" if x is None else f"{x:+.3f}"


def print_summary(result: dict) -> None:
    print(LABEL)
    print("gate passed:", json.dumps(result["gate"]))
    for name, cell in result["pools"].items():
        print(f"\n== {name}: verdict (a) {json.dumps(cell['verdict_a'])}; quiet pairs {cell['quiet_pairs']}")
        for v, q in VERDICT.items():
            s = {mode: cell["summaries"][mode][q] for mode in MODES}
            f = cell["focus_retention"][q]
            print(f"{v} {q}: full {s['fixed']['full']:+.4f} noise {cell['noise'][q]:.4f} "
                  f"refit_m f2d-86 delta {cell['focus_refit_m'][v]:+.4f}")
            for mode in MODES:
                shares = " ".join(fmt(s[mode]["top"][str(k)]["share"]) for k in KS)
                print(f"  {mode:5s} f2d-86 {s[mode]['focus_delta']:+.4f} (#{s[mode]['focus_rank']}) top "
                      f"{s[mode]['top_pair']} {s[mode]['top_delta']:+.4f} shares {shares} -> {s[mode]['band']}")
            fixed_top = " ".join(fmt(s["refit"]["fixed_top_refit"][str(k)]["share"]) for k in KS)
            print(f"  refit of fixed top-3 {s['fixed']['top']['3']['pairs']}: shares {fixed_top}; "
                  f"f2d-86 r {fmt(f['r'])} {f['label']} noise={f['within_noise']}")
            for t in cell["top10"][v]:
                print(f"    {t['pair']:>7s} fixed {t['fixed']:+.4f} refit {t['refit']:+.4f} r {fmt(t['r'])} "
                      f"{t['label']}{' (noise)' if t['within_noise'] else ''}")
        if "mechanism" in cell:
            print("mechanism:", json.dumps(cell["mechanism"]))
        for q, f in cell["focus_retention"].items():
            if q.startswith("unit:") and FOCUS_UNIT in q or q.startswith("score:"):
                print(f"  f2d-86 {q}: r {fmt(f['r'])} {f['label']}")
    print("\n== seed copies of f2d-86 on h21b")
    for mode, cell in result["seed_copies_h21b"].items():
        print(mode, "verdict", cell["verdict"], json.dumps(cell["verdict_quantities"]))
        print("  m23 unit", json.dumps(cell["m23_unit"]))


def main() -> None:
    result, lopo_rows, seed_rows = run()
    (HERE / "refit.json").write_text(json.dumps(result, indent=1) + "\n")
    write_csv(HERE / "lopo.csv", ["pool", "mode", "quantity", "pair", "full", "without", "delta"], lopo_rows, 3)
    write_csv(HERE / "seeds.csv", ["mode", "quantity", "seeds", "full", "without", "drop"], seed_rows, 3)
    print_summary(result)


if __name__ == "__main__":
    main()
