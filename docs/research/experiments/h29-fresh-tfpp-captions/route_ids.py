"""H29's 200 route ids for one traffic seed (113 to 118).

    ROUTE_IDS="$(.runtime/policy-venv/bin/python docs/research/experiments/h29-fresh-tfpp-captions/route_ids.py 113)"

Prints both routes of all 100 Fail2Drive pairs in route_run.py's fixed shuffled order, so a route's role does not line up
with its array task. export.sh and read.py take the completeness floor and the 27 pairs from here.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "adapters/simlingo"))
from route_run import run_order  # noqa: E402

MANIFEST = REPO / "configs/rollout/f2d-h29.manifest.json"
TARGETED = REPO / "results/closed-loop/eval/targeted-T.txt"
FLOOR = 0.8  # H27b's worst seed kept 47 of the 27 pairs' 54 routes, so ordinary losses pass and an unfinished array does not


def targeted_pairs() -> set[str]:
    """The 27 pairs that closed loop round 2 left out, because TF++ failed there inside the caption row's top groups.
    targeted-T.txt names each pair's generalisation file: Generalization_<type>_<1000 + n>.xml is pair f2d-<n>."""
    return {f"f2d-{int(Path(line).stem.rsplit('_', 1)[1]) - 1000}" for line in TARGETED.read_text().split()}


def route_ids(seed: int) -> list[str]:
    return run_order([entry["id"] for entry in json.loads(MANIFEST.read_text()) if entry["seed"] == seed])


def below_floor(manifest: list[dict], scored: set[str]) -> dict[str, str]:
    """The parts of the pool with too few scored routes to read, for example {"seed 114, the 27 pairs": "0 of 54"}."""
    targeted, parts = targeted_pairs(), defaultdict(list)
    for entry in manifest:
        part = "the 27 pairs" if entry["pair"] in targeted else "the 73 pairs"
        parts[f"seed {entry['seed']}, {part}"].append(entry["id"] in scored)
    return {name: f"{sum(found)} of {len(found)}" for name, found in parts.items() if sum(found) < FLOOR * len(found)}


if __name__ == "__main__":
    ids = route_ids(int(sys.argv[1]))
    if not ids:
        sys.exit(f"{MANIFEST} has no seed {sys.argv[1]}")
    print(" ".join(ids))
