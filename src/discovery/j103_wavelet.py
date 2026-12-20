#!/usr/bin/env python3
"""j103: failing routes grouped by Ward on the multi-scale (Haar wavelet) energy of their frame trajectories.

    PYTHONPATH=src python src/discovery/j103_wavelet.py CACHE_W50 FRAMES --m15 m15-source.json --output j103-source.json

Earlier families summarised a route's frames by their mean, covariance, subspace, linear dynamics (DMD), slow
features, signatures or motifs, but none by time scale. A Haar wavelet splits each component's trajectory into detail
coefficients at scales of 2, 4, 8 and 16 frames (0.5, 1, 2 and 4 s at 4 Hz). The mean squared detail coefficient at a
level is the trajectory's energy (wavelet variance) at that scale. It ignores the route's level, which m15's window
mean already holds, and keeps only how much the route moves at each scale.

The transform is the maximal-overlap (undecimated) Haar DWT (Percival and Walden 2000, Cambridge University Press;
record verified 2026-12-19, book not read), rescaled: at level j, every frame t with 2^j frames up to it gives one
coefficient, the sum of the last 2^(j-1) frames minus the sum of the 2^(j-1) before, over sqrt(2^j), so white noise of
variance s2 has energy s2 at every level, and only boundary-free coefficients are kept. Percival and Walden's MODWT
filters divide by 2^j instead (each pyramid level uses the DWT filter over sqrt(2), as waveslim's modwt code does), so
these coefficients are theirs times 2^(j/2), a level energy here is 2^j times their wavelet variance, and their white
noise variance falls as s2 / 2^j. The factor is the same for every route, so it drops out of the standardised log
profile (corrected 2026-12-19, results/h21/cite-audit-neurips-20261219-r26.md). The decimated DWT was dropped before any
H21b output: on 50 frames it leaves 3 coefficients at 16 frames (1 for a 21-frame route), and in the planted test that
noise, not the planted scale, set Ward's first split. The undecimated energy does not depend on where a pattern falls
against block edges.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j16, j42, j71, j74 and j76). A route's profile is the log of its
4 x 16 level energies, each standardised over all routes. With `--shape` (j104), each route's mean log energy over
the 4 levels is first taken off per component, so the profile keeps only how the energy spreads across scales, not
how much the route moves. The failing routes' profiles are grouped by Ward with m15's
cut schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then more until 10 axes). Reads activations and
pass/fail only.

Diagnostics: Ward on m15's own points must reproduce m15-source.json (the script stops otherwise); failing routes
with fewer than 50 frames; each level's share of the detail energy over all routes; per level, the median over components
of the standardised failing-minus-passing difference in log energy; per level, the share of profile variance between
Ward's cut-5 groups (correlation ratio); group sizes at cuts 2 to 12; the Spearman of profile distance with m15's point
distance; axis sizes; short routes per axis; stability over 5 random 80% subsamples of the failing routes (Ward
refitted); best-match Jaccard both ways to m15's axes; and j65's co-membership checks against m15's points.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from discovery.j76_sfa import BUDGET, LAYER, load, ward_axes
from discovery.j91_affinity import failing_only, m15_points

LEVELS = 4
FULL_FRAMES = 50


def level_energy(sequence: np.ndarray, levels: int) -> np.ndarray:
    """(levels, components): mean squared boundary-free undecimated Haar detail coefficient per level, finest first."""
    if len(sequence) < 2 ** levels:
        raise ValueError(f"{len(sequence)} frames is fewer than {2 ** levels}")
    running = np.vstack([np.zeros((1, sequence.shape[1])), np.cumsum(sequence, axis=0)])
    energy = []
    for level in range(1, levels + 1):
        half, ends = 2 ** (level - 1), np.arange(2 ** level, len(sequence) + 1)
        detail = (2 * running[ends - half] - running[ends] - running[ends - 2 * half]) / np.sqrt(2 * half)
        energy.append((detail * detail).mean(0))
    return np.stack(energy)


def log_energy(sequences: list[np.ndarray], levels: int) -> np.ndarray:
    """(routes, levels, components): log level energy, floored at 1e-12 of the mean energy."""
    energy = np.stack([level_energy(s, levels) for s in sequences])
    return np.log(energy + 1e-12 * energy.mean())


def profiles(sequences: list[np.ndarray], levels: int, shape: bool = False) -> np.ndarray:
    """(routes, levels * components): log level energy, each feature standardised over all routes. shape: minus each
    route's mean over levels per component first."""
    logs = log_energy(sequences, levels)
    if shape:
        logs = logs - logs.mean(1, keepdims=True)
    return load("cache_methods").standardise(logs.reshape(len(logs), -1))


def wavelet_axes(sequences, failing: np.ndarray, ids: list[str], name: str, levels: int = LEVELS, shape: bool = False):
    rows = np.flatnonzero(failing)
    points = profiles(sequences, levels, shape)[rows]
    return ward_axes(points, [ids[i] for i in rows], name), points


def energy_share(sequences: list[np.ndarray], levels: int) -> list[float]:
    energy = np.stack([level_energy(s, levels) for s in sequences]).sum((0, 2))
    return [round(float(v), 3) for v in energy / energy.sum()]


def failing_minus_passing(sequences: list[np.ndarray], failing: np.ndarray, levels: int) -> list[float]:
    """Per level, the median over components of (failing mean - passing mean) / pooled sd of log energy."""
    logs = log_energy(sequences, levels)
    diff = (logs[failing].mean(0) - logs[~failing].mean(0)) / logs.std(0)
    return [round(float(v), 3) for v in np.median(diff, axis=1)]


def level_eta2(points: np.ndarray, levels: int, cut: int = 5) -> list[float]:
    """Per level, the share of the profile variance that lies between Ward's groups at `cut`."""
    labels = fcluster(linkage(points, method="ward"), t=cut, criterion="maxclust")
    centred = points - points.mean(0)
    between = sum((labels == c).sum() * centred[labels == c].mean(0) ** 2 for c in np.unique(labels))
    total = (centred ** 2).sum(0)
    return [round(float(v), 3) for v in (between.reshape(levels, -1).sum(1) / total.reshape(levels, -1).sum(1))]


def partition_sizes(points: np.ndarray, cuts=range(2, 13)) -> dict:
    tree = linkage(points, method="ward")
    return {str(k): sorted(np.bincount(fcluster(tree, t=k, criterion="maxclust"))[1:].tolist(), reverse=True)
            for k in cuts}


def stability(points: np.ndarray, ids: list[str], axes: list[dict], seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to Ward's on random 80% subsamples of the failing routes, on the kept routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        kept = [ids[i] for i in keep]
        sub.append(j71.best_match(axes, ward_axes(points[keep], kept, "sub"), set(kept)))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on m15's points must reproduce")
    parser.add_argument("--shape", action="store_true", help="j104: take off each route's mean over levels per component")
    parser.add_argument("--name", default="j103-wavelet")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j09, j71 = load("cache_methods"), load("j09_hmm"), load("j71_motifs")
    ids, failing, m15 = m15_points(args.cache)
    ward = cm.axes_from(m15, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j103: Ward on m15's points does not reproduce m15-source.json")
    with np.load(args.frames_npz) as f:
        if [str(v) for v in f["route_id"].tolist()] != ids:
            raise SystemExit("j103: frames.npz and the window cache list routes in a different order")
        n_frames = f["n_frames"]
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       n_frames)
    sequences = j09.scale_and_project(raw)
    axes, points = wavelet_axes(sequences, failing, ids, args.name, shape=args.shape)
    m15_failing, failing_ids = failing_only(m15, failing, ids)
    frames = dict(zip(ids, n_frames.tolist()))
    checks = {"ward_reproduces_m15_source": True,
              "failing_routes_fewer_than_50_frames": sum(frames[i] < FULL_FRAMES for i in failing_ids),
              "level_scales_frames": [2 ** (j + 1) for j in range(LEVELS)],
              "energy_share_per_level": energy_share(sequences, LEVELS),
              "failing_minus_passing_per_level": failing_minus_passing(sequences, failing, LEVELS),
              "level_eta2_cut5": level_eta2(points, LEVELS),
              "partition_sizes": partition_sizes(points),
              "spearman_profile_distance_with_m15_distance": round(float(spearmanr(pdist(points),
                                                                                     pdist(m15_failing))[0]), 3),
              "short_routes_per_axis": [sum(frames[r] < FULL_FRAMES for r in a["rollouts"]) for a in axes],
              "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
              "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
              "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, m15_failing) | stability(points, failing_ids, axes)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                         "m15": str(args.m15), "output": str(args.output),
                                                         "levels": LEVELS},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
