"""The second program of D70's design: its parts against slow, plain versions, and the review's pilot numbers."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location(
    "d70_second", Path(__file__).resolve().parents[1] / "results/h21/d70-planted-causes/second.py")
second = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(second)


@pytest.fixture(scope="module")
def world():
    return second.World()


@pytest.mark.parametrize("candidates, rate, expected", [(4, 0.6, 0.46), (4, 0.5, 0.11), (6, 0.6, 0.70)])
def test_the_old_pilot_passes_as_often_as_the_review_says(candidates, rate, expected):
    assert second.pilot_exact("old", candidates, (rate, rate)) == pytest.approx(expected, abs=0.006)


@pytest.mark.parametrize("rule", ["old", "added up"])
def test_the_exact_pilot_agrees_with_random_drives(rule):
    rng = np.random.default_rng(1)
    clean = (rng.random((20000, 1, 12, 2)) < second.CLEAN).sum(2)
    failed = (rng.random((20000, 8, 12, 2)) < 0.6).sum(2)
    kept = second.stays(rule, failed, clean, 12)
    passed = ((kept[:, :4].sum(1) >= 3) & (kept[:, 4:].sum(1) >= 3)).mean()
    assert second.pilot_exact(rule, 4, (0.6, 0.6)) == pytest.approx(passed, abs=0.015)


def test_the_world_fails_as_often_as_planned(world):
    rng = np.random.default_rng(2)
    road = world.roads(rng, (200000,))
    assert road.mean(0) == pytest.approx(second.CLEAN, abs=0.005)
    assert world.with_cause(rng, road, rng.normal(size=(200000, 1))).mean(0) == pytest.approx([0.6, 0.6], abs=0.005)


def slow_score(groups, wanted):
    """The study's ranking score for one run: the best overlap among the first k groups, averaged over k = 1 to 10."""
    overlaps = []
    for rank in range(second.RANKS):
        group = set(np.flatnonzero(groups == rank))
        overlaps.append(len(group & wanted) / max(len(group | wanted), 1))
    return np.mean([max(overlaps[:k]) for k in range(1, second.RANKS + 1)])


def test_the_score_is_the_plain_one_also_when_roads_are_drawn_again_or_dealt(world):
    rng = np.random.default_rng(3)
    pool = second.Failures(rng, world, 30, 3)
    groups = second.grouping(rng, second.texts(rng, pool, 0, 0, (0.6, 0.3), False))
    lists = second.Lists(pool, 0, groups)
    kind, road = pool.drives(0)
    weights = rng.multinomial(30, np.full(30, 1 / 30), size=2).astype(float)

    def slow(cause, times):
        copies = np.repeat(np.arange(len(road)), times[road].astype(int))
        return [np.mean([slow_score(run[copies], set(np.flatnonzero((kind[copies] == 1) & (cause[road[copies]] == c))))
                         for c in range(3)]) for run in groups]

    member = second.one_hot(pool.cause[0], 3)
    for row, times in zip(lists.scores(weights, member), weights):
        assert row == pytest.approx(slow(pool.cause[0], times))
    dealt = np.stack([second.deal(rng, 30, 3) for _ in range(2)])
    for row, cause in zip(lists.scores(np.ones((1, 30)), second.one_hot(dealt, 3)), dealt):
        assert row == pytest.approx(slow(cause, np.ones(30)))


def test_the_largest_group_comes_first():
    groups = second.grouping(np.random.default_rng(4), np.arange(200))
    assert all((np.diff(np.bincount(run, minlength=10)) <= 0).all() for run in groups)


def test_a_side_needs_the_same_sign_on_both_models_and_a_lead_larger_than_the_line():
    assert second.side_of(np.array([0.10, 0.12]), 0.03) == 1
    assert second.side_of(np.array([-0.10, -0.12]), 0.03) == -1
    assert second.side_of(np.array([-0.01, 0.30]), 0.03) == 0
    assert second.side_of(np.array([0.07, 0.07]), 0.03) == 0
