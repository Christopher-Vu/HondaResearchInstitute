"""How much does H29's lead depend on the places that B3-behaviour's list wastes? Post hoc: written after the read, no bearing on the word.

    python results/h29/rival_places.py --pool POOL --caption axes.json --second axes2.json

A row counts its first 10 distinct groups. Two of B3-behaviour's groups nearly repeat an earlier one and two hold one route each, so they take
places and add almost nothing. This drops them from every row by the same rule and scores again. It prints no type, group name or route id.
"""
import argparse
from pathlib import Path

import recount

NEAR_COPY = 0.95  # chosen after the read, so 0.80 and 0.96 are shown too


def overlap(a: set, b: set) -> float:
    return len(a & b) / len(a | b)


def tidy(groups: list[list[str]], cut_off: float, smallest: int) -> list[list[str]]:
    kept: list[set] = []
    for group in map(set, groups):
        if len(group) >= smallest and not any(overlap(group, earlier) > cut_off for earlier in kept):
            kept.append(group)
    return [sorted(group) for group in kept]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--caption", type=Path, required=True)
    parser.add_argument("--second", type=Path, required=True)
    args = parser.parse_args()
    pool = recount.Pool(args.pool)
    units = recount.units_by_rule(pool, pool.scored)
    behaviour = [axis["rollouts"] for axis in recount.json.loads((args.pool / "b3_behaviour.json").read_text())["axes"]]
    described = [recount.caption_runs(path, pool)[0] for path in (args.caption, args.second)]
    for label, cut_off, smallest in (("as locked", 1, 1), ("no near copies", NEAR_COPY, 1), ("no one-route groups", 1, 2),
                                     ("neither", NEAR_COPY, 2), ("neither, cut-off 0.80", 0.80, 2), ("neither, cut-off 0.96", 0.96, 2),
                                     ("neither, and no group of 5 or fewer", NEAR_COPY, 6)):
        rival = tidy(behaviour, cut_off, smallest)
        reads = [recount.compare(pool, pool.kept, units, [tidy(run, cut_off, smallest) for run in runs], rival) for runs in described]
        print(f"{label}: {len(rival)} rival groups, rival {reads[0]['rival']:.3f}, " + "; ".join(
            f"captions {r['caption']:.3f}, lead {r['difference']:+.3f} [{r['interval'][0]:+.3f}, {r['interval'][1]:+.3f}]" for r in reads))


if __name__ == "__main__":
    main()
