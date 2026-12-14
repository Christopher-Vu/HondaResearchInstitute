import numpy as np

from discovery import j158_sax


def test_breakpoints_for_four_symbols_are_the_standard_normal_quartiles():
    assert np.allclose(j158_sax.breakpoints(4), [-0.6744897501960817, 0.0, 0.6744897501960817])
    assert np.allclose(j158_sax.breakpoints(3), [-0.4307272992954576, 0.4307272992954576])
    assert np.array_equal(j158_sax.symbolise(np.array([-2.0, -0.5, 0.1, 0.7]), 4), [0, 1, 2, 3])


def test_paa_of_a_constant_series_is_constant():
    for n in (50, 23, 21):
        series = np.full((n, 3), 3.7)
        for w in (5, 10, 25):
            assert np.allclose(j158_sax.paa(series, w), 3.7)
            assert np.allclose(j158_sax.paa_reconstruction(series, w), 3.7)
    ramp = np.arange(10.0)[:, None]
    assert np.allclose(j158_sax.paa(ramp, 5)[:, 0], [0.5, 2.5, 4.5, 6.5, 8.5])
    assert np.allclose(j158_sax.paa(np.arange(3.0)[:, None], 2)[:, 0], [1 / 3, 5 / 3])  # middle frame split in half


def test_mindist_is_zero_to_itself_and_a_lower_bound_of_the_euclidean_distance():
    rng = np.random.default_rng(3)
    for n, w in ((40, 4), (40, 8), (50, 10), (23, 5)):
        series = rng.standard_normal((200, n)).cumsum(1)
        series = (series - series.mean(1, keepdims=True)) / series.std(1, keepdims=True)
        means = np.stack([j158_sax.paa(s, w) for s in series])
        for a in (3, 4, 5, 8, 10):
            distance = j158_sax.component_mindist(j158_sax.symbolise(means, a), j158_sax.cell_table(a), n)
            euclid = np.sqrt(((series[:, None] - series[None]) ** 2).sum(-1))
            assert np.allclose(np.diag(distance), 0)
            assert (distance <= euclid + 1e-12).all()
            assert (distance > 0).any()


def planted(seed: int, sizes=(12, 9, 6), passing: int = 20):
    """Failing routes of three trajectory shapes on component 0 (rise, fall, bump), noise elsewhere; passing noise."""
    rng = np.random.default_rng(seed)
    clouds, labels = [], []
    for g, size in enumerate(sizes):
        for _ in range(size):
            n = int(rng.integers(30, 51))
            t = np.linspace(-1, 1, n)
            shape = (2 * t, -2 * t, 2.5 - 5 * t ** 2)[g]
            clouds.append(np.c_[shape + 0.2 * rng.standard_normal(n), 0.3 * rng.standard_normal((n, 2))])
            labels.append(g)
    for _ in range(passing):
        clouds.append(rng.standard_normal((50, 3)))
        labels.append(-1)
    failing = np.array(labels) >= 0
    return clouds, failing, [f"r{i:02d}" for i in range(len(clouds))], np.array(labels)


def test_source_groups_planted_trajectory_shapes():
    for seed in range(3):
        clouds, failing, ids, labels = planted(seed)
        axes, distances, words, partition = j158_sax.source(clouds, failing, ids, "t", 2, 5, 4)
        truth = sorted(sorted(ids[i] for i in np.flatnonzero(labels == g)) for g in range(3))
        found = partition(3)
        rows = np.flatnonzero(failing)
        assert sorted(sorted(ids[rows[i]] for i in np.flatnonzero(found == c)) for c in np.unique(found)) == truth
        assert words.shape == (failing.sum(), 5, 2) and distances.shape == (failing.sum(), failing.sum())


def test_source_is_deterministic_and_uses_failing_routes_only():
    clouds, failing, ids, _ = planted(5)
    first = j158_sax.source(clouds, failing, ids, "t", 2, 5, 4)[0]
    assert first == j158_sax.source(clouds, failing, ids, "t", 2, 5, 4)[0]
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in first)
    order = list(np.flatnonzero(failing)) + list(np.flatnonzero(~failing))[::-1]  # passing routes reordered
    again = j158_sax.source([clouds[i] for i in order], failing[order], [ids[i] for i in order], "t", 2, 5, 4)[0]
    assert again == first
