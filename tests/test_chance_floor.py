"""Post hoc chance floors (results/h21/chance-floor/chance.py), checked on hand pools."""
import importlib.util
import sys
from math import comb
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/chance-floor/chance.py"
spec = importlib.util.spec_from_file_location("chance_floor", SCRIPT)
chance = importlib.util.module_from_spec(spec)
sys.modules["chance_floor"] = chance
spec.loader.exec_module(chance)


def test_permutation_null_of_a_row_that_is_exactly_the_unit():
    failed = np.array([True] * 40 + [False] * 10)
    gaps = np.zeros((1, 50), dtype=bool)
    gaps[0, :5] = True
    axes = np.zeros((2, 50), dtype=bool)
    axes[0, :5] = True
    axes[1, 30:45] = True
    result = chance.permutation_null(axes, gaps, failed, draws=500, seed=0)
    assert result["observed"] == 1.0
    assert result["p"] == pytest.approx(1 / 501)
    assert result["null_97.5"] < 0.5


def test_size_one_floor_matches_the_hand_expectation():
    # Ten distinct singleton axes from n failing routes; a unit of u routes. A singleton inside the unit scores 1/u,
    # so the best over the first k axes is 1/u unless all k miss: P(miss) = C(n-u, k) / C(n, k).
    n, u = 30, 4
    expected = sum(1 - comb(n - u, k) / comb(n, k) for k in range(1, 11)) / 10 / u
    gaps = np.zeros((1, n), dtype=bool)
    gaps[0, :u] = True
    measured = chance.random_floor_scores(gaps, size=1, draws=20000, seed=0).mean()
    assert measured == pytest.approx(expected, abs=0.01)
    assert measured == pytest.approx(expected, abs=0.002)


def test_mixed_size_axes_are_disjoint_and_sized_within_range():
    rng = np.random.default_rng(0)
    for n in (837, 250):
        for _ in range(300):
            axes = chance.mixed_size_axes(n, rng)
            sizes = axes.sum(axis=1)
            assert axes.shape == (10, n)
            assert axes.sum(axis=0).max() <= 1
            assert sizes.min() >= 4 and sizes.max() <= 120
