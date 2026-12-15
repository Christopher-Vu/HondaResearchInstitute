import numpy as np

from discovery import j193_order


def test_tree_nodes_give_birth_and_death_heights_of_planted_groups():
    # two tight pairs far apart: each pair is born low and dies at the root's height
    points = np.array([[0.0], [0.1], [10.0], [10.2]])
    nodes = j193_order.tree_nodes(points, ["a", "b", "c", "d"])
    root = nodes[frozenset("abcd")]
    assert root[0] == root[1] > 5
    born_ab, dies_ab = nodes[frozenset("ab")]
    born_cd, dies_cd = nodes[frozenset("cd")]
    assert np.isclose(born_ab, 0.1) and np.isclose(born_cd, 0.2) and dies_ab == dies_cd == root[0]
    assert nodes[frozenset("a")] == (0.0, born_ab)
    assert j193_order.lifetime(*nodes[frozenset("ab")]) > j193_order.lifetime(*nodes[frozenset("cd")]) > 0.9
    assert j193_order.lifetime(*root) == 0.0


def test_order_is_score_descending_with_ties_kept_in_place():
    assert j193_order.ordered([0.2, 0.9, 0.2, 0.5]) == [1, 3, 0, 2]


def test_replay_matches_pool_axes_round_robin_with_duplicates_and_budget():
    f = lambda *r: frozenset(r)
    first = [f(*"abcdefghij"), f("a", "b"), f(*"abcdefghi")] + [f(f"x{i}") for i in range(8)]
    second = [f(*"abcdefghij", "k"), f("c", "d")] + [f(f"y{i}") for i in range(8)]
    kept = j193_order.replay({"one": first, "two": second})
    # second's first axis is a near-copy (10/11 >= 0.8) and first's third axis too (9/10)
    assert [(s, r) for _, s, r in kept] == [("one", 1), ("one", 2), ("two", 2), ("two", 3), ("one", 4),
                                            ("two", 4), ("one", 5), ("two", 5), ("one", 6), ("two", 6)]
