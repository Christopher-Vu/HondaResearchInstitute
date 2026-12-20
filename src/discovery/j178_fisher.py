#!/usr/bin/env python3
"""j178: failing routes grouped by the Fisher vector of their frames under a diagonal Gaussian mixture.

    PYTHONPATH=src python src/discovery/j178_fisher.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j178-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of `driving_queries`,
the last `n_frames` of 50, as j123 and j168) is put in m15's space by j51's m15_frame_clouds (j123's route_clouds) and
cut to its first d standardised principal components. One Gaussian mixture of K components with diagonal covariances
(sklearn GaussianMixture, seed 0, n_init 2, reg_covar 1e-3, max_iter 300) is fitted on those frames, so no failure label
enters it. Each route's T frames become one Fisher vector (Perronnin, Sanchez and Mensink 2010, "Improving the
Fisher kernel for large-scale image classification"; not in upstream-99p/docs/CITATION_AUDIT.md; eqs. 7, 8 and 15
and the power-then-L2 order verified against the authors' copy, 2026-12-19,
results/h21/cite-audit-neurips-20261219-r25.md): with responsibilities g_tk of frame t for component k, weights w_k,
means m_k and standard deviations s_k, the gradients with respect to the means (eq. 7) and the standard deviations
(eq. 8, named G_var here),

    G_mean_k = sum_t g_tk (x_t - m_k) / s_k / (T sqrt(w_k))
    G_var_k  = sum_t g_tk ((x_t - m_k)^2 / s_k^2 - 1) / (T sqrt(2 w_k))

concatenated (2 K d numbers), every entry replaced by its signed square root (power normalisation), and the whole vector
scaled to unit length. Average linkage on the cosine distance between the failing routes' vectors gives one tree, cut
on m15's schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest
first within a cut), as j168.

j168 (VLAD) stopped because hard codeword assignment left 12% to 45% of failing-route pairs sharing no codeword, so
their vectors were orthogonal (cosine distance exactly 1). Here every frame gives every component a share g_tk, so no
pair is exactly disjoint. But in many dimensions a Gaussian mixture's responsibilities can be close to 0 or 1, and then
the same problem comes back in a softer form. The rule below measures that.

K and d come from a label-free rule (`choose`), fixed before any H21b output, on j168's grid: K in 16, 32, 64 and d in
16, 32, mixture seed 0. A route's soft occupancy is its mean responsibility per component (sums to 1). Two routes'
soft overlap is the sum over components of the smaller of their two occupancies (1 for equal occupancies, 0 for
disjoint ones). A cell passes when at most 5% of failing-route pairs have a soft overlap under 0.01 and cuts 2, 3 and 5
hold no group of 1 or 2 routes. Of the passing cells, take the highest grouping stability (mean of the 80% subsample
stability and the mixture-seed stability over seeds 1 and 2); within 0.02 of the best, take the smallest K * d. If no
cell passes, drop the second condition and say so; if still none passes, stop.

Diagnostics: the three gates (as j168); the scout table, printed before the rule runs (per cell also the hard
no-overlap share, j168's measure on each frame's most likely component, the soft-overlap shares under 0.001 and 0.05,
the median largest responsibility of a failing frame, and the share of failing-route pairs whose cosine distance is
within 0.01 of 1 or above 1); the cosine distance quantiles and their Spearman with the distance between m15 points; per
cut 2 to 12 the group sizes and the groups of 1 or 2 routes; axis sizes; best-match Jaccard both ways to m15's axes;
j65's co-membership checks against m15, and the co-membership Spearman with m23; stability over 5 random 80% subsamples
of the failing routes (mixture refitted on the kept routes' frames) and over mixture seeds 1 and 2; and, report only,
an occupancy control (each route its soft occupancy under the same signed square root, cosine and linkage) that shows
what the gradients add, and a means-only control (the G_mean half alone).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.special import logsumexp
from scipy.stats import spearmanr
from sklearn.mixture import GaussianMixture

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only
from discovery.j108_topics import quantiles
from discovery.j123_aib import comembership_with
from discovery.j153_som import cut_summary
from discovery.j168_vlad import gated_clouds, vlad_axes

SCOUT_SIZES = (16, 32, 64)
SCOUT_DIMS = (16, 32)
MIN_OVERLAP = 0.01
MAX_LOW_OVERLAP_SHARE = 0.05
STABILITY_TIE = 0.02
SCHEDULED_CUTS = (2, 3, 5)


def mixture(frames: np.ndarray, size: int, seed: int = 0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Weights (K,), means (K, d) and variances (K, d) of a diagonal Gaussian mixture fitted on the frames."""
    gmm = GaussianMixture(n_components=size, covariance_type="diag", n_init=2, reg_covar=1e-3, max_iter=300,
                          random_state=seed).fit(frames)
    return gmm.weights_, gmm.means_, gmm.covariances_


def responsibilities(frames: np.ndarray, weights, means, variances) -> np.ndarray:
    """(T, K) posterior of each component for each frame, by log-sum-exp."""
    log_density = -0.5 * ((((frames[:, None, :] - means[None]) ** 2) / variances[None]).sum(-1)
                          + np.log(2 * np.pi * variances).sum(-1)[None])
    joint = log_density + np.log(weights)[None]
    return np.exp(joint - logsumexp(joint, axis=1, keepdims=True))


def gradients(frames: np.ndarray, weights, means, variances) -> tuple[np.ndarray, np.ndarray]:
    """Unnormalised Fisher vector halves, (K, d) each: the mean gradient and the variance gradient."""
    gamma, sigma, t = responsibilities(frames, weights, means, variances), np.sqrt(variances), len(frames)
    z = (frames[:, None, :] - means[None]) / sigma[None]
    g_mean = np.einsum("tk,tkd->kd", gamma, z) / (t * np.sqrt(weights))[:, None]
    g_var = np.einsum("tk,tkd->kd", gamma, z ** 2 - 1) / (t * np.sqrt(2 * weights))[:, None]
    return g_mean, g_var


def normalise(flat: np.ndarray) -> np.ndarray:
    """Signed square root of every entry, then unit length."""
    rooted = np.sign(flat) * np.sqrt(np.abs(flat))
    length = np.linalg.norm(rooted)
    if length == 0:
        raise ValueError("j178: the Fisher vector is zero")
    return rooted / length


def encode(clouds: list[np.ndarray], params) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Every route's normalised Fisher vector, its means-only vector, its soft occupancy (K,) and its hard counts."""
    vectors, means_only, occupancy, hard = [], [], [], []
    for cloud in clouds:
        g_mean, g_var = gradients(cloud, *params)
        gamma = responsibilities(cloud, *params)
        vectors.append(normalise(np.r_[g_mean.ravel(), g_var.ravel()]))
        means_only.append(normalise(g_mean.ravel()))
        occupancy.append(gamma.mean(0))
        hard.append(np.bincount(gamma.argmax(1), minlength=gamma.shape[1]))
    return np.stack(vectors), np.stack(means_only), np.stack(occupancy), np.stack(hard)


def soft_overlap(occupancy: np.ndarray) -> np.ndarray:
    """Condensed pairwise sum over components of the smaller occupancy (rows of `occupancy`)."""
    return pdist(occupancy, lambda a, b: np.minimum(a, b).sum())


def source(clouds, failing, ids, name: str, size: int, dims: int, seed: int = 0):
    """Mixture on every route's first `dims` components, Fisher vector per route, average linkage on failing routes."""
    cut = [c[:, :dims] for c in clouds]
    params = mixture(np.concatenate(cut), size, seed)
    vectors, means_only, occupancy, hard = encode(cut, params)
    return vlad_axes(vectors, failing, ids, name), vectors, means_only, occupancy, hard, params


def sharpness(clouds, failing, params, dims: int) -> float:
    """Median over the failing routes' frames of the largest responsibility."""
    frames = np.concatenate([clouds[i][:, :dims] for i in np.flatnonzero(failing)])
    return float(np.median(responsibilities(frames, *params).max(1)))


def stability(clouds, failing, ids, axes, size: int, dims: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    mixture refitted on the kept routes' frames), on the kept failing routes; and to those from mixture seeds 1, 2."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = source([clouds[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", size, dims)[0][0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    by_seed = [j71.best_match(axes, source(clouds, failing, ids, "seed", size, dims, s)[0][0]) for s in (1, 2)]
    subsample, seeded = float(np.median(sub)), float(np.median(by_seed))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(subsample, 3),
            "mixture_seed_per_axis": [[round(v, 2) for v in s] for s in by_seed],
            "mixture_seed_median": round(seeded, 3), "grouping_stability": round((subsample + seeded) / 2, 3)}


def overlap_row(occupancy: np.ndarray, hard: np.ndarray, distances: np.ndarray) -> dict:
    """Overlap and near-orthogonality shares over the failing-route pairs (rows already failing only)."""
    soft = soft_overlap(occupancy)
    hard_shared = pdist((hard > 0).astype(float), lambda a, b: a @ b)
    cosine = squareform(distances)
    return {"low_overlap_share": round(float((soft < MIN_OVERLAP).mean()), 4),
            "low_overlap_share_under_0.001": round(float((soft < 0.001).mean()), 4),
            "low_overlap_share_under_0.05": round(float((soft < 0.05).mean()), 4),
            "soft_overlap_quantiles": quantiles(soft),
            "hard_no_overlap_share": round(float((hard_shared == 0).mean()), 4),
            "near_orthogonal_share": round(float((np.abs(cosine - 1) < 0.01).mean()), 4),
            "beyond_orthogonal_share": round(float((cosine > 1 + 1e-9).mean()), 4)}


def scout(clouds, failing, ids) -> list[dict]:
    """Per cell of K and d at mixture seed 0: overlap, sharpness, small groups, stability."""
    out, rows = [], np.flatnonzero(failing)
    for size in SCOUT_SIZES:
        for dims in SCOUT_DIMS:
            (axes, distances, partition), _, _, occupancy, hard, params = source(clouds, failing, ids, "scout", size,
                                                                                 dims)
            cuts = cut_summary(partition, len(rows))
            out.append({"size": size, "dims": dims,
                        "components_used_by_failing_hard": int((hard[rows].sum(0) > 0).sum()),
                        "distinct_components_per_route_hard_median": float(np.median((hard[rows] > 0).sum(1))),
                        "largest_responsibility_median": round(sharpness(clouds, failing, params, dims), 4)}
                       | overlap_row(occupancy[rows], hard[rows], distances)
                       | {"small_groups_at_cuts_2_3_5": sum(c["groups_of_1_or_2"] for c in cuts
                                                            if c["k"] in SCHEDULED_CUTS),
                          "small_groups_at_cuts_2_to_12": [c["groups_of_1_or_2"] for c in cuts],
                          "axis_sizes": [len(a["rollouts"]) for a in axes]}
                       | stability(clouds, failing, ids, axes, size, dims))
            print(json.dumps({"scout_cell": out[-1]}), flush=True)
    return out


def choose(rows: list[dict]) -> dict:
    """The label-free rule in the module docstring. Returns the picked cell and which conditions applied."""
    overlap = [r for r in rows if r["low_overlap_share"] <= MAX_LOW_OVERLAP_SHARE]
    passing, conditions = [r for r in overlap if r["small_groups_at_cuts_2_3_5"] == 0], "overlap and small groups"
    if not passing:
        passing, conditions = overlap, "overlap only (no cell kept cuts 2, 3 and 5 free of groups of 1 or 2)"
    if not passing:
        raise SystemExit("j178: no cell keeps the share of failing-route pairs with soft overlap under 0.01 at or "
                         "under 5%")
    best = max(r["grouping_stability"] for r in passing)
    near = [r for r in passing if r["grouping_stability"] >= best - STABILITY_TIE]
    pick = min(near, key=lambda r: (r["size"] * r["dims"], r["size"]))
    return {"size": pick["size"], "dims": pick["dims"], "conditions": conditions}


def control(vectors: np.ndarray, failing, ids, distances, axes) -> dict:
    """Report only: another route vector grouped the same way, compared with the Fisher vector grouping."""
    (other_axes, other_distances, partition) = vlad_axes(vectors, failing, ids, "control")
    j71 = load("j71_motifs")
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    return {"spearman_with_fisher_distance": round(float(spearmanr(squareform(distances),
                                                                   squareform(other_distances))[0]), 4),
            "axis_sizes": [len(a["rollouts"]) for a in other_axes],
            "groups_of_1_or_2_at_cuts_2_to_12": [c["groups_of_1_or_2"]
                                                 for c in cut_summary(partition, len(failing_ids))],
            "fisher_axes_best_match_in_control": [round(v, 2) for v in j71.best_match(axes, other_axes)],
            "control_best_match_in_fisher_axes": [round(v, 2) for v in j71.best_match(other_axes, axes)],
            "spearman_comembership": comembership_with(axes, other_axes, failing_ids)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--size", type=int, help="mixture size K (default: the label-free rule)")
    parser.add_argument("--dims", type=int, help="leading components d of m15's space (default: the label-free rule)")
    parser.add_argument("--name", default="j178-fisher")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_clouds(args.cache, args.frames, args.m15)
    scouted = scout(clouds, failing, ids)
    print(json.dumps({"method": args.name, "scout": scouted}), flush=True)
    picked = choose(scouted)
    size, dims = args.size or picked["size"], args.dims or picked["dims"]
    (axes, distances, partition), vectors, means_only, occupancy, hard, params = source(clouds, failing, ids,
                                                                                         args.name, size, dims)
    rows = np.flatnonzero(failing)
    failing_points, failing_ids = failing_only(points, failing, ids)
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(hard.sum()), "frames_failing": int(hard[rows].sum()),
              "scout": scouted, "rule_pick": picked, "size": size, "dims": dims,
              "mixture_weights": quantiles(params[0]),
              "largest_responsibility_median": round(sharpness(clouds, failing, params, dims), 4)} | overlap_row(
        occupancy[rows], hard[rows], distances) | {
        "cosine_distance_quantiles": quantiles(squareform(distances)),
        "spearman_cosine_with_m15_distance": round(float(spearmanr(squareform(distances),
                                                                   pdist(failing_points))[0]), 4),
        "cuts": cut_summary(partition, len(rows)), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        "spearman_comembership_with_m23_comembership": comembership_with(axes, m23, failing_ids)} | stability(
        clouds, failing, ids, axes, size, dims) | {
        "occupancy_control_report_only": control(np.sqrt(occupancy), failing, ids, distances, axes),
        "means_only_control_report_only": control(means_only, failing, ids, distances, axes)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "size": size, "dims": dims, "mixture_seed": 0,
        "mixture": "sklearn GaussianMixture, diagonal, n_init 2, reg_covar 1e-3, max_iter 300",
        "normalisation": "signed square root, L2 (improved Fisher kernel)", "linkage": "average on cosine distance",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
