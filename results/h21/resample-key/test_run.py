"""Cluster keys, draw weights and the locked reading rule, on synthetic pools."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location("resample_key_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
from score_views import Model, build_pool  # noqa: E402  (on sys.path once run.py is loaded)


def route(rid, pair, seed, role, scenario, failed=False):
    base = pair if seed == 0 else f"{pair}-s{seed}"
    return {"id": rid, "base_id": base, "pair": base, "role": role, "scenario": scenario, "failed": failed,
            "practice_gaps": ["U"] if role == "pilot_slice" else [], "neighbourhood_of": []}


def toy_model():
    """Three pairs under two seeds; f2d-1 and f2d-2 share a slice scenario, twins carry other or null scenarios."""
    routes = []
    for pair, slice_scenario, twin_scenario in (("f2d-1", "A", None), ("f2d-2", "A", "Z"), ("f2d-3", "B", "A")):
        for seed in (0, 25):
            routes.append(route(f"{pair}/{seed}/s", pair, seed, "pilot_slice", slice_scenario, failed=True))
            routes.append(route(f"{pair}/{seed}/t", pair, seed, "pilot_neighbourhood", twin_scenario))
    return Model("toy", routes)


def test_pair_key_strips_the_seed_and_scenario_key_follows_the_slice():
    model = toy_model()
    assert run.cluster_labels(model, "pair") == ["f2d-1"] * 4 + ["f2d-2"] * 4 + ["f2d-3"] * 4
    assert run.cluster_labels(model, "scenario") == ["A"] * 8 + ["B"] * 4
    assert run.cluster_labels(model, "route") == [r["id"] for r in model.routes]


def test_scenario_key_refuses_a_pair_with_two_slice_scenarios():
    model = toy_model()
    model.routes[2]["scenario"] = "C"   # f2d-1's seed-25 slice
    with pytest.raises(AssertionError):
        run.cluster_labels(model, "scenario")


def test_pair_weights_are_build_pool_exactly():
    model = toy_model()
    _, weights = run.cluster_weights(run.cluster_labels(model, "pair"), 50, 0)
    assert np.array_equal(weights, build_pool({"toy": model}, 50, 0).weights["toy"])


@pytest.mark.parametrize("key", ["route", "pair", "scenario"])
def test_routes_of_one_cluster_share_a_weight_and_draw_zero_is_the_full_pool(key):
    labels = run.cluster_labels(toy_model(), key)
    clusters, weights = run.cluster_weights(labels, 200, 0)
    assert np.array_equal(weights[0], np.ones(len(labels)))
    for c in clusters:
        columns = weights[:, [i for i, l in enumerate(labels) if l == c]]
        assert np.all(columns == columns[:, :1])
    per_cluster = weights[1:, [labels.index(c) for c in clusters]]
    assert np.all(per_cluster.sum(axis=1) == len(clusters))


def test_interval_class_and_deciding_end():
    assert run.interval_class(0.1, 0.3, 0.0) == "above"
    assert run.interval_class(-0.3, -0.1, 0.0) == "below"
    assert run.interval_class(0.9, 1.2, 1.0) == "includes"
    assert run.deciding_end({"lower": 0.9, "upper": 1.5, "null": 1.0, "class": "includes"}) == 0.9
    assert run.deciding_end({"lower": -0.5, "upper": 0.02, "null": 0.0, "class": "includes"}) == 0.02


def make(key, lower, upper, point=0.1, median=0.1, null=0.0, sid="D1"):
    return {"id": sid, "statement": "s", "pool": "h21b", "null": null, "key": key, "point": point,
            "median": median, "lower": lower, "upper": upper, "class": run.interval_class(lower, upper, null),
            "direction_change": (median - null) * (point - null) < 0}


def test_reading_robust_when_nothing_moves():
    cells = [make("pair", -0.1, 0.3), make("route", -0.05, 0.25), make("scenario", -0.2, 0.4)]
    run.compare_with_pair(cells)
    assert run.reading(cells, ("route", "scenario"))["verdict"] == "robust to the resampling unit"


def test_reading_key_sensitive_on_a_clear_change():
    cells = [make("pair", -0.1, 0.3), make("route", 0.05, 0.25), make("scenario", -0.2, 0.4)]
    run.compare_with_pair(cells)
    out = run.reading(cells, ("route", "scenario"))
    assert out["verdict"] == "key-sensitive"
    assert [(c["key"], c["change"], c["marginal"]) for c in out["changes"]] == [("route", "stronger", False)]
    assert run.reading(cells, ("scenario",))["verdict"] == "robust to the resampling unit"


def test_reading_no_clear_verdict_when_the_only_change_is_marginal():
    # pair width 0.4, so delta = 0.01; the route lower end 0.005 sits inside it
    cells = [make("pair", -0.1, 0.3), make("route", 0.005, 0.25), make("scenario", -0.2, 0.4)]
    run.compare_with_pair(cells)
    out = run.reading(cells, ("route", "scenario"))
    assert out["verdict"] == "no clear verdict" and out["changes"][0]["marginal"]


def test_direction_change_alone_makes_it_key_sensitive():
    cells = [make("pair", 0.9, 1.5, point=1.2, median=1.1, null=1.0, sid="D6"),
             make("scenario", 0.7, 1.4, point=1.2, median=0.95, null=1.0, sid="D6")]
    run.compare_with_pair(cells)
    out = run.reading(cells, ("scenario",))
    assert out["verdict"] == "key-sensitive" and out["changes"][0]["direction_change"]


def test_cells_outside_the_decision_set_never_enter_the_reading():
    cells = [make("pair", -0.1, 0.3, sid=""), make("route", 0.05, 0.25, sid="")]
    run.compare_with_pair(cells)
    assert run.reading(cells, ("route",))["verdict"] == "robust to the resampling unit"
