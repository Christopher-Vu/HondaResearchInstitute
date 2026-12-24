"""Post hoc check of H28: does the order of the caption groups explain the small lead? Not part of the locked read.

    PYTHONPATH=src python results/h28/check.py > results/h28/check.json
Scores the primary pool's stored groups under other orders: as ranked, a random order (mean over all orders, exact) and the
best order for the units (it uses the answer). Then the order-free lead over B3-behaviour with each unit left out.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from math import comb
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("h28_read", REPO / "docs/research/experiments/h28-fresh-captions/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
h27 = read.h27
views = sys.modules["score_views"]
F2D = REPO / "results/savio/f2d-h27"
POOLS = {"s27-31": (F2D / "res-s27-31all", F2D / "axes-s27-31all"), "s27-29": (F2D / "res3", REPO / "results/h27/axes3"),
         "s30-31": (F2D / "res-s30-31", F2D / "axes-s30-31")}
BUDGET = views.AXIS_BUDGET


def ranked(match: np.ndarray) -> np.ndarray:
    running = np.maximum.accumulate(match, axis=0)
    return np.concatenate([running, np.repeat(running[-1:], BUDGET - len(match), axis=0)]).mean(axis=0)


def random_order(match: np.ndarray) -> np.ndarray:
    """Expected score over all orders: the mean over k of the expected best of k groups drawn without replacement."""
    n, ascending = len(match), np.sort(match, axis=0)
    total = 0.0
    for size in (min(k, n) for k in range(1, BUDGET + 1)):
        chance = np.array([comb(i, size - 1) / comb(n, size) for i in range(n)])
        total = total + np.tensordot(chance, ascending, axes=(0, 0))
    return total / BUDGET


def best_order(match: np.ndarray) -> float:
    """Highest point score any order can reach, by dynamic programming over subsets of groups."""
    n = len(match)
    best, value = np.zeros((1 << n, match.shape[1])), np.zeros(1 << n)
    for s in range(1, 1 << n):
        best[s] = np.maximum(best[s & (s - 1)], match[(s & -s).bit_length() - 1])
        value[s] = best[s].mean() + max(value[s & ~(1 << i)] for i in range(n) if s >> i & 1)
    return float((value[-1] + (BUDGET - n) * best[-1].mean()) / BUDGET)


def cell(draws: np.ndarray) -> list[float]:
    return [round(float(x), 3) for x in (draws[0], *np.percentile(draws[1:], [2.5, 97.5]))]


def matches(path: Path, index: dict, gaps: np.ndarray, weights: np.ndarray) -> list[np.ndarray]:
    runs = [views.first_distinct([frozenset(r for r in a if r in index) for a in run]) for run in views.read_axes(path)]
    return [views.weighted_jaccard(views.membership(axes, index), gaps, weights) for axes in runs]


def median(runs: list[np.ndarray], score) -> np.ndarray:
    return np.median([score(m).mean(axis=0) for m in runs], axis=0)


def check_pool(name: str) -> dict:
    res, axes = POOLS[name]
    model = h27.load_model("h28", res / "manifest.json", res / "routes.jsonl", None)
    units = h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]
    pool = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = views.membership([model.failing_slice(u) for u in units], index)
    paths = {"caption": REPO / f"results/h28/axes-{name}.json", "caption_round2": REPO / f"results/h28/round2/axes-{name}.json",
             "B3_behaviour": axes / "b3_behaviour.json", "m23": axes / "m23.json", "query-mean": axes / "query-mean.json"}
    found = {row: matches(path, index, gaps, pool.weights["h28"]) for row, path in paths.items()}
    base = found["B3_behaviour"]
    orders = {row: {"as_ranked": cell(median(runs, ranked)), "random_order": cell(median(runs, random_order)),
                    "ranked_minus_random": cell(median(runs, ranked) - median(runs, random_order)),
                    "best_order": round(float(np.median([best_order(m[:, :, 0]) for m in runs])), 3),
                    "order_free": cell(median(runs, lambda m: m.max(axis=0))),
                    "random_minus_behaviour_random": cell(median(runs, random_order) - median(base, random_order))}
              for row, runs in found.items()}
    without = {row: {unit: cell(median(found[row], lambda m: np.delete(m.max(axis=0), i, axis=0))
                                - median(base, lambda m: np.delete(m.max(axis=0), i, axis=0)))
                     for i, unit in enumerate(units)} for row in ("caption", "caption_round2")}
    return {"pairs": pool.n_pairs, "units": units, "orders": orders, "order_free_minus_behaviour_without_unit": without}


if __name__ == "__main__":
    print(json.dumps({"label": "post hoc, not in the locked plan", "cells": "value, 2.5%, 97.5%",
                      "pools": {name: check_pool(name) for name in POOLS}}, indent=1))
