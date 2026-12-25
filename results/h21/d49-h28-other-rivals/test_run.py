"""D49's new helpers: the two readings of a group on a seed subset, the rival's carrier, and a share's cell."""
import numpy as np

import run

POOL = {"a1", "a2", "b1", "b2", "c1"}
SUBSET = {"a1", "a2", "c1"}
# "b" empties on the subset, "ab" becomes a copy of "a"; "z9" is not on the pool at all
RUN = [["a1", "a2"], ["b1", "b2"], ["a1", "a2", "b1"], ["c1", "z9"], ["a1", "a2"]]


def test_scorer_reading_skips_emptied_and_copied_groups():
    assert run.scorer_groups(RUN, SUBSET) == [frozenset({"a1", "a2"}), frozenset(), frozenset({"c1"})]


def test_keep_reading_keeps_the_pools_distinct_groups_cut_to_the_subset():
    # on the pool the fifth group repeats the first, so the pool has four distinct groups; all four are kept
    assert run.keep_groups(RUN, POOL, SUBSET) == [frozenset({"a1", "a2"}), frozenset(), frozenset({"a1", "a2"}),
                                                  frozenset({"c1"})]


def test_readings_agree_on_the_full_pool():
    assert run.keep_groups(RUN, POOL, POOL) == run.scorer_groups(RUN, POOL)


def test_keep_reading_stops_at_ten_groups_on_the_pool():
    many = [[f"r{i}"] for i in range(12)]
    ids = {f"r{i}" for i in range(12)}
    assert len(run.keep_groups(many, ids, {"r0"})) == 10


def test_rival_carrier_is_the_largest_rise_or_none():
    assert run.rival_carrier(-0.05, {"a": -0.06, "b": -0.01, "c": -0.03}) == "b"
    assert run.rival_carrier(-0.05, {"a": -0.06, "b": -0.07}) is None


def test_cell_reads_draw_zero_as_point_and_the_rest_as_interval():
    x = np.concatenate([[0.5], np.linspace(0.01, 1.0, 1000)])
    c = run.cell(x)
    assert c["point"] == 0.5 and c["word"] == "above 0"
    assert np.allclose(c["interval"], [np.percentile(x[1:], 2.5), np.percentile(x[1:], 97.5)])


def test_lift_and_drop_name_the_largest_rise_and_fall():
    assert run.biggest({"27": 0.01, "28": -0.02, "29": 0.003}) == {"largest_lift": "27", "largest_drop": "28"}
