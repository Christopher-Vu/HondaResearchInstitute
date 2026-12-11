"""Tests for the admission, weighting, metric and decision arithmetic of run.py."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402


def test_pair_threshold_replaces_route_count_and_keeps_ratio_test_and_drops_wall():
    counts = {"F2D_A": [9, 15, 1, 15], "F2D_B": [6, 15, 6, 15], "F2D_Wall": [15, 15, 0, 15]}
    pairs = {"F2D_A": {f"p{i}": "r" for i in range(4)}, "F2D_B": {f"p{i}": "r" for i in range(10)},
             "F2D_Wall": {f"p{i}": "r" for i in range(5)}}
    sets = run.admission_sets(counts, pairs)
    assert sets["A0"] == ["F2D_A"]          # B fails the 1.5x ratio test, Wall is excluded by name
    assert sets["A1"] == ["F2D_A"]          # 4 failing pairs reach the >= 4 bar
    assert sets["A2"] == []                 # B has 10 pairs but still fails the ratio test
    assert sets["A5"] == list(run.NINE)     # fixed nine, Wall included, no test


def test_ratio_test_is_the_prereg_integer_form():
    assert run.ratio_test(3, 10, 2, 10)        # 30% vs 20%: exactly 1.5x
    assert not run.ratio_test(3, 10, 3, 10)
    assert not run.ratio_test(5, 10, 0, 0)     # no twins


def test_jaccard_and_dice_curves_pad_with_the_last_best():
    inter = np.array([[[1.0]], [[2.0]]])            # two axes, one unit, one draw
    axis_size = np.array([[[2.0]], [[4.0]]])
    curves = run.best_curves(inter, axis_size, np.array([[[3.0]]]))
    assert curves["J"][:, 0, 0].tolist() == pytest.approx([0.25, 0.4] + [0.4] * 8)
    assert curves["D"][:, 0, 0].tolist() == pytest.approx([0.4, 4 / 7] + [4 / 7] * 8)


def test_empty_union_scores_zero():
    curves = run.best_curves(np.zeros((1, 1, 1)), np.zeros((1, 1, 1)), np.zeros((1, 1, 1)))
    assert curves["J"].sum() == 0 and curves["D"].sum() == 0


def test_horizons():
    curve = np.arange(1, 11, dtype=float)[:, None, None]
    scores = run.horizon_scores(curve)
    assert scores["RA10"][0, 0] == 5.5 and scores["RA5"][0, 0] == 3.0
    assert scores["T5"][0, 0] == 5.0 and scores["T10"][0, 0] == 10.0


def test_unit_scores_on_routes_with_draw_weights():
    axes = np.array([[1, 1, 0, 0]], dtype=bool)
    gaps = np.array([[0, 1, 1, 0]], dtype=bool)
    weights = np.array([[1, 1, 1, 1], [0, 2, 1, 0]], dtype=float)
    scores = run.unit_scores(axes, gaps, weights)
    assert scores["J-T10"][0].tolist() == pytest.approx([1 / 3, 2 / 3])
    assert scores["D-T10"][0].tolist() == pytest.approx([0.5, 0.8])


def test_weightings_and_aggregate():
    gaps = np.array([[1, 1, 0], [0, 0, 1]], dtype=bool)
    reps = np.array([[1, 0, 0], [0, 0, 1]], dtype=bool)
    weights = np.array([[1, 1, 1], [2, 0, 1]], dtype=float)
    w = run.unit_weights(gaps, reps, weights)
    assert w["W1"].tolist() == [[2, 2], [1, 1]]
    assert w["W2"].tolist() == [[1, 2], [1, 1]]
    scores = np.array([[0.3, 0.3], [0.6, 0.6]])
    assert run.aggregate(scores, w["W0"]).tolist() == pytest.approx([0.45, 0.45])
    assert run.aggregate(scores, w["W1"]).tolist() == pytest.approx([0.4, 0.4])
    assert run.aggregate(scores, np.zeros((2, 2))).tolist() == [0, 0]


def pool_cell(rival_intervals: dict, pair_signs: dict) -> dict:
    rows = {r: {"minus_" + run.RIVAL: {"separated": rival_intervals.get(r, 0)}} for r in run.ROWS if r != run.RIVAL}
    rows[run.RIVAL] = {}
    pairs = [{"a": a, "b": b, "separated": pair_signs.get((a, b), 0)} for a, b in
             [("m23", "m40"), ("m23", "B3_behaviour"), ("m40", "B3_behaviour")]]
    return {"rows": rows, "pairs": pairs}


def full_cell(pool: dict, drop_signs=(1.0, 1.0)) -> dict:
    drop = {"ratio_drop": {"m23": drop_signs[0]}, "m23_drop_beyond_" + run.DROP_REFERENCE: {"delta": drop_signs[1]}}
    return {"h21b": pool, "h27": pool, "drop": drop}


def test_compare_flags_change_and_reversal():
    pre = full_cell(pool_cell({"m23": 1}, {("m23", "B3_behaviour"): 1}))
    same = run.compare(pre, full_cell(pool_cell({"m23": 1}, {("m23", "B3_behaviour"): 1})))
    assert same == {"defined": True, "changes": [], "reversals": []}
    lost = run.compare(pre, full_cell(pool_cell({}, {})))
    assert lost["changes"] == ["h21b C1", "h21b C2", "h27 C1", "h27 C2"] and lost["reversals"] == []
    flipped = run.compare(pre, full_cell(pool_cell({"m23": -1}, {("m23", "B3_behaviour"): -1})))
    assert "h21b B3_behaviour above m23" in flipped["reversals"]
    assert "h27 m23 below B3_behaviour" in flipped["reversals"]
    sign = run.compare(pre, full_cell(pool_cell({"m23": 1}, {("m23", "B3_behaviour"): 1}), (-1.0, 1.0)))
    assert sign["changes"] == ["C3"]


def test_undefined_pool_is_skipped_and_fully_undefined_cell_is_untestable():
    pre = full_cell(pool_cell({"m23": 1}, {}))
    half = {"h21b": pool_cell({"m23": 1}, {}), "h27": None, "drop": None}
    assert run.compare(pre, half) == {"defined": True, "changes": [], "reversals": []}
    none = {"h21b": None, "h27": None, "drop": None}
    assert run.factor_verdict([run.compare(pre, none)]) == "untestable"


def test_factor_and_overall_verdicts():
    ok = {"defined": True, "changes": [], "reversals": []}
    changed = {"defined": True, "changes": ["h21b C1"], "reversals": []}
    reversed_ = {"defined": True, "changes": ["h21b C2"], "reversals": ["h21b x above y"]}
    assert run.factor_verdict([ok, ok]) == "robust"
    assert run.factor_verdict([ok, ok, changed]) == "mixed"
    assert run.factor_verdict([ok, changed]) == "sensitive"          # half the cells changed
    assert run.factor_verdict([ok, ok, ok, reversed_]) == "sensitive"
    assert run.overall_verdict({"a": "robust", "b": "robust", "c": "robust"}) == "robust"
    assert run.overall_verdict({"a": "robust", "b": "mixed", "c": "sensitive"}) == "metric/admission sensitive"
    assert run.overall_verdict({"a": "robust", "b": "mixed", "c": "untestable"}) == "no clear verdict"
