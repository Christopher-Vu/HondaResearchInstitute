import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform

from discovery import j188_dpeaks as dp

KNN = {"kind": "knn", "neighbours": 3, "percent": 2.0, "rank": "gamma"}
SMALL = {f"r{i:03d}" for i in range(4)}


def planted(seed: int, gap: float = 4.5) -> tuple[np.ndarray, list[str]]:
    """In 6 dims: 4 routes at sd 0.4 and 30 at sd 0.4, each `gap` from a broad cloud of 100 at sd 1."""
    rng = np.random.default_rng(seed)
    small = gap * np.eye(6)[1] + 0.4 * rng.normal(size=(4, 6))
    medium = gap * np.eye(6)[0] + 0.4 * rng.normal(size=(30, 6))
    broad = rng.normal(size=(100, 6))
    points = np.concatenate([small, medium, broad])
    return points, [f"r{i:03d}" for i in range(len(points))]


def first_cut_holding(labels_at, ids: list[str], group: set[str]) -> int:
    return next(k for k in range(2, len(ids)) if any(
        {ids[j] for j in np.flatnonzero(labels_at(k) == c)} == group for c in set(labels_at(k).tolist())))


def fitted(points: np.ndarray) -> dict:
    distance = squareform(pdist(points))
    return dp.peaks(distance, dp.density(distance))


def test_a_small_separate_group_splits_off_no_later_than_under_ward():
    for seed in range(5):
        points, ids = planted(seed)
        fit, tree = fitted(points), linkage(points, "ward")
        k_dp = first_cut_holding(lambda k: dp.partition(fit, k), ids, SMALL)
        k_ward = first_cut_holding(lambda k: fcluster(tree, k, "maxclust"), ids, SMALL)
        assert k_dp <= min(k_ward, 4)
        axes, _ = dp.dp_axes(points, ids, "t", KNN)
        assert any(set(a["rollouts"]) == SMALL for a in axes)


def test_knn_gamma_is_the_gap_in_own_neighbour_spacings():
    points, _ = planted(0)
    distance = squareform(pdist(points))
    fit = fitted(points)
    kth = np.sort(distance, axis=1)[:, 3]
    assert np.allclose(fit["score"], fit["delta"] / kth)
    top = fit["order"][0]
    assert fit["centres"][0] == top and fit["parent"][top] == -1 and fit["delta"][top] == distance[top].max()


def test_partitions_are_nested_and_follow_the_denser_neighbour_links():
    points, _ = planted(1)
    fit = fitted(points)
    for k in range(1, 12):
        labels, finer = dp.partition(fit, k), dp.partition(fit, k + 1)
        assert sorted(set(labels.tolist())) == list(range(k))
        for c in range(k + 1):
            assert len(set(labels[finer == c].tolist())) == 1
        for i, parent in enumerate(fit["parent"]):
            if parent >= 0 and i not in fit["centres"][:k]:
                assert labels[i] == labels[parent]
                assert fit["rho"][parent] >= fit["rho"][i]


def test_axes_follow_the_m15_cut_schedule():
    points, ids = planted(2)
    axes, fit = dp.dp_axes(points, ids, "t", KNN)
    assert len(axes) == 10 and len({frozenset(a["rollouts"]) for a in axes}) == 10
    cut2 = sorted((set(np.array(ids)[dp.partition(fit, 2) == c]) for c in range(2)), key=len, reverse=True)
    assert [set(a["rollouts"]) for a in axes[:2]] == cut2


def test_centre_axes_are_the_budget_partition_in_gamma_order():
    points, ids = planted(3)
    axes, fit = dp.dp_axes(points, ids, "t", KNN | {"axes": "centres"})
    labels = dp.partition(fit, 10)
    assert len(axes) == 10 and sum(len(a["rollouts"]) for a in axes) == len(ids)
    for c, (axis, centre) in enumerate(zip(axes, fit["centres"][:10])):
        assert ids[centre] in axis["rollouts"]
        assert set(axis["rollouts"]) == set(np.array(ids)[labels == c])
