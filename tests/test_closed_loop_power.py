"""The closed-loop power simulation (docs/research/experiments/closed-loop-power/power.py)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "docs/research/experiments/closed-loop-power/power.py"
spec = importlib.util.spec_from_file_location("closed_loop_power", SCRIPT)
power = importlib.util.module_from_spec(spec)
sys.modules["closed_loop_power"] = power
spec.loader.exec_module(power)


def test_pool_ids_map_to_route_files():
    assert power.route_number("10101075") == 1075
    assert power.route_number("10100075") == 75  # its base twin (round 2: test routes include both halves)
    assert power.route_number("x") is None


def test_base_counts_skip_unscored_rollouts(tmp_path):
    rows = [{"id": "10101000", "success": False}, {"id": "10201000", "success": True},
            {"id": "10301000", "scenario_skipped": True}, {"id": "10100000", "success": False}]
    path = tmp_path / "routes.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows))
    assert power.base_counts(path, [1000]) == {1000: (1, 2)}


def test_bootstrap_rejects_a_true_null_at_about_alpha():
    rng = np.random.default_rng(3)
    rates = rng.beta(3.5, 3.5, size=(400, 30))
    p = [power.one_sided_p((rng.random((30, 10)) < r[:, None]).astype(float) - (rng.random((30, 10)) < r[:, None]),
                           rng, 500) for r in rates]
    assert 0.02 < np.mean(np.array(p) < 0.05) < 0.10


def test_a_large_effect_is_found_nearly_always():
    rows = power.power_table(np.full(30, 3.0), np.full(30, 6.0), [20], sims=100, draws=500, seed=2)
    big = next(r for r in rows if r["reduction"] == 0.5 and r["rho"] == 0.0 and r["spread"] == "even")
    assert big["power_at_0.05"] > 0.95


def test_half_spread_keeps_the_mean_reduction():
    rng = np.random.default_rng(4)
    base = np.full(40, 0.6)
    assert power.arm_rates(base, 0.2, "half", rng).mean() == pytest.approx(0.6 * 0.8)
