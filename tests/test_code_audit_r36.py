"""Code audit r36 (results/h21/code-audit-20261221-r36.md): what D42's double bootstrap does with repeated pairs."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.stats import binom

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "cache_methods_r36", REPO / "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")
cache_methods = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache_methods)


def test_inner_draw_holds_about_47_distinct_pairs_not_40():
    """An outer pool draws 100 of 100 pairs with replacement; an inner draw resamples its 100 slots. A pair drawn m
    times is missed by the inner draw with probability (1 - m/100)^100, so about 47 pairs survive."""
    m = np.arange(101)
    expected = 100 * np.sum(binom.pmf(m, 100, 0.01) * (1 - (1 - m / 100) ** 100))
    assert 46.5 < expected < 47.5
    rng = np.random.default_rng(0)
    slots = rng.integers(0, 100, size=(200, 100))
    inner = [np.unique(s[rng.integers(0, 100, size=100)]).size for s in slots]
    assert abs(np.mean(inner) - expected) < 1.0


def test_repeated_rows_weigh_in_the_fit_but_collapse_in_the_axis_lists():
    """Ward on a, b, c at 0, 2.1, 4 joins b and c first. A second copy of c makes {c, c} heavier, so Ward joins a and b
    first instead: the copy changes the fit. The axes still list c once."""
    def groups(x: list[float], ids: list[str]) -> list[list[str]]:
        axes = cache_methods.axes_from(np.array(x)[:, None], np.ones(len(x), bool), ids, "toy", cuts=(2,), budget=2)
        return [a["rollouts"] for a in axes]

    assert groups([0.0, 2.1, 4.0], ["a", "b", "c"]) == [["b", "c"], ["a"]]
    assert groups([0.0, 2.1, 4.0, 4.0], ["a", "b", "c", "c"]) == [["a", "b"], ["c"]]


def test_jackknife_runs_over_the_100_slots_so_a_repeated_pair_counts_twice():
    """For a mean, leaving out one of n slots gives the textbook acceleration of the drawn sample, copies included:
    sum (x - mean)^3 / (6 (sum (x - mean)^2)^1.5). A jackknife over distinct pairs would give another value."""
    spec = importlib.util.spec_from_file_location("d42_run_r36", REPO / "results/h21/paired-gap-double-bootstrap/run.py")
    d42 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d42)
    x = np.random.default_rng(3).exponential(size=100)
    slots = np.sort(np.random.default_rng(4).integers(0, 100, size=100))
    data = {"pairs": list(range(100)), "route_pair": np.arange(100)}

    def leave_out(weights: np.ndarray) -> float:
        jack = weights @ x / weights.sum(axis=1)
        return d42.ic.bca_floor.bca(0.0, np.array([-1.0, 1.0]), jack)["acceleration"]

    drawn = x[slots] - x[slots].mean()
    textbook = np.sum(drawn ** 3) / (6 * np.sum(drawn ** 2) ** 1.5)
    per_slot = d42.jackknife_weights(slots, data)
    assert per_slot.shape == (100, 100) and (per_slot.sum(axis=1) == 99).all()
    assert abs(leave_out(per_slot) - textbook) < 1e-12
    counts = np.bincount(slots, minlength=100).astype(float)
    per_pair = np.array([np.where(np.arange(100) == p, 0, counts) for p in np.unique(slots)])
    assert abs(leave_out(per_pair) - textbook) > 1e-3
