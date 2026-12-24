"""D44: H27b's m23, m40 and m15-source under exact PCA and PCA seeds 1 to 4 (protocol.md, committed first). Post hoc.
Reuses D38's code on the pool of seeds 30 + 31.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27b-pca-solver/run.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA = REPO / "results/savio/f2d-h27"
POOL = {"res": DATA / "res-s30-31", "inputs": DATA / "pooled-s30-31", "axes": DATA / "axes-s30-31"}
CARRIER = "F2D_PedestriansOnRoad"
CLASS = {"held": "high", "fell": "low", "no_conclusion": "no_conclusion"}

spec = importlib.util.spec_from_file_location("d38", REPO / "results/h21/pca-solver-sensitivity/run.py")
d38 = importlib.util.module_from_spec(spec)
sys.modules["d38"] = d38
spec.loader.exec_module(d38)


def build(arm: str) -> dict:
    return d38.build_arm(POOL["inputs"], HERE / "axes" / arm, arm)


def point_scores(model, units: list[str], path: Path) -> dict[str, float]:
    """Each unit's rank-averaged score alone, from the point row of a one-draw pool."""
    weights = np.ones(len(model.ids))
    pool = d38.frc.one_draw_pool(model, weights)
    return {u: float(d38.pooled_row(pool, {"p": path}, {"p": [u]})["rank_averaged"][0]) for u in units}


def main() -> None:
    with ProcessPoolExecutor(4) as workers:
        built = dict(zip(d38.ARMS, workers.map(build, d38.ARMS)))
    g1 = d38.gate_axes(built["seed0"], POOL["axes"])
    if not all(g1.values()):
        raise SystemExit(f"G1 failed: {g1}")
    stored, draws = d38.frc.bootstrap({"res": POOL["res"], "axes": POOL["axes"]})
    model, units, floors = draws["model"], draws["units"], draws["floors"]
    pool = d38.build_pool({"p": model}, d38.frc.DRAWS, 0)
    assert np.array_equal(pool.weights["p"], draws["weights"])
    recorded = json.loads((REPO / "results/h27b/results.json").read_text())["pools"]["s30-31"]["primary"]["ratios"]
    rest = [u for u in units if u != CARRIER]
    rest_floor = d38.top10.floors(model, rest)["rank_averaged"]["best_size_mean"]
    arms = {}
    for arm in d38.ARMS:
        arms[arm] = {}
        for row in d38.ROWS:
            path = HERE / "axes" / arm / f"{row}.json"
            ratio = d38.frc.summary(d38.pooled_row(pool, {"p": path}, {"p": units})["rank_averaged"] / floors)
            per_unit = point_scores(model, units, path)
            arms[arm][row] = {"ratio": ratio, "class": CLASS[d38.prereg_class(ratio["point"])], "per_unit": per_unit,
                              "ratio_without_carrier": float(np.mean([per_unit[u] for u in rest])) / rest_floor,
                              "stored_axes_kept": d38.kept(d38.axis_sets(POOL["axes"] / f"{row}.json"),
                                                           d38.axis_sets(path))}
    g2 = {row: d38.robust.same_numbers(arms["seed0"][row]["ratio"], recorded[row]) for row in ("m23", "m40")}
    if not all(g2.values()):
        raise SystemExit(f"G2 failed: {g2}")
    classes = {arm: arms[arm]["m23"]["class"] for arm in arms}
    reading = "solver-stable" if set(classes.values()) == {"high"} else "solver-sensitive"
    out = {"label": "post hoc, descriptive", "routes": len(model.ids), "units": units, "gates": {"G1": g1, "G2": g2},
           "floor_without_carrier": rest_floor, "R1": {"classes": classes, "reading": reading}, "arms": arms}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print("R1", reading, classes)
    for arm, rows in arms.items():
        for row, c in rows.items():
            low, high = c["ratio"]["interval"]
            print(f"{arm:6s} {row:11s} {c['ratio']['point']:.3f} [{low:.3f}, {high:.3f}] kept {c['stored_axes_kept']:2d} "
                  f"carrier {c['per_unit'][CARRIER]:.3f} without {c['ratio_without_carrier']:.3f}")


if __name__ == "__main__":
    main()
