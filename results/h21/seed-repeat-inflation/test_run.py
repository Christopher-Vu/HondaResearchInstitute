"""Distinct-pair collapse, its random floor and the subset plans, on synthetic pools."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location("seed_repeat_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
from score_views import Model, Pool, build_pool, pooled_row  # noqa: E402  (on sys.path once run.py is loaded)


def route(rid, pair, seed, role, failed, gap="U"):
    base = pair if seed == 0 else f"{pair}-s{seed}"
    slice_ = role == "pilot_slice"
    return {"id": rid, "base_id": base, "pair": base, "role": role, "failed": failed,
            "practice_gaps": [gap] if slice_ else [], "neighbourhood_of": [] if slice_ else [gap]}


def two_pair_model():
    return Model("toy", [
        route("a0s", "f2d-1", 0, "pilot_slice", True), route("a0t", "f2d-1", 0, "pilot_neighbourhood", False),
        route("a1s", "f2d-1", 25, "pilot_slice", False), route("a1t", "f2d-1", 25, "pilot_neighbourhood", True),
        route("b0s", "f2d-2", 0, "pilot_slice", False), route("b0t", "f2d-2", 0, "pilot_neighbourhood", False),
        route("b1s", "f2d-2", 25, "pilot_slice", True), route("b1t", "f2d-2", 25, "pilot_neighbourhood", False),
    ])


AXES = [["a0s", "a1t"], ["a1s"], ["b1s", "not-in-pool"]]


def test_pair_collapse_merges_seeds_and_drops_repeated_axes():
    model = two_pair_model()
    assert run.collapse_axes(AXES, model, run.KEYS["pair"]) == [frozenset({"f2d-1"}), frozenset({"f2d-2"})]
    assert run.collapse_units(model, run.KEYS["pair"], ["U"]) == [frozenset({"f2d-1", "f2d-2"})]


def test_scenario_collapse_keeps_slice_and_twin_apart():
    model = two_pair_model()
    axes = run.collapse_axes(AXES, model, run.KEYS["scenario"])
    assert axes == [frozenset({"f2d-1|pilot_slice", "f2d-1|pilot_neighbourhood"}), frozenset({"f2d-1|pilot_slice"}),
                    frozenset({"f2d-2|pilot_slice"})]


def test_pair_score_by_hand():
    model = two_pair_model()
    ones = np.ones((1, len(model.routes)))
    scores = {}
    for key in ("route", "pair"):
        items, weights = run.item_weights(model, run.KEYS[key], ones)
        gaps = run.collapse_units(model, run.KEYS[key], ["U"])
        scores[key] = run.row_draws(run.collapse_axes(AXES, model, run.KEYS[key]), gaps, items, weights)[0]
    assert scores["route"] == pytest.approx((2 * 1 / 3 + 8 * 1 / 2) / 10)   # 1/3 for k = 1, 2; {b1s} gives 1/2 from k = 3
    assert scores["pair"] == pytest.approx(0.5)   # {f2d-1} already gives 1/2 at k = 1, via the failing twin a1t's pair


def test_route_key_reproduces_the_scorer_under_the_bootstrap(tmp_path):
    model = two_pair_model()
    path = tmp_path / "axes.json"
    path.write_text(json.dumps({"axes": [{"rollouts": a} for a in AXES]}))
    weights = build_pool({"p": model}, 50, 0).weights["p"]
    direct = pooled_row(Pool({"p": model}, {"p": weights}, 2), {"p": path}, {"p": ["U"]})["rank_averaged"]
    items, item_w = run.item_weights(model, run.KEYS["route"], weights)
    gaps = run.collapse_units(model, run.KEYS["route"], ["U"])
    mine = run.row_draws(run.collapse_axes(AXES, model, run.KEYS["route"]), gaps, items, item_w)
    assert np.allclose(mine, direct, rtol=0, atol=1e-12)


def test_pair_weights_are_pair_counts():
    model = two_pair_model()
    weights = build_pool({"p": model}, 50, 0).weights["p"]
    items, item_w = run.item_weights(model, run.KEYS["pair"], weights)
    assert items == ["f2d-1", "f2d-2"]
    assert np.array_equal(item_w[:, 0], weights[:, 0]) and np.array_equal(item_w[:, 1], weights[:, 4])
    assert np.all(item_w.sum(axis=1) == 2)


def many_pair_model(n_pairs=40, seeds=(0, 25, 26)):
    """Every slice fails; only pair 0's slices belong to unit U, the rest to an unscored type."""
    routes = []
    for p in range(n_pairs):
        for s in seeds:
            gap = "U" if p == 0 else "Other"
            routes.append(route(f"{p}-{s}-s", f"f2d-{p}", s, "pilot_slice", True, gap))
            routes.append(route(f"{p}-{s}-t", f"f2d-{p}", s, "pilot_neighbourhood", False, gap))
    return Model("many", routes)


def test_floor_draws_from_failing_pairs_not_routes():
    model = many_pair_model()
    gaps = run.collapse_units(model, run.KEYS["pair"], ["U"])
    failing, matrix = run.failing_gaps(model, run.KEYS["pair"], gaps)
    assert len(failing) == 40 and matrix.sum() == 1
    floor = run.method_free_floor(matrix, 2000, 0)
    # One failing pair among n: at any size s, Jaccard 1/s with chance s/n per axis, so the mean is 5.5/n.
    assert floor["best_size_mean"] == pytest.approx(5.5 / 40, abs=0.02)
    route_failing, _ = run.failing_gaps(model, run.KEYS["route"], run.collapse_units(model, run.KEYS["route"], ["U"]))
    assert len(route_failing) == 120


def test_weighted_floor_draw_zero_is_the_full_pool_floor():
    model = many_pair_model(n_pairs=20)
    weights = build_pool({"p": model}, 3, 0).weights["p"]
    items, item_w = run.item_weights(model, run.KEYS["pair"], weights)
    failing, matrix = run.failing_gaps(model, run.KEYS["pair"], run.collapse_units(model, run.KEYS["pair"], ["U"]))
    point, floors = run.floor_draws(matrix, item_w[:, [items.index(k) for k in failing]])
    assert floors.shape == (4,) and floors[0] == point["best_size_mean"]


def test_subset_plans_keep_one_seed_per_pair_and_whole_control_pairs():
    model = many_pair_model()
    single, control = run.subset_plans(model)
    assert len(single) == len(control) == run.SUBSET_DRAWS
    for subset in single[:20]:
        labels = {}
        for r in subset:
            labels.setdefault(run.pair_of(r), set()).add(r["base_id"])
        assert len(labels) == 40 and all(len(v) == 1 for v in labels.values()) and len(subset) == 80
    for subset in control[:20]:
        assert len({run.pair_of(r) for r in subset}) == run.CONTROL_PAIRS and len(subset) == 6 * run.CONTROL_PAIRS
    assert len({tuple(r["id"] for r in s) for s in single}) > 1


def test_bands_follow_the_locked_rule():
    assert [run.band(s) for s in (1.2, 0.5, 0.49, 0.25, 0.249, -0.3)] == ["most", "most", "part", "part", "not", "not"]
    assert [run.ground(e, 0.158) for e in (0.4, 0.316, 0.2, 0.158, 0.1, -0.2)] == \
        ["much", "much", "some", "some", "little_or_none", "little_or_none"]
