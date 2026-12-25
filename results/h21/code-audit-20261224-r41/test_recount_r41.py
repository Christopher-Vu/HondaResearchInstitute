"""r41's recount: credits, the first-distinct rule, the two removal readings, the reverse tie order and the shares."""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("recount_r41", Path(__file__).resolve().parent / "recount_r41.py")
r41 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r41)


def route(rid, pair, failed=True, unit="U"):
    return {"id": rid, "pair": pair, "failed": failed, "role": "pilot_slice", "practice_gaps": [unit], "neighbourhood_of": []}


def test_credits_hold_the_best_at_the_earliest_group_and_add_up():
    # best 0.2 at k = 1, then 0.5 for k = 2..10; the later 0.5 never holds it
    assert np.allclose(r41.credits([0.2, 0.5, 0.5, 0.1]), [0.02, 0.45, 0.0, 0.0])
    # fewer than 10 groups: the last best is kept for the remaining k
    assert np.allclose(r41.credits([0.3]), [0.3])
    assert r41.credits([]) == []


def test_distinct_groups_restrict_then_skip_copies():
    run = [("a", ["1", "2", "x"]), ("b", ["1", "2"]), ("c", ["3"])]
    groups = r41.distinct_groups(run, {"1", "2", "3"})
    assert [(g["name"], g["file_rank"]) for g in groups] == [("a", 1), ("c", 3)]


def test_weight_0_and_rebuilt_differ_only_when_a_nested_group_becomes_a_copy():
    # failing routes 1, 2, 3 form the unit; route 4 (pair p4) passes. "mid" and "small" differ only by route 4
    routes = [route("1", "p1"), route("2", "p2"), route("3", "p3"), route("4", "p4", failed=False)]
    pool = r41.Pool(routes, ["U"])
    weights = pool.point([frozenset(["p4"])])
    left = {"1", "2", "3"}
    run = [("mid", ["1", "4"]), ("small", ["1"]), ("other", ["2", "3"])]
    fixed = pool.run_scores(r41.distinct_groups(run, set(pool.ids)), weights)[0, 0]
    again = pool.run_scores(r41.distinct_groups(run, left), weights)[0, 0]
    # weight 0: J = 1/3, 1/3, 2/3 at ranks 1 to 3. Rebuilt: "small" is a copy of "mid" and is dropped, so 2/3 comes
    # one rank earlier. This is how pair f2d-28 misses D47's G3.
    assert np.isclose(fixed, (1 / 3 * 2 + 2 / 3 * 8) / 10) and np.isclose(again, (1 / 3 + 2 / 3 * 9) / 10)
    disjoint = [("a", ["1", "4"]), ("b", ["2"]), ("c", ["3"])]
    assert np.isclose(pool.run_scores(r41.distinct_groups(disjoint, set(pool.ids)), weights)[0, 0],
                      pool.run_scores(r41.distinct_groups(disjoint, left), weights)[0, 0])


def test_reverse_ties_put_equal_sizes_in_reverse_name_order():
    run = [("b", ["1", "2"]), ("a", ["3", "4"]), ("c", ["5"])]
    assert [g[0] for g in r41.reverse_ties([run])[0]] == ["b", "a", "c"]
    assert r41.stored_order_is_locked([[("a", ["3", "4"]), ("b", ["1", "2"]), ("c", ["5"])]])


def test_shares_add_up_to_the_lead_with_six_runs():
    rng = np.random.default_rng(3)
    stack = rng.random((6, 4, 50))
    b3 = rng.random((1, 4, 50))
    shares = (r41.caption_by_unit(stack) - b3[0]) / 4
    assert np.allclose(shares.sum(axis=0), r41.lead_of(stack, b3, [0, 1, 2, 3]))


def test_draws_keep_the_point_row_and_zero_a_removed_pair():
    routes = [route("1", "p1"), route("2", "p2-s27"), route("3", "p2-s28")]
    pool = r41.Pool(routes, ["U"])
    assert pool.pairs == ["p1", "p2"]
    w = pool.draws(frozenset(["p1"]), n=5)
    assert w.shape == (6, 3) and (w[0] == [0, 1, 1]).all() and (w[:, 0] == 0).all() and (w[1:, 1] == 1).all()
