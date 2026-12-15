from math import factorial, log

import numpy as np
from scipy.spatial.distance import jensenshannon

from discovery import j173_ordinal


def test_a_strictly_rising_series_puts_all_mass_on_the_identity_pattern():
    series = np.cumsum(np.random.default_rng(0).uniform(0.1, 2.0, (40, 3)), axis=0)
    for d in (3, 4, 5):
        for tau in (1, 2, 3):
            histogram = j173_ordinal.ordinal_histograms(series, d, tau)
            assert histogram.shape == (3, factorial(d))
            assert np.array_equal(histogram[:, 0], np.ones(3)) and histogram[:, 1:].sum() == 0


def test_a_hand_built_series_gives_the_hand_counted_histogram():
    # A 7-value series often used as Bandt and Pompe's example (unverified against their paper).
    # D = 3, tau = 1: (4,7,9) and (7,9,10) rise (012, rank 0); (9,10,6) and
    # (6,11,3) sort as 201 (rank 4); (10,6,11) sorts as 102 (rank 2). Ranks of 012 021 102 120 201 210 are 0 to 5.
    x = np.array([4, 7, 9, 10, 6, 11, 3], float)[:, None]
    assert np.allclose(j173_ordinal.ordinal_histograms(x, 3, 1)[0], [2 / 5, 0, 1 / 5, 0, 2 / 5, 0])
    # tau = 2: (4,9,6) sorts as 021, (7,10,11) as 012, (9,6,3) as 210.
    assert np.allclose(j173_ordinal.ordinal_histograms(x, 3, 2)[0], [1 / 3, 1 / 3, 0, 0, 0, 1 / 3])
    # A tie goes to first occurrence: (5, 5, 1) sorts as 201, like (5, 6, 1); (2, 2, 2) is the identity.
    assert j173_ordinal.pattern_index(np.array([[5.0, 5.0, 1.0], [5.0, 6.0, 1.0], [2.0, 2.0, 2.0]])).tolist() == [4, 4, 0]
    assert j173_ordinal.pattern_index(np.array([[1.0, 3.0, 2.0, 0.0]])).tolist() == [19]  # 3021: 3*3! + 0*2! + 1*1!


def test_permutation_entropy_of_the_uniform_histogram_is_log_d_factorial():
    for d in (3, 4, 5):
        uniform = np.full(factorial(d), 1 / factorial(d))
        assert np.isclose(j173_ordinal.permutation_entropy(uniform), log(factorial(d)))
    assert j173_ordinal.permutation_entropy(np.array([1.0, 0, 0, 0, 0, 0])) == 0
    x = np.array([4, 7, 9, 10, 6, 11, 3], float)[:, None]
    assert np.isclose(j173_ordinal.permutation_entropy(j173_ordinal.ordinal_histograms(x, 3, 1)[0]) / log(2), 1.5219,
                      atol=1e-4)


def test_shift_and_positive_scale_leave_the_encoding_unchanged():
    series = np.random.default_rng(1).standard_normal((45, 4)).cumsum(0)
    moved = series * np.array([3.7, 0.01, 250.0, 1.0]) + np.array([5.0, -40.0, 0.3, 1e3])
    for d, tau in ((3, 1), (4, 2), (5, 1)):
        assert np.array_equal(j173_ordinal.ordinal_codes(series, d, tau), j173_ordinal.ordinal_codes(moved, d, tau))


def test_js_distance_matches_scipy_on_the_concatenated_histograms():
    histograms = np.random.default_rng(2).dirichlet(np.full(6, 0.4), size=(7, 3))
    histograms[0, 0] = [1, 0, 0, 0, 0, 0]
    distance = j173_ordinal.js_distance(histograms)
    for i in range(7):
        for j in range(7):
            expected = jensenshannon(histograms[i].ravel() / 3, histograms[j].ravel() / 3, base=2)
            assert np.isclose(distance[i, j], expected, atol=1e-7)
    assert np.allclose(np.diag(distance), 0) and np.allclose(distance, distance.T)


def planted(seed: int, sizes=(12, 9, 6), passing: int = 20):
    """Failing routes of three local dynamics on every coordinate (trend, zigzag, noise), lengths 25 to 50."""
    rng = np.random.default_rng(seed)
    clouds, labels = [], []
    for g, size in enumerate(sizes):
        for _ in range(size):
            n = int(rng.integers(25, 51))
            noise = rng.standard_normal((n, 3))
            trend = np.linspace(0, 10, n)[:, None] + 0.3 * noise
            zigzag = np.where(np.arange(n) % 2, 1.0, -1.0)[:, None] + 0.3 * noise
            clouds.append((trend, zigzag, noise)[g] * rng.uniform(0.5, 3) + rng.normal(0, 5))
            labels.append(g)
    for _ in range(passing):
        clouds.append(rng.standard_normal((50, 3)))
        labels.append(-1)
    failing = np.array(labels) >= 0
    return clouds, failing, [f"r{i:02d}" for i in range(len(clouds))], np.array(labels)


def test_source_groups_planted_dynamics_whatever_their_level_and_scale():
    for seed in range(3):
        clouds, failing, ids, labels = planted(seed)
        axes, distances, histograms, partition = j173_ordinal.source(clouds, failing, ids, "t", 3, 3, 1)
        truth = sorted(sorted(ids[i] for i in np.flatnonzero(labels == g)) for g in range(3))
        found, rows = partition(3), np.flatnonzero(failing)
        assert sorted(sorted(ids[rows[i]] for i in np.flatnonzero(found == c)) for c in np.unique(found)) == truth
        assert histograms.shape == (failing.sum(), 3, 6) and distances.shape == (failing.sum(), failing.sum())


def test_source_is_deterministic_and_uses_failing_routes_only():
    clouds, failing, ids, _ = planted(5)
    first = j173_ordinal.source(clouds, failing, ids, "t", 3, 4, 1)[0]
    assert first == j173_ordinal.source(clouds, failing, ids, "t", 3, 4, 1)[0]
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in first)
    order = list(np.flatnonzero(failing)) + list(np.flatnonzero(~failing))[::-1]  # passing routes reordered
    again = j173_ordinal.source([clouds[i] for i in order], failing[order], [ids[i] for i in order], "t", 3, 4, 1)[0]
    assert again == first
    changed = [c if f else c * 0 + 7.0 for c, f in zip(clouds, failing)]  # passing routes replaced by constants
    assert j173_ordinal.source(changed, failing, ids, "t", 3, 4, 1)[0] == first


def test_last_frames_keeps_each_routes_last_frames():
    clouds = [np.arange(50.0)[:, None], np.arange(21.0)[:, None], np.arange(30.0)[:, None]]
    kept = j173_ordinal.last_frames(clouds, 21)
    assert [len(c) for c in kept] == [21, 21, 21] and kept[0][0, 0] == 29 and kept[1][0, 0] == 0
    assert j173_ordinal.last_frames(clouds, None) is clouds
