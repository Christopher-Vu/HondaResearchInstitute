#!/usr/bin/env python3
"""j98: failing routes grouped by OPTICS reachability ordering and xi-steep cluster extraction on m15's own points.

    PYTHONPATH=src python src/discovery/j98_optics.py CACHE_W50 --m15 m15-source.json --output j98-source.json

Ward minimises within-group variance over the whole pool, HDBSCAN (j15) keeps the most stable clusters of a
single-linkage condensed tree, and affinity propagation (j91, j92) sweeps one global preference. OPTICS (Ankerst et al.
1999, SIGMOD, pp. 49-60; record and abstract verified 2026-12-19, body not read,
results/h21/cite-audit-neurips-20261219-r26.md) walks the failing routes in a reachability order: each next route is the
unwalked one with the lowest reachability, which is the smallest, over the walked routes o, of the larger of o's core
distance and the distance to o (sklearn's _set_reach_dist). A core distance is the distance to the min_samples-th
nearest neighbour, itself included. So a route's reachability is at least the core distance of the route it is reached
from, not its own: on j98's 174 failing routes, 115 of the 173 finite reachabilities are below the route's own core
distance (checked 2026-12-19). A dense group is a valley in the reachability plot. The xi method cuts a cluster from a
steep drop (reachability falls by a factor of at least 1 - xi) to a matching steep rise, at every depth, so the clusters
are nested intervals of the ordering at whatever local density each group has, with no global cut.

The input is m15's exact Ward input (j91's m15_points: cache_methods m03, the 50-frame window mean of
`driving_queries` L8, standardised, PCA 32 on all routes, scores standardised), so the only change from m15 is the
grouping. OPTICS(min_samples 4, min_cluster_size 3, metric euclidean) is fitted once on the 174 failing routes. For
each xi in the schedule 0.05, 0.03, 0.01 in that order, every interval [start, end] of the xi cluster hierarchy
(end inclusive, positions in the ordering) is one candidate group. Within an xi, groups go largest first, ties by mean
internal reachability ascending (the reachability of positions start + 1 to end; the start's own reachability is the
jump into the group), then by the smallest route id. A group already listed, or one holding every failing route,
adds no axis; the first 10 are kept. So xi 0.03 and 0.01 add groups only when 0.05 gives fewer than 10 distinct ones.
Reads activations and pass/fail only.

Diagnostics: reachability and core-distance quantiles beside the median pairwise distance; per xi the number of
hierarchy clusters, their sizes, nesting depth and leaf-label noise; axis sizes; stability over 5 random 80%
subsamples of the failing routes (OPTICS refitted); whether Ward on the same points reproduces m15's source;
best-match Jaccard both ways to m15's axes; and j65's co-membership checks against m15.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from sklearn.cluster import OPTICS, cluster_optics_xi

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points

XI_SCHEDULE = (0.05, 0.03, 0.01)
MIN_SAMPLES = 4
MIN_CLUSTER_SIZE = 3


def fit(points: np.ndarray) -> OPTICS:
    return OPTICS(min_samples=MIN_SAMPLES, xi=XI_SCHEDULE[0], min_cluster_size=MIN_CLUSTER_SIZE, cluster_method="xi",
                  metric="euclidean").fit(points)


def hierarchy(model: OPTICS, xi: float) -> np.ndarray:
    """The xi cluster hierarchy of a fitted model: rows [start, end] in ordering positions, end inclusive."""
    return cluster_optics_xi(reachability=model.reachability_, predecessor=model.predecessor_,
                             ordering=model.ordering_, min_samples=MIN_SAMPLES, min_cluster_size=MIN_CLUSTER_SIZE,
                             xi=xi)[1]


def interval_routes(ordering: np.ndarray, start: int, end: int, ids: list[str]) -> frozenset[str]:
    return frozenset(ids[i] for i in ordering[start:end + 1])


def ranked_groups(model: OPTICS, clusters: np.ndarray, ids: list[str], order: str = "size") -> list[frozenset[str]]:
    """The hierarchy's groups. "size": largest first, then denser (lower mean internal reachability), then smallest
    id. "density": denser first, then larger, then smallest id."""
    plot = model.reachability_[model.ordering_]
    keyed = [(-(end - start + 1), float(plot[start + 1:end + 1].mean()) if end > start else 0.0,
              min(group), group)
             for start, end in clusters.tolist()
             for group in [interval_routes(model.ordering_, start, end, ids)]]
    key = (lambda k: k[:3]) if order == "size" else (lambda k: (k[1], k[0], k[2]))
    return [group for *_, group in sorted(keyed, key=key)]


def optics_axes(points: np.ndarray, ids: list[str], name: str, xis: tuple[float, ...] = XI_SCHEDULE,
                order: str = "size") -> tuple[list[dict], OPTICS, list[dict]]:
    model = fit(points)
    axes, seen, levels = [], {frozenset(ids)}, []
    for xi in xis:
        clusters = hierarchy(model, xi)
        levels.append({"xi": xi, "clusters": clusters})
        for group in ranked_groups(model, clusters, ids, order):
            if group not in seen:
                seen.add(group)
                axes.append({"name": f"{name} xi{xi} cluster {len(axes) + 1}", "rollouts": sorted(group)})
    return axes[:BUDGET], model, levels


def nesting_depth(clusters: np.ndarray) -> int:
    inside = lambda c, d: d[0] <= c[0] and c[1] <= d[1] and tuple(c) != tuple(d)
    return int(max((sum(inside(c, d) for d in clusters) for c in clusters), default=-1)) + 1


def quantiles(values: np.ndarray) -> list[float]:
    return [round(float(v), 2) for v in np.quantile(values, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))]


def level_summary(model: OPTICS, levels: list[dict]) -> list[dict]:
    out = []
    for level in levels:
        clusters = level["clusters"]
        labels = cluster_optics_xi(reachability=model.reachability_, predecessor=model.predecessor_,
                                   ordering=model.ordering_, min_samples=MIN_SAMPLES,
                                   min_cluster_size=MIN_CLUSTER_SIZE, xi=level["xi"])[0]
        out.append({"xi": level["xi"], "clusters": len(clusters), "depth": nesting_depth(clusters),
                    "sizes": sorted((int(e - s + 1) for s, e in clusters), reverse=True),
                    "leaf_clusters": int(labels.max() + 1), "leaf_noise": int((labels < 0).sum())})
    return out


def reachability_summary(model: OPTICS, points: np.ndarray) -> dict:
    finite = model.reachability_[np.isfinite(model.reachability_)]
    return {"reachability_quantiles": quantiles(finite), "core_distance_quantiles": quantiles(model.core_distances_),
            "median_pairwise_distance": round(float(np.median(pdist(points))), 2),
            "infinite_reachability": int((~np.isfinite(model.reachability_)).sum())}


def stability(points: np.ndarray, ids: list[str], axes: list[dict], xis: tuple[float, ...], order: str = "size",
              seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, optics_axes(points[keep], kept, "sub", xis, order)[0], set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--xi", type=float, nargs="+", default=list(XI_SCHEDULE), help="xi schedule, in order")
    parser.add_argument("--order", choices=("size", "density"), default="size",
                        help="within an xi: largest first (j98) or lowest mean internal reachability first")
    parser.add_argument("--name", default="j98-optics")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    failing_points, failing_ids = failing_only(points, failing, ids)
    xis = tuple(args.xi)
    axes, model, levels = optics_axes(failing_points, failing_ids, args.name, xis, args.order)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    m15 = [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]
    if [set(a["rollouts"]) for a in ward] != m15:
        raise SystemExit("j98: Ward on these points does not reproduce m15-source.json")
    checks = {"ward_reproduces_m15_source": True} | reachability_summary(model, failing_points) | {
        "levels": level_summary(model, levels), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | stability(failing_points, failing_ids, axes, xis, args.order)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "m15": str(args.m15),
                                                         "output": str(args.output), "min_samples": MIN_SAMPLES,
                                                         "min_cluster_size": MIN_CLUSTER_SIZE},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
