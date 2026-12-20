#!/usr/bin/env python3
"""j69: failing routes grouped by the tails of independent components (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j69_ica.py CACHE_W50 FRAMES --output j69-source.json

Every earlier family groups failing routes by a distance or into blocks. Independent component analysis (ICA) instead
looks for directions in activation space along which the routes are far from Gaussian. A direction where most routes
sit near zero and a few sit far out has a heavy tail (high excess kurtosis), and a failure mode shared by a minority of
routes should show up as one.

Each failing route is m15's point: its window mean (`driving_queries` L8, last 50 frames) standardised, projected on
PCA 32 fitted on all routes, scores standardised (j59_topo.failing_clouds). FastICA (Hyvarinen 1999, sklearn,
logcosh contrast, unit-variance whitening) is fitted on the failing routes. sklearn's own reference is Hyvarinen and
Oja 2000; both records verified at Crossref, 2026-12-20 (results/h21/cite-audit-neurips-20261220-r27.md). Each component's source is turned so its
longer tail is positive (sign of its skewness), and its routes are given a robust z score: (source - median) /
(1.4826 x median absolute deviation). The axis of a component is the routes with robust z above 2. Components are taken
in order of excess kurtosis, highest first; an axis of fewer than 2 routes, or one equal to an axis already kept, is
skipped, until 10 axes.

Diagnostics (label-free): every component's excess kurtosis, whether FastICA converged, axis sizes, routes in no axis
and in two or more, the median norm of axis members, the stability of the axes over FastICA seeds 1-9 (best-match
Jaccard of each seed 0 axis to that seed's axes), and j65's co-membership checks (Spearman of co-membership distance
with the distance between route means, m15's points; above 0.9 means it collapses to m15). Reads activations and
pass/fail only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import warnings
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import kurtosis, skew, spearmanr
from sklearn.decomposition import FastICA
from sklearn.exceptions import ConvergenceWarning

HERE = Path(__file__).parent
MAX_ITER = 2000


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ica_sources(points: np.ndarray, components: int, seed: int) -> tuple[np.ndarray, bool]:
    """FastICA sources of the points (one column per component) and whether it converged."""
    ica = FastICA(n_components=components, whiten="unit-variance", fun="logcosh", max_iter=MAX_ITER,
                  random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        sources = ica.fit_transform(points)
    return sources, ica.n_iter_ < MAX_ITER


def robust_z(values: np.ndarray) -> np.ndarray:
    centre = np.median(values)
    spread = 1.4826 * np.median(np.abs(values - centre))
    return (values - centre) / (spread if spread > 0 else 1.0)


def tail_members(source: np.ndarray, threshold: float) -> np.ndarray:
    """Indices of the routes beyond `threshold` robust standard deviations on the longer tail."""
    turned = source if skew(source) >= 0 else -source
    return np.flatnonzero(robust_z(turned) > threshold)


def tail_axes(sources: np.ndarray, ids: list[str], name: str, threshold: float = 2.0, budget: int = 10):
    """One axis per component, highest excess kurtosis first, distinct axes of at least 2 routes, until `budget`."""
    excess = kurtosis(sources, axis=0)
    axes, seen = [], set()
    for c in np.argsort(-excess, kind="stable"):
        group = frozenset(ids[i] for i in tail_members(sources[:, c], threshold))
        if len(group) >= 2 and group not in seen and len(axes) < budget:
            seen.add(group)
            axes.append({"name": f"{name} component {c} kurtosis {excess[c]:.1f}", "rollouts": sorted(group)})
    return axes


def best_match(axes: list[dict], others: list[dict]) -> list[float]:
    sets = lambda a: [set(x["rollouts"]) for x in a]
    return [max(len(x & y) / len(x | y) for y in sets(others)) if others else 0.0 for x in sets(axes)]


def diagnostics(points, sources, converged, axes, ward, ids, components, seed, threshold):
    j65 = load("j65_bicluster")
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
    own, yardstick, mean_distance = (j65.comembership_distance(axes, ids), j65.comembership_distance(ward, ids),
                                     pdist(points))
    member = j65.membership(axes, ids).sum(1)
    pairs = pdist((member > 0)[:, None].astype(float), lambda a, b: a[0] * b[0]) > 0  # both routes in some axis
    stability = []
    for other in range(seed + 1, seed + 10):
        again, _ = ica_sources(points, components, other)
        stability.append(best_match(axes, tail_axes(again, ids, "seed", threshold)))
    norm = np.linalg.norm(points, axis=1)
    return {"converged": bool(converged), "kurtosis_sorted": [round(float(k), 2) for k in
                                                               np.sort(kurtosis(sources, axis=0))[::-1]],
            "axis_sizes": [len(a["rollouts"]) for a in axes], "routes_in_no_axis": int((member == 0).sum()),
            "routes_in_two_or_more": int((member >= 2).sum()),
            "median_norm_axis_members": round(float(np.median(norm[member > 0])), 2),
            "median_norm_all_failing": round(float(np.median(norm)), 2),
            "seed_stability_per_axis_median": [round(float(v), 2) for v in np.median(stability, axis=0)],
            "seed_stability_median": round(float(np.median(stability)), 3),
            "spearman_comembership_with_mean_distance": rho(own, mean_distance),
            "spearman_comembership_with_mean_distance_covered_pairs": rho(own[pairs], mean_distance[pairs]),
            "ward_yardstick_spearman_comembership_with_mean_distance": rho(yardstick, mean_distance),
            "spearman_comembership_with_ward_comembership": rho(own, yardstick)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (read only to share j59's loader)")
    parser.add_argument("--components", type=int, default=32)
    parser.add_argument("--threshold", type=float, default=2.0)
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j69-ica")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames, args.dims, args.seed)
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    sources, converged = ica_sources(points, args.components, args.seed)
    axes = tail_axes(sources, failing_ids, args.name, args.threshold)
    tree = linkage(points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"),
                                                      failing, ids, "ward")[:10]
    checks = diagnostics(points, sources, converged, axes, ward, failing_ids, args.components, args.seed,
                         args.threshold)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
