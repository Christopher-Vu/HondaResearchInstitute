"""Code audit r35's independent pieces (results/h21/code-audit-20261220-r35/audit_ref.py), on cases worked by hand."""
import importlib.util
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/code-audit-20261220-r35/audit_ref.py"
spec = importlib.util.spec_from_file_location("audit_ref", SCRIPT)
ref = importlib.util.module_from_spec(spec)
sys.modules["audit_ref"] = ref
spec.loader.exec_module(ref)


def test_pair_key_strips_only_a_trailing_seed():
    assert ref.strip_seed("f2d-0-s25") == "f2d-0"
    assert ref.strip_seed("f2d-17") == "f2d-17"
    assert ref.strip_seed("f2d-s3-x") == "f2d-s3-x"


def test_subpools_are_drawn_without_replacement_from_sorted_keys():
    keys = [f"f2d-{i}" for i in range(100)]
    lists = ref.subpool_lists(list(reversed(keys)), 30, 5, (20261209, 30))
    rng = np.random.default_rng((20261209, 30))
    for drawn in lists:
        assert drawn == sorted(rng.choice(sorted(keys), 30, replace=False).tolist())
        assert len(set(drawn)) == 30


def test_rank_averaged_by_hand():
    # Four routes, one unit {0, 1}. Axis A = {0}: Jaccard 1/2; axis B = {0, 1}: Jaccard 1.
    units = np.array([[True, True, False, False]])
    axes = np.array([[True, False, False, False], [True, True, False, False]])
    # k = 1: 0.5; k = 2..10: 1 -> mean (0.5 + 9) / 10
    assert ref.rank_averaged(axes, units, np.ones(4))[0] == pytest.approx(0.95)
    # Weights 2, 1, 0, 0: axis A 2/3, axis B 1 -> (2/3 + 9) / 10
    assert ref.rank_averaged(axes, units, np.array([2.0, 1, 0, 0]))[0] == pytest.approx((2 / 3 + 9) / 10)
    # One axis only: its value is carried to rank 10
    assert ref.rank_averaged(axes[:1], units, np.ones(4))[0] == pytest.approx(0.5)
    # A unit with no weight scores 0, not 1 (jaccard of two empty weighted sets)
    assert ref.rank_averaged(axes, units, np.array([0.0, 0, 1, 1]))[0] == 0.0
    assert ref.rank_averaged(axes[:0], units, np.ones(4))[0] == 0.0


def test_floor_sizes_add_n_over_10_and_drop_sizes_too_big():
    assert ref.floor_sizes(57) == [1, 2, 3, 5]
    assert ref.floor_sizes(130) == [1, 2, 3, 5, 8, 12, 13]


def test_random_groups_score_by_hand():
    # Twenty failing routes, one unit = routes 0..3. One draw, size 2: axis 0 = {0, 1}, axis 1 = {2, 3}, ...
    units = np.zeros((1, 20), dtype=bool)
    units[0, :4] = True
    order = np.arange(20)[None]
    # axis 0 Jaccard 2/4, axis 1 2/4, the rest 0 -> running best 0.5 at every rank
    assert ref.random_groups_mean(order, 2, units, np.ones(20)) == pytest.approx(0.5)
    # Weight 3 on route 0: axis 0 = (3 + 1) / (3 + 1 + 1 + 1) = 2/3
    w = np.ones(20)
    w[0] = 3
    assert ref.random_groups_mean(order, 2, units, w) == pytest.approx(2 / 3)


def test_point_floor_takes_a_fresh_stream_per_size():
    units = np.zeros((1, 30), dtype=bool)
    units[0, :6] = True
    want = -1.0
    for s in ref.floor_sizes(30):
        rng = np.random.default_rng(0)
        order = np.array([rng.permutation(30) for _ in range(50)])
        want = max(want, ref.random_groups_mean(order, s, units, np.ones(30)))
    assert ref.point_floor(units, 0, 50) == pytest.approx(want, abs=0)


def test_pair_counts_resample_the_chosen_pairs_only():
    chosen = np.array([2, 5, 7])
    counts = ref.pair_counts(chosen, 10, np.random.default_rng(1), 200)
    assert counts[0].tolist() == [0, 0, 1, 0, 0, 1, 0, 1, 0, 0]
    assert np.all(counts[1:].sum(axis=1) == 3)
    assert np.all(counts[1:, [0, 1, 3, 4, 6, 8, 9]] == 0)
    picks = chosen[np.random.default_rng(1).integers(0, 3, size=(200, 3))]
    assert np.array_equal(counts[1:], np.array([np.bincount(p, minlength=10) for p in picks]))


def test_rescaled_ends_and_sides():
    assert ref.rescale(1.0, [0.0, 3.0], 1.0) == [0.0, 3.0]
    assert ref.rescale(1.0, [0.0, 3.0], 0.5) == [0.5, 2.0]
    assert ref.rescale(1.0, None, 0.5) is None
    assert ref.side(2.0, [0.5, 2.0]) == "inside"
    assert ref.side(2.1, [0.5, 2.0]) == "above"
    assert ref.side(0.4, [0.5, 2.0]) == "below"
    assert ref.side(0.4, None) == "undefined"


def test_clopper_pearson_and_the_n100_calls():
    level = 1 - 0.05 / 9
    assert ref.clopper_pearson(0, 100, level)[1] == pytest.approx(1 - ((1 - level) / 2) ** (1 / 100))
    assert ref.end_call(0, 100, level) == "not shown off"
    assert ref.end_call(9, 100, level) == "too far"
    assert ref.end_call(8, 100, level) == "not shown off"


def route(role, unit, failed):
    key = "practice_gaps" if role == "pilot_slice" else "neighbourhood_of"
    other = "neighbourhood_of" if key == "practice_gaps" else "practice_gaps"
    return {"role": role, key: [unit], other: []}, failed


def test_units_rule_admits_at_exactly_one_and_a_half_times_the_twin_rate():
    rows = [route("pilot_slice", "A", f) for f in [1] * 6 + [0] * 4]        # 6 of 10 fail
    rows += [route("twin", "A", f) for f in [1] * 4 + [0] * 6]             # 4 of 10: 0.6 = 1.5 x 0.4
    rows += [route("pilot_slice", "B", f) for f in [1] * 4 + [0] * 6]      # only 4 failing
    rows += [route("twin", "B", 0) for _ in range(10)]
    rows += [route("pilot_slice", "C", 1) for _ in range(9)]               # no twins
    rows += [route("pilot_slice", "F2D_Wall", 1) for _ in range(9)] + [route("twin", "F2D_Wall", 0)]
    routes, failed = zip(*rows)
    assert ref.admitted_units(list(routes), np.array(failed)) == ["A", "F2D_Wall"]
    pool = {"routes": list(routes), "failed": np.array(failed)}
    assert ref.primary_units(pool) == ["A"]


def test_numpy_seed_tuples_ignore_trailing_zeros():
    """The fact behind r35's stream finding: SeedSequence pads short entropy with zeros, so (a, n) and (a, n, 0) are
    one stream, while a zero in a middle position is not ignored."""
    def draws(seed):
        return np.random.default_rng(seed).integers(0, 2 ** 62, 8)
    assert np.array_equal(draws((20261209, 30)), draws((20261209, 30, 0)))
    assert np.array_equal(draws(20261209), draws((20261209, 0)))
    assert not np.array_equal(draws((20261209, 30, 0, 1)), draws((20261209, 30, 1)))


def test_finite_population_factor_for_a_mean_by_enumeration():
    """Over every sub-pool of n of N values, the sample mean's variance over the mean bootstrap variance is
    (1 - f) n / (n - 1), not 1 - f (r34's finding, D41's c)."""
    population = np.array([0.3, 1.7, 2.2, 4.0, 5.5, 9.1, 3.3])
    big_n, n = population.size, 4
    means, boot = [], []
    for sample in itertools.combinations(population, n):
        x = np.array(sample)
        means.append(x.mean())
        boot.append(np.mean((x - x.mean()) ** 2) / n)
    ratio = np.var(means) / np.mean(boot)
    f = n / big_n
    assert ratio == pytest.approx((1 - f) * n / (n - 1))
    assert not ratio == pytest.approx(1 - f)
    assert math.sqrt((1 - 0.7) * 70 / 69) == pytest.approx(0.5517, abs=1e-4)
