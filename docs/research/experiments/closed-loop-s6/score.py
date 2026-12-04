#!/usr/bin/env python3
"""Closed-loop S6/S7 scoring (docs/prereg-closed-loop.md §6-§7). Fail2Drive is read once per lane, after its freeze.

    PYTHONPATH=adapters/simlingo python score.py lane LANE OUT.json --routes results/closed-loop/eval/targeted-LANE.txt \
        --arm A0=DIR --arm A2=DIR --arm A3=DIR [--arm A1=DIR] [--arm A2s2=DIR ...] [--b2d A0=DIR --b2d A2=DIR]
    python score.py holm OUT-P.json OUT-T.json      # the cross-lane H1/H2 decisions

DIR holds `s<seed>/<route stem>/` folders, as plant_f2d.sbatch (OUT_ROOT) and collect.sbatch (OUT_ROOT/SET with
SET=s<seed>) write them. A rollout's label is the harness's (`sweep_local.route_outcome`): success None is a lost
rollout, and its (route, seed) pair is dropped from every arm of the comparisons it is in.

Comparisons are paired on (route, seed). The statistic is the failure-rate reduction in points, baseline minus arm,
averaged over pairs; the bootstrap resamples routes with all their seeds (10,000 draws, seed 20261204). The one-sided
p is the share of bootstrap means at or below zero, (k + 1) / (draws + 1).
  - H1: A2 vs A0. H2: A2 vs A3, tested only if H1 passes. A1 and any seed-2 arm vs A0 are descriptive.
  - H4: driving score A2 - A0 on the Bench2Drive subset; non-inferior if the bootstrap 5th percentile is >= -2.
  - holm: Holm over the lanes' H1 p at alpha 0.05; a lane's H2 is tested at the level its H1 was tested at.
OUT.json is created once and never overwritten.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ALPHA = 0.05
DRAWS = 10_000
SEED = 20261204
MARGIN = 2.0


def outcomes(root: Path, stems: set[str] | None) -> dict[tuple[str, str], dict]:
    from sweep_local import route_outcome
    found = {}
    for seed_dir in sorted(root.glob("s*")):
        for run in sorted(p for p in seed_dir.iterdir() if p.is_dir()):
            if stems is None or run.name in stems:
                found[(run.name, seed_dir.name)] = route_outcome(run)
    return found


def paired(base: dict, arm: dict, value) -> tuple[list[str], np.ndarray, np.ndarray, int]:
    """Routes, baseline and arm values on the pairs valid in both, and the number of pairs dropped."""
    keys = sorted(set(base) | set(arm))
    kept = [k for k in keys if k in base and k in arm and value(base[k]) is not None and value(arm[k]) is not None]
    return ([k[0] for k in kept], np.array([value(base[k]) for k in kept], float),
            np.array([value(arm[k]) for k in kept], float), len(keys) - len(kept))


def cluster_bootstrap(routes: list[str], differences: np.ndarray, draws: int = DRAWS, seed: int = SEED) -> np.ndarray:
    """Means of the pair differences over route resamples (each route keeps all its seeds)."""
    names = sorted(set(routes))
    index = {name: i for i, name in enumerate(names)}
    sums = np.zeros(len(names))
    counts = np.zeros(len(names))
    np.add.at(sums, [index[r] for r in routes], differences)
    np.add.at(counts, [index[r] for r in routes], 1)
    weights = np.random.default_rng(seed).multinomial(len(names), np.full(len(names), 1 / len(names)), size=draws)
    return (weights @ sums) / (weights @ counts)


def compare(base: dict, arm: dict, value, scale: float = 1.0) -> dict:
    routes, b, a, dropped = paired(base, arm, value)
    if not routes:
        return {"pairs": 0, "dropped_pairs": dropped}
    differences = (b - a) * scale
    boot = cluster_bootstrap(routes, differences)
    return {"pairs": len(routes), "routes": len(set(routes)), "dropped_pairs": dropped,
            "estimate": float(differences.mean()), "ci95": [float(x) for x in np.percentile(boot, [2.5, 97.5])],
            "lower95_one_sided": float(np.percentile(boot, 5)),
            "p_one_sided": float((np.sum(boot <= 0) + 1) / (DRAWS + 1))}


def failed(outcome: dict) -> float | None:
    return None if outcome.get("success") is None else float(not outcome["success"])


def driving_score(outcome: dict) -> float | None:
    return None if outcome.get("success") is None else float(outcome["score_composed"])


def describe(runs: dict) -> dict:
    valid = [o for o in runs.values() if o.get("success") is not None]
    infractions = Counter()
    for o in valid:
        infractions.update(o.get("infractions", {}))
    return {"rollouts": len(runs), "valid": len(valid), "failures": sum(not o["success"] for o in valid),
            "failure_rate": sum(not o["success"] for o in valid) / len(valid) if valid else None,
            "lost": sorted(f"{r}_{s}" for (r, s), o in runs.items() if o.get("success") is None),
            "infractions": dict(sorted(infractions.items()))}


def lane(args: argparse.Namespace) -> dict:
    stems = {Path(line).stem for line in args.routes.read_text().split()}
    arms = {name: outcomes(Path(d), stems) for name, d in (a.split("=", 1) for a in args.arm)}
    for name, runs in arms.items():
        missing = stems - {r for r, _ in runs}
        if missing:
            print(f"warning: {name} has no rollout for {len(missing)} targeted routes", file=sys.stderr)
    report = {"lane": args.lane, "targeted_routes": len(stems), "arms": {n: describe(r) for n, r in arms.items()},
              "draws": DRAWS, "bootstrap_seed": SEED, "alpha": ALPHA}
    h1 = compare(arms["A0"], arms["A2"], failed, 100.0)
    h2 = compare(arms["A3"], arms["A2"], failed, 100.0)
    report["H1"] = {**h1, "claim": "A2 fails less than A0 (points, A0 - A2)"}
    report["H2"] = {**h2, "claim": "A2 fails less than A3 (points, A3 - A2)", "tested_only_if": "H1 passes"}
    report["descriptive"] = {f"{name}_vs_A0": compare(arms["A0"], arms[name], failed, 100.0)
                             for name in arms if name not in ("A0", "A2")}
    if args.b2d:
        b2d = {name: outcomes(Path(d), None) for name, d in (a.split("=", 1) for a in args.b2d)}
        # H4's statistic is A2 - A0, so the baseline is A2 and the "arm" A0 in compare's baseline-minus-arm.
        h4 = compare(b2d["A2"], b2d["A0"], driving_score)
        h4.pop("p_one_sided", None)
        report["H4"] = {**h4, "claim": "driving score A2 - A0 on the Bench2Drive subset", "margin": -MARGIN,
                        "non_inferior": h4.get("lower95_one_sided", -np.inf) >= -MARGIN,
                        "arms": {n: describe(r) for n, r in b2d.items()}}
    return report


def holm(reports: list[dict]) -> dict:
    """Holm over the lanes' H1; each lane's H2 at the level its H1 was tested at (fixed sequence within a lane)."""
    order = sorted(reports, key=lambda r: r["H1"].get("p_one_sided", 1.0))
    decisions, still = {}, True
    for position, report in enumerate(order):
        level = ALPHA / (len(order) - position)
        h1 = still and report["H1"].get("p_one_sided", 1.0) <= level
        still = still and h1
        h2 = h1 and report["H2"].get("p_one_sided", 1.0) <= level
        decisions[report["lane"]] = {"H1_level": level, "H1_passes": h1, "H1_p": report["H1"].get("p_one_sided"),
                                     "H2_tested": h1, "H2_passes": h2, "H2_p": report["H2"].get("p_one_sided")}
    return decisions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("lane")
    one.add_argument("lane", choices=["T", "P"])
    one.add_argument("out", type=Path)
    one.add_argument("--routes", type=Path, required=True)
    one.add_argument("--arm", action="append", required=True, help="NAME=DIR; A0, A2 and A3 are required")
    one.add_argument("--b2d", action="append", help="NAME=DIR for the Bench2Drive subset; A0 and A2")
    both = sub.add_parser("holm")
    both.add_argument("reports", type=Path, nargs="+")
    args = parser.parse_args()
    if args.command == "holm":
        print(json.dumps(holm([json.loads(p.read_text()) for p in args.reports]), indent=1))
        return
    if not {"A0", "A2", "A3"} <= {a.split("=", 1)[0] for a in args.arm}:
        parser.error("--arm needs A0, A2 and A3")
    report = lane(args)
    with args.out.open("x") as handle:  # read once: never overwrite a scored lane
        json.dump(report, handle, indent=1)
    print(json.dumps({k: report[k] for k in ("H1", "H2", "H4") if k in report}, indent=1))


if __name__ == "__main__":
    main()
