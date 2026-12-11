import numpy as np
from scipy.linalg import logm

from discovery import j83_spd


def planted(seed: int):
    """60 routes of zero-mean 6-dim Gaussian frames; 8 of them have components 0 and 1 correlated at 0.9 (same unit
    variances, same zero mean), the rest are white. Only the cross-channel correlation tells the carriers apart."""
    rng = np.random.default_rng(seed)
    correlated = np.eye(6)
    correlated[0, 1] = correlated[1, 0] = 0.9
    root = np.linalg.cholesky(correlated)
    sequences = []
    for r in range(60):
        frames = rng.normal(size=(int(rng.integers(21, 51)), 6))
        sequences.append(frames @ root.T if r < 8 else frames)
    return sequences, [f"r{i}" for i in range(60)]


def test_tangent_distance_is_the_log_euclidean_distance():
    rng = np.random.default_rng(0)
    a, b = (m @ m.T + 0.1 * np.eye(5) for m in rng.normal(size=(2, 5, 5)))
    logs = j83_spd.log_spd(np.stack([a, b]), 0.0)
    assert np.allclose(logs[0], logm(a).real, atol=1e-8) and np.allclose(logs[1], logm(b).real, atol=1e-8)
    points = j83_spd.tangent(logs)
    assert points.shape == (2, 15)
    assert np.isclose(np.linalg.norm(points[0] - points[1]), np.linalg.norm(logs[0] - logs[1]))


def test_covariance_uses_the_last_window_about_its_own_mean_and_eps_is_shared():
    sequences, _ = planted(0)
    covariances = j83_spd.route_covariances([s + 5.0 for s in sequences], 20)
    assert np.allclose(covariances[0], np.cov(sequences[0][-20:], rowvar=False))
    whole = j83_spd.route_covariances(sequences, 0)
    assert np.allclose(whole[0], np.cov(sequences[0], rowvar=False))
    eps = j83_spd.shrinkage(covariances, 0.1)
    assert np.isclose(eps, 0.1 * np.mean([np.trace(c) for c in covariances]) / 6)


def test_a_planted_correlation_group_with_the_same_mean_is_an_axis():
    for seed in range(5):
        sequences, ids = planted(seed)
        axes, _, _, _ = j83_spd.spd_axes(sequences, np.ones(60, bool), ids, "t", window=20, shrink=0.1)
        carriers = {f"r{i}" for i in range(8)}  # all 8 carriers and at most 2 others, as j74's test
        assert any(set(a["rollouts"]) >= carriers and len(a["rollouts"]) <= 10 for a in axes[:4])


def test_axes_are_failing_only_deterministic_and_distinct():
    sequences, ids = planted(1)
    failing = np.arange(60) % 4 != 3
    runs = [j83_spd.spd_axes(sequences, failing, ids, "t", 20, 0.1)[0] for _ in range(2)]
    assert runs[0] == runs[1]
    allowed = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= allowed for a in runs[0])
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == 10
