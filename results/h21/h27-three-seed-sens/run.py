"""D29: does the three-seed H27 reading survive W, top-k and leaving one seed out? (protocol.md, committed first).
Post hoc, descriptive. Stored axes only: nothing is refit.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-sens/run.py

Family 1 rescores D17's W 50 cells with D17's budget_rows and axis_budget, and quotes its W 20 cells. Family 2 scores
the stored three-seed axes on each two-seed subset. New here: the fold cut on fixed axes and the R1 to R3 marks.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-sens/protocol.md"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d17 = load("h27_window_topk", REPO / "results/h21/h27-window-topk/run.py")
d15 = load("h27_seed_pairs", REPO / "results/h21/h27-seed-pairs/run.py")
d27 = load("h27_three_seed_robust", REPO / "results/h21/h27-three-seed-robust/run.py")
sv, chance = d17.score_views, d17.chance

POOL = d17.POOLS["three"]
D17_RESULTS = REPO / "results/h21/h27-window-topk/results.json"
D15_RESULTS = REPO / "results/h21/h27-seed-pairs/results.json"
ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction")
RIVAL = "B3_behaviour"
HELD = d17.read_py.HELD
BUDGETS = d17.BUDGETS
SEEDS = (27, 28, 29)
D15_POOL = {27: "s28-29", 28: "s27-29", 29: "s27-28"}
DRAWS = 2000
TOLERANCE = 1e-12


# Scoring -----------------------------------------------------------------------------------------------------------

def full_model() -> sv.Model:
    return sv.load_model("h27", POOL["res"] / "manifest.json", POOL["res"] / "routes.jsonl", None)


def primary_units(model: sv.Model) -> list[str]:
    return sv.unit_sets(sv.units_rule(model)["admitted"], [])["primary"]


def fold_model(model: sv.Model, dropped: int) -> sv.Model:
    """The scored routes of every seed but `dropped`."""
    return sv.Model(model.name, [r for r in model.routes if d15.seed_of(r) != dropped])


def stored_rows() -> dict[str, Path]:
    return {name: POOL["axes"] / f"{d17.read_py.ROWS[name]}.json" for name in ROWS}


def score_cell(model: sv.Model, units: list[str], rows: dict[str, Path]) -> dict:
    """read.py's computation on a given pool and unit set, at the current axis budget."""
    pool = sv.build_pool({"h27": model}, DRAWS, 0)
    scored = {name: sv.pooled_row(pool, {"h27": path}, {"h27": units}) for name, path in rows.items()}
    floor = chance.method_free_floor(chance.real_pool(model, units)["failing_gaps"], DRAWS, 0)
    table = {}
    for name, s in scored.items():
        score = float(s["rank_averaged"][0])
        table[name] = {"score": score, "top_k": float(s["top10"][0]), "ratio": score / floor["best_size_mean"]}
        if name != RIVAL:
            table[name]["minus_B3_behaviour"] = sv.contrast(s["rank_averaged"], scored[RIVAL]["rank_averaged"])
    return {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
            "pairs": len({sv.pair_key(r) for r in model.routes}), "units": units,
            "floor": {"best_size": floor["best_size"], "best_size_mean": floor["best_size_mean"]}, "rows": table}


# The reading -------------------------------------------------------------------------------------------------------

def marks(rows: dict) -> dict:
    """R1 to R3 for m23 in one cell, and every row's interval label against B3-behaviour (descriptive)."""
    m23 = rows["m23"]
    delta = m23["minus_B3_behaviour"]
    return {"R1_point_above": delta["delta"] > 0, "R2_interval": d27.label(delta["interval"], 0, d27.SCORE_EDGE),
            "R3_ratio_at_least_held": m23["ratio"] >= HELD, "delta": delta["delta"],
            "ratio_minus_held": m23["ratio"] - HELD,
            "vs_B3_behaviour": {name: d27.label(r["minus_B3_behaviour"]["interval"], 0, d27.SCORE_EDGE)
                                for name, r in rows.items() if name != RIVAL}}


def broken(mark: dict) -> list[str]:
    """The parts of the reading a cell breaks; an edge interval breaks nothing."""
    parts = [] if mark["R1_point_above"] else ["R1: m23 not above B3-behaviour at the point"]
    if mark["R2_interval"] in ("above", "below"):
        parts.append(f"R2: interval {mark['R2_interval']} 0")
    return parts + ([] if mark["R3_ratio_at_least_held"] else [f"R3: ratio below {HELD}"])


def family_label(cell_marks: dict[str, dict]) -> dict:
    breaks = {cell: broken(m) for cell, m in cell_marks.items() if broken(m)}
    edge = sorted(cell for cell, m in cell_marks.items() if m["R2_interval"] == "edge")
    label = "not stable" if breaks else "no reading" if edge else "stable"
    return {"label": label, "broken": breaks, "edge": edge}


# Gates -------------------------------------------------------------------------------------------------------------

def mismatches(now, then, path: str = "") -> list[str]:
    """Where `now` differs from `then`, walking `now`'s keys; floats compared to TOLERANCE."""
    if isinstance(now, dict):
        if not isinstance(then, dict):
            return [path]
        return [m for k in now for m in (mismatches(now[k], then[k], f"{path}.{k}") if k in then else [f"{path}.{k}"])]
    if isinstance(now, (list, tuple)):
        if not isinstance(then, (list, tuple)) or len(now) != len(then):
            return [path]
        return [m for i, (a, b) in enumerate(zip(now, then)) for m in mismatches(a, b, f"{path}[{i}]")]
    if isinstance(now, float) or isinstance(then, float):
        return [] if abs(now - then) <= TOLERANCE else [f"{path}: {now} vs {then}"]
    return [] if now == then else [f"{path}: {now} vs {then}"]


def from_read(read: dict) -> dict:
    """read3.json in score_cell's shape, for the rows scored here."""
    rows = {}
    for name in ROWS:
        cell = read["scores"]["rows"][name]
        rows[name] = {"score": cell["rank_averaged"], "top_k": cell["top10"], "ratio": read["ratios"][name]}
        if name != RIVAL:
            rows[name]["minus_B3_behaviour"] = cell["minus_B3_behaviour"]
    return {"routes": read["routes"], "failing": read["failing"], "units": read["primary_units"],
            "floor": {"best_size": read["floor"]["best_size"], "best_size_mean": read["floor"]["best_size_mean"]},
            "rows": rows}


def comparable(cell: dict) -> dict:
    return {k: cell[k] for k in ("routes", "failing", "units", "floor", "rows")}


def stop_if(failures: list[str], gate: str) -> None:
    if failures:
        raise SystemExit(f"gate {gate} failed: {failures}")


# Families ----------------------------------------------------------------------------------------------------------

def family_one(model: sv.Model, units: list[str], work: Path) -> dict:
    recorded = json.loads(D17_RESULTS.read_text())["pools"]["three"]["cells"]
    rescored, quoted = {}, {}
    for k in BUDGETS:
        key = d17.cell_key(50, k)
        rows = d17.budget_rows(POOL["axes"], k, work / key, names=ROWS)
        with d17.axis_budget(k):
            cell = score_cell(model, units, rows)
        stop_if(mismatches({"floor": cell["floor"], "rows": cell["rows"]}, recorded[key]), f"2 ({key})")
        rescored[key] = cell | {"marks": marks(cell["rows"])}
        w20 = recorded[d17.cell_key(20, k)]
        quoted_rows = {name: w20["rows"][name] for name in ROWS}
        quoted[d17.cell_key(20, k)] = {"floor": w20["floor"], "rows": quoted_rows, "marks": marks(quoted_rows),
                                       "source": "recorded, D17 results.json pools.three (refit at W 20 there)"}
    d17_intervals = {key: {name: recorded[key]["rows"][name]["ratio_bootstrap"] for name in ROWS} for key in rescored}
    every = {**{k: c["marks"] for k, c in rescored.items()}, **{k: c["marks"] for k, c in quoted.items()}}
    return {"rescored_W50": rescored, "recorded_W20": quoted, "d17_ratio_intervals_W50": d17_intervals,
            "label_rescored": family_label({k: c["marks"] for k, c in rescored.items()}),
            "label_with_d17_W20": family_label(every)}


def family_two(model: sv.Model, units: list[str]) -> dict:
    read3 = json.loads(POOL["read"].read_text())
    d15_cells = json.loads(D15_RESULTS.read_text())
    rows = stored_rows()
    base = score_cell(model, units, rows)
    stop_if(mismatches(comparable(base), from_read(read3)), "1 (full pool vs read3.json)")
    folds = {}
    for dropped in SEEDS:
        fold = fold_model(model, dropped)
        own = d15_cells["cells"]["primary"][D15_POOL[dropped]]
        primary = score_cell(fold, primary_units(fold), rows)
        counts = {"routes": primary["routes"], "failing": primary["failing"], "units": primary["units"],
                  "pairs": primary["pairs"]}
        stop_if(mismatches(counts, {"routes": own["routes"], "failing": own["failing"], "units": own["primary_units"],
                                    "pairs": d15_cells["pairs"][D15_POOL[dropped]]}), f"3 (drop {dropped})")
        fixed = score_cell(fold, units, rows)
        folds[f"drop{dropped}"] = {
            "seeds": [s for s in SEEDS if s != dropped], "d15_pool": D15_POOL[dropped],
            "primary": primary | {"marks": marks(primary["rows"])}, "U5": fixed | {"marks": marks(fixed["rows"])},
            "d15_refit_ratio_points": {row: c["point"] for row, c in own["ratios"].items()}}
    return {"base": base | {"marks": marks(base["rows"])}, "folds": folds,
            "label": family_label({k: f["primary"]["marks"] for k, f in folds.items()}),
            "label_U5_descriptive": family_label({k: f["U5"]["marks"] for k, f in folds.items()})}


def main() -> None:
    model = full_model()
    units = primary_units(model)
    two = family_two(model, units)
    print("gates 1 and 3 passed; family 2", json.dumps(two["label"]), flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        one = family_one(model, units, Path(tmp))
    print("gate 2 passed; family 1", json.dumps({k: one[k] for k in ("label_rescored", "label_with_d17_W20")}),
          flush=True)
    out = {"label": LABEL, "rows": list(ROWS), "draws": DRAWS, "seed": 0, "held_bar": HELD,
           "score_edge": d27.SCORE_EDGE, "U5": units,
           "gates_passed": ["1 full pool equals read3.json", "2 W 50 cells equal D17", "3 fold counts equal D15"],
           "family_1": one, "family_2": two}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
