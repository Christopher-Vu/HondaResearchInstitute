#!/usr/bin/env python3
"""j193: m23's own ten axes, put in a new order by a label-free score; the set of axes does not change.

    PYTHONPATH=src python src/discovery/j193_order.py CACHE_W50 CACHE --m15 m15-source.json --route-l8 route-L8.json \
        --m23 m23.json --output j193.json

Why. The rank-averaged best match (the mean over k = 1..10 of a unit's best Jaccard among the first k axes) rewards an
early match. D21 (results/h21/h27-m15-vs-m23/report.md) found that on H27 most of m15-source's lead over m23 is
"delay": m23's round robin puts a useful m15-source axis later, behind a large route-L8 axis. m23's order is fixed by
pool_axes.py (source 1 axis 1, source 2 axis 1, source 1 axis 2, ...), so it says nothing about which axis is a
distinct group. This family keeps m23's ten axes and orders them by how distinct each one is in its own source's
Ward tree, with no label.

Score (j193): the axis's relative lifetime in its source's Ward tree. Every axis of m15-source and route-L8 is a Ward
cluster (an fcluster maxclust cut), so it is a node of the tree: it is born at the height of the merge that forms it
(h_birth, 0 for a single route) and dies at the height at which it merges into a larger cluster (h_death). The score is
1 - h_birth / h_death, in [0, 1]: near 1 when the group is tight compared with the distance at which it joins anything
else, near 0 when it barely outlives its own formation. It equals 1 - exp(-(ln h_death - ln h_birth)), so it orders
axes by lifetime on a log-height scale. It is not HDBSCAN's cluster stability (a sum over members of lambda_p -
lambda_birth, lambda = 1 / height) nor a topological persistence (a difference of heights); attribution corrected
2026-12-14 (results/h21/cite-audit-methods-20261214-r22.md). It reads only the tree. Order: score descending, ties by
m23's position.

Score (j194, `--score stability`, one change): the axis's cluster-wise stability (Hennig 2007, Computational
Statistics and Data Analysis 52:258-271; record verified, method as in the author's fpc clusterboot documentation, body
not read; attribution corrected 2026-12-14) in its own source: over DRAWS random 80%
subsamples of all routes (seeds 1..DRAWS), the source's recipe is refitted (standardise, PCA 32, standardise, Ward on
the kept failing routes, m15's cut schedule, first 10 axes), and the score is the mean over draws of the axis's best
Jaccard with a refitted axis, both restricted to the kept failing routes. Same order rule. fpc's clusterboot resamples
by the bootstrap by default, and its "subset" scheme keeps floor(n / 2) points by default (subtuning); so the 80%
subsets are this script's choice, and the documentation's Jaccard guides (0.6, 0.75, 0.85), which it says refer to the
bootstrap, apply here only loosely (noted 2026-12-19, results/h21/cite-audit-neurips-20261219-r25.md).

Spaces, gated (the script stops otherwise): m15-source is Ward on m15's points (cache-w50.npz, `driving_queries` L8,
50-frame window mean, standardised, PCA 32 on all routes, by j91's m15_points); route-L8 is the same recipe on the
whole-route mean (cache.npz, summary `route`). Ward on each must reproduce its stored source file, and pool_axes.py's
round robin on the two stored sources must reproduce the stored m23.json, which labels each m23 axis with its source.
Reads activations and pass/fail only.
"""
from __future__ import annotations

import argparse
import json
from itertools import zip_longest
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, LAYER, load

DUPLICATE_JACCARD = 0.8
DRAWS = 20


def source_inputs(cache_path: Path, summary: str) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Route ids, failing mask and every route's activations (layer 8 of `driving_queries`, the given summary)."""
    with np.load(cache_path) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = load("cache_methods").activations(cache, "driving_queries", [LAYER], summary)
    return ids, failing, x


def source_axes(x: np.ndarray, failing: np.ndarray, ids: list[str]) -> tuple[np.ndarray, list[frozenset]]:
    """cache_methods' m03 recipe (m15-source and route-L8): the points and Ward's first 10 axes."""
    cm = load("cache_methods")
    points = cm.standardise(cm.embed("m03", x, failing, 32, 16, 0))
    return points, [frozenset(a["rollouts"]) for a in cm.axes_from(points, failing, ids, "ward")[:BUDGET]]


def stability(x: np.ndarray, failing: np.ndarray, ids: list[str], axes: list[frozenset], draws: int) -> list[float]:
    """Per axis, the mean over `draws` random 80% subsamples of all routes of its best Jaccard with the refitted
    source's axes, both restricted to the kept failing routes (0 when the axis loses every route)."""
    totals = np.zeros(len(axes))
    for seed in range(1, draws + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept_ids = [ids[i] for i in keep]
        _, again = source_axes(x[keep], failing[keep], kept_ids)
        within = {ids[i] for i in keep if failing[i]}
        for k, axis in enumerate(axes):
            a = axis & within
            totals[k] += max((len(a & b) / len(a | b) for b in again if a | b), default=0.0) if a else 0.0
    return (totals / draws).tolist()


def tree_nodes(points: np.ndarray, ids: list[str]) -> dict[frozenset, tuple[float, float]]:
    """Every node of the Ward tree on `points` (rows = `ids`): member set -> (birth height, death height). A leaf is
    born at 0; the root dies at its own height (score 0)."""
    tree = linkage(points, method="ward")
    n = len(ids)
    members: list[frozenset] = [frozenset([r]) for r in ids]
    birth = [0.0] * n
    death = [0.0] * (2 * n - 1)
    for step, (a, b, height, _) in enumerate(tree):
        members.append(members[int(a)] | members[int(b)])
        birth.append(float(height))
        death[int(a)] = death[int(b)] = float(height)
    death[-1] = birth[-1]
    return {m: (birth[i], death[i]) for i, m in enumerate(members)}


def lifetime(birth: float, death: float) -> float:
    return 0.0 if death <= 0 else 1.0 - birth / death


def replay(sources: dict[str, list[frozenset]]) -> list[tuple[frozenset, str, int]]:
    """pool_axes.py's round robin, each kept axis labelled (source, 1-based rank)."""
    jac = lambda a, b: len(a & b) / len(a | b)
    kept: list[tuple[frozenset, str, int]] = []
    for rank, layer in enumerate(zip_longest(*sources.values())):
        for name, axis in zip(sources, layer):
            if axis and len(kept) < BUDGET and all(jac(axis, k[0]) < DUPLICATE_JACCARD for k in kept):
                kept.append((axis, name, rank + 1))
    return kept


def ordered(scores: list[float]) -> list[int]:
    """Positions by score descending, ties by the original position."""
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))


def axes_of(path: Path) -> list[frozenset]:
    return [frozenset(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]


def gated_sources(cache_w50: Path, cache: Path, stored: dict[str, Path]) -> dict[str, dict]:
    """Per source: its inputs and its failing routes' Ward tree, after the gates."""
    sources, reference = {}, None
    for name, (path, summary) in {"m15-source": (cache_w50, "window"), "route-L8": (cache, "route")}.items():
        ids, failing, x = source_inputs(path, summary)
        if reference is None:
            reference = (ids, failing)
        elif ids != reference[0] or not np.array_equal(failing, reference[1]):
            raise SystemExit("j193: the two caches disagree on routes or outcomes")
        points, ward = source_axes(x, failing, ids)
        if ward != axes_of(stored[name]):
            raise SystemExit(f"j193: Ward on the {name} points does not reproduce {stored[name]}")
        rows = np.flatnonzero(failing)
        sources[name] = {"ids": ids, "failing": failing, "x": x,
                         "tree": tree_nodes(points[rows], [ids[i] for i in rows])}
    return sources


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache_w50", type=Path, help="cache-w50.npz (m15-source's input)")
    parser.add_argument("cache", type=Path, help="cache.npz (route-L8's input)")
    parser.add_argument("--m15", type=Path, required=True)
    parser.add_argument("--route-l8", type=Path, required=True)
    parser.add_argument("--m23", type=Path, required=True)
    parser.add_argument("--score", choices=("lifetime", "stability"), default="lifetime")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--name", default="j193-lifetime")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    stored = {"m15-source": args.m15, "route-L8": args.route_l8}
    sources = gated_sources(args.cache_w50, args.cache, stored)
    m23 = axes_of(args.m23)
    kept = replay({name: axes_of(path) for name, path in stored.items()})
    if [k[0] for k in kept] != m23:
        raise SystemExit("j193: the round robin on the stored sources does not reproduce m23.json")
    stable = {name: dict(zip(axes, stability(src["x"], src["failing"], src["ids"], axes, args.draws)))
              for name, src in sources.items() for axes in [[a for a, s, _ in kept if s == name]]}
    rows, scores = [], []
    for position, (axis, source, rank) in enumerate(kept, start=1):
        if axis not in sources[source]["tree"]:
            raise SystemExit(f"j193: m23 axis {position} is not a node of {source}'s Ward tree")
        birth, death = sources[source]["tree"][axis]
        scores.append(lifetime(birth, death) if args.score == "lifetime" else stable[source][axis])
        rows.append({"m23_position": position, "source": source, "source_rank": rank, "size": len(axis),
                     "birth": round(birth, 4), "death": round(death, 4), "lifetime": round(lifetime(birth, death), 4),
                     "stability": round(stable[source][axis], 4), "score": round(scores[-1], 4)})
    order = ordered(scores)
    out = {"method": args.name, "sources": [str(args.m23)], "order_of_m23_positions": [i + 1 for i in order],
           "axes": [{"name": f"{args.name} axis {k + 1} (m23 axis {i + 1}, {kept[i][1]} #{kept[i][2]})",
                     "rollouts": sorted(kept[i][0])} for k, i in enumerate(order)]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    sizes = [r["size"] for r in rows]
    print(json.dumps({"method": args.name, "gates": "passed (two Ward sources, m23 replay, every axis a tree node)",
                      "m23_axes": rows, "new_order_of_m23_positions": out["order_of_m23_positions"],
                      "new_sizes": [sizes[i] for i in order],
                      "score": args.score,
                      "spearman_score_size": round(float(spearmanr(scores, sizes)[0]), 3),
                      "spearman_lifetime_stability": round(float(spearmanr([r["lifetime"] for r in rows],
                                                                           [r["stability"] for r in rows])[0]), 3)},
                     indent=1))


if __name__ == "__main__":
    main()
