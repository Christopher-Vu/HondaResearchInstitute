import numpy as np

from discovery import j163_rqa


def hand_plot() -> np.ndarray:
    """Frames 0-2 at one place, frames 3-4 at another, frame 5 alone; eps 0.5."""
    series = np.array([0.0, 0.0, 0.0, 5.0, 5.1, 10.0])[:, None]
    return j163_rqa.recurrence_plot(np.abs(series - series.T), 0.5)


def brute_lines(plot: np.ndarray) -> tuple[list[int], list[int]]:
    n, diagonal, vertical = len(plot), [], []
    for k in range(1, n):
        run = 0
        for i in range(n - k):
            if plot[i, i + k]:
                run += 1
            elif run:
                diagonal.append(run)
                run = 0
        if run:
            diagonal.append(run)
    for j in range(n):
        run = 0
        for i in range(n):
            if plot[i, j]:
                run += 1
            elif run:
                vertical.append(run)
                run = 0
        if run:
            vertical.append(run)
    return sorted(diagonal), sorted(vertical)


def test_recurrence_rate_matches_a_hand_count_and_excludes_the_line_of_identity():
    plot = hand_plot()
    assert not plot.diagonal().any()
    assert plot.sum() == 8  # 3 * 2 ordered pairs among frames 0-2, 2 among frames 3-4
    assert np.isclose(j163_rqa.measures(plot, 2)[0][0], 8 / 30)


def test_line_histograms_and_measures_match_the_hand_built_example():
    plot = hand_plot()
    assert sorted(j163_rqa.diagonal_lines(plot).tolist()) == [1, 1, 2]  # upper triangle: (0,1)-(1,2), (3,4), (0,2)
    assert sorted(j163_rqa.vertical_lines(plot).tolist()) == [1, 1, 1, 1, 2, 2]
    values, undefined = j163_rqa.measures(plot, 2)
    assert np.allclose(values, [8 / 30, 2 / 4, 2.0, 0.0, 4 / 8, 2.0]) and not undefined
    values, undefined = j163_rqa.measures(plot, 3)
    assert np.allclose(values[1:], 0.0) and undefined


def test_line_lengths_match_a_brute_force_count_on_random_plots():
    rng = np.random.default_rng(0)
    for n in (2, 3, 7, 21, 50):
        upper = np.triu(rng.random((n, n)) < 0.4, 1)
        plot = upper | upper.T
        diagonal, vertical = brute_lines(plot)
        assert sorted(j163_rqa.diagonal_lines(plot).tolist()) == diagonal
        assert sorted(j163_rqa.vertical_lines(plot).tolist()) == vertical


def test_entropy_of_line_lengths():
    assert np.isclose(j163_rqa.entropy(np.array([2, 2, 3, 4])), -(0.5 * np.log(0.5) + 2 * 0.25 * np.log(0.25)))
    assert j163_rqa.entropy(np.array([5, 5, 5])) == 0.0


def own_measures(series: np.ndarray, q: float = 0.1, lmin: int = 2) -> np.ndarray:
    distance = j163_rqa.frame_distances([series], series.shape[1])[0]
    return j163_rqa.measures(j163_rqa.recurrence_plot(distance, j163_rqa.threshold([distance], q)), lmin)[0]


def test_periodic_series_is_deterministic_and_white_noise_is_not():
    t = np.arange(100)
    circle = np.c_[np.cos(2 * np.pi * t / 10), np.sin(2 * np.pi * t / 10)]
    noise = np.random.default_rng(1).standard_normal((100, 3))
    det = dict(zip(j163_rqa.NAMES, own_measures(circle)))["DET"]
    noise_det = dict(zip(j163_rqa.NAMES, own_measures(noise)))["DET"]
    assert det > 0.9 and noise_det < 0.3
    assert np.isclose(own_measures(circle)[0], own_measures(noise)[0], atol=0.02)  # both at the pooled rate q


def routes(seed: int, sizes=(10, 8, 6), passing: int = 15):
    """Failing routes that orbit with period 8 (periodic), sit still then jump (laminar) or wander (noise); passing noise."""
    rng = np.random.default_rng(seed)
    clouds, labels = [], []
    for g, size in enumerate(sizes):
        for _ in range(size):
            n = int(rng.integers(30, 51))
            t = np.arange(n)
            if g == 0:
                cloud = 3 * np.c_[np.cos(2 * np.pi * t / 8), np.sin(2 * np.pi * t / 8), np.zeros(n)]
            elif g == 1:
                cloud = np.repeat(rng.standard_normal((5, 3)) * 3, -(-n // 5), axis=0)[:n]
            else:
                cloud = rng.standard_normal((n, 3))
            clouds.append(cloud + 0.05 * rng.standard_normal((n, 3)))
            labels.append(g)
    clouds += [rng.standard_normal((50, 3)) for _ in range(passing)]
    labels += [-1] * passing
    return clouds, np.array(labels) >= 0, [f"r{i:02d}" for i in range(len(clouds))], np.array(labels)


def test_source_groups_planted_dynamics():
    for seed in range(3):
        clouds, failing, ids, labels = routes(seed)
        distances = j163_rqa.frame_distances(clouds, 3)
        axes, gaps, values, undefined, eps, partition = j163_rqa.source(distances, failing, ids, "t", 0.1, 2)
        rows = np.flatnonzero(failing)
        found = partition(3)
        truth = sorted(sorted(ids[i] for i in np.flatnonzero(labels == g)) for g in range(3))
        assert sorted(sorted(ids[rows[i]] for i in np.flatnonzero(found == c)) for c in np.unique(found)) == truth
        assert gaps.shape == (failing.sum(), failing.sum()) and values.shape == (len(ids), 6)


def test_source_reads_failing_routes_only_but_takes_eps_from_every_route():
    clouds, failing, ids, _ = routes(5)
    distances = j163_rqa.frame_distances(clouds, 3)
    first = j163_rqa.source(distances, failing, ids, "t", 0.1, 2)
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert first[0] and all(set(a["rollouts"]) <= failing_ids for a in first[0])
    assert first[0] == j163_rqa.source(distances, failing, ids, "t", 0.1, 2)[0]
    order = list(np.flatnonzero(failing)) + list(np.flatnonzero(~failing))[::-1]  # passing routes reordered
    again = j163_rqa.source([distances[i] for i in order], failing[order], [ids[i] for i in order], "t", 0.1, 2)
    assert again[0] == first[0] and np.array_equal(np.sort(again[4]), np.sort(first[4]))
    rows = np.flatnonzero(failing)
    alone = j163_rqa.source([distances[i] for i in rows], failing[rows], [ids[i] for i in rows], "t", 0.1, 2)
    assert alone[4][0] != first[4][0]  # passing routes enter eps (and the standardisation), never the axes


def test_per_route_threshold_fixes_every_route_recurrence_rate():
    clouds, failing, ids, _ = routes(2)
    distances = j163_rqa.frame_distances(clouds, 3)
    pooled = j163_rqa.source(distances, failing, ids, "t", 0.2, 2)
    own = j163_rqa.source(distances, failing, ids, "t", 0.2, 2, per_route=True)
    assert np.ptp(pooled[4]) == 0 and np.ptp(own[4]) > 0
    assert np.ptp(pooled[2][:, 0]) > 0.1  # pooled eps: the rate tracks how far each route moves
    assert np.allclose(own[2][:, 0], 0.2, atol=0.03)  # own eps: every route revisits at about q
