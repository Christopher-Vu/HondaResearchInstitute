"""D32: metric, unit-weighting and unit-admission sensitivity on the three-seed H27 pool (protocol.md, committed
first). Post hoc, descriptive: stored axes only, nothing refit or chosen, no locked reading changes.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-metric-admission/run.py

The grid is metric-admission-sensitivity's, imported unchanged with one more POOLS entry (H27-3). New here: the floor
recomputed inside every pair-bootstrap draw for every cell, and the four locked readings. Nothing is written unless
gates G1 to G4 pass.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-metric-admission/protocol.md"
THREE = "h27x3"
POOL_NAMES = ("h21b", THREE)
PEDESTRIANS = "F2D_PedestriansOnRoad"
RATIO_ROWS = ("m23", "m40", "B3_infraction", "B3_behaviour")
HELD, FELL = 1.7, 1.2
SCORE_EDGE, RATIO_EDGE = 0.002, 0.02
TOL = 1e-9


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


mas = load("metric_admission_sensitivity", REPO / "results/h21/metric-admission-sensitivity/run.py")
robust = load("h27_three_seed_robust", REPO / "results/h21/h27-three-seed-robust/run.py")
frc = robust.frc
from chance import floor_sizes  # noqa: E402
from score_views import membership  # noqa: E402

mas.POOLS[THREE] = {"dir": REPO / "results/savio/f2d-h27/res3",
                    "axes": {r: REPO / "results/h27/axes3" / f"{mas.STEMS[r]}.json" for r in mas.ROWS}}
RIVAL, ROWS, METRICS, BUDGET = mas.RIVAL, mas.ROWS, mas.METRICS, mas.BUDGET
BASE = mas.PREREG
SLICE_CELLS = [c for cs in mas.SLICES.values() for c in cs]
key = mas.cell_key


# --- floor inside every draw -----------------------------------------------------------------------------------

def inner_unit_means(failing_gaps: np.ndarray, weights: np.ndarray, rng: np.random.Generator) -> dict:
    """floor-ratio-ci's weighted_floor per unit and metric: size -> (metrics, units) mean over the inner draws.
    One order per draw over the failing routes present, shared by all sizes; sizes, axes and units draw-weighted."""
    present = weights > 0
    w = weights[present]
    gw = failing_gaps[:, present].astype(float) * w
    n, units = w.size, gw.shape[0]
    order = np.argsort(rng.random((frc.FLOOR_DRAWS, n)), axis=1)
    unit_size = gw.sum(axis=1)[None, :, None]
    out = {}
    for size in floor_sizes(n)[0]:
        take = order[:, :BUDGET * size]
        inter = gw[:, take].reshape(units, -1, BUDGET, size).sum(axis=-1).transpose(2, 0, 1)
        axis_size = w[take].reshape(-1, BUDGET, size).sum(axis=-1).T[:, None, :]
        curves = mas.best_curves(inter, axis_size, unit_size)
        scores = {f"{s}-{h}": x for s, c in curves.items() for h, x in mas.horizon_scores(c).items()}
        out[size] = np.stack([scores[m].mean(axis=1) for m in METRICS])
    return out


def draw_floor_table(data: dict, threads: int) -> dict:
    """Per draw 1..DRAWS, the per-unit floor means of every size: dense (draws+1, sizes, metrics, units) with a
    drawable mask; draw 0 is left empty (the point floor is mas.floor_for)."""
    model = data["model"]
    failing_index = {r["id"]: i for i, r in enumerate(r for r in model.routes if r["failed"])}
    failing_gaps = membership([model.failing_slice(g) for g in data["types"]], failing_index)
    failing_weights = data["weights"][:, [r["failed"] for r in model.routes]]
    draws = failing_weights.shape[0]
    with ThreadPoolExecutor(threads) as pool:
        per_draw = list(pool.map(lambda b: inner_unit_means(failing_gaps, failing_weights[b],
                                                            np.random.default_rng((1, b))), range(1, draws)))
    sizes = sorted({s for d in per_draw for s in d})
    table = np.zeros((draws, len(sizes), len(METRICS), len(data["types"])))
    drawable = np.zeros((draws, len(sizes)), dtype=bool)
    for b, d in enumerate(per_draw, start=1):
        for size, means in d.items():
            table[b, sizes.index(size)] = means
            drawable[b, sizes.index(size)] = True
    return {"sizes": sizes, "table": table, "drawable": drawable}


def cell_floor_draws(data: dict, floors: dict, cell: tuple[str, str, str], point: float) -> np.ndarray:
    """The cell's floor in every draw: max over drawable sizes of the draw-weighted mean over the cell's units."""
    admission, weighting, metric = cell
    idx = [data["types"].index(u) for u in data["admission"][admission]]
    w = data["unit_weights"][weighting][idx]
    per_size = np.einsum("bsu,ub->bs", floors["table"][:, :, METRICS.index(metric), idx], w)
    den = w.sum(axis=0)
    mean = np.divide(per_size, den[:, None], out=np.full_like(per_size, np.nan), where=den[:, None] > 0)
    mean = np.where(floors["drawable"], mean, -np.inf)
    out = mean.max(axis=1)
    out[0] = point
    return np.where(np.isfinite(out), out, np.nan)


# --- per-cell description ---------------------------------------------------------------------------------------

def point_units(data: dict, cell: tuple[str, str, str], row: str) -> tuple[list[str], np.ndarray, np.ndarray]:
    admission, weighting, metric = cell
    units = data["admission"][admission]
    idx = [data["types"].index(u) for u in units]
    return units, data["rows"][row][metric][idx, 0], data["unit_weights"][weighting][idx, 0]


def pedestrians(data: dict, cell: tuple[str, str, str], point: dict) -> dict:
    """PedestriansOnRoad's share of m23's score, its part of m23's lead, and m23's ratio without it (draw 0)."""
    units, m23, w = point_units(data, cell, "m23")
    if PEDESTRIANS not in units:
        return {"label": "absent"}
    _, b3b, _ = point_units(data, cell, RIVAL)
    p = units.index(PEDESTRIANS)
    shares = w * m23 / float((w * m23).sum())
    others = [i for i in range(len(units)) if i != p]
    out = {"share": float(shares[p]), "label": share_label(shares, p),
           "lead_part": float(w[p] * (m23[p] - b3b[p]) / w.sum()), "lead": point["lead"]}
    if others:
        admission, weighting, metric = cell
        idx = [data["types"].index(units[i]) for i in others]
        floor = mas.floor_for(data["floor_scores"], metric, idx, data["unit_weights"][weighting][:, 0])
        score = float((w[others] * m23[others]).sum() / w[others].sum())
        out["m23_ratio_without"] = score / floor["best_size_mean"]
        out["floor_without"] = floor["best_size_mean"]
    return out


def share_label(shares: np.ndarray, p: int) -> str:
    if shares[p] >= 0.5:
        return "dominant"
    return "largest" if shares[p] >= shares.max() else "minor"


def ratio_level(ratio: float) -> str:
    return "held" if ratio >= HELD else "fell" if ratio <= FELL else "between"


def defined_summary(values: np.ndarray) -> dict:
    """frc.summary over the draws where the ratio is defined (deviation D1: a draw whose cell units hold no drawn
    failing route has floor and score 0, or no weight, so its ratio is 0/0); the left-out draws are counted."""
    undefined = np.isnan(values[1:])
    kept = np.concatenate([values[:1], values[1:][~undefined]])
    return {**frc.summary(kept), "undefined_draws": int(undefined.sum())}


def ratio_draws(scores: np.ndarray, floor_draws: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        out = scores / floor_draws
    return np.where(np.isfinite(out), out, np.nan)


def near_zero(interval: list[float]) -> bool:
    return min(abs(interval[0]), abs(interval[1])) <= SCORE_EDGE + 1e-12


def describe_three(data: dict, cell: tuple[str, str, str], scored: dict, arrays: dict, floor_draws: np.ndarray,
                   two_seed: dict | None) -> dict:
    rows = scored["rows"]
    lead = rows["m23"]["score"] - rows[RIVAL]["score"]
    clears = sorted(r for r in ROWS if r != RIVAL and rows[r]["minus_" + RIVAL]["separated"] == 1)
    edge = sorted(r for r in ROWS if r != RIVAL and near_zero(rows[r]["minus_" + RIVAL]["interval"]))
    ratios = {r: defined_summary(ratio_draws(arrays[r], floor_draws)) for r in ROWS}
    out = {"units": scored["units"], "floor": scored["floor"], "floor_draws": defined_summary(floor_draws),
           "scores": {r: rows[r]["score"] for r in ROWS}, "lead": lead, "near_tie": abs(lead) <= SCORE_EDGE,
           "minus_rival": {r: rows[r]["minus_" + RIVAL] for r in ROWS if r != RIVAL},
           "clears": clears, "edge_rows": edge, "ratios": ratios,
           "m23_level": ratio_level(ratios["m23"]["point"]),
           "m23_ratio_label": robust.label(ratios["m23"]["interval"], 1, RATIO_EDGE)}
    out["pedestrians"] = pedestrians(data, cell, out)
    if two_seed is not None:
        two_rows = two_seed["rows"]
        out["two_seed"] = {"lead": two_rows["m23"]["score"] - two_rows[RIVAL]["score"],
                           "clears": sorted(r for r in ROWS if r != RIVAL
                                            and two_rows[r]["minus_" + RIVAL]["separated"] == 1),
                           "m23_ratio": two_rows["m23"]["ratio"]}
    return out


def describe_h21b(scored: dict, arrays: dict, floor_draws: np.ndarray) -> dict:
    rows = scored["rows"]
    return {"units": scored["units"], "floor_draws": defined_summary(floor_draws),
            "clears": sorted(r for r in ROWS if r != RIVAL and rows[r]["minus_" + RIVAL]["separated"] == 1),
            "ratios": {r: defined_summary(ratio_draws(arrays[r], floor_draws)) for r in ROWS}}


def gaps(three_arrays: dict, three_floor: np.ndarray, h21b_arrays: dict, h21b_floor: np.ndarray) -> dict:
    """Ratio on H27-3 minus ratio on H21b, paired by draw."""
    out = {}
    for row in RATIO_ROWS:
        s = defined_summary(ratio_draws(three_arrays[row], three_floor) - ratio_draws(h21b_arrays[row], h21b_floor))
        out[row] = {**s, "label": robust.label(s["interval"], 0, RATIO_EDGE)}
    return out


# --- locked readings --------------------------------------------------------------------------------------------

def reading_1(cells: dict) -> dict:
    grid = [k for k, c in cells.items() if c[THREE] is not None]
    slices = [key(c) for c in [BASE, *SLICE_CELLS] if cells[key(c)][THREE] is not None]
    not_above = lambda ks: [k for k in ks if cells[k][THREE]["lead"] <= 0]  # noqa: E731
    if not_above(slices):
        label = "fails in a slice"
    elif not_above(grid):
        label = "holds in the slices"
    else:
        label = "holds everywhere"
    return {"label": label, "grid_cells": len(grid), "grid_cells_not_above": not_above(grid),
            "slice_cells": len(slices), "slice_cells_not_above": not_above(slices),
            "near_ties": [k for k in grid if cells[k][THREE]["near_tie"]],
            "leads": {k: {"three_seed": cells[k][THREE]["lead"],
                          "two_seed": cells[k][THREE].get("two_seed", {}).get("lead")} for k in grid}}


def share_class(count: int, total: int) -> str:
    if count == 0:
        return "never"
    if count == total:
        return "all"
    return "majority" if 2 * count >= total else "minority"


def clearing_shares(cells: dict, pool: str) -> dict:
    defined = {k: c[pool]["clears"] for k, c in cells.items() if c[pool] is not None}
    total = len(defined)
    per_row = {r: sum(r in v for v in defined.values()) for r in ROWS if r != RIVAL}
    return {"cells": total, "any_row": sum(bool(v) for v in defined.values()),
            "any_row_share": sum(bool(v) for v in defined.values()) / total if total else None,
            "per_row": {r: {"cells": n, "share": n / total, "label": share_class(n, total)}
                        for r, n in per_row.items()}}


def two_seed_shares(recorded: dict) -> dict:
    defined = {k: sorted(r for r in ROWS if r != RIVAL and c["h27"]["rows"][r]["minus_" + RIVAL]["separated"] == 1)
               for k, c in recorded.items() if c["h27"] is not None}
    total = len(defined)
    return {"cells": total, "any_row": sum(bool(v) for v in defined.values()),
            "any_row_share": sum(bool(v) for v in defined.values()) / total,
            "per_row": {r: {"cells": sum(r in v for v in defined.values()),
                            "share": sum(r in v for v in defined.values()) / total} for r in ROWS if r != RIVAL}}


def reading_2(cells: dict, recorded: dict) -> dict:
    grid = {k: c[THREE] for k, c in cells.items() if c[THREE] is not None}
    slice_clears = {key(c): cells[key(c)][THREE]["clears"] for c in SLICE_CELLS
                    if cells[key(c)][THREE] is not None and cells[key(c)][THREE]["clears"]}
    return {"three_seed": clearing_shares(cells, THREE), "h21b": clearing_shares(cells, "h21b"),
            "two_seed_recorded": two_seed_shares(recorded),
            "slice_label": "base not kept" if slice_clears else "base kept", "slice_cells_clearing": slice_clears,
            "base_clears": cells[key(BASE)][THREE]["clears"],
            "edge_cases": {k: c["edge_rows"] for k, c in grid.items() if c["edge_rows"]}}


def factor_ratio(cells: dict, factor: str) -> dict:
    defined = [key(c) for c in mas.SLICES[factor] if cells[key(c)][THREE] is not None]
    below = {k: cells[k][THREE]["m23_level"] for k in defined if cells[k][THREE]["m23_level"] != "held"}
    return {"label": "stays at held level" if not below else "below held level in some cells",
            "cells_below_held": below, "defined": defined}


def factor_pedestrians(cells: dict, factor: str) -> dict:
    defined = [key(c) for c in mas.SLICES[factor] if cells[key(c)][THREE] is not None]
    labels = {k: cells[k][THREE]["pedestrians"]["label"] for k in defined}
    admitted = {k: v for k, v in labels.items() if v != "absent"}
    if any(v == "minor" for v in admitted.values()):
        label = "lost"
    elif any(v == "largest" for v in admitted.values()):
        label = "weakened"
    else:
        label = "kept"
    return {"label": label, "labels": labels, "absent": sorted(k for k, v in labels.items() if v == "absent")}


def cell_summary(c: dict) -> dict:
    return {"m23_ratio": c["ratios"]["m23"], "level": c["m23_level"], "label_vs_1": c["m23_ratio_label"],
            "pedestrians": c["pedestrians"]}


def reading_3(cells: dict) -> dict:
    grid = {k: c[THREE] for k, c in cells.items() if c[THREE] is not None}
    levels = [c["m23_level"] for c in grid.values()]
    peds = [c["pedestrians"]["label"] for c in grid.values()]
    return {"ratio": {f: factor_ratio(cells, f) for f in ("a", "b")},
            "pedestrians": {f: factor_pedestrians(cells, f) for f in ("a", "b")},
            "base": cell_summary(cells[key(BASE)][THREE]),
            "slices": {key(c): cell_summary(cells[key(c)][THREE]) for c in SLICE_CELLS
                       if cells[key(c)][THREE] is not None},
            "grid_levels": {lv: levels.count(lv) for lv in ("held", "between", "fell")},
            "grid_pedestrians": {lab: peds.count(lab) for lab in ("dominant", "largest", "minor", "absent")},
            "grid_cells": len(grid)}


def reading_4(cells: dict) -> dict:
    both = {k: c["gaps"] for k, c in cells.items() if c["gaps"] is not None}
    slices = {key(c): both[key(c)]["m23"] for c in SLICE_CELLS if key(c) in both}
    sign = sorted(k for k, g in slices.items() if g["point"] <= 0)
    separates = sorted(k for k, g in slices.items() if g["label"] in ("above", "below"))
    edge = sorted(k for k, g in slices.items() if g["label"] == "edge")
    if not (sign or separates or edge):
        label = "robust"
    elif not (sign or separates):
        label = "robust up to edge"
    else:
        label = "not robust"
    grid = {}
    for row in RATIO_ROWS:
        values = [g[row] for g in both.values()]
        grid[row] = {"cells": len(values), "gap_above_0": sum(v["point"] > 0 for v in values),
                     "labels": {lab: sum(v["label"] == lab for v in values)
                                for lab in ("above", "below", "edge", "includes")}}
    return {"label": label, "sign_changes": sign, "separates": separates, "edge": edge, "slices": slices,
            "base": both[key(BASE)], "slice_cells_defined": len(slices), "grid": grid}


def earlier_rule(cells: dict, recorded_decision: dict) -> dict:
    """metric-admission-sensitivity's compare / factor_verdict / overall_verdict on H27-3 alone ("h27" = H27-3)."""
    as_cell = {k: {"h21b": None, "h27": c["mas"], "drop": None} for k, c in cells.items()}
    pre = as_cell[key(BASE)]
    per_factor = {f: {key(c): mas.compare(pre, as_cell[key(c)]) for c in cs} for f, cs in mas.SLICES.items()}
    verdicts = {f: mas.factor_verdict(list(v.values())) for f, v in per_factor.items()}
    return {"base_conclusions": mas.conclusions(pre["h27"]), "slices": per_factor, "factor_verdicts": verdicts,
            "overall": mas.overall_verdict(verdicts),
            "recorded_two_seed_with_h21b": {"factor_verdicts": recorded_decision["factor_verdicts"],
                                            "overall": recorded_decision["overall"]}}


# --- gates --------------------------------------------------------------------------------------------------------

def gate_g1(mas_cells: dict, recorded: dict) -> None:
    for k, cell in mas_cells.items():
        mine = json.loads(json.dumps(cell["h21b"]))
        assert robust.same_numbers(mine, recorded[k]["h21b"]), ("G1", k)


def gate_g2(pools: dict, mas_cells: dict, d27: dict) -> None:
    read3 = json.loads((REPO / "results/h27/read3.json").read_text())
    assert pools[THREE]["admission"]["A0"] == read3["primary_units"], "G2 units"
    wrapped = {k: {THREE: c[THREE]} for k, c in mas_cells.items()}
    mas.gate_scores(THREE, wrapped, read3["scores"]["rows"], ROWS)
    m23 = mas_cells[key(BASE)][THREE]["rows"]["m23"]["minus_" + RIVAL]
    assert mas.same_contrast(m23, read3["scores"]["rows"]["m23"]["minus_" + RIVAL]), "G2 m23 contrast"
    assert mas.close(mas_cells[key(BASE)][THREE]["floor"]["best_size_mean"], read3["floor"]["best_size_mean"])
    mas.gate_against_top10(THREE, wrapped, d27["B"]["three_seed"])


def summary_only(s: dict) -> dict:
    assert s.get("undefined_draws", 0) == 0, "G3 needs every draw defined"
    return {k: s[k] for k in ("point", "median", "interval")}


def gate_g3(cells: dict, draws: dict, d27: dict) -> None:
    a = d27["A"]
    for pool, recorded in ((THREE, a["three_seed"]), ("h21b", a["h21b"])):
        c = cells[key(BASE)][pool]
        assert robust.same_numbers(summary_only(c["floor_draws"]), recorded["floor"]), ("G3 floor", pool)
        for row in RATIO_ROWS:
            assert robust.same_numbers(summary_only(c["ratios"][row]), recorded["ratios"][row]), ("G3", pool, row)
    for row in RATIO_ROWS:
        mine = summary_only(cells[key(BASE)]["gaps"][row])
        assert robust.same_numbers(mine, a["rows"][row]["three_minus_h21b"]), ("G3 gap", row)
    floor = draws[THREE]["base_floor"]
    assert np.all(np.isfinite(floor)), "G3 base floor"


def run(threads: int) -> dict:
    recorded = json.loads((REPO / "results/h21/metric-admission-sensitivity/sensitivity.json").read_text())
    d27 = json.loads((REPO / "results/h21/h27-three-seed-robust/results.json").read_text())
    pools = {name: mas.load_pool(name) for name in POOL_NAMES}
    assert pools["h21b"]["pair_list"] == pools[THREE]["pair_list"], "pools must share their pairs"
    print("pools loaded", {n: len(p["pair_list"]) for n, p in pools.items()}, flush=True)
    floors = {}
    for name, data in pools.items():
        floors[name] = draw_floor_table(data, threads)
        print("in-draw floors", name, floors[name]["sizes"], flush=True)
    mas_cells, cells, draws, shared = {}, {}, {THREE: {}}, {}
    for cell in itertools.product(mas.ADMISSIONS, mas.WEIGHTINGS, METRICS):
        k = key(cell)
        scored = {name: mas.score_cell(data, cell) for name, data in pools.items()}
        mas_cells[k] = {name: s[0] for name, s in scored.items()}
        floor_draws = {name: cell_floor_draws(pools[name], floors[name], cell, s[0]["floor"]["best_size_mean"])
                       for name, s in scored.items() if s[0] is not None}
        two = recorded["cells"][k]["h27"]
        three = scored[THREE]
        cells[k] = {"mas": three[0],
                    THREE: None if three[0] is None else describe_three(pools[THREE], cell, three[0], three[1],
                                                                        floor_draws[THREE], two),
                    "h21b": None if scored["h21b"][0] is None else describe_h21b(scored["h21b"][0], scored["h21b"][1],
                                                                               floor_draws["h21b"]),
                    "gaps": None}
        if len(floor_draws) == 2:
            cells[k]["gaps"] = gaps(three[1], floor_draws[THREE], scored["h21b"][1], floor_draws["h21b"])
        if cell == BASE:
            draws[THREE]["base_floor"] = floor_draws[THREE]
        if cell[:2] == ("A0", "W0") and cell[2] in ("J-RA10", "J-T10"):
            shared[k] = {THREE: scored[THREE][1]}
    gate_g1(mas_cells, recorded["cells"])
    gate_g2(pools, mas_cells, d27)
    gate_g3(cells, draws, d27)
    mas.gate_shared_scorer(pools[THREE], shared)
    print("gates G1 to G4 passed", flush=True)
    return {"label": LABEL, "draws": mas.DRAWS, "floor_draws": frc.FLOOR_DRAWS, "seed": mas.SEED,
            "rows": list(ROWS), "rival": RIVAL, "base": key(BASE), "bars": {"held": HELD, "fell": FELL},
            "edges": {"score": SCORE_EDGE, "ratio": RATIO_EDGE},
            "gates": {"passed": True, "tolerance": TOL,
                      "checked": ["G1 all 144 H21b cells equal sensitivity.json",
                                  "G2 H27-3 A0 units, J-RA10 and J-T10 scores, contrasts, pairs and floors equal "
                                  "read3.json and D27 B.three_seed",
                                  "G3 base floor and ratio summaries equal D27 A on both pools, paired gaps equal "
                                  "D27 A.rows[row].three_minus_h21b",
                                  "G4 H27-3 A0/W0 J-RA10 and J-T10 per-draw arrays equal score_views.pooled_row"]},
            "pools": {name: mas.pool_summary(data) for name, data in pools.items()},
            "in_draw_floor_sizes": {name: f["sizes"] for name, f in floors.items()},
            "readings": {"1": reading_1(cells), "2": reading_2(cells, recorded["cells"]), "3": reading_3(cells),
                         "4": reading_4(cells)},
            "earlier_rule_h27_3": earlier_rule(cells, recorded["decision"]),
            "cells": {k: {p: c[p] for p in (THREE, "h21b", "gaps")} for k, c in cells.items()}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    parser.add_argument("--threads", type=int, default=3)
    args = parser.parse_args()
    out = run(args.threads)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    r = out["readings"]
    print(json.dumps({"1": r["1"]["label"], "2": r["2"]["slice_label"], "3": {
        "ratio": {f: v["label"] for f, v in r["3"]["ratio"].items()},
        "pedestrians": {f: v["label"] for f, v in r["3"]["pedestrians"].items()}}, "4": r["4"]["label"],
        "earlier_rule": out["earlier_rule_h27_3"]["factor_verdicts"]}, indent=1))


if __name__ == "__main__":
    main()
