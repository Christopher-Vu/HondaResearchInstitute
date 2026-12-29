"""D76 (post hoc): how many failing pairs, failure types and traffic seeds does a clean answer need? On made-up pools only.

Protocol docs/research/experiments/d76-price-of-a-clean-answer/protocol.md (a050160c, repaired in 7ea147d2), committed before this file. Pools,
lists, matched shuffles and pair draws are D67's, D69's, D66's, D63's and score_views.py's own, imported. The data files opened are the test pools'
route manifest and, for the check, the stored totals of D67 and D69.

    export OMP_NUM_THREADS=1 PYTHONPATH=src; D=results/h21/d76-price-of-a-clean-answer
    python $D/run.py check FOLDER      # the four checks that must hold first, and a forecast in minutes
    python $D/run.py work FOLDER 0     # every second part that is missing; the other half with 1, side by side
    python $D/run.py write FOLDER      # results.json and the tables, once all parts are there

FOLDER lies outside the repository and holds one file a part. A part prints that it is done and no count.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from functools import lru_cache
from itertools import product
from math import prod
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
spec = importlib.util.spec_from_file_location("d76_d69_run", HERE.parent / "d69-smallest-usable-test/run.py")
d69 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d69
spec.loader.exec_module(d69)
d67, d63, d66, views = d69.d67, d69.d63, d69.d66, d69.views

PAIRS = (20, 40, 60, 80, 100, 120, 160, 200, 240, 320, 400)
DESIGNS = ((1, 2), (6, 2), (1, 5), (3, 5), (6, 5), (1, 10), (6, 10))  # seeds, types
NOT_RUN = {(1, 5, 20), (1, 10, 20), (1, 10, 40), (6, 10, 20)}
STRENGTHS, KNOWN = ("none", "weak", "strong"), (0, 0.3, 0.6)
MAIN, BY_DRIVE, SAME_PAIRS, NESTED, MORE, ONE = range(6)
LINES = {BY_DRIVE: "by drive", SAME_PAIRS: "same pairs", NESTED: "nested lists", MORE: "more other failures", ONE: "one grouping"}
SIDE_DESIGN, SIDE_PAIRS = (6, 5), (40, 80, 160, 240)
TRIES, BLOCK, DEALS, PLANTING, HALF, LINKS = 1000, 250, 199, 400, 200, np.linspace(0, 1, 11)
GOAL, OWN_PAIR, COUNTED_SHARE, SLOTS, RUNS = 0.05, 0.6, 0.4, views.AXIS_BUDGET, d67.read.RUNS
POOL_STREAM = {(False, False): 1, (False, True): 3, (True, False): 8, (True, True): 9}  # more other failures, planting
LIKE = {"seeds 27 to 31": (7, 40, 315, 5, 1), "seeds 27 to 29": (5, 27, 188, 3, 1), "seeds 30 and 31": (5, 33, 127, 2, 1)}


# ---------------------------------------------------------------- the grid and its random numbers

class Cell(NamedTuple):
    line: int
    seeds: int
    types: int
    pairs: int

    @property
    def size(self) -> tuple[int, int, int]:
        return self[1:]

    @property
    def shape(self) -> tuple:
        """D67's order: types, pairs behind them, failing drives, seeds, copies of every road. Repair 1 sets the failing drives."""
        types, pairs, as_d69, seeds, copies = d69.shape(*self.size)
        return types, pairs, as_d69 if self.line == MORE else round(pairs * drives_a_pair(seeds) / COUNTED_SHARE), seeds, copies

    @property
    def stream(self) -> int:
        return MAIN if self.line == ONE else self.line

    def pool(self, attempt: int, root: int, planting: bool = False) -> tuple:
        rng = np.random.default_rng([root, POOL_STREAM[self.line == MORE, planting], *self.size, attempt])
        model, units = d69.made_up_pool(rng, self.shape)
        return MadeUpPool(model, units, self.shape[4]), rng


def drives_a_pair(seeds: int) -> float:
    """The mean number of failing drives of a failing pair, if a drive fails with a chance from Beta(0.8, 0.9)."""
    return seeds * (8 / 17) / (1 - prod((0.9 + i) / (1.7 + i) for i in range(seeds)))


GRID = [Cell(MAIN, *design, pairs) for design in DESIGNS for pairs in PAIRS if (*design, pairs) not in NOT_RUN]
SIDES = [Cell(line, *SIDE_DESIGN, pairs) for line in LINES for pairs in SIDE_PAIRS]


# ---------------------------------------------------------------- the score, for many lists and draws at once

@lru_cache(maxsize=2)
def pair_draws(copies: int) -> tuple[dict, np.ndarray]:
    """score_views.py's own 2,000 draws (seed 0) as (pair, draw), and the place of every pair. Draw 0 is the pool as it stands."""
    names = [f"{pair}.{copy}" for named in d67.TYPES.values() for pair in named for copy in range(copies)]
    pool = views.build_pool({"": views.Model("", [{"pair": name} for name in names])}, views.DRAWS, 0)
    return {name: place for place, name in enumerate(names)}, pool.weights[""].T.astype(np.float32)


class MadeUpPool:
    """The failing drives of one pool as numbers. The pairs of the counted types come first, type by type."""

    def __init__(self, model, units: list[str], copies: int):
        self.whole, self.model, self.units = model, d67.read.subset(model, lambda route: route["failed"]), units
        routes, place = self.model.routes, {unit: n for n, unit in enumerate(units)}
        label = {r["pair"]: place[r["practice_gaps"][0]] for r in routes if r["practice_gaps"] and r["practice_gaps"][0] in place}
        self.pairs = [*sorted(label, key=label.get), *(pair for pair in dict.fromkeys(r["pair"] for r in routes) if pair not in label)]
        column = {pair: n for n, pair in enumerate(self.pairs)}
        self.index = {r["id"]: n for n, r in enumerate(routes)}
        self.pair = np.array([column[r["pair"]] for r in routes])
        self.counted = np.array([bool(r["practice_gaps"]) and r["pair"] in label for r in routes])
        self.labels = np.array([label[pair] for pair in self.pairs[:len(label)]])
        self.hits = np.bincount(self.pair[self.counted], minlength=len(label)).astype(np.float32)
        self.copies = copies

    def drives_by_place(self, runs: list) -> tuple[np.ndarray, np.ndarray]:
        """(place of a list, pair): all drives, and those with the object of a counted type."""
        groups = [(n * SLOTS + place, group) for n, run in enumerate(runs) for place, group in enumerate(run)]
        slot = np.repeat([at for at, _ in groups], [len(group) for _, group in groups])
        drive = np.fromiter((self.index[route] for _, group in groups for route in group), int, len(slot))
        key, wide = slot * len(self.pairs) + self.pair[drive], len(runs) * SLOTS * len(self.pairs)
        every, counted = (np.bincount(found, minlength=wide).reshape(-1, len(self.pairs)).astype(np.float32)
                          for found in (key, key[self.counted[drive]]))
        return every, counted[:, :len(self.labels)]

    def in_draws(self, every: np.ndarray, counted: np.ndarray, only_real: bool = False) -> np.ndarray:
        """(list, draw): each list's score in every draw of pairs."""
        place, weights = pair_draws(self.copies)
        weights = weights[[place[pair] for pair in self.pairs]] if not only_real else np.ones((len(self.pairs), 1), np.float32)
        ends = np.searchsorted(self.labels, np.arange(len(self.units) + 1))
        parts = [slice(*pair) for pair in zip(ends, ends[1:])]
        return ranked_match((counted[:, part] @ weights[part] for part in parts), every @ weights, [self.hits[part] @ weights[part] for part in parts])

    def in_deals(self, every: np.ndarray, counted: np.ndarray, dealt: np.ndarray) -> np.ndarray:
        """(list, deal): each list's score with every deal's types. dealt is (deal, pair)."""
        hot = [(dealt.T == unit).astype(np.float32) for unit in range(len(self.units))]
        return ranked_match((counted @ mine for mine in hot), every.sum(1)[:, None], [self.hits @ mine for mine in hot])

    def deals(self, rng) -> tuple[bool, np.ndarray]:
        """If the matched shuffle can read this pool (D66's rule), and the types of the pairs: as they are, then in 199 shuffles."""
        table = d63.Table(self.model, {}, self.units)
        place = {pair: n for n, pair in enumerate(table.pairs)}
        dealt = np.vstack([table.labels[None], table.deal(d63.MATCHED, DEALS, rng)])
        return d66.unread(table) is None, dealt[:, [place[pair] for pair in self.pairs[:len(self.labels)]]]


def ranked_match(shared, groups: np.ndarray, gaps: list[np.ndarray]) -> np.ndarray:
    """The study's locked score. Drives by (place, draw): in both group and type (one array a type), in the group, and by (draw) in the type."""
    total = 0.0
    for both, gap in zip(shared, gaps):
        overlap = np.divide(both, np.maximum(groups + gap - both, 1), dtype=float).reshape(-1, SLOTS, both.shape[1])
        best = np.zeros(overlap[:, 0].shape)
        for place in range(SLOTS):
            np.maximum(best, overlap[:, place], out=best)
            total += best
    return total / (SLOTS * len(gaps))


def middles(scores: np.ndarray, rows: list) -> np.ndarray:
    """(row, draw): the median over each row's own lists."""
    ends = np.cumsum([0, *map(len, rows)])
    return np.stack([np.median(scores[a:b], axis=0) for a, b in zip(ends, ends[1:])])


def measured(pool: MadeUpPool, rows: list, against: list[tuple[int, int]], rng=None) -> dict:
    """Every wanted lead (first row, second row) with both ends of its interval and its share among the matched shuffles."""
    counts = pool.drives_by_place([run for row in rows for run in row])
    each_list = pool.in_draws(*counts)
    score = middles(each_list, rows)
    found = [views.contrast(score[a], score[b]) for a, b in against]
    out = {"leads": np.array([[lead["delta"], *lead["interval"]] for lead in found]), "scores": score[:, 0], "lists": each_list[:, 0]}
    if rng is not None:
        out["readable"], dealt = pool.deals(rng)
        shuffled = middles(pool.in_deals(*counts, dealt), rows)
        out["shares"] = np.array([float(d63.shares(shuffled[a, 1:] - shuffled[b, 1:], shuffled[a, 0] - shuffled[b, 0])) for a, b in against])
    return out


# ---------------------------------------------------------------- texts and lists

def whole_pairs(model, rng, link: float, numbers: np.ndarray | None = None) -> dict[str, str]:
    """What each failing drive is known by. A known pair gives its type to all its drives with the object. `numbers` stand in for the row's own."""
    pairs = list(dict.fromkeys(r["pair"] for r in model.routes if r["failed"] and r["practice_gaps"]))
    numbers = rng.random(len(pairs)) if numbers is None else numbers
    known = {pair for pair, number in zip(pairs, numbers) if number < link}
    return {r["id"]: r["practice_gaps"][0] if r["practice_gaps"] and r["pair"] in known else r["pair"] if rng.random() < OWN_PAIR else r["id"]
            for r in model.routes if r["failed"]}


def lists_of(model, names: dict[str, str], rng, line: int = MAIN) -> list:
    """Six lists from one set of texts, by D67's functions."""
    with patch.object(d67, "shared_names", lambda *_: names):
        if line == NESTED:
            return [d67.rival_list(model, rng, 0, True, 0) for _ in range(RUNS)]
        return d67.caption_row(model, rng, 0, True)[:1 if line == ONE else RUNS]


def texts_of(model, rng, link: float, line: int, numbers: np.ndarray | None = None) -> dict[str, str]:
    return d67.shared_names(model, rng, link, OWN_PAIR) if line == BY_DRIVE else whole_pairs(model, rng, link, numbers)


def made_rows(cell: Cell, model, planted: list, attempt: int, root: int, again: bool = False) -> list:
    """Rows 0 to 2, 3 to 5 and 6 to 8 of the plan, or rows 0 to 5 with all groups drawn a second time. A link that does not exist stands in as 100%."""
    links, numbers = [*KNOWN, *KNOWN, *(1.0 if link is None else link for link in planted)][:6 if again else 9], None
    if cell.line == SAME_PAIRS:
        numbers = np.random.default_rng([root, 2, cell.stream, *cell.size, attempt, 9]).random(len(model.routes))
    rows = []
    for row, link in enumerate(links):
        rng = np.random.default_rng([root, 2, cell.stream, *cell.size, attempt, row])
        names = texts_of(model, rng, link, cell.line, numbers)
        rows.append(lists_of(model, names, np.random.default_rng([root, 5, *cell.size, attempt, row]) if again else rng, cell.line))
    return rows


# ---------------------------------------------------------------- one try, one planting pool, one try of the likeness check

AGAINST = [(0, 3), (1, 4), (2, 5), (6, 3), (7, 4), (8, 5)]  # part 1 at the three strengths, then part 2


def one_try(cell: Cell, planted: list, attempt: int, root: int = 76) -> dict:
    pool, rng = cell.pool(attempt, root)
    out = measured(pool, made_rows(cell, pool.model, planted, attempt, root), AGAINST, rng)
    lucky = cell.line == MAIN and attempt < BLOCK
    out["again"] = second_leads(cell, pool, planted, attempt, root) if lucky else np.full(3, np.nan)
    return {key: out[key] for key in ("leads", "shares", "readable", "scores", "again")} | {"counted": pool.hits.sum(), "failing": len(pool.pair)}


def second_leads(cell: Cell, pool: MadeUpPool, planted: list, attempt: int, root: int) -> np.ndarray:
    """The leads of part 1 with the same pool and texts, and all groups drawn again."""
    score = point_scores(pool, made_rows(cell, pool.model, planted, attempt, root, again=True))[0]
    return score[:3] - score[3:]


def point_scores(pool: MadeUpPool, rows: list) -> tuple[np.ndarray, np.ndarray]:
    """Each row's score, and that of its first list alone, on the pool as it stands."""
    each_list = pool.in_draws(*pool.drives_by_place([run for row in rows for run in row]), only_real=True)
    return middles(each_list, rows)[:, 0], each_list[np.cumsum([0, *map(len, rows[:-1])]), 0]


def planting_pool(cell: Cell, number: int, root: int = 76) -> dict:
    """One row at eleven links, all from the same random stream: its score with six lists and with its first list alone."""
    pool, _ = cell.pool(number, root, planting=True)
    rows = []
    for link in LINKS:
        rng = np.random.default_rng([root, 4, cell.stream, *cell.size, number])
        rows.append(lists_of(pool.model, texts_of(pool.model, rng, link, cell.line), rng, cell.line))
    return dict(zip(("six", "first"), point_scores(pool, rows)))


def like_try(number: int, attempt: int, root: int = 76) -> dict:
    shape = list(LIKE.values())[number]
    pool = MadeUpPool(*d69.made_up_pool(np.random.default_rng([root, 6, number, attempt]), shape), shape[4])
    rows = []
    for row, link in enumerate((*KNOWN, *KNOWN)):
        rng = np.random.default_rng([root, 7, number, attempt, row])
        rows.append(lists_of(pool.model, whole_pairs(pool.model, rng, link), rng))
    out = measured(pool, rows, AGAINST[:3])
    return {"leads": out["leads"], "scores": out["scores"], "list_spread": out["lists"].reshape(len(rows), RUNS).std(1),
            "counted": pool.hits.sum(), "always": (pool.hits == shape[3]).sum(), "failing": len(pool.pair)}


# ---------------------------------------------------------------- planting

def planted_links(mean_scores: np.ndarray) -> list[float | None]:
    """The first row's link for a lead of 0.05 over a second row with each strength's link, read off straight lines. None: 100% does not reach it."""
    rising = np.maximum.accumulate(mean_scores)
    goals = np.interp(KNOWN, LINKS, rising) + GOAL
    return [float(np.interp(goal, rising, LINKS)) if goal <= rising[-1] else None for goal in goals]


def curve(cell: Cell, folder: Path) -> np.ndarray:
    """The mean score at the eleven links. Same pairs and one grouping read the main line's planting pools."""
    source = cell._replace(line=MAIN) if cell.line in (SAME_PAIRS, ONE) else cell
    return np.concatenate([loaded(folder, f"plant {names(source)} {half}")["first" if cell.line == ONE else "six"] for half in range(2)]).mean(0)


# ---------------------------------------------------------------- parts: one file each

def names(cell: Cell) -> str:
    return " ".join(map(str, cell))


@lru_cache
def program_sha() -> str:
    """Of all that makes numbers, so that a change to the tables below does not throw the parts away."""
    return hashlib.sha256(Path(__file__).read_text().split("# " + "-" * 64 + " the reading")[0].encode()).hexdigest()


def stages() -> list[list[str]]:
    """The names of all parts. A stage's parts need only earlier stages, the check first."""
    like = [f"like {number} {block}" for number in range(len(LIKE)) for block in range(TRIES // BLOCK)]
    planting = [cell for cell in [*GRID, *SIDES] if cell.line not in (SAME_PAIRS, ONE)]
    plant = [f"plant {names(cell)} {half}" for cell in planting for half in range(PLANTING // HALF)]
    count = [f"count {names(cell)} {block}" for cell in [*GRID, *SIDES] for block in range(TRIES // BLOCK)]
    return [like, plant, count]


def file_of(folder: Path, part: str) -> Path:
    return folder / (part.replace(" ", "-") + ".npz")


def loaded(folder: Path, part: str) -> dict:
    with np.load(file_of(folder, part)) as found:
        if str(found["program"]) != program_sha():
            sys.exit(f"{part} was made by another version of this program")
        return {key: found[key] for key in found.files if key != "program"}


def tries_of(part: str, folder: Path) -> list[dict]:
    kind, *numbers = part.split()
    *where, block = map(int, numbers)
    if kind == "like":
        return [like_try(*where, attempt) for attempt in range(block * BLOCK, (block + 1) * BLOCK)]
    if kind == "plant":
        return [planting_pool(Cell(*where), number) for number in range(block * HALF, (block + 1) * HALF)]
    planted = planted_links(curve(Cell(*where), folder))
    return [one_try(Cell(*where), planted, attempt) for attempt in range(block * BLOCK, (block + 1) * BLOCK)]


def run_part(part: str, folder: Path) -> None:
    tries = tries_of(part, folder)
    unfinished = folder / f"unfinished-{file_of(folder, part).name}"
    np.savez_compressed(unfinished, program=program_sha(), **{key: np.array([one[key] for one in tries]) for key in tries[0]})
    unfinished.rename(file_of(folder, part))


def work(folder: Path, half: int) -> None:
    """Every second part that is missing. The other process makes the rest, and a stage starts when the stage before it is there."""
    require_check(folder)
    ready: list[str] = []
    for stage in stages():
        while missing := [part for part in ready if not file_of(folder, part).exists()]:
            print(f"waiting for {len(missing)} parts of the other process", flush=True)
            time.sleep(15)
        for part in stage[half::2]:
            if not file_of(folder, part).exists():
                start = time.monotonic()
                run_part(part, folder)
                print(f"{part}: done, {time.monotonic() - start:.0f} s", flush=True)
        ready = stage


# ---------------------------------------------------------------- the checks that must hold first

D67_COUNTS = {"A": (23, 0, 25), "B": (372, 0, 26), "C": (37, 0, 34), "D": (548, 0, 30), "E": (572, 0, 587), "F": (573, 0, 563)}
D69_CELL, D69_YES = "6 seeds, 5 types, 40 pairs", [43, 620, 793, 799]


def d67_try(attempt: int) -> dict:
    rng = np.random.default_rng([67, 3, 0, attempt])
    model, units = d67.made_up_pool(rng, *d67.GRID[0])
    pool = MadeUpPool(model, units, d67.GRID[0][4])
    lists = [d67.both_lists(pool.model, np.random.default_rng([67, 4, 0, n, attempt]), made) for n, made in enumerate(d67.COLUMNS.values())]
    return as_captions_and_rival(pool, lists, rng)


def d69_try(attempt: int) -> dict:
    number, wanted = list(d69.SHAPES).index(D69_CELL), d69.SHAPES[D69_CELL]
    rng = np.random.default_rng([69, 0, number, 0, attempt])
    pool = MadeUpPool(*d69.made_up_pool(rng, wanted), wanted[4])
    lists = [d67.both_lists(pool.model, np.random.default_rng([69, 1, number, n, attempt]), (link, 0, d69.ROUTES, d69.PEELS))
             for n, link in enumerate(d69.LINKS)]
    return as_captions_and_rival(pool, lists, rng)


def as_captions_and_rival(pool: MadeUpPool, lists: list[tuple], rng) -> dict:
    rows = [row for captions, rival in lists for row in (captions, [rival])]
    return measured(pool, rows, [(n, n + 1) for n in range(0, len(rows), 2)], rng)


def line_a() -> dict:
    """D67's stored cell, with its own random numbers, through this file's scorer, interval, shuffle and counter."""
    tries = [d67_try(attempt) for attempt in range(d67.TRIES)]
    leads, shares, readable = (np.array([one[key] for one in tries]) for key in ("leads", "shares", "readable"))
    stored, counts = json.loads(d67.RESULTS.read_text())["0"], {}
    for n, column in enumerate(D67_COUNTS):
        counts[column] = tuple(int(found.sum()) for found in (leads[:, n, 1] > 0, leads[:, n, 2] < 0, (shares[:, n] <= d63.LEVEL) & readable))
    means = leads[:, :, 0].mean(0)
    return {"counts": counts, "unreadable": int((~readable).sum()), "largest gap of a mean lead": max(
        abs(mean - stored[column]["mean_lead"]) for mean, column in zip(means, counts)),
        "holds": counts == D67_COUNTS == {column: (stored[column]["captions"], stored[column]["rival"], stored[column]["matched_yes"]) for column in counts}
        and bool(readable.all()) and all(abs(mean - stored[column]["mean_lead"]) < 1e-9 for mean, column in zip(means, counts))}


def line_b() -> dict:
    tries = [d69_try(attempt) for attempt in range(d69.TRIES)]
    yes = (np.array([one["shares"] for one in tries]) <= d63.LEVEL).sum(0).tolist()
    unreadable = sum(not one["readable"] for one in tries)
    stored = json.loads(d69.RESULTS.read_text())[D69_CELL]
    return {"yes": yes, "unreadable": unreadable, "holds": yes == D69_YES == stored["yes"] and unreadable == 0 and not stored["no_reading"]}


def line_c(cells: list[Cell]) -> dict:
    """Leads and both ends beside H29's own reader, on two pools of every cell. 90% stands in for the links that are not planted yet."""
    gap = 0.0
    for cell, attempt in product(cells, range(2)):
        pool, _ = cell.pool(attempt, 7600)
        rows = made_rows(cell, pool.model, [0.9] * 3, attempt, 7600)
        mine, weighted = measured(pool, rows, AGAINST)["leads"], d67.read.weighted(pool.whole)
        for (a, b), lead in zip(AGAINST, mine):
            theirs = d67.read.lead(weighted, rows[a], rows[b], pool.units)
            gap = max(gap, *np.abs(lead - [theirs["delta"], *theirs["interval"]]))
    return {"leads": 2 * len(AGAINST) * len(cells), "largest gap": float(gap), "holds": bool(gap <= 1e-12)}


def names_a_type(model, names_of: dict[str, str]) -> dict[str, set]:
    """For every pair that fails with the object: if its drives with the object name their type."""
    found: dict[str, set] = {}
    for r in model.routes:
        if r["practice_gaps"]:
            found.setdefault(r["pair"], set()).add(names_of[r["id"]] == r["practice_gaps"][0])
        elif names_of[r["id"]] not in (r["pair"], r["id"]):
            sys.exit("a drive without the object names a type")
    return found


def line_d() -> dict:
    cell, holds = Cell(MAIN, 6, 5, 40), []
    for attempt in range(20):
        pool, _ = cell.pool(attempt, 7601)
        known = [names_a_type(pool.model, whole_pairs(pool.model, np.random.default_rng([7602, attempt]), link)) for link in (0, 0.3, 1)]
        rows = made_rows(cell, pool.model, [0.9] * 3, attempt, 7601)
        same, forth, back = measured(pool, rows, [(1, 1), (6, 3), (3, 6)])["leads"]
        holds.append(all(said == {False} for said in known[0].values()) and all(said == {True} for said in known[2].values())
                     and all(len(said) == 1 for said in known[1].values()) and len(set.union(*known[1].values())) == 2
                     and not same.any() and bool(np.abs(forth + back[[0, 2, 1]]).max() < 1e-12))
    return {"pools": len(holds), "holds": all(holds)}


def seconds(work_once, times: int) -> float:
    start = time.monotonic()
    for number in range(times):
        work_once(number)
    return (time.monotonic() - start) / times


def forecast() -> dict[str, float]:
    """Minutes on two processes, from a few tries with test numbers. It prints seconds and no count."""
    out = {"like": sum(seconds(lambda n, pool=pool: like_try(pool, n, 7603), 3) for pool in range(len(LIKE))) * TRIES}
    for line, cells in ((line, [cell for cell in [*GRID, *SIDES] if cell.line == line]) for line in (MAIN, *LINES)):
        tries = sum(seconds(lambda n, cell=cell: one_try(cell, [0.9] * 3, BLOCK + n, 7603), 2) for cell in cells) * TRIES
        plants = 0 if line in (SAME_PAIRS, ONE) else sum(seconds(lambda n, cell=cell: planting_pool(cell, n, 7603), 1) for cell in cells) * PLANTING
        out[LINES.get(line, "main grid")] = tries + plants
    out["luck of the groups"] = sum(seconds(lambda n, cell=cell: one_try(cell, [0.9] * 3, n, 7603), 1) for cell in GRID) * BLOCK - out["main grid"] * BLOCK / TRIES
    minutes = {name: round(max(time_, 0) / 120, 1) for name, time_ in out.items()}
    return minutes | {"together": round(sum(minutes.values()), 1)}


def check(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    found: dict = {"program": program_sha()}
    for name, line in (("a", line_a), ("b", line_b), ("c", lambda: line_c([*GRID, *SIDES])), ("d", line_d)):
        found[name] = line()
        print(name, found[name], flush=True)
        if not found[name]["holds"]:
            sys.exit(f"line {name} does not hold, so nothing further runs")
    found["forecast in minutes"] = forecast()
    print(found["forecast in minutes"])
    (folder / "check.json").write_text(json.dumps(found, indent=1) + "\n")


def require_check(folder: Path) -> dict:
    path = folder / "check.json"
    found = json.loads(path.read_text()) if path.exists() else {}
    if found.get("program") != program_sha() or not all(found.get(line, {}).get("holds") for line in "abcd"):
        sys.exit("the check has not been run with this program, so no other part runs")
    return found


# ---------------------------------------------------------------- the reading: counts, as the plan fixes them

NEAR, ENOUGH, HONEST, LINE, SLACK = 0.03, 800, 930, 80, 1e-12
AT_LINE, AT_COVERAGE_LINE, OFF_GOAL, HALF_LEVEL = (775, 824), (914, 945), 0.002, 0.025
RULES = {"review": ("clean", "found"), "looser reading": ("looser", "found"), "honest interval": ("yardstick", "yardstick"),
         "lead at exactly 0.05": ("clean", "found_at_goal"), "matched shuffle": (None, "yes"),
         "part 1 alone": ("clean", None), "part 2 alone": (None, "found")}  # the last two were added after the run, for the table
ABOVE, MIXED, BELOW = "above 80 at every strength", "above 80, but not at every strength", "80 or fewer"
KEEPS, MORE_PAIRS, NONE_HONEST, NO_SIZE = ("the interval keeps its promise there", "an honest answer needs more pairs", "no size that was run is honest",
                                           "no size to read")
# H28's printed numbers, as the plan's table gives them: half widths of the real lead, spread and half width without knowledge, lift, and the rest.
REAL = {"seeds 27 to 31": {"half_widths": (0.0400, 0.0389), "spread": 0.0129, "half_width_none": 0.0349, "lift": 0.053, "drives_a_pair": 135 / 40, "share": 0.43},
        "seeds 27 to 29": {"half_widths": (0.0576, 0.0515), "spread": 0.0192, "half_width_none": 0.0481, "lift": 0.053, "drives_a_pair": 66 / 27, "share": 0.35},
        "seeds 30 and 31": {"half_widths": (0.0529, 0.0569), "spread": 0.0185, "half_width_none": 0.0462, "lift": 0.075, "drives_a_pair": 50 / 33, "share": 0.39}}
REAL_LIFTS, REAL_LIFT = (0.043, 0.094), 0.061


def near_zero(low: np.ndarray, high: np.ndarray) -> np.ndarray:
    return (low >= -NEAR - SLACK) & (high <= NEAR + SLACK)


def no_longer(low: np.ndarray, high: np.ndarray) -> np.ndarray:
    return (high - low) / 2 <= NEAR + SLACK


def above_zero(low: np.ndarray) -> np.ndarray:
    return low > SLACK


def coverage(low: np.ndarray, high: np.ndarray, truth: float) -> dict[str, int]:
    above, below = low > truth + SLACK, high < truth - SLACK
    return {"covered": int((~above & ~below).sum()), "interval_above_truth": int(above.sum()), "interval_below_truth": int(below.sum())}


def both_kinds(lead: np.ndarray, low: np.ndarray, high: np.ndarray, share: np.ndarray, readable: np.ndarray, truth: float) -> dict:
    """What parts 1 and 2 have in common. The middle of the interval was added after the run, to see why it misses a lead."""
    spread, half = float(lead.std()), float((high - low).mean() / 2)
    return {"mean_lead": float(lead.mean()), "spread": spread, "half_width": half, "half_width_over_spread": half / (1.96 * spread),
            "middle_minus_lead": float(((low + high) / 2 - lead).mean()),
            **coverage(low, high, truth), "yardstick_covered": coverage(lead - 1.96 * spread, lead + 1.96 * spread, truth)["covered"],
            "yes": int(((share <= d63.LEVEL) & readable).sum()), "yes_half": int(((share <= HALF_LEVEL) & readable).sum())}


def no_lead(lead, low, high, share, readable, again) -> dict:
    out = both_kinds(lead, low, high, share, readable, 0.0)
    reach = 1.96 * lead.std()
    out |= {"clean": int(near_zero(low, high).sum()), "looser": int(no_longer(low, high).sum()),
            "yardstick": int(near_zero(lead - reach, lead + reach).sum()), "kept_margin": float(np.sort(np.maximum(np.abs(low), np.abs(high)))[ENOUGH - 1])}
    out |= {f"{key}_95": d63.interval(out[key], len(lead)) for key in ("clean", "looser")}
    if (lucky := np.isfinite(again)).any():
        luck = float(((lead[lucky] - again[lucky]) ** 2).mean() / 2)
        out |= {"luck_share": luck / float(lead.var()), "luck_reach": 3.24 * luck ** 0.5}
    return out


def planted_lead(lead, low, high, share, readable, link: float | None) -> dict:
    """Not reachable counts as not found, in every way of counting."""
    truth = float(lead.mean())
    out = both_kinds(lead, low, high, share, readable, truth) | {"link": link, "off_goal": abs(truth - GOAL) > OFF_GOAL}
    out |= {"found": int(above_zero(low).sum()), "found_at_goal": int(above_zero(low + GOAL - truth).sum()),
            "yardstick": int(above_zero(lead - 1.96 * lead.std()).sum())}
    out |= {} if link is not None else dict.fromkeys(("found", "found_at_goal", "yardstick", "yes", "yes_half"), 0)
    return out | {"found_95": d63.interval(out["found"], len(lead))}


def cell_counts(tries: dict, planted: list) -> dict:
    lead, low, high = np.moveaxis(tries["leads"], 2, 0)
    readable, scores = tries["readable"], tries["scores"][:, :6].mean(0)
    column = lambda n: (lead[:, n], low[:, n], high[:, n], tries["shares"][:, n], readable)
    lifts = (scores[:3] + scores[3:]) / 2
    return {"readable": int(readable.sum()), "share_of_counted_types": float((tries["counted"] / tries["failing"]).mean()),
            "lift": (lifts - lifts[0]).tolist(), "none_alone": float(lifts[0]),
            "no_lead": [no_lead(*column(n), tries["again"][:, n]) for n in range(3)],
            "lead": [planted_lead(*column(3 + n), planted[n]) for n in range(3)]}


# ---------------------------------------------------------------- the numbers and the words

def successes(cell: dict, rule: str, strengths=range(3)) -> list[int]:
    first, second = RULES[rule]
    return [*(cell["no_lead"][n][first] for n in strengths if first), *(cell["lead"][n][second] for n in strengths if second)]


def sizes(table: dict, rule: str, strengths=range(3)) -> dict:
    """design -> the smallest number of pairs with 800 of 1,000 in every wanted count there and at every larger size, or None."""
    return {design: d69.smallest({pairs: min(successes(cell, rule, strengths)) >= ENOUGH for pairs, cell in cells.items()}, bool)
            for design, cells in table.items()}


def covered(cell: dict) -> list[int]:
    return [part["covered"] for part in (*cell["no_lead"], *cell["lead"])]


def honest_sizes(table: dict) -> dict:
    """design -> the smallest number that also has 930 of 1,000 intervals with the true lead in all six counts at that size."""
    return {design: next((pairs for pairs in sorted(table[design]) if start and pairs >= start and min(covered(table[design][pairs])) >= HONEST), None)
            for design, start in sizes(table, "review").items()}


def smallest_of(by_design: dict, types: tuple = (2, 5, 10)) -> dict:
    found = {design: pairs for design, pairs in by_design.items() if pairs and design[1] in types}
    pairs = min(found.values(), default=None)
    return {"pairs": pairs, "designs": [design for design, own in found.items() if own == pairs]}


def beyond(pairs: int | None) -> bool:
    return pairs is None or pairs > LINE


def first_word(review: int | None, alone: list[int | None]) -> str:
    if not beyond(review):
        return BELOW
    return ABOVE if all(map(beyond, alone)) else MIXED


def second_word(review: int | None, with_coverage: int | None) -> str:
    if review is None:
        return NO_SIZE
    if with_coverage is None:
        return NONE_HONEST
    return KEEPS if with_coverage == review else MORE_PAIRS


def at_the_line(cells: dict, size: int | None, rule: str = "review", strengths=range(3)) -> dict:
    """The counts from 775 to 824 at a design's size and at the next smaller one, on which its number hangs."""
    before = [pairs for pairs in cells if size is None or pairs < size]
    deciding = [pairs for pairs in (max(before, default=None), size) if pairs]
    marked = {pairs: [n for n in successes(cells[pairs], rule, strengths) if AT_LINE[0] <= n <= AT_LINE[1]] for pairs in deciding}
    return {str(pairs): found for pairs, found in marked.items() if found}


def widest_reading(table: dict) -> dict:
    """The design with the smallest margin kept at the largest size, over all strengths, and the size by arithmetic."""
    kept = {design: max(part["kept_margin"] for part in cells[max(cells)]["no_lead"]) for design, cells in table.items()}
    best = min(kept, key=kept.get)
    return {"kept_at_400": {str(design): margin for design, margin in kept.items()}, "best": best, "margin": kept[best],
            "pairs_by_arithmetic": 400 * (kept[best] / NEAR) ** 2}


def answers(table: dict) -> dict:
    review, honest = smallest_of(sizes(table, "review")), smallest_of(honest_sizes(table))
    alone = [smallest_of(sizes(table, "review", (n,))) for n in range(3)]
    margins = widest_reading(table)
    groups = table[(review["designs"] or [margins["best"]])[0]][400]["no_lead"]
    return {"first_word": first_word(review["pairs"], [one["pairs"] for one in alone]), "second_word": second_word(review["pairs"], honest["pairs"]),
            "review": review, "with_coverage": honest, "each_strength_alone": dict(zip(STRENGTHS, alone)),
            "with_5_or_10_types": smallest_of(sizes(table, "review"), (5, 10)),
            "other_rules": {rule: smallest_of(sizes(table, rule)) for rule in RULES if rule != "review"},
            "each_strength_alone_by_other_rules": {rule: {name: smallest_of(sizes(table, rule, (n,))) for n, name in enumerate(STRENGTHS)}
                                                   for rule in RULES if rule != "review"},
            "by_design": {str(design): by_design(table, design) for design in table}, "margins": margins,
            "luck_reach_at_400": [part["luck_reach"] for part in groups], "luck_share_at_400": [part["luck_share"] for part in groups],
            "luck_alone_breaks_the_bar": any(part["luck_reach"] > NEAR for part in groups), "shuffle_yes_without_a_lead": wrong_yes(table)}


def wrong_yes(table: dict) -> dict:
    """How often the matched shuffle calls the first of two equal rows better, at its own number: yes, readable tries, exact 95% interval."""
    number = smallest_of(sizes(table, "matched shuffle"))
    return {str(design): [[part["yes"], cell["readable"], *d63.interval(part["yes"], cell["readable"])] for part in cell["no_lead"]]
            for design in number["designs"] for cell in [table[design][number["pairs"]]]}


def by_design(table: dict, design: tuple) -> dict:
    cells, one = table[design], {design: table[design]}
    size, honest = sizes(one, "review")[design], honest_sizes(one)[design]
    return {"review": size, "drives": size and d69.drives(design[0], size), "at_the_line": at_the_line(cells, size),
            "with_coverage": honest, "larger_sizes_without_coverage": [pairs for pairs in cells if honest and pairs > honest and min(covered(cells[pairs])) < HONEST],
            "each_strength_alone": [sizes(one, "review", (n,))[design] for n in range(3)],
            **{rule: sizes(one, rule)[design] for rule in RULES if rule != "review"},
            "matched shuffle, each strength alone": [sizes(one, "matched shuffle", (n,))[design] for n in range(3)],
            "off_goal": [pairs for pairs, cell in cells.items() if any(part["off_goal"] for part in cell["lead"])]}


def side_answers(table: dict, sides: dict) -> dict:
    """Each side line's number beside the main line's on the same four sizes. Without a word."""
    main_line = {pairs: table[SIDE_DESIGN][pairs] for pairs in SIDE_PAIRS}
    out = {}
    for name, cells in {"main line": main_line, **sides}.items():
        one = {SIDE_DESIGN: cells}
        out[name] = {"review": sizes(one, "review")[SIDE_DESIGN], "with_coverage": honest_sizes(one)[SIDE_DESIGN],
                     "each_strength_alone": [sizes(one, "review", (n,))[SIDE_DESIGN] for n in range(3)],
                     "matched shuffle": sizes(one, "matched shuffle")[SIDE_DESIGN], "honest interval": sizes(one, "honest interval")[SIDE_DESIGN]}
    return {name: found | {"other_side_of_80": beyond(found["review"]) != beyond(out["main line"]["review"])} for name, found in out.items()}


# ---------------------------------------------------------------- the reading: likeness, and the checks after the counts

def like_pool(tries: dict, real: dict) -> dict:
    lead, low, high = np.moveaxis(tries["leads"], 2, 0)
    score = tries["scores"].mean(0).reshape(2, 3).mean(0)
    lift, half = score - score[0], (high - low) / 2
    at_real_lift = float(np.interp(real["lift"], lift, half.mean(0)))
    return {"lift": lift.tolist(), "half_width": half.mean(0).tolist(), "spread": lead.std(0).tolist(), "mean_lead": lead.mean(0).tolist(),
            "half_width_at_real_lift": at_real_lift, "width_ratio": float(np.mean(real["half_widths"])) / at_real_lift,
            "spread_ratio": real["spread"] / float(lead.std(0)[0]), "half_width_none_ratio": real["half_width_none"] / float(half.mean(0)[0]),
            "narrower_made_up_intervals": [[int((half[:, n] < width).sum()) for n in range(3)] for width in real["half_widths"]],
            "spread_of_six_lists": tries["list_spread"].mean(0).reshape(2, 3).mean(0).tolist(), "drives_a_pair": float(tries["counted"].mean()),
            "always": float(tries["always"].mean()), "share": float((tries["counted"] / tries["failing"]).mean())}


def likeness(pools: dict[str, dict]) -> dict:
    width, spread = (float(np.mean([pool[key] for pool in pools.values()])) for key in ("width_ratio", "spread_ratio"))
    lifts = np.mean([pool["lift"] for pool in pools.values()], 0)
    strong = [pool["lift"][2] for pool in pools.values()]
    return {"pools": pools, "width_ratio": width, "spread_ratio": spread, "lower_bound": max(width, spread) > 1, "factor": max(width, spread) ** 2,
            "mean_lift": lifts.tolist(), "nearest_strength": STRENGTHS[int(np.abs(lifts - REAL_LIFT).argmin())],
            "strong_outside_the_real_rows": [name for name, lift in zip(pools, strong) if not REAL_LIFTS[0] <= lift <= REAL_LIFTS[1]]}


def faults(cells: dict[str, dict]) -> list[str]:
    """Cells in which two equal rows differ on average, or in which the matched shuffle says yes too often where it is fair by design."""
    found = []
    for name, cell in cells.items():
        found += [f"{name}: mean lead of equal rows at {strength}" for strength, part in zip(STRENGTHS, cell["no_lead"])
                  if abs(part["mean_lead"]) > 4 * part["spread"] / TRIES ** 0.5]
        yes, readable = cell["no_lead"][0]["yes"], cell["readable"]
        if readable >= 100 and binomtest(yes, readable).proportion_ci(0.999, method="exact").low > d63.LEVEL:
            found.append(f"{name}: matched shuffle without a link")
    return found


# ---------------------------------------------------------------- results.json

def gathered(folder: Path, parts: list[str]) -> dict:
    blocks = [loaded(folder, part) for part in parts]
    return {key: np.concatenate([block[key] for block in blocks]) for key in blocks[0]}


def counts_of(cell: Cell, folder: Path) -> dict:
    return cell_counts(gathered(folder, [f"count {names(cell)} {block}" for block in range(TRIES // BLOCK)]), planted_links(curve(cell, folder)))


def title(cell: Cell) -> str:
    return f"{LINES[cell.line] + ': ' if cell.line else ''}{cell.seeds} seeds, {cell.types} types, {cell.pairs} pairs"


def as_table(cells: dict[str, dict]) -> tuple[dict, dict]:
    """The stored cells by design and size, and those of the side lines by line and size."""
    table: dict = {design: {} for design in DESIGNS}
    sides: dict = {name: {} for name in LINES.values()}
    for cell in GRID:
        table[cell.seeds, cell.types][cell.pairs] = cells[title(cell)]
    for cell in SIDES:
        sides[LINES[cell.line]][cell.pairs] = cells[title(cell)]
    return table, sides


def write(folder: Path) -> None:
    found = require_check(folder)
    if missing := [part for stage in stages() for part in stage if not file_of(folder, part).exists()]:
        sys.exit(f"{len(missing)} parts are missing, so nothing is read")
    like = likeness({name: like_pool(gathered(folder, [f"like {n} {block}" for block in range(TRIES // BLOCK)]), REAL[name]) for n, name in enumerate(LIKE)})
    cells = {title(cell): counts_of(cell, folder) for cell in [*GRID, *SIDES]}
    table, sides = as_table(cells)
    result = {"plan": "docs/research/experiments/d76-price-of-a-clean-answer/protocol.md", "plan_commits": ["a050160c", "7ea147d2"],
              "label": "post hoc, on made-up pools only", "program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "program_sha256_of_all_that_makes_numbers": program_sha(), "tries": TRIES, "check": found, "faults": faults(cells), "like": like,
              "answers": answers(table), "side_lines": side_answers(table, sides), "cells": cells}
    RESULTS.write_text(json.dumps(result) + "\n")
    print(tables(result))


# ---------------------------------------------------------------- the tables

def shown(pairs: int | None, largest: int = 400) -> str:
    return f"more than {largest}" if pairs is None else str(pairs)


def markdown(head: list[str], rows: list[list]) -> str:
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, row)) + " |" for row in rows)])


def with_marks(pairs: int | None, cells: dict, marked: bool = False) -> str:
    return shown(pairs) + " (smallest run)" * (pairs == min(cells)) + "*" * marked


def design_table(result: dict) -> str:
    """For the designer of a new test. A star: a count on which the number hangs is at the line."""
    table, _ = as_table(result["cells"])
    rows = []
    for design, cells in sorted(table.items(), key=lambda item: item[0][::-1]):
        found = result["answers"]["by_design"][str(design)]
        margins = (max(part["kept_margin"] for part in cells[pairs]["no_lead"]) for pairs in (80, 400))
        alone = ", ".join(with_marks(pairs, cells) for pairs in found["each_strength_alone"])
        rows.append([design[1], design[0], with_marks(found["review"], cells, bool(found["at_the_line"])), alone,
                     *(with_marks(found[rule], cells) for rule in ("part 2 alone", "looser reading", "honest interval", "matched shuffle")),
                     *(f"{margin:.3f}" for margin in margins), f"{found['drives']:,}" if found["drives"] else f"more than {d69.drives(design[0], 400):,}"])
    return markdown(["Types", "Seeds", "Pairs for a clean answer", "The same at none, weak, strong alone", "Pairs to find a lead of 0.05", "Looser reading",
                     "Honest interval", "Matched shuffle finds 0.05", "Margin kept at 80 pairs", "At 400 pairs", "Drives by arithmetic"], rows)


def cell_table(cells: dict) -> str:
    trio = lambda parts, key: ", ".join(str(part[key]) for part in parts)
    rows = [[name, trio(cell["no_lead"], "clean"), trio(cell["no_lead"], "looser"), trio(cell["no_lead"], "yardstick"),
             ", ".join(f"{part['kept_margin']:.3f}" for part in cell["no_lead"]), trio(cell["lead"], "found"), trio(cell["lead"], "found_at_goal"),
             trio(cell["lead"], "yardstick"), trio(cell["no_lead"], "covered"), trio(cell["lead"], "covered"), trio(cell["no_lead"], "yes"),
             trio(cell["lead"], "yes"), cell["readable"]] for name, cell in cells.items()]
    return markdown(["Cell", "Clean no lead", "Looser", "Yardstick", "Margin kept in 80%", "Lead found", "At exactly 0.05", "Yardstick", "Covered, no lead",
                     "Covered, lead", "Shuffle yes, no lead", "Shuffle yes, lead", "Readable"], rows)


def width_table(cells: dict) -> str:
    trio = lambda parts, key, digits: ", ".join(f"{part[key]:.{digits}f}" if part.get(key) is not None else "none" for part in parts)
    rows = [[name, trio(cell["no_lead"], "spread", 4), trio(cell["no_lead"], "half_width", 4), trio(cell["no_lead"], "half_width_over_spread", 2),
             trio(cell["lead"], "half_width_over_spread", 2), trio(cell["no_lead"], "luck_share", 2), trio(cell["no_lead"], "luck_reach", 3),
             trio(cell["lead"], "link", 2), trio(cell["lead"], "mean_lead", 4), trio([{"lift": lift} for lift in cell["lift"][1:]], "lift", 3),
             f"{cell['share_of_counted_types']:.2f}"] for name, cell in cells.items()]
    return markdown(["Cell", "Spread", "Half width", "Half width / 1.96 spreads", "The same with a lead", "Luck of the groups, share", "3.24 of its roots",
                     "Planted link", "Mean planted lead", "Lift of weak, strong", "Share of counted types"], rows)


def tables(result: dict) -> str:
    rest = {key: found for key, found in result["answers"].items() if key != "by_design"}
    return "\n\n".join([design_table(result), json.dumps(rest, indent=1), json.dumps(result["answers"]["by_design"], indent=1), "faults: " + str(result["faults"]),
                        json.dumps(result["side_lines"], indent=1), json.dumps(result["like"], indent=1), cell_table(result["cells"]), width_table(result["cells"])])


def main(part: str, folder: str = "", half: str = "0") -> None:
    if part == "read":
        print(tables(json.loads(RESULTS.read_text())))
        return
    place = Path(folder).resolve()
    if not folder or place.is_relative_to(HERE.parents[2]):
        sys.exit("name a folder outside the repository for the parts")
    if part == "check":
        check(place)
    elif part == "work":
        work(place, int(half))
    elif part == "write":
        write(place)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
