"""Why did H29's rehearsal say `replicates` 20 times out of 20 with nothing to find? Post hoc, on made-up drives only.

    PYTHONPATH=src python results/h29/rehearsal-check/made_up.py > results/h29/rehearsal-check/made-up.txt

In lines A to D, F and G the captions are random failing routes, so a fair 95% interval would say `replicates` in about 2.5% of the pools. Part 1 makes drives as the rehearsal did and changes one thing at a time. Part 2 makes pools with H29's published totals.
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
EXPERIMENTS = REPO / "docs/research/experiments"
STEPS = np.arange(0, 80, 10, dtype=np.float32)
H29_LEAD, H29_LOWER_END = 0.0927, 0.0351  # results/h29/read.json


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


read = load(EXPERIMENTS / "h29-fresh-tfpp-captions/read.py")
b3, clusters = (load(EXPERIMENTS / f"f2d-dev-simlingo/{name}.py") for name in ("b3_behaviour", "cache_methods"))
MANIFEST = json.loads((REPO / "configs/rollout/f2d-h29.manifest.json").read_text())
CAPTION_SIZES = [[len(group) for group in run] for run in read.views.read_axes(REPO / "results/h28/axes-s27-31.json")]


def behaviour_groups(model, speed: dict, kind: dict) -> list[list[str]]:
    """The study's B3-behaviour code on one constant speed per route and one infraction kind (0, 1 or 2) per failing route."""
    failing = np.array([r["failed"] for r in model.routes])
    features = np.array([b3.kinematics(np.full(len(STEPS), speed[r["id"]], np.float32), STEPS, 65 if r["failed"] else None)
                         + [float(r["failed"] and kind[r["id"]] == k) for k in range(3)] for r in model.routes])
    spread = features.std(0)
    features = (features - features.mean(0)) / np.where(spread > 0, spread, 1.0)
    return [axis["rollouts"] for axis in clusters.axes_from(features, failing, model.ids, "behaviour", "ward", b3.CUTS)[:10]]


def fill(sizes: list[int], order: list[str]) -> list[list[str]]:
    """Cut the routes, in this order, into groups with the given sizes, scaled to the number of routes."""
    ends = np.cumsum([size * len(order) // sum(sizes) for size in sizes])
    return [list(group) for group in np.split(np.array(order), ends)[:-1]]


def random_captions(failing: list[str], rng) -> list:
    return [fill(sizes, rng.permutation(failing)) for sizes in CAPTION_SIZES]


def route_captions(model, rng) -> list:
    """Captions that know which pair a failure belongs to and nothing about its type: a pair's failures stay side by side."""
    runs = []
    for sizes in CAPTION_SIZES:
        place = defaultdict(rng.random)
        order = sorted((r for r in model.routes if r["failed"]), key=lambda r: place[r["pair"]])
        runs.append(sorted(fill(rng.permutation(sizes), [r["id"] for r in order]), key=len, reverse=True))
    return runs


def shuffled(groups: list, rng) -> list[list[str]]:
    """The same list with every size and overlap kept, and every route swapped for a random one of the list."""
    routes = sorted(set().union(*groups))
    swap = dict(zip(routes, rng.permutation(routes)))
    return [[swap[route] for route in group] for group in groups]


def show(rows: dict[str, list[dict]], real_lead: float | None = None) -> None:
    for name, found in rows.items():
        lead, low, high = (np.array(x) for x in zip(*((f["delta"], *f["interval"]) for f in found)))
        captions, rivals = ([f[row] for f in found] for row in ("caption", "rival"))
        print(f"  {name}\n      `replicates` {np.sum(low > 0)}, `reversed` {np.sum(high < 0)} of {len(found)}; caption {np.mean(captions):.4f} "
              f"(highest {max(captions):.3f}), rival {np.mean(rivals):.4f}, lead {lead.mean():+.4f} (highest {lead.max():+.4f})\n"
              f"      lead at or above H29's {H29_LEAD}: {np.sum(lead >= H29_LEAD)}; lower end at or above H29's {H29_LOWER_END:.3f}: "
              f"{np.sum(low >= H29_LOWER_END)}" + (f"; lead at or above this pool's: {np.sum(lead >= real_lead)}" if real_lead is not None else ""))


def rehearsal_pool(rng):
    """make_drives.py's outcomes: a failure rate per pair for the unseen situation, 0.1 for the base twins."""
    rate = {e["pair"]: rng.beta(0.8, 0.9) for e in MANIFEST}
    return read.views.Model("made up", [{**e, "failed": bool(rng.random() < (rate[e["pair"]] if e["role"] == "pilot_slice" else 0.1))}
                                        for e in MANIFEST])


def part_1(pools: int) -> None:
    rows = defaultdict(list)
    for seed in range(pools):
        rng = np.random.default_rng([1, seed])
        model = rehearsal_pool(rng)
        units, pool, failing = read.primary_units(model), read.weighted(model), sorted(read.failing_ids(model))
        captions, speed = random_captions(failing, rng), {i: rng.random() * 8 for i in model.ids}
        by_id = behaviour_groups(model, speed, {i: int(i) % 3 for i in failing})
        at_random = behaviour_groups(model, speed, {i: rng.integers(3) for i in failing})
        for name, row, rival in (
                ("A. As rehearsed: a failure's infraction kind is its route id modulo 3", captions, by_id),
                ("B. The kind is drawn at random, all else as in A", captions, at_random),
                ("C. A's rival list with its routes shuffled", captions, shuffled(by_id, rng)),
                ("D. The rival is random too, in the captions' group sizes", captions, random_captions(failing, rng)[0]),
                ("E. A with the two rows swapped", [by_id], captions[0])):
            rows[name].append(read.lead(pool, row, [rival], units))
    show(rows)


def h29_pool(rng):
    """H29's published totals: 340 failures, 217 with the unseen situation, 5 units with 16 failing pairs behind them. Which pairs fail
    is made up. A drive in a unit fails with chance 0.63, so that random captions score near 0.057, as in results/h29/report.md."""
    pairs = defaultdict(list)
    for e in MANIFEST:
        if e["role"] == "pilot_slice" and e["pair"] not in pairs[e["practice_gaps"][0]]:
            pairs[e["practice_gaps"][0]].append(e["pair"])
    units = [str(u) for u in rng.choice(sorted(set(pairs) - {read.views.CEILING_CONTROL}), 5, replace=False)]
    behind = {p for unit, n in zip(units, (3, 3, 3, 3, 4)) for p in rng.choice(pairs[unit], n, replace=False)}
    failing = {e["id"] for e in MANIFEST if e["role"] == "pilot_slice" and e["pair"] in behind and rng.random() < 0.63}
    weight = defaultdict(lambda: rng.gamma(0.5) + 0.01)
    for role, total in (("pilot_slice", 217 - len(failing)), ("pilot_neighbourhood", 123)):
        others = [e for e in MANIFEST if e["role"] == role and (role != "pilot_slice" or e["practice_gaps"][0] not in units)]
        chance = np.array([weight[e["pair"], role] for e in others])
        failing |= {others[i]["id"] for i in rng.choice(len(others), total, replace=False, p=chance / chance.sum())}
    return read.views.Model("made up", [{**e, "failed": e["id"] in failing} for e in MANIFEST]), units


def part_2(pools: int) -> None:
    rows = defaultdict(list)
    for seed in range(pools):
        rng = np.random.default_rng([2, seed])
        model, units = h29_pool(rng)
        pool, failing = read.weighted(model), sorted(read.failing_ids(model))
        rival = behaviour_groups(model, {i: rng.random() * 8 for i in model.ids}, {i: rng.choice(3, p=(0.8, 0.15, 0.05)) for i in failing})
        captions = random_captions(failing, rng)
        for name, row, other in (("F. Nothing to find in either row", captions, rival),
                                 ("G. The same, the rival in the captions' group sizes", captions, random_captions(failing, rng)[0]),
                                 ("H. The captions recognise the route and nothing else, F's rival", route_captions(model, rng), rival)):
            rows[name].append(read.lead(pool, row, [other], units))
    show(rows)


if __name__ == "__main__":
    print("Part 1. Drives made as in the rehearsal, 100 new pools")
    part_1(100)
    print("Part 2. Pools with H29's published totals, 200 new pools")
    part_2(200)
