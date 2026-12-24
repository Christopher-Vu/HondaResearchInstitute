"""The 27 Fail2Drive pairs that closed loop round 2 left out, as route ids for one traffic seed (107 to 112).

    ROUTE_IDS="$(.runtime/policy-venv/bin/python docs/research/experiments/h29-fresh-tfpp-captions/route_ids.py 107)"

Prints 54 ids (27 generalisation routes and their base twins) in route_run.py's fixed shuffled order, so a route's role
does not line up with its array task. export.sh and read.py take the completeness floor from here.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "adapters/simlingo"))
from route_run import run_order  # noqa: E402

MANIFEST = REPO / "configs/rollout/f2d-r2.manifest.json"
TARGETED = REPO / "results/closed-loop/eval/targeted-T.txt"
FLOOR = 0.8  # H27b's worst seed kept 47 of these 54 routes, so ordinary losses pass and an unfinished array does not


def missing_pairs() -> set[str]:
    """targeted-T.txt names each pair's generalisation file: Generalization_<type>_<1000 + n>.xml is pair f2d-<n>."""
    return {f"f2d-{int(Path(line).stem.rsplit('_', 1)[1]) - 1000}" for line in TARGETED.read_text().split()}


def route_ids(seed: int) -> list[str]:
    missing = missing_pairs()
    return run_order([e["id"] for e in json.loads(MANIFEST.read_text()) if e["seed"] == seed and e["pair"] in missing])


def below_floor(manifest: list[dict], scored: set[str]) -> dict[str, str]:
    """The parts of the pool with too few scored routes to read, for example {"seed 108, the 27 pairs": "0 of 54"}."""
    missing, parts = missing_pairs(), defaultdict(list)
    for entry in manifest:
        part = "the 27 pairs" if entry["pair"] in missing else "the 73 pairs"
        parts[f"seed {entry['seed']}, {part}"].append(entry["id"] in scored)
    return {name: f"{sum(found)} of {len(found)}" for name, found in parts.items() if sum(found) < FLOOR * len(found)}


if __name__ == "__main__":
    ids = route_ids(int(sys.argv[1]))
    if not ids:
        sys.exit(f"{MANIFEST} has no seed {sys.argv[1]}")
    print(" ".join(ids))
