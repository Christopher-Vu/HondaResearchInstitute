import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "j38", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j38_verify.py")
j38 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j38)


def test_hanley_mcneil_by_hand():
    # AUC 0.8, 50 and 50: Q1 = 0.8 / 1.2, Q2 = 1.28 / 1.8,
    # var = (0.16 + 49 (Q1 - 0.64) + 49 (Q2 - 0.64)) / 2500 = 4.95111 / 2500, SE 0.044502
    assert abs(j38.hanley_mcneil_se(0.80, 50, 50) - 0.044502) < 1e-5


def test_a_group_shown_in_the_other_view_outranks_one_that_is_not():
    """Group A is planted in both views; group B only in the view that forms it. Verification on the other view
    ranks A first."""
    rng = np.random.default_rng(0)
    n = 120
    a, b = np.arange(0, 15), np.arange(15, 30)
    form = rng.normal(size=(n, 10))
    form[a, 0] += 5.0
    form[b, 1] += 5.0
    other = rng.normal(size=(n, 10))
    other[a, 2] += 3.0
    groups = [("route", frozenset(a.tolist())), ("route", frozenset(b.tolist()))]
    rows = j38.verified(groups, {"window50": other, "route": form}, n)
    kept = j38.ranked(rows)
    assert kept[0]["members"] == frozenset(a.tolist())
    assert kept[0]["auroc"] > 0.9 and kept[1]["auroc"] < 0.7
