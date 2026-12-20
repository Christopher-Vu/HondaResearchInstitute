#!/usr/bin/env python3
"""j71: failing routes grouped by short stretches of frames that recur across them (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j71_motifs.py CACHE_W50 FRAMES --output j71-source.json

Every earlier family summarises a route as one point or compares whole trajectories. A failure mode can instead show as
a brief moment shared by the routes it affects. This looks for such moments (motifs).

Each route is the sequence of its valid frames of `driving_queries` L8 (frames.npz), scaled by one root-mean-square and
projected with unwhitened PCA 16 fitted on every valid frame of every route (j09.scale_and_project, as j16 and j42).
Each route is cut into windows of `length` frames, `stride` apart, the last ending at the last valid frame. Each window
is z-normalised: every dimension minus its mean over the window, then the whole window divided by its root-mean-square,
one scale for all dimensions, so quiet dimensions are not blown up to the size of the main ones (j45-j46).

For a failing route's window w, a route's distance to w is the Euclidean distance from w to that route's nearest window.
d_fail(w) is the k-th smallest of these over the other failing routes; d_pass(w) is the k-th smallest over the passing
routes. The radius r is the median of d_fail over all failing windows. A window's axis is its own route plus every
other failing route within r of it. Windows are ranked by a score, highest first:
  contrast:   d_pass / d_fail (recurs among failing routes more than among passing routes; uses pass/fail)
  recurrence: 1 / d_fail (recurs among failing routes; passing routes are not read)
A window becomes a motif unless it lies within r of a kept motif window (the same motif), its axis has fewer than 2
routes, or its axis has Jaccard 0.8 or more with a kept axis (pool_axes.py's rule). The first 10 motifs are the axes.
With --exclusion (j72), a window that overlaps a kept motif window in time on the same route is also skipped (the
idea of the trivial-match exclusion zone of matrix-profile motif search, Patel et al. 2002, Yeh et al. 2016; here
the zone is a whole window either side, wider than STUMPY's default of a quarter window, and only the kept window's
own route is excluded, not its matches; cite audit r27, 2026-12-20).

Diagnostics: window counts, the radius, motif count without the cap of 10, axis sizes, routes in no axis and in two or
more, where each motif sits (frames from its end to the route's last frame), stability of the axes against stride 1
and against random 80% subsamples of the routes (best-match Jaccard), and j65's co-membership checks (Spearman of
co-membership distance with the distance between m15's route points; above 0.9 means it collapses to m15).
Reads activations and pass/fail only.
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
LAYER = 8
BUDGET = 10


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def window_starts(n: int, length: int, stride: int) -> list[int]:
    """Start frames of the windows, the last ending at frame n; earliest first."""
    return list(range(n - length, -1, -stride))[::-1] if n >= length else []


def znorm(window: np.ndarray) -> np.ndarray:
    centred = window - window.mean(0)
    rms = np.sqrt(np.mean(centred * centred))
    return centred / rms if rms > 0 else centred


def cut_windows(sequences: list[np.ndarray], length: int, stride: int):
    """Flattened z-normalised windows, each window's route, and its frames from its end to the route's last frame."""
    rows, owner, from_end = [], [], []
    for r, seq in enumerate(sequences):
        for s in window_starts(len(seq), length, stride):
            rows.append(znorm(seq[s:s + length]).ravel())
            owner.append(r)
            from_end.append(len(seq) - (s + length))
    return np.array(rows), np.array(owner), np.array(from_end)


def route_distances(windows: np.ndarray, owner: np.ndarray, n_routes: int, rows: np.ndarray) -> np.ndarray:
    """(len(rows), n_routes): distance from each of `rows` windows to each route's nearest window; own route is inf."""
    sq = (windows * windows).sum(1)
    out = np.full((len(rows), n_routes), np.inf)
    order = np.argsort(owner, kind="stable")
    starts = np.searchsorted(owner[order], np.arange(n_routes))
    present = np.isin(np.arange(n_routes), owner)
    for lo in range(0, len(rows), 1024):
        chunk = rows[lo:lo + 1024]
        d2 = sq[chunk, None] + sq[None, order] - 2.0 * windows[chunk] @ windows[order].T
        mins = np.minimum.reduceat(np.sqrt(np.maximum(d2, 0.0)), starts[present], axis=1)
        out[lo:lo + 1024, np.flatnonzero(present)] = mins
        out[np.arange(lo, lo + len(chunk)), owner[chunk]] = np.inf
    return out


def kth(values: np.ndarray, k: int) -> np.ndarray:
    return np.partition(values, k - 1, axis=1)[:, k - 1]


def motif_axes(sequences: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, length: int = 10,
               stride: int = 2, k: int = 3, score: str = "contrast", radius_quantile: float = 0.5,
               exclusion: bool = False, budget: int | None = BUDGET):
    """Motif axes (failing route ids) and the per-motif and global numbers behind them."""
    windows, owner, from_end = cut_windows(sequences, length, stride)
    fail_rows = np.flatnonzero(failing[owner])
    to_routes = route_distances(windows, owner, len(sequences), fail_rows)
    fail_routes, pass_routes = np.flatnonzero(failing), np.flatnonzero(~failing)
    d_fail, d_pass = kth(to_routes[:, fail_routes], k), kth(to_routes[:, pass_routes], k)
    radius = float(np.quantile(d_fail, radius_quantile))
    rank = d_pass / d_fail if score == "contrast" else 1.0 / d_fail
    sub = windows[fail_rows]
    kept, axes = [], []
    for i in np.argsort(-rank, kind="stable"):
        group = {owner[fail_rows[i]]} | set(fail_routes[to_routes[i, fail_routes] <= radius])
        if len(group) < 2 or any(np.linalg.norm(sub[i] - sub[j]) <= radius for j in kept):
            continue
        if exclusion and any(owner[fail_rows[i]] == owner[fail_rows[j]] and
                             abs(int(from_end[fail_rows[i]]) - int(from_end[fail_rows[j]])) < length for j in kept):
            continue
        if any(len(group & a) / len(group | a) >= 0.8 for a in axes):
            continue
        kept.append(i)
        axes.append(group)
        if budget is not None and len(axes) == budget:
            break
    out = [{"name": f"{name} motif {n + 1} route {ids[owner[fail_rows[i]]]} frames-from-end {from_end[fail_rows[i]]}"
                    f" score {rank[i]:.3f}", "rollouts": sorted(ids[r] for r in g)} for n, (i, g) in enumerate(zip(kept, axes))]
    info = {"windows_failing": int(len(fail_rows)), "windows_passing": int(len(windows) - len(fail_rows)),
            "radius": round(radius, 4), "median_d_fail": round(float(np.median(d_fail)), 4),
            "median_d_pass": round(float(np.median(d_pass)), 4),
            "motif_d_fail": [round(float(d_fail[i]), 3) for i in kept],
            "motif_d_pass": [round(float(d_pass[i]), 3) for i in kept],
            "motif_frames_from_end": [int(from_end[fail_rows[i]]) for i in kept]}
    return out, info


def best_match(axes: list[dict], others: list[dict], within: set[str] | None = None) -> list[float]:
    """Best Jaccard of each axis to `others`, both restricted to `within` when given."""
    cut = lambda a: [set(x["rollouts"]) & within if within is not None else set(x["rollouts"]) for x in a]
    mine, theirs = cut(axes), cut(others)
    return [max((len(x & y) / len(x | y) for y in theirs if x | y), default=0.0) for x in mine]


def stability(sequences, failing, ids, axes, settings: dict, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to the axes from stride 1, and from random 80% subsamples of the routes."""
    stride1, _ = motif_axes(sequences, failing, ids, "s1", **(settings | {"stride": 1}))
    sub = []
    for seed in range(1, seeds + 1):
        keep = np.sort(np.random.default_rng(seed).choice(len(ids), int(0.8 * len(ids)), replace=False))
        again, _ = motif_axes([sequences[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", **settings)
        sub.append(best_match(axes, again, {ids[i] for i in keep}))
    vs_stride1 = best_match(axes, stride1)
    return {"stride1_per_axis": [round(v, 2) for v in vs_stride1], "stride1_median": round(float(np.median(vs_stride1)), 3),
            "subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def comembership_checks(axes: list[dict], ward: list[dict], ids: list[str], points: np.ndarray) -> dict:
    j65 = load("j65_bicluster")
    rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
    own, yardstick, mean_distance = (j65.comembership_distance(axes, ids), j65.comembership_distance(ward, ids),
                                     pdist(points))
    member = j65.membership(axes, ids).sum(1)
    pairs = pdist((member > 0)[:, None].astype(float), lambda a, b: a[0] * b[0]) > 0  # both routes in some axis
    return {"axis_sizes": [len(a["rollouts"]) for a in axes], "routes_in_no_axis": int((member == 0).sum()),
            "routes_in_two_or_more": int((member >= 2).sum()),
            "spearman_comembership_with_mean_distance": rho(own, mean_distance),
            "spearman_comembership_with_mean_distance_covered_pairs": rho(own[pairs], mean_distance[pairs]),
            "ward_yardstick_spearman_comembership_with_mean_distance": rho(yardstick, mean_distance),
            "spearman_comembership_with_ward_comembership": rho(own, yardstick)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the co-membership check)")
    parser.add_argument("frames", type=Path)
    parser.add_argument("--length", type=int, default=10)
    parser.add_argument("--stride", type=int, default=2)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--score", choices=("contrast", "recurrence"), default="contrast")
    parser.add_argument("--radius-quantile", type=float, default=0.5)
    parser.add_argument("--exclusion", action="store_true", help="skip windows overlapping a kept motif in time (j72)")
    parser.add_argument("--name", default="j71-motifs")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j09 = load("j09_hmm")
    with np.load(args.frames) as f:
        ids = [str(v) for v in f["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
        raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                       f["n_frames"])
    sequences = j09.scale_and_project(raw)
    settings = {"length": args.length, "stride": args.stride, "k": args.k, "score": args.score,
                "radius_quantile": args.radius_quantile, "exclusion": args.exclusion}
    axes, info = motif_axes(sequences, failing, ids, args.name, **settings)
    _, uncapped = motif_axes(sequences, failing, ids, "all", **settings, budget=None)
    cache_ids, cache_failing, points, _ = load("j59_topo").failing_clouds(args.cache, args.frames, 32, 0)
    if cache_ids != ids:
        raise SystemExit("j71: frames.npz and the window cache list routes in a different order")
    failing_ids = [ids[i] for i in np.flatnonzero(failing)]
    tree = linkage(points, method="ward")
    ward = load("cache_methods").axes_from_partitions(lambda n: fcluster(tree, t=n, criterion="maxclust"),
                                                      cache_failing, ids, "ward")[:10]
    checks = info | {"motif_count_uncapped": len(uncapped["motif_d_fail"])} | comembership_checks(
        axes, ward, failing_ids, points) | stability(sequences, failing, ids, axes, settings)
    out = {"method": args.name, "settings": vars(args) | {"cache": str(args.cache), "frames": str(args.frames),
                                                          "output": str(args.output)},
           "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
