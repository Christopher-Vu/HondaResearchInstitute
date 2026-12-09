"""The coverage arithmetic of results/h21/interval-calibration/run.py."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/interval-calibration/run.py"
spec = importlib.util.spec_from_file_location("interval_calibration", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["interval_calibration"] = run
spec.loader.exec_module(run)
from chance import binomial_ci  # noqa: E402  (on the path through the script's imports)


def test_rescale_shrinks_ends_about_the_point():
    assert run.rescale(2.0, [1.0, 4.0], 0.5) == [1.5, 3.0]
    assert run.rescale(2.0, None, 0.5) is None


def test_side_counts_ends_as_inside_and_names_the_miss():
    assert run.side(1.0, [1.0, 2.0]) == "inside" and run.side(2.0, [1.0, 2.0]) == "inside"
    assert run.side(0.9, [1.0, 2.0]) == "below"
    assert run.side(2.1, [1.0, 2.0]) == "above"
    assert run.side(1.5, None) == "undefined"


def test_clopper_pearson_matches_the_chance_floor_helper_at_95():
    for hits, n in ((285, 300), (0, 300), (300, 300), (150, 300)):
        assert np.allclose(run.clopper_pearson(hits, n, 0.95), binomial_ci(hits / n, n))


def test_undefined_counts_against_coverage_but_not_as_a_side_miss():
    out = run.coverage(["inside"] * 8 + ["below", "undefined"])
    assert out["coverage"]["share"] == 0.8 and out["lower_miss"]["share"] == 0.1 and out["upper_miss"]["share"] == 0


def test_calls_follow_the_bonferroni_interval():
    assert run.coverage(["inside"] * 285 + ["below"] * 8 + ["above"] * 7)["call"] == "calibrated"
    low = run.coverage(["inside"] * 240 + ["above"] * 60)
    assert low["call"] == "under-covers" and low["biased_low"] and not low["overcorrects"]
    assert run.coverage(["inside"] * 300)["call"] == "over-covers"


def test_method_call_names_the_calibrated_rows():
    ok, bad = {"call": "calibrated"}, {"call": "under-covers"}
    assert run.method_call({"m23": ok, "j09": ok}) == "calibrated"
    assert run.method_call({"m23": ok, "j09": bad}) == "calibrated in m23"
    assert run.method_call({"m23": bad}) == "not calibrated in any row"


def test_subpools_are_distinct_halves_and_reproducible():
    pairs = [f"p{i:03d}" for i in range(100)]
    first, again = run.subpool_pairs(pairs), run.subpool_pairs(pairs)
    assert len(first) == run.SUBPOOLS and all(np.array_equal(a, b) for a, b in zip(first, again))
    assert all(len(set(s.tolist())) == 50 for s in first)


def test_shrink_is_the_finite_population_factor():
    assert np.isclose(run.SHRINK ** 2, 1 - run.FRACTION)
