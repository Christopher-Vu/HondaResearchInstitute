#!/usr/bin/env python3
"""j74: failing routes grouped by a CP (PARAFAC) decomposition of their routes x frames x components tensor.

    PYTHONPATH=src python src/discovery/j74_cp.py CACHE_W50 FRAMES --output j74-source.json

Earlier families factor route summaries (NMF j40, biclustering j65) or one route's dynamics (DMD j56, motifs j71).
None factors routes, time and components jointly. A CP factor is a route loading times a time profile times a
component profile; the failing routes with large loadings on one factor share that time course along those components.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j16, j42 and j71), then linearly resampled to `frames` evenly
spaced points from its first to its last valid frame. The 174 failing routes make a tensor (routes, frames, 16), centred
over routes (the mean failing trajectory removed), fitted by CP alternating least squares (ALS) at rank `rank` from an
SVD start (numpy; tensorly is not installed). Factors are taken by weight, largest first. Each route loading is turned
so its longer tail is positive (j69's rule), and the factor's axis is the routes beyond robust z `threshold` on it.
Axes of fewer than 2 routes or equal to a kept one are skipped. Reads activations and pass/fail only.

Diagnostics: fit, factor weights, where each time profile peaks, the largest absolute Tucker congruence between two
factors (the product over modes of their cosines; near −1 signed means two large factors nearly cancel, a degenerate
fit, while near +1 would mean two near-copies; on H21b both runs' pairs are signed −0.917 and −0.944, measured by cite
audit r27, 2026-12-20), axis sizes, routes in no axis and in two or
more, stability of the axes over 5 random ALS starts and 5 random 80% subsamples of the failing routes (best-match
Jaccard), and j65's co-membership checks against m15's points (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

EXPERIMENTS = Path(__file__).resolve().parents[2] / "docs/research/experiments/f2d-dev-simlingo"
LAYER = 8
BUDGET = 10


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, EXPERIMENTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def resample(sequence: np.ndarray, frames: int) -> np.ndarray:
    """(frames, dims): linear interpolation at `frames` evenly spaced points from the first to the last frame."""
    at = np.linspace(0.0, len(sequence) - 1, frames)
    return np.stack([np.interp(at, np.arange(len(sequence)), sequence[:, d]) for d in range(sequence.shape[1])], 1)


def route_tensor(sequences: list[np.ndarray], frames: int, scale: bool = False) -> np.ndarray:
    """(routes, frames, components), centred over routes; with `scale` (j75) each component is divided by its RMS."""
    tensor = np.stack([resample(s, frames) for s in sequences])
    tensor = tensor - tensor.mean(0)
    if scale:
        tensor = tensor / np.maximum(np.sqrt(np.mean(tensor * tensor, axis=(0, 1))), 1e-300)
    return tensor


def reconstruct(weights: np.ndarray, factors: list[np.ndarray]) -> np.ndarray:
    a, b, c = factors
    return np.einsum("r,ir,jr,kr->ijk", weights, a, b, c)


def _start(tensor: np.ndarray, rank: int, rng: np.random.Generator | None) -> list[np.ndarray]:
    if rng is not None:
        return [rng.normal(size=(n, rank)) for n in tensor.shape]
    out = []
    for mode, n in enumerate(tensor.shape):
        unfolded = np.moveaxis(tensor, mode, 0).reshape(n, -1)
        u = np.linalg.svd(unfolded, full_matrices=False)[0][:, :rank]
        out.append(np.hstack([u, np.random.default_rng(mode).normal(size=(n, rank - u.shape[1]))]))
    return out


def cp_als(tensor: np.ndarray, rank: int, seed: int | None = None, max_iter: int = 2000, tol: float = 1e-10):
    """CP by alternating least squares. seed None starts from the SVD of each unfolding, else from Gaussian noise.
    Returns weights (largest first), unit-norm factors [routes, frames, components], fit and iterations."""
    a, b, c = _start(tensor, rank, None if seed is None else np.random.default_rng(seed))
    norm = np.linalg.norm(tensor)
    fit, previous = 0.0, -np.inf
    for iteration in range(1, max_iter + 1):
        a = np.einsum("ijk,jr,kr->ir", tensor, b, c) @ np.linalg.pinv((b.T @ b) * (c.T @ c))
        b = np.einsum("ijk,ir,kr->jr", tensor, a, c) @ np.linalg.pinv((a.T @ a) * (c.T @ c))
        b /= np.maximum(np.linalg.norm(b, axis=0), 1e-300)
        c = np.einsum("ijk,ir,jr->kr", tensor, a, b) @ np.linalg.pinv((a.T @ a) * (b.T @ b))
        c /= np.maximum(np.linalg.norm(c, axis=0), 1e-300)
        weights = np.linalg.norm(a, axis=0)
        fit = 1.0 - np.linalg.norm(tensor - reconstruct(np.ones(rank), [a, b, c])) / norm
        if abs(fit - previous) < tol:
            break
        previous = fit
    order = np.argsort(-weights, kind="stable")
    factors = [a[:, order] / np.maximum(weights[order], 1e-300), b[:, order], c[:, order]]
    return weights[order], factors, float(fit), iteration


def factor_axes(loadings: np.ndarray, ids: list[str], name: str, threshold: float = 2.0, budget: int = BUDGET):
    """One axis per factor in weight order: routes beyond robust z `threshold` on the longer tail of the loading."""
    j69 = load("j69_ica")
    axes, seen = [], set()
    for r in range(loadings.shape[1]):
        group = frozenset(ids[i] for i in j69.tail_members(loadings[:, r], threshold))
        if len(group) >= 2 and group not in seen and len(axes) < budget:
            seen.add(group)
            axes.append({"name": f"{name} factor {r + 1}", "rollouts": sorted(group)})
    return axes


def largest_congruence(factors: list[np.ndarray]) -> float:
    """Largest |Tucker congruence| between two factors: product over modes of the cosines (factors are unit norm)."""
    product = np.prod([f.T @ f for f in factors], axis=0)
    np.fill_diagonal(product, 0.0)
    return float(np.abs(product).max())


def stability(sequences, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random ALS starts, and from random 80% subsamples of routes."""
    j71 = load("j71_motifs")
    tensor = route_tensor(sequences, settings["frames"], settings["scale"])
    starts, fits, subs = [], [], []
    for seed in range(1, seeds + 1):
        _, factors, fit, _ = cp_als(tensor, settings["rank"], seed)
        fits.append(round(fit, 4))
        starts.append(j71.best_match(axes, factor_axes(factors[0], ids, "start", settings["threshold"])))
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        _, factors, _, _ = cp_als(route_tensor([sequences[i] for i in keep], settings["frames"], settings["scale"]),
                                 settings["rank"])
        kept = [ids[i] for i in keep]
        subs.append(j71.best_match(axes, factor_axes(factors[0], kept, "sub", settings["threshold"]), set(kept)))
    return {"random_start_fits": fits, "random_start_per_axis_median": [round(float(v), 2) for v in np.median(starts, 0)],
            "random_start_median": round(float(np.median(starts)), 3),
            "subsample_per_axis_median": [round(float(v), 2) for v in np.median(subs, 0)],
            "subsample_median": round(float(np.median(subs)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--rank", type=int, default=10)
    parser.add_argument("--frames", type=int, default=20)
    parser.add_argument("--threshold", type=float, default=2.0)
    parser.add_argument("--scale", action="store_true", help="each component to unit RMS in the tensor (j75)")
    parser.add_argument("--name", default="j74-cp")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09, j71 = load("j09_hmm"), load("j71_motifs")
    with np.load(args.frames_npz) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    projected = j09.scale_and_project(raw)
    rows = np.flatnonzero(failing)
    sequences, failing_ids = [projected[i] for i in rows], [ids[i] for i in rows]
    weights, factors, fit, iterations = cp_als(route_tensor(sequences, args.frames, args.scale), args.rank)
    axes = factor_axes(factors[0], failing_ids, args.name, args.threshold)
    cache_ids, cache_failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames_npz, 32, 0)
    if cache_ids != ids:
        raise SystemExit("j74: frames.npz and the window cache list routes in a different order")
    from scipy.cluster.hierarchy import fcluster, linkage
    tree = linkage(points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:10]
    settings = {"rank": args.rank, "frames": args.frames, "threshold": args.threshold, "scale": args.scale}
    checks = {"fit": round(fit, 4), "iterations": iterations, "weights": [round(float(w), 2) for w in weights],
              "time_peak_frame": [int(np.argmax(np.abs(b))) for b in factors[1].T],
              "top_component": [int(np.argmax(np.abs(c))) for c in factors[2].T],
              "largest_congruence": round(largest_congruence(factors), 3),
              "factors_with_axis": len(axes)} | j71.comembership_checks(axes, ward, failing_ids, points) | stability(
        sequences, failing_ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
