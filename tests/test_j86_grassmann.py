import numpy as np
from scipy.linalg import subspace_angles

from discovery import j86_grassmann


def planted(seed: int):
    """60 routes of 8-dim frames, each spanning a 3-dim subspace plus small isotropic noise. The first 8 share one
    subspace; every other route has its own random one. Every route is centred to zero mean and scaled to the same
    total variance, so only the subspace tells the 8 apart."""
    rng = np.random.default_rng(seed)
    shared = np.linalg.qr(rng.normal(size=(8, 3)))[0]
    sequences = []
    for r in range(60):
        basis = shared if r < 8 else np.linalg.qr(rng.normal(size=(8, 3)))[0]
        n = int(rng.integers(21, 51))
        frames = rng.normal(size=(n, 3)) @ basis.T + 0.05 * rng.normal(size=(n, 8))
        frames -= frames.mean(0)
        sequences.append(frames / np.sqrt((frames ** 2).sum() / n))
    return sequences, [f"r{i}" for i in range(60)]


def test_projector_distance_is_sqrt2_times_the_projection_distance():
    rng = np.random.default_rng(0)
    bases = np.stack([np.linalg.qr(rng.normal(size=(7, 3)))[0] for _ in range(2)])
    points = j86_grassmann.projector_coordinates(bases)
    assert points.shape == (2, 28)
    projectors = bases @ bases.transpose(0, 2, 1)
    gap = np.linalg.norm(points[0] - points[1])
    assert np.isclose(gap, np.linalg.norm(projectors[0] - projectors[1]))
    assert np.isclose(gap, np.sqrt(2.0) * np.linalg.norm(np.sin(subspace_angles(bases[0], bases[1]))))


def test_subspace_ignores_frame_order_offset_scale_and_basis():
    sequences, _ = planted(0)
    route = sequences[9]
    variants = [route, route[::-1], 3.0 * route + 7.0, route[np.random.default_rng(1).permutation(len(route))]]
    bases, spectra = j86_grassmann.route_subspaces(variants, 3, 0)
    points = j86_grassmann.projector_coordinates(bases)
    assert np.allclose(points, points[0], atol=1e-9) and np.allclose(spectra, spectra[0])
    assert np.allclose(bases.transpose(0, 2, 1) @ bases, np.eye(3))
    last, _ = j86_grassmann.route_subspaces([route], 3, 20)
    alone, _ = j86_grassmann.route_subspaces([route[-20:]], 3, 0)
    assert np.allclose(j86_grassmann.projector_coordinates(last), j86_grassmann.projector_coordinates(alone))


def test_a_planted_subspace_group_with_the_same_mean_and_variance_is_an_axis():
    for seed in range(5):
        sequences, ids = planted(seed)
        assert np.allclose([s.mean(0) for s in sequences], 0.0)
        assert np.allclose([(s ** 2).sum() / len(s) for s in sequences], 1.0)
        axes = j86_grassmann.grassmann_axes(sequences, np.ones(60, bool), ids, "t", 3, 0)[0]
        assert {f"r{i}" for i in range(8)} in [set(a["rollouts"]) for a in axes[:2]]


def test_axes_are_failing_only_deterministic_and_distinct():
    sequences, ids = planted(1)
    failing = np.arange(60) % 4 != 3
    runs = [j86_grassmann.grassmann_axes(sequences, failing, ids, "t", 3, 0)[0] for _ in range(2)]
    assert runs[0] == runs[1]
    allowed = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= allowed for a in runs[0])
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == 10
