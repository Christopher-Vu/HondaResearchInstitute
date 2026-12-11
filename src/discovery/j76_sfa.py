#!/usr/bin/env python3
"""j76: failing routes grouped on their slow features (slow feature analysis, SFA) at the end of the run-up.

    PYTHONPATH=src python src/discovery/j76_sfa.py CACHE_W50 FRAMES --output j76-source.json

No earlier family looks for the directions in activation space that change most slowly from frame to frame. Linear
SFA finds them: whiten the frames, then take the eigenvectors of the covariance of consecutive-frame differences with
the smallest eigenvalues. A slow feature has unit variance over all frames but small frame-to-frame change, so a
route's level on it is a state the route holds, not fast noise.

Each route is its valid `driving_queries` L8 frames (frames.npz), one RMS scale and unwhitened PCA 16 fitted on every
valid frame of every route (j09.scale_and_project, as j16, j42, j71 and j74). Whitening and SFA are fitted on every
valid frame of all routes (label-free). A failing route's summary is its mean on the `features` slowest features over
its last `late` valid frames (`--summary drift` instead: last frame minus first). The failing routes' summaries are
grouped by Ward with m15's cut schedule (cache_methods.axes_from_partitions: cuts 2, 3, 5, then more until 10 axes).
Reads activations and pass/fail only.

Diagnostics: the slowness (eigenvalue of the difference covariance, per unit variance) of all features, the PCA
component that carries most of each slow feature, the Spearman of each slow feature with frames-before-the-end over
all frames (a slow feature that only tracks the clock), axis sizes, stability over 5 random 80% subsamples of all
routes (SFA refitted, PCA kept; best-match Jaccard on the kept failing routes), and j65's co-membership checks
against m15's points beside Ward's yardstick (above 0.9 means it collapses to m15).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import spearmanr

EXPERIMENTS = Path(__file__).resolve().parents[2] / "docs/research/experiments/f2d-dev-simlingo"
LAYER = 8
BUDGET = 10


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, EXPERIMENTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fit_sfa(sequences: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Linear SFA over every frame of every sequence. Returns the frame mean, the projection (dims, dims) whose columns
    are the features slowest first, and each feature's slowness (mean squared frame difference, unit variance)."""
    frames = np.concatenate(sequences)
    mean = frames.mean(0)
    values, vectors = np.linalg.eigh(np.cov(frames - mean, rowvar=False))
    if values.min() <= 1e-12 * values.max():
        raise SystemExit("j76: frame covariance is singular, cannot whiten")
    whiten = vectors / np.sqrt(values)
    steps = np.concatenate([np.diff(s @ whiten, axis=0) for s in sequences if len(s) > 1])
    slowness, rotation = np.linalg.eigh(steps.T @ steps / len(steps))
    return mean, whiten @ rotation, slowness


def summaries(sequences: list[np.ndarray], mean: np.ndarray, projection: np.ndarray, features: int, late: int,
              summary: str = "late") -> np.ndarray:
    """(routes, features): mean over the last `late` frames, or last minus first frame ("drift")."""
    slow = [(s - mean) @ projection[:, :features] for s in sequences]
    if summary == "drift":
        return np.stack([f[-1] - f[0] for f in slow])
    return np.stack([f[-late:].mean(0) for f in slow])


def ward_axes(points: np.ndarray, ids: list[str], name: str) -> list[dict]:
    """Ward on the failing routes' points, m15's cut schedule, up to 10 distinct axes."""
    tree = linkage(points, method="ward")
    return load("cache_methods").axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"),
                                                      np.ones(len(ids), bool), ids, name, budget=BUDGET)[:BUDGET]


def sfa_axes(sequences, failing: np.ndarray, ids: list[str], name: str, features: int, late: int, summary: str):
    mean, projection, slowness = fit_sfa(sequences)
    rows = np.flatnonzero(failing)
    points = summaries([sequences[i] for i in rows], mean, projection, features, late, summary)
    return ward_axes(points, [ids[i] for i in rows], name), projection, slowness


def clock_spearman(sequences: list[np.ndarray], projection: np.ndarray, features: int) -> list[float]:
    """Spearman of each slow feature with frames-before-the-end, over every frame (sign shows the direction)."""
    slow = np.concatenate([s @ projection[:, :features] for s in sequences])
    before_end = np.concatenate([np.arange(len(s))[::-1] for s in sequences])
    return [round(float(spearmanr(slow[:, k], before_end)[0]), 3) for k in range(features)]


def stability(sequences, failing, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of all routes, on the kept failing routes."""
    j71 = load("j71_motifs")
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        again, _, _ = sfa_axes([sequences[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", **settings)
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames_npz", type=Path)
    parser.add_argument("--features", type=int, default=5)
    parser.add_argument("--late", type=int, default=10)
    parser.add_argument("--summary", choices=("late", "drift"), default="late")
    parser.add_argument("--name", default="j76-sfa")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09, j71 = load("j09_hmm"), load("j71_motifs")
    with np.load(args.frames_npz) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    sequences = j09.scale_and_project(raw)
    settings = {"features": args.features, "late": args.late, "summary": args.summary}
    axes, projection, slowness = sfa_axes(sequences, failing, ids, args.name, **settings)
    cache_ids, cache_failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames_npz, 32, 0)
    if cache_ids != ids:
        raise SystemExit("j76: frames.npz and the window cache list routes in a different order")
    tree = linkage(points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:BUDGET]
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    unwhitened = np.abs(np.linalg.pinv(projection).T[:, :args.features])  # each feature's direction in PCA scores
    checks = {"slowness_all": [round(float(v), 4) for v in slowness],
              "top_pca_component": [int(np.argmax(unwhitened[:, k])) for k in range(args.features)],
              "spearman_with_frames_before_end": clock_spearman(sequences, projection, args.features),
              "axes": len(axes)} | j71.comembership_checks(axes, ward, failing_ids, points) | stability(
        sequences, failing, ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames_npz": str(args.frames_npz),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
