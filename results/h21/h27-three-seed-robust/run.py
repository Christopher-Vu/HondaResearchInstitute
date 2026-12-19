"""D27: three earlier H27 checks on the three-seed H27 pool (protocol.md, committed first). Post hoc, descriptive: it
changes no locked reading and selects no method.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-three-seed-robust/run.py

Part A reuses floor-ratio-ci's bootstrap, Part B top10-secondary's scoring and readings, Part C h27-unit-decomp's
decomposition; each is imported unchanged. New here: the labels with an edge band and the agree/differ rules.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-robust/protocol.md"
THREE = {"res": REPO / "results/savio/f2d-h27/res3", "axes": REPO / "results/h27/axes3"}
TWO = {"res": REPO / "results/h27", "axes": REPO / "results/h27/axes"}
READ3 = REPO / "results/h27/read3.json"
RATIO_EDGE, SCORE_EDGE = 0.02, 0.002
SMALL_CHANGE = 0.10
SMALL_AXIS = 10
PEDESTRIANS = "F2D_PedestriansOnRoad"
TOL = 1e-9


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


frc = load("floor_ratio_ci", REPO / "results/h21/floor-ratio-ci/run.py")
top10 = load("top10_secondary", REPO / "results/h21/top10-secondary/run.py")
unit_decomp = load("h27_unit_decomp", REPO / "results/h21/h27-unit-decomp/run.py")
from score_views import contrast, load_model, pair_key, unit_sets, units_rule  # noqa: E402


def label(interval: list[float], bar: float, edge: float) -> str:
    """above / below the bar, edge when an end is within `edge` of it, includes when it crosses it."""
    low, high = interval
    if min(abs(low - bar), abs(high - bar)) <= edge + 1e-12:   # inclusive despite float rounding
        return "edge"
    return "above" if low > bar else "below" if high < bar else "includes"


def compare(three: object, two: object) -> str:
    if "edge" in (three, two) or "no reading" in (three, two):
        return "no reading"
    return "agrees" if three == two else "differs"


def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def same_numbers(a, b) -> bool:
    """Deep equality with floats compared to TOL."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same_numbers(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(map(same_numbers, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and close(float(a), float(b))
    return a == b


def three_model():
    return load_model("h27x3", THREE["res"] / "manifest.json", THREE["res"] / "routes.jsonl", None)


def assert_paired(model_a, model_b) -> list[str]:
    """build_pool sorts each pool's pair keys; identical lists mean draw b gives each pair the same count in both."""
    pairs_a, pairs_b = (sorted({pair_key(r) for r in m.routes}) for m in (model_a, model_b))
    if pairs_a != pairs_b:
        raise SystemExit(f"pair keys differ: {sorted(set(pairs_a) ^ set(pairs_b))[:5]}")
    return pairs_a


# Part A ------------------------------------------------------------------------------------------------------------

def part_a() -> dict:
    read3 = json.loads(READ3.read_text())
    seed_pairs = json.loads((REPO / "results/h21/h27-seed-pairs/results.json").read_text())
    recorded = json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())
    three, three_draws = frc.bootstrap(THREE)
    h21b, h21b_draws = frc.bootstrap(frc.H21B)
    gates = {"points_equal_read3": all(close(three["ratios"][r]["point"], read3["ratios"][r]) for r in frc.ROWS),
             "equal_seed_pairs": same_numbers({k: three[k] for k in ("routes", "failing", "primary_units", "floor",
                                                                     "ratios")},
                                              seed_pairs["cells"]["primary"]["s27-28-29"]),
             "h21b_equal_floor_ratio_ci": same_numbers(h21b, recorded["h21b"])}
    if not all(gates.values()):
        raise SystemExit(f"Part A gate failed: {gates}")
    pairs = assert_paired(three_draws["model"], h21b_draws["model"])
    out = {"gates": gates, "paired_pairs": len(pairs), "three_seed": three, "h21b": h21b, "rows": {}}
    for row in frc.ROWS:
        difference = frc.summary(three_draws["ratios"][row] - h21b_draws["ratios"][row])
        two_floor = recorded["h27"]["ratios"][row]["interval"]
        two_h21b = recorded["h27_minus_h21b_67"][row]["interval"]
        labels = {"floor": label(three["ratios"][row]["interval"], 1, RATIO_EDGE),
                  "h21b": label(difference["interval"], 0, RATIO_EDGE)}
        two_labels = {"floor": label(two_floor, 1, RATIO_EDGE), "h21b": label(two_h21b, 0, RATIO_EDGE)}
        out["rows"][row] = {
            "three_seed_ratio": three["ratios"][row],
            "three_seed_bias": three["ratios"][row]["median"] - three["ratios"][row]["point"],
            "three_minus_h21b": difference,
            "two_seed_ratio": recorded["h27"]["ratios"][row],
            "two_seed_d1_refit_ratio": recorded["deviation_d1_h27_refit"]["h27"][row],
            "two_minus_h21b_67": recorded["h27_minus_h21b_67"][row],
            "labels": {"three_seed": labels, "two_seed": two_labels},
            "readings": {k: compare(labels[k], two_labels[k]) for k in labels}}
    return out


# Part B ------------------------------------------------------------------------------------------------------------

def separation(interval: list[float]) -> int | str:
    lab = label(interval, 0, SCORE_EDGE)
    return {"above": 1, "below": -1, "includes": 0}.get(lab, "edge")


def partial_order_label(pairs: list[dict]) -> dict:
    """B2: metric-sensitive if a pair is separated under one metric only (no edge), metric-stable if none is and
    no interval is edge, otherwise no reading."""
    changed, edge = [], []
    for p in pairs:
        seps = {m: separation(p[m]["interval"]) for m in top10.METRICS}
        if "edge" in seps.values():
            edge.append([p["a"], p["b"]])
        elif seps["rank_averaged"] != seps["top10"]:
            changed.append({"a": p["a"], "b": p["b"], **seps})
    result = "metric-sensitive" if changed else "no reading" if edge else "metric-stable"
    return {"label": result, "changed": changed, "edge_pairs": edge}


def above_rival(rows: dict, metric: str) -> dict:
    """B3: rows whose interval against B3-behaviour is separated above 0; no reading if any is edge."""
    labels = {r: label(c[metric]["minus_" + top10.RIVAL]["interval"], 0, SCORE_EDGE)
              for r, c in rows.items() if r != top10.RIVAL}
    edge = sorted(r for r, lab in labels.items() if lab == "edge")
    return {"rows": sorted(r for r, lab in labels.items() if lab == "above"), "edge_rows": edge}


def floor_crossings(rows: dict) -> dict:
    """B4: rows above ratio 1 under one metric and not the other; edge if any ratio is within 0.02 of 1."""
    crossing = sorted(r for r, c in rows.items() if (c["rank_averaged"]["ratio"] > 1) != (c["top10"]["ratio"] > 1))
    edge = sorted(r for r, c in rows.items() if any(abs(c[m]["ratio"] - 1) <= RATIO_EDGE for m in top10.METRICS))
    return {"rows": crossing, "edge_rows": edge}


def b_labels(described: dict) -> dict:
    rows, pairs = described["rows"], described["pairs"]
    return {"B1_point_swaps": sorted(map(sorted, described["readings"]["point_swaps"])),
            "B2_partial_order": partial_order_label(pairs),
            "B3_above_rival": {m: above_rival(rows, m) for m in top10.METRICS},
            "B4_floor_crossings": floor_crossings(rows)}


def set_reading(three: dict, two: dict) -> str:
    if three["edge_rows"] or two["edge_rows"]:
        return "no reading"
    return "agrees" if three["rows"] == two["rows"] else "differs"


def b_readings(three: dict, two: dict) -> dict:
    return {"B1_point_swaps": "agrees" if three["B1_point_swaps"] == two["B1_point_swaps"] else "differs",
            "B2_partial_order": compare(three["B2_partial_order"]["label"], two["B2_partial_order"]["label"]),
            "B3_above_rival": {m: set_reading(three["B3_above_rival"][m], two["B3_above_rival"][m])
                               for m in top10.METRICS},
            "B4_floor_crossings": set_reading(three["B4_floor_crossings"], two["B4_floor_crossings"])}


def part_b() -> dict:
    read3 = json.loads(READ3.read_text())
    model = three_model()
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    assert units == read3["primary_units"], units
    paths = {row: THREE["axes"] / f"{stem}.json" for row, stem in top10.STEMS.items()}
    arrays = top10.row_arrays("h27x3", model, units, paths)
    floor = top10.floors(model, units)
    for row, cell in read3["scores"]["rows"].items():
        for m in top10.METRICS:
            assert close(arrays[row][m][0], cell[m]), ("B gate", row, m)
    m23 = contrast(arrays["m23"]["rank_averaged"], arrays[top10.RIVAL]["rank_averaged"])
    want = read3["scores"]["rows"]["m23"]["minus_" + top10.RIVAL]
    assert close(m23["delta"], want["delta"]) and all(map(close, m23["interval"], want["interval"])), "B gate m23"
    assert close(floor["rank_averaged"]["best_size_mean"], read3["floor"]["best_size_mean"]), "B gate floor"
    described = top10.describe("h27x3", model, units, arrays, floor)
    two = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())["h27"]
    labels = {"three_seed": b_labels(described), "two_seed": b_labels(two)}
    return {"gate_passed": True, "three_seed": described, "labels": labels,
            "readings": b_readings(labels["three_seed"], labels["two_seed"])}


# Part C ------------------------------------------------------------------------------------------------------------

def carrier_label(reading: dict) -> list:
    """The carriers rule as a comparable label: [the one unit or None, whether the unit-set change carries it]."""
    return [reading["one_unit"], reading["unit_set_carries"]]


def axis_label(cell: dict) -> dict:
    """C-axis: small (at most 10 routes) or large; one-pair if at least half its failing unit routes share a pair."""
    counts = Counter(cell["overlap_pairs"])
    top_pair, top_count = counts.most_common(1)[0] if counts else (None, 0)
    return {"size": "small" if cell["best_axis_size"] <= SMALL_AXIS else "large",
            "one_pair": bool(cell["overlap"]) and 2 * top_count >= cell["overlap"],
            "top_pair": top_pair, "top_pair_routes": top_count, "rank": cell["best_rank"],
            "axis_routes": cell["best_axis_size"], "overlap": cell["overlap"], "failing_slice": cell["failing_slice"]}


def decompose_rows(ref: dict, new: dict) -> dict:
    out = {}
    for row in unit_decomp.ROWS:
        u_ref = {u: c["rank_averaged"] for u, c in ref["rows"][row]["units"].items()}
        u_new = {u: c["rank_averaged"] for u, c in new["rows"][row]["units"].items()}
        d = unit_decomp.decompose(u_ref, u_new, ref["primary"], new["primary"], ref["floor"]["joint"],
                                  new["floor"]["joint"])
        d["level_timing"] = {c: unit_decomp.level_timing(ref["rows"][row]["units"][c], new["rows"][row]["units"][c])
                             for c in d["common"]}
        d["reading"] = unit_decomp.carriers(d)
        out[row] = d
    return out


def gate_three(described: dict) -> None:
    read3 = json.loads(READ3.read_text())
    assert described["primary"] == read3["primary_units"], described["primary"]
    assert close(described["floor"]["joint"], read3["floor"]["best_size_mean"]), "C gate floor"
    for row, cell in described["rows"].items():
        recorded = read3["scores"]["rows"][row]
        assert close(cell["score"], recorded["rank_averaged"]), ("C gate", row)
        for unit in described["primary"]:
            assert close(cell["units"][unit]["rank_averaged"], recorded["per_unit"][f"h27:{unit}"]), (row, unit)


def part_c() -> dict:
    sprint = json.loads((unit_decomp.H21B / "report-m23.json").read_text())
    named, decoys = sorted(sprint["gaps"]), sorted(sprint["decoys"])
    models = {"h21b": load_model("h21b", unit_decomp.H21B / "manifest.json", unit_decomp.H21B / "routes.jsonl", None),
              "h27": load_model("h27", TWO["res"] / "manifest.json", TWO["res"] / "routes.jsonl", None),
              "h27x3": three_model()}
    axes = {"h21b": unit_decomp.H21B / "axes", "h27": TWO["axes"], "h27x3": THREE["axes"]}
    primaries = {u for m in models.values() for u in unit_sets(units_rule(m)["admitted"], [])["primary"]}
    described_units = sorted(set(named) | set(decoys) | primaries)
    pools = {name: unit_decomp.describe_pool(model, axes[name], described_units, own_best=True)
             for name, model in models.items()}
    unit_decomp.gate("h21b", pools["h21b"])
    unit_decomp.gate("h27", pools["h27"])
    gate_three(pools["h27x3"])
    recorded = json.loads((REPO / "results/h21/h27-unit-decomp/decomp.json").read_text())
    two_seed = decompose_rows(pools["h21b"], pools["h27"])
    recorded_ok = {"pools": all(same_numbers(pools[p], recorded["pools"][p]) for p in ("h21b", "h27")),
                   "decomposition": same_numbers(two_seed, recorded["decomposition"])}
    if not all(recorded_ok.values()):
        raise SystemExit(f"Part C does not reproduce decomp.json: {recorded_ok}")
    three_seed = decompose_rows(pools["h21b"], pools["h27x3"])
    between = decompose_rows(pools["h27"], pools["h27x3"])
    readings = {}
    for row in unit_decomp.ROWS:
        three, two = three_seed[row], two_seed[row]
        small = abs(three["total"]) < SMALL_CHANGE or abs(two["total"]) < SMALL_CHANGE
        same = carrier_label(three["reading"]) == carrier_label(two["reading"])
        readings[row] = {"three_seed": carrier_label(three["reading"]), "two_seed": carrier_label(two["reading"]),
                         "sign": {"three_seed": float(np.sign(three["total"])), "two_seed": float(np.sign(two["total"]))},
                         "reading": "no reading" if small else "agrees" if same else "differs",
                         "two_to_three": carrier_label(between[row]["reading"])}
    axis = {name: axis_label(pools[name]["rows"]["m23"]["units"][PEDESTRIANS]) for name in pools}
    axis_reading = {ref: {k: "agrees" if axis["h27x3"][k] == axis[ref][k] else "differs" for k in ("size", "one_pair")}
                    for ref in ("h21b", "h27")}
    return {"gate_passed": True, "reproduces_decomp_json": recorded_ok, "described_units": described_units,
            "pools": pools, "decomposition": {"h21b_to_two_seed": two_seed, "h21b_to_three_seed": three_seed,
                                              "two_to_three_seed": between},
            "carrier_readings": readings, "pedestrians_axis": axis, "pedestrians_axis_readings": axis_reading}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    a = part_a()
    print("A", json.dumps({r: c["readings"] for r, c in a["rows"].items()}), flush=True)
    b = part_b()
    print("B", json.dumps(b["readings"]), flush=True)
    c = part_c()
    print("C", json.dumps(c["carrier_readings"]), json.dumps(c["pedestrians_axis_readings"]), flush=True)
    out = {"label": LABEL, "draws": frc.DRAWS, "seed": 0, "ratio_edge": RATIO_EDGE, "score_edge": SCORE_EDGE,
           "small_change": SMALL_CHANGE, "A": a, "B": b, "C": c}
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
