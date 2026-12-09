"""Single-seed floor ratios, SimLingo seeds 24 to 28 (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/per-seed-floor/run.py

Every row is refit on each seed's rows with axes.sh, then scored as floor-ratio-ci/run.py's Part 1 scores a pool.
The pooled H21b and H27 points and the recorded seed 24-26 fits are checked first; the run stops if any differs.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ci = load("floor_ratio_ci", REPO / "results/h21/floor-ratio-ci/run.py")
pool_inputs = load("pool_inputs", REPO / "results/h21/robust-h21b/pool_inputs.py")
from chance import method_free_floor, real_pool  # noqa: E402  (put on the path by floor-ratio-ci/run.py)
from score_views import build_pool, load_model, pooled_row, read_axes  # noqa: E402

ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
REFIT_ROWS = ["m23", "m40", "j09", "B3_behaviour"]
FIXED_ROWS = ["B3_infraction"]
FIT_FILES = ["m15-source", "route-L8", "m39-source", "route-L20", "j09", "b3_behaviour", "b3_infraction", "m23", "m40"]
AXES_SH = REPO / "docs/research/experiments/h27-fresh-seeds/axes.sh"
H21B = {"inputs": REPO / "results/savio/f2d-h21b/pooled", "res": REPO / "results/h21/h21b"}
H27 = {"inputs": REPO / "results/savio/f2d-h27/pooled", "res": REPO / "results/savio/f2d-h27/res"}
SEEDS = {24: H21B, 25: H21B, 26: H21B, 27: H27, 28: H27}
IN_SAMPLE, FRESH = (24, 25, 26), (27, 28)
RECORDED_FITS = REPO / "results/h21/robust-h21b"
TOLERANCE = 1e-9


def refit(inputs: Path, axes: Path) -> None:
    subprocess.run(["bash", str(AXES_SH), str(inputs), str(axes)], cwd=REPO, check=True, capture_output=True,
                   env={"PY": sys.executable, "PATH": "/usr/bin:/bin"})


def score(res: Path, axes: Path, draws: int) -> dict:
    """Point (draw 0) and, when draws > 0, floor-ratio-ci Part 1's pair bootstrap with axes and units fixed."""
    model = load_model("p", res / "manifest.json", res / "routes.jsonl", None)
    units = ci.primary_units(model)
    pool = build_pool({"p": model}, ci.DRAWS, 0)
    scores = {row: pooled_row(pool, {"p": axes / f"{stem}.json"}, {"p": units})["rank_averaged"][:draws + 1]
              for row, stem in ROWS.items()}
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing_weights = pool.weights["p"][:, [r["failed"] for r in model.routes]]
    floors = np.array([method_free_floor(failing_gaps, ci.FLOOR_DRAWS, 0)["best_size_mean"]] +
                      [ci.weighted_floor(failing_gaps, failing_weights[b], np.random.default_rng((1, b)))
                       for b in range(1, draws + 1)])
    out = {"routes": len(model.ids), "failing": int(failing_gaps.shape[1]), "pairs": pool.n_pairs,
           "primary_units": units}
    if draws == 0:
        return out | {"floor": float(floors[0]), "ratios": {row: float(s[0] / floors[0]) for row, s in scores.items()}}
    with np.errstate(invalid="ignore"):
        ratios = {row: summary(s / floors) for row, s in scores.items()}
    return out | {"floor": summary(floors), "ratios": ratios}


def summary(values: np.ndarray) -> dict:
    """floor-ratio-ci's summary over the draws where the ratio is defined (deviation D1, report.md): a draw that
    holds none of a unit's failing routes has score 0 and floor 0."""
    defined = np.concatenate([values[:1], values[1:][np.isfinite(values[1:])]])
    return ci.summary(defined) | {"undefined_draws": int(values.size - defined.size)}


def recorded_points() -> dict[str, dict[str, float]]:
    ratios = json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())
    pool_size = json.loads((REPO / "results/h21/pool-size/draws.json").read_text())
    h27_read = json.loads((REPO / "results/h27/read.json").read_text())
    full = next(d for d in pool_size if d["draw"] == "n100-full")
    return {"h21b": {row: v["point"] for row, v in ratios["h21b"]["ratios"].items()} | {"j09": full["ratios"]["j09"]},
            "h27": {row: v["point"] for row, v in ratios["h27"]["ratios"].items()} | {"j09": h27_read["ratios"]["j09"]}}


def pooled_gate(name: str, paths: dict, recorded: dict[str, float], work: Path) -> dict:
    """Gates 1 and 2: refit on the pooled inputs and score; every point must equal the recorded one."""
    axes = work / f"{name}-axes"
    refit(paths["inputs"], axes)
    got = score(paths["res"], axes, 0)
    bad = {row: (got["ratios"][row], recorded[row]) for row in ROWS
           if abs(got["ratios"][row] - recorded[row]) > TOLERANCE}
    if bad:
        raise SystemExit(f"gate {name} failed, (reproduced, recorded): {bad}")
    return {"reproduced": got["ratios"], "recorded": recorded}


def fits_gate(seed: int, axes: Path) -> None:
    """Gate 3: a seed 24-26 refit equals the fit recorded by robust-h21b/commands.sh."""
    recorded = RECORDED_FITS / f"s{seed}/axes"
    differ = [f for f in FIT_FILES if read_axes(axes / f"{f}.json") != read_axes(recorded / f"{f}.json")]
    if differ:
        raise SystemExit(f"gate 3 failed for seed {seed}: {differ} differ from {recorded}")


def one_seed(seed: int, draws: int, work: Path) -> dict:
    paths, d = SEEDS[seed], work / f"s{seed}"
    pool_inputs.subset(paths["inputs"], paths["res"] / "routes.jsonl", paths["res"] / "manifest.json", {seed}, d)
    refit(d, d / "axes")
    for name in ("cache.npz", "cache-w50.npz", "frames.npz"):
        (d / name).unlink()
    if seed in IN_SAMPLE:
        fits_gate(seed, d / "axes")
    out = score(d, d / "axes", draws)
    shutil.rmtree(d)
    print(f"seed {seed} done", flush=True)
    return out


def classify(fresh_points: dict[int, float], in_sample_lower_ends: list[float]) -> dict:
    """The protocol's rule: a fresh seed is unusual if its point is below the lowest in-sample lower end."""
    bar = min(in_sample_lower_ends)
    if not np.isfinite([bar, *fresh_points.values()]).all():
        raise ValueError(f"rule inputs must be finite: {fresh_points}, {in_sample_lower_ends}")
    below = sorted(s for s, p in fresh_points.items() if p < bar)
    if len(below) == len(fresh_points):
        reading = "both unusual"
    else:
        reading = f"one unusual: seed {below[0]}" if below else "neither unusual"
    return {"bar": bar, "below": below, "reading": reading}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    recorded = recorded_points()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        work = Path(tmp)
        with ThreadPoolExecutor(2) as executor:
            gates = {name: executor.submit(pooled_gate, name, paths, recorded[name], work)
                     for name, paths in (("h21b", H21B), ("h27", H27))}
            gates = {name: future.result() for name, future in gates.items()}
        print("gates 1 and 2 passed", flush=True)
        with ThreadPoolExecutor(args.workers) as executor:
            futures = {seed: executor.submit(one_seed, seed, ci.DRAWS, work) for seed in SEEDS}
            seeds = {seed: future.result() for seed, future in futures.items()}
    rule = {row: classify({s: seeds[s]["ratios"][row]["point"] for s in FRESH},
                          [seeds[s]["ratios"][row]["interval"][0] for s in IN_SAMPLE]) for row in ROWS}
    out = {"label": "post hoc, descriptive", "protocol": "results/h21/per-seed-floor/protocol.md",
           "draws": ci.DRAWS, "floor_draws": ci.FLOOR_DRAWS, "refit_rows": REFIT_ROWS, "fixed_rows": FIXED_ROWS,
           "gates": gates | {"recorded_fits_24_26": "equal"}, "seeds": {str(s): v for s, v in seeds.items()},
           "rule": rule}
    (HERE / "ratios.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"rule": rule, "points": {s: {r: round(v["ratios"][r]["point"], 3) for r in ROWS}
                                                for s, v in seeds.items()}}, indent=1))


if __name__ == "__main__":
    main()
