import numpy as np
from scipy.spatial.distance import cdist

from discovery import j76_sfa, j78_diffusion


def planted(seed: int) -> tuple[np.ndarray, list[str]]:
    """8 routes in a tight group (sd 0.05) inside the edge of one of three diffuse clouds of 50 (sd 1) in 6 dims."""
    rng = np.random.default_rng(seed)
    clouds = [centre + rng.normal(size=(50, 6)) for centre in (np.zeros(6), 6 * np.eye(6)[0], 6 * np.eye(6)[1])]
    tight = 1.5 * np.eye(6)[2] + 0.05 * rng.normal(size=(8, 6))
    points = np.concatenate([tight] + clouds)
    return points, [f"r{i}" for i in range(len(points))]


CARRIERS = {f"r{i}" for i in range(8)}


def best_jaccard(axes: list[dict]) -> float:
    return max(len(set(a["rollouts"]) & CARRIERS) / len(set(a["rollouts"]) | CARRIERS) for a in axes)


def test_affinity_uses_each_points_kth_neighbour_scale():
    points, _ = planted(0)
    affinity, sigma = j78_diffusion.self_tuning_affinity(points, 7)
    distance = cdist(points, points)
    assert np.allclose(sigma, np.sort(distance, axis=1)[:, 7])
    assert np.allclose(affinity, affinity.T) and np.allclose(np.diag(affinity), 1.0)
    assert np.isclose(affinity[0, 9], np.exp(-distance[0, 9] ** 2 / (sigma[0] * sigma[9])))
    assert sigma[:8].max() < 0.5 < sigma[8:].min()  # the tight group gets the small scales


def test_coordinates_are_the_walks_right_eigenvectors_without_the_trivial_one():
    points, _ = planted(1)
    affinity, _ = j78_diffusion.self_tuning_affinity(points, 7)
    psi, values = j78_diffusion.diffusion_coordinates(affinity, 4, 2)
    walk = affinity / affinity.sum(1, keepdims=True)
    phi = psi / values[:4] ** 2
    assert np.allclose(walk @ phi, phi * values[:4], atol=1e-8)
    assert np.all(np.diff(values) <= 0) and values[0] < 1 - 1e-6
    stationary = affinity.sum(1) / affinity.sum()
    assert np.allclose(stationary @ phi, 0, atol=1e-8)  # orthogonal to the constant vector
    assert np.allclose((phi ** 2 * stationary[:, None]).sum(0), 1.0)


def test_two_components_split_on_the_first_coordinate():
    blocks = np.zeros((10, 10))
    blocks[:4, :4] = blocks[4:, 4:] = 0.5
    np.fill_diagonal(blocks, 1.0)
    psi, values = j78_diffusion.diffusion_coordinates(blocks, 1, 1)
    assert np.isclose(values[0], 1.0)
    assert np.ptp(psi[:4, 0]) < 1e-8 and np.ptp(psi[4:, 0]) < 1e-8 and abs(psi[0, 0] - psi[4, 0]) > 1


def test_a_planted_tight_group_is_an_axis_where_plain_ward_merges_it():
    for seed in range(5):
        points, ids = planted(seed)
        axes = j78_diffusion.diffusion_axes(points, ids, "t", k=7, t=1, coords=10)[0]
        assert any(set(a["rollouts"]) == CARRIERS for a in axes[:3])
        assert best_jaccard(j76_sfa.ward_axes(points, ids, "plain")) < 0.6


def test_axes_are_failing_only_deterministic_and_distinct():
    points, ids = planted(2)
    passing = np.random.default_rng(9).normal(size=(30, 6))
    sequences = [p + 0.01 * np.random.default_rng(i).normal(size=(12, 6)) for i, p in
                 enumerate(np.concatenate([points, passing]))]
    all_ids = ids + [f"pass{i}" for i in range(30)]
    failing = np.array([True] * len(ids) + [False] * 30)
    route_points, failing_ids = j78_diffusion.failing_route_points(sequences, failing, all_ids)
    assert failing_ids == ids and np.allclose(route_points[3], sequences[3].mean(0))
    runs = [j78_diffusion.diffusion_axes(route_points, failing_ids, "t", 7, 1, 10)[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == 10
    assert set().union(*groups) <= set(ids)
