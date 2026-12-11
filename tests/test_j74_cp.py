import numpy as np

from discovery import j74_cp


def test_resample_keeps_the_end_frames_and_interpolates_between():
    seq = np.arange(10.0)[:, None] * np.array([[1.0, -2.0]])
    out = j74_cp.resample(seq, 4)
    assert out.shape == (4, 2)
    assert np.allclose(out[[0, -1]], seq[[0, -1]]) and np.allclose(out[1], [3.0, -6.0])


def test_als_recovers_an_exact_rank_three_tensor():
    rng = np.random.default_rng(0)
    factors = [rng.normal(size=(n, 3)) for n in (30, 12, 8)]
    tensor = j74_cp.reconstruct(np.ones(3), factors)
    weights, found, fit, _ = j74_cp.cp_als(tensor, 3)
    assert fit > 0.999
    assert np.all(np.diff(weights) <= 0)
    assert np.allclose(np.linalg.norm(found[1], axis=0), 1.0)


def planted(seed: int):
    """60 routes, 20 frames, 6 components of noise; 8 routes carry one time-by-component pattern."""
    rng = np.random.default_rng(seed)
    sequences = [rng.normal(size=(int(rng.integers(21, 51)), 6)) for _ in range(60)]
    pattern = np.outer(np.sin(np.linspace(0, np.pi, 20)), rng.normal(size=6)) * 3.0
    for r in range(8):
        sequences[r] = j74_cp.resample(sequences[r], 20) + pattern
    return sequences, [f"r{i}" for i in range(60)]


def test_a_planted_shared_pattern_is_the_first_axis():
    for seed in range(5):
        sequences, ids = planted(seed)
        _, factors, _, _ = j74_cp.cp_als(j74_cp.route_tensor(sequences, 20), 4)
        axes = j74_cp.factor_axes(factors[0], ids, "t")
        first = set(axes[0]["rollouts"])
        assert {f"r{i}" for i in range(8)} <= first and len(first) <= 10


def test_axes_are_distinct_and_deterministic():
    sequences, ids = planted(0)
    tensor = j74_cp.route_tensor(sequences, 20)
    runs = [j74_cp.factor_axes(j74_cp.cp_als(tensor, 5)[1][0], ids, "t") for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) and all(len(g) >= 2 for g in groups)


def test_scale_gives_each_component_unit_rms():
    sequences, _ = planted(0)
    tensor = j74_cp.route_tensor([s * np.arange(1, 7) for s in sequences], 20, scale=True)
    assert np.allclose(np.sqrt(np.mean(tensor * tensor, axis=(0, 1))), 1.0)
    assert np.allclose(tensor.mean(0), 0.0)
