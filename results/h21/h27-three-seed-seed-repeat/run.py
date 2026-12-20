"""D33: seed copies on the three-seed H27 pool, beside H21b (protocol.md, committed first). Post hoc, descriptive:
stored axes only, nothing refit, no method chosen, no locked reading changed.

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 PYTHONPATH=src
    /opt/miniconda3/bin/python results/h21/h27-three-seed-seed-repeat/run.py > results/h21/h27-three-seed-seed-repeat/run.log

Imported unchanged: D26's collapse (items_of, collapse, collapsed_axes, score_rule), seed-repeat-inflation's floor
bootstrap, subset_plans and score_subset, D27's label and floor-ratio-ci's summary. New here: the co-occurrence rate
and its random reference, the majority failing set, the exact floor/score split, the failing-matched control and the
readings.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
H21 = REPO / "results/h21"
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-seed-repeat/protocol.md committed first"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d26 = load("pair_collapsed_rescore", H21 / "pair-collapsed-rescore/run.py")
sri = load("seed_repeat_inflation", H21 / "seed-repeat-inflation/run.py")
d27 = load("h27_three_seed_robust", H21 / "h27-three-seed-robust/run.py")
from score_views import (Pool, build_pool, contrast, first_distinct, load_model, membership, pair_key,  # noqa: E402
                         pooled_row, read_axes, unit_sets, units_rule)

DRAWS, SEED, RANDOM_DRAWS = 2000, 0, 2000
TOL, D26_TOL = 1e-9, 1e-12
RATIO_EDGE, SMALL_SHIFT = 0.02, 0.10
CONTROL_SEED, MAX_REDRAWS = 1, 1000
ROWS = ("m23", "m40", "j09", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
LOGS = ("B3_behaviour", "B3_infraction")
STEMS = {"m23": "m23", "m40": "m40", "j09": "j09", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
         "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
H21B_REFIT = ("query-mean", "img-mean-allseq")
POOLS = {
    "h21b": {"res": H21 / "h21b", "d26": "h21b",
             "axes": {row: (H21 / "top10-secondary" if row in H21B_REFIT else H21 / "h21b/axes") / f"{stem}.json"
                      for row, stem in STEMS.items()}},
    "h27x3": {"res": REPO / "results/savio/f2d-h27/res3", "d26": "h27",
              "axes": {row: REPO / "results/h27/axes3" / f"{stem}.json" for row, stem in STEMS.items()}},
}
CELLS = {"route": "route", "scenario-any": "any", "scenario-majority": "majority", "pair-any": "merged"}
COLLAPSED = ("scenario-any", "scenario-majority", "pair-any")
RATES = ("scenario", "role_merged")


# ---------- keys and schema ----------

def scenario(route: dict) -> tuple[str, str]:
    return pair_key(route), route["role"]


GROUPS = {"scenario": scenario, "role_merged": pair_key}


def load_pool(name: str):
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    runs = {}
    for row, path in POOLS[name]["axes"].items():
        (runs[row],) = read_axes(path)
    return model, units, runs


def check_schema(model, runs: dict) -> dict:
    """The protocol's schema facts, asserted: keys agree, one route per (pair, role, seed label), axes hold only
    scored failing routes and none is empty."""
    assert all(sri.pair_of(r) == pair_key(r) for r in model.routes), "stripped base_id and pair key disagree"
    cells = [(pair_key(r), r["role"], r["base_id"]) for r in model.routes]
    assert len(cells) == len(set(cells)), "a (pair, role, seed label) names more than one route"
    failed = {r["id"]: r["failed"] for r in model.routes}
    for row, run in runs.items():
        assert all(axis and all(failed.get(r) for r in axis) for axis in run), f"{row}: an axis leaves the failing pool"
    labels: dict[str, set] = {}
    for r in model.routes:
        labels.setdefault(pair_key(r), set()).add(r["base_id"])
    counts = [len(v) for v in labels.values()]
    return {"pairs": len(labels), "pairs_by_seed_labels": {str(k): counts.count(k) for k in sorted(set(counts))}}


# ---------- Part 1: seed-copy co-occurrence ----------

def accompanied(members, group: dict, seed: dict) -> int:
    """Routes of `members` with another member in the same group under another seed label."""
    labels: dict = {}
    count: dict = {}
    for r in members:
        labels.setdefault(group[r], set()).add(seed[r])
        count[group[r]] = count.get(group[r], 0) + 1
    return sum(n for g, n in count.items() if len(labels[g]) >= 2)


def pooled_rate(axes: list, group: dict, seed: dict) -> float:
    return sum(accompanied(a, group, seed) for a in axes) / sum(len(a) for a in axes)


def random_rates(sizes: list[int], failing: list[str], group: dict, seed: dict, draws: int,
                 rng: np.random.Generator) -> np.ndarray:
    """Each axis replaced by its own random set of the same size from the failing routes, without replacement."""
    out = np.empty(draws)
    for d in range(draws):
        axes = [[failing[i] for i in rng.choice(len(failing), size, replace=False)] for size in sizes]
        out[d] = pooled_rate(axes, group, seed)
    return out


def rate_cell(observed: float, random: np.ndarray) -> dict:
    mean = float(random.mean())
    return {"observed": observed, "random_mean": mean,
            "random_p2.5": float(np.percentile(random, 2.5)), "random_p97.5": float(np.percentile(random, 97.5)),
            "excess": observed / mean, "share_random_at_or_above": float(np.mean(random >= observed - 1e-12)),
            "above_p97.5": bool(observed > np.percentile(random, 97.5))}


def part1_pool(model, runs: dict) -> dict:
    ids = {r["id"] for r in model.routes}
    failing = [r["id"] for r in model.routes if r["failed"]]
    seed = {r["id"]: r["base_id"] for r in model.routes}
    groups = {name: {r["id"]: fn(r) for r in model.routes} for name, fn in GROUPS.items()}
    out = {"failing": len(failing),
           "context_share_failing_with_failing_copy": {name: accompanied(failing, g, seed) / len(failing)
                                                       for name, g in groups.items()},
           "rows": {}}
    for row, run in runs.items():
        axes = first_distinct([frozenset(r for r in axis if r in ids) for axis in run])
        sizes = [len(a) for a in axes]
        cell = {"axes": len(axes), "routes": sum(sizes), "sizes": sizes}
        for name, g in groups.items():
            random = random_rates(sizes, failing, g, seed, RANDOM_DRAWS, np.random.default_rng(SEED))
            cell[name] = rate_cell(pooled_rate(axes, g, seed), random)
        out["rows"][row] = cell
    return out


def above_set(rows: dict) -> list[str]:
    return sorted(row for row, c in rows.items() if c["scenario"]["above_p97.5"])


def random_label(above: list[str], rows: list[str]) -> str:
    return "all rows" if len(above) == len(rows) else "no row" if not above else "some rows"


def m23_position(rows: dict) -> str:
    m23 = rows["m23"]["scenario"]["excess"]
    logs = [rows[log]["scenario"]["excess"] for log in LOGS]
    return "above both" if all(m23 > x for x in logs) else "below both" if all(m23 < x for x in logs) else "between"


def part1_readings(pools: dict) -> dict:
    per_pool = {}
    for name, p in pools.items():
        above = above_set(p["rows"])
        per_pool[name] = {"R1_random": random_label(above, list(p["rows"])), "R1_random_rows": above,
                          "R1_m23": m23_position(p["rows"])}
    a, b = per_pool.values()
    same_random = a["R1_random"] == b["R1_random"] and a["R1_random_rows"] == b["R1_random_rows"]
    return {"pools": per_pool, "R1_random": "agrees" if same_random else "differs",
            "R1_m23": "agrees" if a["R1_m23"] == b["R1_m23"] else "differs", "clear": same_random}


# ---------- Part 2: collapsed scoring ----------

def failing_items(model, keyed: dict, copies: dict, rule: str) -> list:
    """Items in order of first appearance among the failing routes; under the majority rule only those with
    strictly more than half of their scored copies failing."""
    fails: dict = {}
    for r in model.routes:
        if r["failed"]:
            fails[keyed[r["id"]]] = fails.get(keyed[r["id"]], 0) + 1
    if rule == "majority":
        return [item for item, n in fails.items() if 2 * n > copies[item]]
    return list(fails)


def score_cell(model, units: list[str], runs: dict, rule: str, route_weights: np.ndarray) -> dict:
    """Scores (D26's score_rule), the floor on the cell's failing items and the ratios; draw 0 is the full pool."""
    items, keyed, copies = d26.items_of(model, rule)
    weights = d26.item_weights(model, items, keyed, route_weights)
    scored = d26.score_rule(model, runs, units, rule, route_weights)
    scores = {row: s["rank_averaged"].mean(axis=0) for row, s in scored["rows"].items()}
    gaps = [d26.collapse(model.failing_slice(u), keyed, copies, rule) for u in units]
    failing = failing_items(model, keyed, copies, rule)
    assert all(g <= set(failing) for g in gaps), "a unit item is not a failing item"
    index = {item: i for i, item in enumerate(failing)}
    point, floors = sri.floor_draws(membership(gaps, index), weights[:, [items.index(k) for k in failing]])
    return {"items": items, "failing": failing, "gaps": gaps, "scores": scores, "floors": floors,
            "floor_point": point, "ratios": {row: s / floors for row, s in scores.items()},
            "unit_items": scored["unit_items"]}


def summary(values: np.ndarray) -> dict:
    return d27.frc.summary(values)


def described(cell: dict) -> dict:
    s, r, point = cell["scores"], cell["ratios"], cell["floor_point"]
    return {"items": len(cell["items"]), "failing_items": len(cell["failing"]), "unit_items": cell["unit_items"],
            "floor": {"best_size": point["best_size"], "best_size_mean": point["best_size_mean"],
                      "mean_by_size": point["mean_by_size"], "bootstrap": summary(cell["floors"])},
            "rows": {row: {"score": float(s[row][0]), "ratio": summary(r[row])} for row in s},
            "m23_minus": {log: {"score": {**contrast(s["m23"], s[log]), "median": float(np.median((s["m23"] - s[log])[1:]))},
                                "ratio": {**contrast(r["m23"], r[log]), "median": float(np.median((r["m23"] - r[log])[1:]))}}
                          for log in LOGS}}


def split(score_r: float, floor_r: float, score_c: float, floor_c: float) -> dict:
    """Ratio shift collapsed minus route, split exactly into a floor part and a score part."""
    shift = score_c / floor_c - score_r / floor_r
    floor_part = score_r * (1 / floor_c - 1 / floor_r)
    score_part = (score_c - score_r) / floor_c
    assert abs(floor_part + score_part - shift) < 1e-12, "the split does not sum to the shift"
    return {"shift": shift, "floor_part": floor_part, "score_part": score_part}


def carrier(parts: dict) -> str:
    if abs(parts["shift"]) < SMALL_SHIFT:
        return "no reading"
    return "floor" if abs(parts["floor_part"]) > abs(parts["score_part"]) else "score"


def shifts(route: dict, cell: dict) -> dict:
    f_r, f_c = float(route["floors"][0]), float(cell["floors"][0])
    rows = {}
    for row in ROWS:
        s_r, s_c = float(route["scores"][row][0]), float(cell["scores"][row][0])
        parts = split(s_r, f_r, s_c, f_c)
        rows[row] = {"score_shift": s_c - s_r, "ratio_shift": summary(cell["ratios"][row] - route["ratios"][row]),
                     "split": parts, "carrier": carrier(parts)}
    return {"floor_shift": f_c - f_r, "floor_factor": f_c / f_r, "rows": rows}


def paired_gaps(three: dict, h21b: dict) -> dict:
    out = {}
    for row in ROWS:
        gap = summary(three["ratios"][row] - h21b["ratios"][row])
        out[row] = {**gap, "label": d27.label(gap["interval"], 0, RATIO_EDGE)}
    return out


def r2_carrier(shift_by_cell: dict) -> dict:
    carriers = {c: shift_by_cell[c]["rows"]["m23"]["carrier"] for c in COLLAPSED}
    values = set(carriers.values())
    return {"cells": carriers, "clear": len(values) == 1 and "no reading" not in values,
            "reading": values.pop() if len(values) == 1 else "mixed"}


def r2_gap(gaps: dict) -> dict:
    route = gaps["route"]["m23"]
    cells = {}
    for c in COLLAPSED:
        g = gaps[c]["m23"]
        verdict = "no reading" if "edge" in (g["label"], route["label"]) else (
            "agrees" if g["label"] == route["label"] else "differs")
        cells[c] = {"label": g["label"], "versus_route": verdict, "share_of_route_gap": g["point"] / route["point"]}
    labels = {c["label"] for c in cells.values()}
    return {"route_label": route["label"], "cells": cells, "clear": len(labels) == 1 and "edge" not in labels,
            "label": labels.pop() if len(labels) == 1 else "mixed"}


# ---------- Part 3: one seed per pair against matched whole pairs ----------

def matched_controls(model, targets: list[int], rng: np.random.Generator) -> list[list[dict]]:
    """For each target failing count, the shortest prefix of a random pair order whose failing routes reach it,
    redrawn until it hits the count exactly; every seed of every chosen pair is kept."""
    fails: dict[str, int] = {}
    for r in model.routes:
        fails[pair_key(r)] = fails.get(pair_key(r), 0) + int(r["failed"])
    pairs = sorted(fails)
    per_pair = np.array([fails[p] for p in pairs])
    out = []
    for target in targets:
        for _ in range(MAX_REDRAWS):
            order = rng.permutation(len(pairs))
            reached = np.cumsum(per_pair[order])
            k = int(np.searchsorted(reached, target))
            if k < len(pairs) and reached[k] == target:
                break
        else:
            raise SystemExit(f"no whole-pair control with exactly {target} failing routes in {MAX_REDRAWS} draws")
        keep = {pairs[i] for i in order[:k + 1]}
        out.append([r for r in model.routes if pair_key(r) in keep])
    return out


def spread(values) -> dict:
    return {"median": float(np.median(values)), "p2.5": float(np.percentile(values, 2.5)),
            "p97.5": float(np.percentile(values, 97.5))}


def arm_summary(draws: list[dict]) -> dict:
    ratios = {row: np.array([d["ratios"][row] for d in draws]) for row in ROWS}
    return {"routes_median": float(np.median([d["routes"] for d in draws])),
            "failing_median": float(np.median([d["failing"] for d in draws])),
            "pairs_median": float(np.median([d["pairs"] for d in draws])),
            "floor": spread([d["floor"] for d in draws]),
            "ratios": {row: spread(v) for row, v in ratios.items()},
            "m23_minus": {log: {**spread(ratios["m23"] - ratios[log]),
                                "share_m23_above": float(np.mean(ratios["m23"] > ratios[log]))} for log in LOGS}}


def band(copy_share: float) -> str:
    return ("seed copies carry most of it" if copy_share >= 0.5 else
            "seed copies carry part of it" if copy_share >= 0.25 else "pool size carries it")


def decompose(full: float, control: float, single: float) -> dict:
    total = full - single
    size, copy = full - control, control - single
    share = copy / total if total else None
    reading = "no reading" if abs(total) < SMALL_SHIFT else band(share)
    return {"full": full, "control": control, "single": single, "total": total, "size_part": size,
            "copy_part": copy, "copy_share": share, "reading": reading}


def part3_pool(model, units: list[str], runs: dict, route: dict) -> tuple[dict, list[dict]]:
    plans, _ = sri.subset_plans(model)
    single = [sri.score_subset(s, units, runs) for s in plans]
    controls = matched_controls(model, [d["failing"] for d in single], np.random.default_rng(CONTROL_SEED))
    control = [sri.score_subset(c, units, runs) for c in controls]
    assert [d["failing"] for d in control] == [d["failing"] for d in single], "a control misses its failing count"
    full = {row: float(route["ratios"][row][0]) for row in ROWS}

    def lead(draws):
        return np.median([d["ratios"]["m23"] - d["ratios"]["B3_behaviour"] for d in draws])

    q = {"m23_ratio": decompose(full["m23"], float(np.median([d["ratios"]["m23"] for d in control])),
                                float(np.median([d["ratios"]["m23"] for d in single]))),
         "m23_lead_over_B3_behaviour": decompose(full["m23"] - full["B3_behaviour"], float(lead(control)),
                                                 float(lead(single)))}
    return {"single_seed": arm_summary(single), "matched_control": arm_summary(control), "decomposition": q}, single


def r3(parts: dict) -> dict:
    out = {}
    for q in ("m23_ratio", "m23_lead_over_B3_behaviour"):
        labels = {pool: p["decomposition"][q]["reading"] for pool, p in parts.items()}
        values = set(labels.values())
        out[q] = {"pools": labels, "clear": len(values) == 1 and "no reading" not in values}
    return out


# ---------- gates ----------

def close(a: float, b: float, tol: float = TOL) -> bool:
    return abs(a - b) < tol


def gate_identity(name: str, model, units: list[str], route: dict, weights: np.ndarray) -> None:
    pool = Pool({"p": model}, {"p": weights}, len({pair_key(r) for r in model.routes}))
    for row in ROWS:
        direct = pooled_row(pool, {"p": POOLS[name]["axes"][row]}, {"p": units})["rank_averaged"]
        assert np.array_equal(route["scores"][row], direct), (name, "identity path", row)


def gate_route_h21b(units: list[str], route: dict) -> None:
    top10 = json.loads((H21 / "top10-secondary/top10.json").read_text())["h21b"]
    assert units == top10["units"], units
    for row in ROWS:
        assert close(route["scores"][row][0], top10["rows"][row]["rank_averaged"]["score"]), ("top10", row)
    assert close(route["floors"][0], top10["floor"]["rank_averaged"]["best_size_mean"]), "top10 floor"
    ci = json.loads((H21 / "floor-ratio-ci/ratios.json").read_text())["h21b"]
    assert d27.same_numbers(summary(route["floors"]), ci["floor"]), "floor-ratio-ci floor"
    for row in d27.frc.ROWS:
        assert d27.same_numbers(summary(route["ratios"][row]), ci["ratios"][row]), ("floor-ratio-ci", row)


def gate_route_three(units: list[str], route: dict, gaps: dict) -> None:
    read3 = json.loads((REPO / "results/h27/read3.json").read_text())
    assert units == read3["primary_units"], units
    for row in ROWS:
        assert close(route["scores"][row][0], read3["scores"]["rows"][row]["rank_averaged"]), ("read3", row)
    assert close(route["floors"][0], read3["floor"]["best_size_mean"]), "read3 floor"
    a = json.loads((H21 / "h27-three-seed-robust/results.json").read_text())["A"]
    assert d27.same_numbers(summary(route["floors"]), a["three_seed"]["floor"]), "D27 floor"
    for row in d27.frc.ROWS:
        assert d27.same_numbers(summary(route["ratios"][row]), a["three_seed"]["ratios"][row]), ("D27", row)
        mine = {k: gaps[row][k] for k in ("point", "median", "interval")}
        assert d27.same_numbers(mine, a["rows"][row]["three_minus_h21b"]), ("D27 paired gap", row)


def as_recorded(cell: dict, units: list[str]) -> dict:
    """seed-repeat-inflation's own description of a cell, through JSON so keys compare as recorded."""
    view = {**cell, "scores": {r: cell["scores"][r] for r in sri.ROWS},
            "ratios": {r: cell["ratios"][r] for r in sri.ROWS}}
    return json.loads(json.dumps(sri.describe_scored(view, units), default=float))


def gate_seed_repeat(units: list[str], cells: dict, single: list[dict]) -> None:
    recorded = json.loads((H21 / "seed-repeat-inflation/seed-repeat.json").read_text())
    scoring = recorded["pools"]["h21b"]["scoring"]
    for mine, theirs in (("pair-any", "pair"), ("scenario-any", "scenario")):
        got, want = as_recorded(cells[mine], units), scoring[theirs]
        for key in ("items", "failing_items", "unit_items", "floor", "rows", "m23_minus"):
            assert d27.same_numbers(got[key], want[key]), ("seed-repeat-inflation", mine, key)
    draws = recorded["single_seed_check"]["single_seed"]["draws"]
    assert len(draws) == len(single)
    for got, want in zip(single, draws):
        assert close(got["floor"], want["floor"]), "single-seed floor"
        assert all(close(got["ratios"][r], want["ratios"][r]) for r in sri.ROWS), "single-seed ratio"


def gate_d26(name: str, cells: dict) -> None:
    recorded = json.loads((H21 / "pair-collapsed-rescore/results.json").read_text())
    block = recorded["pools"][POOLS[name]["d26"]]["cells"]["primary"]["rank_averaged"]
    for mine, theirs in (("scenario-any", "any"), ("scenario-majority", "majority")):
        cell, want = cells[mine], block[theirs]
        assert cell["unit_items"] == want["unit_items"], (name, mine, "unit items")
        for row in ("m23", "m40", "j09", "B3_behaviour", "B3_infraction"):
            assert close(cell["scores"][row][0], want["rows"][row]["score"], D26_TOL), (name, mine, row)
            vs = contrast(cell["scores"][row], cell["scores"]["m23"])
            assert close(vs["delta"], want["rows"][row]["vs_m23"]["delta"], D26_TOL), (name, mine, row, "delta")
            assert all(close(a, b, D26_TOL) for a, b in zip(vs["interval"], want["rows"][row]["vs_m23"]["interval"]))


# ---------- main ----------

def run_pool(name: str) -> dict:
    model, units, runs = load_pool(name)
    schema = check_schema(model, runs)
    weights = build_pool({name: model}, DRAWS, SEED).weights[name]
    cells = {cell: score_cell(model, units, runs, rule, weights) for cell, rule in CELLS.items()}
    print(name, "part 2 scored", flush=True)
    gate_identity(name, model, units, cells["route"], weights)
    gate_d26(name, cells)
    part3, single = part3_pool(model, units, runs, cells["route"])
    print(name, "part 3 scored", flush=True)
    part1 = part1_pool(model, runs)
    print(name, "part 1 scored", flush=True)
    return {"model": model, "units": units, "schema": schema, "cells": cells, "single": single,
            "part1": part1, "part3": part3}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    pools = {name: run_pool(name) for name in POOLS}
    d27.assert_paired(pools["h27x3"]["model"], pools["h21b"]["model"])
    gaps = {c: paired_gaps(pools["h27x3"]["cells"][c], pools["h21b"]["cells"][c]) for c in CELLS}
    gate_route_h21b(pools["h21b"]["units"], pools["h21b"]["cells"]["route"])
    gate_route_three(pools["h27x3"]["units"], pools["h27x3"]["cells"]["route"], gaps["route"])
    gate_seed_repeat(pools["h21b"]["units"], pools["h21b"]["cells"], pools["h21b"]["single"])
    print("all gates passed", flush=True)
    shift = {name: {c: shifts(p["cells"]["route"], p["cells"][c]) for c in COLLAPSED} for name, p in pools.items()}
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "random_draws": RANDOM_DRAWS, "ratio_edge": RATIO_EDGE,
           "small_shift": SMALL_SHIFT,
           "gates": {"identity_path": True, "h21b_route": True, "three_seed_route_d27": True,
                     "seed_repeat_inflation_h21b": True, "seed_repeat_inflation_single_seed": True, "d26": True},
           "pools": {name: {"routes": len(p["model"].routes), "failing": int(sum(r["failed"] for r in p["model"].routes)),
                            "units": p["units"], "schema": p["schema"]} for name, p in pools.items()},
           "part1": {"pools": {name: p["part1"] for name, p in pools.items()},
                     "readings": part1_readings({name: p["part1"] for name, p in pools.items()})},
           "part2": {"cells": {name: {c: described(p["cells"][c]) for c in CELLS} for name, p in pools.items()},
                     "shifts": shift, "paired_gap_three_minus_h21b": gaps,
                     "readings": {"R2_carrier": {name: r2_carrier(s) for name, s in shift.items()},
                                  "R2_gap": r2_gap(gaps)}},
           "part3": {"pools": {name: p["part3"] for name, p in pools.items()},
                     "readings": r3({name: p["part3"] for name, p in pools.items()})}}
    args.output.write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({"part1": out["part1"]["readings"], "part2": out["part2"]["readings"],
                      "part3": out["part3"]["readings"]}, indent=1))


if __name__ == "__main__":
    main()
