#!/usr/bin/env python3
"""j51: failing routes grouped by the distance between their whole frame clouds (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j51_swd.py CACHE_W50 FRAMES --output j51-source.json

Every earlier row summarises a route by a mean. Here a failing route is the cloud of its frames. m15's PCA is fitted
exactly as m15 (cache_methods m03 on the 50-frame window mean of `driving_queries` L8: standardised over all routes,
PCA 32 fitted on all routes, scores standardised), and every valid frame of the route (frames.npz, last 50 at most)
is pushed through the same standardisation, projection and score scaling. Two routes are compared by the sliced
2-Wasserstein distance between their clouds: the root mean, over --projections random unit directions (seed 0), of the
exact squared 2-Wasserstein distance between the two projected empirical distributions (equal weight per frame).
Failing routes are grouped by average linkage on that distance matrix at k = 2, 3, 5, continued to 10 distinct axes
(cache_methods.axes_from_partitions, A2), largest first within a k. --distance mean replaces the sliced
distance by the Euclidean distance between the clouds' means (m15's points), as a label-free control run after j51's
score (results/h21/j51/diag/meandist*.json; not a try). j52 (--centre) subtracts each cloud's own mean first,
so the distance reads only the shape and spread of the frames, not where the route sits. Reads activations and the
pass/fail flag only.

Audit note (2026-12-20, results/h21/cite-audit-neurips-20261220-r29.md; no code changed): this docstring called the
--distance mean control "j52"; j52 is --centre (results/h21/j51/commands.sh). The sliced distance matches POT's
`sliced_wasserstein_distance` at p = 2 (Gaussian directions normalised to unit length; the p-th root of the mean of
the one-dimensional W_p^p), which cites Bonneel, Rabin, Peyre and Pfister 2015 (J. Math. Imaging Vis. 51(1):22-45;
record verified, body not read).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.decomposition import PCA

LAYER = 8
SPEC = importlib.util.spec_from_file_location("cache_methods", Path(__file__).with_name("cache_methods.py"))
cache_methods = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cache_methods)


def random_directions(dims: int, count: int, seed: int) -> np.ndarray:
    v = np.random.default_rng(seed).standard_normal((count, dims))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def squared_w2_sorted(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Exact squared 2-Wasserstein distance between two 1-d empirical distributions, column by column.

    a is (n, L) and b is (m, L), each column sorted. The quantile functions are step functions with breaks at i/n and
    j/m; on each piece between consecutive breaks both are constant, so the integral is an exact weighted sum."""
    n, m = len(a), len(b)
    breaks = np.union1d(np.arange(n + 1) / n, np.arange(m + 1) / m)
    mid, width = (breaks[:-1] + breaks[1:]) / 2, np.diff(breaks)
    return width @ (a[(mid * n).astype(int)] - b[(mid * m).astype(int)]) ** 2


def sliced_wasserstein_matrix(clouds: list[np.ndarray], projections: int, seed: int) -> np.ndarray:
    """Pairwise sliced 2-Wasserstein distances between point clouds of the same width."""
    directions = random_directions(clouds[0].shape[1], projections, seed)
    sorted_proj = [np.sort(c @ directions.T, axis=0) for c in clouds]
    d = np.zeros((len(clouds), len(clouds)))
    for i in range(len(clouds)):
        for j in range(i + 1, len(clouds)):
            d[i, j] = d[j, i] = np.sqrt(squared_w2_sorted(sorted_proj[i], sorted_proj[j]).mean())
    return d


def average_linkage_partition(distances: np.ndarray):
    tree = linkage(squareform(distances, checks=False), method="average")
    return lambda k: fcluster(tree, t=k, criterion="maxclust")


def m15_frame_clouds(window: np.ndarray, frames: np.ndarray, n_frames: np.ndarray, dims: int, seed: int):
    """m15's projection fitted on the route window means, applied to every valid frame. Returns (route scores, clouds)."""
    mu, sd = window.mean(0), window.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    first = (window - mu) / sd
    mu2, sd2 = first.mean(0), first.std(0)
    sd2 = np.where(sd2 > 0, sd2, 1.0)
    pca = PCA(n_components=dims, random_state=seed).fit((first - mu2) / sd2)
    scores = pca.transform((first - mu2) / sd2)
    score_mu, score_sd = scores.mean(0), scores.std(0)
    to_scores = lambda x: (pca.transform((((x - mu) / sd) - mu2) / sd2) - score_mu) / score_sd
    width = frames.shape[1]
    clouds = [to_scores(frames[i, width - int(n):]) for i, n in enumerate(n_frames)]
    return (scores - score_mu) / score_sd, clouds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--projections", type=int, default=200)
    parser.add_argument("--distance", choices=("sliced", "mean"), default="sliced",
                        help="mean: Euclidean distance between the clouds' means (label-free control)")
    parser.add_argument("--centre", action="store_true", help="j52: each cloud minus its own mean")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j51-swd-average")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        window = cache["driving_queries"][:, 1, LAYER].astype(np.float32)  # m15 fits in float32
    with np.load(args.frames) as f:
        if f["route_id"].tolist() != ids:
            raise SystemExit("j51: frames.npz and the window cache list routes in a different order")
        position = [int(v) for v in f["layers"]].index(LAYER)
        frames = f["frames"][:, position].astype(np.float64)
        n_frames = f["n_frames"]
    _, clouds = m15_frame_clouds(window, frames, n_frames, args.dims, args.seed)
    rows = np.flatnonzero(failing)
    means = np.stack([clouds[i].mean(0) for i in rows])
    if args.centre:
        clouds = [c - c.mean(0) for c in clouds]
    mean_gap = np.linalg.norm(means[:, None] - means[None], axis=2)
    distances = (sliced_wasserstein_matrix([clouds[i] for i in rows], args.projections, args.seed)
                 if args.distance == "sliced" else mean_gap)
    upper = np.triu_indices(len(rows), 1)
    axes = cache_methods.axes_from_partitions(average_linkage_partition(distances), failing, ids, args.name)[:10]
    diagnostics = {"median_distance": round(float(np.median(distances[upper])), 4),
                   "spearman_with_mean_distance": round(float(np.corrcoef(
                       np.argsort(np.argsort(distances[upper])), np.argsort(np.argsort(mean_gap[upper])))[0, 1]), 4),
                   "median_frames": float(np.median(n_frames[rows]))}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
