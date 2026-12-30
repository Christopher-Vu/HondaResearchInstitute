"""D77 (post hoc): why do leads without knowledge scatter less on made-up pools than on H28's drives, and what does a clean answer cost on made-up pools that
have five features of the real ones? On made-up pools and stored totals only.

Protocol docs/research/experiments/d77-scatter-of-leads/protocol.md (97edbd67, repaired in 461da723 and f18078b8), committed before this file. Scorer, interval,
planted links and the counting of a price are D76's, the rival's list and D67's names are D67's, the deals and the no-reading rule are D63's and D66's, all
imported. `targets` and `plant` are copies of D74's, because its program opens H28's stored lists. The data files opened are the test pools' route manifest and
stored totals of D64, D67, D69, D72, D74 and D76.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d77-scatter-of-leads
    python $D/run.py dials FOLDER 0        # links and agreement, half of the parts. The other half with 1, side by side
    python $D/run.py check FOLDER abcdefg  # the lines that must hold first. They can be split over two processes
    python $D/run.py forecast FOLDER       # minutes, from a few tries with test numbers
    python $D/run.py work FOLDER 0         # the counts, half of the parts. The other half with 1
    python $D/run.py tuned FOLDER 0        # only if all five features leave the scatter too small. The other half with 1
    python $D/run.py write FOLDER          # results.json and the tables

FOLDER lies outside the repository and holds one file a part. A part prints that it is done and no count.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations
from math import prod
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
spec = importlib.util.spec_from_file_location("d77_d76_run", HERE.parent / "d76-price-of-a-clean-answer/run.py")
d76 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d76
spec.loader.exec_module(d76)
d69, d67, d66, d63, views = d76.d69, d76.d67, d76.d66, d76.d63, d76.views

SLOTS, RUNS, LINKS, KNOWN, AGAINST = d76.SLOTS, d76.RUNS, d76.LINKS, d76.KNOWN, d76.AGAINST
TYPES, ROOM = list(d67.TYPES), np.array([len(named) for named in d67.TYPES.values()])
WALL = TYPES.index(views.CEILING_CONTROL)
CANDIDATES = np.flatnonzero(np.arange(len(TYPES)) != WALL)

LABELS, SHAPES = ("P5", "P3", "P2"), list(d76.LIKE.values())
CAPTION_SIZES = ((55, 46, 41, 39, 36, 26, 25, 23, 14, 10), (80, 52, 42, 39, 33, 31, 21, 10, 7))  # d54's protocol, runs 0 and 5 on P5
TYPE_PAIRS = ((10, 8, 8, 5, 4, 3, 2), (10, 5, 5, 4, 3), (10, 7, 7, 5, 4))                         # d63's protocol
RATES, PRICE_RATE = (1.011, 1.258, 0.836), 1.035                                                   # a in Beta(a, 1.7 - a)
OTHERS, OTHER_PAIRS = ((57, 50, 48), (50, 20, 37), (26, 19, 22)), (19, 24, 20)                     # results/h28/read-s*.json, added up
PRICE_OTHERS, PRICE_OTHER_PAIRS = (0.217, 0.138, 0.174), 0.657

POOLS, BLOCK, TRIES_A_POOL, INTERVALS, DEALS = 200, 50, 100, 5, 100
KNOWING_POOLS, KNOWING_TRIES, KNOWING_LIFT = 50, 20, 0.07


# ---------------------------------------------------------------- the settings, and what is stored about the real pools

class Setting(NamedTuple):
    features: frozenset = frozenset()
    own: float = d76.OWN_PAIR  # the chance that a drive that names no type names its pair


FIVE = frozenset({1, 2, 3, 4, 5})
BASE, ALL, BOUND, BOUND_ON_ALL = "base", "all five", "pairs kept whole", "all five, pairs kept whole"
SETTINGS = {BASE: Setting(), **{f"feature {n} alone": Setting(frozenset({n})) for n in sorted(FIVE)}, ALL: Setting(FIVE),
            **{f"all but feature {n}": Setting(FIVE - {n}) for n in sorted(FIVE)}, BOUND: Setting(own=1.0), BOUND_ON_ALL: Setting(FIVE, 1.0)}
TUNED = {f"all five, pair chance {own}": Setting(FIVE, own) for own in (0.7, 0.8, 0.9)}
NAMES = [*SETTINGS, *TUNED]
WHOLE, NOTHING, EACH = KINDS = ("whole pairs", "nothing", "each drive")  # what the lists know


def stored_file(name: str) -> dict:
    return json.loads((HERE.parent / name / "results.json").read_text())


@lru_cache(1)
def stored() -> dict[str, dict]:
    """The real pools' totals, all printed by earlier studies."""
    d74, d72, d64, like = (stored_file(name) for name in ("d74-false-winners-equal-lists", "d72-one-grouping-rule", "d64-object-words", "d76-price-of-a-clean-answer"))
    out = {}
    for label, seeds, old in zip(LABELS, ("s27_31", "s27_29", "s30_31"), d76.LIKE):
        def leads(count: str, first: str = "caption", form: str = "separate") -> dict:
            return next(c for c in d74["comparisons"] if (c["pool"], c["first"], c["second"], c["form"]) == (label, first, "B3_behaviour", form))["counts"][count]["own"]

        kept = leads("no signal, pairs kept")
        knowing = next(c for c in d74["planted"] if (c["pool"], c["form"], c["sizes"], c["setting"]) == (label, "separate", "own", "both know equally"))["found"]
        level = next(c for c in d72["cells"] if (c["pool"], c["descriptions"], c["row"], c["metric"], c["rule"]) == (label, "first", "B3_behaviour", d63.LOCKED, "main"))
        chance, made_up = level["chance"]["pairs_kept"], like["like"]["pools"][old]
        out[label] = {
            "spread": spread_of(kept), "half_width": kept["half_width"], "mean_lead": kept["mean_lead"],
            "knowing_spread": spread_of(knowing), "knowing_half_width": knowing["half_width"],
            "single_drives": spread_of(leads("no signal")), "one_shuffle": spread_of(leads("no signal, one shuffle for six runs")),
            "second_descriptions": spread_of(leads("no signal, pairs kept", "caption_round2")), "one_tree": spread_of(leads("no signal, pairs kept", form="one Ward tree")),
            "level": [chance["captions"], chance["rebuilt"]], "lift": [level["captions"] - chance["captions"], level["rebuilt"] - chance["rebuilt"]],
            "agreement": d64["pools"][seeds]["first"]["first_seeds"]["lists_alike"]["caption_row_with_itself"],
            "tree": tuple(d72["pools"][label]["rebuilt"]["B3_behaviour"]["10"]), "made_up_spread": made_up["spread"][0], "made_up_half_width": made_up["half_width"][0]}
    return out


def spread_of(count: dict) -> float:
    return count["half_width"] / (1.96 * count["width_over_spread"])


# ---------------------------------------------------------------- one made-up pool

class Plan(NamedTuple):
    """D67's five numbers, then the features of a pool. Empty means: as D67 draws it."""
    types: int
    pairs: int
    failing: int
    seeds: int
    copies: int
    per_type: tuple = ()             # feature 3: failing pairs of each counted type, largest first
    rate: float = 0.8                # feature 4
    others: tuple = ()               # feature 5: shares of other types with the object, twins of counted types, other twins
    other_pairs: int | None = None   # feature 5: pairs of the first of these. None: as many as failing drives


def plan_of(setting: Setting, shape: int) -> Plan:
    on = setting.features
    return Plan(*SHAPES[shape], per_type=TYPE_PAIRS[shape] if 3 in on else (), rate=RATES[shape] if 4 in on else 0.8,
                others=OTHERS[shape] if 5 in on else (), other_pairs=OTHER_PAIRS[shape] if 5 in on else None)


def made_up(rng, plan: Plan) -> Pool:
    """With one seed a type can miss its 5 failing drives. Then the whole pool is drawn again, as in D69."""
    while True:
        types, fails = drawn_failures(rng, plan)
        if min(fails[routes_of(plan.copies, t), 0].sum() for t in types) >= views.MIN_FAILING:
            return Pool(types, fails, plan.copies)


def routes_of(copies: int, kind: int) -> np.ndarray:
    first = ROOM[:kind].sum() * copies
    return np.arange(first, first + ROOM[kind] * copies)


def drawn_failures(rng, plan: Plan) -> tuple[list[int], np.ndarray]:
    """The counted types, and which drives fail as (route, 0 with the object or 1 without, seed). Without features the draws are D67's, one by one."""
    fails = np.zeros((ROOM.sum() * plan.copies, 2, plan.seeds), bool)
    types, behind = types_with_sizes(rng, plan) if plan.per_type else types_dealt_evenly(rng, plan)
    least = 1 if plan.seeds == 1 else views.MIN_FAILING
    for routes in behind:
        mine = np.zeros((len(routes), plan.seeds), bool)
        while mine.sum() < least:
            mine = np.array([failing_pair(rng, plan) for _ in routes])
        fails[routes, 0] = mine
    counted = np.isin(np.repeat(np.arange(len(ROOM)), ROOM * plan.copies), types)
    free = np.stack([~counted, np.ones(len(counted), bool)], 1)
    weight = np.zeros(free.shape)
    weight[free] = rng.gamma(0.5, size=free.sum()) + 0.01
    if plan.others:
        place_others(rng, plan, fails, counted, weight)
    else:
        spread_out(rng, fails, weight, plan.failing - fails.sum())
    return types, fails


def types_dealt_evenly(rng, plan: Plan) -> tuple[list[int], list[np.ndarray]]:
    types: list[int] = []
    while ROOM[types].sum() * plan.copies < plan.pairs:
        types = CANDIDATES[rng.choice(len(CANDIDATES), plan.types, replace=False)].tolist()
    cards = np.concatenate([routes_of(plan.copies, t) for t in types])
    of_type = np.repeat(np.arange(len(types)), ROOM[types] * plan.copies)
    chosen, least = np.array([], int), 3 if plan.seeds == 2 else 2
    while np.bincount(of_type[chosen], minlength=len(types)).min() < least:
        chosen = rng.choice(len(cards), plan.pairs, replace=False)
    return types, [cards[chosen[of_type[chosen] == n]] for n in range(len(types))]


def types_with_sizes(rng, plan: Plan) -> tuple[list[int], list[np.ndarray]]:
    """Feature 3: types are drawn until the numbers, largest first, fit their routes, largest first."""
    while True:
        types = CANDIDATES[rng.choice(len(CANDIDATES), plan.types, replace=False)]
        types = types[np.argsort(-ROOM[types], kind="stable")]
        if (ROOM[types] * plan.copies >= plan.per_type).all():
            return types.tolist(), [rng.choice(routes_of(plan.copies, t), n, replace=False) for t, n in zip(types, plan.per_type)]


def failing_pair(rng, plan: Plan) -> np.ndarray:
    fails = np.zeros(plan.seeds, bool)
    while not fails.any():
        fails = rng.random(plan.seeds) < rng.beta(plan.rate, round(1.7 - plan.rate, 9))
    return fails


def spread_out(rng, fails: np.ndarray, weight: np.ndarray, drives: int) -> int:
    """That many more failing drives where weight is above 0, by weight and without repeats. Returns how many found no place."""
    chance = np.where(fails, 0, weight[..., None]).ravel()
    free = np.flatnonzero(chance)
    now = min(drives, len(free))
    if now > 0:
        fails.reshape(-1)[free[rng.choice(len(free), now, replace=False, p=chance[free] / chance.sum())]] = True
    return drives - now


def shared_out(total: int, shares) -> list[int]:
    """Whole numbers in proportion to the shares, the largest remainders rounded up."""
    exact = total * np.array(shares, float) / sum(shares)
    whole_part = np.floor(exact + 1e-9).astype(int)
    whole_part[np.argsort(whole_part - exact, kind="stable")[:total - whole_part.sum()]] += 1
    return whole_part.tolist()


def place_others(rng, plan: Plan, fails: np.ndarray, counted: np.ndarray, weight: np.ndarray) -> None:
    """Feature 5. The type that always fails, then the three other lines. A full line hands its rest to the next one."""
    fails[routes_of(plan.copies, WALL), 0] = True
    amounts = shared_out(plan.failing - int(fails.sum()), plan.others)
    candidates = ~counted
    candidates[routes_of(plan.copies, WALL)] = False
    candidates = np.flatnonzero(candidates)
    pairs = min(amounts[0], len(candidates), amounts[0] if plan.other_pairs is None else plan.other_pairs)
    chance = weight[candidates, 0]
    chosen = rng.choice(candidates, pairs, replace=False, p=chance / chance.sum())
    fails[chosen, 0, rng.integers(plan.seeds, size=pairs)] = True
    lines = [np.zeros_like(weight) for _ in amounts]
    lines[0][chosen, 0] = weight[chosen, 0]
    lines[1][counted, 1], lines[2][~counted, 1] = weight[counted, 1], weight[~counted, 1]
    left = 0
    for line, amount in [*zip(lines, [amounts[0] - pairs, *amounts[1:]]), *((line, 0) for line in lines)]:
        left = spread_out(rng, fails, line, amount + left)


@lru_cache(4)
def route_names(copies: int) -> list[str]:
    return [f"{pair}.{copy}" for named in d67.TYPES.values() for pair in named for copy in range(copies)]


@lru_cache(4)
def type_of_route(copies: int) -> np.ndarray:
    return np.repeat(np.arange(len(ROOM)), ROOM * copies)


class Pool(d76.MadeUpPool):
    """The failing drives of one pool as numbers, in D67's order. A list is an array with the place of every drive, or D67's groups of drive names. The pairs of
    the counted types come first, type by type."""

    def __init__(self, types: list[int], fails: np.ndarray, copies: int):
        self.types, self.fails, self.copies, self.units = types, fails, copies, [TYPES[t] for t in types]
        self.route, role, self.seed = np.nonzero(fails)
        self.with_object, kind = role == 0, type_of_route(copies)
        self.type = kind[self.route]
        behind = [t_routes[fails[t_routes, 0].any(1)] for t_routes in (routes_of(copies, t) for t in types)]
        counted, every = np.concatenate(behind), np.unique(self.route)
        self.column = np.concatenate([counted, every[~np.isin(every, counted)]])
        place = np.empty(len(kind), int)
        place[self.column] = np.arange(len(self.column))
        self.pair = place[self.route]
        self.labels = np.repeat(np.arange(len(types)), [len(routes) for routes in behind])
        self.counted = self.with_object & (self.pair < len(self.labels))
        self.hits = np.bincount(self.pair[self.counted], minlength=len(self.labels)).astype(np.float32)

    @cached_property
    def pairs(self) -> list[str]:
        names = route_names(self.copies)
        return [names[n] for n in self.column]

    @cached_property
    def weights(self) -> np.ndarray:
        return d76.pair_draws(self.copies)[1][self.column]

    @cached_property
    def model(self):
        return views.Model("made up", drive_dicts(self.route, self.with_object, self.seed, np.ones(len(self.route), bool), self.copies))

    @cached_property
    def whole(self):
        route, role, seed = (n.ravel() for n in np.indices(self.fails.shape))
        return views.Model("made up", drive_dicts(route, role == 0, seed, self.fails.ravel(), self.copies))

    @cached_property
    def index(self) -> dict[str, int]:
        return {r["id"]: n for n, r in enumerate(self.model.routes)}

    @cached_property
    def label_of_drive(self) -> np.ndarray:
        """The number of each drive's counted type, or -1."""
        return np.where(self.counted, self.labels[np.minimum(self.pair, len(self.labels) - 1)], -1)

    def seats(self, runs: list) -> tuple[np.ndarray, np.ndarray]:
        """(place of a list, pair): all failing drives, and those with the object."""
        slot, drive = [], []
        for n, run in enumerate(runs):
            if isinstance(run, np.ndarray):
                slot.append(n * SLOTS + run)
                drive.append(np.arange(len(run)))
            else:
                slot.append(n * SLOTS + np.repeat(np.arange(len(run)), [len(group) for group in run]))
                drive.append(np.array([self.index[name] for group in run for name in group]))
        slot, drive = np.concatenate(slot), np.concatenate(drive)
        key, wide = slot * len(self.column) + self.pair[drive], len(runs) * SLOTS * len(self.column)
        return tuple(np.bincount(found, minlength=wide).reshape(-1, len(self.column)).astype(np.float32) for found in (key, key[self.with_object[drive]]))

    def drives_by_place(self, runs: list) -> tuple[np.ndarray, np.ndarray]:
        every, with_object = self.seats(runs)
        return every, with_object[:, :len(self.labels)]

    def deals(self, rng, tries: int = d76.DEALS) -> tuple[bool, np.ndarray]:
        """As in D76: if the matched shuffle can read this pool, and the types of the pairs, as they are and then dealt by D63's function."""
        by_name = np.argsort(self.pairs[:len(self.labels)])
        cards = SimpleNamespace(labels=self.labels, shuffled_together={d63.MATCHED: [by_name[self.hits[by_name] == n] for n in np.unique(self.hits)]})
        return d66.unread(cards) is None, np.vstack([self.labels[None], d63.Table.deal(cards, d63.MATCHED, tries, rng)])

    def with_types(self, every: np.ndarray, counted: np.ndarray, labels: np.ndarray) -> np.ndarray:
        """(list, draw): each list's score in every draw of pairs, with these types behind the counted pairs."""
        weights, parts = self.weights, [np.flatnonzero(labels == unit) for unit in range(len(self.units))]
        return d76.ranked_match((counted[:, part] @ weights[part] for part in parts), every @ weights, [self.hits[part] @ weights[part] for part in parts])


def drive_dicts(route, with_object, seed, failed, copies: int) -> list[dict]:
    names, kinds, roles = route_names(copies), type_of_route(copies), ("pilot_neighbourhood", "pilot_slice")
    return [{"id": f"{names[p]} {roles[o]} {s}", "pair": names[p], "role": roles[o], "failed": f, "practice_gaps": [TYPES[kinds[p]]] if o else [],
             "neighbourhood_of": [] if o else [TYPES[kinds[p]]]} for p, o, s, f in zip(route.tolist(), with_object.tolist(), seed.tolist(), failed.tolist())]


# ---------------------------------------------------------------- names and lists

class Making(NamedTuple):
    """How a row's lists are made. Without sizes and leaves they are D67's captions."""
    tree: bool = False
    sizes: tuple = ()             # feature 2: sizes of the groups, taken in turn
    leaves: float | None = None   # feature 1: a name's chance to leave its group from list to list. A tree with any number has one list


def makings_of(setting: Setting, shape: int, leaves: float | None) -> tuple[Making, Making]:
    on = setting.features
    return (Making(False, CAPTION_SIZES if 2 in on else (), leaves if 1 in on else None),
            Making(True, (stored()[LABELS[shape]]["tree"],) if 2 in on else (), 0.0 if 1 in on else None))


def by_appearance(names: np.ndarray) -> np.ndarray:
    _, first, number = np.unique(names, return_index=True, return_inverse=True)
    rank = np.empty(len(first), int)
    rank[np.argsort(first)] = np.arange(len(first))
    return rank[number]


def texts(pool: Pool, rng, link: float, own: float, each_drive: bool = False) -> np.ndarray:
    """What each failing drive is known by, as a number. The draws are those of D76's `whole_pairs`, or D67's `shared_names` itself."""
    if each_drive:
        named = list(d67.shared_names(pool.model, rng, link, own).values())
        return by_appearance(np.array(named))
    pairs, pair = np.unique(pool.route[pool.with_object], return_inverse=True)
    known = np.zeros(len(pool.route), bool)
    known[pool.with_object] = (rng.random(len(pairs)) < link)[pair]
    rest = np.flatnonzero(~known)
    rest = rest[rng.random(len(rest)) < own]
    named = len(ROOM) + len(pool.fails) + np.arange(len(pool.route))
    named[rest], named[known] = len(ROOM) + pool.route[rest], pool.type[known]
    return by_appearance(named)


def chances(rng, sizes: tuple) -> np.ndarray:
    return np.array(sizes) / sum(sizes) if sizes else rng.dirichlet(np.full(rng.integers(8, 11), 5.0))


def grouping(rng, names: np.ndarray, sizes: tuple) -> np.ndarray:
    chance = chances(rng, sizes)
    return rng.choice(len(chance), names.max() + 1, p=chance)[names]


def tree_grouping(rng, names: np.ndarray, sizes: tuple) -> np.ndarray:
    """Groups of one get a drive each. The names of all others go to the larger groups."""
    larger = tuple(size for size in sizes if size > 1)
    groups, ones = grouping(rng, names, larger), len(sizes) - len(larger)
    groups[rng.choice(len(names), ones, replace=False)] = len(larger) + np.arange(ones)
    return groups


def alike_groupings(rng, names: np.ndarray, sizes: tuple, leaves: float) -> list[np.ndarray]:
    chance, count = chances(rng, sizes), names.max() + 1
    first = rng.choice(len(chance), count, p=chance)
    return [np.where(rng.random(count) < leaves, rng.choice(len(chance), count, p=chance), first)[names] for _ in range(RUNS)]


def placed(groups: np.ndarray) -> np.ndarray:
    """The place of every drive: the largest group first, equal ones by their first drive. An empty group has no place."""
    _, first, group, size = np.unique(groups, return_index=True, return_inverse=True, return_counts=True)
    place = np.empty(len(first), int)
    place[np.lexsort((first, -size))] = np.arange(len(first))
    return place[group]


def row_lists(rng, names: np.ndarray, making: Making, turn: int) -> list[np.ndarray]:
    sizes = making.sizes or ((),)
    if making.tree:
        draw = tree_grouping if making.sizes else grouping
        found = [draw(rng, names, sizes[turn % len(sizes)]) for _ in range(RUNS if making.leaves is None else 1)]
    elif making.leaves is None:
        found = [grouping(rng, names, sizes[run % len(sizes)]) for run in range(RUNS)]
    else:
        found = alike_groupings(rng, names, sizes[turn % len(sizes)], making.leaves)
    return [placed(groups) for groups in found]


def made_rows(pool: Pool, makings, links, own: float, stream: list[int], turn: int, each_drive: bool = False) -> list:
    """One row for each making and its link. Every row has its own random stream."""
    rows = []
    for row, (making, link) in enumerate(zip(makings, links)):
        rng = np.random.default_rng([*stream, row])
        rows.append(row_lists(rng, texts(pool, rng, link, own, each_drive), making, turn))
    return rows


def runs_of(rows: list) -> list:
    return [run for row in rows for run in row]


# ---------------------------------------------------------------- question 1: D74's way of counting

def classes(pool: Pool) -> list[np.ndarray]:
    """The failing pairs of all types, by their failing drives with the object and without."""
    with_, all_ = (np.bincount(pool.pair[mine], minlength=len(pool.column)) for mine in (pool.with_object, slice(None)))
    kind = np.unique(with_ * (len(pool.pair) + 1) + all_, return_inverse=True)[1]
    return [np.flatnonzero(kind == k) for k in range(kind.max() + 1)]


def traded(rng, pool: Pool, tries: int) -> np.ndarray:
    """(try, pair): the pair whose seats this pair takes. Pairs trade within their class only."""
    order = np.tile(np.arange(len(pool.column)), (tries, 1))
    for cards in classes(pool):
        order[:, cards] = rng.permuted(order[:, cards], axis=1)
    return order


def shuffles(rng, pool: Pool, rows: int, tries: int) -> tuple[list[np.ndarray], np.ndarray]:
    """One order of the pairs for each row and try, and the types dealt anew to the counted pairs, both rows alike."""
    orders = [traded(rng, pool, tries) for _ in range(rows)]
    return orders, rng.permuted(np.tile(pool.labels, (tries, 1)), axis=1)


def kept_leads(pool: Pool, rows: list, rng, tries: int = TRIES_A_POOL, intervals: int = INTERVALS) -> dict:
    """`No signal, pairs kept`: the lead in every try, and the interval's ends in the first ones."""
    orders, dealt = shuffles(rng, pool, len(rows), tries)
    hot = (dealt[..., None] == np.arange(len(pool.units))).astype(np.float32)
    in_type, scores, draws = np.einsum("p,tpu->ut", pool.hits, hot), [], []
    for row, order in zip(rows, orders):
        every, with_object = pool.seats(row)
        both = np.einsum("gtp,tpu->ugt", with_object[:, order[:, :len(pool.labels)]], hot, optimize=True)
        scores.append(np.median(d76.ranked_match(both, every.sum(1)[:, None], in_type), axis=0))
        draws.append([np.median(pool.with_types(every[:, order[n]], with_object[:, order[n, :len(pool.labels)]], dealt[n]), axis=0) for n in range(intervals)])
    return {"leads": scores[0] - scores[1], "ends": np.array([views.contrast(a, b)["interval"] for a, b in zip(*draws)])}


def level(pool: Pool, rows: list, rng) -> tuple[np.ndarray, np.ndarray]:
    """Each row's score on the pool's own types, and its mean over matched deals with the lists as they are."""
    score = d76.middles(pool.in_deals(*pool.drives_by_place(runs_of(rows)), pool.deals(rng, DEALS)[1]), rows)
    return score[:, 0], score[:, 1:].mean(1)


def loose_leads(pool: Pool, rows: list, rng, tries: int = TRIES_A_POOL) -> np.ndarray:
    """(2, try): all failing drives change places, with one order for each of the first row's lists and one for the second row, then with one for each row."""
    n, count = len(pool.pair), len(pool.units)
    orders = [rng.permuted(np.tile(np.arange(n), (tries, 1)), axis=1) for _ in range(RUNS + 1)]
    in_type = np.bincount(pool.labels, pool.hits)[:, None]

    def score(run: np.ndarray, order: np.ndarray) -> np.ndarray:
        kind = pool.label_of_drive[order]
        key = ((kind * SLOTS + run) * tries + np.arange(tries)[:, None])[kind >= 0]
        both = np.bincount(key, minlength=count * SLOTS * tries).reshape(count, SLOTS, tries)
        return d76.ranked_match(both, np.bincount(run, minlength=SLOTS)[:, None], in_type)[0]

    first, second = rows
    rival = np.median([score(run, orders[-1]) for run in second], axis=0)
    return np.stack([np.median([score(run, orders[n * apart]) for n, run in enumerate(first)], axis=0) - rival for apart in (1, 0)])


# ---------------------------------------------------------------- the second target: both rows know something (D74's planting)

TEN = SLOTS


class Stop(Exception):
    """A list has fewer groups than there are types."""


@lru_cache(None)
def targets(groups: tuple[int, ...], types: tuple[int, ...]) -> list[int]:
    """The place of the group that each type gets. The largest type chooses first, by (11 - place) / 10 x smaller size / larger size."""
    if len(groups) < len(types):
        raise Stop("a list has fewer groups than there are types")
    free, found = list(range(len(groups))), {}
    for t in sorted(range(len(types)), key=lambda t: (-types[t], t)):
        found[t] = max(free, key=lambda g: (Fraction((TEN - g) * min(groups[g], types[t]), max(groups[g], types[t])), -g))
        free.remove(found[t])
    return [found[t] for t in range(len(types))]


def plant(groups: np.ndarray, target: list[int], type_of: np.ndarray, known: np.ndarray, occupant: np.ndarray, first: np.ndarray, then: np.ndarray) -> np.ndarray:
    """Known drives change seats with drives of their type's target that are not at home. Returns the new occupant of every seat."""
    occupant, inside, sizes = occupant.copy(), groups > 0, groups.sum(axis=1)
    filled = np.zeros(len(target) + 1, bool)  # the last place is for drives without a type
    goal = np.array([*target, 0])
    for t in sorted(range(len(target)), key=lambda t: (sizes[target[t]], target[t])):
        filled[t] = True
        seat = np.empty_like(occupant)
        seat[occupant] = np.arange(len(occupant))
        mine = first[(type_of[first] == t) & known[first]]
        away = mine[~inside[target[t], seat[mine]]]
        kind = type_of[occupant[then]]
        free = then[inside[target[t], then] & ~(filled[kind] & inside[goal[kind], then])]
        swaps = min(len(away), len(free))
        old, new = seat[away[:swaps]], free[:swaps]
        occupant[old], occupant[new] = occupant[new], occupant[old]
    return occupant


class Planting:
    """One try: every list of the first row and the whole second row are shuffled drive by drive. Then each row knows its pairs at any dose."""

    def __init__(self, pool: Pool, rows: list, rng):
        n, self.pool, self.rows = len(pool.pair), pool, rows
        apart = [[rng.permutation(n) for _ in rows[0]], [rng.permutation(n)] * len(rows[1])]
        draws = [(rng.random(len(pool.column)), rng.permutation(n), rng.permutation(n)) for _ in rows]
        types = tuple(int(size) for size in np.bincount(pool.labels, pool.hits))
        self.lists = []
        for row, orders, draw in zip(rows, apart, draws):
            groups = [run == np.arange(run.max() + 1)[:, None] for run in row]
            self.lists.append([(run, made, targets(tuple(int(size) for size in made.sum(1)), types), order, draw) for run, made, order in zip(row, groups, orders)])

    def at(self, doses) -> list:
        """The rows' lists after planting, with one dose for each row."""
        found = []
        for lists, dose in zip(self.lists, doses):
            found.append([])
            for run, groups, target, order, (u, first, then) in lists:
                occupant = plant(groups, target, self.pool.label_of_drive, (u < dose)[self.pool.pair], order, first, then)
                after = np.empty_like(run)
                after[occupant] = run
                found[-1].append(after)
        return found


def rows_with_enough_groups(pool: Pool, makings, links, own: float, stream: list[int], turn: int) -> list:
    """Drawn again while a list has fewer groups than there are types."""
    for again in range(1000):
        rows = made_rows(pool, makings, links, own, [*stream, again], turn)
        if min(run.max() + 1 for run in runs_of(rows)) >= len(pool.units):
            return rows
    raise Stop("no such lists in 1,000 draws")


# ---------------------------------------------------------------- the price

FORMS = ("captions' form", "tree form")
DESIGNS = {(1, 10): (80, 120, 160, 200, 240, 320, 400, 560, 800, 1000, 1200, 1600), (6, 10): (80, 160, 200, 320, 400, 560, 800, 1200)}  # seeds, types
PRICE_TRIES, PRICE_BLOCK, PLANT_BLOCK = 1000, 250, 100
STREAMS, D76_STREAMS = ([77, 4], [77, 5], [77, 6], [77, 7]), ([76, 1], [76, 2], [76, 3], [76, 4])  # pools, lists, planting pools, planting lists


def type_sizes(types: int, pairs: int, least: int) -> tuple[int, ...]:
    """The failing pairs of each type, largest first: from the 17 stored sizes, each divided by its pool's mean."""
    relative = sorted((size / np.mean(sizes) for sizes in TYPE_PAIRS for size in sizes), reverse=True)
    share = np.array([relative[int(len(relative) * (i + 0.5) / types)] for i in range(types)])
    share *= pairs / share.sum()
    sizes = np.maximum(np.floor(share + 1e-9).astype(int), least)
    while sizes.sum() < pairs:
        sizes[np.argmax(share - sizes)] += 1
    while sizes.sum() > pairs:
        sizes[np.argmax(np.where(sizes > least, sizes - share, -np.inf))] -= 1
    return tuple(sizes.tolist())


def fits(per_type: tuple[int, ...], copies: int) -> bool:
    """If the numbers, largest first, fit the roomiest types that count."""
    return bool((np.sort(ROOM[CANDIDATES])[::-1][:len(per_type)] * copies >= per_type).all())


def price_plan(seeds: int, types: int, pairs: int) -> Plan:
    b = 1.7 - PRICE_RATE
    drives = seeds * PRICE_RATE / 1.7 / (1 - prod((b + i) / (1.7 + i) for i in range(seeds)))
    failing, per_type, copies = round(pairs * drives / d76.COUNTED_SHARE), type_sizes(types, pairs, 5 if seeds == 1 else 2), d69.shape(seeds, types, pairs)[4]

    def others(copies: int) -> int:
        if seeds > 1:
            return round(PRICE_OTHER_PAIRS * pairs)
        return shared_out(failing - pairs - ROOM[WALL] * copies, PRICE_OTHERS)[0]

    while not fits(per_type, copies) or others(copies) > 30 * copies:
        copies += 1
    return Plan(types, pairs, failing, seeds, copies, per_type, PRICE_RATE, PRICE_OTHERS, None if seeds == 1 else others(copies))


def price_makings(leaves: float) -> list[Making]:
    return [Making(False, CAPTION_SIZES, leaves), Making(True, tuple(stored()[label]["tree"] for label in LABELS), 0.0)]


def price_try(plan: Plan, makings: list[Making], own: float, planted: list[list], attempt: int, streams=STREAMS) -> dict:
    """One pool, and for each form D76's nine rows: two at three strengths, and a third that leads by 0.05."""
    size = (plan.seeds, plan.types, plan.pairs)
    rng, rows = np.random.default_rng([*streams[0], *size, attempt]), []
    pool = made_up(rng, plan)
    for form, making in enumerate(makings):
        links = [*KNOWN, *KNOWN, *(1.0 if link is None else link for link in planted[form])]
        rows += made_rows(pool, [making] * 9, links, own, [*streams[1], form, *size, attempt], attempt)
    out = d76.measured(pool, rows, [(a + 9 * form, b + 9 * form) for form in range(len(makings)) for a, b in AGAINST], rng)
    return {"leads": out["leads"].reshape(len(makings), 6, 3), "shares": out["shares"].reshape(len(makings), 6), "scores": out["scores"].reshape(len(makings), 9),
            "readable": out["readable"], "counted": pool.hits.sum(), "failing": len(pool.pair)}


def price_planting(plan: Plan, makings: list[Making], own: float, number: int, streams=STREAMS) -> np.ndarray:
    """(form, link): the score of one row at eleven links, all from one random stream."""
    size = (plan.seeds, plan.types, plan.pairs)
    pool, rows = made_up(np.random.default_rng([*streams[2], *size, number]), plan), []
    for form, making in enumerate(makings):
        for link in LINKS:
            rng = np.random.default_rng([*streams[3], form, *size, number])
            rows.append(row_lists(rng, texts(pool, rng, link, own), making, number))
    return d76.point_scores(pool, rows)[0].reshape(len(makings), len(LINKS))


def planting_pools(pairs: int) -> int:
    return 400 if pairs <= 400 else 200


# ---------------------------------------------------------------- D69's and D67's cells

def paper_plan(shape: tuple) -> Plan:
    """D67's or D69's shape with features 3 and 4."""
    types, pairs, failing, seeds, copies = shape
    per_type = type_sizes(types, pairs, 2)
    while not fits(per_type, copies):
        copies += 1
    return Plan(types, pairs, failing, seeds, copies, per_type, PRICE_RATE)


D69_NAMED = {name: d69.NAMED[name] for name in ("H29's shape", "SimLingo's test pool", "UniAD's size")}
D69_CELLS = D69_NAMED | {f"6 seeds, {t} types, {p} pairs": d69.shape(6, t, p) for t in d69.TYPES for p in (20, 32, 40, 80, 160) if (t, p) != (10, 20)}
D69_COLUMNS = ((0, True), (0.3, True), (0.3, False))  # link, and if each drive names its type on its own
D69_TRIES = (800, 800, 1600)
D67_COLUMNS, WASTED = [(routes, peels) for routes in (False, True) for peels in range(4)], (0, 1, 3, 4)  # places that 0 to 3 peels waste
D67_CELLS = {"7 types, 320 pairs": (7, 320, 357 * 8, 6, 8), "5 types, 128 pairs": (5, 128, 340 * 8, 6, 8), "2 types, 80 pairs": (2, 80, 357 * 8, 6, 8),
             "7 types, 40 pairs": (7, 40, 357, 6, 1)}
D67_ONE_COLUMN = [(False, 3)]


def d69_try(plan: Plan, making: Making, columns: dict[int, tuple], pool_stream: list[int], list_stream: list[int]) -> dict:
    """If the matched deal reads the pool, and its share for captions against D67's rival with three peels, one for each column."""
    rng = np.random.default_rng(pool_stream)
    pool, rows = made_up(rng, plan), []
    for column, (link, each_drive) in columns.items():
        own = np.random.default_rng([*list_stream, column, pool_stream[-1]])
        rows.append(row_lists(own, texts(pool, own, link, d67.CAPTION_PAIR, each_drive), making, pool_stream[-1]))
        rows.append([d67.rival_list(pool.model, own, 0, d69.ROUTES, d69.PEELS)])
    readable, dealt = pool.deals(rng, d69.DEALS)
    score = d76.middles(pool.in_deals(*pool.drives_by_place(runs_of(rows)), dealt), rows)
    leads = score[::2] - score[1::2]
    return {"readable": readable, "shares": np.array([float(d63.shares(lead[1:], lead[0])) for lead in leads])}


def d67_try(plan: Plan, making: Making, columns: dict[int, tuple], pool_stream: list[int], list_stream: list[int]) -> dict:
    """The lead of captions over the rival with both ends of its interval, one for each kind of lists. Nobody has a link."""
    pool, rows = made_up(np.random.default_rng(pool_stream), plan), []
    for column, (routes, peels) in columns.items():
        own = np.random.default_rng([*list_stream, column, pool_stream[-1]])
        rows.append(row_lists(own, texts(pool, own, 0, d67.CAPTION_PAIR * routes, True), making, pool_stream[-1]))
        rows.append([d67.rival_list(pool.model, own, 0, routes, peels)])
    return {"leads": d76.measured(pool, rows, [(n, n + 1) for n in range(0, len(rows), 2)])["leads"]}


# ---------------------------------------------------------------- dials: links and agreement. They look at mean scores and at the lists only

def agreement(runs: list[np.ndarray]) -> float:
    """The adjusted Rand index, averaged over all couples of lists."""
    member = np.concatenate([run[:, None] == np.arange(SLOTS) for run in runs], axis=1).astype(float)
    shared, n = member.T @ member, len(runs[0])
    couples = lambda counts: ((counts ** 2).sum((-1, -2) if counts.ndim > 1 else -1) - n) / 2
    size, found = np.diag(shared).reshape(-1, SLOTS), []
    for a, b in combinations(range(len(runs)), 2):
        both, one, other = couples(shared[a * SLOTS:(a + 1) * SLOTS, b * SLOTS:(b + 1) * SLOTS]), couples(size[a]), couples(size[b])
        expected = one * other / (n * (n - 1) / 2)
        found.append((both - expected) / ((one + other) / 2 - expected))
    return float(np.mean(found))


def lifts(pool: Pool, makings, own: float, each_drive: bool, stream: list[int], turn: int, rng) -> np.ndarray:
    """(row, link): each row's score on the pool's types minus its mean over matched deals."""
    rows = []
    for row, making in enumerate(makings):
        for link in LINKS:
            draws = np.random.default_rng([*stream, row])
            rows.append(row_lists(draws, texts(pool, draws, link, own, each_drive), making, turn))
    own_types, dealt = level(pool, rows, rng)
    return (own_types - dealt).reshape(len(makings), len(LINKS))


def largest_thousandth(mean_agreement, wanted: float) -> int:
    """The largest m, in thousandths, at which the mean agreement is at or above the wanted one. Halving finds the fall, and 25 more steps see if it comes back."""
    low, high = 0, 1000
    if mean_agreement(low) < wanted:
        sys.exit("even equal lists agree less than the stored ones")
    while high - low > 1:
        half = (low + high) // 2
        low, high = (half, high) if mean_agreement(half) >= wanted else (low, half)
    return max([low, *(m for m in range(low + 1, min(low + 26, 1001)) if mean_agreement(m) >= wanted)])


# ---------------------------------------------------------------- parts: one file each

def part_name(kind: str, *numbers) -> str:
    return " ".join(map(str, (kind, *numbers)))


def file_of(folder: Path, part: str) -> Path:
    return folder / (part.replace(" ", "-") + ".npz")


@lru_cache
def program_sha() -> str:
    """Of all that makes numbers, so that a change to the reading below does not throw the parts away."""
    return hashlib.sha256(Path(__file__).read_text().split("# " + "-" * 64 + " the reading")[0].encode()).hexdigest()


def loaded(folder: Path, part: str) -> dict:
    with np.load(file_of(folder, part)) as found:
        if str(found["program"]) != program_sha():
            sys.exit(f"{part} was made by another version of this program")
        return {key: found[key] for key in found.files if key != "program"}


def gathered(folder: Path, parts: list[str]) -> dict:
    blocks = [loaded(folder, part) for part in parts]
    return {key: np.concatenate([block[key] for block in blocks]) for key in blocks[0]}


def kinds_of(name: str) -> tuple[str, ...]:
    return KINDS if name in (BASE, ALL) else (WHOLE,)


def link_parts(name: str, shape: int, kind: str) -> list[str]:
    return [part_name("links", NAMES.index(name), shape, KINDS.index(kind), block) for block in range(POOLS // BLOCK)]


def way_parts(name: str, shape: int, kind: str) -> list[str]:
    return [part_name("way", NAMES.index(name), shape, KINDS.index(kind), block) for block in range(POOLS // BLOCK)]


def fresh_parts(name: str, shape: int) -> list[str]:
    return [part_name("fresh", NAMES.index(name), shape, block) for block in range(PRICE_TRIES // PRICE_BLOCK)]


def dose_parts(name: str, shape: int) -> list[str]:
    return [part_name("doses", NAMES.index(name), shape, block) for block in range(POOLS // BLOCK)]


def plant_parts(design: tuple, pairs: int, own: int = 60) -> list[str]:
    return [part_name("plant", *design, pairs, own, block) for block in range(planting_pools(pairs) // PLANT_BLOCK)]


def count_parts(design: tuple, pairs: int, own: int = 60) -> list[str]:
    return [part_name("count", *design, pairs, own, block) for block in range(PRICE_TRIES // PRICE_BLOCK)]


def d69_parts(cell: int) -> list[str]:
    return [part_name("d69", cell, block) for block in range(max(D69_TRIES) // 200)]


def d67_parts(cell: int) -> list[str]:
    return [part_name("d67", cell, block) for block in range(d67.TRIES // 200)]


def dial_stages(settings=tuple(SETTINGS)) -> list[list[str]]:
    """Links without feature 1, then the agreement, then links with feature 1."""
    def links(with_1: bool) -> list[str]:
        return [part for name in settings if (1 in setting_of(name).features) == with_1 for kind in kinds_of(name) if kind != NOTHING
                for shape in range(3) for part in link_parts(name, shape, kind)]

    return [links(False), [part_name("agree", which, shape) for which in range(2) for shape in range(3)], links(True)]


def work_stages() -> list[list[str]]:
    ways = [part for name in SETTINGS for kind in kinds_of(name) for shape in range(3) for part in way_parts(name, shape, kind)]
    fresh = [part for name in (BASE, ALL) for shape in range(3) for part in fresh_parts(name, shape)]
    doses = [part for name in (BASE, ALL) for shape in range(3) for part in dose_parts(name, shape)]
    cells = [(design, pairs) for design, sizes in DESIGNS.items() for pairs in sizes]
    first = [*ways, *fresh, *doses, *(part for cell in cells for part in plant_parts(*cell))]
    second = [part_name("knows", NAMES.index(name), shape) for name in (BASE, ALL) for shape in range(3)] + [part for cell in cells for part in count_parts(*cell)]
    return [first, second + [part for cell in range(len(D69_CELLS)) for part in d69_parts(cell)] + [part for cell in range(len(D67_CELLS)) for part in d67_parts(cell)]]


def setting_of(name: str) -> Setting:
    return (SETTINGS | TUNED)[name]


def leaves_of(folder: Path, name: str, shape: int) -> float | None:
    """Feature 1's m: one value for the feature alone, and one for all others that have it."""
    on = setting_of(name).features
    return None if 1 not in on else float(loaded(folder, part_name("agree", int(len(on) > 1), shape))["leaves"][0])


def price_leaves(folder: Path) -> float:
    return float(np.mean([leaves_of(folder, ALL, shape) for shape in range(3)]))


def links_of(folder: Path, name: str, shape: int, kind: str) -> tuple[list[float], list[bool]]:
    """Each row's link for the stored lift, and if link 1 reaches it."""
    if kind == NOTHING:
        return [0.0, 0.0], [True, True]
    rising = np.maximum.accumulate(gathered(folder, link_parts(name, shape, kind))["lifts"].mean(0), axis=1)
    wanted = stored()[LABELS[shape]]["lift"]
    return [float(np.interp(goal, curve, LINKS)) for goal, curve in zip(wanted, rising)], [bool(curve[-1] >= goal) for goal, curve in zip(wanted, rising)]


def doses_of(folder: Path, name: str, shape: int) -> tuple[list[float], list[bool]]:
    """Each row's dose for a mean score 0.07 above the second row's at dose 0, and if dose 1 reaches it."""
    rising = np.maximum.accumulate(gathered(folder, dose_parts(name, shape))["scores"].mean(0), axis=1)
    goal = rising[1, 0] + KNOWING_LIFT
    return [float(np.interp(goal, curve, LINKS)) for curve in rising], [bool(curve[-1] >= goal) for curve in rising]


def planted_of(folder: Path, design: tuple, pairs: int, own: int = 60) -> list[list]:
    """For each form the third row's links, as D76 plants them."""
    return [d76.planted_links(curve) for curve in gathered(folder, plant_parts(design, pairs, own))["scores"].mean(0)]


def links_part(folder: Path, setting: int, shape: int, kind: int, block: int) -> list[dict]:
    name = NAMES[setting]
    makings, plan = makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), plan_of(setting_of(name), shape)
    out = []
    for number in range(block * BLOCK, (block + 1) * BLOCK):
        rng = np.random.default_rng([77, 13, shape, number])
        pool = made_up(rng, plan)
        out.append({"lifts": lifts(pool, makings, setting_of(name).own, KINDS[kind] == EACH, [77, 13, shape, number], number, rng)})
    return out


def agree_part(folder: Path, which: int, shape: int) -> list[dict]:
    """Sets m on 200 test pools. The links are those of the same setting without feature 1."""
    name, before = (("feature 1 alone", BASE), (ALL, "all but feature 1"))[which]
    plan, link = plan_of(setting_of(name), shape), links_of(folder, before, shape, WHOLE)[0][0]
    pools = [made_up(np.random.default_rng([7700, which, shape, number]), plan) for number in range(POOLS)]
    m = largest_thousandth(lru_cache(None)(lambda m: mean_agreement(pools, setting_of(name), shape, link, m / 1000, 7700)), stored()[LABELS[shape]]["agreement"])
    return [{"leaves": m / 1000}]


def mean_agreement(pools: list[Pool], setting: Setting, shape: int, link: float, leaves: float, root: int) -> float:
    making = makings_of(setting, shape, leaves)[0]
    return float(np.mean([agreement(made_rows(pool, [making], [link], setting.own, [root, 16, shape, number], number)[0]) for number, pool in enumerate(pools)]))


def way_part(folder: Path, setting: int, shape: int, kind: int, block: int) -> list[dict]:
    name, out = NAMES[setting], []
    makings, plan, links = makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), plan_of(setting_of(name), shape), links_of(folder, name, shape, KINDS[kind])[0]
    for number in range(block * BLOCK, (block + 1) * BLOCK):
        pool = made_up(np.random.default_rng([77, 1, shape, number]), plan)
        rows = made_rows(pool, makings, links, setting_of(name).own, [77, 2, shape, number], number, KINDS[kind] == EACH)
        own, dealt = level(pool, rows, np.random.default_rng([77, 15, shape, number]))
        held_out = name in (BASE, ALL) and KINDS[kind] == WHOLE
        loose = loose_leads(pool, rows, np.random.default_rng([77, 14, shape, number])) if held_out else np.full((2, TRIES_A_POOL), np.nan)
        out.append(kept_leads(pool, rows, np.random.default_rng([77, 3, shape, number])) | {"own": own, "dealt": dealt, "loose": loose})
    return out


def fresh_try(plan: Plan, makings, links, own: float, streams: tuple[list[int], list[int]]) -> dict:
    """D76's way: a new pool and new lists. The first half of the rows against the second."""
    pool = made_up(np.random.default_rng(streams[0]), plan)
    rows = made_rows(pool, makings, links, own, streams[1], streams[0][-1])
    out = d76.measured(pool, rows, [(n, n + len(rows) // 2) for n in range(len(rows) // 2)])
    return {"leads": out["leads"], "scores": out["scores"]}


def fresh_part(folder: Path, setting: int, shape: int, block: int) -> list[dict]:
    name = NAMES[setting]
    makings, plan = makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), plan_of(setting_of(name), shape)
    return [fresh_try(plan, makings, (0, 0), setting_of(name).own, ([77, 1, shape, attempt], [77, 2, shape, attempt]))
            for attempt in range(block * PRICE_BLOCK, (block + 1) * PRICE_BLOCK)]


def knowing_pool(folder: Path, name: str, shape: int, number: int, planting: bool) -> tuple[Pool, list]:
    stream = [77, 8, int(planting), shape, number]
    pool = made_up(np.random.default_rng([*stream, 0]), plan_of(setting_of(name), shape))
    makings, links = makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), links_of(folder, name, shape, WHOLE)[0]
    return pool, rows_with_enough_groups(pool, makings, links, setting_of(name).own, [*stream, 1], number)


def doses_part(folder: Path, setting: int, shape: int, block: int) -> list[dict]:
    out = []
    for number in range(block * BLOCK, (block + 1) * BLOCK):
        pool, rows = knowing_pool(folder, NAMES[setting], shape, number, True)
        planting = Planting(pool, rows, np.random.default_rng([77, 8, 1, shape, number, 2]))
        out.append({"scores": d76.point_scores(pool, [row for dose in LINKS for row in planting.at((dose, dose))])[0].reshape(len(LINKS), 2).T})
    return out


def knows_part(folder: Path, setting: int, shape: int) -> list[dict]:
    out, doses = [], doses_of(folder, NAMES[setting], shape)[0]
    for number in range(KNOWING_POOLS):
        pool, rows = knowing_pool(folder, NAMES[setting], shape, number, False)
        tries = [d76.measured(pool, Planting(pool, rows, np.random.default_rng([77, 8, 0, shape, number, 2, n])).at(doses), [(0, 1)])["leads"][0] for n in range(KNOWING_TRIES)]
        out.append({"leads": np.array(tries)})
    return out


def plant_part(folder: Path, seeds: int, types: int, pairs: int, own: int, block: int) -> list[dict]:
    plan, makings = price_plan(seeds, types, pairs), price_makings(price_leaves(folder))
    return [{"scores": price_planting(plan, makings, own / 100, number)} for number in range(block * PLANT_BLOCK, (block + 1) * PLANT_BLOCK)]


def count_part(folder: Path, seeds: int, types: int, pairs: int, own: int, block: int) -> list[dict]:
    plan, makings, planted = price_plan(seeds, types, pairs), price_makings(price_leaves(folder)), planted_of(folder, (seeds, types), pairs, own)
    return [price_try(plan, makings, own / 100, planted, attempt) for attempt in range(block * PRICE_BLOCK, (block + 1) * PRICE_BLOCK)]


def d69_part(folder: Path, cell: int, block: int) -> list[dict]:
    """The first 800 tries read all columns, the others only the link of whole pairs."""
    plan, making, out = paper_plan(list(D69_CELLS.values())[cell]), price_makings(price_leaves(folder))[0], []
    for attempt in range(block * 200, (block + 1) * 200):
        columns = {n: column for n, column in enumerate(D69_COLUMNS) if attempt < D69_TRIES[n]}
        found = d69_try(plan, making, columns, [77, 9, cell, attempt], [77, 10, cell])
        out.append({"readable": found["readable"], "shares": np.array([dict(zip(columns, found["shares"])).get(n, np.nan) for n in range(len(D69_COLUMNS))])})
    return out


def d67_part(folder: Path, cell: int, block: int) -> list[dict]:
    plan, making = paper_plan(list(D67_CELLS.values())[cell]), price_makings(price_leaves(folder))[0]
    columns = dict(enumerate(D67_COLUMNS if cell < 3 else D67_ONE_COLUMN))
    return [d67_try(plan, making, columns, [77, 11, cell, attempt], [77, 12, cell]) for attempt in range(block * 200, (block + 1) * 200)]


MAKERS = {"links": links_part, "agree": agree_part, "way": way_part, "fresh": fresh_part, "doses": doses_part, "knows": knows_part, "plant": plant_part, "count": count_part,
          "d69": d69_part, "d67": d67_part}


def run_part(part: str, folder: Path) -> None:
    kind, *numbers = part.split()
    tries = MAKERS[kind](folder, *map(int, numbers))
    unfinished = folder / f"unfinished-{file_of(folder, part).name}"
    np.savez_compressed(unfinished, program=program_sha(), **{key: np.array([one[key] for one in tries]) for key in tries[0]})
    unfinished.rename(file_of(folder, part))


def run_stages(folder: Path, half: int, stages: list[list[str]]) -> None:
    """Every second part that is missing. The other process makes the rest, and a stage starts when the stage before it is there."""
    ready: list[str] = []
    for stage in stages:
        while missing := [part for part in ready if not file_of(folder, part).exists()]:
            print(f"waiting for {len(missing)} parts of the other process", flush=True)
            time.sleep(10)
        for part in stage[half::2]:
            if not file_of(folder, part).exists():
                start = time.monotonic()
                run_part(part, folder)
                print(f"{part}: done, {time.monotonic() - start:.0f} s", flush=True)
        ready = stage


# ---------------------------------------------------------------- the checks that must hold first

def line_a(folder: Path) -> dict:
    """D76's stored likeness, with its random numbers and all features off, in D76's way."""
    old, gap = stored_file("d76-price-of-a-clean-answer")["like"]["pools"], 0.0
    makings = [makings_of(Setting(), 0, None)[row] for row in (0, 0, 0, 1, 1, 1)]
    for shape, name in enumerate(d76.LIKE):
        tries = [fresh_try(plan_of(Setting(), shape), makings, (*KNOWN, *KNOWN), d76.OWN_PAIR, ([76, 6, shape, n], [76, 7, shape, n])) for n in range(d76.TRIES)]
        lead, low, high = np.moveaxis(np.array([one["leads"] for one in tries]), 2, 0)
        mine = {"spread": lead.std(0), "half_width": ((high - low) / 2).mean(0), "mean_lead": lead.mean(0)}
        gap = max(gap, *(np.abs(found - old[name][key]).max() for key, found in mine.items()))
    return {"numbers": 27, "largest gap": float(gap), "holds": bool(gap <= 1e-12)}


def line_b(folder: Path) -> dict:
    """D76's stored cell at its answer, with its random numbers, through this file's pools, lists and price tries."""
    cell = d76.Cell(d76.MAIN, 1, 10, 200)
    plan, makings, old = Plan(*cell.shape), [Making()], stored_file("d76-price-of-a-clean-answer")["cells"][d76.title(cell)]
    planted = d76.planted_links(np.mean([price_planting(plan, makings, d76.OWN_PAIR, n, D76_STREAMS)[0] for n in range(d76.PLANTING)], axis=0))
    tries = [price_try(plan, makings, d76.OWN_PAIR, [planted], n, D76_STREAMS) for n in range(d76.TRIES)]
    mine = price_counts({key: np.array([one[key] for one in tries]) for key in tries[0]}, 0, planted)
    counts = [[part[key] for part in mine[side]] for side, key in (("no_lead", "clean"), ("lead", "found"))]
    stored_counts = [[part[key] for part in old[side]] for side, key in (("no_lead", "clean"), ("lead", "found"))]
    gap = max(abs(a["mean_lead"] - b["mean_lead"]) for side in ("no_lead", "lead") for a, b in zip(mine[side], old[side]))
    same_yes = all(a["yes"] == b["yes"] for side in ("no_lead", "lead") for a, b in zip(mine[side], old[side]))
    return {"counts": counts, "shuffle counts too": same_yes, "largest gap of a mean lead": gap,
            "holds": counts == stored_counts == [[1000, 998, 842], [1000, 1000, 1000]] and same_yes and gap <= 1e-12}


def price_counts(tries: dict, form: int, planted: list) -> dict:
    """D76's `cell_counts` for one form. Its luck of the groups is not counted here, so that column is empty."""
    one = {"leads": tries["leads"][:, form], "shares": tries["shares"][:, form], "scores": tries["scores"][:, form], "readable": tries["readable"],
           "counted": tries["counted"], "failing": tries["failing"], "again": np.full((len(tries["leads"]), 3), np.nan)}
    return d76.cell_counts(one, planted)


def line_c(folder: Path) -> dict:
    """D67's first pool, columns A to D, and D69's cell with 5 types and 40 pairs, each with its own random numbers."""
    letters = [(routes, peels) for _, _, routes, peels in list(d67.COLUMNS.values())[:4]]
    tries = [d67_try(Plan(*d67.GRID[0][:4], 1), Making(), dict(enumerate(letters)), [67, 3, 0, n], [67, 4, 0])["leads"] for n in range(d67.TRIES)]
    winners = [int(((leads[:, 1] > 0) | (leads[:, 2] < 0)).sum()) for leads in np.array(tries).transpose(1, 0, 2)]
    number = list(d69.SHAPES).index(d76.D69_CELL)
    columns = {d69.LINKS.index(link): (link, True) for link in (0, 0.3)}
    found = [d69_try(Plan(*d69.SHAPES[d76.D69_CELL]), Making(), columns, [69, 0, number, 0, n], [69, 1, number]) for n in range(d69.TRIES)]
    yes = [sum(bool(one["shares"][n] <= d63.LEVEL and one["readable"]) for one in found) for n in range(2)]
    return {"D67": winners, "D69": yes, "holds": winners == [23, 372, 37, 548] and yes == [43, 793]}


def rebuilt(pool: Pool, run: np.ndarray, order: np.ndarray) -> list[list[str]]:
    """One list after the pairs traded places, drive by drive: a pair's drives with the object take the seats of the other pair's, and so do its twin's."""
    after = np.empty_like(run)
    for pair, other in enumerate(order):
        for side in (True, False):
            mine, seats = (np.flatnonzero((pool.pair == p) & (pool.with_object == side)) for p in (pair, other))
            after[mine] = run[seats]
    ids = np.array([r["id"] for r in pool.model.routes])
    return [ids[after == place].tolist() for place in range(run.max() + 1)]


def as_h29_reads_it(pool: Pool, rows: list, orders: list[np.ndarray], labels: np.ndarray) -> list[float]:
    failing, weights = d67.read.weighted(pool.whole)
    unit_of = {name: [pool.units[label]] for name, label in zip(pool.pairs, labels)}
    dealt = views.Model("dealt", [{**r, "practice_gaps": unit_of.get(r["pair"], r["practice_gaps"])} if r["role"] == "pilot_slice" else r for r in failing.routes])
    lists = [[rebuilt(pool, run, order) for run in row] for row, order in zip(rows, orders)]
    found = d67.read.lead((dealt, weights), *lists, pool.units)
    return [found["delta"], *found["interval"]]


def line_d(folder: Path) -> dict:
    """D74's way on 20 test pools beside H29's own reader, on lists and types that are rebuilt drive by drive."""
    gap, faults = 0.0, 0
    for number in range(20):
        name, shape = (BASE, ALL)[number % 2], number % 3
        pool = made_up(np.random.default_rng([7702, 0, number]), plan_of(setting_of(name), shape))
        rows = made_rows(pool, makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), links_of(folder, name, shape, WHOLE)[0], 0.6, [7702, 1, number], number)
        mine = kept_leads(pool, rows, np.random.default_rng([7702, 2, number]), 5, 5)
        orders, dealt = shuffles(np.random.default_rng([7702, 2, number]), pool, 2, 5)
        kept = np.stack([np.bincount(pool.pair[pool.with_object == side], minlength=len(pool.column)) for side in (True, False)])
        faults += sum(not np.array_equal(kept[:, order[n]], kept) for order in orders for n in range(5))
        faults += sum(not np.array_equal(np.bincount(labels), np.bincount(pool.labels)) for labels in dealt)
        for n in range(3):
            after = [[len(group) for group in rebuilt(pool, run, order[n])] for row, order in zip(rows, orders) for run in row]
            faults += after != [np.bincount(run).tolist() for run in runs_of(rows)]
            theirs = as_h29_reads_it(pool, rows, [order[n] for order in orders], dealt[n])
            gap = max(gap, *np.abs(np.array([mine["leads"][n], *mine["ends"][n]]) - theirs))
    return {"leads": 60, "largest gap": float(gap), "faults": int(faults), "holds": bool(gap <= 1e-12) and faults == 0}


def lines_of(pool: Pool) -> list[int]:
    """Failing drives with the object of counted types, of the type that always fails, of other types; twins of counted types, other twins; pairs of the third."""
    counted, wall = np.isin(pool.type, pool.types), pool.type == WALL
    third = pool.with_object & ~counted & ~wall
    return [int(found.sum()) for found in (pool.with_object & counted, pool.with_object & wall, third, ~pool.with_object & counted, ~pool.with_object & ~counted)] + [
        len(np.unique(pool.pair[third]))]


def other_lines_fault(pool: Pool, plan: Plan) -> bool:
    """If the total, the type that always fails, the split of the rest or the number of other pairs is not the planned one."""
    first, wall, *rest, pairs = lines_of(pool)
    always = ROOM[WALL] * plan.copies * plan.seeds
    wanted = shared_out(plan.failing - first - always, plan.others)
    wanted_pairs = wanted[0] if plan.other_pairs is None else min(plan.other_pairs, wanted[0])
    return (first + wall + sum(rest), wall, rest, pairs) != (plan.failing, always, wanted, wanted_pairs)


def together(pool: Pool, runs: list) -> tuple[float, float]:
    """How often two failing drives of one pair share a group, and two of different pairs."""
    couples = lambda counts: float((counts * (counts - 1)).sum()) / 2
    every, n = pool.seats(runs)[0], len(pool.pair)
    a_pair, all_ = couples(every[:1 * SLOTS].sum(0)), n * (n - 1) / 2
    same, same_group = couples(every) / len(runs), couples(every.sum(1)) / len(runs)
    return same / a_pair, (same_group - same) / (all_ - a_pair)


def line_e(folder: Path) -> dict:
    """The features do what they say, on 200 test pools of each shape that set nothing. No spread and no lead."""
    found: dict = {}
    for shape, label in enumerate(LABELS):
        plan, real = plan_of(SETTINGS[ALL], shape), stored()[label]
        pools = [made_up(np.random.default_rng([7701, 0, shape, n]), plan) for n in range(POOLS)]
        makings, links = makings_of(SETTINGS[ALL], shape, leaves_of(folder, ALL, shape)), links_of(folder, ALL, shape, WHOLE)[0]
        rows = [made_rows(pool, makings, links, 0.6, [7701, 1, shape, n], n) for n, pool in enumerate(pools)]
        ones = [int((np.bincount(row[1][0]) == 1).sum()) for row in rows]
        drives = float(np.mean([pool.hits.sum() for pool in pools])) / plan.pairs
        wanted = lines_of_h28(shape)[0] / plan.pairs
        cell = {"types as planned": all(sorted(np.bincount(pool.labels), reverse=True) == list(plan.per_type) for pool in pools),
                "other failures as planned": not any(other_lines_fault(pool, plan) for pool in pools),
                "mean lines": np.mean([lines_of(pool) for pool in pools], axis=0).round(1).tolist(), "stored lines": lines_of_h28(shape),
                "groups of one, least and mean": [min(ones), float(np.mean(ones))], "stored groups of one": real["tree"].count(1),
                "drives a pair": [drives, wanted]}
        cell["shares a group: pair, others"] = [np.mean([together(pool, row[r]) for pool, row in zip(pools, rows)], axis=0).round(3).tolist() for r in range(2)]
        cell["in 0.36 to 0.49"] = bool(0.36 <= cell["shares a group: pair, others"][0][0] <= 0.49)
        cell |= {name: dial_check(folder, name, shape) for name in (BASE, "feature 1 alone", ALL)}
        cell["holds"] = (cell["types as planned"] and cell["other failures as planned"] and min(ones) >= real["tree"].count(1) and abs(drives / wanted - 1) <= 0.02
                         and all(cell[name]["holds"] for name in (BASE, "feature 1 alone", ALL)))
        found[label] = cell
    return found | {"holds": all(cell["holds"] for cell in found.values())}


def lines_of_h28(shape: int) -> list[int]:
    first = (135, 66, 50)[shape]
    return [first, int(ROOM[WALL]) * SHAPES[shape][3], *OTHERS[shape], OTHER_PAIRS[shape]]


def dial_check(folder: Path, name: str, shape: int) -> dict:
    """Agreement and lifts of a setting on test pools that did not set them."""
    setting, real, out = setting_of(name), stored()[LABELS[shape]], {}
    leaves, (links, reached) = leaves_of(folder, name, shape), links_of(folder, name, shape, WHOLE)
    pools = [made_up(np.random.default_rng([7701, 2, shape, n]), plan_of(setting, shape)) for n in range(POOLS)]
    makings, found = makings_of(setting, shape, leaves), []
    for n, pool in enumerate(pools):
        own, dealt = level(pool, made_rows(pool, makings, links, setting.own, [7701, 3, shape, n], n), np.random.default_rng([7701, 4, shape, n]))
        found.append(own - dealt)
    lift = np.mean(found, axis=0)
    out = {"links": links, "link 1 reaches the lift": reached, "lift": lift.tolist(), "stored lift": real["lift"]}
    holds = all(abs(mine - wanted) <= 0.01 or not there for mine, wanted, there in zip(lift, real["lift"], reached))
    if leaves is not None:
        out |= {"leaves": leaves, "agreement": mean_agreement(pools, setting, shape, links[0], leaves, 7701), "stored agreement": real["agreement"]}
        holds = holds and abs(out["agreement"] - real["agreement"]) <= 0.02
    return out | {"holds": bool(holds)}


def line_f(folder: Path) -> dict:
    """Planting on 20 test pools: sizes stay, each type has its own target, and with dose 1 a target holds as many drives of its type as fit."""
    faults, lists = [], 0
    for number in range(20):
        name, shape = (BASE, ALL)[number % 2], number % 3
        pool = made_up(np.random.default_rng([7703, 0, number]), plan_of(setting_of(name), shape))
        rows = rows_with_enough_groups(pool, makings_of(setting_of(name), shape, leaves_of(folder, name, shape)), links_of(folder, name, shape, WHOLE)[0], 0.6, [7703, 1, number], number)
        planting, in_type = Planting(pool, rows, np.random.default_rng([7703, 2, number])), np.bincount(pool.labels, pool.hits)
        for dose in (0, 0.37, 1):
            for row, before in zip(planting.at((dose, dose)), planting.lists):
                for after, (run, groups, target, *_) in zip(row, before):
                    size, lists = np.bincount(run), lists + 1
                    faults += ["sizes"] * (not np.array_equal(np.bincount(after), size)) + ["targets"] * (len(set(target)) < len(target))
                    held = [int(((after == target[t]) & (pool.label_of_drive == t)).sum()) for t in range(len(target))]
                    faults += ["dose 1"] * (dose == 1 and held != [min(size[target[t]], in_type[t]) for t in range(len(target))])
    return {"lists": lists, "faults": faults, "holds": not faults}


def line_g(folder: Path) -> dict:
    """One pool of every price cell and form: its counted pairs, its failing drives and its five lines."""
    faults, cells, makings = [], {}, price_makings(price_leaves(folder))
    for (seeds, types), sizes in DESIGNS.items():
        for pairs in sizes:
            plan = price_plan(seeds, types, pairs)
            pool = made_up(np.random.default_rng([7704, seeds, types, pairs]), plan)
            rows = made_rows(pool, makings, (0.3, 0.3), 0.6, [7704, seeds, types, pairs], 0)
            good = (len(pool.labels), len(pool.pair)) == (pairs, plan.failing) and not other_lines_fault(pool, plan) and sum(plan.per_type) == pairs
            good &= [len(row) for row in rows] == [RUNS, 1] and all(len(run) == plan.failing for run in runs_of(rows))
            cells[f"{seeds} seeds, {types} types, {pairs} pairs"] = {"copies": plan.copies, "largest and smallest type": [plan.per_type[0], plan.per_type[-1]], "lines": lines_of(pool)}
            faults += [] if good else [[seeds, types, pairs]]
    return {"cells": cells, "faults": faults, "holds": not faults}


LINES = {"a": line_a, "b": line_b, "c": line_c, "d": line_d, "e": line_e, "f": line_f, "g": line_g}


def check(folder: Path, letters: str) -> None:
    for letter in letters:
        found = {"program": program_sha()} | LINES[letter](folder)
        (folder / f"check-{letter}.json").write_text(json.dumps(found, indent=1) + "\n")
        print(letter, json.dumps(found, indent=1), flush=True)
        if not found["holds"]:
            sys.exit(f"line {letter} does not hold, so nothing further runs")


def require_check(folder: Path) -> dict:
    found = {letter: json.loads(path.read_text()) if (path := folder / f"check-{letter}.json").exists() else {} for letter in LINES}
    if not all(line.get("program") == program_sha() and line["holds"] for line in found.values()):
        sys.exit("the seven checks have not all held with this program, so no other part runs")
    return found


# ---------------------------------------------------------------- the reading: counts and words, as the plan fixes them

CLOSE, EACH_CLOSE, LARGE, BOUND_LABEL = 1.15, 1.3, 0.10, 1.05
REDRAWS, MIDDLE = 1000, (2.5, 97.5)
UNLIKE, BY, TOGETHER, WRONG_LEVEL = "the comparison was unlike", "explained by ", "explained only together", "the scatter fits at a wrong level"
TOO_WIDE, PARTLY, NOT_EXPLAINED = "too wide", "partly explained", "not explained"
NOT_ALL_FIVE, NOT_NEEDED, CANNOT_TELL = "but not with all five", "enough, but not needed", "the real side cannot tell"
ONE_POOL, HANGS, ON_THE_LINE = "could be the luck of one pool", "hangs on the lists' knowledge", "at the line"
STANDS, OPEN, HOLDS, TOO_HIGH, TOO_LOW = "D76's price stands", "price open", "the arithmetic holds", "the arithmetic was too high", "the arithmetic was too low"
D76_PRICE = 200


def within(ratio: float, limit: float = CLOSE) -> bool:
    return bool(1 / limit <= ratio <= limit)


def middle(values: np.ndarray) -> list[float]:
    return np.percentile(values, MIDDLE).tolist()


def root_mean(variances: np.ndarray, axis=None) -> np.ndarray:
    return np.sqrt(np.mean(variances, axis=axis))


# ---------------------------------------------------------------- question 1

def compared(real: list[float], variances: list[np.ndarray], halves_real: list[float], halves: list[np.ndarray], stream: list[int]) -> dict:
    """The three ratios real / made-up, their mean Q, Q's error over redrawn pools, and Q if one made-up pool of each shape stood in for the real one.
    `variances` and `halves` hold one number a pool for each shape."""
    made = [float(root_mean(one)) for one in variances]
    rng = np.random.default_rng([77, 16, *stream])
    redrawn = [wanted / root_mean(one[rng.integers(len(one), size=(REDRAWS, len(one)))], 1) for wanted, one in zip(real, variances)]
    lucky = [np.sqrt(one[rng.integers(len(one), size=REDRAWS)]) / own for one, own in zip(variances, made)]
    ratios, half_ratios = ([float(wanted / own) for wanted, own in zip(*pair)] for pair in ((real, made), (halves_real, [one.mean() for one in halves])))
    return {"spread": made, "ratios": ratios, "Q": float(np.mean(ratios)), "Q_range": middle(np.mean(redrawn, 0)), "luck_range": middle(np.mean(lucky, 0)),
            "pools_middle_95": [middle(np.sqrt(one)) for one in variances], "pools_below_the_real_one": [int((np.sqrt(one) < wanted).sum()) for one, wanted in zip(variances, real)],
            "half_width": [float(one.mean()) for one in halves], "half_ratios": half_ratios, "half_Q": float(np.mean(half_ratios))}


def way_reading(folder: Path, name: str, kind: str) -> dict:
    """One setting in D74's way."""
    real = [stored()[label] for label in LABELS]
    found = [gathered(folder, way_parts(name, shape, kind)) for shape in range(3)]
    out = compared([one["spread"] for one in real], [one["leads"].var(1, ddof=1) for one in found], [one["half_width"] for one in real],
                   [(one["ends"][..., 1] - one["ends"][..., 0]).mean(1) / 2 for one in found], [NAMES.index(name), KINDS.index(kind)])
    levels = [one["dealt"].mean(0) / pool["level"] for one, pool in zip(found, real)]
    links = [links_of(folder, name, shape, kind) for shape in range(3)]
    out |= {"mean_lead": [float(one["leads"].mean()) for one in found], "level_ratios": np.array(levels).tolist(), "level": np.mean(levels, axis=0).tolist(),
            "level_fits": kind == NOTHING or all(map(within, np.mean(levels, axis=0))), "lift": [(one["own"] - one["dealt"]).mean(0).tolist() for one in found],
            "links": [link for link, _ in links], "link_1_reaches_the_lift": [reached for _, reached in links],
            "leaves": [leaves_of(folder, name, shape) for shape in range(3)]}
    if np.isfinite(found[0]["loose"]).all():
        out["held_out"] = held_out(real, [one["loose"] for one in found])
    return out | {"matches": matches(out), "at_the_line": any(out["Q_range"][0] <= line <= out["Q_range"][1] for line in (1 / CLOSE, CLOSE)),
                  "interval_fits": fits_both(out["half_Q"], out["half_ratios"])}


def held_out(real: list[dict], loose: list[np.ndarray]) -> dict:
    """The two stored spreads that set nothing."""
    ratios = {key: [pool[key] / float(root_mean(one[:, n].var(1, ddof=1))) for pool, one in zip(real, loose)] for n, key in enumerate(("single_drives", "one_shuffle"))}
    return {"ratios": ratios, "means": {key: float(np.mean(found)) for key, found in ratios.items()},
            "word": "holds on the held-out counts" if all(within(np.mean(found)) for found in ratios.values()) else "misses the held-out counts"}


def fresh_reading(folder: Path, name: str) -> dict:
    """The same two rows in D76's way, without knowledge."""
    leads = [gathered(folder, fresh_parts(name, shape))["leads"][:, 0] for shape in range(3)]
    spread, half = [float(one[:, 0].std()) for one in leads], [float((one[:, 2] - one[:, 1]).mean() / 2) for one in leads]
    real = [stored()[label] for label in LABELS]
    return {"spread": spread, "half_width": half, "Q": float(np.mean([pool["spread"] / own for pool, own in zip(real, spread)])),
            "half_Q": float(np.mean([pool["half_width"] / own for pool, own in zip(real, half)])), "mean_lead": [float(one[:, 0].mean()) for one in leads]}


def fits_both(mean_ratio: float, ratios: list[float]) -> bool:
    return within(mean_ratio) and all(within(ratio, EACH_CLOSE) for ratio in ratios)


def matches(one: dict) -> bool:
    return fits_both(one["Q"], one["ratios"]) and one["level_fits"]


def gap_closed(one: dict, base: dict) -> float:
    return float(1 - np.log(one["Q"]) / np.log(base["Q"]))


def alone(readings: dict) -> list[int]:
    return [n for n in sorted(FIVE) if matches(readings[f"feature {n} alone"])]


def first_word(readings: dict) -> str:
    base, five = readings[BASE], readings[ALL]
    if matches(base):
        return UNLIKE
    if by := alone(readings):
        return BY + " and by ".join(f"feature {n}" for n in by)
    if matches(five):
        return TOGETHER
    if fits_both(five["Q"], five["ratios"]):
        return WRONG_LEVEL
    if five["Q"] < 1 / CLOSE:
        return TOO_WIDE
    return PARTLY if within(five["Q"]) or gap_closed(five, base) >= 0.5 else NOT_EXPLAINED


def hangs_on_the_line(readings: dict) -> list[str]:
    """The settings at the line that would change the word at one end of their error range."""
    word, found = first_word(readings), []
    for name in (BASE, *(f"feature {n} alone" for n in sorted(FIVE)), ALL):
        one = readings[name]
        if one["at_the_line"] and any(first_word(readings | {name: one | {"Q": end}}) != word for end in one["Q_range"]):
            found.append(name)
    return found


def marks_of(readings: dict, other_kinds: dict) -> list[str]:
    base, five, word = readings[BASE], readings[ALL], first_word(readings)
    inside = all(low <= stored()[label]["spread"] <= high for label, (low, high) in zip(LABELS, five["pools_middle_95"]))
    by_kind = [{matches(readings[name]), *(matches(one) for one in other_kinds[name].values())} for name in (BASE, ALL)]
    marks = {NOT_ALL_FIVE: (word == UNLIKE or word.startswith(BY)) and not matches(five),
             NOT_NEEDED: any(matches(readings[f"all but feature {n}"]) for n in alone(readings)) and word.startswith(BY),
             CANNOT_TELL: not matches(base) and base["luck_range"][0] <= base["Q"] <= base["luck_range"][1],
             ONE_POOL: not within(five["Q"]) and inside, HANGS: any(len(found) > 1 for found in by_kind), ON_THE_LINE: bool(hangs_on_the_line(readings))}
    return [mark for mark, on in marks.items() if on]


def question_1(folder: Path) -> dict:
    readings = {name: way_reading(folder, name, WHOLE) for name in SETTINGS}
    others = {name: {kind: way_reading(folder, name, kind) for kind in (NOTHING, EACH)} for name in (BASE, ALL)}
    fresh, base = {name: fresh_reading(folder, name) for name in (BASE, ALL)}, readings[BASE]
    for one in readings.values():
        one["gap_closed"] = gap_closed(one, base)
    widens = {n: float(np.mean([a / b for a, b in zip(readings[f"feature {n} alone"]["spread"], base["spread"])])) for n in sorted(FIVE)}
    left_out = {n: readings[f"all but feature {n}"]["Q"] / readings[ALL]["Q"] for n in sorted(FIVE)}
    moved, printed = base["Q"] / fresh[BASE]["Q"] - 1, stored_file("d76-price-of-a-clean-answer")["like"]["spread_ratio"]
    return {"word": first_word(readings), "marks": marks_of(readings, others), "settings_on_the_line": hangs_on_the_line(readings), "settings": readings,
            "other_kinds_of_lists": others, "d76s_way": fresh, "change_of_Q_by_the_way_of_counting": moved, "the_way_of_counting_matters": abs(moved) > LARGE,
            "d76s_printed_ratio": printed, "d76s_ratio_moves": abs(base["Q"] / printed - 1) > LARGE, "arithmetic_with_the_new_ratio": D76_PRICE * base["Q"] ** 2,
            "factor_by_which_a_feature_alone_widens_the_spread": widens, "Q_without_a_feature_over_Q_of_all_five": left_out,
            "largest_when_left_out": max(left_out, key=lambda n: abs(np.log(left_out[n]))),
            "interval": {name: "the interval fits too" if readings[name]["interval_fits"] else "the interval does not fit" for name in (BASE, ALL)},
            "bound": "the report's reason is " + ("enough at its bound" if readings[BOUND]["Q"] <= CLOSE else "not enough even at its bound")}


# ---------------------------------------------------------------- the second target

def knowing_reading(folder: Path, name: str) -> dict:
    real, leads = [stored()[label] for label in LABELS], [loaded(folder, part_name("knows", NAMES.index(name), shape))["leads"] for shape in range(3)]
    out = compared([one["knowing_spread"] for one in real], [one[..., 0].var(1, ddof=1) for one in leads], [one["knowing_half_width"] for one in real],
                   [(one[..., 2] - one[..., 1]).mean(1) / 2 for one in leads], [NAMES.index(name), 9])
    doses = [doses_of(folder, name, shape) for shape in range(3)]
    return out | {"mean_lead": [float(one[..., 0].mean()) for one in leads], "doses": [dose for dose, _ in doses], "dose_1_reaches_the_goal": [reached for _, reached in doses],
                  "word": "fits with knowledge" if within(out["Q"]) else "does not fit with knowledge"}


# ---------------------------------------------------------------- the price

def price_cells(folder: Path, own: int, designs: dict) -> list[dict]:
    """For each form: design -> pairs -> D76's counts."""
    tables: list[dict] = [{design: {} for design in designs} for _ in FORMS]
    for design, sizes in designs.items():
        for pairs in sizes:
            tries, planted = gathered(folder, count_parts(design, pairs, own)), planted_of(folder, design, pairs, own)
            for form, table in enumerate(tables):
                table[design][pairs] = price_counts(tries, form, planted[form])
    return tables


def price_of(table: dict) -> dict:
    """One form's numbers: D76's definition and its other readings, all over the designs that ran."""
    def smallest(rule: str, strengths=range(3)) -> int | None:
        return d76.smallest_of(d76.sizes(table, rule, strengths))["pairs"]

    review = d76.sizes(table, "review")
    return {"N": smallest("review"), "each_strength_alone": [smallest("review", (n,)) for n in range(3)], "with_coverage": d76.smallest_of(d76.honest_sizes(table))["pairs"],
            "other_rules": {rule: smallest(rule) for rule in d76.RULES if rule != "review"},
            "by_design": {title(design): {"N": review[design], "at_the_line": d76.at_the_line(cells, review[design]),
                                          "each_strength_alone": [d76.sizes({design: cells}, "review", (n,))[design] for n in range(3)],
                                          **{rule: d76.sizes({design: cells}, rule)[design] for rule in d76.RULES if rule != "review"}} for design, cells in table.items()}}


def title(design: tuple, pairs: int | None = None) -> str:
    return f"{design[0]} seeds, {design[1]} types" + (f", {pairs} pairs" if pairs else "")


def as_cells(table: dict) -> dict:
    return {title(design, pairs): cell for design, cells in table.items() for pairs, cell in cells.items()}


def price_word(q1: dict, knowing: dict, larger: int | None) -> str:
    base, five = q1["settings"][BASE], q1["settings"][ALL]
    if q1["word"] == UNLIKE and NOT_ALL_FIVE not in q1["marks"] and within(base["half_Q"]) and within(knowing[BASE]["Q"]):
        return STANDS
    if not (matches(five) and five["interval_fits"] and within(knowing[ALL]["Q"])):
        return OPEN
    if larger is None or larger > 1200:
        return TOO_LOW
    return TOO_HIGH if larger < 800 else HOLDS


def price(folder: Path, q1: dict, knowing: dict) -> dict:
    tables = price_cells(folder, 60, DESIGNS)
    forms = {form: price_of(table) for form, table in zip(FORMS, tables)}
    numbers, five = [one["N"] for one in forms.values()], q1["settings"][ALL]
    larger = None if None in numbers else max(numbers)
    out = {"word": price_word(q1, knowing, larger), "N": numbers, "larger_N": larger, "lower_bound": max(five["Q"], five["half_Q"], knowing[ALL]["Q"]) > BOUND_LABEL,
           "forms": forms, "faults": {form: d76.faults(as_cells(table)) for form, table in zip(FORMS, tables)}}
    if five["Q"] > CLOSE and larger:
        out["by_arithmetic"] = larger * max(five["Q"], knowing[ALL]["Q"]) ** 2
    return out | {"cells": {form: as_cells(table) for form, table in zip(FORMS, tables)}}


def tuned_own(folder: Path) -> float | None:
    """The first chance to name the pair at which Q is 1.15 or less, if all five features leave it above. None if even 1.0 does not do."""
    names = {setting.own: name for name, setting in (TUNED | {BOUND_ON_ALL: SETTINGS[BOUND_ON_ALL]}).items()}
    return next((own for own, name in names.items() if way_reading(folder, name, WHOLE)["Q"] <= CLOSE), None)


def tuned_price(folder: Path) -> dict:
    own = tuned_own(folder)
    out = {"chance_to_name_the_pair": own, "Q": {name: way_reading(folder, name, WHOLE)["Q"] for name in (*TUNED, BOUND_ON_ALL)}}
    if own is None:
        return out
    tables = price_cells(folder, round(100 * own), {(1, 10): DESIGNS[1, 10]})
    return out | {"forms": {form: price_of(table) for form, table in zip(FORMS, tables)}, "cells": {form: as_cells(table) for form, table in zip(FORMS, tables)}}


# ---------------------------------------------------------------- D69's and D67's words

def d69_word(yes: int, unread: int, tries: int) -> str:
    """D69's rule with this number of tries."""
    if unread > 0.2 * tries:
        return d69.NOT_READ
    low, high = d63.interval(yes, tries)
    return d69.ENOUGH if low > 0.8 else d69.TOO_FEW if high < 0.8 else d69.AT_LINE


def d69_cell(folder: Path, cell: int) -> dict:
    found = gathered(folder, d69_parts(cell))
    out = {"unread": [int((~found["readable"][:tries]).sum()) for tries in D69_TRIES], "tries": list(D69_TRIES),
           "yes": [int(((found["shares"][:tries, n] <= d63.LEVEL) & found["readable"][:tries]).sum()) for n, tries in enumerate(D69_TRIES)]}
    return out | {"words": [d69_word(*one) for one in zip(out["yes"], out["unread"], D69_TRIES)]}


def range_word(cells: dict, column: int, below: int, upper: int) -> str:
    """The paper's range for one kind of link: `upper` must be enough for every number of types, and `below` must not be."""
    words = lambda pairs: [cells[name]["words"][column] for t in d69.TYPES if (name := f"6 seeds, {t} types, {pairs} pairs") in cells]
    if set(words(upper)) == {d69.ENOUGH} and d69.ENOUGH not in words(below):
        return "holds"
    return "moves" if {d69.TOO_FEW, d69.NOT_READ} & set(words(upper)) or d69.ENOUGH in words(below) else d69.AT_LINE


def d69_reading(folder: Path) -> dict:
    cells = {name: d69_cell(folder, n) for n, name in enumerate(D69_CELLS)}
    ranges = {"each drive on its own, 32 to 40": range_word(cells, 1, 20, 40), "a pair together, 40 to 80": range_word(cells, 2, 32, 80)}
    both = set(ranges.values())
    smallest = {kind: {t: d69.smallest({p: cells[name]["words"][column] for p in (20, 32, 40, 80, 160) if (name := f"6 seeds, {t} types, {p} pairs") in cells},
                                       lambda word: word == d69.ENOUGH) for t in d69.TYPES} for column, kind in ((1, "each drive"), (2, "whole pairs"))}
    return {"word": "moves" if "moves" in both else "holds" if both == {"holds"} else d69.AT_LINE, "ranges": ranges, "smallest": smallest, "named": named_pools(cells), "cells": cells}


def named_pools(cells: dict) -> dict:
    """The five shares that the paper prints for the pools of this study, old and new."""
    first, second = (json.loads((HERE.parent / "d69-smallest-usable-test" / name).read_text()) for name in ("results.json", "second.json"))
    out = {}
    for name in ("H29's shape", "SimLingo's test pool"):
        out[f"{name}, each drive"] = (first[name]["yes"][d69.LINKS.index(0.3)] / d69.TRIES, cells[name]["yes"][1] / D69_TRIES[1])
        out[f"{name}, whole pairs"] = (second[name]["yes"][5] / 1600, cells[name]["yes"][2] / D69_TRIES[2])
    out["UniAD's size, no reading"] = (d69.unread(first["UniAD's size"]) / d69.TRIES, cells["UniAD's size"]["unread"][2] / D69_TRIES[2])
    return {"shares": out, "word": "holds" if all(abs(old - new) <= 0.07 for old, new in out.values()) else "moves"}


def d67_reading(folder: Path) -> dict:
    cells = {}
    for n, name in enumerate(D67_CELLS):
        leads = gathered(folder, d67_parts(n))["leads"]
        for column, (routes, peels) in enumerate(D67_COLUMNS if n < 3 else D67_ONE_COLUMN):
            winners = [int((leads[:, column, 1] > 0).sum()), int((leads[:, column, 2] < 0).sum())]
            cells[f"{name}, follow {'routes' if routes else 'nothing'}, {WASTED[peels]} wasted"] = {
                "captions": winners[0], "rival": winners[1], "word": d67.fair(sum(winners)), "mean_lead": float(leads[:, column, 0].mean())}
    share = lambda wasted: [(cell["captions"] + cell["rival"]) / d67.TRIES for name, cell in cells.items() if "40 pairs" not in name and name.endswith(wasted)]
    few = {cell["word"] for name, cell in cells.items() if name.endswith((" 0 wasted", " 1 wasted"))}
    ends = {key: [min(found), max(found)] for key, found in (("at most one", [*share(" 0 wasted"), *share(" 1 wasted")]), ("four", share(" 4 wasted")))}
    last = cells["7 types, 40 pairs, follow nothing, 4 wasted"]
    return {"word": "holds" if {"fair enough", "not fair"} <= few else "moves", "range_by_wasted_places": ends, "at_h28s_size": (last["captions"] + last["rival"]) / d67.TRIES, "cells": cells}


# ---------------------------------------------------------------- the commands, results.json and the tables

def forecast() -> dict[str, float]:
    """Minutes on one process, from a few tries with test numbers. It prints seconds and no count."""
    def seconds(one_try, times: int = 3) -> float:
        start = time.monotonic()
        for number in range(times):
            one_try(number)
        return (time.monotonic() - start) / times

    streams, makings, out = tuple([7705, n] for n in range(4)), price_makings(0.02), dict.fromkeys(("question 1", "the price", "D69's cells", "D67's cells"), 0.0)
    for shape in range(3):
        plan, pair = plan_of(SETTINGS[ALL], shape), makings_of(SETTINGS[ALL], shape, 0.02)

        def one_pool(number: int) -> None:
            pool = made_up(np.random.default_rng([7705, 5, number]), plan)
            rows = made_rows(pool, pair, (0.3, 0.3), 0.6, [7705, 6, number], number)
            kept_leads(pool, rows, np.random.default_rng(number)), loose_leads(pool, rows, np.random.default_rng(number))

        out["question 1"] += seconds(one_pool) * POOLS * 22
    for design, sizes in DESIGNS.items():
        for pairs in sizes:
            plan = price_plan(*design, pairs)
            out["the price"] += seconds(lambda n: price_try(plan, makings, 0.6, [[0.9] * 3] * 2, n, streams)) * PRICE_TRIES
            out["the price"] += seconds(lambda n: price_planting(plan, makings, 0.6, n, streams), 2) * planting_pools(pairs)
    for shape in D69_CELLS.values():
        plan = paper_plan(shape)
        out["D69's cells"] += seconds(lambda n: d69_try(plan, makings[0], dict(enumerate(D69_COLUMNS)), [7705, 7, n], [7705, 8])) * D69_TRIES[2]
    for shape in D67_CELLS.values():
        plan = paper_plan(shape)
        out["D67's cells"] += seconds(lambda n: d67_try(plan, makings[0], dict(enumerate(D67_COLUMNS)), [7705, 9, n], [7705, 10])) * d67.TRIES
    minutes = {name: round(time_ / 60, 1) for name, time_ in out.items()}
    return minutes | {"together": round(sum(minutes.values()), 1)}


def tuned(folder: Path, half: int) -> None:
    """The tuned line: more pair names until Q is 1.15 or less, then the price with one seed at that value."""
    require_check(folder)
    if way_reading(folder, ALL, WHOLE)["Q"] <= CLOSE:
        sys.exit("all five features leave Q at 1.15 or below, so the plan has no tuned line")
    ways = [part for name in TUNED for shape in range(3) for part in way_parts(name, shape, WHOLE)]
    run_stages(folder, half, [*dial_stages(tuple(TUNED)), ways, []])
    if (own := tuned_own(folder)) is None:
        sys.exit("even 1.0 is not enough, so there is no tuned line")
    percent, sizes = round(100 * own), DESIGNS[1, 10]
    run_stages(folder, half, [[part for pairs in sizes for part in plant_parts((1, 10), pairs, percent)], [part for pairs in sizes for part in count_parts((1, 10), pairs, percent)]])


def write(folder: Path) -> None:
    checks = require_check(folder)
    if missing := [part for stage in work_stages() for part in stage if not file_of(folder, part).exists()]:
        sys.exit(f"{len(missing)} parts are missing, so nothing is read")
    q1, knowing = question_1(folder), {name: knowing_reading(folder, name) for name in (BASE, ALL)}
    result = {"plan": "docs/research/experiments/d77-scatter-of-leads/protocol.md", "plan_commits": ["97edbd67", "461da723", "f18078b8"],
              "label": "post hoc, on made-up pools and stored totals only", "program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "program_sha256_of_all_that_makes_numbers": program_sha(), "checks": checks, "stored": stored(), "question_1": q1, "second_target": knowing,
              "price": price(folder, q1, knowing), "price_leaves": price_leaves(folder), "d69": d69_reading(folder), "d67": d67_reading(folder)}
    if q1["settings"][ALL]["Q"] > CLOSE:
        result["tuned"] = tuned_price(folder)
    RESULTS.write_text(json.dumps(result) + "\n")
    print(tables(result))


def shown(values, digits: int = 4) -> str:
    return ", ".join("none" if value is None else f"{value:.{digits}f}" if isinstance(value, float) else str(value) for value in values)


def setting_row(name: str, one: dict) -> list:
    return [name, shown(one["spread"]), shown(one["ratios"], 2), f"**{one['Q']:.2f}** ({shown(one['Q_range'], 2)})", shown(one["half_ratios"], 2), f"{one['half_Q']:.2f}",
            shown(one["level"], 2), "yes" if one["matches"] else "no", f"{one['gap_closed']:.0%}" if "gap_closed" in one else "", shown(one["luck_range"], 2)]


def setting_table(q1: dict) -> str:
    rows = [setting_row(name, one) for name, one in q1["settings"].items()]
    rows += [setting_row(f"{name}, lists know: {kind}", one) for name, kinds in q1["other_kinds_of_lists"].items() for kind, one in kinds.items()]
    head = ["Setting", "Spread P5, P3, P2", "Real over made-up", "Q (error)", "The same for the half width", "Mean", "Level, captions and behaviour", "Matches", "Gap closed", "Luck range"]
    return d76.markdown(head, rows)


def price_table(cells: dict) -> str:
    trio = lambda parts, key: ", ".join(str(part[key]) for part in parts)
    rows = [[form, name, trio(cell["no_lead"], "clean"), trio(cell["lead"], "found"), trio(cell["no_lead"], "yardstick"), trio(cell["no_lead"], "covered"), trio(cell["lead"], "covered"),
             shown([part["spread"] for part in cell["no_lead"]]), shown([part["kept_margin"] for part in cell["no_lead"]], 3), shown([part["link"] for part in cell["lead"]], 2),
             shown(cell["lift"][1:], 3)] for form, found in cells.items() for name, cell in found.items()]
    return d76.markdown(["Form", "Cell", "Clean no lead", "Lead found", "Honest interval, no lead", "Covered, no lead", "Covered, lead", "Spread", "Margin kept", "Planted link", "Lift"], rows)


def tables(result: dict) -> str:
    q1, price_ = result["question_1"], result["price"]
    brief = lambda found, *left_out: json.dumps({key: value for key, value in found.items() if key not in left_out}, indent=1)
    d69_rows = [[name, *(f"{cell['yes'][n]}/{tries} {cell['words'][n]}" for n, tries in enumerate(D69_TRIES)), cell["unread"][2]] for name, cell in result["d69"]["cells"].items()]
    parts = [setting_table(q1), brief(q1, "settings", "other_kinds_of_lists"), json.dumps(q1["settings"][ALL], indent=1), brief(result["second_target"]), brief(price_, "cells"),
             price_table(price_["cells"]), d76.markdown(["Cell", "No link", "30%, each drive", "30%, whole pairs", "Unread of 1,600"], d69_rows), brief(result["d69"], "cells"),
             d76.markdown(["Cell", "Captions", "Rival", "Word"], [[name, cell["captions"], cell["rival"], cell["word"]] for name, cell in result["d67"]["cells"].items()]),
             brief(result["d67"], "cells")]
    if "tuned" in result:
        parts += [brief(result["tuned"], "cells"), price_table(result["tuned"].get("cells", {}))]
    return "\n\n".join(parts)


def main(part: str, folder: str = "", which: str = "0") -> None:
    if part == "read":
        print(tables(json.loads(RESULTS.read_text())))
        return
    place = Path(folder).resolve()
    if not folder or place.is_relative_to(HERE.parents[2]):
        sys.exit("name a folder outside the repository for the parts")
    place.mkdir(parents=True, exist_ok=True)
    commands = {"dials": lambda: run_stages(place, int(which), dial_stages()), "check": lambda: check(place, which), "forecast": lambda: print(forecast()),
                "work": lambda: require_check(place) and run_stages(place, int(which), work_stages()), "tuned": lambda: tuned(place, int(which)), "write": lambda: write(place)}
    if part not in commands:
        sys.exit(__doc__)
    commands[part]()


if __name__ == "__main__":
    main(*sys.argv[1:])
