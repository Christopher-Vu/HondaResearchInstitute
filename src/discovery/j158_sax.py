#!/usr/bin/env python3
"""j158: failing routes compared by symbolic aggregate approximation (SAX) words of their frame trajectories.

    PYTHONPATH=src python src/discovery/j158_sax.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j158-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of
`driving_queries`, the last `n_frames` of 50, so W = all valid frames, 21 to 50, as j123) is put in m15's space by
j51's m15_frame_clouds (through j123's route_clouds). Each of the first d of m15's 32 components is z-normalised with
the mean and standard deviation of all valid frames of all routes (pool statistics, no failure label). Each failing
route's trajectory on each component is cut into w equal segments over its own valid frames by piecewise aggregate
approximation (PAA; a frame split between two segments counts in each by its overlap, this script's way of handling
lengths w does not divide; Keogh's SAX page credits a generalised SAX code for that case to Li Wei, and that code was
not read, so whether it splits frames the same way is unverified), and each segment mean becomes one of a symbols with
Gaussian equiprobable breakpoints (Lin, Keogh, Lonardi and Chiu 2003, DMKD workshop, pp. 2-11; record and abstract
verified, breakpoints as in the authors' norminv((1:a-1)/a) snippet on that page, body not read; noted 2026-12-19,
results/h21/cite-audit-neurips-20261219-r25.md). The pool statistics above are this script's choice (the j158 report
calls per-series z-normalisation classic SAX; not checked against the paper's body). The distance between two routes
is the sum over the d components of SAX's MINDIST, sqrt(n / w) * sqrt(sum_i cell(p_i, q_i)^2), where cell is 0 for
equal or adjacent symbols and otherwise the gap between the breakpoints that separate them; n is fixed at 50, which
scales every distance alike. Average linkage on the failing routes (j53's linkage_partition), cut on m15's schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut).

d, w and a come from a label-free rule fixed before any H21b output, in this order (`choose`):
  w: the fewest segments in SEGMENTS whose PAA keeps at least half of the within-route variance (one minus the
     squared error of the PAA reconstruction over the squared deviation from each route's own mean), over all valid
     frames of all 593 routes and all 32 components; none -> the most segments.
  a: with that w, the smallest alphabet in ALPHABETS at which, on the median component of the 32, at most half of the
     failing-route pairs are at MINDIST 0 (words that tell routes apart); none -> the largest.
  d: with that w and a, the d in COMPONENTS with the fewest groups of 1 or 2 routes summed over cuts 2 to 12, then
     the highest median stability over 5 random 80% subsamples (rounded to 0.01), then the larger d.
Never by score. Reads activations and pass/fail only. j159 (--fixed 32 10 3): j158's d and a with w = 10.

Diagnostics: the three gates (the two files agree on routes and outcomes; the frame space's route points equal m15's
points; Ward on m15's points reproduces m15-source.json; the script stops otherwise); the rule's numbers; symbol use;
distinct words; pairs at distance 0; MINDIST over the PAA distance it bounds; the Spearman of the SAX distance with
the m15 point distance; group sizes, realised groups and near-singletons at cuts 2 to 12; the last merge heights;
axis sizes; stability; best-match Jaccard both ways to m15's axes; j65's co-membership checks against m15 and the
co-membership Spearman with m23; and, report only, the chosen axes at the other w and the neighbouring a.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import norm, spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j123_aib import comembership_with, route_clouds

SEGMENTS = (5, 10, 25)
ALPHABETS = (3, 4, 5, 6, 8, 10)
COMPONENTS = (4, 8, 16, 32)
NOMINAL_LENGTH = 50
MIN_KEPT = 0.5
MAX_ZERO_SHARE = 0.5
CUTS = range(2, 13)


def breakpoints(a: int) -> np.ndarray:
    """The a - 1 cuts that split N(0, 1) into a equiprobable regions."""
    return norm.ppf(np.arange(1, a) / a)


def paa(series: np.ndarray, w: int) -> np.ndarray:
    """(n, d) -> (w, d) segment means; each frame repeated w times so that w equal segments of n slots tile it."""
    n = len(series)
    return np.repeat(series, w, axis=0).reshape(w, n, *series.shape[1:]).mean(1)


def paa_reconstruction(series: np.ndarray, w: int) -> np.ndarray:
    """Each frame's value under the PAA step function, averaged over the slots it spans."""
    n = len(series)
    return paa(series, w)[np.arange(n * w) // n].reshape(n, w, *series.shape[1:]).mean(1)


def symbolise(values: np.ndarray, a: int) -> np.ndarray:
    """Symbol i (0-based) for values in [beta_(i-1), beta_i)."""
    return np.searchsorted(breakpoints(a), values, side="right")


def cell_table(a: int) -> np.ndarray:
    """MINDIST cell for every symbol pair: 0 when equal or adjacent, else the breakpoint gap between them."""
    beta, table = breakpoints(a), np.zeros((a, a))
    for r in range(a):
        for c in range(r + 2, a):
            table[r, c] = table[c, r] = beta[c - 1] - beta[r]
    return table


def component_mindist(words: np.ndarray, table: np.ndarray, n: int = NOMINAL_LENGTH) -> np.ndarray:
    """(routes, w) symbols on one component -> (routes, routes) MINDIST."""
    cells = table[words[:, None, :], words[None, :, :]]
    return np.sqrt(n / words.shape[1]) * np.sqrt((cells ** 2).sum(-1))


def sax_distance(words: np.ndarray, a: int) -> np.ndarray:
    """(routes, w, d) symbols -> (routes, routes) sum over components of MINDIST."""
    table = cell_table(a)
    return sum(component_mindist(words[:, :, c], table) for c in range(words.shape[2]))


def pool_stats(clouds: list[np.ndarray], d: int) -> tuple[np.ndarray, np.ndarray]:
    frames = np.concatenate(clouds)[:, :d]
    return frames.mean(0), frames.std(0)


def segment_means(clouds: list[np.ndarray], rows, d: int, w: int) -> np.ndarray:
    """(len(rows), w, d) PAA of the pool-z-normalised first d components (statistics from every cloud)."""
    mu, sd = pool_stats(clouds, d)
    return np.stack([paa((clouds[i][:, :d] - mu) / sd, w) for i in rows])


def source(clouds: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, d: int, w: int, a: int):
    """Axes of the failing routes from SAX words; also the distances, the words and partition(k)."""
    words = symbolise(segment_means(clouds, np.flatnonzero(failing), d, w), a)
    distances = sax_distance(words, a)
    partition = load("j53_dtw").linkage_partition(distances, "average")
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)[:BUDGET]
    return axes, distances, words, partition


def cut_summary(partition, cuts=CUTS) -> list[dict]:
    out = []
    for k in cuts:
        sizes = sorted(np.bincount(np.asarray(partition(k)))[1:].tolist(), reverse=True)
        sizes = [s for s in sizes if s]
        out.append({"k": k, "groups": len(sizes), "sizes": sizes, "groups_of_1_or_2": sum(s <= 2 for s in sizes)})
    return out


def stability(clouds, failing, ids, axes, d: int, w: int, a: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    pool statistics recomputed on the kept routes), on the kept failing routes."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", d, w, a)[0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def paa_kept(clouds: list[np.ndarray], w: int) -> float:
    """Share of the within-route variance of the 32 pool-z-normalised components that PAA keeps, over all routes."""
    mu, sd = pool_stats(clouds, clouds[0].shape[1])
    z = [(c - mu) / sd for c in clouds]
    lost = sum(float(((s - paa_reconstruction(s, w)) ** 2).sum()) for s in z)
    return 1.0 - lost / sum(float(((s - s.mean(0)) ** 2).sum()) for s in z)


def zero_share(words: np.ndarray, a: int) -> float:
    """Median over components of the share of route pairs at MINDIST 0 on that component."""
    table, upper = cell_table(a), np.triu_indices(len(words), 1)
    return float(np.median([(component_mindist(words[:, :, c], table)[upper] == 0).mean()
                            for c in range(words.shape[2])]))


def choose(clouds, failing, ids) -> dict:
    """The label-free rule in the module docstring: w, then a, then d."""
    kept = {w: round(paa_kept(clouds, w), 4) for w in SEGMENTS}
    w = next((v for v in SEGMENTS if kept[v] >= MIN_KEPT), SEGMENTS[-1])
    means = segment_means(clouds, np.flatnonzero(failing), clouds[0].shape[1], w)
    zeros = {a: round(zero_share(symbolise(means, a), a), 4) for a in ALPHABETS}
    a = next((v for v in ALPHABETS if zeros[v] <= MAX_ZERO_SHARE), ALPHABETS[-1])
    per_d = {}
    for d in COMPONENTS:
        axes, _, _, partition = source(clouds, failing, ids, f"d{d}", d, w, a)
        per_d[d] = {"groups_of_1_or_2_cuts_2_to_12": sum(c["groups_of_1_or_2"] for c in cut_summary(partition)),
                    "stability": stability(clouds, failing, ids, axes, d, w, a)["subsample_median"],
                    "axis_sizes": [len(x["rollouts"]) for x in axes]}
    d = min(COMPONENTS, key=lambda v: (per_d[v]["groups_of_1_or_2_cuts_2_to_12"], -round(per_d[v]["stability"], 2), -v))
    return {"d": d, "w": w, "a": a, "paa_kept_by_w": kept, "median_component_zero_share_by_a": zeros,
            "by_d": per_d}


def word_checks(clouds, failing, words: np.ndarray, distances: np.ndarray, points: np.ndarray, d: int, w: int,
                a: int) -> dict:
    """Symbol use, distinct words, ties, tightness of the bound and agreement with m15's point distance."""
    upper = np.triu_indices(len(words), 1)
    means = segment_means(clouds, np.flatnonzero(failing), d, w)
    paa_distance = sum(np.sqrt(NOMINAL_LENGTH / w) * squareform(pdist(means[:, :, c])) for c in range(means.shape[2]))
    tightness = distances[upper] / np.where(paa_distance[upper] > 0, paa_distance[upper], 1.0)
    per_component = [len({tuple(r) for r in words[:, :, c]}) for c in range(words.shape[2])]
    return {"symbol_use_failing": np.round(np.bincount(words.ravel(), minlength=a) / words.size, 3).tolist(),
            "distinct_words_failing": len({r.tobytes() for r in words}),
            "distinct_words_per_component_median": float(np.median(per_component)),
            "distinct_words_per_component_min_max": [min(per_component), max(per_component)],
            "pairs_at_distance_0": int((distances[upper] == 0).sum()),
            "distance_median": round(float(np.median(distances[upper])), 3),
            "distinct_distances": int(len(np.unique(np.round(distances[upper], 9)))),
            "mindist_over_paa_distance_median_max": [round(float(np.median(tightness)), 3),
                                                     round(float(tightness.max()), 3)],
            "spearman_sax_with_m15_distance": round(float(spearmanr(distances[upper], pdist(points))[0]), 4)}


def sensitivity(clouds, failing, ids, axes, d: int, w: int, a: int) -> list[dict]:
    """Report only: the chosen axes' best match at the other w and the neighbouring a."""
    j71, out = load("j71_motifs"), []
    i = ALPHABETS.index(a)
    settings = [(v, a) for v in SEGMENTS if v != w] + [(w, v) for v in ALPHABETS[max(i - 1, 0): i + 2] if v != a]
    for sw, sa in settings:
        other = source(clouds, failing, ids, "other", d, sw, sa)[0]
        out.append({"w": sw, "a": sa, "axis_sizes": [len(x["rollouts"]) for x in other],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)]})
    return out


def gated_inputs(cache: Path, frames: Path, m15: Path):
    """Route ids, failing mask, m15's points, frame clouds and Ward's axes, after the three gates."""
    ids, failing, points = m15_points(cache)
    cloud_ids, cloud_failing, cloud_points, clouds = route_clouds(cache, frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j158: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j158: the frame space's route points are not m15's points (max gap {gap})")
    ward = load("cache_methods").axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(m15.read_text())["axes"]]:
        raise SystemExit("j158: Ward on these points does not reproduce m15-source.json")
    return ids, failing, points, clouds, ward, gap


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--fixed", type=int, nargs=3, metavar=("D", "W", "A"),
                        help="j159: use these components, segments and alphabet instead of the rule")
    parser.add_argument("--name", default="j158-sax")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_inputs(args.cache, args.frames, args.m15)
    failing_points, failing_ids = failing_only(points, failing, ids)
    rule = choose(clouds, failing, ids) if args.fixed is None else dict(zip("dwa", args.fixed)) | {"fixed_by_flag": True}
    d, w, a = rule["d"], rule["w"], rule["a"]
    axes, distances, words, partition = source(clouds, failing, ids, args.name, d, w, a)
    tree = linkage(squareform(distances, checks=False), method="average")
    rows = np.flatnonzero(failing)
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(sum(len(c) for c in clouds)),
              "frames_failing": int(sum(len(clouds[i]) for i in rows)),
              "failing_routes_under_50_frames": int(sum(len(clouds[i]) < 50 for i in rows)),
              "rule": rule} | word_checks(clouds, failing, words, distances, failing_points, d, w, a) | {
        "cuts": cut_summary(partition), "last_12_merge_heights": np.round(tree[-12:, 2], 3).tolist(),
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(x["rollouts"]) for x in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(
            axes, json.loads(args.m23.read_text())["axes"], failing_ids)} | stability(
        clouds, failing, ids, axes, d, w, a) | {
        "sensitivity_report_only": sensitivity(clouds, failing, ids, axes, d, w, a)}
    out = {"method": args.name, "settings": {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "fixed": args.fixed, "components": d, "segments": w, "alphabet": a, "linkage": "average",
        "nominal_length": NOMINAL_LENGTH, "pool_statistics": "all valid frames of all routes",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
