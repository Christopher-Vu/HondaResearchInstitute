"""Code audit r44: the recount's own rules on toy inputs, and two pool facts D51's answer rests on.

    cd results/h21/code-audit-20261225-r44 && PYTHONPATH=../../../src /opt/miniconda3/bin/python -m pytest -q test_recount_r44.py
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import kendalltau

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recount_r44", HERE / "recount_r44.py")
r44 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r44)


def test_percentile_is_numpys_linear_rule():
    x = np.random.default_rng(3).normal(size=2001)
    assert r44.interval(x) == pytest.approx([np.percentile(x[1:], 2.5), np.percentile(x[1:], 97.5)], abs=1e-15)


def test_tau_b_matches_scipy_with_ties():
    rng = np.random.default_rng(5)
    for _ in range(50):
        x, y = rng.integers(0, 4, 8).tolist(), rng.integers(0, 4, 8).tolist()
        if len(set(x)) > 1 and len(set(y)) > 1:
            assert r44.tau_b(x, y) == pytest.approx(kendalltau(x, y)[0], abs=1e-12)


def test_majority_needs_strictly_more_than_half_of_scored_copies():
    routes = [{"id": f"{p}{s}", "pair": p, "role": "pilot_slice"} for p, n in (("a", 5), ("b", 2), ("c", 1)) for s in range(n)]
    items = r44.Items(routes, "majority")
    assert items.map(["a0", "a1"]) == frozenset()
    assert items.map(["a0", "a1", "a2"]) == {("a", "pilot_slice")}
    assert items.map(["b0"]) == frozenset() and items.map(["b0", "b1"]) == {("b", "pilot_slice")}
    assert items.map(["c0", "x"]) == {("c", "pilot_slice")}
    any_copy = r44.Items(routes, "any")
    assert any_copy.map(["a4"]) == {("a", "pilot_slice")}
    # empty groups dropped, copies skipped, first 10 distinct kept
    run = [["x"], ["a0"], ["a1"], ["b0"]] + [[f"a{i % 5}", "c0"] for i in range(3)]
    assert any_copy.kept(run) == [{("a", "pilot_slice")}, {("b", "pilot_slice")},
                                  {("a", "pilot_slice"), ("c", "pilot_slice")}]


@pytest.fixture(scope="module")
def score():
    path = HERE / "score.json"
    return json.loads(path.read_text())


def test_route_level_reproduces_h28_and_fullyblocked_item(score):
    stored = json.loads(r44.STORED.read_text())
    assert abs(score["gate"]["lead"] - stored["caption_minus"]["B3_behaviour"]["delta"]) < 1e-12
    any_rule = score["focus_groups"]["F2D_FullyBlocked"]["any"]
    assert any_rule["unit_items"] == [f"('f2d-{n}', 'pilot_slice')" for n in (30, 31, 32, 33)]
    assert any_rule["rows"]["B3_behaviour"][0][3] == [1, 0.25]


def test_primary_cell_rounds_to_0021_not_0022(score):
    lead = score["readings"]["any/rank_averaged"]["contrasts"]["B3_behaviour"]["pair"][0]
    assert round(lead, 3) == 0.021 and round(lead, 4) == 0.0215
