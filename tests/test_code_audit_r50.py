"""Code audit r50's independent D56 recount (results/h21/code-audit-20261226-r50/recount.py): its gate passes on the stored
H21b rows and refuses a row that is not the stored one, its within-seed shuffle keeps every class count on every seed, and
its fixed words switch at the protocol's cut points."""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_r50", REPO / "results/h21/code-audit-20261226-r50/recount.py")
r50 = importlib.util.module_from_spec(spec)
sys.modules["recount_r50"] = r50
spec.loader.exec_module(r50)


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/h21/h21b/routes.jsonl").exists():
        pytest.skip("H21b dev data not present")
    pool = r50.Pool(r50.load_pool())
    return pool, {row: r50.Row(pool, r50.stored_run(stem)) for row, stem in r50.ROWS.items()}


def test_gate_passes_on_the_stored_rows(loaded):
    pool, rows = loaded
    checked = r50.gate(pool, rows)
    assert checked["values_checked"] == 80
    assert checked["largest_difference"] <= r50.TOL
    assert len(pool.routes) == 593 and Counter(pool.seed.tolist()) == {24: 52, 25: 56, 26: 66}
    assert round(checked["real"]["m23"]["named"]["top10"]["row"], 3) == 0.395
    assert round(checked["real"]["B3_behaviour"]["named"]["top10"]["row"], 3) == 0.152


def test_gate_refuses_a_row_that_is_not_the_stored_one(loaded):
    pool, rows = loaded
    with pytest.raises(SystemExit, match="recount gate failed"):
        r50.gate(pool, {**rows, "m23": rows["B3_behaviour"]})


def test_shuffle_keeps_each_class_count_on_each_seed_and_moves_members(loaded):
    pool, rows = loaded
    rng = np.random.default_rng(0)
    for row in rows.values():
        moved = row.shuffled(pool, rng)
        for s in r50.SEEDS:
            where = pool.by_seed[s]
            assert Counter(moved[where].tolist()) == Counter(row.class_of[where].tolist())
        assert r50.overlap_counts(row.groups(moved), pool) == r50.overlap_counts(row.stored, pool)
        assert not np.array_equal(moved, row.class_of)


def test_words_switch_at_the_protocol_cut_points():
    assert r50.place_word(0) == "above every null draw"
    assert r50.place_word(0.0249) == "in the null's top tail"
    assert r50.place_word(0.025) == r50.place_word(0.975) == "inside the null"
    assert r50.place_word(0.9751) == "below the null"
    assert r50.answer_word(0.0249) == "the row scores above its own group sizes"
    assert r50.answer_word(0.025) == "the row is not told apart from its own group sizes"
    assert r50.margin_word(0.01) == "m23's margin is the larger"
    assert r50.margin_word(0.0099) == r50.margin_word(-0.0099) == "about the same margin"
    assert r50.margin_word(-0.01) == "B3-behaviour's margin is the larger"
