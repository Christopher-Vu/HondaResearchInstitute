"""D76, counted again by a second writer. On made-up pools only, post hoc.

Written from the plan alone (docs/research/experiments/d76-price-of-a-clean-answer/protocol.md) and from the older programs that the plan names
(D67, D69, D63, D66 and the locked scorer), and committed before run.py, results.json, report.md or the test file of D76 was opened. The one thing
known from the first program is the summary its writer sent: the two words, the label, and that the review's number is 200 with ten types and one seed.

It imports nothing of the study. Pools, lists, score, interval, shuffles, planting and words are written again here. It opens no data file: the sizes
of the 17 types stand below as numbers. Random numbers start with 7676 and the pairs are drawn with seed 1.

Fixed before the run:
- The plan asks for the pools of `like`, the cells on which the numbers hang, the next smaller size of each, and the best design at 80 pairs. For
  these a Fisher test below p = 0.001 starts a search for the cause.
- Added by this writer: the whole grid and the five side lines are counted too, 1,000 tries a cell, because the second word is a claim about every
  size that was run. So this program can form the words by itself. With so many tests some small p values are due to luck. For the cells that the plan
  does not ask for, a p below 0.001 divided by the number of tests starts a search, and the numbers of p values below 0.05, 0.01 and 0.001 are printed.
- Each program plants its leads anew, so two counts of part 2 differ by more than the luck of 1,000 tries. The finds at a lead of exactly 0.05 (the
  interval moved by 0.05 minus the mean lead) are compared beside them.

    OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python second.py run FOLDER     # one file for each part, a part that is there is skipped
    python second.py write FOLDER                                              # counts, once every part is there
    python second.py read                                                      # tables, numbers and words
    python second.py compare                                                   # beside results.json. Written after the counts of both programs were read
"""
from __future__ import annotations

import json
import os
import sys
from collections import namedtuple
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, comb, factorial, prod
from multiprocessing import Pool as Workers
from pathlib import Path

import numpy as np
from scipy.special import beta
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
OUT = HERE / "second.json"
SEED, PAIR_SEED, DRAWS, DEALS, TRIES, PART, AGAIN, PLANTING = 7676, 1, 2000, 199, 1000, 250, 250, 400
TYPE_PAIRS = np.array([10] * 3 + [5] * 14)  # Fail2Drive's test routes. The last type is Wall, which is never a counted type
PLACES, RUNS, FOLLOW, SLACK = 10, 6, 0.6, 1e-12
NEAR, GOAL, ENOUGH, COVERED, REVIEW_LINE = 0.03, 0.05, 800, 930, 80

STRENGTHS = {"none": 0.0, "weak": 0.3, "strong": 0.6}
STEPS = np.linspace(0, 1, 11)
MAIN, BY_DRIVE, SAME_PAIRS, NESTED, MORE, ONE = "main", "by drive", "same pairs", "nested lists", "more other failures", "one grouping"
LINES = (MAIN, BY_DRIVE, SAME_PAIRS, NESTED, MORE, ONE)
DESIGNS = [(1, 2), (1, 5), (1, 10), (3, 5), (6, 2), (6, 5), (6, 10)]  # seeds, types
SIZES, SIDE_SIZES = (20, 40, 60, 80, 100, 120, 160, 200, 240, 320, 400), (40, 80, 160, 240)
NOT_RUN = {(1, 5, 20), (1, 10, 20), (1, 10, 40), (6, 10, 20)}
FIRST_ROW, SECOND_ROW = [0, 1, 2, 6, 7, 8], [3, 4, 5, 3, 4, 5]  # three leads between equal rows, then three planted ones

Cell = namedtuple("Cell", "line seeds types pairs")
GRID = [Cell(MAIN, s, t, p) for s, t in DESIGNS for p in SIZES if (s, t, p) not in NOT_RUN]
SIDE = [Cell(line, 6, 5, p) for line in LINES[1:] for p in SIDE_SIZES]
LIKE = {"27 to 31": (7, 40, 315, 5, 1), "27 to 29": (5, 27, 188, 3, 1), "30, 31": (5, 33, 127, 2, 1)}  # types, pairs, failing drives, seeds, copies
REAL_HALF = [(0.0400 + 0.0389) / 2, (0.0576 + 0.0515) / 2, (0.0529 + 0.0569) / 2]
REAL_SPREAD, REAL_LIFT, NEAREST_LIFT = (0.0129, 0.0192, 0.0185), (0.053, 0.053, 0.075), 0.061


# ---------------------------------------------------------------- pools

@lru_cache
def chance_of_hits(seeds: int) -> np.ndarray:
    """How many drives of a failing pair fail: Beta(0.8, 0.9) for each pair, given that at least one drive fails."""
    chance = np.array([comb(seeds, h) * beta(h + 0.8, seeds - h + 0.9) for h in range(1, seeds + 1)])
    return chance / chance.sum()


def shape(cell: Cell) -> tuple[int, int, int, int, int]:
    """Types, failing pairs, failing drives, seeds, copies of every road."""
    copies = ceil(cell.pairs * (2 if cell.seeds == 1 else 1) / (6 * cell.types))
    if cell.line == MORE:
        failing = round(357 * cell.seeds * copies / 6)
    else:
        failing = round(cell.pairs * float(chance_of_hits(cell.seeds) @ np.arange(1, cell.seeds + 1)) / 0.4)
    return cell.types, cell.pairs, failing, cell.seeds, copies


@dataclass
class Failures:
    """The failing drives of one pool, and its failing pairs of counted types as cards."""
    type: np.ndarray        # for each failing drive, one of the 17 types
    pair: np.ndarray        # which failing pair, 0 to n - 1
    with_object: np.ndarray
    card: np.ndarray        # which card, or -1
    weight_row: np.ndarray  # for each failing pair, its place among all pairs of the pool, for the draws of pairs
    card_pair: np.ndarray   # for each card, which failing pair
    label: np.ndarray       # for each card, which counted type
    hits: np.ndarray        # and how many of its drives fail


def split_over_types(rng, room: np.ndarray, types: int, pairs: int, least: int) -> tuple[np.ndarray, np.ndarray]:
    drawn = rng.permutation(len(room) - 1)[:types]
    while room[drawn].sum() < pairs:
        drawn = rng.permutation(len(room) - 1)[:types]
    split = rng.multivariate_hypergeometric(room[drawn], pairs)
    while split.min() < least:
        split = rng.multivariate_hypergeometric(room[drawn], pairs)
    return drawn, split


def failing_drives(rng, pairs: int, seeds: int) -> np.ndarray:
    hits = np.zeros(pairs, int)
    while hits.sum() < 5:
        hits = rng.choice(np.arange(1, seeds + 1), pairs, p=chance_of_hits(seeds))
    return hits


def draw_pool(rng, types: int, pairs: int, failing: int, seeds: int, copies: int) -> Failures:
    room = TYPE_PAIRS * copies
    drawn, split = split_over_types(rng, room, types, pairs, 3 if seeds == 2 else 2)
    while seeds == 1 and split.min() < 5:
        drawn, split = split_over_types(rng, room, types, pairs, 2)
    hits = np.concatenate([failing_drives(rng, n, seeds) for n in split])
    start, type_of = np.cumsum(room) - room, np.repeat(np.arange(len(room)), room)
    behind = np.concatenate([start[t] + rng.permutation(room[t])[:n] for t, n in zip(drawn, split)])
    # the other failures: drawn one after another with these weights, which is a race of exponential clocks. Row 0 with the object, row 1 twins
    weight = rng.gamma(0.5, size=(2, len(type_of))) + 0.01
    clock = rng.exponential(size=(2, len(type_of), seeds)) / weight[:, :, None]
    clock[0, np.isin(type_of, drawn)] = np.inf
    others = failing - hits.sum()
    role, other, _ = np.unravel_index(np.argpartition(clock.ravel(), others - 1)[:others], clock.shape)
    pair, card = np.concatenate([np.repeat(behind, hits), other]), np.concatenate([np.repeat(np.arange(pairs), hits), np.full(others, -1)])
    weight_row, compact = np.unique(pair, return_inverse=True)
    return Failures(type_of[pair], compact, np.concatenate([np.ones(hits.sum(), bool), role == 0]), card, weight_row,
                    np.searchsorted(weight_row, behind), np.repeat(np.arange(types), split), hits)


@lru_cache(maxsize=2)
def pair_draws(copies: int) -> np.ndarray:
    """(pairs of the pool, 1 + draws): how often each pair is drawn. The first column is the pool as it is."""
    pairs = int(TYPE_PAIRS.sum()) * copies
    picks = np.random.default_rng(PAIR_SEED).integers(0, pairs, size=(DRAWS, pairs))
    drawn = np.stack([np.ones(pairs, int), *(np.bincount(row, minlength=pairs) for row in picks)], axis=1)
    return drawn.astype(float)


# ---------------------------------------------------------------- texts and lists

def texts(rng, pool: Failures, link: float, knows: np.ndarray) -> np.ndarray:
    """What each failing drive is known by, as a number: its type, else its pair, else nothing that another drive shares."""
    drives, pairs = len(pool.pair), len(pool.weight_row)
    own = np.where(rng.random(drives) < FOLLOW, 17 + pool.pair, 17 + pairs + np.arange(drives))
    return np.unique(np.where((knows < link) & pool.with_object, pool.type, own), return_inverse=True)[1]


def separate_lists(rng, name: np.ndarray, runs: int) -> tuple[np.ndarray, np.ndarray]:
    """(place, drive) of every member. Places 0 to 9 are the first list, 10 to 19 the second, and so on, largest group first."""
    places = []
    for run in range(runs):
        share = rng.dirichlet(np.full(rng.integers(8, 11), 5.0))
        group = np.minimum(np.searchsorted(np.cumsum(share), rng.random(name.max() + 1), side="right"), len(share) - 1)[name]
        order = np.argsort(-np.bincount(group, minlength=PLACES), kind="stable")
        rank = np.empty(PLACES, int)
        rank[order] = np.arange(PLACES)
        places.append(PLACES * run + rank[group])
    return np.concatenate(places), np.tile(np.arange(len(name)), runs)


def tree_groups(rng, drives: int) -> list[tuple[int, int]]:
    """A line of drives is cut twelve times, each time through its largest part. The parts at 2, 3, 5, 6, 7 ... parts are listed, new ones only."""
    parts, found = [(0, drives)], []
    for count in range(2, 14):
        start, stop = parts.pop(max(range(len(parts)), key=lambda i: parts[i][1] - parts[i][0]))
        cut = start + round((stop - start) * rng.uniform(0.25, 0.75))
        parts += [(start, cut), (cut, stop)]
        if count == 4:
            continue
        if count > 5 and len(found) >= PLACES:
            break
        found += [part for part in sorted(parts, key=lambda p: p[0] - p[1]) if part not in found]
    return found[:PLACES]


def nested_lists(rng, name: np.ndarray, runs: int) -> tuple[np.ndarray, np.ndarray]:
    places, members = [], []
    for run in range(runs):
        line = np.lexsort((rng.random(len(name)), rng.random(name.max() + 1)[name]))
        for rank, (start, stop) in enumerate(tree_groups(rng, len(line))):
            places.append(np.full(stop - start, PLACES * run + rank))
            members.append(line[start:stop])
    return np.concatenate(places), np.concatenate(members)


# ---------------------------------------------------------------- the score

class Lists:
    """Several rows with the same number of lists each, as counts of failing drives: (places of all lists) by failing pair and by card."""

    def __init__(self, pool: Failures, rows: list[tuple[np.ndarray, np.ndarray]], runs: int):
        self.pool, self.shape = pool, (len(rows), runs, PLACES)
        place = np.concatenate([row * runs * PLACES + places for row, (places, _) in enumerate(rows)])
        drive = np.concatenate([drives for _, drives in rows])
        total, pairs, cards = len(rows) * runs * PLACES, len(pool.weight_row), len(pool.hits)
        self.by_pair = np.bincount(place * pairs + pool.pair[drive], minlength=total * pairs).reshape(total, pairs)
        card = pool.card[drive]
        behind = card >= 0
        self.by_card = np.bincount(place[behind] * cards + card[behind], minlength=total * cards).reshape(total, cards)

    def scores(self, size: np.ndarray, worlds: list[tuple]) -> np.ndarray:
        """(rows, lists, draws). For each counted type: the best overlap among the first k groups, averaged over k = 1 to 10. Then the mean over
        types. A world is (the cards that can count for the type, how often each counts in each draw)."""
        total = 0
        for cards, weight in worlds:
            both = self.by_card[:, cards].astype(weight.dtype) @ weight
            either = size + self.pool.hits[cards].astype(weight.dtype) @ weight - both
            overlap = (both / np.maximum(either, 1)).reshape(-1, PLACES, weight.shape[1])
            best = overlap[:, 0].copy()
            total = total + best
            for k in range(1, PLACES):
                np.maximum(best, overlap[:, k], out=best)
                total += best
        return (total / (PLACES * len(worlds))).reshape(*self.shape[:2], -1)

    def drawn(self, weights: np.ndarray) -> np.ndarray:
        """Scores in every draw of pairs, with (failing pairs, draws) weights."""
        label, on_cards = self.pool.label, weights[self.pool.card_pair]
        worlds = [(np.flatnonzero(label == t), on_cards[label == t]) for t in range(label.max() + 1)]
        return self.scores(self.by_pair.astype(weights.dtype) @ weights, worlds)

    def dealt(self, labels: np.ndarray) -> np.ndarray:
        """Scores when the cards carry other types, with (cards, deals) labels."""
        worlds = [(slice(None), (labels == t).astype(float)) for t in range(self.pool.label.max() + 1)]
        return self.scores(self.by_pair.sum(axis=1).astype(float)[:, None], worlds)


def middle(scores: np.ndarray) -> np.ndarray:
    """The score of a row is the median of its lists, in every draw."""
    return np.median(scores.astype(float), axis=1)


# ---------------------------------------------------------------- the matched shuffle

def deals(rng, pool: Failures, tries: int = DEALS) -> np.ndarray:
    """(cards, 1 + tries): the true types first, then shuffles in which only cards with equally many failing drives trade."""
    labels = np.tile(pool.label[:, None], (1, tries + 1))
    labels[np.argsort(pool.hits, kind="stable"), 1:] = pool.label[np.argsort(pool.hits[:, None] + rng.random((len(pool.hits), tries)), axis=0)]
    return labels


def readable(pool: Failures) -> bool:
    """Not if more than a third of the cards have nobody of another type to trade with, or if the shuffle that changes nothing has chance 0.05 or more."""
    together = [np.bincount(pool.label[pool.hits == n]) for n in np.unique(pool.hits)]
    stuck = sum(counts.sum() for counts in together if np.count_nonzero(counts) == 1)
    same = prod(prod(factorial(int(n)) for n in counts) / factorial(int(counts.sum())) for counts in together)
    return bool(3 * stuck <= len(pool.hits) and same < 0.05)


# ---------------------------------------------------------------- one try, and one planting pool

def stream(kind: int, line: str, *numbers: int) -> np.random.Generator:
    return np.random.default_rng([SEED, kind, LINES.index(line), *numbers])


def how(line: str):
    """The maker of lists, and how many a row has."""
    return nested_lists if line == NESTED else separate_lists, 1 if line == ONE else RUNS


def knowledge(rng, pool: Failures, line: str, rows: int) -> np.ndarray:
    """(rows, failing drives): a row knows a drive if the number here is below its link. All drives of a pair share theirs, but not in `by drive`."""
    if line == BY_DRIVE:
        return rng.random((rows, len(pool.pair)))
    return rng.random((rows, len(pool.weight_row)))[:, pool.pair]


def one_try(line: str, made: tuple, links: list[float], key: tuple) -> dict[str, np.ndarray]:
    """Rows 0 to 2 and 3 to 5 have the three links of part 1. Rows 6 to 8, if there, have the planted ones."""
    rng = stream(1, line, *key)
    pool = draw_pool(rng, *made)
    maker, runs = how(line)
    lists_rng = stream(2, line, *key)
    knows = knowledge(lists_rng, pool, line, len(links))
    if line == SAME_PAIRS:
        knows = knows[[3, 4, 5, 3, 4, 5, 3, 4, 5]]
    names = [texts(lists_rng, pool, link, row) for link, row in zip(links, knows)]
    lists = Lists(pool, [maker(lists_rng, name, runs) for name in names], runs)
    first, second = FIRST_ROW[:len(links) - 3], SECOND_ROW[:len(links) - 3]

    every = lists.drawn(pair_draws(made[-1])[pool.weight_row])
    score = middle(every)
    lead = score[first] - score[second]
    dealt = middle(lists.dealt(deals(rng, pool)))
    shuffled = dealt[first] - dealt[second]
    out = {"score": score[:, 0], "lead": lead[:, 0], "low": np.percentile(lead[:, 1:], 2.5, axis=1), "high": np.percentile(lead[:, 1:], 97.5, axis=1),
           "share": ((shuffled[:, 1:] >= shuffled[:, :1] - 1e-9).sum(axis=1) + 1) / (DEALS + 1), "readable": np.array(readable(pool)),
           "six": every[:, :, 0].std(axis=1), "again": np.full(3, np.nan)}
    if key[-1] < AGAIN:
        other = stream(3, line, *key)
        groups = middle(Lists(pool, [maker(other, name, runs) for name in names[:6]], runs).drawn(np.ones((len(pool.weight_row), 1))))[:, 0]
        out["again"] = groups[:3] - groups[3:]
    return out


def planting_pool(cell: Cell, number: int) -> np.ndarray:
    """The score of one row at the eleven links, all from one stream."""
    pool = draw_pool(stream(4, cell.line, *cell[1:], number), *shape(cell))
    knows, (maker, runs) = knowledge(stream(5, cell.line, *cell[1:], number), pool, cell.line, 1)[0], how(cell.line)
    rows = []
    for link in STEPS:
        rng = stream(6, cell.line, *cell[1:], number)
        rows.append(maker(rng, texts(rng, pool, link, knows), runs))
    return middle(Lists(pool, rows, runs).drawn(np.ones((len(pool.weight_row), 1))))[:, 0]


def planted_link(means: np.ndarray, link: float) -> float | None:
    """Where the mean score, never falling, reaches the mean at `link` plus the goal. None if a link of 100% does not."""
    rising = np.maximum.accumulate(means)
    goal = np.interp(link, STEPS, rising) + GOAL
    reached = np.flatnonzero(rising >= goal)
    if not len(reached):
        return None
    after = int(reached[0])
    share = (goal - rising[after - 1]) / (rising[after] - rising[after - 1])
    return float(STEPS[after - 1] + share * (STEPS[after] - STEPS[after - 1]))


# ---------------------------------------------------------------- parts on disk

def save(path: Path, **arrays) -> None:
    half = path.with_name(f"half-{os.getpid()}-{path.name}")
    with half.open("wb") as handle:
        np.savez(handle, **arrays)
    half.rename(path)


def slug(cell: Cell) -> str:
    return "-".join(str(part).replace(" ", "_") for part in cell)


def stacked(tries: list[dict]) -> dict[str, np.ndarray]:
    return {key: np.stack([found[key] for found in tries]) for key in tries[0]}


def plant(folder: Path, cell: Cell) -> str:
    means = np.mean([planting_pool(cell, number) for number in range(PLANTING)], axis=0)
    links = [planted_link(means, link) for link in STRENGTHS.values()]
    save(folder / f"plant-{slug(cell)}.npz", means=means, links=np.array([np.nan if link is None else link for link in links]))
    return f"plant {slug(cell)}"


def count(folder: Path, cell: Cell, part: int) -> str:
    with np.load(folder / f"plant-{slug(cell)}.npz") as found:
        planted = np.where(np.isnan(found["links"]), 1, found["links"]).tolist()
    links = [*STRENGTHS.values()] * 2 + planted
    tries = [one_try(cell.line, shape(cell), links, (*cell[1:], number)) for number in range(part * PART, (part + 1) * PART)]
    save(folder / f"count-{slug(cell)}-{part}.npz", **stacked(tries))
    return f"count {slug(cell)} {part}"


def like(folder: Path, pool: int, part: int) -> str:
    made = list(LIKE.values())[pool]
    tries = [one_try(MAIN, made, [*STRENGTHS.values()] * 2, (99, pool, number)) for number in range(part * PART, (part + 1) * PART)]
    save(folder / f"like-{pool}-{part}.npz", **stacked(tries))
    return f"like {pool} {part}"


def work(job: tuple) -> str:
    kind, folder, *rest = job
    return {"plant": plant, "count": count, "like": like}[kind](folder, *rest)


def left(folder: Path, jobs: list[tuple]) -> list[tuple]:
    def path(kind, _, *rest):
        return folder / ("-".join([kind, *(slug(r) if isinstance(r, Cell) else str(r) for r in rest)]) + ".npz")
    return [job for job in jobs if not path(*job).exists()]


def run(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    parts = range(TRIES // PART)
    stages = [[("like", folder, pool, part) for pool in range(3) for part in parts], [("plant", folder, cell) for cell in GRID + SIDE],
              [("count", folder, cell, part) for cell in GRID + SIDE for part in parts]]
    with Workers(2) as workers:
        for jobs in stages:
            for done in workers.imap_unordered(work, left(folder, jobs)):
                print(done, flush=True)


# ---------------------------------------------------------------- counts

def six_counts(low: np.ndarray, high: np.ndarray, lead: np.ndarray, truth: float) -> dict:
    """What is counted for one of the six leads of a cell, over all its tries."""
    half, reach = (high - low) / 2, np.maximum(np.abs(low), np.abs(high))
    honest = 1.96 * lead.std()
    return {"mean": float(lead.mean()), "spread": float(lead.std()), "half": float(half.mean()), "ratio": float(half.mean() / honest),
            "inside": int((reach <= NEAR + SLACK).sum()), "short": int((half <= NEAR + SLACK).sum()),
            "margin": float(np.sort(reach)[ENOUGH * len(lead) // TRIES - 1]),
            "found": int((low > SLACK).sum()), "found_at_goal": int((low + GOAL - lead.mean() > SLACK).sum()),
            "covered": int(((low <= truth + SLACK) & (high >= truth - SLACK)).sum()), "too_high": int((low > truth + SLACK).sum()),
            "honest_inside": int((np.abs(lead) + honest <= NEAR + SLACK).sum()), "honest_found": int((lead - honest > SLACK).sum()),
            "honest_covered": int((np.abs(lead - truth) <= honest + SLACK).sum())}


def cell_counts(folder: Path, cell: Cell) -> dict:
    with np.load(folder / f"plant-{slug(cell)}.npz") as planted:
        links, means = planted["links"], planted["means"]
    parts = [np.load(folder / f"count-{slug(cell)}-{part}.npz") for part in range(TRIES // PART)]
    tries = {key: np.concatenate([part[key] for part in parts]) for key in parts[0].files}
    can_read = tries["readable"].astype(bool)
    out = {"links": [None if np.isnan(link) else float(link) for link in links], "planting_means": means.tolist(), "unread": int((~can_read).sum())}
    for n, (part, strength) in enumerate((part, strength) for part in ("equal", "led") for strength in STRENGTHS):
        lead = tries["lead"][:, n]
        found = six_counts(tries["low"][:, n], tries["high"][:, n], lead, 0.0 if part == "equal" else float(lead.mean()))
        found |= {"yes": int((can_read & (tries["share"][:, n] <= 0.05 + SLACK)).sum()),
                  "yes_strict": int((can_read & (tries["share"][:, n] <= 0.025 + SLACK)).sum())}
        if part == "equal":
            again = tries["again"][:AGAIN, n]
            found["luck"] = float(((lead[:AGAIN] - again) ** 2).mean() / 2 / lead.var())
            found["luck_reach"] = float(3.24 * np.sqrt(((lead[:AGAIN] - again) ** 2).mean() / 2))
        elif out["links"][n - 3] is None:
            found |= {key: 0 for key in ("found", "found_at_goal", "honest_found", "yes", "yes_strict")}
        out[f"{part} {strength}"] = found
    return out


def like_counts(folder: Path, pool: int) -> dict:
    parts = [np.load(folder / f"like-{pool}-{part}.npz") for part in range(TRIES // PART)]
    tries = {key: np.concatenate([part[key] for part in parts]) for key in parts[0].files}
    by_link = tries["score"].mean(axis=0).reshape(2, 3).mean(axis=0)
    out = {"lift": (by_link - by_link[0]).tolist(), "half": ((tries["high"] - tries["low"]) / 2).mean(axis=0).tolist(),
           "spread": tries["lead"].std(axis=0).tolist(), "six_lists": tries["six"].mean(axis=0).reshape(2, 3).mean(axis=0).tolist(),
           "unread": int((~tries["readable"].astype(bool)).sum())}
    out["width_ratio"] = REAL_HALF[pool] / float(np.interp(REAL_LIFT[pool], out["lift"], out["half"]))
    out["spread_ratio"] = REAL_SPREAD[pool] / out["spread"][0]
    return out


def write(folder: Path) -> None:
    pools = {name: like_counts(folder, pool) for pool, name in enumerate(LIKE)}
    lifts = np.mean([pool["lift"] for pool in pools.values()], axis=0)
    found = {"like": pools, "r": float(np.mean([pool["width_ratio"] for pool in pools.values()])),
             "q": float(np.mean([pool["spread_ratio"] for pool in pools.values()])), "mean_lifts": lifts.tolist(),
             "nearest": list(STRENGTHS)[int(np.argmin(np.abs(lifts - NEAREST_LIFT)))], "cells": {slug(cell): cell_counts(folder, cell) for cell in GRID + SIDE}}
    OUT.write_text(json.dumps(found) + "\n")


# ---------------------------------------------------------------- numbers and words, as the plan fixes them

def holds_from(success: dict[int, bool]) -> set[int]:
    """The sizes at which it succeeds, there and at every larger size that was run."""
    kept = set()
    for size in sorted(success, reverse=True):
        if not success[size]:
            break
        kept.add(size)
    return kept


def smallest(by_design: dict[tuple, set[int]]) -> tuple[int, list[tuple]] | None:
    sizes = set().union(*by_design.values())
    if not sizes:
        return None
    least = min(sizes)
    return least, [design for design, kept in by_design.items() if least in kept]


def counts_of(cells: dict, line: str, design: tuple) -> dict[int, dict]:
    return {size: cells[name] for size in SIZES if (name := slug(Cell(line, *design, size))) in cells}


def reached(cells: dict, keys: tuple, strengths=tuple(STRENGTHS), designs=DESIGNS, line: str = MAIN) -> dict[tuple, set[int]]:
    """For each design, the sizes at which every (part, count) in `keys` succeeds, each part by itself, at all these strengths."""
    out = {}
    for design in designs:
        found = counts_of(cells, line, design)
        kept = [holds_from({size: cell[f"{part} {s}"][key] >= ENOUGH for size, cell in found.items()}) for part, key in keys for s in strengths]
        out[design] = set.intersection(*kept)
    return out


BOTH, HONEST = (("equal", "inside"), ("led", "found")), (("equal", "honest_inside"), ("led", "honest_found"))
LOOSE, SHUFFLE = (("equal", "short"), ("led", "found")), (("led", "yes"),)


def with_coverage(cells: dict, kept: dict[tuple, set[int]]) -> dict[tuple, set[int]]:
    def honest(design, size):
        cell = cells[slug(Cell(MAIN, *design, size))]
        return all(cell[f"{part} {s}"]["covered"] >= COVERED for part in ("equal", "led") for s in STRENGTHS)
    return {design: {size for size in sizes if honest(design, size)} for design, sizes in kept.items()}


def first_word(number: int | None, alone: list[int | None]) -> str:
    if number is not None and number <= REVIEW_LINE:
        return "80 or fewer"
    if any(n is not None and n <= REVIEW_LINE for n in alone):
        return "above 80, but not at every strength"
    return "above 80 at every strength"


def second_word(number: int | None, covered: int | None) -> str:
    if number is None:
        return "no size to read"
    if covered is None:
        return "no size that was run is honest"
    return "the interval keeps its promise there" if covered == number else "an honest answer needs more pairs"


def answer(cells: dict) -> dict:
    kept = reached(cells, BOTH)
    numbers = {"review": smallest(kept), "coverage": smallest(with_coverage(cells, kept)), "yardstick": smallest(reached(cells, HONEST)),
               "looser": smallest(reached(cells, LOOSE)), "shuffle": smallest(reached(cells, SHUFFLE)),
               "five or ten types": smallest(reached(cells, BOTH, designs=[d for d in DESIGNS if d[1] >= 5])),
               **{f"{name} alone": smallest(reached(cells, BOTH, (name,))) for name in STRENGTHS},
               **{f"shuffle, {name} alone": smallest(reached(cells, SHUFFLE, (name,))) for name in STRENGTHS}}

    def size(name):
        return numbers[name] and numbers[name][0]
    return {"numbers": numbers, "first word": first_word(size("review"), [size(f"{name} alone") for name in STRENGTHS]),
            "second word": second_word(size("review"), size("coverage"))}


def side_numbers(cells: dict) -> dict[str, int | None]:
    """Each side line, and the main line on the same four sizes."""
    out = {}
    for line in LINES:
        few = {name: cell for name, cell in cells.items() if name in {slug(Cell(line, 6, 5, p)) for p in SIDE_SIZES}}
        found = smallest(reached(few, BOTH, designs=[(6, 5)], line=line))
        out[line] = found and found[0]
    return out


def table(cells: dict) -> list[str]:
    lines = ["| Cell | Inside, none weak strong | Looser | Found | Found at 0.05 | Covered, equal | Covered, led | Shuffle | Unread |", "|" + "---|" * 9]
    for name, cell in cells.items():
        def row(part, key):
            return ", ".join(str(cell[f"{part} {s}"][key]) for s in STRENGTHS)
        lines.append(f"| {name} | {row('equal', 'inside')} | {row('equal', 'short')} | {row('led', 'found')} | {row('led', 'found_at_goal')} | "
                     f"{row('equal', 'covered')} | {row('led', 'covered')} | {row('led', 'yes')} | {cell['unread']} |")
    return lines


def read() -> None:
    found = json.loads(OUT.read_text())
    label = "lower bound" if max(found["r"], found["q"]) > 1 else "none"
    print("\n".join(table(found["cells"])))
    print(json.dumps(answer(found["cells"]), indent=1))
    print("side lines:", side_numbers(found["cells"]))
    print(f"r {found['r']:.3f}, q {found['q']:.3f}, label {label}, nearest strength {found['nearest']}, lifts {found['mean_lifts']}")


# ---------------------------------------------------------------- beside the first program

# this program's name of a count -> the first one's. "honest_*" hangs on the measured scatter of the 1,000 leads and is no plain count of 1,000
SAME = {"covered": "covered", "too_high": "interval_above_truth", "yes": "yes", "yes_strict": "yes_half", "honest_covered": "yardstick_covered"}
PARTS = {"equal": ("no_lead", SAME | {"inside": "clean", "short": "looser", "honest_inside": "yardstick"}),
         "led": ("lead", SAME | {"found": "found", "found_at_goal": "found_at_goal", "honest_found": "yardstick"})}
HANGS_ON_SPREAD = ("honest_inside", "honest_found", "honest_covered")
ASKED = [Cell(MAIN, 1, 10, 200), Cell(MAIN, 1, 10, 160), Cell(MAIN, 6, 10, 40), Cell(MAIN, 1, 10, 80)]  # the answer, the next smaller, the shuffle's, the best at 80


def first_name(cell: Cell) -> str:
    return f"{'' if cell.line == MAIN else cell.line + ': '}{cell.seeds} seeds, {cell.types} types, {cell.pairs} pairs"


def pairs_of_counts(first: dict, second: dict) -> list[tuple]:
    """(p of Fisher's test, cell, part and strength, count, first program, second program), without counts that are 0 or 1,000 in both."""
    out = []
    for cell in GRID + SIDE:
        old, new = first["cells"][first_name(cell)], second["cells"][slug(cell)]
        beside = [("", "unread", TRIES - old["readable"], new["unread"])]
        for part, (section, keys) in PARTS.items():
            for n, strength in enumerate(STRENGTHS):
                beside += [(f"{part} {strength}", mine, old[section][n][theirs], new[f"{part} {strength}"][mine]) for mine, theirs in keys.items()]
        out += [(float(fisher_exact([[a, TRIES - a], [b, TRIES - b]]).pvalue), slug(cell), where, key, a, b) for where, key, a, b in beside
                if not a == b or a not in (0, TRIES)]
    return sorted(out)


def spreads(first: dict, second: dict) -> list[float]:
    """How far the scatter of the leads differs, in standard errors of bell-shaped leads (2.2% for 1,000 tries)."""
    out = []
    for cell in GRID + SIDE:
        for part, (section, _) in PARTS.items():
            for n, strength in enumerate(STRENGTHS):
                old, new = first["cells"][first_name(cell)][section][n]["spread"], second["cells"][slug(cell)][f"{part} {strength}"]["spread"]
                out.append(abs(np.log(new / old)) * TRIES ** 0.5)
    return out


def compare() -> None:
    first, second = (json.loads((HERE / name).read_text()) for name in ("results.json", "second.json"))
    found, words, theirs = pairs_of_counts(first, second), answer(second["cells"]), first["answers"]
    print("first word:", theirs["first_word"], "|", words["first word"], "\nsecond word:", theirs["second_word"], "|", words["second word"])
    print("side lines:", {name: line["review"] for name, line in first["side_lines"].items()}, "|", side_numbers(second["cells"]))
    print(f"r {first['like']['width_ratio']:.3f} | {second['r']:.3f}, q {first['like']['spread_ratio']:.3f} | {second['q']:.3f}, "
          f"nearest {first['like']['nearest_strength']} | {second['nearest']}")
    print("| Count | Compared | p below 0.05 | 0.01 | 0.001 | Smallest p |", "|---|---:|---:|---:|---:|---:|", sep="\n")
    for key in sorted({row[3] for row in found}):
        ps = [row[0] for row in found if row[3] == key]
        print(f"| {key} | {len(ps)} | {' | '.join(str(sum(p < line for p in ps)) for line in (0.05, 0.01, 0.001))} | {min(ps):.2g} |")
    plain = [row for row in found if row[3] not in HANGS_ON_SPREAD]
    asked = [row for row in plain if row[1] in {slug(cell) for cell in ASKED}]
    print(f"cells that the plan asks for: {len(asked)} counts, p below 0.001: {[row for row in asked if row[0] < 0.001]}, smallest: {asked[0]}")
    print(f"all cells: {len(plain)} counts, p below 0.001 / {len(plain)}: {[row for row in plain if row[0] < 0.001 / len(plain)]}, smallest: {plain[0]}")
    hangs = [row for row in found if row[3] in HANGS_ON_SPREAD and row[0] < 0.001 / len(plain)]
    print(f"counts that hang on the scatter, below the same line: {len(hangs)}: {hangs}")
    gaps = spreads(first, second)
    print(f"scatter of the leads: {len(gaps)} compared, root mean square {np.mean(np.square(gaps)) ** 0.5:.2f} standard errors, largest {max(gaps):.1f}")


if __name__ == "__main__":
    if sys.argv[1] in ("read", "compare"):
        {"read": read, "compare": compare}[sys.argv[1]]()
    else:
        {"run": run, "write": write}[sys.argv[1]](Path(sys.argv[2]))
