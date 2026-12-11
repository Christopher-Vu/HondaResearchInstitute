import numpy as np

from discovery import j98_optics

TIGHT = {f"r{i:02d}" for i in range(5)}


def planted(seed: int) -> tuple[np.ndarray, list[str]]:
    """Three densities in 6 dims: 5 routes at sd 0.05, 15 at sd 0.3, 50 at sd 1.5, centres 6 apart."""
    rng = np.random.default_rng(seed)
    tight = 6 * np.eye(6)[1] + 0.05 * rng.normal(size=(5, 6))
    medium = 6 * np.eye(6)[0] + 0.3 * rng.normal(size=(15, 6))
    broad = 1.5 * rng.normal(size=(50, 6))
    points = np.concatenate([tight, medium, broad])
    return points, [f"r{i:02d}" for i in range(len(points))]


def test_the_tight_group_is_one_of_the_nested_clusters_and_an_axis():
    for seed in range(5):
        points, ids = planted(seed)
        axes, model, levels = j98_optics.optics_axes(points, ids, "t")
        groups = j98_optics.ranked_groups(model, levels[0]["clusters"], ids)
        assert TIGHT in groups
        assert any(set(a["rollouts"]) == TIGHT for a in axes)


def test_intervals_map_to_ordering_slices_with_the_end_included():
    ordering = np.array([3, 0, 4, 1, 2])
    ids = ["a", "b", "c", "d", "e"]
    assert j98_optics.interval_routes(ordering, 1, 3, ids) == {"a", "e", "b"}
    assert j98_optics.interval_routes(ordering, 0, 4, ids) == set(ids)
    points, ids = planted(0)
    model = j98_optics.fit(points)
    assert np.array_equal(j98_optics.hierarchy(model, 0.05), model.cluster_hierarchy_)
    intervals = model.cluster_hierarchy_.tolist()
    for label in range(model.labels_.max() + 1):  # sklearn labels each leaf cluster as ordering_[start:end + 1]
        members = {ids[i] for i in np.flatnonzero(model.labels_ == label)}
        assert any(members == j98_optics.interval_routes(model.ordering_, s, e, ids) for s, e in intervals)
        assert not any(members == j98_optics.interval_routes(model.ordering_, s, e - 1, ids) for s, e in intervals)


def test_groups_go_largest_first_then_denser_then_smallest_id():
    points, ids = planted(1)
    model = j98_optics.fit(points)
    clusters = model.cluster_hierarchy_
    groups = j98_optics.ranked_groups(model, clusters, ids)
    assert sorted(map(len, groups), reverse=True) == list(map(len, groups))
    assert len(set(groups)) == len(clusters)
    ordering = model.ordering_[::-1]
    flat = j98_optics.ranked_groups(type("M", (), {"reachability_": np.ones(len(ids)), "ordering_": ordering})(),
                                    np.array([[0, 2], [3, 5]]), ids)
    assert min(flat[0]) < min(flat[1])  # equal size and reachability: the smaller first route id goes first


def test_later_xi_levels_only_append_distinct_groups():
    points, ids = planted(2)
    first_only = j98_optics.optics_axes(points, ids, "t", (0.05,))[0]
    axes, _, levels = j98_optics.optics_axes(points, ids, "t")
    assert [v["xi"] for v in levels] == list(j98_optics.XI_SCHEDULE)
    assert len(first_only) < j98_optics.BUDGET and axes[:len(first_only)] == first_only
    assert any(" xi0.03 " in a["name"] or " xi0.01 " in a["name"] for a in axes[len(first_only):])


def test_axes_are_failing_only_deterministic_and_distinct():
    points, ids = planted(3)
    passing = np.random.default_rng(9).normal(size=(30, 6))
    all_ids = ids + [f"pass{i}" for i in range(30)]
    failing = np.array([True] * len(ids) + [False] * 30)
    failing_points, failing_ids = j98_optics.failing_only(np.concatenate([points, passing]), failing, all_ids)
    assert failing_ids == ids and np.array_equal(failing_points, points)
    runs = [j98_optics.optics_axes(failing_points, failing_ids, "t")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == j98_optics.BUDGET
    assert set().union(*groups) <= set(ids) and frozenset(ids) not in groups


def test_density_order_puts_the_lowest_internal_reachability_first():
    points, ids = planted(4)
    model = j98_optics.fit(points)
    clusters = model.cluster_hierarchy_
    plot = model.reachability_[model.ordering_]
    groups = j98_optics.ranked_groups(model, clusters, ids, "density")
    internal = {j98_optics.interval_routes(model.ordering_, s, e, ids): plot[s + 1:e + 1].mean() for s, e in clusters}
    assert [internal[g] for g in groups] == sorted(internal[g] for g in groups)
    assert set(groups) == set(j98_optics.ranked_groups(model, clusters, ids))
    axes = j98_optics.optics_axes(points, ids, "t", order="density")[0]
    assert set(axes[0]["rollouts"]) == min(internal, key=internal.get)
