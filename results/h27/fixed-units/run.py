"""H27 fixed-units rescore (protocol.md here): both fresh pools scored on three fixed unit sets.

    python results/h27/fixed-units/run.py --data ~/autoresearch-local/data/results/savio/f2d-h27 --output results.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/research/experiments/h27-fresh-seeds"))
import read  # noqa: E402  (also puts score_views and chance on the path)
from chance import method_free_floor, real_pool  # noqa: E402
from score_views import build_pool, load_model, score_unit_set  # noqa: E402

SHARED = ["F2D_BadParking", "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad"]
UNIT_SETS = {
    "U7": ["F2D_Animals", "F2D_BadParking", "F2D_ConstructionPedestrian", "F2D_ConstructionPermutations",
           "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad"],
    "U5": SHARED + ["F2D_RightConstruction"],
    "U4": SHARED,
}
CHECKS = {("two_seed", "U7"): "read.json", ("three_seed", "U5"): "read3.json"}
TOLERANCE = 0.005


def score_cell(model, pool, axes: Path, units: list[str]) -> dict:
    paths = {name: axes / f"{stem}.json" for name, stem in read.ROWS.items()}
    paths = {name: path for name, path in paths.items() if path.exists()}
    table = score_unit_set(pool, {name: {"h27": path} for name, path in paths.items()}, {"h27": units}, "B3_behaviour")
    floor = method_free_floor(real_pool(model, units)["failing_gaps"], read.DRAWS, 0)["best_size_mean"]
    return {"floor": floor,
            "scores": {name: cell["rank_averaged"] for name, cell in table["rows"].items()},
            "ratios": {name: cell["rank_averaged"] / floor for name, cell in table["rows"].items()},
            "minus_B3_behaviour": {name: cell.get("minus_B3_behaviour") for name, cell in table["rows"].items()}}


def check(cells: dict) -> dict:
    out = {}
    for (pool_name, unit_name), reference in CHECKS.items():
        expected = json.loads((REPO / "results/h27" / reference).read_text())["ratios"]
        got = cells[pool_name][unit_name]["ratios"]
        missing = sorted(set(expected) - set(got))
        gaps = {name: abs(got[name] - expected[name]) for name in expected if name in got}
        worst = max(gaps.values(), default=float("inf"))
        out[f"{pool_name}/{unit_name} vs {reference}"] = {"max_gap": worst, "missing_rows": missing,
                                                          "ok": not missing and worst <= TOLERANCE}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pools = {"two_seed": (args.data / "res", REPO / "results/h27/axes"),
             "three_seed": (args.data / "res3", REPO / "results/h27/axes3")}
    cells = {}
    for pool_name, (res, axes) in pools.items():
        model = load_model("h27", res / "manifest.json", res / "routes.jsonl", None)
        pool = build_pool({"h27": model}, read.DRAWS, 0)
        cells[pool_name] = {unit_name: score_cell(model, pool, axes, units) for unit_name, units in UNIT_SETS.items()}
        for unit_name, cell in cells[pool_name].items():
            ratios = " ".join(f"{name} {cell['ratios'][name]:.2f}" for name in ("m23", "m40", "B3_infraction", "B3_behaviour"))
            print(f"{pool_name:10s} {unit_name} floor {cell['floor']:.4f} {ratios}", flush=True)
    checks = check(cells)
    print(json.dumps(checks))
    args.output.write_text(json.dumps({"protocol": "results/h27/fixed-units/protocol.md", "unit_sets": UNIT_SETS,
                                       "checks": checks, "cells": cells}, indent=1,
                                      default=lambda x: x.tolist() if isinstance(x, np.ndarray) else str(x)) + "\n")


if __name__ == "__main__":
    main()
