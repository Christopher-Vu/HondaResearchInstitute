"""Reduced-pool scorer, admission modes, top-k order and bands, on synthetic pools."""
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("pair_influence_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
from score_views import Model, build_pool, pooled_row  # noqa: E402  (on sys.path once run.py is loaded)


def pair_routes(n, gap, slice_failed, twin_failed, seed=None):
    pair = f"f2d-{n}" if seed is None else f"f2d-{n}-s{seed}"
    tag = f"{n}" if seed is None else f"{n}s{seed}"
    return [{"id": f"s{tag}", "pair": pair, "role": "pilot_slice", "failed": slice_failed,
             "practice_gaps": [gap], "neighbourhood_of": []},
            {"id": f"t{tag}", "pair": pair, "role": "pilot_neighbourhood", "failed": twin_failed,
             "practice_gaps": [], "neighbourhood_of": [gap]}]


def toy_model():
    """Unit U: pair 1 fails under three seeds, pairs 2-4 once each; pairs 5 and 86 never fail."""
    routes = [r for seed in (None, 25, 26) for r in pair_routes(1, "U", True, False, seed)]
    for n in (2, 3, 4):
        routes += pair_routes(n, "U", True, False)
    routes += pair_routes(5, "U", False, False) + pair_routes(86, "U", False, False)
    return Model("toy", routes)


AXES = {"m23": [["s1", "s1s25", "s1s26"], ["s2", "s3"], ["s1", "s1s25", "s1s26", "s4"]],
        "B3_behaviour": [["s2", "s3", "s4"]]}


def test_full_pool_matches_pooled_row(tmp_path):
    model = toy_model()
    pool = build_pool({"toy": model}, 3, 0)
    for row, axes in AXES.items():
        path = tmp_path / f"{row}.json"
        path.write_text(json.dumps({"axes": [{"name": str(i), "rollouts": a} for i, a in enumerate(axes)]}))
        stored = pooled_row(pool, {"toy": path}, {"toy": ["U"]})
        mine = run.reduced_scores(model, {row: axes}, frozenset(), ["U"])["rows"][row]
        for metric in run.METRICS:
            assert mine[metric]["score"] == pytest.approx(stored[metric][0], abs=1e-12)


def test_planted_pair_carries_the_unit():
    model = toy_model()
    def top10(removed):
        return run.reduced_scores(model, AXES, frozenset(removed), ["U"])["rows"]["m23"]["top10"]["score"]
    assert top10(()) == pytest.approx(4 / 6)  # axis 3 holds 4 of the 6 failing slice routes
    assert top10({"f2d-1"}) == pytest.approx(2 / 3)  # axis 2 then covers 2 of the 3 left
    assert top10({"f2d-4"}) == pytest.approx(3 / 5)  # axis 3 repeats axis 1 and is dropped


def test_emptied_and_repeated_axes_follow_first_distinct():
    model = toy_model()
    scored = run.reduced_scores(model, {"row": [["s1"], ["s1s25"], ["s2"]]}, frozenset({"f2d-1"}), ["U"])
    # both pair-1 axes become empty: one empty axis is kept, the repeat is dropped, so s2 moves to rank 2
    assert scored["rows"]["row"]["rank_averaged"]["score"] == pytest.approx((0 + 9 * (1 / 3)) / 10)


def test_pair_without_failures_has_zero_delta_in_fixed_mode():
    pool = run.Pool(toy_model(), AXES, ["U"], "F")
    full, without = pool.values(), pool.values({"f2d-5"})
    assert all(full[q] == without[q] for q in full)


def test_reevaluated_admission_drops_and_adds_units():
    routes = [r for n in range(1, 6) for r in pair_routes(n, "U", True, False)] + pair_routes(6, "U", False, False)
    routes += [r for n in range(7, 12) for r in pair_routes(n, "V", True, n >= 10)]
    routes += [r for n in (12, 13) for r in pair_routes(n, "V", False, True)]
    routes += [r for n in range(14, 20) for r in pair_routes(n, "W", True, False)]
    pool = run.Pool(Model("toy", routes), {"m23": [["s1", "s2"]]}, ["U", "W"], "R")
    assert pool.units() == ["U", "W"]  # V: 2*5*7 = 70 < 3*4*7 = 84; without pair 12, 60 >= 54
    assert run.admission_changes(pool) == {"f2d-1": {"dropped": ["U"], "added": []},
                                           "f2d-2": {"dropped": ["U"], "added": []},
                                           "f2d-3": {"dropped": ["U"], "added": []},
                                           "f2d-4": {"dropped": ["U"], "added": []},
                                           "f2d-5": {"dropped": ["U"], "added": []},
                                           "f2d-12": {"dropped": [], "added": ["V"]},
                                           "f2d-13": {"dropped": [], "added": ["V"]}}


def test_order_breaks_ties_by_pair_number_and_rounds_float_noise():
    deltas = {"f2d-10": 0.2, "f2d-2": 0.2 + 1e-15, "f2d-3": 0.5, "f2d-1": -0.1}
    assert run.order(deltas, largest=True) == ["f2d-3", "f2d-2", "f2d-10", "f2d-1"]
    assert run.order(deltas, largest=False) == ["f2d-1", "f2d-2", "f2d-10", "f2d-3"]


@pytest.mark.parametrize("shares, expected", [
    ({1: 0.5, 2: 0.6, 3: 0.7}, "single-pair"),
    ({1: 0.49, 2: 0.3, 3: 0.5}, "few-pair"),
    ({1: 0.49, 2: 0.49, 3: 0.49}, "distributed"),
    ({1: None, 2: None, 3: None}, "no lead"),
])
def test_bands(shares, expected):
    assert run.band(shares) == expected


def test_contrast_summary_uses_joint_removal_and_flags_flips():
    pool = run.Pool(toy_model(), AXES, ["U"], "F")
    q = "contrast:m23-B3_behaviour:top10"
    full = pool.values()[q]
    assert full == pytest.approx(4 / 6 - 3 / 6)
    deltas = {p: full - pool.values({p})[q] for p in pool.pairs}
    summary = run.summarize(pool, q, deltas)
    assert summary["top_pair"] == "f2d-1" and summary["top"]["1"]["flips"]  # rival then matches all 3 left
    assert summary["top"]["2"]["without"] == pool.values(summary["top"]["2"]["pairs"])[q]
    assert summary["single_flips"] == ["f2d-1"]
    assert summary["focus_delta"] == 0.0
    assert run.flips(0.1, 0.0) and run.flips(-0.1, 0.0) and not run.flips(0.1, 0.05)
