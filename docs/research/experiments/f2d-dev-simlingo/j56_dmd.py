#!/usr/bin/env python3
"""j56: failing routes grouped by the linear rule that moves one frame to the next (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j56_dmd.py CACHE_W50 FRAMES --output j56-source.json

j52 and j55 compared the motion part of the frame sequence frame by frame. Here each failing route is summarised by
a dynamic mode decomposition (DMD) operator A: a rank-limited least-squares linear map from frame t to frame t+1. The
frames are m15's PCA scores exactly as j51 and j53 (j51_swd.m15_frame_clouds). The fit has an intercept (x[t+1] =
A x[t] + b), so A does not change when the whole route is moved and reads none of the route's location. The snapshot
matrix is truncated to its --rank leading singular directions U, and Tu et al.'s reduced operator Atilde = U^T Y V S^-1
(Tu et al. 2014, J. Comput. Dyn. 1(2):391-421; record verified 2026-12-20, cite audit r28) is lifted back into the
shared PCA basis, A = U Atilde U^T, so routes are comparable. That lift is the projected-DMD operator, the
least-squares map Y X_r^+ compressed onto U. Exact DMD's operator Y X_r^+ has the same nonzero eigenvalues (so j58's
moduli are exact DMD's), but it keeps the part of the next frames that lies outside U. On H21b's failing routes the
two operators differ by a median 20% in Frobenius norm (cite audit r28, measured). The feature is A itself and the
distance between routes is the Frobenius distance between their operators, which is Euclidean, so Ward linkage (m15's
and m23's) is exact. Ward on the failing routes at k = 2, 3, 5, continued to 10 distinct axes (cache_methods.axes_from_partitions,
A2), largest first within a k. j57 (--with-point) puts m15's point beside A, each block centred and scaled to unit
total variance over the failing routes, so both carry equal weight and each keeps its own geometry. j58
(--feature moduli) replaces A by its eigenvalue moduli sorted largest first, which carry no basis, so routes are
compared only by how fast each mode grows or decays. Reads activations and the pass/fail flag only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

LAYER = 8
HERE = Path(__file__).parent
ILL_CONDITIONED = 100.0  # s_1 / s_r of the centred snapshots above this: the rank-r fit leans on a near-empty direction


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exact_dmd(sequence: np.ndarray, rank: int) -> dict:
    """DMD with an intercept on one sequence (n, d): the lifted operator U Atilde U^T (d, d; projected DMD, not exact
    DMD's Y X_r^+), Atilde's eigenvalues (shared by exact and projected DMD), conditioning, one-step fit error."""
    before, after = sequence[:-1], sequence[1:]
    before, after = before - before.mean(0), after - after.mean(0)
    u, s, vt = np.linalg.svd(before.T, full_matrices=False)
    u, s, vt = u[:, :rank], s[:rank], vt[:rank]
    reduced = u.T @ after.T @ vt.T / s
    operator = u @ reduced @ u.T
    residual = after.T - operator @ before.T
    return {"operator": operator, "eigenvalues": np.linalg.eigvals(reduced), "condition": s[0] / s[-1],
            "fit_error": np.linalg.norm(residual) / np.linalg.norm(after)}


def equal_blocks(*blocks: np.ndarray) -> np.ndarray:
    """Each block (n, width_i) centred and divided by the root of its total variance, then placed side by side."""
    centred = [b - b.mean(0) for b in blocks]
    return np.hstack([c / np.sqrt((c ** 2).sum(1).mean()) for c in centred])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--rank", type=int, default=8)
    parser.add_argument("--feature", choices=("operator", "moduli"), default="operator")
    parser.add_argument("--with-point", action="store_true", help="j57: m15's point beside A, equal block weight")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j56-dmd-ward")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j51, cache_methods = load("j51_swd"), load("cache_methods")
    with np.load(args.cache) as cache:
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
        window = cache["driving_queries"][:, 1, LAYER].astype(np.float32)  # m15 fits in float32
    with np.load(args.frames) as f:
        if f["route_id"].tolist() != ids:
            raise SystemExit("j56: frames.npz and the window cache list routes in a different order")
        frames = f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64)
        n_frames = f["n_frames"]
    points, sequences = j51.m15_frame_clouds(window, frames, n_frames, args.dims, args.seed)
    rows = np.flatnonzero(failing)
    fits = [exact_dmd(sequences[i], args.rank) for i in rows]
    moduli = np.sort(np.abs(np.stack([fit["eigenvalues"] for fit in fits])), axis=1)[:, ::-1]
    features = moduli if args.feature == "moduli" else np.stack([fit["operator"].ravel() for fit in fits])
    means = np.stack([sequences[i].mean(0) for i in rows])
    if args.with_point:
        features = equal_blocks(points[rows], features)
    tree = linkage(features, method="ward")
    axes = cache_methods.axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"), failing, ids,
                                              args.name)[:10]
    condition = np.array([fit["condition"] for fit in fits])
    distances = pdist(features)
    diagnostics = {"spearman_with_mean_distance": round(float(spearmanr(distances, pdist(means))[0]), 4),
                   "share_ill_conditioned": round(float(np.mean(condition > ILL_CONDITIONED)), 4),
                   "median_condition": round(float(np.median(condition)), 2),
                   "max_condition": round(float(condition.max()), 2),
                   "median_one_step_fit_error": round(float(np.median([fit["fit_error"] for fit in fits])), 4),
                   "median_moduli_largest_first": np.median(moduli, 0).round(3).tolist(),
                   "share_largest_modulus_above_1": round(float(np.mean(moduli[:, 0] > 1)), 4),
                   "median_distance": round(float(np.median(distances)), 4),
                   "median_frames": float(np.median(n_frames[rows]))}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
