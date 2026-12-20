#!/usr/bin/env python3
"""j36: a mixture of pass/fail experts (exploratory, H21b; family B, supervision by outcome).

    PYTHONPATH=src python docs/research/experiments/f2d-dev-simlingo/j36_experts.py FRAMES CACHE --output j36.json

j26 and j27 found that one pass/fail probe's signal is shared across failure types. Here each failing group gets its
own linear pass/fail boundary, and a failing route belongs to the boundary that separates it best from passing
routes on held-out folds (EM-style hard-assignment rounds over logistic experts, cross-fitted; not an EM, since no
objective is guaranteed to rise from round to round).

Input: j26's, unchanged: `frames.npz` L8, mean over each route's valid window frames, standardised, PCA 32 on all
routes, then the directions that predict window position within either outcome removed (j26.position_directions).
For K experts: 11 starts, Ward's K clusters of the failing routes and 10 random labellings (seed 0). Each round, in each of 5 contiguous folds over the
failing rows (salted order), expert k is a balanced L2 logistic regression (C 1) of every passing route against the
training-fold failing routes assigned to k; a held-out failing route's score under k is its decision value minus the
mean over passing routes, divided by their SD. Each failing route moves to its highest-scoring expert. Rounds stop
when no route moves (cap 30). The start whose final fit has the highest mean held-out best score is kept. An expert left with fewer than 2 training routes in a fold scores -inf there.
Axes: K = 2, 3, 5, then 6, 7, ... until 10 distinct groups; within K, largest first (axes_from's order).
Label-free: reads activations, the pass/fail flag and the failure step (to place the window, as j26).

Audit note (2026-12-20, `results/h21/cite-audit-neurips-20261220-r30.md`; code and scores unchanged): on H21b the
rounds converged from 5 of 11 starts at K 2, 1 of 11 at K 3 and 0 of 11 at K 5, and every kept fit is a start that
did not converge. Those starts end in a two-state cycle (34, 12 and 21 failing routes swap back and forth each round
in the kept fits), so the cap's parity picks which state is returned: with a 31-round cap the kept partitions agree
with the scored ones at adjusted Rand 0.37 / 0.81 / 0.24 (measured). The mean held-out best score fell in 13 to 17
of the 30 rounds of the kept fits. The step that moves each route to its best expert follows the classification EM
of Celeux and Govaert (1992) only in form; mixtures of experts with a gate are Jacobs et al. (1991). Neither is cited
as the source of this procedure.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold

FOLDS = 5
ROUNDS = 30
RESTARTS = 10
CUTS = (2, 3, 5)
BUDGET = 10


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def expert_scores(x: np.ndarray, failing: np.ndarray, labels: np.ndarray, k_values: np.ndarray) -> np.ndarray:
    """(failing routes, experts) held-out calibrated scores."""
    passing = x[~failing]
    fail_x = x[failing]
    scores = np.full((len(fail_x), len(k_values)), -np.inf)
    for train, test in KFold(FOLDS).split(fail_x):
        for j, k in enumerate(k_values):
            members = train[labels[train] == k]
            if len(members) < 2:
                continue
            xs = np.vstack([passing, fail_x[members]])
            ys = np.r_[np.zeros(len(passing)), np.ones(len(members))]
            model = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000).fit(xs, ys)
            base = model.decision_function(passing)
            scores[test, j] = (model.decision_function(fail_x[test]) - base.mean()) / max(base.std(), 1e-9)
    return scores


def run_em(x: np.ndarray, failing: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, int, float]:
    """Hard-assignment rounds from `labels`; returns the labels, rounds used and the mean held-out best score."""
    for round_ in range(ROUNDS + 1):
        k_values = np.unique(labels)
        scores = expert_scores(x, failing, labels, k_values)
        moved = k_values[scores.argmax(1)]
        if np.array_equal(moved, labels) or round_ == ROUNDS:
            return labels, round_, float(scores.max(1).mean())
        labels = moved
    raise AssertionError("unreachable")


def fit_experts(x: np.ndarray, failing: np.ndarray, k: int, restarts: int = RESTARTS, seed: int = 0) -> dict:
    """Ward's K clusters plus `restarts` random labellings as starts; the fit with the highest mean held-out best
    score wins (label-free). One start from Ward alone can sit on a symmetric fixed point: when every start group
    mixes the failure kinds equally, every expert learns the same boundary and nothing moves."""
    rng = np.random.default_rng(seed)
    n = int(failing.sum())
    starts = [fcluster(linkage(x[failing], "ward"), k, "maxclust")] + [rng.integers(1, k + 1, n) for _ in range(restarts)]
    fits = [run_em(x, failing, start) for start in starts]
    best = int(np.argmax([f[2] for f in fits]))
    return {"labels": fits[best][0], "rounds": fits[best][1], "objective": round(fits[best][2], 4), "start": best,
            "objectives": [round(f[2], 4) for f in fits]}


def axes_from_experts(x: np.ndarray, failing: np.ndarray, ids: list[str], label: str) -> tuple[list[dict], dict]:
    fail_ids = [ids[i] for i in np.flatnonzero(failing)]
    axes, seen, log = [], set(), {}
    schedule = list(CUTS) + list(range(max(CUTS) + 1, int(failing.sum()) + 1))
    for i, k in enumerate(schedule):
        if i >= len(CUTS) and len(axes) >= BUDGET:
            break
        fit = fit_experts(x, failing, k)
        labels = fit.pop("labels")
        groups = sorted(({fail_ids[j] for j in np.flatnonzero(labels == c)} for c in np.unique(labels)), key=len,
                        reverse=True)
        log[k] = fit | {"sizes": [len(g) for g in groups]}
        for g in groups:
            if frozenset(g) not in seen:
                seen.add(frozenset(g))
                axes.append({"name": f"{label} K {k} group {len(axes) + 1}", "rollouts": sorted(g)})
    return axes[:BUDGET], log


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--layer", type=int, default=8)
    parser.add_argument("--name", default="j36-L8-experts")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    j26 = _load("j26_attr")
    d = j26.read_inputs(args.frames, args.cache, args.layer)
    z = j26.window_features(d["block"], d["n_frames"])
    removed, _ = j26.position_directions(z, j26.window_positions(d["steps"], d["failure_steps"], d["n_frames"]),
                                         d["failing"])
    x = j26.cache_methods.standardise(z @ j26.complement(removed, j26.DIMS))
    axes, log = axes_from_experts(x, d["failing"], d["ids"], args.name)
    out = {"method": args.name, "settings": vars(args) | {k: str(getattr(args, k)) for k in ("frames", "cache", "output")},
           "position_directions_removed": int(removed.shape[1]), "fits": log, "axes": axes}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"method": args.name, "removed": int(removed.shape[1]), "fits": log,
                      "axes": [len(a["rollouts"]) for a in axes]}))


if __name__ == "__main__":
    main()
