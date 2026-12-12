#!/usr/bin/env python3
"""j138: failing routes grouped by evidence accumulation over many k-means partitions, as m23's window source.

    PYTHONPATH=src python src/discovery/j138_consensus.py CACHE_W50 --m15 m15-source.json --m23 m23.json \
        --output j138-source.json

Evidence accumulation (Fred and Jain 2005, not checked against the citation ledger): many cheap, diverse partitions of
the same routes vote on which pairs belong together. The co-association of two routes is the share of the partitions
that put them in one group; a group that many partitions agree on has high co-association inside and low outside.

The input is m15's exact Ward input (j91's m15_points: the 50-frame window mean of `driving_queries` L8 in
cache-w50.npz, standardised, PCA 32 fitted on all routes, scores standardised), so the only change from m15 is the
grouping. Each of RUNS base partitions draws k uniform in 2..20, a random SHARE of the 32 columns (a random feature
subspace) and a k-means seed, all from one numpy generator (seed 0), and runs k-means (`n_init` 1) on the 174 failing
routes in that subspace. Average linkage on the distance 1 - co-association gives one tree, cut on m15's schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a
cut). Reads activations and pass/fail only.

Earlier consensus rows: j28 (k-means co-association over a whole-route and an image-window view, Ward, not pooled)
and j34 (12 perturbed views, average linkage, kept only groups that recur in most runs, not pooled). Both emitted a
standalone list and lost whole-route L8's Wall axis; here the source is pooled with whole-route L8, as m23's is.

Diagnostics: whether Ward on m15's points reproduces m15's source (the script stops otherwise); the base partitions'
k and subspace size; the histogram of off-diagonal co-association and its bimodality coefficient; the Spearman of
1 - co-association with m15's point distance; group sizes per cut 2 to 12 and the groups of 2 routes or fewer; axis
sizes; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15 and the co-membership
Spearman with m23; stability over 5 random 80% subsamples of the failing routes and over consensus seeds 1 and 2; and,
report only, the source at other numbers of partitions and subspace shares.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import kurtosis, skew, spearmanr
from sklearn.cluster import KMeans

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j113_snf import cut_sizes
from discovery.j123_aib import comembership_with

RUNS = 500
KS = (2, 20)
SHARE = 0.5
SEED = 0
SENSITIVITY = ({"runs": 100}, {"runs": 1000}, {"share": 0.25}, {"share": 0.75}, {"share": 1.0})


def base_partitions(points: np.ndarray, runs: int = RUNS, share: float = SHARE, seed: int = SEED,
                    ks: tuple[int, int] = KS) -> tuple[np.ndarray, list[int]]:
    """One row of labels per base partition, and each partition's k."""
    rng = np.random.default_rng(seed)
    dims = points.shape[1]
    take = max(1, round(share * dims))
    labels, chosen = np.empty((runs, len(points)), int), []
    for r in range(runs):
        k = int(rng.integers(ks[0], ks[1] + 1))
        columns = np.sort(rng.choice(dims, take, replace=False))
        state = int(rng.integers(2**31 - 1))
        labels[r] = KMeans(n_clusters=k, n_init=1, random_state=state).fit_predict(points[:, columns])
        chosen.append(k)
    return labels, chosen


def coassociation(labels: np.ndarray) -> np.ndarray:
    """Share of the partitions (rows of `labels`) that put each pair of routes in one group."""
    together = np.zeros((labels.shape[1], labels.shape[1]))
    for row in labels:
        together += row[:, None] == row[None, :]
    return together / len(labels)


def consensus_tree(co: np.ndarray) -> np.ndarray:
    return linkage(squareform(1 - co, checks=False), "average")


def consensus_axes(points: np.ndarray, ids: list[str], name: str, runs: int = RUNS, share: float = SHARE,
                   seed: int = SEED) -> tuple[list[dict], np.ndarray, np.ndarray, list[int]]:
    labels, ks = base_partitions(points, runs, share, seed)
    co = coassociation(labels)
    tree = consensus_tree(co)
    axes = load("cache_methods").axes_from_partitions(lambda c: fcluster(tree, t=c, criterion="maxclust"),
                                                      np.ones(len(ids), bool), ids, name)
    return axes[:BUDGET], co, tree, ks


def source(points: np.ndarray, failing: np.ndarray, ids: list[str], name: str, **settings):
    """consensus_axes on the failing routes only."""
    failing_points, failing_ids = failing_only(points, failing, ids)
    return consensus_axes(failing_points, failing_ids, name, **settings)


def histogram(co: np.ndarray) -> dict:
    """Off-diagonal co-association in ten bins of width 0.1, and Sarle's bimodality coefficient (above 5/9 suggests
    two modes)."""
    values = co[np.triu_indices(len(co), 1)]
    n = len(values)
    coefficient = (skew(values) ** 2 + 1) / (kurtosis(values) + 3 * (n - 1) ** 2 / ((n - 2) * (n - 3)))
    return {"bins": [round(b, 1) for b in np.linspace(0, 1, 11)],
            "counts": np.histogram(values, np.linspace(0, 1, 11))[0].tolist(),
            "quantiles_0_10_25_50_75_90_100": [round(float(q), 3) for q in
                                               np.quantile(values, (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1))],
            "share_below_0.1": round(float((values < 0.1).mean()), 3),
            "share_above_0.9": round(float((values > 0.9).mean()), 3),
            "bimodality_coefficient": round(float(coefficient), 3)}


def stability(points: np.ndarray, ids: list[str], axes: list[dict], seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (on the kept routes)
    and to those from consensus seeds 1 and 2."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, consensus_axes(points[keep], kept, "sub")[0], set(kept)))
    other = [j71.best_match(axes, consensus_axes(points, ids, "seed", seed=s)[0]) for s in (1, 2)]
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3),
            "consensus_seed_1_2_per_axis": [[round(v, 2) for v in o] for o in other],
            "consensus_seed_median": round(float(np.median(other)), 3)}


def sensitivity(points: np.ndarray, ids: list[str], axes: list[dict], ward: list[dict]) -> list[dict]:
    """Report only: the source at other numbers of partitions and subspace shares."""
    j71, out = load("j71_motifs"), []
    for change in SENSITIVITY:
        other = consensus_axes(points, ids, "sens", **change)[0]
        out.append(change | {"axis_sizes": [len(a["rollouts"]) for a in other],
                             "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)],
                             "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--name", default="j138-consensus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j138: Ward on these points does not reproduce m15-source.json")
    failing_points, failing_ids = failing_only(points, failing, ids)
    axes, co, tree, ks = source(points, failing, ids, args.name)
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "failing_routes": len(failing_ids), "base_partitions": RUNS,
              "subspace_columns": max(1, round(SHARE * failing_points.shape[1])),
              "subspace_share": SHARE, "k_min_median_max": [min(ks), int(np.median(ks)), max(ks)],
              "coassociation": histogram(co),
              "spearman_one_minus_coassociation_with_m15_distance": round(float(spearmanr(
                  squareform(1 - co, checks=False), pdist(failing_points))[0]), 4)} | cut_sizes(tree) | {
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(axes, m23, failing_ids)} | stability(
        failing_points, failing_ids, axes) | {
        "sensitivity_report_only": sensitivity(failing_points, failing_ids, axes, ward)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "m15": str(args.m15), "m23": str(args.m23), "output": str(args.output),
        "runs": RUNS, "k_range": list(KS), "subspace_share": SHARE, "seed": SEED, "linkage": "average",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
