#!/usr/bin/env python3
"""j34: consensus clustering of the failing routes (exploratory, H21b; family B, stability).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j34_consensus.py CACHE CACHE_W50 --output j34.json

Many cheap clusterings, each on a perturbed input, are combined in a co-association matrix over the failing routes;
only groups that recur in most runs become axes, ranked by how strongly they recur. Label-free: reads activations and
the pass/fail flag only.

One run: a view drawn from {route mean, 6-frame window, 50-frame window} x `driving_queries` layers {5, 8, 10, 20};
80% of all routes drawn without replacement; a random half of the 896 units; standardise and PCA 32 fitted on the
drawn routes; Ward or k-means (equal odds) on the drawn failing routes, k uniform in 2..10.
Co-association C[i, j] = runs that put i and j together / runs that drew both. Candidates are the nodes of the
average-linkage tree on 1 - C with at least MIN_SIZE routes. A candidate's recurrence in a run is the best Jaccard of
its drawn members with any of that run's clusters; it is kept if that is at least 0.5 in more than half the runs that
drew at least MIN_SIZE of its members, and ranked by mean recurrence. A candidate whose Jaccard with one already kept
is at least 0.8 is skipped (pool_axes.py's rule). Top 10.

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`): the co-association (together / drawn
together, 0 if never drawn together), the 80% route draw and average linkage on 1 - C match ConsensusClusterPlus's
defaults for Monti et al. (2003)'s consensus clustering, except that it keeps one matrix per k, where this pools runs
with different k and algorithms into one matrix, as Fred and Jain (2005)'s evidence accumulation does. Neither work
is cited as the source. Other seeds (measured): seed 1 keeps 5 axes and seed 2 keeps 2; seed 0's 29-, 37- and
19-route axes recur exactly under seed 1, and its 5-route axis under neither.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage, to_tree
from scipy.spatial.distance import squareform
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

LAYERS = (5, 8, 10, 20)
VIEWS = (("route", 0), ("window6", 1), ("window50", 1))
RUNS = 300
SAMPLE = 0.8
UNIT_SHARE = 0.5
DIMS = 32
KS = tuple(range(2, 11))
MIN_SIZE = 5
RECUR = 0.5
SKIP = 0.8
BUDGET = 10


def standardise(x: np.ndarray) -> np.ndarray:
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def one_run(view: np.ndarray, failing: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Cluster labels for the drawn failing rows (indices into the failing set) of one perturbed run."""
    n, width = view.shape
    rows = np.sort(rng.choice(n, int(round(SAMPLE * n)), replace=False))
    units = np.sort(rng.choice(width, int(round(UNIT_SHARE * width)), replace=False))
    z = PCA(n_components=min(DIMS, len(units)), random_state=int(rng.integers(1 << 31))).fit_transform(
        standardise(view[np.ix_(rows, units)]))
    fail_rows = failing[rows]
    z = z[fail_rows]
    k = int(rng.choice(KS))
    if rng.random() < 0.5:
        labels = fcluster(linkage(z, "ward"), k, "maxclust")
    else:
        labels = KMeans(k, n_init=4, random_state=int(rng.integers(1 << 31))).fit_predict(z)
    failing_index = np.cumsum(failing) - 1
    return failing_index[rows[fail_rows]], labels


def coassociation(runs: list[tuple[np.ndarray, np.ndarray]], n_fail: int) -> np.ndarray:
    together = np.zeros((n_fail, n_fail))
    drawn = np.zeros((n_fail, n_fail))
    for members, labels in runs:
        drawn[np.ix_(members, members)] += 1
        together[np.ix_(members, members)] += labels[:, None] == labels[None, :]
    return np.where(drawn > 0, together / np.maximum(drawn, 1), 0.0)


def tree_groups(c: np.ndarray, min_size: int = MIN_SIZE) -> list[frozenset]:
    distance = 1.0 - c
    np.fill_diagonal(distance, 0.0)
    root = to_tree(linkage(squareform(distance, checks=False), "average"))
    groups, stack = [], [root]
    while stack:
        node = stack.pop()
        members = frozenset(node.pre_order())
        if min_size <= len(members) < len(c):
            groups.append(members)
        if not node.is_leaf():
            stack += [node.left, node.right]
    return groups


def recurrence(group: frozenset, runs: list[tuple[np.ndarray, np.ndarray]]) -> tuple[float, float]:
    """Mean best-match Jaccard over the runs that drew enough of the group, and the share of those at RECUR or more."""
    scores = []
    for members, labels in runs:
        drawn = group & set(members.tolist())
        if len(drawn) < MIN_SIZE:
            continue
        clusters = [set(members[labels == lab].tolist()) for lab in np.unique(labels)]
        scores.append(max(jaccard(drawn, h) for h in clusters))
    scores = np.array(scores)
    return (float(scores.mean()), float((scores >= RECUR).mean())) if len(scores) else (0.0, 0.0)


def ranked_axes(groups: list[frozenset], runs) -> list[tuple[frozenset, float, float]]:
    scored = [(g, *recurrence(g, runs)) for g in groups]
    kept = []
    for g, mean_recur, share in sorted(scored, key=lambda s: (-s[1], -len(s[0]), sorted(s[0]))):
        if share > 0.5 and all(jaccard(set(g), set(k)) < SKIP for k, _, _ in kept):
            kept.append((g, mean_recur, share))
        if len(kept) == BUDGET:
            break
    return kept


def load_views(cache_path: Path, w50_path: Path) -> tuple[list[str], np.ndarray, list[tuple[str, np.ndarray]]]:
    views = []
    with np.load(cache_path) as cache, np.load(w50_path) as w50:
        ids = cache["route_id"].tolist()
        if w50["route_id"].tolist() != ids:
            raise ValueError("cache and 50-frame cache rows differ")
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        for name, slot in VIEWS:
            source = w50 if name == "window50" else cache
            block = source["driving_queries"][:, slot]
            views += [(f"{name}-L{layer}", block[:, layer].astype(np.float32)) for layer in LAYERS]
    return ids, failing, views


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path)
    parser.add_argument("cache_w50", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j34-consensus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, views = load_views(args.cache, args.cache_w50)
    rng = np.random.default_rng(args.seed)
    runs, used = [], []
    for _ in range(RUNS):
        name, view = views[int(rng.integers(len(views)))]
        used.append(name)
        runs.append(one_run(view, failing, rng))
    fail_ids = [ids[i] for i in np.flatnonzero(failing)]
    c = coassociation(runs, len(fail_ids))
    kept = ranked_axes(tree_groups(c), runs)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "cache_w50": str(args.cache_w50),
                                                          "output": str(args.output)},
           "views_drawn": {v: used.count(v) for v in sorted(set(used))},
           "axes": [{"name": f"{args.name} axis {i + 1}", "rollouts": sorted(fail_ids[j] for j in g),
                     "mean_recurrence": round(m, 4), "share_recurring": round(s, 4)}
                    for i, (g, m, s) in enumerate(kept)]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "axes": [(len(a["rollouts"]), a["mean_recurrence"]) for a in out["axes"]]}))


if __name__ == "__main__":
    main()
