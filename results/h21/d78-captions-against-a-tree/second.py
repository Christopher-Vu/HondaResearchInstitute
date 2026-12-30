"""D78, counted again by a second writer. On made-up pools and stored totals only, post hoc.

Written from the plan (docs/research/experiments/d78-captions-against-a-tree/protocol.md) and from D77's second.py, and committed before run.py,
results.json, report.md or the tests of D78 were opened. Pools, rows, scorer and matched deals are those of D77's second program, which was written
apart from D77's run.py. The nested list, the links, the rows' leads, all counts and all words are written here. Random numbers start with 7878.

Open spots of the plan, as read here before the run:
- The interval's draws of pairs have this program's own seed and not the study's seed 0.
- Captions with the same link as the tree are one row for both listings of the tree. Every other wanted lead has a caption row of its own.
- The interval "holds the true lead" is counted at the cell's own mean lead (moved) and, for the price, also as it stands: 0 at the same score, and
  the cell's own mean for a lead, as in D76.
- All three strengths, both listings of the tree and the turn-round lines are counted, because marks and headlines hang on them.
- A goal that lies on a flat piece of a curve takes the link that numpy's interp gives.

    export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    python second.py check                     # the joins and the scorer
    python second.py run FOLDER [STAGE ...]    # one file for each part. A part that is there is skipped
    python second.py write FOLDER              # second.json
    python second.py read                      # tables and words
    python second.py compare                   # beside results.json. Written after the counts of both programs were read
"""
from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import dataclass
from functools import lru_cache
from multiprocessing import Pool as Workers
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
H21 = HERE.parent
OUT = HERE / "second.json"


def module_at(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d77 = module_at("d77_second", H21 / "d77-scatter-of-leads/second.py")
SEED, DRAWS, DEALS, PLACES, SLACK = 7878, 2000, 199, d77.PLACES, 1e-6  # scores are kept in single precision
SHAPES, STEPS, STRENGTHS = d77.SHAPES, d77.STEPS, (0.0, 0.3, 0.6)
ONE_CUT, NESTED, SAME_KNOWLEDGE = "one cut", "nested", "same knowledge"
FORMS = (ONE_CUT, NESTED)

# The ten groups of the one cut, 0 for the largest wanted size, joined into the groups of the nested list, cut by cut
JOINS = {"P5": (("0123678", "459"), ("45", "9"), ("0136", "2", "78"), ("7", "8"), ("0",)),
         "P3": (("012357", "4689"), ("468", "9"), ("0135", "2", "7"), ("4", "68"), ("015",)),
         "P2": (("01234579", "68"), ("0134579", "2"), ("013457", "6", "8", "9"), ("03", "1457"))}
NESTED_SIZES = {"P5": (288, 27, 26, 1, 240, 46, 2, 1, 1, 137), "P3": (168, 20, 19, 1, 140, 27, 1, 14, 5, 113),
                "P2": (115, 12, 96, 19, 95, 10, 2, 1, 49, 46)}


# ---------------------------------------------------------------- the tree's row, listed both ways

def nested_parts(sizes, first, shape: str) -> list[tuple[int, ...]]:
    """The groups of the nested list in their order, each as the groups of the one cut that it holds. `first` is each group's first drive."""
    listed: list = []
    for cut in JOINS[shape]:
        joined = [tuple(int(part) for part in parts if sizes[int(part)]) for parts in cut]
        joined = sorted((parts for parts in joined if parts), key=lambda parts: (-sum(sizes[p] for p in parts), min(first[p] for p in parts)))
        listed += [parts for parts in joined if parts not in listed]
    return listed


def one_cut_parts(sizes, first) -> list[tuple[int, ...]]:
    return [(part,) for part in sorted((p for p in range(PLACES) if sizes[p]), key=lambda p: (-sizes[p], first[p]))]


class TreeRow:
    """All random numbers of one tree on one pool, so that it can be listed again with another link."""

    def __init__(self, rng, pool, shape: str):
        self.pool, self.shape = pool, shape
        self.row = d77.Row(rng, pool, d77.Making(True, True, (d77.TREE_SIZES[SHAPES.index(shape)],)))
        self.order = 2 * pool.pair + ~pool.has_object

    def groups(self, link: float) -> np.ndarray:
        """The number of every drive's group in the cut into ten."""
        row = self.row
        known = self.pool.has_object & (row.pair_draw[self.pool.pair] < link)
        group = row.group[0, np.where(known, row.kind, row.own_name)].copy()
        alone, own_group = row.alone[0]
        group[alone] = own_group
        return group

    def lists(self, link: float) -> dict:
        """The counts of failing drives by group and pair, for both ways of listing."""
        group = self.groups(link)
        counts = d77.count_lists(self.pool, group[None])
        sizes, first = np.bincount(group, minlength=PLACES), np.full(PLACES, np.inf)
        np.minimum.at(first, group, self.order)
        return {ONE_CUT: listed(counts, one_cut_parts(sizes, first)), NESTED: listed(counts, nested_parts(sizes, first, self.shape))}


def listed(counts, parts: list):
    joined = np.zeros((PLACES, PLACES), np.float32)
    for place, mine in enumerate(parts):
        joined[place, list(mine)] = 1
    return d77.Counts(*(np.einsum("gp,lpk->lgk", joined, part) for part in (counts.with_object, counts.every)))


def groups_listed(counts) -> int:
    return int((counts.every[0].sum(axis=1) > 0).sum())


def caption_counts(rng, pool, turn: int, link: float, m: float):
    row = d77.Row(rng, pool, d77.Making(False, True, d77.CAPTION_SIZES), turn)
    return d77.count_lists(pool, row.places(link, m))


# ---------------------------------------------------------------- cells

@dataclass(frozen=True)
class Cell:
    name: str
    key: tuple
    wanted: d77.Wanted
    m: float
    shapes: tuple                 # the trees that the tries take in turn
    goals: tuple                  # wanted leads of captions over the tree
    forms: tuple = FORMS
    strengths: tuple = STRENGTHS
    tries: int = 1000
    planting: int = 1600

    @property
    def leads(self) -> list[tuple]:
        """(form of the tree, strength, wanted lead): the columns of a try."""
        return [(form, strength, goal) for form in self.forms for strength in self.strengths for goal in (*self.goals, SAME_KNOWLEDGE)]


@lru_cache
def stored() -> dict:
    """Every number of D77 and D74 that this program takes over."""
    d77_results, d74 = (json.loads((H21 / name / "results.json").read_text()) for name in ("d77-scatter-of-leads", "d74-false-winners-equal-lists"))
    every = d77_results["question_1"]["settings"]["all five"]
    out = {"m": every["leaves"], "links": every["links"], "price m": d77_results["price_leaves"]}
    for form, name in ((NESTED, "as printed"), (ONE_CUT, "separate")):
        cells = [next(c["counts"]["no signal, pairs kept"]["own"] for c in d74["comparisons"]
                      if (c["pool"], c["form"], c["first"], c["second"]) == (shape, name, "caption", "B3_behaviour")) for shape in SHAPES]
        out[form] = {"half": [c["half_width"] for c in cells], "spread": [c["half_width"] / 1.96 / c["width_over_spread"] for c in cells],
                     "captions": [c["first"] for c in cells], "tree": [c["second"] for c in cells], "lead": [c["mean_lead"] for c in cells]}
    return out


PRICE_GOALS, TEST_GOALS = (0.0, 0.05), (0.0, 0.03, 0.05, 0.08, 0.12, -0.05)
GRID = {1: (80, 120, 160, 200, 240, 320, 400, 560, 800, 1200), 6: (80, 160, 200, 320, 400, 560, 800, 1200)}
PAPER_POOLS = {"H29": ((6, 3, 3, 2, 2), 340, 1.035), "SimLingo's test pool": ((8, 6, 5, 4, 4, 3, 2), 357, 1.107), "UniAD": ((5, 5), 837, 0.434)}
WORD_STRENGTH = {"P5": 0.6, "P3": 0.6, "P2": 0.6, "H29": 0.0, "SimLingo's test pool": 0.6, "UniAD": 0.0}
TURNED = {"H29, dealt evenly": ("H29", (4, 3, 3, 3, 3), 1.035), "SimLingo's test pool, dealt evenly": ("SimLingo's test pool", (5, 5, 5, 5, 4, 4, 4), 1.107),
          "UniAD, 8 pairs": ("UniAD", (4, 4), 0.764)}


@lru_cache
def cells() -> dict[str, Cell]:
    known, out = stored(), {}
    for seeds, sizes in GRID.items():
        for pairs in sizes:
            name = f"{seeds}|{pairs}"
            out[name] = Cell(name, (1, seeds, pairs), d77.price_pool(seeds, 10, pairs), known["price m"], SHAPES, PRICE_GOALS, planting=1600 if pairs <= 400 else 800)
    for n, shape in enumerate(SHAPES):
        out[shape] = Cell(shape, (2, n), d77.wanted_for(shape, d77.ALL), known["m"][n], (shape,), TEST_GOALS, tries=2000, planting=4000)
    for n, (name, (split, failing, a)) in enumerate(PAPER_POOLS.items()):
        wanted = d77.Wanted(6, 1, len(split), sum(split), failing, split, a)
        out[name] = Cell(name, (2, 3 + n), wanted, known["price m"], SHAPES, TEST_GOALS, tries=2000, planting=4000)
    for n, (name, (pool, split, a)) in enumerate(TURNED.items()):
        wanted = d77.Wanted(6, 1, len(split), sum(split), PAPER_POOLS[pool][1], split, a)
        out[name] = Cell(name, (2, 6 + n), wanted, known["price m"], SHAPES, (0.0, 0.05), (NESTED,),
                         (WORD_STRENGTH[pool],), 2000, 4000)
    return out


# ---------------------------------------------------------------- the links of a wanted lead

def planting_scores(cell: Cell, number: int) -> list[np.ndarray]:
    """The scores of captions, the one cut and the nested list at all eleven links on one planting pool."""
    pool = d77.draw_pool(cell.wanted, [SEED, 3, *cell.key, number])
    captions = d77.Row(np.random.default_rng([SEED, 4, *cell.key, number, 0]), pool, d77.Making(False, True, d77.CAPTION_SIZES), number)
    tree = TreeRow(np.random.default_rng([SEED, 4, *cell.key, number, 1]), pool, cell.shapes[number % len(cell.shapes)])

    def score(counts) -> float:
        return float(d77.score_labels(counts, pool.hits, pool.label[None], pool.types)[0])
    both = [tree.lists(link) for link in STEPS]
    return [[score(d77.count_lists(pool, captions.places(link, cell.m))) for link in STEPS], *([score(one[form]) for one in both] for form in FORMS)]


def link_at(curve: np.ndarray, goal: float) -> float | None:
    rising = np.maximum.accumulate(curve)
    return None if goal > rising[-1] else float(np.interp(goal, rising, STEPS))


def links_for(captions: np.ndarray, tree: np.ndarray, strength: float, goal) -> tuple[float, float] | None:
    """The link of the captions and that of the tree, or nothing if the lead cannot be reached."""
    if goal == SAME_KNOWLEDGE:
        return strength, strength
    wanted, lowest = float(np.interp(strength, STEPS, np.maximum.accumulate(tree))) + goal, float(captions[0])
    if wanted >= lowest:
        link = link_at(captions, wanted)
        return None if link is None else (link, strength)
    raised = link_at(tree, lowest - goal)
    return None if raised is None else (0.0, raised)


def all_links(cell: Cell, curves: np.ndarray) -> list:
    return [links_for(curves[0], curves[1 + FORMS.index(form)], strength, goal) for form, strength, goal in cell.leads]


# ---------------------------------------------------------------- one try

@lru_cache(maxsize=2)
def pair_draws(copies: int) -> np.ndarray:
    """(pairs, 1 + draws): how often each pair is drawn. Column 0 is the pool as it stands."""
    pairs = int(d77.ROOM.sum()) * copies
    drawn = np.random.default_rng([SEED, 0, copies]).multinomial(pairs, np.full(pairs, 1 / pairs), size=DRAWS).T
    return np.column_stack([np.ones(pairs), drawn]).astype(np.float32)


class Scored:
    """One row on one pool: its score in every draw of pairs, and under every matched deal of the types."""

    def __init__(self, pool, counts, weights, deals):
        self.drawn = d77.score_draws(counts, pool.hits, pool.label, pool.types, weights)
        self.dealt = d77.score_labels(counts, pool.hits, deals, pool.types)


def lead_of(captions: Scored, tree: Scored) -> list[float]:
    """The lead, both ends of its interval, and how many deals reach it, for the captions and for the tree."""
    lead, dealt = captions.drawn - tree.drawn, captions.dealt - tree.dealt
    return [*d77.ends(lead), int((dealt[1:] >= dealt[0] - SLACK).sum()), int((dealt[1:] <= dealt[0] + SLACK).sum())]


def one_try(cell: Cell, links: list, number: int) -> tuple[np.ndarray, list]:
    """(leads, 5), and what belongs to the whole try: if D66's rule can read the pool, and the groups in the lists of the first strength's tree."""
    pool = d77.draw_pool(cell.wanted, [SEED, 1, *cell.key, number])
    weights = pair_draws(cell.wanted.copies)[pool.column]
    deals = np.vstack([pool.label, d77.matched_deals(np.random.default_rng([SEED, 5, *cell.key, number]), pool, DEALS)])
    trees = [TreeRow(np.random.default_rng([SEED, 2, *cell.key, number, n]), pool, cell.shapes[number % len(cell.shapes)]) for n in range(len(cell.strengths))]

    @lru_cache(None)
    def tree(strength: float, link: float) -> dict:
        lists = trees[cell.strengths.index(strength)].lists(link)
        return {form: Scored(pool, lists[form], weights, deals) for form in cell.forms}

    @lru_cache(None)
    def captions(stream: int, link: float) -> Scored:
        return Scored(pool, caption_counts(np.random.default_rng([SEED, 2, *cell.key, number, stream]), pool, number, link, cell.m), weights, deals)
    out = np.full((len(links), 5), np.nan)
    for n, ((form, strength, goal), pair) in enumerate(zip(cell.leads, links)):
        if pair is not None:
            stream = 3 + cell.strengths.index(strength) if goal == SAME_KNOWLEDGE else 6 + n
            out[n] = lead_of(captions(stream, pair[0]), tree(strength, pair[1])[form])
    shown = trees[0].lists(cell.strengths[0])
    return out, [not d77.no_reading(pool), *(groups_listed(shown[form]) for form in FORMS), pool.hits[pool.label >= 0].mean()]


# ---------------------------------------------------------------- D74's way

WAY_POOLS, WAY_TRIES, WAY_WIDE = 200, 100, 5


def like_d74(shape: str, number: int) -> dict:
    """One pool and its lists stay. In each try the pairs that fail alike trade places in the lists, and the types are dealt anew."""
    n, known = SHAPES.index(shape), stored()
    pool = d77.draw_pool(d77.wanted_for(shape, d77.ALL), [SEED, 9, n, number, 0])
    lists = TreeRow(np.random.default_rng([SEED, 9, n, number, 2]), pool, shape).lists(known["links"][n][1])
    counts = [caption_counts(np.random.default_rng([SEED, 9, n, number, 1]), pool, number, known["links"][n][0], known["m"][n]), *(lists[form] for form in FORMS)]
    rng = np.random.default_rng([SEED, 9, n, number, 3])
    dealt, alike, of_try = d77.free_deals(rng, pool, WAY_TRIES), pool.hits * 1000 + pool.twins, np.arange(WAY_TRIES)[:, None]
    # the tree's two listings are one row, so they share one order
    orders = [d77.within(rng, alike, WAY_TRIES) for _ in range(2)]
    orders.append(orders[1])
    score = [d77.score_labels(mine, pool.hits, dealt[of_try, order], pool.types) for mine, order in zip(counts, orders)]
    weights, ends = pair_draws(1)[pool.column], []
    for t in range(WAY_WIDE):
        drawn = [d77.score_draws(mine, pool.hits, dealt[t, order[t]], pool.types, weights[order[t]]) for mine, order in zip(counts, orders)]
        ends.append([d77.ends(drawn[0] - tree)[1:] for tree in drawn[1:]])
    matched = d77.matched_deals(np.random.default_rng([SEED, 9, n, number, 4]), pool, 100)
    lift = [np.subtract(d77.score_labels(mine, pool.hits, pool.label[None], pool.types)[0], d77.score_labels(mine, pool.hits, matched, pool.types).mean())
            for mine in counts]
    leads = np.array([score[0] - tree for tree in score[1:]])
    return {"variance": leads.var(axis=1, ddof=1), "lead": leads.mean(axis=1), "ends": np.array(ends), "lift": np.array(lift)}


# ---------------------------------------------------------------- parts on disk

PLANT_BLOCK, TRY_BLOCK = 400, 250


def plant_part(folder: Path, name: str, block: str) -> None:
    cell, first = cells()[name], int(block) * PLANT_BLOCK
    d77.save(folder / f"plant {name} {block}.npz", scores=np.array([planting_scores(cell, n) for n in range(first, first + PLANT_BLOCK)]))


def planted(folder: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    """The mean curve of each form, and its standard error."""
    cell = cells()[name]
    scores = np.concatenate([d77.load(folder, f"plant {name} {block}")["scores"] for block in range(cell.planting // PLANT_BLOCK)])
    return scores.mean(axis=0), scores.std(axis=0) / len(scores) ** 0.5


def try_part(folder: Path, name: str, block: str) -> None:
    cell, first = cells()[name], int(block) * TRY_BLOCK
    links = all_links(cell, planted(folder, name)[0])
    leads, whole = zip(*(one_try(cell, links, n) for n in range(first, first + TRY_BLOCK)))
    d77.save(folder / f"try {name} {block}.npz", leads=np.array(leads), whole=np.array(whole, float))


def way_part(folder: Path, shape: str, _: str) -> None:
    d77.save(folder / f"way {shape} 0.npz", **d77.stacked([like_d74(shape, n) for n in range(WAY_POOLS)]))


def stages() -> dict[str, list[tuple]]:
    """Each part needs earlier stages only."""
    price, tests = [n for n in cells() if "|" in n], [n for n in cells() if "|" not in n]

    def plant(names):
        return [("plant", name, str(b)) for name in names for b in range(cells()[name].planting // PLANT_BLOCK)]

    def tries(names):
        return [("try", name, str(b)) for name in names for b in range(cells()[name].tries // TRY_BLOCK)]
    return {"plant tests": plant(tests), "tests": tries(tests), "way": [("way", shape, "0") for shape in SHAPES], "plant price": plant(price), "price": tries(price)}


PARTS = {"plant": plant_part, "try": try_part, "way": way_part}


def work(job: tuple) -> str:
    folder, part = job
    PARTS[part[0]](folder, *part[1:])
    return " ".join(part)


def run(folder: Path, wanted: list[str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with Workers(2) as workers:
        for name, parts in stages().items():
            if not wanted or name in wanted:
                missing = [(folder, part) for part in parts if not (folder / (" ".join(part) + ".npz")).exists()]
                for done in workers.imap_unordered(work, missing):
                    print(done, flush=True)


# ---------------------------------------------------------------- counts

NEAR = 0.03


def named(low: np.ndarray, high: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """In which tries the rule names the captions, and in which the tree."""
    return low > SLACK, high < -SLACK


def lead_counts(tries: np.ndarray, readable: np.ndarray, goal) -> dict:
    """All counts of one column. `moved` shifts the leads and intervals so that their mean lead is the goal."""
    lead, low, high, reach, reach_tree = tries.T
    mean, n = float(lead.mean()), len(lead)
    shift = 0.0 if goal == SAME_KNOWLEDGE else goal - mean
    out = {"tries": n, "mean": mean, "spread": float(lead.std(ddof=1)), "half": float((high - low).mean() / 2),
           "half widths, middle 95%": np.percentile((high - low) / 2, [2.5, 97.5]).tolist(), "middle minus lead": float(((low + high) / 2 - lead).mean()),
           "interval too high": int((low > mean + SLACK).sum()), "interval too low": int((high < mean - SLACK).sum()),
           "readable": int(readable.sum()), "yes for captions": int(((reach + 1 <= 10) & readable).sum()), "yes for the tree": int(((reach_tree + 1 <= 10) & readable).sum())}
    for name, by in (("as it is", 0.0), ("moved", shift)):
        captions, tree = named(low + by, high + by)
        out[name] = {"captions": int(captions.sum()), "tree": int(tree.sum()),
                     "clean": int(((low + by >= -NEAR - SLACK) & (high + by <= NEAR + SLACK)).sum())}
    truth = 0.0 if goal == 0 else mean
    out["covered as it is"] = int(((low <= truth + SLACK) & (high >= truth - SLACK)).sum())
    out["covered"] = n - out["interval too high"] - out["interval too low"]
    if goal not in (SAME_KNOWLEDGE, 0.0):
        captions, tree = named(low + shift, high + shift)
        found = (lead + shift)[captions if goal > 0 else tree]
        if len(found):
            out["exaggeration"] = [float(found.mean() / goal), float(found.std(ddof=1) / len(found) ** 0.5 / abs(goal)) if len(found) > 1 else None, len(found)]
    return out


def cell_counts(folder: Path, name: str) -> dict:
    cell, (curves, errors) = cells()[name], planted(folder, name)
    parts = [d77.load(folder, f"try {name} {block}") for block in range(cell.tries // TRY_BLOCK)]
    leads, whole = (np.concatenate([part[key] for part in parts]) for key in ("leads", "whole"))
    out = {"curves": curves.tolist(), "largest error of a curve": float(errors.max()), "failing drives a pair": float(whole[:, 3].mean()),
           "lists below ten groups": [float((whole[:, 1 + n] < PLACES).mean()) for n in range(2)], "leads": {}}
    for n, ((form, strength, goal), links) in enumerate(zip(cell.leads, all_links(cell, curves))):
        found = {"not reachable": True} if links is None else {"links": links} | lead_counts(leads[:, n], whole[:, 0] == 1, goal)
        out["leads"][column(form, strength, goal)] = found
    return out


def column(form: str, strength: float, goal) -> str:
    return f"{form}, {strength:.0%}, {goal}"


def way_counts(folder: Path) -> dict:
    out: dict = {form: {key: [] for key in ("spread", "half", "captions", "tree", "lead", "lift")} for form in FORMS}
    lift = []
    for shape in SHAPES:
        found = d77.load(folder, f"way {shape} 0")
        lift.append(found["lift"].mean(axis=0).tolist())
        for n, form in enumerate(FORMS):
            low, high = found["ends"][:, :, n].reshape(-1, 2).T
            captions, tree = named(low, high)
            for key, value in (("spread", found["variance"][:, n].mean() ** 0.5), ("half", (high - low).mean() / 2), ("captions", captions.sum()),
                               ("tree", tree.sum()), ("lead", found["lead"][:, n].mean()), ("lift", lift[-1][1 + n])):
                out[form][key].append(float(value))
    return out | {"lift of captions": [one[0] for one in lift]}


def write(folder: Path) -> None:
    names = [name for name, cell in cells().items() if all((folder / f"try {name} {b}.npz").exists() for b in range(cell.tries // TRY_BLOCK))]
    OUT.write_text(json.dumps({"stored": stored(), "cells": {name: cell_counts(folder, name) for name in names}, "D74's way": way_counts(folder)}, indent=1) + "\n")


# ---------------------------------------------------------------- the words, as the plan fixes them

ENOUGH, COVERED = 800, 930


def exact(count: int, tries: int) -> tuple[float, float]:
    if not tries:
        return 0.0, 1.0
    return tuple(binomtest(int(count), int(tries)).proportion_ci(0.95, method="exact"))


def price_of(found: dict, form: str, seeds: int, strengths=STRENGTHS, moved: bool = False) -> int | None:
    """The smallest size that gives both clean answers, there and at every larger size."""
    way, kept = "moved" if moved else "as it is", None
    for pairs in sorted(GRID[seeds], reverse=True):
        mine = found[f"{seeds}|{pairs}"]["leads"]
        for strength in strengths:
            clean, lead = mine[column(form, strength, 0.0)], mine[column(form, strength, 0.05)]
            if "links" not in clean or "links" not in lead or min(clean[way]["clean"], lead[way]["captions"]) < ENOUGH:
                return kept
        kept = pairs
    return kept


def price_word(pairs: int | None) -> str:
    if pairs is None or pairs > 560:
        return "dearer than two one-cut trees"
    return "cheaper than two caption rows" if pairs < 320 else "between the two forms"


def fair(count: int, tries: int, limit: float) -> str:
    low, high = exact(count, tries)
    return "fair enough" if high < limit else "not fair" if low > limit else "in between"


def knowledge_word(captions: float, tree: float, tries: int) -> str:
    """The word of the same knowledge."""
    captions, tree = round(captions), round(tree)
    for name, mine in (("the captions", captions), ("the tree", tree)):
        if exact(mine, tries)[0] > 0.025 and exact(mine, captions + tree)[0] > 0.5:
            return f"the form alone names {name}"
    return "named too often, no side" if exact(captions + tree, tries)[0] > 0.05 else "not shown to be named too often"


def knowledge_at_the_line(captions: int, tree: int, tries: int) -> bool:
    word = knowledge_word(captions, tree, tries)
    near = [(captions + a * captions ** 0.5, tree + b * tree ** 0.5) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return any(knowledge_word(max(min(a, tries - b), 0), max(b, 0), tries) != word for a, b in near)


def find_word(count: int, tries: int) -> str:
    low, high = exact(count, tries)
    return "finds it" if low > 0.8 else "misses it at least every second time" if high < 0.5 else "in between" if low > 0.5 and high < 0.8 else "at the line"


def lead_word(cell: dict, goal: float) -> str:
    """Question 2's word for a true lead, from the moved counts. If the counts as they are say another word, it is at the line."""
    if "links" not in cell:
        return "not reachable"
    right = "captions" if goal > 0 else "tree"
    words = {find_word(cell[way][right], cell["tries"]) for way in ("moved", "as it is")}
    return words.pop() if len(words) == 1 else "at the line"


def same_score_words(cell: dict, way: str = "moved") -> tuple[str, str, str]:
    """The worse word, the word for any row and the word for the captions alone."""
    captions, tree, order = cell[way]["captions"], cell[way]["tree"], ("not fair", "in between", "fair enough")
    both = fair(captions + tree, cell["tries"], 0.10), fair(captions, cell["tries"], 0.05)
    return min(both, key=order.index), *both


def same_score_word(cell: dict) -> str:
    """The worse word from the moved counts. If the counts as they are say another one, it is at the line."""
    moved, plain = (same_score_words(cell, way)[0] for way in ("moved", "as it is"))
    return moved if moved == plain else "at the line"


def leans(cell: dict, way: str) -> bool:
    captions, both = cell[way]["captions"], cell[way]["captions"] + cell[way]["tree"]
    low, high = exact(captions, both)
    return not low <= 0.5 <= high


PRINTED = {"P5": (0.0445, 0.03, 20), "P3": (0.091, 0.05, 17), "P2": (0.049, 0.05, 32), "H29": (0.0555, 0.08, 96), "SimLingo's test pool": (0.0355, 0.03, None),
           "UniAD": (0.052, 0.05, None)}  # printed half width, the lead nearest to the printed one, captions named in 200 tries without a signal


def unlike_real(made: int, tries: int, real: int) -> bool:
    mine, theirs = exact(made, tries), exact(real, 200)
    apart = mine[0] > theirs[1] or theirs[0] > mine[1]
    small, large = sorted((made / tries, real / 200))
    return apart and large > 3 * small


def test_words(found: dict, pool: str, form: str = NESTED) -> dict:
    """Everything that question 2 says about one pool."""
    leads, strength = found["cells"][pool]["leads"], WORD_STRENGTH[pool]
    half, nearest, real = PRINTED[pool]
    words = {goal: lead_word(leads[column(form, strength, goal)], goal) for goal in TEST_GOALS if goal}
    by_strength = {s: lead_word(leads[column(form, s, 0.05)], 0.05) for s in STRENGTHS}
    same, alone = leads[column(form, strength, 0.0)], leads[column(form, strength, SAME_KNOWLEDGE)]
    low, high = leads[column(form, strength, nearest)]["half widths, middle 95%"]
    made_up = leads[column(form, 0.0, SAME_KNOWLEDGE)]
    marks = [mark for mark, holds in (
        ("hangs on what behaviour knows", len(set(by_strength.values())) > 1), ("unlike the printed interval", not low <= half <= high),
        ("false winners unlike the real drives'", real is not None and unlike_real(made_up["as it is"]["captions"], made_up["tries"], real)),
        ("the interval leans", leans(same, "moved"))) if holds]
    worse, both = same_score_word(same), same_score_words(same)[1:]
    if "false winners unlike the real drives'" in marks and worse == "fair enough":
        worse = "not known, unlike the real drives"
    a, b = alone["as it is"]["captions"], alone["as it is"]["tree"]
    return {"0.05": words[0.05], "at 0.05 by strength": by_strength, "same score": worse, "any row, captions alone": both,
            "smallest lead that it finds": next((goal for goal in (0.03, 0.05, 0.08, 0.12) if words[goal] == "finds it"), None), "leads": words,
            "same knowledge": knowledge_word(a, b, alone["tries"]) + (" (at the line)" if knowledge_at_the_line(a, b, alone["tries"]) else ""), "marks": marks}


def nested_unlike(found: dict) -> dict:
    """The mark `nested list unlike H28's`, and its three parts."""
    mine, real = found["D74's way"][NESTED], found["stored"][NESTED]
    ratio = {key: [own / goal for own, goal in zip(mine[key], real[key])] for key in ("spread", "half")}
    names = np.mean(mine["captions"]) / np.mean(real["captions"])
    fits = {key: d77.inside(float(np.mean(r)), 1.15) and all(d77.inside(one, 1.3) for one in r) for key, r in ratio.items()}
    return {"ratios": ratio, "named, made up over real": float(names), "unlike": not (all(fits.values()) and 0.5 <= names <= 2)}


def read() -> None:
    found = json.loads(OUT.read_text())
    cells_found = found["cells"]
    for form in FORMS:
        print(f"\n## Price against the {form} list\n")
        print("| Seeds, pairs | Links at the same score | Clean | Lead of 0.05 found | True lead held (same score, lead) | Names captions, tree at the same score | "
              "Names captions, tree with the same knowledge | Clean, same knowledge | Mean lead, same knowledge |", "|" + "---|" * 9, sep="\n")
        for name in (n for n in cells_found if "|" in n):
            mine = cells_found[name]["leads"]
            same, lead, alone = ([mine[column(form, s, goal)] for s in STRENGTHS] for goal in (0.0, 0.05, SAME_KNOWLEDGE))
            print("| " + " | ".join([name.replace("|", ", "), "; ".join(", ".join(f"{link:.2f}" for link in c["links"]) for c in same),
                                     ", ".join(f"{c['as it is']['clean']} ({c['moved']['clean']})" for c in same),
                                     ", ".join(f"{c['as it is']['captions']} ({c['moved']['captions']})" for c in lead),
                                     ", ".join(str(c["covered as it is"]) for c in same) + "; " + ", ".join(str(c["covered as it is"]) for c in lead),
                                     "; ".join(f"{c['as it is']['captions']}, {c['as it is']['tree']}" + ("*" if leans(c, "as it is") else "") for c in same),
                                     "; ".join(f"{c['as it is']['captions']}, {c['as it is']['tree']}" for c in alone),
                                     ", ".join(str(c["as it is"]["clean"]) for c in alone), ", ".join(f"{c['mean']:+.4f}" for c in alone)]) + " |")
        if all(f"{seeds}|{pairs}" in cells_found for seeds, sizes in GRID.items() for pairs in sizes):
            by_design = {seeds: price_of(cells_found, form, seeds) for seeds in GRID}
            pairs = min((n for n in by_design.values() if n), default=None)
            print("N by design:", by_design, "moved:", {seeds: price_of(cells_found, form, seeds, moved=True) for seeds in GRID}, "each strength alone:",
                  {s: [price_of(cells_found, form, seeds, (s,)) for seeds in GRID] for s in STRENGTHS}, "|", pairs, price_word(pairs))
        for strength in STRENGTHS:
            words = {}
            for name in ("1|320", "1|560", "6|320", "6|560"):
                c = cells_found[name]["leads"][column(form, strength, SAME_KNOWLEDGE)]
                a, b = c["as it is"]["captions"], c["as it is"]["tree"]
                words[name] = knowledge_word(a, b, c["tries"]) + (" (at the line)" if knowledge_at_the_line(a, b, c["tries"]) else "")
            print(f"same knowledge at {strength:.0%}:", words)
            print(f"matched shuffle at the same score, {strength:.0%}:", {
                name: (c["yes for captions"], c["yes for the tree"], c["readable"], fair(c["yes for captions"], c["readable"], 0.10))
                for name in ("1|320", "1|560", "6|320", "6|560") for c in [cells_found[name]["leads"][column(form, strength, 0.0)]]})
    print("\n## Tests of the study's own sizes\n")
    for pool in WORD_STRENGTH:
        print(pool, "failing drives a pair", round(cells_found[pool]["failing drives a pair"], 2), "lists below ten groups", cells_found[pool]["lists below ten groups"])
        for form in FORMS:
            print(" ", form, test_words(found, pool, form))
        print("| Lead | Right, wrong or captions, tree (as it is) | Holds | Middle minus lead | Half width | Exaggeration | Yes captions, tree | Mean |", "|" + "---|" * 8, sep="\n")
        for name, c in cells_found[pool]["leads"].items():
            if "links" in c:
                print(f"| {name} | {c['moved']['captions']}, {c['moved']['tree']} ({c['as it is']['captions']}, {c['as it is']['tree']}) | {c['covered']} | "
                      f"{c['middle minus lead']:+.4f} | {c['half']:.4f} | {[x and round(x, 3) for x in c.get('exaggeration', [])]} | "
                      f"{c['yes for captions']}, {c['yes for the tree']} of {c['readable']} | {c['mean']:+.4f} |")
            else:
                print(f"| {name} | not reachable |")
    for pool in TURNED:
        print(pool, {name: (c["moved"]["captions"], c["moved"]["tree"], round(c["mean"], 4)) for name, c in cells_found[pool]["leads"].items()})
    print("\nD74's way:", json.dumps(found["D74's way"]), "\nreal:", json.dumps({form: found["stored"][form] for form in FORMS}), "\n", nested_unlike(found))
    print("same-score cells whose mean lead is more than 4 standard errors from 0:",
          [(name, lead) for name, cell in cells_found.items() for lead, c in cell["leads"].items()
           if lead.endswith(" 0.0") and "links" in c and abs(c["mean"]) > 4 * (c["spread"] ** 2 / c["tries"] + 2 * cell["largest error of a curve"] ** 2) ** 0.5])


# ---------------------------------------------------------------- checks before the run

def check() -> None:
    """The joins give the printed sizes, and the leads are those of the study's own reader."""
    for n, shape in enumerate(SHAPES):
        sizes = d77.TREE_SIZES[n]
        parts = nested_parts(sizes, range(PLACES), shape)
        assert tuple(sum(sizes[p] for p in mine) for mine in parts) == NESTED_SIZES[shape], shape
        assert all(set(a) <= set(b) or set(b) <= set(a) or not set(a) & set(b) for a in parts for b in parts), shape
    d67 = module_at("d67_run", H21 / "d67-rule-by-pool-size/run.py")
    largest = 0.0
    for number in range(20):
        cell = cells()[list(WORD_STRENGTH)[number % 6]]
        pool = d77.draw_pool(cell.wanted, [SEED, 99, number])
        shape = cell.shapes[number % len(cell.shapes)]
        tree = TreeRow(np.random.default_rng([SEED, 99, number, 1]), pool, shape)
        captions = d77.Row(np.random.default_rng([SEED, 99, number, 2]), pool, d77.Making(False, True, d77.CAPTION_SIZES), number)
        model, units = as_model(d67.views, pool, cell.wanted)
        group, places, lists = tree.groups(0.5), captions.places(0.5, cell.m), tree.lists(0.5)
        first = [[ids for p in range(PLACES) if (ids := [f"d{i}" for i in np.flatnonzero(place == p)])] for place in places]
        order = [min(tree.order[group == g], default=np.inf) for g in range(PLACES)]
        sizes = np.bincount(group, minlength=PLACES)
        for form, parts in ((ONE_CUT, one_cut_parts(sizes, order)), (NESTED, nested_parts(sizes, order, shape))):
            second = [[f"d{i}" for i in np.flatnonzero(np.isin(group, mine))] for mine in parts]
            weighted = d67.read.weighted(model)
            drawn = weighted[1][:, [weighted[0].ids.index(f"d{n}") for n in np.unique(pool.pair, return_index=True)[1]]].T.astype(np.float32)
            for runs, counts in ((first, d77.count_lists(pool, places)), ([second], lists[form])):
                theirs = d67.views.model_row_scores(*weighted, runs, units)["rank_averaged"]["score"]
                largest = max(largest, np.abs(theirs - d77.score_draws(counts, pool.hits, pool.label, pool.types, drawn)).max())
    print("largest difference of a score from the study's reader, in all draws of 20 pools:", largest)
    assert largest < 1e-6


def as_model(views, pool, wanted) -> tuple:
    """The pool as the study's reader wants it: one record for every drive, failing or not."""
    records, failing = [], 0
    names = [f"type {t}" for t in range(d77.KINDS)]
    of_pair: dict = {}
    for n in range(len(pool.pair)):
        of_pair.setdefault((int(pool.pair[n]), bool(pool.has_object[n])), []).append(f"d{n}")
    room = d77.ROOM * wanted.copies
    kind_of_column = np.repeat(np.arange(d77.KINDS), room)
    at = {int(column): n for n, column in enumerate(pool.column)}
    for column, kind in enumerate(kind_of_column):
        for with_object in (True, False):
            mine = of_pair.get((at.get(column, -1), with_object), [])
            failing += len(mine)
            for seed in range(wanted.seeds):
                records.append({"id": mine[seed] if seed < len(mine) else f"p{column} {with_object} {seed}", "pair": f"p{column}",
                                "role": "pilot_slice" if with_object else "pilot_neighbourhood", "failed": seed < len(mine),
                                "practice_gaps": [names[kind]] if with_object else [], "neighbourhood_of": [] if with_object else [names[kind]]})
    assert failing == len(pool.pair) == wanted.failing
    counted = [names[pool.kind[pool.label == t][0]] for t in range(pool.types)]
    return views.Model("made up", records), counted


# ---------------------------------------------------------------- beside the first program. Written after the counts of both programs were read

FIRST_FORM = {ONE_CUT: "one cut", NESTED: "nested list"}
FIRST_POOL = {"P5": "H28, all five seeds", "P3": "H28, seeds 27 to 29", "P2": "H28, seeds 30 and 31", "H29": "H29", "SimLingo's test pool": "SimLingo's test pool",
              "UniAD": "UniAD", "H29, dealt evenly": "H29, pairs dealt evenly", "SimLingo's test pool, dealt evenly": "SimLingo's test pool, pairs dealt evenly",
              "UniAD, 8 pairs": "UniAD, 4 and 4 pairs"}


def first_cells(first: dict, name: str) -> dict:
    if "|" in name:
        seeds, pairs = name.split("|")
        return first["question_1"]["sizes"][f"{seeds} seeds, 10 types, {pairs} pairs"]["cells"]
    return first["question_2"]["cells"][FIRST_POOL[name]]


def first_column(form: str, strength: float, goal) -> str:
    what = SAME_KNOWLEDGE if goal == SAME_KNOWLEDGE else "same score" if goal == 0 else f"lead {goal:+.2f}"
    return f"{FIRST_FORM[form]}, {strength:.0%}, {what}"


def both_programs(first: dict, second: dict) -> list[tuple[str, str, dict, dict]]:
    """(size or pool, column, the first program's cell, this one's), wherever both have the cell."""
    out = []
    for name, mine in second["cells"].items():
        theirs = first_cells(first, name)
        out += [(name, column(*lead), theirs[first_column(*lead)], mine["leads"][column(*lead)]) for lead in cells()[name].leads if first_column(*lead) in theirs]
    return out


COUNTED = {"named captions": (("as_is", "captions"), ("as it is", "captions")), "named the tree": (("as_is", "tree"), ("as it is", "tree")),
           "named captions, moved": (("moved", "captions"), ("moved", "captions")), "named the tree, moved": (("moved", "tree"), ("moved", "tree")),
           "clean": (("clean",), ("as it is", "clean")), "held": (("covered",), ("covered",)), "too high": (("interval_above_truth",), ("interval too high",)),
           "yes for captions": (("yes_captions",), ("yes for captions",)), "yes for the tree": (("yes_tree",), ("yes for the tree",))}


def at_path(cell: dict, path: tuple):
    for key in path:
        cell = cell[key]
    return cell


def paired_counts(both: list) -> list[tuple]:
    """(p of an exact test, place, column, what was counted, the first program's count, this one's, tries of the first, tries of this one)."""
    out = []
    for name, lead, a, b in both:
        for what, (theirs, mine) in COUNTED.items() if a["reachable"] else ():
            of = "readable" if what.startswith("yes") else "tries"
            x, y = at_path(a, theirs), at_path(b, mine)
            out.append((float(d77.fisher_exact([[x, a[of] - x], [y, b[of] - y]])[1]), name, lead, what, x, y, a[of], b[of]))
    return sorted(out)


def paired_exaggerations(both: list) -> list[tuple]:
    """(common standard errors apart, place, column, the first program's, this one's), if both have 50 tries for it."""
    out = []
    for name, lead, a, b in both:
        theirs, mine = a.get("exaggeration", {}), b.get("exaggeration", [0, 0, 0])
        if "factor" in theirs and mine[2] >= 50:
            out.append((abs(theirs["factor"] - mine[0]) / float(np.hypot(theirs["standard_error"], mine[1])), name, lead, theirs["factor"], mine[0]))
    return sorted(out, reverse=True)


def paired_words(first: dict, second: dict) -> list[tuple]:
    """(place, form, strength, what the word is about, the first program's word, this one's)."""
    out, found = [], second["cells"]
    for form in FORMS:
        theirs = first["question_1"]["forms"][FIRST_FORM[form]]
        prices = [n for n in (price_of(found, form, seeds) for seeds in GRID) if n]
        out.append(("price", form, "", "price", theirs["word"], price_word(min(prices, default=None))))
        for strength, (seeds, pairs) in ((s, size) for s in STRENGTHS for size in ((1, 320), (1, 560), (6, 320), (6, 560))):
            where, leads = f"{seeds} seeds, 10 types, {pairs} pairs", found[f"{seeds}|{pairs}"]["leads"]
            same, alone = leads[column(form, strength, 0.0)], leads[column(form, strength, SAME_KNOWLEDGE)]
            out.append((where, form, strength, "same knowledge", theirs["same_knowledge"][f"{strength:.0%}"]["cells"][where]["word"],
                        knowledge_word(alone["as it is"]["captions"], alone["as it is"]["tree"], alone["tries"])))
            out.append((where, form, strength, "matched shuffle", theirs["matched_shuffle"][f"{where}, {strength:.0%}"]["word"], fair(same["yes for captions"], same["readable"], 0.10)))
    for pool, own in WORD_STRENGTH.items():
        theirs = first["question_2"]["pools"][FIRST_POOL[pool]]
        parts = [(pool, NESTED, s, theirs["words_by_strength"][f"{s:.0%}"]) for s in STRENGTHS] + [(pool, ONE_CUT, own, theirs["lines"]["the one cut in place of the nested list"])]
        parts += [(name, NESTED, own, theirs["lines"][FIRST_POOL[name]]) for name, (turned, *_) in TURNED.items() if turned == pool]
        for place, form, strength, told in parts:
            leads = found[place]["leads"]
            same, alone = leads[column(form, strength, 0.0)], leads[column(form, strength, SAME_KNOWLEDGE)]
            out += [(place, form, strength, f"lead {goal}", word, lead_word(leads[column(form, strength, float(goal))], float(goal))) for goal, word in told["leads"].items()]
            out.append((place, form, strength, "same score", told["same_score"], same_score_word(same)))
            out.append((place, form, strength, "leans", told["leans"], leans(same, "moved")))
            out.append((place, form, strength, "same knowledge", told["same_knowledge"]["word"], knowledge_word(alone["as it is"]["captions"], alone["as it is"]["tree"], alone["tries"])))
        mine = test_words(second, pool)
        out.append((pool, NESTED, own, "smallest lead found", theirs["smallest_lead_found"], mine["smallest lead that it finds"] or "none up to 0.12"))
        out.append((pool, NESTED, own, "marks", sorted(theirs["marks"]), sorted(mine["marks"])))
    out.append(("D74's way", NESTED, "", "nested list unlike H28's", bool(first["d74s_way"]["unlike"]), nested_unlike(second)["unlike"]))
    return out


def compare() -> None:
    first, second = json.loads((HERE / "results.json").read_text()), json.loads(OUT.read_text())
    both = both_programs(first, second)
    print(len(both), "cells in both programs. Reachable in one of them only:", [(name, lead) for name, lead, a, b in both if a["reachable"] != ("links" in b)])
    rows = paired_counts(both)
    print("| Count | Compared | p below 0.05 | 0.01 | 0.001 | Smallest p | Intervals that do not overlap |", "|---|---:|---:|---:|---:|---:|---:|", sep="\n")
    for what in COUNTED:
        mine = [row for row in rows if row[3] == what]
        print(f"| {what} | {len(mine)} | {' | '.join(str(sum(row[0] < line for row in mine)) for line in (0.05, 0.01, 0.001))} | {mine[0][0]:.2g} | "
              f"{sum(not d77.overlap(*row[4:]) for row in mine)} |")
    print("Counts whose exact 95% intervals do not overlap:", *(row for row in rows if not d77.overlap(*row[4:])), sep="\n")
    exaggerations, words = paired_exaggerations(both), paired_words(first, second)
    print(len(exaggerations), "exaggerations, the largest gaps in common standard errors:", *exaggerations[:4], sep="\n")
    print(len(words), "words, different ones:", *(row for row in words if row[4] != row[5]), sep="\n")
    for form in FORMS:
        told = first["question_1"]["forms"][FIRST_FORM[form]]
        print("price,", form, "| first:", told["N"], "at the line:", told["at_the_line"], "| this program, by traffic seeds:", {seeds: price_of(second["cells"], form, seeds) for seeds in GRID},
              "moved:", {seeds: price_of(second["cells"], form, seeds, moved=True) for seeds in GRID})
    print("D74's way:", {key: first["d74s_way"][key] for key in ("spread", "half_width", "captions_named_in_1000", "mean_lead")}, "|", second["D74's way"][NESTED], nested_unlike(second))
    print("lifts:", {shape: one["made_up"] for shape, one in first["lifts"].items()}, "|", {form: second["D74's way"][form]["lift"] for form in FORMS})


if __name__ == "__main__":
    if sys.argv[1] in ("read", "check", "compare"):
        {"read": read, "check": check, "compare": compare}[sys.argv[1]]()
    elif sys.argv[1] == "write":
        write(Path(sys.argv[2]))
    else:
        run(Path(sys.argv[2]), sys.argv[3:])
