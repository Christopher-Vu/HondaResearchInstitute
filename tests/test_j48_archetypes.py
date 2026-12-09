import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "j48", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py")
j48 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j48)

CORNERS = np.array([[0.0, 0.0, 0.0], [10.0, 0.0, 1.0], [0.0, 8.0, -1.0]])


def triangle(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Convex mixes of three corners, with each corner itself in the sample and a cluster near each corner."""
    rng = np.random.default_rng(seed)
    weights = rng.dirichlet([0.3, 0.3, 0.3], size=90)
    return np.vstack([CORNERS, weights @ CORNERS]), np.concatenate([[0, 1, 2], weights.argmax(1)])


def test_archetypes_are_the_corners_and_weights_are_convex():
    x, _ = triangle()
    a, b, residual = j48.archetypes(x, 3)
    found = b @ x
    assert np.allclose(a.sum(1), 1) and (a >= 0).all() and np.allclose(b.sum(1), 1) and (b >= 0).all()
    assert max(np.min(np.linalg.norm(found - c, axis=1)) for c in CORNERS) < 0.05
    assert residual < 1e-3


def test_dominant_archetype_groups_routes_by_their_nearest_corner():
    x, truth = triangle()
    labels = j48.archetype_partition(x, {})(3)
    agree = max(np.mean(labels == np.array(perm)[truth]) for perm in
                ([0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]))
    assert agree > 0.95


def test_axes_follow_the_a2_schedule():
    rng = np.random.default_rng(1)
    x = rng.dirichlet([0.3] * 8, size=120) @ (10 * np.eye(8))
    fits: dict = {}
    ids = [f"r{i}" for i in range(len(x))]
    axes = j48.cache_methods.axes_from_partitions(j48.archetype_partition(x, fits), np.ones(len(x), bool), ids, "t")
    assert len({frozenset(a["rollouts"]) for a in axes}) == len(axes) >= 10
    assert sorted(fits)[:3] == [2, 3, 5]


def test_corner_threshold_leaves_mixed_routes_out_of_every_axis():
    x, _ = triangle()
    centre = CORNERS.mean(0)
    x = np.vstack([x, centre])
    ids = [f"r{i}" for i in range(len(x))]
    axes = j48.cache_methods.axes_from_partitions(j48.archetype_partition(x, {}, 0.5), np.ones(len(x), bool), ids, "t",
                                                  cuts=(3,), budget=3)
    assert all(ids[-1] not in a["rollouts"] for a in axes)
    assert {"r0", "r1", "r2"} <= set().union(*(a["rollouts"] for a in axes))
