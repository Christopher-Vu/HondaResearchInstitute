"""Labels and agree/differ rules of results/h21/h27-three-seed-robust/run.py, checked on hand numbers."""
import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-robust/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_robust", SCRIPT)
robust = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_robust"] = robust
spec.loader.exec_module(robust)
from score_views import Model  # noqa: E402  (on sys.path once run.py is loaded)


@pytest.mark.parametrize("interval, expected", [
    ([1.10, 2.0], "above"), ([0.2, 0.90], "below"), ([0.80, 1.41], "includes"),
    ([1.0037, 2.75], "edge"), ([0.5, 1.02], "edge"), ([0.98, 1.5], "edge"),
])
def test_ratio_label_against_floor_with_edge_band(interval, expected):
    assert robust.label(interval, 1, robust.RATIO_EDGE) == expected


def test_compare_needs_both_labels_clear_of_the_edge():
    assert robust.compare("above", "above") == "agrees"
    assert robust.compare("includes", "below") == "differs"
    assert robust.compare("edge", "below") == "no reading"
    assert robust.compare("metric-stable", "no reading") == "no reading"


def pair(a, b, rank, top):
    return {"a": a, "b": b, "rank_averaged": {"interval": rank}, "top10": {"interval": top}}


def test_partial_order_label():
    sensitive = [pair("x", "y", [-0.12, -0.019], [-0.16, 0.024]), pair("x", "z", [-0.1, 0.1], [-0.1, 0.1])]
    out = robust.partial_order_label(sensitive)
    assert out["label"] == "metric-sensitive" and out["changed"] == [
        {"a": "x", "b": "y", "rank_averaged": -1, "top10": 0}]
    assert robust.partial_order_label([pair("x", "y", [0.01, 0.1], [0.02, 0.2])])["label"] == "metric-stable"
    edge_only = [pair("x", "y", [-0.1, 0.1], [-0.1, 0.002])]
    assert robust.partial_order_label(edge_only)["label"] == "no reading"


def test_axis_label_small_one_pair_and_large_spread():
    h21b = {"best_axis_size": 4, "overlap": 4, "best_rank": 9, "failing_slice": 9,
            "overlap_pairs": ["f2d-86", "f2d-86", "f2d-86", "f2d-88"]}
    two_seed = {"best_axis_size": 98, "overlap": 6, "best_rank": 1, "failing_slice": 6,
                "overlap_pairs": ["f2d-85", "f2d-86", "f2d-86", "f2d-87", "f2d-88", "f2d-89"]}
    assert robust.axis_label(h21b)["size"] == "small" and robust.axis_label(h21b)["one_pair"]
    assert robust.axis_label(h21b)["top_pair"] == "f2d-86"
    assert robust.axis_label(two_seed)["size"] == "large" and not robust.axis_label(two_seed)["one_pair"]
    assert not robust.axis_label({**h21b, "overlap": 0, "overlap_pairs": []})["one_pair"]


def test_pairing_requires_identical_pair_keys():
    a = Model("a", [{"id": "1", "pair": "f2d-1-s24"}, {"id": "2", "pair": "f2d-2"}])
    b = Model("b", [{"id": "3", "pair": "f2d-1"}, {"id": "4", "pair": "f2d-2-s28"}])
    assert robust.assert_paired(a, b) == ["f2d-1", "f2d-2"]
    with pytest.raises(SystemExit):
        robust.assert_paired(a, Model("c", [{"id": "5", "pair": "f2d-3"}]))
