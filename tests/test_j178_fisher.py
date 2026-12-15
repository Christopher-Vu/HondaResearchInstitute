import numpy as np
import pytest
from scipy.spatial.distance import squareform
from sklearn.mixture import GaussianMixture

from discovery import j178_fisher


def test_responsibilities_match_sklearn():
    rng = np.random.default_rng(0)
    frames = np.r_[rng.normal(size=(60, 3)), rng.normal(4, 0.5, size=(40, 3))]
    gmm = GaussianMixture(3, covariance_type="diag", random_state=0).fit(frames)
    ours = j178_fisher.responsibilities(frames, gmm.weights_, gmm.means_, gmm.covariances_)
    assert np.allclose(ours, gmm.predict_proba(frames), atol=1e-10)
    assert np.allclose(ours.sum(1), 1)


def test_one_standard_component_gives_the_closed_form_gradients():
    frames = np.array([[1.0, -2.0], [3.0, 0.5], [-1.0, 1.5]])
    params = (np.array([1.0]), np.zeros((1, 2)), np.ones((1, 2)))
    g_mean, g_var = j178_fisher.gradients(frames, *params)
    assert np.allclose(g_mean[0], frames.mean(0))
    assert np.allclose(g_var[0], (frames ** 2 - 1).mean(0) / np.sqrt(2))


def test_gradients_use_each_components_scale_and_weight():
    frames = np.array([[2.0], [4.0]])
    params = (np.array([0.25]), np.array([[1.0]]), np.array([[4.0]]))  # one component: mean 1, sd 2, weight 0.25
    g_mean, g_var = j178_fisher.gradients(frames, *params)
    z = (frames[:, 0] - 1) / 2
    assert np.isclose(g_mean[0, 0], z.mean() / 0.5)
    assert np.isclose(g_var[0, 0], (z ** 2 - 1).mean() / np.sqrt(0.5))


def test_normalisation_is_signed_root_then_unit_length():
    flat = np.array([4.0, -9.0, 0.0, 1.0])
    rooted = np.array([2.0, -3.0, 0.0, 1.0])
    assert np.allclose(j178_fisher.normalise(flat), rooted / np.linalg.norm(rooted))
    with pytest.raises(ValueError):
        j178_fisher.normalise(np.zeros(3))


def test_permuting_frames_leaves_the_encoding_unchanged():
    rng = np.random.default_rng(5)
    clouds = [rng.normal(scale=3, size=(30, 2)) for _ in range(3)]
    params = (np.array([0.5, 0.5]), np.array([[-2.0, 0.0], [2.0, 0.0]]), np.ones((2, 2)))
    before = j178_fisher.encode(clouds, params)
    after = j178_fisher.encode([c[rng.permutation(len(c))] for c in clouds], params)
    assert all(np.allclose(a, b) for a, b in zip(before, after))


def test_soft_overlap_is_one_for_equal_and_near_zero_for_far_apart_routes():
    params = (np.array([0.5, 0.5]), np.array([[-10.0, 0.0], [10.0, 0.0]]), np.ones((2, 2)))
    left, right = np.array([[-10.0, 0.3], [-9.5, -0.2]]), np.array([[10.0, 0.1], [9.8, 0.0]])
    _, _, occupancy, hard = j178_fisher.encode([left, left.copy(), right], params)
    overlap = squareform(j178_fisher.soft_overlap(occupancy))
    assert np.isclose(overlap[0, 1], 1) and overlap[0, 2] < 1e-12
    assert (hard[0] == [2, 0]).all() and (hard[2] == [0, 2]).all()


def test_gradients_separate_routes_with_the_same_occupancy():
    params = (np.array([1.0]), np.zeros((1, 2)), np.ones((1, 2)))
    left, right = np.array([[-1.0, 0.0], [-1.5, 0.5]]), np.array([[1.0, 0.0], [1.5, 0.5]])
    vectors, _, occupancy, _ = j178_fisher.encode([left, left.copy(), right], params)
    assert np.allclose(occupancy, 1)
    assert 1 - vectors[0] @ vectors[1] < 1e-12 and 1 - vectors[0] @ vectors[2] > 0.5


def planted_clouds(seed: int, sizes=(12, 8, 6), passing: int = 15):
    """Failing routes in three groups that share regions but sit on different sides of them."""
    rng = np.random.default_rng(seed)
    regions = 8 * rng.normal(size=(6, 3))
    offsets = np.array([[1.5, 0, 0], [0, 1.5, 0], [0, 0, 1.5]])
    clouds = [regions[rng.integers(6, size=30)] + offsets[g] + 0.2 * rng.normal(size=(30, 3))
              for g, n in enumerate(sizes) for _ in range(n)]
    clouds += [regions[rng.integers(6, size=30)] + 0.2 * rng.normal(size=(30, 3)) for _ in range(passing)]
    failing = np.r_[np.ones(sum(sizes), bool), np.zeros(passing, bool)]
    return clouds, failing, np.repeat(np.arange(len(sizes)), sizes)


def test_source_is_deterministic_and_recovers_planted_groups_from_failing_routes_only():
    clouds, failing, labels = planted_clouds(11)
    ids = [f"r{i:02d}" for i in range(len(clouds))]
    runs = [j178_fisher.source(clouds, failing, ids, "s", size=6, dims=3) for _ in range(2)]
    (axes, distances, partition), vectors = runs[0][0], runs[0][1]
    assert axes == runs[1][0][0] and np.allclose(vectors, runs[1][1], atol=1e-10)
    assert distances.shape == (failing.sum(), failing.sum())
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in axes)
    found = partition(3)
    assert len({(t, f) for t, f in zip(labels, found)}) == 3


def test_choose_takes_the_smallest_cell_within_the_stability_tie_and_falls_back_in_order():
    cell = lambda size, dims, share, small, stab: {"size": size, "dims": dims, "low_overlap_share": share,
                                                   "small_groups_at_cuts_2_3_5": small, "grouping_stability": stab}
    rows = [cell(16, 16, 0.0, 0, 0.70), cell(32, 16, 0.0, 0, 0.71), cell(16, 32, 0.0, 0, 0.72),
            cell(64, 32, 0.0, 0, 0.90), cell(64, 16, 0.10, 0, 0.99)]
    assert j178_fisher.choose(rows)["size"] == 64
    rows[3]["grouping_stability"] = 0.73
    assert j178_fisher.choose(rows) == {"size": 16, "dims": 32, "conditions": "overlap and small groups"}
    assert j178_fisher.choose([cell(16, 16, 0.05, 2, 0.5)])["conditions"].startswith("overlap only")
    with pytest.raises(SystemExit):
        j178_fisher.choose([cell(16, 16, 0.051, 0, 0.9)])
