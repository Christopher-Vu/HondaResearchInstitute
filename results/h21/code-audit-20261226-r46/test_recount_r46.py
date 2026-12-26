"""Code audit r46: the recount's building blocks against plain Python, and the recount against D53's stored results."""
import importlib.util
import json
import random
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recount_r46", HERE / "recount_r46.py")
recount = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recount)
compare_spec = importlib.util.spec_from_file_location("compare_r46", HERE / "compare_r46.py")
compare = importlib.util.module_from_spec(compare_spec)
compare_spec.loader.exec_module(compare)


def test_percentile_and_median_match_numpy():
    rng = np.random.default_rng(7)
    for n in (2, 5, 2000):
        values = rng.normal(size=n)
        for q in (2.5, 50, 97.5):
            assert recount.percentile(values, q) == pytest.approx(float(np.percentile(values, q)), abs=1e-14)
    for runs in range(1, 7):
        stacked = rng.normal(size=(runs, 50))
        assert np.allclose(recount.middle(stacked), np.median(stacked, axis=0), atol=1e-15)


def test_kept_groups_restricts_dedupes_and_stops_at_ten():
    groups = [["a", "x"], ["a"], ["b"], ["x"], ["y"]] + [[f"c{i}"] for i in range(12)]
    kept = recount.kept_groups(groups, {"a", "b"} | {f"c{i}" for i in range(12)})
    assert kept[:3] == [frozenset("a"), frozenset("b"), frozenset()]
    assert len(kept) == 10 and kept[-1] == frozenset({"c6"})


def test_run_scores_against_exact_fractions():
    """Pair-level sums against route-by-route exact Jaccard, with fewer than ten groups (padding) and an empty one."""
    random.seed(3)
    routes = [f"r{i}" for i in range(30)]
    pair_index = {r: i // 3 for i, r in enumerate(routes)}
    groups = [frozenset(random.sample(routes, random.randint(1, 8))) for _ in range(6)] + [frozenset()]
    units = [frozenset(random.sample(routes, random.randint(1, 6))) for _ in range(3)]
    counts = np.array([[1] * 10, [random.randint(0, 3) for _ in range(10)]], dtype=float)
    got = recount.run_scores(groups, units, pair_index, counts)
    for d in range(2):
        weight = {r: int(counts[d, pair_index[r]]) for r in routes}
        for u, unit in enumerate(units):
            best, total = Fraction(0), Fraction(0)
            for k in range(10):
                if k < len(groups):
                    union = sum(weight[r] for r in groups[k] | unit)
                    jac = Fraction(sum(weight[r] for r in groups[k] & unit), union) if union else Fraction(0)
                    best = max(best, jac)
                total += best
            assert got["rank_averaged"][u, d] == pytest.approx(float(total / 10), abs=1e-15)
            assert got["top10"][u, d] == pytest.approx(float(best), abs=1e-15)


def test_carried_word_edges():
    assert recount.carried_word(-0.001, [0.1] * 6) is None
    assert recount.carried_word(0.02, [0.02, 0.0]) == "carried by one run"
    assert recount.carried_word(0.02, [0.02, 0.0099]) == "leans on one run"
    assert recount.carried_word(0.02, [0.02, 0.01]) == "not carried by one run"
    assert recount.spread_word(0.2499) == "small against the interval"
    assert recount.spread_word(0.25) == "a sizeable part of the interval"
    assert recount.spread_word(1.0) == "as wide as the interval or wider"


@pytest.fixture(scope="module")
def fresh():
    return recount.score()


def test_recount_matches_d53_results(fresh):
    stored = json.loads((compare.D53 / "results.json").read_text())
    unequal = []
    for path, value in compare.leaves(stored):
        if path in compare.BY_DESIGN or compare.GATE_OWN.match(path):
            continue
        other = compare.lookup(fresh, path)
        a, b = compare.numbers(value), compare.numbers(other)
        if a is not None and b is not None:
            if len(a) != len(b) or max((abs(x - y) for x, y in zip(a, b)), default=0.0) > 1e-6:
                unequal.append(path)
        elif value != other:
            unequal.append(path)
    assert unequal == []


def test_headline_cells(fresh):
    lead = fresh["readings"]["rank_averaged:B3_behaviour"]
    assert fresh["gate"]["largest_difference"] < 1e-12
    assert [round(min(lead["spread"]["points"]), 4), round(max(lead["spread"]["points"]), 4)] == [0.0116, 0.0289]
    assert round(lead["spread"]["q"], 2) == 0.19
    assert lead["leave_one_run_out"]["word"] == "not carried by one run"
    assert sum(c["minus"]["B3_behaviour"]["word"] == "includes 0" for c in fresh["subsets"]["rank_averaged"].values()) == 63
