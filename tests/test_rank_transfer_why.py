"""Arithmetic that results/h21/rank-transfer-why/run.py adds on top of rank-transfer and score_views."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "results/h21/rank-transfer-why/run.py"
spec = importlib.util.spec_from_file_location("rank_transfer_why", PATH)
why = importlib.util.module_from_spec(spec)
spec.loader.exec_module(why)


def test_spearman_known_values_and_constant_side():
    x = np.array([1.0, 2, 3, 4])
    assert why.spearman(x, x[::-1]) == pytest.approx(-1.0)
    assert np.isnan(why.spearman(x, np.ones(4)))


def test_contrast_is_paired_and_skips_undefined_draws():
    high = {"spearman": 0.8, "_boot": np.array([0.9, 0.5, np.nan, 0.7])}
    low = {"spearman": 0.3, "_boot": np.array([0.4, 0.5, 0.1, np.nan])}
    out = why.contrast(high, low)
    assert out["difference"] == pytest.approx(0.5)
    assert out["draws_used"] == 2
    assert out["interval"][0] == pytest.approx(np.percentile([0.5, 0.0], 2.5))


def test_ols_exact_line_and_constant_x():
    x = np.array([0.0, 1, 2, 3])
    assert why.ols(x, 2 + 0.5 * x) == pytest.approx((2.0, 0.5))
    assert all(np.isnan(why.ols(np.ones(3), x[:3])))


def test_loo_residuals_by_hand():
    x, y = np.array([0.0, 1, 2]), np.array([0.0, 1, 3])
    # leaving out x=0: line through (1,1),(2,3) predicts -1; x=1: through (0,0),(2,3) predicts 1.5;
    # x=2: through (0,0),(1,1) predicts 2.
    assert why.loo_residuals(x, y) == pytest.approx([1.0, -0.5, 1.0])


def test_margins_solve_for_zero_and_for_the_lower_end():
    residuals = np.linspace(-0.4, 0.4, 41)  # P2.5 = -0.38
    out = why.margins(a=-0.1, b=0.5, residuals=residuals)
    assert out["d0"] == pytest.approx(0.2)  # -0.1 + 0.5 * 0.2 = 0
    assert out["d_plus"] == pytest.approx((0.38 + 0.1) / 0.5)
    assert -0.1 + 0.5 * out["d_plus"] + out["residual_interval"][0] == pytest.approx(0)
    assert why.margins(a=0.1, b=-0.2, residuals=residuals)["d_plus"] is None


def test_variance_shares_sum_to_one_and_constant_term_gets_zero():
    terms = {"a": np.array([1.0, 2, 3, 4]), "b": np.array([0.5, 0.5, 0.5, 0.5]), "c": np.array([0.0, 1, 0, 1])}
    shares = why.variance_shares(terms)
    assert sum(shares.values()) == pytest.approx(1.0)
    assert shares["b"] == pytest.approx(0.0)


def test_reading_rules():
    def c(lo):
        return {"interval": [lo, lo + 0.5]}
    neither = why.reading_a({"unit_set:top10": c(-0.1), "unit_set:rank_averaged": c(0.1),
                             "metric:named": c(-0.01), "metric:primary": c(0.2)})
    assert not neither["clear"] and neither["reading"].startswith("no conclusion")
    metric = why.reading_a({"unit_set:top10": c(-0.1), "unit_set:rank_averaged": c(0.1),
                            "metric:named": c(0.01), "metric:primary": c(0.2)})
    assert metric["metric"] and not metric["unit_set"] and metric["reading"] == "attributed to the metric"
    reg = {"slope_interval": [0.3, 0.7], "d_plus": 0.5, "largest_h21b_margin": 0.4}
    assert why.reading_b(reg).endswith("no H21b lead among the 24 rows reached d+")
    assert "not shown to carry" in why.reading_b({**reg, "slope_interval": [-0.1, 0.7]})
    assert "shrinkage not shown" in why.reading_b({**reg, "slope_interval": [0.3, 1.2]})
