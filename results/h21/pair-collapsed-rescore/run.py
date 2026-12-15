"""Pair-collapsed rescore of the main comparison rows on H21b and the three-seed H27 pool (protocol.md, committed
first). Post hoc, descriptive: stored axes only, nothing refit, no method scored.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pair-collapsed-rescore/run.py > results/h21/pair-collapsed-rescore/run.log
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import (Model, build_pool, contrast, first_distinct, load_model, membership, pair_key,  # noqa: E402
                         pooled_row, read_axes, run_unit_scores, unit_sets, units_rule)

LABEL = "post hoc, descriptive; protocol results/h21/pair-collapsed-rescore/protocol.md committed first"
DRAWS, SEED, TIE = 2000, 0, 1e-12
METRICS = ("rank_averaged", "top10")
RULES = ("route", "any", "majority", "merged")
NAMED = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
MAIN = {"m23": "m23", "m40": "m40", "j09": "j09", "m15-source": "m15-source", "route-L8": "route-L8",
        "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
J_ROWS = ("j123", "j124", "j128", "j129", "j133", "j134", "j138", "j139", "j143", "j144", "j145", "j148", "j149",
          "j153", "j154", "j158", "j159", "j163", "j164", "j173", "j174", "j183", "j184", "j188", "j189", "j193", "j194")
H21 = REPO / "results/h21"
POOLS = {
    "h21b": {"res": H21 / "h21b", "axes": H21 / "h21b/axes"},
    "h27": {"res": REPO / "results/savio/f2d-h27/res3", "axes": REPO / "results/h27/axes3"},
}
ROBUSTNESS = [("named", "top10", "any"), ("named", "rank_averaged", "majority"), ("primary", "rank_averaged", "any")]


def j_dir(row: str) -> Path:
    """The folder holding a j-row: the family folder named after its first row (j124 lives in j123)."""
    number = int(row[1:])
    return H21 / f"j{max(n for n in (int(p.name[1:]) for p in H21.glob('j1[0-9][0-9]') if p.is_dir()) if n <= number)}"


def row_paths(pool: str) -> dict[str, Path]:
    paths = {row: POOLS[pool]["axes"] / f"{stem}.json" for row, stem in MAIN.items()}
    if pool == "h21b":
        paths.update({row: j_dir(row) / "axes" / f"{row}.json" for row in J_ROWS})
    return paths


# ---------- collapse ----------

KEYS = {"route": lambda r: r["id"], "any": lambda r: (pair_key(r), r["role"]),
        "majority": lambda r: (pair_key(r), r["role"]), "merged": pair_key}


def items_of(model: Model, rule: str) -> tuple[list, dict, dict]:
    """Items in order of first appearance, route id -> item, and item -> number of scored copies."""
    key = KEYS[rule]
    keyed = {r["id"]: key(r) for r in model.routes}
    items = list(dict.fromkeys(keyed.values()))
    copies: dict = {}
    for item in keyed.values():
        copies[item] = copies.get(item, 0) + 1
    return items, keyed, copies


def collapse(routes: frozenset, keyed: dict, copies: dict, rule: str) -> frozenset:
    """Map a set of scored routes to items: any copy, or strictly more than half of the item's scored copies."""
    hits: dict = {}
    for route in routes:
        if route in keyed:
            hits[keyed[route]] = hits.get(keyed[route], 0) + 1
    if rule == "majority":
        return frozenset(item for item, n in hits.items() if 2 * n > copies[item])
    return frozenset(hits)


def item_weights(model: Model, items: list, keyed: dict, route_weights: np.ndarray) -> np.ndarray:
    """Each item's per-draw weight; all copies of an item must share it (they share a pair)."""
    column = {}
    for i, route in enumerate(model.routes):
        column.setdefault(keyed[route["id"]], i)
    weights = route_weights[:, [column[item] for item in items]]
    position = {item: j for j, item in enumerate(items)}
    rebuilt = weights[:, [position[keyed[r["id"]]] for r in model.routes]]
    assert np.array_equal(rebuilt, route_weights), "an item spans routes with different bootstrap weights"
    return weights


def collapsed_axes(run: list[list[str]], keyed: dict, copies: dict, rule: str) -> list[frozenset]:
    mapped = [collapse(frozenset(axis), keyed, copies, rule) for axis in run]
    return first_distinct([axis for axis in mapped if axis])


def score_rule(model: Model, runs: dict, units: list[str], rule: str, route_weights: np.ndarray) -> dict:
    """row -> metric -> (units, draws) under one collapse rule, plus the unit item counts."""
    items, keyed, copies = items_of(model, rule)
    weights = item_weights(model, items, keyed, route_weights)
    index = {item: i for i, item in enumerate(items)}
    gaps = [collapse(model.failing_slice(u), keyed, copies, rule) for u in units]
    gap_matrix = membership(gaps, index)
    per_row = {}
    for row, run in runs.items():
        axes = collapsed_axes(run, keyed, copies, rule)
        per_row[row] = run_unit_scores(membership(axes, index), gap_matrix, weights)
    return {"rows": per_row, "unit_items": dict(zip(units, map(len, gaps)))}


# ---------- readings ----------

def label(interval: list[float]) -> str:
    lo, hi = interval
    return "above m23" if lo > 0 else "below m23" if hi < 0 else "not separated"


def ranks(points: dict[str, float]) -> dict[str, int]:
    """1 = highest; rows within TIE of each other share the lower rank number."""
    return {row: 1 + sum(other > p + TIE for other in points.values()) for row, p in points.items()}


def top_reading(rows: dict[str, dict]) -> str:
    others = {r: c for r, c in rows.items() if r != "m23"}
    if any(c["vs_m23"]["label"] == "above m23" for c in others.values()):
        return "m23 passed"
    if any(c["vs_m23"]["delta"] > TIE for c in others.values()):
        return "m23 passed, not shown"
    return "m23 first"


def order_band(tau: float) -> str:
    return "order kept" if tau >= 0.8 else "order partly changed" if tau >= 0.5 else "order changed"


def cell(scored: dict, metric: str, units: list[str]) -> dict:
    draws = {row: s[metric].mean(axis=0) for row, s in scored["rows"].items()}
    points = {row: float(d[0]) for row, d in draws.items()}
    rank = ranks(points)
    rows = {}
    for row, d in draws.items():
        vs = contrast(d, draws["m23"])
        vs["label"] = label(vs["interval"]) if row != "m23" else "m23"
        rows[row] = {"score": points[row], "rank": rank[row], "vs_m23": vs,
                     "per_unit": dict(zip(units, scored["rows"][row][metric][:, 0].tolist()))}
    return {"unit_items": scored["unit_items"], "rows": rows, "top": top_reading(rows)}


def compare(route: dict, pair: dict) -> dict:
    rows = list(route["rows"])
    tau = float(kendalltau([route["rows"][r]["score"] for r in rows], [pair["rows"][r]["score"] for r in rows])[0])
    changed = {r: [route["rows"][r]["vs_m23"]["label"], pair["rows"][r]["vs_m23"]["label"]]
               for r in rows if route["rows"][r]["vs_m23"]["label"] != pair["rows"][r]["vs_m23"]["label"]}
    return {"tau_b": tau, "order": order_band(tau), "top": pair["top"], "route_top": route["top"],
            "label_changes": changed}


# ---------- gates ----------

def same(a: float, b: float, what: str) -> None:
    assert a == b, f"{what}: {a!r} != committed {b!r}"


def close(a: float, b: float, what: str) -> float:
    """For values a different code path wrote (summation order differs): rounding only, gap returned."""
    assert abs(a - b) <= 1e-12, f"{what}: {a!r} != committed {b!r}"
    return abs(a - b)


def gate_identity(model: Model, pool, paths: dict, runs: dict, sets: dict) -> None:
    for name, units in sets.items():
        scored = score_rule(model, runs, units, "route", pool.weights[model.name])
        for row, path in paths.items():
            ref = pooled_row(pool, {model.name: path}, {model.name: units})
            for metric in METRICS:
                got = scored["rows"][row][metric].mean(axis=0)
                assert np.array_equal(got, ref[metric]), f"identity key differs from pooled_row: {row} {name} {metric}"


def gate_h21b(route: dict, primary: list[str]) -> tuple[list[str], dict]:
    checked, gaps = [], {}
    for row in J_ROWS:
        ref = json.loads((j_dir(row) / f"rankavg-{row}-vs-m23.json").read_text())["unit_sets"]
        assert ref["primary"]["units"]["h21b"] == primary, "prereg primary units differ"
        for name in ("named", "primary", "all_rule"):
            for r in (row, "m23", "B3_behaviour", "B3_infraction"):
                for metric in METRICS:
                    same(route[name][metric][r]["score"], ref[name]["rows"][r][metric], f"{row} file {name} {r} {metric}")
            mine, theirs = route[name]["rank_averaged"][row]["vs_m23"], ref[name]["rows"][row]["minus_m23"]
            same(mine["delta"], theirs["delta"], f"{row} {name} minus m23")
            for a, b in zip(mine["interval"], theirs["interval"]):
                same(a, b, f"{row} {name} minus m23 interval")
        checked.append(row)
    for row, stem in (("m23", "m23"), ("m40", "m40"), ("j09", "j09")):
        report = json.loads((H21 / f"h21b/report-{stem}.json").read_text())
        (method,) = [c for c in report["rows"].values() if c["role"] == "method"]
        gaps[row] = close(route["named"]["top10"][row]["score"], method["mean_best"], f"{row} report mean_best")
    return checked, gaps


def gate_h27(route: dict, primary: list[str]) -> float:
    read3 = json.loads((REPO / "results/h27/read3.json").read_text())
    assert read3["primary_units"] == primary, "H27 primary units differ from read3.json"
    for row in ("m23", "m40", "j09", "B3_behaviour", "B3_infraction"):
        for metric in METRICS:
            same(route["primary"][metric][row]["score"], read3["scores"]["rows"][row][metric], f"h27 {row} {metric}")
    d21 = json.loads((H21 / "h27-m15-vs-m23/results.json").read_text())["full_pool"]["row"]
    for metric in METRICS:
        same(route["primary"][metric]["m15-source"]["score"], d21[metric]["S_src"], f"h27 m15-source {metric}")
    d23 = json.loads((H21 / "h27-m15-vs-m23-ci/results.json").read_text())["bootstrap"]["0"]["rank_averaged"]["row"]["G"]
    mine = route["primary"]["rank_averaged"]["m15-source"]["vs_m23"]
    same(mine["delta"], d23["point"], "h27 m15-source minus m23 (D23)")
    # D23 takes the unit mean of per-unit differences, this the difference of unit means: rounding only
    return max(close(a, b, "h27 m15-source minus m23 interval (D23)") for a, b in zip(mine["interval"], d23["interval"]))


# ---------- main ----------

def run_pool(name: str) -> tuple[dict, dict]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    rule_units = units_rule(model)["admitted"]
    sets = {"named": NAMED, "primary": unit_sets(rule_units, [])["primary"],
            "all_rule": unit_sets(rule_units, NAMED)["all_rule"]}
    paths = row_paths(name)
    runs = {}
    for row, path in paths.items():
        (run,) = read_axes(path)
        ids = set(model.ids)
        assert all(any(r in ids for r in axis) for axis in run), f"{name} {row}: an axis has no scored route"
        runs[row] = run
    pool = build_pool({name: model}, DRAWS, SEED)
    gate_identity(model, pool, paths, runs, sets)
    weights = pool.weights[name]
    out = {}
    for set_name, units in sets.items():
        out[set_name] = {}
        for rule in RULES:
            if rule != "route" and set_name == "all_rule":
                continue
            scored = score_rule(model, runs, units, rule, weights)
            for metric in METRICS:
                out[set_name].setdefault(metric, {})[rule] = cell(scored, metric, units)
    route = {s: {m: out[s][m]["route"]["rows"] for m in METRICS} for s in sets}
    gates = {"identity_key_equals_pooled_row": True}
    if name == "h21b":
        gates["j_rows_reproduced_exactly"], gates["report_mean_best_abs_gap"] = gate_h21b(route, sets["primary"])
    else:
        gates["read3_d21_d23_point_reproduced_exactly"] = True
        gates["d23_interval_abs_gap"] = gate_h27(route, sets["primary"])
    out.pop("all_rule")
    summary = {"routes": len(model.routes), "failing": sum(r["failed"] for r in model.routes),
               "units": {k: v for k, v in sets.items() if k != "all_rule"}, "gates": gates,
               "items": {rule: len(items_of(model, rule)[0]) for rule in RULES}}
    return summary, out


def readings(cells: dict) -> dict:
    per_cell = {}
    for set_name, metrics in cells.items():
        for metric, rules in metrics.items():
            for rule in ("any", "majority", "merged"):
                per_cell[f"{set_name}/{metric}/{rule}"] = compare(rules["route"], rules[rule])
    return per_cell


def main() -> None:
    result = {"label": LABEL, "draws": DRAWS, "seed": SEED, "pools": {}}
    for name in POOLS:
        summary, cells = run_pool(name)
        result["pools"][name] = {**summary, "cells": cells, "readings": readings(cells)}
    h21b = result["pools"]["h21b"]["readings"]
    primary = h21b["named/rank_averaged/any"]
    agree = {f"{s}/{m}/{r}": [h21b[f"{s}/{m}/{r}"]["top"], h21b[f"{s}/{m}/{r}"]["order"]] for s, m, r in ROBUSTNESS}
    clear = all(v == [primary["top"], primary["order"]] for v in agree.values())
    h27_top = result["pools"]["h27"]["readings"]["named/rank_averaged/any"]["top"]
    result["locked"] = {"primary_cell": "h21b named/rank_averaged/any", "top": primary["top"],
                        "order": primary["order"], "tau_b": primary["tau_b"],
                        "label_changes": primary["label_changes"], "robustness_cells": agree,
                        "clear": clear, "h27_top": h27_top, "h27_top_differs": h27_top != primary["top"]}
    text = json.dumps(result, indent=1, sort_keys=True)
    (HERE / "results.json").write_text(text + "\n")
    print(json.dumps(result["locked"], indent=1))
    for pool, block in result["pools"].items():
        print(f"\n== {pool}: routes {block['routes']}, failing {block['failing']}, items {block['items']}")
        print("gates:", {k: (v if not isinstance(v, list) else len(v)) for k, v in block["gates"].items()})
        for key, r in block["readings"].items():
            print(f"{key:32s} tau {r['tau_b']:+.3f} {r['order']:22s} {r['top']:24s} changes {r['label_changes']}")


if __name__ == "__main__":
    main()
