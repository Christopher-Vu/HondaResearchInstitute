import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).parents[1] / "docs/research/experiments/f2d-dev-simlingo/j65_bicluster.py"
SPEC = importlib.util.spec_from_file_location("j65_bicluster", PATH)
j65 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j65)


def planted(seed: int = 0):
    """60 routes x 12 components of noise; routes 0-14 share a high value on components 2, 5 and 9 only."""
    rng = np.random.default_rng(seed)
    points = rng.normal(0.0, 0.3, (60, 12))
    points[:15, [2, 5, 9]] += 3.0
    return points


def test_split_signs_keeps_both_directions():
    x = np.array([[1.5, -2.0], [-0.5, 0.0]])
    assert np.array_equal(j65.split_signs(x), [[1.5, 0.0, 0.0, 2.0], [0.0, 0.0, 0.5, 0.0]])
    assert np.allclose(j65.split_signs(x)[:, :2] - j65.split_signs(x)[:, 2:], x)


def test_cocluster_recovers_planted_routes_and_components():
    """Every planted route and component is recovered. Co-clustering scales each route by its total, so a noise
    route whose small mass happens to lean on the planted components can join (2 at most over these 10 draws)."""
    for seed in range(10):
        rows, cols = j65.cocluster(j65.split_signs(planted(seed)), 2, seed=0)
        block = rows[0]
        found = set(np.flatnonzero(rows == block))
        assert found >= set(range(15)) and len(found) <= 17
        assert set(j65.column_names(cols, 12)[block]) >= {"+2", "+5", "+9"}


def test_cocluster_is_deterministic_under_a_seed():
    m = j65.split_signs(planted(1))
    assert all(np.array_equal(a, b) for a, b in zip(j65.cocluster(m, 3, 0), j65.cocluster(m, 3, 0)))


def test_comembership_distance_counts_axes_holding_one_route():
    ids = ["a", "b", "c"]
    axes = [{"rollouts": ["a", "b"]}, {"rollouts": ["b", "c"]}, {"rollouts": ["a", "b", "c"]}]
    # pairs (a,b), (a,c), (b,c): axis 2 splits a from b; axes 1 and 2 split a from c; axis 1 splits b from c
    assert j65.comembership_distance(axes, ids).tolist() == [1.0, 2.0, 1.0]


def test_column_names_give_component_and_sign():
    assert j65.column_names(np.array([0, 1, 1, 0]), 2) == [["+0", "-1"], ["+1", "-0"]]
