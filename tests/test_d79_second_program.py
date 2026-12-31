"""D79: from the same random numbers the second program puts every drive into the same leaf, lists the same groups, plants, holds the choice and reads every line and word as the first
one does, and the stored counts of both agree by the plan's rule."""
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[1] / "results/h21/d79-nested-lists-like-the-real-ones"


def load(name):
    spec = importlib.util.spec_from_file_location(f"d79_both_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


run, second = load("run"), load("second")
run.d63.interval, second.d78.exact = lru_cache(None)(run.d63.interval), lru_cache(None)(second.d78.exact)  # the same exact intervals, each worked out once
SIZES = [run.sizes_of(tree) for tree in range(3)]


def a_tree(place: int, making, number: int):
    shape = second.SHAPES[place]
    pool = second.d77.draw_pool(second.d77.wanted_for(shape, second.d77.ALL), [7920, place, number])
    return pool, second.Tree(np.random.default_rng([7921, place, number]), pool, shape, making)


@pytest.mark.parametrize("place", range(3))
@pytest.mark.parametrize("apart, close", [(0.0, 0.0), (0.0, 0.6), (0.3, 0.0), (0.4, 0.65), (0.8, 1.0)])
def test_both_programs_give_every_drive_the_same_leaf_and_list_the_same_groups(place, apart, close):
    """The first program's tree is given the second one's pool, names and random numbers. Its drives are sorted by pair, as its own pools are."""
    for number, link in enumerate((0.0, 0.5, 1.0)):
        pool, tree = a_tree(place, second.Dials(apart, close, True), number)
        known = pool.has_object & (tree.pair_draw[pool.pair] < link)
        names = np.where(known, tree.kind, tree.own_name).view(run.Names)
        names.by_type = known
        theirs = SimpleNamespace(counted=tree.counted, type=tree.kind, types=np.unique(tree.kind[tree.counted]))
        numbers = run.Numbers(tree.leaf_draw, tree.alone, tree.moves, tree.moves_to)
        mine, order = tree.groups(link), np.argsort(tree.order, kind="stable")
        assert np.array_equal(run.tree_groups(theirs, names, SIZES[place], numbers, run.Strengths(apart, close)), mine)
        in_order, parts = mine[order], tree.parts(mine)[second.NESTED]
        assert [one.tolist() for one in run.nested_groups(in_order, SIZES[place], True)] == [np.flatnonzero(np.isin(in_order, list(part))).tolist() for part in parts]
        assert len(parts) == 10


def test_both_programs_hold_the_same_choice():
    rng = np.random.default_rng(7922)
    both = rng.integers(0, 4, size=(3, 6 * 10, 40)).astype(float)
    groups, gaps = 4.0 + rng.integers(0, 3, size=(60, 40)), rng.integers(1, 4, size=(3, 40)).astype(float)
    theirs = run.free_and_held(list(both), groups, list(gaps))
    overlap = (both / (groups + gaps[:, None] - both)).reshape(3, 6, 10, 40)
    held = np.take_along_axis(overlap, second.held_places(overlap)[..., None], axis=2)
    for mine, one in zip((np.maximum.accumulate(overlap, axis=2), held), theirs):
        assert mine.mean(axis=2).mean(axis=0) == pytest.approx(one)
    assert (theirs[0] > theirs[1] + 0.01).any() and theirs[0][:, 0] == pytest.approx(theirs[1][:, 0])


def test_both_programs_plant_in_the_same_seats():
    changed = 0
    for number in range(30):
        pool, tables = second.seat_tables("P5", 16, number)
        planted = second.Planted(np.random.default_rng([7923, number]), pool, [*tables["captions"], *tables[second.NEW]])
        sizes, known = tuple(int(n) for n in np.bincount(planted.label[planted.label >= 0], minlength=pool.types)), (planted.knows < 0.5)[pool.pair]
        for seats, holder, mine, targets in zip(planted.lists, planted.holders, planted.holding(0.5), planted.targets):
            assert run.d77.targets(tuple(int(n) for n in seats.sum(1)), sizes) == targets
            assert np.array_equal(run.d77.plant(seats, targets, planted.label, known, holder, planted.first, planted.then), mine)
            changed += not np.array_equal(mine, holder)
    assert changed > 100


def test_both_programs_read_a_line_and_its_luck_in_the_same_way():
    seen = set()
    for number in range(40):
        rng = np.random.default_rng([7924, number])
        alike = 3000 if number % 2 else 3
        shares = [rng.binomial(25, rng.beta(alike * p, alike * (1 - p), 400)) / 25 for p in rng.uniform(0.1, 0.4, 3)]
        means = [rng.gamma(5 * alike, m / alike / 5, 400) for m in rng.uniform(0.8, 1.35, 3)]
        pairs = [(run.Measure("a", "share", [0.2, 0.2, 0.2], shares, (0.1, 0.3), None, 25), second.Line(shares, [0.2] * 3, 0.1, 0.3, None, 25))]
        near, each, stored = (1 / 1.15, 1.15), (1 / 1.3, 1.3), [2.0, 3.0, 4.0]
        pairs.append((run.Measure("b", "mean", stored, [m * s for m, s in zip(means, stored)], near, each), second.Line(means, [1] * 3, *near, each)))
        pairs.append((run.Measure("c", "spread", stored, [m * s * s for m, s in zip(means, stored)], near, each), second.Line(means, [1] * 3, *near, each, variances=True)))
        for theirs, mine in pairs:
            read, luck = run.read_measure(theirs, [0, 1, 0]), mine.luck()
            assert read["against_the_limits"] == pytest.approx(mine.made_up(mine.values)) and read["passes"] == mine.holds()
            assert read["scatter"] == pytest.approx(luck["s"]) and read["luck"]["range"] == pytest.approx(luck["range"]) and read["luck could do it"] == luck["luck could do it"]
            assert read["luck"]["range_for_three_pools"] == pytest.approx(luck["range of three independent pools"]) and read["luck_as_three_pools"] == luck["luck, three independent pools"]
            seen.add((read["passes"], read["luck could do it"]))
    assert len(seen) == 4


def test_both_programs_hold_the_lists_against_the_same_stored_numbers():
    real = second.real()
    for form in range(2):
        name, kept = second.FORMS[form], [run.d74_kept(tree, form) for tree in range(3)]
        assert [run.stored_levels(tree)["lift"][form] for tree in range(3)] == pytest.approx(real["lift"][name]) and [run.stored_levels(tree)["chance"][form] for tree in range(3)] == pytest.approx(real["level"][name])
        assert [one["captions"] * 1000 for one in kept] == pytest.approx(real["way"][name]["captions"]) and [one["spread"] for one in kept] == pytest.approx(real["way"][name]["spread"])
        assert [one["half_width"] for one in kept] == pytest.approx(real["way"][name]["half"])
    assert [[run.d74_found(tree, setting)["first"] for tree in range(3)] for setting in run.SETTINGS] == real["planted"]
    assert {shape: (one.apart, one.close, one.link) for shape, one in second.dials()[second.NEW].items()} == {
        shape: (*run.setting_of(0, tree)[0][:2], run.setting_of(0, tree)[1]) for tree, shape in enumerate(second.SHAPES)}


def test_both_programs_read_the_same_words_about_the_shift():
    for free in (0.001, 0.005, 0.0051, 0.012):
        for share in (-0.5, -0.34, -0.32, 0, 0.32, 0.34, 0.66, 0.67, 1.2):
            assert run.shift_word(free, free * share).replace(" and more", ", and more") == second.shift_word(free, free * share)
    for at_first in range(7):
        for still in range(at_first + 1):
            theirs = run.lean_word([True] * at_first + [False] * (6 - at_first), [True] * still + [False] * (6 - still))
            assert theirs == (second.lean_word(at_first, still) or "no word, fewer than four pools lean")
    for low in (0, 60, 100, 140, 300):
        lead = np.linspace(-0.03, 0.03, 2000)
        ends = np.where(np.arange(2000) < low, 0.001, -0.02), np.where(np.arange(2000) >= 1950, -0.001, 0.02)
        theirs = run.named_three_ways({"leads": np.stack([lead, *ends], 1)[:, None], "held": np.stack(ends, 1)[:, None]}, 0)["as it is"]
        mine = second.named_by(lead, *ends)
        assert (theirs["moved"]["captions"], theirs["moved"]["tree"]) == (mine["captions"], mine["tree"]) and theirs["word"] == mine["word"] and theirs["leans to the captions"] == mine["leans to the captions"]


# ---------------------------------------------------------------- the stored counts

STORED = {name: json.loads((FOLDER / f"{name}.json").read_text()) for name in ("results", "second")}


def test_part_1_agrees():
    first, mine = STORED["results"]["part_1"], STORED["second"]["part 1"]
    assert first["word"] == second.word_of_part_1(mine)["word"] == "matched, and passes" and first["marks"]["luck could do it, D78's lift"] and mine[second.OLD]["proof"]["luck"]["luck could do it"]
    for kind, theirs in second.FIRST_KINDS.items():
        for name, line, told, apart in second.paired_lines(first, mine, kind):
            assert told["passes"] == line["passes"] and told["luck could do it"] == line["luck could do it"] and max(apart) < 4, name
        for shape, (_, _, apart) in second.paired_lifts(first, mine, kind).items():
            assert max(apart) < 4, shape


def test_the_counts_of_part_2_agree_as_well_as_luck_allows():
    """13 of 2,826 pairs of counts lie apart. If both programs draw from the same shares, 5 to 14 do (20 made-up repeats)."""
    both = second.paired_cells(STORED["results"]["part_2"], STORED["second"])
    assert all(a["reachable"] == ("links" in b) for _, _, a, b in both) and len(both) == 333
    rows = second.d78.paired_counts([one for one in both if "links" in one[3]])
    apart = [row for row in rows if not second.d77.overlap(*row[4:])]
    assert (len(rows), len(apart)) == (2826, 13) and {row[1] for row in apart} <= set(STORED["second"]["counted again"]) and rows[0][0] > 0.0003
    assert all(gap < 4 for gap, *_ in second.d78.paired_exaggerations(both))


def test_neither_program_counts_more_than_the_other_and_the_third_count_lies_as_far_from_both():
    def gap(x, y, tries):
        both = (x + y) / 2 / tries
        return (y - x) / tries / max(2 * both * (1 - both) / tries, 1e-12) ** 0.5

    again, kinds, far = STORED["second"]["counted again"], {}, {"first and second": [], "first and third": [], "second and third": []}
    both = second.paired_cells(STORED["results"]["part_2"], STORED["second"])
    for _, name, lead, what, x, y, tries, _ in second.d78.paired_counts([one for one in both if "links" in one[3]]):
        kinds.setdefault((what, lead.startswith(second.ONE_CUT)), []).append(gap(x, y, tries))
        if name in again:
            third = second.d78.at_path(again[name]["leads"][lead], second.d78.COUNTED[what][1])
            for pair, two in zip(far, ((x, y), (x, third), (y, third))):
                far[pair].append(gap(*two, tries))
    assert len(kinds) == 18 and all(abs(np.mean(gaps)) < 0.1 and np.std(gaps) < 1.1 for gaps in kinds.values())
    assert [len(gaps) for gaps in far.values()] == [1413] * 3 and all(0.8 < np.mean(np.square(gaps)) < 0.86 for gaps in far.values())


def test_a_word_that_only_one_program_reads_is_at_the_line():
    differ = [row for row in second.paired_words(STORED["results"]["part_2"], STORED["second"]) if row[4] != row[5]]
    leans = [row for row in differ if row[3] == "leans"]
    assert all("at the line" in row[4:] for row in differ if row not in leans)
    assert all(form == second.ONE_CUT or strength == 0 for _, form, strength, *_ in leans), "the lean against the nested list at the strength of a word is shared"


def test_part_3_agrees_but_for_the_lean_on_one_pool():
    unshared = []
    for kind, theirs in second.FIRST_KINDS.items():
        for form, name in ((second.NESTED, "nested"), (second.ONE_CUT, "one cut")):
            told, mine = STORED["results"]["part_3"][theirs][name], STORED["second"]["part 3"][kind][form]
            assert told["word"] == mine["word"] and max(gap for gaps in second.paired_shifts(told, mine).values() for gap in gaps) < 4
            if told["lean"] != (mine["lean"] or "no word, fewer than four pools lean"):
                unshared.append((kind, name, told["lean"], mine["lean"]))
    assert unshared == [(second.NEW, "nested", "on some pools", "it does not")]
    centred = [run.d63.interval(who["captions"], who["captions"] + who["tree"]) for who in (
        STORED["results"]["part_3"]["the new lists"]["nested"]["named"]["H28, seeds 30 and 31"]["centred"]["moved"], STORED["second"]["part 3"][second.NEW][second.NESTED]["pools"]["P2"]["centred"])]
    assert centred[0][0] < 0.5 < centred[1][0] and centred[1][0] - centred[0][0] < 0.01, "half lies between the lower ends of the two exact intervals"
