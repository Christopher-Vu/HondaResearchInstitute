"""Arithmetic that results/h21/h27-three-seed-rank-transfer/run.py adds on top of rank-transfer and score_views."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

PATH = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-rank-transfer/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_rank_transfer", PATH)
d35 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d35
spec.loader.exec_module(d35)


def test_rho_draws_matches_scipy_and_marks_constant_draws():
    before = np.array([[1.0, 2, 3, 4], [1.0, 2, 3, 4], [4.0, 3, 2, 1]])
    after = np.array([[1.0, 3, 2, 4], [5.0, 5, 5, 5], [1.0, 2, 3, 4]])
    out = d35.rho_draws(before, after)
    assert out.shape == (3, 2)
    assert out[0, 0] == pytest.approx(stats.spearmanr(before[0], after[0])[0])
    assert out[0, 1] == pytest.approx(stats.kendalltau(before[0], after[0])[0])
    assert np.isnan(out[1]).all()
    assert out[2, 0] == pytest.approx(-1.0)


def test_summarise_takes_point_from_draw_zero_and_drops_undefined_draws():
    values = np.array([0.5, np.nan, 0.1, 0.2, 0.3])
    out = d35.summarise(values)
    assert out["point"] == 0.5
    assert out["draws_used"] == 3 and out["draws_undefined"] == 1
    assert out["interval"] == [pytest.approx(np.percentile([0.1, 0.2, 0.3], 2.5)),
                               pytest.approx(np.percentile([0.1, 0.2, 0.3], 97.5))]
    assert d35.summarise(np.array([0.1, np.nan]))["interval"] is None


@pytest.mark.parametrize("interval, expected", [([0.01, 0.5], "above"), ([-0.5, -0.01], "below"),
                                                ([-0.1, 0.4], "includes"), ([0.0, 0.4], "includes"),
                                                (None, "no value")])
def test_label_has_no_edge_band_and_zero_counts_as_inside(interval, expected):
    assert d35.label(interval) == expected


@pytest.mark.parametrize("labels, expected", [
    ({"variants": "above", "floor_ratio": "above"}, "H21b rank predicts H27 rank"),
    ({"variants": "includes", "floor_ratio": "includes"}, "not shown to predict"),
    ({"variants": "includes", "floor_ratio": "above"}, "no conclusion"),
    ({"variants": "below", "floor_ratio": "below"}, "no conclusion"),
    ({"variants": "above", "floor_ratio": "no value"}, "no conclusion")])
def test_reading_follows_rank_transfer_rule(labels, expected):
    assert d35.reading(labels) == expected


def test_difference_is_paired_and_leaves_out_a_draw_missing_on_either_side():
    a = np.array([0.8, 0.9, np.nan, 0.7, 0.6])
    b = np.array([0.2, 0.1, 0.3, np.nan, 0.5])
    out = d35.difference(a, b)
    assert out["point"] == pytest.approx(0.6)
    assert out["draws_used"] == 2 and out["draws_undefined"] == 2
    assert out["label"] == "higher"
    assert d35.difference(b, a)["label"] == "lower"
    assert d35.difference(np.array([0.0, 0.1, -0.1]), np.zeros(3))["label"] == "not shown to differ"
