import numpy as np
from scipy.cluster.hierarchy import fcluster

from discovery import j138_consensus as j138

SIZES = (30, 20, 10)


def planted(seed: int, dims: int = 32) -> tuple[np.ndarray, list[str], list[set[str]]]:
    """Three groups of 30, 20 and 10 routes whose centres differ on every column, plus unit noise."""
    rng = np.random.default_rng(seed)
    centres = 1.5 * rng.normal(size=(len(SIZES), dims))
    points = np.vstack([c + rng.normal(size=(n, dims)) for c, n in zip(centres, SIZES)])
    ids = [f"r{i:02d}" for i in range(len(points))]
    edges = np.cumsum((0,) + SIZES)
    return points, ids, [set(ids[a:b]) for a, b in zip(edges[:-1], edges[1:])]


def test_planted_groups_are_recovered_at_cut_3_from_noisy_partitions():
    """Each base partition sees half the columns and a random k in 2..20, so few base partitions are the planted
    partition; the consensus tree still returns it exactly at cut 3, and each planted group is an axis."""
    for seed in range(5):
        points, ids, truth = planted(seed)
        labels, _ = j138.base_partitions(points, runs=200)
        planted_labels = np.repeat(np.arange(3), SIZES)
        exact = np.mean([len(set(zip(planted_labels, row))) == len(set(row)) == 3 for row in labels])
        assert exact < 0.2
        axes, _, tree, _ = j138.consensus_axes(points, ids, "t", runs=200)
        found = fcluster(tree, t=3, criterion="maxclust")
        assert {frozenset(ids[i] for i in np.flatnonzero(found == c)) for c in set(found)} == set(map(frozenset, truth))
        listed = {frozenset(a["rollouts"]) for a in axes}
        assert all(frozenset(t) in listed for t in truth)


def test_corrupted_label_partitions_still_vote_the_planted_groups_together():
    """Base partitions that are the planted labels with 35% of routes relabelled at random, and k drawn in 3..20."""
    rng = np.random.default_rng(0)
    truth = np.repeat(np.arange(3), SIZES)
    labels = []
    for _ in range(300):
        k = int(rng.integers(3, 21))
        row = rng.permutation(k)[truth]
        flip = rng.random(len(truth)) < 0.35
        row[flip] = rng.integers(0, k, flip.sum())
        labels.append(row)
    co = j138.coassociation(np.array(labels))
    found = fcluster(j138.consensus_tree(co), t=3, criterion="maxclust")
    assert len(set(found)) == 3 and len({(a, b) for a, b in zip(truth, found)}) == 3


def test_coassociation_is_symmetric_with_unit_diagonal():
    points, _, _ = planted(1)
    labels, ks = j138.base_partitions(points, runs=50)
    co = j138.coassociation(labels)
    assert np.allclose(co, co.T) and np.allclose(np.diag(co), 1)
    assert co.min() >= 0 and co.max() <= 1 and np.allclose(co * 50, np.round(co * 50))
    assert min(ks) >= 2 and max(ks) <= 20
    hand = j138.coassociation(np.array([[0, 0, 1], [0, 1, 1]]))
    assert np.array_equal(hand, [[1, 0.5, 0], [0.5, 1, 0.5], [0, 0.5, 1]])


def test_source_is_deterministic_failing_only_and_ignores_passing_routes():
    points, ids, _ = planted(2)
    rng = np.random.default_rng(9)
    passing = rng.normal(size=(25, points.shape[1]))
    all_points = np.vstack([points, passing])
    all_ids = ids + [f"pass{i}" for i in range(25)]
    failing = np.array([True] * len(ids) + [False] * 25)
    first = j138.source(all_points, failing, all_ids, "t", runs=100)
    scrambled = np.vstack([points, rng.normal(size=passing.shape) * 5])
    again = j138.source(scrambled, failing, all_ids, "t", runs=100)
    assert first[0] == again[0] and np.array_equal(first[1], again[1])
    groups = [frozenset(a["rollouts"]) for a in first[0]]
    assert len(groups) == len(set(groups)) == j138.BUDGET
    assert set().union(*groups) <= set(ids) and frozenset(ids) not in groups


def test_views_take_turns_and_one_view_stack_is_the_plain_array():
    """j139: partition r runs on view r mod 2 with the same generator draws, so each view's rows are exactly the rows
    a one-view run gives at those positions; a (1, routes, dims) stack is j138's (routes, dims) input."""
    first, _, _ = planted(3)
    second, _, _ = planted(4)
    both = j138.base_partitions(np.stack([first, second]), runs=40)[0]
    alone = [j138.base_partitions(view, runs=40)[0] for view in (first, second)]
    assert np.array_equal(both[::2], alone[0][::2]) and np.array_equal(both[1::2], alone[1][1::2])
    assert np.array_equal(j138.base_partitions(first[None], runs=40)[0], alone[0])


def test_a_view_of_pure_noise_dilutes_but_keeps_the_planted_groups():
    """Half the partitions see the planted groups and half see noise; cut 3 still returns the planted groups."""
    for seed in range(3):
        points, ids, truth = planted(seed)
        noise = np.random.default_rng(seed + 10).normal(size=points.shape)
        _, _, tree, _ = j138.consensus_axes(np.stack([points, noise]), ids, "t", runs=200)
        found = fcluster(tree, t=3, criterion="maxclust")
        assert {frozenset(ids[i] for i in np.flatnonzero(found == c)) for c in set(found)} == set(map(frozenset, truth))
