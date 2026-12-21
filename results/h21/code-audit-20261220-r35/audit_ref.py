"""Code audit r35: the pieces of D41's m23 gap written again from the prose definitions, for an independent recount.

Nothing here imports the study's scorer (score_views), floor (chance, floor-ratio-ci), interval or coverage code
(bca-floor, interval-calibration, D39, D41). BCa comes from code audit r34's bca_ref.py, which imports none of them
either. The definitions, and where each one is written down:

    pair key        manifest `pair` with a trailing -sNN removed; the bootstrap unit (prereg A1)
    units           a type is admitted if >= 5 failing generalisation routes and its generalisation routes fail
                    >= 1.5x as often as its base twins; primary = admitted minus Wall (docs/prereg-views.md)
    score           rank-averaged best match: mean over k = 1..10 of the best Jaccard among the first k distinct
                    axes, mean over primary units; a route counts with its pair's draw count (D34, D39)
    floor           best-size random-group floor (null 2): 10 disjoint random axes of s failing routes, the mean
                    score over draws, the largest mean over the sizes s with 10 s <= failing routes (chance-floor)
    gap             H21b ratio minus three-seed ratio, draw b minus draw b, the same pair counts in both pools
    jackknife       one value per sub-pool pair, the pair removed from both pools
    rescaled end    end' = point + c (end - point), c = sqrt(1 - f) (D41 protocol)

The random streams are the protocol's; each is consumed in the order the protocol's code consumes it, so the
numbers can be compared draw for draw.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SEED_SUFFIX = re.compile(r"-s\d+$")
BUDGET = 10
GRID = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
WALL = "F2D_Wall"
FLOOR_DRAWS = 2000

_spec = importlib.util.spec_from_file_location("bca_ref_r34", REPO / "results/h21/code-audit-20261220-r34/bca_ref.py")
bca_ref = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bca_ref)


def strip_seed(pair: str) -> str:
    return SEED_SUFFIX.sub("", pair)


def subpool_lists(pairs: list[str], size: int, count: int, seed) -> list[list[str]]:
    """The protocol's sub-pools: the k-th of default_rng(seed).choice(sorted pairs, size, replace=False)."""
    rng = np.random.default_rng(seed)
    ordered = sorted(pairs)
    return [sorted(rng.choice(ordered, size, replace=False).tolist()) for _ in range(count)]


def load_pool(res: Path) -> dict:
    """Scored routes (manifest entries with an outcome), in manifest order, with pair key and failure flag."""
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    routes = [e for e in json.loads((res / "manifest.json").read_text()) if e["id"] in outcome]
    return {"ids": [r["id"] for r in routes], "pair": [strip_seed(r["pair"]) for r in routes],
            "failed": np.array([outcome[r["id"]] for r in routes]), "routes": routes}


def admitted_units(routes: list[dict], failed: np.ndarray) -> list[str]:
    counts: dict[str, list[int]] = {}
    for route, f in zip(routes, failed):
        generalisation = route["role"] == "pilot_slice"
        for unit in route["practice_gaps"] if generalisation else route["neighbourhood_of"]:
            c = counts.setdefault(unit, [0, 0, 0, 0])
            c[0 if generalisation else 2] += int(f)
            c[1 if generalisation else 3] += 1
    keep = []
    for unit, (fail_gen, n_gen, fail_twin, n_twin) in counts.items():
        if fail_gen >= 5 and n_twin > 0 and fail_gen / n_gen >= 1.5 * fail_twin / n_twin - 1e-12:
            keep.append(unit)
    return sorted(keep)


def primary_units(pool: dict) -> list[str]:
    return [u for u in admitted_units(pool["routes"], pool["failed"]) if u != WALL]


def unit_matrix(pool: dict, units: list[str]) -> np.ndarray:
    """(units, routes) bool: failing generalisation routes of each unit."""
    return np.array([[bool(f) and r["role"] == "pilot_slice" and u in r["practice_gaps"]
                      for r, f in zip(pool["routes"], pool["failed"])] for u in units])


def axes_matrix(path: Path, ids: list[str]) -> np.ndarray:
    """First 10 distinct axes, each cut to the scored routes, as (axes, routes) bool."""
    known = set(ids)
    kept: list[frozenset] = []
    for axis in json.loads(path.read_text())["axes"]:
        members = frozenset(r for r in axis["rollouts"] if r in known)
        if members not in kept:
            kept.append(members)
        if len(kept) == BUDGET:
            break
    position = {r: i for i, r in enumerate(ids)}
    out = np.zeros((len(kept), len(ids)), dtype=bool)
    for a, members in enumerate(kept):
        out[a, [position[r] for r in members]] = True
    return out


def rank_averaged(axes: np.ndarray, units: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Per weight row: mean over units of the mean over k of the best weighted Jaccard among the first k axes."""
    weights = np.atleast_2d(weights).astype(float)
    if len(axes) == 0:
        return np.zeros(weights.shape[0])
    total = np.zeros(weights.shape[0])
    for g in units:
        unit_weight = weights @ g
        best, running = np.zeros(weights.shape[0]), np.zeros(weights.shape[0])
        for k in range(BUDGET):
            if k < len(axes):
                inter = weights @ (axes[k] & g)
                union = weights @ axes[k] + unit_weight - inter
                jac = np.where(union > 0, inter / np.where(union > 0, union, 1), 0.0)
                best = np.maximum(best, jac)
            running = running + best
        total = total + running / BUDGET
    return total / len(units)


def floor_sizes(n: int) -> list[int]:
    return [s for s in sorted(set(GRID) | {n // BUDGET}) if BUDGET * s <= n]


def random_groups_mean(order: np.ndarray, size: int, units: np.ndarray, weights: np.ndarray) -> float:
    """Mean over draws of the score of 10 random axes: axis k holds order positions k*size .. (k+1)*size - 1.
    units (units, m) bool and weights (m,) are on the m failing routes present."""
    if size == 0:
        return 0.0
    draws = order.shape[0]
    picked = order[:, :BUDGET * size].reshape(draws, BUDGET, size)
    axis_weight = weights[picked].sum(axis=2)
    unit_weights = units * weights
    inter = unit_weights[:, picked].sum(axis=3)
    union = axis_weight[None] + unit_weights.sum(axis=1)[:, None, None] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    return float(np.maximum.accumulate(jac, axis=2).mean(axis=2).mean(axis=0).mean())


def point_floor(units: np.ndarray, seed: int = 0, draws: int = FLOOR_DRAWS) -> float:
    """Null 2 on an unweighted pool: per size, a fresh default_rng(seed) and one permutation per draw."""
    n = units.shape[1]
    best = -math.inf
    for s in floor_sizes(n):
        rng = np.random.default_rng(seed)
        order = np.array([rng.permutation(n) for _ in range(draws)])
        best = max(best, random_groups_mean(order, s, units, np.ones(n)))
    return best


def weighted_floor(units: np.ndarray, weights: np.ndarray, rng: np.random.Generator) -> float:
    """Null 2 on a bootstrap draw: the failing routes with weight > 0, one uniform key each per draw."""
    present = weights > 0
    g, w = units[:, present], weights[present]
    order = np.argsort(rng.random((FLOOR_DRAWS, w.size)), axis=1)
    return max(random_groups_mean(order, s, g, w) for s in floor_sizes(w.size))


def keyed_floor(units: np.ndarray, weights: np.ndarray, keys: np.ndarray) -> float:
    """Null 2 with fixed keys per failing route (the jackknife's common random numbers)."""
    present = weights > 0
    order = np.argsort(keys[:, present], axis=1)
    return max(random_groups_mean(order, s, units[:, present], weights[present]) for s in floor_sizes(int(present.sum())))


def pair_counts(chosen: np.ndarray, n_pairs: int, rng: np.random.Generator, draws: int) -> np.ndarray:
    """Row 0 the sub-pool (0/1 per pair); rows 1..draws its pairs drawn with replacement."""
    out = np.zeros((draws + 1, n_pairs))
    out[0, chosen] = 1
    picks = chosen[rng.integers(0, chosen.size, size=(draws, chosen.size))]
    for b in range(draws):
        np.add.at(out[b + 1], picks[b], 1)
    return out


def rescale(point: float, ends: list[float] | None, c: float) -> list[float] | None:
    return None if ends is None else [point + c * (e - point) for e in ends]


def side(truth: float, ends: list[float] | None) -> str:
    if ends is None:
        return "undefined"
    return "below" if truth < ends[0] else ("above" if truth > ends[1] else "inside")


def clopper_pearson(hits: int, n: int, level: float) -> list[float]:
    tail = (1 - level) / 2
    return [float(beta.ppf(tail, hits, n - hits + 1)) if hits > 0 else 0.0,
            float(beta.ppf(1 - tail, hits + 1, n - hits)) if hits < n else 1.0]


def end_call(hits: int, n: int, level: float, target: float = 0.025) -> str:
    low, high = clopper_pearson(hits, n, level)
    return "too far" if low > target else ("too wide" if high < target else "not shown off")
