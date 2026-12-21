"""Percentile, basic and BCa intervals written from the textbook definitions, for code audit r34. It imports nothing
from the study's interval code (bca-floor/run.py) and does not call numpy.percentile or scipy's bootstrap.

Definitions checked against (Efron and Tibshirani 1993, ch. 13-14; Davison and Hinkley 1997, sec. 5.2-5.3). The books
were not reached. The forms below were checked against the books' own R code instead: bcanon() in CRAN package
bootstrap (Efron and Tibshirani's) and bca.ci() / norm.inter() in CRAN package boot (Davison and Hinkley's); the
equation numbers are from memory and unverified:

    percentile      [t*(alpha), t*(1 - alpha)]                                  (E&T 13.3)
    basic           [2 t - t*(1 - alpha), 2 t - t*(alpha)]                       (D&H 5.6)
    BCa             [t*(alpha1), t*(alpha2)]                                     (E&T 14.9)
                    alpha1 = Phi(z0 + (z0 + z_alpha) / (1 - a (z0 + z_alpha)))   (E&T 14.10; D&H 5.21)
                    alpha2 = the same with z_(1 - alpha)
    bias            z0 = Phi^-1(#{t*_b < t} / B)                                 (E&T 14.14, strictly below)
                    boot's bca.ci also counts strictly below over R; scipy and bca-floor take the
                    mid-rank; "at_or_below" (t*_r <= t over R + 1) is a variant kept for comparison
    acceleration    a = sum (m - t_(i))^3 / (6 [sum (m - t_(i))^2]^(3/2)),       (E&T 14.15)
                    t_(i) the statistic with unit i left out, m their mean

t*(p) is the p-quantile of the B bootstrap values. "linear" interpolates between order statistics at 1-based position
1 + p (B - 1) (Hyndman-Fan type 7, numpy's default); "dh" takes position (B + 1) p (boot's norm.inter rule), clamped
to [1, B] and interpolated linearly between the two neighbours (norm.inter interpolates on the normal-quantile scale
instead, not reproduced here). bcanon reads type 1, the order statistic at ceil(B p).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm

Z0_RULES = ("strict", "midrank", "at_or_below")
QUANTILE_RULES = ("linear", "dh")


def quantile(draws: np.ndarray, p: float, rule: str = "linear") -> float:
    x = np.sort(np.asarray(draws, dtype=float))
    b = x.size
    position = 1 + p * (b - 1) if rule == "linear" else min(max((b + 1) * p, 1.0), float(b))
    low = int(math.floor(position))
    high = min(low + 1, b)
    return float(x[low - 1] + (position - low) * (x[high - 1] - x[low - 1]))


def percentile(draws: np.ndarray, level: float = 0.95, rule: str = "linear") -> list[float]:
    alpha = (1 - level) / 2
    return [quantile(draws, alpha, rule), quantile(draws, 1 - alpha, rule)]


def basic(point: float, draws: np.ndarray, level: float = 0.95, rule: str = "linear") -> list[float]:
    low, high = percentile(draws, level, rule)
    return [2 * point - high, 2 * point - low]


def bias_share(point: float, draws: np.ndarray, rule: str = "strict") -> float:
    below, ties, b = int(np.sum(draws < point)), int(np.sum(draws == point)), draws.size
    if rule == "strict":
        return below / b
    if rule == "midrank":
        return (below + ties / 2) / b
    return (below + ties) / (b + 1)


def acceleration(jack: np.ndarray) -> float:
    deviation = np.mean(jack) - np.asarray(jack, dtype=float)
    return float(np.sum(deviation ** 3) / (6 * np.sum(deviation ** 2) ** 1.5))


def bca(point: float, draws: np.ndarray, jack: np.ndarray, level: float = 0.95, z0_rule: str = "strict",
        quantile_rule: str = "linear") -> dict:
    """BCa interval with its z0, a and adjusted levels. None if z0 or a is not finite."""
    z0 = float(norm.ppf(bias_share(point, draws, z0_rule)))
    a = acceleration(jack)
    if not (math.isfinite(z0) and math.isfinite(a)):
        return {"interval": None, "z0": z0, "acceleration": a, "levels": None}
    alpha = (1 - level) / 2
    levels = [float(norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z)))) for z in (norm.ppf(alpha), norm.ppf(1 - alpha))]
    return {"interval": [quantile(draws, q, quantile_rule) for q in levels], "z0": z0, "acceleration": a,
            "levels": levels}
