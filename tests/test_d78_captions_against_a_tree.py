"""D78 (results/h21/d78-captions-against-a-tree): the nested list has the stored sizes and the study's own order, every row is made from the stream and the link that the
plan gives it, links lead by the wanted amount, each printed number comes from its own part, column and form, and every word is read at the plan's limits."""
import importlib.util
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d78-captions-against-a-tree/run.py"
spec = importlib.util.spec_from_file_location("d78_captions_tree_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d76, d77 = run.d76, run.d77
run.d63.interval = lru_cache(None)(run.d63.interval)  # the same exact intervals, each worked out once

stream = lambda *numbers: np.random.default_rng([7811, *numbers])
TEST_ROOTS = tuple([7812, n] for n in range(4))
SLOPES = np.stack([np.linspace(0.05, 0.17, 11), np.linspace(0.05, 0.15, 11), np.linspace(0.04, 0.14, 11)])  # captions, one cut, nested list
STEEP = np.stack([np.linspace(0.05, 0.35, 11), *SLOPES[1:]])  # every lead can be reached
P5, P3, P2 = (d77.stored()[label]["tree"] for label in d77.LABELS)


# ---------------------------------------------------------------- the nested list

def test_the_joins_give_the_printed_sizes_of_h28s_lists():
    printed = ((288, 27, 26, 1, 240, 46, 2, 1, 1, 137), (168, 20, 19, 1, 140, 27, 1, 14, 5, 113), (115, 12, 96, 19, 95, 10, 2, 1, 49, 46))
    for sizes, wanted in zip((P5, P3, P2), printed):
        groups = np.repeat(np.arange(10), sizes)
        listed = run.nested_groups(groups, run.cuts_by_sizes()[sizes])
        assert tuple(map(len, listed)) == wanted and not run.list_fault(groups, listed)
    assert [[len(cut) for cut in run.cuts_by_sizes()[sizes]] for sizes in (P5, P3, P2)] == [[2, 2, 3, 2, 1], [2, 2, 3, 2, 1], [2, 2, 4, 2]]


def test_listed_groups_stand_by_cut_then_size_then_first_drive():
    groups = np.array([3, 1, 1, 2, 0, 0, 0, 3])
    listed = run.nested_groups(groups, [[(0, 1), (2, 3)], [(2,), (1,), (3,), (4,)], [(0, 1), (0,)]])
    assert [one.tolist() for one in listed] == [[1, 2, 4, 5, 6], [0, 3, 7], [0, 7], [1, 2], [3], [4, 5, 6]], "equal groups by their first drive, an empty and a listed one left out"


def test_a_list_that_cuts_through_a_group_is_a_fault():
    groups = np.array([0, 0, 1, 1])
    assert run.list_fault(groups, [np.array([0])]) and run.list_fault(np.array([0, 1, 2]), [np.array([0, 1]), np.array([1, 2])]) and not run.list_fault(groups, [np.array([0, 1])])


def test_both_ways_to_list_a_tree_come_from_one_draw_and_the_one_cut_is_d77s():
    pool, tree = d77.made_up(stream(0), d77.price_plan(6, 10, 80)), d77.price_makings(0.05)[1]
    names, ids = d77.texts(pool, stream(1), 0.5, 0.6), run.drive_names(pool)
    for turn, sizes in enumerate((P5, P3, P2, P5)):
        (one_cut,), (nested,) = run.listings(pool, stream(2), names, tree, turn)
        assert np.array_equal(one_cut, d77.row_lists(stream(2), names, tree, turn)[0])
        raw = d77.tree_grouping(stream(2), names, sizes)
        assert nested == [ids[one].tolist() for one in run.nested_groups(raw, run.cuts_by_sizes()[sizes])]
    captions = d77.price_makings(0.05)[0]
    alone, = run.listings(pool, stream(2), names, captions, 1)
    assert all(map(np.array_equal, alone, d77.row_lists(stream(2), names, captions, 1))) and len(alone) == 6


# ---------------------------------------------------------------- links and cells

def test_links_for_a_wanted_lead():
    cell = run.with_lead(SLOPES, 0, 1, 0.05, 13)
    assert (cell.first, cell.second, cell.raised, cell.reachable) == (pytest.approx((0.08 + 0.05 - 0.05) / 0.12), 0.3, False, True)
    raised = run.with_lead(SLOPES, 1, 0, 0, 9)
    assert (raised.first, raised.second, raised.raised, raised.reachable) == (0, pytest.approx(0.1), True, True), "captions without a link already lead by 0.01"
    behind = run.with_lead(SLOPES, 1, 1, -0.05, 22)
    assert (behind.first, behind.second, behind.raised) == (0, pytest.approx(0.6), True)
    little = run.with_lead(SLOPES, 0, 1, -0.025, 22)
    assert (little.first, little.second, little.raised) == (pytest.approx(0.005 / 0.12), 0.3, False), "a goal just above the captions' lowest score needs no raised tree"
    assert run.with_lead(SLOPES, 0, 2, 0.05, 14).reachable and not run.with_lead(SLOPES, 0, 2, 0.0601, 14).reachable and not run.with_lead(SLOPES, 1, 2, -0.12, 14).reachable
    bumpy = SLOPES.copy()
    bumpy[0, 8] = bumpy[1, 6] = 0.0
    assert run.with_lead(bumpy, 0, 2, 0.05, 14).first == pytest.approx(0.8 + 0.1 * (0.15 - 0.134) / 0.024), "both curves are made non-decreasing"


def test_the_cells_of_question_1_have_the_plans_rows():
    cells = run.price_cells(SLOPES)
    rows = {(cell.form, cell.goal, cell.same_names): [one.row for one in cells.values() if (one.form, one.goal, one.same_names) == (cell.form, cell.goal, cell.same_names)] for cell in cells.values()}
    assert rows == {(0, 0, False): [6, 7, 8], (1, 0, False): [9, 10, 11], (0, 0.05, False): [12, 13, 14], (1, 0.05, False): [15, 16, 17], (0, None, False): [3, 4, 5], (1, None, False): [3, 4, 5],
                    (0, None, True): [18, 19, 20], (1, None, True): [18, 19, 20]}
    assert len(cells) == 24 and all((cell.first, cell.second) == (run.KNOWN[cell.strength],) * 2 for cell in cells.values() if cell.goal is None)
    assert all(name == run.name_of(cell.form, cell.strength, cell.goal, cell.same_names) for name, cell in cells.items())
    assert list(cells)[-1] == "nested list, 60%, same names" and "one cut, 30%, lead +0.05" in cells


@pytest.mark.parametrize("number, own", ((0, 2), (1, 2), (2, 2), (3, 0), (4, 2), (5, 0)))
def test_the_cells_of_a_pool_have_the_plans_rows(number, own):
    cells = run.pool_cells(number, SLOPES)
    for strength in range(3):
        for n, goal in enumerate((None, 0, 0.03, 0.05, 0.08, 0.12, -0.05)):
            assert cells[run.name_of(1, strength, goal)].row == 3 + 3 * n + strength
    assert [cells[run.name_of(0, own, goal)].row for goal in (None, 0, 0.05)] == [3 + own, 24, 25] and len(cells) == 24
    assert cells[run.name_of(0, own, 0.05)] == run.with_lead(SLOPES, 0, own, 0.05, 25) and cells[run.name_of(1, 1, -0.05)].raised


@pytest.mark.parametrize("number, own", ((6, 0), (7, 2), (8, 0)))
def test_a_turn_round_line_has_three_cells(number, own):
    cells = run.pool_cells(number, SLOPES)
    assert {name: cell.row for name, cell in cells.items()} == {run.name_of(1, own, None): 3 + own, run.name_of(1, own, 0): 6 + own, run.name_of(1, own, 0.05): 12 + own}


# ---------------------------------------------------------------- the pools

def test_the_pools_are_the_plans():
    totals = [(7, 40, 315, 5), (5, 27, 188, 3), (5, 33, 127, 2), (5, 16, 340, 6), (7, 32, 357, 6), (2, 10, 837, 6), (5, 16, 340, 6), (7, 32, 357, 6), (2, 8, 837, 6)]
    per_type = [(10, 8, 8, 5, 4, 3, 2), (10, 5, 5, 4, 3), (10, 7, 7, 5, 4), (6, 3, 3, 2, 2), (8, 6, 5, 4, 4, 3, 2), (5, 5), (4, 3, 3, 3, 3), (5, 5, 5, 5, 4, 4, 4), (4, 4)]
    rates = [1.011, 1.258, 0.836, 1.035, 1.107, 0.434, 1.035, 1.107, 0.764]
    assert list(run.PRINTED_TOTALS.values()) == totals
    for number in range(9):
        place = run.pool_place(number)
        assert (place.plan[:4], place.plan.per_type, place.plan.rate, place.where) == (totals[number], per_type[number], rates[number], (number,))
        assert bool(place.plan.others) == (number < 3) and place.roots == ([78, 5], [78, 6], [78, 7], [78, 8])
        assert place.first == (False, d77.CAPTION_SIZES, [0.074, 0.066, 0.045][number] if number < 3 else pytest.approx(0.0616667))
        assert place.second == (True, ((P5, P3, P2)[number],) if number < 3 else (P5, P3, P2), 0.0)
        pool = d77.made_up(stream(3, number), place.plan)
        assert (len(pool.units), len(pool.labels), len(pool.pair), pool.fails.shape[2]) == totals[number]
    assert [run.title(number) for number in (3, 6, 7, 8)] == ["H29", "H29, pairs dealt evenly", "SimLingo's test pool, pairs dealt evenly", "UniAD, 4 and 4 pairs"]


def test_the_price_pools_are_d77s():
    for seeds, pairs in ((1, 80), (6, 560)):
        place = run.price_place(seeds, pairs)
        assert place == (d77.price_plan(seeds, 10, pairs), *d77.price_makings(run.stored_d77()["price_leaves"]), (seeds, 10, pairs), ([78, 1], [78, 2], [78, 3], [78, 4]))
        assert place.second.sizes == (P5, P3, P2) and place.first.leaves == pytest.approx(0.0616667)


# ---------------------------------------------------------------- one try

def rows_by_hand(place, cell, attempt: int):
    """The two rows of one cell, made again from the plan's streams."""
    pool = d77.made_up(np.random.default_rng([*place.roots[0], *place.where, attempt]), place.plan)
    own = lambda row: np.random.default_rng([*place.roots[1], row, *place.where, attempt])
    tree, captions = own(cell.strength), own(cell.row)
    names = d77.texts(pool, tree, cell.second, 0.6)
    listed = run.listings(pool, tree, names, place.second, attempt)[cell.form]
    mine = names if cell.goal is None and cell.row in (18, 19, 20) else d77.texts(pool, captions, cell.first, 0.6)
    return pool, d77.row_lists(captions, mine, place.first, attempt), listed


same_row = lambda mine, theirs: len(mine) == len(theirs) and all(np.array_equal(a, b) if isinstance(a, np.ndarray) else a == b for a, b in zip(mine, theirs))


@pytest.mark.parametrize("place, cells", ((run.price_place(1, 120), run.price_cells(SLOPES)), (run.pool_place(4), run.pool_cells(4, SLOPES)), (run.pool_place(8), run.pool_cells(8, SLOPES))))
def test_every_row_comes_from_its_own_stream_and_link(place, cells):
    if place.where[0] == 4:
        cells = {name: cell for name, cell in cells.items() if cell.strength != 1}
    _, pool, rows, against = run.rows_of(place, cells, 5)
    for cell, (first, second) in zip(cells.values(), against):
        again, captions, listed = rows_by_hand(place, cell, 5)
        assert np.array_equal(pool.fails, again.fails) and same_row(rows[first], captions) and same_row(rows[second], listed)
    assert len(rows) == len({(cell.row, cell.first) for cell in cells.values()}) + 2 * len({(cell.strength, cell.second) for cell in cells.values()})


def test_a_try_scores_captions_minus_tree():
    place = run.price_place(6, 80)._replace(roots=TEST_ROOTS)
    cells = {"captions know": run.Cell(1, 0, 0.05, 6, 1.0, 0.0), "tree knows": run.Cell(0, 2, -0.05, 7, 0.0, 1.0), "the tree knows, listed nested": run.Cell(1, 2, -0.05, 7, 0.0, 1.0)}
    found = run.one_try(place, cells, 1)
    assert found["leads"][0, 1] > 0.05 and found["leads"][1, 2] < -0.01, "the whole interval lies on the side of the row that knows"
    assert found["shares"][:, 0].tolist() == [0.005, 1.0, 1.0] and found["shares"][:, 1].tolist() == [1.0, 0.005, 0.005]
    assert found["leads"][:, 0] == pytest.approx(found["scores"][:, 0] - found["scores"][:, 1])
    rng, pool, rows, against = run.rows_of(place, cells, 1)
    theirs = d76.measured(pool, rows, against, rng)
    assert np.array_equal(found["leads"], theirs["leads"]) and found["shares"][:, 0].tolist() == theirs["shares"].tolist() and found["readable"] == theirs["readable"]
    assert found["groups"].tolist() == [len(rows[against[0][1]][0]), rows[against[1][1]][0].max() + 1, len(rows[against[2][1]][0])] and (found["counted"], found["failing"]) == (pool.hits.sum(), len(pool.pair))


def test_the_curves_are_captions_then_one_cut_then_nested():
    """Pool 5 has the caption sizes of turn 1 and the tree of turn 2."""
    place = run.price_place(1, 80)._replace(roots=TEST_ROOTS)
    curves = run.one_planting(place, 5)["scores"]
    pool = d77.made_up(np.random.default_rng([7812, 2, 1, 10, 80, 5]), place.plan)
    assert curves.shape == (3, 11)
    for link in (0, 7):
        captions, tree = (np.random.default_rng([7812, 3, form, 1, 10, 80, 5]) for form in range(2))
        rows = [d77.row_lists(captions, d77.texts(pool, captions, run.LINKS[link], 0.6), place.first, 5), *run.listings(pool, tree, d77.texts(pool, tree, run.LINKS[link], 0.6), place.second, 5)]
        assert curves[:, link] == pytest.approx(d76.point_scores(pool, rows)[0], abs=1e-12)


def test_d74s_way_and_the_lift_use_d77s_links_on_the_nested_list(monkeypatch):
    seen = []
    monkeypatch.setattr(d77, "kept_leads", lambda pool, rows, rng: seen.append((pool, rows, rng.random())))
    run.kept_pool(1, 3)
    (pool, (captions, nested), drawn), place = seen[0], run.pool_place(1)
    links = run.stored_d77()["question_1"]["settings"]["all five"]["links"][1]
    draws = [np.random.default_rng([78, 9, 1, row, 1, 3]) for row in range(2)]
    assert np.array_equal(pool.fails, d77.made_up(np.random.default_rng([78, 9, 0, 1, 3]), place.plan).fails) and drawn == np.random.default_rng([78, 9, 2, 1, 3]).random()
    assert same_row(captions, d77.row_lists(draws[0], d77.texts(pool, draws[0], links[0], 0.6), place.first, 3))
    assert nested == run.listings(pool, draws[1], d77.texts(pool, draws[1], links[1], 0.6), place.second, 3)[1]
    pool, draws = d77.made_up(np.random.default_rng([78, 10, 0, 1, 3]), place.plan), np.random.default_rng([78, 10, 1, 1, 3])
    own, dealt = d77.level(pool, run.listings(pool, draws, d77.texts(pool, draws, links[1], 0.6), place.second, 3), np.random.default_rng([78, 10, 2, 1, 3]))
    assert run.lift_pool(1, 3)["lifts"] == pytest.approx(own - dealt)


# ---------------------------------------------------------------- from kept tries to the words. Every cell gets numbers of its own, so a mixed-up column shows

def made_tries(cells: dict, tries: int, number_of, goal_of=lambda cell: cell.goal or 0.0) -> dict:
    """In cell c the rule names the captions in `captions` tries and the tree in `tree` tries, and `wide` other tries are not clean. The mean lead is the goal."""
    leads, shares, groups = np.zeros((tries, len(cells), 3)), np.ones((tries, len(cells), 2)), np.full((tries, len(cells)), 10)
    for column, cell in enumerate(cells.values()):
        own = number_of(cell)
        leads[:, column, 0] = goal_of(cell) + np.where(np.arange(tries) % 2, 0.001, -0.001)
        leads[:, column, 1:] = -own.get("half", 0.02), own.get("half", 0.02)
        ends = np.cumsum([own["captions"], own["tree"], own.get("wide", 0)])
        leads[:ends[0], column, 1:], leads[ends[0]:ends[1], column, 1:], leads[ends[1]:ends[2], column, 1:] = (0.001, 0.02), (-0.02, -0.001), (-0.04, 0.04)
        shares[:own.get("yes_captions", 0), column, 0], shares[:own.get("yes_tree", 0), column, 1], groups[:own.get("short", 0), column] = 0.05, 0.05, 7
    return {"leads": leads, "shares": shares, "groups": groups, "scores": np.zeros((tries, len(cells), 2)), "readable": np.ones(tries, bool), "counted": np.ones(tries), "failing": np.ones(tries)}


def keep(folder, parts: list[str], arrays: dict) -> None:
    for part, *blocks in zip(parts, *(np.split(values, len(parts)) for values in arrays.values())):
        np.savez(run.file_of(folder, part), program=run.program_sha(), **dict(zip(arrays, blocks)))


def flat_planting(pools: int, curves=SLOPES) -> np.ndarray:
    return np.repeat(curves[None], pools, 0)


SIZE_LIST = [(seeds, pairs) for seeds, sizes in {1: (240, 320, 560), 6: (320, 560)}.items() for pairs in sizes]


def number_1(seeds: int, pairs: int, cell) -> dict:
    """Unlike counts for all 5 x 24 cells. The rule leans towards the nested list and not towards the one cut."""
    reading = 3 if cell.same_names else {None: 2, 0: 0, 0.05: 1}[cell.goal]
    own = 24 * SIZE_LIST.index((seeds, pairs)) + 12 * cell.form + 3 * reading + cell.strength + 1
    return {"captions": own, "tree": 120 * cell.form + own, "wide": 240 + own, "yes_captions": 40 + own, "yes_tree": 480 + own, "short": 600 + own}


def true_lead(cell) -> float:
    return 0 if cell.goal == 0 else 0.01 + 0.001 * cell.strength + 0.004 * cell.form + 0.002 * cell.same_names


@pytest.fixture
def small_sizes(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "SIZES", {1: (240, 320, 560), 6: (320, 560)})
    monkeypatch.setattr(run, "planting_pools", lambda pairs: 200)
    for seeds, pairs in SIZE_LIST:
        keep(tmp_path, run.plant_parts(seeds, pairs), {"scores": flat_planting(200)})
        keep(tmp_path, run.count_parts(seeds, pairs), made_tries(run.price_cells(SLOPES), 1000, lambda cell: number_1(seeds, pairs, cell), lambda cell: cell.goal or true_lead(cell)))
        keep(tmp_path, run.count_parts(seeds, pairs, True), made_tries(run.price_cells(SLOPES), 2000, lambda cell: {"captions": 7, "tree": 0, "wide": 3 + cell.form}))
    return tmp_path


def test_every_count_of_a_size_comes_from_its_own_cell(small_sizes):
    found = run.size_reading(small_sizes, 6, 320)
    for name, cell in run.price_cells(SLOPES).items():
        own, one = number_1(6, 320, cell), found["cells"][name]
        assert one["as_is"] == one["moved"] == {"captions": own["captions"], "tree": own["tree"]} and one["clean"] == 1000 - own["wide"] and one["readable"] == one["tries"] == 1000
        assert (one["yes_captions"], one["yes_tree"], one["fewer_than_ten_groups"], one["fewest_groups"]) == (own["yes_captions"], own["yes_tree"], own["short"], 7)
        assert one["links"] == pytest.approx([cell.first, cell.second]) and one["mean_lead"] == pytest.approx(cell.goal or true_lead(cell)) and one["tree_raised"] == cell.raised
        assert ("exaggeration" in one) == bool(cell.goal) and ("off_goal" in one) == (cell.goal is not None)
    for form in range(2):
        for key in ("d76", "d76_moved"):
            cell = found[key][form]
            own = lambda strength, goal: number_1(6, 320, run.price_cells(SLOPES)[run.name_of(form, strength, goal)])
            assert [part["clean"] for part in cell["no_lead"]] == [1000 - own(strength, 0)["wide"] for strength in range(3)]
            assert [part["found"] for part in cell["lead"]] == [own(strength, 0.05)["captions"] for strength in range(3)]
            assert [part["yes"] for part in (*cell["no_lead"], *cell["lead"])] == [own(strength, goal)["yes_captions"] for goal in (0, 0.05) for strength in range(3)]
            assert [part["link"] for part in cell["lead"]] == pytest.approx([run.with_lead(SLOPES, form, strength, 0.05, 0).first for strength in range(3)])


def test_question_1_reads_every_number_from_its_own_cell(small_sizes):
    found = run.question_1(small_sizes)
    cell = lambda form, strength, goal: run.price_cells(SLOPES)[run.name_of(form, strength, goal)]
    assert list(found["forms"]) == ["one cut", "nested list"] and list(found["sizes"]) == [f"{seeds} seeds, 10 types, {pairs} pairs" for seeds, pairs in SIZE_LIST]
    for form, one in enumerate(found["forms"].values()):
        assert (one["word"], one["N"]) == ("dearer than two one-cut trees", None)
        for strength, known in enumerate(("0%", "30%", "60%")):
            shares = one["same_knowledge"][known]["cells"]
            assert list(shares) == ["1 seeds, 10 types, 320 pairs", "1 seeds, 10 types, 560 pairs", "6 seeds, 10 types, 320 pairs", "6 seeds, 10 types, 560 pairs"]
            for seeds, pairs in ((1, 320), (1, 560), (6, 320), (6, 560)):
                where = f"{seeds} seeds, 10 types, {pairs} pairs"
                same, equal = (number_1(seeds, pairs, cell(form, strength, goal)) for goal in (0, None))
                mine = shares[where]
                assert (mine["captions"], mine["tree"]) == (equal["captions"], equal["tree"]) and mine["same_score"] == {"captions": same["captions"], "tree": same["tree"]}
                shuffle = one["matched_shuffle"][f"{where}, {known}"]
                assert (shuffle["yes_captions"], shuffle["yes_tree"], shuffle["same_knowledge"]) == (same["yes_captions"], same["yes_tree"], [equal["yes_captions"], equal["yes_tree"]])
                assert shuffle["word"] == run.fairness(same["yes_captions"], 1000) and mine["true_lead"] == pytest.approx(true_lead(cell(form, strength, None)))
                assert one["clean_with_the_same_knowledge"]["counts"][f"{seeds} seeds, 10 types"][pairs][strength] == 1000 - equal["wide"]
        assert one["coverage"]["word"] == "does not keep it at N" and set(one["coverage"]["six_counts"]) == {"1 seeds, 10 types, 560 pairs", "6 seeds, 10 types, 560 pairs"}
        assert one["coverage"]["printed_beside"]["6 seeds, 10 types, 320 pairs"] == d76.covered(run.size_reading(small_sizes, 6, 320)["d76"][form])
        assert one["coverage"]["printed_beside"][f"1 seeds, 10 types, {(320, 560)[form]} pairs"] == d76.covered(run.size_reading(small_sizes, 1, (320, 560)[form])["d76"][form])
        assert len(one["the interval leans"]) == (0, 12)[form], "the tree is named more often in the nested form only"
    assert not found["faults"] and not found["off_goal"]


def rows_of_table(table: str) -> list[list[str]]:
    return [[part.strip() for part in line.strip("|").split("|")] for line in table.splitlines()[2:]]


def test_the_printed_tables_have_the_captions_first(small_sizes):
    result = {"question_1": run.question_1(small_sizes)}
    own = lambda strength, goal: number_1(6, 320, run.price_cells(SLOPES)[run.name_of(1, strength, goal)])
    both = lambda strength, goal, first="captions", second="tree": f"{own(strength, goal)[first]}/{own(strength, goal)[second]}"
    where = "6 seeds, 10 types, 320 pairs"
    price, = (row for row in rows_of_table(run.price_table(result, 1)) if row[0] == where)
    assert price[-1] == ", ".join(both(strength, 0) for strength in range(3)) and price[1] == ", ".join(str(1000 - own(strength, 0)["wide"]) for strength in range(3))
    knowledge, = (row for row in rows_of_table(run.knowledge_table(result)) if row[:3] == ["nested list", "30%", where])
    assert knowledge[4:6] == [both(1, None), both(1, 0)]
    shuffle, = (row for row in rows_of_table(run.shuffle_table(result)) if row[:2] == ["nested list", f"{where}, 30%"])
    assert shuffle[3:] == ["1000", str(own(1, 0)["yes_captions"]), str(own(1, 0)["yes_tree"]), f"{own(1, None)['yes_captions']}, {own(1, None)['yes_tree']}"]


def test_the_shuffle_and_the_leans_are_read_at_the_price_too(small_sizes):
    found = {(seeds, 10): {pairs: run.size_reading(small_sizes, seeds, pairs) for own, pairs in SIZE_LIST if own == seeds} for seeds in (1, 6)}
    at_240 = ["1 seeds, 10 types, 240 pairs", "1 seeds, 10 types, 320 pairs", "1 seeds, 10 types, 560 pairs", "6 seeds, 10 types, 320 pairs", "6 seeds, 10 types, 560 pairs"]
    assert list(run.shuffle_reading(found, 1, 240)) == [f"{where}, {known}" for where in at_240 for known in ("0%", "30%", "60%")]
    assert len(run.leaning_cells(found, 1, 240)) == 15 and len(run.shuffle_reading(found, 1, None)) == 12


def test_a_size_is_also_counted_moved(small_sizes):
    keep(small_sizes, run.count_parts(1, 240), made_tries(run.price_cells(SLOPES), 1000, lambda cell: {"captions": 100, "tree": 0}, lambda cell: (cell.goal or 0) + 0.0015 * (1 + cell.form)))
    found = run.size_reading(small_sizes, 1, 240)
    for form in range(2):
        assert [part["found"] for part in found["d76"][form]["lead"]] == [100] * 3 and [part["found"] for part in found["d76_moved"][form]["lead"]] == [0] * 3


def test_more_tries_stand_beside_the_design_that_gave_the_price(small_sizes):
    found = run.more_tries(small_sizes, 1, 320, 1)
    own = lambda strength, goal: number_1(1, 320, run.price_cells(SLOPES)[run.name_of(1, strength, goal)])
    first = [*(1000 - own(strength, 0)["wide"] for strength in range(3)), *(own(strength, 0.05)["captions"] for strength in range(3))]
    assert found["first"] == first and found["further"] == [1996] * 3 + [7] * 3 and found["together"] == [a + b for a, b in zip(first, found["further"])]
    assert found["shares_95"][0] == run.d63.interval(found["together"][0], 3000)
    assert run.count_parts(1, 320, True) == [f"count 1 320 {block}" for block in range(4, 12)] and run.count_parts(1, 320) == [f"count 1 320 {block}" for block in range(4)]


def number_2(number: int, cell) -> dict:
    """Unlike counts for all cells of a pool: the captions in 5 to 380 of 2,000 tries."""
    order = [None, 0, 0.03, 0.05, 0.08, 0.12, -0.05]
    own = 40 * number + 3 * order.index(cell.goal) + cell.strength + 21 * (1 - cell.form) + 5
    return {"captions": own, "tree": 400 + own, "yes_captions": 800 + own, "yes_tree": 1200 + own, "short": own, "half": 0.02 + own * 1e-5}


@pytest.fixture
def pools(tmp_path):
    for number in range(9):
        keep(tmp_path, run.pool_plant_parts(number), {"scores": flat_planting(4000, STEEP)})
        keep(tmp_path, run.pool_count_parts(number), made_tries(run.pool_cells(number, STEEP), 2000, lambda cell: number_2(number, cell)))
    return tmp_path


def test_question_2_reads_every_number_from_its_own_cell(pools, monkeypatch):
    monkeypatch.setattr(run, "words_of", lambda cells, form, strength, leads=run.FINDABLE: {"leads": {f"{goal:.2f}": (cells[run.name_of(form, strength, goal)]["moved"]["captions"]) for goal in leads},
                                                                                            "same_score": cells[run.name_of(form, strength, 0)]["moved"]["captions"], "leans": False,
                                                                                            "same_knowledge": cells[run.name_of(form, strength, None)]["as_is"]["captions"]})
    found = run.question_2(pools)
    assert list(found["pools"]) == list(run.TESTS) and len(found["cells"]) == 9
    for number, (name, own) in enumerate(zip(run.TESTS, (2, 2, 2, 0, 2, 0))):
        count = lambda form, strength, goal, pool=number: number_2(pool, run.Cell(form, strength, goal, 0, 0, 0))["captions"]
        one = found["pools"][name]
        assert (one["strength"], one["word_at_0.05"], one["word_at_the_same_score"]) == ((0, 0.3, 0.6)[own], count(1, own, 0.05), count(1, own, 0))
        for strength, known in enumerate(("0%", "30%", "60%")):
            assert one["words_by_strength"][known] == {"leads": {f"{goal:.2f}": count(1, strength, goal) for goal in (0.03, 0.05, 0.08, 0.12)}, "same_score": count(1, strength, 0), "leans": False,
                                                       "same_knowledge": count(1, strength, None)}
        assert one["times_as_often"] == pytest.approx(count(1, own, 0.05) / count(1, own, 0))
        near = [0.03, 0.05, 0.05, 0.08, 0.03, 0.05][number]
        assert one["printed"]["cell"] == near and one["printed"]["middle_95_there"][1] == pytest.approx(0.02 + count(1, own, near) * 1e-5)
        assert one["printed"]["half_width"] == pytest.approx([0.0445, 0.091, 0.049, 0.0555, 0.0355, 0.052][number])
        lines = {"the one cut in place of the nested list": (0, number)} | {3: {"H29, pairs dealt evenly": (1, 6)}, 4: {"SimLingo's test pool, pairs dealt evenly": (1, 7)},
                                                                            5: {"UniAD, 4 and 4 pairs": (1, 8)}}.get(number, {})
        assert one["lines"] == {line: {"leads": {"0.05": count(form, own, 0.05, pool)}, "same_score": count(form, own, 0, pool), "leans": False, "same_knowledge": count(form, own, None, pool)}
                                for line, (form, pool) in lines.items()}
        assert one["lines_that_change_the_headline"] == list(lines)
        real = (20, 17, 32, 96, None, None)[number]
        assert one["real_drives"] == (real and {"captions": real, "tries": 200, "made_up": count(1, 0, None), "made_up_tries": 2000})
        assert one.get("d74_word_at_0.05") == ("misses it at least every second time" if number < 3 else None)
    cell = found["cells"]["H29"][run.name_of(1, 1, -0.05)]
    assert (cell["yes_captions"], cell["yes_tree"], cell["fewer_than_ten_groups"]) == (944, 1344, 144) and not found["faults"]


def test_the_printed_table_of_a_pool_has_the_captions_first(pools):
    cells = run.pool_counts(pools, 4)
    rows = {row[1]: row for row in rows_of_table(run.pool_table({"question_2": {"cells": {"pool": cells}}}))}
    own, row = number_2(4, run.Cell(1, 2, 0.05, 0, 0, 0)), rows[run.name_of(1, 2, 0.05)]
    assert row[2] == row[3] == f"{own['captions']}/{own['tree']}" and row[11] == f"{own['yes_captions']}/{own['yes_tree']} of 2000" and row[12] == str(own["short"])


def pool_with(cells_of_interest: dict, own: int) -> dict:
    """A pool's counted cells, 2,000 tries each: `cells_of_interest` maps (strength, goal) to (captions, tree), moved and as they are."""
    cells = {}
    for form in range(2):
        for strength in range(3):
            for goal in (None, *run.LEADS):
                usual = {None: (50, 50), 0: (50, 50), 0.03: (300, 0), 0.05: (900, 0), 0.08: (1300, 0), 0.12: (1900, 0), -0.05: (0, 900)}[goal]
                counts = cells_of_interest.get((form, strength, goal), cells_of_interest.get((strength, goal), usual))
                moved, as_is = counts if isinstance(counts[0], tuple) else (counts, counts)
                as_dict = lambda pair: {"captions": pair[0], "tree": pair[1]}
                cells[run.name_of(form, strength, goal)] = {"reachable": True, "tries": 2000, "moved": as_dict(moved), "as_is": as_dict(as_is), "half_width_middle_95": [0.03, 0.06]}
    return cells


def test_the_headline_and_the_marks_of_a_pool():
    read = lambda number, changed: run.pool_reading(number, pool_with(changed, run.STRENGTH[number]), {line: pool_with({}, 0) for line in run.LINES})
    usual = read(4, {})
    assert (usual["word_at_0.05"], usual["word_at_the_same_score"], usual["smallest_lead_found"]) == ("misses it at least every second time", "fair enough", 0.12)
    assert usual["marks"] == [] and usual["lines_that_change_the_headline"] == [] and usual["times_as_often"] == 18
    assert read(4, {(2, 0.12): (1500, 0)})["smallest_lead_found"] == "none up to 0.12" and read(4, {(2, 0.03): (1900, 0)})["smallest_lead_found"] == 0.03
    assert read(4, {(1, 0.05): (1900, 0)})["marks"] == ["hangs on what behaviour knows"] and read(4, {(1, 0.05): (1900, 0)})["word_at_0.05"] == usual["word_at_0.05"]
    assert read(4, {(2, 0): (80, 40)})["marks"] == ["the interval leans"] and read(4, {(1, 0): (80, 40)})["marks"] == []
    assert read(4, {(2, 0): ((80, 40), (60, 60))})["marks"] == ["the interval leans"], "read from the moved counts"
    assert read(1, {(0, None): (150, 0)})["marks"] == ["unlike the printed interval"], "0.091 lies above 0.06"
    wide = pool_with({}, 0)
    wide[run.name_of(1, 2, 0.03)]["half_width_middle_95"] = [0.036, 0.06]
    assert run.pool_reading(4, wide, {line: pool_with({}, 0) for line in run.LINES})["marks"] == ["unlike the printed interval"], "0.0355 lies below 0.036"
    h29 = read(3, {})
    assert h29["marks"] == ["false winners unlike the real drives'"] and h29["word_at_the_same_score"] == "not known, unlike the real drives"
    assert read(3, {(0, None): (400, 0)})["marks"] == [] and read(3, {(0, None): (400, 0)})["word_at_the_same_score"] == "fair enough"
    assert read(3, {(0, 0): (300, 0)})["word_at_the_same_score"] == "not fair", "only `fair enough` is taken away"
    line = read(4, {(0, 2, 0.05): (1900, 0)})
    assert line["lines_that_change_the_headline"] == ["the one cut in place of the nested list"]
    turned = run.pool_reading(5, pool_with({}, 0), {line: pool_with({(0, 0): (300, 0)}, 0) for line in run.LINES})
    assert turned["lines_that_change_the_headline"] == ["UniAD, 4 and 4 pairs"]


def test_words_come_from_the_moved_counts_and_the_others_can_only_take_them_away():
    words = lambda changed: run.words_of(pool_with(changed, 2), 1, 2)
    assert words({(2, 0.05): ((1900, 0), (900, 0))})["leads"]["0.05"] == "at the line" and words({(2, 0.05): ((1900, 0), (1800, 0))})["leads"]["0.05"] == "finds it"
    assert words({(2, 0): ((50, 50), (300, 0))})["same_score"] == "at the line" and words({(2, 0): ((50, 50), (40, 40))})["same_score"] == "fair enough"
    assert words({(2, None): ((0, 0), (300, 0))})["same_knowledge"] == {"word": "the form alone names the captions", "at_the_line": False, "captions": 300, "tree": 0}
    cells = pool_with({}, 2)
    cells[run.name_of(1, 2, 0.12)] = {"reachable": False}
    assert run.words_of(cells, 1, 2)["leads"]["0.12"] == "not reachable"


def test_how_many_times_as_often():
    assert run.times_as_often(pool_with({(2, 0): (9, 0)}, 2), 1, 2) == "few tries" and run.times_as_often(pool_with({(2, 0): ((10, 0), (5, 0))}, 2), 1, 2) == 90
    assert run.times_as_often(pool_with({(2, 0.05): ((900, 0), (700, 0))}, 2), 1, 2) == 18, "both counts are moved ones"


# ---------------------------------------------------------------- the counts of one cell

def test_moving_a_cell_sets_its_true_lead_to_the_goal():
    cells = {"lead": run.Cell(0, 0, 0.05, 6, 0.4, 0.0), "tree leads": run.Cell(0, 0, -0.05, 6, 0.0, 0.4), "equal links": run.Cell(0, 0, None, 3, 0.3, 0.3)}
    lead = np.linspace(0.02, 0.06, 1000)
    leads = np.stack([np.stack([lead, lead - 0.045, lead + 0.03], 1), np.stack([-lead, -lead - 0.03, -lead + 0.045], 1), np.stack([lead, lead - 0.045, lead + 0.03], 1)], 1)
    tries = {"leads": leads, "shares": np.ones((1000, 3, 2)), "readable": np.arange(1000) < 900, "groups": np.full((1000, 3), 10), "scores": np.zeros((1000, 3, 2))}
    tries["shares"][800:, 0, 0] = 0.05
    first, second, equal = (run.counted(tries, cells, name, flat_planting(4), 2) for name in cells)
    assert first["as_is"] == {"captions": int((lead > 0.045).sum()), "tree": 0} and first["moved"] == {"captions": int((lead + 0.01 > 0.045).sum()), "tree": 0}
    assert second["as_is"] == {"captions": 0, "tree": int((lead > 0.045).sum())} and second["moved"] == {"captions": 0, "tree": int((lead + 0.01 > 0.045).sum())}
    assert equal["as_is"] == equal["moved"] == first["as_is"] and "exaggeration" not in equal
    right = lead[lead + 0.01 > 0.045] + 0.01
    for one in (first, second):
        more = one["exaggeration"]
        assert (more["tries"], more["factor"], more["mean_excess"]) == (len(right), pytest.approx(right.mean() / 0.05), pytest.approx(right.mean() - 0.05))
        assert more["standard_error"] == pytest.approx(right.std(ddof=1) / len(right) ** 0.5 / 0.05)
    assert (first["middle_minus_lead"], first["half_width"], first["covered"]) == (pytest.approx(-0.0075), pytest.approx(0.0375), 1000) and first["off_goal"] and first["yes_captions"] == 100
    assert first["standard_errors_from_the_goal"] == pytest.approx(-0.01 / (lead.std() / 1000 ** 0.5)) and first["half_width_middle_95"] == pytest.approx([0.0375, 0.0375])
    assert first["spread"] == pytest.approx(lead.std())


def test_the_middle_95_percent_of_the_half_widths():
    half = np.linspace(0.01, 0.05, 1001)
    tries = {"leads": np.stack([np.zeros(1001), -half, half], 1)[:, None], "shares": np.ones((1001, 1, 2)), "readable": np.ones(1001, bool), "groups": np.full((1001, 1), 10), "scores": np.zeros((1001, 1, 2))}
    assert run.counted(tries, {"one": run.Cell(0, 0, None, 3, 0.0, 0.0)}, "one", flat_planting(4), 1)["half_width_middle_95"] == pytest.approx([0.011, 0.049])


def test_the_interval_is_held_against_the_true_lead_of_the_tries():
    lead = np.linspace(-0.02, 0.06, 1000)
    tries = {"leads": np.stack([lead, lead - 0.01, lead + 0.02], 1)[:, None], "shares": np.ones((1000, 1, 2)), "readable": np.ones(1000, bool), "groups": np.full((1000, 1), 10), "scores": np.zeros((1000, 1, 2))}
    found = run.counted(tries, {"one": run.Cell(0, 0, 0.0, 6, 0.0, 0.0)}, "one", flat_planting(4), 1)
    assert (found["interval_above_truth"], found["interval_below_truth"]) == (int((lead - 0.01 > 0.02).sum()), int((lead + 0.02 < 0.02).sum())) and found["interval_above_truth"] > found["interval_below_truth"]
    assert found["covered"] == 1000 - found["interval_above_truth"] - found["interval_below_truth"] and found["clean"] == int(((lead <= 0.01) & (lead >= -0.02)).sum())


def test_few_tries_have_no_exaggeration_and_a_lead_that_cannot_be_reached_has_no_count():
    lead = np.full(100, 0.05)
    assert run.exaggeration(0.05, lead, np.r_[np.ones(49), -np.ones(51)], lead) == {"tries": 49, "word": "few tries"}
    assert run.exaggeration(0.05, lead, np.r_[np.ones(50), -np.ones(50)], lead)["factor"] == pytest.approx(1)
    low, high = np.r_[np.full(60, 0.01), np.full(40, -0.2)], np.r_[np.full(60, 0.1), np.full(40, -0.1)]
    assert run.exaggeration(0.05, np.r_[lead[:60], np.full(40, -0.15)], low, high) == {"tries": 60, "factor": pytest.approx(1), "standard_error": pytest.approx(0), "mean_excess": pytest.approx(0)}, "a wrong row is left out"
    tries = made_tries({"one": run.Cell(1, 2, 0.12, 20, 1.0, 0.6)}, 100, lambda _: {"captions": 3, "tree": 0})
    assert run.counted(tries, {"one": run.Cell(1, 2, 0.12, 20, 1.0, 0.6, False, False)}, "one", flat_planting(4), 2) == {"links": [1.0, 0.6], "tree_raised": False, "reachable": False, "tries": 100}


def test_d76s_counts_are_moved_and_an_unreachable_lead_is_not_found():
    cells = {name: cell._replace(reachable=cell.strength > 0 or cell.goal != 0.05) for name, cell in run.price_cells(SLOPES).items()}
    tries = made_tries(cells, 1000, lambda _: {"captions": 0, "tree": 0}, lambda cell: (cell.goal or 0) + 0.01 + 0.001 * cell.strength + 0.002 * cell.form)
    ends = tries["leads"][:, :, 0] + np.linspace(-0.015, 0.015, 1000)[:, None]
    tries["leads"][:, :, 1], tries["leads"][:, :, 2] = ends - 0.02, ends + 0.02
    order = list(cells)
    tries["scores"][:] = np.arange(2 * len(cells)).reshape(-1, 2) ** 2 / 1e4
    for form in range(2):
        same = [tries["scores"][0, order.index(run.name_of(form, strength, 0))].mean() for strength in range(3)]
        assert run.as_d76(tries, cells, form)["none_alone"] == pytest.approx(same[0]) and run.as_d76(tries, cells, form)["lift"] == pytest.approx([one - same[0] for one in same])
        off, end = 0.01 + 0.001 * np.arange(3) + 0.002 * form, ends[:, 0] - tries["leads"][:, 0, 0] + np.where(np.arange(1000) % 2, 0.001, -0.001)
        for moved in (False, True):
            found, more = run.as_d76(tries, cells, form, moved), np.zeros(3) if moved else off
            clean = [int((np.abs(end + one) + 0.02 <= 0.03 + 1e-12).sum()) for one in more]
            assert [part["clean"] for part in found["no_lead"]] == clean
            assert moved or [run.counted(tries, cells, run.name_of(form, strength, 0), flat_planting(4), 1)["clean"] for strength in range(3)] == clean, "as they are"
            assert [part["found"] for part in found["lead"]] == [0, *(int((0.05 + end + one - 0.02 > 0).sum()) for one in more[1:])]


def test_the_limits_of_off_goal():
    for question, limit in ((1, 0.002), (2, 0.005)):
        for off, marked in ((limit * 0.99, False), (limit * 1.01, True), (-limit * 1.01, True)):
            tries = made_tries({"one": run.Cell(0, 0, 0.05, 12, 0.4, 0.0)}, 100, lambda _: {"captions": 0, "tree": 0}, lambda cell: 0.05 + off)
            assert run.counted(tries, {"one": run.Cell(0, 0, 0.05, 12, 0.4, 0.0)}, "one", flat_planting(4), question)["off_goal"] == marked


def test_the_planting_pools_add_their_error():
    scores = flat_planting(100) + stream(5).normal(scale=0.01, size=(100, 3, 1))
    cell = run.Cell(1, 1, 0.0, 10, 0.25, 0.3)
    assert run.planting_error(scores, cell) == pytest.approx((scores[:, 0, 0] - scores[:, 2, 0]).std(ddof=1) / 10)
    slanted = flat_planting(100) * stream(6).random((100, 1, 1))
    at = lambda curve, link: slanted[:, curve, 0] + link * (slanted[:, curve, 10] - slanted[:, curve, 0])
    assert run.planting_error(slanted, cell) == pytest.approx((at(0, 0.25) - at(2, 0.3)).std(ddof=1) / 10)
    tries = made_tries({"one": cell}, 400, lambda _: {"captions": 0, "tree": 0}, lambda _: 0.003)
    spread, more = tries["leads"][:, 0, 0].std() / 20, run.planting_error(scores, cell)
    assert run.counted(tries, {"one": cell}, "one", scores, 1)["standard_errors_from_the_goal"] == pytest.approx(0.003 / (spread ** 2 + more ** 2) ** 0.5) and more > spread


def test_a_same_score_cell_far_from_0_is_a_fault():
    cell = lambda off, reachable=True: {"reachable": reachable, "standard_errors_from_the_goal": off}
    cells = {"one cut, 0%, same score": cell(4.1), "one cut, 30%, same score": cell(-4.1), "one cut, 60%, same score": cell(3.9), "one cut, 0%, lead +0.05": cell(9.0), "nested list, 0%, same score": cell(0, False)}
    assert run.faults_of("here", cells) == ["here: one cut, 0%, same score", "here: one cut, 30%, same score", "here: nested list, 0%, same score"]


# ---------------------------------------------------------------- the words at their limits

def test_fair_enough_in_between_and_not_fair():
    assert [run.fairness(count, 1000) for count in (81, 82, 119, 120)] == ["fair enough", "in between", "in between", "not fair"]
    assert [run.fairness(count, 2000, 0.05) for count in (80, 81, 120, 121)] == ["fair enough", "in between", "in between", "not fair"]
    both = lambda a, b: run.fairness_of_both({"captions": a, "tree": b}, 2000)
    assert both(60, 60) == "fair enough" and both(180, 0) == "not fair", "9% for the captions alone is too much although 10% are allowed for both"
    assert both(0, 180) == "in between" and both(100, 60) == "in between" and both(60, 300) == "not fair"


@pytest.mark.parametrize("a, b, word", [(60, 10, "the form alone names the captions"), (10, 60, "the form alone names the tree"), (60, 50, "named too often, no side"), (35, 0, "not shown to be named too often"),
                                        (36, 0, "the form alone names the captions"), (0, 0, "not shown to be named too often"), (32, 32, "not shown to be named too often"), (33, 33, "named too often, no side")])
def test_the_words_of_the_same_knowledge(a, b, word):
    assert run.knowledge_word(a, b, 1000) == word


def test_a_word_of_the_same_knowledge_is_at_the_line_if_a_count_moved_by_its_root_changes_it():
    assert run.knowledge_at_the_line(36, 0, 1000) and not run.knowledge_at_the_line(60, 0, 1000) and run.knowledge_at_the_line(33, 0, 1000) and not run.knowledge_at_the_line(10, 10, 1000)
    assert run.knowledge_at_the_line(60, 38, 1000) and run.knowledge_at_the_line(38, 60, 1000) and run.knowledge_at_the_line(0, 36, 1000)
    assert not any(run.knowledge_at_the_line(*pair, 1000) for pair in ((990, 0), (0, 990), (979, 0), (12, 985))), "no more than 1,000 of 1,000 tries"
    assert run.knowledge({"as_is": {"captions": 60, "tree": 10}, "moved": {"captions": 0, "tree": 0}, "tries": 1000})["word"] == "the form alone names the captions"


def test_the_interval_leans():
    assert not run.leans({"captions": 0, "tree": 0}) and not run.leans({"captions": 5, "tree": 0}) and run.leans({"captions": 6, "tree": 0}) and run.leans({"captions": 0, "tree": 6})
    assert not run.leans({"captions": 60, "tree": 41}) and run.leans({"captions": 61, "tree": 40})
    cell = lambda as_is, moved: {"as_is": {"captions": as_is, "tree": 40}, "moved": {"captions": moved, "tree": 40}}
    sizes = {(1, 10): {320: {"cells": {run.name_of(1, strength, 0): cell(*((90, 40) if strength == 1 else (40, 90))) for strength in range(3)}}}}
    assert run.leaning_cells(sizes, 1, None) == ["1 seeds, 10 types, 320 pairs, 30%"], "question 1 reads the counts as they are"


@pytest.mark.parametrize("count, word", [(1636, "finds it"), (1635, "at the line"), (1565, "at the line"), (1564, "in between"), (1045, "in between"), (1044, "at the line"), (956, "at the line"),
                                         (955, "misses it at least every second time")])
def test_the_words_of_a_true_lead(count, word):
    assert run.finding_word(count, 2000) == word


def test_unlike_the_winners_on_real_drives():
    assert run.unlike_the_real_winners(200, 2000, 96) and not run.unlike_the_real_winners(330, 2000, 96), "48% is less than three times 16.5%"
    assert not run.unlike_the_real_winners(200, 2000, 20) and run.unlike_the_real_winners(700, 2000, 20) and not run.unlike_the_real_winners(290, 2000, 20)
    assert run.unlike_the_real_winners(0, 2000, 20) and not run.unlike_the_real_winners(0, 2000, None) and not run.unlike_the_real_winners(0, 2000, 1), "the intervals overlap"
    assert [run.false_winners_on_real_drives(number) for number in range(6)] == [20, 17, 32, 96, None, None]


# ---------------------------------------------------------------- the price

def price_cell(clean, found=(900, 900, 900), covered: int = 940) -> dict:
    return {"no_lead": [{"clean": n, "looser": 900, "yardstick": 900, "covered": covered, "yes": 50} for n in clean], "readable": 1000,
            "lead": [{"found": n, "found_at_goal": 900, "yardstick": 900, "covered": covered, "yes": 900} for n in found]}


good, bad = (900, 900, 900), (900, 900, 700)
table_of = lambda one_seed, six_seeds: {(1, 10): dict(zip((240, 320, 400, 560, 800), map(price_cell, one_seed))), (6, 10): dict(zip((200, 320, 400, 560, 800), map(price_cell, six_seeds)))}


@pytest.mark.parametrize("pairs, word", [(240, "cheaper than two caption rows"), (320, "between the two forms"), (400, "between the two forms"), (560, "between the two forms"),
                                         (800, "dearer than two one-cut trees"), (None, "dearer than two one-cut trees")])
def test_the_words_of_the_price(pairs, word):
    assert run.price_word(pairs) == word


def test_the_price_is_the_smallest_size_of_the_better_design_that_stays_good():
    counts = run.deciding_counts(table_of([bad, good, bad, good, good], [bad, bad, bad, bad, good]))
    assert run.smallest_size(counts) == 560 and counts[1, 10][320] == [900] * 6 and run.smallest_size({(1, 10): {320: [900, 799]}}) is None
    table = table_of([bad] * 5, [bad] * 3 + [good] * 2)
    assert run.designs_of(table) == [(6, 10)] and run.sizes_for_more_tries(table) == [(6, 400), (6, 560)]
    both = table_of([bad] * 3 + [good] * 2, [bad] * 3 + [good] * 2)
    assert run.designs_of(both) == [(1, 10), (6, 10)] and run.sizes_for_more_tries(both) == [(1, 400), (1, 560), (6, 400), (6, 560)]
    none = table_of([bad] * 5, [bad] * 4 + [(900, 900, 750)])
    assert run.designs_of(none) == [(6, 10)] and run.sizes_for_more_tries(none) == [(6, 560), (6, 800)]
    lead = {(1, 10): {320: price_cell(good, (799, 900, 900)), 560: price_cell(good)}}
    assert run.smallest_size(run.deciding_counts(lead)) == 560


def test_a_price_at_the_line():
    line = lambda one_seed, six_seeds: run.price_on_the_line(run.deciding_counts(table_of(one_seed, six_seeds)))
    assert line([bad, bad, bad, (900, 900, 824), good], [bad] * 5) and not line([bad, bad, bad, (900, 900, 825), good], [bad] * 5), "560 would become 800"
    assert not line([bad, bad, bad, (900, 900, 810), good], [bad, bad, bad, good, good]), "the other design keeps the word"
    assert line([(900, 900, 775), good, good, good, good], [bad] * 5) and not line([(900, 900, 774), good, good, good, good], [bad] * 5), "320 would become 240"
    assert line([(900, 780, 790), good, good, good, good], [bad] * 5) and not line([(900, 700, 790), good, good, good, good], [bad] * 5)
    assert not line([bad, bad, (900, 900, 790), good, good], [bad] * 5), "560 would become 400, the same word"
    assert line([bad, bad, bad, (900, 900, 790), good], [bad] * 5) and not line([bad] * 4 + [(900, 900, 790)], [bad] * 5), "800 is dearer too"


def test_does_the_interval_keep_its_promise():
    table = lambda covered: {(1, 10): {320: price_cell(good, covered=940), 560: price_cell(good, covered=covered)}, (6, 10): {320: price_cell(bad, covered=100), 560: price_cell(bad, covered=100)}}
    covers = lambda covered: (run.coverage_reading(table(covered), 560)["word"], run.coverage_reading(table(covered), 560)["at_the_line"])
    assert [covers(n) for n in (946, 945, 930, 929, 914, 913)] == [("keeps its promise at N", False), ("keeps its promise at N", True), ("keeps its promise at N", True), ("does not keep it at N", True),
                                                                   ("does not keep it at N", True), ("does not keep it at N", False)]
    assert run.coverage_reading(table(940), None)["lowest"] == 100, "without an N both designs are read at the largest size"
    one_seed, six_seeds = (dict.fromkeys(run.SIZES[seeds]) for seeds in (1, 6))
    assert [run.read_sizes(one_seed, pairs) for pairs in (None, 400, 560, 240)] == [[320, 560, 1200], [320, 400, 560], [320, 560], [240, 320, 560]] and run.read_sizes(six_seeds, 240) == [320, 560]


def test_the_word_of_the_price_and_its_marks(monkeypatch):
    for name in ("shuffle_reading", "knowledge_reading", "clean_with_the_same_knowledge", "leaning_cells", "more_tries"):
        monkeypatch.setattr(run, name, lambda *_: {})
    cells = lambda clean: {"d76": [price_cell(bad), price_cell(clean)], "d76_moved": [price_cell(bad), price_cell(clean)]}
    found = {(1, 10): {pairs: cells(good if pairs >= 400 else bad) for pairs in (320, 400, 560)}, (6, 10): {pairs: cells(bad) for pairs in (320, 400, 560)}}
    one_cut, nested = (run.price(None, found, form) for form in range(2))
    assert (one_cut["word"], one_cut["N"], one_cut["at_the_line"]) == ("dearer than two one-cut trees", None, False)
    assert (nested["word"], nested["N"], nested["N_moved"], nested["designs_of_N"], nested["at_the_line"]) == ("between the two forms", 400, 400, ["1 seeds, 10 types"], False)
    assert nested["readings"]["N"] == 400 and nested["readings"]["by_design"]["6 seeds, 10 types"]["N"] is None
    found[1, 10][560]["d76_moved"][1] = price_cell(bad)
    assert run.price(None, found, 1)["at_the_line"] and run.price(None, found, 1)["N_moved"] is None
    found[1, 10][560]["d76_moved"][1], found[1, 10][400]["d76_moved"][1] = price_cell(good), price_cell(bad)
    assert not run.price(None, found, 1)["at_the_line"] and run.price(None, found, 1)["N_moved"] == 560, "another N and the same word"
    for key in ("d76", "d76_moved"):
        found[1, 10][400][key][1], found[1, 10][560][key][1] = price_cell(bad), price_cell((900, 900, 810))
    assert run.price(None, found, 1)["at_the_line"] and run.price(None, found, 1)["N_moved"] == 560, "one count of 810 keeps it from being dearer"


def test_one_word_for_the_same_knowledge_only_if_the_four_cells_share_it():
    cell = lambda a, b: {"as_is": {"captions": a, "tree": b}, "tries": 1000, "mean_lead": 0.01}
    size = lambda *pair: {"cells": {run.name_of(form, strength, goal): cell(*(pair if goal is None and strength == 2 else (0, 0))) for form in range(2) for strength in range(3) for goal in (None, 0)}}
    found = {design: {pairs: size(100, 0) for pairs in (320, 560)} for design in ((1, 10), (6, 10))}
    read = run.knowledge_reading(found, 1)
    assert [read[known]["word"] for known in ("0%", "30%", "60%")] == ["not shown to be named too often"] * 2 + ["the form alone names the captions"]
    found[6, 10][560] = size(10, 0)
    assert run.knowledge_reading(found, 0)["60%"]["word"] == "depends on the size or the seeds"


# ---------------------------------------------------------------- the marks from D74 and the paper

def test_d74s_way_is_held_against_d74s_printed_list(tmp_path):
    real = [run.d74_counts(label) for label in d77.LABELS]
    assert [round(one["spread"], 4) for one in real] == [0.0131, 0.0194, 0.0166] and [round(one["half_width"], 4) for one in real] == [0.0381, 0.0580, 0.0446]
    assert [round(one["mean_lead"], 4) for one in real] == [0.0177, 0.0259, 0.0154] and [one["captions"] for one in real] == [139, 252, 99]
    assert [list(one["finds"].values()) for one in real] == [[290, 946, 740], [205, 692, 538], [192, 681, 564]]

    def made(scale, half_scale, named) -> dict:
        for shape, one in enumerate(real):
            leads = stream(7, shape).normal(size=(200, 100)) + 9 * stream(8, shape).normal(size=(200, 1))
            leads *= scale[shape] * one["spread"] / d77.root_mean(leads.var(1, ddof=1))
            half, ends = half_scale * one["half_width"], np.zeros((200, 5, 2))
            ends[..., 0], ends[..., 1] = -half, half
            ends.reshape(-1, 2)[:named[shape]] = 0.001, 0.001 + 2 * half
            keep(tmp_path, [f"way {shape}"], {"leads": leads, "ends": ends})
        return run.way_reading(tmp_path)

    found = made((1.1, 0.95, 1.25), 1.0, (139, 252, 99))
    assert found["unlike"] == [] and found["made_up_over_real"]["spread"] == pytest.approx([1.1, 0.95, 1.25]) and found["captions_named_in_1000"] == [139, 252, 99] and found["captions_named_over_d74s"] == 1
    assert made((1, 1, 1.31), 1.0, (139, 252, 99))["unlike"] == ["spread"] and made((1.2, 1.2, 1.2), 0.8, (139, 252, 99))["unlike"] == ["spread", "half_width"]
    assert made((1, 1, 1), 1.0, (100, 100, 44))["unlike"] == ["captions named"] and made((1, 1, 1), 1.0, (400, 400, 181))["unlike"] == ["captions named"] and not made((1, 1, 1), 1, (400, 400, 180))["unlike"]


def test_the_stored_lifts_are_the_plans(tmp_path):
    for shape in range(3):
        keep(tmp_path, [f"lift {shape}"], {"lifts": np.tile([[0.01 * shape, 0.5]], (4, 1))})
    found = run.lift_reading(tmp_path)
    assert [round(one["stored"]["one cut"], 4) for one in found.values()] == [0.0665, 0.0602, 0.0759] and [round(one["stored"]["nested list"], 4) for one in found.values()] == [0.0474, 0.0415, 0.0571]
    assert found["P2"]["made_up"] == {"one cut": pytest.approx(0.02), "nested list": 0.5}


# ---------------------------------------------------------------- the checks, parts, files and the gate

def test_the_checks_can_fail(monkeypatch):
    assert run.same_numbers({"a": [1, 0.5], "b": 3}, {"a": [1, 0.5 + 1e-13]}) and not run.same_numbers({"a": [1, 0.5]}, {"a": [1, 0.5 + 1e-11]}) and not run.same_numbers({"a": [2]}, {"a": [1]})
    assert not run.same_numbers({"a": [1, 2]}, {"a": [1]})
    assert run.standard_errors_apart(500, 500) == 0 and run.standard_errors_apart(1000, 1000) == 0 and run.standard_errors_apart(500, 600) == pytest.approx(100 / (2000 * 0.55 * 0.45) ** 0.5)
    cell = {"no_lead": [{"clean": n, "covered": 10 + n, "yes": 20 + n} for n in range(3)], "lead": [{"covered": 30 + n, "found_at_goal": 40 + n, "found": 99} for n in range(3)]}
    assert run.compared_counts(cell) == [0, 1, 2, 10, 11, 12, 20, 21, 22, 30, 31, 32, 40, 41, 42]
    monkeypatch.setitem(run.PRINTED_TOTALS, 8, (2, 8, 836, 6))
    monkeypatch.setattr(run, "PRINTED_TOTALS", {8: run.PRINTED_TOTALS[8]})
    assert not run.line_e()["holds"]
    monkeypatch.setattr(run, "PRINTED_TOTALS", {8: (2, 8, 837, 6)})
    monkeypatch.setattr(run, "DRIVES_A_PAIR", {8: 1.05 * 27 / 8})
    assert not run.line_e()["holds"], "too few failing drives of a pair"


def test_line_a_wants_every_stored_number(monkeypatch):
    stored = {form: json.loads(json.dumps(run.stored_d77()["price"]["cells"][form][run.OLD_CELL])) for form in d77.FORMS}
    monkeypatch.setattr(d77, "price_try", lambda *_: {"nothing": 0})
    monkeypatch.setattr(d77, "price_counts", lambda tries, form, links: stored[d77.FORMS[form]])
    assert run.line_a()["holds"]
    stored[d77.FORMS[1]]["no_lead"][2]["covered"] += 1
    assert not run.line_a()["holds"], "a count that is not among the six clean ones"


@pytest.mark.parametrize("apart, holds", [(4, True), (4.01, False)])
def test_line_b_allows_four_standard_errors(monkeypatch, apart, holds):
    monkeypatch.setattr(run, "TRIES", 2)
    monkeypatch.setattr(d76, "ENOUGH", 2)
    monkeypatch.setattr(run, "planting_pools", lambda pairs: 2)
    monkeypatch.setattr(run, "standard_errors_apart", lambda mine, old: apart)
    assert run.line_b()["holds"] is holds


def test_line_c_fails_with_other_joins(monkeypatch):
    assert run.line_c()["holds"]
    right = run.cuts_by_sizes()
    monkeypatch.setattr(run, "cuts_by_sizes", lambda: {sizes: cuts[:-1] for sizes, cuts in right.items()})
    assert not run.line_c()["holds"]


def test_line_d_fails_at_a_small_gap(monkeypatch):
    reader = run.d67.read.lead
    monkeypatch.setattr(run.d67.read, "lead", lambda *given: (found := reader(*given)) | {"delta": found["delta"] + 1e-9})
    assert not run.line_d()["holds"]


def test_the_streams_of_all_parts_are_apart():
    roots = [tuple(root) for root in (*run.QUESTION_1, *run.QUESTION_2)]
    assert roots == [(78, n) for n in range(1, 9)]


def test_the_parts():
    first, second = run.stages()
    sizes = [(seeds, pairs) for seeds, all_ in run.SIZES.items() for pairs in all_]
    assert run.SIZES == {1: (80, 120, 160, 200, 240, 320, 400, 560, 800, 1200), 6: (80, 160, 200, 320, 400, 560, 800, 1200)}
    assert len(first) == 6 + sum(8 if pairs <= 400 else 4 for _, pairs in sizes) + 9 * 20 and len(second) == 18 * 4 + 9 * 8 and len(set(first + second)) == len(first + second)
    assert {part.split()[0] for part in first + second} == set(d77.MAKERS) and d77.program_sha() == run.program_sha()
    assert [run.planting_pools(pairs) for pairs in (80, 400, 560, 1200)] == [1600, 1600, 800, 800]
    assert list(run.block_of(250, 4))[::249] == [1000, 1249]


def test_each_part_is_made_where_its_name_says(monkeypatch):
    calls = []
    monkeypatch.setattr(run, "one_try", lambda place, cells, attempt: calls.append((place.where, cells, attempt)) or {})
    monkeypatch.setattr(run, "one_planting", lambda place, number: calls.append((place.where, number)) or {})
    monkeypatch.setattr(run, "price_cells_of", lambda folder, seeds, pairs: ("links of", seeds, pairs))
    monkeypatch.setattr(run, "pool_cells_of", lambda folder, number: ("links of", number))
    monkeypatch.setattr(run, "kept_pool", lambda shape, number: calls.append((shape, number)))
    monkeypatch.setattr(run, "lift_pool", lambda shape, number: calls.append((shape, number)))
    for part, size, first, last in (("count 6 320 5", 250, ((6, 10, 320), ("links of", 6, 320), 1250), ((6, 10, 320), ("links of", 6, 320), 1499)), ("plant 6 80 1", 200, ((6, 10, 80), 200), ((6, 10, 80), 399)),
                                    ("poolcount 7 2", 250, ((7,), ("links of", 7), 500), ((7,), ("links of", 7), 749)), ("poolplant 3 0", 200, ((3,), 0), ((3,), 199)), ("way 2", 200, (2, 0), (2, 199)),
                                    ("lift 1", 200, (1, 0), (1, 199))):
        calls.clear()
        kind, *numbers = part.split()
        d77.MAKERS[kind](None, *map(int, numbers))
        assert (len(calls), calls[0], calls[-1]) == (size, first, last)


def test_links_are_read_from_their_own_planting_pools(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "planting_pools", lambda pairs: 200)
    keep(tmp_path, run.plant_parts(1, 320), {"scores": flat_planting(200) * np.r_[np.full(100, 0.5), np.full(100, 1.5)][:, None, None]})
    keep(tmp_path, run.pool_plant_parts(4), {"scores": flat_planting(4000)})
    for found, wanted in ((run.price_cells_of(tmp_path, 1, 320), run.price_cells(SLOPES)), (run.pool_cells_of(tmp_path, 4), run.pool_cells(4, SLOPES))):
        assert list(found) == list(wanted) and all((cell.first, cell.second) == pytest.approx((wanted[name].first, wanted[name].second)) for name, cell in found.items())


def test_no_part_runs_without_the_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(d77, "run_part", lambda *_: pytest.fail("a part ran without the checks"))
    for part in ("work", "write"):
        with pytest.raises(SystemExit, match="have not all held"):
            run.main(part, str(tmp_path))
    for letter in "abcde":
        (tmp_path / f"check-{letter}.json").write_text(json.dumps({"program": run.program_sha(), "holds": True}))
    with pytest.raises(SystemExit, match="450 parts are missing"):
        run.main("write", str(tmp_path))
    (tmp_path / "check-d.json").write_text(json.dumps({"program": "another", "holds": True}))
    with pytest.raises(SystemExit, match="have not all held"):
        run.main("work", str(tmp_path))
    with pytest.raises(SystemExit, match="outside the repository"):
        run.main("check", str(REPO / "results"))


def test_a_small_run_from_parts_to_words(tmp_path, monkeypatch, capsys):
    """Every kind of part with a few pools and tries, then results.json. It looks at names and at no number."""
    for name, value in {"SIZES": {1: (320, 560), 6: (320, 560)}, "TRIES": 4, "EXTRA_TRIES": 2, "POOL_TRIES": 2, "BLOCK": 2, "POOL_PLANTING": 2, "PLANT_BLOCK": 2, "RESULTS": tmp_path / "results.json"}.items():
        monkeypatch.setattr(run, name, value)
    monkeypatch.setattr(run, "planting_pools", lambda pairs: 2)
    monkeypatch.setattr(run, "one_planting", lambda place, number: {"scores": STEEP})
    monkeypatch.setattr(d77, "POOLS", 2)
    monkeypatch.setattr(d76, "ENOUGH", 2)
    for letter in "abcde":
        (tmp_path / f"check-{letter}.json").write_text(json.dumps({"program": run.program_sha(), "holds": True}))
    monkeypatch.setattr(run.time, "sleep", lambda _: pytest.fail("nobody else makes the parts here"))
    run_stages = d77.run_stages
    monkeypatch.setattr(d77, "run_stages", lambda folder, half, stages: [run_stages(folder, half, [stage]) for stage in stages for half in range(2)])
    run.main("work", str(tmp_path), "0")
    run.main("write", str(tmp_path))
    result = json.loads((tmp_path / "results.json").read_text())
    assert set(result["question_1"]["forms"]) == {"one cut", "nested list"} and set(result["question_2"]["pools"]) == set(run.TESTS) and set(result["d74s_way"]["made_up_over_real"]) == {"spread", "half_width"}
    assert result["question_1"]["forms"]["nested list"]["more_tries"] and "Names captions/tree" in capsys.readouterr().out
    run.main("read")


def test_only_the_manifest_and_stored_totals_are_opened():
    watch = """
import runpy, sys
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event == "open" else None)
found = runpy.run_path(sys.argv[1], run_name="watched")
curves = found["np"].linspace([0.05] * 3, [0.17] * 3, 11).T
for number in (0, 5):
    found["one_try"](found["pool_place"](number)._replace(roots=tuple([7813, n] for n in range(4))), found["pool_cells"](number, curves), 0)
found["d74_counts"]("P5"), found["stored_lists"]("P5"), found["false_winners_on_real_drives"](3)
print(*sorted(path for path in opened if path.startswith(sys.argv[2]) and not path.endswith((".py", ".pyc")) and ".pyc." not in path), sep="\\n")
"""
    out = subprocess.run([sys.executable, "-c", watch, str(RUN), str(REPO)], capture_output=True, text=True, check=True, cwd=REPO)
    stored = ("d64-object-words", "d72-one-grouping-rule", "d74-false-winners-equal-lists", "d76-price-of-a-clean-answer", "d77-scatter-of-leads")
    assert out.stdout.split() == [str(REPO / path) for path in ("configs/rollout/f2d-test-simlingo.manifest.json", *(f"results/h21/{name}/results.json" for name in stored))]
