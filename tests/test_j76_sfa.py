import numpy as np

from discovery import j76_sfa


def planted(seed: int):
    """60 routes of 6-dim white noise (fast); 8 of them drift slowly along one direction to a level of 3 at the end."""
    rng = np.random.default_rng(seed)
    direction = rng.normal(size=6)
    direction /= np.linalg.norm(direction)
    sequences = []
    for r in range(60):
        n = int(rng.integers(21, 51))
        noise = rng.normal(size=(n, 6))
        sequences.append(noise + (np.linspace(0, 3, n)[:, None] * direction if r < 8 else 0.0))
    return sequences, [f"r{i}" for i in range(60)], direction


def test_features_are_white_and_slowest_first():
    sequences, _, _ = planted(0)
    mean, projection, slowness = j76_sfa.fit_sfa(sequences)
    slow = np.concatenate(sequences) @ projection - mean @ projection
    assert np.allclose(np.cov(slow, rowvar=False), np.eye(6), atol=1e-8)
    assert np.all(np.diff(slowness) >= 0) and slowness[0] < slowness[1] - 0.3  # white noise sits at 2


def test_a_planted_slow_drift_is_the_slowest_feature_and_an_axis():
    for seed in range(5):
        sequences, ids, direction = planted(seed)
        _, projection, _ = j76_sfa.fit_sfa(sequences)
        pattern = np.linalg.pinv(projection)[0]
        assert abs(pattern @ direction) / np.linalg.norm(pattern) > 0.9
        axes, _, _ = j76_sfa.sfa_axes(sequences, np.ones(60, bool), ids, "t", features=1, late=10, summary="late")
        carriers = {f"r{i}" for i in range(8)}
        assert any(set(a["rollouts"]) == carriers for a in axes[:4])


def test_summaries_and_axes_are_deterministic_and_distinct():
    sequences, ids, _ = planted(1)
    mean, projection, _ = j76_sfa.fit_sfa(sequences)
    late = j76_sfa.summaries(sequences, mean, projection, 2, 10)
    drift = j76_sfa.summaries(sequences, mean, projection, 2, 10, "drift")
    first = (sequences[0] - mean) @ projection[:, :2]
    assert np.allclose(late[0], first[-10:].mean(0)) and np.allclose(drift[0], first[-1] - first[0])
    runs = [j76_sfa.sfa_axes(sequences, np.ones(60, bool), ids, "t", 2, 10, "late")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == 10
