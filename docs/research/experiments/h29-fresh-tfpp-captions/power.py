"""H29's gate (iii), before any drive: how often would each word come out on the fresh pool, from TF++'s own test pool?

    PYTHONPATH=src python docs/research/experiments/h29-fresh-tfpp-captions/power.py --caption caption-d/axes.json \
        --behaviour f2d-heldout/tfpp/b3_behaviour.json --routes f2d-test-tfpp/routes.jsonl --keep caption-d/routes.txt

First it rescores the test pool, which should give the recorded +0.103 [0.033, 0.143], and the same pool cut to the 73 pairs
round 2 drove (H29's planned comparison). `--reps 0` stops there: that is how the recaptioned control is read.

Then it draws fresh pools of 100 pairs by 6 seeds. A route's failure rate is drawn from its beta posterior given its own
test-pool count and a prior fit on all routes of its role. A fresh failure takes the caption and behaviour groups of a
real failure of the same pair and role, else of one pair of the same type, else of any pair. A smaller lead is built into
the groups: a share of the failures swap caption groups at random, tuned until the mean lead on the test pool's units
reaches the target. Nothing is added to an interval. Groups are lent, not refit, and every failure is taken to have
frames, so all chances here are estimates. protocol.md, gate 3, says how little a `go on` means.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import betaln

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
spec = importlib.util.spec_from_file_location("h29_read", HERE / "read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
views = read.views

SEEDS = 6
RECORDED = "+0.103 [0.033, 0.143]"  # docs/research/comparison-table.md, TF++ alone, primary units
TARGETS = {"full": 1.0, "half": 0.5, "zero": 0.0}
SHARES = np.linspace(0, 1, 11)
DRAWS, TUNING_POOLS = 600, 60
STOP_BELOW = 0.5
REACHED = 0.9  # a mean lead under this share of its target is called out


@dataclass
class Slot:
    """One Fail2Drive route (a pair and a role): its manifest entry and its test-pool count."""
    entry: dict
    type: str
    failed: int
    driven: int


@dataclass
class TestPool:
    slots: dict[tuple[str, str], Slot]
    prior: dict[str, np.ndarray]
    donors: dict[tuple[str, str], dict[str, list[int]]]  # (type, role) -> pair -> columns of the two arrays below
    caption_group: np.ndarray  # (grouping runs, donors): the group's rank in that run, -1 for none
    behaviour_axes: np.ndarray  # (axes, donors)
    units: list[str]


def fitted_prior(failed: np.ndarray, driven: np.ndarray) -> np.ndarray:
    def loss(log_ab):
        a, b = np.exp(log_ab)
        return -(betaln(failed + a, driven - failed + b) - betaln(a, b)).sum()
    return np.exp(minimize(loss, [-1.0, 0.0], method="Nelder-Mead").x)


def slots_of(model) -> dict[tuple[str, str], Slot]:
    slots: dict[tuple[str, str], Slot] = {}
    for route in model.routes:
        kind = (route["practice_gaps"] or route["neighbourhood_of"])[0]
        slot = slots.setdefault((views.pair_key(route), route["role"]), Slot(route, kind, 0, 0))
        slot.failed += route["failed"]
        slot.driven += 1
    return slots


def build(full, kept, caption: list, behaviour: list, units: list[str]) -> TestPool:
    slots = slots_of(full)
    prior = {role: fitted_prior(*np.array([(s.failed, s.driven) for (_, r), s in slots.items() if r == role]).T)
             for role in {r for _, r in slots}}
    failing = [r for r in kept.routes if r["failed"]]
    donors: dict = defaultdict(lambda: defaultdict(list))
    for column, route in enumerate(failing):
        pair, role = views.pair_key(route), route["role"]
        donors[slots[pair, role].type, role][pair].append(column)
    index = {r["id"]: i for i, r in enumerate(failing)}
    groups = np.full((len(caption), len(failing)), -1)
    for run, axes in enumerate(caption):
        for rank, axis in enumerate(axes):
            groups[run, [index[r] for r in axis if r in index]] = rank
    return TestPool(slots, prior, donors, groups, views.membership(behaviour[0], index), units)


def lender(test: TestPool, pair: str, role: str, rng: np.random.Generator) -> list[int]:
    """The real failures whose groups a fresh failure of this route may take."""
    kind = test.slots[pair, role].type
    own = test.donors.get((kind, role), {})
    if pair in own:
        return own[pair]
    same_type = own or next((d for (t, _), d in test.donors.items() if t == kind), {})
    pairs = list(same_type.values()) or [columns for d in test.donors.values() for columns in d.values()]
    return pairs[rng.integers(len(pairs))]


def fresh_drives(test: TestPool, rng: np.random.Generator) -> tuple:
    """A model of fresh drives, and for each of its failing routes, in order, the real failure that lends its groups."""
    routes, lent = [], []
    for (pair, role), slot in test.slots.items():
        a, b = test.prior[role]
        rate = rng.beta(slot.failed + a, slot.driven - slot.failed + b)
        columns = lender(test, pair, role, rng)
        for seed, failed in enumerate(rng.random(SEEDS) < rate):
            routes.append({**slot.entry, "id": f"{pair}/{role}/{seed}", "failed": bool(failed)})
            if failed:
                lent.append(columns[rng.integers(len(columns))])
    return views.Model("fresh", routes), np.array(lent, dtype=int)


def fresh_rows(test: TestPool, model, lent: np.ndarray, share: float, rng: np.random.Generator) -> tuple[list, list]:
    """Caption runs and behaviour axes on the fresh failures; `share` of them swap caption groups within each run."""
    ids = np.array([r["id"] for r in model.routes if r["failed"]])
    swapped = rng.random(len(ids)) < share
    runs = []
    for groups in test.caption_group[:, lent]:
        groups[swapped] = rng.permutation(groups[swapped])
        runs.append(sorted((ids[groups == g].tolist() for g in range(groups.max() + 1)), key=len, reverse=True))
    return runs, [[ids[axis].tolist() for axis in test.behaviour_axes[:, lent]]]


def tuned_shares(test: TestPool, full_lead: float) -> dict[str, float]:
    """The share of swapped failures whose mean lead, on the test pool's units, is each target; the ends if out of reach."""
    def mean_lead(share: float) -> float:
        found = []
        for seed in range(TUNING_POOLS):
            rng = np.random.default_rng([1, seed])
            model, lent = fresh_drives(test, rng)
            found.append(read.lead(read.weighted(model, 1), *fresh_rows(test, model, lent, share, rng), test.units)["delta"])
        return float(np.mean(found))
    falling = np.minimum.accumulate([mean_lead(share) for share in SHARES])
    return {name: float(np.interp(scale * full_lead, falling[::-1], SHARES[::-1])) for name, scale in TARGETS.items()}


def one_reading(test: TestPool, share: float, seed: int) -> dict:
    rng = np.random.default_rng([2, seed])
    model, lent = fresh_drives(test, rng)
    rows, units = fresh_rows(test, model, lent, share, rng), read.primary_units(model)
    pool = read.weighted(model, DRAWS, seed)
    found = read.lead(pool, *rows, units)
    word = read.decide(len(units), read.failing_pairs(model, units), 0.0, found and found["interval"])
    fixed = views.contrast(*(views.model_row_scores(pool[0], pool[1][:2], runs, test.units)["rank_averaged"]["score"]
                             for runs in rows))["delta"]
    seen = Counter(r["role"] for r in read.untargeted_pairs(model).routes if r["failed"])
    return {"word": word, "lead": fixed, "width": found and found["interval"][1] - found["interval"][0],
            "units": len(units), "failing": len(lent), "seen": seen}


def chances(test: TestPool, full_lead: float, reps: int) -> dict[str, dict]:
    out = {}
    for name, share in tuned_shares(test, full_lead).items():
        found = [one_reading(test, share, seed) for seed in range(reps)]
        words = Counter(f["word"] for f in found)
        out[name] = {"target_lead": TARGETS[name] * full_lead, "mean_lead": float(np.mean([f["lead"] for f in found])),
                     "swapped_share": share, "median_width": float(np.median([f["width"] for f in found if f["width"]])),
                     "median_units": float(np.median([f["units"] for f in found])),
                     "mean_failing": float(np.mean([f["failing"] for f in found])),
                     "mean_failing_on_73_pairs": {role: float(np.mean([f["seen"][role] for f in found]))
                                                  for role in ("pilot_slice", "pilot_neighbourhood")},
                     "chance": {word: words[word] / reps for word in read.SENTENCES}}
    return out


def measured(full, kept, caption: list, behaviour: list) -> dict:
    """Units are admitted on the whole first drive and scored on the kept routes, as score_tfpp.sh did."""
    units = read.primary_units(full)
    return {"routes": len(kept.routes), "failing": sum(r["failed"] for r in kept.routes),
            "lead": read.lead(read.weighted(kept), caption, behaviour, units)}


def report_gate(full: dict, reps: int) -> None:
    on_73, chance = full["mean_failing_on_73_pairs"], full["chance"]["replicates"]
    print(f"  failing on round 2's 73 pairs: {on_73['pilot_slice']:.0f} generalisation, {on_73['pilot_neighbourhood']:.0f} base "
          "in the simulation; 78 and 54 recorded")
    if full["mean_lead"] < REACHED * full["target_lead"]:
        print("  the lent groups do not reach the full lead, so the gate is read at the smaller lead shown above")
    print(f"gate: {'STOP and ask Jerry' if chance < STOP_BELOW else 'go on'}, chance of replicates at the full lead "
          f"{chance:.2f} against {STOP_BELOW} ({reps} simulated pools, estimate)")


def report(out: dict, reps: int) -> None:
    for name, cell in out["measured"].items():
        print(f"{name}: {cell['routes']} routes, {cell['failing']} failing, {read.shown(cell['lead'])}")
    print(f"  recorded for the whole test pool: {RECORDED}")
    for name, cell in out.get("estimated", {}).items():
        print(f"{name} lead (target {cell['target_lead']:+.3f}, got {cell['mean_lead']:+.3f} on the test pool's units, width "
              f"{cell['median_width']:.3f}, {cell['median_units']:.0f} units, {cell['mean_failing']:.0f} failing): "
              + ", ".join(f"{word} {chance:.2f}" for word, chance in cell["chance"].items()))
    if "estimated" in out:
        report_gate(out["estimated"]["full"], reps)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("--caption", "--behaviour", "--routes", "--keep"):
        parser.add_argument(name, type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=REPO / "configs/rollout/f2d-test-simlingo.manifest.json")
    parser.add_argument("--reps", type=int, default=600)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    full = read.load_pool(args.manifest, args.routes)
    keep = set(args.keep.read_text().split())
    kept = read.subset(full, lambda r: r["id"] in keep)
    rows = [views.read_axes(args.caption), views.read_axes(args.behaviour)]
    whole = measured(full, kept, *rows)
    out = {"measured": {"test pool": whole, "test pool, round 2's 73 pairs alone":
                        measured(read.untargeted_pairs(full), read.untargeted_pairs(kept), *rows)}}
    if args.reps:
        test = build(full, kept, *rows, read.primary_units(full))
        out["estimated"] = chances(test, whole["lead"]["delta"], args.reps)
    if args.output:
        args.output.write_text(json.dumps(out, indent=1) + "\n")
    report(out, args.reps)


if __name__ == "__main__":
    main()
