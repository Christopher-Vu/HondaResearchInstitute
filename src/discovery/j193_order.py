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
else, near 0 when it barely outlives its own formation. It is the dendrogram version of a cluster's persistence
(as in scale-space and HDBSCAN cluster selection), and it reads only the tree. Order: score descending, ties by
m23's position.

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


def source_points(cache_path: Path, summary: str) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Route ids, failing mask and every route's point by cache_methods' m03 recipe (m15-source and route-L8)."""
    cm = load("cache_methods")
    with np.load(cache_path) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        x = cm.activations(cache, "driving_queries", [LAYER], summary)
    return ids, failing, cm.standardise(cm.embed("m03", x, failing, 32, 16, 0))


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


def gated_trees(cache_w50: Path, cache: Path, stored: dict[str, Path]) -> dict[str, dict]:
    cm = load("cache_methods")
    trees, reference = {}, None
    for name, (path, summary) in {"m15-source": (cache_w50, "window"), "route-L8": (cache, "route")}.items():
        ids, failing, points = source_points(path, summary)
        if reference is None:
            reference = (ids, failing)
        elif ids != reference[0] or not np.array_equal(failing, reference[1]):
            raise SystemExit("j193: the two caches disagree on routes or outcomes")
        ward = [frozenset(a["rollouts"]) for a in cm.axes_from(points, failing, ids, "ward")[:BUDGET]]
        if ward != axes_of(stored[name]):
            raise SystemExit(f"j193: Ward on the {name} points does not reproduce {stored[name]}")
        rows = np.flatnonzero(failing)
        trees[name] = tree_nodes(points[rows], [ids[i] for i in rows])
    return trees


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache_w50", type=Path, help="cache-w50.npz (m15-source's input)")
    parser.add_argument("cache", type=Path, help="cache.npz (route-L8's input)")
    parser.add_argument("--m15", type=Path, required=True)
    parser.add_argument("--route-l8", type=Path, required=True)
    parser.add_argument("--m23", type=Path, required=True)
    parser.add_argument("--name", default="j193-lifetime")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    stored = {"m15-source": args.m15, "route-L8": args.route_l8}
    trees = gated_trees(args.cache_w50, args.cache, stored)
    m23 = axes_of(args.m23)
    kept = replay({name: axes_of(path) for name, path in stored.items()})
    if [k[0] for k in kept] != m23:
        raise SystemExit("j193: the round robin on the stored sources does not reproduce m23.json")
    rows = []
    for position, (axis, source, rank) in enumerate(kept, start=1):
        if axis not in trees[source]:
            raise SystemExit(f"j193: m23 axis {position} is not a node of {source}'s Ward tree")
        birth, death = trees[source][axis]
        rows.append({"m23_position": position, "source": source, "source_rank": rank, "size": len(axis),
                     "birth": round(birth, 4), "death": round(death, 4), "score": round(lifetime(birth, death), 4)})
    order = ordered([lifetime(*trees[s][a]) for a, s, _ in kept])
    out = {"method": args.name, "sources": [str(args.m23)], "order_of_m23_positions": [i + 1 for i in order],
           "axes": [{"name": f"{args.name} axis {k + 1} (m23 axis {i + 1}, {kept[i][1]} #{kept[i][2]})",
                     "rollouts": sorted(kept[i][0])} for k, i in enumerate(order)]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    sizes = [r["size"] for r in rows]
    print(json.dumps({"method": args.name, "gates": "passed (two Ward sources, m23 replay, every axis a tree node)",
                      "m23_axes": rows, "new_order_of_m23_positions": out["order_of_m23_positions"],
                      "new_sizes": [sizes[i] for i in order],
                      "spearman_score_size": round(float(spearmanr([r["score"] for r in rows], sizes)[0]), 3)},
                     indent=1))


if __name__ == "__main__":
    main()
