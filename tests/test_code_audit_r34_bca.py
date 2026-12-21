"""The independent BCa of code audit r34 (results/h21/code-audit-20261220-r34/bca_ref.py), on cases with known answers."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import bootstrap, chi2, norm, t

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/code-audit-20261220-r34/bca_ref.py"
spec = importlib.util.spec_from_file_location("bca_ref", SCRIPT)
ref = importlib.util.module_from_spec(spec)
sys.modules["bca_ref"] = ref
spec.loader.exec_module(ref)


def resample(x: np.ndarray, statistic, draws: int, seed: int) -> np.ndarray:
    picks = np.random.default_rng(seed).integers(0, x.size, size=(draws, x.size))
    return statistic(x[picks])


def test_quantile_rules_on_hand_positions():
    draws = np.array([5.0, 1.0, 4.0, 2.0, 3.0])
    assert ref.quantile(draws, 0.25, "linear") == pytest.approx(2.0)     # position 1 + 0.25 * 4 = 2
    assert ref.quantile(draws, 0.10, "linear") == pytest.approx(1.4)     # position 1.4
    assert ref.quantile(draws, 0.25, "dh") == pytest.approx(1.5)         # position 6 * 0.25 = 1.5
    assert ref.quantile(draws, 0.99, "dh") == pytest.approx(5.0)         # clamped to B


def test_percentile_takes_the_low_tail_first_and_basic_reflects_it():
    draws = np.arange(1.0, 2002.0)                                       # 1 .. 2001, B = 2001
    assert ref.percentile(draws) == pytest.approx([51.0, 1951.0])        # positions 1 + 0.025 * 2000 and 1 + 0.975 * 2000
    assert ref.basic(1000.0, draws) == pytest.approx([2000.0 - 1951.0, 2000.0 - 51.0])


def test_bias_share_rules_differ_only_on_ties():
    draws = np.array([1.0, 2.0, 2.0, 3.0])
    assert ref.bias_share(2.0, draws, "strict") == pytest.approx(1 / 4)
    assert ref.bias_share(2.0, draws, "midrank") == pytest.approx(2 / 4)
    assert ref.bias_share(2.0, draws, "at_or_below") == pytest.approx(3 / 5)
    assert ref.bias_share(2.5, draws, "strict") == ref.bias_share(2.5, draws, "midrank") == pytest.approx(3 / 4)


def test_acceleration_by_hand():
    # mean 0.25; deviations 0.25, 0.25, 0.25, -0.75; cubes sum -0.375; squares sum 0.75
    assert ref.acceleration(np.array([0.0, 0.0, 0.0, 1.0])) == pytest.approx(-0.375 / (6 * 0.75 ** 1.5))
    assert ref.acceleration(np.array([1.0, 2.0, 3.0])) == pytest.approx(0.0)


def test_bca_levels_by_hand():
    draws = np.arange(1.0, 1001.0)
    out = ref.bca(600.5, draws, np.array([1.0, 2.0, 3.0]))              # 600 of 1000 strictly below; a = 0
    z0 = norm.ppf(0.6)
    assert out["z0"] == pytest.approx(z0) and out["acceleration"] == pytest.approx(0.0)
    assert out["levels"] == pytest.approx([norm.cdf(2 * z0 - 1.959963984540054), norm.cdf(2 * z0 + 1.959963984540054)])
    assert out["interval"] == pytest.approx([1 + q * 999 for q in out["levels"]])


def test_bca_on_a_normal_mean_approaches_the_t_interval():
    x = np.random.default_rng(0).normal(5.0, 2.0, size=400)
    draws = resample(x, lambda m: m.mean(axis=-1), 20000, 1)
    jack = np.array([np.delete(x, i).mean() for i in range(x.size)])
    out = ref.bca(float(x.mean()), draws, jack)
    half = t.ppf(0.975, x.size - 1) * x.std(ddof=1) / np.sqrt(x.size)
    assert abs(out["z0"]) < 0.02 and abs(out["acceleration"]) < 0.005
    assert np.allclose(out["interval"], [x.mean() - half, x.mean() + half], atol=0.05 * half)


def test_bca_on_a_normal_variance_moves_both_ends_toward_the_exact_interval():
    """Plug-in variance of normal data (E&T's ch. 14 example): the percentile interval sits low; BCa (z0 > 0, a > 0)
    moves both ends toward the exact chi-square interval. A flipped sign of z0 or a would move them away. Averaged
    over 20 samples of 100, since one sample's own shape moves its ends."""
    bca_error, pct_error = [], []
    for s in range(20):
        x = np.random.default_rng(100 + s).normal(0.0, 1.0, size=100)
        n, v = x.size, float(x.var())
        draws = resample(x, lambda m: m.var(axis=-1), 4000, 200 + s)
        jack = np.array([np.delete(x, i).var() for i in range(n)])
        out = ref.bca(v, draws, jack)
        assert out["z0"] > 0 and out["acceleration"] > 0
        exact = [n * v / chi2.ppf(0.975, n - 1), n * v / chi2.ppf(0.025, n - 1)]
        bca_error.append(np.subtract(out["interval"], exact) / v)
        pct_error.append(np.subtract(ref.percentile(draws), exact) / v)
    bca_error, pct_error = np.abs(bca_error).mean(axis=0), np.abs(pct_error).mean(axis=0)
    assert (bca_error < 0.5 * pct_error).all()


def test_midrank_bca_reproduces_scipy_on_scipy_draws():
    """With scipy's z0 convention (mid-rank) and quantile rule (linear), the reference equals scipy's BCa."""
    x = np.random.default_rng(3).lognormal(0.0, 1.0, size=40)
    result = bootstrap((x,), np.mean, n_resamples=2000, method="BCa", rng=np.random.default_rng(0))
    jack = np.array([np.delete(x, i).mean() for i in range(x.size)])
    out = ref.bca(float(x.mean()), result.bootstrap_distribution, jack, z0_rule="midrank")
    assert out["interval"] == pytest.approx([result.confidence_interval.low, result.confidence_interval.high],
                                            rel=1e-12)
