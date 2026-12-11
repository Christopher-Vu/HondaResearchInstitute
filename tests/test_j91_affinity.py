import numpy as np
from scipy.spatial.distance import cdist

from discovery import j91_affinity

TIGHT = {f"r{i}" for i in range(5)}


def planted(seed: int) -> tuple[np.ndarray, list[str]]:
    """5 routes in a tight group (sd 0.05) beside two large clouds of 60 (sd 1, 10 apart) in 6 dims."""
    rng = np.random.default_rng(seed)
    clouds = [centre + rng.normal(size=(60, 6)) for centre in (np.zeros(6), 10 * np.eye(6)[0])]
    tight = 5 * np.eye(6)[0] + 8 * np.eye(6)[1] + 0.05 * rng.normal(size=(5, 6))
    points = np.concatenate([tight] + clouds)
    return points, [f"r{i}" for i in range(len(points))]


def test_the_tight_group_is_exactly_one_of_the_first_three_axes_with_its_own_exemplar():
    for seed in range(5):
        points, ids = planted(seed)
        axes, levels = j91_affinity.affinity_axes(points, ids, "t")
        assert any(set(a["rollouts"]) == TIGHT for a in axes[:3])
        coarse = levels[0]
        assert coarse["converged"] and len(coarse["exemplars"]) == 3
        assert any(e < 5 for e in coarse["exemplars"])  # an exemplar is a member of the tight group


def test_thirty_quiet_steps_at_damping_09_stop_on_a_worse_plateau():
    points, ids = planted(0)
    early = j91_affinity.exemplar_levels(points, (0.01,), 0.9, 30)[0]
    full = j91_affinity.exemplar_levels(points, (0.01,), 0.9, j91_affinity.CONVERGENCE_ITER)[0]
    assert len(early["exemplars"]) == 2 and full["net_similarity"] > early["net_similarity"]


def test_net_similarity_is_each_routes_similarity_to_its_exemplar_plus_the_preferences():
    points, _ = planted(1)
    level = j91_affinity.exemplar_levels(points, (0.3,), 0.9, 100)[0]
    exemplars = np.array(level["exemplars"])
    nearest = cdist(points, points[exemplars], "sqeuclidean").min(1)  # every route joins its most similar exemplar
    assert np.isclose(level["net_similarity"], -nearest.sum() + level["preference"] * len(exemplars))
    assert np.all(exemplars[level["labels"]][exemplars] == exemplars)  # each exemplar labels itself


def test_preferences_run_coarse_to_fine_and_non_converged_levels_are_skipped(monkeypatch):
    points, ids = planted(2)
    levels = j91_affinity.affinity_axes(points, ids, "t")[1]
    assert [v["level"] for v in levels] == [f"q{q}" for q in j91_affinity.QUANTILES]
    assert all(v["converged"] and v["n_iter"] < j91_affinity.MAX_ITER for v in levels)
    assert np.all(np.diff([v["preference"] for v in levels]) > 0)
    monkeypatch.setattr(j91_affinity, "MAX_ITER", 5)
    axes, levels = j91_affinity.affinity_axes(points, ids, "t")
    assert axes == [] and not any(v["converged"] for v in levels)


def test_axes_are_failing_only_deterministic_and_distinct():
    points, ids = planted(3)
    passing = np.random.default_rng(9).normal(size=(30, 6))
    all_ids = ids + [f"pass{i}" for i in range(30)]
    failing = np.array([True] * len(ids) + [False] * 30)
    failing_points, failing_ids = j91_affinity.failing_only(np.concatenate([points, passing]), failing, all_ids)
    assert failing_ids == ids and np.array_equal(failing_points, points)
    runs = [j91_affinity.affinity_axes(failing_points, failing_ids, "t")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == j91_affinity.BUDGET
    assert set().union(*groups) <= set(ids) and frozenset(ids) not in groups


def test_min_multiples_come_first_and_a_one_exemplar_level_adds_no_axis():
    points, ids = planted(4)
    axes, levels = j91_affinity.affinity_axes(points, ids, "t", quantiles=(0.5,), min_multiples=(50.0, 1.0))
    smallest = -cdist(points, points, "sqeuclidean").max()
    assert [v["level"] for v in levels] == ["50.0xminS", "1.0xminS", "q0.5"]
    assert np.isclose(levels[0]["preference"], 50 * smallest) and np.isclose(levels[1]["preference"], smallest)
    assert len(levels[0]["exemplars"]) == 1 and not any(len(a["rollouts"]) == len(ids) for a in axes)
    assert len(levels[1]["exemplars"]) < len(levels[2]["exemplars"])
    assert axes[0]["name"].startswith("t 1.0xminS")
