"""D70, second program by a second writer: the deciding numbers of the planted-cause design, counted again on made-up data.

Plan: docs/research/experiments/d70-planted-causes/design-protocol.md, fourth part. Written from the plan's text, without the
functions of design.py. It opens no data file but its own second.json.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d70-planted-causes/second.py PART

PART is pilot, main ROADS CAUSES BLOCK (blocks 0 and 1, 500 tries each), third CAUSES and why (after main), or read, which adds
the blocks up. At most two processes.

Choices that the plan leaves open: a cause's strength is shared by the two models and its fit to a road is not; a signal's
text is drawn apart for each model; the six texts are drawn for each drive; the order of the groups stays fixed when
roads are drawn again.
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from math import ceil, comb, sqrt
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RESULTS = Path(__file__).resolve().parent / "second.json"
CLEAN = (0.067, 0.293)
TFV6, HIPAD = 0, 1
KIND_SHARES = (0.38, 0.22, 0.15, 0.12, 0.08, 0.05)
RUNS, RANKS, MOST_GROUPS = 20, 10, 10
LINE, WIDER = 2.8, 1.35
BLOCK, DIAL_POOLS, DEALS = 500, 200, 1000
DIAL = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
LEADS = (0.05, 0.09, 0.165)
LOG_VISIBLE, HIDDEN = 0.5, 0.3
NODES, NODE_WEIGHTS = np.polynomial.hermite_e.hermegauss(80)
NODE_WEIGHTS = NODE_WEIGHTS / NODE_WEIGHTS.sum()


def chance(logit: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-logit))


def solve(function, target: float, low: float = -30.0, high: float = 30.0) -> float:
    """The place where a growing function reaches the target, by halving."""
    for _ in range(80):
        middle = (low + high) / 2
        low, high = (middle, high) if function(middle) < target else (low, middle)
    return (low + high) / 2


# ---------------------------------------------------------------- pilot, exact

def binomial(n: int, p: float) -> np.ndarray:
    return np.array([comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)])


def stays(rule: str, failed: np.ndarray, clean: np.ndarray, drives: int) -> np.ndarray:
    """Does a cause stay? The last axis of both arrays holds the two models."""
    if rule == "old":
        return ((failed >= ceil(5 * drives / 12)) & (failed >= clean + ceil(3 * drives / 12))).all(-1)
    both, both_clean = failed.sum(-1), clean.sum(-1)
    enough = (both >= ceil(5 * 2 * drives / 12)) & (both >= both_clean + ceil(3 * 2 * drives / 12))
    return enough & (failed >= clean + 1).all(-1)


def stay_table(rule: str, rates: tuple[float, float], drives: int) -> np.ndarray:
    """Chance that a cause stays, for each pair of clean failure counts."""
    counts = np.arange(drives + 1)
    failed = np.stack(np.meshgrid(counts, counts, indexing="ij"), -1)
    weight = np.outer(binomial(drives, rates[0]), binomial(drives, rates[1]))
    return np.array([[(weight * stays(rule, failed, np.array([a, b]), drives)).sum() for b in counts] for a in counts])


def pilot_exact(rule: str, candidates: int, rates: tuple[float, float], drives: int = 12, keep: int = 3) -> float:
    clean = np.outer(binomial(drives, CLEAN[0]), binomial(drives, CLEAN[1]))
    one = stay_table(rule, rates, drives)
    half = sum(comb(candidates, k) * one**k * (1 - one) ** (candidates - k) for k in range(keep, candidates + 1))
    return float((clean * half**2).sum())


def cause_stays(rule: str, rates: tuple[float, float], drives: int = 12) -> float:
    clean = np.outer(binomial(drives, CLEAN[0]), binomial(drives, CLEAN[1]))
    return float((clean * stay_table(rule, rates, drives)).sum())


# ---------------------------------------------------------------- the made-up world

class World:
    """Failure chances of roads and causes, set so that the averages are the wanted ones."""

    def __init__(self, fails: float = 0.60) -> None:
        self.road_level = [solve(lambda a: NODE_WEIGHTS @ chance(a + 2.5 * NODES), clean) for clean in CLEAN]
        spread = sqrt(0.6**2 + 1.3**2)
        alone = [(fails - clean) / (1 - clean) for clean in CLEAN]
        self.cause_level = [solve(lambda b: NODE_WEIGHTS @ chance(b + spread * NODES), share) for share in alone]

    def roads(self, rng: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
        """Chance that a road alone makes each model fail: shape + (2,)."""
        shared, own = rng.normal(size=shape + (1,)), rng.normal(size=shape + (2,))
        return chance(np.array(self.road_level) + 2.5 * (shared + own) / sqrt(2))

    def with_cause(self, rng: np.random.Generator, road: np.ndarray, strength: np.ndarray) -> np.ndarray:
        """Chance of a failure with a cause. `strength` is the cause's own shift, for both models or for each one."""
        fit = 1.3 * rng.normal(size=road.shape)
        return 1 - (1 - road) * (1 - chance(np.array(self.cause_level) + 0.6 * strength + fit))


def pilot_harder(rule: str, candidates: int, tries: int = 20000, drives: int = 12, shared: bool = True) -> float:
    """`shared` says if a cause is equally strong on both models, or drawn apart for each."""
    rng, world = np.random.default_rng([72, candidates, len(rule)]), World()
    passed = 0
    for _ in range(tries // 1000):
        road = world.roads(rng, (1000, 1, drives))
        clean = (rng.random(road.shape) < road).sum(2)
        strength = np.repeat(rng.normal(size=(1000, 2 * candidates, 1, 1 if shared else 2)), drives, axis=2)
        risk = world.with_cause(rng, np.broadcast_to(road, strength.shape[:3] + (2,)), strength)
        kept = stays(rule, (rng.random(risk.shape) < risk).sum(2), clean, drives)
        passed += int(((kept[:, :candidates].sum(1) >= 3) & (kept[:, candidates:].sum(1) >= 3)).sum())
    return passed / tries


# ---------------------------------------------------------------- one made-up main test

def deal(rng: np.random.Generator, roads: int, causes: int) -> np.ndarray:
    return rng.permutation(np.arange(roads) % causes)


class Failures:
    """The failing drives of both models. Kinds of drives: 0 clean, 1 visible, 2 hidden."""

    def __init__(self, rng: np.random.Generator, world: World, roads: int, causes: int) -> None:
        self.roads, self.causes = roads, causes
        self.cause = np.stack([deal(rng, roads, causes), deal(rng, roads, causes)])
        road = world.roads(rng, (roads,))
        strength = rng.normal(size=(2, causes))
        risk = np.stack([road] + [world.with_cause(rng, road, strength[half][self.cause[half], None]) for half in (0, 1)])
        self.failed = rng.random(risk.shape) < risk  # kind, road, model
        self.luck = rng.random((2,) + risk.shape)  # signal, kind, road, model: is the cause named?

    def drives(self, model: int) -> tuple[np.ndarray, np.ndarray]:
        return np.nonzero(self.failed[:, :, model])


def texts(rng: np.random.Generator, pool: Failures, model: int, signal: int, links: tuple[float, float],
          six: bool) -> np.ndarray:
    """One text number for each failing drive. Equal numbers are equal texts."""
    kind, road = pool.drives(model)
    count = len(kind)
    named = np.zeros(count, bool)
    for half in (0, 1):
        named |= (kind == half + 1) & (pool.luck[signal, kind, road, model] < links[half])
    cause = pool.cause[np.maximum(kind - 1, 0), road] + 100 * kind
    if six:
        other = 1000 + rng.choice(6, size=count, p=KIND_SHARES)
    else:
        other = np.where(rng.random(count) < 0.6, 2000 + road, 5000 + np.arange(count))
    return np.where(named, cause, other)


def grouping(rng: np.random.Generator, text: np.ndarray) -> np.ndarray:
    """Group number of each drive in each run, the largest group first: runs x drives."""
    _, text = np.unique(text, return_inverse=True)
    out = np.empty((RUNS, len(text)), int)
    for run in range(RUNS):
        groups = rng.integers(8, MOST_GROUPS + 1)
        place = rng.choice(groups, size=text.max() + 1, p=rng.dirichlet(np.full(groups, 5.0)))[text]
        rank = np.empty(groups, int)
        rank[np.argsort(-np.bincount(place, minlength=groups), kind="stable")] = np.arange(groups)
        out[run] = rank[place]
    return out


class Lists:
    """The groups of one signal on one model, counted by road so that roads can be drawn again."""

    def __init__(self, pool: Failures, model: int, groups: np.ndarray) -> None:
        kind, road = pool.drives(model)
        columns = groups + MOST_GROUPS * np.arange(RUNS)[:, None]
        self.size = np.zeros((pool.roads, RUNS * MOST_GROUPS))
        self.visible = np.zeros_like(self.size)
        for row in columns:
            np.add.at(self.size, (road, row), 1)
            np.add.at(self.visible, (road[kind == 1], row[kind == 1]), 1)
        self.fails = pool.failed[1, :, model].astype(float)

    def scores(self, weights: np.ndarray, member: np.ndarray) -> np.ndarray:
        """Ranking score of the visible half: one row for each row of road weights, one column for each run.

        `member` has a last axis of causes and is 1 where a road carries the cause: (roads, causes), or
        (deals, roads, causes) with weights of 1.
        """
        shape = (-1, RUNS, MOST_GROUPS, member.shape[-1])
        if member.ndim == 2:
            size = (weights @ self.size)[..., None]
            shared = np.einsum("rg,rc->rgc", self.visible, member).reshape(len(member), -1)
            shared = (weights @ shared).reshape(shape)
            target = weights @ (self.fails[:, None] * member)
        else:
            size = self.size.sum(0)[None, :, None]
            shared = np.swapaxes(np.swapaxes(member, 1, 2) @ self.visible, 1, 2).reshape(shape)
            target = np.einsum("r,drc->dc", self.fails, member)
        either = size.reshape(size.shape[0], RUNS, MOST_GROUPS, 1) + target[:, None, None, :] - shared
        overlap = np.divide(shared, either, out=np.zeros_like(shared), where=either > 0)
        return np.maximum.accumulate(overlap, axis=2)[:, :, :RANKS].mean((2, 3))


def one_hot(cause: np.ndarray, causes: int) -> np.ndarray:
    return (cause[..., None] == np.arange(causes)).astype(float)


# ---------------------------------------------------------------- the rule

class Draws:
    """The roads and runs that are drawn again for a standard error. The roads are the same for both models."""

    def __init__(self, rng: np.random.Generator, roads: int, count: int) -> None:
        self.weights = rng.multinomial(roads, np.full(roads, 1 / roads), size=count).astype(float)
        self.runs = rng.multinomial(RUNS, np.full(RUNS, 1 / RUNS), size=(2, 2, count)) / RUNS  # signal, model, draw


def side_of(lead: np.ndarray, error: float) -> int:
    pooled = lead.mean()
    same = np.sign(lead[0]) == np.sign(lead[1])
    return int(np.sign(pooled)) if same and abs(pooled) > LINE * error else 0


def signal_scores(lists: list[Lists], draws: Draws, signal: int, member: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The score on each model, and its 400 redrawn values."""
    whole = np.ones((1, member.shape[0]))
    point = np.array([one.scores(whole, member)[0].mean() for one in lists])
    redrawn = np.stack([(one.scores(draws.weights, member) * draws.runs[signal, model]).sum(1)
                        for model, one in enumerate(lists)])
    return point, redrawn


def judge(captions: tuple, log: tuple, luck: np.ndarray) -> dict[str, tuple[int, float]]:
    """The named side and the lead at both widths."""
    lead, redrawn = captions[0] - log[0], captions[1] - log[1]
    error, own = redrawn.mean(0).std(ddof=1), redrawn.std(axis=1, ddof=1)
    wide = lead + luck * own * sqrt(WIDER**2 - 1)
    return {"as made": (side_of(lead, error), lead.mean()), "wide": (side_of(wide, WIDER * error), wide.mean())}


CASES = {  # captions' links, log's links, six texts for the rest of the log
    "both 0": ((0, 0), (0, 0), False), "both 0.3": ((0.3, 0.3), (0.3, 0.3), False),
    "both 0.6": ((0.6, 0.6), (0.6, 0.6), False), "both 0.9": ((0.9, 0.9), (0.9, 0.9), False),
    "six texts, nobody knows": ((0, 0), (0, 0), True), "six texts, both 0.6": ((0.6, 0.6), (0.6, 0.6), True),
    "log 0.9, captions 0.5": ((0.5, HIDDEN), (0.9, HIDDEN), False),
    "log 0.9, captions 0.7": ((0.7, HIDDEN), (0.9, HIDDEN), False),
}


def cases_with_leads(dial: dict[str, float]) -> dict[str, tuple]:
    usual = (LOG_VISIBLE, HIDDEN)
    return CASES | {f"lead {lead}": ((link, HIDDEN), usual, False) for lead, link in dial.items()}


def make_lists(rng: np.random.Generator, pool: Failures, signal: int, links: tuple, six: bool) -> list[Lists]:
    return [Lists(pool, model, grouping(rng, texts(rng, pool, model, signal, links, six))) for model in (0, 1)]


def beats(side: int, lead: float, dealt: np.ndarray) -> bool:
    """At most 2% of the deals give the named side a lead as large as the measured one."""
    return side != 0 and (side * dealt >= side * lead).mean() <= 0.02


def one_try(job: tuple) -> dict[str, list[int]]:
    """For each case: the named side at both widths, and whether it beats the deals."""
    roads, causes, number, dial = job
    rng = np.random.default_rng([71, roads, causes, number])
    pool, draws = Failures(rng, usual_world(), roads, causes), Draws(rng, roads, 400)
    member, luck = one_hot(pool.cause[0], causes), rng.normal(size=2)
    dealt = one_hot(np.stack([deal(rng, roads, causes) for _ in range(DEALS)]), causes)
    made: dict[tuple, tuple] = {}
    out = {}
    for name, (captions, log, six) in cases_with_leads(dial).items():
        sides = []
        for signal, links, few in ((0, captions, False), (1, log, six)):
            key = (signal, links, few)
            if key not in made:
                lists = make_lists(rng, pool, signal, links, few)
                spread = np.mean([one.scores(np.ones((1, roads)), dealt).mean(1) for one in lists], axis=0)
                made[key] = signal_scores(lists, draws, signal, member) + (spread,)
            sides.append(made[key])
        verdict = judge(sides[0], sides[1], luck)
        by_deal = sides[0][2] - sides[1][2]
        out[name] = [part for side, lead in verdict.values() for part in (side, int(beats(side, lead, by_deal)))]
    return out


@lru_cache
def usual_world() -> World:
    return World()


def set_dial(roads: int, causes: int) -> dict[str, float]:
    """The captions' link on visible causes that gives each mean lead."""
    member_rng = np.random.default_rng([73, roads, causes])
    leads = np.zeros(len(DIAL))
    for _ in range(DIAL_POOLS):
        pool = Failures(member_rng, usual_world(), roads, causes)
        member = one_hot(pool.cause[0], causes)
        whole = np.ones((1, roads))
        score = [np.mean([one.scores(whole, member).mean() for one in make_lists(member_rng, pool, signal, links, False)])
                 for signal, links in [(1, (LOG_VISIBLE, HIDDEN))] + [(0, (link, HIDDEN)) for link in DIAL]]
        leads += (np.array(score[1:]) - score[0]) / DIAL_POOLS
    if leads[-1] < max(LEADS):
        print("link 1 gives only", leads[-1])
    return {str(lead): float(np.interp(lead, np.maximum.accumulate(leads), DIAL)) for lead in LEADS}


def third_try(job: tuple) -> list[int]:
    """The plan's third condition on a real lead of +0.165: is it named, in how many of 100 deals does the rule fire?"""
    causes, number, link = job
    rng = np.random.default_rng([74, causes, number])
    pool, draws = Failures(rng, usual_world(), 120, causes), Draws(rng, 120, 200)
    lists = [make_lists(rng, pool, 0, (link, HIDDEN), False), make_lists(rng, pool, 1, (LOG_VISIBLE, HIDDEN), False)]

    def named(cause: np.ndarray) -> int:
        member = one_hot(cause, causes)
        both = [signal_scores(lists[signal], draws, signal, member) for signal in (0, 1)]
        return judge(both[0], both[1], np.zeros(2))["as made"][0]
    return [named(pool.cause[0]), sum(named(deal(rng, 120, causes)) != 0 for _ in range(100))]


def mean_lead(roads: int, causes: int, captions: float, log: float, pools: int = 1000) -> list[float]:
    """The mean lead on visible causes at two links, and its standard error."""
    rng, whole, leads = np.random.default_rng([75, roads, causes]), np.ones((1, roads)), []
    for _ in range(pools):
        pool = Failures(rng, usual_world(), roads, causes)
        member = one_hot(pool.cause[0], causes)
        score = [np.mean([one.scores(whole, member).mean() for one in make_lists(rng, pool, signal, links, False)])
                 for signal, links in ((0, (captions, HIDDEN)), (1, (log, HIDDEN)))]
        leads.append(score[0] - score[1])
    return [float(np.mean(leads)), float(np.std(leads) / sqrt(pools))]


# ---------------------------------------------------------------- parts

def run_pilot() -> dict:
    table = {}
    q = CLEAN
    for rule in ("old", "added up"):
        single = {"useless": cause_stays(rule, q), "one model only": max(cause_stays(rule, (0.6, q[1])),
                                                                         cause_stays(rule, (q[0], 0.6)))}
        for candidates in (4, 6):
            table[f"{rule}, {candidates}"] = single | {
                "drives": 2 * 12 * (2 * candidates + 1),
                "at 60%": pilot_exact(rule, candidates, (0.6, 0.6)), "at 50%": pilot_exact(rule, candidates, (0.5, 0.5)),
                "harder world": pilot_harder(rule, candidates),
                "keeps 4": pilot_exact(rule, candidates, (0.6, 0.6), keep=4),
                "published averages": pilot_exact(rule, candidates, (0.293, 0.433)),
                "TFv6 45%, HiP-AD 60%": pilot_exact(rule, candidates, (0.45, 0.60))}
    return table


def run_main(roads: int, causes: int, block: int) -> dict:
    dial = set_dial(roads, causes)
    with Pool(2) as workers:
        tries = workers.map(one_try, [(roads, causes, block * BLOCK + number, dial) for number in range(BLOCK)], chunksize=10)
    counts = {}
    for name in tries[0]:
        rows = np.array([one[name] for one in tries])
        for width, at in (("as made", 0), ("wide", 2)):
            for who, side in (("captions", 1), ("log", -1)):
                named = rows[:, at] == side
                counts[f"{name} / {width} / {who}"] = [int(named.sum()), int((named & (rows[:, at + 1] == 1)).sum())]
    return {"tries": BLOCK, "dial": dial, "named, and named and beats the deals": counts}


def run_third(causes: int) -> dict:
    link = json.loads(RESULTS.read_text())[f"main 120 {causes} 0"]["dial"]["0.165"]
    with Pool(2) as workers:
        rows = np.array(workers.map(third_try, [(causes, number, link) for number in range(100)], chunksize=5))
    return {"tries": 100, "captions named": int((rows[:, 0] == 1).sum()), "mean share of deals that fire": float(rows[:, 1].mean() / 100),
            "named and let through": int(((rows[:, 0] == 1) & (rows[:, 1] <= 5)).sum())}


def run_why() -> dict:
    """Written after the counts were seen: where do the two programs differ, and how large are the leads of the log?"""
    found = {f"harder world, strength apart: {rule}, {candidates}": pilot_harder(rule, candidates, shared=False)
             for rule in ("old", "added up") for candidates in (4, 6)}
    found |= {f"added up, 4, {roads} roads": {
        "drives": 2 * roads * 9, "at 60%": pilot_exact("added up", 4, (0.6, 0.6), roads),
        "harder world": pilot_harder("added up", 4, drives=roads),
        "at 50%": pilot_exact("added up", 4, (0.5, 0.5), roads)} for roads in (14, 16)}
    stored = json.loads(RESULTS.read_text())
    for roads in (120, 200):
        found[f"mean lead at the link for 0.05, {roads} roads, 3 causes"] = mean_lead(
            roads, 3, stored[f"main {roads} 3 0"]["dial"]["0.05"], LOG_VISIBLE)
    for causes in (3, 4):
        for captions in (0.5, 0.7):
            found[f"mean lead, log 0.9, captions {captions}, 120 roads, {causes} causes"] = mean_lead(120, causes, captions, 0.9)
    return found


PARTS = {"why": run_why, "pilot": run_pilot, "main": run_main, "third": run_third}


def joined(stored: dict) -> dict:
    """The blocks of each main test, added up."""
    whole = {name: part for name, part in stored.items() if not name.startswith("main")}
    for name in (name for name in stored if name.startswith("main") and name.endswith(" 0")):
        blocks = [stored[name], stored[name[:-1] + "1"]]
        first, other = (block["named, and named and beats the deals"] for block in blocks)
        whole[name[:-2]] = {"tries": sum(block["tries"] for block in blocks), "dial": blocks[0]["dial"]} | {
            case: [a + b for a, b in zip(count, other[case])] for case, count in first.items()}
    return whole


def main() -> None:
    name, *numbers = sys.argv[1:]
    stored = json.loads(RESULTS.read_text()) if RESULTS.is_file() else {}
    if name == "read":
        print(json.dumps(joined(stored), indent=1))
        return
    stored[" ".join(sys.argv[1:])] = PARTS[name](*map(int, numbers))
    RESULTS.write_text(json.dumps(stored, indent=1) + "\n")


if __name__ == "__main__":
    main()
