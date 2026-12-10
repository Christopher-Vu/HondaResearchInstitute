"""Arithmetic that results/h21/rank-transfer/run.py adds on top of score_views and chance."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "results/h21/rank-transfer/run.py"
spec = importlib.util.spec_from_file_location("rank_transfer", PATH)
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


def test_top_set_keeps_ties_at_the_cut():
    scores = {"a": 0.9, "b": 0.8, "c": 0.5, "d": 0.5, "e": 0.1}
    assert rt.top_set(scores, 2) == {"a", "b"}
    assert rt.top_set(scores, 3) == {"a", "b", "c", "d"}


def test_rank_correlations_known_values_and_constant_side():
    x = np.array([1.0, 2, 3, 4])
    assert rt.rank_correlations(x, x) == pytest.approx((1.0, 1.0))
    assert rt.rank_correlations(x, -x) == pytest.approx((-1.0, -1.0))
    assert all(np.isnan(rt.rank_correlations(x, np.ones(4))))


def test_method_bootstrap_counts_constant_draws_and_is_seeded():
    x, y = np.array([1.0, 2, 3]), np.array([1.0, 3, 2])
    a, b = rt.method_bootstrap(x, y, 500, 0), rt.method_bootstrap(x, y, 500, 0)
    assert a == b
    assert a["draws_used"] + a["draws_undefined"] == 500
    assert a["draws_undefined"] > 0  # three rows drawn with replacement are often all the same row
    assert a["spearman"] == pytest.approx(0.5)


def test_drop_split_means_and_difference():
    before = {"a": 1.0, "b": 0.9, "c": 0.5, "d": 0.4}
    after = {"a": 0.5, "b": 0.6, "c": 0.5, "d": 0.2}
    out = rt.drop_split(before, after, {"a", "b"}, 200, 0)
    assert out["top_mean_drop"] == pytest.approx(0.4)
    assert out["rest_mean_drop"] == pytest.approx(0.1)
    assert out["difference"] == pytest.approx(0.3)
    lo, hi = out["difference_interval"]
    assert 0.1 <= lo <= 0.3 <= hi <= 0.5


def test_retention_and_random_expectation():
    before = {r: float(i) for i, r in enumerate("abcdefghij")}
    after = dict(before)
    out = rt.retention(before, after, 5)
    assert out["kept"] == 5 and out["expected_if_random"] == pytest.approx(2.5)
    assert out["p_at_least_kept"] == pytest.approx(1 / 252)  # one of C(10, 5) orders keeps all five
    reversed_after = {r: -s for r, s in before.items()}
    assert rt.retention(before, reversed_after, 5)["kept"] == 0


def test_collapse_identical_keeps_first_in_order():
    sig = {"a": (1,), "b": (2,), "c": (1,), "d": (3,)}
    assert rt.collapse_identical(["c", "a", "b", "d"], sig) == ["c", "b", "d"]


def test_reading_rule():
    def cell(lo, hi, dlo):
        return {"all": {"spearman_interval": [lo, hi]}, "drop": {"difference_interval": [dlo, 1.0]}}
    yes = rt.reading({"variants": cell(0.1, 0.8, 0.1), "floor_ratio": cell(0.2, 0.9, 0.05)})
    assert yes["rank"] == "H21b rank predicts H27 rank" and yes["clear"]
    assert yes["lead_shrinks_more"] == "an H21b lead shrinks more than the rest"
    no = rt.reading({"variants": cell(-0.2, 0.5, -0.1), "floor_ratio": cell(-0.4, 0.3, 0.1)})
    assert no["rank"] == "H21b rank is not shown to predict H27 rank" and no["clear"]
    assert no["lead_shrinks_more"] == "not shown"
    mixed = rt.reading({"variants": cell(0.1, 0.8, 0), "floor_ratio": cell(-0.4, 0.3, 0)})
    assert not mixed["clear"]
