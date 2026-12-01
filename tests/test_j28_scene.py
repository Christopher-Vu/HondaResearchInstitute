"""j28_scene: co-association map distances equal 2 (1 - co-association), the matched contrast subtracts only
behaviour-matched passing routes, and the CCA readout keeps a signal the two views share while dropping one only
a single view carries."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import adjusted_rand_score
from scipy.cluster.hierarchy import fcluster, linkage

SPRINT_DIR = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo"
spec = importlib.util.spec_from_file_location("j28_scene", SPRINT_DIR / "j28_scene.py")
j28 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j28)


def test_coassoc_distance_is_two_minus_twice_coassociation():
    rng = np.random.default_rng(0)
    views = [rng.normal(size=(40, 5)), rng.normal(size=(40, 3))]
    failing = np.arange(40) % 2 == 0
    features = j28.coassoc_features(views, failing, runs=7, k_range=(2, 6), seed=0)
    f = features[failing]
    co = f @ f.T
    assert np.allclose(np.diag(co), 1.0)
    assert np.allclose(squareform(pdist(f)) ** 2, 2 * (1 - co))
    assert not features[~failing].any()


def test_matched_residual_uses_behaviour_neighbours_only():
    behaviour = np.array([[0.0], [10.0], [0.1], [10.1], [5.0]])
    view = np.array([[1.0, 0], [0, 1.0], [0.5, 0], [0, 0.5], [9.0, 9.0]])
    failing = np.array([True, True, False, False, False])
    out = j28.matched_residual(view, behaviour, failing, k=1)
    assert np.allclose(out[0], [0.5, 0]) and np.allclose(out[1], [0, 0.5])
    assert not out[~failing].any()


def test_cca_keeps_the_shared_signal():
    rng = np.random.default_rng(1)
    n = 400
    shared = np.repeat([0.0, 3.0], n // 2)
    own_x = np.tile([0.0, 3.0], n // 2)
    x = np.c_[shared + rng.normal(0, 0.3, n), own_x * 2 + rng.normal(0, 0.3, n), rng.normal(size=(n, 4))]
    y = np.c_[shared + rng.normal(0, 0.3, n), rng.normal(size=(n, 5))]
    z, corr = j28.cca_shared(x, y, dims=1, ridge=0.1)
    assert corr[0] > 0.8
    labels = fcluster(linkage(z, "ward"), 2, "maxclust")
    assert adjusted_rand_score(shared, labels) > 0.9
    assert adjusted_rand_score(own_x, labels) < 0.05


def test_cohesion_ranks_a_tight_small_group_first():
    rng = np.random.default_rng(2)
    tight = np.r_[rng.normal(8.0, 0.05, size=(6, 2)), rng.normal(size=(54, 2)) * 3]
    failing = np.ones(60, bool)
    features = j28.coassoc_features([tight], failing, runs=40, k_range=(2, 12), seed=0)
    axes = j28.cohesion_axes(features, failing, [f"r{i:02d}" for i in range(60)], "t")
    assert set(axes[0]["rollouts"]) == {f"r{i:02d}" for i in range(6)}
    assert len(axes) == 10 and all(len(a["rollouts"]) >= 5 for a in axes)


def test_matched_residual_against_failing_excludes_self():
    behaviour = np.array([[0.0], [0.2], [5.0], [0.1]])
    view = np.array([[1.0], [3.0], [7.0], [100.0]])
    failing = np.array([True, True, True, False])
    out = j28.matched_residual(view, behaviour, failing, k=1, against="failing")
    assert np.allclose(out[:3, 0], [1.0 - 3.0, 3.0 - 1.0, 7.0 - 3.0])


def test_behaviour_residual_removes_linear_behaviour():
    rng = np.random.default_rng(3)
    behaviour = rng.normal(size=(300, 3))
    view = np.c_[behaviour @ [1.0, -2.0, 0.5], rng.normal(size=300)]
    out = j28.behaviour_residual(view, behaviour)
    assert out[:, 0].std() < 0.02 * view[:, 0].std()
    assert np.corrcoef(out[:, 1], view[:, 1])[0, 1] > 0.99
