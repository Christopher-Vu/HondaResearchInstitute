#!/usr/bin/env python3
"""j188: failing routes grouped by density-peak clustering (Rodriguez and Laio 2014) on m15's own points.

    PYTHONPATH=src python src/discovery/j188_dpeaks.py CACHE_W50 --m15 m15-source.json --output j188-source.json

Each failing route gets a local density rho and a separation delta, its distance to the nearest route of higher
density (the densest route gets its largest distance to any route). Every route except the densest points to its
nearest denser route, so the routes form one tree. Centres are the routes with the largest gamma = rho x delta. With
k centres every route joins the centre it reaches by following its pointers: the k-group partition is the tree with
its k - 1 highest-gamma links cut, so the partitions are nested in k. Ranking centres by gamma is this script's rule:
the authors' released June 2014 code (cluster_dp.m) computes gamma but picks centres with thresholds on rho and delta
drawn as a rectangle on the decision graph (attribution corrected 2026-12-19,
results/h21/cite-audit-neurips-20261219-r25.md).

Density (default, fixed before any H21b output): rho = 1 / (distance to the k-th nearest other failing route), k = 3
(a k-nearest-neighbour density, as density-peak variants such as DPC-KNN use in place of the 2014 paper's cutoff
count; DPC-KNN's own formula, exp(-mean squared distance to the k nearest neighbours) by a secondary source, differs;
attribution corrected 2026-12-14). Then gamma = delta / d_k, the gap from a
route to the nearest denser route counted in the route's own neighbour spacings. For a group of k + 1 = 4 routes or
more, a member's d_k is set by the spacing inside the group, so gamma does not grow or shrink with the group's size.
Ward splits two groups at a height that grows with sqrt(n_a n_b / (n_a + n_b)) times the gap between their means, so a
group of 4 routes must lie further out than a group of 30 to be split at the same cut. That is the label-free reason
this grouping could keep small, separate groups that Ward merges. An isolated single route has d_k close to its gap,
so gamma near 1, which keeps lone outliers from becoming centres.

--density gaussian gives a Gaussian-kernel rho (a Gaussian kernel of width d_c summed over the other routes, d_c the
--percent quantile of pairwise distances, 2 by default). Attribution corrected 2026-12-14 and 2026-12-19
(results/h21/cite-audit-methods-20261214-r22.md, results/h21/cite-audit-neurips-20261219-r25.md): this is the default
density of the authors' released June 2014 code (cluster_dp.m), which sums exp(-(d/d_c)^2) over the other points with
d_c the 2% point of the sorted pairwise distances ("average percentage of neighbours", 2.0) and leaves a cutoff count
commented out. Secondary sources say the paper's own text gives a cutoff count of routes within d_c; the paper was not
read. Ties in rho go to the lower index. The cut schedule is m15's (cache_methods.axes_from_partitions:
k = 2, 3, 5, then on until 10 distinct axes, largest first within a cut).
The input is m15's exact Ward input (j91's m15_points), so the only change from m15 is the grouping. Reads activations
and pass/fail only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points

PERCENT = 2.0
NEIGHBOURS = 3


def cutoff(distance: np.ndarray, percent: float = PERCENT) -> float:
    return float(np.quantile(squareform(distance, checks=False), percent / 100))


def density(distance: np.ndarray, kind: str = "knn", neighbours: int = NEIGHBOURS, percent: float = PERCENT) -> np.ndarray:
    if kind == "knn":
        return 1.0 / np.sort(distance, axis=1)[:, neighbours]
    d_c = cutoff(distance, percent)
    return np.exp(-(distance / d_c) ** 2).sum(1) - 1.0


def peaks(distance: np.ndarray, rho: np.ndarray, rank: str = "gamma") -> dict:
    """rho, delta, parent (nearest denser route; -1 for the densest) and the centre order (highest first)."""
    n = len(distance)
    order = np.lexsort((np.arange(n), -rho))
    delta, parent = np.empty(n), np.full(n, -1)
    delta[order[0]] = distance[order[0]].max()
    for position in range(1, n):
        i, denser = order[position], order[:position]
        j = denser[np.argmin(distance[i, denser])]
        delta[i], parent[i] = distance[i, j], j
    score = rho * delta if rank == "gamma" else delta
    centres = [int(order[0])] + [int(i) for i in np.lexsort((np.arange(n), -score)) if i != order[0]]
    return {"rho": rho, "delta": delta, "parent": parent, "order": order, "score": score, "centres": centres}


def partition(fit: dict, k: int) -> np.ndarray:
    """Labels 0..k-1: each route follows its parents, in density order, to the first centre among the top k."""
    labels = np.full(len(fit["rho"]), -1)
    for c, i in enumerate(fit["centres"][:k]):
        labels[i] = c
    for i in fit["order"]:
        if labels[i] < 0:
            labels[i] = labels[fit["parent"][i]]
    return labels


def centre_axes(fit: dict, ids: list[str], name: str, k: int = BUDGET) -> list[dict]:
    """j189: the k groups of the k-centre partition, in centre order (highest gamma first; the densest route first)."""
    labels = partition(fit, k)
    return [{"name": f"{name} centre {c + 1}", "rollouts": sorted(ids[i] for i in np.flatnonzero(labels == c))}
            for c in range(k)]


def dp_axes(points: np.ndarray, ids: list[str], name: str, settings: dict) -> tuple[list[dict], dict]:
    """settings: kind ("knn" or "gaussian"), neighbours, percent, rank ("gamma" or "delta"), axes ("schedule" or
    "centres")."""
    cm = load("cache_methods")
    distance = squareform(pdist(points))
    fit = peaks(distance, density(distance, settings["kind"], settings["neighbours"], settings["percent"]),
                settings["rank"])
    if settings.get("axes") == "centres":
        return centre_axes(fit, ids, name), fit
    failing = np.ones(len(ids), dtype=bool)
    axes = cm.axes_from_partitions(lambda k: partition(fit, k), failing, ids, name)[:BUDGET]
    return axes, fit


def quantiles(values: np.ndarray) -> list[float]:
    return [round(float(v), 3) for v in np.quantile(values, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))]


def decision_graph(fit: dict, k: int = 15) -> list[dict]:
    sizes = np.bincount(partition(fit, k), minlength=k)
    return [{"rank": r + 1, "rho": round(float(fit["rho"][i]), 3), "delta": round(float(fit["delta"][i]), 2),
             "score": round(float(fit["score"][i]), 3), "group_size_at_k15": int(sizes[r])}
            for r, i in enumerate(fit["centres"][:k])]


def cut_sizes(fit: dict, cuts=range(2, 13)) -> dict:
    sizes = {k: sorted(np.bincount(partition(fit, k)).tolist(), reverse=True) for k in cuts}
    return {"sizes_per_cut": {str(k): v for k, v in sizes.items()},
            "groups_of_1_or_2_cuts_2_to_12": int(sum(sum(s <= 2 for s in v) for v in sizes.values()))}


def stability(points: np.ndarray, ids: list[str], axes: list[dict], settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (density refitted)."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, dp_axes(points[keep], kept, "sub", settings)[0], set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--rank", choices=("gamma", "delta"), default="gamma", help="centre order: rho x delta or delta")
    parser.add_argument("--density", choices=("knn", "gaussian"), default="knn")
    parser.add_argument("--neighbours", type=int, default=NEIGHBOURS, help="knn density: 1 / distance to this neighbour")
    parser.add_argument("--percent", type=float, default=PERCENT, help="gaussian density: d_c as this quantile (%%)")
    parser.add_argument("--axes", choices=("schedule", "centres"), default="schedule",
                        help="m15's cut schedule (j188) or the k = 10 partition's groups in centre order (j189)")
    parser.add_argument("--name", default="j188-dpeaks")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    failing_points, failing_ids = failing_only(points, failing, ids)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    m15 = [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
    if [set(a["rollouts"]) for a in ward] != m15:
        raise SystemExit("j188: Ward on these points does not reproduce m15-source.json")
    settings = {"kind": args.density, "neighbours": args.neighbours, "percent": args.percent, "rank": args.rank,
                "axes": args.axes}
    axes, fit = dp_axes(failing_points, failing_ids, args.name, settings)
    distance = pdist(failing_points)
    checks = {"ward_reproduces_m15_source": True, "failing_routes": len(failing_ids),
              "median_pairwise_distance": round(float(np.median(distance)), 3),
              "kth_neighbour_distance_quantiles": quantiles(np.sort(squareform(distance), axis=1)[:, args.neighbours]),
              "rho_quantiles": quantiles(fit["rho"]), "delta_quantiles": quantiles(fit["delta"]),
              "spearman_rho_delta": round(float(spearmanr(fit["rho"], fit["delta"])[0]), 3),
              "decision_graph_top15": decision_graph(fit)} | cut_sizes(fit) | {
        "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | stability(failing_points, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "m15": str(args.m15),
                                                         "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
