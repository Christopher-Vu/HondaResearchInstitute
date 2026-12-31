"""D79 (post hoc): can made-up nested lists be given the real ones' signal, and what becomes of D78's answers then? On made-up pools and stored totals only.

Protocol docs/research/experiments/d79-nested-lists-like-the-real-ones/protocol.md (4c59c984, repaired in 30ee543d), committed before this file. Pools, names,
captions' lists and D74's way of counting are D77's, the rules, words and marks of the price and of the six pools are D78's, the scorer and the interval are D76's,
all imported. New here: where the names go in a tree, the longer cutting, planting into a nested list, the seven tests, and the held choice. The data files opened
are those that D78 opens, D78's results and dials.json.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d79-nested-lists-like-the-real-ones
    python $D/run.py check FOLDER abcdef   # the lines that must hold first. They can be split over two processes
    python $D/run.py forecast FOLDER       # minutes on one process, from a few tries with test numbers
    python $D/run.py dials FOLDER 0        # the strengths and their proof, half of the parts. The other half with 1, side by side
    python $D/run.py settle FOLDER         # dials.json, which is committed before any test
    python $D/run.py tests FOLDER 0        # the seven tests, and 1
    python $D/run.py work FOLDER 0         # parts 2 and 3, and 1. Part 2 only if the lift is matched
    python $D/run.py write FOLDER          # results.json and the tables, for the parts that are there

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
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS, DIALS = HERE / "results.json", HERE / "dials.json"
spec = importlib.util.spec_from_file_location("d79_d78_run", HERE.parent / "d78-captions-against-a-tree/run.py")
d78 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d78
spec.loader.exec_module(d78)
d77, d76, d67, d63 = d78.d77, d78.d76, d78.d67, d78.d63
gathered, part_name, file_of, stored_file, block_of = d78.gathered, d78.part_name, d78.file_of, d78.stored_file, d78.block_of

LABELS, LINKS, KNOWN, OWN, SLOTS = d77.LABELS, d76.LINKS, d76.KNOWN, d76.OWN_PAIR, d76.SLOTS
LISTINGS, ONE_CUT, NESTED = d78.LISTINGS, d78.LISTINGS.index(d78.ONE_CUT), d78.LISTINGS.index(d78.NESTED)
APARTS, CLOSES = tuple(n / 10 for n in range(9)), (0.0, 0.25, 0.5, 0.75, 1.0)
DIAL_POOLS, DIAL_BLOCK, TEST_POOLS, TEST_BLOCK, INTERVALS = 1000, 200, 400, 100, 25
DOSE_POOLS, KNOWING_POOLS, KNOWING_TRIES, TREE_LIFT, LEAD = 200, 50, 20, 0.07, 0.05
PRICE_SIZES = {1: (240, 320, 400, 560, 800), 6: (200, 320, 400, 560, 800)}
PRICE, SIX_POOLS = tuple([79, n] for n in range(11, 15)), tuple([79, n] for n in range(15, 19))  # pools, rows, planting pools, their rows
LISTS = NEW, OLD = "the new lists", "D78's lists"


# ---------------------------------------------------------------- the tree of behaviour's groups, and where a name goes

class Strengths(NamedTuple):
    apart: float = 0.0
    close: float = 0.0
    longer: bool = True  # if the cutting goes on until ten groups are listed


AS_D78 = Strengths(longer=False)


class Tree(NamedTuple):
    """D77's `Making` for a tree, with the strengths of each stored tree, by its sizes."""
    tree: bool
    sizes: tuple
    leaves: float
    strengths: dict


class Names(np.ndarray):
    """D77's numbers for what each drive is known by, and which drives are known by their type."""
    by_type: np.ndarray | None = None


def by_appearance(named: np.ndarray) -> Names:
    names = d77_by_appearance(named).view(Names)
    names.by_type = named < len(d77.ROOM)
    return names


@lru_cache(None)
def larger_sizes(sizes: tuple) -> np.ndarray:
    return np.array([size for size in sizes if size > 1])


@lru_cache(None)
def known_groups(sizes: tuple) -> tuple[frozenset, ...]:
    """The joined groups of the stored list without their groups of one drive, those of many leaves first."""
    found = {frozenset(leaf for leaf in joined if sizes[leaf] > 1) for cut in d78.cuts_by_sizes()[sizes] for joined in cut}
    return tuple(sorted(found - {frozenset()}, key=lambda one: (-len(one), sorted(one))))


def parts_of(group: frozenset, known: tuple) -> list[frozenset]:
    """The largest known groups inside a group and what they leave over, or its leaves if there are none."""
    inside = [one for one in known if one < group]
    largest = [one for one in inside if not any(one < other for other in inside)]
    if not largest:
        return [frozenset([leaf]) for leaf in sorted(group)]
    rest = group.difference(*largest)
    return [*largest, rest] if rest else largest


def sides_of(sizes: tuple) -> list[frozenset]:
    """The two groups of the first cut."""
    return parts_of(frozenset(range(len(larger_sizes(sizes)))), known_groups(sizes))


@lru_cache(None)
def counted_chances(sizes: tuple, apart: float) -> np.ndarray:
    """The chance of each leaf for a counted name: from the top down, every part has the weight size^(1 - apart)."""
    size, chance = larger_sizes(sizes), np.empty(len(larger_sizes(sizes)))

    def share_out(group: frozenset, above: float) -> None:
        if len(group) == 1:
            chance[min(group)] = above
            return
        parts = parts_of(group, known_groups(sizes))
        weight = np.array([size[list(part)].sum() for part in parts]) ** (1 - apart)
        for part, own in zip(parts, weight / weight.sum()):
            share_out(part, above * own)

    share_out(frozenset(range(len(size))), 1.0)
    return chance


def leaf_chances(sizes: tuple, apart: float, drives: int, under_counted: int) -> tuple[np.ndarray, np.ndarray, bool]:
    """The chance of each leaf for a counted name and for any other name, and if a chance of the second kind was cut to 0."""
    share = d77.chances(None, tuple(larger_sizes(sizes)))
    if not apart:
        return share, share, False
    counted = counted_chances(sizes, apart)
    left = drives * share - under_counted * counted
    others = np.maximum(left, 0)
    return counted, others / others.sum(), bool((left < 0).any())


def drawn(numbers: np.ndarray, chance: np.ndarray) -> np.ndarray:
    """Each number read against the running sum of the chances, as numpy's own `choice` does it."""
    running = chance.cumsum()
    return (running / running[-1]).searchsorted(numbers, side="right")


class Numbers(NamedTuple):
    """The random numbers of one tree: D78's two, then for each name if it moves and to which leaf."""
    leaf: np.ndarray
    ones: np.ndarray
    moves: np.ndarray
    again: np.ndarray


def tree_numbers(rng, names: Names, sizes: tuple) -> Numbers:
    count = names.max() + 1
    return Numbers(rng.random(count), rng.choice(len(names), sizes.count(1), replace=False), rng.random(count), rng.random(count))


def counted_names(pool: d77.Pool, names: Names, count: int) -> np.ndarray:
    counted = np.zeros(count, bool)
    counted[names[pool.counted]] = True
    return counted


def bring_close(pool: d77.Pool, names: Names, sizes: tuple, leaf: np.ndarray, numbers: Numbers, chance: np.ndarray, close: float) -> None:
    """The other names of a counted type get, with this chance, a new leaf on the side of the first cut where the type's own leaf lies."""
    for kind in pool.types:
        mine = pool.counted & (pool.type == kind)
        by_type = mine & names.by_type
        if not by_type.any():
            continue
        side = next(one for one in sides_of(sizes) if leaf[names[by_type][0]] in one)
        others = np.unique(names[mine & ~by_type])
        moved = others[numbers.moves[others] < close]
        leaf[moved] = drawn(numbers.again[moved], np.where(np.isin(np.arange(len(chance)), list(side)), chance, 0))


def tree_groups(pool: d77.Pool, names: Names, sizes: tuple, numbers: Numbers, strengths: Strengths) -> np.ndarray:
    """The leaf of every drive. The groups of one drive are filled last."""
    counted = counted_names(pool, names, len(numbers.leaf))
    own, others, _ = leaf_chances(sizes, strengths.apart, len(names), int(counted[names].sum()))
    leaf = np.where(counted, drawn(numbers.leaf, own), drawn(numbers.leaf, others))
    if strengths.close:
        bring_close(pool, names, sizes, leaf, numbers, own, strengths.close)
    groups = np.asarray(leaf[names])
    groups[numbers.ones] = len(own) + np.arange(len(numbers.ones))
    return groups


def nested_groups(groups: np.ndarray, sizes: tuple, longer: bool) -> list[np.ndarray]:
    """D78's list, and then the leaves that it lacks, larger ones first and equal ones by their first drive, up to ten groups."""
    listed = d78.nested_groups(groups, d78.cuts_by_sizes()[sizes])
    if not longer:
        return listed
    seen = {one.tobytes() for one in listed}
    left = [one for one in (np.flatnonzero(groups == leaf) for leaf in np.unique(groups)) if one.tobytes() not in seen]
    return listed + sorted(left, key=lambda one: (-len(one), one[0]))[:SLOTS - len(listed)]


def both_forms(pool: d77.Pool, groups: np.ndarray, sizes: tuple, longer: bool) -> list[list]:
    ids = d78.drive_names(pool)
    return [[d77.placed(groups)], [[ids[drives].tolist() for drives in nested_groups(groups, sizes, longer)]]]


def listings(pool: d77.Pool, rng, names: Names, making, turn: int) -> list[list]:
    """D78's function, and for a tree with strengths the lists of D79."""
    if not isinstance(making, Tree):
        return d78_listings(pool, rng, names, making, turn)
    sizes = making.sizes[turn % len(making.sizes)]
    strengths = making.strengths[sizes]
    return both_forms(pool, tree_groups(pool, names, sizes, tree_numbers(rng, names, sizes), strengths), sizes, strengths.longer)


def with_strengths(place: d78.Place, strengths: dict, roots: tuple | None = None) -> d78.Place:
    """The place with D79's trees in the place of D78's."""
    return place._replace(second=Tree(*place.second, strengths), roots=roots or place.roots)


# ---------------------------------------------------------------- part 1: the strengths, on planting pools

def sizes_of(tree: int) -> tuple:
    return d77.stored()[LABELS[tree]]["tree"]


def plan_of(tree: int) -> d77.Plan:
    return d78.pool_place(tree).plan


@lru_cache(None)
def stored_levels(tree: int, metric: str = d63.LOCKED) -> dict[str, tuple[float, float]]:
    """Behaviour's stored lift and chance level on a pool of H28, as one cut and as the nested list."""
    cell = next(c for c in stored_file("d72-one-grouping-rule")["cells"]
                if (c["pool"], c["descriptions"], c["row"], c["metric"], c["rule"]) == (LABELS[tree], "first", "B3_behaviour", metric, "main"))
    chance = cell["chance"]["pairs_kept"]
    return {"lift": (cell["rebuilt"] - chance["rebuilt"], cell["stored"] - chance["stored"]), "chance": (chance["rebuilt"], chance["stored"])}


def lifts_of_trees(tree: int, number: int, root: int, wanted: list[tuple[Strengths, float]], more: bool = False) -> dict:
    """On one pool and with one set of random numbers: the score and the mean score over matched deals of both ways to list each wanted tree, and its leaves. `more` adds
    what is only printed."""
    pool, sizes, rows, leaves, cuts, texts = d77.made_up(np.random.default_rng([79, root, tree, number]), plan_of(tree)), sizes_of(tree), [], [], [], {}
    for strengths, link in wanted:
        if link not in texts:
            rng = np.random.default_rng([79, root + 1, tree, number])
            names = d77.texts(pool, rng, link, OWN)
            texts[link] = names, tree_numbers(rng, names, sizes)
        names, numbers = texts[link]
        groups = tree_groups(pool, names, sizes, numbers, strengths)
        rows += both_forms(pool, groups, sizes, strengths.longer)
        leaves.append(np.bincount(groups, minlength=len(sizes)))
        cuts.append(names_cut_short(pool, names, sizes, strengths.apart))
    deals = lambda: np.random.default_rng([79, root + 2, tree, number])
    own, dealt = (one.reshape(len(wanted), 2) for one in d77.level(pool, rows, deals()))
    out = {"own": own, "dealt": dealt, "leaves": np.array(leaves)}
    if more:
        out |= {"cut": np.array(cuts), "top10": top10_lifts(pool, rows, deals()).reshape(len(wanted), 2), "listed": np.array([len(row[0]) for row in rows[NESTED::2]])}
    return out


def names_cut_short(pool: d77.Pool, names: Names, sizes: tuple, apart: float) -> tuple[int, int]:
    """How many names are not counted ones, and how many of them read chances of which one was cut to 0."""
    counted = counted_names(pool, names, names.max() + 1)
    others = int((~counted).sum())
    return others, others * leaf_chances(sizes, apart, len(names), int(counted[names].sum()))[2]


def best_of_ten(shared, groups: np.ndarray, gaps: list[np.ndarray]) -> np.ndarray:
    """The order-free score (metric `top10`), with the arguments of D76's `ranked_match`."""
    total = 0.0
    for both, gap in zip(shared, gaps):
        total += np.divide(both, np.maximum(groups + gap - both, 1), dtype=float).reshape(-1, SLOTS, both.shape[1]).max(1)
    return total / len(gaps)


def top10_lifts(pool: d77.Pool, rows: list, rng) -> np.ndarray:
    with patch.object(d76, "ranked_match", best_of_ten):
        own, dealt = d77.level(pool, rows, rng)
    return own - dealt


GRID = [*(Strengths(apart) for apart in APARTS), AS_D78]


def grid_part(folder: Path, tree: int, block: int) -> list[dict]:
    return [lifts_of_trees(tree, number, 1, [(strengths, link) for link in LINKS for strengths in GRID]) for number in block_of(DIAL_BLOCK, block)]


def close_part(folder: Path, tree: int, block: int) -> list[dict]:
    apart = first_setting(folder, tree)["strengths"].apart
    return [lifts_of_trees(tree, number, 1, [(Strengths(apart, close), link) for link in LINKS for close in CLOSES]) for number in block_of(DIAL_BLOCK, block)]


def proof_part(folder: Path, tree: int, block: int) -> list[dict]:
    """New pools: the new lists, then D78's."""
    setting = final_setting(folder, tree)
    return [lifts_of_trees(tree, number, 4, [(setting["strengths"], setting["link"]), old_setting(tree)], True) for number in block_of(DIAL_BLOCK, block)]


def old_setting(tree: int) -> tuple[Strengths, float]:
    return AS_D78, d78.stored_links(tree)[1]


SIZE_LIMIT, LEAST_SIZE, OFF_LIFT = 1.15, 10, 0.005
THE_SIZES, THE_STRENGTHS, THE_PROOF, THE_ONE_CUT = "the sizes", "the largest strengths", "the proof", "the one cut's lift"


def stored_groups(tree: int) -> dict[str, tuple[list[int], bool]]:
    """The known groups and the leaves with a stored size of 10 or more: their leaves, and if the group is a known one."""
    sizes, known = sizes_of(tree), known_groups(sizes_of(tree))
    single = [frozenset([leaf]) for leaf in range(len(larger_sizes(sizes))) if frozenset([leaf]) not in known]
    return {"+".join(map(str, sorted(group))): (sorted(group), group in known) for group in (*known, *single) if larger_sizes(sizes)[list(group)].sum() >= LEAST_SIZE}


def size_ratios(tree: int, leaves: np.ndarray) -> dict[str, float]:
    """The mean size of each of these groups, divided by the number of failing drives times its share of the size."""
    size = larger_sizes(sizes_of(tree))
    return {name: float(leaves[group].sum() / (plan_of(tree).failing * size[group].sum() / size.sum())) for name, (group, _) in stored_groups(tree).items()}


def sizes_hold(ratios: dict[str, float]) -> bool:
    return all(d77.within(ratio, SIZE_LIMIT) for ratio in ratios.values())


def read_at_the_link(tree: int, lifts: np.ndarray, leaves: np.ndarray) -> dict:
    """At one strength: the link at which the one cut has its stored lift, and there the nested lift and the mean sizes. `lifts` is (link, form), `leaves` (link, leaf)."""
    one_cut, nested = np.maximum.accumulate(lifts, axis=0).T
    goal = stored_levels(tree)["lift"][ONE_CUT]
    link = float(np.interp(goal, one_cut, LINKS))
    ratios = size_ratios(tree, np.array([np.interp(link, LINKS, leaf) for leaf in leaves.T]))
    return {"link": link, "one cut reached": bool(one_cut[-1] >= goal), "nested lift": float(np.interp(link, LINKS, nested)), "sizes": ratios, "sizes hold": sizes_hold(ratios)}


def smallest_strength(grid: tuple, read: list[dict], goal: float) -> dict:
    """The smallest strength at which the nested list has its stored lift. The first value may always be used, a later one only if it and all before it are allowed."""
    allowed = 1
    while allowed < len(grid) and read[allowed]["one cut reached"] and read[allowed]["sizes hold"]:
        allowed += 1
    lifts, links = np.maximum.accumulate([one["nested lift"] for one in read[:allowed]]), [one["link"] for one in read[:allowed]]
    reached = np.flatnonzero(lifts >= goal)
    if len(reached) and read[0]["one cut reached"]:
        end = reached[0]
        value = grid[0] if not end else float(np.interp(goal, lifts[end - 1:end + 1], grid[end - 1:end + 1]))
        return {"value": value, "link": float(np.interp(value, grid[:allowed], links)), "reached": True, "stopped by": None}
    stopped = THE_STRENGTHS if allowed == len(grid) else THE_SIZES if read[allowed]["one cut reached"] else THE_ONE_CUT
    return {"value": grid[allowed - 1], "link": links[-1], "reached": False, "stopped by": stopped}


def dial_parts(kind: str, tree: int) -> list[str]:
    return [part_name(kind, tree, block) for block in range(DIAL_POOLS // DIAL_BLOCK)]


def mean_curves(folder: Path, kind: str, tree: int, settings: int) -> tuple[np.ndarray, np.ndarray]:
    """(setting, link, form): the mean lift. (setting, link, leaf): the mean size."""
    found = gathered(folder, dial_parts(kind, tree))
    lifts, leaves = (found["own"] - found["dealt"]).mean(0), found["leaves"].mean(0)
    return tuple(one.reshape(len(LINKS), settings, -1).swapaxes(0, 1) for one in (lifts, leaves))


@lru_cache(None)
def first_setting(folder: Path, tree: int) -> dict:
    """`apart` alone, and beside it D78's shorter lists."""
    lifts, leaves = mean_curves(folder, "grid", tree, len(GRID))
    read = [read_at_the_link(tree, *one) for one in zip(lifts, leaves)]
    found = smallest_strength(APARTS, read[:-1], stored_levels(tree)["lift"][NESTED])
    return {"strengths": Strengths(found["value"]), "link": found["link"], "reached": found["reached"], "stopped by": found["stopped by"],
            "grid": dict(zip(map(str, APARTS), read)), "without the longer cutting": read[-1]["nested lift"]}


@lru_cache(None)
def final_setting(folder: Path, tree: int) -> dict:
    """`close` is read only if `apart` is not enough."""
    first = first_setting(folder, tree)
    if first["reached"]:
        return first
    read = [read_at_the_link(tree, *one) for one in zip(*mean_curves(folder, "close", tree, len(CLOSES)))]
    found = smallest_strength(CLOSES, read, stored_levels(tree)["lift"][NESTED])
    stopped = first["stopped by"] if found["stopped by"] == THE_STRENGTHS else found["stopped by"]
    return first | {"strengths": Strengths(first["strengths"].apart, found["value"]), "link": found["link"], "reached": found["reached"], "stopped by": stopped,
                    "grid of close": dict(zip(map(str, CLOSES), read))}


def proof_of(folder: Path, tree: int) -> dict:
    """On new pools: both lifts and the sizes of the new lists, and the same for D78's. The chance levels are not shown here, because a test reads them."""
    found, stored, out = gathered(folder, dial_parts("proof", tree)), stored_levels(tree)["lift"], {}
    for n, kind in enumerate(LISTS):
        lifts, ratios = (found["own"] - found["dealt"])[:, n].mean(0), size_ratios(tree, found["leaves"][:, n].mean(0))
        off = [float(mine - goal) for mine, goal in zip(lifts, stored)]
        out[kind] = {"lifts": dict(zip(LISTINGS, lifts.tolist())), "off the stored lift": dict(zip(LISTINGS, off)), "sizes": ratios, "sizes hold": sizes_hold(ratios),
                     "holds": max(map(abs, off)) <= OFF_LIFT and sizes_hold(ratios)}
    return out


def settle(folder: Path) -> None:
    """dials.json: the strengths, and what set and proved them."""
    trees = {}
    for tree, label in enumerate(LABELS):
        found, proof = final_setting(folder, tree), proof_of(folder, tree)
        strengths, (one_cut, nested) = found["strengths"], stored_levels(tree)["lift"]
        trees[label] = {"apart": strengths.apart, "close": strengths.close, "link": found["link"], "captions_link": d78.stored_links(tree)[0], "reached": found["reached"],
                        "stopped_by": found["stopped by"] or (None if proof[NEW]["holds"] else THE_PROOF), "stored_lifts": {d78.ONE_CUT: one_cut, d78.NESTED: nested}, "proof": proof,
                        "grid": found["grid"], "grid_of_close": found.get("grid of close"),
                        "longer_cutting": {"with": found["grid"]["0.0"]["nested lift"], "without": found["without the longer cutting"]}}
    DIALS.write_text(json.dumps({"program": program_sha(), "trees": trees}, indent=1) + "\n")
    print(DIALS.read_text())


@lru_cache(1)
def dials() -> dict[str, dict]:
    found = json.loads(DIALS.read_text()) if DIALS.exists() else {}
    if found.get("program") != program_sha():
        sys.exit("dials.json is not there or was made by another version of this program")
    return found["trees"]


def setting_of(kind: int, tree: int) -> tuple[Strengths, float]:
    if LISTS[kind] == OLD:
        return old_setting(tree)
    found = dials()[LABELS[tree]]
    return Strengths(found["apart"], found["close"]), found["link"]


def new_strengths() -> dict[tuple, Strengths]:
    return {sizes_of(tree): setting_of(LISTS.index(NEW), tree)[0] for tree in range(3)}


# ---------------------------------------------------------------- part 1: tests that set nothing

def tree_row(pool: d77.Pool, rng, tree: int, kind: int) -> list[list]:
    strengths, link = setting_of(kind, tree)
    names, sizes = d77.texts(pool, rng, link, OWN), sizes_of(tree)
    return both_forms(pool, tree_groups(pool, names, sizes, tree_numbers(rng, names, sizes), strengths), sizes, strengths.longer)


def captions_row(pool: d77.Pool, rng, tree: int, number: int) -> list:
    return d77.row_lists(rng, d77.texts(pool, rng, d78.stored_links(tree)[0], OWN), d78.pool_place(tree).first, number)


def kept_pool(tree: int, number: int) -> dict:
    """D74's way on one pool: captions against each kind of tree in both forms. All four read the same random numbers."""
    pool = d77.made_up(np.random.default_rng([79, 7, 0, tree, number]), plan_of(tree))
    captions = captions_row(pool, np.random.default_rng([79, 7, 1, 0, tree, number]), tree, number)
    trees = [tree_row(pool, np.random.default_rng([79, 7, 1, 1, tree, number]), tree, kind) for kind in range(2)]
    found = [[d77.kept_leads(pool, [captions, row], np.random.default_rng([79, 7, 2, tree, number]), intervals=INTERVALS) for row in forms] for forms in trees]
    return {key: np.array([[one[key] for one in forms] for forms in found]) for key in ("leads", "ends")} | {"listed": np.array([len(forms[NESTED][0]) for forms in trees])}


class Planting:
    """D77's `Planting` for lists whose groups may overlap, as D74 had it: a list is a table of places and seats, and the drives change seats."""

    def __init__(self, pool: d77.Pool, rows: list, rng):
        drives, self.pool, self.ids = len(pool.pair), pool, d78.drive_names(pool)
        orders = [[rng.permutation(drives) for _ in rows[0]], [rng.permutation(drives)] * len(rows[1])]
        self.draws = [(rng.random(len(pool.column)), rng.permutation(drives), rng.permutation(drives)) for _ in rows]
        types = tuple(int(size) for size in np.bincount(pool.labels, pool.hits))
        self.lists = []
        for row, own in zip(rows, orders):
            tables = [table_of(pool, run) for run in row]
            self.lists.append([(table, d77.targets(tuple(int(size) for size in table.sum(1)), types), order) for table, order in zip(tables, own)])

    def tables(self, row: int, dose: float) -> list[np.ndarray]:
        """The row's lists at a dose, as (group, drive)."""
        (known, first, then), found = self.draws[row], []
        for table, target, order in self.lists[row]:
            occupant = d77.plant(table, target, self.pool.label_of_drive, (known < dose)[self.pool.pair], order, first, then)
            seated = np.empty_like(table)
            seated[:, occupant] = table
            found.append(seated)
        return found

    def row(self, row: int, dose: float) -> list[list]:
        return [[self.ids[group].tolist() for group in table] for table in self.tables(row, dose)]


def table_of(pool: d77.Pool, run) -> np.ndarray:
    """(group, drive): if the drive stands in the group."""
    if isinstance(run, np.ndarray):
        return np.asarray(run == np.arange(run.max() + 1)[:, None])
    table = np.zeros((len(run), len(pool.pair)), bool)
    for place, group in enumerate(run):
        table[place, [pool.index[name] for name in group]] = True
    return table


def knowing_pool(tree: int, kind: int, number: int, planting: bool) -> tuple[d77.Pool, list, list[int]]:
    """Captions and the nested list, drawn again while a list has fewer groups than there are types."""
    stream = [79, 8, int(planting), tree, number]
    pool = d77.made_up(np.random.default_rng([*stream, 0]), plan_of(tree))
    for again in range(1000):
        captions, own = (np.random.default_rng([*stream, 1, again, row]) for row in range(2))
        rows = [captions_row(pool, captions, tree, number), tree_row(pool, own, tree, kind)[NESTED]]
        if min(len(table_of(pool, run)) for run in d77.runs_of(rows)) >= len(pool.units):
            return pool, rows, stream
    raise d77.Stop("no such lists in 1,000 draws")


def smallest_dose(mean, goal: float) -> float:
    """The smallest hundredth whose mean score reaches the goal, by D74's halving. Not a number if a dose of 1 is too low."""
    if mean(100) < goal:
        return float("nan")
    low, high = 0, 100
    while high - low > 1:
        half = (low + high) // 2
        low, high = (low, half) if mean(half) >= goal else (half, high)
    return high / 100


CAPTIONS, TREE = 0, 1


def doses_part(folder: Path, tree: int, kind: int) -> list[dict]:
    """Of the captions if only they know something, then of the tree and of the captions if both do. From mean scores only."""
    plantings = []
    for number in range(DOSE_POOLS):
        pool, rows, stream = knowing_pool(tree, kind, number, True)
        plantings.append(Planting(pool, rows, np.random.default_rng([*stream, 2])))

    @lru_cache(None)
    def mean(row: int, hundredths: int) -> float:
        return float(np.mean([d76.point_scores(one.pool, [one.row(row, hundredths / 100)])[0][0] for one in plantings]))

    base = mean(TREE, 0)
    goals = ((CAPTIONS, LEAD), (TREE, TREE_LIFT), (CAPTIONS, TREE_LIFT + LEAD))
    return [{"doses": np.array([smallest_dose(lambda at: mean(row, at), base + more) for row, more in goals]), "without a signal": np.array([base, mean(CAPTIONS, 0)])}]


def knows_part(folder: Path, tree: int, kind: int) -> list[dict]:
    """(try, setting, 3): the lead with both ends, first if only the captions know something, then if both do. A dose that does not exist gives no lead."""
    alone, own, both = d77.loaded(folder, part_name("doses", tree, kind))["doses"][0]
    out = []
    for number in range(KNOWING_POOLS):
        pool, rows, stream = knowing_pool(tree, kind, number, False)
        leads = np.full((KNOWING_TRIES, 2, 3), np.nan)
        for n in range(KNOWING_TRIES):
            planted = Planting(pool, rows, np.random.default_rng([*stream, 2, n]))
            for setting, (mine, theirs) in enumerate(((alone, 0.0), (both, own))):
                if np.isfinite(mine + theirs):
                    leads[n, setting] = d76.measured(pool, [planted.row(CAPTIONS, mine), planted.row(TREE, theirs)], [(0, 1)])["leads"][0]
        out.append({"leads": leads})
    return out


# ---------------------------------------------------------------- part 2: D78's places with the new lists

def price_place(seeds: int, pairs: int) -> d78.Place:
    return with_strengths(d78.price_place(seeds, pairs), new_strengths(), PRICE)


def pool_place(number: int) -> d78.Place:
    return with_strengths(d78.pool_place(number), new_strengths(), SIX_POOLS)


def price_cells_of(folder: Path, seeds: int, pairs: int) -> dict[str, d78.Cell]:
    """D78's cells without its line with the very same names."""
    return d78.price_cells(gathered(folder, d78.plant_parts(seeds, pairs))["scores"].mean(0), side_line=False)


# ---------------------------------------------------------------- part 3: the best group chosen anew in every draw, or held

def free_and_held(shared, groups: np.ndarray, gaps: list[np.ndarray]) -> np.ndarray:
    """(free or held, list, draw): D76's `ranked_match`, and the same score if the best group of each type and place stays the one of draw 0, which is the pool as it stands."""
    total = np.zeros((2, len(groups) // SLOTS, groups.shape[1]))
    lists = np.arange(total.shape[1])
    for both, gap in zip(shared, gaps):
        overlap = np.divide(both, np.maximum(groups + gap - both, 1), dtype=float).reshape(-1, SLOTS, both.shape[1])
        best, chosen = np.zeros(overlap[:, 0].shape), np.zeros(len(lists), int)
        for place in range(SLOTS):
            np.maximum(best, overlap[:, place], out=best)
            chosen = np.where(overlap[:, place, 0] > overlap[lists, chosen, 0], place, chosen)
            total[0] += best
            total[1] += overlap[lists, chosen]
    return total / (SLOTS * len(gaps))


def scores_both_ways(pool: d77.Pool, rows: list, only_real: bool = False) -> list[np.ndarray]:
    """(row, draw), free and held. The captions' middle of six is taken anew in every draw both times."""
    with patch.object(d76, "ranked_match", free_and_held):
        both = pool.in_draws(*pool.drives_by_place(d77.runs_of(rows)), only_real)
    return [d76.middles(one, rows) for one in both]


def middle_above(score: np.ndarray) -> float:
    """How far the middle of the 95% interval lies above the value on the pool itself."""
    return float(np.percentile(score[1:], (2.5, 97.5)).mean() - score[0])


def lean_try(place: d78.Place, cells: dict[str, d78.Cell], attempt: int) -> dict:
    """For each cell the lead with its interval, both ends with the choice held, each row's own shift, and what it gains by choosing anew."""
    _, pool, rows, against = d78.rows_of(place, cells, attempt)
    free, held = scores_both_ways(pool, rows)
    ends = lambda score, pair: d67.views.contrast(score[pair[0]], score[pair[1]])
    leads = [ends(free, pair) for pair in against]
    return {"leads": np.array([[one["delta"], *one["interval"]] for one in leads]), "held": np.array([ends(held, pair)["interval"] for pair in against]),
            "row_shifts": np.array([[middle_above(free[row]) for row in pair] for pair in against]), "gains": np.array([[(free[row] - held[row])[1:].mean() for row in pair] for pair in against])}


def lean_names(number: int) -> list[str]:
    """The same score against both forms, then the cell nearest to the printed lead, all at the pool's own strength."""
    own = d78.STRENGTH[number]
    return [d78.name_of(NESTED, own, 0), d78.name_of(ONE_CUT, own, 0), d78.name_of(NESTED, own, d78.nearest_goal(d78.PRINTED[number][0]))]


def stored_d78() -> dict:
    return stored_file("d78-captions-against-a-tree")


def d78s_cells(cells: dict[str, d78.Cell], stored: dict[str, dict]) -> dict[str, d78.Cell]:
    """The cells with D78's stored links."""
    return {name: cell._replace(first=stored[name]["links"][0], second=stored[name]["links"][1], raised=stored[name]["tree_raised"], reachable=stored[name]["reachable"])
            for name, cell in cells.items()}


ANY_CURVES = np.linspace([0.05] * 3, [0.35] * 3, len(LINKS)).T


def lean_place(folder: Path, kind: int, number: int) -> tuple[d78.Place, dict[str, d78.Cell]]:
    if LISTS[kind] == NEW:
        cells = d78.pool_cells_of(folder, number)
        return pool_place(number), {name: cells[name] for name in lean_names(number)}
    cells = d78.pool_cells(number, ANY_CURVES)
    return d78.pool_place(number), d78s_cells({name: cells[name] for name in lean_names(number)}, stored_d78()["question_2"]["cells"][d78.TESTS[number]])


def lean_part(folder: Path, kind: int, number: int, block: int) -> list[dict]:
    place, cells = lean_place(folder, kind, number)
    return [lean_try(place, cells, attempt) for attempt in block_of(d78.BLOCK, block)]


# ---------------------------------------------------------------- parts: one file each

@lru_cache
def program_sha() -> str:
    """Of all that makes numbers, so that a change to the reading below does not throw the parts away."""
    return hashlib.sha256(Path(__file__).read_text().split("# " + "-" * 64 + " the reading")[0].encode()).hexdigest()


# D78's and D77's functions use the lists, the names, the sizes and the parts of this file.
d77_by_appearance, d78_listings = d77.by_appearance, d78.listings
d77.by_appearance, d77.program_sha = by_appearance, program_sha
d78.listings, d78.price_cells_of, d78.SIZES, d78.sizes_for_more_tries = listings, price_cells_of, PRICE_SIZES, lambda table: []
d77.MAKERS = {"grid": grid_part, "close": close_part, "proof": proof_part, "doses": doses_part, "knows": knows_part, "lean": lean_part,
              "kept": lambda folder, tree, block: [kept_pool(tree, number) for number in block_of(TEST_BLOCK, block)],
              "plant": lambda folder, seeds, pairs, block: d78.plantings_in_block(price_place(seeds, pairs), block),
              "count": lambda folder, seeds, pairs, block: d78.tries_in_block(price_place(seeds, pairs), price_cells_of(folder, seeds, pairs), block),
              "poolplant": lambda folder, number, block: d78.plantings_in_block(pool_place(number), block),
              "poolcount": lambda folder, number, block: d78.tries_in_block(pool_place(number), d78.pool_cells_of(folder, number), block)}


def kept_parts(tree: int) -> list[str]:
    return [part_name("kept", tree, block) for block in range(TEST_POOLS // TEST_BLOCK)]


def lean_parts(kind: int, number: int) -> list[str]:
    return [part_name("lean", kind, number, block) for block in range(d78.POOL_TRIES // d78.BLOCK)]


def test_stages() -> list[list[str]]:
    couples = [(tree, kind) for tree in range(3) for kind in range(2)]
    return [[*(part_name("doses", *couple) for couple in couples), *(part for tree in range(3) for part in kept_parts(tree))], [part_name("knows", *couple) for couple in couples]]


def lean_stage(kind: int) -> list[str]:
    return [part for number in range(len(d78.TESTS)) for part in lean_parts(kind, number)]


def answer_stages() -> list[list[str]]:
    """Part 2: the links first, then the counts."""
    sizes, numbers = [(seeds, pairs) for seeds, all_ in PRICE_SIZES.items() for pairs in all_], range(len(d78.TESTS) + len(d78.LINES))
    return [[*(part for number in numbers for part in d78.pool_plant_parts(number)), *(part for size in sizes for part in d78.plant_parts(*size))],
            [*(part for number in numbers for part in d78.pool_count_parts(number)), *(part for size in sizes for part in d78.count_parts(*size))]]


# ---------------------------------------------------------------- the checks that must hold first

TEST_STRENGTHS = Strengths(0.3, 0.5)


def of_every_tree(strengths: Strengths) -> dict[tuple, Strengths]:
    return {sizes_of(tree): strengths for tree in range(3)}


def test_pool(letter: int, number: int, link: float = 0.6) -> tuple:
    """A test pool of one of H28's three plans: the pool, its sizes, the names and the tree's random numbers."""
    pool, sizes, rng = d77.made_up(np.random.default_rng([7900, letter, 0, number]), plan_of(number % 3)), sizes_of(number % 3), np.random.default_rng([7900, letter, 1, number])
    names = d77.texts(pool, rng, link, OWN)
    return pool, sizes, names, tree_numbers(rng, names, sizes)


def comes_back(place: d78.Place, cells_of, stored: dict[str, dict], wanted: list[str], tries: int, plantings: int, question: int) -> dict:
    """This file's lists with all new things off, on D78's streams: the links, and every number of the wanted cells."""
    place = with_strengths(place, of_every_tree(AS_D78))
    planting = np.array([d78.one_planting(place, number)["scores"] for number in range(plantings)])
    planted = {name: cells_of(planting.mean(0))[name] for name in wanted}
    cells = d78s_cells(planted, stored)
    links = all(d78.same_numbers([planted[name].first, planted[name].second], stored[name]["links"]) for name in wanted)
    found = [d78.one_try(place, cells, attempt) for attempt in range(tries)]
    found = {key: np.array([one[key] for one in found]) for key in found[0]}
    same = {name: bool(d78.same_numbers(d78.counted(found, cells, name, planting, question), stored[name])) for name in wanted}
    return {"links": bool(links), "cells": same, "holds": bool(links and all(same.values()))}


def line_a() -> dict:
    """D78's stored cells: H28's five seeds, and 320 pairs with one seed."""
    stored, own = stored_d78(), d78.STRENGTH[0]
    three = [d78.name_of(NESTED, own, goal) for goal in (0, None, LEAD)]
    out = {"five seeds": comes_back(d78.pool_place(0), lambda curves: d78.pool_cells(0, curves), stored["question_2"]["cells"][d78.TESTS[0]], three, d78.POOL_TRIES, d78.POOL_PLANTING, 2),
           "320 pairs": comes_back(d78.price_place(1, 320), d78.price_cells, stored["question_1"]["sizes"][d78.OLD_CELL]["cells"], [*three, d78.name_of(NESTED, own, None, True)],
                                   d78.TRIES, d78.planting_pools(320), 1)}
    return out | {"holds": all(one["holds"] for one in out.values())}


CHANCES_AT_HALF = ((0.2866, 0.1346, 0.2342, 0.1126, 0.1499, 0.0821), (0.1540, 0.1257, 0.2297, 0.1718, 0.1611, 0.0717, 0.0861),
                   (0.1655, 0.0901, 0.2333, 0.0995, 0.0652, 0.0622, 0.1693, 0.0393, 0.0757))


def line_b() -> dict:
    """The plan's chances, and on 200 test pools the expected size of every leaf."""
    at_half = all(np.abs(counted_chances(sizes_of(tree), 0.5) - wanted).max() <= 5.1e-5 for tree, wanted in enumerate(CHANCES_AT_HALF))
    sums = max(abs(counted_chances(sizes_of(tree), apart).sum() - 1) for tree in range(3) for apart in APARTS)
    by_size = max(np.abs(counted_chances(sizes_of(tree), 0.0) - larger_sizes(sizes_of(tree)) / larger_sizes(sizes_of(tree)).sum()).max() for tree in range(3))
    gap, whole = 0.0, 0
    for number in range(200):
        pool, sizes, names, _ = test_pool(1, number)
        under = int(counted_names(pool, names, names.max() + 1)[names].sum())
        own, others, cut = leaf_chances(sizes, TEST_STRENGTHS.apart, len(names), under)
        if not cut:
            size = larger_sizes(sizes)
            gap, whole = max(gap, np.abs(under * own + (len(names) - under) * others - len(names) * size / size.sum()).max()), whole + 1
    return {"as the plan says": at_half, "largest gap of a sum": float(sums), "largest gap at apart 0": float(by_size), "pools without a cut chance": whole, "largest gap of a size": float(gap),
            "holds": bool(at_half and max(sums, by_size) <= 1e-12 and whole > 0 and gap <= 1e-9)}


def nested_faults(listed: list[np.ndarray]) -> int:
    """More than ten groups, an empty one, one twice, or two that overlap without one inside the other."""
    sets = [frozenset(one.tolist()) for one in listed]
    return (len(sets) > SLOTS) + (frozenset() in sets) + (len(set(sets)) < len(sets)) + any(a & b not in (frozenset(), a, b) for a in sets for b in sets)


def types_on_two_sides(pool: d77.Pool, names: Names, sizes: tuple, numbers: Numbers) -> int:
    """With `close` = 1: the types that a pair names and whose counted drives, but those in groups of one, stand on both sides of the first cut."""
    groups, sides, faults = tree_groups(pool, names, sizes, numbers, Strengths(TEST_STRENGTHS.apart, 1.0)), sides_of(sizes), 0
    larger = groups < len(larger_sizes(sizes))
    for kind in pool.types:
        mine = pool.counted & (pool.type == kind)
        if (mine & names.by_type).any():
            leaves = set(groups[mine & larger].tolist())
            faults += not any(leaves <= side for side in sides)
    return faults


def line_c() -> dict:
    """Lists on 200 test pools, and the types on one side."""
    faults, on_two_sides, short = 0, 0, 0
    for number in range(200):
        pool, sizes, names, numbers = test_pool(2, number)
        listed = nested_groups(tree_groups(pool, names, sizes, numbers, TEST_STRENGTHS), sizes, True)
        faults, short = faults + nested_faults(listed), short + (len(listed) < SLOTS)
        on_two_sides += types_on_two_sides(pool, names, sizes, numbers)
    return {"faults": int(faults), "types on two sides": int(on_two_sides), "lists under ten groups": short, "holds": faults == 0 and on_two_sides == 0}


def line_d() -> dict:
    """Leads and both ends beside H29's own reader, against both ways to list the new trees, on 20 test pools."""
    gap, leads = 0.0, 0
    for attempt in range(20):
        place = d78.pool_place(attempt // 2 % len(d78.TESTS)) if attempt % 2 else d78.price_place(6, 80)
        place = with_strengths(place, of_every_tree(TEST_STRENGTHS), tuple([7902, n] for n in range(4)))
        cells = {name: cell for name, cell in d78.price_cells(ANY_CURVES).items() if cell.strength == 1}
        _, pool, rows, against = d78.rows_of(place, cells, attempt)
        mine, weighted = d76.measured(pool, rows, against)["leads"], d67.read.weighted(pool.whole)
        for (a, b), lead in zip(against, mine):
            theirs = d67.read.lead(weighted, d78.as_names(pool, rows[a]), d78.as_names(pool, rows[b]), pool.units)
            gap, leads = max(gap, *np.abs(lead - [theirs["delta"], *theirs["interval"]])), leads + 1
    return {"leads": leads, "largest gap": float(gap), "holds": bool(gap <= 1e-12)}


def shuffled(table: np.ndarray, order: np.ndarray) -> np.ndarray:
    seated = np.empty_like(table)
    seated[:, order] = table
    return seated


def planting_faults(number: int) -> dict[str, int]:
    """On one test pool: the lists at dose 0, sizes and overlaps at three doses, and the one cut beside D77's planting."""
    pool, sizes, names, numbers = test_pool(4, number)
    captions = d77.row_lists(np.random.default_rng([7900, 4, 2, number]), names, d78.pool_place(number % 3).first, number)
    one_cut, nested = both_forms(pool, tree_groups(pool, names, sizes, numbers, TEST_STRENGTHS), sizes, True)
    if min(len(table_of(pool, run)) for run in (*captions, one_cut[0], nested[0])) < len(pool.units):
        return {}
    stream, faults = lambda: np.random.default_rng([7900, 4, 3, number]), {"dose 0": 0, "sizes and overlaps": 0, "unlike D77's": 0}
    mine, theirs, over_nested = Planting(pool, [captions, one_cut], stream()), d77.Planting(pool, [captions, one_cut], stream()), Planting(pool, [captions, nested], stream())
    for dose in (0, 0.37, 1):
        for row, old in enumerate(theirs.at((dose, dose))):
            faults["unlike D77's"] += sum(not np.array_equal(one, table_of(pool, run)) for one, run in zip(mine.tables(row, dose), old, strict=True))
            for table, (before, _, order) in zip(over_nested.tables(row, dose), over_nested.lists[row], strict=True):
                overlaps = lambda one: one.astype(int) @ one.T.astype(int)
                faults["sizes and overlaps"] += not np.array_equal(overlaps(table), overlaps(before))
                faults["dose 0"] += dose == 0 and not np.array_equal(table, shuffled(before, order))
    return faults


def line_e() -> dict:
    """Planting into a nested list, on 30 test pools."""
    found = [one for one in map(planting_faults, range(30)) if one]
    faults = {key: int(sum(one[key] for one in found)) for key in found[0]}
    return faults | {"pools": len(found), "holds": len(found) >= 20 and not any(faults.values())}


def slow_scores(pool: d77.Pool, groups: list[list[str]], weight: np.ndarray) -> tuple[float, float]:
    """One list's score in one draw, free and held, written out drive by drive."""
    weigh, plain, totals = lambda drives: sum(weight[pool.pair[drive]] for drive in drives), len, [0.0, 0.0]
    listed = [{pool.index[name] for name in group} for group in groups] + [set()] * (SLOTS - len(groups))
    match = lambda group, own, size: size(group & own) / size(group | own) if size(group & own) else 0.0
    for unit in range(len(pool.units)):
        own = set(np.flatnonzero(pool.label_of_drive == unit).tolist())
        for places in range(1, SLOTS + 1):
            shown = listed[:places]
            standing = [match(group, own, plain) for group in shown]
            totals[0] += max(match(group, own, weigh) for group in shown)
            totals[1] += match(shown[standing.index(max(standing))], own, weigh)
    return totals[0] / (SLOTS * len(pool.units)), totals[1] / (SLOTS * len(pool.units))


def line_f() -> dict:
    """The held choice on 20 test pools, and one small list beside the slow way in 40 draws."""
    alike, above, free_gap = 0.0, -1.0, 0.0
    for number in range(20):
        pool, sizes, names, numbers = test_pool(5, number)
        rows = [d77.row_lists(np.random.default_rng([7900, 5, 2, number]), names, d78.pool_place(number % 3).first, number), *both_forms(pool, tree_groups(pool, names, sizes, numbers, TEST_STRENGTHS), sizes, True)]
        (once, still), (free, held) = scores_both_ways(pool, rows, True), scores_both_ways(pool, rows)
        alike, above = max(alike, np.abs(once - still).max(), np.abs(held[:, 0] - free[:, 0]).max()), max(above, (held - free).max())
        free_gap = max(free_gap, np.abs(free - d76.middles(pool.in_draws(*pool.drives_by_place(d77.runs_of(rows))), rows)).max())
    slow = np.array([slow_scores(pool, rows[2][0], pool.weights[:, draw].astype(float)) for draw in range(40)]).T
    gap = np.abs(slow - np.array([free[2, :40], held[2, :40]])).max()
    return {"largest gap with every pair once": float(alike), "largest held minus free": float(above), "largest gap from the scorer": float(free_gap), "largest gap from the slow way": float(gap),
            "held is another score": bool(np.abs(free - held).max() > 1e-6), "holds": bool(max(alike, above, free_gap, gap) <= 1e-12 and np.abs(free - held).max() > 1e-6)}


CHECKS = {"a": line_a, "b": line_b, "c": line_c, "d": line_d, "e": line_e, "f": line_f}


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
        sys.exit("the six checks have not all held with this program, so no other part runs")
    return found


def forecast() -> dict[str, float]:
    """Minutes on one process, from a few tries with test numbers. It prints seconds and no count."""
    def minutes(work_once, wanted: int, times: int = 4) -> float:
        start = time.monotonic()
        for number in range(times):
            work_once(number)
        return (time.monotonic() - start) / times * wanted / 60

    roots, out = tuple([7905, n] for n in range(4)), {}
    trees = lambda n, tree: lifts_of_trees(tree, 10 ** 6 + n, 7905, [(strengths, link) for link in LINKS for strengths in GRID])
    out["part 1, grid"] = sum(minutes(lambda n: trees(n, tree), DIAL_POOLS) for tree in range(3))
    for seeds, all_ in PRICE_SIZES.items():
        places = [with_strengths(d78.price_place(seeds, pairs), of_every_tree(TEST_STRENGTHS), roots) for pairs in all_]
        out[f"price, {seeds} seeds"] = sum(minutes(lambda n: d78.one_try(place, d78.price_cells(ANY_CURVES, side_line=False), n), d78.TRIES)
                                           + minutes(lambda n: d78.one_planting(place, n), d78.planting_pools(place.where[2])) for place in places)
    for number in range(len(d78.TESTS) + len(d78.LINES)):
        place = with_strengths(d78.pool_place(number), of_every_tree(TEST_STRENGTHS), roots)
        cells = d78.pool_cells(number, ANY_CURVES)
        out[d78.title(number)] = minutes(lambda n: d78.one_try(place, cells, n), d78.POOL_TRIES, 20) + minutes(lambda n: d78.one_planting(place, n), d78.POOL_PLANTING, 20)
        if number < len(d78.TESTS):
            three = {name: cells[name] for name in lean_names(number)}
            out["part 3"] = out.get("part 3", 0) + 2 * minutes(lambda n: lean_try(place, three, n), d78.POOL_TRIES, 20)
    out = {name: round(found, 1) for name, found in out.items()}
    return out | {"together, without the proof and the seven tests": round(sum(out.values()), 1)}


# ---------------------------------------------------------------- the reading: the seven tests

REDRAWS, SETS = 2000, 10_000
PASSES, FAILS, CANNOT = "matched, and passes", "matched, but fails", "cannot be matched"
LUCK, AT_LINE, VARY_MORE = "luck could do it", "at the line", "sizes vary more than D78's"
SHARE, SPREAD, MEAN = "share", "spread", "mean"
NAMED_LINE = 1


class Measure(NamedTuple):
    """One number of a line: what was stored for the three pools, one value a made-up pool for each tree, and between which limits it must lie."""
    name: str
    how: str           # a share of tries, a spread (the values are variances), or a mean. The last two are held against the stored number as made-up / stored
    stored: list[float]
    pools: list[np.ndarray]
    average: tuple[float, float]
    each: tuple[float, float] | None = None
    tries: int = 0     # behind each pool's share

    def over(self, tree: int) -> float:
        return 1.0 if self.how == SHARE else self.stored[tree]

    def values(self, pools: list[np.ndarray]) -> np.ndarray:
        """One value a tree, from the last axis of its pools."""
        root = np.sqrt if self.how == SPREAD else lambda value: value
        return np.array([root(one.mean(-1)) / self.over(tree) for tree, one in enumerate(pools)])

    @property
    def real(self) -> float:
        return float(np.mean(self.stored)) if self.how == SHARE else 1.0

    def scatter(self, tree: int) -> float:
        """The standard deviation between the pools of a tree. For a share the luck of a pool's few tries is taken off."""
        one = self.pools[tree]
        if self.how == SHARE:
            return float(max(one.var(ddof=1) - (one * (1 - one) / (self.tries - 1)).mean(), 0) ** 0.5)
        return float((np.sqrt(one) if self.how == SPREAD else one).std(ddof=1) / self.over(tree))


def inside(value: float, limits: tuple[float, float]) -> bool:
    return bool(limits[0] <= value <= limits[1])


def luck_range(made_up: float, scatters: list[float]) -> dict:
    """How far luck reaches if the three pools count as one, and if they count as three."""
    one, three = 1.96 * float(np.mean(scatters)), 1.96 * float(np.sum(np.square(scatters)) ** 0.5) / 3
    return {"range": [made_up - one, made_up + one], "range_for_three_pools": [made_up - three, made_up + three]}


def read_measure(one: Measure, stream: list[int]) -> dict:
    values, scatters = one.values(one.pools), [one.scatter(tree) for tree in range(3)]
    average, rng = float(values.mean()), np.random.default_rng([79, 9, 0, *stream])
    redrawn = one.values([pool[rng.integers(len(pool), size=(REDRAWS, len(pool)))] for pool in one.pools])
    crossed = [limit for limit in one.average if inside(limit, tuple(np.percentile(redrawn.mean(0), (2.5, 97.5))))]
    crossed += [limit for limit in one.each or () for tree in range(3) if inside(limit, tuple(np.percentile(redrawn[tree], (2.5, 97.5))))]
    luck = luck_range(average, scatters)
    return {"stored": one.stored, "made_up": [float(value * one.over(tree)) for tree, value in enumerate(values)], "against_the_limits": values.tolist(), "average": average, "limits": one.average,
            "limits_of_each": one.each, "passes": inside(average, one.average) and all(inside(value, one.each) for value in values if one.each), AT_LINE: bool(crossed), "scatter": scatters,
            "luck": luck, "real": one.real, LUCK: inside(one.real, tuple(luck["range"])), "luck_as_three_pools": inside(one.real, tuple(luck["range_for_three_pools"]))}


CLOSE, EACH = (1 / d77.CLOSE, d77.CLOSE), (1 / d77.EACH_CLOSE, d77.EACH_CLOSE)
D74_FORMS = {NESTED: "as printed", ONE_CUT: "separate"}


def d74_kept(tree: int, form: int) -> dict[str, float]:
    """D74's stored counts without a signal and with whole pairs."""
    found = next(one for one in stored_file("d74-false-winners-equal-lists")["comparisons"]
                 if (one["pool"], one["first"], one["second"], one["form"]) == (LABELS[tree], "caption", "B3_behaviour", D74_FORMS[form]))["counts"]["no signal, pairs kept"]["own"]
    return {"captions": found["first"] / 1000, "half_width": found["half_width"], "spread": d77.spread_of(found), "mean_lead": found["mean_lead"]}


def d74_found(tree: int, setting: str) -> dict:
    return next(one for one in stored_file("d74-false-winners-equal-lists")["planted"] if (one["pool"], one["form"], one["sizes"], one["setting"]) == (LABELS[tree], "as printed", "own", setting))["found"]


SETTINGS = ("one knows, +0.05", "both know, +0.05")


def measures(folder: Path, kind: int) -> dict[int, list[Measure]]:
    """The seven lines of one kind of lists."""
    kept, proof = ([gathered(folder, parts(tree)) for tree in range(3)] for parts in (kept_parts, lambda tree: dial_parts("proof", tree)))
    stored = {form: [d74_kept(tree, form) for tree in range(3)] for form in (NESTED, ONE_CUT)}
    real = lambda form, key: [one[key] for one in stored[form]]
    ends, leads = [one["ends"][:, kind] for one in kept], [one["leads"][:, kind] for one in kept]
    spread = lambda form: Measure(f"spread, {LISTINGS[form]}", SPREAD, real(form, "spread"), [one[:, form].var(-1, ddof=1) for one in leads], CLOSE, EACH)
    half = lambda form: Measure(f"half width, {LISTINGS[form]}", MEAN, real(form, "half_width"), [(one[:, form, :, 1] - one[:, form, :, 0]).mean(-1) / 2 for one in ends], CLOSE, EACH)
    chance = lambda form: Measure(f"chance level, {LISTINGS[form]}", MEAN, [stored_levels(tree)["chance"][form] for tree in range(3)], [one["dealt"][:, kind, form] for one in proof], CLOSE, EACH)
    named, wins = float(np.mean(real(NESTED, "captions"))), [d76.above_zero(one[:, NESTED, :, 0]).mean(-1) for one in ends]
    lines = {NAMED_LINE: [Measure("captions named, no signal", SHARE, real(NESTED, "captions"), wins, (named / 2, named * 2), None, INTERVALS)], 2: [spread(NESTED)], 3: [half(NESTED)],
             4: [spread(ONE_CUT), half(ONE_CUT)], 7: [chance(NESTED), chance(ONE_CUT)]}
    planted = [d77.loaded(folder, part_name("knows", tree, kind))["leads"] for tree in range(3)]
    for n, setting in enumerate(SETTINGS):
        finds = [d74_found(tree, setting)["first"] / 1000 for tree in range(3)]
        lines[5 + n] = [Measure(setting, SHARE, finds, [d76.above_zero(one[:, :, n, 1]).mean(-1) for one in planted], (np.mean(finds) - 0.1, np.mean(finds) + 0.1), None, KNOWING_TRIES)]
    return dict(sorted(lines.items()))


def read_lines(folder: Path, kind: int) -> dict[str, dict]:
    out = {}
    for line, of_line in measures(folder, kind).items():
        read = {one.name: read_measure(one, [kind, line, n]) for n, one in enumerate(of_line)}
        failed = [one for one in read.values() if not one["passes"]]
        out[str(line)] = {"passes": not failed, AT_LINE: any(one[AT_LINE] for one in read.values()), LUCK: bool(failed) and all(one[LUCK] for one in failed), "measures": read}
    return out


def beside_a_line(nested: np.ndarray, one_cut: np.ndarray) -> float:
    """The scatter of what is left of the nested lift after a straight line on the one-cut lift of the same pools."""
    left = nested - np.polyval(np.polyfit(one_cut, nested, 1), one_cut)
    return float(left.std(ddof=2))


def read_lifts(folder: Path, kind: int) -> dict:
    """The mean nested lift of the three trees beside the stored one, and how far luck reaches."""
    lifts = [(one["own"] - one["dealt"])[:, kind] for one in (gathered(folder, dial_parts("proof", tree)) for tree in range(3))]
    made, real = [float(one[:, NESTED].mean()) for one in lifts], float(np.mean([stored_levels(tree)["lift"][NESTED] for tree in range(3)]))
    kinds = {"beside the one-cut lift": [beside_a_line(one[:, NESTED], one[:, ONE_CUT]) for one in lifts], "plain": [float(one[:, NESTED].std(ddof=1)) for one in lifts]}
    luck = {name: {"scatter": scatters} | luck_range(float(np.mean(made)), scatters) for name, scatters in kinds.items()}
    return {"made_up": made, "average": float(np.mean(made)), "real": real, "luck": luck, LUCK: inside(real, tuple(luck["beside the one-cut lift"]["range"])),
            "luck_on_the_plain_reading": inside(real, tuple(luck["plain"]["range"]))}


def size_scatter(folder: Path, tree: int) -> dict[str, dict]:
    """The standard deviation of the size of each known group, for the new lists and for D78's."""
    leaves, out = gathered(folder, dial_parts("proof", tree))["leaves"], {}
    for name, (group, known) in stored_groups(tree).items():
        if known:
            new, old = (leaves[:, kind][:, group].sum(-1) for kind in range(2))
            out[name] = {"mean": [float(new.mean()), float(old.mean())], "standard_deviation": [float(new.std(ddof=1)), float(old.std(ddof=1))], "times": float(new.std(ddof=1) / old.std(ddof=1))}
    return out


VARIES_MORE = 1.3


def beside(folder: Path, kind: int) -> dict:
    """What is printed without a word."""
    kept, proof = ([gathered(folder, parts(tree)) for tree in range(3)] for parts in (kept_parts, lambda tree: dial_parts("proof", tree)))
    planted, doses = ([d77.loaded(folder, part_name(what, tree, kind)) for tree in range(3)] for what in ("knows", "doses"))
    return {"mean_lead_without_a_signal": {form: {"made_up": [float(one["leads"][:, kind, n].mean()) for one in kept], "stored": [d74_kept(tree, n)["mean_lead"] for tree in range(3)]}
                                           for n, form in enumerate(LISTINGS)},
            "order_free_lift": {"made_up": [float(one["top10"][:, kind, NESTED].mean()) for one in proof], "stored": [stored_levels(tree, "top10")["lift"][NESTED] for tree in range(3)]},
            "names_with_a_chance_cut_to_0": [float(one["cut"][:, kind, 1].sum() / one["cut"][:, kind, 0].sum()) for one in proof],
            "lists_under_ten_groups": [float((one["listed"][:, kind] < SLOTS).mean()) for one in proof],
            "true_lead_when_planted": {setting: {"made_up": [float(one["leads"][:, :, n, 0].mean()) for one in planted], "stored": [d74_found(tree, setting)["mean_lead"] for tree in range(3)]}
                                       for n, setting in enumerate(SETTINGS)}, "doses": [one["doses"][0].tolist() for one in doses]}


def lift_at_the_line(trees: dict[str, dict]) -> list[str]:
    return [f"{label}, {form}" for label, one in trees.items() for form, off in one["proof"][NEW]["off the stored lift"].items() if 0.004 <= abs(off) <= 0.006]


def part_1_word(trees: dict[str, dict], failed: list[str]) -> str:
    if any(one["stopped_by"] for one in trees.values()):
        return CANNOT
    return FAILS if failed else PASSES


def part_1(folder: Path) -> dict:
    trees, lines = dials(), {kind: read_lines(folder, n) for n, kind in enumerate(LISTS)}
    lifts, scatter = {kind: read_lifts(folder, n) for n, kind in enumerate(LISTS)}, {label: size_scatter(folder, tree) for tree, label in enumerate(LABELS)}
    failed = {kind: [line for line, one in lines[kind].items() if not one["passes"]] for kind in LISTS}
    wider = [f"{label}, {group}" for label, groups in scatter.items() for group, one in groups.items() if one["times"] > VARIES_MORE]
    named = lines[NEW][str(NAMED_LINE)]["measures"]["captions named, no signal"]
    return {"word": part_1_word(trees, failed[NEW]), "failed": failed, "stopped_by": {label: one["stopped_by"] for label, one in trees.items()},
            "marks": {AT_LINE: [f"line {line}" for line, one in lines[NEW].items() if one[AT_LINE]] + lift_at_the_line(trees), LUCK: {kind: [line for line in failed[kind] if lines[kind][line][LUCK]] for kind in LISTS},
                      f"{LUCK}, D78's lift": lifts[OLD][LUCK], VARY_MORE: wider}, "times_as_often_as_on_the_real_drives": named["average"] / named["real"],
            "lines": lines, "lifts": lifts, "size_scatter": scatter, "beside": {kind: beside(folder, n) for n, kind in enumerate(LISTS)}}


# ---------------------------------------------------------------- part 2 beside D78

KNOWS_MORE, LINK_MOVED, UNLIKE_SCORE = "the tree knows more", "behaviour's link moved", "behaviour scores unlike the printed score"
PRINTED_SCORES = {3: 0.072, 4: 0.131, 5: 0.029}  # behaviour's, from the paper and docs/research/comparison-table.md
NO_WORD, HURT = "no word, the tree knows more", 0.005


def pool_counts(folder: Path, number: int) -> dict[str, dict]:
    """D78's counts. Where no captions lead by the goal nearest to the printed lead, the width of the interval is read from the captions that name all pairs, as they were run."""
    cells = d78_pool_counts(folder, number)
    if number < len(d78.TESTS) and not cells[name := lean_names(number)[2]]["reachable"]:
        lead, low, high = gathered(folder, d78.pool_count_parts(number))["leads"][:, list(cells).index(name)].T
        cells[name] |= {"mean_lead": float(lead.mean()), "half_width_middle_95": np.percentile((high - low) / 2, (2.5, 97.5)).tolist()}
    return cells


d78_pool_counts, d78.pool_counts = d78.pool_counts, pool_counts


def two_shares(new: int | None, old: int | None, tries: int) -> dict:
    """A count of D79 and of D78 of the same number of tries, and if their exact 95% intervals lie apart. None: a lead that cannot be reached."""
    if None in (new, old):
        return {"new": new, "d78": old, "tries": tries, "differ": False}
    (low, high), (old_low, old_high) = d63.interval(new, tries), d63.interval(old, tries)
    return {"new": new, "d78": old, "tries": tries, "differ": bool(high < old_low or old_high < low)}


def word_where_the_tree_knows_more(word: str, tree_score: float, old_score: float, knows_more: bool) -> str:
    """D78's word for the captions stays if the features did not hurt the tree. The other words would say nothing about the form."""
    if not knows_more:
        return word
    return word if word == d78.NAMES_CAPTIONS and tree_score >= old_score - HURT else NO_WORD


def beside_d78(cells: dict[str, dict], old: dict[str, dict]) -> dict[str, dict]:
    """Every cell that both have: who is named, with D78's count beside it, and the exaggeration."""
    out, share = {}, lambda one, way: one[way]["captions"] if one["reachable"] else None
    for name, cell in cells.items():
        both = cell, old[name]
        out[name] = {way: two_shares(*(share(one, way) for one in both), cell["tries"]) for way in ("moved", "as_is")}
        out[name] |= {"exaggeration": [one.get("exaggeration", {}).get("factor") for one in both], "tree_score": [one["scores"][1] if one["reachable"] else None for one in both]}
    return out


def same_knowledge_of_the_price(found: dict, old: dict, knows_more: bool) -> dict:
    """D78's one word for each strength, if all four cells may keep it."""
    out = {}
    for form in range(2):
        for strength in range(3):
            known, name = f"{KNOWN[strength]:.0%}", d78.name_of(form, strength, None)
            reading = found["forms"][LISTINGS[form]]["same_knowledge"][known]
            words = {word_where_the_tree_knows_more(reading["word"], found["sizes"][where]["cells"][name]["scores"][1], old["sizes"][where]["cells"][name]["scores"][1], knows_more)
                     for where in reading["cells"]}
            out[f"{LISTINGS[form]}, {known}"] = NO_WORD if len(words) > 1 else words.pop()
    return out


def pool_marks(folder: Path, number: int, cells: dict[str, dict], old: dict[str, dict], knows_more: bool) -> dict:
    """The marks that D79 adds to a pool."""
    own = d78.STRENGTH[number]
    name, nothing = d78.name_of(NESTED, own, None), d78.name_of(NESTED, 0, None)
    word = word_where_the_tree_knows_more(d78.knowledge(cells[name])["word"], cells[name]["scores"][1], old[name]["scores"][1], knows_more)
    out = {"same_knowledge": word, "marks": [KNOWS_MORE] * knows_more, "score_without_names": {"new": cells[nothing]["scores"][1], "d78": old[nothing]["scores"][1]}}
    if number < 3:
        out["marks"] += [LINK_MOVED] * moved_link(dials()[LABELS[number]]["link"])
    else:
        scores = gathered(folder, d78.pool_count_parts(number))["scores"][:, list(d78.pool_cells_of(folder, number)).index(name), 1]
        middle = np.percentile(scores, (2.5, 97.5)).tolist()
        out |= {"printed_score": PRINTED_SCORES[number], "scores_middle_95": middle, "mean_score": float(scores.mean())}
        out["marks"] += [UNLIKE_SCORE] * (not inside(PRINTED_SCORES[number], tuple(middle)))
    return out


def moved_link(link: float) -> bool:
    return abs(link - KNOWN[1]) < abs(link - KNOWN[2])


def part_2(folder: Path, first: dict) -> dict:
    """D78's own reading of both questions. Its words may be used only if part 1 passed."""
    price, pools, old = d78.question_1(folder), d78.question_2(folder), stored_d78()
    knows_more = any(one["apart"] or one["close"] for one in dials().values())
    added = {name: pool_marks(folder, number, pools["cells"][name], old["question_2"]["cells"][name], knows_more) for number, name in enumerate(d78.TESTS)}
    return {"words_may_be_used": first["word"] == PASSES, "times_as_often_as_on_the_real_drives": first["times_as_often_as_on_the_real_drives"], "price": price, "pools": pools,
            "same_knowledge_of_the_price": same_knowledge_of_the_price(price, old["question_1"], knows_more), "added_to_the_pools": added,
            "beside_d78": {"pools": {name: beside_d78(cells, old["question_2"]["cells"][name]) for name, cells in pools["cells"].items()},
                           "price": {where: beside_d78(one["cells"], old["question_1"]["sizes"][where]["cells"]) for where, one in price["sizes"].items()}}}


# ---------------------------------------------------------------- part 3: the words

NO_SHIFT, YES, NO, PARTLY = "no shift to explain", "yes, the new choice makes the shift", "no", "partly"
AND_MORE = " and more than the whole of it"
MAKES, DOES_NOT, ON_SOME, NO_LEAN_WORD = "the shift makes the lean", "it does not", "on some pools", "no word, fewer than four pools lean"
NOT_SEEN = "the printed intervals do not show this shift"
SHIFT = 0.005


def shift_word(free: float, held: float) -> str:
    if free <= SHIFT:
        return NO_SHIFT
    share = held / free
    if share < -1 / 3:
        return YES + AND_MORE
    return YES if share <= 1 / 3 else NO if share >= 2 / 3 else PARTLY


def shift_at_the_line(free: np.ndarray, held: np.ndarray, word: str) -> bool:
    """`free` and `held` are the redrawn values."""
    reach = lambda values: tuple(np.percentile(values, (2.5, 97.5)))
    return inside(SHIFT, reach(free)) or (word != NO_SHIFT and any(inside(limit, reach(held / free)) for limit in (-1 / 3, 1 / 3, 2 / 3)))


def lean_word(before: list[bool], after: list[bool]) -> str:
    """How many of the pools that lean towards the captions still do so with centred intervals."""
    at_first = sum(before)
    if at_first < 4:
        return NO_LEAN_WORD
    left = sum(one and other for one, other in zip(before, after))
    return MAKES if left <= 1 else DOES_NOT if left >= at_first - 1 else ON_SOME


def leans_to_captions(who: dict[str, int]) -> bool:
    return d78.leans(who) and who["captions"] > who["tree"]


def named_three_ways(tries: dict, column: int) -> dict[str, dict]:
    """Who is named at the same score with the interval as it is, centred on the lead, and with the choice held. Each as it stands and moved to a mean lead of 0."""
    lead, low, high = tries["leads"][:, column].T
    middle, out = (low + high) / 2 - lead, {}
    for way, (below, above) in {"as it is": (low, high), "centred": (low - middle, high - middle), "held": tuple(tries["held"][:, column].T)}.items():
        as_is, moved = d78.who_is_named(below, above), d78.who_is_named(below - lead.mean(), above - lead.mean())
        out[way] = {"as_is": as_is, "moved": moved, "word": d78.settled(*(d78.fairness_of_both(who, len(lead)) for who in (moved, as_is))), "leans to the captions": leans_to_captions(moved)}
    return out


def shifts(tries: dict, column: int) -> tuple[np.ndarray, np.ndarray]:
    """In every try: how far the middle of the interval lies above the lead, free and held."""
    lead, low, high = tries["leads"][:, column].T
    return (low + high) / 2 - lead, tries["held"][:, column].mean(1) - lead


def printed_shifts() -> list[float]:
    return [(low + high) / 2 - lead for lead, low, high in d78.PRINTED]


def shift_of_a_form(found: list[dict], column: int, stream: list[int]) -> dict:
    """Both mean shifts over the six pools, their word, and what stands beside them."""
    each, rng = [shifts(tries, column) for tries in found], np.random.default_rng([79, 9, 1, *stream])
    free, held = (float(np.mean([one[way].mean() for one in each])) for way in range(2))
    drawn_again = [rng.integers(len(one[0]), size=(REDRAWS, len(one[0]))) for one in each]
    redrawn = [np.mean([one[way][again].mean(1) for one, again in zip(each, drawn_again)], axis=0) for way in range(2)]
    word, named = shift_word(free, held), {name: named_three_ways(tries, column) for name, tries in zip(d78.TESTS, found)}
    by_pool = {name: {"free": float(one[0].mean()), "held": float(one[1].mean()), "rows": tries["row_shifts"][:, column].mean(0).tolist(), "gains": tries["gains"][:, column].mean(0).tolist()}
               for name, one, tries in zip(d78.TESTS, each, found)}
    leaning = [[ways[way]["leans to the captions"] for ways in named.values()] for way in ("as it is", "centred")]
    return {"S": free, "H": held, "word": word, AT_LINE: shift_at_the_line(*redrawn, word), "lean": lean_word(*leaning), "by_pool": by_pool, "named": named}


def printed_against_the_shift(found: list[dict], stream: list[int]) -> dict:
    """One try from each pool's cell nearest to the printed lead, 10,000 times: how often the mean shift is as low as the printed one."""
    each, printed, rng = [shifts(tries, 2)[0] for tries in found], float(np.mean(printed_shifts())), np.random.default_rng([79, 9, 2, *stream])
    sets = np.mean([one[rng.integers(len(one), size=SETS)] for one in each], axis=0)
    share = float((sets <= printed).mean())
    return {"printed": printed, "by_pool": [float(one.mean()) for one in each], "share_as_low": share, "mark": [NOT_SEEN] * (share < 0.025)}


def as_stored(number: int, tries: dict) -> bool:
    """If the counts and the shift of D78's three cells come back."""
    names, stored = lean_names(number), stored_d78()["question_2"]["cells"][d78.TESTS[number]]
    return all(d78.same_numbers({"as_is": d78.who_is_named(*tries["leads"][:, n, 1:].T), "middle_minus_lead": float(shifts(tries, n)[0].mean())},
                                {key: stored[name][key] for key in ("as_is", "middle_minus_lead")}) for n, name in enumerate(names))


def part_3(folder: Path, kind: int) -> dict:
    found = [gathered(folder, lean_parts(kind, number)) for number in range(len(d78.TESTS))]
    if LISTS[kind] == OLD and not all(as_stored(number, tries) for number, tries in enumerate(found)):
        sys.exit("D78's stored counts did not come back in part 3")
    return {"nested": shift_of_a_form(found, 0, [kind, 0]), "one cut": shift_of_a_form(found, 1, [kind, 1]), "printed": printed_against_the_shift(found, [kind])}


# ---------------------------------------------------------------- the commands, results.json and the tables

def there(folder: Path, stages: list[list[str]]) -> bool:
    return all(file_of(folder, part).exists() for stage in stages for part in stage)


def run_dials(folder: Path, half: int) -> None:
    require_check(folder)
    d77.run_stages(folder, half, [[part for tree in range(3) for part in dial_parts("grid", tree)], []])
    short = [tree for tree in range(3) if not first_setting(folder, tree)["reached"]]
    d77.run_stages(folder, half, [[part for tree in short for part in dial_parts("close", tree)], [part for tree in range(3) for part in dial_parts("proof", tree)], []])


def run_tests(folder: Path, half: int) -> None:
    require_check(folder)
    dials()
    d77.run_stages(folder, half, [*test_stages(), []])


def work(folder: Path, half: int) -> None:
    require_check(folder)
    stages = [lean_stage(LISTS.index(OLD)), []]
    if part_1(folder)["word"] != CANNOT:
        links, counts = answer_stages()
        stages = [links, [*counts, *lean_stage(LISTS.index(NEW)), *stages[0]], []]
    d77.run_stages(folder, half, stages)


def write(folder: Path) -> None:
    checks, first = require_check(folder), part_1(folder)
    result = {"plan": "docs/research/experiments/d79-nested-lists-like-the-real-ones/protocol.md", "plan_commits": ["4c59c984", "30ee543d"], "label": "post hoc, on made-up pools and stored totals only",
              "program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "program_sha256_of_all_that_makes_numbers": program_sha(), "checks": checks, "dials": dials(), "part_1": first,
              "part_2": None, "part_3": {}}
    if first["word"] != CANNOT and there(folder, answer_stages()):
        result["part_2"] = part_2(folder, first)
    for kind, name in enumerate(LISTS):
        if there(folder, [lean_stage(kind)]):
            result["part_3"][name] = part_3(folder, kind)
    RESULTS.write_text(json.dumps(result) + "\n")
    print(tables(result))


shown = d78.shown


def lines_table(first: dict) -> str:
    rows = []
    for kind, lines in first["lines"].items():
        for line, one in lines.items():
            for name, read in one["measures"].items():
                rows.append([kind, line, name, shown(read["stored"]), shown(read["made_up"]), f"{read['average']:.3f} in {read['limits'][0]:.3f} to {read['limits'][1]:.3f}", "passes" if read["passes"] else "fails",
                             AT_LINE * read[AT_LINE], f"{read['luck']['range'][0]:.3f} to {read['luck']['range'][1]:.3f}", f"{read['real']:.3f}"])
    return d76.markdown(["Lists", "Line", "What", "Stored, P5, P3, P2", "Made up", "Average and its limits", "", "Mark", "Luck range", "Real average"], rows)


def grid_table(trees: dict, key: str) -> str:
    rows = [[label, value, f"{one['link']:.3f}", f"{one['nested lift']:.4f}", f"{found['stored_lifts'][d78.NESTED]:.4f}", "yes" if one["sizes hold"] else "no", ", ".join(f"{name}: {ratio:.2f}" for name, ratio in one["sizes"].items())]
            for label, found in trees.items() for value, one in (found[key] or {}).items()]
    return d76.markdown(["Tree", "Value", "Link", "Nested lift", "Stored", "Sizes hold", "Mean sizes over the stored shares"], rows)


def proof_table(trees: dict) -> str:
    rows = [[label, kind, f"{found['apart']:.3f}, {found['close']:.3f}, {found['link']:.3f}" if kind == NEW else "", shown(one["lifts"].values()), shown(found["stored_lifts"].values()), "yes" if one["holds"] else "no", str(found["stopped_by"])]
            for label, found in trees.items() for kind, one in found["proof"].items()]
    return d76.markdown(["Tree", "Lists", "apart, close, link", "Lifts, one cut and nested", "Stored", "Holds", "Stopped by"], rows)


def six_pools_table(second: dict) -> str:
    """Captions named, new / D78's, in percent. A star marks two shares that differ."""
    rows, words = [], second["words_may_be_used"]
    for number, pool in enumerate(d78.TESTS):
        cells, own, read = second["beside_d78"]["pools"][pool], d78.STRENGTH[number], second["pools"]["pools"][pool]
        both = lambda goal, form=NESTED, way="moved": as_shares(cells[d78.name_of(form, own, goal)], way)
        factors = [cells[d78.name_of(NESTED, own, goal)]["exaggeration"] for goal in d78.FINDABLE]
        rows.append([pool, both(0), *(both(goal) for goal in d78.FINDABLE), both(None, way="as_is"), both(0, ONE_CUT), "; ".join(shown(pair, 2) for pair in factors),
                     f"{read['word_at_the_same_score']}, {read['word_at_0.05']}" if words else "", ", ".join([*read["marks"], *second["added_to_the_pools"][pool]["marks"]])])
    return d76.markdown(["Pool", "Same score", "0.03", "0.05", "0.08", "0.12", "Same knowledge", "One cut, same score", "Exaggeration at 0.03, 0.05, 0.08, 0.12", "Words", "Marks"], rows)


def as_shares(cell: dict, way: str) -> str:
    one = cell[way]
    return " / ".join(d78.NOT_REACHABLE if one[who] is None else f"{one[who] / one['tries']:.1%}" for who in ("new", "d78")) + "*" * one["differ"]


def shift_table(third: dict) -> str:
    rows = [[kind, form, pool, f"{one['free']:+.4f}", f"{one['held']:+.4f}", shown(one["rows"]), shown(one["gains"]),
             *(f"{ways[way]['moved']['captions']}/{ways[way]['moved']['tree']} {ways[way]['word']}" + ", leans" * ways[way]["leans to the captions"] for way in ("as it is", "centred", "held"))]
            for kind, found in third.items() for form in ("nested", "one cut") for (pool, one), ways in zip(found[form]["by_pool"].items(), found[form]["named"].values())]
    return d76.markdown(["Lists", "Form", "Pool", "Shift", "Held", "Rows' own shifts, captions and tree", "Gains", "Named captions/tree", "Centred", "Held"], rows)


def tables(result: dict) -> str:
    brief = lambda found, *left_out: json.dumps({key: value for key, value in found.items() if key not in left_out}, indent=1)
    trees, first, second, third = (result[key] for key in ("dials", "part_1", "part_2", "part_3"))
    parts = [grid_table(trees, "grid"), grid_table(trees, "grid_of_close"), proof_table(trees), lines_table(first), brief(first, "lines")]
    if second:
        parts += [brief(second, "price", "pools", "beside_d78"), six_pools_table(second), *(d78.price_table({"question_1": second["price"]}, form) for form in range(2)),
                  *(brief(one, "matched_shuffle", "same_knowledge") for one in second["price"]["forms"].values()), d78.knowledge_table({"question_1": second["price"]}),
                  d78.pool_table({"question_2": second["pools"]}), brief(second["price"], "forms", "sizes"), brief(second["pools"], "cells", "pools")]
    if third:
        parts += [shift_table(third), *(f"{kind}, {form}: " + brief(one, "by_pool", "named") for kind, found in third.items() for form, one in found.items())]
    return "\n\n".join(parts)


def main(part: str, folder: str = "", which: str = "0") -> None:
    if part == "read":
        print(tables(json.loads(RESULTS.read_text())))
        return
    place = Path(folder).resolve()
    if not folder or place.is_relative_to(HERE.parents[2]):
        sys.exit("name a folder outside the repository for the parts")
    place.mkdir(parents=True, exist_ok=True)
    commands = {"check": lambda: check(place, which), "forecast": lambda: print(json.dumps(forecast(), indent=1)), "dials": lambda: run_dials(place, int(which)), "settle": lambda: settle(place),
                "tests": lambda: run_tests(place, int(which)), "work": lambda: work(place, int(which)), "write": lambda: write(place)}
    if part not in commands:
        sys.exit(__doc__)
    commands[part]()


if __name__ == "__main__":
    main(*sys.argv[1:])
