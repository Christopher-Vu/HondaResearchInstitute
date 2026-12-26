"""Code audit r45: the recount's building blocks against plain Python, and the recount against D52's stored results."""
import importlib.util
import json
import random
import statistics
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recount_r45", HERE / "recount_r45.py")
recount = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recount)


def test_percentile_matches_numpy_linear():
    rng = np.random.default_rng(7)
    for n in (2, 5, 2000):
        values = rng.normal(size=n)
        for q in (2.5, 50, 97.5):
            assert recount.percentile(values, q) == pytest.approx(float(np.percentile(values, q)), abs=1e-14)


def test_two_empty_group_rules_on_a_toy_run():
    run = [["a", "b"], ["c"], ["c", "x"], ["x"], ["d"], ["y"], ["e"]]
    ids = {"a", "b", "c", "d", "e"}
    scorer = recount.kept_groups(run, ids, "scorer")
    dropped = recount.kept_groups(run, ids, "empty_dropped")
    # the first emptied group keeps its place; the second is a duplicate of it; ["c", "x"] equals ["c"] after the cut
    assert scorer == [frozenset("ab"), frozenset("c"), frozenset(), frozenset("d"), frozenset("e")]
    assert dropped == [frozenset("ab"), frozenset("c"), frozenset("d"), frozenset("e")]


def hand_unit_score(groups, unit, weight):
    """Rank-averaged and top-10 best match with exact fractions; weight maps route -> times its pair was drawn."""
    def jac(g):
        union = sum(weight[r] for r in g | unit)
        return Fraction(sum(weight[r] for r in g & unit), union) if union else Fraction(0)
    best, total = Fraction(0), Fraction(0)
    for k in range(10):
        if k < len(groups):
            best = max(best, jac(groups[k]))
        total += best
    return total / 10, best


def test_run_scores_against_exact_fractions():
    random.seed(3)
    routes = [f"r{i}" for i in range(30)]
    position = {r: i for i, r in enumerate(routes)}
    groups = [frozenset(random.sample(routes, random.randint(0, 8))) for _ in range(7)]
    units = [frozenset(random.sample(routes, random.randint(1, 6))) for _ in range(3)]
    weights = np.array([[1] * 30, [random.randint(0, 3) for _ in range(30)]], dtype=float)
    got = recount.run_scores(groups, units, position, weights)
    for d in range(2):
        weight = {r: int(weights[d, position[r]]) for r in routes}
        hand = [hand_unit_score(groups, u, weight) for u in units]
        assert got["rank_averaged"][d] == pytest.approx(float(sum(h[0] for h in hand) / 3), abs=1e-15)
        assert got["top10"][d] == pytest.approx(float(sum(h[1] for h in hand) / 3), abs=1e-15)


def test_median_over_runs():
    runs = [np.array([v, -v]) for v in (0.3, 0.1, 0.6, 0.2, 0.5, 0.4)]
    assert recount.median_over_runs(runs)[0] == pytest.approx(statistics.median([0.3, 0.1, 0.6, 0.2, 0.5, 0.4]))
    assert recount.median_over_runs(runs[:5])[1] == pytest.approx(-0.3)


def test_width_words_at_the_protocol_edges():
    assert recount.width_word(-0.66) == "shrinks faster than 1/sqrt(seeds)"
    assert recount.width_word(-0.65) == recount.width_word(-0.35) == "about 1/sqrt(seeds)"
    assert recount.width_word(-0.34) == recount.width_word(-0.10) == "shrinks slower than 1/sqrt(seeds)"
    assert recount.width_word(-0.09) == "about flat"


def test_recount_matches_d52_results():
    mine = json.loads((HERE / "score.json").read_text())
    stored = json.loads((HERE.parent / "d52-h28-seed-count/results.json").read_text())
    worst = 0.0
    for k, cell in stored["subsets"].items():
        for rule in recount.RULES:
            for metric in recount.METRICS:
                for rival, c in cell[rule][metric]["minus"].items():
                    m = mine["subsets"][k][rule][metric]["minus"][rival]
                    assert m["word"] == c["word"]
                    worst = max(worst, *(abs(a - b) for a, b in zip([m["delta"], *m["interval"]], [c["delta"], *c["interval"]])))
    assert worst < 1e-12
    fit = mine["readings"]["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]
    assert round(fit["slope"], 2) == -0.19
    assert mine["gate"]["largest_difference"] < 1e-4
