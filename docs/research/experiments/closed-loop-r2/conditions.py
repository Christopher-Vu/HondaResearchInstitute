#!/usr/bin/env python3
"""Failure-conditioned parameters (closed loop round 2 §5.2): the state the base model was in when its member
failures happened, per target mode, for the caption arm's spec writer.

    PYTHONPATH=src python conditions.py TARGETS.json OUT.json --pool MAPPING.json SHARDS [--pool MAPPING SHARDS ...]

TARGETS.json is closed-loop-s1/targets.py's output (modes with `members`, the salted caption ids). Each --pool pairs a
caption mapping (tfpp_frames.py: salted id -> route id) with the export_activations.py shards it came from. For every
member failure, at its failure step (harness.failure_time) and 2 s before it (the onset): ego speed, the nearest
object of each logged kind (pedestrian, obstacle, lead vehicle, two-wheeler, animal) and its distance, the lead's
relative speed, the occlusion flag, and the route's infraction kinds. Per mode: the 10th, 50th and 90th percentile
of each number and the counts of the categorical ones. Base-model outcomes only. The hazard arm gets none of this
(it has no failures to condition on), as the brief says.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from harness.failure_time import failure_step

HZ = 20
ONSET_S = 2.0
KINDS = ("pedestrian_distance", "obstacle_distance", "lead_distance", "two_wheeler_distance", "animal_distance")


def at(arrays: dict, name: str, step: int) -> float | None:
    values = arrays.get(name)
    if values is None:
        return None
    steps = arrays["step"]
    window = (steps <= step) & (steps > step - HZ)  # the last logged second up to the step
    picked = values[window]
    picked = picked[np.isfinite(picked)]
    return float(picked[-1]) if picked.size else None


def state(meta: dict, arrays: dict) -> dict | None:
    end = failure_step(meta, arrays)
    if end is None:
        end = int(arrays["step"][-1])
    onset = end - int(ONSET_S * HZ)
    row = {"infractions": sorted((meta.get("infractions") or {}).keys())}
    for label, step in (("failure", end), ("onset", onset)):
        row[f"speed_{label}"] = at(arrays, "ego_speed", step)
        near = {k: at(arrays, k, step) for k in KINDS}
        near = {k: v for k, v in near.items() if v is not None}
        if near:
            kind = min(near, key=near.get)
            row[f"nearest_{label}"] = kind.removesuffix("_distance")
            row[f"nearest_distance_{label}"] = near[kind]
    row["lead_relative_speed_onset"] = at(arrays, "lead_relative_speed", onset)
    occluded = arrays.get("occluded")
    if occluded is not None:
        steps = arrays["step"]
        recent = occluded[(steps <= end) & (steps > onset)]
        recent = recent[np.isfinite(recent)]
        row["occluded_share"] = float(recent.mean()) if recent.size else None
    return row


def summary(rows: list[dict]) -> dict:
    out = {"failures": len(rows)}
    numbers = sorted({k for r in rows for k, v in r.items() if isinstance(v, float)})
    for key in numbers:
        values = np.array([r[key] for r in rows if isinstance(r.get(key), float)])
        if values.size:
            out[key] = {"n": int(values.size), **{f"p{q}": round(float(np.percentile(values, q)), 2)
                                                  for q in (10, 50, 90)}}
    for key in ("nearest_onset", "nearest_failure"):
        out[key] = dict(Counter(r[key] for r in rows if key in r).most_common())
    out["infractions"] = dict(Counter(i for r in rows for i in r["infractions"]).most_common())
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("targets", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pool", nargs=2, action="append", type=Path, required=True, metavar=("MAPPING", "SHARDS"))
    args = parser.parse_args()
    where = {}
    for mapping, shards in args.pool:
        for opaque, entry in json.loads(mapping.read_text())["mapping"].items():
            where[opaque] = shards / f"{entry['route']}"
    report, unmatched = {}, []
    for mode in json.loads(args.targets.read_text())["modes"]:
        rows = []
        for member in mode["members"]:
            base = where.get(member)
            if base is None or not base.with_suffix(".json").is_file():
                unmatched.append(member)
                continue
            meta = json.loads(base.with_suffix(".json").read_text())
            with np.load(base.with_suffix(".npz")) as archive:
                arrays = {k: archive[k] for k in archive.files if archive[k].ndim == 1}
            rows.append(state(meta, arrays))
        report[str(mode.get("rank", mode.get("name")))] = summary(rows)
    args.output.write_text(json.dumps({"modes": report, "unmatched": unmatched}, indent=1) + "\n")
    print(f"{len(report)} modes, {len(unmatched)} members without a shard")


if __name__ == "__main__":
    main()
