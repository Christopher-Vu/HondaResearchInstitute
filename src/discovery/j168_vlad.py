#!/usr/bin/env python3
"""j168: failing routes grouped by the VLAD encoding of their frames.

    PYTHONPATH=src python src/discovery/j168_vlad.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --output j168-source.json

Every valid frame of every route (all 593, passing ones included; frames.npz `frames` at layer 8 of `driving_queries`,
the last `n_frames` of 50, as j123) is put in m15's space by j51's m15_frame_clouds (j123's route_clouds) and cut to its
first d standardised principal components (d = 32 keeps all of m15's space). One k-means codebook of K codewords (seed
0, n_init 4) is fitted on those frames, so no failure label enters it. Each route's frames become one VLAD vector
(vector of locally aggregated descriptors; Jegou et al. 2010): for each codeword, the sum of the residuals x - c_k of
the route's frames whose nearest codeword is c_k, K blocks of d numbers. Each block is then scaled to unit length on its
own (intra-normalisation; Arandjelovic and Zisserman 2013), every entry is replaced by its signed square root (power
normalisation, Perronnin et al. 2010, eq. 15 with alpha = 0.5), and the whole vector is scaled to unit length. Neither
paper is in upstream-99p/docs/CITATION_AUDIT.md; their primary texts, read 2026-12-19, verify the residual sum with
final L2 (Jegou et al., eq. 1) and the per-block then whole-vector L2 (Arandjelovic and Zisserman, Sec. 4).
Arandjelovic and Zisserman use the signed square root and intra-normalisation as alternatives, never one after the
other, so the order here is this script's own choice (results/h21/cite-audit-neurips-20261219-r25.md). Average linkage
on the cosine distance between the failing routes' vectors gives one tree, cut on m15's schedule
(cache_methods.axes_from_partitions: cuts 2, 3, 5, then 6, 7, ... until 10 distinct axes, largest first within a cut).

The bag rows (j108, j109, j123) keep only which codeword each frame falls in. VLAD keeps where each frame sits relative
to its codeword, so two routes that visit the same codewords from different sides get different vectors.

K and d come from a label-free rule (`choose`), fixed before any H21b output. The scout runs every cell of K in 16, 32,
64 and d in 16, 32 at codebook seed 0. A cell passes when at most 5% of failing-route pairs share no codeword (their
cosine distance is exactly 1, so the residuals cannot separate them and average linkage meets ties) and the cuts 2, 3
and 5, which always enter the source, hold no group of 1 or 2 routes. Of the passing cells, take the highest grouping
stability (mean of the 80% subsample stability and the codebook-seed stability over seeds 1 and 2); within 0.02 of the
best, take the smallest K * d. If no cell passes, drop the second condition and say so; if still none passes, stop.

Diagnostics: the three gates (routes and outcomes agree, the frame space's route points equal m15's points, Ward on
m15's points reproduces m15's source; the script stops otherwise); the scout table, printed before the rule runs so
that a stop leaves it behind (it adds, per cell, the share of failing-route pairs whose cosine distance is above 1,
which VLAD puts farther apart than two routes that share no codeword); codeword use over the failing
routes; the share of failing-route pairs sharing no codeword; the cosine distance quantiles and their Spearman with the
distance between m15 points; per cut 2 to 12 the group sizes and the groups of 1 or 2 routes; axis sizes; best-match
Jaccard both ways to m15's axes; j65's co-membership checks against m15, and the co-membership Spearman with m23;
stability over 5 random 80% subsamples of the failing routes (codebook refitted on the kept routes' frames) and over
codebook seeds 1 and 2; and, report only, a bag control (the same codebook, each route its codeword frequencies under
the same signed square root and cosine, the same linkage) that shows what the residuals add.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from sklearn.cluster import KMeans

from discovery.j76_sfa import BUDGET, load
from discovery.j91_affinity import failing_only, m15_points
from discovery.j108_topics import codeword_use, quantiles
from discovery.j123_aib import comembership_with, route_clouds
from discovery.j153_som import cut_summary

SCOUT_SIZES = (16, 32, 64)
SCOUT_DIMS = (16, 32)
MAX_NO_OVERLAP_SHARE = 0.05
STABILITY_TIE = 0.02
SCHEDULED_CUTS = (2, 3, 5)


def assign(frames: np.ndarray, centres: np.ndarray) -> np.ndarray:
    """Index of each frame's nearest codeword (squared Euclidean distance; ties to the lowest index)."""
    return np.argmin(((frames[:, None, :] - centres[None]) ** 2).sum(-1), axis=1)


def residual_sums(frames: np.ndarray, centres: np.ndarray) -> np.ndarray:
    """Unnormalised VLAD, (K, d): per codeword, the sum of x - c_k over the frames whose nearest codeword is c_k."""
    codes = assign(frames, centres)
    sums = np.zeros_like(centres, dtype=float)
    np.add.at(sums, codes, frames - centres[codes])
    return sums


def normalise(sums: np.ndarray) -> np.ndarray:
    """Intra-normalise each codeword's block, take signed square roots, then scale the flat vector to unit length.
    Blocks with no residual stay zero."""
    norms = np.linalg.norm(sums, axis=1, keepdims=True)
    blocks = np.divide(sums, norms, out=np.zeros_like(sums, dtype=float), where=norms > 0)
    flat = (np.sign(blocks) * np.sqrt(np.abs(blocks))).ravel()
    length = np.linalg.norm(flat)
    if length == 0:
        raise ValueError("j168: every frame sits on its codeword, so the VLAD vector is zero")
    return flat / length


def encode(clouds: list[np.ndarray], centres: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """Every route's normalised VLAD vector, its frames per codeword and its codeword sequence."""
    codes = [assign(c, centres) for c in clouds]
    counts = np.stack([np.bincount(c, minlength=len(centres)) for c in codes])
    return np.stack([normalise(residual_sums(c, centres)) for c in clouds]), counts, codes


def codebook(frames: np.ndarray, size: int, seed: int = 0) -> np.ndarray:
    return KMeans(n_clusters=size, n_init=4, random_state=seed).fit(frames).cluster_centers_


def vlad_axes(vectors: np.ndarray, failing: np.ndarray, ids: list[str], name: str):
    """Axes from average linkage on the failing routes' cosine distances; also the distances and partition(k)."""
    distances = squareform(np.clip(pdist(vectors[failing], "cosine"), 0, None))
    partition = load("j51_swd").average_linkage_partition(distances)
    axes = load("cache_methods").axes_from_partitions(partition, failing, ids, name, budget=BUDGET)
    return axes[:BUDGET], distances, partition


def source(clouds, failing, ids, name: str, size: int, dims: int, seed: int = 0):
    """Codebook on every route's first `dims` components, VLAD per route, average linkage on the failing routes."""
    cut = [c[:, :dims] for c in clouds]
    vectors, counts, codes = encode(cut, codebook(np.concatenate(cut), size, seed))
    return vlad_axes(vectors, failing, ids, name), vectors, counts, codes


def no_overlap_share(counts: np.ndarray) -> float:
    """Share of route pairs (rows of `counts`) that share no codeword."""
    used = (counts > 0).astype(float)
    return float((pdist(used, lambda a, b: a @ b) == 0).mean())


def stability(clouds, failing, ids, axes, size: int, dims: int, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    codebook refitted on the kept routes' frames), on the kept failing routes; and to those from codebook seeds 1, 2."""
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
            "codebook_seed_per_axis": [[round(v, 2) for v in s] for s in by_seed],
            "codebook_seed_median": round(seeded, 3), "grouping_stability": round((subsample + seeded) / 2, 3)}


def scout(clouds, failing, ids) -> list[dict]:
    """Per cell of K and d at codebook seed 0: codeword use, pairs sharing no codeword, small groups, stability."""
    out, rows = [], np.flatnonzero(failing)
    for size in SCOUT_SIZES:
        for dims in SCOUT_DIMS:
            (axes, distances, partition), _, counts, _ = source(clouds, failing, ids, "scout", size, dims)
            cuts = cut_summary(partition, len(rows))
            out.append({"size": size, "dims": dims,
                        "codewords_used_by_failing": int((counts[rows].sum(0) > 0).sum()),
                        "routes_per_codeword_median": float(np.median((counts[rows] > 0).sum(0))),
                        "distinct_codewords_per_route_median": float(np.median((counts[rows] > 0).sum(1))),
                        "no_overlap_share": round(no_overlap_share(counts[rows]), 4),
                        "beyond_disjoint_share": round(float((squareform(distances) > 1 + 1e-9).mean()), 4),
                        "small_groups_at_cuts_2_3_5": sum(c["groups_of_1_or_2"] for c in cuts if c["k"] in
                                                          SCHEDULED_CUTS),
                        "small_groups_at_cuts_2_to_12": [c["groups_of_1_or_2"] for c in cuts],
                        "axis_sizes": [len(a["rollouts"]) for a in axes]}
                       | stability(clouds, failing, ids, axes, size, dims))
    return out


def choose(rows: list[dict]) -> dict:
    """The label-free rule in the module docstring. Returns the picked cell and which conditions applied."""
    overlap = [r for r in rows if r["no_overlap_share"] <= MAX_NO_OVERLAP_SHARE]
    passing, conditions = [r for r in overlap if r["small_groups_at_cuts_2_3_5"] == 0], "overlap and small groups"
    if not passing:
        passing, conditions = overlap, "overlap only (no cell kept cuts 2, 3 and 5 free of groups of 1 or 2)"
    if not passing:
        raise SystemExit("j168: no cell keeps the share of failing-route pairs sharing no codeword at or under 5%")
    best = max(r["grouping_stability"] for r in passing)
    near = [r for r in passing if r["grouping_stability"] >= best - STABILITY_TIE]
    pick = min(near, key=lambda r: (r["size"] * r["dims"], r["size"]))
    return {"size": pick["size"], "dims": pick["dims"], "conditions": conditions}


def bag_control(counts: np.ndarray, failing: np.ndarray, ids: list[str], distances: np.ndarray, axes: list[dict]):
    """Report only: the same codebook with each route its codeword frequencies, signed square root, cosine, average
    linkage. What the grouping looks like without the residuals."""
    freqs = counts / counts.sum(1, keepdims=True)
    (bag_axes, bag_distances, partition) = vlad_axes(np.sqrt(freqs), failing, ids, "bag")
    j71, failing_ids = load("j71_motifs"), [ids[i] for i in np.flatnonzero(failing)]
    return {"spearman_vlad_with_bag_distance": round(float(spearmanr(squareform(distances),
                                                                     squareform(bag_distances))[0]), 4),
            "bag_axis_sizes": [len(a["rollouts"]) for a in bag_axes],
            "bag_groups_of_1_or_2_at_cuts_2_to_12": [c["groups_of_1_or_2"]
                                                     for c in cut_summary(partition, len(failing_ids))],
            "axes_best_match_in_bag": [round(v, 2) for v in j71.best_match(axes, bag_axes)],
            "bag_best_match_in_axes": [round(v, 2) for v in j71.best_match(bag_axes, axes)],
            "spearman_comembership_with_bag_comembership": comembership_with(axes, bag_axes, failing_ids)}


def gated_clouds(cache: Path, frames: Path, m15: Path):
    """Route ids, failing mask, m15 points, frame clouds and Ward's (m15's) axes, after the three gates."""
    ids, failing, points = m15_points(cache)
    cloud_ids, cloud_failing, cloud_points, clouds = route_clouds(cache, frames)
    if cloud_ids != ids or not np.array_equal(cloud_failing, failing):
        raise SystemExit("j168: frames and the window cache disagree on routes or outcomes")
    gap = float(np.abs(cloud_points - points).max())
    if gap > 1e-3:
        raise SystemExit(f"j168: the frame space's route points are not m15's points (max gap {gap})")
    ward = load("cache_methods").axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(m15.read_text())["axes"]]:
        raise SystemExit("j168: Ward on these points does not reproduce m15-source.json")
    return ids, failing, points, clouds, ward, gap


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input; fits the frame projection)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True, help="m23.json, for the co-membership check")
    parser.add_argument("--size", type=int, help="codebook size K (default: the label-free rule)")
    parser.add_argument("--dims", type=int, help="leading components d of m15's space (default: the label-free rule)")
    parser.add_argument("--name", default="j168-vlad")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j71 = load("j71_motifs")
    ids, failing, points, clouds, ward, gap = gated_clouds(args.cache, args.frames, args.m15)
    scouted = scout(clouds, failing, ids)
    print(json.dumps({"method": args.name, "scout": scouted}), flush=True)
    picked = choose(scouted)
    size, dims = args.size or picked["size"], args.dims or picked["dims"]
    (axes, distances, partition), _, counts, codes = source(clouds, failing, ids, args.name, size, dims)
    rows = np.flatnonzero(failing)
    failing_points, failing_ids = failing_only(points, failing, ids)
    m23 = json.loads(args.m23.read_text())["axes"]
    checks = {"ward_reproduces_m15_source": True, "frame_space_max_gap_to_m15_points": round(gap, 6),
              "frames_all_routes": int(counts.sum()), "frames_failing": int(counts[rows].sum()),
              "scout": scouted, "rule_pick": picked, "size": size, "dims": dims,
              "codewords_used_by_failing": int((counts[rows].sum(0) > 0).sum())} | {
        f"failing_{k}": v for k, v in codeword_use(counts[rows], [codes[i] for i in rows]).items()} | {
        "no_overlap_share": round(no_overlap_share(counts[rows]), 4),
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
        "bag_control_report_only": bag_control(counts, failing, ids, distances, axes)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "output": str(args.output), "size": size, "dims": dims, "codebook_seed": 0,
        "normalisation": "intra (per codeword block), signed square root, L2", "linkage": "average on cosine distance",
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
