"""Seed-repeat inflation on H21b and H27: pair concentration, distinct-pair scoring and single-seed-per-pair subsets
(protocol.md, committed first). Post hoc, exploratory, descriptive: rescores of stored axes, nothing is refit.

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/seed-repeat-inflation/run.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for folder in ("rescore-final", "chance-floor"):
    sys.path.insert(0, str(REPO / "results/h21" / folder))
from chance import method_free_floor  # noqa: E402
from score_views import (Model, Pool, build_pool, contrast, first_distinct, jaccard, load_model,  # noqa: E402
                         membership, pair_key, pooled_row, read_axes, run_unit_scores, unit_sets, units_rule)

_spec = importlib.util.spec_from_file_location("floor_ratio_ci_run", REPO / "results/h21/floor-ratio-ci/run.py")
floor_ratio_ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(floor_ratio_ci)

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/seed-repeat-inflation/protocol.md"
DRAWS, SEED, FLOOR_DRAWS = 2000, 0, 2000
SUBSET_DRAWS, CONTROL_PAIRS = 200, 33
TOL = 1e-9
ROWS = ("m23", "m40", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
RIVALS = ("B3_behaviour", "B3_infraction")
STEMS = {"m23": "m23", "m40": "m40", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
         "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
H21B_REFIT = ("query-mean", "img-mean-allseq")
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b",
             "axes": {row: (REPO / "results/h21/top10-secondary" if row in H21B_REFIT else
                            REPO / "results/h21/h21b/axes") / f"{STEMS[row]}.json" for row in ROWS}},
    "h27": {"res": REPO / "results/h27", "axes": {row: REPO / "results/h27/axes" / f"{STEMS[row]}.json" for row in ROWS}},
}
SEED_SUFFIX = re.compile(r"-s\d+$")
BAND_TEXT = {"most": "seed repeats carry most of it", "part": "seed repeats carry part of it",
             "not": "seed repeats do not carry it"}


def pair_of(route: dict) -> str:
    return SEED_SUFFIX.sub("", route["base_id"])


KEYS = {"route": lambda r: r["id"], "pair": pair_of, "scenario": lambda r: f"{pair_of(r)}|{r['role']}"}


def ordered_items(routes: list[dict], key) -> list[str]:
    """Items in order of first appearance; with the route key this is the scorer's own column order."""
    return list(dict.fromkeys(key(r) for r in routes))


def item_weights(model: Model, key, route_weights: np.ndarray) -> tuple[list[str], np.ndarray]:
    """Each item's per-draw weight, read from its routes; all routes of one item share their pair's weight."""
    items = ordered_items(model.routes, key)
    column = {}
    for i, route in enumerate(model.routes):
        column.setdefault(key(route), i)
    weights = route_weights[:, [column[k] for k in items]]
    position = {k: j for j, k in enumerate(items)}
    rebuilt = weights[:, [position[key(r)] for r in model.routes]]
    assert np.array_equal(rebuilt, route_weights), "an item spans routes with different bootstrap weights"
    return items, weights


def collapse_axes(run: list[list[str]], model: Model, key) -> list[frozenset]:
    """Stored axes in order, routes outside the pool dropped, each mapped to its items; then the first 10 distinct."""
    keyed = {r["id"]: key(r) for r in model.routes}
    return first_distinct([frozenset(keyed[r] for r in axis if r in keyed) for axis in run])


def collapse_units(model: Model, key, units: list[str]) -> list[frozenset]:
    """An item fails a unit when any of its routes is a failing slice route of that unit."""
    keyed = {r["id"]: key(r) for r in model.routes}
    return [frozenset(keyed[r] for r in model.failing_slice(u)) for u in units]


def row_draws(axes: list[frozenset], gaps: list[frozenset], items: list[str], weights: np.ndarray) -> np.ndarray:
    """Rank-averaged best match, fixed mean over units, for every draw (the row of `weights`)."""
    index = {k: i for i, k in enumerate(items)}
    return run_unit_scores(membership(axes, index), membership(gaps, index), weights)["rank_averaged"].mean(axis=0)


def failing_gaps(model: Model, key, gaps: list[frozenset]) -> tuple[list[str], np.ndarray]:
    """The floor's pool: items with at least one failing route of either role, as (units, items) membership."""
    failing = ordered_items([r for r in model.routes if r["failed"]], key)
    return failing, membership(gaps, {k: i for i, k in enumerate(failing)})


def floor_draws(gap_matrix: np.ndarray, failing_weights: np.ndarray) -> tuple[dict, np.ndarray]:
    """Null 2 on the full pool (draw 0) and floor-ratio-ci's weighted floor in each bootstrap draw."""
    point = method_free_floor(gap_matrix, FLOOR_DRAWS, SEED)
    rest = [floor_ratio_ci.weighted_floor(gap_matrix, failing_weights[b], np.random.default_rng((1, b)))
            for b in range(1, failing_weights.shape[0])]
    return point, np.array([point["best_size_mean"], *rest])


def summary(values: np.ndarray) -> dict:
    return floor_ratio_ci.summary(values)


def load(name: str) -> tuple[Model, list[str], dict]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    assert all(pair_of(r) == pair_key(r) for r in model.routes), "base_id and pair disagree on the pair key"
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    runs = {row: read_axes(path)[0] for row, path in POOLS[name]["axes"].items()}
    return model, units, runs


def score_pool(model: Model, units: list[str], runs: dict, key, route_weights: np.ndarray) -> dict:
    """Scores, floors and ratios (draw 0 = full pool) under one collapse key."""
    items, weights = item_weights(model, key, route_weights)
    gaps = collapse_units(model, key, units)
    scores = {row: row_draws(collapse_axes(run, model, key), gaps, items, weights) for row, run in runs.items()}
    failing, gap_matrix = failing_gaps(model, key, gaps)
    failing_weights = weights[:, [items.index(k) for k in failing]]
    point, floors = floor_draws(gap_matrix, failing_weights)
    ratios = {row: s / floors for row, s in scores.items()}
    return {"items": items, "failing": failing, "gaps": gaps, "scores": scores, "floors": floors,
            "floor_point": point, "ratios": ratios}


def describe_scored(scored: dict, units: list[str]) -> dict:
    s, r = scored["scores"], scored["ratios"]
    point = scored["floor_point"]
    return {
        "items": len(scored["items"]), "failing_items": len(scored["failing"]),
        "unit_items": dict(zip(units, map(len, scored["gaps"]))),
        "floor": {"best_size": point["best_size"], "best_size_mean": point["best_size_mean"],
                  "mean_by_size": point["mean_by_size"], "bootstrap": summary(scored["floors"])},
        "rows": {row: {"score": float(s[row][0]), "ratio": summary(r[row])} for row in s},
        "m23_minus": {rival: {"score": contrast(s["m23"], s[rival]), "ratio": contrast(r["m23"], r[rival])}
                      for rival in RIVALS},
    }


# ---------- (a) concentration ----------

def concentration(routes: frozenset, info: dict[str, dict]) -> dict:
    """Pairs, pair fraction, largest single-pair share and seed multiplicity of a set of routes."""
    if not routes:
        return {"routes": 0}
    per_pair = Counter(info[r]["pair"] for r in routes)
    seeds = defaultdict(set)
    for r in routes:
        seeds[info[r]["pair"]].add(info[r]["seed_label"])
    top_pair, top_count = max(sorted(per_pair.items()), key=lambda kv: kv[1])
    multiplicity = [len(s) for s in seeds.values()]
    return {"routes": len(routes), "pairs": len(per_pair), "pair_fraction": len(per_pair) / len(routes),
            "max_pair": top_pair, "max_pair_routes": top_count, "max_pair_share": top_count / len(routes),
            "mean_seeds_per_pair": float(np.mean(multiplicity)),
            "pairs_multi_seed": sum(m >= 2 for m in multiplicity)}


def random_reference(model: Model, sizes: set[int]) -> dict[int, dict]:
    """Expected pairs and largest single-pair count of `size` failing routes drawn at random (2,000 draws each)."""
    codes = np.unique([pair_of(r) for r in model.routes if r["failed"]], return_inverse=True)[1]
    rng = np.random.default_rng(SEED)
    out = {}
    for size in sorted(sizes):
        pairs, top = np.empty(DRAWS), np.empty(DRAWS)
        for d in range(DRAWS):
            counts = np.bincount(codes[rng.permutation(codes.size)[:size]])
            pairs[d], top[d] = np.count_nonzero(counts), counts.max()
        out[size] = {"pairs": float(pairs.mean()), "max_pair_routes": float(top.mean())}
    return out


def best_axis(distinct: list[frozenset], gap: frozenset) -> tuple[int | None, frozenset]:
    """The unit's best axis among the first 10 distinct (ties: the earlier one); None when nothing overlaps."""
    scores = [jaccard(axis, gap) for axis in distinct]
    top = max(scores, default=0.0)
    if top == 0:
        return None, frozenset()
    rank = scores.index(top) + 1
    return rank, distinct[rank - 1]


def diagnostics(model: Model, units: list[str], runs: dict) -> dict:
    info = {r["id"]: {"pair": pair_of(r), "seed_label": r["base_id"]} for r in model.routes}
    distinct = {row: collapse_axes(run, model, KEYS["route"]) for row, run in runs.items()}
    reference = random_reference(model, {len(a) for axes in distinct.values() for a in axes if a})
    out = {"units": {}, "rows": {}}
    for unit in units:
        gap = model.failing_slice(unit)
        cell = {"failing_slice": concentration(gap, info), "rows": {}}
        for row, axes in distinct.items():
            rank, axis = best_axis(axes, gap)
            cell["rows"][row] = {"best_rank": rank, "jaccard": jaccard(axis, gap), "axis": concentration(axis, info),
                                 "overlap": concentration(axis & gap, info),
                                 "random_reference": reference.get(len(axis))}
        out["units"][unit] = cell
    for row, axes in distinct.items():
        per_axis = [concentration(a, info) for a in axes]
        sized = [c for c in per_axis if c["routes"]]
        routes = sum(c["routes"] for c in sized)
        expected_pairs = sum(reference[c["routes"]]["pairs"] for c in sized)
        expected_top = sum(reference[c["routes"]]["max_pair_routes"] for c in sized)
        out["rows"][row] = {
            "axes": per_axis, "routes": routes,
            "pair_fraction": sum(c["pairs"] for c in sized) / routes,
            "max_pair_share": sum(c["max_pair_routes"] for c in sized) / routes,
            "pairs_multi_seed": sum(c["pairs_multi_seed"] for c in sized),
            "random_pair_fraction": expected_pairs / routes, "random_max_pair_share": expected_top / routes}
    return out


# ---------- (c) single-seed-per-pair subsets ----------

def subset_plans(model: Model) -> tuple[list[list[dict]], list[list[dict]]]:
    """200 single-seed subsets (one seed label per pair, uniform), then 200 controls of 33 whole pairs."""
    rng = np.random.default_rng(SEED)
    labels = defaultdict(set)
    for r in model.routes:
        labels[pair_of(r)].add(r["base_id"])
    pairs = sorted(labels)
    single = []
    for _ in range(SUBSET_DRAWS):
        chosen = {p: sorted(labels[p])[rng.integers(len(labels[p]))] for p in pairs}
        single.append([r for r in model.routes if r["base_id"] == chosen[pair_of(r)]])
    control = []
    for _ in range(SUBSET_DRAWS):
        keep = {pairs[i] for i in rng.choice(len(pairs), CONTROL_PAIRS, replace=False)}
        control.append([r for r in model.routes if pair_of(r) in keep])
    return single, control


def score_subset(routes: list[dict], units: list[str], runs: dict) -> dict:
    """Route-level scorer on a subset taken as the pool; units fixed, each restricted to the subset."""
    sub = Model("subset", routes)
    key = KEYS["route"]
    items = [r["id"] for r in routes]
    gaps = collapse_units(sub, key, units)
    ones = np.ones((1, len(items)))
    scores = {row: float(row_draws(collapse_axes(run, sub, key), gaps, items, ones)[0]) for row, run in runs.items()}
    failing, gap_matrix = failing_gaps(sub, key, gaps)
    floor = method_free_floor(gap_matrix, FLOOR_DRAWS, SEED)["best_size_mean"]
    return {"routes": len(routes), "pairs": len({pair_of(r) for r in routes}), "failing": len(failing),
            "units_with_failing": sum(bool(g) for g in gaps), "floor": floor,
            "ratios": {row: s / floor for row, s in scores.items()}}


def subset_summary(draws: list[dict]) -> dict:
    def spread(values):
        return {"median": float(np.median(values)), "p2.5": float(np.percentile(values, 2.5)),
                "p97.5": float(np.percentile(values, 97.5))}
    ratios = {row: np.array([d["ratios"][row] for d in draws]) for row in ROWS}
    return {"routes_median": float(np.median([d["routes"] for d in draws])),
            "failing_median": float(np.median([d["failing"] for d in draws])),
            "floor": spread([d["floor"] for d in draws]),
            "ratios": {row: spread(v) for row, v in ratios.items()},
            "m23_lead": {rival: {**spread(ratios["m23"] - ratios[rival]),
                                 "share_m23_above": float(np.mean(ratios["m23"] > ratios[rival]))}
                         for rival in RIVALS}}


def single_seed_check(model: Model, units: list[str], runs: dict) -> dict:
    single, control = subset_plans(model)
    scored = {name: [score_subset(s, units, runs) for s in plans]
              for name, plans in (("single_seed", single), ("control_33_pairs", control))}
    assert all(d["routes"] == len({(pair_of(r), r["role"]) for r in s}) for d, s in zip(scored["single_seed"], single))
    return {name: {"summary": subset_summary(d), "draws": d} for name, d in scored.items()}


# ---------- gate and reading ----------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def gate(name: str, model: Model, units: list[str], runs: dict, route: dict, weights: np.ndarray) -> dict:
    """Protocol gates 1-3 (route level through the collapse path equals the record) plus floor-ratio-ci's intervals."""
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())[name]
    assert units == top10["units"], (name, units)
    pool = Pool({"p": model}, {"p": weights}, len({pair_of(r) for r in model.routes}))
    direct = {row: pooled_row(pool, {"p": POOLS[name]["axes"][row]}, {"p": units})["rank_averaged"] for row in ROWS}
    for row in ROWS:
        assert np.allclose(route["scores"][row], direct[row], rtol=0, atol=TOL), (name, "collapse path", row)
        assert close(route["scores"][row][0], top10["rows"][row]["rank_averaged"]["score"]), (name, row)
    assert close(route["floors"][0], top10["floor"]["rank_averaged"]["best_size_mean"]), (name, "floor")
    recorded = top10["rows"]["m23"]["rank_averaged"]["minus_B3_behaviour"]
    mine = contrast(route["scores"]["m23"], route["scores"]["B3_behaviour"])
    assert close(mine["delta"], recorded["delta"]) and all(map(close, mine["interval"], recorded["interval"])), name
    if name == "h27":
        read = json.loads((REPO / "results/h27/read.json").read_text())
        assert units == read["primary_units"]
        assert close(route["floors"][0], read["floor"]["best_size_mean"])
        for row in ROWS:
            assert close(route["scores"][row][0], read["scores"]["rows"][row]["rank_averaged"]), ("read.json", row)
    ci = json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())[name]
    floor_ci = summary(route["floors"])
    assert all(close(floor_ci[k], ci["floor"][k]) for k in ("point", "median")), (name, "floor-ratio-ci floor")
    assert all(map(close, floor_ci["interval"], ci["floor"]["interval"])), (name, "floor-ratio-ci floor interval")
    for row, recorded_ratio in ci["ratios"].items():
        mine_ratio = summary(route["ratios"][row])
        assert close(mine_ratio["point"], recorded_ratio["point"]) and close(mine_ratio["median"], recorded_ratio["median"])
        assert all(map(close, mine_ratio["interval"], recorded_ratio["interval"])), (name, "floor-ratio-ci", row)
    return {"passed": True, "rows": list(ROWS), "floor": route["floors"][0],
            "floor_ratio_ci_rows": sorted(ci["ratios"])}


def band(share: float) -> str:
    return "most" if share >= 0.5 else "part" if share >= 0.25 else "not"


def ground(change: float, step: float) -> str:
    return "much" if change >= 2 * step else "some" if change >= step else "little_or_none"


def point_ratio(pool: dict, key: str, row: str) -> float:
    return float(pool[key]["ratios"][row][0])


def reading(scored: dict, subsets: dict) -> dict:
    """The protocol's locked rule, on points."""
    h21b, h27 = scored["h21b"], scored["h27"]

    def lead(key, rival):
        return point_ratio(h21b, key, "m23") - point_ratio(h21b, key, rival)

    def drop(key):
        return point_ratio(h21b, key, "m23") - point_ratio(h27, key, "m23")

    out = {"lead_route": lead("route", "B3_behaviour"), "drop_route": drop("route")}
    step = out["lead_route"] / 4
    for key in ("pair", "scenario"):
        s_lead = 1 - lead(key, "B3_behaviour") / out["lead_route"]
        s_drop = 1 - drop(key) / out["drop_route"]
        change_inf = lead("route", "B3_infraction") - lead(key, "B3_infraction")
        out[key] = {"lead": lead(key, "B3_behaviour"), "s_lead": s_lead, "lead_band": band(s_lead),
                    "drop": drop(key), "s_drop": s_drop, "drop_band": band(s_drop),
                    "lead_infraction": lead(key, "B3_infraction"), "infraction_change": change_inf,
                    "infraction_ground": ground(change_inf, step)}
    control = subsets["control_33_pairs"]["summary"]["m23_lead"]["B3_behaviour"]["median"]
    single = subsets["single_seed"]["summary"]["m23_lead"]["B3_behaviour"]["median"]
    s_c = 1 - single / control if control > 0 else None
    out["single_seed"] = {"median_lead": single, "control_median_lead": control, "s_c": s_c,
                          "band": band(s_c) if s_c is not None else "not_readable"}
    lead_band = out["pair"]["lead_band"]
    agree = lead_band == out["scenario"]["lead_band"]
    if s_c is None:
        consistent = False
    elif lead_band == "most":
        consistent = s_c >= 0.25
    elif lead_band == "not":
        consistent = s_c < 0.5
    else:
        consistent = True
    out["lead_clear"] = agree and consistent
    out["drop_clear"] = out["pair"]["drop_band"] == out["scenario"]["drop_band"]
    out["lead_reading"] = BAND_TEXT[lead_band] if out["lead_clear"] else "no clear finding"
    out["drop_reading"] = BAND_TEXT[out["pair"]["drop_band"]] if out["drop_clear"] else "no clear finding"
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "seed-repeat.json")
    args = parser.parse_args()
    scored, out = {}, {"label": LABEL, "draws": DRAWS, "seed": SEED, "floor_draws": FLOOR_DRAWS, "pools": {}}
    for name in POOLS:
        model, units, runs = load(name)
        weights = build_pool({name: model}, DRAWS, SEED).weights[name]
        scored[name] = {key: score_pool(model, units, runs, fn, weights) for key, fn in KEYS.items()}
        gate_result = gate(name, model, units, runs, scored[name]["route"], weights)
        print(name, "gate passed", flush=True)
        out["pools"][name] = {"routes": len(model.routes), "failing": int(sum(r["failed"] for r in model.routes)),
                              "units": units, "gate": gate_result,
                              "scoring": {key: describe_scored(s, units) for key, s in scored[name].items()},
                              "concentration": diagnostics(model, units, runs)}
        if name == "h21b":
            subsets = single_seed_check(model, units, runs)
            print("subsets done", flush=True)
    out["drop_h21b_minus_h27"] = {key: {row: summary(scored["h21b"][key]["ratios"][row] - scored["h27"][key]["ratios"][row])
                                        for row in ROWS} for key in KEYS}
    out["single_seed_check"] = subsets
    out["reading"] = reading(scored, subsets)
    args.output.write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out["reading"], indent=1))


if __name__ == "__main__":
    main()
