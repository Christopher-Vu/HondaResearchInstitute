"""D74 (post hoc): how often does the study's interval rule name a false winner when both lists have one form?

Plan: docs/research/experiments/d74-false-winners-equal-lists/protocol.md, committed before this file. The lists come from D72's functions, the pools are
D62's, the matched deal is D63's, and the draws of the pairs are score_views.py's. The locked scorer is written again here for speed, and the gate holds it
against the original. Nothing is tuned, and no locked word changes.

TEMP is a folder outside the repository. It holds lists and every try's leads (private). A finished part is skipped when it is started again.

    export PYTHONPATH=src OMP_NUM_THREADS=1; D74="/opt/miniconda3/bin/python results/h21/d74-false-winners-equal-lists/run.py --temp TEMP"
    $D74 lists POOL; $D74 check POOL     # for P5, P3, P2, H27 and Dev. Every later part asks for all five gate files
    $D74 dose POOL; $D74 plant POOL      # for P5, P3 and P2
    $D74 counts POOL; $D74 shares POOL   # for all five pools. Pools can run side by side
    $D74 write; $D74 tables              # results.json, then markdown from it

No failure type, drive, group name, description, number for a single type or number of different deals is written into the repository.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import platform
import subprocess
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy.cluster.hierarchy import linkage
from scipy.stats import binomtest, fisher_exact

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


D72 = REPO / "results/h21/d72-one-grouping-rule"
REHEARSAL = REPO / "results/h29/rehearsal-check"
d72 = load_module("d74_d72_run", D72 / "run.py")
d72_second = load_module("d74_d72_second", D72 / "second.py")
d55, d62, d63, views = d72.d55, d72.d62, d72.d63, d72.views
real_pool, made_up = d63.real_pool, d63.made_up

PLAN = REPO / "docs/research/experiments/d74-false-winners-equal-lists/protocol.md"
PLAN_COMMITS = "c4305b41, repaired in c8d03d7c, open spots read in 0b49dc48"
LABEL = "post hoc, look 35 at H28's drives; not a test of captions; changes no locked word"
F2D, H21B_FEATURES = REPO / "results/savio/f2d-h27", REPO / "results/savio/f2d-h21b/pooled"
FEATURES = {"P5": (F2D / "pooled3", F2D / "pooled-s30-31"), "P3": (F2D / "pooled3",), "P2": (F2D / "pooled-s30-31",), "H27": (F2D / "pooled",), "Dev": (H21B_FEATURES,)}
POOLS = {"P5": "s27_31", "P3": "s27_29", "P2": "s30_31", "H27": "s27_28", "Dev": "h21b"}
WORD_POOLS = ("P5", "P3", "P2")
OLD_HEADS = {"P5": "27 to 31", "P3": "27 to 29", "P2": "30 and 31"}

ROWS = ("caption", "caption_round2", "B3_behaviour", "B3_infraction", "query-mean", "img-mean-allseq", "m23", "m40")
FIRST, SECOND, BEHAVIOUR, LOG = range(4)
SETS = {FIRST: "first", SECOND: "second"}
PRINTED, SEPARATE, NESTED, ONE_TREE = range(4)
FORMS = ("as printed", "separate", "nested", "one Ward tree")
SIZES = ("own", "H29's")
OWN, H29 = range(2)
H29_PAIRS = real_pool.H29_UNITS
PLAIN, KEPT, ONE_SHUFFLE, TYPES = COUNTS = ("no signal", "no signal, pairs kept", "no signal, one shuffle for six runs", "shuffled types")

TRIES, BLOCK, DOSE_TRIES, DEALS, TEN = 1000, 100, 200, 10_000, views.AXIS_BUDGET
STREAM, DOSE_STREAM, TEST_STREAM = 74, 7480, 7400
TOL, STORED_TOL, NEAR, LINE, BAR = 1e-12, 1e-9, 1e-9, 0.05, 0.80
BASE = (0.07, 0.02)  # behaviour's planted knowledge, by type sizes
SETTINGS = {"one knows, +0.05": (False, 0.05), "one knows, +0.10": (False, 0.10), "both know equally": (True, 0.0), "both know, +0.05": (True, 0.05),
            "both know, +0.10": (True, 0.10)}
EQUAL = "both know equally"
FINDS = ("one knows, +0.05", "both know, +0.05")
REPAIRS, DOES_NOT, CANNOT, NOT_MEASURED = "repairs the no-signal count", "does not", "cannot tell", "not measured"
SEES, MISSES, AT_THE_LINE = "sees a lead of 0.05", "misses a lead of 0.05", "at the line"
NOT_REACHABLE = "not reachable"


class Stop(Exception):
    """A gate line failed or a part is missing. The text names lines and counts only."""


# ---------------------------------------------------------------- files

def program_sha() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def finished(path: Path) -> bool:
    """True if the part's file exists and this version of the program wrote it."""
    if not path.exists():
        return False
    if path.suffix == ".json":
        return json.loads(path.read_text())["program"] == program_sha()
    with np.load(path) as found:
        return str(found["program"]) == program_sha()


def put(path: Path, content: dict) -> None:
    """Written under another name first, so that a stopped part leaves no half file."""
    half = path.with_name(f"half-{path.name}")
    if path.suffix == ".json":
        half.write_text(json.dumps(content | {"program": program_sha()}))
    else:
        np.savez_compressed(half, program=program_sha(), **content)
    os.replace(half, path)


def get(temp: Path, name: str) -> dict:
    path = temp / f"{name}.json"
    if not finished(path):
        raise Stop(f"{name} is missing, or another version of the program made it")
    return json.loads(path.read_text())


# ---------------------------------------------------------------- lists

@lru_cache(None)
def open_pool(pool: str):
    """The whole pool, its locked types and its stored lists by row."""
    found = d62.Pool(POOLS[pool])
    stored = {}
    for row in ROWS:
        path = found.paths.get(row) or found.spec["axes"] / f"{d62.h27.ROWS.get(row, row)}.json"
        if path.exists():
            stored[row] = views.read_axes(path)
    return found.model, found.units["primary"], stored


def features_of(pool: str) -> tuple[list[str], dict]:
    def load(name: str, keys: tuple) -> dict:
        parts = []
        for folder in FEATURES[pool]:
            with np.load(folder / f"{name}.npz") as archive:
                parts.append({key: archive[key] for key in ("route_id", "meta", *keys)})
        return d72.joined(parts)
    return d72.source_features({"cache": load("cache", ("ego_speed", "step", "driving_queries")), "cache-w50": load("cache-w50", ("driving_queries", "all_tokens"))})


def log_table(named: list[tuple[str, list[str]]], ids: list[str]) -> np.ndarray:
    """One line for each failing drive, one column for each stored kind in the order of its name."""
    return np.array([[float(drive in group) for group in (set(group) for _, group in sorted(named))] for drive in ids])


def log_lists(named: list, ids: list[str]) -> dict:
    table = log_table(named, ids)
    return {"separate": d72.one_kind_each(named), "nested": d72.stored_recipe(table, ids), "ten": d72.cut_once(table, ids, TEN)}


def tree_lists(sources: tuple, features: dict, ids: list[str], sizes: list[int]) -> dict:
    tree = d72.side_by_side([features[name] for name in sources])
    return {"cuts": {k: d72.cut_once(tree, ids, k) for k in sizes}, "nested": d72.stored_recipe(tree, ids)}


def caption_lists(pool: str, which: str, runs: list, ids: list[str]) -> dict:
    """Form 3 of every run, and the one Ward tree over the descriptions, cut into ten."""
    source, weights = d72.texts_of(pool, which)
    at = {drive: i for i, drive in enumerate(source.routes)}
    dense = np.asarray(weights[[at[drive] for drive in ids]].todense())
    routes, words = d72_second.described(pool, which)
    return {"nested": [d72.nested_captions(run, dense, ids) for run in runs], "ten": d72_second.one_cut(linkage(words.toarray(), method="ward"), routes, TEN)}


def make_lists(temp: Path, pool: str) -> None:
    _, _, stored = open_pool(pool)
    ids, features = features_of(pool)
    captions = {ROWS[row]: stored[ROWS[row]] for row in SETS if ROWS[row] in stored}
    sizes = sorted({TEN} | {len(run) for runs in captions.values() for run in runs})
    made = {row: caption_lists(pool, SETS[ROWS.index(row)], runs, ids) for row, runs in captions.items()}
    made |= {row: tree_lists(sources, features, ids, sizes) for row, sources in d72.TREES.items() if row in stored}
    axes = json.loads((d62.POOLS[POOLS[pool]]["axes"] / f"{d62.h27.ROWS[ROWS[LOG]]}.json").read_text())["axes"]
    made[ROWS[LOG]] = log_lists([(axis["name"], axis["rollouts"]) for axis in axes], ids)
    again = {name: d72.stored_recipe(x, ids) for name, x in features.items()}
    put(temp / f"lists-{pool}.json", {"ids": ids, "stored": stored, "made": made, "again": again})


def runs_of(lists: dict, row: int, form: int, rival_of: int | None) -> list:
    """The lists behind one row in one form. `rival_of` is the caption row that it stands against, or None."""
    name = ROWS[row]
    stored, made = lists["stored"][name], lists["made"][name]
    if form == PRINTED or (form == SEPARATE and row in SETS) or (form == NESTED and name in d72.ONE_TREE):
        return stored
    if form == NESTED:
        return made["nested"] if row in SETS else [made["nested"]]
    if "cuts" not in made:
        return [made["separate"] if form == SEPARATE else made["ten"]]
    against = lists["stored"][ROWS[rival_of]] if form == SEPARATE and rival_of is not None else [range(TEN)]
    return [made["cuts"][str(len(run))] for run in against]


def list_hash(run: list) -> str:
    return hashlib.sha256(json.dumps([sorted(group) for group in run]).encode()).hexdigest()


# ---------------------------------------------------------------- the fast scorer

class Bench:
    """One pool as numbers. Failing drives stand in the order of their sorted ids, failing pairs in the order of their names."""

    def __init__(self, pool: str, model, units: list[str], draws: int = 2000):
        self.pool, self.whole, self.units = pool, model, units
        failed = {r["id"]: r for r in model.routes if r["failed"]}
        self.failing = sorted(failed)
        self.place = {drive: i for i, drive in enumerate(self.failing)}
        self.pairs = sorted({views.pair_key(r) for r in failed.values()})
        self.pair = np.array([self.pairs.index(views.pair_key(failed[drive])) for drive in self.failing])
        self.unseen = np.array([failed[drive]["role"] == "pilot_slice" for drive in self.failing])
        self.in_pair = np.zeros((len(self.failing), len(self.pairs)))
        self.in_pair[np.arange(len(self.failing)), self.pair] = 1
        self.unseen_in_pair = self.in_pair * self.unseen[:, None]
        self.cards = self.unseen_in_pair.sum(axis=0)
        weights = views.build_pool({"pool": model}, draws, 0).weights["pool"]
        column = {views.pair_key(r): i for i, r in enumerate(model.routes)}
        self.drawn = weights[:, [column[pair] for pair in self.pairs]].T.copy()
        self.labels = self.real_labels()
        self.behind = np.flatnonzero(self.labels >= 0)
        self.per_type = np.bincount(self.labels[self.behind], minlength=len(units)).tolist()
        self.classes = self.pair_classes()

    def real_labels(self) -> np.ndarray:
        """The type of every failing pair, -1 for none. No pair may stand behind two types, and a type is all failing drives of its pairs with the object."""
        labels = np.full(len(self.pairs), -1)
        for t, unit in enumerate(self.units):
            members = [self.place[drive] for drive in self.whole.failing_slice(unit)]
            mine = np.unique(self.pair[members])
            if (labels[mine] >= 0).any() or self.cards[mine].sum() != len(members):
                raise Stop("a failing pair does not belong to one type as a whole")
            labels[mine] = t
        return labels

    def pair_classes(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """For each class of failing pairs, in sorted order, the places of its drives with the object and without: one line a pair."""
        drives = [(np.flatnonzero((self.pair == p) & self.unseen), np.flatnonzero((self.pair == p) & ~self.unseen)) for p in range(len(self.pairs))]
        keys = [(len(a), len(b)) for a, b in drives]
        return [tuple(np.stack([drives[p][side] for p in range(len(keys)) if keys[p] == key]) for side in (0, 1)) for key in sorted(set(keys))]

    def at_point(self) -> "Bench":
        """The same pool with the pool itself as its only draw."""
        small = copy.copy(self)
        small.drawn = self.drawn[:, :1].copy()
        return small

    def matrix(self, run: list) -> np.ndarray:
        """(groups, drives) for the first ten different groups."""
        kept = views.first_distinct([frozenset(group) for group in run])
        return views.membership(kept, self.place).astype(float)

    def types(self, labels: np.ndarray, count: int) -> list[tuple]:
        """What the scorer needs of a set of types: for each, its pairs, their draws and its size in every draw."""
        out = []
        for t in range(count):
            pairs = np.flatnonzero(labels == t)
            drawn = self.drawn[pairs]
            out.append((pairs, drawn, self.cards[pairs] @ drawn))
        return out

    def score(self, held: np.ndarray, kinds: list[list[tuple]]) -> np.ndarray:
        """(kinds, draws): the locked score of one list for each set of types. All weights are whole numbers, so a union below 1 is 0."""
        inside, size, out = held @ self.unseen_in_pair, (held @ self.in_pair) @ self.drawn, []
        for types in kinds:
            total = np.zeros(self.drawn.shape[1])
            for pairs, drawn, own in types:
                both = inside[:, pairs] @ drawn
                union = np.maximum(size + own - both, 1)
                best = np.maximum.accumulate(both / union, axis=0)
                total += best.sum(axis=0) + (TEN - len(best)) * best[-1]
            out.append(total / (TEN * len(types)))
        return np.array(out)


def seated(groups: np.ndarray, occupant: np.ndarray) -> np.ndarray:
    """Seat i of a list is where failing[i] stood. It now holds drive occupant[i]."""
    held = np.empty_like(groups)
    held[:, occupant] = groups
    return held


# ---------------------------------------------------------------- what is shuffled

class Streams:
    """Every random number of one try."""

    def __init__(self, bench: Bench, attempt: int, stream: int = STREAM):
        self.bench, self.key = bench, (stream, list(d62.POOLS).index(POOLS[bench.pool]), attempt)

    def rng(self, what: int, row: int = 0) -> np.random.Generator:
        stream, number, attempt = self.key
        return np.random.default_rng([stream, number, what, attempt, row])

    def drives(self, row: int) -> list[np.ndarray]:
        """Drive failing[i] becomes failing[order[i]]. A caption row has one order for each run."""
        rng = self.rng(0, row)
        return [rng.permutation(len(self.bench.failing)) for _ in range(6 if row in SETS else 1)]

    def dealt(self, sizes: int) -> np.ndarray:
        """The pairs behind the types dealt to made-up types, as real_pool.dealt does it."""
        counts = self.bench.per_type if sizes == OWN else H29_PAIRS
        labels, cards = np.full(len(self.bench.pairs), -1), self.rng(1 + sizes).permutation(len(self.bench.behind))[:sum(counts)]
        labels[self.bench.behind[cards]] = np.repeat(np.arange(len(counts)), counts)
        return labels

    def pairs(self, row: int) -> list[np.ndarray]:
        """Pair i takes the place of pair order[i] of its class."""
        rng, occupant = self.rng(3, row), np.arange(len(self.bench.failing))
        for sides in self.bench.classes:
            order = rng.permutation(len(sides[0]))
            for drives in sides:
                occupant[drives[order]] = drives
        return [occupant]

    def planting(self, row: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        rng, n = self.rng(4, row), len(self.bench.failing)
        return rng.random(len(self.bench.pairs)), rng.permutation(n), rng.permutation(n)


class Still(Streams):
    """The gate's try: every shuffle and every deal is replaced by no change."""

    def drives(self, row: int) -> list[np.ndarray]:
        return [np.arange(len(self.bench.failing))] * (6 if row in SETS else 1)

    def dealt(self, sizes: int) -> np.ndarray:
        return self.bench.labels if sizes == OWN else super().dealt(sizes)

    def pairs(self, row: int) -> list[np.ndarray]:
        return self.drives(row)[:1]


# ---------------------------------------------------------------- comparisons

class Table:
    """All comparisons of one pool. A side is a row's lists in one form: (run, list) for each, where `run` says which of the row's shuffles it takes."""

    def __init__(self, bench: Bench, lists: dict, left_out: list):
        self.bench, self.matrices, self.sides = bench, [], {}
        self.at: dict = {}
        there = [i for i, name in enumerate(ROWS) if name in lists["stored"]]
        out = {tuple(cell) for cell in left_out}
        self.comparisons = [(a, b, form) for a in there for b in there if a < b and (a, b) != (FIRST, SECOND) for form in range(len(FORMS))
                            if not {(ROWS[a], form), (ROWS[b], form)} & out]
        for a, b, form in self.comparisons:
            rival_of = a if a in SETS else None
            for row in (a, b):
                self.sides[row, form, rival_of] = tuple((r if row in SETS else 0, self.number(run)) for r, run in enumerate(runs_of(lists, row, form, rival_of)))

    def number(self, run: list) -> int:
        key = tuple(frozenset(group) for group in run)
        if key not in self.at:
            self.at[key] = len(self.matrices)
            self.matrices.append(self.bench.matrix(run))
        return self.at[key]

    def two_sides(self, comparison: tuple) -> tuple[tuple, tuple]:
        a, b, form = comparison
        rival_of = a if a in SETS else None
        return (a, self.sides[a, form, rival_of]), (b, self.sides[b, form, rival_of])


def middle(scores: list[np.ndarray]) -> np.ndarray:
    return scores[0] if all(found is scores[0] for found in scores) else np.median(scores, axis=0)


class Scores:
    """The scores of one shuffle. Each list is scored once for each order that it takes."""

    def __init__(self, table: Table, orders: dict, kinds: list):
        self.table, self.orders, self.kinds, self.known = table, orders, kinds, {}

    def part(self, row: int, run: int, at: int) -> np.ndarray:
        if (row, run, at) not in self.known:
            self.known[row, run, at] = self.table.bench.score(seated(self.table.matrices[at], self.orders[row][run]), self.kinds)
        return self.known[row, run, at]

    def side(self, row: int, side: tuple, one_shuffle: bool = False) -> np.ndarray:
        parts = tuple((0 if one_shuffle else run, at) for run, at in side)
        if (row, parts) not in self.known:
            self.known[row, parts] = middle([self.part(row, run, at) for run, at in parts])
        return self.known[row, parts]

    def leads(self, comparisons: list, one_shuffle: bool = False) -> np.ndarray:
        """(kinds, comparisons, 3): the lead and the two ends of its interval."""
        found = []
        for comparison in comparisons:
            first, second = self.table.two_sides(comparison)
            found.append(self.side(*first, one_shuffle) - self.side(*second, one_shuffle))
        return with_ends(np.array(found)).transpose(1, 0, 2)


def with_ends(leads: np.ndarray) -> np.ndarray:
    """The last axis goes from (point, draws) to (lead, lower end, upper end)."""
    low, high = np.percentile(leads[..., 1:], [2.5, 97.5], axis=-1)
    return np.stack([leads[..., 0], low, high], axis=-1)


def one_try(table: Table, streams: Streams) -> dict[str, np.ndarray]:
    """count -> (type sizes, comparisons, 3). `One shuffle for six runs` is read for captions in forms 1 to 3 and is empty elsewhere."""
    bench, rows = table.bench, sorted({row for a, b, _ in table.comparisons for row in (a, b)})
    real, own, other = (bench.types(labels, count) for labels, count in (
        (bench.labels, len(bench.units)), (streams.dealt(OWN), len(bench.units)), (streams.dealt(H29), len(H29_PAIRS))))
    still = [np.arange(len(bench.failing))]
    loose = Scores(table, {row: streams.drives(row) for row in rows}, [real, other])
    kept = Scores(table, {row: streams.pairs(row) for row in rows}, [own, other])
    fixed = Scores(table, dict.fromkeys(rows, still), [own, other])
    found = {PLAIN: loose.leads(table.comparisons), KEPT: kept.leads(table.comparisons, True), TYPES: fixed.leads(table.comparisons, True)}
    mine = [i for i, (a, _, form) in enumerate(table.comparisons) if a in SETS and form != ONE_TREE]
    found[ONE_SHUFFLE] = np.full_like(found[PLAIN], np.nan)
    if mine:
        found[ONE_SHUFFLE][:, mine] = loose.leads([table.comparisons[i] for i in mine], True)
    return found


# ---------------------------------------------------------------- planted leads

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


def whole(numbers: np.ndarray) -> tuple[int, ...]:
    return tuple(int(n) for n in numbers)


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


class Planted:
    """One try of the planted leads: captions (first set) and behaviour, each with its shuffle, its known pairs and its two orders."""

    def __init__(self, table: Table, streams: Streams):
        self.table, bench = table, table.bench
        self.orders = {row: streams.drives(row) for row in (FIRST, BEHAVIOUR)}
        self.draws = {row: streams.planting(row) for row in (FIRST, BEHAVIOUR)}
        labels = (bench.labels, streams.dealt(H29))
        self.kinds = [bench.types(found, count) for found, count in zip(labels, (len(bench.units), len(H29_PAIRS)))]
        self.type_of = [np.where(bench.unseen, found[bench.pair], -1) for found in labels]

    def seats(self, row: int, run: int, at: int, sizes: int, dose: float) -> np.ndarray:
        """The occupant of every seat after planting."""
        groups, (u, first, then) = self.table.matrices[at], self.draws[row]
        type_of = self.type_of[sizes]
        target = targets(whole(groups.sum(axis=1)), whole(np.bincount(type_of[type_of >= 0], minlength=len(self.kinds[sizes]))))
        return plant(groups, target, type_of, (u < dose)[self.table.bench.pair], self.orders[row][run], first, then)

    def score(self, row: int, side: tuple, sizes: int, dose: float) -> np.ndarray:
        bench, known = self.table.bench, {}
        for run, at in dict.fromkeys(side):
            known[run, at] = bench.score(seated(self.table.matrices[at], self.seats(row, run, at, sizes, dose)), [self.kinds[sizes]])[0]
        return middle([known[part] for part in side])


def captions_and_behaviour(table: Table, form: int) -> tuple[tuple, tuple] | None:
    return table.two_sides((FIRST, BEHAVIOUR, form)) if (FIRST, BEHAVIOUR, form) in table.comparisons else None


def smallest_dose(mean, goal: float) -> float | None:
    """The smallest dose in hundredths whose mean score reaches the goal, by halving. None if dose 1.00 is too low."""
    if mean(100) < goal:
        return None
    low, high = 0, 100
    while high - low > 1:
        half = (low + high) // 2
        low, high = (low, half) if mean(half) >= goal else (half, high)
    return high / 100


def doses_of(table: Table, tries: int) -> list[dict]:
    """One entry for each form and type size: goals and doses. It looks at point scores only."""
    small = copy.copy(table)
    small.bench = table.bench.at_point()
    planted = [Planted(small, Streams(small.bench, attempt, DOSE_STREAM)) for attempt in range(tries)]
    known: dict = {}

    def mean(row: int, side: tuple, sizes: int, hundredths: int) -> float:
        key = row, side, sizes, hundredths
        if key not in known:
            known[key] = float(np.mean([one.score(row, side, sizes, hundredths / 100)[0] for one in planted]))
        return known[key]

    out = []
    for form in range(len(FORMS)):
        found = captions_and_behaviour(small, form)
        for sizes in range(len(SIZES)) if found else ():
            captions, behaviour = found
            chance = mean(*behaviour, sizes, 0)
            base = smallest_dose(lambda d: mean(*behaviour, sizes, d), chance + BASE[sizes])
            cell = {"form": form, "sizes": sizes, "behaviour_without_signal": chance, "captions_without_signal": mean(*captions, sizes, 0), "behaviour_dose": base, "captions": {}}
            for name, (both, lead) in SETTINGS.items():
                goal = chance + BASE[sizes] * both + lead
                dose = smallest_dose(lambda d: mean(*captions, sizes, d), goal)
                cell["captions"][name] = None if both and base is None else dose
            out.append(cell)
    return out


def planted_try(table: Table, doses: list[dict], attempt: int) -> np.ndarray:
    """(doses, settings, 3): the lead and the ends of its interval, empty where a dose is not reachable."""
    planted, out = Planted(table, Streams(table.bench, attempt)), np.full((len(doses), len(SETTINGS), 3), np.nan)
    for i, cell in enumerate(doses):
        captions, behaviour = captions_and_behaviour(table, cell["form"])
        rival = {both: planted.score(*behaviour, cell["sizes"], (cell["behaviour_dose"] or 0) if both else 0) for both in (False, True)}
        for j, (name, (both, _)) in enumerate(SETTINGS.items()):
            if cell["captions"][name] is not None:
                out[i, j] = with_ends(planted.score(*captions, cell["sizes"], cell["captions"][name]) - rival[both])
    return out


# ---------------------------------------------------------------- the matched share

class Deals:
    """D63's matched deals of one pool, and the score of any side in each of them."""

    def __init__(self, bench: Bench):
        table = d63.Table(views.Model(bench.pool, [r for r in bench.whole.routes if r["failed"]]), {}, bench.units)
        dealt = table.deal(d63.MATCHED, DEALS, np.random.default_rng([63, list(d62.POOLS).index(POOLS[bench.pool]), d63.STREAMS[d63.MATCHED]]))
        labels = np.full((DEALS, len(bench.pairs)), -1)
        labels[:, [bench.pairs.index(pair) for pair in table.pairs]] = dealt
        self.bench, self.held = bench, [(labels == t).astype(float) for t in range(len(bench.units))]
        self.sizes = [held @ bench.cards for held in self.held]

    def score(self, groups: np.ndarray) -> np.ndarray:
        inside, size, total = groups @ self.bench.unseen_in_pair, groups.sum(axis=1), np.zeros(len(self.held[0]))
        for held, own in zip(self.held, self.sizes):
            both = held @ inside.T
            best = np.maximum.accumulate(both / np.maximum(size + own[:, None] - both, 1), axis=1)
            total += best.sum(axis=1) + (TEN - best.shape[1]) * best[:, -1]
        return total / (TEN * len(self.held))

    def side(self, matrices: list[np.ndarray]) -> np.ndarray:
        return np.median([self.score(groups) for groups in matrices], axis=0)


def share(dealt: np.ndarray, lead: float) -> float:
    """The share of deals that reach the lead. A lead below 0 is turned round first."""
    return float(d63.shares(dealt if lead >= 0 else -dealt, abs(lead)))


def real_leads(table: Table) -> np.ndarray:
    """(comparisons, 3): every real lead with its interval, on the real types."""
    bench = table.bench
    orders = {row: [np.arange(len(bench.failing))] for row in range(len(ROWS))}
    return Scores(table, orders, [bench.types(bench.labels, len(bench.units))]).leads(table.comparisons, True)[0]


def shares_of(table: Table) -> list[float]:
    deals, real, known, out = Deals(table.bench), real_leads(table), {}, []
    for i, comparison in enumerate(table.comparisons):
        for row, side in table.two_sides(comparison):
            if side not in known:
                known[side] = deals.side([table.matrices[at] for _, at in side])
        a, b = (known[side] for _, side in table.two_sides(comparison))
        out.append(share(a - b, real[i, 0]))
    return out


# ---------------------------------------------------------------- the gate

def old_block(pool: str) -> str:
    text = (REHEARSAL / "h28-pools.txt").read_text()
    return text.split(f"H28, seeds {OLD_HEADS[pool]}\n")[1].split("H28, seeds")[0]


def three_lines(text: str) -> list[str]:
    """Lines 1, 2 and 3 of the rehearsal check with the two lines of numbers under each."""
    lines = text.splitlines()
    return [part for i, line in enumerate(lines) if line.startswith(("  1. ", "  2. ", "  3. ")) for part in lines[i:i + 3]]


def line_a(pool: str) -> dict:
    """The rehearsal check's own program prints its stored text."""
    spec = d62.POOLS[POOLS[pool]]
    call = [sys.executable, str(REHEARSAL / "real_pool.py"), "--pool", str(spec["res"]), "--axes", str(spec["axes"]), "--mapping", str(d62.H28 / "mapping.json"),
            "--caption", str(d62.H28 / f"axes-{spec['caption']}.json")]
    text = subprocess.run(call, capture_output=True, text=True, check=True, cwd=REPO).stdout
    mine, stored = three_lines(text), three_lines(old_block(pool))
    return {"lines": len(mine), "whole_text_the_same": text == old_block(pool), "passed": mine == stored and len(mine) == 9}


def old_tries(bench: Bench, lists: dict):
    """The rehearsal check's tries, with its streams and its order of draws, through this file's scorer. Yields the three leads of each try."""
    captions, (rival,) = lists["stored"][ROWS[FIRST]], lists["stored"][ROWS[BEHAVIOUR]]
    printed = [bench.matrix(run) for run in captions], [bench.matrix(rival)]
    real, whole, order = bench.types(bench.labels, len(bench.units)), len(bench.whole.ids), np.arange(len(bench.behind))
    for attempt in range(real_pool.TRIES):
        rng = np.random.default_rng([3, attempt])
        by_chance = [bench.matrix(made_up.fill([len(group) for group in run], rng.permutation(bench.failing))) for run in captions]
        for _ in range(whole):
            rng.random()
        loose = [bench.matrix(made_up.shuffled(rival, rng))]
        kinds = []
        for counts in (bench.per_type, H29_PAIRS):
            labels, cards = np.full(len(bench.pairs), -1), rng.permutation(order)[:sum(counts)]
            labels[bench.behind[cards]] = np.repeat(np.arange(len(counts)), counts)
            kinds.append(bench.types(labels, len(counts)))
        yield [as_old(bench, *lists_, types) for lists_, types in (((by_chance, loose), real), (printed, kinds[0]), (printed, kinds[1]))]


def as_old(bench: Bench, captions: list, rival: list, types: list) -> dict:
    row, other = (np.median([bench.score(groups, [types])[0] for groups in side], axis=0) for side in (captions, rival))
    lead, low, high = (float(x) for x in with_ends(row - other))
    return {"caption": float(row[0]), "rival": float(other[0]), "delta": lead, "interval": [low, high]}


def line_b(bench: Bench, lists: dict) -> dict:
    """D74's scorer and counter give the known counts, and the rehearsal check's printer gives its text from them."""
    names = (real_pool.CHANCE, "2. Both real lists, the pairs dealt again into units of the real sizes", "3. The same, dealt into H29's unit sizes (5 units, 16 pairs)")
    found = dict(zip(names, map(list, zip(*old_tries(bench, lists)))))
    real = as_old(bench, [bench.matrix(run) for run in lists["stored"][ROWS[FIRST]]], [bench.matrix(lists["stored"][ROWS[BEHAVIOUR]][0])], bench.types(bench.labels, len(bench.units)))
    with contextlib.redirect_stdout(io.StringIO()) as out:
        made_up.show(found, real["delta"])
    counts = [summary(np.array([[f["delta"], *f["interval"]] for f in tries])) for tries in found.values()]
    mine = [(c["first"], c["second"]) for c in counts]
    return {"captions_named_of_200": [a for a, _ in mine], "behaviour_named_of_200": [b for _, b in mine],
            "passed": out.getvalue().splitlines() == three_lines(old_block(bench.pool)) and mine == old_counts(bench.pool)}


def old_counts(pool: str) -> list[tuple[int, int]]:
    """(`replicates`, `reversed`) of lines 1 to 3, read from the stored text."""
    words = [line.split("`replicates` ")[1].split(" of ")[0].split(", `reversed` ") for line in three_lines(old_block(pool)) if "`replicates`" in line]
    return [(int(a), int(b)) for a, b in words]


def flat(lead: np.ndarray) -> list[float]:
    return [float(x) for x in with_ends(lead)]


def printed(cell: dict) -> list[float]:
    return [cell["point"], *(cell["interval"] if "interval" in cell else (cell["low"], cell["high"]))]


def line_c(bench: Bench, lists: dict) -> dict:
    """D72's stored scores, leads, intervals and chance levels."""
    stored = json.loads((D72 / "results.json").read_text())
    types, deals, gaps = bench.types(bench.labels, len(bench.units)), Deals(bench), []

    def score(runs: list) -> np.ndarray:
        return np.median([bench.score(bench.matrix(run), [types])[0] for run in runs], axis=0)

    def compare(mine: list, theirs: list) -> None:
        gaps.extend(abs(a - b) for a, b in zip(mine, theirs, strict=True))

    for cell in stored["cells"]:
        if (cell["pool"], cell["metric"], cell["rule"]) != (bench.pool, d72.LOCKED, d72.MAIN):
            continue
        row, which = ROWS.index(cell["row"]), {name: number for number, name in SETS.items()}[cell["descriptions"]]
        runs = {"captions": lists["stored"][ROWS[which]], "stored": lists["stored"][cell["row"]], "rebuilt": runs_of(lists, row, SEPARATE, which)}
        c, s, r = (score(found) for found in runs.values())
        compare([c[0], s[0], r[0]], [cell[name] for name in runs])
        for name, lead in (("L0", c - s), ("L1", c - r), ("C", r - s)):
            compare(flat(lead), printed(cell[name]))
        for name, found in runs.items():
            compare([deals.side([bench.matrix(run) for run in found]).mean()], [cell["chance"]["pairs_kept"][name]])
            compare([loose_median(bench, found)], [cell["chance"]["drives_shuffled"][name]])
    leads = len(gaps)
    other = json.loads((D72 / "second.json").read_text())["open"]
    for number, which in SETS.items():
        nested, side = runs_of(lists, number, NESTED, None), stored["side_reads"]
        for row in d72.ONE_TREE:
            compare(flat(score(nested) - score(lists["stored"][row])), printed(side["nested_captions"][f"{bench.pool} {which}"][d72.LOCKED][f"minus_stored_{row}"]))
        chance = side["chance_of_nested_captions"][f"{bench.pool} {which}"]
        compare([deals.side([bench.matrix(run) for run in nested]).mean(), loose_median(bench, nested)], [chance[kind][d72.LOCKED] for kind in ("pairs_kept", "drives_shuffled")])
        one, rival = (score(runs_of(lists, row, ONE_TREE, None)) for row in (number, BEHAVIOUR))
        compare(flat(one - rival), printed(other[f"{bench.pool} | {which}"]["one Ward tool on both sides, one cut each"]["locked"]["L1"]))
    return {"values": len(gaps), "values_of_the_main_rule": leads, "largest_difference": float(max(gaps)), "passed": max(gaps) <= STORED_TOL and leads == 12 * 18}


def loose_median(bench: Bench, runs: list) -> float:
    """D72's `shuffled_medians` with this file's scorer: D54's shuffle within a seed, and one stream for a row."""
    key = tuple(list_hash(run) for run in runs)
    if (bench.pool, key) not in KNOWN_MEDIANS:
        rng, small = np.random.default_rng(d72.SHUFFLE_SEED), bench.at_point()
        types, model = [small.types(small.labels, len(small.units))], views.Model("failing", [r for r in bench.whole.routes if r["failed"]])
        distinct, place = d72.distinct_runs(runs)
        scores = np.array([[small.score(small.matrix(d55.relabel(run, model, rng)), types)[0, 0] for run in distinct] for _ in range(d72.TRIES)])
        KNOWN_MEDIANS[bench.pool, key] = float(np.median(np.median(scores[:, place], axis=1)))
    return KNOWN_MEDIANS[bench.pool, key]


KNOWN_MEDIANS: dict = {}


def line_d(bench: Bench, lists: dict) -> dict:
    """D63's stored matched shares and mean leads of the printed lists."""
    cells = json.loads((d63.HERE / "results.json").read_text())["pools"][POOLS[bench.pool]]["cells"]
    deals, types, gaps = Deals(bench), bench.types(bench.labels, len(bench.units)), []
    small = bench.at_point()
    point = [small.types(small.labels, len(small.units))]
    dealt = {row: deals.side([bench.matrix(run) for run in runs]) for row, runs in lists["stored"].items()}
    real = {row: float(np.median([small.score(small.matrix(run), point)[0, 0] for run in runs])) for row, runs in lists["stored"].items()}
    for cell in cells:
        if cell["metric"] == d63.LOCKED:
            lead, null, theirs = real[cell["row"]] - real[cell["rival"]], dealt[cell["row"]] - dealt[cell["rival"]], cell["lead"][d63.MATCHED]
            gaps += [abs(lead - theirs["printed"]), abs(float(null.mean()) - theirs["dealt_mean"]), abs(float(d63.shares(null, lead)) - theirs["share"])]
    return {"values": len(gaps), "types": len(types), "largest_difference": max(gaps), "passed": max(gaps) <= STORED_TOL}


def line_e(pool: str) -> dict:
    """D62's gate on a pool without caption lists. If it fails, the pool is left out."""
    found = d62.Pool(POOLS[pool])
    try:
        checked = d62.gate(found, found.scores(d62.STORED))
    except d62.GateFailed:
        return {"passed": False}
    return {"values": checked["values_checked"], "largest_difference": checked["largest_difference"], "passed": True}


def line_f(pool: str, lists: dict) -> dict:
    """The places of each stored tree list that the features give back, and the rows that are left out for it."""
    folder, places = d62.POOLS[POOLS[pool]]["axes"], {}
    for name, run in lists["again"].items():
        path = folder / f"{name}.json"
        if path.exists():
            places[name] = d72.same_places(run, views.read_axes(path)[0])
    out = [[row, form] for row, sources in d72.TREES.items() if row in lists["stored"] and any(places[name] != TEN for name in sources)
           for form in ((SEPARATE, ONE_TREE) if row in d72.ONE_TREE else (SEPARATE, NESTED, ONE_TREE))]
    return {"places": places, "left_out": out, "passed": not out}


def faults_of(row: int, form: int, run: list, k: int | None, failing: set) -> list[str]:
    drives = {drive for group in run for drive in group}
    if form == NESTED:
        return [] if d72.fits_tree(run, run) and len(run) == TEN else ["groups cross, or not ten places"]
    wrong = {"not separate": not d72.is_separate(run), "sizes rise": not d72.falls(run), "drives missing": not (row in SETS and form == SEPARATE) and drives != failing,
             "other number of groups": k is not None and len(run) != k}
    return [name for name, on in wrong.items() if on]


def line_g(bench: Bench, lists: dict) -> dict:
    """The shape of every list in forms 2, 3 and 4."""
    out, seen, failing = [], 0, set(bench.failing)
    for row, name in enumerate(ROWS):
        for form in (SEPARATE, NESTED, ONE_TREE) if name in lists["stored"] else ():
            for rival_of in (None, FIRST, SECOND):
                if rival_of is not None and (row in SETS or ROWS[rival_of] not in lists["stored"]):
                    continue
                runs = runs_of(lists, row, form, rival_of)
                sizes = [len(run) for run in lists["stored"][ROWS[rival_of]]] if rival_of is not None and form == SEPARATE and len(runs) > 1 else [TEN] * len(runs)
                free = form == SEPARATE and (row in SETS or row == LOG)
                seen += len(runs)
                if any(faults_of(row, form, run, None if free else k, failing) for run, k in zip(runs, sizes, strict=True)) and [name, form] not in out:
                    out.append([name, form])
    return {"lists": seen, "left_out": out, "passed": not out}


def route_runs(lists: dict, comparison: tuple) -> tuple[list, list]:
    a, b, form = comparison
    rival_of = a if a in SETS else None
    return runs_of(lists, a, form, rival_of), runs_of(lists, b, form, rival_of)


class ByViews:
    """The locked scorer on lists of drive ids, for the gate."""

    def __init__(self, bench: Bench):
        self.model = views.Model(bench.pool, [r for r in bench.whole.routes if r["failed"]])
        failed = np.array([bool(r["failed"]) for r in bench.whole.routes])
        self.weights, self.units = views.build_pool({"pool": bench.whole}, 2000, 0).weights["pool"][:, failed], bench.units

    @lru_cache(None)
    def one(self, run: tuple) -> np.ndarray:
        return views.model_row_scores(self.model, self.weights, [[list(group) for group in run]], self.units)[d72.LOCKED]["score"]

    def row(self, runs: list) -> np.ndarray:
        return np.median([self.one(tuple(map(tuple, run))) for run in runs], axis=0)


def line_h(table: Table, lists: dict, locked: ByViews) -> dict:
    """With every shuffle and deal replaced by no change, each count gives the real lead and interval of the locked scorer."""
    real = np.array([flat(locked.row(a) - locked.row(b)) for a, b in (route_runs(lists, c) for c in table.comparisons)])
    still, gaps = Still(table.bench, 0, TEST_STREAM), []
    for found in one_try(table, still).values():
        mine = found[OWN]
        there = ~np.isnan(mine[:, 0])
        gaps += np.abs(mine - real)[there].ravel().tolist()
    gaps += np.abs(real_leads(table) - real).ravel().tolist()
    for form in range(len(FORMS)):
        sides = captions_and_behaviour(table, form)
        if sides:
            planted = Planted(table, still)
            lead = with_ends(planted.score(*sides[0], OWN, 0) - planted.score(*sides[1], OWN, 0))
            gaps += np.abs(lead - real[table.comparisons.index((FIRST, BEHAVIOUR, form))]).tolist()
    return {"values": len(gaps), "largest_difference": max(gaps), "winners_against_itself": against_itself(table), "passed": max(gaps) <= TOL and against_itself(table) == 0}


def against_itself(table: Table) -> int:
    """How often a list beats itself under the same shuffle, over every list and 20 tries."""
    bench, named = table.bench, 0
    types = [bench.types(bench.labels, len(bench.units))]
    for attempt in range(20):
        order = Streams(bench, attempt, TEST_STREAM).drives(BEHAVIOUR)[0]
        for groups in table.matrices:
            mine, other = (bench.score(seated(groups, order), types)[0] for _ in range(2))
            named += summary(with_ends(mine - other)[None])["either"]
    return named


def line_i(table: Table, lists: dict, locked: ByViews, shuffles: int = 5) -> dict:
    """The fast scorer against the locked one in every draw, for every row and form, on the real lists and on shuffled ones."""
    bench, gap = table.bench, 0.0
    types, done = [bench.types(bench.labels, len(bench.units))], 0
    sides = {key: runs_of(lists, key[0], key[1], key[2]) for key in table.sides}
    for attempt in range(-1, shuffles):
        orders = {row: Still(bench, 0, TEST_STREAM).drives(row) if attempt < 0 else Streams(bench, attempt, TEST_STREAM).drives(row) for row in range(len(ROWS))}
        mine = Scores(table, orders, types)
        for (row, form, rival_of), runs in sides.items():
            swapped = [[[bench.failing[orders[row][r if row in SETS else 0][bench.place[drive]]] for drive in group] for group in run] for r, run in enumerate(runs)]
            gap = max(gap, float(np.abs(mine.side(row, table.sides[row, form, rival_of])[0] - locked.row(swapped)).max()))
            done += 1
        locked.one.cache_clear()
    return {"rows_and_forms": len(sides), "comparisons": done, "largest_difference": gap, "passed": gap <= TOL}


def planting_faults(planted: Planted, row: int, run: int, at: int, sizes: int, dose: float) -> list[str]:
    groups, order = planted.table.matrices[at], planted.orders[row][run]
    seats = planted.seats(row, run, at, sizes, dose)
    before, after, faults = seated(groups, order), seated(groups, seats), []
    if sorted(seats.tolist()) != list(range(len(seats))) or not np.array_equal(before @ before.T, after @ after.T):
        faults.append("sizes, overlaps or seats")
    if dose == 0 and not np.array_equal(seats, order):
        faults.append("dose 0")
    if dose == 1 and not at_home(planted, groups, after, sizes):
        faults.append("dose 1")
    return faults


def at_home(planted: Planted, groups: np.ndarray, after: np.ndarray, sizes: int) -> bool:
    """With dose 1.00 every drive of a type is in its target, or the target holds no drive that is not at home."""
    type_of = planted.type_of[sizes]
    target = targets(whole(groups.sum(axis=1)), whole(np.bincount(type_of[type_of >= 0])))
    home = np.array([t >= 0 and after[target[t], drive] > 0 for drive, t in enumerate(type_of)])
    return all(home[type_of == t].all() or home[after[target[t]] > 0].all() for t in range(len(target)))


def line_j(table: Table) -> dict:
    faults, done = [], 0
    for attempt in range(20):
        planted = Planted(table, Streams(table.bench, attempt, TEST_STREAM))
        for form in range(len(FORMS)):
            for row, side in captions_and_behaviour(table, form) or ():
                for (run, at), sizes, dose in ((part, sizes, dose) for part in dict.fromkeys(side) for sizes in range(2) for dose in (0, 0.37, 1)):
                    faults += planting_faults(planted, row, run, at, sizes, dose)
                    done += 1
    return {"planted_lists": done, "faults": len(faults), "passed": not faults}


def check(temp: Path, pool: str) -> None:
    """The gate of one pool. Lines e, f and g can leave a pool, a row or a form out. Any other line that fails stops everything."""
    lists, (model, units, _) = get(temp, f"lists-{pool}"), open_pool(pool)
    bench = Bench(pool, model, units)
    if set(lists["ids"]) != set(bench.failing):
        raise Stop("the features and the pool have other failing drives")
    lines = {"f": line_f(pool, lists), "g": line_g(bench, lists)}
    left_out = lines["f"]["left_out"] + [cell for cell in lines["g"]["left_out"] if cell not in lines["f"]["left_out"]]
    table, locked = Table(bench, lists, left_out), ByViews(bench)
    lines |= {"d": line_d(bench, lists), "h": line_h(table, lists, locked), "i": line_i(table, lists, locked)}
    if pool in WORD_POOLS:
        lines |= {"a": line_a(pool), "b": line_b(bench, lists), "c": line_c(bench, lists), "j": line_j(table)}
    else:
        lines["e"] = line_e(pool)
    lines = {name: line | {"passed": bool(line["passed"])} for name, line in sorted(lines.items())}
    failed = [name for name, line in lines.items() if not line["passed"] and name not in "efg"]
    put(temp / f"hashes-{pool}.json", {"lists": hashes(table, lists)})
    put(temp / f"check-{pool}.json", {"lines": lines, "failed": failed, "left_out": left_out, "pool_left_out": not lines.get("e", {"passed": True})["passed"]})
    print(json.dumps({pool: lines, "failed": failed}), flush=True)


def passed_gate(temp: Path) -> dict[str, dict]:
    found = {pool: get(temp, f"check-{pool}") for pool in POOLS}
    if any(gate["failed"] for gate in found.values()):
        raise Stop("a gate line failed")
    return found


# ---------------------------------------------------------------- the parts with new numbers

def open_table(temp: Path, pool: str) -> Table | None:
    gate = passed_gate(temp)[pool]
    if gate["pool_left_out"]:
        return None
    model, units, _ = open_pool(pool)
    return Table(Bench(pool, model, units), get(temp, f"lists-{pool}"), gate["left_out"])


def blocks() -> list[range]:
    return [range(start, start + BLOCK) for start in range(0, TRIES, BLOCK)]


def counts(temp: Path, pool: str) -> None:
    table = open_table(temp, pool)
    for number, block in enumerate(blocks() if table else ()):
        path = temp / f"counts-{pool}-{number:02d}.npz"
        if not finished(path):
            found = [one_try(table, Streams(table.bench, attempt)) for attempt in block]
            put(path, {name: np.array([one[name] for one in found]) for name in COUNTS})


def dose(temp: Path, pool: str) -> None:
    put(temp / f"dose-{pool}.json", {"cells": doses_of(open_table(temp, pool), DOSE_TRIES)})


def plant_blocks(temp: Path, pool: str) -> None:
    table, doses = open_table(temp, pool), get(temp, f"dose-{pool}")["cells"]
    for number, block in enumerate(blocks()):
        path = temp / f"plant-{pool}-{number:02d}.npz"
        if not finished(path):
            put(path, {"leads": np.array([planted_try(table, doses, attempt) for attempt in block])})


def shares(temp: Path, pool: str) -> None:
    table = open_table(temp, pool)
    if table:
        put(temp / f"shares-{pool}.json", {"real": real_leads(table).tolist(), "shares": shares_of(table)})


# ---------------------------------------------------------------- counting

def exact(count: int, tries: int) -> list[float]:
    found = binomtest(int(count), tries).proportion_ci(0.95, method="exact")
    return [float(found.low), float(found.high)]


def summary(found: np.ndarray) -> dict:
    """`found` is (tries, 3): lead and interval ends."""
    lead, low, high = found.T
    first, second, half, spread = int((low > TOL).sum()), int((high < -TOL).sum()), float((high - low).mean() / 2), float(lead.std())
    return {"first": first, "second": second, "either": first + second, "interval": exact(first + second, len(lead)), "mean_lead": float(lead.mean()), "highest_lead": float(lead.max()),
            "half_width": half, "width_over_spread": half / (1.96 * spread) if spread > TOL else None, "ends_near_0": int((np.abs(found[:, 1:]) < NEAR).any(axis=1).sum())}


def word_of(six: list[int | None], tries: int) -> str:
    """The locked rule of review r73, section 7."""
    if None in six or len(six) != 6:
        return NOT_MEASURED
    ends = [exact(count, tries) for count in six]
    if all(high <= LINE for _, high in ends):
        return REPAIRS
    return DOES_NOT if any(low > LINE for low, _ in ends) else CANNOT


def label_of(twelve: list[int | None], tries: int) -> str:
    """None is a lead that no dose reaches, and it counts as missed."""
    ends = [(0.0, 0.0) if count is None else exact(count, tries) for count in twelve]
    if all(low >= BAR for low, _ in ends):
        return SEES
    return MISSES if any(high < BAR for _, high in ends) else AT_THE_LINE


def yardstick(planted: np.ndarray, without: np.ndarray) -> int | None:
    """How many planted leads lie above the 97.5th percentile of the leads without a true lead. None if there are no such leads."""
    return None if np.isnan(without).any() else int((planted > np.percentile(without, 97.5)).sum())


def read_blocks(temp: Path, kind: str, pool: str) -> dict[str, np.ndarray]:
    parts = []
    for number, _ in enumerate(blocks()):
        path = temp / f"{kind}-{pool}-{number:02d}.npz"
        if not finished(path):
            raise Stop(f"{path.name} is missing, or another version of the program made it")
        with np.load(path) as found:
            parts.append({key: found[key] for key in found.files if key != "program"})
    return {key: np.concatenate([part[key] for part in parts]) for key in parts[0]}


def comparison_cells(table: Table, found: dict, real: list, shares_: list) -> list[dict]:
    out = []
    for i, (a, b, form) in enumerate(table.comparisons):
        lead, low, high = real[i]
        cell = {"pool": table.bench.pool, "first": ROWS[a], "second": ROWS[b], "form": FORMS[form], "lead": lead, "interval": [low, high], "half_width": (high - low) / 2,
                "matched_share": shares_[i], "counts": {}}
        for name in COUNTS:
            tries = found[name][:, :, i]
            if not np.isnan(tries).any():
                cell["counts"][name] = {SIZES[sizes]: summary(tries[:, sizes]) for sizes in range(len(SIZES))}
        out.append(cell)
    return out


def planted_cells(table: Table, doses: list[dict], leads: np.ndarray, plain: np.ndarray) -> list[dict]:
    """One entry for each form, type size and setting. `plain` holds the leads without a signal."""
    out = []
    for i, dose_ in enumerate(doses):
        at = table.comparisons.index((FIRST, BEHAVIOUR, dose_["form"]))
        base = {"pool": table.bench.pool, "form": FORMS[dose_["form"]], "sizes": SIZES[dose_["sizes"]]}
        for j, (name, (both, goal)) in enumerate(SETTINGS.items()):
            cell = base | {"setting": name, "goal": goal, "captions_dose": dose_["captions"][name], "behaviour_dose": dose_["behaviour_dose"] if both else 0.0}
            mine = leads[:, i, j]
            if dose_["captions"][name] is None:
                out.append(cell | {"found": NOT_REACHABLE})
                continue
            without = leads[:, i, list(SETTINGS).index(EQUAL), 0] if both else plain[:, dose_["sizes"], at, 0]
            cell |= {"found": summary(mine), "finds_interval": exact(int((mine[:, 1] > TOL).sum()), len(mine)), "off_goal": bool(abs(mine[:, 0].mean() - goal) > 0.005)}
            out.append(cell | ({"yardstick": yardstick(mine[:, 0], without)} if goal else {}))
    return out


# ---------------------------------------------------------------- the words

def pick(cells: list[dict], first: str, form: str, count: str, key: str) -> list[int | None]:
    """The six numbers of one count: three pools and two kinds of type sizes, captions against behaviour."""
    found = {c["pool"]: c for c in cells if (c["first"], c["second"], c["form"]) == (first, ROWS[BEHAVIOUR], form)}
    return [found[pool]["counts"][count][sizes][key] if count in found.get(pool, {"counts": {}})["counts"] else None for pool in WORD_POOLS for sizes in SIZES]


def pick_planted(cells: list[dict], form: str, setting: str, key: str) -> list[int | None]:
    found = {(c["pool"], c["sizes"]): c for c in cells if (c["form"], c["setting"]) == (form, setting)}
    six = [found.get((pool, sizes)) for pool in WORD_POOLS for sizes in SIZES]
    return [None if c is None or c["found"] == NOT_REACHABLE else c[key] if key == "yardstick" else c["found"][key] for c in six]


def headline(cells: list[dict], planted: list[dict], form: str) -> dict:
    """The word of one form, the line that has to stand beside it, and the label."""
    six = pick(cells, ROWS[FIRST], form, PLAIN, "either")
    word = word_of(six, TRIES)
    beside = {"captions alone": pick(cells, ROWS[FIRST], form, PLAIN, "first"), ONE_SHUFFLE: pick(cells, ROWS[FIRST], form, ONE_SHUFFLE, "either"),
              KEPT: pick(cells, ROWS[FIRST], form, KEPT, "either"), EQUAL: pick_planted(planted, form, EQUAL, "either"), TYPES: pick(cells, ROWS[FIRST], form, TYPES, "either")}
    finds = {name: pick_planted(planted, form, name, "first") for name in FINDS}
    limits = {name: pick_planted(planted, form, name, "yardstick") for name in FINDS}
    high = [name for name in (ONE_SHUFFLE, KEPT, EQUAL) if any(c is not None and exact(c, TRIES)[0] > LINE for c in beside[name])]
    others = {"captions alone": word_of(beside["captions alone"], TRIES), "second set": word_of(pick(cells, ROWS[SECOND], form, PLAIN, "either"), TRIES)}
    return {"word": word, "six_counts": six, "other_words": {name: found for name, found in others.items() if found != word}, "beside": beside,
            "starts_above_5_percent": high if word == REPAIRS else [], "finds": finds, "yardstick": limits, "label": label_of([c for six_ in finds.values() for c in six_], TRIES),
            "rule_loses_100_or_more": {name: sum(None not in (a, b) and b - a >= 100 for a, b in zip(finds[name], limits[name])) for name in FINDS}}


def against_old(cells: list[dict]) -> list[dict]:
    """The nine known counts of 200 beside the new ones of the same thing, tries that name captions."""
    out = []
    for pool in WORD_POOLS:
        (cell,) = [c for c in cells if (c["pool"], c["first"], c["second"], c["form"]) == (pool, ROWS[FIRST], ROWS[BEHAVIOUR], FORMS[PRINTED])]
        for (old, _), (count, sizes) in zip(old_counts(pool), ((PLAIN, OWN), (TYPES, OWN), (TYPES, H29)), strict=True):
            new = cell["counts"][count][SIZES[sizes]]["first"]
            p = float(fisher_exact([[old, real_pool.TRIES - old], [new, TRIES - new]]).pvalue)
            out.append({"pool": pool, "count": count, "sizes": SIZES[sizes], "old_of_200": old, "new": new, "p": p})
    return out


# ---------------------------------------------------------------- results.json

def forbidden() -> dict[str, set[str]]:
    """Types, drives, and names of caption groups and of kinds of rule breaks, over all five pools."""
    found: dict = {"types": set(), "ids": set(), "names": set()}
    for pool, key in POOLS.items():
        spec, (model, _, _) = d62.POOLS[key], open_pool(pool)
        types = {gap for r in model.routes for gap in (*r["practice_gaps"], *r["neighbourhood_of"], r.get("scenario") or "") if gap}
        found["types"] |= types | {gap.removeprefix("F2D_") for gap in types}
        found["ids"] |= set(model.ids)
        found["names"] |= {axis["name"].split(": ")[-1] for axis in json.loads((spec["axes"] / f"{d62.h27.ROWS[ROWS[LOG]]}.json").read_text())["axes"]}
        for folder in d62.CAPTIONS.values() if spec["caption"] else ():
            (runs,) = json.loads((folder / f"axes-{spec['caption']}.json").read_text()).values()
            found["names"] |= {name for run in runs for name in run["names"]}
    return found


def input_files() -> dict[str, str]:
    paths = [folder / f"{name}.npz" for folders in FEATURES.values() for folder in folders for name in ("cache", "cache-w50")]
    for key in POOLS.values():
        spec = d62.POOLS[key]
        paths += [spec["res"] / "manifest.json", spec["res"] / "routes.jsonl", *sorted(spec["axes"].glob("*.json"))]
        paths += [folder / f"axes-{spec['caption']}.json" for folder in d62.CAPTIONS.values() if spec["caption"]]
    paths += [REHEARSAL / name for name in ("h28-pools.txt", "real_pool.py", "made_up.py")] + [D72 / name for name in ("run.py", "second.py", "results.json", "second.json")]
    paths += [d63.HERE / "run.py", d63.HERE / "results.json"]
    texts = [folder / f"groups-{d72.d64.POOLS[POOLS[pool]]}.json" for pool in WORD_POOLS for _, folder in d72.d64.ROUNDS.values()] + [d72.d64.STORED / "mapping.json"]
    names = {path: str(path.relative_to(REPO)) for path in paths} | {path: str(path.relative_to(d72.d64.STORED.parent)) for path in texts}
    return {name: hashlib.sha256(path.read_bytes()).hexdigest() for path, name in names.items()}


def hashes(table: Table, lists: dict) -> dict[str, str]:
    """The SHA-256 of every list, by row, form, rival and run."""
    return {f"{ROWS[row]} | {FORMS[form]} | {ROWS[rival_of] if rival_of is not None else 'no captions'} | {r}": list_hash(run)
            for row, form, rival_of in table.sides for r, run in enumerate(runs_of(lists, row, form, rival_of))}


def write(temp: Path) -> None:
    gate, cells, planted, doses, listed = passed_gate(temp), [], [], {}, {}
    for pool in POOLS:
        table = open_table(temp, pool)
        if table is None:
            continue
        found, share_ = read_blocks(temp, "counts", pool), get(temp, f"shares-{pool}")
        cells += comparison_cells(table, found, share_["real"], share_["shares"])
        listed[pool] = get(temp, f"hashes-{pool}")["lists"]
        if pool in WORD_POOLS:
            doses[pool] = get(temp, f"dose-{pool}")["cells"]
            planted += planted_cells(table, doses[pool], read_blocks(temp, "plant", pool)["leads"], found[PLAIN])
    old = against_old(cells)
    if any(cell["p"] < 0.001 for cell in old):
        raise Stop(f"{sum(cell['p'] < 0.001 for cell in old)} of the nine known counts do not fit the new ones")
    result = {"plan": str(PLAN.relative_to(REPO)), "plan_commits": PLAN_COMMITS, "plan_sha256": hashlib.sha256(PLAN.read_bytes()).hexdigest(), "program_sha256": program_sha(),
              "label": LABEL, "tries": TRIES, "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "scikit-learn": sklearn.__version__},
              "words": {form: headline(cells, planted, form) for form in (FORMS[SEPARATE], FORMS[NESTED])},
              "without_a_word": {form: headline(cells, planted, form) for form in (FORMS[PRINTED], FORMS[ONE_TREE])},
              "known_counts": old, "gate": {pool: {"lines": found["lines"], "left_out": found["left_out"], "pool_left_out": found["pool_left_out"]} for pool, found in gate.items()},
              "lists_sha256": {pool: hashlib.sha256(json.dumps(found, sort_keys=True).encode()).hexdigest() for pool, found in listed.items()},
              "doses": doses, "planted": planted, "comparisons": cells, "inputs_sha256": input_files()}
    for found in result["without_a_word"].values():
        found.pop("word")
        found.pop("other_words")
    text = json.dumps(result, separators=(",", ":")).replace('{"pool":', '\n{"pool":') + "\n"
    hit = d72.leaks(text, forbidden())
    if hit:
        raise Stop(f"the results hold private names: {hit}")
    (HERE / "results.json").write_text(text)
    print("results.json written")


# ---------------------------------------------------------------- tables

SHORT = {"caption": "captions, set 1", "caption_round2": "captions, set 2", "B3_behaviour": "behaviour", "B3_infraction": "log", "query-mean": "query-mean",
         "img-mean-allseq": "img-mean", "m23": "m23", "m40": "m40"}


def ranged(six: list[int | None]) -> str:
    there = [count for count in six if count is not None]
    if not there:
        return "not read"
    return f"{min(there)} to {max(there)}" + (f", {NOT_REACHABLE} in {len(six) - len(there)} of {len(six)}" if len(there) < len(six) else "")


def shown(lead: float, interval: list[float]) -> str:
    return f"{lead:+.3f} [{interval[0]:.3f}, {interval[1]:.3f}]"


def word_table(result: dict) -> list[str]:
    lines = ["| Form | Word | Label | Six counts (seeds 27 to 31, 27 to 29, 30 and 31, each own sizes then H29's) |", "|---|---|---|---|"]
    for form, found in (result["words"] | result["without_a_word"]).items():
        lines.append(f"| {form} | {found.get('word', 'no word')} | {found['label']} | {', '.join(map(str, found['six_counts']))} |")
    lines += ["", "| Beside the word (lowest and highest of six cells) | " + " | ".join(result["words"]) + " | " + " | ".join(result["without_a_word"]) + " |", "|---|" + "---:|" * 4]
    both = [*result["words"].values(), *result["without_a_word"].values()]
    for name in both[0]["beside"]:
        lines.append(f"| {name} | " + " | ".join(ranged(found["beside"][name]) for found in both) + " |")
    for kind, title in (("finds", "finds"), ("yardstick", "yardstick")):
        for name in FINDS:
            lines.append(f"| {title}, {name} | " + " | ".join(ranged(found[kind][name]) for found in both) + " |")
    return lines


def count_table(result: dict, first: str, second: str, count: str) -> list[str]:
    lines = [f"**{SHORT[first]} against {SHORT[second]}, {count}**", "", "| Pool | Sizes | " + " | ".join(FORMS) + " |", "|---|---|" + "---|" * 4]
    cells = {(c["pool"], c["form"]): c for c in result["comparisons"] if (c["first"], c["second"]) == (first, second)}
    for pool in dict.fromkeys(pool for pool, _ in cells):
        for sizes in SIZES:
            shown_ = []
            for form in FORMS:
                found = cells.get((pool, form), {"counts": {}})["counts"].get(count, {}).get(sizes)
                shown_.append(f"{found['first']} + {found['second']} [{found['interval'][0]:.1%}, {found['interval'][1]:.1%}], lead {found['mean_lead']:+.4f}" if found else "")
            lines.append(f"| {pool} | {sizes} | " + " | ".join(shown_) + " |")
    return lines


def planted_table(result: dict) -> list[str]:
    lines = ["| Pool | Sizes | Form | Setting | Doses, captions and behaviour | Mean lead | Captions named | Behaviour named | Yardstick | Width over spread |", "|---|---|---|---|---|---:|---:|---:|---:|---:|"]
    for c in result["planted"]:
        head = f"| {c['pool']} | {c['sizes']} | {c['form']} | {c['setting']} |"
        if c["found"] == NOT_REACHABLE:
            lines.append(f"{head} {NOT_REACHABLE} |" + " |" * 5)
            continue
        f = c["found"]
        lines.append(f"{head} {c['captions_dose']:.2f}, {c['behaviour_dose']:.2f} | {f['mean_lead']:+.4f}{' (off the goal)' if c['off_goal'] else ''} | {f['first']} | {f['second']} "
                     f"| {c.get('yardstick', '')} | {f['width_over_spread']:.2f} |")
    return lines


def width_table(result: dict) -> list[str]:
    lines = ["| Pool | Form | Real half width | No signal, own | Width over spread | No signal, H29's | Width over spread |", "|---|---|---:|---:|---:|---:|---:|"]
    for c in result["comparisons"]:
        if (c["first"], c["second"]) == (ROWS[FIRST], ROWS[BEHAVIOUR]):
            own, other = (c["counts"][PLAIN][sizes] for sizes in SIZES)
            lines.append(f"| {c['pool']} | {c['form']} | {c['half_width']:.4f} | {own['half_width']:.4f} | {own['width_over_spread']:.2f} | {other['half_width']:.4f} "
                         f"| {other['width_over_spread']:.2f} |")
    return lines


def lead_table(result: dict) -> list[str]:
    lines = ["| Pool | Rows | " + " | ".join(f"{form}: lead, share" for form in FORMS) + " |", "|---|---|" + "---|" * 4]
    cells = {(c["pool"], c["first"], c["second"], c["form"]): c for c in result["comparisons"]}
    for pool, first, second in dict.fromkeys(key[:3] for key in cells):
        if {first, second} & {ROWS[i] for i in (FIRST, SECOND, BEHAVIOUR, LOG)}:
            found = [cells.get((pool, first, second, form)) for form in FORMS]
            lines.append(f"| {pool} | {SHORT[first]} minus {SHORT[second]} | " + " | ".join(f"{shown(c['lead'], c['interval'])}, {c['matched_share']:.4f}" if c else "left out" for c in found) + " |")
    return lines


def other_rows_table(result: dict) -> list[str]:
    """For every pair of rows: how many of its cells start above 5% and how many end at or below it, no signal."""
    lines = ["| Rows | Cells | " + " | ".join(f"{form}: lowest to highest, starts above 5%" for form in FORMS) + " |", "|---|---:|" + "---|" * 4]
    pairs = dict.fromkeys((c["first"], c["second"]) for c in result["comparisons"])
    for first, second in pairs:
        by_form = [[c["counts"][PLAIN][sizes] for c in result["comparisons"] if (c["first"], c["second"], c["form"]) == (first, second, form) for sizes in SIZES] for form in FORMS]
        lines.append(f"| {SHORT[first]} against {SHORT[second]} | {len(by_form[0])} | " + " | ".join(
            f"{min(f['either'] for f in found)} to {max(f['either'] for f in found)}, {sum(f['interval'][0] > LINE for f in found)}" if found else "left out" for found in by_form) + " |")
    return lines


def old_table(result: dict) -> list[str]:
    lines = ["| Pool | Count | Sizes | Known, of 200 | New, of 1,000 | p |", "|---|---|---|---:|---:|---:|"]
    return lines + [f"| {c['pool']} | {c['count']} | {c['sizes']} | {c['old_of_200']} | {c['new']} | {c['p']:.3f} |" for c in result["known_counts"]]


def tables(_: Path) -> None:
    result = json.loads((HERE / "results.json").read_text())
    parts = [word_table(result), *(count_table(result, ROWS[FIRST], ROWS[BEHAVIOUR], count) for count in COUNTS), planted_table(result), width_table(result),
             count_table(result, ROWS[SECOND], ROWS[BEHAVIOUR], PLAIN), count_table(result, ROWS[FIRST], ROWS[LOG], PLAIN), count_table(result, ROWS[BEHAVIOUR], ROWS[LOG], PLAIN),
             other_rows_table(result), lead_table(result), old_table(result)]
    print("\n\n".join("\n".join(part) for part in parts))


PARTS = {"lists": make_lists, "check": check, "dose": dose, "counts": counts, "plant": plant_blocks, "shares": shares}
ENDS = {"write": write, "tables": tables}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--temp", type=Path, required=True)
    parser.add_argument("part", choices=[*PARTS, *ENDS])
    parser.add_argument("pool", nargs="?", choices=list(POOLS))
    args = parser.parse_args(argv)
    if args.temp.resolve().is_relative_to(REPO):
        raise Stop("the temporary folder has to lie outside the repository")
    if args.part in ENDS:
        return ENDS[args.part](args.temp)
    if args.part in ("dose", "plant") and args.pool not in WORD_POOLS:
        raise Stop("leads are planted on P5, P3 and P2 only")
    if finished(args.temp / f"{args.part}-{args.pool}.json"):
        return print(f"{args.part} {args.pool}: done before")
    PARTS[args.part](args.temp, args.pool)
    print(f"{args.part} {args.pool}: done", flush=True)


if __name__ == "__main__":
    main()
