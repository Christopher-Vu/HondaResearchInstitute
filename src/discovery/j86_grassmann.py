#!/usr/bin/env python3
"""j86: failing routes grouped by the subspace their frames span (Grassmannian projector geometry).

    PYTHONPATH=src python src/discovery/j86_grassmann.py CACHE_W50 FRAMES --output j86-source.json

A window mean (m15) keeps where a route sits; a covariance (j83) keeps how much it moves along each direction. Here
a route is only which directions it moves along. Its valid frames, centred about their own mean, have top-q right
singular vectors U_r (dims x q); their span is a point on the Grassmannian Gr(q, dims). The orthogonal projector
P_r = U_r U_r^T does not depend on the basis chosen, and its upper triangle with off-diagonal entries times sqrt(2)
has Euclidean distance ||P_i - P_j||_F = sqrt(2) * d_proj(U_i, U_j), d_proj = sqrt(sum sin^2 of the principal angles).
So the point is unchanged by frame order, route length, the route's mean and its overall variance scale, and Ward can
group the routes like ordinary points.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j76, j78 and j83). The subspace is taken over its last `window`
valid frames (0, the default: all of them, 21 to 50). Ward groups the failing routes' projector coordinates with
m15's cut schedule (j76_sfa.ward_axes). Reads activations and pass/fail only.

Diagnostics: the share of each route's variance in its top q directions and the ratio of its q-th to (q+1)-th
squared singular value (near 1: the subspace is ill-defined); the eigenvalues of the failing routes' mean projector
(near 1 for q directions: every route spans the same subspace) and the PCA component carrying each; quantiles of
d_proj; the Spearman of projector distance with the distance between m15's points and with j83's log-Euclidean
distance (last 20 frames, and all frames as j85); a half split (the first and second half of each failing route's
window: the median distance between its halves over the median distance between routes, and the Spearman of the two
halves' pairwise distances); axis sizes; stability over 5 random 80% subsamples of all routes (PCA kept) and over 5
draws that keep a random 80% of each route's window frames (best-match Jaccard); and j65's co-membership checks
against m15's points beside Ward's yardstick (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from discovery import j83_spd
from discovery.j76_sfa import BUDGET, LAYER, load, ward_axes


def last(sequences: list[np.ndarray], window: int) -> list[np.ndarray]:
    """Each route's last `window` valid frames (0: all of them)."""
    return [s[-window:] if window else s for s in sequences]


def route_subspaces(sequences: list[np.ndarray], q: int, window: int) -> tuple[np.ndarray, np.ndarray]:
    """(routes, dims, q) top-q right singular vectors of each route's last `window` frames (0: all) about their mean,
    and (routes, q + 1) the leading squared singular values as shares of the route's total variance."""
    frames = last(sequences, window)
    if min(min(len(f) - 1, f.shape[1]) for f in frames) < q + 1:
        raise SystemExit(f"j86: a route has too few frames or dimensions for a {q}-dimensional subspace")
    bases, spectra = [], []
    for f in frames:
        _, values, vt = np.linalg.svd(f - f.mean(0), full_matrices=False)
        bases.append(vt[:q].T)
        spectra.append(values[:q + 1] ** 2 / (values ** 2).sum())
    return np.stack(bases), np.stack(spectra)


def projector_coordinates(bases: np.ndarray) -> np.ndarray:
    """Upper triangle of each P = U U^T, off-diagonals times sqrt(2): Euclidean distance = ||P_i - P_j||_F."""
    return j83_spd.tangent(bases @ bases.transpose(0, 2, 1))


def grassmann_axes(sequences, failing: np.ndarray, ids: list[str], name: str, q: int, window: int):
    """Axes from Ward on the failing routes' projector coordinates; also those routes' bases, spectra and points."""
    rows = np.flatnonzero(failing)
    bases, spectra = route_subspaces([sequences[i] for i in rows], q, window)
    points = projector_coordinates(bases)
    return ward_axes(points, [ids[i] for i in rows], name), bases, spectra, points


def quantiles(values) -> list[float]:
    return [round(float(v), 3) for v in np.quantile(values, [0.1, 0.25, 0.5, 0.75, 0.9])]


def geometry(bases: np.ndarray, spectra: np.ndarray, points: np.ndarray, q: int) -> dict:
    values, vectors = np.linalg.eigh((bases @ bases.transpose(0, 2, 1)).mean(0))
    values, vectors = values[::-1], vectors[:, ::-1]
    return {"captured_variance_share_quantiles": quantiles(spectra[:, :q].sum(1)),
            "ratio_q_to_next_quantiles": quantiles(spectra[:, q - 1] / spectra[:, q]),
            "share_of_routes_ratio_below_1.2": round(float((spectra[:, q - 1] / spectra[:, q] < 1.2).mean()), 3),
            "mean_projector_eigenvalues": [round(float(v), 3) for v in values[:q + 3]],
            "mean_projector_top_pca_component": [int(np.argmax(np.abs(vectors[:, k]))) for k in range(q)],
            "projection_distance_quantiles": quantiles(pdist(points) / np.sqrt(2.0))}


def half_split(sequences, failing: np.ndarray, q: int, window: int, points: np.ndarray) -> dict:
    """Each failing route's subspace from the first and the second half of its last `window` frames."""
    rows = np.flatnonzero(failing)
    sequences = last(sequences, window)
    first = projector_coordinates(route_subspaces([sequences[i][:len(sequences[i]) // 2] for i in rows], q, 0)[0])
    second = projector_coordinates(route_subspaces([sequences[i][len(sequences[i]) // 2:] for i in rows], q, 0)[0])
    within = np.linalg.norm(first - second, axis=1)
    return {"half_split_within_over_between_median": round(float(np.median(within) / np.median(pdist(points))), 3),
            "half_split_spearman": round(float(spearmanr(pdist(first), pdist(second))[0]), 3)}


def stability(sequences, failing, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of all routes (on the kept failing routes),
    and to those from keeping a random 80% of each route's frames, in order."""
    j71 = load("j71_motifs")
    routes, frames = [], []
    for seed in range(1, seeds + 1):
        rng = np.random.default_rng(seed)
        keep = np.sort(rng.choice(len(ids), int(0.8 * len(ids)), replace=False))
        again = grassmann_axes([sequences[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", **settings)
        routes.append(j71.best_match(axes, again[0], {ids[i] for i in keep if failing[i]}))
        thinned = [s[np.sort(rng.choice(len(s), int(0.8 * len(s)), replace=False))]
                   for s in last(sequences, settings["window"])]
        frames.append(j71.best_match(axes, grassmann_axes(thinned, failing, ids, "sub", settings["q"], 0)[0]))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(routes, axis=0)],
            "subsample_median": round(float(np.median(routes)), 3),
            "frame_subsample_per_axis_median": [round(float(v), 2) for v in np.median(frames, axis=0)],
            "frame_subsample_median": round(float(np.median(frames)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--q", type=int, default=3, help="subspace dimension")
    parser.add_argument("--window", type=int, default=0, help="last valid frames; 0: all")
    parser.add_argument("--name", default="j86-grassmann")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09, j71 = load("j09_hmm"), load("j71_motifs")
    with np.load(args.frames_npz) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    sequences = j09.scale_and_project(raw)
    settings = {"q": args.q, "window": args.window}
    axes, bases, spectra, points = grassmann_axes(sequences, failing, ids, args.name, **settings)
    cache_ids, cache_failing, m15_points, _ = load("j59_topo").failing_clouds(args.cache, args.frames_npz, 32, 0)
    if cache_ids != ids or not np.array_equal(cache_failing, failing):
        raise SystemExit("j86: frames.npz and the window cache list routes in a different order")
    tree = linkage(m15_points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:BUDGET]
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    distance = pdist(points)
    rho = lambda other: round(float(spearmanr(distance, pdist(other))[0]), 3)
    checks = geometry(bases, spectra, points, args.q) | {
        "spearman_with_m15_point_distance": rho(m15_points),
        "spearman_with_j83_log_euclidean_last20": rho(j83_spd.spd_axes(sequences, failing, ids, "j83", 20, 0.1)[3]),
        "spearman_with_j85_log_euclidean_all": rho(j83_spd.spd_axes(sequences, failing, ids, "j85", 0, 0.1)[3]),
        "axes": len(axes)} | half_split(sequences, failing, args.q, args.window, points) | \
        j71.comembership_checks(axes, ward, failing_ids, m15_points) | stability(sequences, failing, ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
