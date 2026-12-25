"""r43's recount: the three readings of a group after a removal, the rank-averaged score, pair removal, the tie rule,
and the comparison flagging a changed number."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


r43, compare = load("recount_r43"), load("compare_r43")
A, B, C, D = 1, 2, 4, 8  # one route per bit


def test_keep_holds_groups_restrict_skips_copies_literal_also_skips_empties():
    run = [A | B, B, A, D, C, A | C]
    without_b = A | C | D
    assert r43.groups_for(run, without_b, "keep") == [A, 0, A, D, C, A | C]
    # without B: A|B becomes A, so the later A is a copy; B becomes the first empty group
    assert r43.groups_for(run, without_b, "restrict") == [A, 0, D, C, A | C]
    assert r43.groups_for(run, without_b, "restrict_literal") == [A, D, C, A | C]
    full = A | B | C | D
    assert all(r43.groups_for(run, full, x) == r43.first_distinct(run) for x in ("keep", "restrict", "restrict_literal"))


def test_rank_averaged_best_match_pads_and_empty_scores_zero():
    gap = A | B
    # k = 1: J(A|C|D, A|B) = 1/4; from k = 2: J(A|B, A|B) = 1, held to k = 10
    assert r43.unit_score([A | C | D, A | B], gap) == (0.25 + 9 * 1.0) / 10
    assert r43.unit_score([], gap) == 0
    assert r43.jaccard(0, 0) == 0.0


def test_removing_a_pair_removes_every_seed_and_role():
    routes = [{"id": i, "pair": p, "failed": f, "role": role, "practice_gaps": ["U"] if role == "pilot_slice" else [],
               "neighbourhood_of": [], "seed": s}
              for i, p, f, role, s in [("1", "f2d-1", True, "pilot_slice", 27), ("2", "f2d-1-s28", True, "pilot_slice", 28),
                                       ("3", "f2d-1", False, "pilot_neighbourhood", 27), ("4", "f2d-2", True, "pilot_slice", 27)]]
    pool = r43.Pool(routes, ["U"], {"caption": [[["1", "4"]]]})
    assert pool.pairs == ["f2d-1", "f2d-2"]
    assert pool.left(["f2d-1"]) == pool.bit["4"]


def test_ties_to_twelve_decimals_go_to_the_smaller_pair_number():
    delta = {"f2d-10": 0.3, "f2d-2": 0.3 + 1e-14, "f2d-3": 0.1}
    assert r43.ranked(delta, largest=True) == ["f2d-2", "f2d-10", "f2d-3"]
    assert r43.ranked(delta, largest=False) == ["f2d-3", "f2d-2", "f2d-10"]


def test_comparison_flags_a_changed_number_and_a_changed_word():
    theirs = {"a": {"x": 0.5, "w": "spread", "steps": [{"v": 1.0}]}, "seconds": 3}
    mine = {"a": {"x": 0.5002, "w": "few", "steps": [{"v": 1.0}]}}
    out = compare.compare_results(theirs, mine)
    assert out["numbers"] == 2 and [c[0] for c in out["over_tolerance"]] == ["a/x"]
    assert [c[0] for c in out["unequal"]] == ["a/w"] and out["missing"] == [] and out["skipped"] == 1
