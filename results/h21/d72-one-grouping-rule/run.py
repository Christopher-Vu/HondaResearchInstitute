"""D72 (post hoc, descriptive): how much of the captions' lead is left when every row's list is built by one rule?

Protocol docs/research/experiments/d72-one-grouping-rule/protocol.md (bde311b6), committed before this file. The lists are cut by cache_methods.axes_from, which made
the stored ones. Pools are D62's, the matched deal is D63's, the shuffle is D54's and D55's, the word weights and word groups are D64's, and the scorer and
the pair bootstrap are score_views.py's. All imported. Nothing is tuned, and no locked word changes.

The parts run one after the other. TEMP is a folder outside the clone. It holds features and lists (private), and it is deleted at the end.

    export PYTHONPATH=src OMP_NUM_THREADS=2; D72="/opt/miniconda3/bin/python results/h21/d72-one-grouping-rule/run.py --temp TEMP"
    $D72 lists; $D72 check                       # check prints names and counts only, and writes the file that every later part asks for
    $D72 scores; $D72 chance P5; $D72 chance P3; $D72 chance P2; $D72 sides; $D72 streams
    $D72 write                                   # results.json
    $D72 tables                                  # markdown from results.json

No failure type, drive id, group name, description or number by failure type is printed or written into the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d64 = load_module("d72_d64_run", REPO / "results/h21/d64-object-words/run.py")
d55 = load_module("d72_d55_run", REPO / "results/h21/d55-h28-rival-size-null/run.py")
d66 = load_module("d72_d66_run", REPO / "results/h21/d66-test-pool-checks/run.py")
recipe = load_module("d72_cache_methods", REPO / "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")
cache_pool = load_module("d72_cache_pool", REPO / "docs/research/experiments/f2d-dev-simlingo/cache_pool.py")
d63, d62, views, flip_ties = d64.d63, d64.d62, d64.views, d66.r37.flip_ties

PROTOCOL = REPO / "docs/research/experiments/d72-one-grouping-rule/protocol.md"
PROTOCOL_COMMIT = "bde311b6"
LABEL = "post hoc, descriptive; not a test; changes no locked word"
F2D = REPO / "results/savio/f2d-h27"
POOLS = {"P5": ("s27_31", ("pooled3", "pooled-s30-31")), "P3": ("s27_29", ("pooled3",)), "P2": ("s30_31", ("pooled-s30-31",))}
SETS = {"first": "caption", "second": "caption_round2"}
SOURCES = {  # the calls of h27-fresh-seeds/axes.sh: file, site, layer, summary, dimensions
    "m15-source": ("cache-w50", "driving_queries", 8, "window", 32), "route-L8": ("cache", "driving_queries", 8, "route", 32),
    "m39-source": ("cache-w50", "driving_queries", 8, "window", 64), "route-L20": ("cache", "driving_queries", 20, "route", 32),
    "query-mean": ("cache-w50", "driving_queries", 10, "window", 32), "img-mean-allseq": ("cache-w50", "all_tokens", 10, "window", 32)}
RIVAL, LOG = "B3_behaviour", "B3_infraction"
TREES = {RIVAL: ("b3_behaviour",), "query-mean": ("query-mean",), "img-mean-allseq": ("img-mean-allseq",), "m23": ("m15-source", "route-L8"),
         "m40": ("m39-source", "route-L20")}
ROWS = (*TREES, LOG)
ONE_TREE = tuple(row for row, sources in TREES.items() if len(sources) == 1)
MAIN, FIRST_TREE, RAREST, NO_SINGLES, OTHER_TIES = "main", "A1", "A2", "A3", "A4"
RULES = {MAIN: ROWS, FIRST_TREE: ("m23", "m40"), RAREST: (LOG,), NO_SINGLES: ROWS, OTHER_TIES: ROWS}
LOCKED, FREE = METRICS = d62.METRICS
PLACES, TRIES, TOL, NEAR, LUCKY = views.AXIS_BUDGET, 10_000, 1e-12, 0.003, 0.025
CHECK_TOL, CHANCE_TOL, SHUFFLE_SEED, OTHER_STREAMS = 1e-9, 1e-3, 72, range(1, 11)
D54_MEDIANS = {"caption": 0.0727, RIVAL: 0.0693, LOG: 0.0733}

NO_LEAD, GOES, GOES_LEFT, STAYS, CANNOT = ("no lead to read", "most of the lead goes", "most of the lead goes, and a lead is left", "most of the lead stays",
                                         "cannot tell")
CLAUSES = {"goes": "that it is more than half is not shown for other pairs", "stays": "that at least half of it stays is not shown for other pairs",
           "part": "but a part of it goes", "lucky": "the interval's end rests on groups of one drive"}


class Stop(Exception):
    """A check failed. The text names the check and counts only."""


# ---------------------------------------------------------------- features, as build_pool.py and axes.sh make them

def pad_right(array: np.ndarray, width: int) -> np.ndarray:
    return np.pad(array, ((0, 0), (0, width - array.shape[1])), constant_values=np.nan)


def joined(parts: list[dict]) -> dict:
    """Stored feature files as one pool: drives one file after the other, speeds padded on the right, then sorted by order_key."""
    whole = {}
    for key in parts[0]:
        arrays = [part[key] for part in parts]
        if key in ("ego_speed", "step"):
            arrays = [pad_right(array, max(a.shape[1] for a in arrays)) for array in arrays]
        whole[key] = np.concatenate(arrays)
    order = sorted(range(len(whole["route_id"])), key=lambda i: cache_pool.order_key(str(whole["route_id"][i])))
    return {key: array[order] for key, array in whole.items()}


def load_file(pool: str, name: str, keys: tuple) -> dict:
    parts = []
    for folder in POOLS[pool][1]:
        with np.load(F2D / folder / f"{name}.npz") as archive:
            parts.append({key: archive[key] for key in ("route_id", "meta", *keys)})
    return joined(parts)


def source_features(files: dict) -> tuple[list[str], dict[str, np.ndarray]]:
    """The failing drives in pool order, and their features for every source list. Scaling and PCA see all drives."""
    cache = files["cache"]
    if any(not np.array_equal(cache["route_id"], other["route_id"]) for other in files.values()):
        raise Stop("the feature files name other drives")
    meta = [json.loads(m) for m in cache["meta"]]
    failing = np.array([not m["success"] for m in meta])
    found = {}
    for name, (file, site, layer, summary, dims) in SOURCES.items():
        block = np.hstack([recipe.activations(files[file], site, [layer], summary)])
        found[name] = recipe.standardise(recipe.embed("m03", block, failing, dims, 16, 0))
    found["b3_behaviour"] = recipe.standardise(recipe.kinematic_block(cache, meta))
    ids = cache["route_id"].tolist()
    return [ids[i] for i in np.flatnonzero(failing)], {name: x[failing] for name, x in found.items()}


# ---------------------------------------------------------------- the lists

def groups_of(axes: list[dict]) -> list[list[str]]:
    return [axis["rollouts"] for axis in axes]


def everyone(ids: list[str]) -> np.ndarray:
    return np.ones(len(ids), bool)


def stored_recipe(features: np.ndarray, ids: list[str]) -> list[list[str]]:
    return groups_of(recipe.axes_from(features, everyone(ids), ids, ""))[:PLACES]


def cut_once(features: np.ndarray, ids: list[str], k: int) -> list[list[str]]:
    """The recipe's Ward tree, cut once into k groups, largest first."""
    return groups_of(recipe.axes_from(features, everyone(ids), ids, "", cuts=(k,), budget=k))


def without_singles(features: np.ndarray, ids: list[str], k: int) -> list[list[str]] | None:
    """A3: cut deeper until k groups hold at least two drives. None if the tree never gets there."""
    for cut in range(k, len(ids) + 1):
        groups = [group for group in cut_once(features, ids, cut) if len(group) > 1]
        if len(groups) == k:
            return groups
    return None


def side_by_side(parts: list[np.ndarray]) -> np.ndarray:
    return parts[0] if len(parts) == 1 else np.hstack([part / np.sqrt(part.shape[1]) for part in parts])


def one_kind_each(named: list[tuple[str, list[str]]], rarest: bool = False) -> list[list[str]]:
    """Each drive stays only in the largest group that names it (`rarest`: the smallest), equal sizes: the first by name. Then sorted by size again."""
    taken, kept = set(), []
    for name, group in sorted(named, key=lambda item: (len(item[1]) if rarest else -len(item[1]), item[0])):
        own = [drive for drive in group if drive not in taken]
        taken.update(own)
        kept.append((name, own))
    return [own for _, own in sorted(kept, key=lambda item: (-len(item[1]), item[0])) if own]


def other_ties(run: list) -> list:
    """The same list with equal sizes in the opposite order."""
    return sorted(reversed(run), key=lambda group: -len(group))


def tree_lists(features: dict, ids: list[str], sizes: list[int]) -> dict:
    """row -> rule -> number of groups -> list."""
    out = {}
    for row, sources in TREES.items():
        tree = side_by_side([features[name] for name in sources])
        out[row] = {MAIN: {k: cut_once(tree, ids, k) for k in sizes}, NO_SINGLES: {k: without_singles(tree, ids, k) for k in sizes}}
        if len(sources) > 1:
            out[row][FIRST_TREE] = {k: cut_once(features[sources[0]], ids, k) for k in sizes}
    return out


def log_lists(named: list[tuple[str, list[str]]], sizes: list[int]) -> dict:
    """The log has fewer kinds than any number of groups here, so its list is the same for every size."""
    largest, smallest = one_kind_each(named), one_kind_each(named, rarest=True)
    return {rule: dict.fromkeys(sizes, found) for rule, found in (
        (MAIN, largest), (RAREST, smallest), (NO_SINGLES, [group for group in largest if len(group) > 1]))}


def nested_captions(run: list[list[str]], weights: np.ndarray, ids: list[str]) -> list[list[str]]:
    """5a: every drive gets the mean word weights of its caption group, then the recipe's tree and its own cuts. `weights` has one row a drive of `ids`."""
    place = {drive: i for i, drive in enumerate(ids)}
    points, placed = np.zeros(weights.shape), np.zeros(len(ids), bool)
    for group in run:
        at = [place[drive] for drive in group]
        points[at], placed[at] = weights[at].mean(axis=0), True
    return groups_of(recipe.axes_from(points, placed, ids, ""))[:PLACES]


# ---------------------------------------------------------------- one pool

class Bench:
    """One pool: its failing drives, its stored lists, its caption runs, and scores in every pair draw. Numbers by failure type are dropped here."""

    def __init__(self, name: str, model, units: list[str], stored: dict, captions: dict, flipped: dict, draws: int = 2000):
        self.name, self.whole, self.units, self.n_draws = name, model, units, draws
        self.stored, self.captions, self.flipped = stored, captions, flipped
        self.failing = np.array([bool(r["failed"]) for r in model.routes])
        self.model = views.Model(name, [r for r in model.routes if r["failed"]])
        self.weights: dict[int, np.ndarray] = {}
        self.scored: dict[tuple, dict] = {}

    def draws(self, seed: int) -> np.ndarray:
        if seed not in self.weights:
            self.weights[seed] = views.build_pool({self.name: self.whole}, self.n_draws, seed).weights[self.name][:, self.failing]
        return self.weights[seed]

    def run(self, run: list, seed: int) -> dict:
        key = seed, tuple(frozenset(group) for group in run)
        if key not in self.scored:
            found = views.model_row_scores(self.model, self.draws(seed), [run], self.units)
            self.scored[key] = {m: found[m]["score"] for m in METRICS}
        return self.scored[key]

    def row(self, runs: list, seed: int = 0) -> dict[str, np.ndarray]:
        """metric -> the row's score at the point (first value) and in every draw: the median over its runs."""
        found = [self.run(run, seed) for run in runs]
        return {m: np.median([scores[m] for scores in found], axis=0) for m in METRICS}

    def matched_group_of_one(self, runs: list) -> float:
        """The share of draws in which a group of one drive is the only drawn drive of a type, over all types together."""
        index = {drive: i for i, drive in enumerate(self.model.ids)}
        singles = sorted({frozenset(group) for run in runs for group in run if len(group) == 1}, key=sorted)
        if not singles:
            return 0.0
        types = views.membership([self.model.failing_slice(unit) for unit in self.units], index)
        return float((views.weighted_jaccard(views.membership(singles, index), types, self.draws(0)).max(axis=(0, 1)) > 1 - TOL)[1:].mean())


def axes_file(spec: dict, row: str) -> Path:
    return spec["axes"] / f"{d62.h27.ROWS[row]}.json"


@lru_cache(None)
def open_bench(pool: str) -> Bench:
    found = d62.Pool(POOLS[pool][0])
    stored = {row: views.read_axes(axes_file(found.spec, row)) for row in ROWS}
    captions = {name: found.runs[row] for name, row in SETS.items()}
    flipped = {name: flip_ties(found.paths[row]) for name, row in SETS.items()}
    return Bench(pool, found.model, found.units["primary"], stored, captions, flipped)


def sizes_of(bench: Bench) -> list[int]:
    return sorted({len(run) for runs in bench.captions.values() for run in runs})


def rebuilt_runs(bench: Bench, lists: dict, row: str, rule: str, which: str) -> list | None:
    """Six lists, one for each caption run, with as many groups as that run has. None if one of them does not exist."""
    by_size = lists["rebuilt"][row][MAIN if rule == OTHER_TIES else rule]
    runs = [by_size[len(run)] for run in bench.captions[which]]
    if any(run is None for run in runs):
        return None
    return [other_ties(run) for run in runs] if rule == OTHER_TIES else runs


def temp_json(temp: Path, name: str) -> dict:
    return json.loads((temp / f"{name}.json").read_text())


def saved(temp: Path, name: str, content: dict) -> None:
    (temp / f"{name}.json").write_text(json.dumps(content))


def read_lists(temp: Path, pool: str) -> dict:
    found = temp_json(temp, f"lists-{pool}")
    found["rebuilt"] = {row: {rule: {int(k): run for k, run in by_size.items()} for rule, by_size in rules.items()} for row, rules in found["rebuilt"].items()}
    return found


# ---------------------------------------------------------------- part: lists

def texts_of(pool: str, which: str):
    """D64's source for one set of descriptions, and its full-text word weights."""
    source, _ = d64.stored_source(POOLS[pool][0], which)
    if not source.sorted_as_stored:
        raise Stop("5: the caption runs did not sort these descriptions")
    weights = d64.weigher().fit_transform([[word.stem for word in text] for text in source.words])
    return source, weights


def side_lists(pool: str, bench: Bench, ids: list[str]) -> tuple[dict, dict]:
    nested, program = {}, {}
    for which in SETS:
        source, weights = texts_of(pool, which)
        at = {drive: i for i, drive in enumerate(source.routes)}
        dense = np.asarray(weights[[at[drive] for drive in ids]].todense())
        nested[which] = [nested_captions(run, dense, ids) for run in bench.captions[which]]
        program[which] = source.as_routes(d64.ranked_groups(weights, d64.SEEDS))
    return nested, program


def make_lists(temp: Path) -> None:
    for pool in POOLS:
        bench = open_bench(pool)
        files = {"cache": load_file(pool, "cache", ("ego_speed", "step", "driving_queries")), "cache-w50": load_file(pool, "cache-w50", ("driving_queries", "all_tokens"))}
        ids, features = source_features(files)
        sizes = sizes_of(bench)
        axes = json.loads(axes_file(d62.POOLS[POOLS[pool][0]], LOG).read_text())["axes"]
        rebuilt = tree_lists(features, ids, sizes) | {LOG: log_lists([(axis["name"], axis["rollouts"]) for axis in axes], sizes)}
        nested, program = side_lists(pool, bench, ids)
        saved(temp, f"lists-{pool}", {"ids": ids, "again": {name: stored_recipe(x, ids) for name, x in features.items()}, "rebuilt": rebuilt, "nested": nested,
                                      "program": program})
        print(f"{pool}: lists made", flush=True)


# ---------------------------------------------------------------- part: check

def printed_gaps(bench: Bench) -> list[float]:
    """Check 1: every stored score and every printed lead of captions, against H28's read files."""
    rows, tag, gaps = {row: bench.row(bench.stored[row]) for row in ROWS}, d62.POOLS[POOLS[bench.name][0]]["caption"], []
    for which, row in SETS.items():
        folder, captions = d62.CAPTIONS[row], bench.row(bench.captions[which])
        read, free = (json.loads((folder / f"{kind}-{tag}.json").read_text()) for kind in ("read", "order-free"))
        if (read["routes"], read["failing"], read["primary_units"]) != (len(bench.whole.ids), len(bench.model.ids), bench.units):
            raise Stop("1: the pool has another layout than H28's read")
        for m in METRICS:
            for name, scores in {**rows, "caption": captions}.items():
                gaps += [scores[m][0] - read["rows"][name][m], scores[m][0] - free[m]["rows"][name]["score"]]
            for rival in (RIVAL, "m23"):
                gaps += lead_gaps(captions[m] - rows[rival][m], free[m]["rows"]["caption"][f"minus_{rival}"])
        for rival, printed in read["caption_minus"].items():
            gaps += lead_gaps(captions[LOCKED] - rows[rival][LOCKED], printed)
    return [abs(float(gap)) for gap in gaps]


def lead_gaps(lead: np.ndarray, printed: dict) -> list[float]:
    mine = views.contrast(lead, 0)
    return [a - b for a, b in zip((mine["delta"], *mine["interval"]), (printed["delta"], *printed["interval"]), strict=True)]


def same_places(run: list, stored: list) -> int:
    """How many places hold the same group, or -1 if the lists differ in length."""
    return sum(set(a) == set(b) for a, b in zip(run, stored)) if len(run) == len(stored) else -1


def tree_check(pool: str, lists: dict) -> dict[str, int]:
    """Check 2: for each source, the places of the stored list that the features built here give again."""
    folder = d62.POOLS[POOLS[pool][0]]["axes"]
    return {name: same_places(run, views.read_axes(folder / f"{name}.json")[0]) for name, run in lists["again"].items()}


def is_separate(run: list) -> bool:
    drives = [drive for group in run for drive in group]
    return len(drives) == len(set(drives)) and all(run)


def falls(run: list) -> bool:
    return all(len(a) >= len(b) for a, b in zip(run, run[1:]))


def fits_tree(run: list, stored: list) -> bool:
    """Every group lies inside, holds, or shares nothing with every stored group."""
    return all(a <= b or b <= a or not a & b for a in map(set, run) for b in map(set, stored))


def list_faults(run: list | None, k: int | None, ids: list[str], singles: bool = True) -> list[str]:
    """Check 3 for one list. `singles` False is alternative A3: drives left alone may stay out."""
    if run is None:
        return []
    faults = {"not separate": not is_separate(run), "sizes rise": not falls(run), "other number of groups": k is not None and len(run) != k,
              "drives missing": singles and {d for g in run for d in g} != set(ids), "a group of one drive": not singles and any(len(g) < 2 for g in run)}
    return [name for name, on in faults.items() if on]


def row_faults(row: str, rules: dict, lists: dict, ids: list[str], stored: dict) -> list[str]:
    faults = []
    for rule, by_size in rules.items():
        for k, run in by_size.items():
            faults += [f"{rule}: {fault}" for fault in list_faults(run, None if row == LOG else k, ids, rule != NO_SINGLES)]
            if row in ONE_TREE and run and not fits_tree(run, stored[row][0]):
                faults.append(f"{rule}: does not fit the stored tree")
            if rule == FIRST_TREE and not fits_tree(run, lists["again"][TREES[row][0]]):
                faults.append(f"{rule}: does not fit its source's tree")
    return faults


def side_faults(bench: Bench, lists: dict) -> dict[str, list[str]]:
    """The lists of section 5: a nested caption list joins whole caption groups, and a program's list is separate and complete."""
    out = {"5a": [], "5b": []}
    for which, runs in bench.captions.items():
        for run, nested in zip(runs, lists["nested"][which], strict=True):
            whole = all(set(group) <= set(big) or not set(group) & set(big) for group in run for big in nested)
            out["5a"] += [] if whole and len(nested) == PLACES and fits_tree(nested, nested) else [which]
        out["5b"] += [which for run in lists["program"][which] if list_faults(run, PLACES, lists["ids"])]
    return out


def nothing_moves(bench: Bench, lists: dict) -> bool:
    """Check 4: the captions' own groups in the place of a row, a shuffle that is off, and the real types through the dealing code."""
    twin = Bench(bench.name, bench.whole, bench.units, bench.stored, bench.captions, bench.flipped, bench.n_draws)
    for found in bench.captions.values():
        parts = lead_parts(bench.row(found), bench.row(bench.stored[RIVAL]), twin.row(found), LOCKED)
        if np.any(parts["L1"]) or np.any(parts["C"] - parts["L0"]):
            return False
    runs = [*bench.captions.values(), *bench.stored.values()]
    runs += [found for row in ROWS for which in SETS if (found := rebuilt_runs(bench, lists, row, MAIN, which))]
    dealer = Dealer(bench)
    return all(comes_back(bench, twin, dealer, found) for found in runs)


def comes_back(bench: Bench, twin: Bench, dealer: "Dealer", runs: list) -> bool:
    off = [d55.relabel(run, bench.model, None) for run in runs]
    if [[set(group) for group in run] for run in off] != [[set(group) for group in run] for run in runs]:
        return False
    own, again, dealt = bench.row(runs), twin.row(off), dealer.row(runs, real=True)
    return all(not np.any(again[m] != own[m]) and abs(dealt[m][0] - own[m][0]) <= TOL for m in METRICS)


def chance_gaps(bench: Bench) -> tuple[list[float], list[float]]:
    """Check 5: the matched deal against D63's stored mean leads, and on P5 the shuffled medians against D54's and D55's."""
    cells = json.loads((d63.HERE / "results.json").read_text())["pools"][POOLS[bench.name][0]]["cells"]
    dealer = Dealer(bench)
    level = {row: dealer.row(bench.stored[row]) for row in (RIVAL, LOG, "m23", "m40")} | {row: dealer.row(bench.captions[w]) for w, row in SETS.items()}
    deals = [abs(float((level[c["row"]][c["metric"]] - level[RIVAL][c["metric"]]).mean()) - c["lead"][d63.MATCHED]["dealt_mean"]) for c in cells if c["rival"] == RIVAL]
    if bench.name != "P5":
        return deals, []
    shuffled = {"caption": bench.captions["first"], RIVAL: bench.stored[RIVAL], LOG: bench.stored[LOG]}
    return deals, [abs(shuffled_medians(bench, runs)[LOCKED] - D54_MEDIANS[row]) for row, runs in shuffled.items()]


def rows_left_out(trees: dict[str, int], faults: dict[str, list[str]]) -> list[str]:
    return [row for row in ROWS if faults[row] or any(trees[source] != PLACES for source in TREES.get(row, ()))]


def program_sha() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def check(temp: Path) -> None:
    pools = {}
    for pool in POOLS:
        bench, lists = open_bench(pool), read_lists(temp, pool)
        if set(lists["ids"]) != set(bench.model.ids):
            raise Stop("2: the features and the pool have other failing drives")
        gaps = printed_gaps(bench)
        trees = tree_check(pool, lists)
        faults = {row: row_faults(row, lists["rebuilt"][row], lists, lists["ids"], bench.stored) for row in ROWS}
        still = nothing_moves(bench, lists)
        deals, shuffled = chance_gaps(bench)
        passed = {"1": max(gaps) <= CHECK_TOL, "4": still, "5": max(deals) <= CHECK_TOL and max(shuffled, default=0) <= CHANCE_TOL}
        pools[pool] = {"1 printed scores": {"values": len(gaps), "largest_difference": max(gaps)}, "2 places that come back": trees, "3 faults": faults,
                       "4 nothing moves by itself": still, "5 chance levels": {"mean_leads": len(deals), "largest_difference": max(deals),
                                                                               "medians": len(shuffled), "largest_median_difference": max(shuffled, default=None)},
                       "passed": passed, "rows_left_out": rows_left_out(trees, faults), "side_faults": side_faults(bench, lists), "no_pair_chance": d66.unread(Dealer(bench).table)}
        print(f"{pool}: {json.dumps(pools[pool])}", flush=True)
    failed = [f"{pool} check {name}" for pool, found in pools.items() for name, ok in found["passed"].items() if not ok]
    saved(temp, "checks", {"program_sha256": program_sha(), "failed": failed, "pools": pools})
    print(f"failed: {failed or 'none'}")


def passed_checks(temp: Path) -> dict:
    """The parts that make new numbers ask for this file first."""
    path = temp / "checks.json"
    found = json.loads(path.read_text()) if path.exists() else {}
    if found.get("program_sha256") != program_sha():
        raise Stop("no check of this version of the program")
    if found["failed"]:
        raise Stop("a check failed")
    return found


# ---------------------------------------------------------------- the reading

def lead_parts(captions: dict, stored: dict, rebuilt: dict, metric: str) -> dict[str, np.ndarray]:
    """L0, L1, C and G in every draw."""
    c, s, r = captions[metric], stored[metric], rebuilt[metric]
    return {"L0": c - s, "L1": c - r, "C": r - s, "G": (r - s) - (c - r)}


def summary(values: np.ndarray) -> dict:
    found = views.contrast(values, 0)
    return {"point": found["delta"], "interval": found["interval"], "middle_of_draws": float(np.median(values[1:]))}


def above(cell: dict) -> bool:
    return cell["interval"][0] > TOL


def below(cell: dict) -> bool:
    return cell["interval"][1] < -TOL


def word(cells: dict) -> str:
    """The first rule of section 6 that holds."""
    lead, left, change = cells["L0"], cells["L1"], cells["C"]
    if not above(lead):
        return NO_LEAD
    if change["point"] >= lead["point"] / 2 and above(change):
        return GOES_LEFT if above(left) else GOES
    if change["point"] < lead["point"] / 2 and above(left):
        return STAYS
    return CANNOT


def clauses(found: str, cells: dict, lucky: float) -> list[str]:
    """The additions that must be printed beside a word."""
    open_half = not above(cells["G"]) and not below(cells["G"])
    wanted = {"goes": found in (GOES, GOES_LEFT) and open_half, "stays": found == STAYS and open_half, "part": found == STAYS and above(cells["C"]),
              "lucky": found != NO_LEAD and lucky >= LUCKY}
    return [CLAUSES[name] for name, on in wanted.items() if on]


def near_the_line(cells: dict) -> bool:
    return any(abs(cells[name]["interval"][0]) <= NEAR for name in ("L0", "L1", "C"))


def reads_a_word(rule: str, row: str, metric: str) -> bool:
    return metric == LOCKED or (rule == MAIN and row == RIVAL)


def cell(bench: Bench, lists: dict, row: str, rule: str, which: str, metric: str) -> dict:
    """One comparison: captions, a stored row and the same row rebuilt."""
    at = {"pool": bench.name, "descriptions": which, "row": row, "metric": metric, "rule": rule}
    runs = rebuilt_runs(bench, lists, row, rule, which)
    if runs is None:
        return at | {"list": "none"}
    captions = bench.row((bench.flipped if rule == OTHER_TIES else bench.captions)[which])
    stored, rebuilt = bench.row(bench.stored[row]), bench.row(runs)
    cells = {name: summary(values) for name, values in lead_parts(captions, stored, rebuilt, metric).items()}
    ones = {"stored": bench.matched_group_of_one(bench.stored[row]) if row in ONE_TREE else None, "rebuilt": bench.matched_group_of_one(runs) if row in TREES else None}
    out = at | {"captions": float(captions[metric][0]), "stored": float(stored[metric][0]), "rebuilt": float(rebuilt[metric][0])} | cells
    out |= {"share_of_the_lead": cells["C"]["point"] / cells["L0"]["point"] if above(cells["L0"]) else None, "matched_group_of_one": ones,
            "lead_only_after_rebuilding": above(cells["L1"]) and not above(cells["L0"]), "rebuilt_below_stored": below(cells["C"]),
            "groups": [len(run) for run in runs], "drives_left_out": [len(bench.model.ids) - sum(map(len, run)) for run in runs]}
    if reads_a_word(rule, row, metric):
        found = word(cells)
        out |= {"word": found, "clauses": clauses(found, cells, max(ones["stored"] or 0, ones["rebuilt"] or 0)), "near_the_line": near_the_line(cells)}
    return out


def both_sets(words: list[str]) -> str:
    """One word for a cell that is read with both sets of descriptions."""
    return words[0] if len(set(words)) == 1 else CANNOT


def headline(cells: list[dict]) -> dict:
    found = {rule: [c.get("word", "no such list") for c in cells if (c["pool"], c["row"], c["metric"], c["rule"]) == ("P2", RIVAL, LOCKED, rule)]
             for rule in (MAIN, NO_SINGLES, OTHER_TIES)}
    return {rule: {"word": both_sets(words), "by_descriptions": words} for rule, words in found.items() if words}


# ---------------------------------------------------------------- part: scores

def jobs_of(left_out: list[str]) -> list[tuple]:
    rows = [(row, rule) for rule, mine in RULES.items() for row in mine if row not in left_out]
    return [(row, rule, metric) for metric in METRICS for row, rule in rows if metric == LOCKED or rule == MAIN]


def score(temp: Path) -> None:
    checks, cells = passed_checks(temp), []
    for pool in POOLS:
        bench, lists = open_bench(pool), read_lists(temp, pool)
        cells += [cell(bench, lists, row, rule, which, metric) for row, rule, metric in jobs_of(checks["pools"][pool]["rows_left_out"]) for which in SETS]
        print(f"{pool}: scored", flush=True)
    saved(temp, "scores", {"cells": cells, "headline": headline(cells)})


# ---------------------------------------------------------------- part: chance

class Dealer:
    """D63's matched deal: pairs change types only with pairs of as many failing drives."""

    def __init__(self, bench: Bench):
        self.table = d63.Table(bench.model, {}, bench.units)
        stream = list(d62.POOLS).index(POOLS[bench.name][0]) if bench.name in POOLS else len(d62.POOLS)
        self.deals = self.table.deal(d63.MATCHED, TRIES, np.random.default_rng([63, stream, d63.STREAMS[d63.MATCHED]]))

    def row(self, runs: list, real: bool = False) -> dict[str, np.ndarray]:
        distinct, place = distinct_runs(runs)
        found = self.table.scores(self.table.labels[None] if real else self.deals, {i: self.table.matrices([run]) for i, run in enumerate(distinct)})
        return {m: np.median([found[m, i] for i in place], axis=0) for m in METRICS}


def distinct_runs(runs: list) -> tuple[list, list[int]]:
    """The different lists of a row in order, and for each run which of them it is."""
    keys = [tuple(frozenset(group) for group in run) for run in runs]
    order = list(dict.fromkeys(keys))
    return [runs[keys.index(key)] for key in order], [order.index(key) for key in keys]


def shuffled_medians(bench: Bench, runs: list, tries: int | None = None) -> dict[str, float]:
    """D54's shuffle with D55's rule for overlaps: one stream for a row, and equal lists share a shuffle."""
    rng, once = np.random.default_rng(SHUFFLE_SEED), np.ones((1, len(bench.model.ids)))
    distinct, place = distinct_runs(runs)
    tries = tries or TRIES
    found = {m: np.empty(tries) for m in METRICS}
    for i in range(tries):
        scored = [views.model_row_scores(bench.model, once, [d55.relabel(run, bench.model, rng)], bench.units) for run in distinct]
        for m in METRICS:
            found[m][i] = np.median([scored[j][m]["score"][0] for j in place])
    return {m: float(np.median(values)) for m, values in found.items()}


def chance_runs(bench: Bench, lists: dict, left_out: list[str]) -> dict[str, list]:
    runs = {f"stored {row}": found for row, found in bench.stored.items()} | {f"captions {which}": found for which, found in bench.captions.items()}
    runs |= {f"rebuilt {row} {which}": rebuilt_runs(bench, lists, row, MAIN, which) for row in ROWS if row not in left_out for which in SETS}
    return runs | {f"nested captions {which}": lists["nested"][which] for which in SETS}


def chance_of(job: tuple[str, str, str]) -> tuple[str, dict]:
    temp, pool, name = Path(job[0]), job[1], job[2]
    checks = passed_checks(temp)["pools"][pool]
    bench = open_bench(pool)
    runs = chance_runs(bench, read_lists(temp, pool), checks["rows_left_out"])[name]
    out = {"drives_shuffled": shuffled_medians(bench, runs)}
    if not checks["no_pair_chance"]:
        out["pairs_kept"] = {m: float(values.mean()) for m, values in Dealer(bench).row(runs).items()}
    return name, out


def chance(temp: Path, pool: str) -> None:
    left_out = passed_checks(temp)["pools"][pool]["rows_left_out"]
    names = list(chance_runs(open_bench(pool), read_lists(temp, pool), left_out))
    with ProcessPoolExecutor(3, mp_context=get_context("spawn"), initializer=quiet) as workers:
        found = dict(workers.map(chance_of, [(str(temp), pool, name) for name in names]))
    saved(temp, f"chance-{pool}", found)
    print(f"{pool}: chance levels of {len(found)} rows", flush=True)


# ---------------------------------------------------------------- part: sides

def nested_reads(bench: Bench, lists: dict, which: str) -> dict:
    nested, captions = bench.row(lists["nested"][which]), bench.row(bench.captions[which])
    rivals = {row: bench.row(bench.stored[row]) for row in ONE_TREE}
    return {m: {"nested": float(nested[m][0]), "captions": float(captions[m][0]), "minus_captions": summary(nested[m] - captions[m])}
            | {f"minus_stored_{row}": summary(nested[m] - scores[m]) for row, scores in rivals.items()} for m in METRICS}


def program_comes_back(bench: Bench, groups: dict, which: str) -> bool:
    """D64's stored full-text row, score and lead over behaviour, to within 1e-9."""
    printed = json.loads((d64.HERE / "results.json").read_text())["pools"][POOLS[bench.name][0]][which]["first_seeds"]["rows"][d64.FULL]
    rival = bench.row(bench.stored[RIVAL])
    gaps = [groups[LOCKED][0] - printed["score"], groups[FREE][0] - printed["top10"]["score"]]
    gaps += lead_gaps(groups[LOCKED] - rival[LOCKED], printed["lead"]) + lead_gaps(groups[FREE] - rival[FREE], printed["top10_lead"])
    return max(map(abs, gaps)) <= CHECK_TOL


def program_reads(bench: Bench, lists: dict, which: str, left_out: list[str]) -> dict | None:
    groups = bench.row(lists["program"][which])
    if not program_comes_back(bench, groups, which):
        return None
    rebuilt = {row: bench.row(rebuilt_runs(bench, lists, row, MAIN, which)) for row in ROWS if row not in left_out}
    return {m: {"word_groups": float(groups[m][0])} | {f"minus_rebuilt_{row}": summary(groups[m] - scores[m]) for row, scores in rebuilt.items()} for m in METRICS}


def sides(temp: Path) -> None:
    checks, found = passed_checks(temp), {"nested_captions": {}, "word_groups": {}}
    for pool in POOLS:
        bench, lists, state = open_bench(pool), read_lists(temp, pool), checks["pools"][pool]
        for which in SETS:
            if which not in state["side_faults"]["5a"]:
                found["nested_captions"][f"{pool} {which}"] = nested_reads(bench, lists, which)
            read = None if which in state["side_faults"]["5b"] else program_reads(bench, lists, which, state["rows_left_out"])
            found["word_groups"][f"{pool} {which}"] = read or "left out"
        print(f"{pool}: side reads made", flush=True)
    saved(temp, "sides", found)


# ---------------------------------------------------------------- part: streams

def stream_words(pool: str, lists: dict, metric: str) -> dict:
    """The word of captions over behaviour, and the lower ends, in the ten other random streams."""
    bench, out = open_bench(pool), {which: [] for which in SETS}
    for seed in OTHER_STREAMS:
        stored = bench.row(bench.stored[RIVAL], seed)
        for which in SETS:
            parts = lead_parts(bench.row(bench.captions[which], seed), stored, bench.row(rebuilt_runs(bench, lists, RIVAL, MAIN, which), seed), metric)
            cells = {name: summary(values) for name, values in parts.items()}
            out[which].append({"word": word(cells), "lower_ends": {name: cells[name]["interval"][0] for name in ("L0", "L1", "C")}})
        bench.weights.pop(seed)
    return out


def streams(temp: Path) -> None:
    passed_checks(temp)
    cells, found = temp_json(temp, "scores")["cells"], {}
    for pool, metric in (("P2", LOCKED), ("P5", FREE)):
        mine = [c for c in cells if (c["pool"], c["row"], c["metric"], c["rule"]) == (pool, RIVAL, metric, MAIN)]
        if any(c["near_the_line"] for c in mine):
            words = stream_words(pool, read_lists(temp, pool), metric)
            joint = [both_sets([words[which][i]["word"] for which in SETS]) for i in range(len(OTHER_STREAMS))]
            seed0 = {c["descriptions"]: c["word"] for c in mine}
            same = {which: sum(s["word"] == seed0[which] for s in words[which]) for which in SETS}
            found[f"{pool} {metric}"] = {"streams": len(joint), "same_word": same, "same_joint_word": sum(w == both_sets(list(seed0.values())) for w in joint),
                                         "by_descriptions": words}
    saved(temp, "streams", found)
    print(f"other streams read for: {list(found) or 'no cell'}")


# ---------------------------------------------------------------- part: write

def split_by_chance(c: dict, level: dict) -> dict:
    """What a list's chance level moves and the rest, for both kinds of chance. The captions' chance level minus the row's stands beside L0 and L1."""
    out = {}
    mine = {"captions": level[f"captions {c['descriptions']}"], "stored": level[f"stored {c['row']}"], "rebuilt": level[f"rebuilt {c['row']} {c['descriptions']}"]}
    for kind in ("pairs_kept", "drives_shuffled"):
        if kind in mine["stored"]:
            at = {name: found[kind][c["metric"]] for name, found in mine.items()}
            moved = at["rebuilt"] - at["stored"]
            out[kind] = at | {"captions_minus_stored": at["captions"] - at["stored"], "captions_minus_rebuilt": at["captions"] - at["rebuilt"],
                              "moved_by_chance": moved, "rest_of_C": c["C"]["point"] - moved}
    return out


def list_sizes(bench: Bench, lists: dict) -> dict:
    return {"stored": {row: [len(group) for group in runs[0]] for row, runs in bench.stored.items()},
            "rebuilt": {row: {str(k): [len(group) for group in run] for k, run in rules[MAIN].items()} for row, rules in lists["rebuilt"].items()},
            "caption_groups": {which: [len(run) for run in runs] for which, runs in bench.captions.items()}}


def forbidden(bench: Bench) -> dict[str, set[str]]:
    """What may not stand in a public file: types, drive ids and group names."""
    types = {gap for r in bench.whole.routes for gap in (*r["practice_gaps"], *r["neighbourhood_of"], r.get("scenario") or "") if gap}
    spec = d62.POOLS[POOLS[bench.name][0]]
    names = {name for row in SETS.values() for run in json.loads((d62.CAPTIONS[row] / f"axes-{spec['caption']}.json").read_text())["H25_caption_cluster"] for name in run["names"]}
    kinds = {axis["name"].split(": ")[-1] for axis in json.loads(axes_file(spec, LOG).read_text())["axes"]}
    return {"types": types | {gap.removeprefix("F2D_") for gap in types}, "ids": set(bench.whole.ids), "names": names | kinds}


def leaks(text: str, found: dict[str, set[str]]) -> list[str]:
    """The kinds of private names that a text holds. Names of one word are looked for only between quotes, because they are common words."""
    low = text.lower()
    numbers = set(re.findall(r"(?<![\w.])\d{5,}(?!\w)", text))
    hit = {"types": any(name.lower() in low for name in found["types"]), "ids": bool(numbers & found["ids"]),
           "names": any((name.lower() in low) if re.search(r"[\s_]", name) else f'"{name.lower()}"' in low for name in found["names"])}
    return [kind for kind, on in hit.items() if on]


def input_files() -> dict[str, str]:
    paths = [F2D / folder / f"{name}.npz" for folder in ("pooled3", "pooled-s30-31") for name in ("cache", "cache-w50")]
    for key, _ in POOLS.values():
        spec = d62.POOLS[key]
        paths += [spec["res"] / "manifest.json", spec["res"] / "routes.jsonl", *(axes_file(spec, row) for row in ROWS)]
        paths += [folder / f"axes-{spec['caption']}.json" for folder in d62.CAPTIONS.values()]
    return {str(path.relative_to(REPO)): hashlib.sha256(path.read_bytes()).hexdigest() for path in dict.fromkeys(paths)}


def write(temp: Path) -> None:
    checks, scored = passed_checks(temp), temp_json(temp, "scores")
    level = {pool: temp_json(temp, f"chance-{pool}") for pool in POOLS}
    for c in scored["cells"]:
        if c["rule"] == MAIN:
            c["chance"] = split_by_chance(c, level[c["pool"]])
    pools = {pool: {"failing_drives": len(open_bench(pool).model.ids), "drives": len(open_bench(pool).whole.ids), "types": len(open_bench(pool).units)}
             | list_sizes(open_bench(pool), read_lists(temp, pool)) for pool in POOLS}
    nested = {f"{pool} {which}": level[pool][f"nested captions {which}"] for pool in POOLS for which in SETS}
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT, "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
              "label": LABEL, "deals_and_shuffles": TRIES, "checks": checks, "headline": scored["headline"], "other_streams": temp_json(temp, "streams"), "pools": pools,
              "cells": scored["cells"], "side_reads": temp_json(temp, "sides") | {"chance_of_nested_captions": nested}, "inputs_sha256": input_files()}
    text = json.dumps(result, indent=1) + "\n"
    found = {kind for pool in POOLS for kind in leaks(text, forbidden(open_bench(pool)))}
    if found:
        raise Stop(f"the results hold private names: {sorted(found)}")
    (HERE / "results.json").write_text(text)
    print("results.json written")


# ---------------------------------------------------------------- tables

def shown(cell_: dict) -> str:
    return f"{cell_['point']:+.3f} [{cell_['interval'][0]:.3f}, {cell_['interval'][1]:.3f}]"


def number(value: float | None, form: str = ".3f") -> str:
    return "" if value is None else format(value, form)


def main_table(cells: list[dict], pool: str, which: str, metric: str, rule: str) -> list[str]:
    lines = ["", f"{pool}, {which} descriptions, {metric}, {rule}", "",
             "| Row | Captions | Stored | Rebuilt | L0 | L1 | C | G | Middle of L0, L1, C | C / L0 | One-drive match, stored and rebuilt | Word |", "|---|" + "---|" * 11]
    for c in cells:
        if (c["pool"], c["descriptions"], c["metric"], c["rule"]) != (pool, which, metric, rule):
            continue
        if "L0" not in c:
            lines.append(f"| {c['row']} | no such list |" + " |" * 10)
            continue
        middle = ", ".join(f"{c[name]['middle_of_draws']:+.3f}" for name in ("L0", "L1", "C"))
        ones = ", ".join(number(value, ".1%") or "none" for value in c["matched_group_of_one"].values())
        lines.append(f"| {c['row']} | {c['captions']:.3f} | {c['stored']:.3f} | {c['rebuilt']:.3f} | {shown(c['L0'])} | {shown(c['L1'])} | {shown(c['C'])} | {shown(c['G'])} "
                     f"| {middle} | {number(c['share_of_the_lead'], '.0%')} | {ones} | {'; '.join([c.get('word', ''), *c.get('clauses', [])])} |")
    return lines


def chance_table(cells: list[dict], pool: str, which: str, metric: str) -> list[str]:
    lines = ["", f"chance, {pool}, {which} descriptions, {metric}", "",
             "| Row | Kind | Captions | Stored | Rebuilt | Captions minus stored | Captions minus rebuilt | C | Moved by chance | Rest |", "|---|---|" + "---:|" * 8]
    for c in cells:
        if (c["pool"], c["descriptions"], c["metric"], c["rule"]) == (pool, which, metric, MAIN):
            for kind, at in c["chance"].items():
                numbers = [f"{at[name]:.3f}" for name in ("captions", "stored", "rebuilt")]
                numbers += [f"{value:+.3f}" for value in (at["captions_minus_stored"], at["captions_minus_rebuilt"], c["C"]["point"], at["moved_by_chance"], at["rest_of_C"])]
                lines.append(f"| {c['row']} | {kind} | " + " | ".join(numbers) + " |")
    return lines


def side_tables(reads: dict) -> list[str]:
    lines = []
    for name in ("nested_captions", "word_groups"):
        for at, by_metric in reads[name].items():
            for metric, found in by_metric.items() if isinstance(by_metric, dict) else ():
                values = [f"{key} {value:.3f}" if isinstance(value, float) else f"{key} {shown(value)}" for key, value in found.items()]
                lines += ["", f"{name}, {at}, {metric}: " + "; ".join(values)]
    return lines + ["", json.dumps(reads["chance_of_nested_captions"])]


def tables(result: dict) -> str:
    lines = [json.dumps(result["headline"]), json.dumps(result["other_streams"])]
    for pool in POOLS:
        for which in SETS:
            for metric, rule in [(LOCKED, rule) for rule in RULES] + [(FREE, MAIN)]:
                lines += main_table(result["cells"], pool, which, metric, rule)
            for metric in METRICS:
                lines += chance_table(result["cells"], pool, which, metric)
    return "\n".join(lines + side_tables(result["side_reads"]))


def quiet() -> None:
    sys.excepthook = d63.real_pool.quiet_crash


PARTS = {"lists": make_lists, "check": check, "scores": score, "sides": sides, "streams": streams, "write": write}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("part", choices=(*PARTS, "chance", "tables"))
    parser.add_argument("pool", nargs="?", choices=tuple(POOLS), help="chance only")
    parser.add_argument("--temp", type=Path)
    args = parser.parse_args()
    quiet()
    try:
        if args.part == "tables":
            print(tables(json.loads((HERE / "results.json").read_text())))
        elif args.part == "chance":
            chance(args.temp, args.pool)
        else:
            PARTS[args.part](args.temp)
    except (Stop, d62.GateFailed) as failure:
        raise SystemExit(f"stopped: {failure}")


if __name__ == "__main__":
    main()
