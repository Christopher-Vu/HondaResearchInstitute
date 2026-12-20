#!/usr/bin/env python3
"""j42: change-point windows. Each route's window sits where its own activation stream shifts most (exploratory, H21b).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j42_changepoint.py FRAMES --output j42-source.json

m15 (m23's window source) averages a route's last 50 frames. Here the window is placed per route, label-free.
Every valid frame of `driving_queries` L8 is scaled by one root-mean-square and projected with unwhitened PCA 16
(j09's projection, as j16). A route's change point is the split t of its projected sequence y (T frames) that
maximises the mean-shift statistic t (T - t) / T * |mean(y[:t]) - mean(y[t:])|^2, with at least --min-seg frames on
each side (one step of binary segmentation). j44 (--detector local) instead takes the frame t where the mean of
the --min-seg frames from t differs most from the mean of the --min-seg frames before it (the sharpest local jump,
not the largest level shift). The window is --window frames centred on t, shifted to stay inside the
valid frames; j43 (--place after) takes the whole segment from t to the last frame instead. The route's feature is
the mean of its raw L8 frames in that window; then m03 as m15: standardise over all routes, PCA 32 fitted on all
routes, scores standardised, Ward on the failing routes at cuts 2/3/5 continued to 10 distinct axes
(cache_methods.axes_from, A2). Reads activations and the pass/fail flag only; ego_speed is not read.

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`): the mean-shift statistic equals the drop
in within-segment sum of squares from the split, the gain that ruptures' `Binseg` maximises with its `CostL2`
(checked to 1.7e-13 on a real route). Under no change its expected value is the same at every split, and its maximum
falls in the outer 20% of each side more often than a uniform split would (45.5% against 29.3%, T 50, 16 dimensions,
measured), so the weight t (T - t) / T does not favour middle splits.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

LAYER = 8


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_methods = _load("cache_methods")
j09 = _load("j09_hmm")


def mean_shift_split(y: np.ndarray, min_seg: int) -> int:
    """Split t (first frame of the second segment) maximising the multivariate mean-shift statistic."""
    T = len(y)
    if T < 2 * min_seg:
        return T // 2
    csum = np.cumsum(y, axis=0)
    t = np.arange(min_seg, T - min_seg + 1)
    before = csum[t - 1] / t[:, None]
    after = (csum[-1] - csum[t - 1]) / (T - t)[:, None]
    stat = t * (T - t) / T * np.sum((before - after) ** 2, axis=1)
    return int(t[np.argmax(stat)])


def local_jump(y: np.ndarray, half: int) -> int:
    """Frame t where the mean of the `half` frames from t differs most from the mean of the `half` frames before t."""
    T = len(y)
    if T < 2 * half:
        return T // 2
    csum = np.vstack([np.zeros((1, y.shape[1])), np.cumsum(y, axis=0)])
    t = np.arange(half, T - half + 1)
    before = (csum[t] - csum[t - half]) / half
    after = (csum[t + half] - csum[t]) / half
    return int(t[np.argmax(np.sum((after - before) ** 2, axis=1))])


def placed_window(t: int, T: int, width: int, place: str) -> tuple[int, int]:
    if place == "after":
        return t, T
    width = min(width, T)
    start = min(max(t - width // 2, 0), T - width)
    return start, start + width


def window_means(raw: list[np.ndarray], projected: list[np.ndarray], width: int, min_seg: int,
                 place: str = "centred", detector: str = "global") -> tuple[np.ndarray, list[int]]:
    find = mean_shift_split if detector == "global" else local_jump
    splits = [find(y, min_seg) for y in projected]
    means = []
    for x, t in zip(raw, splits):
        start, end = placed_window(t, len(x), width, place)
        means.append(x[start:end].mean(0))
    return np.stack(means), splits


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames", type=Path)
    parser.add_argument("--window", type=int, default=20)
    parser.add_argument("--place", choices=("centred", "after"), default="centred",
                        help="after (j43): the whole segment from the split to the last frame; --window is ignored")
    parser.add_argument("--detector", choices=("global", "local"), default="global",
                        help="local (j44): largest jump between the --min-seg frame means either side of a frame")
    parser.add_argument("--min-seg", type=int, default=5)
    parser.add_argument("--dims", type=int, default=32)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--name", default="j42-changepoint-w20")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.frames) as cache:
        ids = [str(v) for v in cache["route_id"].tolist()]
        failing = np.array([not json.loads(str(m))["success"] for m in cache["meta"]])
        position = [int(v) for v in cache["layers"]].index(LAYER)
        raw = j09.sequences_from_block(cache["frames"][:, position].astype(np.float64), cache["n_frames"])
    x, splits = window_means(raw, j09.scale_and_project(raw), args.window, args.min_seg, args.place,
                             args.detector)
    splits_from_end = [len(r) - t for r, t in zip(raw, splits)]
    z = cache_methods.embed("m03", cache_methods.standardise(x), failing, args.dims, 16, args.seed)
    axes = cache_methods.axes_from(cache_methods.standardise(z), failing, ids, args.name, seed=args.seed)[:10]
    out = {"method": args.name, "settings": vars(args) | {"frames": str(args.frames), "output": str(args.output)},
           "frames_from_split_to_end": dict(zip(ids, splits_from_end)), "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
