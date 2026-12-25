"""r42's recount: the two readings of a group on a seed subset, the draws, the rank-averaged score, shares and carriers."""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("recount_r42", Path(__file__).resolve().parent / "recount_r42.py")
r42 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r42)

POOL = {"a1", "a2", "b1", "b2", "c1"}
SUBSET = {"a1", "a2", "c1"}
# on the subset "b" empties and "ab" becomes a copy of "a"; the last group repeats the first on the pool itself
RUN = [["a1", "a2"], ["b1", "b2"], ["a1", "a2", "b1"], ["c1"], ["a1", "a2"]]


def route(rid, pair, failed=True, unit="U", seed=27):
    return {"id": rid, "pair": pair, "failed": failed, "role": "pilot_slice", "practice_gaps": [unit],
            "neighbourhood_of": [], "seed": seed}


def test_scorer_reading_skips_emptied_and_copied_groups_and_keep_reading_does_not():
    a, c = frozenset({"a1", "a2"}), frozenset({"c1"})
    assert r42.groups_for(RUN, POOL, SUBSET, "scorer") == [a, frozenset(), c]
    assert r42.groups_for(RUN, POOL, SUBSET, "keep") == [a, frozenset(), a, c]
    assert r42.groups_for(RUN, POOL, POOL, "keep") == r42.groups_for(RUN, POOL, POOL, "scorer")


def test_draws_strip_the_seed_suffix_and_keep_the_point_row():
    routes = [route("1", "p1"), route("2", "p2-s27"), route("3", "p2-s28")]
    w = r42.weights(routes, 0, 50)
    assert w.shape == (51, 3) and (w[0] == 1).all()
    assert (w[1:, 1] == w[1:, 2]).all()               # one pair, two seeds: drawn together
    assert (w[1:, 0] + w[1:, 1] == 2).all()           # two pairs, two picks per draw


def test_rank_averaged_score_holds_the_best_and_pads_short_runs():
    ids = ["1", "2", "3", "4"]
    w = np.ones((1, 4))
    unit = frozenset({"1", "2"})
    # J = 1/4 at k = 1 (1 shared of 4), then 1.0 from k = 2 on, padded to k = 10
    score = r42.run_by_unit([frozenset({"1", "3", "4"}), unit], [unit], ids, w)[0, 0]
    assert np.isclose(score, (1 / 4 + 9 * 1.0) / 10)
    assert r42.run_by_unit([], [unit], ids, w)[0, 0] == 0
    assert r42.run_by_unit([frozenset()], [frozenset()], ids, w)[0, 0] == 0  # empty union gives 0, not 1


def test_shares_add_up_to_the_contrast_with_six_runs():
    rng = np.random.default_rng(4)
    caption, rival = rng.random((6, 5, 40)), rng.random((5, 40))
    share = (r42.middle_pair(caption) - rival) / 5
    assert np.allclose(share.sum(axis=0), np.median(caption.mean(axis=1), axis=0) - rival.mean(axis=0))


def test_middle_pair_breaks_ties_by_run_order():
    stack = np.array([[[1.0], [0.0]], [[0.0], [1.0]], [[2.0], [2.0]], [[3.0], [3.0]]])  # runs 0 and 1 tie on the mean
    assert np.allclose(r42.middle_pair(stack)[:, 0], [1.0, 1.5])       # runs 1 and 2: the later of the tied pair
    assert np.allclose(r42.middle_pair(stack, reverse=True)[:, 0], [1.5, 1.0])


def test_carriers_need_a_fall_or_a_rise():
    assert r42.carriers(0.0, {"a": -0.02, "b": 0.01})["carrier_for_captions"] == "a"
    assert r42.carriers(0.0, {"a": -0.02, "b": 0.01})["carrier_for_rival"] == "b"
    assert r42.carriers(0.0, {"a": 0.02, "b": 0.01})["carrier_for_captions"] is None
    assert r42.carriers(0.0, {"a": -0.02, "b": -0.01})["carrier_for_rival"] is None


def test_words_need_the_whole_interval_off_0():
    assert r42.word([0.001, 0.2]) == "above 0" and r42.word([-0.2, -0.001]) == "below 0"
    assert r42.word([0.0, 0.2]) == "includes 0" and r42.word([-0.2, 0.0]) == "includes 0"
