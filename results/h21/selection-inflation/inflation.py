"""Selection inflation within SimLingo's H21b pool. Post hoc, exploratory; protocol.md was committed first.

    python results/h21/selection-inflation/inflation.py --data ~/autoresearch-local/data
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import (first_distinct, load_model, membership, read_axes, run_unit_scores,  # noqa: E402
                         unit_sets, units_rule, Model)

SEEDS = ("24", "25", "26")
SEED_SUFFIX = re.compile(r"-s(\d+)$")
BASELINES = {"B3-behaviour": "b3_behaviour.json", "B3-infraction": "b3_infraction.json"}
REPORTS_UNITS = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
RECORDED_FULL_POOL = {"m23": 0.1900, "m40": 0.1680, "j09": 0.1332, "B3-behaviour": 0.1330, "B3-infraction": 0.2142}


def seed_of(entry: dict) -> str:
    match = SEED_SUFFIX.search(entry["base_id"])
    return match.group(1) if match else "24"


def subset(model: Model, seeds: tuple[str, ...]) -> Model:
    return Model(model.name, [r for r in model.routes if seed_of(r) in seeds])


def score(model: Model, units: list[str], run: list[list[str]]) -> float:
    index = {r: i for i, r in enumerate(model.ids)}
    members = [model.failing_slice(g) for g in units]
    members = [m for m in members if m]
    restricted = [frozenset(r for r in axis if r in index) for axis in run]
    axes = membership(first_distinct([a for a in restricted if a]), index)
    weights = np.ones((1, len(index)))
    per_unit = run_unit_scores(axes, membership(members, index), weights)["rank_averaged"][:, 0]
    return float(per_unit.mean())


def covers_all_seeds(run: list[list[str]], seed_by_id: dict[str, str], failing: set[str]) -> bool:
    return {seed_by_id[r] for axis in run for r in axis if r in failing} == set(SEEDS)


def candidates(roots: list[Path], seed_by_id: dict[str, str], failing: set[str], by_content: bool) -> dict[str, list[list[str]]]:
    found: dict[str, list[list[str]]] = {}
    seen: set[str] = set()
    for root in roots:
        for path in sorted(root.glob("*/axes/*.json")):
            if path.name.startswith("b3_") or "robust-h21b" in path.parts:
                continue
            run = read_axes(path)[0]
            key = json.dumps(run).encode() if by_content else path.read_bytes()
            digest = hashlib.sha256(key).hexdigest()
            if digest in seen or not run or not covers_all_seeds(run, seed_by_id, failing):
                continue
            seen.add(digest)
            found[f"{path.parent.parent.name}/{path.stem}"] = run
    return found


def fold(model: Model, units: list[str], rows: dict, baselines: dict, held: str) -> dict:
    selection = tuple(s for s in SEEDS if s != held)
    inside, outside = subset(model, selection), subset(model, (held,))
    scores = {name: (score(inside, units, run), score(outside, units, run)) for name, run in rows.items()}
    winner = max(sorted(scores), key=lambda name: scores[name][0])
    shrink = {name: s_in - s_out for name, (s_in, s_out) in scores.items()}
    held_order = sorted(scores, key=lambda name: -scores[name][1])
    return {"held_out_seed": held, "candidates": len(scores), "winner": winner,
            "winner_in": scores[winner][0], "winner_out": scores[winner][1],
            "winner_rank_on_held_out": held_order.index(winner) + 1,
            "best_on_held_out": {"name": held_order[0], "score": scores[held_order[0]][1]},
            "winner_shrinkage": shrink[winner], "median_shrinkage": statistics.median(shrink.values()),
            "selection_inflation": shrink[winner] - statistics.median(shrink.values()),
            "baselines": {name: {"in": score(inside, units, run), "out": score(outside, units, run)}
                          for name, run in baselines.items()},
            "scores": {name: {"in": s_in, "out": s_out} for name, (s_in, s_out) in sorted(scores.items())}}


def check_full_pool(model: Model, units: list[str], rows: dict, baselines: dict) -> None:
    named = {"m23": rows["h21b/m23"], "m40": rows["h21b/m40"], "j09": rows["h21b/j09"], **baselines}
    for name, recorded in RECORDED_FULL_POOL.items():
        assert abs(score(model, units, named[name]) - recorded) < 5e-5, (name, score(model, units, named[name]))


def report(out: dict, name: str, model: Model, units: list[str], rows: dict, baselines: dict) -> None:
    folds = [fold(model, units, rows, baselines, held) for held in SEEDS]
    out[name] = {"folds": folds, "mean_selection_inflation": statistics.mean(f["selection_inflation"] for f in folds)}
    for f in folds:
        print(f"{name:34s} held {f['held_out_seed']}: winner {f['winner']:20s} in {f['winner_in']:.3f} "
              f"out {f['winner_out']:.3f} rank {f['winner_rank_on_held_out']}/{f['candidates']} "
              f"median shrink {f['median_shrinkage']:+.3f} inflation {f['selection_inflation']:+.3f}")
    print(f"{name:34s} mean inflation {out[name]['mean_selection_inflation']:+.3f}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    h21 = args.data / "results/h21"
    model = load_model("h21b", h21 / "h21b/manifest.json", h21 / "h21b/routes.jsonl", None)
    seed_by_id = {r["id"]: seed_of(r) for r in model.routes}
    failing = {r["id"] for r in model.routes if r["failed"]}
    primary = unit_sets(units_rule(model)["admitted"], [])["primary"]
    roots = [h21, REPO / "results/h21"]
    rows = candidates(roots, seed_by_id, failing, by_content=False)
    by_content = candidates(roots, seed_by_id, failing, by_content=True)
    baselines = {name: read_axes(h21 / "h21b/axes" / stem)[0] for name, stem in BASELINES.items()}
    check_full_pool(model, primary, rows, baselines)
    print(f"{len(rows)} candidates (byte-distinct), {len(by_content)} content-distinct: {', '.join(rows)}")
    out = {"label": "post hoc, exploratory; protocol.md committed before this ran", "units": {
        "rescore_primary": primary, "reports": REPORTS_UNITS}, "candidates": list(rows),
        "candidates_content_distinct": list(by_content)}
    report(out, "content_distinct_rescore_primary", model, primary, by_content, baselines)
    for name, units in out["units"].items():
        report(out, name, model, units, rows, baselines)
    (HERE / "inflation.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
