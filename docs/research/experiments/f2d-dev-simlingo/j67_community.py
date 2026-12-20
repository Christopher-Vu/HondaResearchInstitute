#!/usr/bin/env python3
"""j67: failing routes grouped by Louvain community detection on a mutual k-nearest-neighbour graph (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j67_community.py CACHE_W50 FRAMES --output j67-source.json

The brief's first family, local residuals against matched passing routes, was already run as j05 (each failing route
minus the mean of its 10 nearest passing routes), j11, j13, j14, j30 and m38 (j05 on w50 L8), so this is its fallback.

Each failing route is m15's point: its window mean (`driving_queries` L8, last 50 frames) standardised, projected on
PCA 32 fitted on all routes, scores standardised (j59_topo.failing_clouds). Two failing routes are linked when each is
among the other's k nearest (Euclidean, unweighted edges). Louvain (Blondel et al. 2008, networkx
`louvain_communities`) splits the graph into communities that maximise modularity at resolution gamma. A Louvain
community can be badly connected and, in the worst case, disconnected (Traag et al. 2019, the reason for Leiden; Leiden
is not installed here). Each community is split into its connected parts, which removes only the disconnected case.
A one-route community is not a group and is not an axis. Both records verified at Crossref, 2026-12-20 (cite audit
r27, results/h21/cite-audit-neurips-20261220-r27.md).

Axes: the communities at gamma = 1, then 2, 4, 8, ... (finer as gamma grows), largest first within a gamma, distinct
ones only, until 10 (A2's coarse-to-fine schedule with gamma in place of k). --order conductance (j68): within a
gamma, the most self-contained part first (lowest conductance: edges leaving it over the smaller of its edge volume
and the rest of the graph's, networkx's definition; on H21b the part's own volume is always the smaller), then largest.

Diagnostics (label-free): graph size, isolated routes, connected components, modularity, the stability of the gamma 1
partition over Louvain seeds (adjusted Rand index against seed 0), and j65's co-membership checks: the Spearman
correlation of the co-membership distance with the distance between route means (m15's points; above 0.9 means it
collapses to m15), also over pairs of routes that are both in some axis (two routes in no axis are at co-membership
distance 0 however far apart), beside the same quantity for Ward on the same points. Reads activations and pass/fail only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from sklearn.metrics import adjusted_rand_score

HERE = Path(__file__).parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mutual_knn_graph(points: np.ndarray, k: int) -> nx.Graph:
    """Nodes 0..n-1; an edge where each point is among the other's k nearest (itself excluded)."""
    distance = squareform(pdist(points))
    np.fill_diagonal(distance, np.inf)
    near = np.zeros(distance.shape, dtype=bool)
    near[np.arange(len(points))[:, None], np.argsort(distance, axis=1)[:, :k]] = True
    graph = nx.Graph()
    graph.add_nodes_from(range(len(points)))
    graph.add_edges_from(zip(*np.nonzero(np.triu(near & near.T))))
    return graph


def conductance(graph: nx.Graph, part: set[int]) -> float:
    """Edges leaving the part over the smaller of the two sides' edge volumes; 0 for a whole connected component."""
    smaller = min(nx.volume(graph, part), 2 * graph.number_of_edges() - nx.volume(graph, part))
    return nx.cut_size(graph, part) / smaller if smaller else 0.0


def communities(graph: nx.Graph, resolution: float, seed: int, order: str = "size") -> list[set[int]]:
    """Louvain communities, each split into its connected parts, one-node parts dropped; largest first, or (j68) most
    self-contained first (lowest conductance, then largest)."""
    parts = []
    for community in nx.community.louvain_communities(graph, resolution=resolution, seed=seed):
        parts += [set(c) for c in nx.connected_components(graph.subgraph(community)) if len(c) > 1]
    first = (lambda c: conductance(graph, c)) if order == "conductance" else (lambda c: 0.0)
    return sorted(parts, key=lambda c: (first(c), -len(c), min(c)))


def labels_of(parts: list[set[int]], n: int) -> np.ndarray:
    """One label per node; -1 for a node in no part."""
    out = np.full(n, -1)
    for i, part in enumerate(parts):
        out[list(part)] = i
    return out


def community_axes(graph: nx.Graph, ids: list[str], name: str, seed: int, order: str = "size", budget: int = 10,
                   max_resolution: float = 1024):
    """Distinct communities at gamma = 1, 2, 4, ... in `order` within a gamma, until `budget` axes."""
    axes, seen, resolution = [], set(), 1.0
    while len(axes) < budget and resolution <= max_resolution:
        for part in communities(graph, resolution, seed, order):
            group = frozenset(ids[i] for i in part)
            if group not in seen and len(axes) < budget:
                seen.add(group)
                axes.append({"name": f"{name} gamma {resolution:g} group {len(axes) + 1}", "rollouts": sorted(group)})
        resolution *= 2
    return axes


def diagnostics(graph: nx.Graph, points: np.ndarray, axes: list[dict], ward: list[dict], ids: list[str], seed: int):
    j65 = load("j65_bicluster")
    first = communities(graph, 1.0, seed)
    others = [labels_of(communities(graph, 1.0, s), len(ids)) for s in range(seed + 1, seed + 10)]
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
    own, yardstick, mean_distance = (j65.comembership_distance(axes, ids), j65.comembership_distance(ward, ids),
                                     pdist(points))
    covered = j65.membership(axes, ids).sum(1) > 0
    pairs = pdist(covered[:, None].astype(float), lambda a, b: a[0] * b[0]) > 0  # both routes in some axis
    degrees = [d for _, d in graph.degree()]
    return {"edges": graph.number_of_edges(), "median_degree": float(np.median(degrees)),
            "isolated_routes": int(sum(d == 0 for d in degrees)),
            "component_sizes": sorted((len(c) for c in nx.connected_components(graph)), reverse=True),
            "gamma1_sizes": [len(c) for c in first],
            "gamma1_modularity": round(nx.community.modularity(
                graph, first + [{i} for i in range(len(ids)) if all(i not in c for c in first)]), 4),
            "gamma1_ari_over_seeds_median": round(float(np.median(
                [adjusted_rand_score(labels_of(first, len(ids)), o) for o in others])), 4),
            "spearman_comembership_with_mean_distance": rho(own, mean_distance),
            "spearman_comembership_with_mean_distance_covered_pairs": rho(own[pairs], mean_distance[pairs]),
            "ward_yardstick_spearman_comembership_with_mean_distance": rho(yardstick, mean_distance),
            "spearman_comembership_with_ward_comembership": rho(own, yardstick),
            "routes_in_no_axis": int((~covered).sum())}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (read only to share j59's loader)")
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--order", choices=("size", "conductance"), default="size")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.name = args.name or {"size": "j67-louvain", "conductance": "j68-louvain-conductance"}[args.order]
    ids, failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames, args.dims, args.seed)
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    graph = mutual_knn_graph(points, args.k)
    axes = community_axes(graph, failing_ids, args.name, args.seed, args.order)
    tree = linkage(points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"),
                                                      failing, ids, "ward")[:10]
    checks = diagnostics(graph, points, axes, ward, failing_ids, args.seed)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
