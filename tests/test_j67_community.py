import importlib.util
from pathlib import Path

import networkx as nx
import numpy as np

PATH = Path(__file__).parents[1] / "docs/research/experiments/f2d-dev-simlingo/j67_community.py"
SPEC = importlib.util.spec_from_file_location("j67_community", PATH)
j67 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j67)


def planted(seed: int = 0):
    """Three groups of 20, 12 and 8 points around far-apart centres in 8 dimensions, plus 10 scattered points."""
    rng = np.random.default_rng(seed)
    centres = rng.normal(0.0, 10.0, (3, 8))
    groups = [centres[g] + rng.normal(0.0, 0.5, (n, 8)) for g, n in enumerate((20, 12, 8))]
    return np.vstack(groups + [rng.normal(0.0, 10.0, (10, 8))])


def test_mutual_knn_links_only_mutual_neighbours():
    """On a line 0, 1, 2, 10: with k 1, 0-1 is mutual, 1-2 is not (1's nearest is 0), 10's nearest is 2 but not back."""
    graph = j67.mutual_knn_graph(np.array([[0.0], [1.0], [2.1], [10.0]]), 1)
    assert set(graph.edges()) == {(0, 1)}
    assert set(j67.mutual_knn_graph(np.array([[0.0], [1.0], [2.1], [10.0]]), 2).edges()) == {(0, 1), (1, 2), (0, 2)}


def test_communities_split_disconnected_parts_and_drop_single_nodes():
    graph = nx.Graph([(0, 1), (2, 3)])
    graph.add_node(4)
    parts = j67.communities(graph, 0.0001, seed=0)  # near-zero resolution puts everything in one community
    assert parts == [{0, 1}, {2, 3}]


def test_communities_never_mix_planted_groups():
    """Modularity may split a sparse blob (the 20 and 12 often split at k 5), but no community crosses two planted
    groups or a group and the scatter, and the 8-point group, nearly a clique at k 5, is found whole."""
    group = np.repeat([0, 1, 2, 3], [20, 12, 8, 10])
    for seed in range(10):
        parts = j67.communities(j67.mutual_knn_graph(planted(seed), 5), 1.0, seed=0)
        assert all(len(set(group[list(p)])) == 1 for p in parts)
        assert set(range(32, 40)) in parts


def test_axes_are_distinct_and_deterministic_under_a_seed():
    points = planted(1)
    ids = [str(i) for i in range(len(points))]
    graph = j67.mutual_knn_graph(points, 5)
    first, again = j67.community_axes(graph, ids, "t", seed=0), j67.community_axes(graph, ids, "t", seed=0)
    assert first == again
    groups = [frozenset(a["rollouts"]) for a in first]
    assert len(groups) == len(set(groups)) <= 10 and all(len(g) > 1 for g in groups)
