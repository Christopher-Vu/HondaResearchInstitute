"""D46 (post hoc, descriptive): H28's caption lead over B3-behaviour, seed by seed and unit by unit.

Protocol docs/research/experiments/d46-h28-seeds-units/protocol.md (5d733478), committed before this file. H28's read.py
is imported for loading, the scorer, the pair draws and the floor; nothing here refits a group or readmits a unit.

    PYTHONPATH=src python results/h21/d46-h28-seeds-units/run.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("h28_read", REPO / "docs/research/experiments/h28-fresh-captions/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
h27 = read.h27
views = sys.modules["score_views"]

F2D = REPO / "results/savio/f2d-h27"
H28 = REPO / "results/h28"
POOLS = {"P5": {"res": F2D / "res-s27-31all", "axes": F2D / "axes-s27-31all", "stem": "s27-31", "seeds": (27, 28, 29, 30, 31)},
         "P3": {"res": F2D / "res3", "axes": REPO / "results/h27/axes3", "stem": "s27-29", "seeds": (27, 28, 29)},
         "P2": {"res": F2D / "res-s30-31", "axes": F2D / "axes-s30-31", "stem": "s30-31", "seeds": (30, 31)}}
ROUNDS = {"round1": H28, "round2": H28 / "round2"}
GATE_TOL, SHARE_TOL = 1e-9, 1e-10
HELD, FELL = h27.HELD, h27.FELL


def median_run_unit_scores(stacked: np.ndarray) -> np.ndarray:
    """(runs, units, draws) -> (units, draws): each unit's score in the run whose mean over units is the median, or the
    mean of the two middle runs when the count is even. Its mean over units equals the median of the run means."""
    n = stacked.shape[0]
    order = np.argsort(stacked.mean(axis=1), axis=0, kind="stable")
    middle = order[[(n - 1) // 2, n // 2]][:, None, :]
    return np.take_along_axis(stacked, middle, axis=0).mean(axis=0)


def word(interval: list[float]) -> str:
    if interval[0] > 0:
        return "above 0"
    return "below 0" if interval[1] < 0 else "includes 0"


def level(ratio: float) -> str:
    if ratio >= HELD:
        return "at or above 1.7"
    return "at or below 1.2" if ratio <= FELL else "between"


def load(pool: dict):
    """As read.py: the pool's scored routes, failing routes without frames dropped."""
    full = h27.load_model("h28", pool["res"] / "manifest.json", pool["res"] / "routes.jsonl", None)
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    missing = {r["id"] for r in full.routes if r["failed"]} - described
    return type(full)(full.name, [r for r in full.routes if r["id"] not in missing])


def subset(model, seeds):
    return type(model)(model.name, [r for r in model.routes if r["seed"] in set(seeds)])


def row_paths(pool: dict, round_name: str) -> dict:
    return {"caption": {"h28": ROUNDS[round_name] / f"axes-{pool['stem']}.json"},
            "B3_behaviour": {"h28": pool["axes"] / "b3_behaviour.json"}}


def lead(model, rows: dict, units: list[str], draws=None) -> dict:
    draws = draws or h27.build_pool({"h28": model}, h27.DRAWS, 0)
    table = h27.score_unit_set(draws, rows, {"h28": units}, "B3_behaviour")["rows"]
    cell = table["caption"]["minus_B3_behaviour"]
    return {"delta": cell["delta"], "interval": cell["interval"], "word": word(cell["interval"]),
            "caption": table["caption"]["rank_averaged"], "B3_behaviour": table["B3_behaviour"]["rank_averaged"],
            "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes))}


def unit_scores(model, weights: np.ndarray, path: Path, units: list[str]) -> np.ndarray:
    """(runs, units, draws) rank-averaged scores, built as score_views.model_row_scores builds them."""
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = views.membership([model.failing_slice(g) for g in units], index)
    runs = []
    for run in views.read_axes(path):
        distinct = views.first_distinct([frozenset(r for r in axis if r in index) for axis in run])
        runs.append(views.run_unit_scores(views.membership(distinct, index), gaps, weights)["rank_averaged"])
    return np.stack(runs)


def shares(model, draws, rows: dict, units: list[str]) -> dict:
    """Question 3a: each unit's additive share of the lead, per draw; the gate checks the sum against the scorer."""
    weights = draws.weights["h28"]
    caption = median_run_unit_scores(unit_scores(model, weights, rows["caption"]["h28"], units))
    behaviour = unit_scores(model, weights, rows["B3_behaviour"]["h28"], units)[0]
    per_unit = (caption - behaviour) / len(units)
    scored = {name: views.pooled_row(draws, paths, {"h28": units})["rank_averaged"] for name, paths in rows.items()}
    worst = float(np.abs(per_unit.sum(axis=0) - (scored["caption"] - scored["B3_behaviour"])).max())
    assert worst < SHARE_TOL, f"shares do not add up to the lead: {worst}"
    out = {}
    for unit, row in zip(units, per_unit):
        interval = [float(np.percentile(row[1:], 2.5)), float(np.percentile(row[1:], 97.5))]
        out[unit] = {"point": float(row[0]), "interval": interval, "word": word(interval),
                     "caption_on_unit": float(caption[units.index(unit), 0]),
                     "B3_behaviour_on_unit": float(behaviour[units.index(unit), 0])}
    return {"by_unit": out, "largest_sum_error": worst}


def ratios(model, draws, rows: dict, units: list[str]) -> dict:
    floor = h27.method_free_floor(h27.real_pool(model, units)["failing_gaps"], h27.DRAWS, 0)["best_size_mean"]
    table = h27.score_unit_set(draws, rows, {"h28": units}, None)["rows"]
    return {"floor": floor, **{name: cell["rank_averaged"] / floor for name, cell in table.items()}}


def carrier(full: float, without: dict[str, float]) -> str | None:
    unit = min(without, key=without.get)
    return unit if without[unit] < full else None


def units_question(model, pool: dict, units: list[str]) -> dict:
    """Question 3 on one locked pool, round 1."""
    rows = row_paths(pool, "round1")
    draws = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    full = lead(model, rows, units, draws)
    without = {u: lead(model, rows, [v for v in units if v != u], draws) for u in units}
    level_all = ratios(model, draws, rows, units)
    level_without = {u: ratios(model, draws, rows, [v for v in units if v != u]) for u in units}
    caption_without = {u: r["caption"] for u, r in level_without.items()}
    level_carrier = carrier(level_all["caption"], caption_without)
    return {"lead": full, "shares": shares(model, draws, rows, units),
            "without_unit": without,
            "carrier": carrier(full["delta"], {u: w["delta"] for u, w in without.items()}),
            "ratio_all": level_all, "ratio_without": level_without, "caption_level_carrier": level_carrier,
            "caption_level_without_carrier": level(caption_without[level_carrier]) if level_carrier else None}


def gate(name: str, pool: dict, q3: dict) -> dict:
    stored = json.loads((H28 / f"read-{pool['stem']}.json").read_text())
    checks = {"lead": [q3["lead"]["delta"], *q3["lead"]["interval"]],
              "stored_lead": [stored["caption_minus"]["B3_behaviour"]["delta"], *stored["caption_minus"]["B3_behaviour"]["interval"]]}
    diffs = [abs(a - b) for a, b in zip(checks["lead"], checks["stored_lead"])]
    for unit, cell in stored["without_unit"].items():
        mine = q3["without_unit"][unit]
        diffs += [abs(mine["delta"] - cell["delta"])] + [abs(a - b) for a, b in zip(mine["interval"], cell["interval"])]
    diffs += [abs(q3["ratio_all"][r] - stored["ratios"][r]) for r in ("caption", "B3_behaviour")]
    diffs.append(abs(q3["ratio_all"]["floor"] - stored["floor"]))
    worst = max(diffs)
    assert worst < GATE_TOL, f"{name} does not reproduce read-{pool['stem']}.json: {worst}"
    return {"largest_difference": worst, "values_checked": len(diffs)}


def both_rounds(model, pool: dict, units: list[str]) -> dict:
    draws = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    return {r: lead(model, row_paths(pool, r), units, draws) for r in ROUNDS}


def leave_one_seed_out(models: dict, units: dict, pooled: dict) -> dict:
    out = {}
    for name, pool in POOLS.items():
        cells = {}
        for seed in pool["seeds"]:
            cell = both_rounds(subset(models[name], [s for s in pool["seeds"] if s != seed]), pool, units[name])
            cell["change"] = {r: cell[r]["delta"] - pooled[name][r]["delta"] for r in ROUNDS}
            cells[str(seed)] = cell
        change = {s: c["change"]["round1"] for s, c in cells.items()}
        out[name] = {"without_seed": cells, "largest_lift": max(change, key=change.get),
                     "largest_drop": min(change, key=change.get)}
    return out


def single_seeds(models: dict, units: dict) -> dict:
    out = {}
    for name in ("P5", "P3"):
        cells = {str(s): both_rounds(subset(models[name], [s]), POOLS[name], units[name]) for s in POOLS[name]["seeds"]}
        out[f"{name} groups"] = {"by_seed": cells,
                                 "ranked_by_point": sorted(cells, key=lambda s: cells[s]["round1"]["delta"], reverse=True)}
    out["failing_slice_routes"] = {u: {str(s): len(subset(models["P5"], [s]).failing_slice(u)) for s in POOLS["P5"]["seeds"]}
                                   for u in units["P5"]}
    pair_of = {r["id"]: views.pair_key(r) for r in models["P5"].routes}
    out["failing_slice_pairs"] = {u: len({pair_of[r] for r in models["P5"].failing_slice(u)}) for u in units["P5"]}
    return out


def ladder(models: dict, units: dict, q3: dict) -> dict:
    out = {}
    for name, label in (("P3", "27 to 29"), ("P2", "30 + 31")):
        restricted = subset(models["P5"], POOLS[name]["seeds"])
        rows = row_paths(POOLS["P5"], "round1")
        steps = {"a_own_groups_own_units": q3[name]["lead"],
                 "b_five_seed_groups_own_units": lead(restricted, rows, units[name]),
                 "c_five_seed_groups_five_seed_units": lead(restricted, rows, units["P5"])}
        a, b, c = (s["delta"] for s in steps.values())
        same = {(r["id"], r["failed"]) for r in restricted.routes} == {(r["id"], r["failed"]) for r in models[name].routes}
        out[label] = {**steps, "groups_step": b - a, "units_step": c - b,
                      "larger_step": "groups" if abs(b - a) >= abs(c - b) else "units",
                      "same_routes_and_outcomes_as_own_pool": same}
    return out


def statements(q1: dict, q2: dict) -> dict:
    p3 = {s: c["change"]["round1"] for s, c in q1["P3"]["without_seed"].items()}
    p5 = {s: c["change"]["round1"] for s, c in q1["P5"]["without_seed"].items()}
    singles = {s: c["round1"]["delta"] for s, c in q2["P3 groups"]["by_seed"].items()}
    drops = sorted(p5, key=p5.get)[:2]
    return {"S1_seed_29_pulls_down_three_seed_lead": p3["29"] > max(p3["27"], p3["28"]) and min(singles, key=singles.get) == "29",
            "S2_seeds_30_31_carry_five_seed_lead": p5["30"] < 0 and p5["31"] < 0 and set(drops) == {"30", "31"},
            "S3_seed_29_pulls_down_five_seed_lead": max(p5, key=p5.get) == "29"}


def main() -> None:
    start = time.time()
    models = {name: load(pool) for name, pool in POOLS.items()}
    units = {name: json.loads((H28 / f"read-{pool['stem']}.json").read_text())["primary_units"] for name, pool in POOLS.items()}
    q3 = {name: units_question(models[name], POOLS[name], units[name]) for name in POOLS}
    checks = {name: gate(name, POOLS[name], q3[name]) for name in POOLS}
    pooled = {name: both_rounds(models[name], POOLS[name], units[name]) for name in POOLS}
    stored2 = json.loads((H28 / "round2/read-s27-31.json").read_text())["caption_minus"]["B3_behaviour"]
    worst2 = max(abs(a - b) for a, b in zip([pooled["P5"]["round2"]["delta"], *pooled["P5"]["round2"]["interval"]],
                                             [stored2["delta"], *stored2["interval"]]))
    assert worst2 < GATE_TOL, f"P5 round 2 does not reproduce round2/read-s27-31.json: {worst2}"
    checks["P5_round2"] = {"largest_difference": worst2}
    q1 = leave_one_seed_out(models, units, pooled)
    q2 = single_seeds(models, units)
    q4 = {"ladder": ladder(models, units, q3), "statements": statements(q1, q2)}
    out = {"protocol": "docs/research/experiments/d46-h28-seeds-units/protocol.md", "protocol_commit": "5d733478",
           "label": "post hoc, descriptive; cannot change H28's locked not_shown", "draws": h27.DRAWS, "seed": 0,
           "units": units, "pooled": pooled, "gate": checks, "q1_leave_one_seed_out": q1, "q2_single_seeds": q2,
           "q3_units": q3, "q4_which_seeds": q4, "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate": checks, "statements": q4["statements"], "seconds": out["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
