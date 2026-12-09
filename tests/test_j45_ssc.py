import importlib.util
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics import adjusted_rand_score

SPEC = importlib.util.spec_from_file_location(
    "j45", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j45_ssc.py")
j45 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j45)


def two_lines_through_origin(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Points spread far along two 1-d subspaces of R^6 that cross at the origin, so distance mixes them."""
    rng = np.random.default_rng(seed)
    directions = np.linalg.qr(rng.normal(size=(6, 2)))[0].T
    truth = np.repeat([0, 1], 30)
    spread = rng.uniform(-5, 5, size=60)
    x = spread[:, None] * directions[truth] + rng.normal(scale=0.02, size=(60, 6))
    return x, truth


def test_self_expression_has_zero_diagonal_and_stays_inside_each_subspace():
    x, truth = two_lines_through_origin()
    coef = j45.self_expression(j45.unit_rows(x), 20.0)
    assert np.all(np.diag(coef) == 0)
    across = np.abs(coef[truth[:, None] != truth[None, :]]).sum()
    assert across < 0.05 * np.abs(coef).sum()


def test_subspace_partition_recovers_lines_that_ward_mixes():
    x, truth = two_lines_through_origin()
    affinity = j45.subspace_affinity(j45.self_expression(j45.unit_rows(x), 20.0))
    assert adjusted_rand_score(truth, j45.subspace_partition(affinity, 0)(2)) == 1.0
    assert adjusted_rand_score(truth, fcluster(linkage(x, "ward"), t=2, criterion="maxclust")) < 0.5


def test_axes_follow_the_a2_schedule_from_the_partition():
    x, _ = two_lines_through_origin()
    failing = np.ones(60, bool)
    ids = [f"r{i}" for i in range(60)]
    affinity = j45.subspace_affinity(j45.self_expression(j45.unit_rows(x), 20.0))
    axes = j45.cache_methods.axes_from_partitions(j45.subspace_partition(affinity, 0), failing, ids, "t")
    groups = [frozenset(a["rollouts"]) for a in axes]
    assert len(groups) == len(set(groups)) >= 10
    assert len(axes[0]["rollouts"]) + len(axes[1]["rollouts"]) == 60
