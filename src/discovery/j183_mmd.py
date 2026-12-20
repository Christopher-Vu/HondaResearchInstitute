#!/usr/bin/env python3
"""j183: failing routes grouped by Ward on the kernel two-sample distance (MMD) between their frame clouds.

    PYTHONPATH=src python src/discovery/j183_mmd.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j183-source.json

Every valid frame of every route (frames.npz `frames` at layer 8 of `driving_queries`, the last `n_frames` of 50, so
W = all valid frames, 21 to 50, as j123) is put in m15's space by j51's m15_frame_clouds (through j123's route_clouds,
behind j158's three gates). A failing route is the empirical distribution of its frames. Two routes are as far apart as
their kernel mean embeddings: the maximum mean discrepancy (MMD; Gretton, Borgwardt, Rasch, Schoelkopf and Smola 2012,
JMLR 13:723-773; not in the citation ledger; Lemma 4, eq. 5 and Sec. 8 read 2026-12-19,
results/h21/cite-audit-neurips-20261219-r25.md) with a Gaussian kernel k(x, y) = exp(-|x - y|^2 / (2 sigma^2)),

    MMD^2(i, j) = G_ii + G_jj - 2 G_ij,   G_ij = mean over frames a of route i and b of route j of k(a, b),

the biased (V-statistic) form (Gretton et al., eq. 5), which is exactly the squared distance between the two empirical
mean embeddings in the kernel's feature space (their Lemma 4). So the MMD is a Euclidean distance there, and Ward's
update is exact on it. Ward linkage on the 174 failing routes (j53's linkage_partition), cut on m15's schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut).

Why this family. m15 (and so m23's window source) is Ward on each route's mean frame, which is the mean embedding under
the linear kernel. Under the Gaussian kernel, as sigma grows MMD^2 * sigma^2 tends to the squared distance between the
cloud means, so Ward on the MMD tends to m15 (the gate below checks this on the data). At a finite sigma the Gaussian
kernel is characteristic (Fukumizu et al. 2008, as cited in Gretton et al. 2012, Sec. 2, read 2026-12-19; Fukumizu et
al. not read): the embedding sees the whole distribution of the frames, and two routes are near when their frames fill
the same regions, not only when their averages agree. A route that spends a few frames in a rare state (for example the
frames when a hazard comes into view) and many in ordinary driving has nearly the same mean as a route that never does;
under a local kernel those few frames share mass only with routes that also visit that state. Sigma moves the grouping
continuously from m15 (large) to pure overlap of frame support (small). j51's sliced Wasserstein distance kept the
mean's ranking of pairs (Spearman 0.97) and was then grouped by average linkage, which is a second change; here the
linkage stays Ward and only the embedding changes.

sigma = c * h, where h is the median heuristic: the median Euclidean distance over all pairs of distinct frames of the
failing routes (exact, no sample). Gretton et al. (Sec. 8) take the median over the two samples being compared and call
it a heuristic; one h over all failing routes, shared by every pair, is this script's choice. c comes from a
label-free rule fixed before any H21b output (`choose`):
  For each c in SCALES (largest first): rho(c) = the Spearman correlation of the MMD distance with the distance
  between m15's points over the failing-route pairs, and the median stability of the Ward axes over 5 random 80%
  subsamples of the failing routes (best-match Jaccard, as j173). The pick is the largest c with rho(c) <= 0.9 (below
  that line the distance no longer ranks pairs as the means do, j51's lesson) and stability >= 0.6. No such c: the
  family stops unscored. Never by score; the rule reads no m15 or m23 match.

Gate (the script stops otherwise): at sigma = GATE_SCALE * h, Ward on the MMD distance reproduces m15-source.json.

Diagnostics: the three j158 gates and the large-sigma gate; h; the rule's numbers per c; at the pick the self-similarity
G_ii (and its Spearman with the frame count), the cross-route kernel mean, the share of pairs whose normalised kernel
mean G_ij / sqrt(G_ii G_jj) is under 0.05 (no shared mass), the distance's range, the Spearman of a route's frame count
with its mean distance to the others, groups and near-singletons at cuts 2 to 12, the last merge heights, axis sizes,
stability, best-match Jaccard both ways to m15's axes, j65's co-membership checks against m15 and the co-membership
Spearman with m23; and, report only, the chosen axes' best match at the neighbouring c.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only
from discovery.j123_aib import comembership_with
from discovery.j158_sax import CUTS, cut_summary, gated_inputs

SCALES = (4.0, 2.0, 1.0, 0.5, 0.25)
MAX_MEAN_SPEARMAN = 0.9
MIN_STABILITY = 0.6
GATE_SCALE = 1000.0
NO_SHARED_MASS = 0.05


def squared_distances(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T, 0.0)


def median_heuristic(clouds: list[np.ndarray], rows, chunk: int = 1024) -> float:
    """Median Euclidean distance over all pairs of distinct frames of the given routes."""
    frames = np.concatenate([clouds[i] for i in rows])
    parts = []
    for start in range(0, len(frames), chunk):
        block = squared_distances(frames[start:start + chunk], frames)
        i, j = np.nonzero(np.arange(start, start + len(block))[:, None] < np.arange(len(frames))[None, :])
        parts.append(np.sqrt(block[i, j]).astype(np.float32))
    return float(np.median(np.concatenate(parts)))


def route_gram(clouds: list[np.ndarray], rows, sigma: float, chunk: int = 1024) -> np.ndarray:
    """(len(rows), len(rows)) mean Gaussian kernel minus 1 between every two routes' frames (diagonal blocks
    included). The constant 1 cancels in the MMD; leaving it out (expm1) keeps the precision at a large sigma."""
    sizes = np.array([len(clouds[i]) for i in rows])
    frames = np.concatenate([clouds[i] for i in rows])
    owner = np.repeat(np.arange(len(rows)), sizes)
    weights = np.zeros((len(frames), len(rows)))
    weights[np.arange(len(frames)), owner] = 1.0 / sizes[owner]
    gram = np.zeros((len(rows), len(rows)))
    for start in range(0, len(frames), chunk):
        kernel = np.expm1(-squared_distances(frames[start:start + chunk], frames) / (2.0 * sigma ** 2))
        gram += weights[start:start + chunk].T @ (kernel @ weights)
    return 0.5 * (gram + gram.T)


def mmd_distance(gram: np.ndarray) -> np.ndarray:
    """Biased MMD between every two routes from their kernel-mean Gram matrix (any constant shift cancels)."""
    diagonal = np.diag(gram)
    out = np.sqrt(np.clip(diagonal[:, None] + diagonal[None, :] - 2.0 * gram, 0.0, None))
    out = 0.5 * (out + out.T)
    np.fill_diagonal(out, 0.0)
    return out


def normalised_distance(shifted: np.ndarray) -> np.ndarray:
    """j184: distance between the unit-length mean embeddings, sqrt(2 - 2 G_ij / sqrt(G_ii G_jj)). Still Euclidean in
    the feature space, so Ward stays exact; two routes with no shared kernel mass are at sqrt(2) whatever their own
    concentration G_ii."""
    gram = shifted + 1.0
    diagonal = np.diag(gram)
    out = np.sqrt(np.clip(2.0 - 2.0 * gram / np.sqrt(np.outer(diagonal, diagonal)), 0.0, None))
    out = 0.5 * (out + out.T)
    np.fill_diagonal(out, 0.0)
    return out


def source(distances: np.ndarray, failing_ids: list[str], name: str):
    """Ward axes of the failing routes on a distance matrix over them; also partition(k)."""
    partition = load("j53_dtw").linkage_partition(distances, "ward")
    axes = load("cache_methods").axes_from_partitions(partition, np.ones(len(failing_ids), bool), failing_ids, name,
                                                     budget=BUDGET)[:BUDGET]
    return axes, partition


def stability(distances: np.ndarray, failing_ids: list[str], axes, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes, on the kept ones.
    The bandwidth stays fixed, so a subsample's distances are the kept rows and columns."""
    j71, n = load("j71_motifs"), len(failing_ids)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(n, n - int(0.8 * n), replace=False).tolist())
        keep = [i for i in range(n) if i not in drop]
        again = source(distances[np.ix_(keep, keep)], [failing_ids[i] for i in keep], "sub")[0]
        sub.append(j71.best_match(axes, again, {failing_ids[i] for i in keep}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def mean_spearman(distances: np.ndarray, failing_points: np.ndarray) -> float:
    upper = np.triu_indices(len(distances), 1)
    return float(spearmanr(distances[upper], pdist(failing_points))[0])


def pick(per_scale: dict) -> float | None:
    """The largest scale with rho <= MAX_MEAN_SPEARMAN and stability >= MIN_STABILITY; None when there is none."""
    ok = [c for c, v in per_scale.items()
          if v["spearman_with_m15_distance"] <= MAX_MEAN_SPEARMAN and v["stability"] >= MIN_STABILITY]
    return max(ok) if ok else None


def choose(distances_by_scale: dict, failing_ids: list[str], failing_points: np.ndarray) -> dict:
    """The label-free rule in the module docstring."""
    per_scale = {}
    for c, distances in distances_by_scale.items():
        axes, partition = source(distances, failing_ids, f"c{c}")
        per_scale[c] = {"spearman_with_m15_distance": round(mean_spearman(distances, failing_points), 4),
                        "stability": stability(distances, failing_ids, axes)["subsample_median"],
                        "groups_of_1_or_2_cuts_2_to_12": sum(v["groups_of_1_or_2"] for v in cut_summary(partition)),
                        "axis_sizes": [len(x["rollouts"]) for x in axes]}
    return {"scale": pick(per_scale), "by_scale": per_scale}


def kernel_checks(shifted: np.ndarray, distances: np.ndarray, failing_points: np.ndarray, sizes: np.ndarray) -> dict:
    gram = shifted + 1.0
    upper = np.triu_indices(len(gram), 1)
    diagonal = np.diag(gram)
    normalised = gram / np.sqrt(np.outer(diagonal, diagonal))
    others = distances.sum(1) / (len(distances) - 1)
    self_sum = (diagonal[:, None] + diagonal[None, :])[upper]
    plain_squared = self_sum - 2.0 * gram[upper]
    q = lambda v: [round(float(f(v)), 4) for f in (np.min, np.median, np.max)]
    return {"self_similarity_min_median_max": q(diagonal),
            "spearman_self_similarity_with_frame_count": round(float(spearmanr(diagonal, sizes)[0]), 4),
            "cross_kernel_mean_min_median_max": q(gram[upper]),
            "normalised_cross_min_median_max": q(normalised[upper]),
            "share_of_pairs_with_no_shared_mass": round(float((normalised[upper] < NO_SHARED_MASS).mean()), 4),
            "distance_min_median_max": q(distances[upper]),
            "spearman_mmd_with_m15_distance": round(mean_spearman(distances, failing_points), 4),
            "spearman_plain_mmd2_with_self_sum": round(float(spearmanr(plain_squared, self_sum)[0]), 4),
            "spearman_plain_mmd2_with_cross_kernel": round(float(spearmanr(plain_squared, gram[upper])[0]), 4),
            "spearman_frame_count_with_mean_distance": round(float(spearmanr(sizes, others)[0]), 4)}


def sensitivity(distances_by_scale: dict, scale: float, failing_ids, axes) -> list[dict]:
    """Report only: the chosen axes' best match at the neighbouring scales."""
    j71, order = load("j71_motifs"), sorted(distances_by_scale)
    i = order.index(scale)
    out = []
    for c in order[max(i - 1, 0): i + 2]:
        if c != scale:
            other = source(distances_by_scale[c], failing_ids, "other")[0]
            out.append({"scale": c, "axis_sizes": [len(x["rollouts"]) for x in other],
                        "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--fixed", type=float, help="a later try: use this scale c instead of the rule")
    parser.add_argument("--normalised", action="store_true",
                        help="j184: group on the unit-length mean embeddings (the rule still reads the plain MMD)")
    parser.add_argument("--name", default="j183-mmd")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_inputs(args.cache, args.frames, args.m15)
    failing_points, failing_ids = failing_only(points, failing, ids)
    rows = np.flatnonzero(failing)
    sizes = np.array([len(clouds[i]) for i in rows])
    h = median_heuristic(clouds, rows)
    gate_axes = source(mmd_distance(route_gram(clouds, rows, GATE_SCALE * h)), failing_ids, "gate")[0]
    if [set(a["rollouts"]) for a in gate_axes] != [set(a["rollouts"]) for a in ward]:
        raise SystemExit("j183: Ward on the MMD at a very large bandwidth does not reproduce m15-source.json")
    scales = SCALES if args.fixed is None else tuple(sorted(set(SCALES) | {args.fixed}, reverse=True))
    grams = {c: route_gram(clouds, rows, c * h) for c in scales}
    distances_by_scale = {c: mmd_distance(g) for c, g in grams.items()}
    rule = choose({c: distances_by_scale[c] for c in SCALES}, failing_ids, failing_points)
    scale = rule["scale"] if args.fixed is None else args.fixed
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "large_bandwidth_gate_reproduces_m15_source": True, "gate_scale": GATE_SCALE,
              "frames_failing": int(sizes.sum()), "failing_routes_under_50_frames": int((sizes < 50).sum()),
              "median_heuristic_h": round(h, 4), "rule": rule, "fixed_by_flag": args.fixed,
              "normalised": args.normalised}
    if scale is None:
        print(json.dumps({"method": args.name, "stopped": "no scale passes the rule", "diagnostics": checks}))
        raise SystemExit(3)
    if args.normalised:
        distances_by_scale = {c: normalised_distance(g) for c, g in grams.items()}
    distances = distances_by_scale[scale]
    axes, partition = source(distances, failing_ids, args.name)
    tree = linkage(squareform(distances, checks=False), method="ward")
    checks |= {"scale": scale, "sigma": round(scale * h, 4)} | kernel_checks(
        grams[scale], distances, failing_points, sizes) | {
        "cuts": cut_summary(partition, CUTS), "last_12_merge_heights": np.round(tree[-12:, 2], 4).tolist(),
        "axes": len(axes), "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(x["rollouts"]) for x in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(
            axes, json.loads(args.m23.read_text())["axes"], failing_ids)} | stability(distances, failing_ids, axes) | {
        "sensitivity_report_only": sensitivity(distances_by_scale, scale, failing_ids, axes)}
    out = {"method": args.name, "settings": {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "fixed": args.fixed, "normalised": args.normalised, "scale": scale, "sigma": scale * h, "linkage": "ward",
        "kernel": "Gaussian, sigma = scale * median heuristic over failing frames",
        "distance": "biased MMD between the routes' frame clouds in m15's space",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
