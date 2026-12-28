"""Code audit r51's independent D57 recount (results/h21/code-audit-20261226-r51/recount.py): its gate passes on both H27
pools' stored rows and refuses a row that is not the stored one, its within-seed shuffle keeps every class count and
overlap on every seed, and its fixed words switch at the protocol's cut points."""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_r51", REPO / "results/h21/code-audit-20261226-r51/recount.py")
r51 = importlib.util.module_from_spec(spec)
sys.modules["recount_r51"] = r51
spec.loader.exec_module(r51)


@pytest.fixture(scope="module")
def two_seed():
    return r51.load("two_seed")


def test_gate_passes_on_the_stored_rows_of_both_pools(two_seed):
    pool, rows, runs = two_seed
    checked = r51.gate(pool, rows, runs)
    assert checked["values_checked"] == 90 and checked["largest_difference"] <= r51.TOL
    assert len(pool.routes) == 393 and Counter(pool.seed.tolist()) == {27: 61, 28: 65}
    assert round(checked["real"]["m23"]["rank_averaged"]["row"] / checked["B1_random"]["rank_averaged"], 2) == 1.27
    if not (REPO / "results/savio/f2d-h27/res3/routes.jsonl").exists():
        pytest.skip("three-seed H27 dev data not present")
    three = r51.gate(*r51.load("three_seed"))
    assert three["values_checked"] == 76 and three["largest_difference"] <= r51.TOL


def test_gate_refuses_a_row_that_is_not_the_stored_one(two_seed):
    pool, rows, runs = two_seed
    with pytest.raises(r51.GateFailed, match="m23"):
        r51.gate(pool, {**rows, "m23": rows["B3_behaviour"]}, runs)


def test_shuffle_keeps_each_class_count_and_overlap_on_each_seed(two_seed):
    pool, rows, _ = two_seed
    rng = np.random.default_rng(0)
    for row in rows.values():
        moved = row.shuffled(pool, rng)
        for s in pool.seeds:
            where = pool.by_seed[s]
            assert Counter(moved[where].tolist()) == Counter(row.class_of[where].tolist())
        assert r51.overlap_counts(row.groups(moved), pool) == r51.overlap_counts(row.stored, pool)
        assert not np.array_equal(moved, row.class_of)


def test_words_switch_at_the_protocol_cut_points():
    assert r51.place_word(0) == "above every null draw"
    assert r51.place_word(0.0249) == "in the null's top tail"
    assert r51.place_word(0.025) == r51.place_word(0.975) == "inside the null"
    assert r51.place_word(0.9751) == "below the null"
    assert r51.answer_word(0.0249) == "the row scores above its own group sizes"
    assert r51.answer_word(0.025) == "the row is not told apart from its own group sizes"
    assert r51.margin_word(0.01) == "m23's margin is the larger"
    assert r51.margin_word(0.0099) == r51.margin_word(-0.0099) == "about the same margin"
    assert r51.margin_word(-0.01) == "B3-behaviour's margin is the larger"
