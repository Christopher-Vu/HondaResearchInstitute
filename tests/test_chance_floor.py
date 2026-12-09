"""Post hoc chance floors (results/h21/chance-floor/chance.py), checked on hand pools."""
import importlib.util
import json
import re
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



def test_top10_size_one_floor_matches_the_hand_expectation():
    # Top-10 keeps only the k = 10 term: 1/u when any of the ten singletons lands in the unit.
    n, u = 30, 4
    expected = (1 - comb(n - u, 10) / comb(n, 10)) / u
    gaps = np.zeros((1, n), dtype=bool)
    gaps[0, :u] = True
    measured = chance.random_floor_scores(gaps, size=1, draws=20000, seed=0, metric="top10").mean()
    assert measured == pytest.approx(expected, abs=0.002)


def test_floor_metric_defaults_to_rank_average_and_top10_bounds_it():
    gaps = np.zeros((2, 60), dtype=bool)
    gaps[0, :7], gaps[1, 20:32] = True, True
    default = chance.random_floor_scores(gaps, size=3, draws=200, seed=1)
    ranked = chance.random_floor_scores(gaps, size=3, draws=200, seed=1, metric="rank_averaged")
    top10 = chance.random_floor_scores(gaps, size=3, draws=200, seed=1, metric="top10")
    assert np.array_equal(default, ranked)
    assert np.all(top10 >= ranked - 1e-12) and top10.mean() > ranked.mean()
    assert chance.method_free_floor(gaps, 50, 0) == chance.method_free_floor(gaps, 50, 0, metric="rank_averaged")

def test_mixed_size_axes_are_disjoint_and_sized_within_range():
    rng = np.random.default_rng(0)
    for n in (837, 250):
        for _ in range(300):
            axes = chance.mixed_size_axes(n, rng)
            sizes = axes.sum(axis=1)
            assert axes.shape == (10, n)
            assert axes.sum(axis=0).max() <= 1
            assert sizes.min() >= 4 and sizes.max() <= 120


CHANCE_JSON = SCRIPT.parent / "chance.json"
FIGURE = SCRIPT.parent / "figure.py"
fig_spec = importlib.util.spec_from_file_location("chance_figure", FIGURE)
figure = importlib.util.module_from_spec(fig_spec)
fig_spec.loader.exec_module(figure)


def test_bonferroni_thresholds_agree_with_the_pass_flags():
    uniad = json.loads(CHANCE_JSON.read_text())["uniad"]
    cells = uniad["multiplicity"]["cells"]
    assert len(cells) == 16
    assert uniad["multiplicity"]["bonferroni_bar"] == pytest.approx(0.05 / 16)
    tails = {chance.JOINT: uniad["null2_joint_tail"], **uniad["null2_per_unit"]}
    for cell in cells:
        low, high = cell["null2_share_ci95"]
        assert low <= cell["null2_max_share_rounding_low"] <= high
        conservative = cell["score"] - cell["rounding"]
        assert (conservative >= tails[cell["unit"]]["bonferroni_threshold"]) == cell["clears_bar_null2"], cell


def test_binomial_interval_of_a_share():
    low, high = chance.binomial_ci(9 / 2000, 2000)
    assert low == pytest.approx(0.0021, abs=1e-4) and high == pytest.approx(0.0085, abs=1e-4)
    assert chance.binomial_ci(0.0, 2000)[0] == 0.0 and chance.binomial_ci(1.0, 2000)[1] == 1.0


def test_figure_has_one_dot_per_row_inside_the_axis():
    text = figure.render(json.loads(CHANCE_JSON.read_text()))
    panels = re.split(r"% panel ", text)[1:]
    assert [p[0] for p in panels] == ["A", "B", "C"]
    assert [p.count(r"\fill[dot]") for p in panels] == [8, 4, 4]
    assert [p.count(r"\draw[rounding]") for p in panels] == [0, 4, 4]
    assert [p.count(r"\draw[threshold]") for p in panels[:2]] == [1, 1]
    for x, _ in re.findall(r"\((-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)", text):
        assert 0 <= float(x) <= figure.X_MAX
    assert text == (chance.REPO / "docs/paper/fig-chance.tex").read_text()
