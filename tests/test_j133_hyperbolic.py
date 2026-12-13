import numpy as np
import torch

from discovery import j133_hyperbolic as j133


def balanced_tree(branching: int = 3, depth: int = 4) -> tuple[np.ndarray, list[list[int]]]:
    """Edges of a balanced tree (node 0 the root) and its nodes level by level."""
    edges, levels = [], [[0]]
    for _ in range(depth):
        level = []
        for parent in levels[-1]:
            for _ in range(branching):
                child = sum(map(len, levels)) + len(level)
                edges.append((parent, child))
                level.append(child)
        levels.append(level)
    return np.array(edges), levels


def as_groups(labels: np.ndarray, members: np.ndarray) -> list[list[int]]:
    return sorted(sorted(members[labels == c].tolist()) for c in np.unique(labels))


def test_balanced_tree_leaves_are_grouped_by_subtree():
    edges, levels = balanced_tree()
    n, leaves = sum(map(len, levels)), np.array(levels[-1])
    embedding, loss = j133.fit_poincare(n, edges)
    failing = np.zeros(n, bool)
    failing[leaves] = True
    ids = [f"r{i:03d}" for i in range(n)]
    axes, partition = j133.average_linkage_axes(j133.pairwise_distances(embedding), failing, ids, "t")
    subtrees = lambda size: [leaves[i:i + size].tolist() for i in range(0, len(leaves), size)]
    assert as_groups(partition(3), leaves) == subtrees(27)  # the root's 3 subtrees
    assert as_groups(partition(9), leaves) == subtrees(9)  # its 9 grandchildren's
    assert all([ids[i] for i in group] in [a["rollouts"] for a in axes] for group in subtrees(27))
    radius = np.linalg.norm(embedding, axis=1)
    assert radius[0] < radius[leaves].min()  # the root sits nearest the centre
    assert loss < 0.5


def test_poincare_distance_matches_its_closed_form():
    rng = np.random.default_rng(3)
    u, v = (torch.from_numpy(rng.uniform(-0.5, 0.5, size=(50, 4))) for _ in range(2))
    gap, nu, nv = ((u - v) ** 2).sum(-1), (u ** 2).sum(-1), (v ** 2).sum(-1)
    expected = np.arccosh(1 + 2 * gap.numpy() / ((1 - nu.numpy()) * (1 - nv.numpy())))
    assert np.allclose(j133.poincare_distance(u, v).numpy(), expected, atol=1e-12)
    radius = torch.tensor([0.1, 0.5, 0.9, 0.999])
    origin = torch.zeros(4, 3, dtype=torch.float64)
    on_axis = torch.zeros(4, 3, dtype=torch.float64)
    on_axis[:, 0] = radius
    assert np.allclose(j133.poincare_distance(origin, on_axis).numpy(), 2 * np.arctanh(radius.numpy()), atol=1e-9)
    a, b = torch.tensor([[0.3, 0.0]], dtype=torch.float64), torch.tensor([[0.8, 0.0]], dtype=torch.float64)
    assert np.isclose(float(j133.poincare_distance(a, b)), 2 * (np.arctanh(0.8) - np.arctanh(0.3)), atol=1e-12)
    distance = j133.pairwise_distances(rng.uniform(-0.5, 0.5, size=(20, 3)))
    assert np.allclose(distance, distance.T) and np.all(np.diag(distance) == 0) and distance[~np.eye(20, dtype=bool)].min() > 0


def test_points_stay_inside_the_ball_after_updates():
    x = torch.tensor([[0.5, 0.0], [0.0, 0.99], [0.1, 0.1]], dtype=torch.float64)
    grad = torch.tensor([[1.0, 2.0], [0.0, -1e6], [-1e9, 1e9]], dtype=torch.float64)
    stepped = j133.rsgd_step(x, grad, 0.1)
    assert torch.all(stepped.norm(dim=1) <= 1 - j133.RIM + 1e-15)
    scale = (1 - 0.25) ** 2 / 4  # inside the ball the step is the Euclidean gradient times (1 - |x|^2)^2 / 4
    assert torch.allclose(stepped[0], x[0] - 0.1 * scale * grad[0])
    edges, levels = balanced_tree(2, 5)
    embedding, _ = j133.fit_poincare(sum(map(len, levels)), edges, dim=2, lr=1000.0)
    assert np.all(np.linalg.norm(embedding, axis=1) < 1)


def nested_points(seed: int = 4) -> tuple[np.ndarray, np.ndarray, list[str]]:
    rng = np.random.default_rng(seed)
    centres = np.repeat(2 * rng.normal(size=(2, 6)), 2, 0) + rng.normal(size=(4, 6))
    points = centres[np.arange(60) % 4] + 0.3 * rng.normal(size=(60, 6))
    failing = rng.random(60) < 0.4
    return points, failing, [f"r{i:02d}" for i in range(60)]


def test_source_is_deterministic():
    points, failing, ids = nested_points()
    runs = [j133.source(points, failing, ids, "s", dim=3, k=5) for _ in range(2)]
    assert runs[0]["axes"] == runs[1]["axes"] and np.array_equal(runs[0]["embedding"], runs[1]["embedding"])
    other = j133.source(points, failing, ids, "s", dim=3, k=5, seed=1)
    assert not np.array_equal(other["embedding"], runs[0]["embedding"])


def test_axes_hold_failing_routes_only_and_the_embedding_reads_no_outcome():
    points, failing, ids = nested_points()
    fitted = j133.source(points, failing, ids, "s", dim=3, k=5)
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert len(fitted["axes"]) == j133.BUDGET and all(set(a["rollouts"]) <= failing_ids for a in fitted["axes"])
    cut2 = [set(a["rollouts"]) for a in fitted["axes"] if " cut 2 " in a["name"]]
    assert set().union(*cut2) == failing_ids and sum(map(len, cut2)) == len(failing_ids)
    flipped = j133.source(points, ~failing, ids, "s", dim=3, k=5)
    assert np.array_equal(flipped["embedding"], fitted["embedding"])  # graph and embedding never read pass/fail


def test_angle_grouping_ignores_radius_and_keeps_subtrees():
    rng = np.random.default_rng(5)
    embedding = rng.uniform(-0.5, 0.5, size=(12, 3))
    rescaled = embedding * rng.uniform(0.1, 1.9, size=(12, 1))
    assert np.allclose(j133.angle_distances(embedding), j133.angle_distances(rescaled), atol=1e-12)
    edges, levels = balanced_tree()
    n, leaves = sum(map(len, levels)), np.array(levels[-1])
    embedding, _ = j133.fit_poincare(n, edges)
    failing = np.zeros(n, bool)
    failing[leaves] = True
    _, partition = j133.average_linkage_axes(j133.angle_distances(embedding), failing, [str(i) for i in range(n)], "t")
    assert as_groups(partition(3), leaves) == [leaves[i:i + 27].tolist() for i in range(0, 81, 27)]
