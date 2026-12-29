"""D73 (post hoc for the test pools): does the captions' lead over behaviour stay when both lists are built by one rule? One command, D66 and D75 included.

Protocol docs/research/experiments/d73-list-rule-test-pools/protocol.md (6893eb3c), committed before this file. D66's own main runs first and prints
its text. Then each pool that passed D66's gate is read again with D72's lists, scorer, deals and word rule. All imported. This file writes nothing
and prints totals only: no route, description, group name or failure type. Unlike D66 it opens the descriptions. After its last line it starts D75,
captions against the infraction log on the same pools (docs/research/experiments/d75-log-rival-test-pools/protocol.md).

    OMP_NUM_THREADS=2 PYTHONPATH=src python results/h21/d73-list-rule-test-pools/run.py HRI_TFPP_CLONE HRI_DEV_CLONE
"""
from __future__ import annotations

import importlib.util
import json
import sys
import zlib
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch
from zipfile import BadZipFile

import numpy as np

if __name__ == "__main__":
    sys.dont_write_bytecode = True  # else Python would write its cache files into the clone, and the command writes no file

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("d73_d72_run", REPO / "results/h21/d72-one-grouping-rule/run.py")
d72 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d72
_spec.loader.exec_module(d72)
second = d72.load_module("d73_d72_second", REPO / "results/h21/d72-one-grouping-rule/second.py")
d66, d64, d63, d62, recipe, views, Stop = d72.d66, d72.d64, d72.d63, d72.d62, d72.recipe, d72.views, d72.d66.Stop

ROW, RIVAL, LOCKED, FREE = d66.ROW, d66.RIVAL, d72.LOCKED, d72.FREE
ONE, A, B = "", "a", "b"  # one version, or two: the same failures, and as stored
VERSION = {ONE: "", A: "version a, same failures: ", B: "version b, as stored: "}
WAYS = {1: "Way 1, behaviour gets the captions' kind of list", 2: "Way 2, the captions get behaviour's kind of list"}
LEAST_TYPES, SIX, JOINS, STREAMS, ENOUGH = 4, 6, 300, range(11), 6
BOTH, ONE_WAY, NEITHER, CANNOT = "above 0 both ways", "above 0 one way only", "above 0 neither way", d72.CANNOT


def at(version: str) -> str:
    return version and f" {version}"


def more_files(tfpp: Path, dev: Path) -> dict[str, dict]:
    """The files that D73 needs beside D66's: behaviour's features, the descriptions with each run's groups, and which drive a description belongs to."""
    savio, uniad = tfpp / "results/savio", dev / "results/savio/f2d-views/uniad-test-final-20261122-1744"
    dev_runs, texts = savio / "f2d-dev", savio / "f2d-views"
    return {
        "SimLingo": {"features": [dev_runs / "simlingo/sprint/a3/cache-fullspeed.npz", dev_runs / "round2/simlingo/cache-w50.npz"], "pool": "c",
                     "texts": texts / "caption-c/groups.json", "mapping": texts / "caption-mapping-simlingo.json"},
        "TF++": {"features": [savio / "f2d-heldout/tfpp/cache-w50.npz"], "pool": "d",
                 "texts": texts / "caption-d/groups.json", "mapping": texts / "caption-mapping-tfpp.json"},
        "UniAD": {"features": [uniad / "cache-w50.npz"], "pool": "e", "texts": uniad / "caption/groups.json", "mapping": uniad / "caption-mapping.json"}}


# ---------------------------------------------------------------- the files

def opened(path: Path, reader):
    """D66's reader. It names the file and nothing in it, here also for a broken archive and a list that is too short."""
    def careful(file: Path):
        try:
            return reader(file)
        except (BadZipFile, EOFError, LookupError, RecursionError, zlib.error):
            raise ValueError from None
    return d66.opened(path, careful)


class Made(NamedTuple):
    """What the lists of one pool are built from. Groups hold scored failing drives, except in `stored` and `tree`."""
    bench: "d72.Bench"  # the drives, the types, the scorer and the stored lists
    ids: list  # the scored failing drives, in the order of the feature files
    stored: list  # behaviour's list as its file holds it
    tree: tuple | None  # behaviour's features and drives, from a file that gives `stored` again
    points: list | None  # for each caption run the points of `ids` by which its groups are joined

    @property
    def captions(self) -> list:
        return self.bench.captions[ROW]

    @property
    def counts(self) -> list[int]:
        return [sum(map(bool, run)) for run in self.captions]


def behaviour_tree(path: Path) -> tuple[np.ndarray, list[str]]:
    """The failing drives of a feature file and their features as b3_behaviour.py makes them. The scaling sees all drives, and no activation is read."""
    with np.load(path) as cache:
        ids, meta = [str(route) for route in cache["route_id"]], [json.loads(str(m)) for m in cache["meta"]]
        features = recipe.standardise(recipe.kinematic_block({key: cache[key] for key in ("ego_speed", "step")}, meta))
    failing = [i for i, m in enumerate(meta) if not m["success"]]
    if len(failing) < 2:
        raise ValueError  # no tree can be made
    return features[failing], [ids[i] for i in failing]


def first_tree(paths: list[Path], stored: list) -> tuple[tuple | None, list[str]]:
    """Check 2: the first feature file that gives behaviour's stored list again, all groups in order. Else the reason for each file."""
    reasons = []
    for path in paths:
        try:
            tree = opened(path, behaviour_tree)
        except Stop as reason:
            reasons.append(f"check 2: {reason}")
            continue
        if d72.same_places(d72.stored_recipe(*tree), stored) == len(stored):
            return tree, []
        reasons.append(f"check 2: {path} does not give behaviour's stored list again")
    return None, reasons


def texts_of(path: Path, pool: str) -> tuple[dict, list]:
    """The word stems of every description by its id, and each run's groups of ids by the rule of to_axes.py: largest first, then by name, ten at most."""
    found = json.loads(path.read_text())[pool]
    stems = {str(item["id"]): [word.stem for word in d64.words(item)] for item in found["captions"]}
    ranked = [sorted(run["modes"], key=lambda mode: (-len(mode["members"]), mode["name"]))[:d72.PLACES] for run in found["runs"]]
    return stems, [[[str(member) for member in mode["members"]] for mode in modes if mode["members"]] for modes in ranked]


def caption_points(files: dict, captions: list, ids: list[str]) -> tuple[list | None, list[str]]:
    """Check 3, and D64's word weights of the full descriptions with one row a drive of `ids`."""
    try:
        stems, runs = opened(files["texts"], lambda path: texts_of(path, files["pool"]))
        route_of = opened(files["mapping"], lambda path: {str(key): str(m["route"]) for key, m in json.loads(path.read_text())["mapping"].items()})
    except Stop as reason:
        return None, [f"check 3: {reason}"]
    in_order = sorted(stems)
    routes, named = [route_of.get(key) for key in in_order], [[{route_of.get(m) for m in group} for group in run] for run in runs]
    if sorted(map(str, routes)) != sorted(ids) or named != [[set(group) for group in run] for run in captions]:
        return None, [f"check 3: the descriptions in {files['texts']}, placed by {files['mapping']}, do not belong to the scored caption groups and failing drives"]
    try:
        weights, at = d64.weigher().fit_transform([stems[key] for key in in_order]), {route: i for i, route in enumerate(routes)}
    except ValueError:
        return None, [f"check 3: the descriptions in {files['texts']} share no words"]
    return [np.asarray(weights[[at[drive] for drive in ids]].todense())] * len(captions), []


def read_made(name: str, files: dict) -> tuple[Made, list[str]]:
    """The pool as D66's read_pool opens it, with D66's functions, and the three files more. Also the checks that failed."""
    known = d66.opened(files["manifest"], lambda path: {r["id"] for r in json.loads(path.read_text())})
    full = d66.opened(files["routes"], lambda path: d66.read.load_pool(files["manifest"], path))
    units = d66.read.primary_units(full)
    if "keep" in files:
        kept = d66.opened(files["keep"], lambda path: set(path.read_text().split()))
        full = d66.read.subset(full, lambda r: r["id"] in kept)
    captions, other_order = d66.groups(files[ROW], known), d66.groups(files[ROW], known, d66.r37.flip_ties)
    (stored,), scored = d66.groups(files[RIVAL], known), d66.read.failing_ids(full)
    rows = ({row: d66.places(runs, scored)} for row, runs in ((RIVAL, [stored]), (ROW, captions), (ROW, other_order)))
    ids = sorted(scored, key=d72.cache_pool.order_key)
    tree, no_tree = first_tree(files["features"], stored)
    points, no_points = caption_points(files, captions, ids)
    return Made(d72.Bench(name, full, units, *rows), ids, stored, tree, points), no_tree + no_points


# ---------------------------------------------------------------- the lists

def drives_of(run: list) -> set[str]:
    return {drive for group in run for drive in group}


def versions_of(made: Made) -> tuple[str, ...]:
    """The first cut of behaviour's stored list has two parts, so its groups together are the failing drives of its tree. Two versions if the captions
    saw others."""
    return (ONE,) if drives_of(made.stored) == set(made.ids) else (A, B)


def tree_of(made: Made, version: str) -> tuple[np.ndarray, list[str]]:
    """Version a has the scored failing drives only."""
    features, ids = made.tree
    kept = [i for i, drive in enumerate(ids) if version != A or drive in set(made.ids)]
    return features[kept], [ids[i] for i in kept]


def still_scored(run: list, scored: list[str]) -> list:
    """Drives that are not scored leave, empty groups go, and the rest is sorted by size again. Equal sizes keep their order."""
    cut = [[drive for drive in group if drive in set(scored)] for group in run]
    return sorted(filter(None, cut), key=len, reverse=True)


def own_list(made: Made, version: str) -> list | None:
    """Behaviour's own kind of list: the stored one, or in version a made again by the recipe."""
    if version != A:
        return made.bench.stored[RIVAL]
    return [d72.stored_recipe(*tree_of(made, A))] if made.tree else None


def cut_lists(made: Made, version: str, counts: list[int], rule=d72.cut_once) -> list | None:
    """Way 1: behaviour's tree cut once, one list for each number of groups. None if the tree has no such cut."""
    tree = tree_of(made, version)
    found = {k: rule(*tree, k) for k in set(counts)}
    return None if None in found.values() else [still_scored(found[k], made.ids) for k in counts]


def six_groups(stored: list) -> list | None:
    """The whole cut into six parts, from the stored list alone: the shortest head of the list whose smallest groups are six, separate and complete."""
    for end in range(SIX, len(stored) + 1):
        head = [set(group) for group in stored[:end]]
        parts = [group for group, own in zip(stored, head) if not any(other < own for other in head)]
        if len(parts) == SIX and d72.is_separate(parts) and drives_of(parts) == drives_of(stored):
            return sorted(parts, key=len, reverse=True)
    return None


def six_lists(made: Made) -> list | None:
    """The six groups for every caption run. Equally large ones stand as in the tree's own cut, or without a tree as in the stored list."""
    if made.tree:
        return cut_lists(made, B, [SIX])
    six = six_groups(made.stored)
    return six and [still_scored(six, made.ids)]


def nested_lists(made: Made) -> list | None:
    """Way 2: whole caption groups joined step by step, and the recipe's cuts of that tree."""
    if made.points is None:
        return None
    return [d72.nested_captions([group for group in run if group], points, made.ids) for run, points in zip(made.captions, made.points)]


class Case(NamedTuple):
    """One way in one version: the captions' and behaviour's lists before and after one of them is built again."""
    before: tuple
    after: tuple


def cut_is_right(made: Made, version: str, runs: list, counts: list) -> bool:
    """Check 4 for way 1. After drives have left (version b) a list may have fewer groups."""
    return not any(d72.list_faults(run, None if version == B else k, made.ids) for run, k in zip(runs, counts))


def nested_is_right(made: Made, nested: list) -> bool:
    """Check 4 for way 2: one tree, and whole caption groups only."""
    return all(d72.fits_tree(tall, tall) and all(set(group) <= set(big) or not set(group) & set(big) for group in run for big in tall)
               for run, tall in zip(made.captions, nested))


def way_1_lists(made: Made, version: str) -> tuple[list | None, bool]:
    """Behaviour's rebuilt lists, and whether check 4 finds them right. Without a tree the six groups stand in, and version a has none."""
    if not made.tree and version == A:
        return None, False
    lists, counts = (cut_lists(made, version, made.counts), made.counts) if made.tree else (six_lists(made), [SIX])
    return lists, bool(lists) and cut_is_right(made, version, lists, counts)


def cases_of(made: Made) -> tuple[dict, list[str]]:
    """(way, version) -> its lists, or None if they are not there or not right. Also the versions that fail check 4."""
    cases, failed, nested = {}, [], nested_lists(made)
    whole_groups = bool(nested) and nested_is_right(made, nested)
    for version in versions_of(made):
        own, (cut, separate) = own_list(made, version), way_1_lists(made, version)
        complete = bool(own) and (version != A or drives_of(own[0]) == set(made.ids))
        for way, after, right in ((1, (made.captions, cut), separate), (2, (nested, own), whole_groups)):
            cases[way, version] = Case((made.captions, own), after) if complete and right else None
            if own and all(after) and cases[way, version] is None:
                failed.append(f"check 4: a new list of way {way}{at(version)} is not right")
    return cases, failed


# ---------------------------------------------------------------- the numbers

def places_kept():
    """D66's rule: a group that the cut to the scored drives turned into a copy keeps its place, so nothing may drop it a second time."""
    return patch.object(views, "first_distinct", lambda groups: groups)


class Board:
    """One pool's scores in every draw and in every matched deal."""

    def __init__(self, bench):
        self.bench, self.dealer, self.levels = bench, d72.Dealer(bench), {}
        self.unread = d66.unread(self.dealer.table)

    def lead(self, rows: tuple, metric: str = LOCKED, seed: int = 0) -> np.ndarray:
        row, rival = (self.bench.row(runs, seed)[metric] for runs in rows)
        return row - rival

    def cells(self, case: Case, metric: str = LOCKED) -> dict:
        before, after = self.lead(case.before, metric), self.lead(case.after, metric)
        return {name: d72.summary(values) for name, values in (("L0", before), ("L1", after), ("C", before - after), ("G", before - 2 * after))}

    def dealt(self, runs: list) -> np.ndarray:
        key = tuple(tuple(map(frozenset, run)) for run in runs)
        if key not in self.levels:
            self.levels[key] = self.dealer.row(runs)[LOCKED]
        return self.levels[key]

    def dealt_word(self, rows: tuple) -> str:
        """Do 5% of the matched deals or less give a lead at least as large?"""
        return d63.word(float(d63.shares(self.dealt(rows[0]) - self.dealt(rows[1]), self.lead(rows)[0])))

    def streams_above(self, rows: tuple) -> int:
        return sum(d72.above(d72.summary(self.lead(rows, seed=seed))) for seed in STREAMS)

    def score(self, runs: list) -> tuple[float, float | None]:
        return float(self.bench.row(runs)[LOCKED][0]), None if self.unread else float(self.dealt(runs).mean())


def nothing_moves(board: Board) -> bool:
    """Check 5: the captions' own list in behaviour's place, scored on its own."""
    old, captions = board.bench, board.bench.captions[ROW]
    twin = d72.Bench(old.name, old.whole, old.units, old.stored, old.captions, old.flipped, old.n_draws)
    return not any(np.any(old.row(captions)[metric] - twin.row(captions)[metric]) for metric in d72.METRICS)


def way_above(versions: list) -> bool | None:
    """A way lies above 0 if every version of it does. One version that was read and does not settles it, else one that was not read does (None)."""
    if False in versions:
        return False
    return None if None in versions else True


def joint_word(types: int, above: dict[int, bool | None]) -> str:
    if types < LEAST_TYPES or None in above.values():
        return CANNOT
    ways = [way for way, on in above.items() if on]
    return {0: NEITHER, 1: f"{ONE_WAY} (way {ways[0] if ways else ''})", 2: BOTH}[len(ways)]


def size_word(cells: dict, above: bool) -> str:
    """D72's rule. Whether L1 lies above 0 is the answer that the joint word uses."""
    return d72.word(cells | {"L1": cells["L1"] | {"interval": [1.0 if above else -1.0, cells["L1"]["interval"][1]]}})


def read_case(board: Board, case: Case | None, words: bool, six: bool) -> dict | None:
    """One way in one version. An L1 above 0 that rests on the six groups of the stored list counts as not read."""
    if case is None:
        return None
    cells, streams = board.cells(case), None
    above = d72.above(cells["L1"])
    if words and abs(cells["L1"]["interval"][0]) <= d72.NEAR:
        streams = board.streams_above(case.after)
        above = streams >= ENOUGH
    size = size_word(cells, above)
    return {"cells": cells, "streams": streams, "above": None if six and above else above, "size": size, "clauses": d72.clauses(size, cells, 0),
            "dealt": board.dealt_word(case.after) if words and not board.unread else None}


def way_size(types: int, versions: list) -> str:
    """One size word for a way: both versions must give it, and a pool with too few types gets none."""
    if types < LEAST_TYPES or any(found is None or found["above"] is None for found in versions):
        return CANNOT
    return d72.both_sets([found["size"] for found in versions])


def read_ways(board: Board, made: Made) -> dict:
    """The main lists of both ways, their words and the checks that failed."""
    if not nothing_moves(board):
        raise Stop("check 5: the captions' own list in behaviour's place gives a difference")
    types, (cases, failed) = len(made.bench.units), cases_of(made)
    reads = {(way, version): read_case(board, case, types >= LEAST_TYPES, way == 1 and not made.tree) for (way, version), case in cases.items()}
    by_way = {way: [found for (number, _), found in reads.items() if number == way] for way in WAYS}
    above = {way: way_above([found and found["above"] for found in versions]) for way, versions in by_way.items()}
    return {"types": types, "cases": cases, "failed": failed, "reads": reads, "above": above, "joint": joint_word(types, above),
            "sizes": {way: way_size(types, versions) for way, versions in by_way.items()}, "six": not made.tree}


# ---------------------------------------------------------------- beside the main lists: no word rests on these

def random_joins(made: Made) -> np.ndarray:
    """The score at the point of the caption groups joined at random, 300 times, with the functions and the stream of D72's second reader."""
    old = made.bench
    point = d72.Bench(old.name, old.whole, old.units, {}, {}, {}, 1)
    rng, runs = np.random.default_rng([7275, len(made.ids)]), [[group for group in run if group] for run in made.captions]
    return np.array([point.row([second.nested_union(run, second.random_tree(len(run), rng)) for run in runs])[LOCKED][0] for _ in range(JOINS)])


def side_cases(made: Made, version: str, cases: dict) -> list[tuple]:
    """D72's alternatives A3 and A4 of way 1, the six groups, and both ways on the order-free score: name, lists, score, and what is printed."""
    captions, turned, main, sides = made.captions, made.bench.flipped[ROW], cases[1, version], []
    if made.tree and main:
        own, singles = main.before[1], cut_lists(made, version, made.counts, d72.without_singles)
        other = [d72.other_ties(run) for run in main.after[1]]
        sides = [("way 1 without groups of one drive", singles and Case((captions, own), (captions, singles)), LOCKED, ("L1", "C")),
                 ("way 1 with equally large groups in the opposite order", Case((turned, own), (turned, other)), LOCKED, ("L0", "L1", "C"))]
    if version != A:
        own, six = own_list(made, version), six_lists(made)
        sides.append(("way 1 with the six groups that the stored list holds", six and Case((captions, own), (captions, six)), LOCKED, ("L1", "C")))
    return sides + [(f"way {way} on the order-free score", cases[way, version], FREE, ("L0", "L1")) for way in WAYS if cases[way, version]]


def beside(board: Board, made: Made, cases: dict) -> list[str]:
    lines, joined = [], random_joins(made)
    for version in versions_of(made):
        label, own = VERSION[version], own_list(made, version)
        lines += [f"{label}{name}: " + (parts_shown(board.cells(case, metric), *parts) if case else "no such list")
                  for name, case, metric, parts in side_cases(made, version, cases)]
        if own:
            left = joined - board.bench.row(own)[LOCKED][0]
            lines.append(f"{label}way 2 with the caption groups joined at random, {JOINS} times: L1 {np.median(left):+.3f} in the middle, {left.max():+.3f} at most")
    return lines


# ---------------------------------------------------------------- output

def parts_shown(cells: dict, *names: str) -> str:
    return ", ".join(f"{name} {d62.show(cells[name])}" for name in names)


def score_line(board: Board, made: Made, cases: dict) -> str:
    """Every main score, with its mean over the matched deals in brackets."""
    rows, built = {"captions": made.captions}, "behaviour cut once" if made.tree else "behaviour's six groups"
    for (way, version), case in cases.items():
        if case:
            rows[f"behaviour's list{at(version)}"] = case.before[1]
            rows["captions nested" if way == 2 else built + at(version)] = case.after[way == 1]
    found = {name: board.score(runs) for name, runs in rows.items()}
    why = f"no mean over matched deals, because {board.unread}" if board.unread else f"in brackets the mean over {d72.TRIES:,} matched deals"
    return f"scores, {why}: " + ", ".join(f"{name} {score:.3f}" + (f" ({level:.3f})" if level is not None else "") for name, (score, level) in found.items())


def dealt_text(board: Board, found: dict) -> str:
    if found["dealt"]:
        return f"; L1 {found['dealt']}"
    return "; the matched deal cannot be read for L1, which is no support" if board.unread else ""


def way_lines(board: Board, found: dict, way: int) -> list[str]:
    lines, enough = [WAYS[way]], found["types"] >= LEAST_TYPES
    mine = {version: read for (number, version), read in found["reads"].items() if number == way}
    for version, read in mine.items():
        lines.append(f"  {VERSION[version]}" + (parts_shown(read["cells"], "L0", "L1", "C") + (dealt_text(board, read) if enough else "") if read else "not read"))
    clauses = [f"{VERSION[version]}{clause}" for version, read in mine.items() if read for clause in read["clauses"]]
    return [*lines, f"  size word: {'; '.join([found['sizes'][way], *(clauses if found['sizes'][way] != CANNOT else [])])}"]


def joint_line(found: dict) -> str:
    close = [f"way {way}{at(version)} in {read['streams']} of {len(STREAMS)} streams"
             for (way, version), read in found["reads"].items() if read and read["streams"] is not None]
    six = ", way 1 read with six groups" if found["six"] else ""
    return f"joint word: {found['joint']}{six}" + (f" (close to the line, above 0: {', '.join(close)})" if close else "")


def report(name: str, line: str, board: Board, made: Made, failed: list[str]) -> str:
    found = read_ways(board, made)
    lines = [f"groups in a caption run: {min(made.counts)} to {max(made.counts)}", *(f"failed {reason}" for reason in failed + found["failed"]),
             score_line(board, made, found["cases"]), *way_lines(board, found, 1), *way_lines(board, found, 2)]
    if found["types"] >= LEAST_TYPES:
        lines += ["beside the main lists, no word rests on these", *(f"  {side}" for side in beside(board, made, found["cases"]))]
    return "\n".join([f"{name}: {line}, as in the comparison table", *(f"  {text}" for text in [*lines, joint_line(found)])])


def same_as_d66(board: Board, as_read: dict) -> None:
    """Check 1, second half: the pool that D73 opened gives the lead that passed D66's gate."""
    bench = board.bench
    mine = d72.summary(board.lead((bench.captions[ROW], bench.stored[RIVAL])))
    if max(abs(a - b) for a, b in zip((mine["point"], *mine["interval"]), (as_read["delta"], *as_read["interval"]))) > d72.CHECK_TOL:
        raise Stop("check 1: the printed lead does not come out again")


def pool_text(name: str, files: dict, found: dict | None) -> str:
    if found is None:
        return d66.with_gone(f"{name}: stopped, nothing is printed. check 1: D66's part above did not finish on this pool", files)
    made, failed = read_made(name, files)
    with places_kept():
        board = Board(made.bench)
        same_as_d66(board, found["as_read"])
        text = report(name, found["line"], board, made, failed)
    compared = d66.paths_of({key: files[key] for key in (ROW, RIVAL, "features", "texts", "mapping")})  # a check can fail because of any of them
    return f"{text}\n  files of the failed checks: {', '.join(compared)}" if "\n  failed check" in text else text


def d66_part(tfpp: Path, dev: Path) -> list[dict | None]:
    """D66's own main prints its text. What its reader found is kept for each pool, None where it stopped."""
    kept, reader = [], d66.read_pool

    def keeping(files: dict, table_line: str) -> dict:
        kept.append(None)
        kept[-1] = reader(files, table_line)
        return kept[-1]
    with patch.object(d66, "read_pool", keeping):
        d66.main(tfpp, dev)
    return kept


def d75_part(tfpp: Path, dev: Path, kept: list[dict | None]) -> None:
    """A plan of its own, last, so that no fault in it can take anything from the text above."""
    try:
        more = more_files(tfpp, dev)
        pools = {name: (files | more[name], found) for (name, (files, _)), found in zip(d66.test_pools(tfpp, dev).items(), kept, strict=True)}
        d72.load_module("d73_d75_run", REPO / "results/h21/d75-log-rival-test-pools/run.py").main(tfpp, dev, pools)
    except Exception as error:
        print(f"D75: stopped. {type(error).__name__}, its message is withheld because it could hold a name", flush=True)


def main(tfpp: Path, dev: Path) -> None:
    kept, more = d66_part(tfpp, dev), more_files(tfpp, dev)
    print("D73: the same three leads when both lists are built by one rule. L0 is the lead before, L1 the lead that is left, C what moves.\n", flush=True)
    for (name, (files, _)), found in zip(d66.test_pools(tfpp, dev).items(), kept, strict=True):
        try:
            text = pool_text(name, files | more[name], found)
        except Stop as reason:
            text = d66.with_files(f"{name}: stopped, nothing is printed. {reason}", files | more[name])
        except Exception as error:  # its message could hold a route or a name
            text = d66.with_files(f"{name}: stopped, nothing is printed. {type(error).__name__}, its message is withheld because it could hold a name",
                                  files | more[name])
        print(text, end="\n\n", flush=True)
    d75_part(tfpp, dev, kept)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*map(Path, sys.argv[1:]))
