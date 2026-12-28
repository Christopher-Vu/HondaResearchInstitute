"""D65, a second reader's own power count on H29. It imports nothing from the repository and has its own scorer, draws, deals and ways to lose the link.

Totals only: no failure type, group name, route id, or how the failing pairs split over the units.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python docs/research/experiments/d65-object-blind-captions/second_count.py 1000

Ways to lose the link. The drives that lose it take, in every grouping run, the places of other failing drives, and the groups are ranked by size again.
  pairs            a pair's drives take the groups of another losing pair's drives
  pairs, one block a pair's drives all go where one random drive went, so each pair stays in one piece
  types            every pair of the chosen failure types loses it, the other types keep it. The types are chosen at random in every try
  drives           each drive on its own takes the groups of a drive of another pair behind the units
  drives, any      the same, but of any failing drive, base twins too
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

POOL = Path.home() / "autoresearch-local/data/results/h29"
DRAWS, DEALS, BUDGET, WALL = 2000, 10_000, 10, "F2D_Wall"
WAYS = {"pairs": (0.75, 0.5, 0.1, 0), "pairs, one block": (0.5, 0), "types": (0.6, 0.4, 0.2, 0), "drives": (0.69, 0.5, 0.1, 0), "drives, any": (0.69, 0.5)}
HEAD = "who loses the link | link kept | mean lead | interval above 0 | share at most 0.05 | lead holds | lead falls | cannot tell"


def pair_of(route: dict) -> str:
    return re.sub(r"-s\d+$", "", route["pair"])


def read_runs(path: Path) -> list:
    data = json.loads(path.read_text())
    if "axes" in data:
        return [[axis["rollouts"] for axis in data["axes"]]]
    (runs,) = data.values()
    return [run["axes"] for run in runs]


def units_of(routes: list, passed: dict) -> list:
    """At least 5 failing drives with the object, at 1.5 times the base twins' rate or more, without the ceiling control."""
    counts: dict = {}
    for r in routes:
        unseen = r["role"] == "pilot_slice"
        for name in r["practice_gaps"] if unseen else r["neighbourhood_of"]:
            cell = counts.setdefault(name, [0, 0, 0, 0])
            cell[0 if unseen else 2] += not passed[r["id"]]
            cell[1 if unseen else 3] += 1
    return sorted(name for name, (a, n, b, m) in counts.items() if name != WALL and a >= 5 and m and 2 * a * m >= 3 * b * n)


class Pool:
    def __init__(self, rng: np.random.Generator):
        outcomes = [json.loads(line) for line in (POOL / "pool/routes.jsonl").read_text().splitlines()]
        passed = {r["id"]: r["success"] for r in outcomes if r.get("success") is not None}
        routes = [r for r in json.loads((POOL / "pool/manifest.json").read_text()) if r["id"] in passed]
        units, failing = units_of(routes, passed), [r for r in routes if not passed[r["id"]]]
        names = {p: i for i, p in enumerate(sorted({pair_of(r) for r in routes}))}
        self.units, self.at = len(units), {r["id"]: i for i, r in enumerate(failing)}
        self.pair, unseen = np.array([names[pair_of(r)] for r in failing]), np.array([r["role"] == "pilot_slice" for r in failing])
        unit = np.array([next((units.index(g) for g in r["practice_gaps"] if g in units), -1) if s else -1 for r, s in zip(failing, unseen)])
        self.behind = np.unique(self.pair[unit >= 0])
        self.where = [np.flatnonzero((self.pair == p) & unseen) for p in self.behind]
        self.unit = np.array([unit[drives[0]] for drives in self.where])
        self.in_play = np.concatenate(self.where)
        draws = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=DRAWS)
        self.weights = np.vstack([np.ones(len(names)), draws]).astype(float)[:, self.pair].T
        self.in_unit = np.array([unit == u for u in range(self.units)], float)
        self.unit_weight = self.in_unit @ self.weights
        self.size = np.array([len(drives) for drives in self.where], float)
        self.in_pair = np.array([np.isin(np.arange(len(failing)), drives) for drives in self.where], float)
        self.held = self.deal(rng)
        self.line = f"{len(routes)} routes, {len(failing)} failing, {self.units} units, {len(self.behind)} failing pairs behind them"

    def deal(self, rng: np.random.Generator) -> np.ndarray:
        """Only pairs with equally many failing drives trade places."""
        dealt = np.tile(self.unit, (DEALS, 1))
        for n in np.unique(self.size):
            cards = np.flatnonzero(self.size == n)
            dealt[:, cards] = np.array([rng.permutation(self.unit[cards]) for _ in range(DEALS)])
        return (dealt[:, None, :] == np.arange(self.units)[None, :, None]).reshape(-1, len(self.behind)).astype(float)

    def matrix(self, run: list) -> np.ndarray:
        """The first ten distinct groups of a stored list, over the failing drives."""
        distinct = list(dict.fromkeys(frozenset(m for m in group if m in self.at) for group in run))[:BUDGET]
        out = np.zeros((len(distinct), len(self.pair)))
        for row, group in zip(out, distinct):
            row[[self.at[m] for m in group]] = 1
        return out

    def score(self, lists: list) -> tuple[np.ndarray, np.ndarray]:
        """The median of the runs, on the real pairs and every pair draw, and on every deal."""
        drawn, dealt = [], []
        for groups in lists:
            both = np.stack([(groups * unit) @ self.weights for unit in self.in_unit], axis=1)
            drawn.append(averaged(both, (groups @ self.weights)[:, None] + self.unit_weight - both).mean(axis=0))
            both = (groups @ self.in_pair.T) @ self.held.T
            dealt.append(averaged(both, groups.sum(axis=1)[:, None] + self.held @ self.size - both).reshape(DEALS, -1).mean(axis=1))
        return np.median(drawn, axis=0), np.median(dealt, axis=0)

    def donors(self, way: str, kept: float, rng: np.random.Generator) -> np.ndarray:
        """For every failing drive the drive whose groups it takes."""
        takes, everyone, pairs = np.arange(len(self.pair)), np.arange(len(self.pair)), len(self.behind)
        if way.startswith("drives"):
            for p, drives in zip(self.behind, self.where):
                loses = drives[rng.random(len(drives)) >= kept]
                takes[loses] = rng.choice(everyone if way.endswith("any") else self.in_play[self.pair[self.in_play] != p], len(loses))
            return takes
        if way == "types":
            lost = np.flatnonzero(np.isin(self.unit, rng.permutation(self.units)[:round((1 - kept) * self.units)]))
        else:
            lost = rng.permutation(pairs)[:round((1 - kept) * pairs)]
        gives = rng.permutation(pairs)[:len(lost)] if way == "types" else np.roll(lost, -1)
        for p, q in zip(lost, gives):
            source = [rng.choice(self.in_play)] if way.endswith("block") else self.where[q]
            takes[self.where[p]] = rng.choice(source, len(self.where[p]))
        return takes


def averaged(both: np.ndarray, union: np.ndarray) -> np.ndarray:
    match = np.maximum.accumulate(np.divide(both, union, out=np.zeros_like(both), where=union > 0), axis=0)
    return (match.sum(axis=0) + (BUDGET - len(both)) * match[-1]) / BUDGET


def ranked(groups: np.ndarray) -> np.ndarray:
    groups = groups[groups.any(axis=1)]
    return groups[np.argsort(-groups.sum(axis=1), kind="stable")]


def lead(row: tuple, rival: tuple) -> tuple[float, float, float, float]:
    drawn, dealt = row[0] - rival[0], row[1] - rival[1]
    low, high = np.percentile(drawn[1:], (2.5, 97.5))
    return drawn[0], low, high, (np.sum(dealt >= drawn[0] - 1e-12) + 1) / (DEALS + 1)


def main() -> None:
    sys.excepthook = lambda kind, *_: print(f"stopped by {kind.__name__}", file=sys.stderr)  # a message could name a route
    tries, rng = int(sys.argv[1]), np.random.default_rng(650_065)
    pool = Pool(rng)
    first, second = ([pool.matrix(run) for run in read_runs(POOL / arm / "axes.json")] for arm in ("a1", "a2"))
    rival, naming = pool.score([pool.matrix(run) for run in read_runs(POOL / "pool/b3_behaviour.json")]), pool.score(second)
    delta, low, high, share = lead(pool.score(first), rival)
    print(f"{pool.line}. Stored lead {delta:+.3f} [{low:.3f}, {high:.3f}], matched share {'0.001 or less' if share <= 0.001 else 'above 0.001'}")
    print(f"{tries} tries a line\n{HEAD}")
    for way, kept in ((way, kept) for way, shares in WAYS.items() for kept in shares):
        seen = []
        for _ in range(tries):
            takes = pool.donors(way, kept, rng)
            blind = pool.score([ranked(groups[:, takes]) for groups in first])
            delta, low, _, share = lead(blind, rival)
            shown, falls = low > 0 and share <= 0.05, np.percentile((naming[0] - blind[0])[1:], 2.5) > 0
            seen.append((delta, low > 0, share <= 0.05, shown, falls and not shown, not falls and not shown))
        mean = np.mean(np.array(seen, float), axis=0)
        print(f"{way} | {kept:.2f} | {mean[0]:+.3f} | " + " | ".join(f"{x:.2f}" for x in mean[1:]), flush=True)


if __name__ == "__main__":
    main()
