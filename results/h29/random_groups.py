"""How often does H29's fixed rule say `replicates` when the caption groups hold random failures?

    python results/h29/random_groups.py --pool POOL --caption axes.json

Each try keeps the sizes of the real caption groups in all 6 runs and fills them with random failing routes. The rival is the pool's real
B3-behaviour row. Added before the read, with no bearing on the word (protocol.md). It prints no type, group name or route id.
"""
import argparse
import random
from collections import Counter
from pathlib import Path

import numpy as np

import recount

TRIES, DRAWS = 40, 2_000


def filled_at_random(sizes: list[int], routes: list[str], rng: random.Random) -> list[list[str]]:
    order = iter(rng.sample(routes, len(routes)))
    return [[route for route, _ in zip(order, range(size))] for size in sizes]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--caption", type=Path, required=True)
    args = parser.parse_args()
    pool = recount.Pool(args.pool)
    units = recount.units_by_rule(pool, pool.scored)
    runs, _ = recount.caption_runs(args.caption, pool)
    behaviour = [axis["rollouts"] for axis in recount.json.loads((args.pool / "b3_behaviour.json").read_text())["axes"]]
    routes, words, leads, outside = sorted(pool.failing & pool.kept), Counter(), [], 0
    for attempt in range(TRIES):
        rng = random.Random(attempt)
        made_up = [filled_at_random([len(group) for group in run], routes, rng) for run in runs]
        found = recount.compare(pool, pool.kept, units, made_up, behaviour, draws=DRAWS)
        words[recount.word(pool, units, found)] += 1
        leads.append(found["difference"])
        outside += not found["interval"][0] <= found["difference"] <= found["interval"][1]
    print(f"{TRIES} random groupings on {len(units)} units: {dict(words)}, lead {np.mean(leads):+.4f} on average "
          f"({min(leads):+.4f} to {max(leads):+.4f}), outside its own interval {outside} times")


if __name__ == "__main__":
    main()
