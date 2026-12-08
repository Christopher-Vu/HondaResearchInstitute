"""Weighted random floor of results/h21/floor-ratio-ci/run.py against the scorer and chance.py it must match."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/floor-ratio-ci/run.py"
spec = importlib.util.spec_from_file_location("floor_ratio_ci", SCRIPT)
ci = importlib.util.module_from_spec(spec)
sys.modules["floor_ratio_ci"] = ci
spec.loader.exec_module(ci)
from chance import random_floor_scores  # noqa: E402  (put on the path by run.py)
from score_views import run_unit_scores  # noqa: E402


def hand_pool(n=60, units=3, seed=0):
    rng = np.random.default_rng(seed)
    gaps = np.zeros((units, n), dtype=bool)
    for u in range(units):
        gaps[u, rng.choice(n, size=6 + 2 * u, replace=False)] = True
    return gaps, rng


def test_unit_weights_reproduce_chance_null2_exactly():
    gaps, _ = hand_pool()
    rng = np.random.default_rng(0)
    order = np.stack([rng.permutation(gaps.shape[1]) for _ in range(50)])
    for size in (1, 3, 6):
        expected = random_floor_scores(gaps, size, 50, 0)
        got = ci.random_axes_scores(order, size, gaps, np.ones(gaps.shape[1]))
        assert got == pytest.approx(expected, abs=1e-12)


def test_pair_weights_match_the_scorers_weighted_jaccard():
    gaps, rng = hand_pool(seed=1)
    weights = rng.integers(1, 4, size=gaps.shape[1]).astype(float)
    order = np.stack([rng.permutation(gaps.shape[1]) for _ in range(5)])
    size = 4
    got = ci.random_axes_scores(order, size, gaps, weights)
    for d in range(5):
        axes = np.zeros((10, gaps.shape[1]), dtype=bool)
        axes[np.repeat(np.arange(10), size), order[d, :10 * size]] = True
        expected = run_unit_scores(axes, gaps, weights[None])["rank_averaged"].mean()
        assert got[d] == pytest.approx(expected, abs=1e-12)


def test_absent_routes_are_never_drawn_into_the_floor():
    gaps, _ = hand_pool()
    weights = np.ones(gaps.shape[1])
    weights[::2] = 0
    floor = ci.weighted_floor(gaps, weights, np.random.default_rng(0))
    same = ci.weighted_floor(gaps[:, 1::2], np.ones(gaps.shape[1] // 2), np.random.default_rng(0))
    assert floor == same
