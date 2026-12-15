#!/usr/bin/env python3
"""j173: failing routes compared by ordinal-pattern (Bandt-Pompe) histograms of their frame trajectories.

    PYTHONPATH=src python src/discovery/j173_ordinal.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j173-source.json

Every valid frame of every route (frames.npz `frames` at layer 8 of `driving_queries`, the last `n_frames` of 50, so
W = all valid frames, 21 to 50, as j123) is put in m15's space by j51's m15_frame_clouds (through j123's route_clouds,
behind j158's three gates). For each of the first P of m15's 32 coordinates, every window of D values at delay tau,
(x_t, x_t+tau, ..., x_t+(D-1)tau), becomes its ordinal pattern: the permutation that sorts it (Bandt and Pompe 2002,
Phys. Rev. Lett. 88, 174102, for tau = 1; the delay is a later extension; not in the citation ledger; see
results/h21/cite-audit-methods-20261214-r21.md). Ties in a window are broken by first occurrence:
of two equal values, the earlier one ranks lower (a stable argsort). A pattern is numbered by its lexicographic rank
among the D! permutations, so a strictly rising window is pattern 0. A route is its P normalised D!-bin histograms.
Only the rank order inside each window counts, so the encoding ignores the level and the scale of every coordinate
(any increasing map of a coordinate leaves it unchanged); m15's standardisation does not matter, its rotation does.

The distance between two routes is the Jensen-Shannon distance (base 2, in [0, 1]) of their concatenated histograms
divided by P, which is the square root of the mean over coordinates of the per-coordinate Jensen-Shannon divergence.
Average linkage on the failing routes (j53's linkage_partition), cut on m15's schedule (cache_methods.
axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut).

D, tau and P come from a label-free rule fixed before any H21b output, in this order (`choose`):
  tau: the smallest delay in TAUS at which, at D = 3, the median over the 32 coordinates of the share of monotone
       windows (rising or falling) over all valid frames of all 593 routes is at most 0.5, the share of a random walk;
       above it, the patterns mostly record that a trend goes on. None -> the largest delay.
  D:   with that tau, the largest D in DIMENSIONS at which the median, over the failing routes and the 32
       coordinates, of the share of empty bins in a route's histogram is at most 0.5. None -> the smallest D.
  P:   with that D and tau, the P in COMPONENTS with the fewest groups of 1 or 2 routes summed over cuts 2 to 12, then
       the highest median stability over 5 random 80% subsamples (rounded to 0.01), then the larger P.
Never by score. Reads activations and pass/fail only.

Diagnostics: the three gates; the rule's numbers; pattern use (share of the D! patterns seen over the failing routes,
per coordinate); the empty-bin share of a route's histogram; the monotone share; windows with a tie; permutation
entropy per coordinate (normalised by log D!); pairs at distance 0; the Spearman of the distance with m15's point
distance; groups and near-singletons at cuts 2 to 12; the last merge heights; axis sizes; stability; best-match
Jaccard both ways to m15's axes; j65's co-membership checks against m15 and the co-membership Spearman with m23; and,
report only, the chosen axes' best match at the other tau and the neighbouring D.
"""
from __future__ import annotations

import argparse
import json
from math import factorial
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only
from discovery.j123_aib import comembership_with
from discovery.j158_sax import CUTS, cut_summary, gated_inputs

TAUS = (1, 2, 3)
DIMENSIONS = (3, 4, 5)
COMPONENTS = (4, 8, 16, 32)
MAX_MONOTONE = 0.5
MAX_EMPTY = 0.5


def windows(series: np.ndarray, d: int, tau: int) -> np.ndarray:
    """(n, ...) -> (n - (d - 1) tau, d, ...): every window of d values at delay tau, in time order."""
    starts = np.arange(len(series) - (d - 1) * tau)
    return series[starts[:, None] + tau * np.arange(d)[None, :]]


def pattern_index(windows_: np.ndarray) -> np.ndarray:
    """(..., d) windows -> lexicographic rank of each window's sorting permutation among the d! permutations.
    A stable argsort breaks ties by first occurrence (the earlier of two equal values ranks lower)."""
    perm = np.moveaxis(np.argsort(windows_, axis=-1, kind="stable"), -1, 0)
    d = len(perm)
    index = np.zeros(perm.shape[1:], dtype=np.int64)
    for i in range(d - 1):
        smaller_later = sum((perm[j] < perm[i]).astype(np.int64) for j in range(i + 1, d))
        index += smaller_later * factorial(d - 1 - i)
    return index


def ordinal_codes(series: np.ndarray, d: int, tau: int) -> np.ndarray:
    """(n, p) -> (n - (d - 1) tau, p) pattern per window and coordinate."""
    return pattern_index(np.moveaxis(windows(series, d, tau), 1, -1))


def ordinal_histograms(series: np.ndarray, d: int, tau: int) -> np.ndarray:
    """(n, p) -> (p, d!) normalised pattern histogram per coordinate."""
    codes = ordinal_codes(series, d, tau)
    counts = np.stack([np.bincount(codes[:, c], minlength=factorial(d)) for c in range(codes.shape[1])])
    return counts / len(codes)


def permutation_entropy(histogram: np.ndarray) -> np.ndarray:
    """Shannon entropy (nats) of pattern histograms along the last axis; log d! for the uniform one."""
    h = np.asarray(histogram, dtype=float)
    return -np.where(h > 0, h * np.log(np.where(h > 0, h, 1.0)), 0.0).sum(-1)


def last_frames(clouds: list[np.ndarray], n: int | None) -> list[np.ndarray]:
    """j174: every route keeps only its last n valid frames, so every route has the same number of windows."""
    return clouds if n is None else [c[-n:] for c in clouds]


def encode(clouds: list[np.ndarray], rows, p: int, d: int, tau: int) -> np.ndarray:
    """(len(rows), p, d!) histograms of the first p coordinates."""
    return np.stack([ordinal_histograms(clouds[i][:, :p], d, tau) for i in rows])


def js_distance(histograms: np.ndarray) -> np.ndarray:
    """(routes, p, bins) -> (routes, routes) Jensen-Shannon distance (base 2) of the concatenated histograms / p."""
    flat = histograms.reshape(len(histograms), -1) / histograms.shape[1]
    xlogx = lambda v: np.where(v > 0, v * np.log2(np.where(v > 0, v, 1.0)), 0.0)
    own = xlogx(flat).sum(1)
    out = np.zeros((len(flat), len(flat)))
    for i in range(len(flat)):
        mix = 0.5 * (flat[i] + flat)
        divergence = 0.5 * (own[i] + own) - xlogx(mix).sum(1)
        out[i] = np.sqrt(np.clip(divergence, 0.0, None))
    out = 0.5 * (out + out.T)
    np.fill_diagonal(out, 0.0)
    return out


def source(clouds: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, p: int, d: int, tau: int):
    """Axes of the failing routes from ordinal-pattern histograms; also the distances, histograms and partition(k)."""
    histograms = encode(clouds, np.flatnonzero(failing), p, d, tau)
    distances = js_distance(histograms)
    partition = load("j53_dtw").linkage_partition(distances, "average")
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)[:BUDGET]
    return axes, distances, histograms, partition


def stability(clouds, failing, ids, axes, p: int, d: int, tau: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept ones."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", p, d, tau)[0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def monotone_share(clouds: list[np.ndarray], tau: int, d: int = 3) -> float:
    """Median over coordinates of the share of windows that are rising or falling, over all given routes."""
    codes = np.concatenate([ordinal_codes(c, d, tau) for c in clouds])
    return float(np.median(((codes == 0) | (codes == factorial(d) - 1)).mean(0)))


def empty_share(histograms: np.ndarray) -> float:
    """Median over routes and coordinates of the share of a histogram's bins that are empty."""
    return float(np.median((histograms == 0).mean(-1)))


def choose(clouds, failing, ids) -> dict:
    """The label-free rule in the module docstring: tau, then D, then P."""
    rows, width = np.flatnonzero(failing), clouds[0].shape[1]
    monotone = {t: round(monotone_share(clouds, t), 4) for t in TAUS}
    tau = next((t for t in TAUS if monotone[t] <= MAX_MONOTONE), TAUS[-1])
    empty = {d: round(empty_share(encode(clouds, rows, width, d, tau)), 4) for d in DIMENSIONS}
    d = max((v for v in DIMENSIONS if empty[v] <= MAX_EMPTY), default=DIMENSIONS[0])
    per_p = {}
    for p in COMPONENTS:
        axes, _, _, partition = source(clouds, failing, ids, f"p{p}", p, d, tau)
        per_p[p] = {"groups_of_1_or_2_cuts_2_to_12": sum(c["groups_of_1_or_2"] for c in cut_summary(partition)),
                    "stability": stability(clouds, failing, ids, axes, p, d, tau)["subsample_median"],
                    "axis_sizes": [len(x["rollouts"]) for x in axes]}
    p = min(COMPONENTS, key=lambda v: (per_p[v]["groups_of_1_or_2_cuts_2_to_12"], -round(per_p[v]["stability"], 2), -v))
    return {"P": p, "D": d, "tau": tau, "monotone_share_by_tau_at_D3": monotone, "empty_share_by_D": empty,
            "by_P": per_p}


def pattern_checks(clouds, failing, histograms: np.ndarray, distances: np.ndarray, points: np.ndarray, d: int,
                   tau: int) -> dict:
    """Pattern use, empty bins, ties, entropy, distance ties and agreement with m15's point distance."""
    rows, upper = np.flatnonzero(failing), np.triu_indices(len(histograms), 1)
    p = histograms.shape[1]
    win = [np.moveaxis(windows(clouds[i][:, :p], d, tau), 1, -1) for i in rows]
    ties = sum(int((np.diff(np.sort(w, -1), axis=-1) == 0).any(-1).sum()) for w in win)
    pooled = histograms.mean(0)
    entropy = permutation_entropy(histograms) / np.log(factorial(d))
    return {"windows_failing": int(sum(w.shape[0] for w in win)) * p,
            "windows_per_route_min_median_max": [int(min(w.shape[0] for w in win)),
                                                 float(np.median([w.shape[0] for w in win])),
                                                 int(max(w.shape[0] for w in win))],
            "windows_with_a_tie": ties,
            "pattern_use_per_coordinate": np.round((pooled > 0).mean(-1), 3).tolist(),
            "empty_bin_share_per_coordinate_median": np.round(np.median((histograms == 0).mean(-1), 0), 3).tolist(),
            "monotone_share_failing_per_coordinate": np.round(pooled[:, [0, -1]].sum(-1), 3).tolist(),
            "pooled_pattern_shares_coordinate_0": np.round(pooled[0], 3).tolist(),
            "permutation_entropy_normalised_median_per_coordinate": np.round(np.median(entropy, 0), 3).tolist(),
            "permutation_entropy_normalised_of_pooled_per_coordinate":
                np.round(permutation_entropy(pooled) / np.log(factorial(d)), 3).tolist(),
            "pairs_at_distance_0": int((distances[upper] == 0).sum()),
            "distance_min_median_max": [round(float(f(distances[upper])), 4) for f in (np.min, np.median, np.max)],
            "spearman_js_with_m15_distance": round(float(spearmanr(distances[upper], pdist(points))[0]), 4)}


def sensitivity(clouds, failing, ids, axes, p: int, d: int, tau: int) -> list[dict]:
    """Report only: the chosen axes' best match at the other tau and the neighbouring D."""
    j71, out = load("j71_motifs"), []
    i = DIMENSIONS.index(d)
    settings = [(d, t) for t in TAUS if t != tau] + [(v, tau) for v in DIMENSIONS[max(i - 1, 0): i + 2] if v != d]
    for sd, st in settings:
        other = source(clouds, failing, ids, "other", p, sd, st)[0]
        out.append({"D": sd, "tau": st, "axis_sizes": [len(x["rollouts"]) for x in other],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--fixed", type=int, nargs=3, metavar=("P", "D", "TAU"),
                        help="a later try: use these coordinates, dimension and delay instead of the rule")
    parser.add_argument("--last", type=int, help="j174: read only each route's last LAST valid frames (after the gates)")
    parser.add_argument("--name", default="j173-ordinal")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_inputs(args.cache, args.frames, args.m15)
    failing_points, failing_ids = failing_only(points, failing, ids)
    clouds = last_frames(clouds, args.last)
    rule = choose(clouds, failing, ids) if args.fixed is None else dict(zip(("P", "D", "tau"), args.fixed)) | {
        "fixed_by_flag": True}
    p, d, tau = rule["P"], rule["D"], rule["tau"]
    axes, distances, histograms, partition = source(clouds, failing, ids, args.name, p, d, tau)
    tree = linkage(squareform(distances, checks=False), method="average")
    rows = np.flatnonzero(failing)
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(sum(len(c) for c in clouds)),
              "frames_failing": int(sum(len(clouds[i]) for i in rows)),
              "failing_routes_under_50_frames": int(sum(len(clouds[i]) < 50 for i in rows)),
              "rule": rule} | pattern_checks(clouds, failing, histograms, distances, failing_points, d, tau) | {
        "cuts": cut_summary(partition, CUTS), "last_12_merge_heights": np.round(tree[-12:, 2], 4).tolist(),
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(x["rollouts"]) for x in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(
            axes, json.loads(args.m23.read_text())["axes"], failing_ids)} | stability(
        clouds, failing, ids, axes, p, d, tau) | {
        "sensitivity_report_only": sensitivity(clouds, failing, ids, axes, p, d, tau)}
    out = {"method": args.name, "settings": {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "fixed": args.fixed, "last": args.last, "coordinates": p, "dimension": d, "delay": tau,
        "linkage": "average", "distance": "Jensen-Shannon distance, base 2, of concatenated histograms / P",
        "ties": "stable argsort: first occurrence ranks lower",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
