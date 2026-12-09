"""The corrected intervals of results/h21/bca-floor/run.py, pinned against scipy on known cases."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from scipy.stats import bootstrap

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/bca-floor/run.py"
spec = importlib.util.spec_from_file_location("bca_floor", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["bca_floor"] = run
spec.loader.exec_module(run)


def skewed_sample() -> np.ndarray:
    return np.random.default_rng(3).lognormal(0.0, 1.0, size=40)


def test_bca_equals_scipy_on_the_same_draws():
    x = skewed_sample()
    result = bootstrap((x,), np.mean, n_resamples=2000, method="BCa", rng=np.random.default_rng(0))
    jack = np.array([np.delete(x, i).mean() for i in range(x.size)])
    got = run.bca(float(x.mean()), result.bootstrap_distribution, jack)
    assert np.allclose(got["interval"], [result.confidence_interval.low, result.confidence_interval.high], rtol=1e-12)
    assert got["acceleration"] > 0


def test_basic_equals_scipy_on_the_same_draws():
    x = skewed_sample()
    result = bootstrap((x,), np.mean, n_resamples=2000, method="basic", rng=np.random.default_rng(0))
    got = run.basic(float(x.mean()), result.bootstrap_distribution)
    assert np.allclose(got, [result.confidence_interval.low, result.confidence_interval.high], rtol=1e-12)


def test_bca_moves_up_when_the_draws_sit_below_the_point():
    draws = np.random.default_rng(1).normal(1.6, 0.3, size=2000)
    jack = np.random.default_rng(2).normal(2.0, 0.01, size=100)
    got = run.bca(2.0, draws, jack)
    assert got["z0"] > 0 and got["interval"][0] > np.percentile(draws, 2.5)


def test_bca_is_undefined_when_every_draw_is_below_the_point_or_a_jackknife_value_is_undefined():
    draws = np.linspace(0.5, 1.5, 2000)
    assert run.bca(2.0, draws, np.ones(5) + np.arange(5) * 0.1)["interval"] is None
    assert run.bca(1.0, draws, np.array([1.0, np.nan, 1.1]))["interval"] is None
