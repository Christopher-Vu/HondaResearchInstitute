"""D38: m23, m40 and m15-source under exact PCA and PCA seeds 1 to 4 (protocol.md, committed first). Post hoc,
descriptive: it replaces no locked result, changes no stored axis and selects no method.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/pca-solver-sensitivity/run.py

The rows are rebuilt with the frozen cache_methods.py and pool_axes.py, run in-process on axes.sh's command lines
(floor-ratio-ci's REFIT list). An arm changes only the PCA call: `--seed` for the seed arms, and for the exact arm the
module's `PCA` name bound to svd_solver="full" while main() runs. Scores, floors and intervals come from
floor-ratio-ci's bootstrap, score_views.pooled_row and top10-secondary's floors; labels from D27's `label`.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
METHODS = REPO / "docs/research/experiments/f2d-dev-simlingo"
LABEL = "post hoc, descriptive; protocol results/h21/pca-solver-sensitivity/protocol.md"
ARMS = {"seed0": ("auto", 0), "exact": ("full", 0), "seed1": ("auto", 1), "seed2": ("auto", 2),
        "seed3": ("auto", 3), "seed4": ("auto", 4)}
ROWS = ("m23", "m40", "m15-source")
SOURCES = ("m15-source", "route-L8", "m39-source", "route-L20")
KEPT_FILES = ("m15-source", "m23", "m40")
HELD, FELL = 1.7, 1.2
LOCKED = {"pool": "h27", "row": "m23", "class": "no_conclusion", "ratio": 1.2706}
TOL = 1e-9
# r32's table (results/h21/code-audit-20261220-r32.md): stored axes kept under exact PCA and PCA seeds 1 to 4.
R32_KEPT = {"h21b": {"m23": [10, 10, 10, 10, 10], "m40": [10, 10, 9, 10, 8]},
            "h27": {"m23": [7, 7, 10, 7, 10], "m40": [10, 9, 5, 5, 9]},
            "h27x3": {"m23": [10, 10, 10, 10, 10], "m40": [9, 9, 6, 9, 10]}}


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


robust = load("h27_three_seed_robust", REPO / "results/h21/h27-three-seed-robust/run.py")
frc, top10 = robust.frc, robust.top10
cache_methods = load("cache_methods", METHODS / "cache_methods.py")
pool_axes = load("pool_axes", METHODS / "pool_axes.py")
from score_views import build_pool, contrast, pooled_row  # noqa: E402

POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "inputs": REPO / "results/savio/f2d-h21b/pooled",
             "axes": REPO / "results/h21/h21b/axes"},
    "h27": {"res": REPO / "results/h27", "inputs": REPO / "results/savio/f2d-h27/pooled",
            "axes": REPO / "results/h27/axes"},
    "h27x3": {"res": REPO / "results/savio/f2d-h27/res3", "inputs": REPO / "results/savio/f2d-h27/pooled3",
              "axes": REPO / "results/h27/axes3"},
}


# Arms ---------------------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def pca_solver(solver: str):
    """Bind cache_methods' PCA to `solver` while the block runs; "auto" leaves the frozen call as it is."""
    original = cache_methods.PCA
    if solver != "auto":
        cache_methods.PCA = partial(original, svd_solver=solver)
    try:
        yield
    finally:
        cache_methods.PCA = original


def run_main(module, argv: list[str]) -> None:
    saved = sys.argv
    sys.argv = [module.__name__, *argv]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            module.main()
    finally:
        sys.argv = saved


def build_arm(inputs: Path, out: Path, arm: str) -> dict[str, list[frozenset]]:
    """axes.sh's lines for the four m03 sources (with the arm's PCA) and the two pooled rows. Writes KEPT_FILES to
    `out`, tagged with the arm, and returns every built file's axis sets (for gate G1)."""
    solver, seed = ARMS[arm]
    with tempfile.TemporaryDirectory() as work:
        for line in frc.REFIT:
            if line[0] not in ("cache_methods.py", "pool_axes.py"):
                continue
            argv = [a.format(**{"in": inputs, "ax": work}) for a in line[1:]]
            if line[0] == "cache_methods.py":
                with pca_solver(solver):
                    run_main(cache_methods, argv + ["--seed", str(seed)])
            else:
                run_main(pool_axes, argv)
        out.mkdir(parents=True, exist_ok=True)
        for stem in KEPT_FILES:
            data = json.loads((Path(work) / f"{stem}.json").read_text())
            data["pca_arm"] = {"arm": arm, "svd_solver": solver, "random_state": seed, "protocol": LABEL}
            (out / f"{stem}.json").write_text(json.dumps(data, indent=1) + "\n")
        return {stem: axis_sets(Path(work) / f"{stem}.json") for stem in SOURCES + ("m23", "m40")}


def axis_sets(path: Path) -> list[frozenset]:
    return [frozenset(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]


def kept(stored: list[frozenset], arm: list[frozenset]) -> int:
    """Stored axes whose route set appears in the arm's list."""
    return sum(axis in set(arm) for axis in stored)


def gate_axes(built: dict[str, list[frozenset]], stored_dir: Path) -> dict[str, bool]:
    """G1: the seed0 arm's sources and rows equal the stored files' axis lists."""
    return {stem: axes == axis_sets(stored_dir / f"{stem}.json") for stem, axes in built.items()}


# Readings ------------------------------------------------------------------------------------------------------------

def prereg_class(ratio: float) -> str:
    """The H27 prereg's bars on a rank-averaged ratio point, no band."""
    return "held" if ratio >= HELD else "fell" if ratio <= FELL else "no_conclusion"


def class_reading(classes: dict[str, str]) -> str:
    """R1: solver-stable if every arm has the seed0 arm's class."""
    return "solver-stable" if all(c == classes["seed0"] for c in classes.values()) else "solver-sensitive"


def point_label(value: float, bar: float, edge: float) -> str:
    if abs(value - bar) <= edge + 1e-12:
        return "edge"
    return "above" if value > bar else "below"


def kind_reading(labels: dict[str, str]) -> str:
    """R2: stable if one label and no edge; sensitive if two different labels clear of the edge; else no reading."""
    clear = {lab for lab in labels.values() if lab != "edge"}
    if len(clear) > 1:
        return "sensitive"
    return "stable" if len(clear) == 1 and "edge" not in labels.values() else "no reading"


def arm_labels(cell: dict) -> dict[str, str]:
    return {"ratio_vs_floor": robust.label(cell["ratio"]["interval"], 1, robust.RATIO_EDGE),
            "rank_averaged_vs_B3_behaviour": robust.label(cell["rank_averaged"]["minus_B3_behaviour"]["interval"], 0,
                                                          robust.SCORE_EDGE),
            "top10_vs_B3_behaviour": robust.label(cell["top10"]["minus_B3_behaviour"]["interval"], 0,
                                                  robust.SCORE_EDGE),
            "top10_ratio_point": point_label(cell["top10"]["ratio"], 1, robust.RATIO_EDGE)}


# Scoring -------------------------------------------------------------------------------------------------------------

def score_pool(name: str, arm_root: Path) -> dict:
    paths = POOLS[name]
    stored_summary, draws = frc.bootstrap({"res": paths["res"], "axes": paths["axes"]})
    model, units, floors = draws["model"], draws["units"], draws["floors"]
    pool = build_pool({"p": model}, frc.DRAWS, 0)
    assert np.array_equal(pool.weights["p"], draws["weights"]), "pool weights differ from floor-ratio-ci's"
    floor_top = top10.floors(model, units)
    assert abs(floor_top["rank_averaged"]["best_size_mean"] - floors[0]) < TOL, "floors disagree"
    rival = pooled_row(pool, {"p": paths["axes"] / "b3_behaviour.json"}, {"p": units})
    arms, ratio_draws = {}, {}
    for arm in ARMS:
        arms[arm] = {}
        for row in ROWS:
            s = pooled_row(pool, {"p": arm_root / arm / f"{row}.json"}, {"p": units})
            ratio_draws[(arm, row)] = s["rank_averaged"] / floors
            cell = {"ratio": frc.summary(ratio_draws[(arm, row)])}
            for m in top10.METRICS:
                cell[m] = {"score": float(s[m][0]), "minus_B3_behaviour": contrast(s[m], rival[m])}
            cell["top10"]["ratio"] = cell["top10"]["score"] / floor_top["top10"]["best_size_mean"]
            cell["class"] = prereg_class(cell["ratio"]["point"])
            cell["labels"] = arm_labels(cell)
            arms[arm][row] = cell
    exact_minus_seed0 = {row: frc.summary(ratio_draws[("exact", row)] - ratio_draws[("seed0", row)]) for row in ROWS}
    return {"routes": len(model.ids), "failing": stored_summary["failing"], "primary_units": units,
            "floor": stored_summary["floor"], "floor_top10": top10.floor_summary(floor_top["top10"]),
            "stored_summary": stored_summary, "arms": arms, "exact_minus_seed0": exact_minus_seed0}


def gate_scores(name: str, scored: dict) -> dict[str, bool]:
    """G2: the stored and seed0-rebuilt numbers equal the records."""
    ratios = json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())
    seed_pairs = json.loads((REPO / "results/h21/h27-seed-pairs/results.json").read_text())
    top = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())
    d27 = json.loads((REPO / "results/h21/h27-three-seed-robust/results.json").read_text())
    recorded = {"h21b": ratios["h21b"], "h27": ratios["h27"],
                "h27x3": seed_pairs["cells"]["primary"]["s27-28-29"]}[name]
    recorded_top = {"h21b": top["h21b"], "h27": top["h27"], "h27x3": d27["B"]["three_seed"]}[name]
    summary = scored["stored_summary"]
    seed0 = scored["arms"]["seed0"]
    out = {"floor_ratio_ci": robust.same_numbers({k: summary[k] for k in recorded}, recorded),
           "seed0_ratio": all(robust.same_numbers(seed0[r]["ratio"], recorded["ratios"][r]) for r in ("m23", "m40")),
           "floor_top10": robust.close(scored["floor_top10"]["best_size_mean"],
                                       recorded_top["floor"]["top10"]["best_size_mean"])}
    for row in ("m23", "m40"):
        for m in top10.METRICS:
            want = recorded_top["rows"][row][m]
            got = seed0[row][m]
            out[f"{row}_{m}"] = (robust.close(got["score"], want["score"]) and
                                 robust.same_numbers(got["minus_B3_behaviour"], want["minus_B3_behaviour"]))
    return out


def readings(scored: dict) -> dict:
    out = {}
    for row in ROWS:
        arms = {arm: scored["arms"][arm][row] for arm in ARMS}
        points = [c["ratio"]["point"] for c in arms.values()]
        interval = arms["seed0"]["ratio"]["interval"]
        out[row] = {"classes": {a: c["class"] for a, c in arms.items()},
                    "R1": class_reading({a: c["class"] for a, c in arms.items()}),
                    "R2": {kind: {"labels": {a: c["labels"][kind] for a, c in arms.items()},
                                  "reading": kind_reading({a: c["labels"][kind] for a, c in arms.items()})}
                           for kind in arms["seed0"]["labels"]},
                    "R3": {"ratio_points": {a: c["ratio"]["point"] for a, c in arms.items()},
                           "ratio_range": [min(points), max(points)], "range_width": max(points) - min(points),
                           "seed0_interval_width": interval[1] - interval[0],
                           "exact_minus_seed0": scored["exact_minus_seed0"][row]}}
    return out


def cross_check(name: str, arm_root: Path) -> dict:
    stored = POOLS[name]["axes"]
    counts = {row: [kept(axis_sets(stored / f"{row}.json"), axis_sets(arm_root / arm / f"{row}.json"))
                    for arm in ARMS if arm != "seed0"] for row in ROWS}
    return {"kept": counts, "r32": R32_KEPT[name],
            "equals_r32": {row: counts[row] == R32_KEPT[name][row] for row in R32_KEPT[name]}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    parser.add_argument("--axes", type=Path, default=HERE / "axes")
    args = parser.parse_args()
    out = {"label": LABEL, "arms": {a: {"svd_solver": s, "random_state": r} for a, (s, r) in ARMS.items()},
           "draws": frc.DRAWS, "bars": {"held": HELD, "fell": FELL}, "pools": {}}
    for name, paths in POOLS.items():
        built = {arm: build_arm(paths["inputs"], args.axes / name / arm, arm) for arm in ARMS}
        g1 = gate_axes(built["seed0"], paths["axes"])
        if not all(g1.values()):
            raise SystemExit(f"G1 failed on {name}: {g1}")
        scored = score_pool(name, args.axes / name)
        g2 = gate_scores(name, scored)
        if not all(g2.values()):
            raise SystemExit(f"G2 failed on {name}: {g2}")
        scored.pop("stored_summary")
        pool_out = {**scored, "gates": {"G1": g1, "G2": g2}, "readings": readings(scored),
                    "cross_check": cross_check(name, args.axes / name)}
        out["pools"][name] = pool_out
        print(name, json.dumps({r: [c["R1"], {k: v["reading"] for k, v in c["R2"].items()}]
                                for r, c in pool_out["readings"].items()}), flush=True)
    locked = out["pools"][LOCKED["pool"]]["arms"]["seed0"][LOCKED["row"]]
    g3 = locked["class"] == LOCKED["class"] and abs(locked["ratio"]["point"] - LOCKED["ratio"]) < 5e-5
    if not g3:
        raise SystemExit(f"G3 failed: {locked['class']} {locked['ratio']['point']}")
    out["G3"] = g3
    out["headline"] = out["pools"][LOCKED["pool"]]["readings"][LOCKED["row"]]["R1"]
    print("headline", out["headline"], flush=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
