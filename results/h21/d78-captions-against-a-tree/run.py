"""D78 (post hoc): what does a clean answer cost if captions meet a tree, and what could tests of the study's own sizes have found? On made-up pools and stored
totals only.

Protocol docs/research/experiments/d78-captions-against-a-tree/protocol.md (aa314dbe, repaired in f014474e), committed before this file. Pools, texts, lists and
D74's way of counting are D77's, the scorer, the interval, the matched shuffle and the counts of a clean answer are D76's, all imported. New here: the nested
list, links for two rows of unlike form, and the words. The data files opened are the test pools' route manifest and stored totals of D64, D67, D69, D72, D74,
D76 and D77.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d78-captions-against-a-tree
    python $D/run.py check FOLDER abcde    # the lines that must hold first. They can be split over two processes
    python $D/run.py forecast FOLDER       # minutes on one process, from a few tries with test numbers
    python $D/run.py work FOLDER 0         # the counts, half of the parts. The other half with 1, side by side
    python $D/run.py write FOLDER          # results.json and the tables

FOLDER lies outside the repository and holds one file a part. A part prints that it is done and no count.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
spec = importlib.util.spec_from_file_location("d78_d77_run", HERE.parent / "d77-scatter-of-leads/run.py")
d77 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d77
spec.loader.exec_module(d77)
d76, d69, d67, d63 = d77.d76, d77.d69, d77.d67, d77.d63
gathered, part_name, file_of, stored_file = d77.gathered, d77.part_name, d77.file_of, d77.stored_file

KNOWN, LINKS, OWN, GOAL, ALL = d76.KNOWN, d76.LINKS, d76.OWN_PAIR, d76.GOAL, d77.ALL
LISTINGS = ONE_CUT, NESTED = ("one cut", "nested list")
SIZES = {1: (80, 120, 160, 200, 240, 320, 400, 560, 800, 1200), 6: (80, 160, 200, 320, 400, 560, 800, 1200)}  # traffic seeds: failing pairs, with ten types
TRIES, EXTRA_TRIES, POOL_TRIES, BLOCK, PLANTING, PLANTING_FROM_560, POOL_PLANTING, PLANT_BLOCK = 1000, 2000, 2000, 250, 1600, 800, 4000, 200
QUESTION_1, QUESTION_2 = ([78, 1], [78, 2], [78, 3], [78, 4]), ([78, 5], [78, 6], [78, 7], [78, 8])  # pools, rows, planting pools, their rows

# The groups of the one cut that are joined in each cut of the printed list, by their number from the largest wanted size to the smallest.
JOINS = dict(zip(d77.LABELS, ("0123678 459 / 45 9 / 0136 2 78 / 7 8 / 0", "012357 4689 / 468 9 / 0135 2 7 / 4 68 / 015",
                              "01234579 68 / 0134579 2 / 013457 6 8 9 / 03 1457")))

TESTS = ("H28, all five seeds", "H28, seeds 27 to 29", "H28, seeds 30 and 31", "H29", "SimLingo's test pool", "UniAD")
LINES = {6: ("H29, pairs dealt evenly", 3), 7: ("SimLingo's test pool, pairs dealt evenly", 4), 8: ("UniAD, 4 and 4 pairs", 5)}  # a turn-round line and its pool
STRENGTH = (2, 2, 2, 0, 2, 0)  # the strength at which a pool's word is read, as its place in KNOWN
LEADS = (0, 0.03, 0.05, 0.08, 0.12, -0.05)
PAPER_SHAPES = {3: "H29's shape", 4: "SimLingo's test pool", 5: "UniAD's size", 6: "H29's shape", 7: "SimLingo's test pool", 8: "UniAD's size"}
PUBLIC_TOTALS = {4: {"rate": 1.107}, 5: {"per_type": (5, 5), "rate": 0.434}, 6: {"per_type": (4, 3, 3, 3, 3)}, 7: {"per_type": (5, 5, 5, 5, 4, 4, 4), "rate": 1.107},
                 8: {"pairs": 8, "per_type": (4, 4), "rate": 0.764}}


@lru_cache(1)
def stored_d77() -> dict:
    return stored_file("d77-scatter-of-leads")


# ---------------------------------------------------------------- the nested list

@lru_cache(1)
def cuts_by_sizes() -> dict[tuple, list[list[tuple[int, ...]]]]:
    """The joins of each stored one-cut list, found by its sizes."""
    return {d77.stored()[label]["tree"]: [[tuple(map(int, joined)) for joined in cut.split()] for cut in text.split("/")] for label, text in JOINS.items()}


def nested_groups(groups: np.ndarray, cuts: list) -> list[np.ndarray]:
    """The drives of every listed group: cut by cut, larger ones first, equal ones by their first drive. Empty and listed ones are left out."""
    found, seen = [], set()
    for cut in cuts:
        joined = [np.flatnonzero(np.isin(groups, numbers)) for numbers in cut]
        for drives in sorted((one for one in joined if len(one)), key=lambda one: (-len(one), one[0])):
            if drives.tobytes() not in seen:
                seen.add(drives.tobytes())
                found.append(drives)
    return found


def listings(pool: d77.Pool, rng, names: np.ndarray, making: d77.Making, turn: int) -> list[list]:
    """The second row of a comparison, once for each way to list it: a tree as one cut and nested, from one draw. Captions have one way."""
    if not making.tree:
        return [d77.row_lists(rng, names, making, turn)]
    sizes = making.sizes[turn % len(making.sizes)]
    groups, ids = d77.tree_grouping(rng, names, sizes), drive_names(pool)
    return [[d77.placed(groups)], [[ids[drives].tolist() for drives in nested_groups(groups, cuts_by_sizes()[sizes])]]]


def drive_names(pool: d77.Pool) -> np.ndarray:
    return np.array([route["id"] for route in pool.model.routes])


# ---------------------------------------------------------------- what is compared: a place for the pools, and cells for the pairs of rows

class Place(NamedTuple):
    """Where tries are made: the pool, the two rows, and the random streams."""
    plan: d77.Plan
    first: d77.Making
    second: d77.Making
    where: tuple
    roots: tuple


class Cell(NamedTuple):
    """One comparison in every try. `goal` is the wanted lead of the captions. None: both rows have the same link."""
    form: int
    strength: int
    goal: float | None
    row: int          # the captions' random stream. The tree's is its strength
    first: float      # the captions' link
    second: float     # the tree's link
    raised: bool = False
    reachable: bool = True

    @property
    def same_names(self) -> bool:
        return self.goal is None and self.row >= 18


def name_of(form: int, strength: int, goal: float | None, same_names: bool = False) -> str:
    what = "same names" if same_names else "same knowledge" if goal is None else "same score" if goal == 0 else f"lead {goal:+.2f}"
    return f"{LISTINGS[form]}, {KNOWN[strength]:.0%}, {what}"


def named(cells: list[Cell]) -> dict[str, Cell]:
    return {name_of(cell.form, cell.strength, cell.goal, cell.same_names): cell for cell in cells}


def with_lead(curves: np.ndarray, form: int, strength: int, goal: float, row: int) -> Cell:
    """The tree has the strength's link, and the captions get the one that leads by the goal. If link 0 already leads by more, the tree is raised."""
    captions, tree = np.maximum.accumulate(curves[0]), np.maximum.accumulate(curves[1 + form])
    wanted = np.interp(KNOWN[strength], LINKS, tree) + goal
    if wanted >= captions[0]:
        return Cell(form, strength, goal, row, float(np.interp(wanted, captions, LINKS)), KNOWN[strength], False, bool(wanted <= captions[-1]))
    wanted = captions[0] - goal
    return Cell(form, strength, goal, row, 0.0, float(np.interp(wanted, tree, LINKS)), True, bool(wanted <= tree[-1]))


def equal_links(form: int, strength: int, first_row: int) -> Cell:
    return Cell(form, strength, None, first_row + strength, KNOWN[strength], KNOWN[strength])


def price_cells(curves: np.ndarray, side_line: bool = True) -> dict[str, Cell]:
    """Question 1. One curve for the captions and one for each way to list the other row."""
    found = []
    for form in range(len(curves) - 1):
        for strength in range(3):
            found += [with_lead(curves, form, strength, 0, 6 + 3 * form + strength), with_lead(curves, form, strength, GOAL, 12 + 3 * form + strength), equal_links(form, strength, 3)]
            found += [equal_links(form, strength, 18)] * side_line
    return named(found)


def pool_cells(number: int, curves: np.ndarray) -> dict[str, Cell]:
    """Question 2. A pool has all strengths and leads against the nested list and, at its own strength, the one cut. A turn-round line has three cells."""
    nested, one_cut = LISTINGS.index(NESTED), LISTINGS.index(ONE_CUT)
    if number in LINES:
        own = STRENGTH[LINES[number][1]]
        return named([equal_links(nested, own, 3), *(with_lead(curves, nested, own, goal, 6 + 3 * LEADS.index(goal) + own) for goal in (0, GOAL))])
    own = STRENGTH[number]
    found = [cell for strength in range(3) for cell in (equal_links(nested, strength, 3), *(with_lead(curves, nested, strength, goal, 6 + 3 * n + strength) for n, goal in enumerate(LEADS)))]
    return named([*found, equal_links(one_cut, own, 3), with_lead(curves, one_cut, own, 0, 24), with_lead(curves, one_cut, own, GOAL, 25)])


def price_place(seeds: int, pairs: int) -> Place:
    captions, tree = d77.price_makings(stored_d77()["price_leaves"])
    return Place(d77.price_plan(seeds, 10, pairs), captions, tree, (seeds, 10, pairs), QUESTION_1)


def pool_place(number: int) -> Place:
    if number < 3:
        setting = d77.SETTINGS[ALL]
        return Place(d77.plan_of(setting, number), *d77.makings_of(setting, number, stored_d77()["question_1"]["settings"][ALL]["leaves"][number]), (number,), QUESTION_2)
    plan = d77.paper_plan(d69.NAMED[PAPER_SHAPES[number]])._replace(**PUBLIC_TOTALS.get(number, {}))
    return Place(plan, *d77.price_makings(stored_d77()["price_leaves"]), (number,), QUESTION_2)


# ---------------------------------------------------------------- one try and one planting pool

def rows_of(place: Place, cells: dict[str, Cell], attempt: int) -> tuple:
    """The pool with its random stream, every row that a cell needs once, and each cell's two rows by number."""
    rng = np.random.default_rng([*place.roots[0], *place.where, attempt])
    pool, rows, trees, captions, against = d77.made_up(rng, place.plan), [], {}, {}, []
    for cell in cells.values():
        tree, own = (cell.strength, cell.second), (cell.row, cell.first)
        if tree not in trees:
            draws = np.random.default_rng([*place.roots[1], cell.strength, *place.where, attempt])
            names = d77.texts(pool, draws, cell.second, OWN)
            made = listings(pool, draws, names, place.second, attempt)
            trees[tree] = names, range(len(rows), len(rows) + len(made))
            rows += made
        if own not in captions:
            draws = np.random.default_rng([*place.roots[1], cell.row, *place.where, attempt])
            names = trees[tree][0] if cell.same_names else d77.texts(pool, draws, cell.first, OWN)
            captions[own] = len(rows)
            rows.append(d77.row_lists(draws, names, place.first, attempt))
        against.append((captions[own], trees[tree][1][cell.form]))
    return rng, pool, rows, against


def one_try(place: Place, cells: dict[str, Cell], attempt: int) -> dict:
    """For each cell the captions' lead with its interval, the shares of the matched shuffle for the captions and for the tree, both scores, and the groups listed."""
    rng, pool, rows, against = rows_of(place, cells, attempt)
    found = d76.measured(pool, rows, [*against, *((b, a) for a, b in against)], rng)
    groups = [min(len(run) if isinstance(run, list) else run.max() + 1 for run in rows[b]) for _, b in against]
    return {"leads": found["leads"][:len(against)], "shares": found["shares"].reshape(2, -1).T, "scores": found["scores"][np.array(against)], "groups": np.array(groups),
            "readable": found["readable"], "counted": pool.hits.sum(), "failing": len(pool.pair)}


def one_planting(place: Place, number: int) -> dict:
    """The score of the captions, then of the other row in each way to list it, at eleven links. Each of the two rows reads one random stream."""
    pool, rows = d77.made_up(np.random.default_rng([*place.roots[2], *place.where, number]), place.plan), []
    for link in LINKS:
        captions, tree = (np.random.default_rng([*place.roots[3], form, *place.where, number]) for form in range(2))
        rows.append(d77.row_lists(captions, d77.texts(pool, captions, link, OWN), place.first, number))
        rows += listings(pool, tree, d77.texts(pool, tree, link, OWN), place.second, number)
    return {"scores": d76.point_scores(pool, rows)[0].reshape(len(LINKS), -1).T}


# ---------------------------------------------------------------- D74's way, and the lift of both ways to list a tree, on H28's three pools

def stored_links(shape: int) -> list[float]:
    return stored_d77()["question_1"]["settings"][ALL]["links"][shape]


def kept_pool(shape: int, number: int) -> dict:
    """Captions against the nested list on one pool whose pairs trade places, both rows with D77's links."""
    place, (captions, tree) = pool_place(shape), stored_links(shape)
    pool = d77.made_up(np.random.default_rng([78, 9, 0, shape, number]), place.plan)
    draws = [np.random.default_rng([78, 9, 1, row, shape, number]) for row in range(2)]
    rows = [d77.row_lists(draws[0], d77.texts(pool, draws[0], captions, OWN), place.first, number),
            listings(pool, draws[1], d77.texts(pool, draws[1], tree, OWN), place.second, number)[LISTINGS.index(NESTED)]]
    return d77.kept_leads(pool, rows, np.random.default_rng([78, 9, 2, shape, number]))


def lift_pool(shape: int, number: int) -> dict:
    """For each way to list the tree, its score minus the mean score over matched deals."""
    place = pool_place(shape)
    pool, draws = d77.made_up(np.random.default_rng([78, 10, 0, shape, number]), place.plan), np.random.default_rng([78, 10, 1, shape, number])
    rows = listings(pool, draws, d77.texts(pool, draws, stored_links(shape)[1], OWN), place.second, number)
    own, dealt = d77.level(pool, rows, np.random.default_rng([78, 10, 2, shape, number]))
    return {"lifts": own - dealt}


# ---------------------------------------------------------------- parts: one file each

@lru_cache
def program_sha() -> str:
    """Of all that makes numbers, so that a change to the reading below does not throw the parts away."""
    return hashlib.sha256(Path(__file__).read_text().split("# " + "-" * 64 + " the reading")[0].encode()).hexdigest()


def planting_pools(pairs: int) -> int:
    return PLANTING if pairs <= 400 else PLANTING_FROM_560


def plant_parts(seeds: int, pairs: int) -> list[str]:
    return [part_name("plant", seeds, pairs, block) for block in range(planting_pools(pairs) // PLANT_BLOCK)]


def count_parts(seeds: int, pairs: int, extra: bool = False) -> list[str]:
    first = TRIES // BLOCK
    return [part_name("count", seeds, pairs, block) for block in (range(first, first + EXTRA_TRIES // BLOCK) if extra else range(first))]


def pool_plant_parts(number: int) -> list[str]:
    return [part_name("poolplant", number, block) for block in range(POOL_PLANTING // PLANT_BLOCK)]


def pool_count_parts(number: int) -> list[str]:
    return [part_name("poolcount", number, block) for block in range(POOL_TRIES // BLOCK)]


def price_cells_of(folder: Path, seeds: int, pairs: int) -> dict[str, Cell]:
    return price_cells(gathered(folder, plant_parts(seeds, pairs))["scores"].mean(0))


def pool_cells_of(folder: Path, number: int) -> dict[str, Cell]:
    return pool_cells(number, gathered(folder, pool_plant_parts(number))["scores"].mean(0))


def block_of(size: int, block: int) -> range:
    return range(block * size, (block + 1) * size)


def tries_in_block(place: Place, cells: dict[str, Cell], block: int) -> list[dict]:
    return [one_try(place, cells, attempt) for attempt in block_of(BLOCK, block)]


def plantings_in_block(place: Place, block: int) -> list[dict]:
    return [one_planting(place, number) for number in block_of(PLANT_BLOCK, block)]


# D77's functions for parts make, name, keep and read those of this file.
d77.program_sha = program_sha
d77.MAKERS = {"plant": lambda folder, seeds, pairs, block: plantings_in_block(price_place(seeds, pairs), block),
              "count": lambda folder, seeds, pairs, block: tries_in_block(price_place(seeds, pairs), price_cells_of(folder, seeds, pairs), block),
              "poolplant": lambda folder, number, block: plantings_in_block(pool_place(number), block),
              "poolcount": lambda folder, number, block: tries_in_block(pool_place(number), pool_cells_of(folder, number), block),
              "way": lambda folder, shape: [kept_pool(shape, number) for number in range(d77.POOLS)],
              "lift": lambda folder, shape: [lift_pool(shape, number) for number in range(d77.POOLS)]}


def stages() -> list[list[str]]:
    """The links first, then the counts."""
    sizes, numbers = [(seeds, pairs) for seeds, all_ in SIZES.items() for pairs in all_], range(len(TESTS) + len(LINES))
    return [[*(part_name(kind, shape) for kind in ("way", "lift") for shape in range(3)), *(part for size in sizes for part in plant_parts(*size)),
             *(part for number in numbers for part in pool_plant_parts(number))],
            [*(part for size in sizes for part in count_parts(*size)), *(part for number in numbers for part in pool_count_parts(number))]]


# ---------------------------------------------------------------- the checks that must hold first

def same_numbers(mine, old) -> bool:
    """Every count exactly, and every other number to 0.000000000001."""
    if isinstance(old, dict):
        return all(same_numbers(mine[key], value) for key, value in old.items())
    if isinstance(old, list):
        return len(mine) == len(old) and all(map(same_numbers, mine, old))
    return abs(mine - old) <= 1e-12 if isinstance(old, float) else mine == old


OLD_CELL, OLD_TREE_CELL = "1 seeds, 10 types, 320 pairs", "1 seeds, 10 types, 560 pairs"


def line_a() -> dict:
    """D77's stored cell with one seed and 320 pairs, with its random numbers, its links and its m."""
    old = [stored_d77()["price"]["cells"][form][OLD_CELL] for form in d77.FORMS]
    plan, makings, planted = d77.price_plan(1, 10, 320), d77.price_makings(stored_d77()["price_leaves"]), [[part["link"] for part in cell["lead"]] for cell in old]
    tries = [d77.price_try(plan, makings, OWN, planted, attempt) for attempt in range(TRIES)]
    tries = {key: np.array([one[key] for one in tries]) for key in tries[0]}
    mine = [d77.price_counts(tries, form, links) for form, links in enumerate(planted)]
    clean = [[part["clean"] for part in cell["no_lead"]] for cell in mine]
    return {"clean": clean, "holds": all(map(same_numbers, mine, old)) and clean == [[1000, 993, 812], [1000, 985, 708]]}


def compared_counts(cell: dict) -> list[int]:
    """The 15 counts of a cell that line b compares."""
    return [*(part[key] for key in ("clean", "covered", "yes") for part in cell["no_lead"]), *(part[key] for key in ("covered", "found_at_goal") for part in cell["lead"])]


def standard_errors_apart(mine: int, old: int, tries: int = TRIES) -> float:
    """The difference of two counts in standard errors, from their common share."""
    share = (mine + old) / (2 * tries)
    return 0.0 if mine == old else abs(mine - old) / (2 * tries * share * (1 - share)) ** 0.5


def line_b() -> dict:
    """This file's planting, tries and counting on two rows of one form, beside D77's stored cells."""
    out, (captions, tree) = {}, d77.price_makings(stored_d77()["price_leaves"])
    roots = tuple([7800, n] for n in range(4))
    for form, pairs, making, old in ((d77.FORMS[0], 320, captions, OLD_CELL), (d77.FORMS[1], 560, tree, OLD_TREE_CELL)):
        place = Place(d77.price_plan(1, 10, pairs), making, making, (1, 10, pairs), roots)
        curves = np.mean([one_planting(place, number)["scores"] for number in range(planting_pools(pairs))], axis=0)
        cells = price_cells(curves[:2], side_line=False)
        tries = [one_try(place, cells, attempt) for attempt in range(TRIES)]
        mine = compared_counts(as_d76({key: np.array([one[key] for one in tries]) for key in tries[0]}, cells, 0))
        theirs = compared_counts(stored_d77()["price"]["cells"][form][old])
        out[form] = {"mine": mine, "stored": theirs, "largest number of standard errors": max(map(standard_errors_apart, mine, theirs))}
    return out | {"holds": all(one["largest number of standard errors"] <= 4 for one in out.values())}


def stored_lists(label: str) -> tuple[list[int], list[int]]:
    """The sizes of behaviour's groups on a pool of H28: one cut, and as printed."""
    pool = stored_file("d72-one-grouping-rule")["pools"][label]
    return pool["rebuilt"]["B3_behaviour"]["10"], pool["stored"]["B3_behaviour"]


def list_fault(groups: np.ndarray, listed: list[np.ndarray]) -> bool:
    """If a listed group cuts through a group of the one cut, or if two listed groups overlap without one inside the other."""
    sets = [set(one.tolist()) for one in listed]
    whole = all(set(np.flatnonzero(np.isin(groups, groups[one])).tolist()) == own for one, own in zip(listed, sets))
    return not whole or any(a & b not in (set(), a, b) for a in sets for b in sets)


def line_c() -> dict:
    """The joins give the stored sizes, and every list is nested, on lists of the stored sizes and on 60 made-up ones."""
    sizes, faults = {}, 0
    for label in d77.LABELS:
        (one_cut, printed), cuts = stored_lists(label), cuts_by_sizes()[d77.stored()[label]["tree"]]
        groups = np.repeat(np.arange(len(one_cut)), one_cut)
        listed = nested_groups(groups, cuts)
        sizes[label] = [len(one) for one in listed]
        faults += (sizes[label] != printed) + list_fault(groups, listed)
        for number in range(20):
            rng = np.random.default_rng([7801, number])
            made = d77.tree_grouping(rng, np.arange(200), tuple(one_cut))
            faults += list_fault(made, nested_groups(made, cuts))
    return {"sizes": sizes, "faults": int(faults), "holds": faults == 0}


def as_names(pool: d77.Pool, row: list) -> list:
    ids = drive_names(pool)
    return [run if isinstance(run, list) else [ids[run == place].tolist() for place in range(run.max() + 1)] for run in row]


def line_d() -> dict:
    """Leads and both ends beside H29's own reader, against both ways to list the tree, on 20 test pools."""
    gap, leads = 0.0, 0
    for attempt in range(20):
        place = (pool_place(attempt // 2 % len(TESTS)) if attempt % 2 else price_place(6, 80))._replace(roots=tuple([7802, n] for n in range(4)))
        cells = {name: cell for name, cell in price_cells(np.linspace([0.05] * 3, [0.17] * 3, len(LINKS)).T).items() if cell.strength == 1}
        rng, pool, rows, against = rows_of(place, cells, attempt)
        mine, weighted = d76.measured(pool, rows, against)["leads"], d67.read.weighted(pool.whole)
        for (a, b), lead in zip(against, mine):
            theirs = d67.read.lead(weighted, as_names(pool, rows[a]), as_names(pool, rows[b]), pool.units)
            gap, leads = max(gap, *np.abs(lead - [theirs["delta"], *theirs["interval"]])), leads + 1
    return {"leads": leads, "largest gap": float(gap), "holds": bool(gap <= 1e-12)}


PRINTED_TOTALS = {0: (7, 40, 315, 5), 1: (5, 27, 188, 3), 2: (5, 33, 127, 2), 3: (5, 16, 340, 6), 4: (7, 32, 357, 6), 5: (2, 10, 837, 6), 6: (5, 16, 340, 6), 7: (7, 32, 357, 6),
                  8: (2, 8, 837, 6)}  # types, failing pairs, failing drives, seeds
DRIVES_A_PAIR = {4: 135 / 32, 5: 27 / 10, 7: 135 / 32, 8: 27 / 8}


def line_e() -> dict:
    """The pools have the printed totals, on 2,000 test pools each."""
    out, holds = {}, True
    for number, totals in PRINTED_TOTALS.items():
        plan = pool_place(number).plan
        pools = [d77.made_up(np.random.default_rng([7803, number, n]), plan) for n in range(2000)]
        right = all((len(pool.units), len(pool.labels), len(pool.pair), pool.fails.shape[2]) == totals for pool in pools)
        mean, wanted = float(np.mean([pool.hits.mean() for pool in pools])), DRIVES_A_PAIR.get(number)
        holds &= right and (wanted is None or abs(mean / wanted - 1) <= 0.03)
        out[title(number)] = {"totals as printed": right, "pairs of each type": list(plan.per_type), "failing drives a pair": mean, "printed": wanted}
    return out | {"holds": bool(holds)}


CHECKS = {"a": line_a, "b": line_b, "c": line_c, "d": line_d, "e": line_e}


def check(folder: Path, letters: str) -> None:
    for letter in letters:
        found = {"program": program_sha()} | CHECKS[letter]()
        (folder / f"check-{letter}.json").write_text(json.dumps(found, indent=1) + "\n")
        print(letter, json.dumps(found), flush=True)
        if not found["holds"]:
            sys.exit(f"line {letter} does not hold, so nothing further runs")


def require_check(folder: Path) -> dict:
    found = {letter: json.loads(path.read_text()) if (path := folder / f"check-{letter}.json").exists() else {} for letter in CHECKS}
    if not all(line.get("program") == program_sha() and line["holds"] for line in found.values()):
        sys.exit("the five checks have not all held with this program, so no other part runs")
    return found


def title(number: int) -> str:
    return LINES[number][0] if number in LINES else TESTS[number]


def forecast() -> dict[str, float]:
    """Minutes on one process, from a few tries with test numbers. It prints seconds and no count."""
    def minutes(work_once, wanted: int, times: int = 4) -> float:
        start = time.monotonic()
        for number in range(times):
            work_once(number)
        return (time.monotonic() - start) / times * wanted / 60

    curves, out = np.linspace([0.05] * 3, [0.17] * 3, len(LINKS)).T, {}
    test = lambda place: place._replace(roots=tuple([7804, n] for n in range(4)))
    for seeds, all_ in SIZES.items():
        out[f"question 1, {seeds} seeds"] = sum(minutes(lambda n: one_try(place, price_cells(curves), n), TRIES) + minutes(lambda n: one_planting(place, n), planting_pools(place.where[2]))
                                                for place in (test(price_place(seeds, pairs)) for pairs in all_))
        place = test(price_place(seeds, 560))
        out[f"extra tries at 560 pairs, {seeds} seeds"] = minutes(lambda n: one_try(place, price_cells(curves), n), EXTRA_TRIES)
    for number in range(len(TESTS) + len(LINES)):
        place = test(pool_place(number))
        out[title(number)] = minutes(lambda n: one_try(place, pool_cells(number, curves), n), POOL_TRIES, 20) + minutes(lambda n: one_planting(place, n), POOL_PLANTING, 20)
    out = {name: round(found, 1) for name, found in out.items()}
    return out | {"together": round(sum(out.values()), 1)}


# ---------------------------------------------------------------- D76's counts, for one way to list the tree

def as_d76(tries: dict, cells: dict[str, Cell], form: int, moved: bool = False) -> dict:
    """D76's counts of a clean answer: the same score, then the lead of 0.05, at the three strengths. Moved: with the true lead of the tries set to the wanted one."""
    names, order = [name_of(form, strength, goal) for goal in (0, GOAL) for strength in range(3)], list(cells)
    columns = [order.index(name) for name in names]
    leads = tries["leads"][:, columns].copy()
    if moved:
        leads += np.array([[cells[name].goal] for name in names]) - leads[:, :, :1].mean(0)
    one = {"leads": leads, "shares": tries["shares"][:, columns, 0], "scores": np.concatenate([tries["scores"][:, columns[:3], side] for side in range(2)], axis=1),
           "readable": tries["readable"], "counted": tries["counted"], "failing": tries["failing"], "again": np.full((len(leads), 3), np.nan)}
    return d76.cell_counts(one, [cells[name].first if cells[name].reachable else None for name in names[3:]])


# ---------------------------------------------------------------- the reading: the counts of one cell

FEW, FEW_NAMED, OFF_GOAL = 50, 10, {1: 0.002, 2: 0.005}  # tries for an exaggeration, tries for a ratio, and how far a lead may miss its goal in each question
FEW_TRIES, NOT_REACHABLE, AT_LINE = "few tries", "not reachable", "at the line"


def who_is_named(low: np.ndarray, high: np.ndarray) -> dict[str, int]:
    return {"captions": int(d76.above_zero(low).sum()), "tree": int(d76.above_zero(-high).sum())}


def exaggeration(goal: float, lead: np.ndarray, low: np.ndarray, high: np.ndarray) -> dict:
    """The mean lead of the tries that name the right row, divided by the true lead. All numbers are moved ones."""
    found = lead[d76.above_zero(low if goal > 0 else -high)] * np.sign(goal)
    if len(found) < FEW:
        return {"tries": len(found), "word": FEW_TRIES}
    mean, size = float(found.mean()), abs(goal)
    return {"tries": len(found), "factor": mean / size, "standard_error": float(found.std(ddof=1)) / len(found) ** 0.5 / size, "mean_excess": mean - size}


def planting_error(scores: np.ndarray, cell: Cell) -> float:
    """The standard error of the wanted lead that comes from the planting pools, at the links that the cell uses."""
    captions, tree = (np.array([np.interp(link, LINKS, one) for one in scores[:, curve]]) for curve, link in ((0, cell.first), (1 + cell.form, cell.second)))
    return float((captions - tree).std(ddof=1) / len(scores) ** 0.5)


def counted(tries: dict, cells: dict[str, Cell], name: str, planting: np.ndarray, question: int) -> dict:
    """All counts of one cell. A lead that cannot be reached has no count."""
    cell, column = cells[name], list(cells).index(name)
    out = {"links": [cell.first, cell.second], "tree_raised": cell.raised, "reachable": cell.reachable, "tries": len(tries["leads"])}
    if not cell.reachable:
        return out
    lead, low, high = tries["leads"][:, column].T
    truth, half, groups = float(lead.mean()), (high - low) / 2, tries["groups"][:, column]
    shift = 0.0 if cell.goal is None else cell.goal - truth
    yes = [int(((tries["shares"][:, column, side] <= d63.LEVEL) & tries["readable"]).sum()) for side in range(2)]
    out |= {"mean_lead": truth, "spread": float(lead.std()), "half_width": float(half.mean()), "half_width_middle_95": np.percentile(half, (2.5, 97.5)).tolist(),
            "middle_minus_lead": float(((low + high) / 2 - lead).mean()), **d76.coverage(low, high, truth), "as_is": who_is_named(low, high),
            "moved": who_is_named(low + shift, high + shift), "clean": int(d76.near_zero(low, high).sum()), "yes_captions": yes[0], "yes_tree": yes[1],
            "readable": int(tries["readable"].sum()), "fewer_than_ten_groups": int((groups < d76.SLOTS).sum()), "fewest_groups": int(groups.min()),
            "scores": tries["scores"][:, column].mean(0).tolist()}
    if cell.goal is None:
        return out
    error = (float(lead.var()) / len(lead) + planting_error(planting, cell) ** 2) ** 0.5
    out |= {"off_goal": abs(truth - cell.goal) > OFF_GOAL[question], "standard_errors_from_the_goal": (truth - cell.goal) / error}
    return out | ({"exaggeration": exaggeration(cell.goal, lead + shift, low + shift, high + shift)} if cell.goal else {})


# ---------------------------------------------------------------- the words

FAIR = ("fair enough", "in between", "not fair")
CHEAPER, BETWEEN, DEARER = "cheaper than two caption rows", "between the two forms", "dearer than two one-cut trees"
NAMES_CAPTIONS, NAMES_TREE, NO_SIDE, NOT_SHOWN = ("the form alone names the captions", "the form alone names the tree", "named too often, no side", "not shown to be named too often")
DEPENDS = "depends on the size or the seeds"
FINDS, MISSES, SOMETIMES = "finds it", "misses it at least every second time", "in between"
KEEPS, KEEPS_NOT = "keeps its promise at N", "does not keep it at N"
LEANS, HANGS, UNLIKE_LIST, UNLIKE_WIDTH, UNLIKE_WINNERS = ("the interval leans", "hangs on what behaviour knows", "nested list unlike H28's", "unlike the printed interval",
                                                           "false winners unlike the real drives'")
UNKNOWN, NONE_FOUND = "not known, unlike the real drives", "none up to 0.12"
TWO_CAPTION_ROWS, TWO_TREES, READ_AT = 320, 560, (320, 560)


def fairness(count: int, tries: int, limit: float = 0.10) -> str:
    low, high = d63.interval(count, tries)
    return FAIR[0] if high < limit else FAIR[2] if low > limit else FAIR[1]


def fairness_of_both(who: dict[str, int], tries: int) -> str:
    """The worse word of two: any row named (5% are due), and the captions named (2.5% are due)."""
    return max(fairness(who["captions"] + who["tree"], tries, 0.10), fairness(who["captions"], tries, 0.05), key=FAIR.index)


def leans(who: dict[str, int]) -> bool:
    a, b = who["captions"], who["tree"]
    if not a + b:
        return False
    low, high = d63.interval(a, a + b)
    return not low <= 0.5 <= high


def knowledge_word(a: int, b: int, tries: int) -> str:
    """The captions are named in a tries and the tree in b."""
    for count, word in ((a, NAMES_CAPTIONS), (b, NAMES_TREE)):
        if d63.interval(count, tries)[0] > 0.025 and d63.interval(count, a + b)[0] > 0.5:
            return word
    return NO_SIDE if d63.interval(a + b, tries)[0] > 0.05 else NOT_SHOWN


def knowledge_at_the_line(a: int, b: int, tries: int) -> bool:
    """If moving one of the two counts by its own square root changes the word. The two can never be more than all tries."""
    near = [(min(a + side * round(a ** 0.5), tries - b), b) for side in (-1, 1)] + [(a, min(b + side * round(b ** 0.5), tries - a)) for side in (-1, 1)]
    return any(knowledge_word(*pair, tries) != knowledge_word(a, b, tries) for pair in near)


def knowledge(cell: dict) -> dict:
    a, b = cell["as_is"]["captions"], cell["as_is"]["tree"]
    return {"word": knowledge_word(a, b, cell["tries"]), "at_the_line": knowledge_at_the_line(a, b, cell["tries"]), "captions": a, "tree": b}


def finding_word(count: int, tries: int) -> str:
    low, high = d63.interval(count, tries)
    if low > 0.8:
        return FINDS
    if high < 0.5:
        return MISSES
    return SOMETIMES if low > 0.5 and high < 0.8 else AT_LINE


def settled(moved: str, as_is: str) -> str:
    return moved if moved == as_is else AT_LINE


# ---------------------------------------------------------------- question 1: the price

def price_word(pairs: int | None) -> str:
    if pairs is None or pairs > TWO_TREES:
        return DEARER
    return CHEAPER if pairs < TWO_CAPTION_ROWS else BETWEEN


def deciding_counts(table: dict) -> dict[tuple, dict[int, list[int]]]:
    """design -> pairs -> the six counts that must all be 800 or more."""
    return {design: {pairs: d76.successes(cell, "review") for pairs, cell in cells.items()} for design, cells in table.items()}


def smallest_size(counts: dict) -> int | None:
    found = [d69.smallest({pairs: min(six) >= d76.ENOUGH for pairs, six in sizes.items()}, bool) for sizes in counts.values()]
    return min((pairs for pairs in found if pairs), default=None)


def price_on_the_line(counts: dict) -> bool:
    """If counts from 775 to 824 at a design's own size or at the next smaller one, read the other way, give another word. Those that fall short are turned together."""
    word, (least, most) = price_word(smallest_size(counts)), d76.AT_LINE
    for design, sizes in counts.items():
        own = smallest_size({design: sizes})
        below = max((pairs for pairs in sizes if own is None or pairs < own), default=None)
        for pairs in (own, below):
            if pairs is None:
                continue
            six = sizes[pairs]
            falls = [0 if d76.ENOUGH <= count <= most else count for count in six]
            rises = [d76.ENOUGH if least <= count < d76.ENOUGH else count for count in six]
            if any(price_word(smallest_size(counts | {design: sizes | {pairs: turned}})) != word for turned in (falls, rises)):
                return True
    return False


def designs_of(table: dict) -> list[tuple]:
    """The designs that gave N. Without an N the one that comes nearest at its largest size."""
    found = d76.smallest_of(d76.sizes(table, "review"))["designs"]
    return found or [max(table, key=lambda design: min(d76.successes(table[design][max(table[design])], "review")))]


def sizes_for_more_tries(table: dict) -> list[tuple[int, int]]:
    """(seeds, pairs): N and the next smaller size of the designs that gave it, or the two largest sizes."""
    pairs = smallest_size(deciding_counts(table)) or max(max(cells) for cells in table.values())
    out = []
    for design in designs_of(table):
        out += [(design[0], size) for size in sorted(size for size in table[design] if size <= pairs)[-2:]]
    return out


def read_sizes(sizes: dict, pairs: int | None) -> list[int]:
    """320 and 560 pairs, and N or the largest size. With six seeds two of the sizes below 320 were not counted."""
    return sorted({*READ_AT, pairs or max(sizes)} & set(sizes))


def coverage_reading(table: dict, pairs: int | None) -> dict:
    """At N, or at 1,200 pairs without an N."""
    where = {design: pairs or max(table[design]) for design in (designs_of(table) if pairs else table)}
    counts = {d77.title(design, size): d76.covered(table[design][size]) for design, size in where.items()}
    lowest = min(map(min, counts.values()))
    return {"word": KEEPS if lowest >= d76.HONEST else KEEPS_NOT, "at_the_line": d76.AT_COVERAGE_LINE[0] <= lowest <= d76.AT_COVERAGE_LINE[1], "lowest": lowest, "six_counts": counts,
            "printed_beside": {d77.title(design, size): d76.covered(table[design][size]) for design in table for size in READ_AT}}


def size_reading(folder: Path, seeds: int, pairs: int) -> dict:
    """Every cell of one size, and D76's counts for both ways to list the tree, as they are and moved."""
    cells, tries, planting = price_cells_of(folder, seeds, pairs), gathered(folder, count_parts(seeds, pairs)), gathered(folder, plant_parts(seeds, pairs))["scores"]
    return {"cells": {name: counted(tries, cells, name, planting, 1) for name in cells}, "d76": [as_d76(tries, cells, form) for form in range(2)],
            "d76_moved": [as_d76(tries, cells, form, True) for form in range(2)]}


def shuffle_reading(found: dict, form: int, pairs: int | None) -> dict:
    """The false winners of the matched shuffle at the same score, at N, 320 and 560 pairs, with both kinds of yes for the same knowledge beside them."""
    out = {}
    for design, sizes in found.items():
        for size in read_sizes(sizes, pairs):
            for strength in range(3):
                same, equal = (sizes[size]["cells"][name_of(form, strength, goal)] for goal in (0, None))
                out[f"{d77.title(design, size)}, {KNOWN[strength]:.0%}"] = {
                    "word": fairness(same["yes_captions"], same["readable"]) if same["readable"] else None, "readable": same["readable"], "yes_captions": same["yes_captions"],
                    "yes_tree": same["yes_tree"], "same_knowledge": [equal["yes_captions"], equal["yes_tree"]]}
    return out


def knowledge_reading(found: dict, form: int) -> dict:
    """One word for each strength, if the four cells share it. Beside each cell stands who is named at the same score."""
    out = {}
    for strength in range(3):
        cells = {d77.title(design, pairs): knowledge(found[design][pairs]["cells"][name_of(form, strength, None)])
                 | {"same_score": found[design][pairs]["cells"][name_of(form, strength, 0)]["as_is"], "true_lead": found[design][pairs]["cells"][name_of(form, strength, None)]["mean_lead"]}
                 for design in found for pairs in READ_AT}
        words = {cell["word"] for cell in cells.values()}
        out[f"{KNOWN[strength]:.0%}"] = {"word": words.pop() if len(words) == 1 else DEPENDS, "cells": cells}
    return out


def clean_with_the_same_knowledge(found: dict, form: int) -> dict:
    """Without a word: the clean `no leads` of rows that know the same share, and the smallest size with 800 at all strengths there and at every larger size."""
    counts = {design: {pairs: [one["cells"][name_of(form, strength, None)]["clean"] for strength in range(3)] for pairs, one in sizes.items()} for design, sizes in found.items()}
    return {"counts": {d77.title(design): sizes for design, sizes in counts.items()}, "smallest": {d77.title(design): smallest_size({design: sizes}) for design, sizes in counts.items()}}


def leaning_cells(found: dict, form: int, pairs: int | None) -> list[str]:
    """Where the usual rule names one of two rows with the same score more often than the other."""
    return [f"{d77.title(design, size)}, {KNOWN[strength]:.0%}" for design, sizes in found.items() for size in read_sizes(sizes, pairs) for strength in range(3)
            if leans(sizes[size]["cells"][name_of(form, strength, 0)]["as_is"])]


def more_tries(folder: Path, seeds: int, pairs: int, form: int) -> dict:
    """The clean `no leads` and the found leads of the 2,000 further tries, and of all 3,000 with exact intervals."""
    cells = price_cells_of(folder, seeds, pairs)
    own = {key: d76.successes(as_d76(gathered(folder, count_parts(seeds, pairs, key)), cells, form), "review") for key in (False, True)}
    together = [a + b for a, b in zip(own[False], own[True])]
    return {"first": own[False], "further": own[True], "together": together, "shares_95": [d63.interval(count, TRIES + EXTRA_TRIES) for count in together]}


def price_tables(found: dict, form: int, key: str = "d76") -> dict:
    return {design: {pairs: one[key][form] for pairs, one in sizes.items()} for design, sizes in found.items()}


def price(folder: Path, found: dict, form: int) -> dict:
    """One way to list the tree: the word of the price, its marks, and all that stands beside it."""
    table, moved = price_tables(found, form), price_tables(found, form, "d76_moved")
    counts, moved_counts = deciding_counts(table), deciding_counts(moved)
    pairs, moved_pairs = smallest_size(counts), smallest_size(moved_counts)
    line = price_word(pairs) != price_word(moved_pairs) or price_on_the_line(counts)
    return {"word": price_word(pairs), "at_the_line": line, "N": pairs, "N_moved": moved_pairs, "designs_of_N": [d77.title(design) for design in designs_of(table)],
            "readings": d77.price_of(table), "deciding_counts": {d77.title(design): sizes for design, sizes in counts.items()},
            "deciding_counts_moved": {d77.title(design): sizes for design, sizes in moved_counts.items()}, "coverage": coverage_reading(table, pairs),
            "matched_shuffle": shuffle_reading(found, form, pairs), "same_knowledge": knowledge_reading(found, form),
            "clean_with_the_same_knowledge": clean_with_the_same_knowledge(found, form), LEANS: leaning_cells(found, form, pairs),
            "more_tries": {d77.title((seeds, 10), size): more_tries(folder, seeds, size, form) for seeds, size in sizes_for_more_tries(table)}}


def faults_of(where: str, cells: dict[str, dict]) -> list[str]:
    """Cells with the same score whose mean lead is more than four standard errors from 0, or whose links could not be found."""
    return [f"{where}: {name}" for name, cell in cells.items() if name.endswith("same score") and (not cell["reachable"] or abs(cell["standard_errors_from_the_goal"]) > 4)]


def question_1(folder: Path) -> dict:
    found = {(seeds, 10): {pairs: size_reading(folder, seeds, pairs) for pairs in sizes} for seeds, sizes in SIZES.items()}
    flat = {d77.title(design, pairs): one for design, sizes in found.items() for pairs, one in sizes.items()}
    return {"forms": {listing: price(folder, found, form) for form, listing in enumerate(LISTINGS)}, "faults": [fault for where, one in flat.items() for fault in faults_of(where, one["cells"])],
            "off_goal": [f"{where}: {name}" for where, one in flat.items() for name, cell in one["cells"].items() if cell.get("off_goal")], "sizes": flat}


# ---------------------------------------------------------------- is the made-up scatter right?

def d74_counts(label: str) -> dict:
    """D74's stored counts of captions against behaviour's printed list on one of H28's pools."""
    d74 = stored_file("d74-false-winners-equal-lists")
    kept = next(one for one in d74["comparisons"] if (one["pool"], one["first"], one["second"], one["form"]) == (label, "caption", "B3_behaviour", "as printed"))["counts"]["no signal, pairs kept"]["own"]
    planted = {one["setting"]: one["found"] for one in d74["planted"] if (one["pool"], one["form"], one["sizes"]) == (label, "as printed", "own")}
    return {"spread": d77.spread_of(kept), "half_width": kept["half_width"], "mean_lead": kept["mean_lead"], "captions": kept["first"],
            "finds": {setting: planted[setting]["first"] for setting in ("both know, +0.05", "one knows, +0.05", "both know, +0.10")}}


def way_reading(folder: Path) -> dict:
    """Captions against the nested list in D74's way, beside D74's stored numbers."""
    made, real = [gathered(folder, [part_name("way", shape)]) for shape in range(3)], [d74_counts(label) for label in d77.LABELS]
    spread = [float(d77.root_mean(one["leads"].var(1, ddof=1))) for one in made]
    half = [float((one["ends"][..., 1] - one["ends"][..., 0]).mean() / 2) for one in made]
    captions = [int(d76.above_zero(one["ends"][..., 0]).sum()) for one in made]
    ratios = {key: [mine / pool[key] for mine, pool in zip(values, real)] for key, values in (("spread", spread), ("half_width", half))}
    times = float(np.mean(captions) / np.mean([pool["captions"] for pool in real]))
    unlike = [key for key, found in ratios.items() if not d77.fits_both(float(np.mean(found)), found)] + ["captions named"] * (not 0.5 <= times <= 2)
    return {"unlike": unlike, "spread": spread, "half_width": half, "captions_named_in_1000": captions, "mean_lead": [float(one["leads"].mean()) for one in made],
            "made_up_over_real": ratios, "captions_named_over_d74s": times, "d74": real}


def lift_reading(folder: Path) -> dict:
    """Check f: both ways to list the tree at D77's links, beside D72's stored lifts."""
    out = {}
    for shape, label in enumerate(d77.LABELS):
        level = next(c for c in stored_file("d72-one-grouping-rule")["cells"] if (c["pool"], c["descriptions"], c["row"], c["metric"], c["rule"]) == (label, "first", "B3_behaviour", d63.LOCKED, "main"))
        chance, mine = level["chance"]["pairs_kept"], gathered(folder, [part_name("lift", shape)])["lifts"].mean(0).tolist()
        out[label] = {"made_up": dict(zip(LISTINGS, mine)), "stored": {ONE_CUT: level["rebuilt"] - chance["rebuilt"], NESTED: level["stored"] - chance["stored"]}}
    return out


# ---------------------------------------------------------------- question 2: tests of the study's own sizes

PRINTED = ((0.021, -0.027, 0.062), (0.051, -0.061, 0.121), (0.056, 0.013, 0.111), (0.093, 0.035, 0.146), (0.038, 0.006, 0.077), (0.048, 0.010, 0.114))  # lead, interval
REAL_TRIES = 200
FINDABLE = LEADS[1:5]


def false_winners_on_real_drives(number: int) -> int | None:
    """In how many of 200 tries without a signal the rule names the captions on the pool's real drives, as D67 stored it from the paper."""
    return list(d67.GATE.values())[number][2] if number < len(d67.GATE) else None


def unlike_the_real_winners(captions: int, tries: int, real: int | None) -> bool:
    if real is None:
        return False
    (low, high), (real_low, real_high) = d63.interval(captions, tries), d63.interval(real, REAL_TRIES)
    mine, theirs = captions / tries, real / REAL_TRIES
    return (high < real_low or real_high < low) and max(mine, theirs) > 3 * min(mine, theirs)


def words_of(cells: dict[str, dict], form: int, strength: int, leads: tuple = FINDABLE) -> dict:
    """The words of a pool at one strength: each true lead, the same score, and the same knowledge."""
    finds = {}
    for goal in leads:
        cell = cells[name_of(form, strength, goal)]
        finds[f"{goal:.2f}"] = settled(*(finding_word(cell[way]["captions"], cell["tries"]) for way in ("moved", "as_is"))) if cell["reachable"] else NOT_REACHABLE
    same = cells[name_of(form, strength, 0)]
    return {"leads": finds, "same_score": settled(*(fairness_of_both(same[way], same["tries"]) for way in ("moved", "as_is"))), "leans": leans(same["moved"]),
            "same_knowledge": knowledge(cells[name_of(form, strength, None)])}


def times_as_often(cells: dict[str, dict], form: int, strength: int) -> float | str:
    """How often the captions are named with a true lead of 0.05, divided by how often at the same score."""
    lead, same = (cells[name_of(form, strength, goal)] for goal in (GOAL, 0))
    if not lead["reachable"]:
        return NOT_REACHABLE
    return FEW_TRIES if same["moved"]["captions"] < FEW_NAMED else lead["moved"]["captions"] / same["moved"]["captions"]


def nearest_goal(lead: float) -> float:
    return min(LEADS, key=lambda goal: abs(goal - lead))


def pool_counts(folder: Path, number: int) -> dict[str, dict]:
    cells, tries, planting = pool_cells_of(folder, number), gathered(folder, pool_count_parts(number)), gathered(folder, pool_plant_parts(number))["scores"]
    return {name: counted(tries, cells, name, planting, 2) for name in cells}


def lines_of(number: int, cells: dict[str, dict], line_cells: dict[int, dict]) -> dict:
    """The words of the lines that turn a choice round: the one cut for the nested list, and the pool's own ones."""
    own, nested = STRENGTH[number], LISTINGS.index(NESTED)
    out = {"the one cut in place of the nested list": words_of(cells, LISTINGS.index(ONE_CUT), own, (GOAL,))}
    return out | {title(line): words_of(line_cells[line], nested, own, (GOAL,)) for line, (_, pool) in LINES.items() if pool == number}


def pool_reading(number: int, cells: dict[str, dict], line_cells: dict[int, dict]) -> dict:
    """One pool: its words at its own strength, its marks, and which line would change its headline."""
    own, nested = STRENGTH[number], LISTINGS.index(NESTED)
    by_strength = [words_of(cells, nested, strength) for strength in range(3)]
    words, real = by_strength[own], false_winners_on_real_drives(number)
    lead, low, high = PRINTED[number]
    narrow, wide = cells[name_of(nested, own, nearest_goal(lead))]["half_width_middle_95"]
    nothing = cells[name_of(nested, 0, None)]
    unlike = unlike_the_real_winners(nothing["as_is"]["captions"], nothing["tries"], real)
    found = [goal for goal in FINDABLE if words["leads"][f"{goal:.2f}"] == FINDS]
    lines = lines_of(number, cells, line_cells)
    at_goal, marks = f"{GOAL:.2f}", {LEANS: words["leans"], HANGS: len({one["leads"][f"{GOAL:.2f}"] for one in by_strength}) > 1, UNLIKE_WIDTH: not narrow <= (high - low) / 2 <= wide,
                                     UNLIKE_WINNERS: unlike}
    return {"strength": KNOWN[own], "word_at_0.05": words["leads"][at_goal], "word_at_the_same_score": UNKNOWN if unlike and words["same_score"] == FAIR[0] else words["same_score"],
            "smallest_lead_found": min(found) if found else NONE_FOUND, "marks": [mark for mark, on in marks.items() if on], "words_by_strength": dict(zip(map("{:.0%}".format, KNOWN), by_strength)),
            "times_as_often": times_as_often(cells, nested, own), "printed": {"lead": lead, "interval": [low, high], "half_width": (high - low) / 2, "cell": nearest_goal(lead),
                                                                              "middle_95_there": [narrow, wide]},
            "real_drives": {"captions": real, "tries": REAL_TRIES, "made_up": nothing["as_is"]["captions"], "made_up_tries": nothing["tries"]} if real is not None else None,
            "lines": lines, "lines_that_change_the_headline": [name for name, line in lines.items() if (line["leads"][at_goal], line["same_score"]) != (words["leads"][at_goal], words["same_score"])]}


def question_2(folder: Path) -> dict:
    cells = {number: pool_counts(folder, number) for number in range(len(TESTS) + len(LINES))}
    pools = {name: pool_reading(number, cells[number], cells) for number, name in enumerate(TESTS)}
    for name, label in zip(TESTS, d77.LABELS):
        pools[name]["d74_word_at_0.05"] = finding_word(d74_counts(label)["finds"]["both know, +0.05"], 1000)
    return {"pools": pools, "faults": [fault for number, found in cells.items() for fault in faults_of(title(number), found)],
            "off_goal": [f"{title(number)}: {name}" for number, found in cells.items() for name, cell in found.items() if cell.get("off_goal")],
            "cells": {title(number): found for number, found in cells.items()}}


# ---------------------------------------------------------------- the commands, results.json and the tables

def work(folder: Path, half: int) -> None:
    require_check(folder)
    d77.run_stages(folder, half, [*stages(), []])
    found = {(seeds, 10): {pairs: size_reading(folder, seeds, pairs) for pairs in sizes} for seeds, sizes in SIZES.items()}
    wanted = sorted({size for form in range(2) for size in sizes_for_more_tries(price_tables(found, form))})
    d77.run_stages(folder, half, [[part for size in wanted for part in count_parts(*size, True)], []])


def write(folder: Path) -> None:
    checks = require_check(folder)
    if missing := [part for stage in stages() for part in stage if not file_of(folder, part).exists()]:
        sys.exit(f"{len(missing)} parts are missing, so nothing is read")
    result = {"plan": "docs/research/experiments/d78-captions-against-a-tree/protocol.md", "plan_commits": ["aa314dbe", "f014474e"], "label": "post hoc, on made-up pools and stored totals only",
              "program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "program_sha256_of_all_that_makes_numbers": program_sha(), "checks": checks,
              "question_1": question_1(folder), "question_2": question_2(folder), "d74s_way": way_reading(folder), "lifts": lift_reading(folder)}
    RESULTS.write_text(json.dumps(result) + "\n")
    print(tables(result))


def shown(values, digits: int = 4) -> str:
    return ", ".join("none" if value is None else f"{value:.{digits}f}" if isinstance(value, float) else str(value) for value in values)


def price_table(result: dict, form: int) -> str:
    rows = []
    for where, one in result["question_1"]["sizes"].items():
        cell, moved, own = one["d76"][form], one["d76_moved"][form], one["cells"]
        same = [own[name_of(form, strength, 0)] for strength in range(3)]
        rows.append([where, shown(part["clean"] for part in cell["no_lead"]), shown(part["found"] for part in cell["lead"]),
                     shown([*(part["clean"] for part in moved["no_lead"]), *(part["found"] for part in moved["lead"])]), shown(d76.covered(cell)), shown(part["mean_lead"] for part in same),
                     shown(part["spread"] for part in same), shown(part["half_width"] for part in same), shown(part["middle_minus_lead"] for part in same),
                     shown(f"{part['as_is']['captions']}/{part['as_is']['tree']}" for part in same)])
    return d76.markdown(["Size", "Clean, same score", "Found, 0.05", "The six moved", "Covered, six", "Mean lead, same score", "Spread", "Half width", "Middle minus lead", "Names captions/tree"], rows)


def knowledge_table(result: dict) -> str:
    rows = [[listing, strength, where, cell["word"] + " (at the line)" * cell["at_the_line"], f"{cell['captions']}/{cell['tree']}", f"{cell['same_score']['captions']}/{cell['same_score']['tree']}",
             f"{cell['true_lead']:+.4f}"] for listing, one in result["question_1"]["forms"].items() for strength, found in one["same_knowledge"].items() for where, cell in found["cells"].items()]
    return d76.markdown(["Tree", "Strength", "Size", "Word", "Captions/tree, same knowledge", "Captions/tree, same score", "True lead with the same knowledge"], rows)


def shuffle_table(result: dict) -> str:
    rows = [[listing, where, cell["word"], cell["readable"], cell["yes_captions"], cell["yes_tree"], shown(cell["same_knowledge"])] for listing, one in result["question_1"]["forms"].items()
            for where, cell in one["matched_shuffle"].items()]
    return d76.markdown(["Tree", "Size and strength", "Word", "Readable", "Yes for the captions", "Yes for the tree", "The same with the same knowledge"], rows)


def pool_table(result: dict) -> str:
    rows = []
    for pool, cells in result["question_2"]["cells"].items():
        for name, cell in cells.items():
            if not cell["reachable"]:
                rows.append([pool, name, NOT_REACHABLE, *[""] * 11])
                continue
            more = cell.get("exaggeration", {})
            factor = f"{more['factor']:.2f} ({more['standard_error']:.2f}), {more['mean_excess']:+.3f}" if "factor" in more else more.get("word", "")
            rows.append([pool, name + " (tree raised)" * cell["tree_raised"], f"{cell['moved']['captions']}/{cell['moved']['tree']}", f"{cell['as_is']['captions']}/{cell['as_is']['tree']}", factor,
                         f"{cell['mean_lead']:+.4f}", cell["covered"], f"{cell['interval_above_truth']}/{cell['interval_below_truth']}", f"{cell['middle_minus_lead']:+.4f}",
                         f"{cell['half_width']:.4f}", f"{cell['spread']:.4f}", f"{cell['yes_captions']}/{cell['yes_tree']} of {cell['readable']}", cell["fewer_than_ten_groups"], shown(cell["links"], 2)])
    return d76.markdown(["Pool", "Cell", "Names captions/tree, moved", "As they are", "Exaggeration (error), excess", "Mean lead", "Covered", "Interval above/below", "Middle minus lead",
                         "Half width", "Spread", "Shuffle: yes captions/tree", "Lists under ten groups", "Links"], rows)


def tables(result: dict) -> str:
    first, second = result["question_1"], result["question_2"]
    brief = lambda found, *left_out: json.dumps({key: value for key, value in found.items() if key not in left_out}, indent=1)
    parts = [f"## {listing}\n\n{brief(one, 'matched_shuffle', 'same_knowledge')}\n\n{price_table(result, form)}" for form, (listing, one) in enumerate(first["forms"].items())]
    return "\n\n".join([*parts, knowledge_table(result), shuffle_table(result), brief(first, "forms", "sizes"), brief(second, "cells"), pool_table(result), brief(result["d74s_way"]),
                        brief(result["lifts"]), brief(result["checks"])])


def main(part: str, folder: str = "", which: str = "0") -> None:
    if part == "read":
        print(tables(json.loads(RESULTS.read_text())))
        return
    place = Path(folder).resolve()
    if not folder or place.is_relative_to(HERE.parents[2]):
        sys.exit("name a folder outside the repository for the parts")
    place.mkdir(parents=True, exist_ok=True)
    commands = {"check": lambda: check(place, which), "forecast": lambda: print(json.dumps(forecast(), indent=1)), "work": lambda: work(place, int(which)), "write": lambda: write(place)}
    if part not in commands:
        sys.exit(__doc__)
    commands[part]()


if __name__ == "__main__":
    main(*sys.argv[1:])
