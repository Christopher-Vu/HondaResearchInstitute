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


def planted_small(seed: int = 0):
    """174 routes x 32 standard-normal components; routes 0-6 sit at +4 on components 3 and 11 and at -4 on 20."""
    rng = np.random.default_rng(seed)
    points = rng.normal(0.0, 1.0, (174, 32))
    points[:7, [3, 11]] += 4.0
    points[:7, 20] -= 4.0
    return points


def test_high_side_splits_at_the_gap():
    assert j65.high_side(np.array([0.1, 0.0, 5.0, 0.2, 4.8])).tolist() == [False, False, True, False, True]


def test_plaid_recovers_a_small_planted_block_with_its_mixed_signs():
    """The first layer is the planted 7 routes on +3, +11 and -20 in 10 of 10 draws (a stray route or column may
    join; at most one of each)."""
    for seed in range(10):
        layers = j65.plaid(j65.split_signs(planted_small(seed)), seed=0)
        rows, cols, mu = layers[0]
        assert set(range(7)) <= set(np.flatnonzero(rows)) and rows.sum() <= 8
        assert {"+3", "+11", "-20"} <= set(j65.column_names(cols.astype(int), 32)[1]) and cols.sum() <= 4
        assert mu > 0


def test_plaid_finds_no_layer_in_pure_noise_most_of_the_time():
    """Without a planted block, a layer rarely beats all 3 shuffles (it should do so in about 1 draw in 4)."""
    rng = np.random.default_rng(0)
    found = [len(j65.plaid(j65.split_signs(rng.normal(size=(174, 32))), seed=s)) > 0 for s in range(10)]
    assert sum(found) <= 5


def test_plaid_lets_a_route_sit_in_two_layers():
    """Block A is routes 0-19 on components 1-3, block B routes 15-24 on 12-14. In 5 of 5 draws the first two layers
    are A and B on exactly their components, each missing at most one planted route, so most of routes 15-19 are in
    two layers. (One draw adds a third, small noise layer, as a 3-shuffle test allows about one time in four.)"""
    for seed in range(5):
        rng = np.random.default_rng(seed)
        points = rng.normal(0.0, 1.0, (120, 20))
        points[:20, [1, 2, 3]] += 4.0
        points[15:25, [12, 13, 14]] += 4.0
        (rows_a, cols_a, _), (rows_b, cols_b, _) = j65.plaid(j65.split_signs(points), seed=0)[:2]
        a, b = set(np.flatnonzero(rows_a)), set(np.flatnonzero(rows_b))
        assert a <= set(range(20)) and len(a) >= 19 and b <= set(range(15, 25)) and len(b) >= 9
        assert j65.column_names(cols_a.astype(int), 20)[1] == ["+1", "+2", "+3"]
        assert j65.column_names(cols_b.astype(int), 20)[1] == ["+12", "+13", "+14"]
        assert len(a & b) >= 4
