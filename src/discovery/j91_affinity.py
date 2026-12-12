#!/usr/bin/env python3
"""j91: failing routes grouped by affinity propagation on m15's own points, a preference sweep instead of Ward's cuts.

    PYTHONPATH=src python src/discovery/j91_affinity.py CACHE_W50 --output j91-source.json

Every family from j40 to j85 changed the representation and kept Ward's tree. Affinity propagation (Frey and Dueck
2007) has no tree: responsibility and availability messages pass between every pair of failing routes until a set of
exemplars, each a real failing route, is stable, and every other route joins its most similar exemplar. The number of
groups is set by one number, the preference (each route's self-similarity): a lower preference gives fewer exemplars.
Groups at different preferences are separate flat partitions, so they need not nest as Ward's cuts do.

The input is m15's exact Ward input (cache_methods, method m03): the 50-frame window mean of `driving_queries` L8 in
cache-w50.npz, standardised, PCA 32 fitted on all routes, scores standardised. So the only change from m15 is the
grouping. Similarity S_ij = -|x_i - x_j|^2 among the failing routes. The preference runs through fixed quantiles of
the off-diagonal S, coarse to fine; `--min-multiples` (j92) puts levels at multiples of the smallest off-diagonal S
first, since on H21b even the 0.01 quantile gives 14 exemplars and only 1 to 1.7 times min S gives 2 to 8. Damping 0.9, at most 1000 iterations; a level has converged when its exemplars
hold for 100 iterations (with 30, damping 0.9 stopped on early plateaus of lower net similarity in the planted test);
a level that does not converge is skipped and reported. Within a level, groups go
largest first; a group already listed, or one holding every failing route, adds no axis; the first 10 are kept.
Reads activations and pass/fail only.

Diagnostics: convergence, iterations and exemplar count per level; axis sizes; stability over 5 random 80% subsamples
of the failing routes (preferences refitted from the subsample's S); best-match Jaccard both ways to Ward on the same
points (m15's axes); and j65's co-membership checks against m15 (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import AffinityPropagation
from sklearn.exceptions import ConvergenceWarning

from discovery.j76_sfa import BUDGET, LAYER, load

QUANTILES = (0.01, 0.05, 0.15, 0.30, 0.50, 0.70, 0.85)
MAX_ITER = 1000
CONVERGENCE_ITER = 100


def m15_points(cache_path: Path, layer: int = LAYER) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Route ids, the failing mask and every route's m15 point, by m15's own code path (cache_methods m03); another
    `layer` gives the same recipe on that layer of `driving_queries`."""
    cm = load("cache_methods")
    with np.load(cache_path) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = cm.activations(cache, "driving_queries", [layer], "window")
    return ids, failing, cm.standardise(cm.embed("m03", x, failing, 32, 16, 0))


def exemplar_levels(points: np.ndarray, quantiles: tuple[float, ...], damping: float, convergence_iter: int,
                    min_multiples: tuple[float, ...] = ()) -> list[dict]:
    """One affinity propagation run per preference: multiples of the smallest off-diagonal similarity, then quantiles
    of the off-diagonal similarity, in the given order."""
    similarity = -squareform(pdist(points, "sqeuclidean"))
    off_diagonal = similarity[~np.eye(len(points), dtype=bool)]
    schedule = ([(f"{m}xminS", m * float(off_diagonal.min())) for m in min_multiples]
                + [(f"q{q}", float(np.quantile(off_diagonal, q))) for q in quantiles])
    levels = []
    for level, preference in schedule:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            model = AffinityPropagation(damping=damping, max_iter=MAX_ITER, convergence_iter=convergence_iter,
                                        preference=preference, affinity="precomputed", random_state=0).fit(similarity)
        converged = len(model.cluster_centers_indices_) > 0 and not any(
            issubclass(w.category, ConvergenceWarning) for w in caught)
        exemplars = model.cluster_centers_indices_
        net = (similarity[np.arange(len(points)), exemplars[model.labels_]].sum() + preference * len(exemplars)
               if converged else float("nan"))  # Frey and Dueck's objective; S_ii = 0, so exemplars add only p
        levels.append({"level": level, "preference": preference, "converged": converged, "n_iter": int(model.n_iter_),
                       "exemplars": [int(i) for i in exemplars], "labels": model.labels_, "net_similarity": float(net)})
    return levels


def affinity_axes(points: np.ndarray, ids: list[str], name: str, quantiles: tuple[float, ...] = QUANTILES,
                  damping: float = 0.9, convergence_iter: int = CONVERGENCE_ITER,
                  min_multiples: tuple[float, ...] = ()) -> tuple[list[dict], list[dict]]:
    """Distinct groups of the converged levels, coarse to fine, largest first within a level; the first BUDGET."""
    levels = exemplar_levels(points, quantiles, damping, convergence_iter, min_multiples)
    axes, seen = [], {frozenset(ids)}
    for level in levels:
        if not level["converged"]:
            continue
        labels = level["labels"]
        for c in sorted(set(labels.tolist()), key=lambda c: (-int((labels == c).sum()), c)):
            group = frozenset(ids[j] for j in np.flatnonzero(labels == c))
            if group not in seen:
                seen.add(group)
                axes.append({"name": f"{name} {level['level']} group {len(axes) + 1}", "rollouts": sorted(group)})
    return axes[:BUDGET], levels


def failing_only(points: np.ndarray, failing: np.ndarray, ids: list[str]) -> tuple[np.ndarray, list[str]]:
    rows = np.flatnonzero(failing)
    return points[rows], [ids[i] for i in rows]


def level_summary(levels: list[dict]) -> list[dict]:
    return [{"level": v["level"], "preference": round(v["preference"], 2), "converged": v["converged"],
             "n_iter": v["n_iter"], "exemplars": len(v["exemplars"]), "net_similarity": round(v["net_similarity"], 1),
             "sizes": sorted(np.bincount(v["labels"]).tolist(), reverse=True) if v["converged"] else []}
            for v in levels]


def stability(points: np.ndarray, ids: list[str], axes: list[dict], settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, affinity_axes(points[keep], kept, "sub", **settings)[0], set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--quantiles", type=float, nargs="+", default=list(QUANTILES),
                        help="preference quantiles of the off-diagonal similarity, coarse to fine")
    parser.add_argument("--min-multiples", type=float, nargs="*", default=[],
                        help="j92: levels at these multiples of the smallest off-diagonal similarity, before the quantiles")
    parser.add_argument("--damping", type=float, default=0.9)
    parser.add_argument("--convergence-iter", type=int, default=CONVERGENCE_ITER)
    parser.add_argument("--name", default="j91-ap")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    failing_points, failing_ids = failing_only(points, failing, ids)
    settings = {"quantiles": tuple(args.quantiles), "damping": args.damping, "convergence_iter": args.convergence_iter,
                "min_multiples": tuple(args.min_multiples)}
    axes, levels = affinity_axes(failing_points, failing_ids, args.name, **settings)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]  # m15's axes
    checks = {"levels": level_summary(levels), "axes": len(axes),
              "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
              "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
              "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | stability(failing_points, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
