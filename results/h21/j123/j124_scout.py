"""Label-free scout after j123's score: is the codebook size a reason for a second try?

    PYTHONPATH=src python results/h21/j123/j124_scout.py CACHE_W50 FRAMES

j123 measures each route as a distribution over 128 codewords, estimated from 21 to 50 frames (median 9 distinct
codewords per route), so sampling noise may set much of its grouping (80% subsample stability 0.51). Reads activations
and pass/fail only. For codebook sizes 16, 32, 64 and 128 it prints:
(1) split-half noise: each failing route's frames at even and at odd positions give two distributions; the median
    Jensen-Shannon divergence (bits, equal weights) between a route's own halves over the median between one route's
    even half and another route's odd half (lower = more of the between-route difference is signal), and the share of
    routes whose odd half is nearest its own even half;
(2) codebook-seed stability: median best-match Jaccard of the seed-0 axes in the axes from codebook seeds 1 and 2;
(3) subsample stability: j123's 80% subsample check (5 subsamples, codebook refitted) at that size.
Rule, fixed before this ran: j124 changes only the codebook size, to the size among 16, 32 and 64 with the highest
grouping stability (mean of 2 and 3), if that beats 128's by at least 0.10 and its split-half ratio is below 128's.
Otherwise the label-free output points to no codebook size and, as frames.npz holds only driving_queries, to no
second site either, so the family stops after j123.
"""
import json
import sys
from pathlib import Path

import numpy as np

from discovery import j123_aib as a
from discovery.j76_sfa import load

SIZES = (16, 32, 64, 128)


def split_half(codes: list[np.ndarray], rows: np.ndarray, size: int) -> dict:
    halves = [np.stack([np.bincount(codes[i][h::2], minlength=size) for i in rows]) for h in (0, 1)]
    even, odd = (c / c.sum(1, keepdims=True) for c in halves)
    js = np.stack([a.merge_cost(0.5, e, np.full(len(odd), 0.5), odd) for e in even])  # js[i, j]: even i, odd j
    within, between = np.diag(js), js[~np.eye(len(rows), dtype=bool)]
    return {"split_half_ratio": round(float(np.median(within) / np.median(between)), 3),
            "own_half_nearest": round(float((js.argmin(0) == np.arange(len(rows))).mean()), 3)}


def main() -> None:
    cache, frames = map(Path, sys.argv[1:3])
    ids, failing, _, clouds = a.route_clouds(cache, frames)
    rows, best = np.flatnonzero(failing), load("j71_motifs").best_match
    out = {}
    for size in SIZES:
        (axes, *_), _, codes = a.source(clouds, failing, ids, f"size{size}", size, seed=0)
        seeds = [float(np.median(best(axes, a.source(clouds, failing, ids, "s", size, seed=s)[0][0]))) for s in (1, 2)]
        sub = a.stability(clouds, failing, ids, axes, size)["subsample_median"]
        out[size] = split_half(codes, rows, size) | {"codebook_seed_median": round(float(np.mean(seeds)), 3),
                                                     "subsample_median": sub,
                                                     "grouping_stability": round((float(np.mean(seeds)) + sub) / 2, 3)}
        print(size, json.dumps(out[size]), flush=True)
    base = out[128]
    fits = {s: v for s, v in out.items() if s != 128 and v["grouping_stability"] >= base["grouping_stability"] + 0.10
            and v["split_half_ratio"] < base["split_half_ratio"]}
    pick = max(fits, key=lambda s: (fits[s]["grouping_stability"], s)) if fits else None
    print("rule:", f"j124 uses codebook size {pick}" if pick else "no codebook size indicated; the family stops after j123")


if __name__ == "__main__":
    main()
