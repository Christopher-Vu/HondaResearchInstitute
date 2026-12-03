#!/usr/bin/env python3
"""Closed-loop S4/S5 arm data (chris-plans EXECUTION-PLAN S4, docs/prereg-closed-loop.md §2): symlink trees, one per
arm, from collect.sbatch's routes. Run from the hri-tfpp checkout.

    python assemble.py LANE F OUT       # LANE T or P, F frames per arm (before replay)

Routes are taken whole, in their list's order (a seeded shuffle), skipping any the trainer itself would drop: TF++'s
loader rule (status not Failed/crashed, and score 100 or only min-speed infractions), applied to both lanes. A
budget is met when its running frame total first reaches it, so totals overshoot by less than one route.
  - generic: garage routes (results/closed-loop/lists/garage-town12.txt) up to 0.8 F, shared by A1-A3; A1 adds the
    next garage routes up to F.
  - targeted: per target, its variants (lists/targeted-LANE.txt) up to 0.2 F / 3. A2 takes the caption targets, A3
    the hazard targets.
  - replay, the same for every arm, F frames: Lane T, the garage routes after A1's; Lane P, released PlanT 2.0
    dataset routes outside Town13 in a Random(401) order.
OUT/<arm>/ holds groups of route folders (Lane T: OUT/<arm>/<group>/, each a train.py --root_dir; Lane P: a PlanT
dataset root, OUT/<arm>/data/<group>/ plus slurm/run_files/logs/). OUT/manifest.json lists every route and frame
count per arm and group, and any budget the collected data could not fill.
"""
from __future__ import annotations

import gzip
import json
import random
import sys
from pathlib import Path

DATA = Path("results/savio/closed-loop-data")
LISTS = Path("results/closed-loop/lists")
RELEASED = Path(".runtime/plant2-data/PlanT_2_dataset")
TARGETS = {"T": ["tfpp-caption-mode01", "tfpp-caption-mode02", "tfpp-caption-mode03"],
           "P": ["plant-caption-mode01", "plant-caption-mode02", "plant-caption-mode03"]}
HAZARD = ["hazard-hazard01", "hazard-hazard04", "hazard-hazard07"]


def usable(folder: Path) -> bool:
    path = folder / "results.json.gz"
    if not path.is_file() or folder.name.startswith("FAILED_"):
        return False
    r = json.load(gzip.open(path, "rt"))
    if r["status"] in ("Failed", "Failed - Agent couldn't be set up", "Failed - Simulation crashed",
                       "Failed - Agent crashed"):
        return False
    return r["scores"]["score_composed"] >= 100.0 or r["num_infractions"] == len(
        r["infractions"]["min_speed_infractions"])


def frames(folder: Path, lane: str) -> int:
    return len(list((folder / ("measurements" if lane == "T" else "boxes")).iterdir()))


def collected(lane: str, kind: str, list_file: Path, prefix: str | None = None):
    """Usable collected route folders in list order: (stem, folder, frames)."""
    for line in list_file.read_text().split():
        stem = Path(line).stem
        if prefix and stem.rsplit("_v", 1)[0] != prefix:
            continue
        folders = sorted((DATA / lane / kind / stem / "data").glob("Town*"))
        if len(folders) == 1 and usable(folders[0]):
            yield stem, folders[0], frames(folders[0], lane)


def take(source, budget: int) -> tuple[list, int]:
    chosen, total = [], 0  # stops before drawing past the budget, so a shared source loses no route
    while total < budget and (item := next(source, None)) is not None:
        chosen.append(item)
        total += item[2]
    return chosen, total


def main() -> None:
    lane, f, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
    garage = collected(lane, "garage", LISTS / "garage-town12.txt")
    generic, n_generic = take(garage, int(0.8 * f))
    extra, n_extra = take(garage, f - n_generic)
    per_target = int(0.2 * f / 3)
    targeted = {t: take(collected(lane, "targeted", LISTS / f"targeted-{lane}.txt", t), per_target)
                for t in TARGETS[lane] + HAZARD}
    if lane == "T":
        replay, n_replay = take(garage, f)
    else:
        routes = sorted(d for d in (RELEASED / "data").glob("*/Town*") if not d.name.startswith("Town13"))
        random.Random(401).shuffle(routes)
        replay, n_replay = take(((d.name, d, frames(d, lane)) for d in routes if usable(d)), f)
    arms = {"A1": {"generic": generic + extra},
            "A2": {"generic": generic, **{t: targeted[t][0] for t in TARGETS[lane]}},
            "A3": {"generic": generic, **{t: targeted[t][0] for t in HAZARD}}}
    manifest = {"lane": lane, "F": f, "per_target_budget": per_target, "arms": {}, "short": []}
    budgets = {"generic": int(0.8 * f), **{t: per_target for t in targeted}}
    for name, n in [("generic", n_generic), *[(t, targeted[t][1]) for t in targeted]]:
        if n < budgets[name]:
            manifest["short"].append({"group": name, "frames": n, "budget": budgets[name]})
    if n_generic + n_extra < f:
        manifest["short"].append({"group": "A1 generic", "frames": n_generic + n_extra, "budget": f})
    if n_replay < f:
        manifest["short"].append({"group": "replay", "frames": n_replay, "budget": f})
    for arm, groups in arms.items():
        groups["replay"] = replay
        root = out / arm / ("data" if lane == "P" else "")
        logs = out / arm / "slurm/run_files/logs"
        manifest["arms"][arm] = {}
        for group, routes in groups.items():
            (root / group).mkdir(parents=True, exist_ok=False)
            for stem, folder, n in routes:
                (root / group / folder.name).symlink_to(folder.resolve())
                if lane == "P" and group != "replay":  # collect.sbatch's copy of the route's collection log
                    logs.mkdir(parents=True, exist_ok=True)
                    for log in (folder.parent.parent / "logs").glob("*.log"):
                        (logs / log.name).symlink_to(log.resolve())
            manifest["arms"][arm][group] = {"frames": sum(r[2] for r in routes), "routes": [[r[0], r[2]] for r in routes]}
        if lane == "P":  # the loader's crash check for released routes reads their own collection logs
            logs.mkdir(parents=True, exist_ok=True)
            for log in (RELEASED / "slurm/run_files/logs").glob("*.log"):
                if not (logs / log.name).exists():
                    (logs / log.name).symlink_to(log.resolve())
        manifest["arms"][arm]["total"] = sum(g["frames"] for g in manifest["arms"][arm].values())
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    for arm, groups in manifest["arms"].items():
        print(arm, {g: v if isinstance(v, int) else v["frames"] for g, v in groups.items()})
    print("short:", manifest["short"] or "none")


if __name__ == "__main__":
    main()
