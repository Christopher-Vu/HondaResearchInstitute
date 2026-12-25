"""Code audit r40's independent D48 scorer (results/h21/code-audit-20261224-r40/score_r40.py): the metrics, the tie
flip, the units rule's edge, the BCa formula, the two-stage weights, the decide rule and the locked P5 lead."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import norm

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("score_r40", REPO / "results/h21/code-audit-20261224-r40/score_r40.py")
r40 = importlib.util.module_from_spec(spec)
sys.modules["score_r40"] = r40
spec.loader.exec_module(r40)


def test_metrics_follow_the_running_best_over_the_first_distinct_groups():
    index = {r: i for i, r in enumerate("abcdef")}
    run = [list("ab"), list("ab"), list("cd"), list("abc"), list("xyz")]  # a repeat, then a group outside the pool
    groups = r40.first_distinct(run, index)
    assert groups == [frozenset({0, 1}), frozenset({2, 3}), frozenset({0, 1, 2}), frozenset()]
    gap = [{0, 1, 2}]
    got = r40.metric_units(r40.jaccards(groups, gap, np.ones((1, 6))))
    running = [2 / 3, 2 / 3, 1.0] + [1.0] * 7  # a short list keeps its best for the missing k
    assert got["top1"][0, 0] == pytest.approx(2 / 3)
    assert got["top5"][0, 0] == got["top10"][0, 0] == pytest.approx(1.0)
    assert got["rank_averaged"][0, 0] == pytest.approx(np.mean(running))


def test_weights_count_a_route_once_per_draw_of_its_cluster_and_an_empty_union_scores_zero():
    groups, gaps = [frozenset({0, 1})], [{1, 2}, set()]
    j = r40.jaccards(groups, gaps, np.array([[1.0, 1, 1], [0, 3, 1], [1, 0, 0]]))
    assert j[:, 0, 0] == pytest.approx([1 / 3, 3 / 4, 0.0])
    assert r40.jaccards([frozenset()], [set()], np.ones((1, 3)))[0, 0, 0] == 0.0


def test_reversed_ties_flip_only_equal_size_groups(tmp_path):
    path = tmp_path / "axes.json"
    path.write_text(json.dumps({"H25_caption_cluster": [
        {"run": 0, "names": ["a", "b", "c", "d"], "axes": [["1", "2", "3"], ["4", "5"], ["6", "7"], ["8"]]}]}))
    orders = r40.caption_orders(path)
    assert orders["_stored_is_size_then_name"]
    assert orders["caption_reversed"] == [[["1", "2", "3"], ["6", "7"], ["4", "5"], ["8"]]]


def test_units_rule_admits_exactly_one_and_a_half_times_the_twin_rate_with_five_failures():
    def routes(fail_slice, n_slice, fail_twin, n_twin):
        slice_ = [{"role": "pilot_slice", "practice_gaps": ["T"], "neighbourhood_of": [], "failed": i < fail_slice}
                  for i in range(n_slice)]
        twin = [{"role": "pilot_neighbourhood", "practice_gaps": [], "neighbourhood_of": ["T"], "failed": i < fail_twin}
                for i in range(n_twin)]
        return slice_ + twin
    assert r40.unit_rule(routes(6, 20, 4, 20))["admitted"] == ["T"]  # 0.30 = 1.5 x 0.20
    assert r40.unit_rule(routes(6, 20, 5, 20))["admitted"] == []
    assert r40.unit_rule(routes(4, 20, 0, 20))["admitted"] == []


def test_bca_is_the_percentile_interval_when_bias_and_acceleration_vanish():
    draws = np.linspace(-1, 1, 2001)
    out = r40.bca(0.0, draws, np.array([-1.0, 0.0, 1.0]))
    assert out["z0"] == pytest.approx(0.0, abs=1e-12) and out["acceleration"] == 0.0
    assert out["interval"] == pytest.approx(np.percentile(draws, [2.5, 97.5]).tolist())


def test_bca_follows_the_textbook_formula():
    rng = np.random.default_rng(1)
    draws, jack, point = rng.normal(0.1, 1, 4000), rng.gamma(2, 1, 50), 0.0
    d = jack.mean() - jack
    a = np.sum(d ** 3) / (6 * np.sum(d ** 2) ** 1.5)
    z0 = norm.ppf(np.mean(draws < point))
    z = norm.ppf([0.025, 0.975])
    want = np.percentile(draws, 100 * norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z))))
    got = r40.bca(point, draws, jack)
    assert got["acceleration"] == pytest.approx(a) and got["z0"] == pytest.approx(z0)
    assert got["interval"] == pytest.approx(want.tolist())


def test_two_stage_draws_c_times_s_seed_copies_within_each_drawn_pair():
    routes = [{"pair_key": p, "seed": s} for p in ("f2d-1", "f2d-2") for s in (27, 28, 29) for _ in range(2)]
    stage1 = np.vstack([np.ones(12), [2.0] * 6 + [0.0] * 6, [1.0] * 12])
    out = r40.two_stage(routes, stage1, np.random.default_rng(0))
    assert (out[0] == 1).all()
    for row, c in ((1, (2, 0)), (2, (1, 1))):
        for pair, count in enumerate(c):
            block = out[row, 6 * pair: 6 * pair + 6]
            assert (block[::2] == block[1::2]).all()  # both routes of one seed copy move together
            assert block[::2].sum() == count * 3


def test_decide_uses_strict_ends_and_the_untested_floors():
    assert r40.decide(963, 7, 0.0, [-0.027, 0.062]) == "not_shown"
    assert r40.decide(963, 7, 0.0, [0.0, 0.1]) == "not_shown"
    assert r40.decide(963, 7, 0.0, [0.001, 0.1]) == "replicates"
    assert r40.decide(963, 7, 0.0, [-0.1, -0.001]) == "reversed"
    assert r40.decide(299, 7, 0.0, [0.1, 0.2]) == "untested"
    assert r40.decide(963, 1, 0.0, [0.1, 0.2]) == "untested"
    assert r40.decide(963, 7, 0.21, [0.1, 0.2]) == "untested"


def test_median_run_split_averages_to_the_row_score():
    stacked = np.random.default_rng(2).random((6, 4, 1))
    split, _ = r40.median_run_split(stacked)
    assert split.mean() == pytest.approx(r40.row_score(stacked)[0])


@pytest.mark.skipif(not (REPO / "results/savio/f2d-h27/res-s27-31all/manifest.json").exists(), reason="dev data not here")
def test_locked_p5_lead_reproduces_h28():
    out = r40.pool_result("P5", 0)
    cell = out["contrasts"]["locked"]["B3_behaviour"]["rank_averaged"]
    stored = json.loads((REPO / "results/h28/read-s27-31.json").read_text())["caption_minus"]["B3_behaviour"]
    assert cell["delta"] == pytest.approx(stored["delta"], abs=1e-12)
    assert cell["seed0"] == pytest.approx(stored["interval"], abs=1e-12)
    assert cell["words"]["percentile"] == "not_shown"
