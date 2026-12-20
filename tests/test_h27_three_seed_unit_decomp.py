"""New pieces of results/h21/h27-three-seed-unit-decomp/run.py (D37), checked on hand numbers."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-unit-decomp/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_unit_decomp", SCRIPT)
d37 = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_unit_decomp"] = d37
spec.loader.exec_module(d37)


def test_add_row_matches_describe_pool_arithmetic():
    described = {"primary": ["a", "b"], "floor": {"joint": 0.1, "at_joint_size": {"a": 0.08, "b": 0.12, "c": 0.0}}}
    per_unit = {"a": {"rank_averaged": 0.3}, "b": {"rank_averaged": 0.1}, "c": {"rank_averaged": 0.5}}
    row = d37.add_row(described, per_unit)
    assert row["score"] == pytest.approx(0.2) and row["ratio"] == pytest.approx(2.0)
    assert per_unit["a"]["share"] == pytest.approx(0.75) and per_unit["c"]["share"] is None
    assert per_unit["a"]["unit_ratio"] == pytest.approx(3.75) and per_unit["c"]["unit_ratio"] is None


def test_unit_ranking_uses_magnitude_and_skips_the_floor():
    assert d37.unit_ranking({"floor": 9.0, "a": -0.5, "b": 0.2, "c": 0.6}) == ["c", "a", "b"]


def test_rank_keep_labels():
    two = {"floor": 1.0, "p": -0.6, "r": -0.13, "x": 0.09, "q": 0.01}
    same = d37.rank_keep(two, {"floor": 0.0, "p": 0.7, "r": -0.25, "x": 0.2, "q": 0.0})
    assert same["reading"] == "keeps"
    absent = d37.rank_keep(two, {"floor": 0.0, "p": 0.7, "r": -0.25, "a": 0.22, "q": 0.1})
    assert absent["reading"] == "top keeps" and absent["units"][2]["three_seed_rank"] is None
    changed = d37.rank_keep(two, {"p": 0.1, "r": -0.25})
    assert changed["reading"] == "changes" and changed["units"][0]["three_seed_rank"] == 2


def test_louo_reading_flags_flips_zero_and_ratios_at_one():
    by_unit = {"a": {"difference": 0.3, "three_seed": 2.0}, "b": {"difference": -0.1, "three_seed": 1.5},
               "c": {"difference": 0.0, "three_seed": 1.0}}
    reading = d37.louo_reading(0.67, by_unit)
    assert reading["reading"] == "sign rests on" and reading["rests_on"] == ["b", "c"]
    assert reading["three_seed_at_or_below_1"] == ["c"]
    assert d37.louo_reading(-0.2, {"a": {"difference": -0.1, "three_seed": 1.2}})["reading"] == "sign holds"


def test_draw_terms_sum_to_total_and_draw_zero_is_the_point():
    rng = np.random.default_rng(3)
    p21, p27 = ["a", "b", "c"], ["a", "b", "d"]
    u21 = {u: rng.random(5) for u in p21}
    u27 = {u: rng.random(5) for u in p27}
    f21, f27 = 0.08 + 0.02 * rng.random(5), 0.08 + 0.02 * rng.random(5)
    terms, total = d37.draw_terms(u21, u27, p21, p27, f21, f27)
    assert np.allclose(sum(terms.values()), total)
    s21 = np.mean([u21[u] for u in p21], axis=0) / f21
    s27 = np.mean([u27[u] for u in p27], axis=0) / f27
    assert np.allclose(total, s27 - s21)
    point = d37.unit_decomp.decompose({u: v[0] for u, v in u21.items()}, {u: v[0] for u, v in u27.items()},
                                      p21, p27, f21[0], f27[0])
    assert all(terms[k][0] == pytest.approx(v) for k, v in point["terms"].items())


def test_term_summary_reads_shares_only_when_the_total_clears_zero():
    total = np.array([1.0, 0.5, 1.5, 0.0, 2.0])
    term = np.array([0.6, 0.4, 0.9, 0.1, 1.0])
    top = np.array(["u", "u", "v", "u", "u"])
    clear = d37.term_summary(term, total, top, "u", "above")
    assert clear["share_read"] and clear["share"]["point"] == pytest.approx(0.6)
    assert clear["share"]["non_finite_draws"] == 1 and clear["label"] == "above"
    assert clear["same_sign_as_point"] == 1.0 and clear["largest_unit_term_in"] == 0.75
    murky = d37.term_summary(term, total, top, "u", "includes")
    assert not murky["share_read"] and murky["share_note"].startswith("not read")
