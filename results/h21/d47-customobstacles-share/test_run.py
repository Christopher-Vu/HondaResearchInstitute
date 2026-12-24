"""D47's helpers: credits add up to the scorer's rank-averaged score, the pair search, the middle runs, and when a
rebuilt pool can differ from weight 0."""
import importlib.util
import json
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("d47_run", Path(__file__).resolve().parent / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
views = run.views


def test_credits_add_up_to_rank_averaged_best_match():
    rng = np.random.default_rng(7)
    routes = [f"r{i}" for i in range(30)]
    for n in range(11):
        axes = [frozenset(rng.choice(routes, size=rng.integers(1, 12), replace=False)) for _ in range(n)]
        gap = frozenset(rng.choice(routes, size=8, replace=False))
        parts = run.credits([views.jaccard(a, gap) for a in axes])
        assert np.isclose(parts.sum(), views.rank_averaged_best_match(axes, gap), atol=1e-15)


def test_credits_by_hand_with_a_tie_going_to_the_earlier_group():
    # best is 0.2 at k = 1, then 0.5 from k = 2 to 10; the second 0.5 never holds the best
    assert np.allclose(run.credits([0.2, 0.5, 0.5, 0.1]), [0.02, 0.45, 0.0, 0.0])
    assert run.credits([]).size == 0


def test_minimum_count_and_greedy_path():
    pairs = ["a", "b", "c"]
    share = {frozenset(): 0.3, frozenset("a"): 0.1, frozenset("b"): 0.2, frozenset("c"): 0.25,
             frozenset("ab"): 0.05, frozenset("ac"): 0.02, frozenset("bc"): -0.01, frozenset("abc"): 0.0}
    found = run.minimum_count(share, pairs)
    assert (found["k"], found["subsets"], found["of"]) == (2, [frozenset("bc")], 3)
    # greedy takes a first (0.1), then c (0.02 < 0.05), then b, and misses the size-2 subset {b, c}
    assert [step["pair"] for step in run.greedy_path(share, pairs)] == ["a", "c", "b"]


def test_middle_runs_match_d46_median_run_at_the_point():
    rng = np.random.default_rng(11)
    for runs in (1, 5, 6):
        stacked = rng.random((runs, 7, 1))
        middle = run.middle_runs(stacked[:, :, 0])
        assert np.allclose(stacked[middle, :, 0].mean(axis=0), run.d46.median_run_unit_scores(stacked)[:, 0])


def test_restriction_changes_groups_only_when_a_group_becomes_a_copy(tmp_path):
    path = tmp_path / "b3.json"
    path.write_text(json.dumps({"axes": [{"name": "g1", "rollouts": ["a", "b", "c"]},
                                         {"name": "g2", "rollouts": ["a", "b"]}, {"name": "g3", "rollouts": ["a"]}]}))
    model = views.Model("h28", [{"id": r} for r in "abcd"])
    rows = {"B3_behaviour": {"h28": path}}
    (without_b,) = run.restriction_changes_groups(rows, model, {"b"})   # g3 becomes a copy of g2
    assert (without_b["dropped"], without_b["entered"], without_b["groups_when_rebuilt"]) == (["g3"], [], 2)
    (without_c,) = run.restriction_changes_groups(rows, model, {"c"})   # g2 becomes a copy of g1
    assert without_c["dropped"] == ["g2"]
    assert not run.restriction_changes_groups(rows, model, {"a"})       # all shrink, g3 to empty, but none is a copy
    assert not run.restriction_changes_groups(rows, model, {"d"})


def test_restriction_lets_the_eleventh_group_enter(tmp_path):
    path = tmp_path / "b3.json"
    axes = [{"name": "g1", "rollouts": ["a", "b"]}, {"name": "g2", "rollouts": ["a"]}]
    axes += [{"name": f"g{i}", "rollouts": [f"x{i}"]} for i in range(3, 12)]
    path.write_text(json.dumps({"axes": axes}))
    model = views.Model("h28", [{"id": r} for r in ["a", "b"] + [f"x{i}" for i in range(3, 12)]])
    (change,) = run.restriction_changes_groups({"B3_behaviour": {"h28": path}}, model, {"b"})
    assert (change["dropped"], change["entered"], change["groups_kept"]) == (["g2"], ["g11"], 10)


def test_gate_g3_lists_the_pairs_that_miss_it():
    def cell(difference, changes):
        return {"rebuilt_pool": {"point_difference_from_weight_0": difference, "groups_change_when_rebuilt": changes}}

    rounds = {"round1": {"q2": {"without_pair": {"p1": cell(0.0, []), "p2": cell(2e-3, [{"row": "B3_behaviour"}])}}},
              "round2": {"q2": {"without_pair": {"p1": cell(1e-15, [])}}}}
    gate = run.gate_g3({"P5": rounds})
    assert not gate["holds_as_written"] and (gate["pairs_held"], gate["largest_difference_held"]) == (2, 1e-15)
    assert [(m["round"], m["pair"]) for m in gate["missed"]] == [("round1", "p2")]
