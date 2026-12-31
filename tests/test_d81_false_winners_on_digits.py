"""D81 (results/h21/d81-false-winners-on-digits): the score, the draws, the shuffle, the interval, the makers and the words on cases worked out by hand, a fair
case where the rule must name a winner in about 5% of tries, an unfair one where it must not, and the whole program once on made-up images."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d81-false-winners-on-digits/run.py"
spec = importlib.util.spec_from_file_location("d81_false_winners_on_digits_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)


def pixels(n, **columns):
    """n images that are black but for the named pixels (p0 is the first)."""
    x = np.zeros((n, 64))
    for name, values in columns.items():
        x[:, int(name[1:])] = values
    return x


# ---------------------------------------------------------------- the score

S, N = [[0, 1, 3], [2, 4], [5, 6, 7]], [[0, 1, 2, 3, 4, 5], [0, 1, 2], [6, 7]]
LABELS = np.array([0, 0, 0, 1, 1, -1, -1, -1])
DRAWN = np.array([[1, 1, 1, 1, 1, 1, 1, 1], [2, 0, 1, 0, 0, 1, 1, 0], [0, 0, 0, 0, 0, 0, 1, 0]], float).T


def test_the_example_of_the_plan_as_fractions():
    paper, simpler = run.Bench(0, LABELS, [S, N], DRAWN).score(LABELS)
    assert paper[0] == pytest.approx([(1 / 2 + (1 / 4 + 9 / 3) / 10) / 2, (2 / 3 + 0) / 2, 0], abs=1e-15)
    assert paper[1] == pytest.approx([((3 / 6 + 9) / 10 + 2 / 6) / 2, (3 / 4 + 9) / 10 / 2, 0], abs=1e-15)
    assert simpler[0] == pytest.approx([(1 / 2 + 1 / 3) / 2, 1 / 3, 0], abs=1e-15)
    assert simpler[1] == pytest.approx([(1 + 1 / 3) / 2, 1 / 2, 0], abs=1e-15)
    assert run.example_comes_out()


def test_only_the_paper_score_asks_for_the_order_of_the_list():
    turned = run.Bench(0, LABELS, [N, N[::-1]], DRAWN).score(LABELS)
    assert turned[1, 0].tolist() == turned[1, 1].tolist()
    assert turned[0, 1, 0] == pytest.approx(((0 + 9) / 10 + (0 + 0 + 8 / 3) / 10) / 2)  # {6, 7} meets nobody, then {0, 1, 2}, then the six


def test_one_shared_image_and_nothing_else_is_a_full_match():
    paper, simpler = run.Bench(0, np.array([0, -1]), [[[0]]], np.ones((2, 1))).score(np.array([0, -1]))
    assert paper[0, 0] == pytest.approx(1) and simpler[0, 0] == 1


def test_the_fast_scorer_is_the_locked_one_on_made_up_lists():
    rng = np.random.default_rng(1)
    n, types = 60, 4
    labels = rng.integers(-1, types, n)
    lists = [[np.flatnonzero(rng.random(n) < share).tolist() for share in rng.uniform(0.05, 0.6, groups)] for groups in (10, 10, 7, 1, 10, 4, 10)]
    bench = run.Bench(0, labels, lists, run.draw_counts(rng, sorted(rng.choice(300, n, replace=False).tolist()), 300, 200))
    assert run.scorer_agrees(bench)
    bench.size = bench.size + 1
    assert not run.scorer_agrees(bench)


# ---------------------------------------------------------------- draws, interval and rule

def test_all_judged_images_are_drawn_and_not_the_failures_alone():
    class Fixed:
        def integers(self, low, high, size):
            assert (low, high, size) == (0, 5, (2, 5))
            return np.array([[4, 4, 0, 1, 4], [0, 0, 2, 2, 3]])
    assert run.draw_counts(Fixed(), [1, 4], images=5, draws=2).tolist() == [[1, 1, 0], [1, 3, 0]]
    picks = np.random.default_rng([81, 2, 0]).integers(0, 1797, size=(3, 1797))
    drawn = run.draw_counts(np.random.default_rng([81, 2, 0]), [7, 1796], draws=3)
    assert drawn[:, 1:].tolist() == [[(row == image).sum() for row in picks] for image in (7, 1796)]


def test_the_interval_leaves_the_full_pool_out():
    numbers = np.r_[-5.0, np.random.default_rng(0).permutation(np.arange(1, 2001))]
    lead, low, high = run.compare(numbers, np.zeros(2001))
    assert (lead, low, high) == (-5, pytest.approx(1 + 0.025 * 1999), pytest.approx(1 + 0.975 * 1999))
    assert run.named(low, high) == 1 and run.named(-high, -low) == 2


def test_an_end_on_zero_names_nobody():
    assert run.named([0.0, 1e-12, 2e-12, -1, -1, -1], [1, 1, 1, 0.0, -1e-12, -2e-12]).tolist() == [0, 0, 1, 0, 0, 2]


def test_who_has_the_smaller_number_goes_first():
    assert [run.pair_name(pair) for pair in run.EIGHT] == ["1-2", "1-4", "2-3", "3-4", "1-5", "3-5", "2-5", "4-5"]
    assert [run.pair_name(pair) for pair in run.ONE_FORM + run.EQUAL] == ["1-3", "2-4", "6-7", "1-twin", "2-twin", "3-twin", "4-twin", "5-twin"]
    assert (run.FIRST + 1).tolist() == [1, 1, 2, 3, 1, 3, 2, 4, 1, 2, 6, 1, 2, 3, 4, 5] and (run.SECOND + 1).tolist() == [2, 4, 3, 4, 5, 5, 5, 5, 3, 4, 7, 8, 9, 10, 11, 12]


# ---------------------------------------------------------------- the shuffle and the twin

def test_the_shuffle_by_hand_and_its_stream():
    assert run.deal(np.array([0, 0, 1, -1]), np.array([3, 2, 0, 1])).tolist() == [-1, 1, 0, 0]
    labels = np.array([0] * 5 + [1] * 7 + [-1] * 3)
    bench = run.Bench(1, labels, [[[0, 1]]] * 7, np.ones((15, 1)))
    dealt = [bench.dealt(81, t) for t in range(20)]
    assert all(np.bincount(one + 1).tolist() == [3, 5, 7] for one in dealt) and len({one.tobytes() for one in dealt}) == 20
    assert dealt[6].tolist() == labels[np.random.default_rng([81, 1, 1, 6]).permutation(15)].tolist()


def test_a_twin_by_hand_and_its_streams():
    held = run.matrix([[0, 2], [2, 3]], 4)
    replaced = run.twin(held, np.array([2, 0, 3, 1]))  # 0 becomes 2, 2 becomes 3 and 3 becomes 1
    assert [np.flatnonzero(row).tolist() for row in replaced[:2]] == [[2, 3], [1, 3]]
    lists = [[[0, 1, 2], [2, 3, m]] for m in range(4, 11)]
    bench = run.Bench(2, np.zeros(12, int), lists, np.ones((12, 1)))
    rng, orders = np.random.default_rng([81, 2, 2, 9]), bench.twin_orders(81, 9)
    assert [order.tolist() for order in orders] == [rng.permutation(12).tolist() for _ in range(5)]
    assert run.twins_keep(bench)
    for one, order, found in zip(lists, orders, bench.twins(orders)):
        assert [set(np.flatnonzero(row)) for row in found[:2]] == [set(order[group]) for group in one]


# ---------------------------------------------------------------- the makers

def test_clusters_largest_first_then_dictionary_order():
    places = np.array([5, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 9, 9])
    assert run.clusters(pixels(14, p0=places * 100)) == [[10, 12, 13], [0, 6], [1, 11], [2], [3], [4], [5], [7], [8], [9]]


def test_the_cluster_tree_goes_cut_by_cut():
    # one line with 0, 1 and 10, 12. Two groups, then {10, 12} breaks, then {0, 1}
    assert run.cluster_tree(pixels(4, p0=[0, 1, 10, 12])) == [[0, 1], [2, 3], [2], [3], [0], [1]]
    # {3, 4} is a cluster only when the tree is cut into 4, and the plan does not cut there
    assert run.cluster_tree(pixels(5, p0=[0, 100, 1000, 1010, 1012])) == [[2, 3, 4], [0, 1], [0], [1], [2], [3], [4]]
    many = run.cluster_tree(pixels(16, p0=np.arange(16) ** 2.0))
    assert len(many) == 10 and run.fits_a_tree([set(group) for group in many])


def test_both_ways_to_list_one_decision_tree():
    # the first pixel parts 8 unsure images from 12 sure ones, the second parts the 12 into 7 and 5
    x, c = pixels(20, p0=[0] * 8 + [1] * 12, p1=[0] * 15 + [1] * 5), np.array([0.1] * 8 + [0.8] * 7 + [0.9] * 5)
    assert run.leaves(x, c) == [list(range(8)), list(range(8, 15)), list(range(15, 20))]
    assert run.all_nodes(x, c) == [list(range(8, 20)), list(range(8)), list(range(8, 15)), list(range(15, 20))]


def test_the_strength_of_a_condition():
    c = np.arange(12, 0, -1) / 12
    assert run.strength(np.arange(12) < 6, c) == round(0.5 * 3 ** 0.5, 9)
    assert run.strength(np.arange(12) < 3, c) == round((11 / 12 - 5 / 12) * (27 / 12) ** 0.5, 9)
    # dark means above the median. The 15 other blocks are black, so all their images are light, and these groups with all images are dropped
    assert run.conditions(pixels(12, p0=[1] * 6 + [0] * 6), c) == [list(range(6)), list(range(6, 12))]


def test_equal_strength_goes_by_size_and_then_by_dictionary_order():
    # block 0 (pixels 0, 1, 8, 9) is dark in 0 to 5, block 1 (pixels 2, 3, 10, 11) in 0, 1, 2, 6, 7, 8. Two at once hold 3 images, fewer than 5
    x, c = pixels(12, p9=[1] * 6 + [0] * 6, p10=[1] * 3 + [0] * 3 + [1] * 3 + [0] * 3), np.repeat([1, 0.5, 0], [3, 6, 3])
    assert run.conditions(x, c) == [[0, 1, 2, 3, 4, 5], [0, 1, 2, 6, 7, 8], [3, 4, 5, 9, 10, 11], [6, 7, 8, 9, 10, 11]]
    assert run.placed([[2, 10], [2, 9], [0], [4, 5, 6], [9, 2]], [1, 1, 3, 1, 1]) == [[0], [4, 5, 6], [2, 9], [2, 10]]


def test_two_conditions_at_once():
    # both blocks dark in 0 to 5, one of them alone in 6 and 7, the other alone in 8 and 9
    x, c = pixels(20, p0=[1] * 8 + [0] * 12, p2=[1] * 6 + [0] * 2 + [1] * 2 + [0] * 10), np.array([1.0] * 6 + [0.0] * 14)
    # strengths: 1 x root(4.2) = 2.05, then 0.75 x root(4.8) = 1.64 twice, -0.6 x root(5) = -1.34 for both light, -1.64 twice for one light block
    six, rest = list(range(6)), list(range(10, 20))
    assert run.conditions(x, c) == [six, six + [6, 7], six + [8, 9], rest, [6, 7] + rest, [8, 9] + rest]


def test_a_group_of_five_stays_and_a_group_of_four_goes():
    assert run.conditions(pixels(20, p0=[1] * 5 + [0] * 15), np.arange(20) / 20) == [list(range(5, 20)), list(range(5))]
    assert run.conditions(pixels(20, p0=[1] * 4 + [0] * 16), np.arange(20) / 20) == [list(range(4, 20))]


def test_slices_keep_the_order_of_the_cut():
    ink = [1, 9, 9, 3, 4, 5, 6, 7, 8, 2, 0, 10]
    want = [[1, 11], [2, 8], [7], [6], [5], [4], [3], [9], [0], [10]]  # 11 first, then 1 before 2, which is as dark
    assert run.by_ink(pixels(12, p3=np.array(ink) / 16)) == want and run.by_sureness(np.array(ink) / 10) == want


def test_a_maker_is_given_x_and_c_and_nothing_else():
    asked = [set(run.inspect.signature(maker).parameters) for _, _, maker in run.MAKERS]
    assert asked == [{"x"}, {"x"}, {"x", "c"}, {"x", "c"}, {"x", "c"}, {"x"}, {"c"}]
    with pytest.raises(KeyError):
        run.make(lambda digits: digits, np.zeros((2, 64)), np.zeros(2))


def test_types_and_sureness_by_hand():
    labels, counting = run.types_of(np.array([3] * 5 + [1] * 4 + [8] * 6))
    assert labels.tolist() == [0] * 5 + [-1] * 4 + [1] * 6 and counting == [3, 8]
    assert run.sureness(np.array([0.5, 9.0, 0.5, 1.0])).tolist() == [1.5 / 4, 1.0, 1.5 / 4, 3 / 4]


def test_forms_by_hand():
    assert run.fits_a_tree([{1, 2, 3}, {1, 2}, {4}]) and not run.fits_a_tree([{1, 2}, {2, 3}])
    assert run.shares_a_part([[1, 2], [2, 3]]) and not run.shares_a_part([[1, 2, 3], [2, 3]])
    assert run.disjoint([{1, 2}, {3}]) and not run.disjoint([{1, 2}, {2}])


# ---------------------------------------------------------------- the rule on a fair and on an unfair case

def winners(first, second, n, of_the_type, attempts, draws=1000):
    """How often the rule names each side. One type is dealt to of_the_type of n images, and every image is drawn."""
    labels = np.r_[np.zeros(of_the_type, int), np.full(n - of_the_type, -1)]
    bench = run.Bench(0, labels, [first, second], run.draw_counts(np.random.default_rng([5, 0]), list(range(n)), n, draws))
    who = []
    for t in range(attempts):
        found = bench.score(run.deal(labels, np.random.default_rng([5, 1, t]).permutation(n)))
        who.append(run.named(*run.compare(found[:, 0], found[:, 1])[1:]))
    return [[int((np.array(who)[:, score] == side).sum()) for side in (1, 2)] for score in (0, 1)]


def test_a_fair_case_comes_out_near_five_percent():
    """A fair coin sends each image to one of two makers. Each has one group, neither knows anything, and the type is a small part of the pool, so that a deal without
    putting back is nearly a draw with putting back. Both chance levels are equal, and then the rule has to keep its promise."""
    n = 2000
    toss = np.random.default_rng(3).permutation(n) < n // 2
    paper, simpler = winners([np.flatnonzero(toss).tolist()], [np.flatnonzero(~toss).tolist()], n, 80, 1000)
    assert paper == simpler and 25 <= sum(paper) <= 75 and min(paper) >= 10


def test_an_unfair_case_does_not():
    """One maker lists one half of the pool, the other a tenth, and a type is a tenth. By luck alone the overlaps are about 0.091 and 0.053. By hand, the lead of
    0.038 is about 1.2 of its spreads with 400 failures, so that the rule should name the half in a fifth of tries, and 3.6 spreads with 4,000, so in nine of ten."""
    for n, at_least in ((400, 20), (4000, 160)):
        paper, _ = winners([list(range(n // 2))], [list(range(n // 2, n * 6 // 10))], n, n // 10, 200, 500)
        assert paper[0] >= at_least and paper[1] == 0


# ---------------------------------------------------------------- the words

def test_the_bar_at_120_and_121():
    assert not run.starts_above(120) and run.starts_above(121) and run.ends_at_or_below(80) and not run.ends_at_or_below(81)
    four, three = [121] * 4 + [0] * 4, [121] * 3 + [120] * 5
    assert run.word_of([four, four, four]) == "shown on one public data set outside driving"
    assert run.word_of([four, three, [2000] * 8]) == "not shown"


def test_the_rows_of_the_paper_table_from_the_top():
    high, low, middle = [200] * 4 + [10] * 4, [100] * 4 + [80] * 4, [100] * 5 + [80] * 3
    assert [run.paper_row(pools) for pools in ([high] * 3, [high, low, low], [low] * 3, [low, low, middle])] == [run.ROW_SHOWN, run.ROW_SOME, run.ROW_HALF, run.ROW_OTHER]
    assert run.few_on_every_pool([high, low, low]) and not run.few_on_every_pool([low, low, middle])


def test_part_a_at_its_edges():
    order = [0, 3, 2, 7, 6, 5, 4, 1, 9, 8]  # squared rank gaps 66: 1 - 6 x 66 / 990 = 0.6
    edge = run.rank_correlation(list(range(10)), order)
    assert edge == pytest.approx(0.6, abs=1e-12) and run.rank_correlation([1, 2, 3], [4, 4, 4]) is None and run.rank_correlation([1, 1], [4, 5]) is None
    good = {"rank_correlation": edge, "winners": 1000, "toward_higher": 800}
    assert run.part_a([good] * 3) == "goes with the chance level"
    for worse in ({"rank_correlation": 0.599}, {"toward_higher": 799}, {"rank_correlation": None}):
        assert run.part_a([good, good, good | worse]) == "not shown to go with it"
    assert run.part_a([good, good | {"winners": 0, "toward_higher": 0}, good | {"rank_correlation": -1}]) == "no reading"


def test_part_a_counts_winners_toward_the_higher_chance_level():
    cells = {run.pair_name(pair): {"winners": 100, "names_first": 90, "names_second": 10, "starts_above_5": False} for pair in run.TEN_PAIRS}
    cells["1-2"] |= {"winners": 300, "names_first": 40, "names_second": 260, "starts_above_5": True}
    cells["4-5"] |= {"winners": 200, "names_first": 150, "names_second": 50, "starts_above_5": True}
    found = run.with_chance(cells, np.array([0.1, 0.2, 0.1, 0.25, 0.15, 0, 0]))  # maker 2 stands above 1, maker 4 above 5
    assert (found["winners"], found["toward_higher"]) == (500, 410)
    assert found["differences_in_chance_level"]["1-2"] == pytest.approx(-0.1)


def test_part_b_at_its_edges():
    assert run.part_b([50] * 9 + [150] * 9) == "near 5%"
    assert run.part_b([49] + [150] * 17) == "too few" and run.part_b([49] + [151] * 17) == "too many"


def test_every_pair_of_words_has_its_sentence():
    said = {(a, b): run.what_may_be_said(a, b) for a in (run.GOES, run.NO_READING, run.DOES_NOT_GO) for b in (run.NEAR_FIVE, run.TOO_FEW, run.TOO_MANY)}
    assert len(set(said.values())) == 4 and len({said[a, run.TOO_MANY] for a in (run.GOES, run.NO_READING, run.DOES_NOT_GO)}) == 1
    assert "too careful" in said[run.GOES, run.TOO_FEW] and "about right" in said[run.GOES, run.NEAR_FIVE]


def test_a_rate_by_hand():
    low, high = np.full(2000, -1.0), np.full(2000, 1.0)
    low[:100], high[100:130] = 0.5, -0.5
    low[200] = 5e-10
    cell = run.rate_cell(np.tile([1.0, -1.0], 1000), low, high)
    assert (cell["winners"], cell["names_first"], cell["names_second"], cell["percent"], cell["tries_with_an_end_near_0"]) == (131, 101, 30, 6.55, 1)
    assert cell["starts_above_5"] and not cell["nearly_always"]
    assert cell["mean_half_width"] == pytest.approx((1870 * 2 + 130 * 0.5 - 1 + 1) / 2000 / 2, abs=1e-3) and cell["half_width_over_1.96_spreads"] == pytest.approx(cell["mean_half_width"] / 1.96)
    assert cell["exact_95_interval"] == list(run.exact(131))


def test_where_a_real_lead_stands():
    shuffled = np.arange(-50, 51) / 100  # the middle 95% goes from -0.475 to 0.475
    assert run.stands(0.475, shuffled)["inside"] and not run.stands(0.48, shuffled)["inside"]
    assert run.stands(0.48, shuffled)["share_at_or_above"] == run.stands(-0.48, shuffled)["share_at_or_above"] == pytest.approx(4 / 102)
    assert run.stands(0.9, shuffled)["share_at_or_above"] == pytest.approx(1 / 102)
    lopsided = np.arange(-50, 101) / 100  # three leads at or below -0.48
    assert run.stands(-0.48, lopsided)["share_at_or_above"] == pytest.approx(4 / 152)


def test_the_habit_of_naming_the_higher_score():
    found = run.habit(np.array([3.0, 1, 2, 2]), np.array([1.0, 2, 2, 1]))
    assert found == {"higher_chance_level_has_higher_score": 2, "ties": 1, "lead_size_median": 1.0, "lead_size_95th_percentile": pytest.approx(1.85)}


# ---------------------------------------------------------------- the parts

def test_later_parts_refuse_to_run_without_the_gate(tmp_path):
    for part in (["tries", "0", "0"], ["real", "2"], ["write"], ["check"]):
        with pytest.raises(run.Stop):
            run.main(["--temp", str(tmp_path), *part])
    run.put(tmp_path / "check.json", {"failed": ["d"]})
    with pytest.raises(run.Stop, match="gate line"):
        run.main(["--temp", str(tmp_path), "real", "2"])
    (tmp_path / "check.json").write_text(json.dumps({"failed": [], "program": "another version"}))
    with pytest.raises(run.Stop, match="check.json is missing, or another version"):
        run.main(["--temp", str(tmp_path), "write"])
    with pytest.raises(run.Stop, match="outside"):
        run.main(["--temp", str(REPO / "results"), "lists"])


def test_every_image_is_judged_once_by_a_model_that_did_not_see_it():
    images, answers = made_up_images(300)
    found = run.judge(images, answers, 2)
    assert found["judged_once"] and np.isfinite(found["gap"]).all() and (found["gap"] >= 0).all()


def made_up_images(n=1797, seed=0):
    rng = np.random.default_rng(seed)
    answers = rng.permutation(np.arange(n) % 10)
    middle = rng.random((10, 64)) * 0.25 + 0.3
    return np.clip(middle[answers] + rng.normal(0, 0.2, (n, 64)), 0, 1), answers


def the_ranges_follow(found):
    for score in run.SCORES:
        eight, beside = run.counts_of(found["pools"], score, run.EIGHT), found["beside_the_word"][score]
        assert [min(pool) for pool in eight] == beside["lowest_of_the_eight_by_pool"] and [max(pool) for pool in eight] == beside["highest_of_the_eight_by_pool"]


def test_the_whole_program_on_made_up_images(tmp_path, monkeypatch, capsys):
    images, answers = made_up_images()
    wrong = [tuple(np.bincount(answers[run.judge(images, answers, pool)["failures"]], minlength=10).tolist()) for pool in run.POOLS]
    for name, value in {"digits": lambda: (images, answers), "WRONG": tuple(wrong), "DRAWS": 60, "TRIES": 8, "BLOCK": 2, "SHUFFLES": 50, "RESULTS": tmp_path / "results.json"}.items():
        monkeypatch.setattr(run, name, value)
    small = run.draw_counts
    monkeypatch.setattr(run, "draw_counts", lambda rng, failures: small(rng, failures, draws=60))
    monkeypatch.setattr(run, "starts_above", lambda count: count >= 2)
    parts = [["lists"], ["check"], *(["tries", str(p), str(b)] for p in run.POOLS for b in range(4)), *(["real", str(p)] for p in run.POOLS), ["write"]]
    for part in parts:
        run.main(["--temp", str(tmp_path), *part])
    assert capsys.readouterr().out.splitlines() == [" ".join([*part, "done"]) for part in parts]  # and no count
    found = json.loads((tmp_path / "results.json").read_text())
    assert found["word"] in (run.SHOWN, run.NOT_SHOWN) and all(found["gate"]["lines"].values()) and len(found["pools"]) == 3
    for cell, by_digit in zip(found["pools"], wrong):
        assert cell["failures_by_digit"] == list(by_digit) and len(cell[run.SCORES[0]]["rates"]) == 16 and len(cell[run.SCORES[1]]["real_comparison"]) == 10
        assert all(rate["tries"] == 8 for rate in cell[run.SCORES[0]]["rates"].values())
    assert sum(found["beside_the_word"][run.SCORES[0]]["real_readings"].values()) == 30
    the_ranges_follow(found)


# ---------------------------------------------------------------- the committed results

@pytest.mark.skipif(not run.RESULTS.exists(), reason="no results yet")
def test_the_words_follow_from_the_committed_counts():
    found = json.loads(run.RESULTS.read_text())
    assert found["program_sha256"] == run.program_sha() and all(found["gate"]["lines"].values())
    again = run.words(found["pools"])
    assert {key: found[key] for key in again} == again
    the_ranges_follow(found)
    for cell, wrong in zip(found["pools"], run.WRONG):
        assert cell["failures_by_digit"] == list(wrong)
        for score in run.SCORES:
            for rate in cell[score]["rates"].values():
                assert rate["tries"] == 2000 and rate["winners"] == rate["names_first"] + rate["names_second"] and rate["exact_95_interval"] == list(run.exact(rate["winners"]))


# ---------------------------------------------------------------- the look after the counts (after.py, not planned)

def test_a_held_group_stays_the_best_one_of_the_full_pool():
    spec = importlib.util.spec_from_file_location("d81_after", RUN.with_name("after.py"))
    after = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(after)
    drawn = np.array([[1, 1, 1, 1, 1, 1, 1, 1], [0, 0, 2, 1, 0, 0, 0, 0]], float).T  # only image 2, twice, and image 3
    bench = run.Bench(0, LABELS, [S], drawn)
    free, held = after.free_and_held(bench.held, bench.size, LABELS, bench.types, drawn)[:, 0]
    assert free.tolist() == pytest.approx(bench.score(LABELS)[0, 0].tolist()) and held[0] == free[0]
    assert free[1] == pytest.approx((0.9 + 1) / 2) and held[1] == pytest.approx((0 + 0.1) / 2)
    stored = json.loads(RUN.with_name("after.json").read_text())["pools"]
    for new, cell in zip(stored, json.loads(run.RESULTS.read_text())["pools"]):
        assert new["pairs"]["as it is"] == {name: rate["winners"] for name, rate in cell[run.SCORES[0]]["rates"].items()}
