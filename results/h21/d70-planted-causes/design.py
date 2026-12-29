"""D70, design step: which pilot and which main test for planted causes would work, on made-up data only.

Plan: docs/research/experiments/d70-planted-causes/design-protocol.md (822b3e91), committed before this file. It opens no data file.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d70-planted-causes/design.py PART

PART is pilot, main CELL BLOCK (cells 0 to 15, blocks 0 to 3), extra CHECK BLOCK (checks 0 and 1), guard CELL CASE (0 to 3, 0 to 6; the plan's
second and third part) or read. Each part adds its counts to design.json.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import ceil
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
from scipy.stats import binom, binomtest

RESULTS = Path(__file__).resolve().parent / "design.json"
CLEAN = (0.067, 0.293)  # failing share of the clean drives, one number a model
FAILS, WANTED, SETUP_DRIVES, CAP, BENCH_ROUTES = 0.60, 3, 20, 3000, 220
PRICES = (1.4, 3, 28.5)
ROAD_SPREAD, CAUSE_SPREAD, PATCH_SPREAD = 2.5, 0.6, 1.3
ROAD_TEXT, RUNS, SLOTS, DRAWS, LIMIT, WIDER = 0.6, 20, 10, 400, 2.8, 1.35
KINDS = np.array([0.38, 0.22, 0.15, 0.12, 0.08, 0.05])
LEADS, HIDDEN_LINK, DIAL_POOLS, BLOCK, BLOCKS, WORKERS = (0.05, 0.09, 0.165), 0.3, 200, 250, 4, 2
NO_LEAD, STRESS = {"no link": 0.0, "both 0.3": 0.3, "both 0.6": 0.6, "both 0.9": 0.9}, "log has six texts"
HARD_TRIES, HARD_CHUNK = 20000, 2000
GUARD_TRIES, DEALS, GUARD_DRAWS, MOST_FIRES, MOST_AS_LARGE = 200, 100, 200, 0.05, 0.02


# ---------------------------------------------------------------- the pilot, worked out exactly

@dataclass(frozen=True)
class Rule:
    share: float          # least failing share of a cause's drives
    margin: float | None  # least share of drives by which it must beat the clean ones
    how: str              # same causes on both models, own causes for each model, or both models added up

    def limits(self, drives: int) -> tuple[int, int]:
        drives *= 2 if self.how == "added" else 1
        return ceil(self.share * drives - 1e-9), -drives if self.margin is None else ceil(self.margin * drives - 1e-9)


RULES = {"old": Rule(5 / 12, 3 / 12, "same"), "smaller margin": Rule(5 / 12, 2 / 12, "same"),
         "own causes": Rule(5 / 12, 3 / 12, "own"), "added up": Rule(5 / 12, 3 / 12, "added")}
PILOTS = [(roads, half, seeds) for roads in (12, 16, 20) for half in (4, 6, 8) for seeds in (1, 2)]


def stays_by_clean(rule: Rule, drives: int, rates: tuple) -> np.ndarray:
    """Chance that one cause stays, for each number of failing clean drives. Own: (model, clean). Else: (clean of model 1, clean of model 2)."""
    least, margin = rule.limits(drives)
    counts = np.arange(drives + 1)
    mass = [binom.pmf(counts, drives, rate) for rate in rates]
    if rule.how != "added":
        alone = np.array([[m[(counts >= least) & (counts - clean >= margin)].sum() for clean in counts] for m in mass])
        return alone if rule.how == "own" else np.outer(*alone)
    first, second = np.meshgrid(counts, counts, indexing="ij")
    both, total = np.outer(*mass), first + second
    return np.array([[both[(total >= least) & (total - a - b >= margin) & (first > a) & (second > b)].sum() for b in counts] for a in counts])


def clean_mass(drives: int) -> list[np.ndarray]:
    return [binom.pmf(np.arange(drives + 1), drives, clean) for clean in CLEAN]


def pilot_passes(rule: Rule, drives: int, half: int, rates: tuple, wanted: int = WANTED) -> float:
    """At least `wanted` causes stay in both halves. The causes share the clean drives, so the sum runs over those."""
    enough = binom.sf(wanted - 1, half, stays_by_clean(rule, drives, rates)) ** 2
    clean = clean_mass(drives)
    if rule.how == "own":
        return float(np.prod([mass @ row for mass, row in zip(clean, enough)]))
    return float(clean[0] @ enough @ clean[1])


def cause_stays(rule: Rule, drives: int, rates: tuple) -> float:
    """One cause alone. Own causes: the larger chance of the two models."""
    stays, clean = stays_by_clean(rule, drives, rates), clean_mass(drives)
    if rule.how == "own":
        return float(max(mass @ row for mass, row in zip(clean, stays)))
    return float(clean[0] @ stays @ clean[1])


# ---------------------------------------------------------------- the made-up world

@lru_cache
def level(share: float, spread: float) -> float:
    """The logit at which a normal spread around it gives this mean chance."""
    z, w = np.polynomial.hermite_e.hermegauss(80)
    return brentq(lambda middle: float(w @ expit(middle + spread * z) / w.sum()) - share, -30, 30)


def clean_chance(rng, shape: tuple) -> np.ndarray:
    """(..., model, road). Half of a road's difficulty is shared by both models."""
    *front, models, roads = shape
    hard = np.sqrt(0.5) * (rng.normal(size=(*front, 1, roads)) + rng.normal(size=shape))
    return expit(np.array([level(c, ROAD_SPREAD) for c in CLEAN])[:, None] + ROAD_SPREAD * hard)


def cause_levels(fails: float) -> np.ndarray:
    """A drive fails by its road or by its cause, so the cause has to give what the road leaves open."""
    spread = float(np.hypot(CAUSE_SPREAD, PATCH_SPREAD))
    return np.array([level(1 - (1 - fails) / (1 - clean), spread) for clean in CLEAN])


def hard_pilot(rng, tries: int, roads: int, half: int, seeds: int) -> tuple[np.ndarray, np.ndarray]:
    """Failing drives in the world where roads and causes differ: clean (try, model) and by cause (try, model, 2 * half)."""
    road = clean_chance(rng, (tries, 2, roads))
    own = expit(cause_levels(FAILS)[:, None, None] + CAUSE_SPREAD * rng.normal(size=(tries, 2, 1, 2 * half))
                + PATCH_SPREAD * rng.normal(size=(tries, 2, roads, 2 * half)))
    return rng.binomial(seeds, road).sum(-1), rng.binomial(seeds, 1 - (1 - road[..., None]) * (1 - own)).sum(2)


def causes_that_stay(rule: Rule, drives: int, clean: np.ndarray, failing: np.ndarray) -> np.ndarray:
    """Which causes stay in each try: (try, 1 or 2 models, 2 * half)."""
    least, margin = rule.limits(drives)
    if rule.how == "added":
        total = failing.sum(1)
        return ((total >= least) & (total - clean.sum(1)[:, None] >= margin) & (failing > clean[..., None]).all(1))[:, None]
    alone = (failing >= least) & (failing - clean[..., None] >= margin)
    return alone if rule.how == "own" else alone.all(1, keepdims=True)


def hard_passes(row: int) -> dict[tuple[str, int], int]:
    """Tries in which at least 3, and at least 4, causes stay in both halves."""
    roads, half, seeds = PILOTS[row]
    counts = {(name, wanted): 0 for name in RULES for wanted in (WANTED, 4)}
    for chunk in range(HARD_TRIES // HARD_CHUNK):
        clean, failing = hard_pilot(np.random.default_rng([70, 0, row, chunk]), HARD_CHUNK, roads, half, seeds)
        for name, rule in RULES.items():
            stay = causes_that_stay(rule, roads * seeds, clean, failing)
            fewer = np.minimum(stay[..., :half].sum(-1), stay[..., half:].sum(-1)).min(1)
            for wanted in (WANTED, 4):
                counts[name, wanted] += int((fewer >= wanted).sum())
    return counts


# ---------------------------------------------------------------- the main test

@dataclass(frozen=True)
class Cell:
    roads: int
    seeds: int
    causes: int
    fails: float = FAILS
    log_link: float = 0.5

    @property
    def drives(self) -> int:
        return 2 * self.roads * 3 * self.seeds

    @property
    def name(self) -> str:
        return f"{self.roads} roads, {self.seeds} seeds, {self.causes} causes, fails {self.fails}, log {self.log_link}"


CELLS = [Cell(roads, seeds, causes) for roads in (120, 160, 200, 240) for seeds in (1, 2) for causes in (4, 3)]


@dataclass
class Failures:
    """The failing drives of one model. cause is -1 for a clean drive, 0 to C - 1 for a visible and C to 2C - 1 for a hidden one."""
    road: np.ndarray
    cause: np.ndarray


def deal(rng, cell: Cell) -> np.ndarray:
    """(road, half): one visible and one hidden cause for each road, in counts that differ by at most one."""
    return np.stack([half * cell.causes + rng.permutation(cell.roads) % cell.causes for half in (0, 1)], 1)


def made_up_drives(rng, cell: Cell) -> list[Failures]:
    dealt = deal(rng, cell)
    road = clean_chance(rng, (2, cell.roads))
    by_cause = cause_levels(cell.fails)[:, None] + CAUSE_SPREAD * rng.normal(size=(2, 2 * cell.causes))
    own = expit(by_cause[:, dealt] + PATCH_SPREAD * rng.normal(size=(2, cell.roads, 2)))
    chance = np.concatenate([road[..., None], 1 - (1 - road[..., None]) * (1 - own)], -1)
    label = np.concatenate([np.full((cell.roads, 1), -1), dealt], 1)
    models = []
    for fails in rng.random((2, cell.roads, 3, cell.seeds)) < chance[..., None]:
        where, condition, _ = np.nonzero(fails)
        models.append(Failures(where, label[where, condition]))
    return models


def texts(rng, cell: Cell, found: Failures, links: tuple, few_kinds: bool = False) -> np.ndarray:
    """One number a failing drive: drives with the same number have the same text."""
    knows = rng.random((cell.roads, 2)) < np.array(links)
    half = np.maximum(found.cause, 0) // cell.causes
    named = (found.cause >= 0) & knows[found.road, half]
    alone = 2 * cell.causes + cell.roads + np.arange(len(found.road))
    other = np.where(rng.random(len(found.road)) < ROAD_TEXT, 2 * cell.causes + found.road, alone)
    if few_kinds:
        other = 2 * cell.causes + rng.choice(len(KINDS), len(found.road), p=KINDS)
    return np.where(named, found.cause, other)


def grouped(rng, text: np.ndarray) -> np.ndarray:
    """(run, drive): the place of each drive's group in the run's list, the largest group first."""
    shares = rng.gamma(5.0, size=(RUNS, SLOTS)) * (np.arange(SLOTS) < rng.integers(8, SLOTS + 1, RUNS)[:, None])
    ends = np.cumsum(shares / shares.sum(1, keepdims=True), 1)
    group = np.minimum((rng.random((RUNS, text.max() + 1))[..., None] > ends[:, None]).sum(-1), SLOTS - 1)[:, text]
    size = np.stack([np.bincount(run, minlength=SLOTS) for run in group])
    place = np.argsort(np.argsort(-size, 1, kind="stable"), 1)
    return np.take_along_axis(place, group, 1)


def scores(cell: Cell, found: Failures, place: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """The study's ranking score, (run, half, draw). weights is (road, draw): how often a draw holds each road."""
    causes, roads = 2 * cell.causes, cell.roads
    slot = np.arange(RUNS)[:, None] * SLOTS + place
    planted = found.cause >= 0
    in_group = count_by_road(slot, found.road, RUNS * SLOTS, roads) @ weights
    of_cause = count_by_road(found.cause[planted][None], found.road[planted], causes, roads) @ weights
    shared = count_by_road(slot[:, planted] * causes + found.cause[planted], found.road[planted], RUNS * SLOTS * causes, roads) @ weights
    shared = shared.reshape(RUNS, SLOTS, causes, -1)
    either = in_group.reshape(RUNS, SLOTS, 1, -1) + of_cause - shared
    overlap = np.divide(shared, either, out=np.zeros_like(shared), where=either > 0)
    best = np.maximum.accumulate(overlap, 1).mean(1)
    return best.reshape(RUNS, 2, cell.causes, -1).mean(2)


def count_by_road(kind: np.ndarray, road: np.ndarray, kinds: int, roads: int) -> np.ndarray:
    return np.bincount((kind * roads + road).ravel(), minlength=kinds * roads).reshape(kinds, roads).astype(np.float32)


def mean_over_drawn_runs(rng, score: np.ndarray) -> np.ndarray:
    """(half, draw). The first draw is the list as it stands, the others take the runs with replacement."""
    pick = rng.integers(0, RUNS, (RUNS, 1, score.shape[-1]))
    pick[..., 0] = np.arange(RUNS)[:, None]
    return np.take_along_axis(score, np.broadcast_to(pick, score.shape), 0).mean(0)


def one_list(rng, cell: Cell, found: Failures, weights: np.ndarray, links: tuple, few_kinds: bool = False) -> np.ndarray:
    return mean_over_drawn_runs(rng, scores(cell, found, grouped(rng, texts(rng, cell, found, links, few_kinds)), weights))


def dial(cell: Cell) -> dict:
    """The captions' link on visible causes that gives each lead, read off between six links."""
    links = np.linspace(cell.log_link, 1, 6)
    with Pool(WORKERS) as pool:
        leads = np.mean(pool.starmap(dial_pool, [(cell, tuple(links), n) for n in range(DIAL_POOLS)]), 0)
    rising = np.maximum.accumulate(leads)
    return {"links": links.tolist(), "leads": leads.tolist(), "link for": {str(lead): float(np.interp(lead, rising, links)) for lead in LEADS},
            "out of reach": [lead for lead in LEADS if lead > rising[-1]]}


def dial_pool(cell: Cell, links: tuple, number: int) -> list[float]:
    models, once = made_up_drives(np.random.default_rng([70, 1, number]), cell), np.ones((cell.roads, 1), np.float32)
    score = lambda model, side, link: one_list(np.random.default_rng([70, 2, number, model, side]), cell, models[model], once, (link, HIDDEN_LINK))[0, 0]
    log = [score(model, 1, cell.log_link) for model in (0, 1)]
    return [float(np.mean([score(model, 0, link) - log[model] for model in (0, 1)])) for link in links]


def cases_of(cell: Cell, link_for: dict) -> dict[str, tuple]:
    """name: links of the captions, links of the log (visible, hidden), and if the log has only six texts."""
    cases = {name: ((link, link), (link, link), False) for name, link in NO_LEAD.items()}
    cases[STRESS] = ((0, 0), (0, 0), True)
    return cases | {f"lead {lead}": ((link, HIDDEN_LINK), (cell.log_link, HIDDEN_LINK), False) for lead, link in link_for.items()}


def named(lead: np.ndarray, by_model: np.ndarray, error: np.ndarray, limit: float) -> np.ndarray:
    """1 for the captions, -1 for the log, 0 for nobody, one entry a half."""
    side = np.sign(lead)
    return (side * (np.abs(lead) > limit * error) * (np.sign(by_model) == side).all(0)).astype(int)


def one_try(cell: Cell, link_for: dict, number: int) -> dict[str, dict]:
    rng = np.random.default_rng([70, 3, number])
    models = made_up_drives(rng, cell)
    weights = np.concatenate([np.ones((1, cell.roads)), rng.multinomial(cell.roads, np.full(cell.roads, 1 / cell.roads), DRAWS)]).T.astype(np.float32)
    out = {}
    for place, (name, (captions, log, few)) in enumerate(cases_of(cell, link_for).items()):
        draw = np.random.default_rng([70, 4, number, place])
        leads = np.stack([one_list(draw, cell, found, weights, captions) - one_list(draw, cell, found, weights, log, few) for found in models])
        out[name] = verdicts(draw, leads)
    return out


def verdicts(rng, leads: np.ndarray) -> dict:
    """leads is (model, half, draw), and draw 0 is the lead itself."""
    by_model, spread, pooled = leads[..., 0], leads[..., 1:].std(-1), leads.mean(0)
    lead, error = pooled[:, 0], pooled[:, 1:].std(-1)
    luckier = by_model + rng.normal(size=by_model.shape) * spread * np.sqrt(WIDER**2 - 1)
    calls = {"made": named(lead, by_model, error, LIMIT), "wide": named(luckier.mean(0), luckier, WIDER * error, LIMIT),
             "unseen": named(luckier.mean(0), luckier, error, LIMIT), "made 95%": named(lead, by_model, error, 1.96),
             "wide 95%": named(luckier.mean(0), luckier, WIDER * error, 1.96)}
    return {"lead": lead, "error": error, "calls": calls}


def block_counts(tries: list[dict]) -> dict:
    """Sums over tries, so that blocks can be added. Each pair is (visible, hidden)."""
    out = {}
    for case in tries[0]:
        rows = [t[case] for t in tries]
        lead, error = (np.array([r[key] for r in rows]) for key in ("lead", "error"))
        out[case] = {"tries": len(rows), "lead": lead.sum(0).tolist(), "lead squared": (lead**2).sum(0).tolist(), "error": error.sum(0).tolist()}
        for kind in rows[0]["calls"]:
            call = np.array([r["calls"][kind] for r in rows])
            out[case][kind] = {"captions": (call > 0).sum(0).tolist(), "log": (call < 0).sum(0).tolist(), "either half": int(call.any(1).sum())}
    return out


# ---------------------------------------------------------------- the third condition (second and third part of the plan)

GUARD_CELLS = [Cell(120, 1, 4), Cell(200, 1, 4), Cell(200, 1, 3), Cell(120, 1, 3)]
GUARD_CASES = [STRESS, "both 0.6", "lead 0.09, log has six texts", "lead 0.165, log has six texts", "lead 0.09", "lead 0.165", "both 0.6, log has six texts"]
GUARD_NO_LEAD = [case for case in GUARD_CASES if not case.startswith("lead")]
GUARDS = {"plan's third condition": "not blocked", "beats the deals": "beats the deals"}


def guard_links(cell: Cell, case: str, link_for: dict) -> tuple:
    cases = cases_of(cell, link_for)
    if case in cases:
        return cases[case]
    captions, log, _ = cases[case.split(",")[0]]
    return captions, log, True


def relabelled(found: Failures, dealt: np.ndarray, causes: int) -> Failures:
    return Failures(found.road, np.where(found.cause < 0, -1, dealt[found.road, np.maximum(found.cause, 0) // causes]))


def named_side(rng, cell: Cell, models: list, places: list, weights: np.ndarray) -> tuple[int, float]:
    """The side that the rule names on the visible half (1 captions, -1 log, 0 nobody) and the lead, for lists that are already made."""
    leads = np.stack([np.subtract(*(mean_over_drawn_runs(rng, scores(cell, found, place, weights)) for place in pair))[0] for found, pair in zip(models, places)])
    pooled = leads.mean(0)
    return int(named(pooled[:1], leads[:, :1], pooled[1:].std(keepdims=True), LIMIT)[0]), float(pooled[0])


def guard_try(cell: Cell, links: tuple, case: int, number: int) -> tuple[int, float, int, int, float]:
    """The side named, the lead, in how many deals of the causes the rule names anybody, how many give the named side a lead as large, and their mean."""
    rng = np.random.default_rng([70, 5, case, number])
    captions, log, few = links
    models = made_up_drives(rng, cell)
    places = [(grouped(rng, texts(rng, cell, found, captions)), grouped(rng, texts(rng, cell, found, log, few))) for found in models]
    weights = np.concatenate([np.ones((1, cell.roads)), rng.multinomial(cell.roads, np.full(cell.roads, 1 / cell.roads), GUARD_DRAWS)]).T.astype(np.float32)
    side, lead = named_side(rng, cell, models, places, weights)
    sides, leads = np.zeros(DEALS), np.zeros(DEALS)
    for n in range(DEALS):
        dealt = deal(rng, cell)
        sides[n], leads[n] = named_side(rng, cell, [relabelled(found, dealt, cell.causes) for found in models], places, weights)
    return side, lead, int((sides != 0).sum()), int((side * leads >= abs(lead)).sum()), float(leads.mean())


def run_guard(cell: Cell, case: int) -> None:
    found = stored()
    links = guard_links(cell, GUARD_CASES[case], found["dial"][cell.name]["link for"])
    with Pool(WORKERS) as pool:
        side, lead, fires, as_large, dealt_lead = map(np.array, zip(*pool.starmap(guard_try, [(cell, links, case, n) for n in range(GUARD_TRIES)], chunksize=2)))
    let_through = {"not blocked": fires <= MOST_FIRES * DEALS, "beats the deals": as_large <= MOST_AS_LARGE * DEALS}
    found.setdefault("guard", {}).setdefault(cell.name, {})[GUARD_CASES[case]] = {
        "tries": GUARD_TRIES, "lead": float(lead.mean()), "lead in the deals": float(dealt_lead.mean()), "blocked": int((~let_through["not blocked"]).sum()),
        "deals that fire": float(fires.mean() / DEALS), "captions": int((side > 0).sum()), "log": int((side < 0).sum()),
        **{f"{who}, {how}": int(((side == sign) & passes).sum()) for how, passes in let_through.items() for who, sign in (("captions", 1), ("log", -1))}}
    keep(found)


# ---------------------------------------------------------------- parts, prices and the reading

def stored() -> dict:
    return json.loads(RESULTS.read_text()) if RESULTS.exists() else {"pilot": [], "dial": {}, "main": {}}


def keep(found: dict) -> None:
    RESULTS.write_text(json.dumps(found, indent=None, separators=(",", ":")) + "\n")


def run_pilots() -> None:
    with Pool(WORKERS) as pool:
        harder = pool.map(hard_passes, range(len(PILOTS)), chunksize=1)
    rows = []
    for (roads, half, seeds), passed in zip(PILOTS, harder):
        for name, rule in RULES.items():
            n = roads * seeds
            rows.append({"roads": roads, "half": half, "seeds": seeds, "rule": name, "drives": pilot_drives(roads, half, seeds),
                         **{f"passes at {r}": pilot_passes(rule, n, half, (r, r)) for r in (0.5, FAILS, 0.75)},
                         "four stay": pilot_passes(rule, n, half, (FAILS, FAILS), 4),
                         "harder": passed[name, WANTED] / HARD_TRIES, "four stay, harder": passed[name, 4] / HARD_TRIES,
                         "one model only stays": max(cause_stays(rule, n, rates) for rates in ((FAILS, CLEAN[1]), (CLEAN[0], FAILS))),
                         "does nothing stays": cause_stays(rule, n, CLEAN), "weak stays": cause_stays(rule, n, tuple(c + 0.1 for c in CLEAN))})
    keep(stored() | {"pilot": rows})


def pilot_drives(roads: int, half: int, seeds: int) -> int:
    return 2 * roads * (2 * half + 1) * seeds


def run_block(cell: Cell, block: int) -> None:
    found = stored()
    if cell.name not in found["dial"]:
        found["dial"][cell.name] = dial(cell)
    link_for = found["dial"][cell.name]["link for"]
    with Pool(WORKERS) as pool:
        tries = pool.starmap(one_try, [(cell, link_for, block * BLOCK + n) for n in range(BLOCK)], chunksize=5)
    found["main"].setdefault(cell.name, {})[str(block)] = block_counts(tries)
    keep(found)


def added_up(blocks: dict) -> dict:
    """Blocks of one cell as one table of sums."""
    add = lambda a, b: {k: add(a[k], b[k]) for k in a} if isinstance(a, dict) else [x + y for x, y in zip(a, b)] if isinstance(a, list) else a + b
    total, *others = blocks.values()
    for other in others:
        total = add(total, other)
    return total


def rate(count: int, tries: int) -> dict:
    low, high = binomtest(count, tries).proportion_ci(method="exact")
    return {"rate": count / tries, "low": low, "high": high}


def false_calls(case: dict, width: str, half: int = 0) -> dict:
    return rate(case[width]["captions"][half] + case[width]["log"][half], case["tries"])


def main_reading(found: dict, roads: int, seeds: int, width: str, causes: tuple = (3, 4)) -> dict:
    """Worst case over the numbers of causes: the most false calls and the least power for each lead."""
    cells = [added_up(found["main"][c.name]) for c in CELLS if (c.roads, c.seeds) == (roads, seeds) and c.causes in causes]
    worst = lambda rates, most: (max if most else min)(rates, key=lambda r: r["rate"])
    return {"false": worst([false_calls(c[name], width) for c in cells for name in NO_LEAD], True),
            "either half": worst([rate(c[name][width]["either half"], c[name]["tries"]) for c in cells for name in NO_LEAD], True),
            "stress": worst([false_calls(c[STRESS], width) for c in cells], True),
            **{str(lead): worst([rate(c[f"lead {lead}"][width]["captions"][0], c[f"lead {lead}"]["tries"]) for c in cells], False) for lead in LEADS}}


def pilot_works(row: dict, harder: bool, four: bool = False) -> bool:
    passes, in_harder = (row["four stay"], row["four stay, harder"]) if four else (row[f"passes at {FAILS}"], row["harder"])
    return passes >= 0.8 and row["does nothing stays"] <= 0.05 and (not harder or in_harder >= 0.8)


def recommended_pilot(found: dict) -> dict:
    works = [row for row in found["pilot"] if pilot_works(row, True)] or [row for row in found["pilot"] if pilot_works(row, False)]
    return min(works, key=lambda row: (row["drives"], -row["harder"])) if works else {}


def main_tests(found: dict, causes: tuple = (3, 4)) -> list[dict]:
    """The eight main tests with their readings, the cheapest first."""
    rows = [{"roads": c.roads, "seeds": c.seeds, "drives": c.drives, **{w: main_reading(found, c.roads, c.seeds, w, causes) for w in ("made", "wide")}}
            for c in CELLS if c.causes == 4]
    for row in rows:
        row["fair"] = all(row[w]["false"]["rate"] <= 0.05 for w in ("made", "wide"))
    return sorted(rows, key=lambda row: (row["drives"], row["roads"]))


def cheapest(found: dict, lead: float, price: float, width: str = "wide", four: bool = False) -> dict | None:
    """The cheapest design that does it for a lead under the cap, or nothing. four: the pilot must keep 4 causes a half, in both worlds."""
    pilots = [p for p in found["pilot"] if pilot_works(p, four, four)]
    for main in main_tests(found, (4,) if four else (3, 4)):
        if not pilots or not main["fair"] or main[width][str(lead)]["rate"] < 0.8:
            continue
        pilot = min(pilots, key=lambda p: p["drives"])
        drives = SETUP_DRIVES + pilot["drives"] + main["drives"]
        return {"pilot": pilot, "main": main, "drives": drives, "SU": drives * price} if drives * price <= CAP else None
    return None


def roads_for(found: dict, lead: float, causes: int, width: str) -> float:
    """A formula and not a run: roads for 80% power if luck and standard error shrink with the root of the roads. Starts at 240 roads, one seed."""
    case = added_up(found["main"][Cell(240, 1, causes).name])[f"lead {lead}"]
    error, middle = case["error"][0] / case["tries"], case["lead"][0] / case["tries"]
    luck = np.sqrt(case["lead squared"][0] / case["tries"] - middle**2)
    if width == "wide":
        error, luck = WIDER * error, np.sqrt(luck**2 + (WIDER**2 - 1) * error**2)
    return float(240 * ((LIMIT * error + 0.8416 * luck) / lead) ** 2)


def extra_cells(found: dict) -> list[Cell]:
    finds = [m for m in main_tests(found) if m["wide"]["0.09"]["rate"] >= 0.8]
    roads, seeds = (finds[0]["roads"], finds[0]["seeds"]) if finds else (120, 1)
    return [Cell(roads, seeds, 4, fails=0.45), Cell(roads, seeds, 4, log_link=0.7)]


def percent(r: dict | float) -> str:
    return f"{100 * (r['rate'] if isinstance(r, dict) else r):.1f}%"


def print_pilots(found: dict) -> None:
    print("| Roads | Causes a half | Seeds | Rule | Drives | Passes at 60% | Harder world | At 50% | At 75% | Four stay | Does nothing stays | Weak stays | One model only stays | Four stay, harder | Works |\n|" + "---|" * 15)
    for r in found["pilot"]:
        word = "both worlds" if pilot_works(r, True) else "main reading" if pilot_works(r, False) else "no"
        shares = [r[k] for k in ("passes at 0.6", "harder", "passes at 0.5", "passes at 0.75", "four stay", "does nothing stays", "weak stays",
                                     "one model only stays", "four stay, harder")]
        print("|", " | ".join([str(r["roads"]), str(r["half"]), str(r["seeds"]), r["rule"], str(r["drives"]), *map(percent, shares), word]), "|")


def print_cells(found: dict) -> None:
    for name, blocks in found["main"].items():
        print(f"\n{name}: links {found['dial'].get(name, {}).get('link for')}, out of reach {found['dial'].get(name, {}).get('out of reach')}")
        for case, c in added_up(blocks).items():
            n, lead = c["tries"], np.array(c["lead"]) / c["tries"]
            luck = np.sqrt(np.array(c["lead squared"]) / n - lead**2)
            calls = "  ".join(f"{w} {100 * c[w]['captions'][0] / n:.1f}/{100 * c[w]['log'][0] / n:.1f} hidden {100 * (c[w]['captions'][1] + c[w]['log'][1]) / n:.1f} either {100 * c[w]['either half'] / n:.1f} |"
                              for w in ("made", "wide", "unseen", "made 95%", "wide 95%"))
            print(f"  {case:18s} n {n} lead {lead[0]:+.4f} luck {luck[0]:.4f} error {c['error'][0] / n:.4f} | {calls}")


def print_main(found: dict) -> None:
    print("\n| Roads | Seeds | Drives | Width | False calls | Either half | Six texts | +0.05 | +0.09 | +0.165 |\n|" + "---|" * 10)
    for m in main_tests(found):
        for w in ("made", "wide"):
            print("|", " | ".join([str(m["roads"]), str(m["seeds"]), str(m["drives"]), w, *(
                f"{percent(m[w][k])} [{percent(m[w][k]['low'])}, {percent(m[w][k]['high'])}]" for k in ("false", "either half", "stress", *map(str, LEADS)))]), "|")


def print_guards(found: dict) -> None:
    guards = found.get("guard", {})
    print("\n| Roads | Causes | Case | Lead | Lead in the deals | Captions named | Log named | Deals that fire |",
          " | ".join(f"{g}: captions | log" for g in GUARDS), "|\n|" + "---|" * 12)
    for cell, case in product(GUARD_CELLS, GUARD_CASES):
        c = guards[cell.name][case]
        counts = [c[f"{who}{how}"] for how in ("", *(f", {g}" for g in GUARDS.values())) for who in ("captions", "log")]
        shares = [percent(n / c["tries"]) for n in counts]
        print(f"| {cell.roads} | {cell.causes} | {case} | {c['lead']:+.3f} | {c['lead in the deals']:+.3f} |",
              " | ".join([*shares[:2], percent(c["deals that fire"]), *shares[2:]]), "|")
    for (guard, how), wanted in product(GUARDS.items(), GUARD_CASES):
        rates = [guard_rate(guards[cell.name][wanted], how, wanted in GUARD_NO_LEAD) for cell in GUARD_CELLS]
        print(f"{guard} | {wanted} | let through, lowest and highest of the cells: {percent(min(rates))} {percent(max(rates))}")


def guard_rate(counts: dict, how: str, no_lead: bool) -> float:
    """Share of tries in which a side is named and let through: any side without a lead, else the captions."""
    return (counts[f"captions, {how}"] + no_lead * counts[f"log, {how}"]) / counts["tries"]


def read() -> None:
    found = stored()
    print_pilots(found), print_cells(found), print_main(found)
    print("\nrecommended pilot:", recommended_pilot(found))
    for four, width, lead, price in product((False, True), ("wide", "made"), LEADS, PRICES):
        best = cheapest(found, lead, price, width, four)
        print(f"{'four causes, ' * four}{width} lead {lead} at {price} SU:", best and (best["pilot"]["roads"], best["pilot"]["half"], best["pilot"]["seeds"],
              best["pilot"]["rule"], best["main"]["roads"], best["main"]["seeds"], best["drives"], round(best["SU"])))
    for lead, causes, width in product(LEADS[:2], (3, 4), ("made", "wide")):
        print(f"roads for {lead}, {causes} causes, {width}: {roads_for(found, lead, causes, width):.0f}")
    print_guards(found)


def main(part: str, *rest: str) -> None:
    if part == "pilot":
        run_pilots()
    elif part == "main":
        run_block(CELLS[int(rest[0])], int(rest[1]))
    elif part == "extra":
        run_block(extra_cells(stored())[int(rest[0])], int(rest[1]))
    elif part == "guard":
        run_guard(GUARD_CELLS[int(rest[0])], int(rest[1]))
    elif part == "read":
        read()


if __name__ == "__main__":
    main(*sys.argv[1:])
