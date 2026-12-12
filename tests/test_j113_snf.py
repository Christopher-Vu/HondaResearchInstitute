import numpy as np

from discovery import j113_snf
from discovery.j76_sfa import load

SHARED = {f"r{i:02d}" for i in range(10)}


def planted(seed: int, n: int = 60, dims: int = 8) -> tuple[list[np.ndarray], list[str]]:
    """Three views of 60 routes. Routes 0-9 form one group in every view, but each view loses two different members
    of it to the background; each view also has its own 10-route group that the others do not share."""
    rng = np.random.default_rng(seed)
    views = []
    for v in range(3):
        x = rng.normal(size=(n, dims))
        shared = [i for i in range(10) if i not in (3 * v, 3 * v + 1)]
        x[shared] = 4 * np.eye(dims)[0] + 0.5 * rng.normal(size=(len(shared), dims))
        x[10 + 10 * v:20 + 10 * v] = 4 * np.eye(dims)[1] + 0.5 * rng.normal(size=(10, dims))
        views.append(x)
    return views, [f"r{i:02d}" for i in range(n)]


def test_a_group_shared_across_views_is_recovered_though_no_single_view_holds_it():
    cm = load("cache_methods")
    for seed in range(5):
        views, ids = planted(seed)
        axes = j113_snf.snf_axes(views, ids, "t")[0]
        assert set(axes[1]["rollouts"]) == SHARED and axes[1]["name"] == "t cut 2 group 2"
        for view in views:
            alone = cm.axes_from(view, np.ones(len(ids), bool), ids, "ward")
            assert not any(set(a["rollouts"]) == SHARED for a in alone)


def test_kernels_are_symmetric_with_self_similarity_kept():
    views, _ = planted(0)
    w = j113_snf.kernel(views[0])
    assert np.allclose(w, w.T) and (w > 0).all()
    p = j113_snf.normalise(w)
    assert np.allclose(p, p.T) and np.allclose(np.diag(p), 0.5)
    assert np.isclose(p.sum(), len(p))  # each row sums to 1 before the symmetrising mean
    s = j113_snf.sparse_kernel(p, 7)
    assert np.allclose(s.sum(1), 1) and ((s > 0).sum(1) == 7).all() and (np.diag(s) > 0).all()


def test_fusion_is_symmetric_deterministic_and_converges():
    views, _ = planted(1)
    weights = [j113_snf.kernel(v) for v in views]
    fused, change = j113_snf.fuse(weights)
    again, _ = j113_snf.fuse(weights)
    assert np.array_equal(fused, again) and np.allclose(fused, fused.T) and np.allclose(np.diag(fused), 1)
    assert len(change) == j113_snf.ITERATIONS and change[-1] < 1e-6 < change[0]


def test_axes_are_failing_only_deterministic_and_distinct():
    views, ids = planted(2)
    passing = [np.random.default_rng(9 + v).normal(size=(30, 8)) for v in range(3)]
    all_ids = ids + [f"pass{i}" for i in range(30)]
    failing = np.array([True] * len(ids) + [False] * 30)
    own = [j113_snf.failing_only(np.concatenate([v, p]), failing, all_ids) for v, p in zip(views, passing)]
    assert all(i == ids and np.array_equal(x, v) for (x, i), v in zip(own, views))
    runs = [j113_snf.snf_axes([x for x, _ in own], ids, "t")[0] for _ in range(2)]
    assert runs[0] == runs[1]
    groups = [frozenset(a["rollouts"]) for a in runs[0]]
    assert len(groups) == len(set(groups)) == j113_snf.BUDGET
    assert set().union(*groups) <= set(ids) and frozenset(ids) not in groups


def test_diffusion_grouping_keeps_most_of_the_shared_group_and_is_deterministic():
    """j114: Ward on the fused affinity's diffusion coordinates. Its second cut-2 axis holds only members of the shared
    group and at least 7 of its 10 (exactly all 10 in 3 of these 5 draws), so it is softer than average linkage here."""
    for seed in range(5):
        views, ids = planted(seed)
        runs = [j113_snf.snf_axes(views, ids, "t", group="diffusion")[0] for _ in range(2)]
        assert runs[0] == runs[1]
        second = set(runs[0][1]["rollouts"])
        assert second <= SHARED and len(second) >= 7
        groups = [frozenset(a["rollouts"]) for a in runs[0]]
        assert len(groups) == len(set(groups)) == j113_snf.BUDGET and frozenset(ids) not in groups
