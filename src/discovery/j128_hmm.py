#!/usr/bin/env python3
"""j128: j09's hidden Markov model (HMM) state occupancy as m23's source.

    PYTHONPATH=src python src/discovery/j128_hmm.py CACHE_W50 FRAMES --m15 m15-source.json --m23 m23.json \
        --b3 b3_behaviour.json --output j128-source.json

j09 (2026-11-16) already fits one diagonal-Gaussian HMM to the frame sequences of all routes and groups the failing
routes by Ward on the Hellinger map of their state occupancy and normalised transition counts. On H21b it was scored
only alone, in its own order. j128 keeps j09's source exactly and changes one thing: the source is cut on m15's
schedule and pooled source first with whole-route L8 (by pool_axes.py), so it is m23 with one change, its source.

Source, as j09_hmm.py: every valid frame of every route (frames.npz `frames[:, layers.index(8), 50 - n_frames:]`, the
last 21 to 50 frames of `driving_queries` L8), one root-mean-square scale and unwhitened PCA 16 fitted on all 29,279
frames; one HMM (k-means init, seed 0, 30 Baum-Welch steps, variance floor) with S by BIC from {4, 6, 8}, fitted on
all 593 routes' sequences. A failing route's point is the square root of [mean posterior occupancy over its valid
frames, its expected transition counts divided by their sum]. Ward on the 174 failing points, cut 2, 3, 5, then more
until 10 distinct axes (cache_methods.axes_from_partitions). Reads activations and pass/fail only. j129 (`--last 20`)
changes one thing: the posteriors, still computed on the whole sequence, are read over the last 20 frames only.

Gates (the script stops otherwise): frames.npz and cache-w50.npz agree on routes, outcomes and site; Ward on m15's
points (cache-w50.npz `driving_queries[:, 1, 8]`, the 50-frame window mean, by m15's code path) reproduces
m15-source.json.

Label-free diagnostics: BIC and log-likelihood per frame at each S; state shares and expected dwell; group sizes and
groups of 1 or 2 routes at cuts 2 to 12; the Spearman of the Hellinger distance between failing routes with the
distance between their m15 points; stability over 5 random 80% subsamples of the failing routes (all passing routes
kept, HMM refitted); best-match Jaccard both ways to m15's axes; co-membership Spearman with m15's (beside Ward's
yardstick), m23's and B3-behaviour's axes; and, report only, the source at fixed S = 4, 6, 10, 12.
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

SENSITIVITY_STATES = (4, 6, 10, 12)


def route_sequences(cache_path: Path, frames_path: Path) -> tuple[list[str], np.ndarray, list[np.ndarray]]:
    """Route ids, the failing mask and every route's valid L8 frames in j09's projection."""
    j09 = load("j09_hmm")
    with np.load(cache_path) as cache:
        ids, meta = cache["route_id"].tolist(), cache["meta"].tolist()
    with np.load(frames_path) as f:
        if f["route_id"].tolist() != ids or f["meta"].tolist() != meta or str(f["site"]) != "driving_queries":
            raise SystemExit("j128: frames.npz and the window cache disagree on routes, outcomes or site")
        block = f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64)
        raw = j09.sequences_from_block(block, f["n_frames"])
    failing = np.array([not json.loads(m)["success"] for m in meta])
    return ids, failing, j09.scale_and_project(raw)


def failing_points(sequences: list[np.ndarray], failing: np.ndarray, model: dict, last: int = 0) -> np.ndarray:
    """j09's Hellinger point of each failing route. With `last`, the posteriors (still from the whole sequence) are
    read over the route's last `last` frames and the `last` - 1 transitions between them."""
    j09 = load("j09_hmm")
    if not last:
        return j09.embed_failing(sequences, failing, model)[failing]
    points = []
    for i in np.flatnonzero(failing):
        _, gamma, xi = j09.forward_backward(sequences[i], model["startprob"], model["transmat"], model["means"],
                                            model["variances"])
        points.append(j09.hellinger_feature(gamma[-last:], xi[max(len(xi) - last + 1, 0):]))
    return np.stack(points)


def hmm_source(sequences: list[np.ndarray], failing: np.ndarray, ids: list[str], name: str, states: int | None = None,
               last: int = 0):
    """One HMM on every route's sequence (S by j09's BIC when `states` is None), then Ward on the failing routes'
    Hellinger occupancy-and-transition points. Returns axes, the failing points, the model and the BIC per S."""
    j09 = load("j09_hmm")
    if states is None:
        _, bics, _, model = j09.select_model(sequences)
    else:
        model, bics = j09.fit_hmm(sequences, states), {}
    points = failing_points(sequences, failing, model, last)
    return ward_axes(points, [ids[i] for i in np.flatnonzero(failing)], name), points, model, bics


def model_summary(model: dict, sequences: list[np.ndarray], bics: dict) -> dict:
    """Label-free: log-likelihood per frame, BIC per S, each state's share of all frames and expected dwell."""
    j09, frames = load("j09_hmm"), sum(len(s) for s in sequences)
    shares = np.zeros(len(model["startprob"]))
    for obs in j09._batches(sequences):
        shares += j09._fb_batch(obs, model["startprob"], model["transmat"], model["means"],
                                model["variances"])[1].sum((0, 1))
    return {"states": len(shares), "frames": frames, "loglik_per_frame": round(model["loglik"] / frames, 4),
            "bic": {str(s): round(b, 1) for s, b in bics.items()},
            "state_share": [round(float(v), 3) for v in shares / frames],
            "expected_dwell_frames": [round(float(1 / (1 - a)), 1) for a in np.diag(model["transmat"])]}


def cut_summary(points: np.ndarray, cuts=range(2, 13)) -> list[dict]:
    tree = linkage(points, method="ward")
    out = []
    for k in cuts:
        sizes = sorted(np.bincount(fcluster(tree, t=k, criterion="maxclust"))[1:].tolist(), reverse=True)
        out.append({"k": k, "sizes": sizes, "groups_of_1_or_2": sum(s <= 2 for s in sizes)})
    return out


def stability(sequences, failing, ids, axes, last: int = 0, seeds: int = 5) -> dict:
    """Best-match Jaccard of the axes to those from random 80% subsamples of the failing routes (passing routes kept,
    HMM refitted with S by BIC), on the kept failing routes."""
    j71, rows = load("j71_motifs"), np.flatnonzero(failing)
    sub = []
    for seed in range(1, seeds + 1):
        drop = set(np.random.default_rng(seed).choice(rows, len(rows) - int(0.8 * len(rows)), replace=False).tolist())
        keep = [i for i in range(len(ids)) if i not in drop]
        again = hmm_source([sequences[i] for i in keep], failing[keep], [ids[i] for i in keep], "sub", last=last)[0]
        sub.append(j71.best_match(axes, again, {ids[i] for i in keep if failing[i]}))
    return {"subsample_per_axis_median": [round(float(v), 2) for v in np.median(sub, axis=0)],
            "subsample_median": round(float(np.median(sub)), 3)}


def comembership_with(axes: list[dict], others: list[dict], ids: list[str]) -> float:
    j65 = load("j65_bicluster")
    return round(float(spearmanr(j65.comembership_distance(axes, ids), j65.comembership_distance(others, ids))[0]), 4)


def state_sensitivity(sequences, failing, ids, axes, ward, last: int = 0, states=SENSITIVITY_STATES) -> list[dict]:
    """Report only: the source at fixed S, against the chosen axes and m15's axes."""
    j71, out = load("j71_motifs"), []
    for s in states:
        other, _, model, _ = hmm_source(sequences, failing, ids, f"S{s}", s, last)
        out.append({"S": s, "loglik_per_frame": round(model["loglik"] / sum(len(q) for q in sequences), 4),
                    "axis_sizes": [len(a["rollouts"]) for a in other],
                    "chosen_axes_best_match_here": [round(v, 2) for v in j71.best_match(axes, other)],
                    "m15_best_match_here": [round(v, 2) for v in j71.best_match(ward, other)]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cache", type=Path, help="cache-w50.npz (m15's points, for the gates and co-membership)")
    parser.add_argument("frames", type=Path, help="frames.npz (per-frame layers 5, 8, 10, 20, last 50 frames)")
    parser.add_argument("--m15", type=Path, required=True, help="m15-source.json, which Ward on the points must reproduce")
    parser.add_argument("--m23", type=Path, required=True)
    parser.add_argument("--b3", type=Path, required=True, help="b3_behaviour.json, for the co-membership check")
    parser.add_argument("--last", type=int, default=0, help="read each failing route over its last N frames (0: all)")
    parser.add_argument("--name", default="j128-hmm")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cm, j71 = load("cache_methods"), load("j71_motifs")
    ids, failing, points = m15_points(args.cache)
    _, _, sequences = route_sequences(args.cache, args.frames)  # stops unless both files agree
    ward = cm.axes_from(points, failing, ids, "ward")[:BUDGET]
    if [set(a["rollouts"]) for a in ward] != [set(a["rollouts"]) for a in json.loads(args.m15.read_text())["axes"]]:
        raise SystemExit("j128: Ward on these points does not reproduce m15-source.json")
    failing_points, failing_ids = failing_only(points, failing, ids)
    axes, hellinger, model, bics = hmm_source(sequences, failing, ids, args.name, last=args.last)
    states = len(model["startprob"])
    dominant = lambda pts: np.argmax(pts[:, :states], axis=1)
    rivals = {name: json.loads(path.read_text())["axes"] for name, path in (("m23", args.m23), ("b3", args.b3))}
    checks = {"ward_reproduces_m15_source": True} | model_summary(model, sequences, bics) | {
        "failing_frames": int(sum(len(sequences[i]) for i in np.flatnonzero(failing))),
        "share_failing_dominant_state_differs_from_all_frames": round(float(np.mean(
            dominant(hellinger) != dominant(failing_points(sequences, failing, model)))), 3),
        "spearman_hellinger_with_m15_distance": round(float(spearmanr(pdist(hellinger), pdist(failing_points))[0]), 4),
        "cuts": cut_summary(hellinger), "axes": len(axes),
        "best_match_to_m15": [round(v, 2) for v in j71.best_match(axes, ward)],
        "m15_best_match_in_source": [round(v, 2) for v in j71.best_match(ward, axes)],
        "m15_axis_sizes": [len(a["rollouts"]) for a in ward]} | j71.comembership_checks(
        axes, ward, failing_ids, failing_points) | {
        f"spearman_comembership_with_{name}_comembership": comembership_with(axes, other, failing_ids)
        for name, other in rivals.items()} | stability(sequences, failing, ids, axes, args.last) | {
        "states_sensitivity_report_only": state_sensitivity(sequences, failing, ids, axes, ward, args.last)}
    out = {"method": args.name, "settings": vars(args) | {
        "cache": str(args.cache), "frames": str(args.frames), "m15": str(args.m15), "m23": str(args.m23),
        "b3": str(args.b3), "output": str(args.output), "S": checks["states"],
        "cache_keys": "cache-w50.npz route_id, meta (success), driving_queries[:, 1 (window), 8]; frames.npz route_id, "
                      "meta, site, layers, n_frames, frames[:, layers.index(8), 50 - n_frames:]"},
        "diagnostics": checks, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "diagnostics": checks}))


if __name__ == "__main__":
    main()
