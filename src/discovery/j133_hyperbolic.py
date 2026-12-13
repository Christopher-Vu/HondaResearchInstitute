#!/usr/bin/env python3
"""j133: failing routes grouped by average linkage on distances in a Poincare-ball embedding of the routes' kNN graph.

    PYTHONPATH=src python src/discovery/j133_hyperbolic.py CACHE_W50 --m15 m15-source.json --m23 m23.json \
        --output j133-source.json

A tree with branching b has b^depth leaves, so it cannot sit in a low-dimensional Euclidean space without squashing
its leaves together, but the volume of a hyperbolic ball grows exponentially with its radius, so a tree embeds there
with low distortion. Poincare embeddings (Nickel and Kiela 2017, not in upstream-99p/docs/CITATION_AUDIT.md, so
unverified) fit points in the open unit ball B^d with distance

    d(u, v) = arcosh(1 + 2 |u - v|^2 / ((1 - |u|^2)(1 - |v|^2))),

so a point near the rim is far from everything; general nodes settle near the centre and specific ones near the rim.

The input is m15's exact Ward input (j91's m15_points: cache_methods m03 on cache-w50.npz `driving_queries[:, 1, 8]`,
the 50-frame window mean of layer 8, standardised, PCA 32 on all 593 routes, scores standardised). The graph joins
each route to its k nearest routes by Euclidean distance there, made symmetric (an edge if either is among the
other's k nearest). It holds all 593 routes and reads no outcome. A kNN graph is undirected, so Nickel and Kiela's
transitive closure (every ancestor-descendant pair a positive) would join every pair; the analogue used here is the
graph's hop order. Every ordered pair (u, v) joined by a path is a positive once per epoch; for each, `negatives`
routes v' are drawn uniformly, and a draw counts only if it is more hops from u than v is. The loss is their ranking
loss, -log softmax of -d(u, v) against -d(u, v') over the counted draws, averaged over a batch. Riemannian SGD: each
step multiplies the Euclidean gradient by (1 - |x|^2)^2 / 4 (the inverse of the ball's metric) and pulls any point
that leaves the ball back to radius 1 - 1e-5. Points start uniform in [-0.001, 0.001]^d; the first `burn_in` epochs
use lr / 10. The fit settings were set on synthetic graphs (a 121-node tree and a 593-node kNN graph of nested
Gaussian clusters), not on H21b: 100 epochs at rate 10 with batches of 4096 pairs reach a loss within 2% of 200
epochs. Float64, CPU, one thread, torch seeded, so a run is deterministic.

The 174 failing routes are grouped by average linkage on their pairwise Poincare distances; the tree is cut on m15's
schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first
within a cut). Reads activations and pass/fail only.

j134 (`--grouping angle`) changes one thing: average linkage reads the angle at the ball's centre between the failing
routes' directions, not their Poincare distance. In a Poincare embedding of a hierarchy the radius carries depth and
the direction carries the branch; for two points near the rim d(u, v) is about d(0, u) + d(0, v) plus a term in their
angle, so when the failing routes sit at different depths near the rim the summed depth can swamp the branch.

Diagnostics: the Ward gate (Ward on the points must reproduce m15-source.json); graph edges, degree and components;
Gromov's four-point delta of the graph's hop metric over sampled quadruples, relative to its diameter (0 for a tree);
the final loss; the Spearman of Poincare distance with hop distance over all connected pairs; graph reconstruction
mean average precision (MAP, Nickel and Kiela's measure) of the Poincare embedding beside a Euclidean PCA of the
points with the same dimension and the 32-dimensional points themselves; radius quantiles of the failing routes; the
Spearman of Poincare with m15's Euclidean distance, with the two routes' summed depth d(0, u) + d(0, v), and of the
angle with m15's Euclidean distance (all over failing pairs); per cut 2 to 12 the group sizes and groups of 1 or 2 routes;
axis sizes; stability over 5 random 80% subsamples of the failing routes (graph and embedding refitted, passing routes
kept); best-match Jaccard to m15's axes and to average linkage on m15's Euclidean points; j65's co-membership checks
and the co-membership Spearman with m23; and, report only, the source at other dimensions, neighbour counts and
seeds.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, shortest_path
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points

DIM = 5
NEIGHBOURS = 10
FIT = {"epochs": 100, "lr": 10.0, "burn_in": 10, "negatives": 20, "batch": 4096}
RIM = 1e-5
SENSITIVITY = ({"dim": 2}, {"dim": 10}, {"k": 5}, {"k": 20}, {"seed": 1}, {"seed": 2})


def knn_edges(points: np.ndarray, k: int) -> np.ndarray:
    """Undirected edges (i < j) of the symmetric k-nearest-neighbour graph, sorted."""
    neighbours = NearestNeighbors(n_neighbors=k).fit(points).kneighbors(return_distance=False)
    pairs = {(min(i, int(j)), max(i, int(j))) for i, row in enumerate(neighbours) for j in row}
    return np.array(sorted(pairs), dtype=np.int64)


def poincare_distance(u: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
    """Poincare-ball distance, broadcast over leading dimensions."""
    gap = ((u - v) ** 2).sum(-1)
    scale = (1 - (u ** 2).sum(-1)) * (1 - (v ** 2).sum(-1))
    return torch.acosh(torch.clamp(1 + 2 * gap / scale, min=1 + 1e-15))


def pairwise_distances(embedding: np.ndarray) -> np.ndarray:
    x = torch.from_numpy(embedding)
    distance = poincare_distance(x[:, None], x[None]).numpy()
    np.fill_diagonal(distance, 0.0)
    return distance


def angle_distances(embedding: np.ndarray) -> np.ndarray:
    """Angle at the ball's centre between two routes' directions: which branch a route is on, with its radius (how deep
    it sits) removed."""
    unit = embedding / np.linalg.norm(embedding, axis=1, keepdims=True)
    angle = np.arccos(np.clip(unit @ unit.T, -1.0, 1.0))
    np.fill_diagonal(angle, 0.0)
    return angle


def rsgd_step(x: torch.Tensor, grad: torch.Tensor, lr: float) -> torch.Tensor:
    """Riemannian SGD step on the Poincare ball, then pull points that left it back inside."""
    x = x - lr * ((1 - (x ** 2).sum(-1, keepdim=True)) ** 2 / 4) * grad
    norm = x.norm(dim=-1, keepdim=True)
    return torch.where(norm >= 1 - RIM, x / norm * (1 - RIM), x)


def batch_loss(x: torch.Tensor, heads: torch.Tensor, tails: torch.Tensor, negatives: torch.Tensor,
               masked: torch.Tensor) -> torch.Tensor:
    """Mean ranking loss: -log softmax of the true partner against the sampled negatives that are not masked."""
    candidates = torch.cat([tails[:, None], negatives], 1)
    keep_true = torch.zeros(len(heads), 1, dtype=torch.bool)
    distance = poincare_distance(x[heads][:, None], x[candidates])
    logits = (-distance).masked_fill(torch.cat([keep_true, masked], 1), float("-inf"))
    return (torch.logsumexp(logits, 1) - logits[:, 0]).mean()


def hop_distances(edges: np.ndarray, n: int) -> np.ndarray:
    graph = csr_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n))
    return shortest_path(graph, directed=False, unweighted=True)


def fit_poincare(n: int, edges: np.ndarray, dim: int = DIM, seed: int = 0, epochs: int = FIT["epochs"],
                 lr: float = FIT["lr"], burn_in: int = FIT["burn_in"], negatives: int = FIT["negatives"],
                 batch: int = FIT["batch"]) -> tuple[np.ndarray, float]:
    """Poincare embedding of an undirected graph's hop metric on n nodes; returns the points and the last epoch's mean
    loss. Every ordered pair (u, v) joined by a path is a positive each epoch; a drawn negative v' counts only if it is
    more hops from u than v is (Nickel and Kiela's transitive closure, read as the hop order)."""
    torch.set_num_threads(1)
    generator = torch.Generator().manual_seed(seed)
    hops = torch.from_numpy(hop_distances(edges, n))
    pairs = torch.nonzero(torch.isfinite(hops) & (hops > 0))
    x = (torch.rand(n, dim, generator=generator, dtype=torch.float64) - 0.5) * 0.002
    last = float("nan")
    for epoch in range(epochs):
        rate, total = lr / 10 if epoch < burn_in else lr, 0.0
        for rows in torch.randperm(len(pairs), generator=generator).split(batch):
            heads, tails = pairs[rows, 0], pairs[rows, 1]
            drawn = torch.randint(n, (len(rows), negatives), generator=generator)
            masked = hops[heads[:, None], drawn] <= hops[heads, tails][:, None]
            x.requires_grad_(True)
            loss = batch_loss(x, heads, tails, drawn, masked)
            (grad,) = torch.autograd.grad(loss, x)
            x = rsgd_step(x.detach(), grad, rate)
            total += float(loss.detach()) * len(rows)
        last = total / len(pairs)
    return x.numpy(), last


def mean_average_precision(distance: np.ndarray, edges: np.ndarray) -> float:
    """Nickel and Kiela's reconstruction MAP: each node's neighbours ranked among all other nodes by distance."""
    n = len(distance)
    neighbours = [set() for _ in range(n)]
    for i, j in edges:
        neighbours[i].add(int(j))
        neighbours[j].add(int(i))
    precisions = []
    for u in range(n):
        order = [v for v in np.argsort(distance[u], kind="stable") if v != u]
        hits = np.cumsum([v in neighbours[u] for v in order])
        ranks = np.flatnonzero([v in neighbours[u] for v in order])
        precisions.append(float(np.mean(hits[ranks] / (ranks + 1))))
    return float(np.mean(precisions))


def gromov_delta(edges: np.ndarray, n: int, samples: int = 20000, seed: int = 0) -> dict:
    """Four-point delta of the graph's hop metric over random quadruples within one component, and delta over the
    diameter."""
    hops = hop_distances(edges, n)
    q = np.random.default_rng(seed).integers(n, size=(samples, 4))
    q = q[np.isfinite(hops[q[:, :1], q]).all(1)]
    d = lambda a, b: hops[q[:, a], q[:, b]]
    sums = np.sort(np.stack([d(0, 1) + d(2, 3), d(0, 2) + d(1, 3), d(0, 3) + d(1, 2)]), axis=0)
    delta = (sums[2] - sums[1]) / 2
    diameter = float(hops[np.isfinite(hops)].max())
    return {"hop_diameter": diameter, "quadruples": len(q), "delta_max": float(delta.max()),
            "delta_mean": round(float(delta.mean()), 4), "delta_max_over_diameter": round(float(delta.max()) / diameter, 4)}


def average_linkage_axes(distance: np.ndarray, failing: np.ndarray, ids: list[str], name: str) -> tuple[list[dict], callable]:
    """Average linkage on the failing routes' distances, cut on m15's schedule; the first BUDGET axes."""
    rows = np.flatnonzero(failing)
    sub = distance[np.ix_(rows, rows)]
    tree = linkage(sub[np.triu_indices(len(rows), 1)], method="average")
    partition = lambda k: fcluster(tree, t=k, criterion="maxclust")
    return load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)[:BUDGET], partition


def source(points: np.ndarray, failing: np.ndarray, ids: list[str], name: str, dim: int = DIM, k: int = NEIGHBOURS,
           seed: int = 0, grouping: str = "poincare") -> dict:
    """kNN graph on every route, Poincare embedding, average linkage on the failing routes by Poincare distance or, with
    grouping "angle", by the angle between their directions."""
    edges = knn_edges(points, k)
    embedding, loss = fit_poincare(len(points), edges, dim, seed)
    distance = pairwise_distances(embedding)
    grouped_by = distance if grouping == "poincare" else angle_distances(embedding)
    axes, partition = average_linkage_axes(grouped_by, failing, ids, name)
    return {"axes": axes, "partition": partition, "edges": edges, "embedding": embedding, "distance": distance,
            "loss": loss}


def cut_summary(partition, cuts=range(2, 13)) -> list[dict]:
    out = []
    for k in cuts:
        sizes = sorted(np.bincount(partition(k))[1:].tolist(), reverse=True)
        out.append({"k": k, "sizes": sizes, "groups_of_1_or_2": sum(s <= 2 for s in sizes)})
    return out


def reconstruction(points: np.ndarray, fitted: dict, dim: int) -> dict:
    euclid = PCA(n_components=dim, random_state=0).fit_transform(points)
    distance = lambda z: np.sqrt(((z[:, None] - z[None]) ** 2).sum(-1))
    hops = hop_distances(fitted["edges"], len(points))
    upper = np.triu_indices(len(points), 1)
    connected = np.isfinite(hops[upper])
    return {"spearman_poincare_with_hops": round(float(spearmanr(fitted["distance"][upper][connected],
                                                                 hops[upper][connected])[0]), 4),
            "map_poincare": round(mean_average_precision(fitted["distance"], fitted["edges"]), 4),
            f"map_euclidean_pca{dim}": round(mean_average_precision(distance(euclid), fitted["edges"]), 4),
            "map_m15_points_32": round(mean_average_precision(distance(points), fitted["edges"]), 4)}


def graph_summary(edges: np.ndarray, n: int) -> dict:
    degree = np.bincount(edges.ravel(), minlength=n)
    graph = csr_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n))
    return {"edges": len(edges), "degree_quantiles": np.quantile(degree, (0, 0.5, 0.9, 1)).tolist(),
            "components": int(connected_components(graph, directed=False)[0])} | gromov_delta(edges, n)


def stability(points, failing, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept;
    graph and embedding refitted), on the kept failing routes."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source(points[keep], failing[keep], [ids[i] for i in keep], "sub", **settings)["axes"]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def sensitivity(points, failing, ids, axes, ward, settings: dict) -> list[dict]:
    """Report only: one setting changed at a time, against the chosen axes and m15's axes."""
    j71, out = load("j71_motifs"), []
    for change in SENSITIVITY:
        other = source(points, failing, ids, "sens", **(settings | change))
        out.append({"change": change, "axis_sizes": [len(a["rollouts"]) for a in other["axes"]],
                    "map_poincare": round(mean_average_precision(other["distance"], other["edges"]), 4),
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other["axes"])],
                    "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other["axes"])]})
    return out


def comembership_with(axes: list[dict], others: list[dict], ids: list[str]) -> float:
    j65 = load("j65_bicluster")
    return round(float(spearmanr(j65.comembership_distance(axes, ids), j65.comembership_distance(others, ids))[0]), 4)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--dim", type=int, default=DIM)
    parser.add_argument("--k", type=int, default=NEIGHBOURS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--grouping", choices=("poincare", "angle"), default="poincare",
                        help="average linkage on Poincare distance (j133) or on the angle between directions (j134)")
    parser.add_argument("--name", default="j133-poincare")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j133: Ward on these points does not reproduce m15-source.json")
    settings = {"dim": args.dim, "k": args.k, "seed": args.seed, "grouping": args.grouping}
    fitted = source(points, failing, ids, args.name, **settings)
    axes, rows = fitted["axes"], np.flatnonzero(failing)
    failing_points, failing_ids = failing_only(points, failing, ids)
    radius = np.linalg.norm(fitted["embedding"][rows], axis=1)
    failing_pairs = np.triu_indices(len(rows), 1)
    depth = 2 * np.arctanh(radius)  # Poincare distance from the centre
    pair_spearman = lambda a, b: round(float(spearmanr(a[np.ix_(rows, rows)][failing_pairs], b)[0]), 4)
    average = cm.axes_from(points, failing, ids, "average", cluster="average")[:BUDGET]
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True} | graph_summary(fitted["edges"], len(ids)) | {
        "final_loss": round(fitted["loss"], 4)} | reconstruction(points, fitted, args.dim) | {
        "failing_radius_quantiles": [round(float(v), 4) for v in np.quantile(radius, (0, 0.1, 0.5, 0.9, 1))],
        "spearman_poincare_with_m15_distance": pair_spearman(fitted["distance"], pdist(failing_points)),
        "spearman_poincare_with_summed_depth": pair_spearman(fitted["distance"], (depth[:, None] + depth[None])[failing_pairs]),
        "spearman_angle_with_m15_distance": pair_spearman(angle_distances(fitted["embedding"]), pdist(failing_points)),
        "cuts": cut_summary(fitted["partition"]), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward],
        "euclidean_average_linkage_best_match_in_source": [round(v, 2) for v in j71.best_match(average, axes)],
        "euclidean_average_linkage_axis_sizes": [len(a["rollouts"]) for a in average]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(axes, m23, failing_ids)} | stability(
        points, failing, ids, axes, settings) | {
        "sensitivity_report_only": sensitivity(points, failing, ids, axes, ward, settings)}
    out = {"method": args.name, "settings": vars(args) | FIT | {
        "cache": str(args.cache), "m15": str(args.m15), "m23": str(args.m23), "output": str(args.output),
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8] -> cache_methods m03"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
