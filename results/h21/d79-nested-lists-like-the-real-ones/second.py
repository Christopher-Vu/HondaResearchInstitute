"""D79, counted again by a second writer. On made-up pools and stored totals only, post hoc.

Written from the plan (docs/research/experiments/d79-nested-lists-like-the-real-ones/protocol.md) and from D77's, D78's and D74's second programs, and
committed before run.py, results.json, report.md or the tests of D79 were opened. Not blind in two ways: dials.json, from which the plan lets this
program take the strengths, also holds the first program's lifts and sizes, and one commit title says that on some pool the printed lead cannot be
reached. Pools, captions, scorer, deals, links of a wanted lead and D78's words come from those second programs. The tree with both features, the longer
cutting, the held choice, all counts of part 1, planting in nested lists and the new words are written here. Random numbers start with 7979.

Open spots of the plan, as read here before the run:
- A drive that ends in a group of one still counts for its name when the chances are worked out.
- A leaf that is a known group too is one group. Known groups are compared as sets of leaves with more than one drive.
- Line 2's and 4's spread is the root of the mean variance within a pool. For the luck range each pool has its own root.
- In lines 5 and 6 a pool is drawn again if a list has fewer groups than there are types, as in D77.
- If the cell nearest to a printed lead cannot be reached, part 3 takes the nearest wanted lead that can.
- All sizes, strengths, both listings of the tree, D78's turn-round lines and part 3 on D78's lists are counted too, which is more than the plan asks.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    python second.py check                     # the chances, the lists, the scorer, planting, the held choice
    python second.py run FOLDER [STAGE ...]    # one file for each part. A part that is there is skipped
    python second.py write FOLDER              # second.json
    python second.py read                      # tables and words
    python second.py compare                   # beside results.json. This and the next were written after its results and report were read
    python second.py again FOLDER CELL ...     # a third count of these cells, with random numbers that start with 7978, into second.json
"""
from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cached_property, lru_cache
from multiprocessing import Pool as Workers
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
H21 = HERE.parent
OUT = HERE / "second.json"


def module_at(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d78 = module_at("d78_second", H21 / "d78-captions-against-a-tree/second.py")
d77 = d78.d77
SEED, SLACK, PLACES, DEALS = 7979, d78.SLACK, d78.PLACES, d78.DEALS
SHAPES, STEPS, STRENGTHS, FORMS = d78.SHAPES, d78.STEPS, d78.STRENGTHS, d78.FORMS
ONE_CUT, NESTED, SAME_KNOWLEDGE = d78.ONE_CUT, d78.NESTED, d78.SAME_KNOWLEDGE
NEW, OLD = "new lists", "D78's lists"
KINDS_OF_LISTS = (NEW, OLD)


# ---------------------------------------------------------------- the strengths

@dataclass(frozen=True)
class Dials:
    """How one tree is made. With all at zero it is D78's tree."""
    apart: float = 0.0
    close: float = 0.0
    longer: bool = False      # go on cutting until ten groups are listed
    link: float = 0.0         # the tree's link in part 1


@lru_cache
def dials() -> dict[str, dict[str, Dials]]:
    trees, links = json.loads((HERE / "dials.json").read_text())["trees"], d78.stored()["links"]
    return {NEW: {shape: Dials(trees[shape]["apart"], trees[shape]["close"], True, trees[shape]["link"]) for shape in SHAPES},
            OLD: {shape: Dials(link=links[n][1]) for n, shape in enumerate(SHAPES)}}


# ---------------------------------------------------------------- the tree

@lru_cache
def leaf_sizes(shape: str) -> np.ndarray:
    """The stored sizes of the leaves with more than one drive, largest first."""
    return np.array([size for size in d77.TREE_SIZES[SHAPES.index(shape)] if size > 1], float)


@lru_cache
def known_groups(shape: str) -> tuple[frozenset, ...]:
    leaves = range(len(leaf_sizes(shape)))
    groups = [frozenset(int(leaf) for leaf in joined if int(leaf) in leaves) for cut in d78.JOINS[shape] for joined in cut]
    return tuple(dict.fromkeys(group for group in groups if group))


def parts_of(group: frozenset, shape: str) -> list[frozenset]:
    inside = [known for known in known_groups(shape) if known < group]
    largest = [known for known in inside if not any(known < other for other in inside)]
    if not largest:
        return [frozenset({leaf}) for leaf in sorted(group)]
    rest = group.difference(*largest)
    return largest + ([rest] if rest else [])


@lru_cache
def counted_chances(shape: str, apart: float) -> np.ndarray:
    """The chance of every leaf for a name with a counted drive under it."""
    size, chance = leaf_sizes(shape), np.zeros(len(leaf_sizes(shape)))

    def share_out(group: frozenset, whole: float) -> None:
        if len(group) == 1:
            chance[min(group)] = whole
            return
        parts = parts_of(group, shape)
        weight = np.array([sum(size[leaf] for leaf in part) ** (1 - apart) for part in parts])
        for part, one in zip(parts, weight / weight.sum()):
            share_out(part, whole * one)
    share_out(frozenset(range(len(size))), 1.0)
    return chance


@lru_cache
def first_side(shape: str) -> np.ndarray:
    """On which side of the first cut every leaf lies."""
    sides = parts_of(frozenset(range(len(leaf_sizes(shape)))), shape)
    return np.array([next(n for n, side in enumerate(sides) if leaf in side) for leaf in range(len(leaf_sizes(shape)))])


def pick(chances: np.ndarray, draw: np.ndarray) -> np.ndarray:
    """The leaf that each random number falls on."""
    return np.minimum(np.searchsorted(np.cumsum(chances) / chances.sum(), draw, side="right"), len(chances) - 1)


class Tree:
    """All random numbers of one tree on one pool. They are drawn in the order of D77's rows, and the two for `close` come last."""

    def __init__(self, rng, pool, shape: str, making: Dials):
        self.pool, self.shape, self.making = pool, shape, making
        drives, pairs = len(pool.pair), len(pool.hits)
        self.names, leaves = d77.KINDS + pairs + drives, len(leaf_sizes(shape))
        self.pair_draw, _, names_pair = rng.random(pairs), rng.random(drives), rng.random(drives) < 0.6
        self.own_name = np.where(names_pair, d77.KINDS + pool.pair, d77.KINDS + pairs + np.arange(drives))
        self.leaf_draw, self.alone = rng.random(self.names), rng.permutation(drives)[:PLACES - leaves]
        self.moves, self.moves_to = rng.random(self.names), rng.random(self.names)
        self.kind, self.counted = pool.kind[pool.pair], pool.has_object & (pool.label[pool.pair] >= 0)
        self.order = 2 * pool.pair + ~pool.has_object

    def leaves_of_names(self, name: np.ndarray, known: np.ndarray) -> np.ndarray:
        """The leaf of every name, before the groups of one drive are filled."""
        share = leaf_sizes(self.shape) / leaf_sizes(self.shape).sum()
        if self.making.apart == self.making.close == 0:
            return pick(share, self.leaf_draw)
        chance = counted_chances(self.shape, self.making.apart)
        is_counted = np.isin(np.arange(self.names), name[self.counted])
        under = is_counted[name].sum()
        left = np.maximum(len(name) * share - under * chance, 0)
        leaf = np.where(is_counted, pick(chance, self.leaf_draw), pick(left if left.any() else share, self.leaf_draw))
        side = first_side(self.shape)
        for kind in np.unique(self.kind[self.counted & known]):
            others = np.setdiff1d(name[self.counted & (self.kind == kind)], [kind])
            others = others[self.moves[others] < self.making.close]
            leaf[others] = pick(np.where(side == side[leaf[kind]], chance, 0), self.moves_to[others])
        return leaf

    def groups(self, link: float) -> np.ndarray:
        """The number of every drive's leaf in the cut into ten, 0 for the largest wanted size."""
        known = self.pool.has_object & (self.pair_draw[self.pool.pair] < link)
        name = np.where(known, self.kind, self.own_name)
        group = self.leaves_of_names(name, known)[name]
        group[self.alone] = len(leaf_sizes(self.shape)) + np.arange(len(self.alone))
        return group

    def parts(self, group: np.ndarray) -> dict[str, list[tuple]]:
        """Both listings, each group as the leaves that it holds."""
        sizes, first = np.bincount(group, minlength=PLACES), np.full(PLACES, np.inf)
        np.minimum.at(first, group, self.order)
        one_cut, nested = d78.one_cut_parts(sizes, first), d78.nested_parts(sizes, first, self.shape)
        if self.making.longer:
            nested = nested + [leaf for leaf in one_cut if leaf not in nested][:PLACES - len(nested)]
        return {ONE_CUT: one_cut, NESTED: nested}

    def lists(self, link: float) -> dict:
        group = self.groups(link)
        counts = d77.count_lists(self.pool, group[None])
        return {form: d78.listed(counts, parts) for form, parts in self.parts(group).items()}


# ---------------------------------------------------------------- the score, free and with the choice held

def overlaps(pool, counts, weights: np.ndarray) -> np.ndarray:
    """(types, lists, places, draws): how well each group matches each type in every draw of pairs."""
    members = [np.flatnonzero(pool.label == t) for t in range(pool.types)]
    both = np.stack([counts.with_object[:, :, mine] @ weights[mine] for mine in members])
    gap = np.stack([pool.hits[mine].astype(np.float32) @ weights[mine] for mine in members])
    return both / np.maximum(counts.every @ weights + gap[:, None, None] - both, 1)


def held_places(overlap: np.ndarray) -> np.ndarray:
    """(types, lists, places): the best group among the first k in the pool as it stands (draw 0). Equal ones: the earlier place."""
    best = np.zeros(overlap.shape[:3], int)
    for k in range(1, overlap.shape[2]):
        before = best[:, :, k - 1]
        better = overlap[:, :, k, 0] > np.take_along_axis(overlap[..., 0], before[..., None], axis=2)[..., 0]
        best[:, :, k] = np.where(better, k, before)
    return best


def row_score(best_so_far: np.ndarray) -> np.ndarray:
    return np.median(best_so_far.mean(axis=2, dtype=float).mean(axis=0), axis=0)


def free_and_held(pool, counts, weights: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    overlap = overlaps(pool, counts, weights)
    held = np.take_along_axis(overlap, held_places(overlap)[..., None], axis=2)
    return row_score(np.maximum.accumulate(overlap, axis=2)), row_score(held)


@lru_cache(maxsize=2)
def pair_draws(copies: int) -> np.ndarray:
    """(pairs, 1 + draws): how often each pair is drawn. Column 0 is the pool as it stands."""
    pairs = int(d77.ROOM.sum()) * copies
    drawn = np.random.default_rng([SEED, 0, copies]).multinomial(pairs, np.full(pairs, 1 / pairs), size=d78.DRAWS).T
    return np.column_stack([np.ones(pairs), drawn]).astype(np.float32)


# ---------------------------------------------------------------- part 1: lifts, chance levels, sizes, and D74's way of counting

def rows_of(shape: str, stream: int, number: int):
    """One pool of H28's shape, the captions' lists on it, and both kinds of trees from the same random numbers."""
    n, known, key = SHAPES.index(shape), d78.stored(), [SEED, stream, SHAPES.index(shape), number]
    pool = d77.draw_pool(d77.wanted_for(shape, d77.ALL), [*key, 0])
    captions = d77.Row(np.random.default_rng([*key, 1]), pool, d77.Making(False, True, d77.CAPTION_SIZES), number).places(known["links"][n][0], known["m"][n])
    trees = {name: Tree(np.random.default_rng([*key, 2]), pool, shape, dials()[name][shape]) for name in KINDS_OF_LISTS}
    return pool, captions, trees


PROOF_POOLS, WAY_POOLS, WAY_TRIES, WAY_WIDE, DOSE_POOLS, PLANT_POOLS, PLANT_TRIES = 1000, 400, 100, 25, 200, 50, 20


def proof_pool(shape: str, number: int) -> dict:
    """(kinds of lists, forms) lifts and chance levels, and the drives in every leaf."""
    pool, _, trees = rows_of(shape, 11, number)
    deals = np.vstack([pool.label, d77.matched_deals(np.random.default_rng([SEED, 11, SHAPES.index(shape), number, 3]), pool, 100)])
    lift, level, sizes = np.zeros((2, 2)), np.zeros((2, 2)), []
    for a, (name, tree) in enumerate(trees.items()):
        link = dials()[name][shape].link
        for b, counts in enumerate(tree.lists(link).values()):
            score = d77.score_labels(counts, pool.hits, deals, pool.types)
            lift[a, b], level[a, b] = score[0] - score[1:].mean(), score[1:].mean()
        sizes.append(np.bincount(tree.groups(link), minlength=PLACES))
    return {"lift": lift, "level": level, "sizes": np.array(sizes)}


def way_pool(shape: str, number: int) -> dict:
    """D74's no signal, pairs kept: the lists stay, whole pairs trade places, and the types are dealt anew. Both kinds of trees share every order."""
    pool, captions, trees = rows_of(shape, 12, number)
    lists = [d77.count_lists(pool, captions)]
    lists += [counts for name, tree in trees.items() for counts in tree.lists(dials()[name][shape].link).values()]
    rng, of_try = np.random.default_rng([SEED, 12, SHAPES.index(shape), number, 3]), np.arange(WAY_TRIES)[:, None]
    dealt, alike = d77.free_deals(rng, pool, WAY_TRIES), pool.hits * 1000 + pool.twins
    of_captions, of_tree = (d77.within(rng, alike, WAY_TRIES) for _ in range(2))
    orders = [of_captions] + [of_tree] * (len(lists) - 1)
    score = [d77.score_labels(mine, pool.hits, dealt[of_try, order], pool.types) for mine, order in zip(lists, orders)]
    weights, ends = pair_draws(1)[pool.column], []
    for t in range(WAY_WIDE):
        drawn = [d77.score_draws(mine, pool.hits, dealt[t, order[t]], pool.types, weights[order[t]]) for mine, order in zip(lists, orders)]
        ends.append([d77.ends(drawn[0] - tree)[1:] for tree in drawn[1:]])
    leads = np.array([score[0] - tree for tree in score[1:]]).reshape(2, 2, WAY_TRIES)
    ends = np.array(ends).reshape(WAY_WIDE, 2, 2, 2)
    return {"variance": leads.var(axis=2, ddof=1), "lead": leads.mean(axis=2), "half": (ends[..., 1] - ends[..., 0]).mean(axis=0) / 2,
            "captions": (ends[..., 0] > SLACK).sum(axis=0), "tree": (ends[..., 1] < -SLACK).sum(axis=0)}


# ---------------------------------------------------------------- part 1: planted leads, D74's section 4 for lists whose groups may overlap

def target_groups(holds_seat: np.ndarray, type_sizes: np.ndarray) -> list[int]:
    """Large types choose first, by (11 - place) x smaller size / larger size. Equal values: the earlier place."""
    sizes = holds_seat.sum(axis=1)
    free, chosen = [g for g in range(PLACES) if sizes[g]], [0] * len(type_sizes)
    for t in sorted(range(len(type_sizes)), key=lambda t: (-type_sizes[t], t)):
        chosen[t] = max(free, key=lambda g: ((PLACES - g) * Fraction(int(min(sizes[g], type_sizes[t])), int(max(sizes[g], type_sizes[t]))), -g))
        free.remove(chosen[t])
    return chosen


def seats_changed(holds_seat, holder, label, targets, known, first, then) -> np.ndarray:
    """Seat s belongs to the groups holds_seat[:, s] and holds drive holder[s]. Known drives change seats into their type's group."""
    holder, sizes, done = holder.copy(), holds_seat.sum(axis=1), []
    for t in sorted(range(len(targets)), key=lambda t: (sizes[targets[t]], targets[t])):
        done.append(t)
        inside, seat = holds_seat[targets[t]], np.argsort(holder)
        at_home = np.any([(label[holder] == s) & holds_seat[targets[s]] for s in done], axis=0)
        away = first[(label[first] == t) & known[first] & ~inside[seat[first]]]
        open_seats = then[inside[then] & ~at_home[then]]
        n = min(len(away), len(open_seats))
        away, open_seats = away[:n], open_seats[:n]
        holder[seat[away]], holder[open_seats] = holder[open_seats], away
    return holder


class Planted:
    """One try of a row: its shuffled lists, and what decides who changes seats. `lists` holds a (places, seats) table for every list."""

    def __init__(self, rng, pool, lists: list[np.ndarray]):
        self.pool, self.lists, drives = pool, lists, len(pool.pair)
        self.holders = [rng.permutation(drives) for _ in lists]
        self.knows, self.first, self.then = rng.random(len(pool.hits)), rng.permutation(drives), rng.permutation(drives)
        self.label = np.where(pool.has_object, pool.label[pool.pair], -1)
        type_sizes = np.bincount(self.label[self.label >= 0], minlength=pool.types)
        self.targets = [target_groups(mine, type_sizes) for mine in lists]

    def holding(self, dose: float) -> list[np.ndarray]:
        known = (self.knows < dose)[self.pool.pair]
        return [seats_changed(mine, holder, self.label, targets, known, self.first, self.then)
                for mine, holder, targets in zip(self.lists, self.holders, self.targets)]

    def counts(self, dose: float):
        of_pair = np.eye(len(self.pool.hits), dtype=np.float32)[self.pool.pair]
        with_object = of_pair * self.pool.has_object[:, None]
        holding = self.holding(dose)
        return d77.Counts(*(np.stack([mine.astype(np.float32) @ table[holder] for mine, holder in zip(self.lists, holding)]) for table in (with_object, of_pair)))


def seat_tables(shape: str, stream: int, number: int) -> tuple:
    """A pool and the (places, seats) tables of the captions and of both kinds of nested lists. Drawn again while a list has fewer groups than types."""
    for again in range(1000):
        pool, captions, trees = rows_of(shape, stream, number + 100_000 * again)
        tables = {"captions": [place == np.arange(PLACES)[:, None] for place in captions]}
        for name, tree in trees.items():
            group = tree.groups(dials()[name][shape].link)
            parts = tree.parts(group)[NESTED]
            tables[name] = [np.array([np.isin(group, part) for part in parts] + [np.zeros(len(group), bool)] * (PLACES - len(parts)))]
        if min(mine.any(axis=1).sum() for lists in tables.values() for mine in lists) >= pool.types:
            return pool, tables
    raise ValueError("no list has enough groups")


def smallest_dose(mean_score, goal: float) -> int:
    """In hundredths."""
    low, high = 0, 100
    if mean_score(100) < goal:
        raise ValueError("a planted lead cannot be reached")
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if mean_score(middle) >= goal else (middle, high)
    return high


def doses_of(shape: str) -> np.ndarray:
    """(kinds of lists, lines 5 and 6, captions and tree), in hundredths. From mean scores only."""
    tries = []
    for number in range(DOSE_POOLS):
        pool, tables = seat_tables(shape, 13, number)
        tries.append((pool, {row: Planted(np.random.default_rng([SEED, 13, SHAPES.index(shape), number, 5 + (row != "captions")]), pool, lists) for row, lists in tables.items()}))

    @lru_cache(None)
    def mean_score(row: str, hundredths: int) -> float:
        return float(np.mean([d77.score_labels(rows[row].counts(hundredths / 100), pool.hits, pool.label[None], pool.types)[0] for pool, rows in tries]))
    out = []
    for name in KINDS_OF_LISTS:
        base = mean_score(name, 0)
        one = [smallest_dose(lambda d: mean_score("captions", d), base + 0.05), 0]
        out.append([one, [smallest_dose(lambda d: mean_score("captions", d), base + 0.12), smallest_dose(lambda d: mean_score(name, d), base + 0.07)]])
    return np.array(out)


def planted_pool(shape: str, doses: np.ndarray, number: int) -> dict:
    """(kinds of lists, lines 5 and 6): how often the rule names the captions and the tree in this pool's tries, and the mean lead."""
    pool, tables = seat_tables(shape, 14, number)
    weights, found = pair_draws(1)[pool.column], np.zeros((PLANT_TRIES, 2, 2, 3))
    for attempt in range(PLANT_TRIES):
        rows = {row: Planted(np.random.default_rng([SEED, 15, SHAPES.index(shape), number, attempt, int(row != "captions")]), pool, lists) for row, lists in tables.items()}

        @lru_cache(None)
        def drawn(row: str, dose: int) -> np.ndarray:
            return d77.score_draws(rows[row].counts(dose / 100), pool.hits, pool.label, pool.types, weights)
        for a, name in enumerate(KINDS_OF_LISTS):
            for line, (captions, tree) in enumerate(doses[a]):
                found[attempt, a, line] = d77.ends(drawn("captions", int(captions)) - drawn(name, int(tree)))
    lead, low, high = np.moveaxis(found, 3, 0)
    return {"captions": (low > SLACK).sum(axis=0), "tree": (high < -SLACK).sum(axis=0), "lead": lead.mean(axis=0)}


# ---------------------------------------------------------------- parts 2 and 3: cells

PRICE_SIZES = {1: (240, 320, 400, 560, 800), 6: (200, 320, 400, 560, 800)}
POOLS = tuple(d78.WORD_STRENGTH)
FIELDS = ("lead", "low", "high", "reach", "reach tree", "tree score", "held low", "held high", "shift of captions", "shift of the tree", "gain of captions", "gain of the tree")


@lru_cache
def cells() -> dict[str, tuple]:
    """name -> (kind of lists, D78's cell)."""
    of_d78 = d78.cells()
    out = {name: (NEW, of_d78[name]) for name in [f"{seeds}|{pairs}" for seeds, sizes in PRICE_SIZES.items() for pairs in sizes] + [*POOLS, *d78.TURNED]}
    return out | {f"old {name}": (OLD, replace(of_d78[name], strengths=(d78.WORD_STRENGTH[name],))) for name in POOLS}


def tree_on(cell, kind: str, pool, stream: int, number: int, row: int) -> Tree:
    shape = cell.shapes[number % len(cell.shapes)]
    return Tree(np.random.default_rng([SEED, stream, *cell.key, number, row]), pool, shape, dials()[kind][shape])


def planting_scores(name: str, number: int) -> list:
    """The scores of captions, the one cut and the nested list at all eleven links on one planting pool."""
    kind, cell = cells()[name]
    pool = d77.draw_pool(cell.wanted, [SEED, 21, *cell.key, number])
    captions = d77.Row(np.random.default_rng([SEED, 22, *cell.key, number, 0]), pool, d77.Making(False, True, d77.CAPTION_SIZES), number)
    tree = tree_on(cell, kind, pool, 22, number, 1)

    def score(counts) -> float:
        return float(d77.score_labels(counts, pool.hits, pool.label[None], pool.types)[0])
    both = [tree.lists(link) for link in STEPS]
    return [[score(d77.count_lists(pool, captions.places(link, cell.m))) for link in STEPS], *([score(one[form]) for one in both] for form in FORMS)]


class Scored:
    """One row on one pool, in every draw of pairs and under every matched deal of the types."""

    def __init__(self, pool, counts, weights, deals):
        self.parts, self.drawn = (pool, counts, weights), d77.score_draws(counts, pool.hits, pool.label, pool.types, weights)
        self.dealt = d77.score_labels(counts, pool.hits, deals, pool.types)

    @cached_property
    def held(self) -> np.ndarray:
        return free_and_held(*self.parts)[1]


def read_try(captions: Scored, tree: Scored, hold: bool) -> list[float]:
    lead, dealt = captions.drawn - tree.drawn, captions.dealt - tree.dealt
    out = [*d77.ends(lead), int((dealt[1:] >= dealt[0] - SLACK).sum()), int((dealt[1:] <= dealt[0] + SLACK).sum()), tree.drawn[0]]
    if not hold:
        return out + [np.nan] * 6
    alone = [(low + high) / 2 - point for point, low, high in (d77.ends(row.drawn) for row in (captions, tree))]
    return out + d77.ends(captions.held - tree.held)[1:] + alone + [float((row.drawn - row.held)[1:].mean()) for row in (captions, tree)]


def one_try(name: str, links: list, number: int) -> tuple[np.ndarray, list]:
    kind, cell = cells()[name]
    pool = d77.draw_pool(cell.wanted, [SEED, 23, *cell.key, number])
    weights = pair_draws(cell.wanted.copies)[pool.column]
    deals = np.vstack([pool.label, d77.matched_deals(np.random.default_rng([SEED, 25, *cell.key, number]), pool, DEALS)])
    trees = {strength: tree_on(cell, kind, pool, 24, number, STRENGTHS.index(strength)) for strength in cell.strengths}

    @lru_cache(None)
    def tree(strength: float, link: float) -> dict:
        lists = trees[strength].lists(link)
        return {form: Scored(pool, lists[form], weights, deals) for form in cell.forms}

    @lru_cache(None)
    def captions(stream: int, link: float) -> Scored:
        return Scored(pool, d78.caption_counts(np.random.default_rng([SEED, 24, *cell.key, number, stream]), pool, number, link, cell.m), weights, deals)
    out, pool_name = np.full((len(links), len(FIELDS)), np.nan), name.removeprefix("old ")
    for n, ((form, strength, goal), pair) in enumerate(zip(cell.leads, links)):
        if pair is not None:
            stream = 3 + STRENGTHS.index(strength) if goal == SAME_KNOWLEDGE else 6 + n
            hold = goal == 0 and strength == d78.WORD_STRENGTH.get(pool_name)
            out[n] = read_try(captions(stream, pair[0]), tree(strength, pair[1])[form], hold)
    shown = trees[cell.strengths[0]].lists(cell.strengths[0])
    return out, [not d77.no_reading(pool), *(d78.groups_listed(shown[form]) for form in FORMS)]


# ---------------------------------------------------------------- parts on disk

PLANT_BLOCK, TRY_BLOCK, SHAPE_BLOCKS = 400, 250, {"proof": (proof_pool, PROOF_POOLS), "way": (way_pool, WAY_POOLS)}


def shape_part(folder: Path, what: str, shape: str, block: str) -> None:
    of_one, pools = SHAPE_BLOCKS[what]
    first, many = int(block) * pools // 4, pools // 4
    d77.save(folder / f"{what} {shape} {block}.npz", **d77.stacked([of_one(shape, n) for n in range(first, first + many)]))


def dose_part(folder: Path, _: str, shape: str) -> None:
    d77.save(folder / f"dose {shape}.npz", doses=doses_of(shape))


def planted_part(folder: Path, _: str, shape: str) -> None:
    doses = d77.load(folder, f"dose {shape}")["doses"]
    d77.save(folder / f"planted {shape}.npz", **d77.stacked([planted_pool(shape, doses, n) for n in range(PLANT_POOLS)]))


def curve_part(folder: Path, _: str, name: str, block: str) -> None:
    first = int(block) * PLANT_BLOCK
    d77.save(folder / f"curve {name} {block}.npz", scores=np.array([planting_scores(name, n) for n in range(first, first + PLANT_BLOCK)]))


def curves_of(folder: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    """The mean curve of each form, and its standard error."""
    scores = np.concatenate([d77.load(folder, f"curve {name} {block}")["scores"] for block in range(cells()[name][1].planting // PLANT_BLOCK)])
    return scores.mean(axis=0), scores.std(axis=0) / len(scores) ** 0.5


def try_part(folder: Path, _: str, name: str, block: str) -> None:
    first = int(block) * TRY_BLOCK
    links = d78.all_links(cells()[name][1], curves_of(folder, name)[0])
    leads, whole = zip(*(one_try(name, links, n) for n in range(first, first + TRY_BLOCK)))
    d77.save(folder / f"try {name} {block}.npz", leads=np.array(leads), whole=np.array(whole, float))


PARTS = {"proof": shape_part, "way": shape_part, "dose": dose_part, "planted": planted_part, "curve": curve_part, "try": try_part}


def stages() -> dict[str, list[tuple]]:
    """Each part needs earlier stages only."""
    price, tests = [n for n in cells() if "|" in n], [n for n in cells() if "|" not in n]

    def curves(names):
        return [("curve", name, str(b)) for name in names for b in range(cells()[name][1].planting // PLANT_BLOCK)]

    def tries(names):
        return [("try", name, str(b)) for name in names for b in range(cells()[name][1].tries // TRY_BLOCK)]
    return {"part 1": [(what, shape, str(b)) for what in SHAPE_BLOCKS for shape in SHAPES for b in range(4)] + [("dose", shape) for shape in SHAPES],
            "planted": [("planted", shape) for shape in SHAPES], "curves of the tests": curves(tests), "tests": tries(tests),
            "curves of the price": curves(price), "price": tries(price)}


def work(job: tuple) -> str:
    folder, part = job
    PARTS[part[0]](folder, *part)
    return " ".join(part)


def run(folder: Path, wanted: list[str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with Workers(2) as workers:
        for name, parts in stages().items():
            if not wanted or name in wanted:
                missing = [(folder, part) for part in parts if not (folder / (" ".join(part) + ".npz")).exists()]
                for done in workers.imap_unordered(work, missing):
                    print(done, flush=True)


# ---------------------------------------------------------------- part 1: the seven lines and their marks

@lru_cache
def real() -> dict:
    """The stored totals of D72 and D74 that part 1 is held against, for P5, P3 and P2."""
    d72, d74 = (json.loads((H21 / name / "results.json").read_text()) for name in ("d72-one-grouping-rule", "d74-false-winners-equal-lists"))
    level = [next(c for c in d72["cells"] if (c["pool"], c["descriptions"], c["row"], c["metric"], c["rule"]) == (shape, "first", "B3_behaviour", "rank_averaged", "main"))
             for shape in SHAPES]
    out = {"level": {form: [c["chance"]["pairs_kept"][key] for c in level] for form, key in ((ONE_CUT, "rebuilt"), (NESTED, "stored"))},
           "lift": {form: [c[key] - c["chance"]["pairs_kept"][key] for c in level] for form, key in ((ONE_CUT, "rebuilt"), (NESTED, "stored"))},
           "way": {form: d78.stored()[form] for form in FORMS}}
    out["planted"] = [[next(p["found"]["first"] for p in d74["planted"] if (p["pool"], p["form"], p["sizes"], p["setting"]) == (shape, "as printed", "own", setting))
                       for shape in SHAPES] for setting in ("one knows, +0.05", "both know, +0.05")]
    return out


@dataclass
class Line:
    """One test: a number for every made-up pool of each tree, beside the real one."""
    values: list                  # three arrays
    real: list                    # three numbers
    low: float                    # limits for the mean of the three
    high: float
    each: tuple | None = None     # limits for every tree
    tries: int = 0                # the values are shares of so many tries
    variances: bool = False       # the values are variances, and the number is the root of their mean

    def made_up(self, values: list) -> np.ndarray:
        means = np.array([mine.mean() for mine in values])
        return np.sqrt(means) if self.variances else means

    def holds(self) -> bool:
        made = self.made_up(self.values)
        return bool(self.low <= made.mean() <= self.high and (self.each is None or ((self.each[0] <= made) & (made <= self.each[1])).all()))

    def at_the_line(self, rng) -> bool:
        """If a limit lies in the middle 95% of its value over 2,000 redraws of the made-up pools."""
        redrawn = np.array([self.made_up([mine[rng.integers(len(mine), size=len(mine))] for mine in self.values]) for _ in range(2000)])
        spans = [(np.percentile(redrawn.mean(axis=1), [2.5, 97.5]), (self.low, self.high))]
        spans += [(np.percentile(one, [2.5, 97.5]), self.each) for one in redrawn.T] if self.each else []
        return bool(any(low <= limit <= high for (low, high), limits in spans for limit in limits))

    def luck(self) -> dict:
        pools = [np.sqrt(mine) if self.variances else mine for mine in self.values]
        spread = [mine.var(ddof=1) - ((mine * (1 - mine)).mean() / (self.tries - 1) if self.tries else 0) for mine in pools]
        return luck_range(self.made_up(self.values).mean(), np.sqrt(np.maximum(spread, 0)), np.mean(self.real))


def luck_range(centre: float, s, goal: float) -> dict:
    """If the real average lies within the range of one real pool (the three share drives), and of three independent ones."""
    wide, narrow = 1.96 * float(np.mean(s)), 1.96 * float(np.sqrt(np.sum(np.square(s)))) / 3
    return {"s": [float(one) for one in s], "range": [centre - wide, centre + wide], "range of three independent pools": [centre - narrow, centre + narrow],
            "luck could do it": bool(abs(goal - centre) <= wide), "luck, three independent pools": bool(abs(goal - centre) <= narrow)}


def lines_of(folder: Path, kind: str) -> dict[str, Line]:
    a, goal = KINDS_OF_LISTS.index(kind), real()
    proof, way = ([{key: np.concatenate([d77.load(folder, f"{what} {shape} {b}")[key] for b in range(4)]) for key in d77.load(folder, f"{what} {shape} 0")}
                   for shape in SHAPES] for what in ("proof", "way"))
    planted = [d77.load(folder, f"planted {shape}") for shape in SHAPES]
    near, each = (1 / 1.15, 1.15), (1 / 1.3, 1.3)

    def ratio(found: list, key: str, form: str, stored: list, squares: bool = False) -> Line:
        return Line([mine[key][:, a, FORMS.index(form)] / one ** (2 if squares else 1) for mine, one in zip(found, stored)], [1, 1, 1], *near, each, variances=squares)
    named = np.array(goal["way"][NESTED]["captions"]) / 1000
    out = {"1 captions named, no signal": Line([mine["captions"][:, a, 1] / WAY_WIDE for mine in way], named, named.mean() / 2, named.mean() * 2, tries=WAY_WIDE),
           "2 spread": ratio(way, "variance", NESTED, goal["way"][NESTED]["spread"], True), "3 half width": ratio(way, "half", NESTED, goal["way"][NESTED]["half"]),
           "4 one cut, spread": ratio(way, "variance", ONE_CUT, goal["way"][ONE_CUT]["spread"], True),
           "4 one cut, half width": ratio(way, "half", ONE_CUT, goal["way"][ONE_CUT]["half"])}
    for line, name in enumerate(("5 lead of 0.05, one knows", "6 lead of 0.05, both know")):
        shares = np.array(goal["planted"][line]) / 1000
        out[name] = Line([mine["captions"][:, a, line] / PLANT_TRIES for mine in planted], shares, shares.mean() - 0.1, shares.mean() + 0.1, tries=PLANT_TRIES)
    return out | {"7 chance level, nested list": ratio(proof, "level", NESTED, goal["level"][NESTED]), "7 chance level, one cut": ratio(proof, "level", ONE_CUT, goal["level"][ONE_CUT])}


def groups_with_a_size(shape: str) -> list[frozenset]:
    """Every known group and leaf with a stored size of 10 or more."""
    single = [frozenset({leaf}) for leaf in range(len(leaf_sizes(shape)))]
    return [group for group in dict.fromkeys([*known_groups(shape), *single]) if leaf_sizes(shape)[list(group)].sum() >= 10]


def proof_of(folder: Path, kind: str) -> dict:
    """The lifts beside the stored ones, and the mean and spread of the sizes of the known groups."""
    a, out, left_over = KINDS_OF_LISTS.index(kind), {}, []
    for n, shape in enumerate(SHAPES):
        found = {key: np.concatenate([d77.load(folder, f"proof {shape} {b}")[key][:, a] for b in range(4)]) for key in ("lift", "sizes")}
        share, drives = leaf_sizes(shape) / leaf_sizes(shape).sum(), found["sizes"].sum(axis=1).mean()
        sizes = {"+".join(map(str, sorted(group))): found["sizes"][:, list(group)].sum(axis=1) for group in groups_with_a_size(shape)}
        ratio = {name: float(mine.mean() / drives / share[[int(leaf) for leaf in name.split("+")]].sum()) for name, mine in sizes.items()}
        one_cut, nested = found["lift"].T
        slope, start = np.polyfit(one_cut, nested, 1)
        left_over.append(((nested - start - slope * one_cut).std(ddof=2), nested.std(ddof=1)))
        off = {form: float(found["lift"][:, b].mean() - real()["lift"][form][n]) for b, form in enumerate(FORMS)}
        out[shape] = {"lifts": dict(zip(FORMS, found["lift"].mean(axis=0).tolist())), "standard errors": (found["lift"].std(axis=0) / len(nested) ** 0.5).tolist(),
                      "off": off, "sizes": ratio, "spread of sizes": {name: float(mine.std(ddof=1)) for name, mine in sizes.items()},
                      "sizes hold": all(d77.inside(one, 1.15) for one in ratio.values()),
                      "holds": all(abs(one) <= 0.005 for one in off.values()) and all(d77.inside(one, 1.15) for one in ratio.values()),
                      "at the line": any(0.004 <= abs(one) <= 0.006 for one in off.values())}
    centre, goal = float(np.mean([out[shape]["lifts"][NESTED] for shape in SHAPES])), float(np.mean(real()["lift"][NESTED]))
    return {"trees": out, "luck": luck_range(centre, [one[0] for one in left_over], goal), "luck, plain s": luck_range(centre, [one[1] for one in left_over], goal)}


def part_1(folder: Path) -> dict:
    out = {}
    for kind in KINDS_OF_LISTS:
        lines, rng = lines_of(folder, kind), np.random.default_rng([SEED, 9, KINDS_OF_LISTS.index(kind)])
        way = [np.concatenate([d77.load(folder, f"way {shape} {b}")["lead"] for b in range(4)])[:, KINDS_OF_LISTS.index(kind)] for shape in SHAPES]
        out[kind] = {"proof": proof_of(folder, kind), "mean lead": {form: [float(mine[:, b].mean()) for mine in way] for b, form in enumerate(FORMS)},
                     "lines": {name: {"made up": line.made_up(line.values).tolist(), "real": list(map(float, line.real)), "passes": line.holds(),
                                      "at the line": line.at_the_line(rng), **line.luck()} for name, line in lines.items()}}
    out["doses"] = {shape: d77.load(folder, f"dose {shape}")["doses"].tolist() for shape in SHAPES}
    out["planted leads"] = {shape: d77.load(folder, f"planted {shape}")["lead"].mean(axis=0).tolist() for shape in SHAPES}
    return out


def word_of_part_1(found: dict) -> dict:
    new, old = found[NEW], found[OLD]
    failed = sorted(name for name, line in new["lines"].items() if not line["passes"])
    matched = all(tree["holds"] for tree in new["proof"]["trees"].values())
    wider = {shape: max(one / old["proof"]["trees"][shape]["spread of sizes"][name] for name, one in tree["spread of sizes"].items())
             for shape, tree in new["proof"]["trees"].items()}
    marks = [mark for mark, holds in (
        ("at the line", any(line["at the line"] for line in new["lines"].values()) or any(tree["at the line"] for tree in new["proof"]["trees"].values())),
        ("sizes vary more than D78's", max(wider.values()) > 1.3), ("luck could do it, D78's lift", old["proof"]["luck"]["luck could do it"])) if holds]
    marks += [f"luck could do it, {name}" for name in failed if new["lines"][name]["luck could do it"]]
    return {"word": "cannot be matched" if not matched else "matched, but fails" if failed else "matched, and passes", "failed lines": failed, "marks": marks,
            "largest spread of a size over D78's": wider}


# ---------------------------------------------------------------- parts 2 and 3: counts

def cell_counts(folder: Path, name: str) -> dict:
    cell, (curves, errors) = cells()[name][1], curves_of(folder, name)
    parts = [d77.load(folder, f"try {name} {block}") for block in range(cell.tries // TRY_BLOCK)]
    leads, whole = (np.concatenate([part[key] for part in parts]) for key in ("leads", "whole"))
    out = {"curves": curves.tolist(), "largest error of a curve": float(errors.max()), "lists below ten groups": [float((whole[:, 1 + n] < PLACES).mean()) for n in range(2)],
           "leads": {}}
    for n, ((form, strength, goal), links) in enumerate(zip(cell.leads, d78.all_links(cell, curves))):
        found = {"not reachable": True}
        if links is not None:
            score = leads[:, n, FIELDS.index("tree score")]
            found = {"links": links, "tree score": float(score.mean()), "tree score, middle 95%": np.percentile(score, [2.5, 97.5]).tolist()}
            found |= d78.lead_counts(leads[:, n, :5], whole[:, 0] == 1, goal)
        out["leads"][d78.column(form, strength, goal)] = found
    return out


def tries_of(folder: Path, name: str, form: str, goal: float) -> dict[str, np.ndarray]:
    """The kept tries of one column at the pool's own strength."""
    cell, strength = cells()[name][1], d78.WORD_STRENGTH[name.removeprefix("old ")]
    at = cell.leads.index((form, strength, goal))
    tries = np.concatenate([d77.load(folder, f"try {name} {block}")["leads"][:, at] for block in range(cell.tries // TRY_BLOCK)])
    return dict(zip(FIELDS, tries.T))


def named_by(lead: np.ndarray, low: np.ndarray, high: np.ndarray) -> dict:
    """The counts at the same score, moved so that the mean lead is 0."""
    captions, tree = d78.named(low - lead.mean(), high - lead.mean())
    a, b = int(captions.sum()), int(tree.sum())
    both = d78.fair(a + b, len(lead), 0.10), d78.fair(a, len(lead), 0.05)
    lower, _ = d78.exact(a, a + b)
    return {"captions": a, "tree": b, "word": min(both, key=("not fair", "in between", "fair enough").index), "leans to the captions": lower > 0.5}


def three_ways(t: dict[str, np.ndarray]) -> dict[str, dict]:
    half = (t["high"] - t["low"]) / 2
    return {"as it stands": named_by(t["lead"], t["low"], t["high"]), "centred": named_by(t["lead"], t["lead"] - half, t["lead"] + half), "held": named_by(t["lead"], t["held low"], t["held high"])}


def part_3(folder: Path, leads: dict, prefix: str, form: str) -> dict:
    out, shifts = {}, []
    for pool in POOLS:
        t = tries_of(folder, prefix + pool, form, 0.0)
        free = (t["low"] + t["high"]) / 2 - t["lead"]
        held = (t["held low"] + t["held high"]) / 2 - t["lead"]
        shifts.append((free, held))
        out[pool] = {"shift": float(free.mean()), "shift, choice held": float(held.mean()), "standard errors": [float(x.std(ddof=1) / len(x) ** 0.5) for x in (free, held)],
                     **{key: float(t[key].mean()) for key in FIELDS[-4:]}, **three_ways(t)}
    rng = np.random.default_rng([SEED, 9, 3])
    redrawn = np.array([np.mean([[x[pick].mean() for x in two] for two in shifts for pick in [rng.integers(len(two[0]), size=len(two[0]))]], axis=0) for _ in range(2000)])
    s, h = np.mean([[one["shift"], one["shift, choice held"]] for one in out.values()], axis=0)
    spans = [(np.percentile(redrawn[:, 0], [2.5, 97.5]), 0.005)]
    spans += [(np.percentile(redrawn[:, 1] / redrawn[:, 0], [2.5, 97.5]), limit) for limit in (-1 / 3, 1 / 3, 2 / 3)]
    at_first, left = (sum(one[way]["leans to the captions"] for one in out.values()) for way in ("as it stands", "centred"))
    still = sum(one["as it stands"]["leans to the captions"] and one["centred"]["leans to the captions"] for one in out.values())
    return {"pools": out, "S": float(s), "H": float(h), "word": shift_word(s, h), "at the line": bool(any(low <= limit <= high for (low, high), limit in spans)),
            "H over S, middle 95%": spans[1][0].tolist(), "S, middle 95%": spans[0][0].tolist(), "pools that lean": [at_first, still, left],
            "lean": lean_word(at_first, still), "printed intervals": printed_shift(folder, leads, prefix, form)}


def shift_word(s: float, h: float) -> str:
    if s <= 0.005:
        return "no shift to explain"
    if h <= s / 3:
        return "yes, the new choice makes the shift" + (", and more than the whole of it" if h < -s / 3 else "")
    return "no" if h >= 2 * s / 3 else "partly"


def lean_word(at_first: int, still: int) -> str | None:
    if at_first < 4:
        return None
    return "the shift makes the lean" if still <= 1 else "it does not" if still >= at_first - 1 else "on some pools"


PRINTED_LEADS = {"P5": (0.021, -0.027, 0.062), "P3": (0.051, -0.061, 0.121), "P2": (0.056, 0.013, 0.111), "H29": (0.093, 0.035, 0.146),
                 "SimLingo's test pool": (0.038, 0.006, 0.077), "UniAD": (0.048, 0.010, 0.114)}


def printed_shift(folder: Path, leads: dict, prefix: str, form: str) -> dict:
    """The mean shift of the six printed intervals among sets of one try from each pool's cell nearest to its printed lead."""
    printed, means, columns = np.mean([(low + high) / 2 - lead for lead, low, high in PRINTED_LEADS.values()]), {}, []
    for pool, (lead, *_) in PRINTED_LEADS.items():
        goal = nearest_reachable(leads[prefix + pool]["leads"], form, d78.WORD_STRENGTH[pool], lead)
        t = tries_of(folder, prefix + pool, form, goal)
        columns.append((t["low"] + t["high"]) / 2 - t["lead"])
        means[pool] = [goal, float(columns[-1].mean())]
    rng = np.random.default_rng([SEED, 9, 4])
    sets = np.mean([mine[rng.integers(len(mine), size=10_000)] for mine in columns], axis=0)
    return {"printed": float(printed), "cells": means, "mean": float(np.mean([one for _, one in means.values()])), "share as low": float((sets <= printed).mean()),
            "mark": bool((sets <= printed).mean() < 0.025)}


def write(folder: Path) -> None:
    counted = {name: cell_counts(folder, name) for name in cells()}
    found = {"part 1": part_1(folder), "cells": counted,
             "part 3": {kind: {form: part_3(folder, counted, prefix, form) for form in FORMS} for kind, prefix in ((NEW, ""), (OLD, "old "))}}
    OUT.write_text(json.dumps(found, indent=1, default=lambda number: number.item()) + "\n")


# ---------------------------------------------------------------- part 2: words

def price_of(found: dict, form: str, seeds: int, strengths=STRENGTHS, way: str = "as it is") -> int | None:
    """The smallest size that gives both clean answers, there and at every larger size."""
    kept = None
    for pairs in sorted(PRICE_SIZES[seeds], reverse=True):
        mine = found[f"{seeds}|{pairs}"]["leads"]
        counts = [mine[d78.column(form, s, goal)].get(way, {}).get(what, 0) for s in strengths for goal, what in ((0.0, "clean"), (0.05, "captions"))]
        if min(counts) < d78.ENOUGH:
            return kept
        kept = pairs
    return kept


@lru_cache
def of_d78() -> dict:
    return json.loads((H21 / "d78-captions-against-a-tree/results.json").read_text())["question_2"]["cells"]


PRINTED_SCORES = {"H29": 0.072, "SimLingo's test pool": 0.131, "UniAD": 0.029}


def nearest_reachable(leads: dict, form: str, strength: float, wanted: float) -> float:
    """The counted lead nearest to the wanted one that captions can have."""
    return min((g for g in d78.TEST_GOALS if g >= 0 and "links" in leads[d78.column(form, strength, g)]), key=lambda g: abs(g - wanted))


def words_of_pool(found: dict, pool: str, form: str) -> dict:
    """D78's words and marks for one pool, with the marks that D79 adds."""
    leads, strength, (half, nearest, real_wins) = found["cells"][pool]["leads"], d78.WORD_STRENGTH[pool], d78.PRINTED[pool]
    words = {goal: d78.lead_word(leads[d78.column(form, strength, goal)], goal) for goal in (0.03, 0.05, 0.08, 0.12)}
    by_strength = {s: d78.lead_word(leads[d78.column(form, s, 0.05)], 0.05) for s in STRENGTHS}
    same, alone, no_name = (leads[d78.column(form, *where)] for where in ((strength, 0.0), (strength, SAME_KNOWLEDGE), (0.0, SAME_KNOWLEDGE)))
    near = nearest_reachable(leads, form, strength, nearest)
    low, high = leads[d78.column(form, strength, near)]["half widths, middle 95%"]
    before = of_d78()[d78.FIRST_POOL[pool]][d78.first_column(form, strength, SAME_KNOWLEDGE)]["scores"][1]
    printed, (lowest, highest) = PRINTED_SCORES.get(pool), alone["tree score, middle 95%"]
    marks = [mark for mark, holds in (
        ("hangs on what behaviour knows", len(set(by_strength.values())) > 1), ("unlike the printed interval", not low <= half <= high),
        ("false winners unlike the real drives'", real_wins is not None and d78.unlike_real(no_name["as it is"]["captions"], no_name["tries"], real_wins)),
        ("the interval leans", d78.leans(same, "moved")), ("the tree knows more", True), ("the tree is hurt", alone["tree score"] < before - 0.005),
        ("behaviour scores unlike the printed score", printed is not None and not lowest <= printed <= highest)) if holds]
    same_word = d78.same_score_word(same)
    if "false winners unlike the real drives'" in marks and same_word == "fair enough":
        same_word = "not known, unlike the real drives"
    a, b = alone["as it is"]["captions"], alone["as it is"]["tree"]
    return {"leads": words, "at 0.05 by strength": by_strength, "same score": same_word, "any row, captions alone": d78.same_score_words(same)[1:],
            "smallest lead that it finds": next((goal for goal, word in words.items() if word == "finds it"), None), "same knowledge": d78.knowledge_word(a, b, alone["tries"]),
            "same knowledge at the line": d78.knowledge_at_the_line(a, b, alone["tries"]), "marks": marks, "cell for the printed interval": near,
            "tree score": alone["tree score"], "tree score in D78": before, "tree score at link 0": no_name["tree score"]}


def show_part_1(found: dict) -> None:
    print("## Part 1\n\n", json.dumps(word_of_part_1(found), indent=1))
    for kind in KINDS_OF_LISTS:
        print(f"\n### {kind}\n")
        for shape, tree in found[kind]["proof"]["trees"].items():
            print(shape, "lifts", {f: round(x, 4) for f, x in tree["lifts"].items()}, "off", {f: round(x, 4) for f, x in tree["off"].items()},
                  "sizes", {g: round(x, 3) for g, x in tree["sizes"].items()}, "holds", tree["holds"])
        for name in ("luck", "luck, plain s"):
            print(name, "of the nested lift:", json.dumps(found[kind]["proof"][name]))
        print("mean leads:", found[kind]["mean lead"], "\n\n| Line | Made up | Real | Passes | At the line | Luck range | Luck could do it |\n" + "|---" * 7 + "|")
        for name, line in found[kind]["lines"].items():
            print(f"| {name} | {', '.join(f'{x:.3f}' for x in line['made up'])}; {np.mean(line['made up']):.3f} | {', '.join(f'{x:.3f}' for x in line['real'])}; "
                  f"{np.mean(line['real']):.3f} | {line['passes']} | {line['at the line']} | {line['range'][0]:.3f} to {line['range'][1]:.3f} | {line['luck could do it']} |")
    print("doses:", found["doses"], "planted leads:", found["planted leads"])


def show_price(cells_found: dict) -> None:
    for form in FORMS:
        print(f"\n## Price against the {form} list\n\n| Seeds, pairs | Links at the same score | Clean | Lead of 0.05 found | Captions, tree named at the same score | "
              "With the same knowledge | Its mean lead | Tree score |\n" + "|---" * 8 + "|")
        for name in (n for n in cells_found if "|" in n):
            mine = cells_found[name]["leads"]
            same, lead, alone = ([mine[d78.column(form, s, goal)] for s in STRENGTHS] for goal in (0.0, 0.05, SAME_KNOWLEDGE))
            print("| " + " | ".join([name.replace("|", ", "), "; ".join(", ".join(f"{x:.2f}" for x in c["links"]) for c in same),
                                     ", ".join(f"{c['as it is']['clean']} ({c['moved']['clean']})" for c in same),
                                     ", ".join(f"{c['as it is']['captions']} ({c['moved']['captions']})" if "links" in c else "not reachable" for c in lead),
                                     "; ".join(f"{c['as it is']['captions']}, {c['as it is']['tree']}" + ("*" if d78.leans(c, "as it is") else "") for c in same),
                                     "; ".join(f"{c['as it is']['captions']}, {c['as it is']['tree']}" for c in alone), ", ".join(f"{c['mean']:+.4f}" for c in alone),
                                     ", ".join(f"{c['tree score']:.4f}" for c in alone)]) + " |")
        by_design = {seeds: price_of(cells_found, form, seeds) for seeds in PRICE_SIZES}
        pairs = min((n for n in by_design.values() if n), default=None)
        print("N by design:", by_design, "moved:", {seeds: price_of(cells_found, form, seeds, way="moved") for seeds in PRICE_SIZES}, "each strength alone:",
              {s: [price_of(cells_found, form, seeds, (s,)) for seeds in PRICE_SIZES] for s in STRENGTHS}, "|", pairs, d78.price_word(pairs))


def show_pools(found: dict) -> None:
    for pool in POOLS:
        print(f"\n### {pool}, lists below ten groups {found['cells'][pool]['lists below ten groups']}\n")
        for form in FORMS:
            print(form, json.dumps(words_of_pool(found, pool, form)))
        print("\n| Lists | Lead | Captions, tree (as it is) | Holds | Shift | Half width | Exaggeration | Mean | Links |\n" + "|---" * 9 + "|")
        for name in (pool, f"old {pool}"):
            for lead, c in found["cells"][name]["leads"].items():
                print(f"| {cells()[name][0]} | {lead} | " + ("not reachable |" if "links" not in c else
                      f"{c['moved']['captions']}, {c['moved']['tree']} ({c['as it is']['captions']}, {c['as it is']['tree']}) | {c['covered']} | {c['middle minus lead']:+.4f} | "
                      f"{c['half']:.4f} | {[x and round(x, 3) for x in c.get('exaggeration', [])]} | {c['mean']:+.4f} | {', '.join(f'{x:.3f}' for x in c['links'])} |"))
    for pool in d78.TURNED:
        print(pool, {name: (c["moved"]["captions"], c["moved"]["tree"], round(c["mean"], 4)) for name, c in found["cells"][pool]["leads"].items() if "links" in c})


def read() -> None:
    found = json.loads(OUT.read_text())
    show_part_1(found["part 1"])
    show_price(found["cells"])
    print("\n## Pools of the study's own sizes")
    show_pools(found)
    print("\n## Part 3")
    for kind, forms in found["part 3"].items():
        for form, one in forms.items():
            print(f"\n### {kind}, {form}\n", json.dumps({key: value for key, value in one.items() if key != "pools"}))
            for pool, mine in one["pools"].items():
                print(pool, json.dumps(mine))
    print("\nsame-score cells whose mean lead is more than 4 standard errors from 0:",
          [(name, lead, c["mean"]) for name, cell in found["cells"].items() for lead, c in cell["leads"].items()
           if lead.endswith(" 0.0") and "links" in c and abs(c["mean"]) > 4 * (c["spread"] ** 2 / c["tries"] + 2 * cell["largest error of a curve"] ** 2) ** 0.5])


# ---------------------------------------------------------------- beside the first program. Written after its results and report were read

LINE_NAMES = {"1 captions named, no signal": ("1", "captions named, no signal"), "2 spread": ("2", "spread, nested list"), "3 half width": ("3", "half width, nested list"),
              "4 one cut, spread": ("4", "spread, one cut"), "4 one cut, half width": ("4", "half width, one cut"), "5 lead of 0.05, one knows": ("5", "one knows, +0.05"),
              "6 lead of 0.05, both know": ("6", "both know, +0.05"), "7 chance level, nested list": ("7", "chance level, nested list"), "7 chance level, one cut": ("7", "chance level, one cut")}
FIRST_KINDS = {NEW: "the new lists", OLD: "D78's lists"}


def error_of(line: dict, pools: int) -> np.ndarray:
    """The standard error of each tree's number, from the scatter between pools and, for a share, the luck of a pool's few tries."""
    made, tries = np.array(line["made up"]), line.get("tries", 0)
    return np.sqrt((np.square(line["s"]) + (made * (1 - made) / tries if tries else 0)) / pools)


def paired_lines(first: dict, second: dict, kind: str) -> list[tuple]:
    """(line, this program's, the first one's, how many common standard errors the numbers of the three trees lie apart)."""
    out = []
    for name, line in second[kind]["lines"].items():
        number, measure = LINE_NAMES[name]
        told, pools = first["lines"][FIRST_KINDS[kind]][number]["measures"][measure], PROOF_POOLS if number == "7" else PLANT_POOLS if number in "56" else WAY_POOLS
        error = error_of(line | {"tries": {"1": WAY_WIDE, "5": PLANT_TRIES, "6": PLANT_TRIES}.get(number, 0)}, pools)
        out.append((name, line, told, np.abs(np.array(told["against_the_limits"]) - line["made up"]) / (2 ** 0.5 * error)))
    return out


def paired_lifts(first: dict, second: dict, kind: str) -> dict[str, tuple]:
    """tree -> both lifts, one cut and nested, in each program, and how many common standard errors they lie apart."""
    out, trees = {}, json.loads((HERE / "dials.json").read_text())["trees"]
    for n, (shape, mine) in enumerate(second[kind]["proof"]["trees"].items()):
        off = trees[shape]["proof"][FIRST_KINDS[kind]]["off the stored lift"]
        told, own = [off[d78.FIRST_FORM[form]] + real()["lift"][form][n] for form in FORMS], [mine["lifts"][form] for form in FORMS]
        out[shape] = told, own, [abs(a - b) / 2 ** 0.5 / error for a, b, error in zip(told, own, mine["standard errors"])]
    return out


def compare_part_1(first: dict, second: dict) -> None:
    word, figures = word_of_part_1(second), lambda numbers: ", ".join(f"{x:.4f}" for x in numbers)
    print("## Part 1\n\nwords:", first["word"], "|", word["word"], "\nmarks:", first["marks"], "|", word["marks"])
    print("\n| Lists | Line | First, P5, P3, P2 | Second | Common standard errors apart | Passes | At the line | Luck could do it |\n" + "|---" * 8 + "|")
    for kind in KINDS_OF_LISTS:
        for name, line, told, apart in paired_lines(first, second, kind):
            print(f"| {kind} | {name} | {figures(told['against_the_limits'])} | {figures(line['made up'])} | " + ", ".join(f"{x:.1f}" for x in apart) + f" | {told['passes']}, {line['passes']} | "
                  f"{told['at the line']}, {line['at the line']} | {told['luck could do it']}, {line['luck could do it']} |")
        for shape, (told, own, apart) in paired_lifts(first, second, kind).items():
            print(kind, shape, "lifts, one cut and nested:", figures(told), "|", figures(own), "| common standard errors apart:", figures(apart))
    for shape, groups in first["size_scatter"].items():
        print(shape, "largest spread of a size over D78's:", max(one["times"] for one in groups.values()), "|", word["largest spread of a size over D78's"][shape])


def paired_shifts(told: dict, mine: dict) -> dict[str, list[float]]:
    """pool -> how many common standard errors the shift lies apart, free and with the choice held."""
    return {pool: [abs(told["by_pool"][d78.FIRST_POOL[pool]][way] - one[key]) / 2 ** 0.5 / error for way, key, error in zip(("free", "held"), ("shift", "shift, choice held"), one["standard errors"])]
            for pool, one in mine["pools"].items()}


def compare_part_3(first: dict, second: dict) -> None:
    print("\n## Part 3\n")
    for kind, theirs in FIRST_KINDS.items():
        for form in FORMS:
            told, mine = first[theirs]["nested" if form == NESTED else form], second[kind][form]
            print(f"\n{kind}, {form}: S {told['S']:.4f}, {mine['S']:.4f}; H {told['H']:.4f}, {mine['H']:.4f};", told["word"], "|", mine["word"], "| at the line", told["at the line"], mine["at the line"],
                  "|", told["lean"], "|", mine["lean"])
            for pool, apart in paired_shifts(told, mine).items():
                ways = [(way, told["named"][d78.FIRST_POOL[pool]][way], mine["pools"][pool][key]) for way, key in (("as it is", "as it stands"), ("centred", "centred"), ("held", "held"))]
                print("  ", pool, "standard errors apart:", [round(x, 1) for x in apart], *(
                    f"{way}: {a['moved']['captions']}, {a['moved']['tree']} {a['word']}, {a['leans to the captions']} | {b['captions']}, {b['tree']} {b['word']}, {b['leans to the captions']};" for way, a, b in ways))
        print(kind, "printed intervals:", first[theirs]["printed"], "|", second[kind][NESTED]["printed intervals"])


def paired_price_words(first: dict, second: dict) -> list[tuple]:
    out, found = [], second["cells"]
    for form in FORMS:
        theirs, sizes = first["price"]["forms"][d78.FIRST_FORM[form]], [(seeds, pairs) for seeds in PRICE_SIZES for pairs in PRICE_SIZES[seeds]]
        prices = {f"{seeds} seeds, 10 types": price_of(found, form, seeds) for seeds in PRICE_SIZES}
        out += [("price", form, design, "N", theirs["readings"]["by_design"][design]["N"], own) for design, own in prices.items()]
        out.append(("price", form, "", "price", theirs["word"], d78.price_word(min((n for n in prices.values() if n), default=None))))
        lowest = min(found[f"{seeds}|800"]["leads"][d78.column(form, s, goal)]["covered" if goal else "covered as it is"] for seeds in PRICE_SIZES for s in STRENGTHS for goal in (0.0, 0.05))
        out.append(("price", form, "", "interval", theirs["coverage"]["word"], "keeps it at N" if lowest >= 940 else "does not keep it at N"))
        for strength in STRENGTHS:
            cells = {f"{seeds} seeds, 10 types, {pairs} pairs": found[f"{seeds}|{pairs}"]["leads"] for seeds, pairs in sizes}
            same, alone = ({where: leads[d78.column(form, strength, goal)] for where, leads in cells.items()} for goal in (0.0, SAME_KNOWLEDGE))
            for where, told in theirs["same_knowledge"][f"{strength:.0%}"]["cells"].items():
                out.append((where, form, strength, "same knowledge", told["word"], d78.knowledge_word(alone[where]["as it is"]["captions"], alone[where]["as it is"]["tree"], alone[where]["tries"])))
            for where in (one for one in cells if f"{one}, {strength:.0%}" in theirs["matched_shuffle"]):
                out.append((where, form, strength, "matched shuffle", theirs["matched_shuffle"][f"{where}, {strength:.0%}"]["word"], d78.fair(same[where]["yes for captions"], same[where]["readable"], 0.10)))
                out.append((where, form, strength, "leans", f"{where}, {strength:.0%}" in theirs["the interval leans"], d78.leans(same[where], "as it is")))
    return out


def paired_words(first: dict, second: dict) -> list[tuple]:
    """(place, form, strength, what the word is about, the first program's word, this one's) for the price, the six pools and the turn-round lines."""
    out, found = paired_price_words(first, second), second["cells"]
    for pool, own in d78.WORD_STRENGTH.items():
        told = first["pools"]["pools"][d78.FIRST_POOL[pool]]
        parts = [(pool, NESTED, s, told["words_by_strength"][f"{s:.0%}"]) for s in STRENGTHS] + [(pool, ONE_CUT, own, told["lines"]["the one cut in place of the nested list"])]
        parts += [(name, NESTED, own, told["lines"][d78.FIRST_POOL[name]]) for name, (turned, *_) in d78.TURNED.items() if turned == pool]
        for place, form, strength, theirs in parts:
            leads = found[place]["leads"]
            same = leads[d78.column(form, strength, 0.0)]
            out += [(place, form, strength, f"lead {goal}", word, d78.lead_word(leads[d78.column(form, strength, float(goal))], float(goal))) for goal, word in theirs["leads"].items()]
            out += [(place, form, strength, "same score", theirs["same_score"], d78.same_score_word(same)), (place, form, strength, "leans", theirs["leans"], d78.leans(same, "moved"))]
        mine, added = words_of_pool(second, pool, NESTED), first["added_to_the_pools"][d78.FIRST_POOL[pool]]
        captions = mine["same knowledge"] == "the form alone names the captions" and "the tree is hurt" not in mine["marks"]
        out.append((pool, NESTED, own, "same knowledge", added["same_knowledge"], mine["same knowledge"] if captions else "no word, the tree knows more"))
        out.append((pool, NESTED, own, "marks", sorted([*told["marks"], *added["marks"]]), sorted(mark for mark in mine["marks"] if mark != "the tree is hurt")))
        out.append((pool, NESTED, own, "smallest lead found", told["smallest_lead_found"], mine["smallest lead that it finds"] or "none up to 0.12"))
    return out


def paired_cells(first: dict, second: dict) -> list[tuple]:
    """(place, column, the first program's cell, this one's) for all cells of part 2."""
    here = {name: cell for name, cell in second["cells"].items() if not name.startswith("old ")}
    return d78.both_programs({"question_1": first["price"], "question_2": first["pools"]}, {"cells": here})


def compare_part_2(first: dict, second: dict) -> None:
    both, here = paired_cells(first, second), second
    rows = d78.paired_counts([one for one in both if "links" in one[3]])
    print("\n## Part 2\n\n", len(both), "cells in both programs. Reachable in one of them only:", [(name, lead) for name, lead, a, b in both if a["reachable"] != ("links" in b)])
    print("| Count | Compared | p below 0.05 | 0.01 | 0.001 | Smallest p | Intervals that do not overlap |", "|---|---:|---:|---:|---:|---:|---:|", sep="\n")
    for what in d78.COUNTED:
        mine = [row for row in rows if row[3] == what]
        print(f"| {what} | {len(mine)} | {' | '.join(str(sum(row[0] < line for row in mine)) for line in (0.05, 0.01, 0.001))} | {mine[0][0]:.2g} | "
              f"{sum(not d77.overlap(*row[4:]) for row in mine)} |")
    print("Counts whose exact 95% intervals do not overlap, then the third count and the three mean leads:")
    for p, name, lead, what, x, y, *_ in (row for row in rows if not d77.overlap(*row[4:])):
        third, told = second["counted again"][name]["leads"][lead], next(a for place, column, a, _ in both if (place, column) == (name, lead))
        print(f"{p:.5f}", name, lead, what, x, y, d78.at_path(third, d78.COUNTED[what][1]), [round(mean, 5) for mean in (told["mean_lead"], here["cells"][name]["leads"][lead]["mean"], third["mean"])])
    print("The lean on seeds 30 and 31, counted a third time:", second["counted again"]["P2"]["who is named"])
    exaggerations, words = d78.paired_exaggerations(both), paired_words(first, second)
    print(len(exaggerations), "exaggerations, the largest gaps in common standard errors:", *exaggerations[:4], sep="\n")
    print(len(words), "words, different ones:", *(row for row in words if row[4] != row[5]), sep="\n")
    for form in FORMS:
        told = first["price"]["forms"][d78.FIRST_FORM[form]]
        print("price,", form, "| first:", told["N"], told["word"], "at the line:", told["at_the_line"], "| this program, by traffic seeds:",
              {seeds: price_of(here["cells"], form, seeds) for seeds in PRICE_SIZES}, "moved:", {seeds: price_of(here["cells"], form, seeds, way="moved") for seeds in PRICE_SIZES})


def compare() -> None:
    first, second = json.loads((HERE / "results.json").read_text()), json.loads(OUT.read_text())
    compare_part_1(first["part_1"], second["part 1"])
    compare_part_2(first["part_2"], second)
    compare_part_3(first["part_3"], second["part 3"])


def with_other_numbers() -> None:
    global SEED
    SEED = 7978


def count_again(folder: Path, names: list[str]) -> None:
    """A third count of whole cells, where the first two differ by more than their exact 95% intervals allow or a word hangs on one of them."""
    folder.mkdir(parents=True, exist_ok=True)
    with Workers(2, with_other_numbers) as workers:
        for stage in ("curves of the tests", "curves of the price", "tests", "price"):
            missing = [(folder, part) for part in stages()[stage] if part[1] in names and not (folder / (" ".join(part) + ".npz")).exists()]
            for done in workers.imap_unordered(work, missing):
                print(done, flush=True)
    found = json.loads(OUT.read_text())
    found["counted again"] = {name: cell_counts(folder, name) for name in names}
    for pool in (name for name in names if name in POOLS):
        found["counted again"][pool]["who is named"] = three_ways(tries_of(folder, pool, NESTED, 0.0))
    OUT.write_text(json.dumps(found, indent=1, default=lambda number: number.item()) + "\n")


# ---------------------------------------------------------------- checks before the run

BY_HAND = {"P5": (0.2866, 0.1346, 0.2342, 0.1126, 0.1499, 0.0821), "P3": (0.1540, 0.1257, 0.2297, 0.1718, 0.1611, 0.0717, 0.0861),
           "P2": (0.1655, 0.0901, 0.2333, 0.0995, 0.0652, 0.0622, 0.1693, 0.0393, 0.0757)}


def test_pool(shape: str, number: int):
    return d77.draw_pool(d77.wanted_for(shape, d77.ALL), [SEED, 99, SHAPES.index(shape), number])


def check_the_tree() -> None:
    for shape in SHAPES:
        assert np.abs(counted_chances(shape, 0.5) - BY_HAND[shape]).max() < 0.00006, shape
        assert np.allclose(counted_chances(shape, 0.0), leaf_sizes(shape) / leaf_sizes(shape).sum()), shape
    for number in range(200):
        shape = SHAPES[number % 3]
        pool, link = test_pool(shape, number), number % 11 / 10
        plain, before = (made(np.random.default_rng([SEED, 98, number]), pool, shape, *more).lists(link) for made, more in ((Tree, (Dials(),)), (d78.TreeRow, ())))
        assert all((a == b).all() for form in FORMS for a, b in zip(vars(plain[form]).values(), vars(before[form]).values())), number
        tree = Tree(np.random.default_rng([SEED, 98, number]), pool, shape, Dials(0.3, 1.0 if number % 2 else 0.5, True))
        group = tree.groups(link)
        parts = tree.parts(group)[NESTED]
        assert len(parts) == len(set(parts)) <= PLACES and all(set(a) <= set(b) or set(b) <= set(a) or not set(a) & set(b) for a in parts for b in parts)
        assert len(parts) == PLACES or all(leaf in parts for leaf in tree.parts(group)[ONE_CUT])
        if number % 2:
            alone = np.isin(np.arange(len(group)), tree.alone)
            for kind in np.unique(tree.kind[tree.counted & (tree.pair_draw[pool.pair] < link)]):
                assert len(np.unique(first_side(shape)[group[tree.counted & ~alone & (tree.kind == kind)]])) <= 1, number
    print("the chances, D78's lists with everything off (200 pools), and the lists with both features (200 pools) are right")


def check_the_scorer() -> None:
    d67 = d78.module_at("d67_run", H21 / "d67-rule-by-pool-size/run.py")
    largest = 0.0
    for number in range(20):
        shape = SHAPES[number % 3]
        wanted = d77.wanted_for(shape, d77.ALL)
        pool, tree_rng, captions_rng = test_pool(shape, 1000 + number), *(np.random.default_rng([SEED, 97, number, r]) for r in range(2))
        tree, captions = Tree(tree_rng, pool, shape, Dials(0.3, 0.5, True)), d77.Row(captions_rng, pool, d77.Making(False, True, d77.CAPTION_SIZES), number).places(0.5, 0.06)
        model, units = d78.as_model(d67.views, pool, wanted)
        weighted, group = d67.read.weighted(model), tree.groups(0.5)
        drawn = weighted[1][:, [weighted[0].ids.index(f"d{n}") for n in np.unique(pool.pair, return_index=True)[1]]].T.astype(np.float32)
        listed = {"captions": ([[ids for p in range(PLACES) if (ids := [f"d{i}" for i in np.flatnonzero(place == p)])] for place in captions], d77.count_lists(pool, captions))}
        for form, parts in tree.parts(group).items():
            listed[form] = ([[[f"d{i}" for i in np.flatnonzero(np.isin(group, mine))] for mine in parts]], tree.lists(0.5)[form])
        gaps = {name: d67.views.model_row_scores(*weighted, runs, units)["rank_averaged"]["score"] - free_and_held(pool, counts, drawn)[0]
                for name, (runs, counts) in listed.items()}
        largest = max(largest, *(np.abs(gap).max() for gap in gaps.values()))
    print("largest difference of a score from the study's reader, in all draws of 20 pools:", largest)
    assert largest < 1e-6


def check_planting() -> None:
    for number in range(20):
        shape = SHAPES[number % 3]
        pool, tables = seat_tables(shape, 96, number)
        for lists in tables.values():
            row = Planted(np.random.default_rng([SEED, 95, number]), pool, lists)
            assert all((a == b).all() for a, b in zip(row.holding(0.0), row.holders))
            assert all((np.sort(holder) == np.arange(len(holder))).all() for dose in (0.3, 1.0) for holder in row.holding(dose))
            assert all((part.sum(axis=2) == [mine.sum(axis=1) for mine in lists]).all() for part in [row.counts(0.7).every])
        places = np.stack([mine.argmax(axis=0) for mine in tables["captions"]])
        mine, theirs = (made(np.random.default_rng([SEED, 94, number]), pool, lists, *more).counts(0.6)
                        for made, lists, more in ((Planted, tables["captions"], ()), (d77.PlantedRow, places, (len(places),))))
        assert (mine.with_object == theirs.with_object).all() and (mine.every == theirs.every).all()
    print("planting: dose 0 changes nothing, every drive keeps one seat, and separate lists are those of D77's program")


def slow_scores(pool, table: np.ndarray, weight: np.ndarray) -> tuple[float, float]:
    """The free and the held score of one list in one draw, written out drive by drive."""
    label, free, held = np.where(pool.has_object, pool.label[pool.pair], -1), [], []

    def overlap(group, t, w):
        both, either = w[group & (label == t)].sum(), w[group | (label == t)].sum()
        return both / either if either else 0.0
    plain, drawn = np.ones(len(pool.pair)), weight[pool.pair]
    for t in range(pool.types):
        for k in range(1, PLACES + 1):
            standing = [round(float(overlap(group, t, plain)), 12) for group in table[:k]]
            now = [overlap(group, t, drawn) for group in table[:k]]
            free.append(max(now))
            held.append(now[standing.index(max(standing))])
    return float(np.mean(free)), float(np.mean(held))


def check_the_held_choice() -> None:
    for number in range(6):
        shape = SHAPES[number % 3]
        pool, tables = seat_tables(shape, 93, number)
        weights = pair_draws(1)[pool.column][:, :40]
        table = tables[NEW][0]
        pairs = np.eye(len(pool.hits), dtype=np.float32)[pool.pair]
        counts = d77.Counts((table.astype(np.float32) @ (pairs * pool.has_object[:, None]))[None], (table.astype(np.float32) @ pairs)[None])
        free, held = free_and_held(pool, counts, weights)
        assert abs(free[0] - held[0]) < 1e-9 and (held <= free + 1e-9).all()
        slow = np.array([slow_scores(pool, table, weights[:, draw]) for draw in range(40)])
        assert np.abs(slow - np.stack([free, held], axis=1)).max() < 1e-6
    print("the held choice: the score itself in the pool as it stands, never above the free one, and both as in a slow version")


def check() -> None:
    check_the_tree()
    check_the_scorer()
    check_planting()
    check_the_held_choice()


if __name__ == "__main__":
    if sys.argv[1] in ("read", "check", "compare"):
        {"read": read, "check": check, "compare": compare}[sys.argv[1]]()
    elif sys.argv[1] == "again":
        count_again(Path(sys.argv[2]), sys.argv[3:])
    elif sys.argv[1] == "write":
        write(Path(sys.argv[2]))
    else:
        run(Path(sys.argv[2]), sys.argv[3:])
