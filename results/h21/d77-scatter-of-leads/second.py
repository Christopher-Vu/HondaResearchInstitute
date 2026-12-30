"""D77, counted again by a second writer. On made-up pools and stored totals only, post hoc.

Written from the plan (docs/research/experiments/d77-scatter-of-leads/protocol.md) and from programs older than D77, and committed before run.py,
results.json, report.md or the tests of D77 were opened. It is not blind: its writer had read the first writer's summary, with all words and main
numbers. It imports nothing of the study. Pools, lists, scorer, shuffles, planting and words are written again here, and random numbers start with 7777.
The targets are read from the stored totals of D74, D72 and D64.

Open spots of the plan, as read here before the run:
- What is left for the other failures is split by largest remainder.
- Type sizes for a new pool: if the least numbers make the sum too large, only types above the least number give pairs away.
- Both rows of a try take the same stored group sizes, "in turn by try". D67's and D69's cells take the captions' two sets in turn by try too.
- D67's and D69's cells and the price use the mean over the three pools of the m of all five features.
- The second target's lists have the links and the m of their setting.
Added by this writer before the run, without a word: the line `held as stored`. All five features, but the first row's chance to name its pair is set so that two
failing drives of a pair share a group in 0.425 of cases (the middle of the stored 36% to 49%), or is 0 if that is still too often.
Added after the counts of both programs were read, without a word either (stage `added`):
- The line `one name a pair`: the base, but every drive of a pair has the same name, the twins of a known pair too. In the plan's bound line a known
  pair's twins keep a name of their own, so there two failing drives of a pair still share a group in 72% to 81% of cases only.
- 1,000 more tries for the four price cells on which the word hangs, and for the cell in which two equal rows differ the most.
- The matched deal in four price cells, because the first program's report prints it.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    python second.py run FOLDER [STAGE ...]    # one file for each part. A part that is there is skipped
    python second.py write FOLDER              # second.json
    python second.py read                      # tables and words
    python second.py compare                   # beside results.json. Written after the counts of both programs were read
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from math import ceil, factorial, log, prod
from multiprocessing import Pool as Workers
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, fisher_exact

HERE = Path(__file__).resolve().parent
H21 = HERE.parent
OUT = HERE / "second.json"
SEED, DRAWS, PLACES, RUNS, SLACK = 7777, 2000, 10, 6, 1e-9
ROOM = np.array([10] * 3 + [5] * 14)  # Fail2Drive's pairs of each type. The last type always fails and never counts
ALWAYS, KINDS = len(ROOM) - 1, len(ROOM)
STEPS = np.linspace(0, 1, 11)

CAPTION_SIZES = ((55, 46, 41, 39, 36, 26, 25, 23, 14, 10), (80, 52, 42, 39, 33, 31, 21, 10, 7))
TREE_SIZES = ((137, 60, 46, 42, 20, 6, 1, 1, 1, 1), (60, 40, 27, 27, 14, 13, 4, 1, 1, 1), (36, 21, 19, 13, 11, 10, 10, 4, 2, 1))
AGREE, SIZED, UNEVEN, FAILS, PLACED = range(1, 6)
ALL = frozenset(range(1, 6))


# ---------------------------------------------------------------- pools

@dataclass(frozen=True)
class Wanted:
    seeds: int
    copies: int
    types: int
    pairs: int
    failing: int
    split: tuple | None = None       # pairs of each type, largest first (feature 3)
    a: float = 0.8                   # feature 4
    others: tuple | None = None      # pairs of the other types, then the parts of the three other lines (feature 5)


SHAPES = ("P5", "P3", "P2")
BASE = {"P5": Wanted(5, 1, 7, 40, 315), "P3": Wanted(3, 1, 5, 27, 188), "P2": Wanted(2, 1, 5, 33, 127)}
SPLITS = {"P5": (10, 8, 8, 5, 4, 3, 2), "P3": (10, 5, 5, 4, 3), "P2": (10, 7, 7, 5, 4)}
RATES = {"P5": 1.011, "P3": 1.258, "P2": 0.836}
OTHERS = {"P5": (19, (57, 50, 48)), "P3": (24, (50, 20, 37)), "P2": (20, (26, 19, 22))}


@dataclass
class Failures:
    """One pool. Failing pairs are numbered 0 to P - 1, failing drives 0 to n - 1."""
    kind: np.ndarray       # (P) one of the 17 types
    label: np.ndarray      # (P) which counted type, -1 for none
    hits: np.ndarray       # (P) failing drives with the object
    twins: np.ndarray      # (P) and without
    column: np.ndarray     # (P) its place among all pairs of the pool
    pair: np.ndarray       # (n)
    has_object: np.ndarray  # (n)
    types: int


def draw_split(rng, wanted: Wanted, room: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The counted types and the failing pairs of each."""
    while True:
        drawn = rng.permutation(KINDS - 1)[:wanted.types]
        if wanted.split is not None:
            drawn = drawn[np.argsort(-room[drawn], kind="stable")]
            if (room[drawn] >= np.array(wanted.split)).all():
                return drawn, np.array(wanted.split)
        elif room[drawn].sum() >= wanted.pairs:
            break
    least = 5 if wanted.seeds == 1 else 3 if wanted.seeds == 2 else 2
    while True:
        split = rng.multivariate_hypergeometric(room[drawn], wanted.pairs)
        if split.min() >= least:
            return drawn, split


def failing_drives(rng, pairs: int, seeds: int, a: float) -> np.ndarray:
    """How many drives of each pair of one type fail: at least one a pair and five in all."""
    while True:
        hits = np.zeros(pairs, int)
        while (none := np.flatnonzero(hits == 0)).size:
            hits[none] = rng.binomial(seeds, rng.beta(a, 1.7 - a, none.size))
        if hits.sum() >= 5:
            return hits


def shared_out(total: int, parts) -> np.ndarray:
    """Whole numbers in the proportion of `parts` that add up to `total`, by largest remainder."""
    exact = total * np.array(parts, float) / sum(parts)
    whole = np.floor(exact + SLACK).astype(int)
    whole[np.argsort(-(exact - whole), kind="stable")[:total - whole.sum()]] += 1
    return whole


def first_to_fail(rng, weight: np.ndarray, slots: np.ndarray, count: int) -> np.ndarray:
    """`count` drives drawn one after another without return, each with its road's weight. Every road has `slots` drives. Returns drives a road."""
    road = np.repeat(np.arange(len(weight)), slots)
    clock = rng.exponential(size=len(road)) / weight[road]
    return np.bincount(road[np.argsort(clock)[:count]], minlength=len(weight))


def placed_failures(rng, wanted: Wanted, kind: np.ndarray, counted: np.ndarray, weight: np.ndarray, hits: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Feature 5: the always failing type, then the drives of the other types with the object, the counted types' twins and all other twins."""
    hits, twins, seeds = hits.copy(), np.zeros(len(kind), int), wanted.seeds
    hits[kind == ALWAYS] = seeds
    pairs, parts = wanted.others
    line = shared_out(wanted.failing - hits.sum(), parts)
    free = np.flatnonzero(~counted & (kind != ALWAYS))
    pairs = min(pairs or line[0], line[0])  # None: as many pairs as drives
    chosen = free[np.argsort(rng.exponential(size=len(free)) / weight[0, free])[:pairs]]
    drives = min(line[0], pairs * seeds)
    hits[chosen] = 1 + first_to_fail(rng, weight[0, chosen], np.full(pairs, seeds - 1), drives - pairs)
    left = line[0] - drives
    for place, roads in ((1, np.flatnonzero(counted)), (2, np.flatnonzero(~counted))):
        wish = line[place] + left
        drives = min(wish, len(roads) * seeds)
        twins[roads], left = first_to_fail(rng, weight[1, roads], np.full(len(roads), seeds), drives), wish - drives
    if left:
        raise ValueError("the other failures do not fit into this pool")
    return hits, twins


def draw_pool(wanted: Wanted, key: list[int]) -> Failures:
    split_rng, hits_rng, rest_rng = (np.random.default_rng([*key, part]) for part in range(3))
    room = ROOM * wanted.copies
    kind, start = np.repeat(np.arange(KINDS), room), np.cumsum(room) - room
    drawn, split = draw_split(split_rng, wanted, room)
    behind = np.concatenate([start[t] + split_rng.permutation(room[t])[:n] for t, n in zip(drawn, split)])
    hits, label, counted = np.zeros(len(kind), int), np.full(len(kind), -1), np.isin(kind, drawn)
    label[behind] = np.repeat(np.arange(wanted.types), split)
    hits[behind] = np.concatenate([failing_drives(hits_rng, n, wanted.seeds, wanted.a) for n in split])
    weight = rest_rng.gamma(0.5, size=(2, len(kind))) + 0.01
    if wanted.others is None:
        slots = np.full((2, len(kind)), wanted.seeds)
        slots[0, counted] = 0
        rest = first_to_fail(rest_rng, weight.ravel(), slots.ravel(), wanted.failing - hits.sum()).reshape(2, -1)
        hits, twins = hits + rest[0], rest[1]
    else:
        hits, twins = placed_failures(rest_rng, wanted, kind, counted, weight, hits)
    there = np.flatnonzero(hits + twins)
    hits, twins, order = hits[there], twins[there], np.arange(len(there))
    return Failures(kind[there], label[there], hits, twins, there, np.concatenate([np.repeat(order, hits), np.repeat(order, twins)]),
                    np.arange(hits.sum() + twins.sum()) < hits.sum(), wanted.types)


@lru_cache(maxsize=2)
def pair_draws(copies: int) -> np.ndarray:
    """(pairs, 1 + draws): how often each pair is drawn. Column 0 is the pool as it stands."""
    pairs = int(ROOM.sum()) * copies
    rng = np.random.default_rng([SEED, 0, copies])
    return np.column_stack([np.ones(pairs), rng.multinomial(pairs, np.full(pairs, 1 / pairs), size=DRAWS).T]).astype(np.float32)


# ---------------------------------------------------------------- lists

@dataclass(frozen=True)
class Making:
    """How the lists of a row are made. `tree` is behaviour's row, and else it is captions' row."""
    tree: bool = False
    agree: bool = False           # feature 1
    sizes: tuple | None = None    # feature 2: the stored group sizes that this row's lists take in turn
    own_pair: float = 0.6


class Row:
    """All random numbers of one row on one pool, so that the same row can be made with another link or another m."""

    def __init__(self, rng, pool: Failures, making: Making, turn: int = 0):
        self.pool, self.making = pool, making
        drives, pairs = len(pool.pair), len(pool.hits)
        self.pair_draw, self.drive_draw, follows = rng.random(pairs), rng.random(drives), rng.random(drives) < making.own_pair
        self.own_name = np.where(follows, KINDS + pool.pair, KINDS + pairs + np.arange(drives))
        self.kind = pool.kind[pool.pair]
        names, groupings = KINDS + pairs + drives, 1 if making.agree else RUNS
        self.group, self.moved, self.alone = np.empty((groupings, names), int), [], []
        for g in range(groupings):
            chances, singles = self.chances(rng, turn if making.agree else turn + g)
            self.group[g] = draw_groups(rng, chances, names)
            self.alone.append((rng.permutation(drives)[:singles], len(chances) + np.arange(singles)))
            if making.agree and not making.tree:
                self.moved = [(rng.random(names), draw_groups(rng, chances, names)) for _ in range(RUNS)]

    def chances(self, rng, turn: int) -> tuple[np.ndarray, int]:
        """The groups' shares of the names, and how many more groups hold one drive drawn at random."""
        if self.making.sizes is None:
            return rng.dirichlet(np.full(rng.integers(8, 11), 5.0)), 0
        sizes = np.array(self.making.sizes[turn % len(self.making.sizes)], float)
        singles = int((sizes == 1).sum()) if self.making.tree else 0
        larger = sizes[:len(sizes) - singles]
        return larger / larger.sum(), singles

    def places(self, link: float, m: float = 0.0, each_drive: bool = False) -> np.ndarray:
        """(lists, drives): the place of every drive's group in each list, 0 for the largest group."""
        knowing = self.pool.has_object | (self.making.own_pair == ONE_NAME)
        known = knowing & ((self.drive_draw if each_drive else self.pair_draw[self.pool.pair]) < link)
        name = np.where(known, self.kind, self.own_name)
        group = self.group[:, name]
        if self.moved:
            group = np.stack([np.where(leaves[name] < m, to[name], group[0]) for leaves, to in self.moved])
        for g, (drives, own_group) in enumerate(self.alone):
            group[g, drives] = own_group
        return by_size(group)


ONE_NAME = 2.0  # as a chance to name the pair: every drive does so, and the twins of a known pair name its type too


def draw_groups(rng, chances: np.ndarray, names: int) -> np.ndarray:
    return np.minimum(np.searchsorted(np.cumsum(chances), rng.random(names), side="right"), len(chances) - 1)


def by_size(group: np.ndarray) -> np.ndarray:
    lists = len(group)
    sizes = np.bincount((group + PLACES * np.arange(lists)[:, None]).ravel(), minlength=lists * PLACES).reshape(lists, PLACES)
    return np.take_along_axis(np.argsort(np.argsort(-sizes, axis=1, kind="stable"), axis=1, kind="stable"), group, axis=1)


def rival_list(rng, pool: Failures, own_pair: float, peels: int) -> list[np.ndarray]:
    """D67's rival: a line of drives. The first splits take one drive out of the largest part, the others cut the largest part in two. The parts at
    2, 3, 5, 6, 7 ... parts are listed, new ones only, until ten are there."""
    drives, pairs = len(pool.pair), len(pool.hits)
    name = np.where(rng.random(drives) < own_pair, pool.pair, pairs + np.arange(drives))
    parts, found = [np.lexsort((rng.random(drives), rng.random(pairs + drives)[name]))], []
    for split in range(12):
        at = max(range(len(parts)), key=lambda i: len(parts[i]))
        whole = parts[at]
        cut = rng.integers(len(whole)) if split < peels else 0
        size = 1 if split < peels else round(len(whole) * rng.uniform(0.25, 0.75))
        parts[at] = np.concatenate([whole[:cut], whole[cut + size:]])
        parts.append(whole[cut:cut + size])
        if split == 2 or (split > 3 and len(found) >= PLACES):
            continue
        known = {part.tobytes() for part in found}
        found += [part for part in sorted(parts, key=len, reverse=True) if part.tobytes() not in known]
    return found[:PLACES]


# ---------------------------------------------------------------- the score

@dataclass
class Counts:
    """Failing drives by (list, place, failing pair): those with the object, and all."""
    with_object: np.ndarray
    every: np.ndarray


def count_lists(pool: Failures, places: np.ndarray) -> Counts:
    lists, pairs = len(places), len(pool.hits)
    cell = (places + PLACES * np.arange(lists)[:, None]) * pairs + pool.pair
    shape = lists, PLACES, pairs
    split = [np.bincount(found.ravel(), minlength=prod(shape)).reshape(shape) for found in (cell[:, pool.has_object], cell[:, ~pool.has_object])]
    return Counts(split[0].astype(np.float32), (split[0] + split[1]).astype(np.float32))


def count_nested(pool: Failures, groups: list[np.ndarray]) -> Counts:
    out = np.zeros((2, 1, PLACES, len(pool.hits)), np.float32)
    for place, drives in enumerate(groups):
        out[0, 0, place] = np.bincount(pool.pair[drives[pool.has_object[drives]]], minlength=len(pool.hits))
        out[1, 0, place] = np.bincount(pool.pair[drives], minlength=len(pool.hits))
    return Counts(*out)


def locked_score(both: np.ndarray, size: np.ndarray, gap: np.ndarray) -> np.ndarray:
    """(types, lists, places, tries) drives in group and type, (lists, places, tries) in the group, (types, tries) in the type. For each type the best
    overlap among the first k groups, averaged over k = 1 to 10 and over types. A row's score is the median of its lists: (tries)."""
    overlap = both / np.maximum(size + gap[:, None, None] - both, 1)
    np.maximum.accumulate(overlap, axis=2, out=overlap)
    each_list = overlap.mean(axis=2, dtype=float).mean(axis=0)
    return each_list[0] if len(each_list) == 1 else np.median(each_list, axis=0)


def score_labels(counts: Counts, hits: np.ndarray, labels: np.ndarray, types: int, own: np.ndarray | None = None) -> np.ndarray:
    """The score for many sets of types: `labels` is (tries, pairs that sit in the lists). `own` holds the failing drives of the pair in each seat."""
    tries, pairs = labels.shape
    hot = (labels.T[:, None] == np.arange(types)[:, None]).astype(np.float32).reshape(pairs, -1)
    both = np.moveaxis((counts.with_object @ hot).reshape(*counts.every.shape[:2], types, tries), 2, 0)
    gap = (hits.astype(np.float32) @ hot).reshape(types, tries) if own is None else own
    return locked_score(both, counts.every.sum(axis=2)[:, :, None], gap)


def score_draws(counts: Counts, hits: np.ndarray, label: np.ndarray, types: int, weights: np.ndarray) -> np.ndarray:
    """The score in every draw of pairs. `label` and `weights` belong to the pair that sits in each seat."""
    parts = [np.flatnonzero(label == t) for t in range(types)]
    both = np.stack([counts.with_object[:, :, part] @ weights[part] for part in parts])
    return locked_score(both, counts.every @ weights, np.stack([hits[part].astype(np.float32) @ weights[part] for part in parts]))


def ends(lead: np.ndarray) -> list[float]:
    """The lead, and both ends of its 95% interval."""
    return [float(lead[0]), *np.percentile(lead[1:], [2.5, 97.5])]


# ---------------------------------------------------------------- shuffles

def within(rng, classes: np.ndarray, tries: int) -> np.ndarray:
    """(tries, items): which item takes the place of each, if only items of one class trade places."""
    seats = np.argsort(classes, kind="stable")
    out = np.empty((tries, len(classes)), int)
    out[:, seats] = np.argsort(classes + rng.random((tries, len(classes))), axis=1)
    return out


def matched_deals(rng, pool: Failures, tries: int) -> np.ndarray:
    """(tries, pairs): the types dealt among counted pairs with equally many failing drives."""
    return pool.label[within(rng, np.where(pool.label >= 0, pool.hits, -1 - np.arange(len(pool.hits))), tries)]


def free_deals(rng, pool: Failures, tries: int) -> np.ndarray:
    return pool.label[within(rng, np.where(pool.label >= 0, 0, 1 + np.arange(len(pool.hits))), tries)]


def like_d74(pool: Failures, rows: list[Counts], rng, tries: int, wide: int) -> tuple[np.ndarray, list[float]]:
    """`No signal, pairs kept`: the leads of all tries, and the half widths of the first few. Pairs that fail alike trade places, one order for all
    lists of a row, and the types are dealt anew."""
    dealt, alike = free_deals(rng, pool, tries), pool.hits * 1000 + pool.twins
    orders = [within(rng, alike, tries) for _ in rows]
    of_try = np.arange(tries)[:, None]
    score = [score_labels(counts, pool.hits, dealt[of_try, order], pool.types) for counts, order in zip(rows, orders)]
    weights, half = pair_draws(1)[pool.column], []
    for t in range(wide):
        drawn = [score_draws(counts, pool.hits, dealt[t, order[t]], pool.types, weights[order[t]]) for counts, order in zip(rows, orders)]
        _, low, high = ends(drawn[0] - drawn[1])
        half.append((high - low) / 2)
    return score[0] - score[1], half


def loose_score(pool: Failures, places: np.ndarray, orders: np.ndarray) -> np.ndarray:
    """`No signal`: seat s of a list holds drive orders[try, list, s], and the types stay."""
    tries, lists, drives = orders.shape
    lists_of = np.broadcast_to(places, (tries, len(places), drives))
    label = np.where(pool.has_object, pool.label[pool.pair], -1) + 1
    seat = (np.arange(tries)[:, None, None] * len(places) + np.arange(len(places))[:, None]) * PLACES + lists_of
    cell = seat * (pool.types + 1) + label[np.broadcast_to(orders, lists_of.shape)]
    both = np.bincount(cell.ravel(), minlength=tries * len(places) * PLACES * (pool.types + 1)).reshape(tries, len(places), PLACES, -1)
    gap = np.bincount(label, minlength=pool.types + 1)[1:]
    return locked_score(np.transpose(both[..., 1:], (3, 1, 2, 0)), both.sum(axis=3).transpose(1, 2, 0), np.repeat(gap[:, None], tries, axis=1))


# ---------------------------------------------------------------- planted knowledge, from section 4 of D74's plan

def targets(group_sizes: np.ndarray, type_sizes: np.ndarray) -> list[int]:
    """Each type's own group. The largest type chooses first, by (11 - place) / 10 x smaller size / larger size, places counted from 1."""
    free, chosen = [g for g in range(len(group_sizes)) if group_sizes[g]], {}
    for t in sorted(range(len(type_sizes)), key=lambda t: -type_sizes[t]):
        def fit(g):
            small, large = sorted((int(group_sizes[g]), int(type_sizes[t])))
            return (PLACES - g) * small / large
        best = max(map(fit, free))
        chosen[t] = next(g for g in free if fit(g) >= best * (1 - 1e-12))
        free.remove(chosen[t])
    return [chosen[t] for t in range(len(type_sizes))]


def plant(place: np.ndarray, holds: np.ndarray, target: list[int], label: np.ndarray, known: np.ndarray, first: np.ndarray, then: np.ndarray) -> np.ndarray:
    """Seat s lies in group place[s] and holds drive holds[s]. Known drives change seats until they sit in their type's group. Returns the new holds."""
    holds, sizes, done = holds.copy(), np.bincount(place, minlength=PLACES), np.zeros(len(target) + 1, bool)
    goal = np.array([*target, -1])
    for t in sorted(range(len(target)), key=lambda t: (sizes[target[t]], target[t])):
        done[t] = True
        seat = np.argsort(holds)
        away = first[(label[first] == t) & known[first] & (place[seat[first]] != target[t])]
        sitter = label[holds[then]]
        open_seats = then[(place[then] == target[t]) & ~(done[sitter] & (goal[sitter] == place[then]))]
        swaps = min(len(away), len(open_seats))
        old, new = seat[away[:swaps]], open_seats[:swaps]
        holds[old], holds[new] = holds[new].copy(), holds[old].copy()
    return holds


class PlantedRow:
    """One try: a row's shuffled lists, which pairs it could know, and the two orders in which seats are changed."""

    def __init__(self, rng, pool: Failures, places: np.ndarray, orders: int):
        self.pool, self.places = pool, places
        drives = len(pool.pair)
        self.holds = np.stack([rng.permutation(drives) for _ in range(orders)])
        self.knows, self.first, self.then = rng.random(len(pool.hits)), rng.permutation(drives), rng.permutation(drives)
        self.label = np.where(pool.has_object, pool.label[pool.pair], -1)
        sizes = np.bincount(self.label[self.label >= 0], minlength=pool.types)
        self.targets = [targets(np.bincount(place, minlength=PLACES), sizes) for place in places]

    def counts(self, dose: float) -> Counts:
        known, group = (self.knows < dose)[self.pool.pair], np.empty_like(self.places)
        for n, place in enumerate(self.places):
            holds = plant(place, self.holds[n % len(self.holds)], self.targets[n], self.label, known, self.first, self.then)
            group[n, holds] = place
        return count_lists(self.pool, group)


# ---------------------------------------------------------------- question 1: settings

def wanted_for(shape: str, features: frozenset) -> Wanted:
    return replace(BASE[shape], split=SPLITS[shape] if UNEVEN in features else None, a=RATES[shape] if FAILS in features else 0.8,
                   others=OTHERS[shape] if PLACED in features else None)


def makings(shape: str, features: frozenset, own_pair: tuple = (0.6, 0.6)) -> tuple[Making, Making]:
    agree, sized = AGREE in features, SIZED in features
    return (Making(False, agree, CAPTION_SIZES if sized else None, own_pair[0]),
            Making(True, agree, (TREE_SIZES[SHAPES.index(shape)],) if sized else None, own_pair[1]))


SETTINGS = {"base": (frozenset(), 0.6), **{f"only {f}": (frozenset({f}), 0.6) for f in sorted(ALL)}, "all": (ALL, 0.6),
            **{f"without {f}": (ALL - {f}, 0.6) for f in sorted(ALL)}, "bound": (frozenset(), 1.0), "all, bound": (ALL, 1.0)}
OTHER_KNOWLEDGE = {f"{setting}, {kind}": setting for setting in ("base", "all") for kind in ("knows nothing", "each drive")}
HELD, WHOLE = "held as stored", "one name a pair"
ADDED = {WHOLE: (frozenset(), ONE_NAME)}
POOLS, SETTING_POOLS, TRIES_A_POOL, WIDE = 200, 200, 100, 5
STORED_TOGETHER = 0.425


def rows_of(shape: str, features: frozenset, own_pair: tuple, stream: int, number: int, wanted: Wanted | None = None) -> tuple[Failures, list[Row]]:
    key = [SEED, stream, SHAPES.index(shape), number]
    pool = draw_pool(wanted or wanted_for(shape, features), [*key, 0])
    return pool, [Row(np.random.default_rng([*key, 1 + row]), pool, making, number) for row, making in enumerate(makings(shape, features, own_pair))]


@lru_cache
def stored() -> dict:
    """Every real number that D77 uses, from the stored totals of D74, D72 and D64."""
    def opened(name):
        return json.loads((H21 / name / "results.json").read_text())
    d74, d72, d64 = map(opened, ("d74-false-winners-equal-lists", "d72-one-grouping-rule", "d64-object-words"))
    out: dict = {name: [] for name in ("spread", "half", "planted spread", "planted half", "level", "lift", "agreement", "loose", "one shuffle")}
    for shape in SHAPES:
        def mine(cell):
            return cell["pool"] == shape and cell["form"] == "separate"
        cell = next(c for c in d74["comparisons"] if mine(c) and (c["first"], c["second"]) == ("caption", "B3_behaviour"))["counts"]
        planted = next(c for c in d74["planted"] if mine(c) and (c["sizes"], c["setting"]) == ("own", "both know equally"))["found"]
        for name, found in (("spread", cell["no signal, pairs kept"]["own"]), ("planted spread", planted), ("loose", cell["no signal"]["own"]),
                            ("one shuffle", cell["no signal, one shuffle for six runs"]["own"])):
            out[name].append(found["half_width"] / 1.96 / found["width_over_spread"])
        out["half"].append(cell["no signal, pairs kept"]["own"]["half_width"])
        out["planted half"].append(planted["half_width"])
        level = next(c for c in d72["cells"] if (c["pool"], c["descriptions"], c["row"], c["metric"], c["rule"]) ==
                     (shape, "first", "B3_behaviour", "rank_averaged", "main"))
        out["level"].append([level["chance"]["pairs_kept"][row] for row in ("captions", "rebuilt")])
        out["lift"].append([level[row] - level["chance"]["pairs_kept"][row] for row in ("captions", "rebuilt")])
        pool = {"P5": "s27_31", "P3": "s27_29", "P2": "s30_31"}[shape]
        out["agreement"].append(d64["pools"][pool]["first"]["first_seeds"]["lists_alike"]["caption_row_with_itself"])
    return out


def lifts(shape: str, features: frozenset, own_pair: tuple, m: float, each_drive: bool) -> np.ndarray:
    """(rows, links): the mean score on the pool's own types above the mean on matched deals."""
    total = np.zeros((2, len(STEPS)))
    for number in range(SETTING_POOLS):
        pool, rows = rows_of(shape, features, own_pair, 13, number)
        labels = np.vstack([pool.label, matched_deals(np.random.default_rng([SEED, 13, SHAPES.index(shape), number, 9]), pool, 100)])
        for r, row in enumerate(rows):
            for s, link in enumerate(STEPS):
                score = score_labels(count_lists(pool, row.places(link, m, each_drive)), pool.hits, labels, pool.types)
                total[r, s] += score[0] - score[1:].mean()
    return total / SETTING_POOLS


def link_for(curve: np.ndarray, goal: float) -> float:
    rising = np.maximum.accumulate(curve)
    return 1.0 if goal > rising[-1] else float(np.interp(goal, rising, STEPS))


def set_links(shape: str, features: frozenset, own_pair: tuple, m: float, each_drive: bool = False) -> dict:
    curves = lifts(shape, features, own_pair, m, each_drive)
    return {"curves": curves, "links": np.array([link_for(curve, goal) for curve, goal in zip(curves, stored()["lift"][SHAPES.index(shape)])])}


def agreement(places: np.ndarray) -> float:
    """The mean adjusted Rand index over all couples of lists: 1 for the same grouping, 0 for chance."""
    hot = (places[:, None] == np.arange(PLACES)[:, None]).astype(float).reshape(-1, places.shape[1])
    couples = (hot @ hot.T).reshape(len(places), PLACES, len(places), PLACES)
    choose = couples * (couples - 1) / 2
    together, size = choose.sum(axis=(1, 3)), hot.sum(axis=1).reshape(-1, PLACES)
    alone, every = (size * (size - 1) / 2).sum(axis=1), places.shape[1] * (places.shape[1] - 1) / 2
    chance, middle = np.outer(alone, alone) / every, (alone[:, None] + alone) / 2
    return float(((together - chance) / (middle - chance))[np.triu_indices(len(places), 1)].mean())


def set_m(shape: str, features: frozenset, own_pair: tuple, link: float) -> float:
    """The largest thousandth at which the first row's lists agree at least as well as the stored ones: by halving, then the next 40 too."""
    made = [rows_of(shape, features | {AGREE}, own_pair, 16, number)[1][0] for number in range(SETTING_POOLS)]
    goal = stored()["agreement"][SHAPES.index(shape)]

    def reaches(thousandths: int) -> bool:
        return np.mean([agreement(row.places(link, thousandths / 1000)) for row in made]) >= goal
    low, high = 0, 1000
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if reaches(middle) else (low, middle)
    return max([low, *(n for n in range(low + 1, low + 41) if reaches(n))]) / 1000


def together(pool: Failures, places: np.ndarray) -> tuple[float, float]:
    """How often two failing drives share a group: of one pair, and of two pairs."""
    same_pair = pool.pair[:, None] == pool.pair
    same_group = (places[:, :, None] == places[:, None, :]).mean(axis=0)
    upper = np.triu(np.ones_like(same_pair), 1).astype(bool)
    return float(same_group[upper & same_pair].mean()), float(same_group[upper & ~same_pair].mean())


def one_pool(shape: str, features: frozenset, own_pair: tuple, links, m: float, each_drive: bool, number: int, held_out: bool) -> dict:
    pool, rows = rows_of(shape, features, own_pair, 1, number)
    places = [row.places(link, m, each_drive) for row, link in zip(rows, links)]
    counts, key = [count_lists(pool, mine) for mine in places], [SHAPES.index(shape), number]
    leads, half = like_d74(pool, counts, np.random.default_rng([SEED, 3, *key]), TRIES_A_POOL, WIDE)
    dealt = matched_deals(np.random.default_rng([SEED, 15, *key]), pool, 100)
    level = [score_labels(mine, pool.hits, dealt, pool.types).mean() for mine in counts]
    kept = [together(pool, mine) for mine in places]
    out = {"variance": leads.var(ddof=1), "lead": leads.mean(), "half": np.mean(half), "level": level, "together": kept,
           "agreement": agreement(places[0]), "hits": pool.hits[pool.label >= 0].mean(), "loose": np.nan, "one shuffle": np.nan}
    if held_out:
        rng, drives = np.random.default_rng([SEED, 14, *key]), len(pool.pair)
        orders = rng.permuted(np.broadcast_to(np.arange(drives), (TRIES_A_POOL, RUNS + 1, drives)), axis=2)
        second = loose_score(pool, places[1], orders[:, RUNS:])
        out["loose"] = (loose_score(pool, places[0], orders[:, :RUNS]) - second).var(ddof=1)
        out["one shuffle"] = (loose_score(pool, places[0], orders[:, :1]) - second).var(ddof=1)
    return out


def like_d76(shape: str, features: frozenset, m: float, attempt: int) -> list[float]:
    """D76's way: a new pool and new lists in every try, and nothing known. The lead and both ends."""
    pool, rows = rows_of(shape, features, (0.6, 0.6), 2, attempt)
    weights = pair_draws(1)[pool.column]
    first, second = (score_draws(count_lists(pool, row.places(0, m)), pool.hits, pool.label, pool.types, weights) for row in rows)
    return ends(first - second)


# ---------------------------------------------------------------- the second target

K_POOLS, K_TRIES, K_LIFT = 50, 20, 0.07


def planted_lists(shape: str, setting: dict, stream: int, number: int) -> tuple[Failures, list[np.ndarray]]:
    """A pool and its lists. The lists are drawn again while one has fewer groups than there are types."""
    for again in range(1000):
        pool, rows = rows_of(shape, setting["features"], (0.6, 0.6), stream, number + 100_000 * again)
        places = [row.places(link, setting["m"]) for row, link in zip(rows, setting["links"])]
        if min(mine.max(axis=1).min() for mine in places) + 1 >= pool.types:
            return pool, places
    raise ValueError("no list has enough groups")


def k_doses(shape: str, setting: dict) -> np.ndarray:
    total = np.zeros((2, len(STEPS)))
    for number in range(SETTING_POOLS):
        pool, places = planted_lists(shape, setting, 81, number)
        for r, mine in enumerate(places):
            row = PlantedRow(np.random.default_rng([SEED, 82, SHAPES.index(shape), number, r]), pool, mine, RUNS if r == 0 else 1)
            total[r] += [score_labels(row.counts(dose), pool.hits, pool.label[None], pool.types)[0] for dose in STEPS]
    curves = total / SETTING_POOLS
    return np.array([link_for(curve, curves[1, 0] + K_LIFT) for curve in curves])


def k_pool(shape: str, setting: dict, doses: np.ndarray, number: int) -> dict:
    pool, places = planted_lists(shape, setting, 8, number)
    weights, found = pair_draws(1)[pool.column], []
    for attempt in range(K_TRIES):
        score = [score_draws(PlantedRow(np.random.default_rng([SEED, 83, SHAPES.index(shape), number, attempt, r]), pool, mine,
                                        RUNS if r == 0 else 1).counts(dose), pool.hits, pool.label, pool.types, weights)
                 for r, (mine, dose) in enumerate(zip(places, doses))]
        found.append(ends(score[0] - score[1]))
    lead, low, high = np.array(found).T
    return {"variance": lead.var(ddof=1), "half": (high - low).mean() / 2, "lead": lead.mean()}


# ---------------------------------------------------------------- pools of other sizes

def new_split(types: int, pairs: int, least: int) -> tuple:
    """The sizes of the types of a pool that no real pool stands for."""
    share = np.sort(np.concatenate([np.array(split) / np.mean(split) for split in SPLITS.values()]))[::-1]
    exact = share[[int(len(share) * (i + 0.5) // types) for i in range(types)]]
    exact = exact * pairs / exact.sum()
    split = np.maximum(np.floor(exact + SLACK).astype(int), least)
    while split.sum() < pairs:
        split[np.argmax(exact - split)] += 1
    while split.sum() > pairs:
        split[np.argmax(np.where(split > least, split - exact, -np.inf))] -= 1
    return tuple(-np.sort(-split))


def drives_a_pair(seeds: int, a: float) -> float:
    return seeds * a / 1.7 / (1 - prod((1.7 - a + i) / (1.7 + i) for i in range(seeds)))


def fits(split: tuple, others: int, copies: int) -> bool:
    room = np.sort(ROOM[:-1])[::-1][:len(split)] * copies
    return bool((np.array(split) <= room).all()) and others <= 30 * copies


MEAN_A, OTHER_PARTS, OTHER_PAIRS, COUNTED_SHARE = 1.035, (0.217, 0.138, 0.174), 0.657, 0.4


@lru_cache
def price_pool(seeds: int, types: int, pairs: int) -> Wanted:
    split, copies = new_split(types, pairs, 5 if seeds == 1 else 2), ceil(pairs * (2 if seeds == 1 else 1) / (6 * types))
    failing = round(pairs * drives_a_pair(seeds, MEAN_A) / COUNTED_SHARE)
    while True:
        other_drives = shared_out(failing - pairs - 5 * copies, OTHER_PARTS)[0] if seeds == 1 else 0
        if fits(split, other_drives if seeds == 1 else round(OTHER_PAIRS * pairs), copies):
            break
        copies += 1
    return Wanted(seeds, copies, types, pairs, failing, split, MEAN_A, (None if seeds == 1 else round(OTHER_PAIRS * pairs), OTHER_PARTS))


@lru_cache
def old_pool(types: int, pairs: int, failing: int, seeds: int, copies: int) -> Wanted:
    """D67's and D69's pools with features 3 and 4."""
    split = new_split(types, pairs, 2)
    while not fits(split, 0, copies):
        copies += 1
    return Wanted(seeds, copies, types, pairs, failing, split, MEAN_A)


# ---------------------------------------------------------------- the price

CAPTIONS, TREE = "captions' form", "tree form"
FORMS = {CAPTIONS: Making(False, True, CAPTION_SIZES), TREE: Making(True, True, TREE_SIZES)}
STRENGTHS, NEAR, GOAL, ENOUGH, COVERED, PRICE_TRIES, BLOCK = (0, 0.3, 0.6), 0.03, 0.05, 800, 930, 1000, 250
GRID = {1: (80, 120, 160, 200, 240, 320, 400, 560, 800, 1000, 1200, 1600), 6: (80, 160, 200, 320, 400, 560, 800, 1200)}
FIRST, SECOND = (0, 1, 2, 6, 7, 8), (3, 4, 5, 3, 4, 5)


@dataclass(frozen=True)
class Cell:
    form: str
    seeds: int
    pairs: int
    types: int = 10

    @property
    def key(self) -> list[int]:
        return [list(FORMS).index(self.form), self.seeds, self.types, self.pairs]


def planting_scores(cell: Cell, m: float, number: int) -> list[float]:
    pool = draw_pool(price_pool(cell.seeds, cell.types, cell.pairs), [SEED, 6, *cell.key[1:], number])
    row = Row(np.random.default_rng([SEED, 7, *cell.key, number]), pool, FORMS[cell.form], number)
    return [float(score_labels(count_lists(pool, row.places(link, m)), pool.hits, pool.label[None], pool.types)[0]) for link in STEPS]


def planted_links(curve: np.ndarray) -> list[float | None]:
    rising = np.maximum.accumulate(curve)
    goals = np.interp(STRENGTHS, STEPS, rising) + GOAL
    return [None if goal > rising[-1] else float(np.interp(goal, rising, STEPS)) for goal in goals]


def price_rows(cell: Cell, m: float, planted: list, attempt: int) -> tuple[Failures, list[Counts]]:
    pool = draw_pool(price_pool(cell.seeds, cell.types, cell.pairs), [SEED, 4, *cell.key[1:], attempt])
    links = [*STRENGTHS, *STRENGTHS, *(1.0 if link is None else link for link in planted)]
    rows = (Row(np.random.default_rng([SEED, 5, *cell.key, attempt, r]), pool, FORMS[cell.form], attempt) for r in range(len(links)))
    return pool, [count_lists(pool, row.places(link, m)) for row, link in zip(rows, links)]


def price_try(cell: Cell, m: float, planted: list, attempt: int) -> np.ndarray:
    """(6, 3): three leads between equal rows, then three planted ones, each with both ends."""
    pool, rows = price_rows(cell, m, planted, attempt)
    weights = pair_draws(price_pool(cell.seeds, cell.types, cell.pairs).copies)[pool.column]
    score = [score_draws(counts, pool.hits, pool.label, pool.types, weights) for counts in rows]
    return np.array([ends(score[a] - score[b]) for a, b in zip(FIRST, SECOND)])


def price_deal(cell: Cell, m: float, planted: list, attempt: int) -> list[bool]:
    """If the matched deal calls each of the six leads real."""
    pool, rows = price_rows(cell, m, planted, attempt)
    labels = np.vstack([pool.label, matched_deals(np.random.default_rng([SEED, 17, *cell.key, attempt]), pool, 199)])
    score, readable = [score_labels(counts, pool.hits, labels, pool.types) for counts in rows], not no_reading(pool)
    leads = [score[a] - score[b] for a, b in zip(FIRST, SECOND)]
    return [readable and bool((lead[1:] >= lead[0] - 1e-12).sum() + 1 <= 10) for lead in leads]


def price_counts(tries: np.ndarray, planted: list) -> dict:
    lead, low, high = np.moveaxis(tries, 2, 0)
    mean, spread = lead.mean(axis=0), lead.std(axis=0)
    truth = np.where(np.arange(6) < 3, 0, mean)
    reachable = np.array([link is not None for link in planted])
    reach = 1.96 * spread
    return {"tries": len(tries), "links": planted, "mean": mean.tolist(), "spread": spread.tolist(), "half": ((high - low).mean(axis=0) / 2).tolist(),
            "clean": ((low >= -NEAR - SLACK) & (high <= NEAR + SLACK))[:, :3].sum(axis=0).tolist(),
            "looser": ((high - low) / 2 <= NEAR + SLACK)[:, :3].sum(axis=0).tolist(),
            "found": ((low > SLACK)[:, 3:].sum(axis=0) * reachable).tolist(),
            "covered": ((low <= truth + SLACK) & (high >= truth - SLACK)).sum(axis=0).tolist(),
            "honest clean": (np.abs(lead) + reach <= NEAR + SLACK)[:, :3].sum(axis=0).tolist(),
            "honest found": ((lead - reach > SLACK)[:, 3:].sum(axis=0) * reachable).tolist(),
            "off in standard errors": (np.abs(mean[:3]) / (spread[:3] / len(tries) ** 0.5)).tolist()}


# ---------------------------------------------------------------- D69's and D67's cells

NAMED = {"H29's printed totals": (5, 16, 340, 6, 1), "SimLingo's test pool": (7, 32, 357, 6, 1), "UniAD's size": (2, 10, 837, 6, 1)}
D69_GRID = {(t, p): (t, p, round(357 * ceil(p / (6 * t))), 6, ceil(p / (6 * t))) for t in (2, 3, 5, 7, 10) for p in (20, 32, 40, 80, 160) if (t, p) != (10, 20)}
D67_GRID = {7: (7, 320, 357 * 8, 6, 8), 5: (5, 128, 340 * 8, 6, 8), 2: (2, 80, 357 * 8, 6, 8)}
D67_SMALL = (7, 40, 357, 6, 1)
OLD_CAPTIONS, WASTED = Making(False, True, CAPTION_SIZES), {0: 0, 1: 1, 3: 2, 4: 3}  # wasted places -> drives that the first splits take off


def no_reading(pool: Failures) -> bool:
    """D66's rule: more than a third of the pairs cannot trade, or the deal that changes nothing has a chance of 0.05 or more."""
    mine = pool.label >= 0
    classes = [np.bincount(pool.label[mine & (pool.hits == n)]) for n in np.unique(pool.hits[mine])]
    stuck = sum(int(c.sum()) for c in classes if (c > 0).sum() == 1)
    same = prod(prod(factorial(int(n)) for n in c) / factorial(int(c.sum())) for c in classes)
    return 3 * stuck > mine.sum() or same >= 0.05


def deal_try(made: tuple, m: float, key: list[int], making: Making = OLD_CAPTIONS) -> list[bool]:
    """If the pool can be read, and if the matched deal says yes to: no link, 30% drive by drive, 30% by whole pairs."""
    pool = draw_pool(made if isinstance(made, Wanted) else old_pool(*made), [SEED, 9, *key])
    rng = np.random.default_rng([SEED, 10, *key])
    labels = np.vstack([pool.label, matched_deals(rng, pool, 199)])
    out = [not no_reading(pool)]
    for link, each_drive in ((0, True), (0.3, True), (0.3, False)):
        captions = count_lists(pool, Row(rng, pool, making, key[-1]).places(link, m, each_drive))
        lead = (score_labels(captions, pool.hits, labels, pool.types)
                - score_labels(count_nested(pool, rival_list(rng, pool, 0.7, 3)), pool.hits, labels, pool.types))
        out.append(bool((lead[1:] >= lead[0] - 1e-12).sum() + 1 <= 10) and out[0])
    return out


def rule_try(made: tuple, m: float, key: list[int], columns: list[tuple], making: Making = OLD_CAPTIONS) -> list[int]:
    """For each (follows routes, wasted places): 1 if the interval names captions, -1 if it names the rival, else 0. Nobody knows a type."""
    wanted = made if isinstance(made, Wanted) else old_pool(*made)
    pool, rng = draw_pool(wanted, [SEED, 11, *key]), np.random.default_rng([SEED, 12, *key])
    weights, out = pair_draws(wanted.copies)[pool.column], []
    for routes, wasted in columns:
        captions = Row(rng, pool, replace(making, own_pair=0.6 * routes), key[-1]).places(0, m)
        rival = count_nested(pool, rival_list(rng, pool, 0.7 * routes, WASTED[wasted]))
        _, low, high = ends(np.subtract(*(score_draws(counts, pool.hits, pool.label, pool.types, weights) for counts in (count_lists(pool, captions), rival))))
        out.append(int(low > 0) - int(high < 0))
    return out


D67_COLUMNS = [(routes, wasted) for routes in (False, True) for wasted in WASTED]


# ---------------------------------------------------------------- parts on disk

def save(path: Path, **arrays) -> None:
    half = path.with_name(f"half-{os.getpid()}-{path.name}")
    np.savez(half, **arrays)
    half.rename(path)


def load(folder: Path, name: str) -> dict:
    with np.load(folder / f"{name}.npz") as found:
        return {key: found[key] for key in found.files}


def stacked(tries: list[dict]) -> dict:
    return {key: np.array([one[key] for one in tries]) for key in tries[0]}


def m_of(folder: Path, shape: str, setting: str) -> float:
    if setting not in ("only 1", HELD) and AGREE not in (SETTINGS | ADDED)[setting][0]:
        return 0.0
    return float(load(folder, f"m {shape} {setting if setting in ('only 1', HELD) else 'all'}")["m"])


def mean_m(folder: Path) -> float:
    return float(np.mean([m_of(folder, shape, "all") for shape in SHAPES]))


def ready(folder: Path, shape: str, setting: str) -> dict:
    """Everything that the lists of a setting need."""
    base = OTHER_KNOWLEDGE.get(setting, "all" if setting == HELD else setting)
    features, own = (SETTINGS | ADDED)[base]
    out = {"features": features, "own_pair": (own, own), "m": m_of(folder, shape, HELD if setting == HELD else base), "each_drive": setting.endswith("each drive")}
    if setting == HELD:
        out["own_pair"] = (float(load(folder, f"m {shape} {HELD}")["own_pair"]), own)
    if (folder / f"links {shape} {setting}.npz").exists():
        out["links"] = load(folder, f"links {shape} {setting}")["links"]
    if setting.endswith("knows nothing"):
        out["links"] = np.zeros(2)
    return out


def links_part(folder: Path, shape: str, setting: str) -> None:
    made = ready(folder, shape, setting)
    save(folder / f"links {shape} {setting}.npz", **set_links(shape, made["features"], made["own_pair"], made["m"], made["each_drive"]))


def m_part(folder: Path, shape: str, setting: str) -> None:
    features, before = (frozenset(), "base") if setting == "only 1" else (ALL - {AGREE}, "without 1")
    save(folder / f"m {shape} {setting}.npz", m=set_m(shape, features, (0.6, 0.6), load(folder, f"links {shape} {before}")["links"][0]))


def held_part(folder: Path, shape: str, _: str) -> None:
    """The first row's chance to name its pair, by halving, with the link and the m that belong to it."""
    features, low, high = ALL - {AGREE}, 0.0, 0.6

    def made(own: float) -> tuple[float, float]:
        link = set_links(shape, features, (own, 0.6), 0.0)["links"][0]
        rows = [rows_of(shape, features, (own, 0.6), 16, number) for number in range(SETTING_POOLS)]
        return float(np.mean([together(pool, row[0].places(link))[0] for pool, row in rows])), link
    if made(low)[0] < STORED_TOGETHER:
        for _ in range(6):
            middle = (low + high) / 2
            low, high = (middle, high) if made(middle)[0] < STORED_TOGETHER else (low, middle)
    share, link = made(low)
    save(folder / f"m {shape} {HELD}.npz", own_pair=low, share=share, m=set_m(shape, features, (low, 0.6), link))


def pools_part(folder: Path, shape: str, setting: str, block: str) -> None:
    made, half = ready(folder, shape, setting), POOLS // 2
    numbers = range(int(block) * half, (int(block) + 1) * half)
    save(folder / f"pools {shape} {setting} {block}.npz", **stacked([one_pool(
        shape, made["features"], made["own_pair"], made["links"], made["m"], made["each_drive"], number, setting in ("base", "all", HELD)) for number in numbers]))


def way_part(folder: Path, shape: str, setting: str, block: str) -> None:
    made = ready(folder, shape, setting)
    numbers = range(int(block) * 500, (int(block) + 1) * 500)
    save(folder / f"way {shape} {setting} {block}.npz", tries=np.array([like_d76(shape, made["features"], made["m"], number) for number in numbers]))


def k_part(folder: Path, shape: str, setting: str) -> None:
    made = ready(folder, shape, setting)
    doses = k_doses(shape, made)
    save(folder / f"k {shape} {setting}.npz", doses=doses, **stacked([k_pool(shape, made, doses, number) for number in range(K_POOLS)]))


def cell_of(name: str) -> Cell:
    form, seeds, pairs = name.split("|")
    return Cell(form, int(seeds), int(pairs))


def plant_part(folder: Path, name: str) -> None:
    cell = cell_of(name)
    pools, m = 400 if cell.pairs <= 400 else 200, mean_m(folder)
    curve = np.mean([planting_scores(cell, m, number) for number in range(pools)], axis=0)
    save(folder / f"plant {name}.npz", curve=curve, links=np.array([np.nan if link is None else link for link in planted_links(curve)]))


def price_part(folder: Path, name: str, block: str) -> None:
    """Blocks 0 to 3 are the run, and 4 to 7 the tries that were added."""
    cell, m = cell_of(name), mean_m(folder)
    numbers = range(int(block) * BLOCK, (int(block) + 1) * BLOCK)
    save(folder / f"price {name} {block}.npz", tries=np.array([price_try(cell, m, planted_in(folder, name), number) for number in numbers]))


def planted_in(folder: Path, name: str) -> list[float | None]:
    return [None if np.isnan(link) else float(link) for link in load(folder, f"plant {name}")["links"]]


def yes_part(folder: Path, name: str) -> None:
    cell, m, planted = cell_of(name), mean_m(folder), planted_in(folder, name)
    save(folder / f"yes {name}.npz", tries=np.array([price_deal(cell, m, planted, number) for number in range(PRICE_TRIES)]))


def deal_part(folder: Path, name: str) -> None:
    made, m = NAMED[name] if name in NAMED else D69_GRID[tuple(map(int, name.split("|")))], mean_m(folder)
    where = [list(NAMED).index(name)] if name in NAMED else [10, *made[:2]]
    save(folder / f"deal {name}.npz", tries=np.array([deal_try(made, m, [*where, number]) for number in range(1600)]))


def rule_part(folder: Path, name: str) -> None:
    made, m = D67_SMALL if name == "small" else D67_GRID[int(name)], mean_m(folder)
    columns = [(False, 4)] if name == "small" else D67_COLUMNS
    save(folder / f"rule {name}.npz", tries=np.array([rule_try(made, m, [made[0], made[1], number], columns) for number in range(600)]))


def stages() -> dict[str, list[tuple]]:
    """Each part needs earlier stages only. The name of a part is the name of its file."""
    plain = [s for s, (features, _) in SETTINGS.items() if AGREE not in features]
    agreeing = [s for s, (features, _) in SETTINGS.items() if AGREE in features]
    knowing = [s for s in OTHER_KNOWLEDGE if s.endswith("each drive")]
    price = [f"{form}|{seeds}|{pairs}" for form in FORMS for seeds, sizes in GRID.items() for pairs in sizes]
    pools = [("pools", shape, setting, block) for setting in [*SETTINGS, *OTHER_KNOWLEDGE, HELD] for shape in SHAPES for block in "01"]
    return {"links": [("links", shape, setting) for setting in plain for shape in SHAPES],
            "m": [("m", shape, setting) for setting in ("only 1", "all") for shape in SHAPES] + [("held", shape, HELD) for shape in SHAPES],
            "more links": [("links", shape, setting) for setting in [*agreeing, *knowing, HELD] for shape in SHAPES],
            "pools": pools + [("way", shape, setting, block) for setting in ("base", "all") for shape in SHAPES for block in "01"],
            "k": [("k", shape, setting) for setting in ("base", "all") for shape in SHAPES],
            "plant": [("plant", name) for name in price], "price": [("price", name, block) for name in price for block in "0123"],
            "added links": [("links", shape, WHOLE) for shape in SHAPES],
            "added": [("pools", shape, WHOLE, block) for shape in SHAPES for block in "01"] + [("price", name, block) for name in HINGES for block in "4567"]
            + [("yes", name) for name in DEALT],
            "old": [("deal", name) for name in [*NAMED, *(f"{t}|{p}" for t, p in D69_GRID)]] + [("rule", name) for name in ("small", "7", "5", "2")]}


HINGES = (f"{CAPTIONS}|1|320", f"{CAPTIONS}|6|320", f"{TREE}|1|560", f"{TREE}|6|560", f"{TREE}|1|800")
DEALT = (f"{CAPTIONS}|6|80", f"{TREE}|6|80", f"{CAPTIONS}|1|320", f"{TREE}|1|560")
PARTS = {"yes": yes_part, "links": links_part, "m": m_part, "held": held_part, "pools": pools_part, "way": way_part, "k": k_part, "plant": plant_part,
         "price": price_part, "deal": deal_part, "rule": rule_part}


def file_of(folder: Path, part: tuple) -> Path:
    return folder / (" ".join(("m", *part[1:]) if part[0] == "held" else part) + ".npz")


def work(job: tuple) -> str:
    folder, part = job
    PARTS[part[0]](folder, *part[1:])
    return " ".join(part)


def run(folder: Path, wanted: list[str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with Workers(2) as workers:
        for name, parts in stages().items():
            if not wanted or name in wanted:
                missing = [(folder, part) for part in parts if not file_of(folder, part).exists()]
                for done in workers.imap_unordered(work, missing):
                    print(done, flush=True)


# ---------------------------------------------------------------- counts

LIMIT, SHAPE_LIMIT, REDRAWS = 1.15, 1.3, 1000


def inside(value: float, limit: float) -> bool:
    return 1 / limit <= value <= limit


def of_pools(folder: Path, setting: str) -> list[dict]:
    parts = [[load(folder, f"pools {shape} {setting} {block}") for block in "01"] for shape in SHAPES]
    return [{key: np.concatenate([part[key] for part in two]) for key in two[0]} for two in parts]


def ratios(real: list, variances: list[np.ndarray]) -> list[float]:
    return [float(goal / np.sqrt(found.mean())) for goal, found in zip(real, variances)]


def setting_counts(folder: Path, setting: str) -> dict:
    pools, real = of_pools(folder, setting), stored()
    variances = [found["variance"] for found in pools]
    spread, half = ratios(real["spread"], variances), [float(goal / found["half"].mean()) for goal, found in zip(real["half"], pools)]
    level = np.array([found["level"].mean(axis=0) for found in pools]) / np.array(real["level"])
    rng = np.random.default_rng([SEED, 20])
    redrawn = [np.mean(ratios(real["spread"], [rng.choice(v, len(v)) for v in variances])) for _ in range(REDRAWS)]
    middle = [np.sqrt(v.mean()) for v in variances]
    luck = [np.mean([np.sqrt(rng.choice(v)) / own for v, own in zip(variances, middle)]) for _ in range(REDRAWS)]
    out = {"Q": float(np.mean(spread)), "ratios": spread, "spread": [float(own) for own in middle], "Q half": float(np.mean(half)), "half ratios": half,
           "level": level.mean(axis=0).tolist(), "level fits": all(inside(row, LIMIT) for row in level.mean(axis=0)),
           "Q error": np.percentile(redrawn, [2.5, 97.5]).tolist(), "luck": np.percentile(luck, [2.5, 97.5]).tolist(),
           "pools below the real one": [int((np.sqrt(v) < goal).sum()) for v, goal in zip(variances, real["spread"])],
           "middle 95 pools": [np.percentile(np.sqrt(v), [2.5, 97.5]).tolist() for v in variances],
           "lead": [float(found["lead"].mean()) for found in pools], "together": [found["together"].mean(axis=0).tolist() for found in pools],
           "agreement": [float(found["agreement"].mean()) for found in pools], "hits a pair": [float(found["hits"].mean()) for found in pools]}
    for name in ("loose", "one shuffle"):
        if not np.isnan(pools[0][name]).any():
            out[name] = ratios(real[name], [found[name] for found in pools])
    out["matches"] = inside(out["Q"], LIMIT) and all(inside(r, SHAPE_LIMIT) for r in spread) and out["level fits"]
    return out


def question_1(folder: Path) -> dict:
    out = {setting: setting_counts(folder, setting) for setting in [*SETTINGS, *OTHER_KNOWLEDGE, HELD]}
    for setting, found in out.items():
        if (folder / f"links P5 {setting}.npz").exists():
            found["links"] = [load(folder, f"links {shape} {setting}")["links"].tolist() for shape in SHAPES]
        if setting not in OTHER_KNOWLEDGE:
            found["m"] = [m_of(folder, shape, setting) for shape in SHAPES]
    out[HELD]["own pair"] = [[float(load(folder, f"m {shape} {HELD}")[key]) for key in ("own_pair", "share")] for shape in SHAPES]
    return out


def d76_way(folder: Path, setting: str) -> dict:
    tries = [np.concatenate([load(folder, f"way {shape} {setting} {block}")["tries"] for block in "01"]) for shape in SHAPES]
    spread, half = [float(t[:, 0].std()) for t in tries], [float((t[:, 2] - t[:, 1]).mean() / 2) for t in tries]
    real = stored()
    return {"spread": spread, "half": half, "Q": float(np.mean(np.array(real["spread"]) / spread)), "Q half": float(np.mean(np.array(real["half"]) / half))}


def second_target(folder: Path, setting: str) -> dict:
    found, real = [load(folder, f"k {shape} {setting}") for shape in SHAPES], stored()
    spread = ratios(real["planted spread"], [one["variance"] for one in found])
    half = [float(goal / one["half"].mean()) for goal, one in zip(real["planted half"], found)]
    rng = np.random.default_rng([SEED, 21])
    redrawn = [np.mean(ratios(real["planted spread"], [rng.choice(one["variance"], K_POOLS) for one in found])) for _ in range(REDRAWS)]
    return {"K": float(np.mean(spread)), "ratios": spread, "K half": float(np.mean(half)), "error": np.percentile(redrawn, [2.5, 97.5]).tolist(),
            "doses": [one["doses"].tolist() for one in found], "lead": [float(one["lead"].mean()) for one in found]}


def price_table(folder: Path) -> dict:
    out = {}
    for form in FORMS:
        for seeds, sizes in GRID.items():
            for pairs in sizes:
                name = f"{form}|{seeds}|{pairs}"
                if all((folder / f"price {name} {block}.npz").exists() for block in "0123"):
                    tries = np.concatenate([load(folder, f"price {name} {block}")["tries"] for block in "0123"])
                    out[name] = price_counts(tries, planted_in(folder, name))
    return out


def old_cells(folder: Path) -> dict:
    out: dict = {"deal": {}, "rule": {}}
    for name in [*NAMED, *(f"{t}|{p}" for t, p in D69_GRID)]:
        tries = load(folder, f"deal {name}")["tries"]
        out["deal"][name] = {count: [int(found.sum()), len(found)] for count, found in (
            ("no reading", ~tries[:, 0]), ("nothing", tries[:, 1]), ("each drive", tries[:800, 2]), ("each drive, more tries", tries[:, 2]),
            ("whole pairs", tries[:, 3]))}
    for name in ("small", "7", "5", "2"):
        tries = load(folder, f"rule {name}")["tries"]
        columns = [(False, 4)] if name == "small" else D67_COLUMNS
        out["rule"][name] = {f"{'routes' if routes else 'nothing'}, {wasted} wasted": [int((tries[:, n] == 1).sum()), int((tries[:, n] == -1).sum())]
                             for n, (routes, wasted) in enumerate(columns)}
    return out


def added(folder: Path) -> dict:
    more = {name: np.concatenate([load(folder, f"price {name} {block}")["tries"] for block in "4567"]) for name in HINGES}
    return {"one name a pair": setting_counts(folder, WHOLE) | {"links": [load(folder, f"links {shape} {WHOLE}")["links"].tolist() for shape in SHAPES]},
            "more tries": {name: price_counts(tries, planted_in(folder, name)) for name, tries in more.items()},
            "matched deal": {name: load(folder, f"yes {name}")["tries"].sum(axis=0).tolist() for name in DEALT}}


def write(folder: Path) -> None:
    found = {"stored": stored(), "question 1": question_1(folder), "D76's way": {s: d76_way(folder, s) for s in ("base", "all")},
             "second target": {s: second_target(folder, s) for s in ("base", "all")}, "mean m": mean_m(folder), "price": price_table(folder),
             **old_cells(folder), "added": added(folder)}
    OUT.write_text(json.dumps(found, indent=1) + "\n")


# ---------------------------------------------------------------- the words, as the plan fixes them

def first_word(found: dict) -> tuple[str, list[str]]:
    every, base = found["all"], found["base"]
    alone = [f for f in sorted(ALL) if found[f"only {f}"]["matches"]]
    closed = 1 - log(every["Q"]) / log(base["Q"])
    marks = [] if every["matches"] or not (base["matches"] or alone) else ["but not with all five"]
    marks += [f"feature {f}: enough, but not needed" for f in alone if found[f"without {f}"]["matches"]]
    if not base["matches"] and base["luck"][0] <= base["Q"] <= base["luck"][1]:
        marks.append("the real side cannot tell")
    shapes_fit = all(inside(r, SHAPE_LIMIT) for r in every["ratios"])
    rules = [("the comparison was unlike", base["matches"]), (f"explained by {alone}", bool(alone)), ("explained only together", every["matches"]),
             ("the scatter fits at a wrong level", inside(every["Q"], LIMIT) and shapes_fit), ("too wide", every["Q"] < 1 / LIMIT),
             ("partly explained", inside(every["Q"], LIMIT) or closed >= 0.5), ("not explained", True)]
    return next(word for word, holds in rules if holds), marks


def smallest(success: dict[int, bool]) -> int | None:
    """The smallest size that succeeds, there and at every larger size that was run."""
    kept = None
    for size in sorted(success, reverse=True):
        if not success[size]:
            break
        kept = size
    return kept


def number_of_pairs(price: dict, form: str, parts: tuple = ("clean", "found"), strengths=range(3)) -> dict:
    out = {}
    for seeds, sizes in GRID.items():
        cells = {pairs: price[f"{form}|{seeds}|{pairs}"] for pairs in sizes if f"{form}|{seeds}|{pairs}" in price}
        out[seeds] = smallest({pairs: min(cell[part][n] for part in parts for n in strengths) >= ENOUGH for pairs, cell in cells.items()})
    return out


def price_word(larger: int | None) -> str:
    if larger is None or larger > 1200:
        return "the arithmetic was too low"
    return "the arithmetic holds" if larger >= 800 else "the arithmetic was too high"


def d69_word(cells: dict, kind: str, upper: int, below: int) -> tuple[str, dict]:
    """The plan's word for one half of "32 to 80 failing pairs"."""
    words = {}
    for types, pairs in D69_GRID:
        cell = cells[f"{types}|{pairs}"]
        low, high = binomtest(*cell[kind]).proportion_ci(0.95, method="exact")
        unread = cell["no reading"][0] > 0.2 * cell["no reading"][1]
        words[types, pairs] = "cannot be read" if unread else "enough" if low > 0.8 else "too few" if high < 0.8 else "at the line"
    at, under = [words[t, upper] for t in (2, 3, 5, 7, 10)], [words[t, below] for t in (2, 3, 5, 7, 10) if (t, below) in words]
    if {"too few", "cannot be read"} & set(at) or "enough" in under:
        return "moves", words
    return ("holds" if set(at) == {"enough"} else "at the line"), words


def fair(count: int, tries: int = 600) -> str:
    low, high = binomtest(count, tries).proportion_ci(0.95, method="exact")
    return "fair enough" if high < 0.10 else "not fair" if low > 0.10 else "in between"


def read() -> None:
    found = json.loads(OUT.read_text())
    q1 = found["question 1"]
    print("| Setting | Q | P5, P3, P2 | error of Q | half width | level | below the real one | pair together |", "|" + "---|" * 8, sep="\n")
    for name, one in q1.items():
        print(f"| {name} | {one['Q']:.2f} | {', '.join(f'{r:.2f}' for r in one['ratios'])} | {one['Q error'][0]:.2f} to {one['Q error'][1]:.2f} | "
              f"{one['Q half']:.2f} | {', '.join(f'{r:.2f}' for r in one['level'])} | {one['pools below the real one']} | "
              f"{', '.join(f'{pair[0][0]:.2f}' for pair in one['together'])} |")
    print("question 1:", *first_word(q1))
    print("held out:", {name: {key: round(float(np.mean(q1[name][key])), 2) for key in ("loose", "one shuffle")} for name in ("base", "all", HELD)})
    print("D76's way:", {name: (round(one["Q"], 2), round(one["Q half"], 2)) for name, one in found["D76's way"].items()})
    print("second target:", {name: (round(one["K"], 2), round(one["K half"], 2)) for name, one in found["second target"].items()})
    print("| Price | clean | found | covered | honest clean | honest found |", "|" + "---|" * 6, sep="\n")
    for name, cell in found["price"].items():
        print("| " + " | ".join([name.replace("|", ", "), *(", ".join(map(str, cell[key])) for key in ("clean", "found", "covered", "honest clean", "honest found"))]) + " |")
    sizes = {form: number_of_pairs(found["price"], form) for form in FORMS}
    print("pairs:", sizes)
    if len(found["price"]) == sum(map(len, GRID.values())) * len(FORMS):
        numbers = [min((n for n in sizes[form].values() if n), default=None) for form in FORMS]
        print("the word of the price, if its first two rules do not apply:", price_word(None if None in numbers else max(numbers)))
    for name, cell in found["deal"].items():
        print(name, cell)
    for kind, upper, below in (("each drive", 40, 20), ("whole pairs", 80, 32)):
        print("D69,", kind, *d69_word(found["deal"], kind, upper, below))
    for name, cell in found["rule"].items():
        print("D67,", name, {column: (sum(two), fair(sum(two))) for column, two in cell.items()})


# ---------------------------------------------------------------- beside the first program

FIRST_NAME = {"base": "base", "all": "all five", "bound": "pairs kept whole", "all, bound": "all five, pairs kept whole",
              **{f"only {f}": f"feature {f} alone" for f in sorted(ALL)}, **{f"without {f}": f"all but feature {f}" for f in sorted(ALL)}}
FIRST_KIND = {"knows nothing": "nothing", "each drive": "each drive"}


def first_settings(first: dict) -> dict:
    q1 = first["question_1"]
    return {**{mine: q1["settings"][theirs] for mine, theirs in FIRST_NAME.items()},
            **{f"{setting}, {mine}": q1["other_kinds_of_lists"][FIRST_NAME[setting]][theirs] for setting in ("base", "all") for mine, theirs in FIRST_KIND.items()}}


def pairs_of_counts(first: dict, second: dict) -> list[tuple]:
    """(p, where, which count, first count, second count, tries of both) for every count that both programs have."""
    rows = []
    for name, cell in second["price"].items():
        form, seeds, pairs = name.split("|")
        theirs = first["price"]["cells"][form][f"{seeds} seeds, 10 types, {pairs} pairs"]
        both = theirs["no_lead"] + theirs["lead"]
        for mine, key, parts in (("clean", "clean", theirs["no_lead"]), ("looser", "looser", theirs["no_lead"]), ("found", "found", theirs["lead"]),
                                 ("covered", "covered", both), ("honest clean", "yardstick", theirs["no_lead"]), ("honest found", "yardstick", theirs["lead"])):
            rows += [(name, f"{mine} {n}", part[key], count, 1000, 1000) for n, (part, count) in enumerate(zip(parts, cell[mine]))]
    named = {"H29's printed totals": "H29's shape"}
    for name, cell in second["deal"].items():
        theirs = first["d69"]["cells"][named.get(name, name) if "|" not in name else "6 seeds, {} types, {} pairs".format(*name.split("|"))]
        rows += [(name, key, theirs["yes"][n], cell[key][0], tries, cell[key][1])
                 for n, (key, tries) in enumerate(zip(("nothing", "each drive", "whole pairs"), theirs["tries"]))]
        rows.append((name, "no reading", theirs["unread"][2], cell["no reading"][0], theirs["tries"][2], cell["no reading"][1]))
    shape = {"7": "7 types, 320 pairs", "5": "5 types, 128 pairs", "2": "2 types, 80 pairs", "small": "7 types, 40 pairs"}
    for name, cell in second["rule"].items():
        for column, (won, lost) in cell.items():
            theirs = first["d67"]["cells"][f"{shape[name]}, follow {column}"]
            rows += [(f"D67 {name}, {column}", "captions", theirs["captions"], won, 600, 600), (f"D67 {name}, {column}", "rival", theirs["rival"], lost, 600, 600)]
    return sorted((float(fisher_exact([[a, m - a], [b, n - b]])[1]), *rest) for rest in rows for _, _, a, b, m, n in [rest])


def overlap(a: int, b: int, m: int, n: int) -> bool:
    (low, high), (other_low, other_high) = (binomtest(count, tries).proportion_ci(0.95, method="exact") for count, tries in ((a, m), (b, n)))
    return low <= other_high and other_low <= high


def full_price_word(found: dict, larger: int | None) -> str:
    """The plan's three rules in their order."""
    base, every, word = found["question 1"]["base"], found["question 1"]["all"], first_word(found["question 1"])
    fits = {setting: inside(found["second target"][setting]["K"], LIMIT) for setting in ("base", "all")}
    if word[0] == "the comparison was unlike" and "but not with all five" not in word[1] and inside(base["Q half"], LIMIT) and fits["base"]:
        return "D76's price stands"
    interval = inside(every["Q half"], LIMIT) and all(inside(r, SHAPE_LIMIT) for r in every["half ratios"])
    return price_word(larger) if every["matches"] and interval and fits["all"] else "price open"


def compare() -> None:
    first, second = json.loads((HERE / "results.json").read_text()), json.loads(OUT.read_text())
    q1, theirs = second["question 1"], first_settings(first)
    kinds = [{q1[setting]["matches"], *(q1[f"{setting}, {kind}"]["matches"] for kind in FIRST_KIND)} for setting in ("base", "all")]
    print("question 1:", first["question_1"]["word"], first["question_1"]["marks"], "|", *first_word(q1), "hangs on the lists' knowledge:", any(len(kind) > 1 for kind in kinds))
    sizes = {form: number_of_pairs(second["price"], form) for form in FORMS}
    numbers = [min((n for n in sizes[form].values() if n), default=None) for form in FORMS]
    print("price:", first["price"]["word"], first["price"]["N"], "|", full_price_word(second, None if None in numbers else max(numbers)), numbers, sizes)
    print("D69:", first["d69"]["ranges"], "|", [d69_word(second["deal"], *half)[0] for half in (("each drive", 40, 20), ("whole pairs", 80, 32))])
    print("| Setting | Q first, second | half width first, second |", "|---|---|---|", sep="\n")
    for name, one in theirs.items():
        print(f"| {name} | {one['Q']:.3f}, {q1[name]['Q']:.3f} | {one['half_Q']:.3f}, {q1[name]['Q half']:.3f} |")
    gaps = {(name, mine): abs(q1[name][mine] / one[key] - 1) for name, one in theirs.items() for mine, key in (("Q", "Q"), ("Q half", "half_Q"))}
    print("largest difference of a Q or a half width:", max(gaps.items(), key=lambda gap: gap[1]), "| a setting that matches in one program only:",
          [name for name, one in theirs.items() if one["matches"] != q1[name]["matches"]])
    for setting in ("base", "all"):
        print(f"K, {setting}:", round(first["second_target"][FIRST_NAME[setting]]["Q"], 3), "|", round(second["second target"][setting]["K"], 3),
              "D76's way:", round(first["question_1"]["d76s_way"][FIRST_NAME[setting]]["Q"], 3), "|", round(second["D76's way"][setting]["Q"], 3))
    rows = pairs_of_counts(first, second)
    print("| Count | Compared | p below 0.05 | 0.01 | 0.001 | Smallest p | Intervals that do not overlap |", "|---|---:|---:|---:|---:|---:|---:|", sep="\n")
    for key in sorted({row[2] for row in rows}):
        mine = [row for row in rows if row[2] == key]
        print(f"| {key} | {len(mine)} | {' | '.join(str(sum(row[0] < line for row in mine)) for line in (0.05, 0.01, 0.001))} | {mine[0][0]:.2g} | "
              f"{sum(not overlap(*row[3:]) for row in mine)} |")
    print(len(rows), "counts; those whose intervals do not overlap:", *(row for row in rows if not overlap(*row[3:])), sep="\n")
    print("added:", {name: second["added"]["one name a pair"][name] for name in ("Q", "Q half", "level", "together", "pools below the real one")})
    for name, cell in second["added"]["more tries"].items():
        form, seeds, pairs = name.split("|")
        theirs = first["price"]["cells"][form][f"{seeds} seeds, 10 types, {pairs} pairs"]["no_lead"][2]["clean"]
        counts = [theirs, second["price"][name]["clean"][2], cell["clean"][2]]
        print(name, counts, *(round(end, 3) for end in binomtest(sum(counts), 3000).proportion_ci(0.95, method="exact")), "found", cell["found"],
              "off in standard errors", [round(off, 1) for off in cell["off in standard errors"]])
    for name, yes in second["added"]["matched deal"].items():
        form, seeds, pairs = name.split("|")
        theirs = first["price"]["cells"][form][f"{seeds} seeds, 10 types, {pairs} pairs"]
        print("matched deal,", name, [part["yes"] for part in theirs["no_lead"] + theirs["lead"]], yes)


if __name__ == "__main__":
    if sys.argv[1] in ("read", "compare"):
        {"read": read, "compare": compare}[sys.argv[1]]()
    elif sys.argv[1] == "write":
        write(Path(sys.argv[2]))
    else:
        run(Path(sys.argv[2]), sys.argv[3:])
