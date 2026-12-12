#!/usr/bin/env python3
"""j113: failing routes grouped on one affinity fused from four layers by similarity network fusion (SNF).

    PYTHONPATH=src python src/discovery/j113_snf.py CACHE_W50 --m15 m15-source.json --output j113-source.json

More than 30 earlier rows changed how one layer's frames are summarised, and all lost PedestriansOnRoad the same way.
This row keeps the summary (m15's 50-frame window mean) and changes how layers are combined. Each of `driving_queries`
L5, L8, L10 and L20 gets its own m15-style space (j91's m15_points at that layer: standardised, PCA 32 fitted on all
routes, scores standardised) and its own affinity among the 174 failing routes. SNF (Wang et al. 2014) then lets the
four networks correct each other: each view's affinity is diffused through its own sparse k-nearest-neighbour kernel
over the mean of the other views, so a pair stays similar only when the other layers agree, and a link that only one
layer sees fades.

The steps follow the reference implementation (SNFtool's affinityMatrix, dominateset and SNF):
- kernel: W_ij = Gaussian density of d_ij with sd mu * eps_ij, eps_ij = (mean distance of i to its k nearest
  + the same for j + d_ij) / 3, Euclidean d; symmetrised.
- P (self-similarity kept): off-diagonal row i divided by twice its off-diagonal sum, diagonal 1/2, symmetrised.
- S: each row of P keeps its k largest entries, itself included, rescaled to sum to 1.
- t iterations of P_v <- S_v (mean of P_u over u != v) S_v^T, each P renormalised as above; the fused affinity is the
  views' mean, renormalised, plus I/2, so its diagonal is 1.
k 20 (about a tenth of the failing routes, the authors' rule of thumb), mu 0.5, t 20.

Grouping: average linkage on the distance 1 - fused (it merges the two groups of highest mean fused affinity), cut on
m15's schedule (2, 3, 5, then 6, 7, ... until 10 distinct axes, cache_methods.axes_from_partitions), largest first
within a cut. `--group diffusion` (j114) instead runs Ward on the fused affinity's diffusion coordinates (j78's
diffusion_coordinates, 10 coordinates, t 1), the nested-cut form of the authors' spectral clustering of the fused
network; the cut schedule is the same. Reads activations and pass/fail only.

Diagnostics: Ward on the L8 points must reproduce m15-source.json (the script stops otherwise); the relative change of
the views' mean per iteration; per pair of layers the Spearman of their distances and their k-nearest-neighbour
overlap, and each layer's distance Spearman with the fused distance; group sizes per cut 2 to 12 and how many hold 2
routes or fewer; best-match Jaccard of the source to Ward on each layer alone and both ways to m15's axes; stability
over 5 random 80% subsamples of the failing routes (SNF refitted); and j65's co-membership checks against m15.
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import norm, spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j78_diffusion import diffusion_coordinates
from discovery.j91_affinity import failing_only, m15_points

LAYERS = (5, 8, 10, 20)
K = 20
MU = 0.5
ITERATIONS = 20
GROUPS = ("average", "diffusion")
COORDS = 10
EPS = np.finfo(float).eps


def kernel(points: np.ndarray, k: int = K, mu: float = MU) -> np.ndarray:
    d = squareform(pdist(points))
    nearest = np.sort(d, axis=1)[:, 1:k + 1].mean(1) + EPS
    sigma = np.maximum((nearest[:, None] + nearest[None, :] + d) / 3, EPS)
    w = norm.pdf(d, 0, mu * sigma)
    return (w + w.T) / 2


def normalise(w: np.ndarray) -> np.ndarray:
    off = w - np.diag(np.diag(w))
    rows = off.sum(1, keepdims=True)
    p = off / (2 * np.where(rows > 0, rows, 1))
    np.fill_diagonal(p, 0.5)
    return (p + p.T) / 2


def sparse_kernel(p: np.ndarray, k: int = K) -> np.ndarray:
    rows = np.arange(len(p))[:, None]
    keep = np.argsort(-p, axis=1, kind="stable")[:, :k]
    s = np.zeros_like(p)
    s[rows, keep] = p[rows, keep]
    return s / s.sum(1, keepdims=True)


def fuse(weights: list[np.ndarray], k: int = K, iterations: int = ITERATIONS) -> tuple[np.ndarray, list[float]]:
    """The fused affinity (diagonal 1) and the relative change of the views' mean P at each iteration."""
    if len(weights) < 2:
        raise ValueError("SNF needs at least two views")
    p = [normalise(w) for w in weights]
    s = [sparse_kernel(x, k) for x in p]
    change = []
    for _ in range(iterations):
        total = sum(p)
        p = [normalise(sv @ ((total - pv) / (len(p) - 1)) @ sv.T) for sv, pv in zip(s, p)]
        change.append(float(np.linalg.norm(sum(p) - total) / np.linalg.norm(total)))
    return normalise(sum(p) / len(p)) + np.eye(len(total)) / 2, change


def fused_tree(views: list[np.ndarray], k: int = K, mu: float = MU, iterations: int = ITERATIONS,
               group: str = "average"):
    fused, change = fuse([kernel(v, k, mu) for v in views], k, iterations)
    if group == "diffusion":
        return linkage(diffusion_coordinates(fused, COORDS, 1)[0], "ward"), fused, change
    return linkage(squareform(1 - fused, checks=False), "average"), fused, change


def snf_axes(views: list[np.ndarray], ids: list[str], name: str, k: int = K, mu: float = MU,
             iterations: int = ITERATIONS, group: str = "average"
             ) -> tuple[list[dict], np.ndarray, np.ndarray, list[float]]:
    tree, fused, change = fused_tree(views, k, mu, iterations, group)
    axes = load("cache_methods").axes_from_partitions(lambda c: fcluster(tree, t=c, criterion="maxclust"),
                                                      np.ones(len(ids), bool), ids, name)
    return axes[:BUDGET], tree, fused, change


def neighbours(points: np.ndarray, k: int) -> np.ndarray:
    return np.argsort(squareform(pdist(points)), axis=1, kind="stable")[:, 1:k + 1]


def layer_agreement(views: list[np.ndarray], layers: list[int], fused: np.ndarray, k: int) -> dict:
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 3)
    distance = {layer: pdist(v) for layer, v in zip(layers, views)}
    near = {layer: neighbours(v, k) for layer, v in zip(layers, views)}
    overlap = lambda a, b: round(float(np.mean([len(set(x) & set(y)) / k for x, y in zip(near[a], near[b])])), 3)
    fused_distance = squareform(1 - fused, checks=False)
    return {"distance_spearman": {f"L{a}-L{b}": rho(distance[a], distance[b]) for a, b in combinations(layers, 2)},
            "knn_overlap": {f"L{a}-L{b}": overlap(a, b) for a, b in combinations(layers, 2)},
            "fused_distance_spearman": {f"L{layer}": rho(distance[layer], fused_distance) for layer in layers}}


def cut_sizes(tree: np.ndarray, cuts: range = range(2, 13)) -> dict:
    sizes = {c: sorted(np.bincount(fcluster(tree, t=c, criterion="maxclust"))[1:].tolist(), reverse=True)
             for c in cuts}
    return {"cut_sizes": sizes, "groups_of_two_or_fewer": {c: sum(s <= 2 for s in v) for c, v in sizes.items()}}


def stability(views: list[np.ndarray], ids: list[str], axes: list[dict], settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, snf_axes([v[keep] for v in views], kept, "sub", **settings)[0], set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on L8 must reproduce")
    parser.add_argument("--layers", type=int, nargs="+", default=list(LAYERS))
    parser.add_argument("--k", type=int, default=K)
    parser.add_argument("--mu", type=float, default=MU)
    parser.add_argument("--iterations", type=int, default=ITERATIONS)
    parser.add_argument("--group", choices=GROUPS, default="average",
                        help="average linkage on 1 - fused (j113) or Ward on its diffusion coordinates (j114)")
    parser.add_argument("--name", default="j113-snf")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, l8 = m15_points(args.cache)
    ward = cm.axes_from(l8, failing, ids, "ward")[:BUDGET]
    m15 = [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
    if [set(a["rollouts"]) for a in ward] != m15:
        raise SystemExit("j113: Ward on the L8 points does not reproduce m15-source.json")
    points = {layer: m15_points(args.cache, layer)[2] for layer in args.layers}
    views = [failing_only(points[layer], failing, ids)[0] for layer in args.layers]
    failing_l8, failing_ids = failing_only(l8, failing, ids)
    settings = {"k": args.k, "mu": args.mu, "iterations": args.iterations, "group": args.group}
    axes, tree, fused, change = snf_axes(views, failing_ids, args.name, **settings)
    off_diagonal = fused[~np.eye(len(fused), dtype=bool)]
    layer_ward = {f"L{layer}": [round(v, 2) for v in j71.best_match(axes, cm.axes_from(points[layer], failing, ids,
                                                                                         "ward")[:BUDGET])]
                  for layer in args.layers}
    checks = {"ward_reproduces_m15_source": True, "relative_change_per_iteration": [float(f"{c:.3g}") for c in change],
              "fused_offdiagonal_quantiles": [float(f"{q:.3g}") for q in
                                              np.quantile(off_diagonal, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))],
              "layer_agreement": layer_agreement(views, args.layers, fused, args.k)} | ({
        "diffusion_eigenvalues": [round(float(v), 4) for v in diffusion_coordinates(fused, COORDS, 1)[1][:COORDS + 2]]}
        if args.group == "diffusion" else {}) | cut_sizes(tree) | {
        "axes": len(axes), "best_match_to_layer_ward": layer_ward,
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_l8) | stability(views, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "m15": str(args.m15),
                                                         "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
