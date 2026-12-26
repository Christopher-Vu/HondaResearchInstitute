"""H29's read, as fixed in protocol.md: does the caption row beat B3-behaviour on fresh TF++ drives (seeds 113 to 118)?

    PYTHONPATH=src python docs/research/experiments/h29-fresh-tfpp-captions/read.py --pool POOL --caption AXES.json \
        [--second SECOND_ROUND_AXES.json] [--per-type] --output read.json

POOL is export.sh's output folder. Only round 1's captions against B3-behaviour decide the word. Units are admitted on
every scored route, as on TF++'s test pool; after that, failing routes without frames are dropped for every row.
It stops without a word on an unfinished pool, a missing grouping run, or a grouping run that was not sent every description.
AXES.json must still lie in the folder of protocol.md's step 4, beside h29/ and h29-records/.
Nothing about a single Fail2Drive type is printed or written without --per-type. That table stays off git until Chris
agrees to publish it, because 65 of the pairs are in closed loop round 2's test half.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from itertools import groupby
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from route_ids import below_floor, targeted_pairs  # noqa: E402

spec = importlib.util.spec_from_file_location("h28_read", HERE.parent / "h28-fresh-captions/read.py")
h28 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h28)
h27 = h28.h27
views = sys.modules["score_views"]

MIN_PAIRS, RUNS = 4, 6
TEST_POOL_UNITS = ["F2D_Animals", "F2D_BadParking", "F2D_FullyBlocked", "F2D_OppositeConstruction",
                   "F2D_PedestriansOnRoad", "F2D_RightConstruction"]  # docs/research/comparison-table.md, TF++ alone
NO_BEARING = "secondary, no bearing on the word"
FRESH = ("With fresh traffic seeds on {pairs} of the test pool's Fail2Drive pairs, and captions sent through `claude -p` "
         "instead of the test pool's Batch API, TF++'s caption row ")
SENTENCES = {
    "replicates": FRESH + "beats B3-behaviour again.",
    "reversed": FRESH + "scores below B3-behaviour.",
    "not_shown": FRESH + "is not shown to beat B3-behaviour.",
    "untested": "H29 is untested: too few units, failing pairs or frames to read.",
}
DIFFERENCES = [
    "Fitting: both rows are fit on this pool's own failures, with no reproduction filter. A failing route without frames is "
    "still in B3-behaviour's fit if its activations were saved. On the test pool the captions saw only the 230 failures that "
    "reproduced, and B3-behaviour was fit on the whole first drive.",
    "Captions: `claude -p` here, the Batch API there. Prompts, model and effort are the same.",
    "Drives: the routes are the test pool's; the traffic seeds are new, and so is the install of TF++'s pinned packages.",
]


def subset(model, keep):
    return views.Model(model.name, [r for r in model.routes if keep(r)])


def load_pool(manifest: Path, routes: Path):
    """load_model counts `"success": null` as failing; here such a route is not scored at all."""
    outcomes = [json.loads(line) for line in routes.read_text().splitlines()]
    scored_ids = {r["id"] for r in outcomes if r.get("success") is not None}
    return subset(h27.load_model("tfpp", manifest, routes, None), lambda r: r["id"] in scored_ids)


def untargeted_pairs(model):
    """The 73 pairs that closed loop round 2 kept."""
    targeted = targeted_pairs()
    return subset(model, lambda r: views.pair_key(r) not in targeted)


def primary_units(model) -> list[str]:
    return h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]


def failing_ids(model) -> set[str]:
    return {r["id"] for r in model.routes if r["failed"]}


def failing_pairs(model, units: list[str]) -> int:
    behind = {route for unit in units for route in model.failing_slice(unit)}
    return len({views.pair_key(r) for r in model.routes if r["id"] in behind})


def weighted(model, draws: int = h27.DRAWS, seed: int = 0) -> tuple:
    """The failing routes with their weight in every pair draw. A passing route is in no group and no unit, so it only
    decides which pairs can be drawn."""
    weights = h27.build_pool({model.name: model}, draws, seed).weights[model.name]
    return subset(model, lambda r: r["failed"]), weights[:, [r["failed"] for r in model.routes]]


def mean_over_tied_orders(match: np.ndarray, sizes: list[int]) -> np.ndarray:
    """The rank-averaged best match, averaged exactly over every order of equal-size groups. `match` is (groups, units,
    draws) in ranked order. Of j groups drawn at random from m tied ones, the i-th worst is the best with chance
    C(i - 1, j - 1) / C(m, j)."""
    total, best, start = np.zeros(match.shape[1:]), np.zeros(match.shape[1:]), 0
    for _, tied in groupby(sizes):
        m = len(list(tied))
        ascending = np.sort(np.maximum(match[start:start + m], best), axis=0)
        for j in range(1, m + 1):
            total += np.tensordot([comb(i, j - 1) / comb(m, j) for i in range(m)], ascending, axes=1)
        best, start = ascending[-1], start + m
    return (total + (views.AXIS_BUDGET - start) * best) / views.AXIS_BUDGET


def tie_averaged(pool: tuple, runs: list, units: list[str]) -> np.ndarray:
    model, weights = pool
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = views.membership([model.failing_slice(u) for u in units], index)
    scores = [mean_over_tied_orders(views.weighted_jaccard(views.membership(run, index), gaps, weights), [len(a) for a in run])
              for run in runs]
    return np.median([s.mean(axis=0) for s in scores], axis=0)


def lead(pool: tuple, caption: list, rival: list, units: list[str], metric: str = "rank_averaged",
         average_ties: bool = False) -> dict | None:
    """Caption minus rival, each a list of grouping runs, with its 95% pair-bootstrap interval and the number of units and
    failing pairs behind it; None without units."""
    if not units:
        return None
    row, other = (views.model_row_scores(*pool, runs, units)[metric]["score"] for runs in (caption, rival))
    if average_ties:
        row = tie_averaged(pool, caption, units)
    return {"units": len(units), "failing_pairs": failing_pairs(pool[0], units), "caption": float(row[0]),
            "rival": float(other[0]), **views.contrast(row, other)}


def decide(units: int, pairs: int, worst_missing: float, interval: list[float] | None) -> str:
    if pairs < MIN_PAIRS:
        return "untested"
    return h28.decide(h27.MIN_ROUTES, units, worst_missing, interval)  # H28's limit on routes is not one of H29's


def check_same_failures(model, missing: set[str], rows: dict[str, list]) -> None:
    failing = failing_ids(model)
    grouped = {name: {r for run in runs for axis in run for r in axis} for name, runs in rows.items()}
    if not failing - missing <= grouped["B3_behaviour"]:
        sys.exit("B3-behaviour was fit without some failing routes of this pool")
    for name, routes in grouped.items():
        if routes - failing:
            sys.exit(f"{name} groups {len(routes - failing)} routes that are not failing routes of this pool")


def check_groupings(name: str, axes: Path, described: set[str]) -> None:
    """A grouping run counts only if its own request held every description. caption.py logs the hash of each text it sent, so
    a run does not pass if the inputs were written again after it, or if its log was lost."""
    requests = json.loads((axes.parent / "h29-records/group.json").read_text())["requests"]
    sent = {request["id"]: request["sha256"] for request in requests if request["ok"]}
    texts = [(axes.parent / f"h29/group-input-{run}.txt").read_text().strip() for run in range(RUNS)]
    void = [run for run, text in enumerate(texts) if sent.get(f"group-{run}") != hashlib.sha256(text.encode()).hexdigest()
            or not described <= {line.split(":")[0] for line in text.splitlines()}]
    if void:
        sys.exit(f"{name}: grouping runs {void} are void, because the log does not show that they were sent every description. "
                 "Describe what is missing, delete all six group files and group again (protocol.md, step 4)")


def in_no_group(name: str, runs: list, with_frames: set[str]) -> dict:
    """How many failing routes with frames each run, and every run, left out. They count against the caption row."""
    usable = sum(any(run) for run in runs)
    if not usable == len(runs) == RUNS:
        sys.exit(f"{name}: {usable} of {len(runs)} grouping runs hold a group, and the protocol fixes {RUNS}")
    left_out = [with_frames - set().union(*run) for run in runs]
    return {"each_run": [len(routes) for routes in left_out], "every_run": len(set.intersection(*left_out))}


def secondaries(full, missing: set[str], units: list[str], pool: tuple, rows: dict[str, list]) -> dict[str, dict | None]:
    caption, behaviour = rows["caption"], rows["B3_behaviour"]
    untargeted = untargeted_pairs(full)
    out = {"minus B3-infraction": lead(pool, caption, rows["B3_infraction"], units),
           "equal-size groups averaged over their orders": lead(pool, caption, behaviour, units, average_ties=True),
           "order-free top 10": lead(pool, caption, behaviour, units, metric="top10"),
           "the test pool's six units, held fixed": lead(pool, caption, behaviour, TEST_POOL_UNITS),
           "the 73 pairs of round 2 alone, units by rule": lead(
               weighted(subset(untargeted, lambda r: r["id"] not in missing)), caption, behaviour, primary_units(untargeted))}
    if "second" in rows:
        out["second set of descriptions"] = lead(pool, rows["second"], behaviour, units)
    return {name: found and {"label": NO_BEARING, **found} for name, found in out.items()}


def leave_one_out(pool: tuple, rows: dict[str, list], units: list[str]) -> dict[str, dict]:
    return {unit: lead(pool, rows["caption"], rows["B3_behaviour"], [u for u in units if u != unit])
            for unit in units if len(units) > 1}


def per_type(full, pool: tuple, rows: dict[str, list], left_out: dict[str, dict]) -> dict[str, dict]:
    rule = h27.units_rule(full)
    types = sorted(rule["counts"])
    scores = {name: views.model_row_scores(*pool, rows[name], types)["rank_averaged"]["per_unit"]
              for name in ("caption", "B3_behaviour")}
    return {t: {**rule["counts"][t], "admitted": t in rule["admitted"], "caption": scores["caption"][t],
                "B3_behaviour": scores["B3_behaviour"][t], "lead_without_it": left_out.get(t)} for t in types}


def shown(found: dict | None) -> str:
    if found is None:
        return "no unit to score"
    low, high = found["interval"]
    return (f"{found['caption']:.4f} vs {found['rival']:.4f}, {found['delta']:+.4f} [{low:.4f}, {high:.4f}] "
            f"(units {found['units']}, failing pairs {found['failing_pairs']})")


def read(args: argparse.Namespace) -> dict:
    manifest = json.loads((args.pool / "manifest.json").read_text())
    full = load_pool(args.pool / "manifest.json", args.pool / "routes.jsonl")
    if short := below_floor(manifest, set(full.ids)):
        sys.exit(f"H29 is not completed, so no word is read. Too few scored routes: {short}")
    failing = failing_ids(full)
    mapping = json.loads((args.pool / "mapping.json").read_text())["mapping"]
    with_frames = {name: m["route"] for name, m in mapping.items() if m["route"] in failing}
    missing = failing - set(with_frames.values())
    paths = {"caption": args.caption, "B3_behaviour": args.pool / "b3_behaviour.json",
             "B3_infraction": args.pool / "b3_infraction.json"} | ({"second": args.second} if args.second else {})
    rows = {name: views.read_axes(path) for name, path in paths.items()}
    rounds = [name for name in ("caption", "second") if name in rows]
    ungrouped = {name: in_no_group(name, rows[name], set(with_frames.values())) for name in rounds}
    for name in rounds:
        check_groupings(name, paths[name], set(with_frames))
    check_same_failures(full, missing, rows)

    units = primary_units(full)
    scored = subset(full, lambda r: r["id"] not in missing)
    pool = weighted(scored)
    worst = max((len(full.failing_slice(u) & missing) / len(full.failing_slice(u)) for u in units), default=0.0)
    pairs = failing_pairs(scored, units)
    primary = lead(pool, rows["caption"], rows["B3_behaviour"], units)
    word = decide(len(units), pairs, worst, primary and primary["interval"])

    left_out = leave_one_out(pool, rows, units)
    fragile = sum(cell["interval"][0] <= 0 <= cell["interval"][1] for cell in left_out.values())
    return {
        "protocol": "docs/research/experiments/h29-fresh-tfpp-captions/protocol.md", "result": word,
        "sentence": SENTENCES[word].format(pairs=len({views.pair_key(r) for r in full.routes})), "primary": primary,
        "limits": {"primary_units": len(units), "failing_pairs_behind_them": pairs, "worst_unit_share_without_frames": worst},
        "coverage": {"planned": len(manifest), "scored": len(full.routes), "failing": len(failing),
                     "failing_without_frames": len(missing), "failing_in_no_group": ungrouped,
                     "test_pool_units_without_a_failure": sum(not full.failing_slice(u) for u in TEST_POOL_UNITS)},
        "differences_from_the_test_pool": DIFFERENCES,
        "secondary": secondaries(full, missing, units, pool, rows),
        "each_unit_left_out": {"label": NO_BEARING, "units": len(left_out), "interval_includes_0": fragile,
                               "lowest": min(left_out.values(), key=lambda cell: cell["delta"], default=None)},
        "per_type": {"label": NO_BEARING, "types": per_type(full, pool, rows, left_out)} if args.per_type
        else "withheld: --per-type adds it, for a file that stays off git until Chris agrees to publish it",
    }


def report(out: dict) -> None:
    print(json.dumps(out["coverage"] | out["limits"]))
    print("caption vs B3-behaviour, difference and 95% interval:", shown(out["primary"]))
    for name, found in out["secondary"].items():
        print(f"  ({NO_BEARING}) {name}: {shown(found)}")
    left = out["each_unit_left_out"]
    print(f"  ({NO_BEARING}) each unit left out: {left['interval_includes_0']} of {left['units']} intervals include 0, "
          f"lowest {shown(left['lowest'])}")
    if isinstance(out["per_type"], dict):
        for name, row in out["per_type"]["types"].items():
            print(f"  ({NO_BEARING}) {name}: {row['fail_slice']}/{row['slice']} vs {row['fail_twin']}/{row['twin']} failing, "
                  f"unit {row['admitted']}, caption {row['caption']:.2f}, behaviour {row['B3_behaviour']:.2f}")
    else:
        print(f"  per type: {out['per_type']}")
    print(f"result: {out['result']}. {out['sentence']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("--pool", "--caption", "--output"):
        parser.add_argument(name, type=Path, required=True)
    parser.add_argument("--second", type=Path, help="the second round of descriptions, a planned secondary")
    parser.add_argument("--per-type", action="store_true", help="add the table by Fail2Drive type, off git until Chris agrees")
    args = parser.parse_args()
    out = read(args)
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    report(out)


if __name__ == "__main__":
    main()
