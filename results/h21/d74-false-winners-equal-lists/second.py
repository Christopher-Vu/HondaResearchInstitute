"""D74, second program by a second writer: list forms, shuffles, scorer, counter, doses and matched shares again, from the plan alone.

Plan: docs/research/experiments/d74-false-winners-equal-lists/protocol.md with both dated notes. This file was written and committed before its
writer opened run.py, the test file, results.json or report.md. (The six word counts were in the text of the task, so the writer had seen them.)
Scorer, pair draws, cuts, shuffles and planting are written here. Imported: D72's second program for the features and the word weights,
rehearsal-check for the old streams of the gate, and score_views.py only as something to compare with.

Note, 2026-12-29 at 07:42 PST, after run.py was read. No count, dose, list or share changed since that first commit (e0f56a84). Added: `compare`.
Repaired: the first version also gave a word to the printed lists (`does not`) and to one Ward tree (`repairs the no-signal count`). The plan gives
these two forms no word, so they get none now. The six cells now go P5, P3, P2, each with own sizes and then H29's.

    export PYTHONPATH=src OMP_NUM_THREADS=1; D74B="/opt/miniconda3/bin/python results/h21/d74-false-winners-equal-lists/second.py --temp TEMP"
    $D74B lists; $D74B gate; $D74B dose
    $D74B count --streams plan --workers 2 --worker 0     # and --worker 1 side by side; then --streams own
    $D74B shares; $D74B write
    $D74B compare --first TEMP_OF_RUN_PY     # written after run.py was read: both programs side by side

`plan` are the plan's streams [74, ...] with pair draws from stream 0. `own` are [7474, ...] with pair draws from stream 1. TEMP is outside the
repository and private. A block of 100 tries whose file exists is skipped. No failure type, drive, group name or description is printed or written.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import pickle
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
import scipy
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import binomtest, fisher_exact

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d72 = load_module("d74b_d72_second", REPO / "results/h21/d72-one-grouping-rule/second.py")
F2D, H21B, H27 = REPO / "results/savio/f2d-h27", REPO / "results/h21/h21b", REPO / "results/h27"
d72.POOLS |= {"H27": {"res": H27, "axes": H27 / "axes", "parts": ("pooled",)},
              "Dev": {"res": H21B, "axes": H21B / "axes", "parts": (REPO / "results/savio/f2d-h21b/pooled",)}}

NUMBER = {"Dev": 0, "H27": 1, "P3": 2, "P2": 3, "P5": 4}
LAYOUT = {"P5": (963, 315, 7, 40), "P3": (589, 188, 5, 27), "P2": (374, 127, 5, 33), "H27": (393, 126, 7, 37), "Dev": (593, 174, 6, 32)}
WORD_POOLS = ("P5", "P3", "P2")
ROWS = ("caption", "caption_round2", "B3_behaviour", "B3_infraction", "query-mean", "img-mean-allseq", "m23", "m40")
CAPTIONS, BEHAVIOUR, LOG = (0, 1), 2, 3
STEMS = {2: "b3_behaviour", 3: "b3_infraction", 4: "query-mean", 5: "img-mean-allseq", 6: "m23", 7: "m40"}
TREE_ROWS = {2: "B3-behaviour", 4: "query-mean", 5: "img-mean-allseq", 6: "m23", 7: "m40"}
SOURCES = {"m23 window": "m15-source", "m23 whole": "route-L8", "m40 window": "m39-source", "m40 whole": "route-L20"}
PRINTED, SEPARATE, NESTED, ONE_TREE = FORMS = ("printed", "separate", "nested", "one Ward tree")
OWN, H29 = SIZES = ("own", "H29's")
H29_SPLIT = (3, 3, 3, 3, 4)
COUNTS = ("no signal", "one shuffle", "pairs kept", "shuffled types")
SETTINGS = ("one knows +0.05", "one knows +0.10", "both know equally", "both know +0.05", "both know +0.10")
BOTH_KNOW = {OWN: 0.07, H29: 0.02}
NUMBERS_FROM = "second.py at e0f56a84, committed before run.py was opened; what later commits change stands in the dated note at its head"
TEN, DRAWS, TRIES, BLOCK, DOSE_TRIES, DEALS, TOL = 10, 2000, 1000, 100, 200, 10_000, 1e-12
STREAMS = {"plan": (74, 0), "own": (7474, 1)}
DOSE_STREAM, TEST_STREAM = 7480, 7400
REPAIRS, DOES_NOT, CANNOT = "repairs the no-signal count", "does not", "cannot tell"
SEES, MISSES, AT_LINE = "sees a lead of 0.05", "misses a lead of 0.05", "at the line"


# ---------------------------------------------------------------- a pool

class Pool:
    """Failing drives in sorted order of their ids, their pairs and types, and how often every pair is drawn."""

    def __init__(self, key: str, draw_stream: int = 0):
        spec = d72.POOLS[key]
        failed = {r["id"]: not r["success"] for r in map(json.loads, (spec["res"] / "routes.jsonl").read_text().splitlines()) if "success" in r}
        drives = [m for m in json.loads((spec["res"] / "manifest.json").read_text()) if m["id"] in failed]
        named = set(json.loads((H21B / "report-m23.json").read_text())["gaps"]) if key == "Dev" else set()
        self.types = sorted((set(d72.Pool.admitted(drives, failed)) | named) - {"F2D_Wall"})
        pair_of = {m["id"]: d72.re.sub(r"-s\d+$", "", m["pair"]) for m in drives}
        self.all_pairs = sorted(set(pair_of.values()))
        fallen = sorted((m for m in drives if failed[m["id"]]), key=lambda m: m["id"])
        self.key, self.n_drives, self.ids = key, len(drives), [m["id"] for m in fallen]
        self.at = {drive: i for i, drive in enumerate(self.ids)}
        names = [pair_of[drive] for drive in self.ids]
        self.pairs = sorted(set(names))                                     # pairs with a failing drive
        self.pair = np.array([self.pairs.index(name) for name in names])
        self.with_object = np.array([m["role"] == "pilot_slice" for m in fallen])
        self.real_type = np.array([self.type_of(m) for m in fallen])
        self.weights = pair_draws(len(self.all_pairs), draw_stream)[:, [self.all_pairs.index(name) for name in self.pairs]]
        self.by_pair = np.eye(len(self.pairs))[self.pair]
        self.behind = sorted({self.pairs[p] for p in self.pair[self.real_type >= 0]})
        self.pairs_per_type = [len(set(self.pair[self.real_type == t])) for t in range(len(self.types))]

    def type_of(self, drive: dict) -> int:
        mine = [self.types.index(gap) for gap in drive["practice_gaps"] if gap in self.types] if drive["role"] == "pilot_slice" else []
        assert len(mine) < 2
        return mine[0] if mine else -1

    def dealt(self, sizes: tuple | list, rng) -> np.ndarray:
        """The pairs behind the types are shuffled and dealt to made-up types: a type for every failing drive, -1 for none."""
        cards = [self.pairs.index(name) for name in rng.permutation(self.behind)]
        type_of_pair = np.full(len(self.pairs), -1)
        type_of_pair[cards[:sum(sizes)]] = np.repeat(np.arange(len(sizes)), sizes)
        return np.where(self.with_object, type_of_pair[self.pair], -1)

    def seats(self, groups: list) -> np.ndarray:
        """The first ten different groups as rows over the failing drives, filled up with empty rows."""
        kept = list(dict.fromkeys(frozenset(g) for g in groups))[:TEN]
        out = np.zeros((TEN, len(self.ids)), bool)
        for row, group in zip(out, kept):
            row[[self.at[drive] for drive in group]] = True
        return out


def pair_draws(n: int, stream: int) -> np.ndarray:
    """The pool as it is, then 2,000 draws of n pairs with replacement: how often each pair is in."""
    picks = np.random.default_rng(stream).integers(0, n, size=(DRAWS, n))
    drawn = np.zeros((DRAWS, n))
    np.add.at(drawn, (np.arange(DRAWS)[:, None], picks), 1)
    return np.vstack([np.ones(n), drawn])


def filled(seats: np.ndarray, holder: np.ndarray) -> np.ndarray:
    """Groups of seats as groups of drives. Seat i holds drive holder[i]."""
    out = np.zeros_like(seats)
    out[:, holder] = seats
    return out


def ladder(match: np.ndarray, axis: int) -> np.ndarray:
    """The best match so far at each of the ten places, averaged over the places."""
    return np.maximum.accumulate(match, axis=axis).mean(axis=axis)


def drawn_scores(pool: Pool, lists: np.ndarray, kind: np.ndarray, n_types: int) -> np.ndarray:
    """(lists, 1 + draws). `lists` is (lists, ten, drives), `kind` the type of every drive."""
    draws, out = pool.weights.T, np.empty((len(lists), len(pool.weights)))
    members = [np.flatnonzero(kind == t) for t in range(n_types)]
    for at in range(0, len(lists), 8):
        some = lists[at:at + 8].astype(float)
        flat = some.reshape(-1, some.shape[2])
        size, total = (flat @ pool.by_pair) @ draws, 0.0
        for mine in members:
            holds = pool.by_pair[mine]
            pairs = np.flatnonzero(holds.any(axis=0))
            holds, drawn = holds[:, pairs], draws[pairs]
            both = (flat[:, mine] @ holds) @ drawn
            union = size + holds.sum(axis=0) @ drawn - both
            match = np.divide(both, union, out=np.zeros_like(both), where=union > 0)
            total = total + ladder(match.reshape(len(some), TEN, -1), 1)
        out[at:at + 8] = total / n_types
    return out


def point_scores(lists: np.ndarray, kinds: np.ndarray, n_types: int) -> np.ndarray:
    """Scores without draws. `lists` is (n, ten, drives) and `kinds` (n, drives): each list has its own types."""
    held = (kinds[:, :, None] == np.arange(n_types)).astype(float)
    both = lists.astype(float) @ held
    union = lists.sum(axis=2)[:, :, None] + held.sum(axis=1)[:, None, :] - both
    return ladder(np.divide(both, union, out=np.zeros_like(both), where=union > 0), 1).mean(axis=1)


# ---------------------------------------------------------------- the four list forms

def cut(tree: np.ndarray, ids: list, k: int) -> list[list[str]]:
    """One cut into k groups, largest first, equal sizes by fcluster's number."""
    number = fcluster(tree, t=k, criterion="maxclust")
    groups = [sorted(ids[i] for i in np.flatnonzero(number == c)) for c in range(1, number.max() + 1)]
    return sorted((g for g in groups if g), key=lambda g: -len(g))


def many_cuts(tree: np.ndarray, ids: list) -> list[list[str]]:
    """Cuts into 2, 3 and 5, then one deeper each time, until ten different groups stand."""
    found: list = []
    for k in (2, 3, 5, *range(6, len(ids) + 1)):
        if k > 5 and len(found) >= TEN:
            break
        found += [g for g in cut(tree, ids, k) if g not in found]
    return found[:TEN]


def ward(points: np.ndarray) -> np.ndarray:
    return linkage(points, method="ward")


def largest_kind_only(kinds: list[tuple[str, list]]) -> list[list[str]]:
    home: dict = {}
    for name, drives in sorted(kinds, key=lambda cell: (-len(cell[1]), cell[0])):
        for drive in drives:
            home.setdefault(drive, name)
    left = {name: sorted(d for d, at in home.items() if at == name) for name in set(home.values())}
    return [drives for _, drives in sorted(left.items(), key=lambda cell: (-len(cell[1]), cell[0]))]


def nested_run(run: list, drives: list, weights: np.ndarray) -> list[list[str]]:
    """Each drive gets the mean word weights of its caption group, then one tree with many cuts. Drives that the run left out stay out."""
    group_of = {drive: g for g, group in enumerate(run) for drive in group}
    placed = [i for i, drive in enumerate(drives) if drive in group_of]
    middle = [weights[[i for i in placed if group_of[drives[i]] == g]].mean(axis=0) for g in range(len(run))]
    return many_cuts(ward(np.array([middle[group_of[drives[i]]] for i in placed])), [drives[i] for i in placed])


def caption_forms(key: str) -> dict:
    out: dict = {form: {} for form in FORMS}
    for row, which in zip(CAPTIONS, d72.SETS):
        runs = d72.stored_runs(d72.caption_paths(key)[which])
        drives, weights = d72.described(key, which)
        weights = weights.toarray()
        out[PRINTED][row] = out[SEPARATE][row] = runs
        out[NESTED][row] = [nested_run(run, drives, weights) for run in runs]
        out[ONE_TREE][row] = [cut(ward(weights), drives, TEN)]
    return out


def log_forms(path: Path, ids: list) -> dict:
    kinds = sorted((axis["name"], axis["rollouts"]) for axis in json.loads(path.read_text())["axes"])
    table = np.array([[1.0 if drive in drives else 0.0 for drives in (set(d) for _, d in kinds)] for drive in ids])
    tree = ward(table)
    return {SEPARATE: [largest_kind_only(kinds)], NESTED: [many_cuts(tree, ids)], ONE_TREE: [cut(tree, ids, TEN)]}


def build(key: str) -> dict:
    """form -> row -> its runs. A rebuilt tree row in the separate form holds one list for each number of groups."""
    features, ids, _ = d72.features(key)
    axes = d72.POOLS[key]["axes"]
    forms = caption_forms(key) if key in WORD_POOLS else {form: {} for form in FORMS}
    counts = {TEN} | {len(run) for runs in forms[PRINTED].values() for run in runs}
    rows = [row for row in STEMS if (axes / f"{STEMS[row]}.json").exists()]
    for row in rows:
        forms[PRINTED][row] = d72.stored_runs(axes / f"{STEMS[row]}.json")
    for form, runs in log_forms(axes / "b3_infraction.json", ids).items():
        forms[form][LOG] = runs
    comes_back = {}
    for row in (r for r in rows if r != LOG):
        tree = ward(features[TREE_ROWS[row]])
        forms[SEPARATE][row] = {k: cut(tree, ids, k) for k in sorted(counts)}
        forms[NESTED][row] = [many_cuts(tree, ids)]
        forms[ONE_TREE][row] = [cut(tree, ids, TEN)]
    for name, stem in SOURCES.items():
        comes_back[stem] = same_places(many_cuts(ward(features[name]), ids), axes / f"{stem}.json")
    for row in (r for r in rows if r in (2, 4, 5)):
        comes_back[STEMS[row]] = same_places(forms[NESTED][row][0], axes / f"{STEMS[row]}.json")
        forms[NESTED][row] = forms[PRINTED][row]
    return {"forms": forms, "places that come back": comes_back, "drives": ids}


def same_places(made: list, path: Path) -> int:
    (stored,) = d72.stored_runs(path)
    return sum(set(a) == set(b) for a, b in zip(made, stored, strict=True))


def list_hash(groups: list) -> str:
    return hashlib.sha256(json.dumps([sorted(g) for g in groups]).encode()).hexdigest()


def runs_of(forms: dict, form: str, row: int, partner: int) -> list:
    """The runs of `row` in this form when it stands against `partner`."""
    found = forms[form][row]
    if isinstance(found, dict):
        return [found[len(run)] for run in forms[PRINTED][partner]] if partner in CAPTIONS else [found[TEN]]
    return found


def row_pairs(forms: dict) -> list[tuple[int, int]]:
    return [pair for pair in combinations(sorted(forms[PRINTED]), 2) if pair != CAPTIONS]


# ---------------------------------------------------------------- shuffles

def loose_orders(pool: Pool, root: int, attempt: int, row: int) -> list[np.ndarray]:
    """One order of the drives for each caption run, one for any other row."""
    rng = np.random.default_rng([root, NUMBER[pool.key], 0, attempt, row])
    return [rng.permutation(len(pool.ids)) for _ in range(6 if row in CAPTIONS else 1)]


@lru_cache(None)
def pair_classes(pool: Pool) -> list[list[tuple[np.ndarray, np.ndarray]]]:
    """Failing pairs with equally many failing drives with the object and without: for each pair the two sorted sets of its places."""
    classes: dict = {}
    for p in range(len(pool.pairs)):
        mine = pool.pair == p
        sides = np.flatnonzero(mine & pool.with_object), np.flatnonzero(mine & ~pool.with_object)
        classes.setdefault((len(sides[0]), len(sides[1])), []).append(sides)
    return [classes[size] for size in sorted(classes)]


def whole_pairs_order(pool: Pool, root: int, attempt: int, row: int) -> np.ndarray:
    rng, holder = np.random.default_rng([root, NUMBER[pool.key], 3, attempt, row]), np.arange(len(pool.ids))
    for members in pair_classes(pool):
        for mine, to in zip(members, rng.permutation(len(members))):
            for drives, places in zip(mine, members[to]):
                holder[places] = drives
    return holder


def types_of(pool: Pool, root: int, attempt: int) -> dict:
    """Real types, a deal with the real sizes and a deal with H29's sizes: (type of every drive, number of types)."""
    deal = lambda sort, sizes: (pool.dealt(sizes, np.random.default_rng([root, NUMBER[pool.key], sort, attempt, 0])), len(sizes))
    return {"real": (pool.real_type, len(pool.types)), "dealt": deal(1, pool.pairs_per_type), H29: deal(2, H29_SPLIT)}


# ---------------------------------------------------------------- plain counts

class Catalogue:
    """Every different (row, order, list) of a pool once, and where each side of each comparison finds its runs."""

    def __init__(self, pool: Pool, forms: dict):
        self.pairs, self.items, self.seats, self.where = row_pairs(forms), {}, [], {}
        for form in FORMS:
            for a, b in self.pairs:
                for row, partner in ((a, b), (b, a)):
                    runs = [pool.seats(run) for run in runs_of(forms, form, row, partner)]
                    for shared in (False, True):
                        own_order = row in CAPTIONS and not shared
                        self.where[form, row, partner, shared] = tuple(self.item(row, j if own_order else 0, run) for j, run in enumerate(runs))

    def item(self, row: int, order: int, seats: np.ndarray) -> int:
        name = row, order, seats.tobytes()
        if name not in self.items:
            self.items[name] = len(self.seats)
            self.seats.append((row, order, seats))
        return self.items[name]

    def used(self, shared: bool) -> list[int]:
        return sorted({i for (*_, s), runs in self.where.items() if s == shared for i in runs})

    def leads(self, scores: dict, shared: bool) -> np.ndarray:
        """(forms, pairs, 1 + draws)."""
        median = lru_cache(None)(lambda runs: np.median([scores[i] for i in runs], axis=0) if len(runs) > 1 else scores[runs[0]])
        return np.array([[median(self.where[form, a, b, shared]) - median(self.where[form, b, a, shared]) for a, b in self.pairs] for form in FORMS])


def read_interval(leads: np.ndarray) -> np.ndarray:
    """The lead and both ends of its interval, on a last axis of three."""
    low, high = np.percentile(leads[..., 1:], [2.5, 97.5], axis=-1)
    return np.stack([leads[..., 0], low, high], axis=-1)


def one_try(pool: Pool, book: Catalogue, holders: dict, kinds: dict) -> np.ndarray:
    """(counts, sizes, forms, pairs, 3). holders: sort of shuffle -> row -> orders. A count that does not exist is nan."""
    out = np.full((len(COUNTS), 2, len(FORMS), len(book.pairs), 3), np.nan)
    plan = (("loose", {(0, 0): "real", (0, 1): H29}, False), ("loose", {(1, 0): "real", (1, 1): H29}, True),
            ("whole pairs", {(2, 0): "dealt", (2, 1): H29}, True), ("none", {(3, 0): "dealt", (3, 1): H29}, True))
    for sort, cells, shared in plan:
        items = book.used(shared)
        lists = np.array([filled(book.seats[i][2], holders[sort][book.seats[i][0]][book.seats[i][1]]) for i in items])
        for cell, which in cells.items():
            out[cell] = read_interval(book.leads(dict(zip(items, drawn_scores(pool, lists, *kinds[which]))), shared))
    out[1, :, FORMS.index(ONE_TREE)] = np.nan
    out[1][:, :, [a not in CAPTIONS for a, _ in book.pairs]] = np.nan
    return out


def holders_of(pool: Pool, root: int, attempt: int, rows: list) -> dict:
    still = np.arange(len(pool.ids))
    return {"loose": {row: loose_orders(pool, root, attempt, row) for row in rows},
            "whole pairs": {row: [whole_pairs_order(pool, root, attempt, row)] for row in rows}, "none": {row: [still] for row in rows}}


# ---------------------------------------------------------------- planted leads

def targets(seats: np.ndarray, type_sizes: np.ndarray) -> list[int]:
    """The group that each type aims at. Large types choose first."""
    free, group_sizes, chosen = [g for g in range(TEN) if seats[g].any()], seats.sum(axis=1), [0] * len(type_sizes)
    for t in sorted(range(len(type_sizes)), key=lambda t: (-type_sizes[t], t)):
        small_over_large = {g: Fraction(int(min(group_sizes[g], type_sizes[t])), int(max(group_sizes[g], type_sizes[t]))) for g in free}
        chosen[t] = max(free, key=lambda g: ((TEN - g) * small_over_large[g], -g))
        free.remove(chosen[t])
    return chosen


def planted(seats: np.ndarray, holder: np.ndarray, kind: np.ndarray, aims: list[int], known: np.ndarray, first: np.ndarray, then: np.ndarray) -> np.ndarray:
    """Who sits where after the known drives have changed seats into the target of their type."""
    holder, group_sizes = holder.copy(), seats.sum(axis=1)
    seat, done = np.argsort(holder), []
    for t in sorted(range(len(aims)), key=lambda t: (group_sizes[aims[t]], aims[t])):
        done.append(t)
        inside, sits = seats[aims[t]], kind[holder]
        at_home = np.any([(sits == s) & seats[aims[s]] for s in done], axis=0)
        movers = first[(kind[first] == t) & known[first] & ~inside[seat[first]]]
        places = then[inside[then] & ~at_home[then]]
        n = min(len(movers), len(places))
        movers, places = movers[:n], places[:n]
        leaving, old = holder[places], seat[movers]
        holder[places], holder[old] = movers, leaving
        seat[movers], seat[leaving] = places, old
    return holder


class Planter:
    """Captions of the first set against behaviour in one form: the runs of both rows and what a try draws for them."""

    def __init__(self, pool: Pool, forms: dict, form: str):
        self.pool = pool
        self.runs = {0: [pool.seats(run) for run in runs_of(forms, form, 0, BEHAVIOUR)], BEHAVIOUR: [pool.seats(run) for run in runs_of(forms, form, BEHAVIOUR, 0)]}
        self.aims = lru_cache(None)(lambda row, j, sizes: targets(self.runs[row][j], np.array(sizes)))

    def draws(self, root: int, attempt: int, row: int) -> tuple:
        rng, n = np.random.default_rng([root, NUMBER[self.pool.key], 4, attempt, row]), len(self.pool.ids)
        return rng.random(len(self.pool.pairs)), rng.permutation(n), rng.permutation(n)

    def lists(self, row: int, orders: list, draws: tuple, kind: np.ndarray, n_types: int, dose: float) -> np.ndarray:
        """The row's runs with this share of pairs known. Dose 0 gives the no-signal lists."""
        (u, first, then), sizes = draws, tuple(np.bincount(kind[kind >= 0], minlength=n_types).tolist())
        known, out = (u < dose)[self.pool.pair], []
        for j, seats in enumerate(self.runs[row]):
            holder = orders[j if row in CAPTIONS else 0]
            out.append(filled(seats, planted(seats, holder, kind, self.aims(row, j, sizes), known, first, then) if dose else holder))
        return np.array(out)


def goals(base: float, sizes: str) -> dict:
    """setting -> (behaviour's goal or None for no signal, captions' goal)."""
    both = base + BOTH_KNOW[sizes]
    return dict(zip(SETTINGS, ((None, base + 0.05), (None, base + 0.10), (both, both), (both, both + 0.05), (both, both + 0.10))))


def smallest_dose(mean_score, goal: float) -> int | None:
    """In hundredths. None if knowing every pair is not enough."""
    if mean_score(100) < goal:
        return None
    low, high = 0, 100
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if mean_score(middle) >= goal else (middle, high)
    return high


def doses_for(pool: Pool, forms: dict, form: str, sizes: str) -> dict:
    plan, tries = Planter(pool, forms, form), []
    for attempt in range(DOSE_TRIES):
        kinds = types_of(pool, DOSE_STREAM, attempt)["real" if sizes == OWN else H29]
        tries.append({row: (loose_orders(pool, DOSE_STREAM, attempt, row), plan.draws(DOSE_STREAM, attempt, row), *kinds) for row in (0, BEHAVIOUR)})

    @lru_cache(None)
    def mean_score(row: int, hundredths: int) -> float:
        n_types, runs = tries[0][row][3], len(plan.runs[row])
        lists = np.concatenate([plan.lists(row, *t[row], hundredths / 100) for t in tries])
        kinds = np.repeat([t[row][2] for t in tries], runs, axis=0)
        return float(np.median(point_scores(lists, kinds, n_types).reshape(-1, runs), axis=1).mean())

    base, out = mean_score(BEHAVIOUR, 0), {}
    for setting, (rival, captions) in goals(base, sizes).items():
        out[setting] = {"behaviour": 0 if rival is None else smallest_dose(lambda d: mean_score(BEHAVIOUR, d), rival),
                        "captions": smallest_dose(lambda d: mean_score(0, d), captions)}
    return out


def planted_try(pool: Pool, planters: dict, doses: dict, root: int, attempt: int) -> np.ndarray:
    """(sizes, forms, settings, 3)."""
    out, kinds = np.full((2, len(FORMS), len(SETTINGS), 3), np.nan), types_of(pool, root, attempt)
    orders = {row: loose_orders(pool, root, attempt, row) for row in (0, BEHAVIOUR)}
    for f, form in enumerate(FORMS):
        plan = planters[form]
        draws = {row: plan.draws(root, attempt, row) for row in orders}
        for s, sizes in enumerate(SIZES):
            kind, asked, blocks = kinds["real" if sizes == OWN else H29], doses[sizes][form], {}
            wanted = sorted({(row, asked[setting][name]) for setting in SETTINGS for row, name in ((0, "captions"), (BEHAVIOUR, "behaviour"))
                             if None not in asked[setting].values()})
            lists = [plan.lists(row, orders[row], draws[row], *kind, dose / 100) for row, dose in wanted]
            if not wanted:
                continue
            scores, at = drawn_scores(pool, np.concatenate(lists), *kind), 0
            for name, block in zip(wanted, lists):
                blocks[name] = np.median(scores[at:at + len(block)], axis=0)
                at += len(block)
            for i, setting in enumerate(SETTINGS):
                if None not in asked[setting].values():
                    out[s, f, i] = read_interval(blocks[0, asked[setting]["captions"]] - blocks[BEHAVIOUR, asked[setting]["behaviour"]])
    return out


# ---------------------------------------------------------------- real leads and matched deals

def matched_deals(pool: Pool) -> np.ndarray:
    """(deals, failing pairs): types change places only between pairs with equally many failing drives with the object."""
    in_play = np.unique(pool.pair[pool.with_object])
    owner = np.array([pool.real_type[(pool.pair == p) & pool.with_object].max() for p in in_play])
    load = np.array([np.sum((pool.pair == p) & pool.with_object) for p in in_play])
    rng, dealt = np.random.default_rng([63, NUMBER[pool.key], 1]), np.tile(owner, (DEALS, 1))
    for n in np.unique(load[owner >= 0]):
        cards = np.flatnonzero((load == n) & (owner >= 0))
        dealt[:, cards] = rng.permuted(dealt[:, cards], axis=1)
    out = np.full((DEALS, len(pool.pairs)), -1)
    out[:, in_play] = dealt
    return out


def dealt_scores(pool: Pool, seats: np.ndarray, owners: np.ndarray) -> np.ndarray:
    """One list in every deal."""
    in_play, out = pool.by_pair * pool.with_object[:, None], []
    inside, load = seats.astype(float) @ in_play, in_play.sum(axis=0)
    for some in np.array_split(owners, 20):
        held = (some[:, :, None] == np.arange(len(pool.types))).astype(float)
        both = np.einsum("gp,dpt->dgt", inside, held, optimize=True)
        union = seats.sum(axis=1)[None, :, None] + np.einsum("p,dpt->dt", load, held)[:, None, :] - both
        out.append(ladder(np.divide(both, union, out=np.zeros_like(both), where=union > 0), 1).mean(axis=1))
    return np.concatenate(out)


def real_leads(pool: Pool, forms: dict) -> list[dict]:
    book, owners = Catalogue(pool, forms), matched_deals(pool)
    items = book.used(True)
    lists = np.array([book.seats[i][2] for i in items])
    found = read_interval(book.leads(dict(zip(items, drawn_scores(pool, lists, pool.real_type, len(pool.types)))), True))
    in_deals = book.leads({i: dealt_scores(pool, book.seats[i][2], owners) for i in items}, True)
    out = []
    for f, form in enumerate(FORMS):
        for p, (a, b) in enumerate(book.pairs):
            lead, low, high = found[f, p].tolist()
            turn = -1 if lead < 0 else 1
            reach = int(np.sum(turn * in_deals[f, p] >= turn * lead - TOL))
            out.append({"pool": pool.key, "form": form, "row": ROWS[a], "rival": ROWS[b], "lead": lead, "low": low, "high": high,
                        "share": (reach + 1) / (DEALS + 1), "mean_in_deals": float(in_deals[f, p].mean())})
    return out


# ---------------------------------------------------------------- the gate

def list_faults(forms: dict, drives: set) -> list[str]:
    faults = []
    for form in (SEPARATE, ONE_TREE):
        for row, found in forms[form].items():
            for name, run in (found.items() if isinstance(found, dict) else enumerate(found)):
                every = [d for g in run for d in g]
                k = name if isinstance(found, dict) else TEN if form == ONE_TREE else None
                whole = set(every) == drives or (row in CAPTIONS and form == SEPARATE)
                if len(every) != len(set(every)) or not whole or (k and len(run) != k) or [len(g) for g in run] != sorted(map(len, run), reverse=True):
                    faults.append(f"{form} {ROWS[row]}")
    for row, runs in forms[NESTED].items():
        for run in runs:
            if len(run) != TEN or any(set(a) & set(b) and not (set(a) <= set(b) or set(b) <= set(a)) for a, b in combinations(run, 2)):
                faults.append(f"{NESTED} {ROWS[row]}")
    return faults


def old_counts(pool: Pool, forms: dict) -> dict:
    """The rehearsal check's lines 1 to 3 with its own old streams and helpers, scored and counted here."""
    sys.path.insert(0, str(REPO / "results/h29/rehearsal-check"))
    import made_up
    import real_pool
    model = real_pool.read.load_pool(d72.POOLS[pool.key]["res"] / "manifest.json", d72.POOLS[pool.key]["res"] / "routes.jsonl")
    captions, (rival,), found = forms[PRINTED][0], forms[PRINTED][BEHAVIOUR], [[], [], []]
    for attempt in range(200):
        rng = np.random.default_rng([3, attempt])
        by_chance = [made_up.fill([len(g) for g in run], rng.permutation(pool.ids)) for run in captions]
        for _ in model.ids:
            rng.random()
        moved = made_up.shuffled(rival, rng)
        for line, runs, other, sizes in ((0, by_chance, moved, None), (1, captions, rival, pool.pairs_per_type), (2, captions, rival, H29_SPLIT)):
            kind, n = (pool.real_type, len(pool.types)) if sizes is None else (pool.dealt(sizes, rng), len(sizes))
            scores = drawn_scores(pool, np.array([pool.seats(run) for run in [*runs, other]]), kind, n)
            found[line].append(read_interval(np.median(scores[:-1], axis=0) - scores[-1]))
    return {f"line {i + 1}": {"captions": int(np.sum(x[:, 1] > TOL)), "behaviour": int(np.sum(x[:, 2] < -TOL)), "mean": round(float(x[:, 0].mean()), 4),
                             "highest": round(float(x[:, 0].max()), 4)} for i, x in enumerate(map(np.array, found))}


def scorer_gap(pool: Pool, forms: dict) -> float:
    """This scorer against score_views.py on the real lists and on five shuffles."""
    views = load_module("d74b_views", REPO / "results/h21/rescore-final/score_views.py")
    spec, name = d72.POOLS[pool.key], pool.key
    model = views.load_model(name, spec["res"] / "manifest.json", spec["res"] / "routes.jsonl", None)
    weights, book, gap = views.build_pool({name: model}, DRAWS, 0).weights[name], Catalogue(pool, forms), 0.0
    for attempt in range(-1, 5):
        orders = [np.arange(len(pool.ids))] * 8 if attempt < 0 else [loose_orders(pool, TEST_STREAM, attempt, row)[0] for row in range(8)]
        lists = np.array([filled(book.seats[i][2], orders[book.seats[i][0]]) for i in book.used(True)])
        mine = drawn_scores(pool, lists, pool.real_type, len(pool.types))
        for scores, groups in zip(mine, lists):
            named = [[pool.ids[i] for i in np.flatnonzero(g)] for g in groups if g.any()]
            gap = max(gap, np.abs(views.model_row_scores(model, weights, [named], pool.types)["rank_averaged"]["score"] - scores).max())
    return float(gap)


def stored_gap(pool: Pool, forms: dict) -> dict:
    """Printed leads and matched shares against D62's and D63's files, for the rows and rivals that those files have."""
    keys = {"P5": "s27_31", "P3": "s27_29", "P2": "s30_31", "H27": "s27_28", "Dev": "h21b"}
    d62, d63 = (json.loads((REPO / f"results/h21/{name}/results.json").read_text())["pools"][keys[pool.key]]["cells"]
                for name in ("d62-wasted-list-places", "d63-dealt-units-null"))
    mine = {(c["row"], c["rival"]): c for c in real_leads(pool, forms) if c["form"] == PRINTED}
    signed = lambda row, rival: (1, mine[row, rival]) if (row, rival) in mine else (-1, mine[rival, row])
    leads, shares = [], []
    for c in d62:
        if (c["units"], c["metric"]) == ("primary", "rank_averaged"):
            turn, found = signed(c["row"], c["rival"])
            ends = sorted((turn * found["low"], turn * found["high"]))
            leads += [turn * found["lead"] - c["leads"]["as stored"]["point"], *(a - b for a, b in zip(ends, c["leads"]["as stored"]["interval"]))]
    for c in d63:
        if c["metric"] == "rank_averaged":
            turn, found = signed(c["row"], c["rival"])
            shares.append(turn * found["mean_in_deals"] - c["lead"]["matched"]["dealt_mean"])
            if turn * found["lead"] >= 0 and turn == 1:
                shares.append(found["share"] - c["lead"]["matched"]["share"])
    return {"leads": [len(leads), max(map(abs, leads))], "shares and mean leads": [len(shares), max(map(abs, shares))]}


def nothing_moves(pool: Pool, forms: dict) -> bool:
    """Without a shuffle and with the real types every count gives the real lead, and equal lists name nobody."""
    book, still, real = Catalogue(pool, forms), np.arange(len(pool.ids)), (pool.real_type, len(pool.types))
    holders = {sort: {row: [still] * 6 for row in range(8)} for sort in ("loose", "whole pairs", "none")}
    found = one_try(pool, book, holders, {"real": real, "dealt": real, H29: real})
    return bool(np.nanmax(np.abs(found - found[3:, :1])) <= TOL)


def planting_holds(pool: Pool, forms: dict) -> bool:
    good = True
    for form in FORMS:
        plan = Planter(pool, forms, form)
        for attempt in range(20):
            kind, n_types = types_of(pool, TEST_STREAM, attempt)[("real", H29)[attempt % 2]]
            for row in (0, BEHAVIOUR):
                u, first, then = plan.draws(TEST_STREAM, attempt, row)
                holder, seats = loose_orders(pool, TEST_STREAM, attempt, row)[0], plan.runs[row][0]
                aims = plan.aims(row, 0, tuple(np.bincount(kind[kind >= 0], minlength=n_types).tolist()))
                put = lambda dose: planted(seats, holder, kind, aims, (u < dose)[pool.pair], first, then)
                full = put(1.0)
                good &= np.array_equal(put(0.0), holder) and all(np.array_equal(np.sort(put(d)), np.arange(len(holder))) for d in (0.3, 1.0))
                sits, homes = kind[full], np.any([(kind[full] == t) & seats[aims[t]] for t in range(n_types)], axis=0)
                for t in range(n_types):
                    away = np.any((sits == t) & ~seats[aims[t]])
                    good &= not away or bool(homes[seats[aims[t]]].all())
    return bool(good)


def gate_of(pool: Pool, made: dict) -> dict:
    forms = made["forms"]
    layout = (pool.n_drives, len(pool.ids), len(pool.types), len(pool.behind))
    found = {"layout as in the plan": layout == LAYOUT[pool.key] and sum(pool.pairs_per_type) == len(pool.behind),
             "stored tree lists come back, places": made["places that come back"], "list faults": list_faults(forms, set(pool.ids)),
             "gap to score_views": scorer_gap(pool, forms), "gap to D62 and D63": stored_gap(pool, forms), "nothing moves by itself": nothing_moves(pool, forms)}
    if pool.key in WORD_POOLS:
        found |= {"planting holds": planting_holds(pool, forms), "old counts of 200": old_counts(pool, forms)}
    return found


# ---------------------------------------------------------------- words

def exact(count: int, tries: int = TRIES) -> tuple[float, float]:
    found = binomtest(int(count), tries).proportion_ci(0.95, method="exact")
    return float(found.low), float(found.high)


def word(counts: list[int]) -> str:
    ends = [exact(c) for c in counts]
    if any(low > 0.05 for low, _ in ends):
        return DOES_NOT
    return REPAIRS if all(high <= 0.05 for _, high in ends) else CANNOT


def label(finds: list[int | None]) -> str:
    ends = [(0.0, 0.0) if c is None else exact(c) for c in finds]
    if any(high < 0.8 for _, high in ends):
        return MISSES
    return SEES if all(low >= 0.8 for low, _ in ends) else AT_LINE


def summed(tries: np.ndarray) -> dict:
    """`tries` is (tries, 3): lead and both ends."""
    lead, low, high = tries.T
    first, second, half = int(np.sum(low > TOL)), int(np.sum(high < -TOL)), float((high - low).mean() / 2)
    return {"first": first, "second": second, "both": first + second, "interval": exact(first + second, len(tries)), "mean": float(lead.mean()),
            "highest": float(lead.max()), "half_width": half, "width_over_spread": half / (1.96 * float(np.std(lead)))}


# ---------------------------------------------------------------- parts

def load(temp: Path, name: str):
    return pickle.loads((temp / f"{name}.pkl").read_bytes())


def save(temp: Path, name: str, content) -> None:
    (temp / f"{name}.new").write_bytes(pickle.dumps(content))
    (temp / f"{name}.new").rename(temp / f"{name}.pkl")


def part_lists(temp: Path) -> None:
    save(temp, "lists", {key: build(key) for key in NUMBER})


def part_gate(temp: Path) -> None:
    found = {key: gate_of(Pool(key), made) for key, made in load(temp, "lists").items()}
    save(temp, "gate", found)
    print(json.dumps(found, indent=1))


def part_dose(temp: Path) -> None:
    lists = load(temp, "lists")
    save(temp, "dose", {key: {sizes: {form: doses_for(Pool(key), lists[key]["forms"], form, sizes) for form in FORMS} for sizes in SIZES} for key in WORD_POOLS})


def blocks(streams: str) -> list[tuple[str, str, int]]:
    jobs = [("plain", key, start) for key in ("P5", "P3", "P2", "H27", "Dev") for start in range(0, TRIES, BLOCK)]
    return jobs + [("planted", key, start) for key in WORD_POOLS for start in range(0, TRIES, BLOCK)]


def part_count(temp: Path, streams: str, worker: int, workers: int) -> None:
    lists, doses, (root, draw_stream) = load(temp, "lists"), load(temp, "dose"), STREAMS[streams]
    pools = lru_cache(None)(lambda key: Pool(key, draw_stream))
    book = lru_cache(None)(lambda key: Catalogue(pools(key), lists[key]["forms"]))
    planters = lru_cache(None)(lambda key: {form: Planter(pools(key), lists[key]["forms"], form) for form in FORMS})
    for n, (sort, key, start) in enumerate(blocks(streams)):
        name = f"{streams}-{sort}-{key}-{start}"
        if n % workers != worker or (temp / f"{name}.pkl").exists():
            continue
        pool, tries = pools(key), range(start, start + BLOCK)
        if sort == "plain":
            rows = sorted(lists[key]["forms"][PRINTED])
            found = [one_try(pool, book(key), holders_of(pool, root, t, rows), types_of(pool, root, t)) for t in tries]
        else:
            found = [planted_try(pool, planters(key), doses[key], root, t) for t in tries]
        save(temp, name, np.array(found))
        print(f"{name} done", flush=True)


def part_shares(temp: Path) -> None:
    save(temp, "shares", [c for key, made in load(temp, "lists").items() for c in real_leads(Pool(key), made["forms"])])


def joined(temp: Path, streams: str, sort: str, key: str) -> np.ndarray:
    return np.concatenate([load(temp, f"{streams}-{sort}-{key}-{start}") for start in range(0, TRIES, BLOCK)])


def plain_cells(tries: np.ndarray, pairs: list) -> dict:
    """(count, sizes, form, row, rival) -> totals."""
    return {(count, sizes, form, ROWS[a], ROWS[b]): summed(tries[:, c, s, f, p]) for c, count in enumerate(COUNTS) for s, sizes in enumerate(SIZES)
            for f, form in enumerate(FORMS) for p, (a, b) in enumerate(pairs) if not np.isnan(tries[0, c, s, f, p, 0])}


def planted_cells(tries: np.ndarray, plain: np.ndarray, at: int) -> dict:
    """(sizes, form, setting) -> totals with the yardstick. `at` is the place of captions against behaviour among the pairs."""
    out = {}
    for s, sizes in enumerate(SIZES):
        for f, form in enumerate(FORMS):
            none = {"one": plain[:, 0, s, f, at, 0], "both": tries[:, s, f, SETTINGS.index("both know equally"), 0]}
            for i, setting in enumerate(SETTINGS):
                mine = tries[:, s, f, i]
                if np.isnan(mine[0, 0]):
                    out[sizes, form, setting] = None
                    continue
                limit = np.percentile(none[setting.split()[0]], 97.5)
                out[sizes, form, setting] = summed(mine) | {"yardstick": int(np.sum(mine[:, 0] > limit))}
    return out


def read_streams(temp: Path, streams: str) -> dict:
    lists, plain, planted_ = load(temp, "lists"), {}, {}
    for key in NUMBER:
        pairs, tries = row_pairs(lists[key]["forms"]), joined(temp, streams, "plain", key)
        plain |= {(key, *name): cell for name, cell in plain_cells(tries, pairs).items()}
        if key in WORD_POOLS:
            planted_ |= {(key, *name): cell for name, cell in planted_cells(joined(temp, streams, "planted", key), tries, pairs.index((0, BEHAVIOUR))).items()}
    return {"plain": plain, "planted": planted_}


def words_of(found: dict) -> dict:
    """The six cells go P5, P3, P2, each with its own sizes and then H29's. The plan gives a word to the separate and the nested form only."""
    out = {}
    for form in FORMS:
        six = {row: [found["plain"][key, "no signal", sizes, form, row, "B3_behaviour"] for key in WORD_POOLS for sizes in SIZES] for row in ROWS[:2]}
        finds = [found["planted"][key, sizes, form, setting] for setting in ("one knows +0.05", "both know +0.05") for key in WORD_POOLS for sizes in SIZES]
        out[form] = {"six counts": [c["both"] for c in six["caption"]], "word": word([c["both"] for c in six["caption"]]),
                     "captions alone": [c["first"] for c in six["caption"]], "word, captions alone": word([c["first"] for c in six["caption"]]),
                     "second set": [c["both"] for c in six["caption_round2"]], "word, second set": word([c["both"] for c in six["caption_round2"]]),
                     "finds at +0.05": [c and c["first"] for c in finds], "label": label([c and c["first"] for c in finds])}
        if form not in (SEPARATE, NESTED):
            out[form] = {name: value for name, value in out[form].items() if not name.startswith("word")}
    return out


def listed(cells: dict) -> list:
    """Cells as short rows, for a small file."""
    return [[*name, *([None] if cell is None else [round(x, 6) if isinstance(x, float) else x for x in cell.values()])] for name, cell in cells.items()]


def part_write(temp: Path) -> None:
    found = {streams: read_streams(temp, streams) for streams in STREAMS}
    save(temp, "read", found)
    out = {"protocol": "docs/research/experiments/d74-false-winners-equal-lists/protocol.md", "label": "post hoc, descriptive; changes no locked word",
           "numbers_from": NUMBERS_FROM, "numpy": np.__version__, "scipy": scipy.__version__,
           "gate": load(temp, "gate"), "doses": load(temp, "dose"), "words": {streams: words_of(cells) for streams, cells in found.items()},
           "planted columns": ["pool", "sizes", "form", "setting", "captions named", "behaviour named", "both", "exact interval", "mean lead", "highest lead",
                               "half width", "width over spread", "yardstick"],
           "planted": {streams: listed(cells["planted"]) for streams, cells in found.items()},
           "plain columns": ["pool", "count", "sizes", "form", "row", "rival", "row named", "rival named", "both", "exact interval", "mean lead", "highest lead",
                             "half width", "width over spread"],
           "plain": {"own": listed(found["own"]["plain"])}}
    write_result(out)
    print(json.dumps(out["words"], indent=1))


def write_result(content: dict) -> None:
    lines = [f"{json.dumps(name)}:{json.dumps(value, separators=(',', ':'))}" for name, value in content.items()]
    (HERE / "second.json").write_text("{" + ",\n".join(lines).replace('],["', '],\n["') + "}\n")


# ---------------------------------------------------------------- written after run.py was read: the two programs side by side

FIRST_COUNTS = {"no signal": "no signal", "one shuffle": "no signal, one shuffle for six runs", "pairs kept": "no signal, pairs kept", "shuffled types": "shuffled types"}
FIRST_FORMS = {"as printed": PRINTED, "separate": SEPARATE, "nested": NESTED, "one Ward tree": ONE_TREE}
FIRST_SETTINGS = {name: name.replace("knows ", "knows, ").replace("know +", "know, +") for name in SETTINGS}


def same_lists(first: Path, lists: dict) -> dict:
    found = {}
    for key, made in lists.items():
        theirs, same = json.loads((first / f"hashes-{key}.json").read_text())["lists"], 0
        for name, sha in theirs.items():
            row, form, rival, run = name.split(" | ")
            partner = ROWS.index(rival) if rival in ROWS else BEHAVIOUR
            same += list_hash(runs_of(made["forms"], FIRST_FORMS[form], ROWS.index(row), partner)[int(run)]) == sha
        found[key] = [same, len(theirs)]
    return found


def their_blocks(first: Path, sort: str, key: str, name: str) -> np.ndarray:
    parts = []
    for path in sorted(first.glob(f"{sort}-{key}-*.npz")):
        with np.load(path) as found:
            parts.append(found[name])
    return np.concatenate(parts)


def names_a_row(tries: np.ndarray) -> np.ndarray:
    return np.where(tries[..., 1] > TOL, 1, np.where(tries[..., 2] < -TOL, -1, 0))


def try_by_try(first: Path, temp: Path, lists: dict) -> dict:
    """The plan's streams in both programs: every lead and both ends, and whom every try names."""
    found = {"plain values": 0, "planted values": 0, "largest difference": 0.0, "tries that name another row": 0, "empty cells differ": 0, "ends within 1e-9 of 0": 0}

    def hold(mine: np.ndarray, theirs: np.ndarray, kind: str) -> None:
        there = ~np.isnan(mine)
        found["empty cells differ"] += int(np.sum(there != ~np.isnan(theirs)))
        if not there.any():
            return
        found[kind] += int(there.sum())
        found["largest difference"] = max(found["largest difference"], float(np.nanmax(np.abs(mine - theirs))))
        found["tries that name another row"] += int(np.sum(names_a_row(mine) != names_a_row(theirs)))
        found["ends within 1e-9 of 0"] += int(np.sum(np.abs(mine[..., 1:]) < 1e-9))

    for key, made in lists.items():
        mine, pairs = joined(temp, "plan", "plain", key), row_pairs(made["forms"])
        for c, count in enumerate(COUNTS):
            theirs = their_blocks(first, "counts", key, FIRST_COUNTS[count])
            hold(mine[:, c].transpose(0, 1, 3, 2, 4), theirs.reshape(TRIES, 2, len(pairs), len(FORMS), 3), "plain values")
        if key in WORD_POOLS:
            theirs = their_blocks(first, "plant", key, "leads").reshape(TRIES, len(FORMS), 2, len(SETTINGS), 3)
            hold(joined(temp, "plan", "planted", key).transpose(0, 2, 1, 3, 4), theirs, "planted values")
    return found


def same_doses(theirs: dict, mine: dict) -> dict:
    out = {"doses": 0, "different": 0}
    for key, cells in theirs.items():
        for cell in cells:
            asked = mine[key][SIZES[cell["sizes"]]][FORMS[cell["form"]]]
            pairs = [(cell["captions"][FIRST_SETTINGS[name]], asked[name]["captions"]) for name in SETTINGS] + [(cell["behaviour_dose"], asked["both know equally"]["behaviour"])]
            out["doses"] += len(pairs)
            out["different"] += sum((a is None) != (b is None) or (a is not None and round(100 * a) != b) for a, b in pairs)
    return out


def their_totals(result: dict) -> tuple[dict, dict]:
    """results.json under the names of this program."""
    plain, planted_ = {}, {}
    back = {theirs: mine for mine, theirs in FIRST_COUNTS.items()}
    for cell in result["comparisons"]:
        for count, by_size in cell["counts"].items():
            plain |= {(cell["pool"], back[count], sizes, FIRST_FORMS[cell["form"]], cell["first"], cell["second"]): found for sizes, found in by_size.items()}
    settings = {theirs: mine for mine, theirs in FIRST_SETTINGS.items()}
    for cell in result["planted"]:
        found = None if isinstance(cell["found"], str) else cell["found"] | {"yardstick": cell.get("yardstick")}
        planted_[cell["pool"], cell["sizes"], FIRST_FORMS[cell["form"]], settings[cell["setting"]]] = found
    return plain, planted_


def totals_gap(theirs: dict, mine: dict) -> dict:
    """Every printed total of results.json against the same streams counted here."""
    names = {"first": "first", "second": "second", "either": "both", "mean_lead": "mean", "highest_lead": "highest", "half_width": "half_width", "width_over_spread": "width_over_spread"}
    gaps, wrong = [0.0], int(set(theirs) != set(mine))
    for name in set(theirs) & set(mine):
        a, b = theirs[name], mine[name]
        if a is None or b is None:
            wrong += a is not b
            continue
        gaps += [abs(a[x] - b[y]) for x, y in names.items()] + [abs(x - y) for x, y in zip(a["interval"], b["interval"])]
        wrong += a.get("yardstick") is not None and a["yardstick"] != b["yardstick"]
    return {"cells": len(theirs), "largest difference": max(gaps), "wrong cells": wrong}


def chance_of_gap(theirs: dict, mine: dict, side: str, my_side: str) -> dict:
    """Fisher's exact test for each count against the same count in this writer's own streams."""
    p = {name: float(fisher_exact([[a[side], TRIES - a[side]], [mine[name][my_side], TRIES - mine[name][my_side]]]).pvalue)
         for name, a in theirs.items() if a is not None and mine[name] is not None}
    worst = min(p, key=p.get)
    return {"counts": len(p), "p below 0.05": sum(x < 0.05 for x in p.values()), "p below 0.001": sum(x < 0.001 for x in p.values()), "smallest p": p[worst],
            "where": list(worst), "counts there": [theirs[worst][side], mine[worst][my_side]]}


def real_gap(result: dict, mine: list) -> dict:
    here = {(c["pool"], c["form"], c["row"], c["rival"]): c for c in mine}
    gaps, shares = [], []
    for cell in result["comparisons"]:
        found = here.pop((cell["pool"], FIRST_FORMS[cell["form"]], cell["first"], cell["second"]))
        gaps += [abs(a - b) for a, b in zip((cell["lead"], *cell["interval"]), (found["lead"], found["low"], found["high"]))]
        shares.append(abs(cell["matched_share"] - found["share"]))
    return {"leads": len(shares), "left over": len(here), "largest difference of a lead or an end": max(gaps), "largest difference of a share": max(shares)}


def part_compare(temp: Path, first: Path) -> None:
    lists, read, result = load(temp, "lists"), load(temp, "read"), json.loads((HERE / "results.json").read_text())
    plain, planted_ = their_totals(result)
    word_cells = {name: cell for name, cell in plain.items() if name[1] == "no signal" and name[3] in (SEPARATE, NESTED) and name[4:] == ("caption", "B3_behaviour") and name[0] in WORD_POOLS}
    out = {"lists with the same hash": same_lists(first, lists), "doses": same_doses(result["doses"], load(temp, "dose")), "plan's streams, try by try": try_by_try(first, temp, lists),
           "plan's streams, results.json": {"plain": totals_gap(plain, read["plan"]["plain"]), "planted": totals_gap(planted_, read["plan"]["planted"])},
           "real leads and matched shares": real_gap(result, load(temp, "shares")),
           "own streams": {"the twelve word cells": chance_of_gap(word_cells, read["own"]["plain"], "either", "both"), "every plain count": chance_of_gap(plain, read["own"]["plain"], "either", "both"),
                           "every planted count": chance_of_gap(planted_, read["own"]["planted"], "first", "first")},
           "words": {form: {"first program": [found.get("word", "no word"), found["label"]], **{streams: [words_of(read[streams])[FIRST_FORMS[form]].get(x, "no word") for x in ("word", "label")] for streams in STREAMS}}
                     for form, found in (result["words"] | result["without_a_word"]).items()}}
    whole = json.loads((HERE / "second.json").read_text()) | {"comparison": out}
    write_result(whole)
    print(json.dumps(out, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("part", choices=("lists", "gate", "dose", "count", "shares", "write", "compare"))
    parser.add_argument("--temp", type=Path, required=True)
    parser.add_argument("--first", type=Path, help="compare: the temporary folder of run.py")
    parser.add_argument("--streams", choices=tuple(STREAMS), default="plan")
    parser.add_argument("--worker", type=int, default=0)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.part == "count":
        part_count(args.temp, args.streams, args.worker, args.workers)
    elif args.part == "compare":
        part_compare(args.temp, args.first)
    else:
        globals()[f"part_{args.part}"](args.temp)


if __name__ == "__main__":
    main()
