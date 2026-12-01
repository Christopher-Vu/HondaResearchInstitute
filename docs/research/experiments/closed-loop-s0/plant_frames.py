#!/usr/bin/env python3
"""The caption row's frames for PlanT 2.0's Fail2Drive discovery pool (chris-plans EXECUTION-PLAN S1, Lane P).

    PYTHONPATH=src:adapters/simlingo python docs/research/experiments/closed-loop-s0/plant_frames.py POOL... \
        --salt-file SALT --frames-out DIR --mapping MAPPING.json

POOL is a plant_f2d.sbatch output folder `results/savio/closed-loop-plant-f2d/s<seed>/`. A rollout's id is
`<route stem>_s<seed>`. A rollout fails as the harness says (`sweep_local.route_outcome`: a valid driving outcome
with a penalised infraction); its failure step is `harness/failure_time.failure_step` on the capture agent's
records (collision steps, ego x/y against the located infractions). The rollout takes the last 4 saved frames at or
before that step (one a second, already 640 px wide), or its last 4 when the failure has no step. Folders are named
by a salted hash of the id, as tfpp_frames.py and uniad_frames.py do, so the captioner never sees a route name; the
mapping lives outside the frames tree.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np

from export_activations import first_collision_step, infraction_locations
from harness.failure_time import failure_step
from sweep_local import route_outcome

FRAMES = 4


def arrays_of(controls: Path) -> dict[str, np.ndarray]:
    rows = [json.loads(line) for line in controls.read_text().splitlines() if line.strip()]
    return {"step": np.array([r["step"] for r in rows], dtype=np.int64),
            "ego_x": np.array([np.nan if r["x"] is None else r["x"] for r in rows], dtype=np.float64),
            "ego_y": np.array([np.nan if r["y"] is None else r["y"] for r in rows], dtype=np.float64),
            "ego_speed": np.array([r["speed_metres_per_second"] for r in rows], dtype=np.float64)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pools", type=Path, nargs="+")
    parser.add_argument("--salt-file", type=Path, required=True)
    parser.add_argument("--frames-out", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    args = parser.parse_args()
    if args.mapping.resolve().is_relative_to(args.frames_out.resolve()):
        parser.error("the mapping must live outside the frames tree that agents read")
    salt = args.salt_file.read_text().strip()
    mapping, missing, counts = {}, [], {"rollouts": 0, "valid": 0, "failing": 0}
    for pool in args.pools:
        seed = pool.name.removeprefix("s")
        for run in sorted(p for p in pool.iterdir() if p.is_dir()):
            counts["rollouts"] += 1
            outcome = route_outcome(run)
            if outcome.get("success") is None:
                continue
            counts["valid"] += 1
            if outcome["success"]:
                continue
            counts["failing"] += 1
            rollout = f"{run.name}_s{seed}"
            arrays = arrays_of(run / "controls.jsonl")
            collisions = json.loads((run / "collisions.json").read_text()) if (run / "collisions.json").is_file() else []
            meta = {"success": False, "infractions": outcome.get("infractions", {}),
                    "first_collision_step": first_collision_step(collisions),
                    "infraction_locations": infraction_locations(run)}
            end = failure_step(meta, arrays)
            last = end if end is not None else int(arrays["step"][-1]) if len(arrays["step"]) else -1
            saved = sorted((int(p.stem), p) for p in (run / "frames").glob("*.png") if int(p.stem) <= last)
            chosen = [p for _, p in saved[-FRAMES:]]
            if not chosen:
                missing.append(rollout)
                continue
            opaque = hashlib.sha256((salt + rollout).encode()).hexdigest()[:12]
            out = args.frames_out / opaque
            out.mkdir(parents=True, exist_ok=True)
            for index, path in enumerate(chosen):
                shutil.copyfile(path, out / f"f{index}.png")
            mapping[opaque] = {"route": rollout, "frames": len(chosen), "steps": [int(p.stem) for p in chosen],
                               "failure_step": end}
    args.mapping.parent.mkdir(parents=True, exist_ok=True)
    args.mapping.write_text(json.dumps({"mapping": mapping, "missing_frames": missing, "counts": counts}, indent=1,
                                       sort_keys=True) + "\n")
    print(f"{counts}; {len(mapping)} failing rollouts exported, {len(missing)} without frames")


if __name__ == "__main__":
    main()
