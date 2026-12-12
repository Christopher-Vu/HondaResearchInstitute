import numpy as np
import pytest

from discovery import j103_wavelet


def square_wave(n: int, level: int) -> np.ndarray:
    """+1 for 2 ** (level - 1) frames, then -1 as long, counted back from the last frame, so it fits Haar's blocks."""
    from_end = np.arange(n)[::-1]
    return np.where(from_end // 2 ** (level - 1) % 2 == 0, -1.0, 1.0)


def test_white_noise_is_flat_and_a_square_wave_peaks_at_its_own_level_at_any_phase():
    noise = j103_wavelet.level_energy(np.random.default_rng(0).normal(size=(20000, 2)), 4)
    assert np.allclose(noise, 1, atol=0.05)
    assert np.allclose(j103_wavelet.level_energy(np.full((32, 2), 5.0), 4), 0)
    for level in range(1, 5):
        for shift in range(2 ** level):
            energy = j103_wavelet.level_energy(square_wave(400 + shift, level)[:400, None], 4)[:, 0]
            assert np.argmax(energy) == level - 1
            assert np.allclose(energy, j103_wavelet.level_energy(square_wave(400, level)[:, None], 4)[:, 0], rtol=0.05)


def test_level_energy_matches_a_direct_window_sum_and_needs_sixteen_frames():
    x = np.random.default_rng(1).normal(size=(21, 3))
    direct = [np.mean([((x[t - 2 ** (j - 1):t].sum(0) - x[t - 2 ** j:t - 2 ** (j - 1)].sum(0)) / np.sqrt(2 ** j)) ** 2
                       for t in range(2 ** j, 22)], axis=0) for j in range(1, 5)]
    assert np.allclose(j103_wavelet.level_energy(x, 4), direct)
    with pytest.raises(ValueError):
        j103_wavelet.level_energy(np.ones((15, 1)), 4)


def planted(seed: int, level: int = 3, amplitude: float = 4.0):
    """60 routes of 6-dim white noise, 21 to 50 frames; 8 of them carry a sine along one random direction, with a period
    of 2 ** level * sqrt(2) frames (the middle of that level's band) and a random phase. At amplitude 2 Ward isolates
    the 8 in only 0 to 3 of 5 draws per level, so a scale effect must be strong to become an axis."""
    rng = np.random.default_rng(seed)
    direction = rng.normal(size=6)
    direction /= np.linalg.norm(direction)
    sequences = []
    for r in range(60):
        n = int(rng.integers(21, 51))
        noise = rng.normal(size=(n, 6))
        if r < 8:
            wave = np.sin(2 * np.pi * np.arange(n) / (2 ** level * np.sqrt(2)) + rng.uniform(0, 2 * np.pi))
            noise += amplitude * wave[:, None] * direction
        sequences.append(noise)
    return sequences, [f"r{i:02d}" for i in range(60)]


def test_a_planted_scale_is_an_axis_and_its_own_level():
    carriers = {f"r{i:02d}" for i in range(8)}
    for level in range(1, 5):
        for seed in range(5):
            sequences, ids = planted(seed, level)
            axes, points = j103_wavelet.wavelet_axes(sequences, np.ones(60, bool), ids, "t")
            assert any(set(a["rollouts"]) == carriers for a in axes[:4])
            gap = (points[:8].mean(0) - points[8:].mean(0)).reshape(4, 6).mean(1)
            assert np.argmax(gap) == level - 1


def test_axes_are_failing_only_deterministic_and_distinct():
    sequences, ids = planted(1, level=1)
    failing = np.array([True] * 40 + [False] * 20)
    runs = [j103_wavelet.wavelet_axes(sequences, failing, ids, "t")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == j103_wavelet.BUDGET
    assert set().union(*groups) <= set(ids[:40])


def test_level_eta2_and_failing_difference_point_at_the_planted_level():
    sequences, ids = planted(2)
    _, points = j103_wavelet.wavelet_axes(sequences, np.ones(60, bool), ids, "t")
    assert np.argmax(j103_wavelet.level_eta2(points, 4, cut=2)) == 2
    difference = j103_wavelet.failing_minus_passing(sequences, np.arange(60) < 8, 4)
    assert np.argmax(difference) == 2 and difference[2] > 1


def test_partition_sizes_cover_every_route_at_each_cut():
    sequences, ids = planted(3)
    _, points = j103_wavelet.wavelet_axes(sequences, np.ones(60, bool), ids, "t")
    sizes = j103_wavelet.partition_sizes(points, range(2, 6))
    assert list(sizes) == ["2", "3", "4", "5"] and all(sum(v) == 60 and len(v) == int(k) for k, v in sizes.items())


def test_shape_ignores_how_much_a_route_moves_and_keeps_a_planted_scale():
    """Half the routes 3 times louder: the plain profile then never isolates the carriers (0 of 20 draws); the shape
    profile does in 17 of 20 at amplitude 6 (2 to 5 of 5 per level; 12 of 20 at amplitude 4)."""
    sequences, _ = planted(4, level=2)
    louder = [s * (3.0 if i % 2 else 1.0) for i, s in enumerate(sequences)]
    assert np.allclose(j103_wavelet.profiles(sequences, 4, shape=True), j103_wavelet.profiles(louder, 4, shape=True))
    assert not np.allclose(j103_wavelet.profiles(sequences, 4), j103_wavelet.profiles(louder, 4))
    carriers = {f"r{i:02d}" for i in range(8)}
    hits = {True: 0, False: 0}
    for level in range(1, 5):
        for seed in range(5):
            sequences, ids = planted(seed, level, amplitude=6.0)
            louder = [s * (3.0 if i % 2 else 1.0) for i, s in enumerate(sequences)]
            for shape in hits:
                axes = j103_wavelet.wavelet_axes(louder, np.ones(60, bool), ids, "t", shape=shape)[0]
                hits[shape] += any(set(a["rollouts"]) == carriers for a in axes[:4])
    assert hits[True] >= 15 and hits[False] == 0
