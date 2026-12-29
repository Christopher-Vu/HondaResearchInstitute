"""D73's trial: how often do made-up pools earn each word of the plan? No real outcome, group or description is read.

Protocol docs/research/experiments/d73-list-rule-test-pools/protocol.md (6893eb3c), "Tried on made-up pools before Chris is asked". The only data file
is the test pools' route manifest. Pools are D67's, and lists, scores, deals and words are run.py's own.

    export OMP_NUM_THREADS=1 PYTHONPATH=src
    python results/h21/d73-list-rule-test-pools/trial.py count TEMP SIZE LINE [LINE ...]   # about 100 seconds, then again until it says "done"
    python results/h21/d73-list-rule-test-pools/trial.py write TEMP                        # trial.json
    python results/h21/d73-list-rule-test-pools/trial.py tables                            # markdown from trial.json

SIZE is 0 (SimLingo), 1 (TF++) or 2 (UniAD), and LINE is 0 to 9 in the order of LINES. TEMP is a folder outside the repository.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("d73_trial_run", HERE / "run.py")
run = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = run
_spec.loader.exec_module(run)
d72, second, views = run.d72, run.second, run.views
d67 = d72.load_module("d73_d67_run", run.REPO / "results/h21/d67-rule-by-pool-size/run.py")

RESULTS = HERE / "trial.json"
PICKED, MOST, DEALS, SECONDS, SEEDS, WIDTH = 200, 2000, 999, 100, 6, 9
LIMIT = 0.20


class Size(NamedTuple):
    name: str
    types: int
    pairs: int
    failing: int
    left: int  # failing drives that stay scored
    groups: list
    truth: tuple  # the two p of world B whose mean lead lies on both sides of the printed one


SIZES = [Size("SimLingo", 7, 32, 357, 357, [10] * 5 + [9], (0.4, 0.5)), Size("TF++", 6, 28, 355, 230, [10] * 6, (0.7, 0.8)),
         Size("UniAD", 2, 10, 837, 837, [10] * 5 + [9], (0.7, 0.8))]


class Line(NamedTuple):
    world: str
    p: tuple  # the chance that a drive is named by its type: captions, behaviour
    q: tuple = (0.6, 0.6)  # else by its pair
    noise: float = 0.5


def lines_of(size: Size) -> list[Line]:
    alike = [Line("A", (p, p)) for p in (0, 0.3, 0.6)] + [Line("A", (0.6, 0.6), noise=noise) for noise in (0.3, 0.9)]
    return [*alike, *(Line("B", (p, 0)) for p in (0.3, *size.truth)), Line("C", (0, 0), (0.9, 0.3)), Line("D", (0.3, 0.3), (0.9, 0.3))]


# ---------------------------------------------------------------- one made-up pool

def some_leave(model, left: int, rng):
    """Pairs of one traffic seed, both drives together, leave at random until `left` failing drives are left."""
    pairs = defaultdict(list)
    for route in model.routes:
        pairs[route["pair"], route["id"].split()[-1]].append(route)
    failing, gone = sum(r["failed"] for r in model.routes), set()
    with_failure = [drives for drives in pairs.values() if any(r["failed"] for r in drives)]
    for i in rng.permutation(len(with_failure)):
        fallen = sum(r["failed"] for r in with_failure[i])
        if failing - fallen >= left:
            failing -= fallen
            gone |= {r["id"] for r in with_failure[i]}
    return views.Model(model.name, [r for r in model.routes if r["id"] not in gone])


def drawn_pool(size: Size, rng) -> tuple:
    """The whole pool, its scored part and its types. A pool with a type that has no failing drive left is drawn again."""
    while True:
        whole, types = d67.made_up_pool(rng, size.types, size.pairs, size.failing, SEEDS)
        scored = whole if size.left == size.failing else some_leave(whole, size.left, rng)
        if all(scored.failing_slice(t) for t in types):
            return whole, scored, types


def points(model, rng, p: float, q: float, noise: float, times: int) -> list[np.ndarray]:
    """One name for every failing drive, one random point for every name, and noise around it, drawn `times` times."""
    names = list(d67.shared_names(model, rng, p, q).values())
    place = {name: rng.normal(size=WIDTH) for name in dict.fromkeys(names)}
    middle = np.array([place[name] for name in names])
    return [middle + rng.normal(0, noise, middle.shape) for _ in range(times)]


def made_up(size: Size, line: Line, rng) -> "run.Made":
    whole, scored, types = drawn_pool(size, rng)
    fallen = [r["id"] for r in whole.routes if r["failed"]]
    stay = {r["id"] for r in scored.routes if r["failed"]}
    at = [i for i, drive in enumerate(fallen) if drive in stay]
    ids = [fallen[i] for i in at]
    (behaviour,) = points(whole, rng, line.p[1], line.q[1], line.noise, 1)
    seen = [x[at] for x in points(whole, rng, line.p[0], line.q[0], line.noise, len(size.groups))]
    stored = d72.stored_recipe(behaviour, fallen)
    captions = [d72.cut_once(x, ids, k) for x, k in zip(seen, size.groups)]
    bench = d72.Bench("made up", scored, types, {run.RIVAL: run.d66.places([stored], stay)}, {run.ROW: captions}, {})
    return run.Made(bench, ids, stored, (behaviour, fallen), seen)


# ---------------------------------------------------------------- its words

def above_in_every_version(board, rivals: list, row) -> bool:
    return all(d72.above(d72.summary(board.lead((row, rival)))) for rival in rivals)


def one_pool(size: Size, line: Line, rng) -> dict:
    """The words before the limit of four types, so that UniAD's size gets its streams, its dealt words and its counts like the other two."""
    made = made_up(size, line, rng)
    with run.places_kept(), patch.object(d72, "TRIES", DEALS), patch.object(run, "LEAST_TYPES", 0):
        board = run.Board(made.bench)
        found = run.read_ways(board, made)
        cases, reads, printed = found["cases"], found["reads"], run.versions_of(made)[-1]
        if found["failed"]:
            raise RuntimeError(f"a check failed on a made-up pool: {found['failed']}")
        joint = run.joint_word(run.LEAST_TYPES, found["above"]).split(" (")[0]
        first = board.unread is None and board.dealt_word(cases[1, printed].before) == run.d63.ABOVE
        joined = [second.nested_union(groups, second.random_tree(len(groups), rng)) for groups in made.captions]
        return {"picked": d72.above(reads[1, printed]["cells"]["L0"]), "joint": joint, "failing_way": [w for w, on in found["above"].items() if not on],
                "sizes": [run.way_size(run.LEAST_TYPES, [reads[way, v] for v in run.versions_of(made)]) for way in run.WAYS],
                "first_word": first, "three_words": first and all(read["dealt"] == run.d63.ABOVE for read in reads.values()),
                "L0": reads[1, printed]["cells"]["L0"]["point"], "L1": {f"{way}{v}": read["cells"]["L1"]["point"] for (way, v), read in reads.items()},
                "random_joins": above_in_every_version(board, [cases[2, v].before[1] for v in run.versions_of(made)], joined),
                "six": above_in_every_version(board, [run.six_lists(made)], made.captions)}


# ---------------------------------------------------------------- the parts

def state_file(temp: Path, size: int, line: int) -> Path:
    return temp / f"{size}-{line}.jsonl"


def pools_of(temp: Path, size: int, line: int) -> list[dict]:
    """The pools so far. Their numbers must run from 0 without a gap, which two calls at one time on the same line would break."""
    path = state_file(temp, size, line)
    pools = [json.loads(text) for text in path.read_text().splitlines()] if path.exists() else []
    if [pool["pool"] for pool in pools] != list(range(len(pools))):
        raise SystemExit(f"{path}: the pools are not numbered in order")
    return pools


def complete(pools: list[dict]) -> bool:
    return sum(pool["picked"] for pool in pools) >= PICKED or len(pools) >= MOST


def count(temp: Path, size: int, lines: list[int]) -> None:
    """Goes on where the last call stopped. The random stream of a pool is its number, so a stop changes nothing."""
    end = time.time() + SECONDS
    for line in lines:
        pools, spec = pools_of(temp, size, line), lines_of(SIZES[size])[line]
        with state_file(temp, size, line).open("a") as out:
            while not complete(pools) and time.time() < end:
                pools.append({"pool": len(pools), **one_pool(SIZES[size], spec, np.random.default_rng([73, size, line, len(pools)]))})
                out.write(json.dumps(pools[-1]) + "\n")
        print(f"{SIZES[size].name}, line {line}: {len(pools)} pools, {sum(pool['picked'] for pool in pools)} picked{', done' if complete(pools) else ''}", flush=True)


def above_in(way: int):
    return lambda pool: way not in pool["failing_way"]


def tally(pools: list[dict]) -> dict:
    def number(wanted) -> int:
        return sum(map(wanted, pools))
    names = list(pools[0]["L1"])
    return {"pools": len(pools), "joint": dict(Counter(pool["joint"] for pool in pools)),
            "one_way_only": {way: number(lambda pool, way=way: pool["joint"] == run.ONE_WAY and above_in(way)(pool)) for way in run.WAYS},
            "sizes": {way: dict(Counter(pool["sizes"][way - 1] for pool in pools)) for way in run.WAYS},
            "first_dealt_word": number(lambda pool: pool["first_word"]),
            "both_ways_and_the_first_dealt_word": number(lambda pool: pool["joint"] == run.BOTH and pool["first_word"]),
            "both_ways_and_three_dealt_words": number(lambda pool: pool["joint"] == run.BOTH and pool["three_words"]),
            "way_1_above": number(above_in(1)), "way_2_above": number(above_in(2)), "way_2_joined_at_random": number(lambda pool: pool["random_joins"]),
            "six_groups_above": number(lambda pool: pool["six"]), "six_groups_not_above_but_way_1_is": number(lambda pool: not pool["six"] and above_in(1)(pool)),
            "mean_L0": float(np.mean([pool["L0"] for pool in pools])), "mean_L1": {name: float(np.mean([pool["L1"][name] for pool in pools])) for name in names}}


def write(temp: Path) -> None:
    found = {}
    for number, size in enumerate(SIZES):
        found[size.name] = []
        for at, line in enumerate(lines_of(size)):
            pools = pools_of(temp, number, at)
            if not complete(pools):
                raise SystemExit(f"{size.name}, line {at}: not done")
            picked = [pool for pool in pools if pool["picked"]]
            found[size.name].append({**line._asdict(), "all": tally(pools), "picked": tally(picked)})
    RESULTS.write_text(json.dumps({"protocol_commit": "6893eb3c", "deals": DEALS, "sizes": found}, indent=1) + "\n")


# ---------------------------------------------------------------- markdown

WORDS = {**{f"`{word}`": (lambda found, word=word: found["joint"].get(word, 0)) for word in (run.BOTH, run.NEITHER)},
         **{f"`{run.ONE_WAY}`, way {way}": (lambda found, way=str(way): found["one_way_only"][way]) for way in run.WAYS},
         **{f"Size word of way {way}: `{word}`": (lambda found, way=str(way), word=word: found["sizes"][way].get(word, 0))
            for way in run.WAYS for word in (d72.GOES, d72.GOES_LEFT, d72.STAYS, d72.CANNOT)}}


def share(number: int, of: int) -> str:
    return f"{100 * number / of:.0f}%"


def rates(lines: list[dict], number) -> list[str]:
    """The two rates that stand beside a word: the highest of world A's lines, and the two last lines of world B. All over the picked pools."""
    of = {world: [share(number(line["picked"]), line["picked"]["pools"]) for line in lines if line["world"] == world] for world in "AB"}
    return [max(of["A"], key=lambda text: int(text[:-1])), " and ".join(of["B"][1:])]


def joint_counts(found: dict) -> str:
    return ", ".join(str(found["joint"].get(word, 0)) for word in (run.BOTH, run.ONE_WAY, run.NEITHER))


def means(found: dict) -> str:
    return "; ".join(" and ".join(f"{value:+.3f}" for key, value in found["mean_L1"].items() if key.startswith(way)) for way in "12")


def line_row(line: dict) -> str:
    every, picked, p, q = line["all"], line["picked"], line["p"], line["q"]
    return (f"| {line['world']}, p {p[0]:g} and {p[1]:g}, q {q[0]:g} and {q[1]:g}, noise {line['noise']:g} | {picked['pools']} of {every['pools']} | {joint_counts(picked)} | "
            f"{joint_counts(every)} | {picked['both_ways_and_the_first_dealt_word']}, {picked['both_ways_and_three_dealt_words']} | {means(picked)} | {means(every)} | "
            f"{', '.join(share(every[name], every['pools']) for name in ('way_1_above', 'way_2_above', 'way_2_joined_at_random'))} |")


def tables() -> None:
    sizes = json.loads(RESULTS.read_text())["sizes"]
    for name, lines in sizes.items():
        print(f"\n### {name}'s size\n\n| World | L0 above 0 | Of these: both ways, one way only, neither way | All pools: the same three | Both ways with the first dealt word, "
              "with all three | Mean L1 of these: way 1; way 2 | Mean L1 of all: way 1; way 2 | L1 above 0 in all pools: way 1, way 2, joined at random |\n" + "|---|" + "---:|" * 7)
        print("\n".join(map(line_row, lines)))
    with_word = [name for name, lines in sizes.items() if name != "UniAD"]
    print("\n| Word | " + " | ".join(f"{name}: equal signals, highest of five lines | {name}: a true lead, two lines" for name in with_word) + " |\n" + "|---|" + "---:|" * 4)
    for word, number in WORDS.items():
        print(f"| {word} | " + " | ".join(cell for name in with_word for cell in rates(sizes[name], number)) + " |")


if __name__ == "__main__":
    part, *rest = sys.argv[1:] or [""]
    if part == "count":
        count(Path(rest[0]), int(rest[1]), list(map(int, rest[2:])))
    elif part == "write":
        write(Path(rest[0]))
    elif part == "tables":
        tables()
    else:
        raise SystemExit(__doc__)
