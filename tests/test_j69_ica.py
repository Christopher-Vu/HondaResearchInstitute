import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).parents[1] / "docs/research/experiments/f2d-dev-simlingo/j69_ica.py"
SPEC = importlib.util.spec_from_file_location("j69_ica", PATH)
j69 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j69)


def planted(seed: int, shift: float = 6.0):
    """160 Gaussian points in 8 dimensions; the last 10 are pushed `shift` along one direction that mixes all 8."""
    rng = np.random.default_rng(seed)
    points = rng.normal(size=(160, 8))
    direction = rng.normal(size=8)
    points[150:] += shift * direction / np.linalg.norm(direction)
    return points


def test_robust_z_and_tail_follow_the_longer_tail():
    values = np.array([0.0, 0.1, -0.1, 0.2, -0.2, 0.05, -0.05, -5.0, -6.0])
    assert j69.robust_z(np.array([1.0, 2.0, 3.0]))[1] == 0.0
    assert set(j69.tail_members(values, 2.0)) == {7, 8}
    assert set(j69.tail_members(-values, 2.0)) == {7, 8}


def test_highest_kurtosis_axis_is_the_planted_minority():
    """In 10 of 10 draws the first axis holds all 10 planted points. A Gaussian has about 2.3% of its mass beyond 2
    robust standard deviations on one side, so about 3 of the 150 others join; at most 6 do. The other 7 directions are
    Gaussian, which ICA cannot separate, so FastICA need not converge."""
    ids = [str(i) for i in range(160)]
    planted_ids = set(ids[150:])
    for seed in range(10):
        sources, _ = j69.ica_sources(planted(seed), 8, seed=0)
        first = set(j69.tail_axes(sources, ids, "t")[0]["rollouts"])
        assert planted_ids <= first and len(first - planted_ids) <= 6


def test_axes_are_distinct_and_deterministic_under_a_seed():
    points, ids = planted(1), [str(i) for i in range(160)]
    first = j69.tail_axes(j69.ica_sources(points, 8, 0)[0], ids, "t")
    assert first == j69.tail_axes(j69.ica_sources(points, 8, 0)[0], ids, "t")
    groups = [frozenset(a["rollouts"]) for a in first]
    assert len(groups) == len(set(groups)) <= 8 and all(len(g) >= 2 for g in groups)
