import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "j34", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j34_consensus.py")
j34 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j34)


def test_coassociation_counts_only_runs_that_drew_both():
    runs = [(np.array([0, 1, 2]), np.array([1, 1, 2])), (np.array([0, 2]), np.array([1, 1]))]
    c = j34.coassociation(runs, 3)
    assert c[0, 1] == 1.0  # drawn together once, together once
    assert c[0, 2] == 0.5  # drawn together twice, together once
    assert c[1, 2] == 0.0


def test_recurring_planted_groups_rank_above_noise():
    rng = np.random.default_rng(0)
    passing = rng.normal(size=(200, 40))
    a = rng.normal(size=(12, 40)) + np.r_[np.full(20, 4.0), np.zeros(20)]
    b = rng.normal(size=(30, 40)) - np.r_[np.full(20, 4.0), np.zeros(20)]
    noise = rng.normal(size=(30, 40))
    view = np.vstack([passing, a, b, noise])
    failing = np.r_[np.zeros(200, bool), np.ones(72, bool)]
    runs = [j34.one_run(view, failing, rng) for _ in range(60)]
    kept = j34.ranked_axes(j34.tree_groups(j34.coassociation(runs, 72)), runs)
    planted = [set(range(12)), set(range(12, 42))]
    for group in planted:
        assert max(j34.jaccard(set(g), group) for g, _, _ in kept) >= 0.8
