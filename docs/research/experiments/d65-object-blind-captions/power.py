"""D65, before any call: how often would new descriptions that name no object settle whether captions need the name?

Not a test of anything. It weakens stored caption lists by a known amount and counts how often D65's rule (protocol.md) gives each word.
Totals only: no failure type, group name, route id, or how the failing pairs split over the units.

    PYTHONPATH=src OMP_NUM_THREADS=2 /opt/miniconda3/bin/python docs/research/experiments/d65-object-blind-captions/power.py h29
    ... power.py s27_31 --tries 400          # H28's primary pool
    ... power.py both --tries 400            # H28's primary pool and H29 as one read: the mean over the units of both, as docs/prereg-views.md pools models
    ... power.py h29 --times 2 --tries 200   # a made-up pool with twice as many pairs, drawn from the stored ones

How a list is weakened, in two ways. In both, the drives that lose their link take, in every grouping run, the groups of drives of another failing pair
behind the units, and the groups are ranked by size again.
  pairs   a share of the pairs lose their link whole. Their drives take the groups of one other pair, so a pair still sticks together, as it does
          when only the road is described. At 0 the list says which route it was and nothing about the type.
  drives  every pair loses the same share of its drives, each to a drive of any other pair.
The named arm is the second stored set of descriptions at full strength, so the noise of describing twice is in the comparison.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
import warnings
from pathlib import Path
from typing import NamedTuple

import numpy as np

REPO = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("d64_run", REPO / "results/h21/d64-object-words/run.py")
d64 = importlib.util.module_from_spec(spec)
sys.modules["d64_run"] = d64
spec.loader.exec_module(d64)
d63, views, LOCKED, BUDGET = d64.d63, d64.views, d64.LOCKED, d64.views.AXIS_BUDGET

H29 = Path.home() / "autoresearch-local/data/results/h29"
POOLS = ["h29", *d64.POOLS, "both"]
PAIRS, DRIVES = "pairs", "drives"
KEPT = (1.0, 0.88, 0.75, 0.69, 0.62, 0.5, 0.25, 0.0)  # the share of the pairs, or of each pair's drives, whose link to the type is kept
KEPT_IN_LARGER = (1.0, 0.75, 0.62, 0.5, 0.0)
DRAWS, DEALS_IN_LARGER, ALL_PAIRS = 2000, 1000, 100
HEAD = ("who loses the link | link kept | mean lead | above dealt types | follows types | lead: interval above 0 | lead: share at most 0.05 | "
        "word: lead holds | fall: interval above 0 | word: lead falls | cannot tell")


class Row(NamedTuple):
    drawn: np.ndarray  # the score on the real pairs, then in every pair draw
    dealt: np.ndarray  # the score on every matched deal


class Pool:
    """Failing drives, each with its pair. `label` is a pair's unit, or -1. `unseen` marks the drives with the object."""

    def __init__(self, pair: np.ndarray, unseen: np.ndarray, label: np.ndarray, units: int, weights: np.ndarray, deals: np.ndarray):
        self.pair, self.unseen, self.label, self.units, self.weights = pair, unseen, label, units, weights.T.astype(float)
        self.behind = np.flatnonzero(label >= 0)
        self.drives_of = {p: np.flatnonzero((pair == p) & unseen) for p in self.behind}
        self.held = (deals[:, None] == np.arange(units)[None, :, None]).reshape(-1, len(self.behind)).astype(float)

    def per_pair(self, groups: np.ndarray, keep: np.ndarray) -> np.ndarray:
        out = np.zeros((len(groups), len(self.label)))
        np.add.at(out.T, self.pair[keep], groups.T[keep].astype(float))
        return out

    def score(self, matrices: list[np.ndarray]) -> Row:
        drawn, dealt, everyone = [], [], np.ones((1, len(self.pair)), bool)
        size_of_pair = self.per_pair(everyone, self.unseen)[0]
        in_unit = self.label == np.arange(self.units)[:, None]
        unit_size = (in_unit * size_of_pair) @ self.weights
        for groups in matrices:
            all_drives, unseen = self.per_pair(groups, np.ones(len(self.pair), bool)), self.per_pair(groups, self.unseen)
            both = np.stack([(unseen * unit) @ self.weights for unit in in_unit], axis=1)
            drawn.append(self.averaged(both, (all_drives @ self.weights)[:, None] + unit_size[None] - both).mean(axis=0))
            both = (self.held @ unseen[:, self.behind].T).T
            union = groups.sum(axis=1)[:, None] + self.held @ size_of_pair[self.behind] - both
            dealt.append(self.averaged(both, union).reshape(-1, self.units).mean(axis=1))
        return Row(np.median(drawn, axis=0), np.median(dealt, axis=0))

    @staticmethod
    def averaged(both: np.ndarray, union: np.ndarray) -> np.ndarray:
        match = np.maximum.accumulate(np.divide(both, union, out=np.zeros_like(both), where=union > 0), axis=0)
        return (match.sum(axis=0) + (BUDGET - len(both)) * match[-1]) / BUDGET

    def donors(self, how: str, kept: float, rng: np.random.Generator) -> np.ndarray:
        """For every drive the drive whose groups it takes."""
        takes = np.arange(len(self.pair))
        if how == PAIRS:
            loses = rng.permutation(self.behind)[:round((1 - kept) * len(self.behind))]
            for pair, donor in zip(loses, np.roll(loses, 1)):
                takes[self.drives_of[pair]] = rng.choice(self.drives_of[donor], len(self.drives_of[pair]))
            return takes
        for pair in self.behind:
            mine = self.drives_of[pair]
            loses = mine[rng.random(len(mine)) >= kept]
            takes[loses] = rng.choice(np.concatenate([self.drives_of[p] for p in self.behind if p != pair]), len(loses))
        return takes


def ranked(matrices: list[np.ndarray], takes: np.ndarray) -> list[np.ndarray]:
    changed = [groups[:, takes] for groups in matrices]
    changed = [groups[groups.any(axis=1)] for groups in changed]
    return [groups[np.argsort(-groups.sum(axis=1), kind="stable")] for groups in changed]


def sources(name: str) -> tuple[d64.Source, d64.Source]:
    if name != "h29":
        return tuple(d64.stored_source(name, which)[0] for which in ("first", "second"))
    pool = H29 / "pool"
    model = d64.h29_read.load_pool(pool / "manifest.json", pool / "routes.jsonl")
    units, rival = d64.h29_read.primary_units(model), views.read_axes(pool / "b3_behaviour.json")
    return tuple(d64.Source(len(d64.d62.POOLS), model, units, views.read_axes(H29 / arm / "axes.json"), rival, H29 / arm / "h29/groups.json",
                            pool / "mapping.json") for arm in ("a1", "a2"))


def stored_pool(source: d64.Source) -> Pool:
    table, (model, weights) = source.table, source.boot
    names = sorted({views.pair_key(r) for r in table.drives})
    at, column = {p: i for i, p in enumerate(names)}, {route: i for i, route in enumerate(model.ids)}
    pair, label = np.array([at[views.pair_key(r)] for r in table.drives]), np.full(len(names), d63.NO_UNIT)
    label[[at[p] for p in table.pairs]] = table.labels
    first_drive = [column[table.drives[int(np.flatnonzero(pair == p)[0])]["id"]] for p in range(len(names))]
    pool = Pool(pair, np.array([d63.in_play(r) for r in table.drives]), label, len(source.units), weights[:, first_drive], source.deals[:, source.behind])
    if [names[p] for p in pool.behind] != [table.pairs[p] for p in source.behind]:
        raise SystemExit("the pairs are not in the order of the stored deals")
    return pool


def gate(pool: Pool, source: d64.Source) -> None:
    """The locked scorer and D64's dealt scores on the stored rows."""
    for name, matrices in source.table.lists.items():
        mine = pool.score(matrices)
        theirs = views.model_row_scores(*source.boot, source.lists[name], source.units)[LOCKED]["score"]
        gap = max(np.abs(mine.drawn - theirs).max(), np.abs(mine.dealt - source.scores(matrices, source.dealt)[LOCKED]).max())
        if gap > 1e-9:
            raise SystemExit(f"this scorer differs from the locked one by {gap:.1e}")


def larger(stored: Pool, times: int, rng: np.random.Generator) -> tuple[Pool, np.ndarray]:
    """A pool with `times` as many pairs, drawn with replacement from the stored pairs of each unit and of no unit. Also the stored drive behind each new one."""
    drawn = np.concatenate([rng.choice(np.flatnonzero(stored.label == unit), times * int((stored.label == unit).sum())) for unit in range(-1, stored.units)])
    drives = [np.flatnonzero(stored.pair == p) for p in drawn]
    pair, column = np.repeat(np.arange(len(drawn)), [len(d) for d in drives]), np.concatenate(drives)
    label, unseen, everyone = stored.label[drawn], stored.unseen[column], times * ALL_PAIRS
    weights = rng.multinomial(everyone, np.full(everyone, 1 / everyone), size=DRAWS)[:, :len(drawn)]
    behind, count = np.flatnonzero(label >= 0), np.bincount(pair[unseen], minlength=len(drawn))
    deals = np.tile(label[behind], (DEALS_IN_LARGER, 1))
    for n in np.unique(count[behind]):
        cards = np.flatnonzero(count[behind] == n)
        deals[:, cards] = rng.permuted(deals[:, cards], axis=1)
    return Pool(pair, unseen, label, stored.units, np.vstack([np.ones(len(drawn)), weights]), deals), column


def above_zero(difference: np.ndarray) -> bool:
    return np.percentile(difference[1:], 2.5) > 0


def reading(blind: Row, named: Row, rival: Row) -> list[float]:
    lead, over = blind.drawn - rival.drawn, blind.dealt - rival.dealt
    interval, share, fall = above_zero(lead), d63.shares(over, lead[0]) <= d63.LEVEL, above_zero(named.drawn - blind.drawn)
    shown = interval and share
    return [lead[0], lead[0] - over.mean(), d63.shares(blind.dealt, blind.drawn[0]) <= d63.LEVEL, interval, share, shown, fall, fall and not shown, not fall and not shown]


class Stored(NamedTuple):
    """One stored pool with its three lists: the first descriptions stand in for the blind arm, the second for the named arm."""
    pool: Pool
    names: list[str]
    lists: dict[str, list[np.ndarray]]
    rows: dict[str, Row]


def load(name: str) -> Stored:
    first, second = sources(name)
    pool = stored_pool(first)
    gate(pool, first)
    lists = {"blind": first.table.lists[d64.CAPTION], "named": second.table.lists[d64.CAPTION], "rival": first.table.lists[d64.RIVAL]}
    pair_names = sorted({views.pair_key(r) for r in first.model.routes})
    return Stored(pool, pair_names, lists, {row: pool.score(lists[row]) for row in ("named", "rival")})


def one_try(stored: Stored, how: str, kept: float, times: int | None, rng: np.random.Generator) -> dict[str, Row]:
    if not times:
        return stored.rows | {"blind": stored.pool.score(ranked(stored.lists["blind"], stored.pool.donors(how, kept, rng)))}
    pool, column = larger(stored.pool, times, rng)
    now = {row: ranked(stored.lists[row], column) for row in ("named", "blind")}
    return {"rival": pool.score([groups[:, column] for groups in stored.lists["rival"]]), "named": pool.score(now["named"]),
            "blind": pool.score(ranked(now["blind"], pool.donors(how, kept, rng)))}


def pooled(found: list[dict[str, Row]], units: list[int]) -> dict[str, Row]:
    """The mean over all units. Both pools hold the same 100 pairs and the same pair draws, so a drawn pair counts in both."""
    share = np.array(units) / sum(units)
    return {row: Row(*(sum(w * np.asarray(rows[row][part]) for w, rows in zip(share, found)) for part in (0, 1))) for row in found[0]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pool", choices=POOLS)
    parser.add_argument("--tries", type=int, default=1000)
    parser.add_argument("--times", type=int, help="made-up pools with this many times the pairs")
    args = parser.parse_args()
    if args.pool == "both" and args.times:
        parser.error("--times is for one pool")
    warnings.simplefilter("ignore")
    sys.excepthook = d63.real_pool.quiet_crash
    stored = [load(name) for name in (["s27_31", "h29"] if args.pool == "both" else [args.pool])]
    if any(s.names != stored[0].names for s in stored):
        raise SystemExit("the pools do not hold the same pairs")
    units = [s.pool.units for s in stored]
    size = f", in made-up pools with {args.times} times the pairs, drawn from the stored ones" if args.times else ""
    print(f"{args.pool}: {sum(units)} units, {sum(len(s.pool.behind) for s in stored)} failing pairs behind them, {args.tries} tries a line{size}\n{HEAD}")
    for how, kept in ((how, kept) for how in (PAIRS, DRIVES) for kept in (KEPT_IN_LARGER if args.times else KEPT)):
        rng, seen = np.random.default_rng([65, POOLS.index(args.pool), (PAIRS, DRIVES).index(how), round(kept * 100), args.times or 0]), []
        for _ in range(args.tries if kept < 1 or args.times else 1):
            rows = pooled([one_try(s, how, kept, args.times, rng) for s in stored], units)
            seen.append(reading(rows["blind"], rows["named"], rows["rival"]))
        mean = np.array(seen, float).mean(axis=0)
        print(f"{how} | {kept:.2f} | {mean[0]:+.3f} | {mean[1]:+.3f} | " + " | ".join(f"{x:.2f}" for x in mean[2:]), flush=True)


if __name__ == "__main__":
    main()
