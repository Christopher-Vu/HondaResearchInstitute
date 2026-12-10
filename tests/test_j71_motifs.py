import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).parents[1] / "docs/research/experiments/f2d-dev-simlingo/j71_motifs.py"
SPEC = importlib.util.spec_from_file_location("j71_motifs", PATH)
j71 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j71)


def planted(seed: int, carriers: int = 6):
    """60 routes of 30 to 40 frames in 4 dimensions (random walks); 20 fail. A 10-frame shape is added at a random
    place in the first `carriers` failing routes and in no passing route."""
    rng = np.random.default_rng(seed)
    shape = np.cumsum(rng.normal(size=(10, 4)), axis=0) * 3.0
    sequences = [np.cumsum(rng.normal(size=(int(rng.integers(30, 41)), 4)), axis=0) for _ in range(60)]
    for r in range(carriers):
        s = int(rng.integers(0, len(sequences[r]) - 10))
        sequences[r][s:s + 10] = shape + sequences[r][s] + 0.1 * rng.normal(size=(10, 4))
    failing = np.arange(60) < 20
    return sequences, failing, [f"r{i}" for i in range(60)]


def test_windows_end_at_the_last_frame_and_are_z_normalised():
    assert j71.window_starts(14, 10, 2) == [0, 2, 4]
    assert j71.window_starts(15, 10, 2) == [1, 3, 5]
    assert j71.window_starts(9, 10, 2) == []
    w = j71.znorm(np.random.default_rng(0).normal(size=(10, 4)) + 5.0)
    assert np.allclose(w.mean(0), 0.0) and np.isclose(np.sqrt(np.mean(w * w)), 1.0)


def test_route_distances_take_each_routes_nearest_window_and_skip_the_own_route():
    windows = np.array([[0.0, 0.0], [3.0, 0.0], [1.0, 0.0], [0.0, 5.0]])
    owner = np.array([0, 0, 1, 2])
    d = j71.route_distances(windows, owner, 3, np.array([0, 1]))
    assert np.isinf(d[:, 0]).all()
    assert np.allclose(d[:, 1:], [[1.0, 5.0], [2.0, np.sqrt(34.0)]])


def test_planted_motif_is_the_first_axis():
    """In 10 of 10 draws the first contrast motif holds the carriers. With stride 1 it holds all 6; with stride 2 a
    carrier whose shape starts off the window grid can fall outside the radius, so at least 4. The median radius is
    loose on random walks: up to 8 of the 14 other failing routes join (seed 9, stride 2)."""
    carriers = {f"r{i}" for i in range(6)}
    for seed in range(10):
        sequences, failing, ids = planted(seed)
        for stride, least in ((1, 6), (2, 4)):
            axes, info = j71.motif_axes(sequences, failing, ids, "t", stride=stride)
            first = set(axes[0]["rollouts"])
            assert len(carriers & first) >= least and len(first - carriers) <= 8
            assert info["motif_d_fail"][0] < info["motif_d_pass"][0]


def test_axes_are_failing_distinct_and_deterministic():
    sequences, failing, ids = planted(3)
    axes, _ = j71.motif_axes(sequences, failing, ids, "t")
    assert axes == j71.motif_axes(sequences, failing, ids, "t")[0]
    groups = [set(a["rollouts"]) for a in axes]
    assert all(g <= {f"r{i}" for i in range(20)} and len(g) >= 2 for g in groups)
    assert all(len(a & b) / len(a | b) < 0.8 for i, a in enumerate(groups) for b in groups[i + 1:])


def test_exclusion_zone_keeps_one_motif_per_stretch_of_a_route():
    """With the exclusion zone no two motifs come from overlapping windows of the same route."""
    for seed in range(5):
        sequences, failing, ids = planted(seed)
        axes, _ = j71.motif_axes(sequences, failing, ids, "t", stride=1, exclusion=True)
        spots = [(a["name"].split()[4], int(a["name"].split()[6])) for a in axes]
        assert all(not (r == q and abs(e - f) < 10) for i, (r, e) in enumerate(spots) for q, f in spots[i + 1:])
