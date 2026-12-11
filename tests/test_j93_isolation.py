import numpy as np

from discovery import j93_isolation

TIGHT = {f"r{i}" for i in range(5)}
PAIRS = np.triu_indices(5, 1)


def planted(seed: int) -> tuple[np.ndarray, list[str]]:
    """A tight isolated group of 5 (sd 0.05), a dense cloud of 60 (sd 0.05) whose first 5 routes copy the tight group's
    exact shape, and a diffuse cloud of 60 (sd 1), in 6 dims."""
    rng = np.random.default_rng(seed)
    shape = 0.05 * rng.normal(size=(5, 6))
    dense = np.concatenate([shape, 0.05 * rng.normal(size=(55, 6))])
    diffuse = 10 * np.eye(6)[0] + rng.normal(size=(60, 6))
    points = np.concatenate([10 * np.eye(6)[1] + shape, dense, diffuse])
    return points, [f"r{i}" for i in range(len(points))]


def test_the_tight_isolated_group_is_one_of_the_axes():
    for seed in range(5):
        points, ids = planted(seed)
        axes, _ = j93_isolation.mass_axes(points, ids, "t")
        assert any(set(a["rollouts"]) == TIGHT for a in axes)


def test_mass_dissimilarity_is_bounded_symmetric_and_lower_in_the_isolated_group():
    points, _ = planted(1)
    d = j93_isolation.mass_dissimilarity(points)
    assert np.allclose(d, d.T) and np.all(np.diag(d) == 0)
    off = d[~np.eye(len(d), dtype=bool)]
    assert off.min() > 0 and off.max() <= 1
    assert np.all(d[:5, :5][PAIRS] < d[5:10, 5:10][PAIRS])  # same pair distances, dense region costs more mass


def test_axes_are_failing_only_deterministic_distinct_and_in_cut_order():
    points, ids = planted(2)
    passing = np.random.default_rng(9).normal(size=(30, 6))
    all_ids = ids + [f"pass{i}" for i in range(30)]
    failing = np.array([True] * len(ids) + [False] * 30)
    failing_points, failing_ids = j93_isolation.failing_only(np.concatenate([points, passing]), failing, all_ids)
    runs = [j93_isolation.mass_axes(failing_points, failing_ids, "t")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == j93_isolation.BUDGET
    assert set().union(*groups) <= set(ids) and frozenset(ids) not in groups
    cuts = [int(a["name"].split(" cut ")[1].split()[0]) for a in runs[0]]
    assert cuts[:2] == [2, 2] and cuts == sorted(cuts)
    for k in set(cuts):  # largest first within a cut
        sizes = [len(g) for g, c in zip(groups, cuts) if c == k]
        assert sizes == sorted(sizes, reverse=True)
