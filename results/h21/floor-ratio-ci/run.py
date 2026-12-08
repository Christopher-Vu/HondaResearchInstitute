"""Bootstrap intervals for floor ratios (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/floor-ratio-ci/run.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for folder in ("rescore-final", "chance-floor"):
    sys.path.insert(0, str(REPO / "results/h21" / folder))
from chance import floor_sizes, method_free_floor, real_pool  # noqa: E402
from score_views import AXIS_BUDGET, Model, build_pool, load_model, pair_key, pooled_row, unit_sets, units_rule  # noqa: E402

_spec = importlib.util.spec_from_file_location("pool_size_run", REPO / "results/h21/pool-size/run.py")
pool_size_run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pool_size_run)
ROWS = {"m23": "m23", "m40": "m40", "B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour"}
DRAWS = 2000
FLOOR_DRAWS = 2000
MATCHED_PAIRS = 67
FPC_STRETCH = 1 / np.sqrt(1 - MATCHED_PAIRS / 100)
H21B = {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes"}
H27 = {"res": REPO / "results/h27", "axes": REPO / "results/h27/axes"}
H21B_INPUTS = REPO / "results/savio/f2d-h21b/pooled"
POOL_SIZE_DRAWS = REPO / "results/h21/pool-size/draws.json"
D = "docs/research/experiments/f2d-dev-simlingo"
# The lines of docs/research/experiments/h27-fresh-seeds/axes.sh that build the four rows, unchanged.
REFIT = [
    ["cache_methods.py", "{in}/cache-w50.npz", "--method", "m03", "--layer", "8", "--name", "m15-source",
     "--output", "{ax}/m15-source.json"],
    ["cache_methods.py", "{in}/cache.npz", "--method", "m03", "--summary", "route", "--layer", "8", "--name",
     "route-L8", "--output", "{ax}/route-L8.json"],
    ["cache_methods.py", "{in}/cache-w50.npz", "--method", "m03", "--layer", "8", "--dims", "64", "--name",
     "m39-source", "--output", "{ax}/m39-source.json"],
    ["cache_methods.py", "{in}/cache.npz", "--method", "m03", "--summary", "route", "--layer", "20", "--name",
     "route-L20", "--output", "{ax}/route-L20.json"],
    ["b3_behaviour.py", "{in}/cache.npz", "--output", "{ax}/b3_behaviour.json"],
    ["b3_infractions.py", "{in}/cache.npz", "--output", "{ax}/b3_infraction.json"],
    ["pool_axes.py", "--name", "m23-w50L8+routeL8", "--source", "{ax}/m15-source.json", "--source",
     "{ax}/route-L8.json", "--output", "{ax}/m23.json"],
    ["pool_axes.py", "--name", "m40-w50L8pca64+routeL20", "--source", "{ax}/m39-source.json", "--source",
     "{ax}/route-L20.json", "--output", "{ax}/m40.json"],
]


def random_axes_scores(order: np.ndarray, size: int, gaps: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Null 2 on a weighted pool. order (draws, m) holds one permutation per draw; axis k takes positions
    k*size .. (k+1)*size - 1. gaps (units, m) bool, weights (m,). Returns the score of each draw."""
    draws, m = order.shape
    label = np.full((draws, m), AXIS_BUDGET)
    np.put_along_axis(label, order[:, :AXIS_BUDGET * size], np.repeat(np.arange(AXIS_BUDGET), size)[None], axis=1)
    onehot = (label[:, None, :] == np.arange(AXIS_BUDGET)[None, :, None]).astype(float)
    weighted_gaps = gaps * weights
    inter = onehot @ weighted_gaps.T
    union = (onehot @ weights)[:, :, None] + weighted_gaps.sum(axis=1)[None, None] - inter
    jaccard = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    return np.maximum.accumulate(jaccard, axis=1).mean(axis=(1, 2))


def weighted_floor(failing_gaps: np.ndarray, weights: np.ndarray, rng: np.random.Generator) -> float:
    """Best-size floor over the failing routes present (weight > 0), Jaccard weighted by pair counts."""
    present = weights > 0
    gaps, w = failing_gaps[:, present], weights[present]
    order = np.argsort(rng.random((FLOOR_DRAWS, w.size)), axis=1)
    sizes, _ = floor_sizes(w.size)
    return max(float(random_axes_scores(order, s, gaps, w).mean()) for s in sizes)


def primary_units(model: Model) -> list[str]:
    return unit_sets(units_rule(model)["admitted"], [])["primary"]


def row_scores(model: Model, units: list[str], axes: Path, draws: int) -> tuple[dict[str, np.ndarray], np.ndarray]:
    pool = build_pool({"p": model}, draws, 0)
    scores = {row: pooled_row(pool, {"p": axes / f"{stem}.json"}, {"p": units})["rank_averaged"]
              for row, stem in ROWS.items()}
    return scores, pool.weights["p"]


def summary(values: np.ndarray) -> dict:
    return {"point": float(values[0]), "median": float(np.median(values[1:])),
            "interval": [float(np.percentile(values[1:], 2.5)), float(np.percentile(values[1:], 97.5))]}


def bootstrap(paths: dict) -> tuple[dict, dict[str, np.ndarray]]:
    model = load_model("p", paths["res"] / "manifest.json", paths["res"] / "routes.jsonl", None)
    units = primary_units(model)
    scores, weights = row_scores(model, units, paths["axes"], DRAWS)
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing_weights = weights[:, [r["failed"] for r in model.routes]]
    floors = np.array([method_free_floor(failing_gaps, FLOOR_DRAWS, 0)["best_size_mean"]] +
                      [weighted_floor(failing_gaps, failing_weights[b], np.random.default_rng((1, b)))
                       for b in range(1, DRAWS + 1)])
    ratios = {row: s / floors for row, s in scores.items()}
    out = {"routes": len(model.ids), "failing": int(failing_gaps.shape[1]), "primary_units": units,
           "floor": summary(floors), "ratios": {row: summary(r) for row, r in ratios.items()}}
    return out, ratios


def refit_draw(pairs: list[str], work: Path) -> dict:
    full = load_model("h21b", H21B["res"] / "manifest.json", H21B["res"] / "routes.jsonl", None)
    pair_of = {e["id"]: pair_key(e) for e in json.loads((H21B["res"] / "manifest.json").read_text())}
    chosen = set(pairs)
    d = Path(tempfile.mkdtemp(dir=work))
    try:
        with np.load(H21B_INPUTS / "cache.npz") as cache:
            keep = np.array([pair_of[str(r)] in chosen for r in cache["route_id"]])
        for name in ("cache.npz", "cache-w50.npz"):
            pool_size_run.cut_npz(H21B_INPUTS / name, d / name, keep)
        (d / "axes").mkdir()
        for line in REFIT:
            args = [a.format(**{"in": d, "ax": d / "axes"}) for a in line]
            subprocess.run([sys.executable, f"{D}/{args[0]}", *args[1:]], cwd=REPO, check=True, capture_output=True,
                           env={"PATH": "/usr/bin:/bin", "PYTHONPATH": "src"})
        model = Model("h21b", [r for r in full.routes if pair_key(r) in chosen])
        units = primary_units(model)
        scores, _ = row_scores(model, units, d / "axes", 1)  # only draw 0, the unweighted pool, is read
        floor = method_free_floor(real_pool(model, units)["failing_gaps"], FLOOR_DRAWS, 0)["best_size_mean"]
    finally:
        shutil.rmtree(d)
    return {"failing": int(sum(r["failed"] for r in model.routes)), "units": len(units), "floor": floor,
            "ratios": {row: float(s[0] / floor) for row, s in scores.items()}}


def matched_pair_sets() -> list[list[str]]:
    manifest = json.loads((H21B["res"] / "manifest.json").read_text())
    pairs = sorted({pair_key(e) for e in manifest})
    rng = np.random.default_rng(0)
    return [sorted(rng.choice(pairs, size=MATCHED_PAIRS, replace=False).tolist()) for _ in range(DRAWS)]


def pool_size_n67_d0() -> list[str]:
    """The pair set of pool-size/run.py's draw n67-d0, regenerated from its seed and order."""
    manifest = json.loads((H21B["res"] / "manifest.json").read_text())
    pairs = sorted({pair_key(e) for e in manifest})
    rng = np.random.default_rng(0)
    for size in (34, 50):
        for _ in range(10):
            rng.choice(pairs, size=size, replace=False)
    return sorted(rng.choice(pairs, size=67, replace=False).tolist())


def refit_draws(workers: int, work: Path) -> list[dict]:
    path = HERE / "refit-draws.json"
    done = {d["draw"]: d for d in json.loads(path.read_text())} if path.exists() else {}
    sets = matched_pair_sets()
    todo = [b for b in range(DRAWS) if b not in done]
    with ThreadPoolExecutor(workers) as executor:
        futures = {executor.submit(refit_draw, sets[b], work): b for b in todo}
        for i, future in enumerate(as_completed(futures), 1):
            done[futures[future]] = {"draw": futures[future], **future.result()}
            if i % 50 == 0 or i == len(todo):
                path.write_text(json.dumps([done[b] for b in sorted(done)], indent=0) + "\n")
                print(f"refit {len(done)}/{DRAWS}", flush=True)
    return [done[b] for b in range(DRAWS)]


def matched_difference(h27: dict[str, np.ndarray], draws: list[dict]) -> dict:
    out = {}
    for row in ROWS:
        h21b = np.array([d["ratios"][row] for d in draws])
        centre = float(np.median(h21b))
        stretched = centre + (h21b - centre) * FPC_STRETCH
        point = float(h27[row][0])
        out[row] = {"h27_point": point, "h21b_67_median": centre,
                    "h21b_67_range": [float(np.percentile(h21b, 2.5)), float(np.percentile(h21b, 97.5))],
                    "h21b_67_share_at_or_below_h27_point": float(np.mean(h21b <= point)),
                    "difference": point - centre,
                    "interval": [float(np.percentile(h27[row][1:] - h21b, q)) for q in (2.5, 97.5)],
                    "sensitivity_interval": [float(np.percentile(h27[row][1:] - stretched, q)) for q in (2.5, 97.5)]}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    h21b, _ = bootstrap(H21B)
    h27, h27_ratios = bootstrap(H27)
    print("bootstrap done", flush=True)
    with tempfile.TemporaryDirectory() as work:
        check = refit_draw(pool_size_n67_d0(), Path(work))
        recorded = next(d for d in json.loads(POOL_SIZE_DRAWS.read_text()) if d["draw"] == "n67-d0")["ratios"]
        if any(abs(check["ratios"][row] - recorded[row]) > 1e-9 for row in ROWS):
            raise SystemExit(f"cross-check failed: {check['ratios']} vs {recorded}")
        draws = refit_draws(args.workers, Path(work))
    units = np.array([d["units"] for d in draws])
    floors = np.array([d["floor"] for d in draws])
    out = {"label": "post hoc, descriptive", "protocol": "results/h21/floor-ratio-ci/protocol.md",
           "draws": DRAWS, "floor_draws": FLOOR_DRAWS, "h21b": h21b, "h27": h27,
           "h21b_67": {"pairs": MATCHED_PAIRS, "draws": DRAWS,
                       "failing_median": float(np.median([d["failing"] for d in draws])),
                       "units_counts": {int(k): int(v) for k, v in zip(*np.unique(units, return_counts=True))},
                       "floor_median": float(np.median(floors)),
                       "floor_range": [float(np.percentile(floors, 2.5)), float(np.percentile(floors, 97.5))]},
           "h27_minus_h21b_67": matched_difference(h27_ratios, draws), "fpc_stretch": float(FPC_STRETCH),
           "cross_check_n67_d0": {"recomputed": check["ratios"], "recorded": {r: recorded[r] for r in ROWS}}}
    (HERE / "ratios.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("h21b", "h27", "h27_minus_h21b_67")}, indent=1))


if __name__ == "__main__":
    main()
