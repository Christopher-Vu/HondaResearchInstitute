import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j51_swd.py"
SPEC = importlib.util.spec_from_file_location("j51_swd", PATH)
j51 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j51)


def test_one_dimensional_w2_is_exact_for_unequal_sizes():
    a = np.sort(np.array([[0.0], [1.0]]), axis=0)
    assert j51.squared_w2_sorted(a, np.array([[0.0], [0.0], [1.0], [1.0]]))[0] == 0.0
    # {0, 1} against {0, 1, 2}: quantile pieces 0-1/3 (0 vs 0), 1/3-1/2 (0 vs 1), 1/2-2/3 (1 vs 1), 2/3-1 (1 vs 2)
    assert np.isclose(j51.squared_w2_sorted(a, np.array([[0.0], [1.0], [2.0]]))[0], 1 / 6 + 1 / 3)


def test_translation_gives_the_projected_shift():
    rng = np.random.default_rng(1)
    cloud, shift = rng.standard_normal((30, 4)), np.array([3.0, 0.0, -1.0, 2.0])
    d = j51.sliced_wasserstein_matrix([cloud, cloud + shift], projections=50, seed=0)
    directions = j51.random_directions(4, 50, 0)
    assert np.isclose(d[0, 1], np.sqrt(np.mean((directions @ shift) ** 2)))
    assert d[0, 0] == 0 and d[0, 1] == d[1, 0]


def test_clouds_with_one_mean_split_by_spread():
    rng = np.random.default_rng(2)
    clouds = [rng.standard_normal((int(rng.integers(21, 51)), 8)) * scale for scale in [0.2] * 6 + [3.0] * 6]
    clouds = [c - c.mean(0) for c in clouds]
    labels = j51.average_linkage_partition(j51.sliced_wasserstein_matrix(clouds, 200, 0))(2)
    assert len(set(labels[:6])) == 1 and len(set(labels[6:])) == 1 and labels[0] != labels[6]
