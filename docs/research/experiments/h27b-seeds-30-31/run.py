"""H27b's readings, as fixed in protocol.md (committed first): the decision on seeds 30 + 31, then the descriptive ones.

    PYTHONPATH=src python docs/research/experiments/h27b-seeds-30-31/run.py --data results/savio/f2d-h27 --output results/h27b/results.json

Nothing is refit here: Savio's read jobs refit each pool with h27-fresh-seeds/axes.sh. Each pool is rescored and must
match its own read-*.json, then gets seed-pairs' pair bootstrap. Fixed groups score the five-seed axes on a seed subset.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
_spec = importlib.util.spec_from_file_location("h27_seed_pairs", REPO / "results/h21/h27-seed-pairs/run.py")
seed_pairs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed_pairs)
primary_units = seed_pairs.floor_ratio_ci.primary_units

HIGH, LOW = 1.7, 1.2
MIN_ROUTES, MIN_UNITS = 300, 2
ROUTES_PER_SEED = 200
WORKERS = 4
SENTENCES = {
    "untested": "H27b is untested: the pool is too small to read.",
    "high": "A second fresh two-seed pool without seed 29 keeps m23's level, so the high fresh reading does not need "
            "seed 29.",
    "low": "A second fresh two-seed pool without seed 29 is near random groups, so m23's high fresh reading rests on "
           "seed 29.",
    "no_conclusion": "The second fresh two-seed pool falls between the bars, so H27b does not say whether seed 29 was "
                     "high or seeds 27 and 28 were low.",
}


@dataclass(frozen=True)
class Cell:
    """One scored pool. `seeds` cuts `res` to those seeds; `read` is the job output a refit pool must reproduce."""
    name: str
    seeds: tuple[int, ...]
    res: Path
    axes: Path
    read: Path | None


def cells(data: Path) -> list[Cell]:
    locked = REPO / "results/h27"

    def refit(tag: str, *seeds: int) -> Cell:
        return Cell(tag, seeds, data / f"res-{tag}", data / f"axes-{tag}", data / f"read-{tag}.json")

    five = refit("s27-31all", 27, 28, 29, 30, 31)
    return [refit("s30-31", 30, 31), Cell("s27-28", (27, 28), data / "res", locked / "axes", locked / "read.json"),
            refit("s27-28-30-31", 27, 28, 30, 31), five, refit("s27-31a40", 27, 31), refit("s28-30a5k", 28, 30),
            Cell("fixed s27-28", (27, 28), five.res, five.axes, None),
            Cell("fixed s30-31", (30, 31), five.res, five.axes, None)]


def decide(routes: int, units: int, ratio: float) -> str:
    if routes < MIN_ROUTES or units < MIN_UNITS:
        return "untested"
    if ratio >= HIGH:
        return "high"
    return "low" if ratio <= LOW else "no_conclusion"


def scored_routes(cell: Cell) -> list[dict]:
    model = seed_pairs.load_model(cell.name, cell.res / "manifest.json", cell.res / "routes.jsonl", None)
    return [r for r in model.routes if seed_pairs.seed_of(r) in cell.seeds]


def undriven(cell: Cell) -> list[int]:
    return sorted(set(cell.seeds) - {seed_pairs.seed_of(r) for r in scored_routes(cell)})


def load(cell: Cell):
    if missing := undriven(cell):
        raise ValueError(f"{cell.name}: no scored route for seeds {missing}")
    return seed_pairs.Model(cell.name, scored_routes(cell))


def read_misses(cell: Cell, scored: dict) -> list[str]:
    read = json.loads(cell.read.read_text())
    misses = [f"{key}: {scored[key]} vs {read[key]}" for key in ("routes", "failing", "primary_units")
              if scored[key] != read[key]]
    pairs = [("floor", scored["floor"]["point"], read["floor"]["best_size_mean"])]
    pairs += [(row, scored["ratios"][row]["point"], read["ratios"][row]) for row in seed_pairs.ROWS]
    return misses + [f"{name}: {a} vs {b}" for name, a, b in pairs if abs(a - b) > seed_pairs.TOLERANCE]


def job_read(cell: Cell) -> dict[str, dict]:
    """Every row as `read.py` printed it, with its interval minus B3-behaviour; the bootstrap covers only four rows."""
    read = json.loads(cell.read.read_text())
    return {row: {"ratio": read["ratios"][row], "rank_averaged": scores["rank_averaged"],
                  "minus_B3_behaviour": scores.get("minus_B3_behaviour")}
            for row, scores in read["scores"]["rows"].items()}


def score(cell: Cell) -> dict:
    model = load(cell)
    out = {"seeds": cell.seeds, "groups": "refit on this pool" if cell.read else "fixed, fit on all five seeds"}
    for unit_set, units in (("primary", primary_units(model)), ("U4", seed_pairs.U4)):
        out[unit_set] = seed_pairs.summarise(model, units, *seed_pairs.bootstrap(model, cell.axes, units))
    if cell.read and (misses := read_misses(cell, out["primary"])):
        raise ValueError(f"gate failed, {cell.name}: {misses}")
    if cell.read:
        out["job_read"] = job_read(cell)
    return out


def per_seed(cell: Cell) -> dict[int, dict]:
    routes = load(cell).routes
    scored = Counter(seed_pairs.seed_of(r) for r in routes)
    failing = Counter(seed_pairs.seed_of(r) for r in routes if r["failed"])
    return {s: {"scored": scored[s], "lost": ROUTES_PER_SEED - scored[s], "failing": failing[s],
                "failure_rate": failing[s] / scored[s]} for s in cell.seeds}


def write(path: Path, result: str, **fields) -> None:
    out = {"protocol": "docs/research/experiments/h27b-seeds-30-31/protocol.md", "result": result,
           "sentence": SENTENCES[result], **fields}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    planned = cells(args.data)
    if missing := undriven(planned[0]):
        write(args.output, "untested", undriven_seeds=missing)
        print(f"untested: seeds {missing} have no scored route. {SENTENCES['untested']}")
        return
    with ProcessPoolExecutor(WORKERS) as pool:
        scored = dict(zip([c.name for c in planned], pool.map(score, planned)))
    decision_pool = scored["s30-31"]["primary"]
    ratio = decision_pool["ratios"]["m23"]["point"]
    result = decide(decision_pool["routes"], len(decision_pool["primary_units"]), ratio)
    write(args.output, result, m23_ratio=ratio, per_seed=per_seed(next(c for c in planned if c.name == "s27-31all")),
          pools=scored)
    print(f"{result}: m23 {ratio:.2f}. {SENTENCES[result]}")
    for name, cell in scored.items():
        for unit_set in ("primary", "U4"):
            print(f"{name:14s} {unit_set:8s}", {row: round(c["point"], 2) for row, c in cell[unit_set]["ratios"].items()})


if __name__ == "__main__":
    main()
