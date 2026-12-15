"""Tests for the pair-collapsed rescore: collapse rules, identity key, weight sharing, and the locked readings."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "h21/rescore-final"))
_spec = importlib.util.spec_from_file_location("d26_run", HERE / "run.py")
d26 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d26)
from score_views import Model, build_pool, run_unit_scores, membership, first_distinct  # noqa: E402


def route(rid, pair, seed, role="pilot_slice", failed=True, gaps=("G",)):
    suffix = "" if seed == 24 else f"-s{seed}"
    return {"id": rid, "pair": f"{pair}{suffix}", "base_id": f"{pair}{suffix}", "role": role, "failed": failed,
            "practice_gaps": list(gaps) if role == "pilot_slice" else [], "neighbourhood_of": []}


@pytest.fixture
def model():
    return Model("toy", [
        route("a24", "f2d-1", 24), route("a25", "f2d-1", 25), route("a26", "f2d-1", 26, failed=False),
        route("t24", "f2d-1", 24, role="pilot_neighbourhood"),
        route("b24", "f2d-2", 24), route("b25", "f2d-2", 25, failed=False),
        route("c24", "f2d-3", 24, failed=False),
    ])


def test_any_majority_merged_units(model):
    gap = model.failing_slice("G")
    assert gap == {"a24", "a25", "b24"}
    for rule, expected in (("any", {("f2d-1", "pilot_slice"), ("f2d-2", "pilot_slice")}),
                           ("majority", {("f2d-1", "pilot_slice")}),
                           ("merged", {"f2d-1", "f2d-2"})):
        _, keyed, copies = d26.items_of(model, rule)
        assert d26.collapse(gap, keyed, copies, rule) == expected, rule


def test_majority_axis_needs_more_than_half(model):
    _, keyed, copies = d26.items_of(model, "majority")
    assert copies[("f2d-1", "pilot_slice")] == 3 and copies[("f2d-2", "pilot_slice")] == 2
    assert d26.collapse(frozenset({"a24", "b24"}), keyed, copies, "majority") == frozenset()
    assert d26.collapse(frozenset({"a24", "a25", "b24", "b25"}), keyed, copies, "majority") == {
        ("f2d-1", "pilot_slice"), ("f2d-2", "pilot_slice")}


def test_twin_kept_apart_unless_merged(model):
    for rule, hit in (("any", False), ("merged", True)):
        _, keyed, copies = d26.items_of(model, rule)
        axis = d26.collapse(frozenset({"t24"}), keyed, copies, rule)
        unit = d26.collapse(model.failing_slice("G"), keyed, copies, rule)
        assert bool(axis & unit) is hit, rule


def test_seed_copies_score_once(model):
    """An axis of three copies of one pair and one of another scores like one pair item at pair level."""
    pool = build_pool({"toy": model}, 5, 0)
    runs = {"r": [["a24", "a25", "b24"]]}
    pair = d26.score_rule(model, runs, ["G"], "any", pool.weights["toy"])
    assert pair["unit_items"] == {"G": 2}
    assert pair["rows"]["r"]["top10"][0, 0] == 1.0


def test_identity_key_matches_route_scoring(model):
    pool = build_pool({"toy": model}, 50, 0)
    runs = {"r": [["a24", "b24"], ["a25"], ["a24", "b24"]]}
    got = d26.score_rule(model, runs, ["G"], "route", pool.weights["toy"])["rows"]["r"]["rank_averaged"]
    index = {r: i for i, r in enumerate(model.ids)}
    axes = first_distinct([frozenset(a) for a in runs["r"]])
    ref = run_unit_scores(membership(axes, index), membership([model.failing_slice("G")], index),
                          pool.weights["toy"])["rank_averaged"]
    assert np.array_equal(got, ref)


def test_item_weights_shared_within_pair(model):
    pool = build_pool({"toy": model}, 20, 3)
    items, keyed, _ = d26.items_of(model, "merged")
    w = d26.item_weights(model, items, keyed, pool.weights["toy"])
    assert w.shape == (21, 3)
    broken = pool.weights["toy"].copy()
    broken[1, 0] += 1
    with pytest.raises(AssertionError):
        d26.item_weights(model, items, keyed, broken)


def test_readings():
    def rows(**deltas):
        out = {"m23": {"vs_m23": {"delta": 0.0, "label": "m23"}}}
        for name, (delta, lab) in deltas.items():
            out[name] = {"vs_m23": {"delta": delta, "label": lab}}
        return out
    assert d26.top_reading(rows(a=(0.0, "not separated"), b=(-0.1, "below m23"))) == "m23 first"
    assert d26.top_reading(rows(a=(0.01, "not separated"))) == "m23 passed, not shown"
    assert d26.top_reading(rows(a=(0.05, "above m23"))) == "m23 passed"
    assert d26.order_band(0.8) == "order kept" and d26.order_band(0.79) == "order partly changed"
    assert d26.order_band(0.49) == "order changed"
    assert d26.ranks({"a": 0.3, "b": 0.3, "c": 0.1}) == {"a": 1, "b": 1, "c": 3}
    assert d26.label([0.01, 0.2]) == "above m23" and d26.label([-0.2, -0.01]) == "below m23"
    assert d26.label([-0.1, 0.1]) == "not separated"
