#!/usr/bin/env python3
"""An independent second count of H29's primary number, written from the rules in words.

    recount.py --pool POOL --caption axes.json [--second axes2.json] [--output recount.json]

POOL holds manifest.json, routes.jsonl, mapping.json, b3_behaviour.json and b3_infraction.json. Nothing here comes from read.py,
score_views.py or the H27/H28 read code. No Fail2Drive type, group name or route id is ever printed, not even by a crash.

The rules, and where each is written:
R1  A route is scored if it has a true or false outcome. No outcome, or a skipped scenario, is lost.   protocol "Lost routes"
R2  No word if a seed has under 80% of its planned routes, the 27 pairs and the other 73 apart.        protocol "A full pool"
R3  Unit: at least 5 generalisation routes fail, at 1.5 times the base twins' rate or more, not Wall.  protocol "Question"
    The rates are over scored routes. Units are chosen before a route is dropped for missing frames.   protocol "The reading"
R4  A failing route without frames is dropped for every row.                                           protocol "Rows"
R5  Groups lose the dropped routes, then a row's first 10 distinct groups count, in the row's order.   A2, VARIANTS.md
R6  Unit score: the best Jaccard overlap in the first k groups, averaged over k = 1..10.               comparison-table.md
    A row's score is the plain mean over units. Two empty sets overlap 0.                              CLAUDE.md
R7  The caption score is the median over the 6 grouping runs, in every draw.                           protocol "The reading"
R8  A draw takes as many whole pairs as the pool has, with replacement. Units and groups stay fixed.   protocol "The reading"
R9  untested: under 2 units, under 4 failing pairs behind them, or a unit with over 20% of its
    failing routes without frames. Else replicates, reversed or not_shown from the 95% interval.       protocol "The reading"
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
PREFIX = "F2D_"
LEFT_OUT = "Wall"
TEST_POOL_UNITS = ("Animals", "BadParking", "FullyBlocked", "OppositeConstruction", "PedestriansOnRoad", "RightConstruction")
DEPTH, RUNS, DRAWS, SEED = 10, 6, 20_000, 290_113


class Stop(Exception):
    """A reason to give no word. Its text never holds a name or a route id."""


def quiet_crash(kind, error, trace):
    while trace and trace.tb_next:
        trace = trace.tb_next
    where = f"line {trace.tb_lineno}" if trace else "unknown line"
    print(f"crashed: {kind.__name__} at {where} (message withheld, it could hold a name)", file=sys.stderr)


# ---------------------------------------------------------------- the pool

class Pool:
    def __init__(self, folder: Path):
        planned = json.loads((folder / "manifest.json").read_text())
        self.pair = {e["id"]: e["pair"] for e in planned}
        self.seed = {e["id"]: e["seed"] for e in planned}
        self.hard = {e["id"] for e in planned if e["practice_gaps"]}  # the generalisation routes
        self.kind = {e["id"]: (e["practice_gaps"] or e["neighbourhood_of"])[0].removeprefix(PREFIX) for e in planned}
        if len(self.pair) != len(planned):
            raise Stop("the manifest names a route twice")
        rows = [json.loads(line) for line in (folder / "routes.jsonl").read_text().splitlines() if line.strip()]
        if len({r["id"] for r in rows}) != len(rows):
            raise Stop("routes.jsonl names a route twice")
        if {r["id"] for r in rows} - self.pair.keys():
            raise Stop("routes.jsonl has a route outside the manifest")
        outcome = {r["id"]: r.get("success") for r in rows if not r.get("scenario_skipped")}
        self.scored = {i for i, passed in outcome.items() if passed is not None}  # R1
        self.failing = {i for i in self.scored if not outcome[i]}
        self.skipped = len(rows) - len(self.scored)
        shown = json.loads((folder / "mapping.json").read_text())["mapping"].values()
        self.described = {m["route"] for m in shown if m["frames"]}
        self.unseen = self.failing - self.described  # R4
        self.kept = self.scored - self.unseen


def units_by_rule(pool: Pool, routes: set[str]) -> list[str]:
    """R3 in whole numbers: a/b >= 1.5 * c/d is 2ad >= 3bc."""
    tally = Counter((pool.kind[i], i in pool.hard, i in pool.failing) for i in routes)
    units = []
    for kind in sorted({pool.kind[i] for i in routes} - {LEFT_OUT}):
        a, c = tally[kind, True, True], tally[kind, False, True]
        b, d = a + tally[kind, True, False], c + tally[kind, False, False]
        if a >= 5 and 2 * a * d >= 3 * b * c:
            units.append(kind)
    return units


def early_pairs(repo: Path) -> set[int]:
    """The 27 pairs that round 2 left out, by route number, from the file the protocol cites for them."""
    listed = json.loads((repo / "results/closed-loop/r2/power-early-30.json").read_text())["per_route"]
    numbers = {int(route) % 1000 for route in listed}
    if len(numbers) != 27:
        raise Stop("the list of 27 pairs does not hold 27")
    return numbers


def is_early(pool: Pool, route: str, early: set[int]) -> bool:
    return int(pool.pair[route].rsplit("-", 1)[1]) in early


def coverage(pool: Pool, early: set[int]) -> list[dict]:
    """R2, one line per seed and part."""
    table = []
    for seed in sorted(set(pool.seed.values())):
        for part, flag in (("27 pairs", True), ("73 pairs", False)):
            planned = {i for i, s in pool.seed.items() if s == seed and is_early(pool, i, early) == flag}
            scored = planned & pool.scored
            table.append({"seed": seed, "part": part, "planned": len(planned), "scored": len(scored),
                          "failing": len(planned & pool.failing), "below": 5 * len(scored) < 4 * len(planned)})
    return table


# ---------------------------------------------------------------- the score

def first_distinct(groups: list[list[str]], kept: set[str], skip_empty: bool = False) -> list[frozenset]:
    """R5. Two emptied groups are equal, so the first keeps its place and scores 0. skip_empty is the other reading."""
    seen: list[frozenset] = []
    for group in groups:
        cut = frozenset(group) & kept
        if cut not in seen and (cut or not skip_empty):
            seen.append(cut)
    return seen[:DEPTH]


class Scorer:
    """Counts per pair, so a draw of pairs is a matrix product."""

    def __init__(self, pool: Pool, kept: set[str], units: list[str]):
        self.kept = kept
        self.pairs = sorted({pool.pair[i] for i in kept})
        column = {p: n for n, p in enumerate(self.pairs)}
        self.place = {i: column[pool.pair[i]] for i in kept}
        self.slices = [frozenset(i for i in kept if i in pool.hard and i in pool.failing and pool.kind[i] == u) for u in units]
        self.failing_pairs = len({pool.pair[i] for s in self.slices for i in s})
        self.unit_counts = self.per_pair(self.slices)

    def per_pair(self, sets) -> np.ndarray:
        table = np.zeros((len(sets), len(self.pairs)))
        for row, members in enumerate(sets):
            for i in members:
                table[row, self.place[i]] += 1
        return table

    def row(self, groups: list[frozenset], weights: np.ndarray) -> dict[str, np.ndarray]:
        """Mean over units per draw: rank-averaged (R6), and the best match in any order."""
        if not groups:
            return {"ranked": np.zeros(len(weights)), "any_order": np.zeros(len(weights))}
        unit_size = weights @ self.unit_counts.T
        group_size = weights @ self.per_pair(groups).T
        ranked, any_order = np.zeros(len(weights)), np.zeros(len(weights))
        for u, members in enumerate(self.slices):
            here = self.unit_counts[u] > 0  # the unit's own pairs; no other pair can hold a shared route
            shared = weights[:, here] @ self.per_pair([g & members for g in groups])[:, here].T
            either = unit_size[:, [u]] + group_size - shared
            overlap = np.divide(shared, either, out=np.zeros_like(shared), where=either > 0)
            best = np.maximum.accumulate(overlap, axis=1)
            ranked += (best.sum(axis=1) + (DEPTH - len(groups)) * best[:, -1]) / DEPTH
            any_order += best[:, -1]
        return {name: total / len(self.slices) for name, total in (("ranked", ranked), ("any_order", any_order))}

    def median_row(self, runs: list[list[frozenset]], weights: np.ndarray, metric: str) -> np.ndarray:
        return np.median([self.row(groups, weights)[metric] for groups in runs], axis=0)  # R7


def draw_pairs(n: int, draws: int, seed: int) -> np.ndarray:
    """How often each of n pairs is taken when n are drawn with replacement, one line per draw."""
    return np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=draws).astype(float)


def compare(pool, kept, units, caption, rival, metric="ranked", skip_empty=False, draws=DRAWS, seed=SEED) -> dict:
    """Caption minus a rival on fixed units, with the interval of R8."""
    scorer = Scorer(pool, kept, units)
    answer = {"units": len(units), "failing_pairs": scorer.failing_pairs}
    if not units:
        return answer
    runs = [first_distinct(groups, kept, skip_empty) for groups in caption]
    other = [first_distinct(rival, kept, skip_empty)]
    n = len(scorer.pairs)
    once = np.ones((1, n))
    drawn = draw_pairs(n, draws, seed)
    top, low = (scorer.median_row(r, once, metric)[0] for r in (runs, other))
    gap = scorer.median_row(runs, drawn, metric) - scorer.median_row(other, drawn, metric)
    low_end, high_end = np.percentile(gap, [2.5, 97.5])
    return answer | {"pairs_drawn": n, "caption": float(top), "rival": float(low), "difference": float(top - low),
                     "interval": [float(low_end), float(high_end)],
                     "per_run": [float(scorer.row(r, once)[metric][0]) for r in runs]}


def word(pool: Pool, units: list[str], primary: dict) -> str:
    """R9. `untested` comes first."""
    for unit in units:
        routes = {i for i in pool.failing & pool.hard if pool.kind[i] == unit}
        if 5 * len(routes & pool.unseen) > len(routes):
            return "untested"
    if len(units) < 2 or primary["failing_pairs"] < 4:
        return "untested"
    low, high = primary["interval"]
    return "replicates" if low > 0 else "reversed" if high < 0 else "not_shown"


# ---------------------------------------------------------------- the read

def in_rank_order(run: dict) -> bool:
    """Largest first, equal sizes by name (protocol "Rows"). to_axes.py leaves out an empty group but not its name."""
    order = [(-len(group), name) for group, name in zip(run["axes"], run["names"])]
    return order == sorted(order)


def caption_runs(path: Path, pool: Pool) -> tuple[list[list[list[str]]], dict]:
    methods = json.loads(path.read_text())
    if len(methods) != 1:
        raise Stop("the caption file does not hold exactly one row")
    listed = next(iter(methods.values()))
    runs = [run["axes"] for run in listed]
    usable = [any(set(group) & pool.kept for group in run) for run in runs]
    if len(runs) != RUNS or not all(usable):
        raise Stop(f"{sum(usable)} of {len(runs)} grouping runs have groups, {RUNS} are needed")
    due = pool.failing & pool.described
    placed = [set().union(*map(set, run)) for run in runs]
    return runs, {
        "groups_per_run": [len(run) for run in runs],
        "routes_in_no_group_per_run": [len(due - p) for p in placed],
        "routes_in_no_group_of_any_run": len(due - set().union(*placed)),
        "placed_but_not_a_kept_failure": max(len(p - due) for p in placed),
        "runs_out_of_rank_order": sum(not in_rank_order(run) for run in listed)}


def unlike_the_failures(pool: Pool, groups: list[list[str]]) -> dict:
    """Both rivals are fit on every failing route, so both counts should be 0."""
    placed = set().union(*map(set, groups))
    return {"kept_failures_in_no_group": len((pool.failing & pool.kept) - placed), "not_failing": len(placed - pool.failing)}


def recount(folder: Path, caption: Path, second: Path | None = None, repo: Path = REPO, draws: int = DRAWS, seed: int = SEED,
            floor: bool = True) -> dict:
    pool, early = Pool(folder), early_pairs(repo)
    behaviour, infraction = ([a["rollouts"] for a in json.loads((folder / f"b3_{n}.json").read_text())["axes"]]
                             for n in ("behaviour", "infraction"))
    table = coverage(pool, early)
    due = {part: [r for r in table if r["part"] == part] for part in ("27 pairs", "73 pairs")}
    out = {"coverage": {
        "planned": len(pool.pair), "scored": len(pool.scored), "lost": len(pool.pair) - len(pool.scored),
        "lost_because_skipped_or_null": pool.skipped, "failing": len(pool.failing),
        "failing_generalisation": len(pool.failing & pool.hard), "failing_base": len(pool.failing - pool.hard),
        "failing_without_frames": len(pool.unseen),
        **{f"{part}_{what}": sum(r[what] for r in rows) for part, rows in due.items() for what in ("planned", "scored", "failing")},
        "seed_parts_below_80_percent": sum(r["below"] for r in table), "by_seed": table}}
    if floor and out["coverage"]["seed_parts_below_80_percent"]:
        raise Stop(f"no word: {out['coverage']['seed_parts_below_80_percent']} seed parts have under 80% of their routes scored")
    settings, point = {"draws": draws, "seed": seed}, {"draws": 1, "skip_empty": True}
    out["rival_groups"] = {"B3-behaviour": unlike_the_failures(pool, behaviour), "B3-infraction": unlike_the_failures(pool, infraction)}
    twins = Counter(pool.kind[i] for i in pool.scored - pool.hard)
    out["types_with_no_scored_base_twin"] = len(set(pool.kind.values()) - twins.keys())
    units = units_by_rule(pool, pool.scored)
    runs, out["grouping"] = caption_runs(caption, pool)
    out["primary"] = compare(pool, pool.kept, units, runs, behaviour, **settings)
    out["word"] = word(pool, units, out["primary"])
    fixed = list(TEST_POOL_UNITS)
    rest = {i for i in pool.scored if not is_early(pool, i, early)}
    rest_units = units_by_rule(pool, rest)
    out["secondary"] = {
        "1 the test pool's six units": compare(pool, pool.kept, fixed, runs, behaviour, **settings),
        "3 best match in any order": compare(pool, pool.kept, units, runs, behaviour, metric="any_order", **settings),
        "5 the 73 pairs alone": compare(pool, rest & pool.kept, rest_units, runs, behaviour, **settings),
        "6 minus B3-infraction": compare(pool, pool.kept, units, runs, infraction, **settings)}
    if second:
        again, out["grouping_second"] = caption_runs(second, pool)
        result = compare(pool, pool.kept, units, again, behaviour, **settings)
        out["secondary"]["7 the second descriptions"] = result | {"word": word(pool, units, result)}
    # The plan does not say what an emptied group does to the groups behind it. This is how much that choice matters.
    out["if_emptied_groups_gave_up_their_place"] = {
        "primary": compare(pool, pool.kept, units, runs, behaviour, **point).get("difference"),
        "5": compare(pool, rest & pool.kept, rest_units, runs, behaviour, **point).get("difference"),
        "6": compare(pool, pool.kept, units, runs, infraction, **point).get("difference")}
    return out


def show(name: str, r: dict) -> None:
    if "difference" not in r:
        print(f"{name}: {r['units']} units, no number")
        return
    print(f"{name}: caption {r['caption']:.4f}, rival {r['rival']:.4f}, difference {r['difference']:+.4f} "
          f"[{r['interval'][0]:+.4f}, {r['interval'][1]:+.4f}], {r['units']} units, {r['failing_pairs']} failing pairs"
          + (f", word {r['word']}" if "word" in r else ""))


def main() -> int:
    sys.excepthook = quiet_crash
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--caption", type=Path, required=True)
    parser.add_argument("--second", type=Path)
    parser.add_argument("--repo", type=Path, default=REPO, help="only for the list of the 27 pairs")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        out = recount(args.pool, args.caption, args.second, args.repo)
    except Stop as reason:
        print(f"STOP: {reason}")
        return 2
    c, g = out["coverage"], out["grouping"]
    print(f"primary units: {out['primary']['units']}, failing pairs behind them: {out['primary']['failing_pairs']}")
    print(f"routes: {c['planned']} planned, {c['scored']} scored, {c['lost']} lost ({c['lost_because_skipped_or_null']} of them "
          f"skipped the scenario), {c['failing']} failing ({c['failing_generalisation']} generalisation, {c['failing_base']} base), "
          f"{c['failing_without_frames']} failing without frames")
    for part in ("27 pairs", "73 pairs"):
        print(f"  {part}: {c[part + '_scored']} of {c[part + '_planned']} scored, {c[part + '_failing']} failing")
    print("  scored per seed (27 pairs + 73 pairs): " + ", ".join(
        f"{a['seed']}: {a['scored']}+{b['scored']}" for a, b in zip(c["by_seed"][::2], c["by_seed"][1::2])))
    print(f"groups per run {g['groups_per_run']}, described routes in no group per run {g['routes_in_no_group_per_run']}, "
          f"in no run at all {g['routes_in_no_group_of_any_run']}")
    if g["placed_but_not_a_kept_failure"] or g["runs_out_of_rank_order"]:
        print(f"  CHECK: up to {g['placed_but_not_a_kept_failure']} placed routes per run are not described failures; "
              f"{g['runs_out_of_rank_order']} runs are not in size-then-name order")
    for name, odd in out["rival_groups"].items():
        if any(odd.values()):
            print(f"  CHECK: {name} leaves out {odd['kept_failures_in_no_group']} failures and holds {odd['not_failing']} other routes")
    if out["types_with_no_scored_base_twin"]:
        print(f"  CHECK: {out['types_with_no_scored_base_twin']} types have no scored base twin, so R3 has no rate to compare with")
    print("  not checked here: whether each grouping run was sent every description (read.py reads those logs)\n")
    show("PRIMARY caption minus B3-behaviour", out["primary"])
    print(f"WORD: {out['word']}   ({DRAWS} draws, own seed; the word of record is read.py's, on its 2,000 draws with seed 0)\n")
    for name, r in out["secondary"].items():
        show(f"secondary {name}", r)
    other = out["if_emptied_groups_gave_up_their_place"]
    print("differences if emptied groups gave up their place: "
          + ", ".join(f"{k} {'none' if v is None else format(v, '+.4f')}" for k, v in other.items()))
    if args.output:
        args.output.write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
