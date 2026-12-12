#!/usr/bin/env python3
"""j123: failing routes merged by the agglomerative information bottleneck over a codebook of frames.

    PYTHONPATH=src python src/discovery/j123_aib.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j123-source.json

Each failing route becomes a distribution p(c | route) over frame codewords. Every valid frame of every route (all 593,
passing ones included; frames.npz `frames` at layer 8 of `driving_queries`, the last `n_frames` of 50) is put in m15's
space by j51's m15_frame_clouds: m15's projection, fitted on the route window means of cache-w50.npz
(`driving_queries[:, 1, 8]`, the 50-frame window mean, which equals the mean of the valid frames up to float16
rounding), applied to the frame. One k-means codebook (seed 0) is fitted on all those frames, and each failing route
is its frequency of frames per codeword. The routes carry equal mass p(route) = 1/174.

The agglomerative information bottleneck (aIB; Slonim and Tishby 1999, not checked against the citation ledger) starts
with each route as its own cluster and merges, at each step, the pair whose merge loses the least mutual information
I(cluster; codeword). That loss is (p_a + p_b) times the Jensen-Shannon divergence of the two clusters' codeword
distributions, weighted p_a / (p_a + p_b) and p_b / (p_a + p_b). Ties go to the lowest index pair. The merges form one
tree, cut on m15's schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes,
largest first within a cut). Unlike Ward on the square-root bags (j109), the cost is in bits of codeword information
and is weighted by cluster mass, not by squared distance between group centres. Reads activations and pass/fail only.

Diagnostics: whether the frame space's route points equal m15's points; whether Ward on m15's points reproduces m15's
source (the script stops otherwise); codeword use over the failing routes; the Spearman of the pairwise
Jensen-Shannon divergence between routes with the distance between their m15 points; I(route; codeword); per cut 2 to
12 the group sizes, the groups of 1 or 2 routes, and the share of I(route; codeword) kept; the last merge costs; axis
sizes; stability over 5 random 80% subsamples of the failing routes (codebook refitted on the kept routes' frames);
best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15 and the co-membership Spearman with
m23; and, report only, the same source at other codebook sizes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.special import rel_entr
from scipy.stats import spearmanr
from sklearn.cluster import KMeans

from discovery.j76_sfa import BUDGET, LAYER, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j108_topics import codeword_use, quantiles

CODEBOOK_SIZE = 128
SENSITIVITY_SIZES = (32, 64, 256)
WINDOW = 1  # cache_methods.SUMMARY["window"]
LN2 = np.log(2.0)


def route_clouds(cache_path: Path, frames_path: Path) -> tuple[list[str], np.ndarray, np.ndarray, list[np.ndarray]]:
    """Route ids, the failing mask, every route's point and every route's valid frames, all in m15's space."""
    with np.load(cache_path) as cache:
        ids, meta = cache["route_id"].tolist(), cache["meta"].tolist()
        window = cache["driving_queries"][:, WINDOW, LAYER].astype(np.float32)  # m15 fits in float32
    with np.load(frames_path) as f:
        if f["route_id"].tolist() != ids or f["meta"].tolist() != meta or str(f["site"]) != "driving_queries":
            raise SystemExit("j123: frames.npz and the window cache disagree on routes, outcomes or site")
        frames = f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64)
        n_frames = f["n_frames"]
    points, clouds = load("j51_swd").m15_frame_clouds(window, frames, n_frames, 32, 0)
    failing = np.array([not json.loads(m)["success"] for m in meta])
    return ids, failing, points, clouds


def codebook(frames: np.ndarray, size: int, seed: int = 0) -> KMeans:
    return KMeans(n_clusters=size, n_init=4, random_state=seed).fit(frames)


def codeword_counts(clouds: list[np.ndarray], model: KMeans) -> tuple[np.ndarray, list[np.ndarray]]:
    """(routes, size) frames per codeword and each route's codeword sequence."""
    codes = [model.predict(c) for c in clouds]
    return np.stack([np.bincount(c, minlength=model.n_clusters) for c in codes]), codes


def mutual_information(weights: np.ndarray, conditionals: np.ndarray) -> float:
    """I(Z; C) in bits for clusters with masses p(z) and rows p(c | z)."""
    marginal = weights @ conditionals
    return float(weights @ rel_entr(conditionals, marginal).sum(1)) / LN2


def merge_cost(w_a: float, p_a: np.ndarray, w_b, p_b: np.ndarray):
    """Information lost (bits) by merging cluster a with each cluster b: (w_a + w_b) times their weighted JS divergence.
    w_b may be a vector of masses with p_b one row per cluster."""
    w = w_a + w_b
    mix = (w_a * p_a + np.asarray(w_b)[..., None] * p_b) / np.asarray(w)[..., None]
    return (w_a * rel_entr(p_a, mix).sum(-1) + w_b * rel_entr(p_b, mix).sum(-1)) / LN2


def aib_merges(conditionals: np.ndarray, weights: np.ndarray) -> list[tuple[int, int, float]]:
    """Greedy aIB: n - 1 merges (kept, absorbed, cost), each the active pair of least information loss. The merged
    cluster keeps the lower index; ties go to the first pair in row-major order."""
    n = len(weights)
    w, p = weights.astype(float).copy(), conditionals.astype(float).copy()
    cost = np.full((n, n), np.inf)  # upper triangle only: cost[i, j] for i < j
    for i in range(n - 1):
        cost[i, i + 1:] = merge_cost(w[i], p[i], w[i + 1:], p[i + 1:])
    alive = np.ones(n, bool)
    merges = []
    for _ in range(n - 1):
        a, b = np.unravel_index(int(np.argmin(cost)), cost.shape)
        merges.append((int(a), int(b), float(cost[a, b])))
        p[a] = (w[a] * p[a] + w[b] * p[b]) / (w[a] + w[b])
        w[a] += w[b]
        alive[b] = False
        cost[b, :], cost[:, b] = np.inf, np.inf
        lower, upper = np.flatnonzero(alive[:a]), a + 1 + np.flatnonzero(alive[a + 1:])
        cost[lower, a] = merge_cost(w[a], p[a], w[lower], p[lower])
        cost[a, upper] = merge_cost(w[a], p[a], w[upper], p[upper])
    return merges


def labels_at(merges: list[tuple[int, int, float]], n: int, k: int) -> np.ndarray:
    """Cluster label per route after the first n - k merges (k clusters)."""
    labels = np.arange(n)
    for a, b, _ in merges[: n - k]:
        labels[labels == b] = a
    return labels


def aib_axes(counts: np.ndarray, failing: np.ndarray, ids: list[str], name: str):
    """Axes of the failing routes at m15's cut schedule; also the merges, the conditionals and partition(k)."""
    rows = np.flatnonzero(failing)
    conditionals = counts[rows] / counts[rows].sum(1, keepdims=True)
    weights = np.full(len(rows), 1.0 / len(rows))
    merges = aib_merges(conditionals, weights)
    partition = lambda k: labels_at(merges, len(rows), k)
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)
    return axes[:BUDGET], merges, conditionals, partition


def source(clouds: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, size: int, seed: int = 0):
    """Codebook on every route's frames, then aIB on the failing routes' codeword distributions."""
    counts, codes = codeword_counts(clouds, codebook(np.concatenate(clouds), size, seed))
    return aib_axes(counts, failing, ids, name), counts, codes


def cut_summary(partition, conditionals: np.ndarray, cuts=range(2, 13)) -> list[dict]:
    """Per cut: group sizes, groups of 1 or 2 routes, and the share of I(route; codeword) the clusters keep."""
    n = len(conditionals)
    total = mutual_information(np.full(n, 1.0 / n), conditionals)
    out = []
    for k in cuts:
        labels = np.asarray(partition(k))
        groups = [np.flatnonzero(labels == c) for c in np.unique(labels)]
        weights = np.array([len(g) / n for g in groups])
        merged = np.stack([conditionals[g].mean(0) for g in groups])
        out.append({"k": k, "sizes": sorted((len(g) for g in groups), reverse=True),
                    "groups_of_1_or_2": sum(len(g) <= 2 for g in groups),
                    "information_kept": round(mutual_information(weights, merged) / total, 4)})
    return out


def js_vs_m15(conditionals: np.ndarray, points: np.ndarray) -> float:
    n = len(conditionals)
    js = pdist(conditionals, lambda a, b: float(merge_cost(1.0 / n, a, 1.0 / n, b)))
    return round(float(spearmanr(js, pdist(points))[0]), 4)


def stability(clouds, failing, ids, axes, size: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    codebook refitted on the kept routes' frames), on the kept failing routes."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", size)[0][0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def comembership_with(axes: list[dict], others: list[dict], ids: list[str]) -> float:
    j65 = load("j65_bicluster")
    return round(float(spearmanr(j65.comembership_distance(axes, ids), j65.comembership_distance(others, ids))[0]), 4)


def sensitivity(clouds, failing, ids, axes, ward, sizes=SENSITIVITY_SIZES) -> list[dict]:
    """Report only: the source at other codebook sizes, against the chosen one and m15's axes."""
    j71, out = load("j71_motifs"), []
    for size in sizes:
        (other, _, conditionals, partition), _, _ = source(clouds, failing, ids, f"size{size}", size)
        out.append({"size": size, "axis_sizes": [len(a["rollouts"]) for a in other],
                    "information_kept_at_2_3_5": [c["information_kept"] for c in cut_summary(partition, conditionals,
                                                                                            (2, 3, 5))],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)],
                    "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--size", type=int, default=CODEBOOK_SIZE)
    parser.add_argument("--name", default="j123-aib")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    cloud_ids, cloud_failing, cloud_points, clouds = route_clouds(args.cache, args.frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j123: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j123: the frame space's route points are not m15's points (max gap {gap})")
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j123: Ward on these points does not reproduce m15-source.json")
    failing_points, failing_ids = failing_only(points, failing, ids)
    (axes, merges, conditionals, partition), counts, codes = source(clouds, failing, ids, args.name, args.size)
    rows = np.flatnonzero(failing)
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(sum(len(c) for c in clouds)), "frames_failing": int(counts[rows].sum()),
              "codebook_size": args.size, "codewords_used_by_failing": int((counts[rows].sum(0) > 0).sum())} | {
        f"failing_{k}": v for k, v in codeword_use(counts[rows], [codes[i] for i in rows]).items()} | {
        "spearman_js_with_m15_distance": js_vs_m15(conditionals, failing_points),
        "information_route_codeword_bits": round(mutual_information(np.full(len(rows), 1 / len(rows)), conditionals), 4),
        "last_12_merge_costs_bits": [round(c, 5) for _, _, c in merges[-12:]],
        "cuts": cut_summary(partition, conditionals), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(axes, m23, failing_ids)} | stability(
        clouds, failing, ids, axes, args.size) | {
        "codebook_size_sensitivity_report_only": sensitivity(clouds, failing, ids, axes, ward)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "codebook_seed": 0, "route_mass": "uniform",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
