"""The same questions on a real pool: does it hold the rehearsal's flaw, and how large a lead comes without any link to failure types?

    PYTHONPATH=src python results/h29/rehearsal-check/real_pool.py --pool POOL --caption axes.json

Post hoc, no bearing on any word. It prints totals only: no failure type, group name or route id. On H29 only someone who may open its
private drives can run it. --axes and --mapping are for pools that keep those files elsewhere, as H28's do.
"""
import argparse
import json
import sys
from collections import defaultdict
from itertools import combinations, islice
from pathlib import Path

import numpy as np

from made_up import behaviour_groups, fill, read, show, shuffled

TRIES = 200
H29_UNITS = [3, 3, 3, 3, 4]  # 16 failing pairs behind 5 units (results/h29/report.md); how they split is not published
CHANCE = "1. Random captions, B3-behaviour's list with its routes shuffled"


def quiet_crash(kind, error, trace) -> None:
    print(f"crashed: {kind.__name__} (message withheld, it could hold a name)", file=sys.stderr)


def share_same_kind(groups: list[list[str]], pair: dict) -> tuple[float, float]:
    """How often two failures have the same logged infraction: two of one pair, and two of different pairs."""
    kind = {route: n for n, group in reversed(list(enumerate(groups))) for route in group}
    same = defaultdict(list)
    for a, b in combinations(sorted(kind), 2):
        same[pair[a] == pair[b]].append(kind[a] == kind[b])
    return float(np.mean(same[True])), float(np.mean(same[False]))


def dealt(model, units: list[str], pair: dict, counts: list[int], rng):
    """The failing pairs behind the units are dealt again into made-up units, with `counts` pairs each. The lists stay as they are."""
    behind = sorted({pair[route] for unit in units for route in model.failing_slice(unit)})
    cards = iter(rng.permutation(behind))
    unit_of = {p: f"unit {n}" for n, count in enumerate(counts) for p in islice(cards, count)}
    routes = [{**r, "practice_gaps": [unit_of.get(pair[r["id"]], "none")]} if r["role"] == "pilot_slice" else r for r in model.routes]
    return read.views.Model(model.name, routes), [f"unit {n}" for n in range(len(counts))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--caption", type=Path, required=True)
    parser.add_argument("--axes", type=Path, help="folder with b3_behaviour.json and b3_infraction.json, if not POOL")
    parser.add_argument("--mapping", type=Path, help="if not POOL/mapping.json")
    args = parser.parse_args()
    full = read.load_pool(args.pool / "manifest.json", args.pool / "routes.jsonl")
    mapping = json.loads((args.mapping or args.pool / "mapping.json").read_text())["mapping"]
    failing, pair = sorted(read.failing_ids(full)), {r["id"]: read.views.pair_key(r) for r in full.routes}
    seen = set(failing) & {m["route"] for m in mapping.values()}
    scored = read.subset(full, lambda r: r["id"] not in set(failing) - seen)
    units, (model, weights) = read.primary_units(full), read.weighted(scored)
    captions = read.views.read_axes(args.caption)
    (rival,), (infraction,) = (read.views.read_axes((args.axes or args.pool) / f"b3_{n}.json") for n in ("behaviour", "infraction"))

    real = read.lead((model, weights), captions, [rival], units)
    print("as read:", read.shown(real))
    print("two failures with the same logged infraction: {:.2f} within a pair, {:.2f} between pairs".format(*share_same_kind(infraction, pair)))
    counts = [len({pair[route] for route in model.failing_slice(unit)}) for unit in units]
    rows = defaultdict(list)
    for attempt in range(TRIES):
        rng = np.random.default_rng([3, attempt])
        by_chance = [fill([len(group) for group in run], rng.permutation(sorted(seen))) for run in captions]
        speed = {i: rng.random() * 8 for i in full.ids}
        for name, row, other, (pool, names) in (
                (CHANCE, by_chance, shuffled(rival, rng), (model, units)),
                ("2. Both real lists, the pairs dealt again into units of the real sizes", captions, rival,
                 dealt(model, units, pair, counts, rng)),
                ("3. The same, dealt into H29's unit sizes (5 units, 16 pairs)", captions, rival, dealt(model, units, pair, H29_UNITS, rng)),
                ("4. Random captions, a made-up rival with the rehearsal's flaw", by_chance,
                 behaviour_groups(full, speed, {i: int(i) % 3 for i in failing}), (model, units)),
                ("5. Random captions, the same made-up rival without the flaw", by_chance,
                 behaviour_groups(full, speed, {i: rng.integers(3) for i in failing}), (model, units))):
            rows[name].append(read.lead((pool, weights), row, [other], names))
    chance = np.array([found["rival"] for found in rows[CHANCE]])
    print(f"B3-behaviour's list {real['rival']:.4f}; with its routes shuffled {chance.mean():.4f}, and below the real one in "
          f"{np.sum(chance < real['rival'])} of {TRIES}")
    show(rows, real["delta"])


if __name__ == "__main__":
    sys.excepthook = quiet_crash
    main()
