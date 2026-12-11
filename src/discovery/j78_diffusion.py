#!/usr/bin/env python3
"""j78: failing routes grouped by Ward on self-tuning diffusion-map coordinates.

    PYTHONPATH=src python src/discovery/j78_diffusion.py CACHE_W50 FRAMES --output j78-source.json

No earlier family uses diffusion maps or a self-tuning kernel. Ward on Euclidean points (m15) merges a small, tight
group of failing routes into a large, diffuse cloud next to it, because one fixed distance scale serves both. A
self-tuning Gaussian kernel (Zelnik-Manor and Perona 2004) gives each route its own scale sigma_i, the distance to its
k-th nearest failing route, so W_ij = exp(-|x_i - x_j|^2 / (sigma_i sigma_j)) is near zero between a tight group and
the diffuse routes around it. A random walk P = D^-1 W then stays inside such a group for many steps, and the diffusion
coordinates Psi_t = lambda_m^t phi_m (the walk's right eigenvectors phi_m, largest nontrivial eigenvalues lambda_m)
place the group far from its neighbours. Euclidean distance on Psi_t is the diffusion distance at time t.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j71, j74 and j76). A route's point is the mean of its valid
frames (up to 50, m15's window). The kernel, the walk and Ward use the failing routes only, with m15's cut schedule
(j76_sfa.ward_axes). Reads activations and pass/fail only.

Diagnostics: the local scales, the walk's leading nontrivial eigenvalues, the Spearman of diffusion distance with
Euclidean distance between the points, best-match Jaccard to plain Ward on the same points, axis sizes, stability
over 5 random 80% subsamples of the failing routes (kernel and walk refitted), and j65's co-membership checks against
m15's points beside Ward's yardstick (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, LAYER, load, ward_axes

SHOWN_EIGENVALUES = 15


def failing_route_points(sequences: list[np.ndarray], failing: np.ndarray, ids: list[str]):
    """Each failing route's mean valid frame (rows in route order), and the failing ids."""
    rows = np.flatnonzero(failing)
    return np.stack([sequences[i].mean(0) for i in rows]), [ids[i] for i in rows]


def self_tuning_affinity(points: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """W_ij = exp(-d_ij^2 / (sigma_i sigma_j)), sigma_i = distance to the k-th nearest other point; W_ii = 1."""
    distance = squareform(pdist(points))
    sigma = np.sort(distance, axis=1)[:, k]  # column 0 is the point itself
    if np.any(sigma <= 0):
        raise SystemExit(f"j78: {int((sigma <= 0).sum())} points have k + 1 identical neighbours; raise k")
    return np.exp(-distance ** 2 / np.outer(sigma, sigma)), sigma


def diffusion_coordinates(affinity: np.ndarray, coords: int, t: int) -> tuple[np.ndarray, np.ndarray]:
    """Psi_t (points, coords) of the walk P = D^-1 W, and the nontrivial eigenvalues, largest first.

    P's right eigenvectors are phi = D^-1/2 v for the eigenvectors v of D^-1/2 W D^-1/2. The stationary v (sqrt of the
    degrees, eigenvalue 1) is removed by deflation, so a graph with several components keeps its other eigenvalue-1
    vectors. phi is scaled to unit norm under the stationary distribution."""
    degree = affinity.sum(1)
    root = np.sqrt(degree)
    stationary = root / np.linalg.norm(root)
    values, vectors = np.linalg.eigh(affinity / np.outer(root, root) - np.outer(stationary, stationary))
    order = np.argsort(values)[::-1]
    values, vectors = values[order], vectors[:, order]
    phi = vectors[:, :coords] / root[:, None] * np.sqrt(degree.sum())
    return phi * values[:coords] ** t, values


def diffusion_axes(points: np.ndarray, ids: list[str], name: str, k: int, t: int, coords: int):
    """Ward with m15's cut schedule on the diffusion coordinates of `points` (the failing routes)."""
    affinity, sigma = self_tuning_affinity(points, k)
    psi, values = diffusion_coordinates(affinity, coords, t)
    return ward_axes(psi, ids, name), psi, values, sigma


def stability(points: np.ndarray, ids: list[str], axes: list[dict], settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        again = diffusion_axes(points[keep], kept, "sub", **settings)[0]
        sub.append(j71.best_match(axes, again, set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--k", type=int, default=7, help="local scale: distance to the k-th nearest failing route")
    parser.add_argument("--t", type=int, default=1, help="diffusion time")
    parser.add_argument("--coords", type=int, default=10, help="nontrivial diffusion coordinates kept")
    parser.add_argument("--name", default="j78-dmap")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09, j71 = load("j09_hmm"), load("j71_motifs")
    with np.load(args.frames_npz) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    points, failing_ids = failing_route_points(j09.scale_and_project(raw), failing, ids)
    settings = {"k": args.k, "t": args.t, "coords": args.coords}
    axes, psi, values, sigma = diffusion_axes(points, failing_ids, args.name, **settings)
    cache_ids, cache_failing, m15_points, _ = load("j59_topo").failing_clouds(args.cache, args.frames_npz, 32, 0)
    if cache_ids != ids:
        raise SystemExit("j78: frames.npz and the window cache list routes in a different order")
    tree = linkage(m15_points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:BUDGET]
    plain = j71.best_match(axes, ward_axes(points, failing_ids, "plain"))
    checks = {"sigma_quantiles_0_25_50_75_100": [round(float(v), 4) for v in np.quantile(sigma, [0, .25, .5, .75, 1])],
              "eigenvalues_nontrivial": [round(float(v), 4) for v in values[:SHOWN_EIGENVALUES]],
              "spearman_diffusion_with_euclidean_distance": round(float(spearmanr(pdist(psi), pdist(points))[0]), 4),
              "best_match_to_plain_ward_same_points": [round(v, 2) for v in plain],
              "axes": len(axes)} | j71.comembership_checks(axes, ward, failing_ids, m15_points) | stability(
        points, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
