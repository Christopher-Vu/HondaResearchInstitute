"""Metric, unit-weighting and unit-admission sensitivity on H21b and H27 (protocol.md, committed first).

Post hoc, exploratory, rescores only: stored axes, no refit, VARIANTS.md unchanged. It changes no locked reading.
The grid is 6 admissions x 3 weightings x 8 metrics per pool; the prereg cell is A0 / W0 / J-RA10. Nothing is
written unless the reproduction gate passes.

    PYTHONPATH=src python results/h21/metric-admission-sensitivity/run.py
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from score_views import (admits, build_pool, contrast, first_distinct, load_model, membership,  # noqa: E402
                         pair_key, pooled_row, read_axes, type_counts, unit_sets, units_rule)
from chance import floor_sizes  # noqa: E402

LABEL = "post hoc, exploratory, rescores only; protocol results/h21/metric-admission-sensitivity/protocol.md"
DRAWS, SEED, BUDGET, TOL = 2000, 0, 10, 1e-9
RIVAL, DROP_REFERENCE = "B3_behaviour", "B3_infraction"
ROWS = ("m23", "m40", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
STEMS = {"m23": "m23", "m40": "m40", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
         "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
CEILING = "F2D_Wall"
NINE = ("F2D_Animals", "F2D_BadParking", "F2D_ConstructionPedestrian", "F2D_ConstructionPermutations",
        "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad", "F2D_RightConstruction", "F2D_Wall")
PAIR_THRESHOLDS = {"A1": 4, "A2": 6, "A3": 8, "A4": 10}
ADMISSIONS = ("A0", "A1", "A2", "A3", "A4", "A5")
WEIGHTINGS = ("W0", "W1", "W2")
HORIZONS = ("RA10", "RA5", "T5", "T10")
METRICS = tuple(f"{s}-{h}" for s in ("J", "D") for h in HORIZONS)
PREREG = ("A0", "W0", "J-RA10")
SLICES = {"a": [(a, "W0", "J-RA10") for a in ADMISSIONS[1:]],
          "b": [("A0", w, "J-RA10") for w in WEIGHTINGS[1:]],
          "c": [("A0", "W0", m) for m in METRICS if m != "J-RA10"]}
POOLS = {
    "h21b": {"dir": REPO / "results/h21/h21b",
             "axes": {r: (REPO / "results/h21/top10-secondary" if r in ("query-mean", "img-mean-allseq")
                          else REPO / "results/h21/h21b/axes") / f"{STEMS[r]}.json" for r in ROWS}},
    "h27": {"dir": REPO / "results/h27", "axes": {r: REPO / "results/h27/axes" / f"{STEMS[r]}.json" for r in ROWS}},
}


def cell_key(cell: tuple[str, str, str]) -> str:
    return "/".join(cell)


# --- admission -------------------------------------------------------------------------------------------------

def ratio_test(fail_slice: int, n_slice: int, fail_twin: int, n_twin: int) -> bool:
    return n_twin > 0 and 2 * fail_slice * n_twin >= 3 * fail_twin * n_slice


def failing_pairs(model) -> dict[str, dict[str, str]]:
    """gap -> {pair: one failing slice route of that pair}; every route of a pair carries the pair's draw weight."""
    out: dict[str, dict[str, str]] = {}
    for route in model.routes:
        if route["failed"] and route["role"] == "pilot_slice":
            for gap in route["practice_gaps"]:
                out.setdefault(gap, {}).setdefault(pair_key(route), route["id"])
    return out


def admission_sets(counts: dict[str, list[int]], pairs: dict[str, dict]) -> dict[str, list[str]]:
    sets = {"A0": sorted(g for g, c in counts.items() if admits(*c) and g != CEILING)}
    for code, threshold in PAIR_THRESHOLDS.items():
        sets[code] = sorted(g for g, c in counts.items()
                            if len(pairs.get(g, {})) >= threshold and ratio_test(*c) and g != CEILING)
    sets["A5"] = list(NINE)
    return sets


# --- per-unit similarity curves ------------------------------------------------------------------------------

def best_curves(inter: np.ndarray, axis_size: np.ndarray, unit_size: np.ndarray) -> dict[str, np.ndarray]:
    """(axes, units, draws) intersections -> running best Jaccard and Dice over the first k axes, padded to BUDGET.
    axis_size broadcasts as (axes, 1, draws), unit_size as (1, units, draws); a 0 denominator gives 0."""
    total = axis_size + unit_size
    union = total - inter
    sims = {"J": np.divide(inter, union, out=np.zeros_like(inter), where=union > 0),
            "D": np.divide(2 * inter, total, out=np.zeros_like(inter), where=total > 0)}
    curves = {}
    for name, sim in sims.items():
        running = np.maximum.accumulate(sim, axis=0)
        curves[name] = np.concatenate([running, np.repeat(running[-1:], BUDGET - len(running), axis=0)])
    return curves


def horizon_scores(curve: np.ndarray) -> dict[str, np.ndarray]:
    """curve (BUDGET, units, draws) of b_1..b_10 -> per-unit score under each horizon, (units, draws)."""
    return {"RA10": curve[:10].mean(axis=0), "RA5": curve[:5].mean(axis=0), "T5": curve[4], "T10": curve[9]}


def unit_scores(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray) -> dict[str, np.ndarray]:
    """Per metric, (units, draws) scores of a row whose first-distinct axes are `axes` (axes, routes)."""
    if len(axes) == 0:
        zero = np.zeros((len(gaps), weights.shape[0]))
        return dict.fromkeys(METRICS, zero)
    a, g = axes.astype(float), gaps.astype(float)
    inter = np.einsum("ar,gr,dr->agd", a, g, weights, optimize=True)
    curves = best_curves(inter, (a @ weights.T)[:, None, :], (g @ weights.T)[None])
    return {f"{s}-{h}": score for s, curve in curves.items() for h, score in horizon_scores(curve).items()}


def unit_weights(gaps: np.ndarray, reps: np.ndarray, weights: np.ndarray) -> dict[str, np.ndarray]:
    """(units, draws) weights: W0 equal, W1 draw-weighted failing routes, W2 draw-weighted failing pairs."""
    return {"W0": np.ones((len(gaps), weights.shape[0])), "W1": gaps.astype(float) @ weights.T,
            "W2": reps.astype(float) @ weights.T}


def aggregate(scores: np.ndarray, weights: np.ndarray) -> np.ndarray:
    num, den = (scores * weights).sum(axis=0), weights.sum(axis=0)
    return np.divide(num, den, out=np.zeros_like(num), where=den > 0)


# --- floor ---------------------------------------------------------------------------------------------------

def floor_unit_scores(failing_gaps: np.ndarray) -> dict[int, dict[str, np.ndarray]]:
    """chance.py null 2 with its random stream: per drawable size, per metric, (units, DRAWS) scores of 10 disjoint
    random axes of s failing routes."""
    n = failing_gaps.shape[1]
    g = failing_gaps.astype(float)
    unit_size = g.sum(axis=1)[None, :, None]
    out = {}
    for size in floor_sizes(n)[0]:
        rng = np.random.default_rng(SEED)
        perms = np.stack([rng.permutation(n)[:BUDGET * size] for _ in range(DRAWS)])
        inter = g[:, perms].reshape(len(g), DRAWS, BUDGET, size).sum(axis=-1).transpose(2, 0, 1)
        curves = best_curves(inter, np.full((BUDGET, 1, DRAWS), float(size)), unit_size)
        out[size] = {f"{s}-{h}": score for s, curve in curves.items() for h, score in horizon_scores(curve).items()}
    return out


def floor_for(by_size: dict[int, dict[str, np.ndarray]], metric: str, idx: list[int], w_full: np.ndarray) -> dict:
    """Best-size floor of one cell; unit weights are the full pool's (draw 0)."""
    means, upper = {}, {}
    for size, scores in by_size.items():
        x = aggregate(scores[metric][idx], np.repeat(w_full[idx, None], DRAWS, axis=1))
        means[size], upper[size] = float(x.mean()), float(np.percentile(x, 97.5))
    best = max(means, key=means.get)
    return {"best_size": best, "best_size_mean": means[best], "p97.5_at_best_size": upper[best],
            "mean_by_size": means}


# --- one pool --------------------------------------------------------------------------------------------------

def load_pool(name: str) -> dict:
    spec = POOLS[name]
    model = load_model(name, spec["dir"] / "manifest.json", spec["dir"] / "routes.jsonl", None)
    counts, pairs = type_counts(model), failing_pairs(model)
    types = sorted(counts)
    index = {r: i for i, r in enumerate(model.ids)}
    failing_index = {r["id"]: i for i, r in enumerate(r for r in model.routes if r["failed"])}
    gap_sets = [model.failing_slice(g) for g in types]
    gaps = membership(gap_sets, index)
    reps = membership([frozenset(pairs.get(g, {}).values()) for g in types], index)
    pool = build_pool({name: model}, DRAWS, SEED)
    weights = pool.weights[name]
    rows = {}
    for row, path in spec["axes"].items():
        (run,) = read_axes(path)
        axes = membership(first_distinct([frozenset(r for r in axis if r in index) for axis in run]), index)
        rows[row] = unit_scores(axes, gaps, weights)
    return {"name": name, "model": model, "types": types, "counts": counts, "pairs": pairs,
            "admission": admission_sets(counts, pairs), "weights": weights, "rows": rows,
            "unit_weights": unit_weights(gaps, reps, weights),
            "floor_scores": floor_unit_scores(membership(gap_sets, failing_index)),
            "pair_list": sorted({pair_key(r) for r in model.routes})}


def separated(interval: list[float]) -> int:
    return 1 if interval[0] > 0 else -1 if interval[1] < 0 else 0


def with_sep(c: dict) -> dict:
    return {**c, "separated": separated(c["interval"])}


def row_draws(data: dict, cell: tuple[str, str, str]) -> dict[str, np.ndarray] | None:
    admission, weighting, metric = cell
    units = data["admission"][admission]
    if not units:
        return None
    idx = [data["types"].index(u) for u in units]
    w = data["unit_weights"][weighting][idx]
    return {row: aggregate(scores[metric][idx], w) for row, scores in data["rows"].items()}


def score_cell(data: dict, cell: tuple[str, str, str]) -> tuple[dict | None, dict | None]:
    """Report cell and the per-draw arrays (kept for cross-pool contrasts), or (None, None) when no unit."""
    arrays = row_draws(data, cell)
    if arrays is None:
        return None, None
    admission, weighting, metric = cell
    units = data["admission"][admission]
    idx = [data["types"].index(u) for u in units]
    floor = floor_for(data["floor_scores"], metric, idx, data["unit_weights"][weighting][:, 0])
    rows = {}
    for row in ROWS:
        score = float(arrays[row][0])
        rows[row] = {"score": score, "ratio": score / floor["best_size_mean"]}
        if row != RIVAL:
            rows[row]["minus_" + RIVAL] = with_sep(contrast(arrays[row], arrays[RIVAL]))
    pairs = [{"a": a, "b": b, **with_sep(contrast(arrays[a], arrays[b]))} for a, b in itertools.combinations(ROWS, 2)]
    return ({"units": units, "n_units": len(units), "floor": floor, "rows": rows, "pairs": pairs,
             "point_order": sorted(ROWS, key=lambda r: -rows[r]["score"])}, arrays)


def drop(cells: dict[str, dict], arrays: dict[str, dict]) -> dict:
    """H21b minus H27, paired by draw (both pools hold the same sorted pairs)."""
    a, b = arrays["h21b"], arrays["h27"]
    return {"ratio_drop": {r: cells["h21b"]["rows"][r]["ratio"] - cells["h27"]["rows"][r]["ratio"] for r in ROWS},
            "m23_score_drop": contrast(a["m23"], b["m23"]),
            "m23_drop_beyond_" + DROP_REFERENCE: contrast(a["m23"] - a[DROP_REFERENCE], b["m23"] - b[DROP_REFERENCE])}


# --- decision rule ---------------------------------------------------------------------------------------------

def conclusions(pool_cell: dict) -> dict:
    above = sorted(r for r, c in pool_cell["rows"].items()
                   if r != RIVAL and c["minus_" + RIVAL]["separated"] == 1)
    below = sorted(r for r, c in pool_cell["rows"].items()
                   if r != RIVAL and c["minus_" + RIVAL]["separated"] == -1)
    order = sorted((p["a"], p["b"]) if p["separated"] == 1 else (p["b"], p["a"])
                   for p in pool_cell["pairs"] if p["separated"])
    return {"C1": above, "below_rival": below, "C2": [list(p) for p in order]}


def drop_signs(d: dict) -> list[int]:
    return [int(np.sign(d["ratio_drop"]["m23"])), int(np.sign(d["m23_drop_beyond_" + DROP_REFERENCE]["delta"]))]


def compare(pre: dict, cell: dict) -> dict:
    """Change and reversal of one cell against the prereg cell (protocol, "Locked decision rule")."""
    changes, reversals = [], []
    for pool in ("h21b", "h27"):
        if cell[pool] is None:
            continue
        p, c = conclusions(pre[pool]), conclusions(cell[pool])
        if p["C1"] != c["C1"]:
            changes.append(f"{pool} C1")
        if p["C2"] != c["C2"]:
            changes.append(f"{pool} C2")
        pre_pairs = {tuple(x) for x in p["C2"]}
        reversals += [f"{pool} {b} above {a}" for b, a in map(tuple, c["C2"]) if (a, b) in pre_pairs]
        reversals += [f"{pool} {r} below {RIVAL}" for r in c["below_rival"] if r in p["C1"]]
    if cell["drop"] is not None and drop_signs(cell["drop"]) != drop_signs(pre["drop"]):
        changes.append("C3")
    return {"defined": any(cell[p] is not None for p in ("h21b", "h27")), "changes": changes, "reversals": reversals}


def factor_verdict(comparisons: list[dict]) -> str:
    defined = [c for c in comparisons if c["defined"]]
    if not defined:
        return "untestable"
    changed = sum(bool(c["changes"]) for c in defined)
    if any(c["reversals"] for c in defined) or 2 * changed >= len(defined):
        return "sensitive"
    return "robust" if changed == 0 else "mixed"


def overall_verdict(verdicts: dict[str, str]) -> str:
    if "sensitive" in verdicts.values():
        return "metric/admission sensitive"
    if all(v == "robust" for v in verdicts.values()):
        return "robust"
    return "no clear verdict"


def decide(cells: dict[str, dict]) -> dict:
    pre = cells[cell_key(PREREG)]
    per_factor = {f: {cell_key(c): compare(pre, cells[cell_key(c)]) for c in cs} for f, cs in SLICES.items()}
    verdicts = {f: factor_verdict(list(comps.values())) for f, comps in per_factor.items()}
    drop_cells = [k for comps in per_factor.values() for k in comps if cells[k]["drop"] is not None]
    drop_changed = [k for k in drop_cells if drop_signs(cells[k]["drop"]) != drop_signs(pre["drop"])]
    return {"prereg_conclusions": {p: conclusions(pre[p]) for p in ("h21b", "h27")},
            "prereg_drop_signs": drop_signs(pre["drop"]), "slices": per_factor, "factor_verdicts": verdicts,
            "overall": overall_verdict(verdicts),
            "drop": {"verdict": "drop sensitive" if drop_changed else "drop robust", "cells_checked": drop_cells,
                     "cells_changed": drop_changed}}


def full_grid(cells: dict[str, dict]) -> dict:
    """Descriptive: share of defined cells keeping each prereg conclusion. Enters no verdict."""
    pre = cells[cell_key(PREREG)]
    out = {}
    for pool in ("h21b", "h27"):
        defined = [conclusions(c[pool]) for c in cells.values() if c[pool] is not None]
        p = conclusions(pre[pool])
        out[pool] = {"defined_cells": len(defined),
                     "C1_kept": {r: sum(r in d["C1"] for d in defined) / len(defined) for r in p["C1"]},
                     "C2_kept": {f"{a} > {b}": sum([a, b] in d["C2"] for d in defined) / len(defined)
                                 for a, b in p["C2"]},
                     "C1_equal": sum(d["C1"] == p["C1"] for d in defined) / len(defined),
                     "C2_equal": sum(d["C2"] == p["C2"] for d in defined) / len(defined)}
    out["cells_with_reversal"] = {k: r for k, c in cells.items() if (r := compare(pre, c)["reversals"])}
    both = [c["drop"] for c in cells.values() if c["drop"] is not None]
    signs = drop_signs(pre["drop"])
    out["drop"] = {"cells": len(both),
                   "ratio_drop_sign_kept": sum(drop_signs(d)[0] == signs[0] for d in both) / len(both),
                   "beyond_sign_kept": sum(drop_signs(d)[1] == signs[1] for d in both) / len(both),
                   "beyond_interval_above_0": sum(
                       d["m23_drop_beyond_" + DROP_REFERENCE]["interval"][0] > 0 for d in both) / len(both)}
    return out


# --- reproduction gate -----------------------------------------------------------------------------------------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def same_contrast(mine: dict, recorded: dict) -> bool:
    return close(mine["delta"], recorded["delta"]) and all(map(close, mine["interval"], recorded["interval"]))


def gate_against_top10(name: str, cells: dict[str, dict], recorded: dict) -> None:
    for metric, stored in (("J-RA10", "rank_averaged"), ("J-T10", "top10")):
        cell = cells[cell_key(("A0", "W0", metric))][name]
        assert cell["units"] == recorded["units"], (name, "units")
        assert cell["floor"]["best_size"] == recorded["floor"][stored]["best_size"], (name, metric, "floor size")
        assert close(cell["floor"]["best_size_mean"], recorded["floor"][stored]["best_size_mean"]), (name, metric)
        for row in ROWS:
            assert close(cell["rows"][row]["score"], recorded["rows"][row][stored]["score"]), (name, metric, row)
            if row != RIVAL:
                assert same_contrast(cell["rows"][row]["minus_" + RIVAL],
                                     recorded["rows"][row][stored]["minus_" + RIVAL]), (name, metric, row, "rival")
        stored_pairs = {(p["a"], p["b"]): p[stored] for p in recorded["pairs"]}
        for p in cell["pairs"]:
            assert same_contrast(p, stored_pairs[(p["a"], p["b"])]), (name, metric, p["a"], p["b"])


def gate_scores(name: str, cells: dict[str, dict], stored_rows: dict, rows: tuple[str, ...]) -> None:
    for metric, stored in (("J-RA10", "rank_averaged"), ("J-T10", "top10")):
        cell = cells[cell_key(("A0", "W0", metric))][name]
        for row in rows:
            assert close(cell["rows"][row]["score"], stored_rows[row][stored]), (name, metric, row)


def gate_shared_scorer(data: dict, arrays: dict[str, dict]) -> None:
    """A0 / W0 per-draw arrays equal score_views.pooled_row on every draw."""
    name, units = data["name"], data["admission"]["A0"]
    pool = build_pool({name: data["model"]}, DRAWS, SEED)
    for row, path in POOLS[name]["axes"].items():
        shared = pooled_row(pool, {name: path}, {name: units})
        for metric, stored in (("J-RA10", "rank_averaged"), ("J-T10", "top10")):
            mine = arrays[cell_key(("A0", "W0", metric))][name][row]
            assert np.max(np.abs(mine - shared[stored])) < TOL, (name, row, metric, "pooled_row")


def reproduction_gate(pools: dict[str, dict], cells: dict[str, dict], arrays: dict[str, dict]) -> dict:
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())
    check = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())
    primary = check["unit_sets"]["primary"]
    assert pools["h21b"]["admission"]["A0"] == primary["units"]["h21b"]
    assert pools["h21b"]["admission"]["A0"] == unit_sets(units_rule(pools["h21b"]["model"])["admitted"], [])["primary"]
    gate_scores("h21b", cells, primary["rows"], ("m23", "m40", "B3_behaviour", "B3_infraction"))
    chance = json.loads((REPO / "results/h21/chance-floor/chance.json").read_text())
    assert close(cells[cell_key(PREREG)]["h21b"]["floor"]["best_size_mean"],
                 chance["h21b"]["unit_sets"]["rescore_primary"]["null2"]["best_size_mean"])
    gate_against_top10("h21b", cells, top10["h21b"])
    read = json.loads((REPO / "results/h27/read.json").read_text())
    assert pools["h27"]["admission"]["A0"] == read["primary_units"]
    gate_scores("h27", cells, read["scores"]["rows"], ROWS)
    m23 = cells[cell_key(PREREG)]["h27"]["rows"]["m23"]["minus_" + RIVAL]
    assert same_contrast(m23, read["scores"]["rows"]["m23"]["minus_" + RIVAL])
    assert close(cells[cell_key(PREREG)]["h27"]["floor"]["best_size_mean"], read["floor"]["best_size_mean"])
    gate_against_top10("h27", cells, top10["h27"])
    for data in pools.values():
        gate_shared_scorer(data, arrays)
    return {"passed": True, "tolerance": TOL,
            "checked": ["h21b units, scores, floors vs score-seed0.json, chance.json, top10.json",
                        "h27 units, scores, m23 interval, floor vs read.json; contrasts and floors vs top10.json",
                        "A0/W0 J-RA10 and J-T10 per-draw arrays vs score_views.pooled_row, both pools"]}


# --- main ------------------------------------------------------------------------------------------------------

def pool_summary(data: dict) -> dict:
    counts = {g: {"fail_slice": c[0], "slice": c[1], "fail_twin": c[2], "twin": c[3],
                  "fail_pairs": len(data["pairs"].get(g, {}))} for g, c in sorted(data["counts"].items())}
    return {"routes": len(data["model"].ids), "failing": int(sum(r["failed"] for r in data["model"].routes)),
            "pairs": len(data["pair_list"]), "type_counts": counts, "admission": data["admission"]}


def run() -> dict:
    pools = {name: load_pool(name) for name in POOLS}
    assert pools["h21b"]["pair_list"] == pools["h27"]["pair_list"], "pools must share their pairs"
    cells, arrays = {}, {}
    for cell in itertools.product(ADMISSIONS, WEIGHTINGS, METRICS):
        key = cell_key(cell)
        scored = {name: score_cell(data, cell) for name, data in pools.items()}
        cells[key] = {name: s[0] for name, s in scored.items()}
        arrays[key] = {name: s[1] for name, s in scored.items()}
        both = all(arrays[key][p] is not None for p in POOLS)
        cells[key]["drop"] = drop(cells[key], arrays[key]) if both else None
    gate = reproduction_gate(pools, cells, arrays)
    return {"label": LABEL, "draws": DRAWS, "seed": SEED, "rows": list(ROWS), "rival": RIVAL,
            "grid": {"admissions": list(ADMISSIONS), "weightings": list(WEIGHTINGS), "metrics": list(METRICS),
                     "prereg": cell_key(PREREG), "pair_thresholds": PAIR_THRESHOLDS, "nine": list(NINE)},
            "pools": {name: pool_summary(data) for name, data in pools.items()}, "gate": gate,
            "decision": decide(cells), "full_grid": full_grid(cells), "cells": cells}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "sensitivity.json")
    args = parser.parse_args()
    out = run()
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate": out["gate"]["passed"], "decision": {k: out["decision"][k] for k in
                                                                    ("factor_verdicts", "overall", "drop")}}, indent=1))


if __name__ == "__main__":
    main()
