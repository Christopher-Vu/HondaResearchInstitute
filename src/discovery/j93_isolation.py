#!/usr/bin/env python3
"""j93: failing routes grouped by average linkage on a mass-based dissimilarity from random isolation trees.

    PYTHONPATH=src python src/discovery/j93_isolation.py CACHE_W50 --m15 m15-source.json --output j93-source.json

Every family from j40 to j92 measured how close two failing routes are by a distance in some representation. A
mass-based dissimilarity (Ting et al. 2016, KDD, pp. 1205-1214, built on Liu, Ting and Zhou's 2008 isolation trees,
ICDM, pp. 413-422; records verified 2026-12-19, bodies not read, results/h21/cite-audit-neurips-20261219-r26.md)
measures it by how many routes lie between them instead. An isolation tree splits a random subsample of the failing
routes on a random coordinate at a uniform random threshold between the node's minimum and maximum, until a node holds
one subsample route or reaches depth ceil(log2(psi)). Every failing route is then passed down the tree. For two routes,
the lowest node that holds both is the smallest region of the tree that covers them, and its mass is the fraction of all
failing routes that reach it. D_mass is that mass averaged over the trees, with a zero diagonal. Two routes in a tight
group far from the rest share a low node holding few routes, so they are close; two routes the same distance apart in a
dense region share a node holding many, so they are further apart.

The input is m15's exact Ward input (j91_affinity.m15_points: cache_methods method m03, the 50-frame window mean of
`driving_queries` L8, standardised, PCA 32 on all routes, scores standardised), so the only change from m15 is the
grouping. Defaults, fixed before any H21b output: 500 trees, psi = min(64, failing routes), random_state 0. A node
splits only on coordinates that are not constant among its subsample routes (none: it is a leaf). The failing routes
are grouped by sklearn's AgglomerativeClustering on the precomputed D_mass with average linkage, at m15's cut schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut,
a group already listed adds no axis). Reads activations and pass/fail only.

Diagnostics: quantiles of the off-diagonal D_mass, its Spearman with the distance between m15's points, axis sizes,
stability over 5 random 80% subsamples of the failing routes (forest and clustering refitted), best-match Jaccard both
ways to Ward on the same points (m15's axes; `--m15` checks they equal m15-source.json), and j65's co-membership checks
against m15's points beside Ward's yardstick (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from sklearn.cluster import AgglomerativeClustering

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points

TREES = 500
PSI = 64


def isolation_tree(points: np.ndarray, sample: np.ndarray, max_depth: int, rng: np.random.Generator) -> list[tuple]:
    """Nodes (coordinate, threshold, left, right) of one tree grown on the rows `sample`; a leaf is (-1, 0, -1, -1)."""
    nodes: list[tuple] = []

    def grow(rows: np.ndarray, depth: int) -> int:
        node = len(nodes)
        nodes.append((-1, 0.0, -1, -1))
        if len(rows) <= 1 or depth >= max_depth:
            return node
        low, high = points[rows].min(0), points[rows].max(0)
        spread = np.flatnonzero(high > low)
        if len(spread) == 0:
            return node
        q = int(rng.choice(spread))
        threshold = float(rng.uniform(low[q], high[q]))
        left = grow(rows[points[rows, q] < threshold], depth + 1)
        right = grow(rows[points[rows, q] >= threshold], depth + 1)
        nodes[node] = (q, threshold, left, right)
        return node

    grow(sample, 0)
    return nodes


def node_paths(points: np.ndarray, nodes: list[tuple], max_depth: int) -> np.ndarray:
    """(routes, max_depth + 1): the node each route reaches at each depth, -1 once its path has ended at a leaf."""
    coordinate, threshold, left, right = (np.array(v) for v in zip(*nodes))
    paths = np.full((len(points), max_depth + 1), -1)
    at = np.zeros(len(points), int)
    for depth in range(max_depth + 1):
        live = at >= 0
        paths[live, depth] = at[live]
        inner = live & (coordinate[np.maximum(at, 0)] >= 0)
        goes_left = points[np.flatnonzero(inner), coordinate[at[inner]]] < threshold[at[inner]]
        nxt = np.full(len(points), -1)
        nxt[inner] = np.where(goes_left, left[at[inner]], right[at[inner]])
        at = nxt
    return paths


def mass_dissimilarity(points: np.ndarray, trees: int = TREES, psi: int = PSI, random_state: int = 0) -> np.ndarray:
    """D_mass: per tree, the fraction of all routes that reach the lowest node holding both routes, averaged over trees;
    zero diagonal."""
    n = len(points)
    psi = min(psi, n)
    max_depth = max(1, math.ceil(math.log2(psi)))
    rng = np.random.default_rng(random_state)
    total = np.zeros((n, n))
    for _ in range(trees):
        sample = rng.choice(n, psi, replace=False)
        nodes = isolation_tree(points, sample, max_depth, rng)
        paths = node_paths(points, nodes, max_depth)
        mass = np.zeros(len(nodes))
        for depth in range(max_depth + 1):
            reached = paths[:, depth][paths[:, depth] >= 0]
            mass += np.bincount(reached, minlength=len(nodes))
        mass /= n
        lowest = np.zeros((n, n))
        for depth in range(max_depth + 1):  # paths share every node above their lowest common one
            here = paths[:, depth]
            shared = (here[:, None] == here[None, :]) & (here[:, None] >= 0)
            lowest = np.where(shared, mass[np.maximum(here, 0)][:, None], lowest)
        total += lowest
    dissimilarity = total / trees
    np.fill_diagonal(dissimilarity, 0.0)
    return dissimilarity


def mass_axes(points: np.ndarray, ids: list[str], name: str, trees: int = TREES, psi: int = PSI,
              random_state: int = 0) -> tuple[list[dict], np.ndarray]:
    """Average-linkage groups on D_mass at m15's cut schedule; the first BUDGET distinct axes."""
    dissimilarity = mass_dissimilarity(points, trees, psi, random_state)
    partition = lambda k: AgglomerativeClustering(n_clusters=k, metric="precomputed",
                                                  linkage="average").fit_predict(dissimilarity)
    axes = load("cache_methods").axes_from_partitions(partition, np.ones(len(ids), bool), ids, name, budget=BUDGET)
    return axes[:BUDGET], dissimilarity


def stability(points: np.ndarray, ids: list[str], axes: list[dict], settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, mass_axes(points[keep], kept, "sub", **settings)[0], set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def mass_summary(dissimilarity: np.ndarray, points: np.ndarray) -> dict:
    off = squareform(dissimilarity, checks=False)
    return {"d_mass_quantiles_0_10_25_50_75_90_100": [round(float(v), 4) for v in
                                                       np.quantile(off, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))],
            "d_mass_route_mean_quantiles_0_10_50_90_100": [round(float(v), 4) for v in np.quantile(
                dissimilarity.sum(1) / (len(points) - 1), (0, 0.1, 0.5, 0.9, 1))],
            "spearman_d_mass_with_m15_point_distance": round(float(spearmanr(off, pdist(points))[0]), 4)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--trees", type=int, default=TREES)
    parser.add_argument("--psi", type=int, default=PSI, help="subsample size per tree (capped at the failing routes)")
    parser.add_argument("--random-state", type=int, default=0)
    parser.add_argument("--m15", type=Path, help="m15-source.json: check Ward on these points gives it exactly")
    parser.add_argument("--name", default="j93-mass")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    failing_points, failing_ids = failing_only(points, failing, ids)
    settings = {"trees": args.trees, "psi": args.psi, "random_state": args.random_state}
    axes, dissimilarity = mass_axes(failing_points, failing_ids, args.name, **settings)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]  # m15's axes
    checks = {"failing_routes": len(failing_ids)} | mass_summary(dissimilarity, failing_points) | {
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]}
    if args.m15:
        reference = [sorted(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
        checks["ward_reproduces_m15_source"] = reference == [a["rollouts"] for a in ward]
    checks |= j71.comembership_checks(axes, ward, failing_ids, failing_points) | stability(
        failing_points, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output),
                                                         "m15": str(args.m15)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
