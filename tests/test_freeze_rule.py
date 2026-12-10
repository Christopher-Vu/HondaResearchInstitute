"""Arithmetic that results/h21/freeze-rule/run.py adds on top of rank-transfer-why and score_views."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "results/h21/freeze-rule/run.py"
spec = importlib.util.spec_from_file_location("freeze_rule", PATH)
fr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fr)


def test_fitted_bar_is_largest_loser_lower_end_floored_at_zero():
    lower = np.array([0.3, 0.1, -0.2, 0.05])
    positive = np.array([True, False, False, True])
    keep = np.ones(4, dtype=bool)
    assert fr.fitted_bar(lower, positive, keep) == pytest.approx(0.1)
    assert fr.fitted_bar(lower, positive, keep & (np.arange(4) != 1)) == 0.0  # only loser left is below 0
    assert fr.fitted_bar(lower, np.ones(4, dtype=bool), keep) == 0.0  # no loser


def test_leave_one_out_excludes_the_row_itself():
    # Row 1 is the only loser above 0: fitted without it, the bar is 0, so it is frozen and is a false freeze.
    lower = np.array([0.3, 0.1, -0.2, 0.05])
    positive = np.array([True, False, False, True])
    out = fr.freeze_rules(lower, positive)
    assert out["loo_bars"] == pytest.approx([0.1, 0.0, 0.1, 0.1])
    assert out["loo_frozen_rows"] == [0, 1]
    assert (out["loo_fitted"]["hits"], out["loo_fitted"]["false_freezes"]) == (1, 1)
    assert out["default"]["frozen"] == 3
    assert out["bar_all_rows"] == pytest.approx(0.1)


def test_tally_chance_is_hypergeometric():
    frozen = np.array([True, True, False, False, False])
    positive = np.array([True, True, True, True, False])
    t = fr.tally(frozen, positive)
    assert t["base_rate"] == [4, 5]
    assert t["chance_no_false_freeze_if_random"] == pytest.approx(6 / 10)  # C(4,2)/C(5,2)


def test_reading_needs_transfer_a_freeze_and_no_false_freeze():
    def cand(lo, frozen, hits, false):
        return {"spearman_interval": [lo, 0.9],
                "primary": {"loo_fitted": {"frozen": frozen, "hits": hits, "false_freezes": false}, "bar_all_rows": 0.0}}
    cands = {"A": cand(-0.1, 2, 2, 0), "B": cand(0.4, 2, 2, 0), "C": cand(0.4, 3, 2, 1), "D": cand(0.3, 0, 0, 0)}
    assert fr.reading(cands)["answer"] == "B"
    cands["D"] = cand(0.3, 2, 2, 0)
    assert not fr.reading(cands)["clear"]  # tie on hits


def test_median_margin_is_per_unit_median_per_draw():
    units = fr.rt.NAMED
    per = {"rank_averaged": np.array([[0.4, 0.1], [0.2, 0.2], [0.0, 0.9]]), "top10": np.zeros((3, 2))}
    ref = {"rank_averaged": np.array([[0.1, 0.1], [0.1, 0.1], [0.1, 0.1]]), "top10": np.zeros((3, 2))}
    a = fr.candidate_draws(per, units, units, 1.0)["D"]
    b = fr.candidate_draws(ref, units, units, 1.0)["D"]
    assert np.median(a - b, axis=0) == pytest.approx([0.1, 0.1])
