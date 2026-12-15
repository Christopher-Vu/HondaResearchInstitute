#!/usr/bin/env python3
"""j163: failing routes grouped by recurrence quantification analysis (RQA) of their frame trajectories.

    PYTHONPATH=src python src/discovery/j163_rqa.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j163-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of
`driving_queries`, the last `n_frames` of 50, so W = all valid frames, 21 to 50, as j123 and j158) is put in m15's
space by j51's m15_frame_clouds (through j123's route_clouds). On the first d of m15's 32 components, a route's
recurrence plot is R_ij = [|x_i - x_j| <= eps] over its own valid frames, Euclidean, with the line of identity
(i = j) left out and no time-delay embedding (each frame is already a d-dimensional state). eps is the q-quantile of
all within-route frame distances (i < j) of all 593 routes, so the pool's recurrence rate is q and no failure label
enters. Six standard measures per route (all six in Marwan, Romano, Thiel and Kurths 2007, Physics Reports 438:237-329;
the recurrence-density and diagonal-line measures go back to Zbilut and Webber, among them Webber and Zbilut 1994,
J. Appl. Physiol. 76:965-973; LAM and TT come from Marwan, Wessel, Meyerfeldt, Schirdewan and Kurths 2002, Phys. Rev. E
66:026702; none is in the citation ledger; checked in results/h21/cite-audit-methods-20261214-r21.md), with one
minimum line length lmin for diagonal and vertical lines:
  RR    recurrence rate, recurrence points over the N(N - 1) cells off the line of identity;
  DET   determinism, share of recurrence points on diagonal lines of length >= lmin;
  L     mean length of those diagonal lines;
  ENTR  Shannon entropy (nats) of the length distribution of those diagonal lines;
  LAM   laminarity, share of recurrence points on vertical lines of length >= lmin;
  TT    trapping time, mean length of those vertical lines.
A measure with no line of length >= lmin is 0 (the route is counted as undefined). Each measure is standardised with
its mean and standard deviation over all 593 routes; the distance between two failing routes is the Euclidean
distance of their six standardised measures; average linkage on the failing routes (j53's linkage_partition), cut on
m15's schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest
first within a cut).

d, q and lmin come from a label-free rule fixed before any H21b output (`choose`):
  grid  d in COMPONENTS, q in RATES, lmin in MIN_LINES.
  (1) a setting is admissible when at most MAX_UNDEFINED of the failing routes have no diagonal or no vertical line of
      length >= lmin, and each of the six measures has a nonzero interquartile range over the failing routes.
  (2) the admissible setting with the fewest groups of 1 or 2 routes summed over cuts 2 to 12, then the highest median
      stability over 5 random 80% subsamples of the failing routes (rounded to 0.01), then lmin 2 before 3, then q
      nearest 0.10, then the larger d. If none is admissible, the same order over every setting.
Never by score. Reads activations and pass/fail only.

j164 (--fixed 32 0.2 2 --per-route): j163's d, q and lmin, with one change: each route gets its own eps, the q-quantile
of its own within-route frame distances, so every route's recurrence rate is about q (a fixed recurrence rate) and
the other five measures describe how the revisits are arranged, not how far the route moves.

Diagnostics: the three gates (j158's gated_inputs); the rule's numbers; eps and the realised recurrence rate; per
measure its spread, skew, undefined share and Spearman with the route's frame count; the Spearman matrix of the six
measures; the share of recurrence points within 3 frames of the line of identity; the Spearman of the RQA distance
with the m15 point distance; group sizes and near-singletons at cuts 2 to 12; the last merge heights; where the
routes under 50 frames go; axis sizes; stability; best-match Jaccard both ways to m15's axes; j65's co-membership
checks and the co-membership Spearman with m23; and, report only, the chosen axes at the neighbouring settings.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import skew, spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only
from discovery.j123_aib import comembership_with
from discovery.j158_sax import cut_summary, gated_inputs

NAMES = ("RR", "DET", "L", "ENTR", "LAM", "TT")
COMPONENTS = (4, 8, 16, 32)
RATES = (0.05, 0.10, 0.20)
MIN_LINES = (2, 3)
MAX_UNDEFINED = 0.10
NEAR_LAG = 3


def frame_distances(clouds: list[np.ndarray], d: int) -> list[np.ndarray]:
    """Each route's (N, N) Euclidean distances between its valid frames on the first d components."""
    return [squareform(pdist(c[:, :d])) for c in clouds]


def threshold(distances: list[np.ndarray], q: float) -> float:
    """The q-quantile of every within-route frame distance (i < j), pooled over the given routes."""
    return float(np.quantile(np.concatenate([m[np.triu_indices(len(m), 1)] for m in distances]), q))


def recurrence_plot(distance: np.ndarray, eps: float) -> np.ndarray:
    plot = distance <= eps
    np.fill_diagonal(plot, False)
    return plot


def runs(flat: np.ndarray) -> np.ndarray:
    """Lengths of the runs of True in a 1-D boolean array."""
    edges = np.diff(np.concatenate(([0], flat.astype(np.int8), [0])))
    return np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)


def diagonal_lines(plot: np.ndarray) -> np.ndarray:
    """Lengths of the diagonal lines above the line of identity (the plot is symmetric, so one triangle suffices)."""
    n = len(plot)
    i, j = np.triu_indices(n, 1)
    sheared = np.zeros((n, n), bool)  # row k - 1 holds diagonal k, then False padding that separates the diagonals
    sheared[j - i - 1, i] = plot[i, j]
    return runs(sheared.ravel())


def vertical_lines(plot: np.ndarray) -> np.ndarray:
    """Lengths of the vertical lines in every column."""
    return runs(np.vstack([plot, np.zeros((1, len(plot)), bool)]).T.ravel())


def entropy(lengths: np.ndarray) -> float:
    p = np.bincount(lengths)
    p = p[p > 0] / lengths.size
    return float(-(p * np.log(p)).sum())


def measures(plot: np.ndarray, lmin: int) -> tuple[np.ndarray, bool]:
    """RR, DET, L, ENTR, LAM, TT of one recurrence plot, and whether a line family had no line of length >= lmin."""
    n = len(plot)
    diagonal, vertical = diagonal_lines(plot), vertical_lines(plot)
    long_d, long_v = diagonal[diagonal >= lmin], vertical[vertical >= lmin]
    values = [plot.sum() / (n * (n - 1)),
              long_d.sum() / diagonal.sum() if diagonal.size else 0.0,
              long_d.mean() if long_d.size else 0.0,
              entropy(long_d) if long_d.size else 0.0,
              long_v.sum() / vertical.sum() if vertical.size else 0.0,
              long_v.mean() if long_v.size else 0.0]
    return np.array(values, float), not (long_d.size and long_v.size)


def thresholds(distances: list[np.ndarray], q: float, per_route: bool = False) -> np.ndarray:
    """One eps per route: the pooled q-quantile for every route, or (per_route) each route's own q-quantile."""
    if per_route:
        return np.array([threshold([m], q) for m in distances])
    return np.full(len(distances), threshold(distances, q))


def rqa_table(distances: list[np.ndarray], eps: np.ndarray, lmin: int) -> tuple[np.ndarray, np.ndarray]:
    rows = [measures(recurrence_plot(m, e), lmin) for m, e in zip(distances, eps)]
    return np.stack([r[0] for r in rows]), np.array([r[1] for r in rows])


def standardise(values: np.ndarray) -> np.ndarray:
    sd = values.std(0)
    return (values - values.mean(0)) / np.where(sd > 0, sd, 1.0)


def source(distances: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, q: float, lmin: int,
           per_route: bool = False):
    """Axes of the failing routes from their standardised RQA vectors; also the failing-route distances, every
    route's raw measures, the undefined mask, every route's eps and partition(k)."""
    eps = thresholds(distances, q, per_route)
    values, undefined = rqa_table(distances, eps, lmin)
    gaps = squareform(pdist(standardise(values)[np.flatnonzero(failing)]))
    partition = load("j53_dtw").linkage_partition(gaps, "average")
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)[:BUDGET]
    return axes, gaps, values, undefined, eps, partition


def stability(distances, failing, ids, axes, q: float, lmin: int, per_route: bool = False, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    eps and standardisation recomputed on the kept routes), on the kept failing routes."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([distances[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", q, lmin, per_route)[0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def setting_summary(by_d: dict, failing, ids, d: int, q: float, lmin: int) -> dict:
    axes, _, values, undefined, eps, partition = source(by_d[d], failing, ids, f"d{d}", q, lmin)
    rows = np.flatnonzero(failing)
    iqr = np.subtract(*np.quantile(values[rows], [0.75, 0.25], axis=0))
    undefined_share = float(undefined[rows].mean())
    return {"d": d, "q": q, "lmin": lmin, "eps": round(float(eps[0]), 4), "undefined_share_failing": round(undefined_share, 3),
            "iqr_failing": dict(zip(NAMES, np.round(iqr, 4).tolist())),
            "admissible": bool(undefined_share <= MAX_UNDEFINED and (iqr > 0).all()),
            "groups_of_1_or_2_cuts_2_to_12": sum(c["groups_of_1_or_2"] for c in cut_summary(partition)),
            "stability": stability(by_d[d], failing, ids, axes, q, lmin)["subsample_median"],
            "axis_sizes": [len(x["rollouts"]) for x in axes]}


def choose(by_d: dict, failing, ids) -> dict:
    """The label-free rule in the module docstring."""
    grid = [setting_summary(by_d, failing, ids, d, q, lmin) for d in COMPONENTS for q in RATES for lmin in MIN_LINES]
    order = lambda s: (not s["admissible"], s["groups_of_1_or_2_cuts_2_to_12"], -round(s["stability"], 2), s["lmin"],
                       abs(s["q"] - 0.10), -s["d"])
    best = min(grid, key=order)
    return {"d": best["d"], "q": best["q"], "lmin": best["lmin"], "any_admissible": any(s["admissible"] for s in grid),
            "grid": grid}


def measure_checks(values: np.ndarray, undefined: np.ndarray, failing: np.ndarray, n_frames: np.ndarray) -> dict:
    """Spread of each measure over the failing routes, its length dependence, and redundancy between measures."""
    rows = np.flatnonzero(failing)
    out = {}
    for c, name in enumerate(NAMES):
        v = values[rows, c]
        out[name] = {"quantiles_0_10_50_90_100": np.round(np.quantile(v, [0, 0.1, 0.5, 0.9, 1]), 4).tolist(),
                     "skew": round(float(skew(v)), 3), "distinct": int(len(np.unique(v))),
                     "spearman_with_frame_count": round(float(spearmanr(v, n_frames[rows])[0]), 3)}
    rho = spearmanr(values)[0]
    return {"per_measure_failing": out, "undefined_failing": int(undefined[rows].sum()),
            "recurrence_rate_all_routes_mean": round(float(values[:, 0].mean()), 4),
            "spearman_between_measures_all_routes": np.round(rho, 3).tolist()}


def near_diagonal_share(distances: list[np.ndarray], rows, eps: np.ndarray, lag: int = NEAR_LAG) -> dict:
    """Share of the failing routes' recurrence points within `lag` frames of the line of identity, beside the share
    of all cells there (what recurrences spread evenly over the plot would give)."""
    near = total = cells_near = cells = 0
    for i in rows:
        n = len(distances[i])
        a, b = np.triu_indices(n, 1)
        hit = distances[i][a, b] <= eps[i]
        close = (b - a) <= lag
        near, total = near + int((hit & close).sum()), total + int(hit.sum())
        cells_near, cells = cells_near + int(close.sum()), cells + len(a)
    return {"lag": lag, "recurrence_points_share": round(near / max(total, 1), 3),
            "cells_share": round(cells_near / cells, 3)}


def short_routes(partition, failing, n_frames: np.ndarray, k: int = 5) -> dict:
    """At cut k, the sizes of the groups that hold the failing routes with fewer than 50 frames."""
    rows = np.flatnonzero(failing)
    labels = np.asarray(partition(k))
    sizes = np.bincount(labels)
    short = np.flatnonzero(n_frames[rows] < 50)
    return {"k": k, "short_failing_routes": int(len(short)),
            "sizes_of_their_groups": sorted(sizes[labels[short]].tolist(), reverse=True)}


def sensitivity(by_d, failing, ids, axes, d: int, q: float, lmin: int, per_route: bool = False) -> list[dict]:
    """Report only: the chosen axes' best match at the other q, the other lmin and the other d."""
    j71 = load("j71_motifs")
    settings = ([(d, v, lmin) for v in RATES if v != q] + [(d, q, v) for v in MIN_LINES if v != lmin]
                + [(v, q, lmin) for v in COMPONENTS if v != d])
    out = []
    for sd, sq, sl in settings:
        other = source(by_d[sd], failing, ids, "other", sq, sl, per_route)[0]
        out.append({"d": sd, "q": sq, "lmin": sl, "axis_sizes": [len(x["rollouts"]) for x in other],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--fixed", nargs=3, metavar=("D", "Q", "LMIN"),
                        help="j164: use these components, recurrence-rate quantile and minimum line instead of the rule")
    parser.add_argument("--per-route", action="store_true", help="j164: each route's own q-quantile as its eps")
    parser.add_argument("--name", default="j163-rqa")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_inputs(args.cache, args.frames, args.m15)
    failing_points, failing_ids = failing_only(points, failing, ids)
    n_frames = np.array([len(c) for c in clouds])
    by_d = {d: frame_distances(clouds, d) for d in COMPONENTS}
    if args.fixed is None:
        rule = choose(by_d, failing, ids)
    else:
        rule = {"d": int(args.fixed[0]), "q": float(args.fixed[1]), "lmin": int(args.fixed[2]), "fixed_by_flag": True}
    d, q, lmin, per_route = rule["d"], rule["q"], rule["lmin"], args.per_route
    axes, gaps, values, undefined, eps, partition = source(by_d[d], failing, ids, args.name, q, lmin, per_route)
    tree = linkage(squareform(gaps, checks=False), method="average")
    rows = np.flatnonzero(failing)
    upper = np.triu_indices(len(rows), 1)
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(n_frames.sum()), "frames_failing": int(n_frames[rows].sum()),
              "failing_routes_under_50_frames": int((n_frames[rows] < 50).sum()), "rule": rule,
              "eps_min_median_max": np.round(np.quantile(eps, [0, 0.5, 1]), 4).tolist()} | measure_checks(
        values, undefined, failing, n_frames) | {
        "near_line_of_identity": near_diagonal_share(by_d[d], rows, eps),
        "spearman_rqa_with_m15_distance": round(float(spearmanr(gaps[upper], pdist(failing_points))[0]), 4),
        "cuts": cut_summary(partition), "last_12_merge_heights": np.round(tree[-12:, 2], 3).tolist(),
        "short_routes_at_cut_5": short_routes(partition, failing, n_frames),
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(x["rollouts"]) for x in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(
            axes, json.loads(args.m23.read_text())["axes"], failing_ids)} | stability(
        by_d[d], failing, ids, axes, q, lmin, per_route) | {
        "sensitivity_report_only": sensitivity(by_d, failing, ids, axes, d, q, lmin, per_route)}
    out = {"method": args.name, "settings": {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "components": d, "recurrence_rate_quantile": q, "min_line": lmin,
        "linkage": "average", "measures": list(NAMES), "line_of_identity": "excluded (Theiler window 1)",
        "embedding": "none (each frame a d-dimensional state)",
        "fixed": args.fixed, "per_route": per_route,
        "threshold": ("q-quantile of each route's own within-route frame distances" if per_route
                      else "q-quantile of within-route frame distances of all routes"),
        "standardisation": "each measure over all routes",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, n_frames, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
