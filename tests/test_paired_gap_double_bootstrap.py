"""results/h21/paired-gap-double-bootstrap/run.py: the outer streams, weights and jackknife with repeated pairs, two
toy double bootstraps with known answers, the end calls at 200 outer pools, and the fixed 100-pair rule."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/paired-gap-double-bootstrap/run.py"
spec = importlib.util.spec_from_file_location("paired_gap_double_bootstrap", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["paired_gap_double_bootstrap"] = run
spec.loader.exec_module(run)


def test_counts_seeds_and_family():
    assert (run.N_PAIRS, run.OUTER, run.INNER) == (100, 200, 500)
    assert (run.SEED, run.KEY_SEED) == (20261220, 20261221)
    assert run.ic.BONFERRONI_LEVEL == pytest.approx(1 - 0.05 / 9)


def test_outer_slots_are_sorted_draws_with_replacement():
    slots = run.outer_slots()
    raw = np.random.default_rng(20261220).integers(0, 100, size=(200, 100))
    assert slots.shape == (200, 100)
    assert (slots == np.sort(raw, axis=1)).all()
    assert slots.min() >= 0 and slots.max() < 100
    distinct = np.mean([np.unique(s).size for s in slots])
    assert 60 < distinct < 67  # about 100 (1 - 1/e) = 63.4


TOY = {"pairs": ["a", "b", "c", "d"], "route_pair": np.array([0, 0, 1, 2, 3, 3])}


def test_weights_count_repeated_pairs():
    slots = np.array([0, 0, 2])
    w = run.weights_for(slots, TOY, np.random.default_rng(7), 50)
    assert w[0].tolist() == [2, 2, 0, 1, 0, 0]
    pair_counts = w[1:][:, [0, 2, 3, 4]]  # one route of each pair
    assert (pair_counts.sum(axis=1) == 3).all()
    assert (pair_counts[:, [1, 3]] == 0).all()  # pairs b and d are not in the outer pool
    same = run.size_test.counts_for(slots, TOY, np.random.default_rng(7), 50)
    assert (w[1:] == same[1:]).all()  # inner draws use the size test's stream unchanged


def test_jackknife_with_repeated_pairs():
    w = run.jackknife_weights(np.array([0, 0, 2]), TOY)
    assert w.tolist() == [[1, 1, 0, 1, 0, 0], [1, 1, 0, 1, 0, 0], [2, 2, 0, 0, 0, 0]]


def test_distinct_slots_give_d39s_jackknife_weights():
    chosen = np.array([0, 2, 3])
    present = np.isin(TOY["route_pair"], chosen)
    d39 = np.array([present & (TOY["route_pair"] != p) for p in chosen], dtype=float)
    assert (run.jackknife_weights(chosen, TOY) == d39).all()


def toy_double_bootstrap(x: np.ndarray, stat, outer: int, inner: int, seed: int) -> dict:
    """The run's composition on one sample: outer slots, inner weights, jackknife, cells and summary."""
    data = {"pairs": list(range(x.size)), "route_pair": np.arange(x.size)}
    truth = dict.fromkeys(run.ROWS, float(stat(np.ones((1, x.size)), x)[0]))
    records = []
    for j, slots in enumerate(run.outer_slots(outer, x.size, seed)):
        values = stat(run.weights_for(slots, data, np.random.default_rng((seed, j)), inner), x)
        jack = stat(run.jackknife_weights(slots, data), x)
        records.append({"rows": run.cells(dict.fromkeys(run.ROWS, values), dict.fromkeys(run.ROWS, jack), truth)})
    return run.summarise(records, truth)


def weighted_mean(w: np.ndarray, x: np.ndarray) -> np.ndarray:
    return w @ x / w.sum(axis=1)


def present_max(w: np.ndarray, x: np.ndarray) -> np.ndarray:
    return np.where(w > 0, x, -np.inf).max(axis=1)


def test_toy_mean_each_percentile_end_misses_about_2_5_percent():
    out = toy_double_bootstrap(np.random.default_rng(1).normal(size=100), weighted_mean, 400, 400, 11)
    cell = out["raw"]["percentile"]["rows"]["m23"]
    assert cell["lower_miss"]["share"] <= 0.07 and cell["upper_miss"]["share"] <= 0.07
    assert 0.88 <= cell["coverage"]["share"] <= 0.99
    low, high = out["shift"]["m23"]["truth_share_levels"]
    assert low < 0.06 and high > 0.94
    assert out["raw"] == out["rescaled"]  # c = 1: no rescaling


def test_toy_maximum_known_miss_rates():
    """The outer pool lacks the observed maximum with probability (1 - 1/n)^n; then every inner draw, and so the upper
    end, is below the truth. Otherwise the upper end equals the truth. The lower end can never exceed the truth."""
    out = toy_double_bootstrap(np.random.default_rng(2).random(100), present_max, 400, 400, 12)
    cell = out["raw"]["percentile"]["rows"]["m23"]
    assert cell["lower_miss"]["hits"] == 0
    assert cell["upper_miss"]["share"] == pytest.approx((1 - 1 / 100) ** 100, abs=0.08)


def test_end_calls_at_200_outer_pools():
    call = run.d39.end_call
    assert call(run.ic.share(0, 200), "too low") == "not shown off"  # "too wide" cannot be called
    assert call(run.ic.share(12, 200), "too low") == "not shown off"
    assert call(run.ic.share(13, 200), "too low") == "too low"


def calls(**off) -> dict:
    out = {m: {row: {"lower": "not shown off", "upper": "not shown off"} for row in run.ROWS} for m in run.METHODS}
    for key, value in off.items():
        method, row, end = key.split("__")
        out[method][row][end] = value
    return out


def test_rule_all_calibrated():
    rule = run.calibrated_at_100(calls())
    assert rule["methods"] == list(run.METHODS) and rule["m23"] == list(run.METHODS)


def test_rule_one_end_off_fails_that_cell_only():
    rule = run.calibrated_at_100(calls(bca__m23__upper="too low", basic__m40__lower="too high"))
    assert rule["m23"] == ["percentile", "basic"]
    assert rule["methods"] == ["percentile"]
    assert rule["cells"]["basic"]["m23"] and not rule["cells"]["basic"]["m40"]


def test_case_text_covers_reachable_cases():
    assert set(run.CASE_TEXT) == {1, 3}


def test_complete_count():
    assert run.complete_count(set(range(40)) | {41, 42}) == 40
    assert run.complete_count(set(range(200))) == 200
    assert run.complete_count(set()) == 0
