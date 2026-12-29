"""D68 (results/h21/d68-chance-audit): the plan's chance levels agree with a full count of every deal and with simulated deals, its limits hold
for every overlap that is tried, the two ends of the own match hold on lists with known finds, and the program that reads the forms gives the
planned words on made-up papers and refuses an entry that it does not understand."""
import json
import sys
from fractions import Fraction
from itertools import combinations
from math import comb, sqrt
from pathlib import Path

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[1] / "results/h21/d68-chance-audit"
sys.path.insert(0, str(FOLDER))
import chance_level as chance  # noqa: E402
import comparisons  # noqa: E402
import entries  # noqa: E402
import read_forms  # noqa: E402

Group, separate = chance.Group, chance.separate
CONTROLS = json.loads((FOLDER / "controls.json").read_text())

# Pool of 10 samples. The same lists as groups of samples and as the sizes that the formula takes.
POOL, MEMBERS = 10, 4
SEPARATE = [{0, 1, 2}, {3, 4}, {5, 6, 7, 8}], separate([3, 2, 4])
NESTED = [set(range(7)), {0, 1, 2, 3}, {0, 1}, {4, 5}, {8, 9}], (Group(7, (Group(4, (Group(2),)), Group(2))), Group(2))
OVERLAPPING = [{0, 1, 2, 3}, {2, 3, 4}, {3, 4, 5, 6, 7}, {0, 7}]

# The scores as the plan words them, written again here and not taken from the program.
SCORED = {"jaccard": lambda group, target: Fraction(len(group & target), len(group | target)),
          "f1": lambda group, target: Fraction(2 * len(group & target), len(group) + len(target)),
          "precision": lambda group, target: Fraction(len(group & target), len(group)),
          "per_place": lambda group, target: Fraction(len(group & target), len(target))}


def every_deal(lists, known, score, pool=POOL, members=MEMBERS):
    """The best match in each of the equally likely ways to lay the known group's members into the pool. Its other samples lie outside."""
    outside = set(range(100, 100 + known - members))
    return [max(SCORED[score](group, outside | set(deal)) for group in lists) for deal in combinations(range(pool), members)]


def as_chance(best):
    return [(value, Fraction(best.count(value), len(best))) for value in sorted(set(best))]


# Part 4: the chance level.

@pytest.mark.parametrize("score", SCORED)
@pytest.mark.parametrize("known", [4, 6])
@pytest.mark.parametrize("lists,groups", [SEPARATE, NESTED])
def test_the_formula_is_a_full_count(lists, groups, known, score):
    truth = every_deal(lists, known, score)
    found = chance.exact(groups, POOL, MEMBERS, known, score)
    assert found == as_chance(truth) and chance.mean(found) == sum(truth) / len(truth)
    line = sorted(set(truth))[len(set(truth)) // 2]
    assert chance.at_least(found, line) == Fraction(sum(value >= line for value in truth), len(truth))
    assert chance.at_least(found, line, strict=True) == Fraction(sum(value > line for value in truth), len(truth))


def random_tree(items, depth, rng):
    """Random separate groups of the items, some with groups inside them, as sets of samples."""
    found = []
    while items and rng.random() < 0.8:
        size = int(rng.integers(1, len(items) + 1))
        mine, items = items[:size], items[size:]
        found.append((set(mine), random_tree(mine, depth - 1, rng) if depth > 1 and rng.random() < 0.6 else []))
    return found


def test_the_formula_is_a_full_count_for_random_lists():
    rng, tried = np.random.default_rng([68, 5]), 0
    while tried < 200:
        pool = int(rng.integers(3, 10))
        tree, members, score = random_tree(rng.permutation(pool).tolist(), 3, rng), int(rng.integers(1, pool + 1)), list(SCORED)[tried % 4]
        if tree:
            known, tried = members + int(rng.integers(0, 4)), tried + 1
            flat = lambda one: [group for mine, inside in one for group in (mine, *flat(inside))]  # noqa: E731
            sizes = lambda one: tuple(Group(len(mine), sizes(inside)) for mine, inside in one)  # noqa: E731
            assert chance.exact(sizes(tree), pool, members, known, score) == as_chance(every_deal(flat(tree), known, score, pool, members))


@pytest.mark.parametrize("score", ["jaccard", "f1", "precision"])
@pytest.mark.parametrize("groups", [separate([30] * 6), separate([5, 80, 40, 10]), (Group(120, (Group(50, (Group(20),)), Group(30))), Group(40))])
def test_the_formula_and_the_deals_agree(groups, score):
    known, members = 40, 25
    truth, deals = chance.exact(groups, 200, members, known, score), chance.simulated(groups, 200, members, known, score, [68, 1])
    assert float(chance.mean(truth)) == pytest.approx(chance.mean(deals), abs=0.001)
    middle = truth[len(truth) // 2][0]
    assert float(chance.at_least(truth, middle)) == pytest.approx(chance.at_least(deals, float(middle)), abs=0.006)


@pytest.mark.parametrize("score", ["jaccard", "f1", "precision"])
@pytest.mark.parametrize("lists", [SEPARATE[0], NESTED[0], OVERLAPPING])
def test_the_limits_hold_for_every_overlap(lists, score):
    truth, sizes = every_deal(lists, 5, score), [len(group) for group in lists]
    low, high = chance.limits(sizes, POOL, MEMBERS, 5, score)
    assert chance.mean(low) == pytest.approx(float(max(sum(every_deal([group], 5, score)) for group in lists) / len(truth)))
    for value in set(truth):
        reached, line = Fraction(sum(best >= value for best in truth), len(truth)), float(value)
        assert chance.at_least(low, line) - 1e-9 <= reached <= chance.at_least(high, line) + 1e-9
        often, _ = chance.limits(sizes, POOL, MEMBERS, 5, score, line)
        assert chance.at_least(low, line) - 1e-9 <= chance.at_least(often, line) <= reached + 1e-9
        assert reached <= chance.mean(chance.limits_without_sizes(len(lists), POOL, MEMBERS, 5, score, line=line)[1]) + 1e-9
    wide = chance.limits_without_sizes(len(lists), POOL, MEMBERS, 5, score, smallest=2)
    steps = [wide[0], chance.mean(low), float(sum(truth) / len(truth)), chance.mean(high), chance.mean(wide[1])]
    assert all(first <= second + 1e-9 for first, second in zip(steps, steps[1:]))


def test_the_limit_for_groups_that_cover_the_pool():
    for sizes in ([10, 10, 10, 10], [1, 1, 19, 19], [37, 1, 1, 1], [25, 5, 5, 5]):
        level = float(chance.mean(chance.exact(separate(sizes), 40, 12, 12, "jaccard")))
        low, high = chance.limits_without_sizes(4, 40, 12, 12, "jaccard", covers=True)
        assert low - 1e-9 <= level <= chance.mean(high)


@pytest.mark.parametrize("score", ["jaccard", "f1", "precision"])
def test_blocks_of_sizes_are_a_safe_and_near_limit(score):
    lines, high, low = np.arange(chance.GRID) / chance.GRID, 0, 1
    for size in range(1, 601):
        value, reach = chance.alone(size, 600, 80, 100, score)
        high, low = np.maximum(high, reach[np.searchsorted(value, lines)]), min(low, float(value @ -np.diff(reach)))
    found = chance.limits_without_sizes(6, 600, 80, 100, score)
    truth = np.minimum(1, 6 * high).mean()
    assert low - 0.002 <= found[0] <= low + 1e-9 and truth - 1e-9 <= chance.mean(found[1]) <= truth + 0.005


def test_separate_groups_have_the_highest_level_and_more_groups_a_higher_one():
    sizes, known = [20, 10, 5], 12
    chain, apart = (Group(20, (Group(10, (Group(5),)),)),), separate(sizes)
    for score in ("jaccard", "f1", "precision"):
        alone = [chance.exact(separate([size]), 60, known, known, score) for size in sizes]
        values = sorted({value for one in alone for value, _ in one})
        by_accident = chance.from_below(values, [np.prod([1 - chance.at_least(one, value, strict=True) for one in alone]) for value in values])
        levels = [chance.mean(found) for found in (chance.exact(chain, 60, known, known, score), by_accident,
                                                   chance.exact(apart, 60, known, known, score))]
        assert levels == sorted(levels) and levels[0] < levels[2]
    ten = [float(chance.mean(chance.exact(separate([10] * count), 1000, 100, 100, "precision"))) for count in (1, 5, 15)]
    assert ten[0] == pytest.approx(0.1) and ten == sorted(ten)


def test_the_other_direction_is_a_full_count():
    """The best known group for a returned group of 4 samples. The known groups are the tries, and the number of returned groups does not matter."""
    truth = [max(Fraction(len(target & set(deal)), 4) for target in SEPARATE[0]) for deal in combinations(range(POOL), 4)]
    assert chance.exact(SEPARATE[1], POOL, 4, 4, "per_place") == as_chance(truth)


@pytest.mark.parametrize("size,known_errors,share,count", [(100, 60, 0.8, 10), (100, 60, 0.5, 5), (100, 20, 0.9, 10), (300, 100, 0.7, 5), (300, 40, 0.3, 15),
                                                          (60, 50, 0.6, 1)])
def test_a_printed_share_of_errors_acts_like_a_smaller_pool(size, known_errors, share, count):
    """2,000 samples with 200 errors, and groups with a printed share of errors. Each of the ten places is dealt by itself."""
    rng, best = np.random.default_rng([68, 6]), 0
    for _ in range(count):
        best = np.maximum(best, rng.binomial(10, share * known_errors / 200 + (1 - share) * (size - known_errors) / 1800, 200_000) / 10)
    place = comparisons.place_of({"samples": 2000, "errors": 200}, group(size, known_errors), "all", "whole", share)
    assert float(chance.mean(chance.exact(separate([10] * count), place.pool, place.members, place.known, "precision"))) == pytest.approx(best.mean(), abs=0.002)


def test_a_share_that_is_the_share_of_all_samples_changes_nothing():
    assert comparisons.place_of({"samples": 2000, "errors": 200}, group(100, 10), "all", "whole", 0.1) == comparisons.Place(2000, 100, 100)


def test_a_recovery_rule_with_two_lines():
    rule, truth = chance.two_lines(Fraction(4, 5), Fraction(3, 5)), 0
    for deal in combinations(range(POOL), MEMBERS):
        truth += any(len(group & set(deal)) >= max(Fraction(4 * len(group), 5), Fraction(3 * MEMBERS, 5)) for group in SEPARATE[0])
    assert chance.at_least(chance.exact(SEPARATE[1], POOL, MEMBERS, MEMBERS, rule), 1) == Fraction(truth, 210)
    assert chance.two_lines(Fraction(1, 2), Fraction(1, 100), 10)(5, 4, 400) == (5, 5), "divided by ten places, also for a group of four"


@pytest.mark.parametrize("score", ["jaccard", "f1", "precision"])
@pytest.mark.parametrize("sizes", [[3, 2, 4], [1], [5, 5]])
def test_the_short_way_to_a_recovery_rate_is_the_full_count(sizes, score):
    for members, line, strict in ((4, 0.5, False), (4, 0.5, True), (1, 0.3, False), (10, 1.0, False), (0, 0.2, False)):
        full = chance.at_least(chance.exact(separate(sizes), POOL, members, 5, score), Fraction(str(line)), strict)
        assert chance.reaches(sizes, POOL, members, 5, score, line, strict) == pytest.approx(float(full), abs=1e-12)
    big = [600, 300, 40, 40]
    deals = chance.at_least(chance.simulated(separate(big), 5000, 900, 900, score, [68, 2]), 0.21)
    assert chance.reaches(big, 5000, 900, 900, score, 0.21) == pytest.approx(deals, abs=0.006)


def test_the_limits_hold_for_a_one_to_one_match():
    """Two known groups and four overlapping lists, matched so that the total is largest."""
    targets, sizes, rng, total = [{0, 1, 2, 3}, {4, 5, 6}], tuple(len(group) for group in OVERLAPPING), np.random.default_rng([68, 9]), 0
    for _ in range(3000):
        names = rng.permutation(POOL)
        moved = [{int(names[i]) for i in target} for target in targets]
        total += float(max(SCORED["jaccard"](a, moved[0]) + SCORED["jaccard"](b, moved[1]) for a in OVERLAPPING for b in OVERLAPPING if a is not b)) / 2
    lucks = [comparisons.luck_of(comparisons.Shape("jaccard", sizes, 4, "overlapping", one_to_one=2), comparisons.Place(POOL, len(target), len(target)))
             for target in targets]
    low, high = (sum(getattr(luck, end) for luck in lucks) / 2 for end in ("low", "high"))
    singles = [min(float(sum(every_deal([group], len(target), "jaccard", members=len(target)))) / comb(POOL, len(target)) for group in OVERLAPPING) for target in targets]
    assert low == pytest.approx(sum(singles) / 2) and low < total / 3000 < high
    assert comparisons.luck_of(comparisons.Shape("jaccard", (4,), 1, "separate", one_to_one=2), comparisons.Place(POOL, 4, 4)).low == 0


def test_separate_groups_with_too_few_samples_for_k():
    """25 groups with ten places each need 250 samples. With 200 errors some groups are smaller, so the level is a range that holds for every size."""
    shape = comparisons.Shape("precision", (10,) * 25, 25, "separate", filled=True)
    luck = comparisons.luck_of(shape, comparisons.Place(200, 60, 60))
    truth = float(chance.mean(chance.simulated(separate([8] * 25), 200, 60, 60, "precision", [68, 3])))
    assert luck.crowded and luck.same is None and luck.low < truth < luck.high
    with pytest.raises(comparisons.Contradiction):
        comparisons.luck_of(comparisons.Shape("precision", (10,) * 25, 25, "separate"), comparisons.Place(200, 60, 60))


# Part 5: taking chance off.

def test_the_main_correction():
    assert chance.corrected(0.2, 0.2) == 0 and chance.corrected(1, 0.2) == 1 and np.isnan(chance.corrected(1, 1)) and chance.corrected(0.1, 0.2) < 0


def test_plain_subtraction_cannot_overrule_the_main_correction():
    a, b, level_a, level_b = np.random.default_rng([68, 3]).random((4, 200_000))
    behind = (a > b) & (b >= level_b) & ((a - level_a) / (1 - level_a) < (b - level_b) / (1 - level_b))
    assert behind.sum() > 1000 and (a - level_a < b - level_b)[behind].all()


def test_the_shares_of_true_finds_behind_a_rate():
    """Luck that does not depend on the finds: both ends are the main correction, if all known groups have one level."""
    same = [[0.3] * 5] * 4
    for rate in (0.3, 0.45, 0.8, 1.0):
        ends = chance.most_found(rate, chance.rates(same, True)), chance.least_found(rate, chance.rates(same, False))
        assert ends == pytest.approx([chance.corrected(rate, 0.3)] * 2)
    assert chance.most_found(0.2, chance.rates(same, True)) == 0 == chance.least_found(0.2, chance.rates(same, False))
    mixed = [[0.0] * 3, [0.8] * 3]
    assert chance.most_found(0.5, chance.rates(mixed, True)) == pytest.approx(0.5), "the find is the group that luck would reach in 8 of 10 cases"
    assert chance.least_found(0.5, chance.rates(mixed, False)) == pytest.approx(0.1)


def dealt_rate(rng, pool, known, members, apart, count, k, hits, finds, whole):
    """The share of known groups that reach the line when `finds` returned groups are true finds and the others are dealt. `whole`: the found
    known groups leave the pool. None if there are too few samples."""
    member, free, groups = np.zeros((pool, known), bool), np.ones(pool, bool), []
    for i in range(known):
        member[np.arange(i * members, (i + 1) * members) if apart else rng.choice(pool, members, replace=False), i] = True
    for i in range(finds):
        mine = rng.permutation(np.flatnonzero(member[:, i] & free))[:k]
        others = rng.permutation(np.flatnonzero(free & ~member[:, i]))[:k - len(mine)]
        if len(mine) < hits or len(mine) + len(others) < k:
            return None
        groups.append(np.r_[mine, others])
        free[groups[-1]] = False
        free[member[:, i] & whole] = False
    left = rng.permutation(np.flatnonzero(free))[:(count - finds) * k]
    if len(left) < (count - finds) * k:
        return None
    return (member[np.r_[tuple(groups) + (left,)].astype(int).reshape(count, k)].sum(1) >= hits).any(0).mean()


def test_the_true_finds_lie_between_the_two_ends():
    """Lists in small and large pools with a known number of finds. The main correction alone misses it by more than 0.05 in many of them, and a lower
    end that forgets that the found members leave the pool is wrong in some."""
    rng, tried, missed, forgets = np.random.default_rng([68, 7]), 0, 0, 0
    while tried < 250:
        pool, known, count = int(rng.choice([100, 200, 400, 1000])), int(rng.choice([1, 2, 3, 5, 10])), int(rng.choice([1, 2, 3, 5, 10, 15]))
        members, k, hits = int(pool * rng.choice([0.05, 0.1, 0.2, 0.3])), int(rng.choice([5, 10])), int(rng.integers(1, 5))
        apart, whole = rng.random() < 0.6, rng.random() < 0.5
        finds = int(rng.integers(0, min(known, count) + 1))
        if count * k > pool or (apart and known * members > pool):
            continue
        rates = [dealt_rate(rng, pool, known, members, apart, count, k, hits, finds, whole) for _ in range(200)]
        if None in rates:
            continue
        shape = comparisons.Shape("precision", (k,) * count, count, "separate", line=hits / k, known_overlap="separate" if apart else "overlapping")
        luck, slack = comparisons.luck_of(shape, comparisons.Place(pool, members, members, (members,) * (known - 1))), 4 * np.std(rates) / sqrt(200) + 0.005
        least = max(0, np.mean(rates) - slack)
        low = chance.least_found(least, chance.rates([[one[1] for one in luck.denser]] * known, False))
        high = chance.most_found(min(1, np.mean(rates) + slack), chance.rates([[one[0] for one in luck.fewer]] * known, True))
        assert low - 1e-9 <= finds / known <= high + 1e-9
        tried, missed = tried + 1, missed + (luck.low > 0.999 or abs(chance.corrected(np.mean(rates), luck.low) - finds / known) > 0.05)
        forgets += chance.least_found(least, chance.rates([[luck.high] * (known + 1)] * known, False)) > finds / known + 1e-9
    assert missed > 60 and forgets > 0


@pytest.mark.parametrize("runs", [1, 5, 50])
@pytest.mark.parametrize("groups", [(30, 2), (20, 5)])
@pytest.mark.parametrize("known", [5, 10])
def test_a_change_without_any_signal_is_hardly_ever_sure(known, groups, runs):
    """The tables of the second review: 400 known samples of 2,000, and neither method finds anything. The main correction still changes the order in
    many of them, so it is no evidence for a better runner-up."""
    rng, main, sure = np.random.default_rng([68, 11, known, groups[0], runs]), 0, 0
    levels = [chance.reaches([10] * count, 2000, 400, 400, "precision", 0.5) for count in groups]
    for _ in range(300):
        scores = [round(rng.binomial(known * runs, level) / (known * runs), 2) for level in levels]
        (first, one), (second, two) = sorted(zip(scores, groups), reverse=True)
        if first > second:
            found = words(method(f"{first:.2f}", one, runs=runs), method(f"{second:.2f}", two, runs=runs), known=[group(400, count=known)],
                          known_overlap="overlapping", recovery=line(0.5))
            main, sure = main + (found["order"] == "yes"), sure + (found["order_every"] == "yes")
    assert 60 < main < 180 and sure <= 1


# Parts 3 to 6: from a form to its words.

def method(printed, groups, pool="all", overlap="separate", **more):
    return {"name": "made up", "printed": printed, "error": None, "runs": None, "pool": pool, "groups_allowed": None, "groups_returned": None, "groups": groups,
            "sizes": None, "smallest": None, "covers": False, "overlap": overlap, "error_share": None, **more}


def group(size=None, errors=None, **more):
    return {"size": size, "errors": errors, "weight": None, "class_samples": None, "class_errors": None, "count": 1, **more}


def line(value, strict=False):
    return {"line": value, "strict": strict}


def form_of(winner, runner_up, **more):
    """A form with every entry. What goes with the score or the side is filled in."""
    by_k = more.get("score", "precision_at_k") == "precision_at_k"
    return {"id": "1", "main_score": True, "control": False, "percent": False, "tie": False, "score": "precision_at_k", "k": 10 if by_k else None,
            "divided_by": "size" if by_k else None, "recovery": None, "side": "known", "match": "best", "weighting": "equal" if more.get("side") == "returned" else None,
            "samples": 2000, "errors": None, "counts": "whole", "known": [group(400)], "known_overlap": "own list", "mixed": False, "same_shape": False,
            "winner": winner, "runner_up": [runner_up], "random_row": None, "evidence": [], **more}


def paper_of(name, *comparisons_of_it, **more):
    return {"paper": name, "source": "made up", "older_version": False, "seen": False, "reviewed": True, "prints_chance": False, "chosen_by_score": "not said",
            "clumps": "no", "evidence": [], "comparisons": list(comparisons_of_it), **more}


def words(winner, runner_up, as_separate=False, **more):
    form = form_of(winner, runner_up, **more)
    assert entries.in_comparison(form, "form") == []
    return comparisons.read(form, as_separate)


def four(found):
    return [found[key] for key in comparisons.WORDS]


@pytest.mark.parametrize("control", CONTROLS, ids=[control["why"] for control in CONTROLS])
def test_the_made_up_papers_come_out_as_planned(control):
    found = comparisons.read(control["form"])
    assert entries.in_comparison(control["form"], "form") == [] and {key: found.get(key) for key in control["expected"]} == control["expected"]


def test_neighbours_at_equal_levels_never_change():
    for hundredth in range(100):
        assert four(words(method(f"{(hundredth + 1) / 100:.2f}", 5), method(f"{hundredth / 100:.2f}", 5))) == ["no"] * 4


# The forms of the second review. Its numbers in the names.

def test_review_1_to_3_small_cases_by_hand():
    small = {"known": [group(2)], "samples": 4, "k": 1}
    average = words(method("0.90", 2), method("0.80", 1), **small)
    assert four(average) == ["yes", "yes", "yes", "no"] and [level[0] for level in average["levels"]] == pytest.approx([5 / 6, 1 / 2])
    rate = words(method("0.90", 2, runs=10 ** 6), method("0.80", 1, runs=10 ** 6), recovery=line(1), **small)
    assert four(rate) == ["yes"] * 4 and four(words(method("0.90", 2), method("0.80", 1), recovery=line(1), **small))[3] == "no", "one run is too few"
    other = words(method("0.60", 2, sizes=[2, 2]), method("0.50", 1, sizes=[2]), score="precision", side="returned", known=[group(1)] * 2, samples=4,
                  known_overlap="separate")
    assert four(other) == ["no"] * 4 and other["levels"][0][0] == pytest.approx(5 / 12)


@pytest.mark.parametrize("changed,entry", [
    ({"same_shape": "not said"}, "same_shape"), ({"tie": "not said"}, "tie"), ({"match": "nearest"}, "match"), ({"recovery": {"line": 50, "strict": False}}, "recovery"),
    ({"recovery": {"line": 0.5}}, "recovery"), ({"samples": 2000.0}, "samples"), ({"samples": True}, "samples"), ({"errors": [5, 2]}, "errors"),
    ({"counts": None}, "counts"), ({"divided_by": None}, "k, divided_by"), ({"score": "jaccard"}, "k, divided_by"), ({"weighting": "equal"}, "weighting"),
    ({"tie": True}, "tie"), ({"percent": True}, "percent"), ({"known": []}, "known"), ({"known": [group(10, 20)]}, "known"), ({"shape": 1}, "shape"),
    ({"known_overlap": None}, "known_overlap"), ({"same_shape": True}, "same_shape"), ({"k": 0}, "k"), ({"runner_up": []}, "runner_up")])
def test_review_5_an_entry_that_is_not_understood_is_refused(changed, entry):
    form = {**form_of(method("0.60", 15), method("0.55", 5)), **changed}
    assert any(said.startswith(f"form, {entry}:") for said in entries.in_comparison(form, "form"))


@pytest.mark.parametrize("changed,entry", [
    ({"error_share": 80}, "error_share"), ({"overlap": "partly"}, "overlap"), ({"covers": None}, "covers"), ({"printed": "83.1%"}, "printed"),
    ({"printed": 0.83}, "printed"), ({"printed": "0.83 +- 0.02"}, "printed"), ({"printed": "1.20"}, "printed"), ({"printed": "0.40"}, "runner_up"),
    ({"sizes": [133] * 15}, "sizes"), ({"sizes": [5] * 3}, "groups"), ({"sizes": [5] * 14 + [[5, [2]]]}, "groups"), ({"runs": 0}, "runs"),
    ({"overlap": "nested", "sizes": [5] * 15}, "sizes"), ({"groups": "15"}, "groups")])
def test_review_5_the_same_for_a_method(changed, entry):
    said = entries.in_comparison(form_of(method("0.60", 15, **{}) | changed, method("0.55", 5)), "form")
    assert any(one.startswith((f"form, winner, {entry}:", f"form, {entry}:")) for one in said)


def test_review_5_every_entry_is_required():
    form = form_of(method("0.60", 15), method("0.55", 5))
    assert entries.in_comparison(form, "form") == []
    for name in form:
        assert entries.in_comparison({key: value for key, value in form.items() if key != name}, "form") == [f"form, {name}: is missing"]
    for name in form["winner"]:
        cut = {key: value for key, value in form["winner"].items() if key != name}
        assert entries.in_comparison({**form, "winner": cut}, "form") == [f"form, winner, {name}: is missing"]
    paper = paper_of("made up", form)
    assert entries.problems({"papers": [paper], "reason_4b": 0}) == [] and entries.problems({"papers": [paper]}) == ["file, reason_4b: is missing"]
    del paper["seen"]
    assert entries.problems({"papers": [paper], "reason_4b": 0}) == ["paper 1, seen: is missing"]


def test_review_4_to_9_a_choice_that_is_not_said():
    pair = method("0.60", 15), method("0.55", 5)
    assert words(*pair, match="not said")["missing"] == "match" == words(*pair, match=None)["missing"] and words(*pair, side="not said")["missing"] == "side"
    both = words(method("0.62", 30), method("0.55", 2), recovery=line(0.5, "not said"))["levels"]
    ends = [words(method("0.62", 30), method("0.55", 2), recovery=line(0.5, strict))["levels"] for strict in (True, False)]
    assert both == [[ends[0][i][0], ends[1][i][1]] for i in (0, 1)] and both[0] == pytest.approx([0.172, 0.634], abs=0.001)
    whole = {"score": "jaccard", "samples": 1000, "known": [group(100)]}
    unsaid, holds = (words(method("0.60", 3, covers=covers), method("0.50", 3), **whole)["levels"][0][0] for covers in ("not said", True))
    assert unsaid < 0.01 < 0.08 < holds


def test_review_10_and_11_a_missing_known_size():
    """It is not needed for precision among the errors. Where it is needed, it is at least the number of errors in the group."""
    inside = words(method("0.60", 15, "errors"), method("0.59", 5, "errors"), samples=None, errors=200, known=[group(None, 60)])
    assert four(inside) == ["yes", "yes", "yes", "no"] and [level[0] for level in inside["levels"]] == pytest.approx([0.561, 0.471], abs=0.001)
    whole = words(method("0.60", 15, "errors", sizes=[13] * 15), method("0.55", 5, "errors", sizes=[40] * 5), score="jaccard", errors=200, known=[group(None, 60)])
    assert max(level[1] for level in whole["levels"]) == pytest.approx(0.183, abs=0.001) and whole["order"] == "no"
    by_class = words(method("0.60", 5), method("0.55", 5), known=[group(None, class_samples=[300, 500])])
    assert four(by_class) == ["no"] * 4


def test_review_12_two_lines_with_places():
    more = {"known": [group(400, count=10)], "known_overlap": "overlapping", "recovery": {"precision": 0.5, "coverage": 0.01}}
    pair = method("0.62", 30, runs=50), method("0.55", 2, runs=50)
    by_k, by_size, one_line = words(*pair, divided_by="k", **more), words(*pair, **more), words(*pair, **{**more, "recovery": line(0.5)})
    assert four(by_k) == four(by_size) == four(one_line) == ["yes"] * 4 and by_k["levels"][0] == pytest.approx(one_line["levels"][0])
    hard = {**more, "recovery": {"precision": 0.5, "coverage": 0.02}}
    assert words(*pair, divided_by="k", **hard)["levels"][0][1] < 0.01, "the coverage line asks for eight of ten"


def test_review_14_equal_lists_matched_one_to_one():
    lists = method("0.60", 10, sizes=[100] * 10), method("0.50", 10, sizes=[100] * 10)
    more = {"score": "jaccard", "samples": 1000, "known": [group(100)] * 3, "known_overlap": "separate", "match": "one_to_one"}
    assert four(words(*lists, **more)) == ["no"] * 4
    near = [one | {"overlap": "overlapping", "printed": score} for one, score in zip(lists, ("0.60", "0.59"))]
    assert words(*near, **more)["order"] == "open", "how these groups overlap can differ between the two lists"
    few = [method(score, 2, sizes=sizes) for score, sizes in (("0.60", [400, 100]), ("0.50", [100, 100]))]
    assert words(*few, **more)["gap"] == "open", "other sizes are another list"


def test_review_17_too_many_places():
    found = words(method("0.60", 25, "errors"), method("0.55", 5, "errors"), errors=200, known=[group(100, 60)])
    assert found["crowded"] and found["gap"] == "open" and not words(method("0.60", 25), method("0.55", 5))["crowded"]


def test_review_18_and_19():
    for count in (5, 10, 20):
        assert four(words(method("0.60", count, overlap="not said"), method("0.55", count, overlap="not said"))) == ["open", "open", "open", "no"]
    span = words(method("0.55", 15), method("0.54", 1), known=[group([100, 800], count=5)], mixed=True)
    assert four(span)[2:] == ["yes", "no"], "an average over a span can say no"
    pair, more = (method("0.62", 30, runs=50), method("0.55", 2, runs=50)), {"recovery": line(0.5), "known": [group([390, 410], count=10)]}
    assert words(*pair, **more)["order_every"] == "yes" and words(*pair, **more, mixed=True)["order_every"] == "open"


def test_review_21_and_22_no_false_change():
    average = words(method("0.424", 15, "errors"), method("0.419", 1, "errors"), errors=200, known=[group(None, 40)])
    assert four(average) == ["yes", "yes", "yes", "no"]
    more = {"known": [group(200, count=10)], "known_overlap": "separate", "recovery": line(0.3)}
    assert four(words(method("0.804", 15, runs=10 ** 6), method("0.600", 5, runs=10 ** 6), **more)) == ["yes", "yes", "yes", "no"]
    shape = comparisons.Shape("precision", (10,) * 15, 15, "separate", line=0.3, known_overlap="separate")
    fewer = comparisons.luck_of(shape, comparisons.Place(2000, 200, 200, (200,) * 9)).fewer
    assert chance.most_found(0.804, chance.rates([[one[0] for one in fewer]] * 10, True)) == pytest.approx(0.61, abs=0.02)


def test_review_25_one_pool_is_read_in_both_pools():
    """The known group is rare among all samples, so both levels are near 0 there. Among the errors the gap is there from the number of groups."""
    known = {"samples": 10_000, "errors": 1000, "known": [group(50, 40)]}
    found = words(method("0.60", 15, "errors"), method("0.55", 5), **known)
    assert found["gap"] == "yes" and found["gap_every"] == "open"
    assert words(method("0.60", 15), method("0.55", 5), **known)["gap"] == "no"
    assert words(method("0.60", 15, "errors"), method("0.55", 5, "errors"), **known)["gap"] == "yes"


# The other rules of parts 3 to 6.

def test_an_unknown_that_both_methods_share_is_taken_once():
    """Two lists with one group more or less differ little at every size of the known group, though each level alone runs over a wide range."""
    found = words(method("0.60", 6), method("0.50", 5), known=[group([100, 900])])
    assert found["gap"] == "no" and found["levels"][0][1] - found["levels"][0][0] > 0.3
    assert words(method("0.60", 5), method("0.50", 5), known=[group()])["gap"] == "no"
    assert words(method("0.60", 5), method("0.50", 5), known=[group()], samples=None)["missing"] == "samples"
    assert words(method("0.60", 5), method("0.50", 5), known=None)["missing"] == "known groups"
    assert four(words(method("0.60", None), method("0.50", None), samples=None, same_shape=True)) == ["no"] * 4


def test_the_worlds_of_shared_ranges():
    pair = method("0.5", 1), method("0.4", 1)
    form = form_of(*pair, samples=[1000, 2000], known=[group([10, 20]), group(5)])
    found = {(world["samples"], *(one["size"] for one in world["known"])) for world in comparisons.worlds(form)}
    assert len(found) == 49 and {(1000, 10, 5), (1000, 20, 5), (2000, 10, 5), (2000, 20, 5)} <= found
    tight = comparisons.worlds(form_of(method("0.5", 1, "errors"), pair[1], errors=200, known=[group([40, 100], [50, 70])]))
    assert tight and all(world["known"][0]["errors"] <= world["known"][0]["size"] for world in tight), "worlds that cannot be true are left out"
    assert words(*pair, errors=200, counts="errors", known=[group([10, 20], [30, 40])])["missing"] == "numbers that can be true together"


def test_the_pool_and_the_members_in_it():
    world, one = {"samples": 5000, "errors": 500}, group(100, 60, class_samples=700, class_errors=90)
    pools = {"errors": (500, 60), "class errors": (90, 60), "class": (700, 100), "all": (5000, 100)}
    assert all(comparisons.place_of(world, one, kind, "whole") == comparisons.Place(pool, members, 100) for kind, (pool, members) in pools.items())
    assert comparisons.place_of(world, one, "all", "errors") == comparisons.Place(5000, 60, 60)


def test_methods_that_share_a_smaller_pool_are_not_moved_to_another():
    both = words(method("0.75", 15, "errors"), method("0.71", 5, "errors"), known=[group(100, 80)], errors=200)
    assert four(both) == ["yes", "yes", "yes", "no"] and [round(ends[0], 3) for ends in both["levels"]] == [0.671, 0.581]


def test_a_printed_share_of_errors_is_a_reading_of_its_own():
    """One pool is the same for both, so the share is what tells the two lists apart."""
    plain = words(method("0.70", 15), method("0.60", 5), known=[group(100, 60)], errors=200)
    shared = words(method("0.70", 15, error_share=0.1), method("0.60", 5, error_share=0.6), known=[group(100, 60)], errors=200)
    assert plain["gap_every"] == plain["gap"] == shared["gap"] == "yes" and shared["gap_every"] == "no"


def test_a_further_reading_that_cannot_be_computed_is_open():
    """Groups of 400 among all samples do not fit into the 200 errors. A printed share of errors needs the number of errors."""
    lists = method("0.60", 5, "errors", sizes=[40] * 5), method("0.55", 5, sizes=[400] * 5)
    found = words(*lists, score="jaccard", errors=200, known=[group(100, 60)])
    assert found["gap"] == "yes" and found["gap_every"] == "open"
    shared = words(method("0.70", 15, error_share=0.4), method("0.60", 5, error_share=0.6))
    assert shared["gap"] == "yes" and shared["gap_every"] == "open"


def test_missing_numbers_widen_the_answer_and_do_not_drop_a_clear_no():
    small = [group(size) for size in (20, 100, 300)]
    rate = words(method("0.80", 20, overlap="not said"), method("0.60", 10, overlap="not said"), known=small, samples=1000, score="jaccard", recovery=line(0.5))
    assert four(rate) == ["no"] * 4 and rate["levels"][0][1] < 1e-6 and rate["both_low"]
    pairs = words(method("0.50", 6, overlap="not said", sizes=[100] * 6), method("0.45", 4, overlap="not said", sizes=[150] * 4), known=[group(100)] * 3,
                  score="jaccard", match="one_to_one")
    assert pairs["gap"] == "no"
    unsaid = method("0.90", 15, overlap="not said"), method("0.70", 5, overlap="not said")
    assert words(*unsaid)["gap"] == "open" and words(*unsaid, as_separate=True)["gap"] == "yes"
    assert words(method("0.90", 15, overlap="nested"), method("0.70", 5))["gap"] == "open", "ten places in groups that lie in each other can be the same ten"
    assert words(method("0.90", [5, 15]), method("0.70", 5))["gap"] == "open" and words(method("0.90", None), method("0.70", 5))["missing"] == "groups"
    assert words(method("0.90", [1, 20]), method("0.70", 10))["gap"] == "open", "at most 20"
    for cause, gone in (("k", {"k": None}), ("line", {"recovery": line(None)}), ("line", {"recovery": {"precision": 0.5, "coverage": None}})):
        assert words(method("0.90", 15), method("0.70", 5), **gone)["missing"] == cause
    assert words(method("0.90", 10, "not said"), method("0.70", 10), known=[group(100, 60)], errors=200)["gap"] == "open"
    assert words(method("0.90", 10, "errors"), method("0.70", 10), errors=200)["gap"] == "open"
    assert words(method("0.90", 10, "errors"), method("0.70", 10))["missing"] == "errors"


def test_the_number_of_known_groups():
    pair = method("0.62", 30, runs=50), method("0.55", 2, runs=50)
    many, unknown = (words(*pair, recovery=line(0.5), known=[group(400, count=count)]) for count in (10, None))
    assert many["order_every"] == "yes" and unknown["order"] == "yes" and unknown["order_every"] == "open"
    assert words(*pair, match="one_to_one", known=[group(400, count=None)])["missing"] == "number of known groups"
    assert words(*pair, recovery=line(0.5), known=[group(400, count=9), group(400, weight=3)])["order_every"] == "open", "no ends for a weighted rate"


def test_the_direction_of_the_match():
    """Three known groups of 100 in a pool of 1,000 and returned groups of 20: the level is the same for any number of returned groups."""
    more = {"score": "precision", "side": "returned", "known": [group(100)] * 3, "known_overlap": "separate", "samples": 1000}
    lists = method("0.60", 10, sizes=[20] * 10), method("0.50", 5, sizes=[20] * 5)
    found = words(*lists, **more)
    assert four(found) == ["no"] * 4 and found["levels"][0] == pytest.approx([0.16, 0.16], abs=0.001)
    unsaid = words(*lists, **{**more, "known_overlap": "not said"})
    assert four(unsaid) == ["no"] * 4 and unsaid["levels"][0][1] > unsaid["levels"][0][0] + 0.05, "both share the known groups, so they share the unknown"
    assert words(method("0.60", 10), method("0.50", 5), **more)["levels"][0] == pytest.approx([0.1, 0.3])
    part = {**more, "score": "f1", "known": [group(100, 60)] * 3, "errors": 200}
    assert "partly outside" in words(method("0.60", 1, "errors", sizes=[20]), method("0.50", 1, "errors", sizes=[20]), **part)["missing"]
    assert words(*lists, **{**more, "known_overlap": "own list"})["missing"] == "a formula for this match"


def test_the_odd_cases():
    assert words(method("1.00", 5, "errors"), method("0.90", 2), known=[group(150, 100)], samples=1000, errors=100)["order"] == "open"
    assert words(method("0.10", 5), method("0.09", 3))["order_every"] == "no"
    short = method("0.60", 5, sizes=[10, 10, 4, 4, 2]), method("0.50", 5)
    by_size, by_k = (words(*short, divided_by=by)["levels"][0][0] for by in ("size", "k"))
    assert by_k < by_size and words(*short, divided_by="not said")["levels"][0] == pytest.approx([by_k, by_size])
    assert comparisons.printed(method("1.00", 1), False) == pytest.approx((1, 0.995, 1))
    assert comparisons.printed(method("46.3", 1), True) == pytest.approx((0.463, 0.4625, 0.4635))
    assert words(method("0.80", 10), method("0.80", 5), tie=True)["order"] is None
    nested = words(method("0.52", 5, overlap="nested", sizes=[[300, [[100, [40]], 80]], 200]), method("0.45", 4, sizes=[100] * 4), known=[group(100)], score="f1")
    assert "missing" not in nested and nested["order"] == "no"


def test_ranges_are_read_at_their_far_ends():
    assert comparisons.behind((0.1 + 0.2 - 1e-16, 1), (0, 0.1 + 0.2)) == "no" and comparisons.behind((0, 0.3), (0.1 + 0.2, 1)) == "open"
    loose = {"recovery": line(0.5), "known": [group(400, count=10)], "known_overlap": "overlapping"}
    assert words(method("0.66", 30, runs=50), method("0.30", 10, overlap="not said", runs=50), **loose)["order_every"] == "open"
    assert four(words(method("0.51", 1, overlap="not said"), method("0.50", 1, overlap="not said"))) == ["no"] * 4


def test_a_printed_random_row_tests_the_null():
    pair = method("0.90", 15), method("0.70", 5)
    rows = {"fits": method("0.40", 10, runs=100), "does not fit": method("0.20", 10, runs=100), "not testable": method("0.40", 10)}
    for word, row in rows.items():
        assert words(*pair, random_row=row)["fits"] == word
    found = words(*pair, random_row=method("0.40", None, runs=100))
    assert found["fits"] == "not testable" and four(found) == ["yes", "yes", "no", "no"], "a row without its number of groups drops only the row"
    assert words(*pair, random_row=rows["fits"], divided_by="not said", counts="not said", errors=500, known=[group(400, 400)])["fits"] == "fits"
    paper = paper_of("x", form_of(*pair, random_row=rows["does not fit"]))
    assert read_forms.read_papers([paper])[0][1][0]["gap"] == "open"


def test_what_the_top_two_share():
    def shared(winner, runner_up, **more):
        return list(comparisons.plain(form_of(winner, runner_up, **more)).values())
    assert shared(method("0.9", 15), method("0.7", 5, "errors")) == ["different", "different", "equal"]
    assert shared(method("0.9", 5, "not said"), method("0.7", 5, "not said"), k=None) == ["equal", "not said", "not printed"]
    assert shared(method("0.9", [1, 20]), method("0.7", 10), score="f1") == ["not printed", "equal", "not printed"]
    assert shared(method("0.9", [11, 20]), method("0.7", 10))[0] == "different" and shared(method("0.9", None), method("0.7", None), same_shape=True) == ["equal"] * 3
    several = form_of(method("0.9", 5), None) | {"runner_up": [method("0.7", 5), method("0.7", None), method("0.7", 6)]}
    assert comparisons.plain(several)["number of groups"] == "different"
    assert comparisons.plain({**several, "runner_up": several["runner_up"][:2]})["number of groups"] == "not printed"


def test_the_readings_are_joined_inside_a_comparison():
    assert comparisons.join([1, 1]) == 1 and comparisons.join([1, 0, None]) == 0 and comparisons.join([1, -1]) == 0 and comparisons.join([1, None]) is None
    assert [comparisons.every(one) for one in (["yes", "yes"], ["yes", "open"], ["open", "no"])] == ["yes", "open", "no"]
    # Half of the comparisons pass one check and the other half the other: no comparison passes both.
    one, other = ({"order": "yes", "order_every": comparisons.every(pair)} for pair in (["yes", "no"], ["no", "yes"]))
    assert [read_forms.paper_word([one] * 6 + [other] * 6, key) for key in ("order", "order_every")] == ["yes", "no"]


def test_the_word_of_a_paper():
    yes, no, missing = {"gap": "yes"}, {"gap": "no"}, {"missing": "groups"}
    cases = [yes, no], [yes, yes, no], [yes] + [missing] * 11, [no] * 7 + [missing] * 5, [missing], [{"gap": None}], [{"gap": None}, missing]
    assert [read_forms.paper_word(one, "gap") for one in cases] == ["open", "yes", "open", "no", "open", None, "open"]
    assert read_forms.most_say(["equal", "equal", "different"]) == "equal" and read_forms.most_say(["equal", "different"]) == "mixed"


def test_the_words_of_the_field():
    yes, no, still_open = ["yes"], ["no"], ["open"]
    common, changes = read_forms.common, read_forms.changes
    assert common(yes * 9 + still_open * 5, yes * 9 + still_open * 5) == "too few papers"
    assert common(yes * 6 + no * 4, yes * 6 + no * 4) == "common" and common(yes * 5 + no * 5, yes * 5 + no * 5) == "cannot tell"
    assert common(yes * 6 + no * 4, yes * 2 + no * 8) == "common only through the choice of samples"
    assert common(yes * 6 + no * 4, yes * 5 + no * 4 + still_open) == "cannot tell"
    assert common(yes * 10, no * 6 + still_open * 4) == "cannot tell", "review 23: only six papers are decided in every reading"
    assert common(yes * 4 + no * 6, yes * 4 + no * 6) == "not common" and common(yes * 5 + no * 6 + still_open, yes * 12) == "cannot tell"
    assert changes(yes * 9 + still_open, yes * 10) == "too few papers"
    assert changes(yes * 2 + no * 28, yes * 2 + no * 28) == "the order changes in 2 of 30 papers"
    assert changes(yes * 2 + no * 8, still_open * 2 + no * 8) == "cannot tell"
    assert changes(yes * 2 + no * 8, yes + no * 9) == "the order depends on how chance is taken off in 2 of 10 papers"
    assert changes(yes + no * 9, yes + no * 9) == "leaves the order" and changes(yes + no * 10 + still_open, yes + no * 11) == "cannot tell"
    assert read_forms.tally(yes * 3 + no * 3 + still_open) == {"yes": 3, "no": 3, "open": 1, "share of yes, 95%": [0.12, 0.88]}


def test_review_24_which_number_is_missing_does_not_matter():
    clear, equal = form_of(method("0.90", 15), method("0.70", 5)), form_of(method("0.90", 5), method("0.70", 5))
    gone = form_of(method("0.90", None), method("0.70", None)), form_of(method("0.90", 15), method("0.70", 5), known=[group()])
    for yes, no, word in ((8, 4, "cannot tell"), (3, 9, "cannot tell")):
        for form in gone:
            papers = [[comparisons.read(one)] for one in [clear] * yes + [equal] * no + [form] * 14]
            assert read_forms.words_of(papers)["levels"] == word
    assert read_forms.words_of([[comparisons.read(one)] for one in [clear] * 8 + [equal] * 4])["levels"] == "common"
    alike = [[comparisons.read(form_of(method("0.90", None), method("0.70", None), same_shape=True))]] * 10 + [[comparisons.read(gone[0])]] * 20
    assert (read_forms.words_of(alike)["levels"], read_forms.words_of(alike)["order"]) == ("cannot tell", "cannot tell")


def test_the_whole_way_from_a_file_to_the_words(tmp_path, capsys):
    settled = [paper_of(control["paper"], control["form"]) for control in CONTROLS]
    gap, equal, unsaid = (CONTROLS[i]["form"] for i in (3, 0, 7))
    papers = [paper_of(f"made up {i}", gap if i < 8 else unsaid if i == 11 else equal, {**equal, "control": True}, seen=i == 0, reviewed=i % 2 == 0) for i in range(12)]
    path = tmp_path / "settled.json"

    def run(**more):
        path.write_text(json.dumps({"papers": settled + papers, "reason_4b": 7}))
        return read_forms.main(str(path), **more), capsys.readouterr().out
    # A pair of versions that stays open, that cannot be computed, or that says without a number that it is alike does not stop the reading.
    papers[2]["comparisons"][1] = {**unsaid, "winner": {**unsaid["winner"], "groups": 5}, "control": True}
    papers[3]["comparisons"][1] = {**equal, "winner": {**equal["winner"], "groups": None, "groups_returned": None}, "control": True}
    papers[4]["comparisons"][1] = {**equal, "same_shape": True, "control": True}
    code, said = run()
    found = json.loads(said)
    assert code == 0 and found["all scores"]["levels"] == "common" and found["all scores"]["order"] == "leaves the order" and found["papers"] == 11
    names = "all scores", "with papers seen before", "all scores, with overlap that is not said read as separate"
    assert [found[key]["papers"]["gap"]["yes"] for key in names] == [7, 8, 8]
    assert found["with papers of reason 4b as no"]["levels"] == "not common" and found["peer-reviewed papers only"]["levels"] == "too few papers"
    assert found["higher level, by paper"]["winner"] == 7 and list(found["each score family"]) == ["precision at k"]
    assert found["pairs of versions, by their gap"] == {"no": 9, "open": 1, "not computed": 1, "tests nothing": 1}
    assert found["what the top two share, by paper"]["number of groups"] == {
        "different": 8, "equal": 3, "share of different among equal and different, 95%": [0.39, 0.94]}
    assert list(found)[0] == "what the top two share, by paper" and list(found["all scores"])[0] == "papers"
    code, said = run(table=True)
    assert code == 0 and len(said.splitlines()) == 12
    # These stop it: a made-up paper that comes out wrong, a pair of versions with a sure gap, and an entry that is not understood.
    settled[0]["comparisons"] = [{**equal, "winner": {**equal["winner"], "groups": 40}}]
    papers[1]["comparisons"][1] = {**gap, "control": True}
    assert run() == (1, "No word is read. These controls did not come out as planned:\nmade-up paper " + CONTROLS[0]["paper"] + "\npair of versions\n")
    papers[1]["comparisons"][1] = {**gap, "control": True, "tie": "not said"}
    assert run() == (1, "No word is read. These entries go back to settling:\npaper 11, comparison 2, tie: holds a value that is not allowed\n")


def test_levels_that_can_only_say_no_are_counted_apart():
    """A recovery rate with a line of 0.5 for a known group of 10%: from 1 to 25 groups the level stays under 0.05."""
    low = comparisons.read(form_of(method("0.60", 25), method("0.55", 1), samples=1000, known=[group(100)], recovery=line(0.5)))
    assert low["gap"] == "no" and low["both_low"] and [round(level[0], 4) for level in low["levels"]] == [0.0375, 0.0015]
    assert read_forms.cannot_say_yes(low)["gap"] == "open" and read_forms.cannot_say_yes({"missing": "k"}) == {"missing": "k"}


# The numbers that the plan prints.

def test_the_plans_example_tables():
    """The levels that the plan prints to show what 0.05 means. The sizes are made up."""
    def level(count, size, pool, known, score):
        return round(float(chance.mean(chance.exact(separate([size] * count), pool, known, known, score))), 3)
    table = [[level(count, 10, 2000, known, "precision") for count in (1, 5, 15)] for known in (100, 400, 800)]
    assert table == [[0.05, 0.135, 0.192], [0.2, 0.351, 0.435], [0.4, 0.58, 0.67]]
    assert [level(count, 1000 // count, 1000, 100, "jaccard") for count in (5, 10, 40)] == [0.091, 0.08, 0.052]
    assert [level(count, 1000 // count, 1000, 100, "f1") for count in (5, 10, 40)] == [0.167, 0.148, 0.098]


def test_a_pool_of_real_size_is_no_problem():
    level = chance.mean(chance.exact(separate([10] * 16), 5000, 900, 900, "precision"))
    assert float(level) == pytest.approx(chance.mean(chance.simulated(separate([10] * 16), 5000, 900, 900, "precision", [68, 4])), abs=0.001)
    assert comb(5000, 900) > 10 ** 1000
