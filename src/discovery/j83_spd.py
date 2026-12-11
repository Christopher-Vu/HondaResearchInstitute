#!/usr/bin/env python3
"""j83: failing routes grouped by the log-Euclidean geometry of their frame covariances.

    PYTHONPATH=src python src/discovery/j83_spd.py CACHE_W50 FRAMES --output j83-source.json

A window mean (m15) or a late-window mean (j76) keeps a route's first moment and drops which activation dimensions
co-vary over its frames. Here a route is its frame covariance, a symmetric positive definite (SPD) matrix. The
log-Euclidean metric maps SPD matrices to a flat space by the matrix logarithm, so Ward can group them.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j71, j74 and j76). Its covariance is taken over its last
`window` valid frames (20 frames = 5 s; every route has at least 21) about its own window mean, so the route's
position (m15's input) does not enter and every route's covariance rests on the same number of frames. Sigma_r =
Cov_r + eps I with one eps for every route: `shrink` times the mean eigenvalue of the average route covariance over
all routes (label-free). log(Sigma_r) = V diag(log lambda) V^T by eigh. The tangent coordinates are its upper
triangle with off-diagonal entries times sqrt(2), so their Euclidean distance is the log-Euclidean (Frobenius)
distance. Ward groups the failing routes' coordinates with m15's cut schedule. Reads activations and pass/fail only.

Diagnostics: eps, the share of route eigenvalues below eps, the median condition number of Sigma_r, the share of the
failing routes' tangent variance on the identity direction (overall log-scale) and on off-diagonal entries
(co-variation between components), the Spearman of log-Euclidean distance with the distance between m15's points,
axis sizes, stability over 5 random 80% subsamples of all routes (eps refitted, PCA kept; best-match Jaccard on the
kept failing routes), and j65's co-membership checks against m15's points beside Ward's yardstick (above 0.9 means it
collapses to m15).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, LAYER, load, ward_axes


def route_covariances(sequences: list[np.ndarray], window: int) -> np.ndarray:
    """(routes, dims, dims): each route's covariance over its last `window` frames (0: all its valid frames), about
    that window's mean."""
    if min(len(s) for s in sequences) < window:
        raise SystemExit(f"j83: a route has fewer than {window} valid frames")
    return np.stack([np.cov(s[-window:] if window else s, rowvar=False) for s in sequences])


def shrinkage(covariances: np.ndarray, shrink: float) -> float:
    """One eps for every route: `shrink` times the mean eigenvalue of the average route covariance."""
    return float(shrink * np.trace(covariances.mean(0)) / covariances.shape[1])


def log_spd(covariances: np.ndarray, eps: float) -> np.ndarray:
    """Symmetric matrix logarithm of each Cov + eps I, by eigh."""
    values, vectors = np.linalg.eigh(covariances + eps * np.eye(covariances.shape[1]))
    return (vectors * np.log(values)[:, None, :]) @ vectors.transpose(0, 2, 1)


def tangent(logs: np.ndarray) -> np.ndarray:
    """Upper triangle, off-diagonal entries times sqrt(2): Euclidean distance = Frobenius distance of the logs."""
    rows, cols = np.triu_indices(logs.shape[1])
    return logs[:, rows, cols] * np.where(rows == cols, 1.0, np.sqrt(2.0))


def spd_axes(sequences, failing: np.ndarray, ids: list[str], name: str, window: int, shrink: float):
    """Axes from Ward on the failing routes' tangent coordinates; also eps, the covariances and the coordinates."""
    covariances = route_covariances(sequences, window)
    eps = shrinkage(covariances, shrink)
    rows = np.flatnonzero(failing)
    points = tangent(log_spd(covariances[rows], eps))
    return ward_axes(points, [ids[i] for i in rows], name), eps, covariances, points


def geometry(covariances: np.ndarray, failing: np.ndarray, eps: float, points: np.ndarray) -> dict:
    dims = covariances.shape[1]
    values = np.linalg.eigvalsh(covariances)
    rows, cols = np.triu_indices(dims)
    centred = points - points.mean(0)
    total = float((centred ** 2).sum())
    identity = centred[:, rows == cols].sum(1) / np.sqrt(dims)  # coordinate on I / sqrt(dims)
    regularised = values[failing] + eps
    return {"eps": round(eps, 6), "share_of_eigenvalues_below_eps": round(float((values < eps).mean()), 3),
            "median_condition_number": round(float(np.median(regularised[:, -1] / regularised[:, 0])), 1),
            "tangent_variance_share_identity": round(float((identity ** 2).sum()) / total, 3),
            "tangent_variance_share_off_diagonal": round(float((centred[:, rows != cols] ** 2).sum()) / total, 3)}


def stability(sequences, failing, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of all routes, on the kept failing routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        again = spd_axes([sequences[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", **settings)[0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--window", type=int, default=20, help="last valid frames; 0: all (j85)")
    parser.add_argument("--shrink", type=float, default=0.1)
    parser.add_argument("--name", default="j83-spd")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09, j71 = load("j09_hmm"), load("j71_motifs")
    with np.load(args.frames_npz) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    sequences = j09.scale_and_project(raw)
    settings = {"window": args.window, "shrink": args.shrink}
    axes, eps, covariances, points = spd_axes(sequences, failing, ids, args.name, **settings)
    cache_ids, cache_failing, m15_points, _ = load("j59_topo").failing_clouds(args.cache, args.frames_npz, 32, 0)
    if cache_ids != ids or not np.array_equal(cache_failing, failing):
        raise SystemExit("j83: frames.npz and the window cache list routes in a different order")
    tree = linkage(m15_points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:BUDGET]
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    rho = float(spearmanr(pdist(points), pdist(m15_points))[0])
    checks = geometry(covariances, failing, eps, points) | {
        "spearman_log_euclidean_with_m15_point_distance": round(rho, 3), "axes": len(axes)} | \
        j71.comembership_checks(axes, ward, failing_ids, m15_points) | stability(sequences, failing, ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
