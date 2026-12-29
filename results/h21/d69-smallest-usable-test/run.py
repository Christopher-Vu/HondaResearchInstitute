"""D69: how small may a test be before the matched deal can say nothing? On made-up pools only.

Protocol docs/research/experiments/d69-smallest-usable-test/protocol.md (3f515ac9), committed before this file. Pools, lists, scorer and deals are
D67's, D66's and D63's own, imported. The only data file opened is the test pools' route manifest.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d69-smallest-usable-test/run.py 100    # runs shapes that are not done yet, stops after 100 s
    ... run.py read                                                                             # the tables and the words
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from math import ceil, prod
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.stats import binomtest, fisher_exact

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
spec = importlib.util.spec_from_file_location("d69_d67_run", HERE.parent / "d67-rule-by-pool-size/run.py")
d67 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d67
spec.loader.exec_module(d67)
d63, d66, views = d67.d63, d67.d66, d67.views

TRIES, DEALS, d67.WORKERS = 800, 199, 2
TYPES, PAIRS, SEEDS, LINKS = (2, 3, 5, 7, 10), (10, 16, 20, 32, 40, 80, 160), (1, 3, 6), (0, 0.2, 0.3, 0.5)
ROUTES, PEELS = True, d67.COLUMNS["E"][3]
NO_TYPE, UNEVEN, SLOW = "types would not count", "fewer than 2 pairs a type", "cut for time"
NOT_READ, ENOUGH, TOO_FEW, AT_LINE = "cannot be read", "enough", "too few", "at the line"


def left_out(seeds: int, types: int, pairs: int) -> str | None:
    if seeds == 1:
        return NO_TYPE if pairs < views.MIN_FAILING * types else None
    if pairs < 2 * types:
        return UNEVEN
    return SLOW if (types, pairs) == (10, 20) else None


def shape(seeds: int, types: int, pairs: int) -> tuple:
    """D67's order: types, pairs behind them, failing drives, seeds, copies of every road."""
    copies = ceil(pairs * (2 if seeds == 1 else 1) / (6 * types))
    return types, pairs, round(357 / 1200 * 200 * seeds * copies), seeds, copies


GRID = {f"{s} seeds, {t} types, {p} pairs": shape(s, t, p) for s in SEEDS for t in TYPES for p in PAIRS if not left_out(s, t, p)}
NAMED = {"UniAD's size": (2, 10, 837, 6, 1), "H29's shape": (5, 16, 340, 6, 1), "SimLingo's test pool": (7, 32, 357, 6, 1),
         "many failures, 2 types": (2, 40, 3348, 6, 4), "many failures, 7 types": (7, 40, 837, 6, 1)}
SHAPES = {**NAMED, **GRID}


# ---------------------------------------------------------------- one try

def made_up_pool(rng, wanted: tuple):
    """D67's pool. With one seed a type can miss its 5 failing drives, which D67's function would wait for without end, so the pool is drawn again."""
    if wanted[3] > 1:
        return d67.made_up_pool(rng, *wanted)
    while True:
        with patch.object(views, "MIN_FAILING", 1):
            model, units = d67.made_up_pool(rng, *wanted)
        if min(len(model.failing_slice(unit)) for unit in units) >= views.MIN_FAILING:
            return model, units


def matched_deal(model, units: list, lists: list[tuple], rng) -> tuple[str | None, list[bool]]:
    """Why the deal gives no reading (or None), and for every (captions, rival) whether its share is 0.05 or less."""
    rows = {f"{n} {name}": runs for n, (captions, rival) in enumerate(lists) for name, runs in (("captions", captions), ("rival", [rival]))}
    table = d63.Table(d67.read.subset(model, lambda route: route["failed"]), rows, units)
    scores = table.scores(np.vstack([table.labels[None], table.deal(d63.MATCHED, DEALS, rng)]))
    leads = [scores[d63.LOCKED, f"{n} captions"] - scores[d63.LOCKED, f"{n} rival"] for n in range(len(lists))]
    return d66.unread(table), [bool(d63.shares(lead[1:], lead[0]) <= d63.LEVEL) for lead in leads]


def one_try(number: int, attempt: int) -> tuple[str | None, list[bool]]:
    rng = np.random.default_rng([69, 0, number, 0, attempt])
    model, units = made_up_pool(rng, list(SHAPES.values())[number])
    lists = [d67.both_lists(model, np.random.default_rng([69, 1, number, n, attempt]), (link, 0, ROUTES, PEELS)) for n, link in enumerate(LINKS)]
    return matched_deal(model, units, lists, rng)


def count(tries: list[tuple]) -> dict:
    reasons = [reason for reason, _ in tries if reason]
    return {"no_reading": {reason: reasons.count(reason) for reason in sorted(set(reasons))},
            "yes": [sum(found[n] for reason, found in tries if not reason) for n in range(len(LINKS))]}


# ---------------------------------------------------------------- the words, as the plan fixes them

def unread(cell: dict) -> int:
    return sum(cell["no_reading"].values())


def word(cell: dict, link: int) -> str:
    if unread(cell) > 0.2 * TRIES:
        return NOT_READ
    low, high = d63.interval(cell["yes"][link], TRIES)
    return ENOUGH if low > 0.8 else TOO_FEW if high < 0.8 else AT_LINE


def smallest(words: dict[int, str], good) -> int | None:
    """The smallest number of pairs whose word is good, if every larger number's word is good too."""
    found = None
    for pairs in sorted(words, reverse=True):
        if not good(words[pairs]):
            break
        found = pairs
    return found


def false_alarms(cells: dict) -> dict:
    readable = {name: (cell["yes"][0], TRIES - unread(cell)) for name, cell in cells.items()}
    bad = [name for name, (yes, tries) in readable.items()
           if tries >= 100 and binomtest(yes, tries).proportion_ci(0.999, method="exact").low > d63.LEVEL]
    yes, tries = (sum(part) for part in zip(*readable.values()))
    pooled = d63.interval(yes, tries)
    return {"word": "too many false alarms" if bad or pooled[0] > d63.LEVEL else "as chance allows", "shapes": bad, "yes": yes, "readable": tries,
            "interval": pooled, "highest": max((yes / tries, name) for name, (yes, tries) in readable.items() if tries >= 100)}


def prediction(name: str, found: str) -> str:
    holds = (NOT_READ,) if name == "UniAD's size" else (NOT_READ, TOO_FEW)
    return "holds" if found in holds else "undecided" if found == AT_LINE and name == "H29's shape" else "is wrong"


def beside_d67(cells: dict) -> list[tuple]:
    """The six shapes that are D67's own: its 0% (column D) and 30% (column E) counts beside these."""
    before, out = json.loads(d67.RESULTS.read_text()), []
    for name, made in GRID.items():
        if made in d67.GRID:
            old = before[str(d67.GRID.index(made))]
            for column, link in (("D", 0), ("E", 0.3)):
                mine, theirs = cells[name]["yes"][LINKS.index(link)], old[column]["matched_yes"]
                p = fisher_exact([[mine, TRIES - mine], [theirs, d67.TRIES - theirs]]).pvalue
                out.append((name, link, mine, theirs, unread(cells[name]), old["no_reading"], float(p)))
    return out


# ---------------------------------------------------------------- the tables

def drives(seeds: int, pairs: int) -> int:
    """Drives with their twins that give this many failing pairs, if a pair fails as often as D67 guesses (Beta(0.8, 0.9) a drive)."""
    fails = 1 - prod((0.9 + i) / (1.7 + i) for i in range(seeds))
    return int(round(2 * seeds * pairs / fails, -1))


def size_cell(cells: dict, seeds: int, types: int, link: int, cost: bool = False) -> str:
    """The smallest usable size, and how often the next smaller size run finds the link. Or the drives that the smallest size costs."""
    names = {pairs: f"{seeds} seeds, {types} types, {pairs} pairs" for pairs in PAIRS if not left_out(seeds, types, pairs)}
    words = {pairs: word(cells[name], link) for pairs, name in names.items()}
    found = smallest(words, lambda w: w == ENOUGH)
    if found is None:
        return f"more than {max(words)}"
    if cost:
        return f"{drives(seeds, found):,}"
    below = max((pairs for pairs in words if pairs < found), default=None)
    if below is None:
        return f"{found} (smallest run)"
    return f"{found} ({below}: {cells[names[below]]['yes'][link] / TRIES:.0%}{ {AT_LINE: '*', NOT_READ: ' not read'}.get(words[below], '')})"


def readable_from(cells: dict, seeds: int, types: int) -> str:
    words = {pairs: word(cells[f"{seeds} seeds, {types} types, {pairs} pairs"], 0) for pairs in PAIRS if not left_out(seeds, types, pairs)}
    found = smallest(words, lambda w: w != NOT_READ)
    return f"more than {max(words)}" if found is None else f"{found} (smallest run)" if found == min(words) else str(found)


def summary(cells: dict) -> list[str]:
    head = ["| Seeds | Types | Can be read from | 50% link | 30% link | 20% link | Drives for 50%, 30%, 20% |", "|---:|---:|---:|---|---|---|---|"]
    return head + [f"| {s} | {t} | {readable_from(cells, s, t)} | " + " | ".join(size_cell(cells, s, t, n) for n in (3, 2, 1)) + " | "
                   + ", ".join(size_cell(cells, s, t, n, cost=True) for n in (3, 2, 1)) + " |" for s in SEEDS for t in TYPES]


def percent(yes: int, tries: int) -> str:
    low, high = d63.interval(yes, tries) if tries else (0, 1)
    return f"{yes}/{tries} [{100 * low:.1f}, {100 * high:.1f}]"


def every_cell(cells: dict) -> list[str]:
    lines = ["| Shape | Failing drives | No reading: cannot trade, too few deals | False alarms, of the readable | 20% link | 30% link | 50% link |",
             "|---|---:|---:|---|---|---|---|"]
    for name, cell in cells.items():
        why = [sum(n for reason, n in cell["no_reading"].items() if ("move" in reason) == move) for move in (True, False)]
        links = " | ".join(f"{cell['yes'][n] / TRIES:.0%} {word(cell, n)}" for n in (1, 2, 3))
        lines.append(f"| {name} | {SHAPES[name][2]:,} | {why[0]}, {why[1]} | {percent(cell['yes'][0], TRIES - unread(cell))} | {links} |")
    return lines


def tables(cells: dict) -> str:
    named = {name: word(cells[name], LINKS.index(0.3)) for name in NAMED}
    level = [(f"6 seeds, {t} types, 40 pairs", f"many failures, {t} types") for t in (2, 7)]
    differ = [(name, LINKS[n]) for grid, name in level for n in (1, 2, 3) if word(cells[grid], n) != word(cells[name], n)]
    return "\n".join([*summary(cells), "", *every_cell(cells), "", f"false alarms: {false_alarms(cells)}", "beside D67:", *map(str, beside_d67(cells)),
                      *(f"{name}: {named[name]}, the prediction {prediction(name, named[name])}" for name in ("UniAD's size", "H29's shape")),
                      f"words that differ with many failures: {differ or 'none'}"])


def main(part: str) -> None:
    cells, start = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}, time.monotonic()
    if part == "read":
        print(tables({name: cells[name] for name in SHAPES}))
        return
    for number, name in enumerate(SHAPES):
        if name not in cells and time.monotonic() - start < float(part):
            cells[name] = count(d67.side_by_side(one_try, [(number, attempt) for attempt in range(TRIES)]))
            RESULTS.write_text(json.dumps(cells) + "\n")
    print(f"{len(cells)} of {len(SHAPES)} shapes done, {time.monotonic() - start:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1])
