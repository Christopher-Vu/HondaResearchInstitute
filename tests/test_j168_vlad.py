import numpy as np
import pytest

from discovery import j168_vlad

CENTRES = np.array([[0.0, 0.0], [10.0, 0.0], [0.0, 10.0]])


def test_frames_on_their_codewords_give_zero_residuals_and_no_vector():
    frames = CENTRES[[0, 1, 1, 2, 0]]
    assert np.array_equal(j168_vlad.residual_sums(frames, CENTRES), np.zeros_like(CENTRES))
    with pytest.raises(ValueError):
        j168_vlad.normalise(j168_vlad.residual_sums(frames, CENTRES))


def test_residual_sums_match_a_hand_computation():
    frames = np.array([[1.0, 2.0], [-3.0, 1.0], [9.0, 1.0], [12.0, -2.0], [1.0, 11.0]])
    expected = np.array([[1 - 3, 2 + 1], [-1 + 2, 1 - 2], [1, 1]])  # nearest codewords 0, 0, 1, 1, 2
    assert np.array_equal(j168_vlad.assign(frames, CENTRES), [0, 0, 1, 1, 2])
    assert np.allclose(j168_vlad.residual_sums(frames, CENTRES), expected)


def test_normalisation_is_intra_then_signed_root_then_unit_length():
    sums = np.array([[3.0, -4.0], [0.0, 0.0], [0.0, 2.0]])
    vector = j168_vlad.normalise(sums)
    blocks = np.array([[0.6, -0.8], [0.0, 0.0], [0.0, 1.0]])  # each non-empty block at unit length, empty block 0
    flat = (np.sign(blocks) * np.sqrt(np.abs(blocks))).ravel()
    assert np.allclose(vector, flat / np.linalg.norm(flat))
    assert np.isclose(np.linalg.norm(vector), 1.0)
    rng = np.random.default_rng(3)
    for _ in range(5):
        assert np.isclose(np.linalg.norm(j168_vlad.normalise(rng.normal(size=(8, 4)))), 1.0)


def test_permuting_frames_leaves_the_encoding_unchanged():
    rng = np.random.default_rng(5)
    clouds = [rng.normal(scale=6, size=(40, 2)) for _ in range(3)]
    vectors = j168_vlad.encode(clouds, CENTRES)[0]
    shuffled = j168_vlad.encode([c[rng.permutation(len(c))] for c in clouds], CENTRES)[0]
    assert np.allclose(vectors, shuffled)


def test_residuals_separate_routes_that_the_codeword_bag_cannot():
    left = CENTRES[[0, 1, 2]] + np.array([-1.0, 0.0])  # each frame left of its codeword
    right = CENTRES[[0, 1, 2]] + np.array([1.0, 0.0])  # the same codewords, from the right
    vectors, counts, _ = j168_vlad.encode([left, 2 * left - CENTRES[[0, 1, 2]], right], CENTRES)
    assert (counts == counts[0]).all()  # identical bags
    near, far = 1 - vectors[0] @ vectors[1], 1 - vectors[0] @ vectors[2]
    assert near < 1e-6 and far > 1.9


def planted_clouds(seed: int, sizes=(12, 8, 6), passing: int = 15):
    """Failing routes in three groups that share codeword regions but sit on different sides of them."""
    rng = np.random.default_rng(seed)
    regions = 8 * rng.normal(size=(6, 3))
    offsets = np.array([[1.5, 0, 0], [0, 1.5, 0], [0, 0, 1.5]])
    clouds = [regions[rng.integers(6, size=30)] + offsets[g] + 0.2 * rng.normal(size=(30, 3))
              for g, n in enumerate(sizes) for _ in range(n)]
    clouds += [regions[rng.integers(6, size=30)] + 0.2 * rng.normal(size=(30, 3)) for _ in range(passing)]
    failing = np.r_[np.ones(sum(sizes), bool), np.zeros(passing, bool)]
    return clouds, failing, np.repeat(np.arange(len(sizes)), sizes)


def test_source_is_deterministic_and_groups_failing_routes_only():
    clouds, failing, labels = planted_clouds(11)
    ids = [f"r{i:02d}" for i in range(len(clouds))]
    runs = [j168_vlad.source(clouds, failing, ids, "s", size=6, dims=3) for _ in range(2)]
    (axes, distances, partition), vectors = runs[0][0], runs[0][1]
    assert axes == runs[1][0][0] and np.allclose(vectors, runs[1][1], atol=1e-12)  # k-means sums in thread order
    assert distances.shape == (failing.sum(), failing.sum())
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in axes)
    found = partition(3)
    assert len({(t, f) for t, f in zip(labels, found)}) == 3  # the three planted groups, recovered exactly
    scrambled = vectors.copy()
    scrambled[~failing] = np.random.default_rng(0).permutation(scrambled[~failing])[:, ::-1]
    assert j168_vlad.vlad_axes(scrambled, failing, ids, "s")[0] == axes  # passing vectors never enter


def test_choose_takes_the_smallest_cell_within_the_stability_tie_and_falls_back_in_order():
    cell = lambda size, dims, share, small, stab: {"size": size, "dims": dims, "no_overlap_share": share,
                                                   "small_groups_at_cuts_2_3_5": small, "grouping_stability": stab}
    rows = [cell(16, 16, 0.0, 0, 0.70), cell(32, 16, 0.0, 0, 0.71), cell(16, 32, 0.0, 0, 0.72),
            cell(64, 32, 0.0, 0, 0.90), cell(64, 16, 0.10, 0, 0.99)]
    assert j168_vlad.choose(rows)["size"] == 64  # 0.90 is best among passing cells; the 0.99 cell fails overlap
    rows[3]["grouping_stability"] = 0.73
    assert j168_vlad.choose(rows) == {"size": 16, "dims": 32, "conditions": "overlap and small groups"}
    fallback = j168_vlad.choose([cell(16, 16, 0.0, 2, 0.5)])
    assert fallback["conditions"].startswith("overlap only")
    with pytest.raises(SystemExit):
        j168_vlad.choose([cell(16, 16, 0.2, 0, 0.9)])
