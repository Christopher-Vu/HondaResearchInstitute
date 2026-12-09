#!/usr/bin/env python3
"""j62: failing routes grouped by the truncated path signature of their frame trajectories (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j62_sig.py CACHE_W50 FRAMES --output j62-source.json

Each failing route is the sequence of its valid frames (the last W frames at most) in m15's PCA 32, exactly as j51,
j56 and j59 (j51_swd.m15_frame_clouds), cut to its first --dims whitened components. That sequence is read as a
piecewise linear path, with a time channel (0 to 1 over the route's frames) and a basepoint at the origin. Its
signature (Lyons 1998; Chevyrev and Kormilitzin 2016, arXiv:1603.03788) is the sequence of iterated integrals: level 1
is the total increment, level 2 holds products of increments in order, and its antisymmetric part is the signed area
swept between each pair of coordinates (the Levy area), so it changes when the frames are reordered. No signature
library is installed (iisignature, esig and signatory were checked on 2026-12-09), so levels 1 to 3 are computed here
by Chen's identity: the signature of a concatenation is the tensor product of the pieces' signatures, and one linear
piece with increment h has signature exp(h) = (h, h^2/2, h^3/6).

--log keeps the truncated log-signature (log in the tensor algebra) instead, which drops the parts of each level that
lower levels already fix. --lead-lag replaces the path by its lead-lag transform, whose level-2 areas between a
coordinate's lead and lag copies are half its quadratic variation. Each level is a block, centred and scaled to unit
total variance (j56's equal_blocks). --with-point puts m15's point (the route's PCA 32 score, m23's window input)
beside the signature, the two blocks at equal weight (equal_blocks), as j57 and j60 did. The distance is Euclidean, so
Ward linkage (m15's and m23's) is exact. Ward on the failing routes at k = 2, 3, 5, continued to 10 distinct axes
(cache_methods.axes_from_partitions, A2). Reads activations and the pass/fail flag only.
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

HERE = Path(__file__).parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def chen(a: tuple, b: tuple) -> tuple:
    """Levels 1 to 3 of the tensor product of two signatures (level 0 is 1 in both)."""
    a1, a2, a3 = a
    b1, b2, b3 = b
    return (a1 + b1, a2 + np.outer(a1, b1) + b2,
            a3 + np.einsum("ij,k->ijk", a2, b1) + np.einsum("i,jk->ijk", a1, b2) + b3)


def segment(h: np.ndarray) -> tuple:
    """Signature of one linear piece with increment h: exp(h) truncated at level 3."""
    return h, np.outer(h, h) / 2, np.einsum("i,j,k->ijk", h, h, h) / 6


def signature(path: np.ndarray) -> tuple:
    """Levels 1 to 3 of the signature of the piecewise linear path through the rows of `path`."""
    width = path.shape[1]
    out = (np.zeros(width), np.zeros((width, width)), np.zeros((width,) * 3))
    for h in np.diff(path, axis=0):
        out = chen(out, segment(h))
    return out


def log_signature(sig: tuple) -> tuple:
    """Truncated tensor logarithm, log(1 + x) = x - x^2/2 + x^3/3, at levels 1 to 3."""
    s1, s2, s3 = sig
    s11 = np.outer(s1, s1)
    return (s1, s2 - s11 / 2, s3 - (np.einsum("i,jk->ijk", s1, s2) + np.einsum("ij,k->ijk", s2, s1)) / 2
            + np.einsum("ij,k->ijk", s11, s1) / 3)


def lead_lag(path: np.ndarray) -> np.ndarray:
    """Lead-lag transform: (x_i, x_i), (x_{i+1}, x_i), (x_{i+1}, x_{i+1}), ... with lead coordinates first."""
    lead = np.repeat(path, 2, axis=0)[1:]
    lag = np.repeat(path, 2, axis=0)[:-1]
    return np.hstack([lead, lag])


def augment(sequence: np.ndarray, lead_lag_first: bool) -> np.ndarray:
    """The route's path: optionally lead-lag, then a time channel from 0 to 1, then a basepoint (the origin) first."""
    path = lead_lag(sequence) if lead_lag_first else sequence
    timed = np.column_stack([np.linspace(0.0, 1.0, len(path)), path])
    return np.vstack([np.zeros(timed.shape[1]), timed])


def features(sequences: list[np.ndarray], log: bool, lead_lag_first: bool) -> tuple[np.ndarray, list[np.ndarray]]:
    """Each level as an equal-weight block (j56's equal_blocks); also the raw levels."""
    sigs = [signature(augment(s, lead_lag_first)) for s in sequences]
    if log:
        sigs = [log_signature(s) for s in sigs]
    levels = [np.stack([s[i].ravel() for s in sigs]) for i in range(3)]
    return load("j56_dmd").equal_blocks(*levels), levels


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's input, fits the PCA)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame L8, last 50 frames)")
    parser.add_argument("--dims", type=int, default=6, help="leading components of m15's whitened PCA 32 kept")
    parser.add_argument("--log", action="store_true", help="truncated log-signature instead of the signature")
    parser.add_argument("--lead-lag", action="store_true", help="lead-lag transform before the time channel")
    parser.add_argument("--with-point", action="store_true", help="j64: m15's point beside the signature, equal weight")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j62-sig-ward")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids, failing, points, clouds = load("j59_topo").failing_clouds(args.cache, args.frames, 32, args.seed)
    sequences = [c[:, :args.dims] for c in clouds]
    feature, levels = features(sequences, args.log, args.lead_lag)
    signature_distances = pdist(feature)
    if args.with_point:
        feature = load("j56_dmd").equal_blocks(points, feature)
    tree = linkage(feature, method="ward")
    axes = load("cache_methods").axes_from_partitions(lambda k: fcluster(tree, t=k, criterion="maxclust"), failing,
                                                      ids, args.name)[:10]
    distances = pdist(feature)
    rng = np.random.default_rng(args.seed)
    shuffled, _ = features([s[rng.permutation(len(s))] for s in sequences], args.log, args.lead_lag)
    if args.with_point:
        shuffled = load("j56_dmd").equal_blocks(points, shuffled)
    width = levels[1].shape[1]
    level2 = levels[1].reshape(-1, int(round(width ** 0.5)), int(round(width ** 0.5)))
    area = (level2 - level2.transpose(0, 2, 1)) / 2
    centred = lambda x: ((x - x.mean(0)) ** 2).sum()
    rho = lambda other: round(float(spearmanr(distances, other)[0]), 4)
    diagnostics = {"spearman_with_mean_distance": rho(pdist(np.stack([c.mean(0) for c in clouds]))),
                   "spearman_with_point_distance": rho(pdist(points)),
                   "spearman_with_kept_dims_mean_distance": rho(pdist(np.stack([s.mean(0) for s in sequences]))),
                   "spearman_with_signature_distance": rho(signature_distances),
                   "spearman_with_shuffled_order": rho(pdist(shuffled)),
                   "spearman_per_level_with_mean_distance": [round(float(spearmanr(pdist(l), pdist(np.stack(
                       [c.mean(0) for c in clouds])))[0]), 4) for l in levels],
                   "level2_area_share_of_variance": round(float(centred(area.reshape(len(area), -1))
                                                                / centred(levels[1])), 4),
                   "median_distance": round(float(np.median(distances)), 4),
                   "median_frames": float(np.median([len(s) for s in sequences]))}
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": diagnostics, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": diagnostics, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
