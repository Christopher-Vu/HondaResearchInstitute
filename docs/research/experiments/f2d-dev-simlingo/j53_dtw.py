#!/usr/bin/env python3
"""j53: failing routes grouped by dynamic time warping between their frame trajectories (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j53_dtw.py CACHE_W50 FRAMES --output j53-source.json

j51 compared routes as unordered frame clouds. Here the order of the frames is kept. A failing route is the sequence
of its valid frames (frames.npz, the last 50 at most, 0.25 s apart), each pushed through m15's PCA exactly as j51
(j51_swd.m15_frame_clouds: `driving_queries` L8 window mean standardised, PCA --dims fitted on all routes, scores
standardised). Two routes are compared by dynamic time warping (DTW): the frame cost is the Euclidean distance, the
warping path is held to a Sakoe-Chiba band (on time rescaled to [0, 1] per sequence, half-width --band frames of the
longer sequence), the path with the smallest summed cost is taken (ties to the shorter path), and its sum is divided
by its number of steps. Failing routes are grouped by average linkage (j54: --linkage ward, m15's linkage, run on the
DTW matrix as if it were Euclidean) on that matrix at k = 2, 3, 5, continued to 10 distinct axes
(cache_methods.axes_from_partitions, A2), largest first within a k. j55 (--centre) subtracts each sequence's own mean
first, so DTW reads only how the route moves over time, not where it sits. Reads activations and the pass/fail flag only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

LAYER = 8
HERE = Path(__file__).parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pair_dtw(a: np.ndarray, b: np.ndarray, na: np.ndarray, nb: np.ndarray, band: float) -> np.ndarray:
    """Banded, path-length-normalised DTW for a batch of padded pairs: a (P, T, d), b (P, T, d), lengths na, nb."""
    pairs, width = a.shape[:2]
    cost = np.empty((pairs, width, width))
    for s in range(0, pairs, 128):  # keeps the (pairs, T, T, d) difference small
        cost[s:s + 128] = np.linalg.norm(a[s:s + 128, :, None] - b[s:s + 128, None], axis=3)
    t = np.arange(width)
    ta, tb = t / (na[:, None] - 1), t / (nb[:, None] - 1)
    half = band / (np.maximum(na, nb) - 1)
    inside = np.abs(ta[:, :, None] - tb[:, None, :]) <= half[:, None, None] + 1e-9
    inside &= (t < na[:, None])[:, :, None] & (t < nb[:, None])[:, None, :]
    cost[~inside] = np.inf
    total, steps = np.full((pairs, width + 1, width + 1), np.inf), np.zeros((pairs, width + 1, width + 1))
    total[:, 0, 0] = 0.0
    for i in range(1, width + 1):
        for j in range(1, width + 1):
            prev_total = np.stack([total[:, i - 1, j - 1], total[:, i - 1, j], total[:, i, j - 1]])
            prev_steps = np.stack([steps[:, i - 1, j - 1], steps[:, i - 1, j], steps[:, i, j - 1]])
            best = prev_total.min(0)
            shortest = np.where(prev_total == best, prev_steps, np.inf).min(0)
            total[:, i, j] = cost[:, i - 1, j - 1] + best
            steps[:, i, j] = shortest + 1
    rows = np.arange(pairs)
    return total[rows, na, nb] / steps[rows, na, nb]


def dtw_matrix(sequences: list[np.ndarray], band: float, chunk: int = 2000) -> np.ndarray:
    """Pairwise DTW distances between sequences (each (n_i, d), n_i >= 2) of the same frame width."""
    lengths = np.array([len(s) for s in sequences])
    if lengths.min() < 2:
        raise ValueError("DTW needs at least 2 frames per sequence")
    padded = np.zeros((len(sequences), lengths.max(), sequences[0].shape[1]))
    for k, s in enumerate(sequences):
        padded[k, :len(s)] = s
    first, second = np.triu_indices(len(sequences), 1)
    d = np.zeros((len(sequences), len(sequences)))
    for s in range(0, len(first), chunk):
        i, j = first[s:s + chunk], second[s:s + chunk]
        d[i, j] = d[j, i] = _pair_dtw(padded[i], padded[j], lengths[i], lengths[j], band)
    if not np.isfinite(d).all():
        raise ValueError("a band too narrow left a pair with no warping path")
    return d


def linkage_partition(distances: np.ndarray, method: str):
    tree = linkage(squareform(distances, checks=False), method=method)
    return lambda k: fcluster(tree, t=k, criterion="maxclust")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--band", type=float, default=5.0, help="Sakoe-Chiba half-width, frames of the longer sequence")
    parser.add_argument("--linkage", choices=("average", "ward"), default="average")
    parser.add_argument("--centre", action="store_true", help="j55: each sequence minus its own mean")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j53-dtw-average")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j51, cache_methods = load("j51_swd"), load("cache_methods")
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        window = cache["driving_queries"][:, 1, LAYER].astype(np.float32)  # m15 fits in float32
    with np.load(args.frames) as f:
        if f["route_id"].tolist() != ids:
            raise SystemExit("j53: frames.npz and the window cache list routes in a different order")
        frames = f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64)
        n_frames = f["n_frames"]
    _, sequences = j51.m15_frame_clouds(window, frames, n_frames, args.dims, args.seed)
    rows = np.flatnonzero(failing)
    failing_sequences = [sequences[i] for i in rows]
    means = np.stack([s.mean(0) for s in failing_sequences])
    if args.centre:
        failing_sequences = [s - s.mean(0) for s in failing_sequences]
    distances = dtw_matrix(failing_sequences, args.band)
    mean_gap = np.linalg.norm(means[:, None] - means[None], axis=2)
    upper = np.triu_indices(len(rows), 1)
    axes = cache_methods.axes_from_partitions(linkage_partition(distances, args.linkage), failing, ids, args.name)[:10]
    diagnostics = {"median_distance": round(float(np.median(distances[upper])), 4),
                   "spearman_with_mean_distance": round(float(spearmanr(distances[upper], mean_gap[upper])[0]), 4),
                   "median_frames": float(np.median(n_frames[rows]))}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
