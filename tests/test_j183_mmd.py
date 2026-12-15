import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist

from discovery import j183_mmd


def clouds_of(seed: int, n: int = 6, dims: int = 4):
    rng = np.random.default_rng(seed)
    return [rng.standard_normal((int(rng.integers(5, 12)), dims)) + rng.standard_normal(dims) for _ in range(n)]


def brute_mmd2(x: np.ndarray, y: np.ndarray, sigma: float) -> float:
    k = lambda a, b: np.exp(-((a[:, None, :] - b[None, :, :]) ** 2).sum(-1) / (2 * sigma ** 2)).mean()
    return k(x, x) + k(y, y) - 2 * k(x, y)


def test_route_gram_and_mmd_match_the_brute_force_v_statistic_for_unequal_frame_counts():
    clouds, sigma = clouds_of(0), 1.7
    rows = [0, 2, 3, 5]
    gram = j183_mmd.route_gram(clouds, rows, sigma, chunk=7) + 1.0
    for a, i in enumerate(rows):
        for b, j in enumerate(rows):
            block = np.exp(-((clouds[i][:, None] - clouds[j][None]) ** 2).sum(-1) / (2 * sigma ** 2)).mean()
            assert np.isclose(gram[a, b], block, atol=1e-12)
    distance = j183_mmd.mmd_distance(gram - 1.0)
    for a, i in enumerate(rows):
        for b, j in enumerate(rows):
            assert np.isclose(distance[a, b] ** 2, max(brute_mmd2(clouds[i], clouds[j], sigma), 0), atol=1e-10)
    assert np.allclose(np.diag(distance), 0) and np.allclose(distance, distance.T) and (distance >= 0).all()


def test_a_cloud_is_at_zero_from_a_copy_of_itself():
    cloud = clouds_of(1)[0]
    distance = j183_mmd.mmd_distance(j183_mmd.route_gram([cloud, cloud.copy()], [0, 1], 0.9))
    assert distance[0, 1] < 1e-7


def test_at_a_large_bandwidth_mmd_squared_times_sigma_squared_is_the_squared_mean_distance():
    clouds = clouds_of(2)
    rows = range(len(clouds))
    sigma = 1000.0 * j183_mmd.median_heuristic(clouds, rows)
    distance = j183_mmd.mmd_distance(j183_mmd.route_gram(clouds, rows, sigma))
    means = np.stack([c.mean(0) for c in clouds])
    expected = ((means[:, None] - means[None]) ** 2).sum(-1)
    upper = np.triu_indices(len(clouds), 1)
    assert np.allclose(distance[upper] ** 2 * sigma ** 2, expected[upper], rtol=1e-4)


def test_ward_on_the_mmd_at_a_large_bandwidth_gives_ward_on_the_means():
    rng = np.random.default_rng(3)
    clouds = [rng.standard_normal((int(rng.integers(21, 51)), 5)) * 0.5 + rng.standard_normal(5) * 2 for _ in range(30)]
    rows = range(len(clouds))
    sigma = j183_mmd.GATE_SCALE * j183_mmd.median_heuristic(clouds, rows)
    ids = [f"r{i}" for i in rows]
    axes, partition = j183_mmd.source(j183_mmd.mmd_distance(j183_mmd.route_gram(clouds, rows, sigma)), ids, "t")
    means = np.stack([c.mean(0) for c in clouds])
    tree = linkage(means, method="ward")
    for k in range(2, 13):
        mine, theirs = partition(k), fcluster(tree, t=k, criterion="maxclust")
        assert len({(a, b) for a, b in zip(mine, theirs)}) == len(set(mine)) == len(set(theirs))


def test_clouds_with_one_mean_and_three_shapes_are_grouped_back_by_ward_on_the_mmd():
    rng = np.random.default_rng(4)
    shapes = {"tight": lambda n: rng.standard_normal((n, 3)) * 0.2,
              "bimodal": lambda n: rng.standard_normal((n, 3)) * 0.2 + np.outer(rng.choice([-2.0, 2.0], n), [1, 0, 0]),
              "wide": lambda n: rng.uniform(-3, 3, (n, 3))}
    clouds, truth = [], []
    for label, (name, draw) in enumerate(shapes.items()):
        for _ in range(8):
            c = draw(int(rng.integers(21, 51)))
            clouds.append(c - c.mean(0))  # every cloud has mean exactly 0, so the means cannot tell them apart
            truth.append(label)
    rows = range(len(clouds))
    sigma = j183_mmd.median_heuristic(clouds, rows)
    distance = j183_mmd.mmd_distance(j183_mmd.route_gram(clouds, rows, sigma))
    _, partition = j183_mmd.source(distance, [f"r{i}" for i in rows], "t")
    labels = partition(3)
    assert len({(a, b) for a, b in zip(labels, truth)}) == 3
    assert np.allclose(np.stack([c.mean(0) for c in clouds]), 0)


def test_the_median_heuristic_is_the_median_over_all_pairs_of_distinct_frames():
    clouds = clouds_of(5)
    rows = [1, 2, 4]
    frames = np.concatenate([clouds[i] for i in rows])
    assert np.isclose(j183_mmd.median_heuristic(clouds, rows, chunk=4), np.median(pdist(frames)), rtol=1e-6)


def test_the_rule_picks_the_largest_scale_that_passes_both_lines():
    entry = lambda rho, stab: {"spearman_with_m15_distance": rho, "stability": stab}
    assert j183_mmd.pick({4.0: entry(0.97, 1.0), 2.0: entry(0.93, 0.9), 1.0: entry(0.85, 0.8),
                          0.5: entry(0.6, 0.7), 0.25: entry(0.3, 0.2)}) == 1.0
    assert j183_mmd.pick({4.0: entry(0.97, 1.0), 1.0: entry(0.85, 0.5), 0.5: entry(0.6, 0.65)}) == 0.5
    assert j183_mmd.pick({4.0: entry(0.95, 1.0), 1.0: entry(0.91, 0.9)}) is None
    assert j183_mmd.pick({1.0: entry(0.9, 0.6)}) == 1.0


def test_the_source_is_deterministic_and_lists_only_the_given_routes():
    clouds = clouds_of(6, n=14)
    rows = range(len(clouds))
    distance = j183_mmd.mmd_distance(j183_mmd.route_gram(clouds, rows, 2.0))
    ids = [f"r{i}" for i in rows]
    first, _ = j183_mmd.source(distance, ids, "t")
    again, _ = j183_mmd.source(distance.copy(), ids, "t")
    assert first == again and len(first) <= j183_mmd.BUDGET
    assert set().union(*(set(a["rollouts"]) for a in first)) <= set(ids)


def test_the_normalised_distance_is_the_distance_between_unit_length_embeddings():
    clouds, sigma = clouds_of(7), 1.3
    rows = range(len(clouds))
    shifted = j183_mmd.route_gram(clouds, rows, sigma)
    gram = shifted + 1.0
    distance = j183_mmd.normalised_distance(shifted)
    for i in rows:
        for j in rows:
            cosine = gram[i, j] / np.sqrt(gram[i, i] * gram[j, j])
            assert np.isclose(distance[i, j], np.sqrt(max(2 - 2 * cosine, 0)), atol=1e-7)
    assert np.allclose(np.diag(distance), 0) and (distance <= np.sqrt(2) + 1e-12).all()


def test_with_no_shared_mass_the_normalised_distance_ignores_how_concentrated_each_route_is():
    rng = np.random.default_rng(8)
    tight, loose = rng.standard_normal((30, 3)) * 0.01, rng.standard_normal((30, 3)) * 0.5
    far = rng.standard_normal((30, 3)) * 0.5 + 100.0
    shifted = j183_mmd.route_gram([tight, loose, far], range(3), 0.3)
    plain, normalised = j183_mmd.mmd_distance(shifted), j183_mmd.normalised_distance(shifted)
    assert not np.isclose(plain[0, 2], plain[1, 2], rtol=0.1)  # the plain MMD ranks by each route's own concentration
    assert np.isclose(normalised[0, 2], np.sqrt(2)) and np.isclose(normalised[1, 2], np.sqrt(2))
