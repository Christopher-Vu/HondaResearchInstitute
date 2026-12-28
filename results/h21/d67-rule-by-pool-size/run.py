"""D67: does a bigger pool, or a rival's list without wasted places, make the lead rule fair? On made-up pools only.

Protocol docs/research/experiments/d67-rule-by-pool-size/protocol.md (32361094, open points fixed in ab194cba), committed before this file.
The only data file it opens is the test pools' route manifest. Every outcome and every group is made up. The scorer, the bootstrap, the deals and
the list rule are the study's own, imported.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d67-rule-by-pool-size/run.py PART

PART is dial, line1, line2 or a grid row (0 to 8), in this order, and adds its counts to results.json. PART read prints the tables and the words.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
from types import ModuleType

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results.json"


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


read = load("d67_h29_read", "docs/research/experiments/h29-fresh-tfpp-captions/read.py")
# D63 imports made_up.py, which opens H28's stored captions when it loads. Two empty modules stand in its place during the import.
stand_ins = {name: ModuleType(name) for name in ("made_up", "real_pool")}
stand_ins["real_pool"].read = read
before = {name: sys.modules.get(name) for name in stand_ins}
sys.modules.update(stand_ins)
d66 = load("d67_d66_run", "results/h21/d66-test-pool-checks/run.py")
sys.modules.update({name: module for name, module in before.items() if module})
for name in [name for name, module in before.items() if not module]:
    del sys.modules[name]
d62, d63, views, ROW, RIVAL = d66.d62, d66.d63, d66.views, d66.ROW, d66.RIVAL
lists = load("d67_cache_methods", "docs/research/experiments/f2d-dev-simlingo/cache_methods.py")

TYPES: dict[str, list[str]] = defaultdict(list)
for entry in json.loads((REPO / "configs/rollout/f2d-test-simlingo.manifest.json").read_text()):
    if entry["role"] == "pilot_slice" and entry["pair"] not in TYPES[entry["practice_gaps"][0]]:
        TYPES[entry["practice_gaps"][0]].append(entry["pair"])

WORKERS, DIAL_POOLS, GATE_POOLS, GATE_TRIES, TRIES, DEALS = 4, 300, 60, 200, 600, 199
CAPTION_PAIR, RIVAL_PAIR, LEVELS = 0.6, 0.7, 12
# units, pairs behind them, failing drives, seeds, then the printed mean lead, counts of lines 1 and 2, and wasted places of the real pool
GATE = {"H28, seeds 27 to 31": ((7, 40, 315, 5), 0.0020, 20, 4, 4), "H28, seeds 27 to 29": ((5, 27, 188, 3), 0.0048, 17, 11, 2),
        "H28, seeds 30 and 31": ((5, 33, 127, 2), 0.0073, 32, 18, 2), "H29": ((5, 16, 340, 6), 0.0089, 96, 160, 4)}
GRID = [*((7, 40 * c, 357 * c, 6, c) for c in (1, 2, 4, 8)), *((2, 10 * c, 357 * c, 6, c) for c in (1, 2, 4, 8)), (2, 10, 837, 6, 1)]
COLUMNS = {"A": (0, 0, False, 0), "B": (0, 0, False, 3), "C": (0, 0, True, 0), "D": (0, 0, True, 3),
           "E": (0.3, 0, True, 3), "F": (0.3, 0.3, True, 3)}  # link of captions, link of rival, both follow routes, peels


# ---------------------------------------------------------------- one made-up pool and its two lists

def made_up_pool(rng, units: int, behind: int, failing: int, seeds: int, size: int = 1):
    pairs = {t: [f"{p}.{copy}" for p in named for copy in range(size)] for t, named in TYPES.items()}
    drawn: list[str] = []
    while sum(len(pairs[t]) for t in drawn) < behind:
        drawn = rng.choice([t for t in pairs if t != views.CEILING_CONTROL], units, replace=False).tolist()
    cards, least, chosen = [(t, p) for t in drawn for p in pairs[t]], 3 if seeds == 2 else 2, []
    while min(sum(t == unit for t, _ in chosen) for unit in drawn) < least:
        chosen = [cards[i] for i in rng.choice(len(cards), behind, replace=False)]
    fails = {}
    for unit in drawn:
        mine: dict = {}
        while sum(f.sum() for f in mine.values()) < views.MIN_FAILING:
            mine = {(p, "pilot_slice"): failing_pair(rng, seeds) for t, p in chosen if t == unit}
        fails |= mine
    free = [(p, role) for t, named in pairs.items() for p in named for role in ("pilot_slice", "pilot_neighbourhood")
            if role == "pilot_neighbourhood" or t not in drawn]
    chance = np.repeat(rng.gamma(0.5, size=len(free)) + 0.01, seeds)
    rest = np.zeros(len(chance), bool)
    rest[rng.choice(len(chance), failing - sum(f.sum() for f in fails.values()), replace=False, p=chance / chance.sum())] = True
    fails |= dict(zip(free, rest.reshape(-1, seeds)))
    never = np.zeros(seeds, bool)
    return views.Model("made up", [
        {"id": f"{p} {role} {seed}", "pair": p, "role": role, "failed": bool(failed), "practice_gaps": [t] if role == "pilot_slice" else [],
         "neighbourhood_of": [] if role == "pilot_slice" else [t]}
        for t, named in pairs.items() for p in named for role in ("pilot_slice", "pilot_neighbourhood")
        for seed, failed in enumerate(fails.get((p, role), never))]), drawn


def failing_pair(rng, seeds: int) -> np.ndarray:
    fails = np.zeros(seeds, bool)
    while not fails.any():
        fails = rng.random(seeds) < rng.beta(0.8, 0.9)
    return fails


def shared_names(model, rng, link: float, pair: float) -> dict[str, str]:
    """What a failing drive is known by: its type (a twin has none), else its pair, else nothing that another drive shares."""
    return {r["id"]: r["practice_gaps"][0] if rng.random() < link and r["practice_gaps"] else r["pair"] if rng.random() < pair else r["id"]
            for r in model.routes if r["failed"]}


def caption_row(model, rng, link: float, routes: bool) -> list:
    name_of, runs = shared_names(model, rng, link, CAPTION_PAIR * routes), []
    names = list(dict.fromkeys(name_of.values()))
    for _ in range(read.RUNS):
        sizes = rng.dirichlet(np.full(rng.integers(8, 11), 5.0))
        group_of, groups = dict(zip(names, rng.choice(len(sizes), len(names), p=sizes))), defaultdict(list)
        for route, name in name_of.items():
            groups[group_of[name]].append(route)
        runs.append(sorted(groups.values(), key=len, reverse=True))
    return runs


def rival_list(model, rng, link: float, routes: bool, peels: int) -> list[list[str]]:
    """One tree on a line of drives: the first splits peel off one drive each, the others cut the largest group in two."""
    name_of = shared_names(model, rng, link, RIVAL_PAIR * routes)
    place = {name: rng.random() for name in dict.fromkeys(name_of.values())}
    line = sorted(name_of, key=lambda route: (place[name_of[route]], rng.random()))
    cuts = [np.zeros(len(line), int)]
    for split in range(LEVELS):
        labels = cuts[-1].copy()
        largest = np.flatnonzero(labels == np.bincount(labels).argmax())
        labels[rng.choice(largest) if split < peels else largest[:round(len(largest) * rng.uniform(0.25, 0.75))]] = split + 1
        cuts.append(labels)
    found = lists.axes_from_partitions(lambda k: cuts[k - 1], np.ones(len(line), bool), line, "made up")
    return [axis["rollouts"] for axis in found[:views.AXIS_BUDGET]]


def both_lists(model, rng, column: tuple) -> tuple[list, list]:
    captions, rival, routes, peels = column
    return caption_row(model, rng, captions, routes), rival_list(model, rng, rival, routes, peels)


# ---------------------------------------------------------------- the gate: are these pools like the real ones?

def dial_lead(shape: int, peels: int, attempt: int) -> float:
    rng = np.random.default_rng([67, 0, shape, peels, attempt])
    model, units = made_up_pool(rng, *list(GATE.values())[shape][0])
    captions, rival = both_lists(model, rng, (0, 0, False, peels))
    table = d63.Table(model, {ROW: captions, RIVAL: [rival]}, units)
    score = table.scores(table.labels[None])
    return float(score[d63.LOCKED, ROW][0] - score[d63.LOCKED, RIVAL][0])


def dial() -> dict:
    out = {}
    for shape, (name, (_, printed, *_)) in enumerate(GATE.items()):
        means = [float(np.mean(side_by_side(dial_lead, [(shape, peels, i) for i in range(DIAL_POOLS)]))) for peels in range(4)]
        out[name] = {"mean_lead_by_peels": means, "peels": int(np.argmin(np.abs(np.array(means) - printed)))}
    return out


def shuffled(groups: list, rng) -> list[list[str]]:
    """The same list with every size and overlap kept, and every drive swapped for a random one of the list, as in made_up.py."""
    routes = sorted(set().union(*groups))
    swap = dict(zip(routes, rng.permutation(routes).tolist()))
    return [[swap[route] for route in group] for group in groups]


def line_1(shape: int, peels: int, number: int) -> int:
    rng = np.random.default_rng([67, 1, shape, number])
    model, units = made_up_pool(rng, *list(GATE.values())[shape][0])
    pool, (captions, rival) = read.weighted(model), both_lists(model, rng, (0, 0, False, peels))
    return sum(read.lead(pool, [shuffled(run, rng) for run in captions], [shuffled(rival, rng)], units)["interval"][0] > 0
               for _ in range(GATE_TRIES))


def line_2(shape: int, peels: int, number: int) -> int:
    rng = np.random.default_rng([67, 2, shape, number])
    model, units = made_up_pool(rng, *list(GATE.values())[shape][0])
    (failing, weights), (captions, rival) = read.weighted(model), both_lists(model, rng, (0, 0, True, peels))
    table, count = d63.Table(failing, {ROW: captions, RIVAL: [rival]}, units), 0
    for labels in table.deal(d63.MAIN, GATE_TRIES, rng):
        unit_of = {p: [units[label]] for p, label in zip(table.pairs, labels) if label != d63.NO_UNIT}
        dealt = views.Model("dealt", [{**r, "practice_gaps": unit_of.get(r["pair"], r["practice_gaps"])} if d63.in_play(r) else r
                                      for r in failing.routes])
        count += read.lead((dealt, weights), captions, [rival], units)["interval"][0] > 0
    return int(count)


def gate_line(line, dials: dict) -> dict:
    return {name: side_by_side(line, [(shape, dials[name]["peels"], i) for i in range(GATE_POOLS)]) for shape, name in enumerate(GATE)}


# ---------------------------------------------------------------- the grid

def one_try(row: int, attempt: int) -> dict:
    """One new pool and its deals, scored with the two lists of every column."""
    rng = np.random.default_rng([67, 3, row, attempt])
    model, units = made_up_pool(rng, *GRID[row])
    pool, rows, leads = read.weighted(model), {}, {}
    for number, (column, made) in enumerate(COLUMNS.items()):
        captions, rival = both_lists(model, np.random.default_rng([67, 4, row, number, attempt]), made)
        leads[column] = read.lead(pool, captions, [rival], units)
        rows |= {f"{column} {ROW}": captions, f"{column} {RIVAL}": [rival]}
    table = d63.Table(pool[0], rows, units)
    scores = table.scores(np.vstack([table.labels[None], table.deal(d63.MATCHED, DEALS, rng), table.deal(d63.MAIN, DEALS, rng)]))
    out = {"unread": d66.unread(table) is not None}
    for column, lead in leads.items():
        dealt = scores[d63.LOCKED, f"{column} {ROW}"] - scores[d63.LOCKED, f"{column} {RIVAL}"]
        out[column] = {"word": d62.lead_word(lead["interval"]), "lead": lead["delta"],
                       "matched": bool(d63.shares(dealt[1:DEALS + 1], dealt[0]) <= d63.LEVEL),
                       "main": bool(d63.shares(dealt[DEALS + 1:], dealt[0]) <= d63.LEVEL)}
    return out


def grid_row(row: int) -> dict:
    tries = side_by_side(one_try, [(row, i) for i in range(TRIES)])
    return {"no_reading": sum(t["unread"] for t in tries), **{column: {
        "captions": sum(t[column]["word"] == "above 0" for t in tries), "rival": sum(t[column]["word"] == "below 0" for t in tries),
        "matched_yes": sum(t[column]["matched"] and not t["unread"] for t in tries), "main_yes": sum(t[column]["main"] for t in tries),
        "mean_lead": float(np.mean([t[column]["lead"] for t in tries]))} for column in COLUMNS}}


def side_by_side(work, jobs: list) -> list:
    with Pool(WORKERS) as pool:
        return pool.starmap(work, jobs, chunksize=5)


# ---------------------------------------------------------------- the words, as the plan fixes them

def alike(counts: dict[str, list[int]], printed: dict[str, int]) -> str:
    inside = sum(np.percentile(counts[name], 5) <= real <= np.percentile(counts[name], 95) for name, real in printed.items())
    *others, h29 = (np.median(found) for found in counts.values())
    return "alike" if inside >= 3 and h29 > max(others) else "not alike"


def fair(count: int) -> str:
    low, high = d63.interval(count, TRIES)
    return "fair enough" if high < 0.10 else "not fair" if low > 0.10 else "in between"


def more_routes(by_size: list[dict[str, str]]) -> str:
    """One dict of cell words (column -> word) for each of the sizes 1, 2, 4 and 8."""
    if "not fair" in by_size[-1].values():
        return "size does not mend it"
    if not any("not fair" in words.values() for words in by_size):
        return "nothing to mend"
    mended = {word for words in by_size[2:] for word in words.values()} == {"fair enough"}
    return "size mends it" if mended and "not fair" in by_size[0].values() else "cannot tell"


def clean_list(pools: list[dict[str, str]]) -> str:
    clean, wasted = ({words[column] for words in pools for column in columns if column in words} for columns in ("AC", "BD"))
    if "not fair" in clean:
        return "a clean list does not mend it"
    if "not fair" not in wasted:
        return "nothing to mend"
    return "a clean list mends it" if clean == {"fair enough"} else "cannot tell"


def leaks(found: dict) -> bool:
    readable = TRIES - found["no_reading"]
    return readable >= 100 and any(binomtest(found[column]["matched_yes"], readable).proportion_ci(0.999, method="exact").low > d63.LEVEL
                                   for column in "ABCD")


def percent(count: int, tries: int) -> str:
    low, high = d63.interval(count, tries) if tries else (0, 1)
    return f"{count}/{tries} [{100 * low:.1f}, {100 * high:.1f}]"


def tables(found: dict) -> str:
    lines, words = ["| Pool | Peels | Its wasted places | Mean lead: 0, 1, 2, 3 peels | Printed | Line 1: middle 90%, median | Real | "
                    "Line 2: middle 90%, median | Real |", "|---|---|---|---|---|---|---|---|---|"], {}
    for name, (_, lead, *real, wasted) in GATE.items():
        own = found["dial"][name]
        spread = [" to ".join(f"{v:.0f}" for v in np.percentile(found[line][name], (5, 95))) + f", {np.median(found[line][name]):.0f}"
                  for line in ("line1", "line2")]
        lines.append(f"| {name} | {own['peels']} | {wasted} | {', '.join(f'{m:+.4f}' for m in own['mean_lead_by_peels'])} | {lead:+.4f} | "
                     f"{spread[0]} | {real[0]} | {spread[1]} | {real[1]} |")
    for number, line in enumerate(("line1", "line2")):
        words[line] = alike(found[line], {name: real[2 + number] for name, real in GATE.items()})
    lines += ["", "| Units, pairs, failing | Column | Captions | Rival | Both | Word | Matched yes, of the readable | Main yes | Mean lead |",
              "|---|---|---|---|---|---|---|---|---|"]
    cells = [{column: fair(found[str(row)][column]["captions"] + found[str(row)][column]["rival"]) for column in "ABCD"} for row in range(len(GRID))]
    for row, (units, pairs, failing, *_) in enumerate(GRID):
        for column in COLUMNS:
            c, readable = found[str(row)][column], TRIES - found[str(row)]["no_reading"]
            lines.append(f"| {units}, {pairs}, {failing} | {column} | {percent(c['captions'], TRIES)} | {percent(c['rival'], TRIES)} | "
                         f"{percent(c['captions'] + c['rival'], TRIES)} | {cells[row].get(column, '')} | {percent(c['matched_yes'], readable)} | "
                         f"{percent(c['main_yes'], TRIES)} | {c['mean_lead']:+.4f} |")
    kept = "".join(columns for line, columns in (("line1", "AB"), ("line2", "CD")) if words[line] == "alike") or "ABCD"
    seen = [{column: word for column, word in words_of.items() if column in kept} for words_of in cells]
    enough = [found[str(row)]["E"]["matched_yes"] >= 500 for row in range(8)]
    return "\n".join([*lines, "", f"gate: {words}; columns read: {kept}",
                      f"more routes: 7 units: {more_routes(seen[:4])}; 2 units: {more_routes(seen[4:8])}", f"clean list: {clean_list(seen)}",
                      f"matched deal: {'leaks' if any(leaks(found[str(row)]) for row in range(len(GRID))) else 'holds'}",
                      f"no reading, of {TRIES}: {[found[str(row)]['no_reading'] for row in range(len(GRID))]}",
                      f"E found in 500 tries or more: 7 units {enough[:4]}, 2 units {enough[4:]}"])


def main(part: str) -> None:
    found = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    if part == "read":
        print(tables(found))
        return
    if part == "dial":
        found[part] = dial()
    elif part in ("line1", "line2"):
        found[part] = gate_line(line_1 if part == "line1" else line_2, found["dial"])
    else:
        found[part] = grid_row(int(part))
    RESULTS.write_text(json.dumps(found) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
