"""The deterministic parts of results/h21/interval-calibration-size/run.py: sub-pool draws and rescaling factor."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/interval-calibration-size/run.py"
spec = importlib.util.spec_from_file_location("interval_calibration_size", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["interval_calibration_size"] = run
spec.loader.exec_module(run)

PAIRS = [f"p{i:03d}" for i in range(100)]


def test_rescaling_factor_is_root_one_minus_f():
    assert np.isclose(run.shrink(0.3), np.sqrt(0.7)) and np.isclose(run.shrink(0.7), np.sqrt(0.3))
    assert run.shrink(0.5) == run.ic.SHRINK


def test_subpools_have_the_size_of_their_fraction_and_no_repeated_pair():
    for f, n in ((0.3, 30), (0.7, 70)):
        draws = run.subpool_pairs(PAIRS, f, run.SUBPOOLS, run.streams(f)["subpools"])
        assert len(draws) == run.SUBPOOLS
        assert all(len(set(s.tolist())) == n and np.all(np.diff(s) > 0) for s in draws)


def test_subpools_are_reproducible_and_differ_between_sizes():
    first = run.subpool_pairs(PAIRS, 0.3, 5, run.streams(0.3)["subpools"])
    again = run.subpool_pairs(PAIRS, 0.3, 5, run.streams(0.3)["subpools"])
    assert all(np.array_equal(a, b) for a, b in zip(first, again))
    seventy = run.subpool_pairs(PAIRS, 0.7, 5, run.streams(0.7)["subpools"])
    assert not all(set(a.tolist()) <= set(b.tolist()) for a, b in zip(first, seventy))


def test_half_size_with_the_first_seed_is_the_first_tests_draw():
    mine = run.subpool_pairs(PAIRS, 0.5, run.ic.SUBPOOLS, run.ic.SEED)
    assert all(np.array_equal(a, b) for a, b in zip(mine, run.ic.subpool_pairs(PAIRS)))


def test_seed_streams_carry_the_size_and_stay_apart_from_the_first_test():
    assert run.streams(0.3) == {"subpools": (20261209, 30), "seed": (20261209, 30), "key_seed": (20261210, 30)}
    assert run.streams(0.7)["seed"] == (20261209, 70)


def test_bootstrap_weights_resample_only_chosen_pairs():
    data = {"pairs": PAIRS[:4], "route_pair": np.array([0, 0, 1, 2, 3, 3])}
    weights = run.counts_for(np.array([1, 3]), data, np.random.default_rng(0), 50)
    assert weights.shape == (51, 6)
    assert np.array_equal(weights[0], [0, 0, 1, 0, 1, 1])
    assert np.all(weights[1:, [0, 1, 3]] == 0) and np.all(weights[1:, 2] + weights[1:, 4] == 2)


def test_differences_flags_only_values_past_tolerance():
    want = {"a": [1.0, 2.0], "b": {"c": None, "d": "x"}}
    assert run.differences({"a": [1.0, 2.0 + 1e-12], "b": {"c": None, "d": "x"}}, want) == []
    assert run.differences({"a": [1.0, 2.1], "b": {"c": None, "d": "x"}}, want) == ["a.1: 2.1 vs 2.0"]
