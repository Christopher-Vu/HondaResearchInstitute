#!/usr/bin/env python3
"""Round 2 arm data (closed loop round 2 §5.5, CONFLICTS C52), Lane T: symlink trees for train_arm.sbatch.

    python assemble.py OUT F --replay R --target NAME=SET:LIST [--target ...] --arm ARM=NAME[:W][,NAME[:W]...] [--arm A1=generic]

Every arm gets F frames of its own data, split over its targets in proportion to their weights W (default 1) (A1: garage routes, `generic`), and the same
replay: R*F frames of garage routes taken after the first F frames' worth, so replay never repeats A1's routes.
A target's routes are collect.sbatch's results/savio/closed-loop-data/T/SET/<stem>, in LIST's order (a seeded
shuffle), filtered by the trainer's own rule (closed-loop-s4/assemble.py `usable`). Budgets are met when a running
total first reaches them. OUT/<arm>/<group>/ holds route folders (each group a train.py scenario folder);
OUT/manifest.json lists every route and frame count, and any budget the data could not fill.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "closed-loop-s4"))
from assemble import LISTS, collected, take  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("frames", type=int)
    parser.add_argument("--replay", type=float, required=True, help="replay frames as a share of F (at most 1/3)")
    parser.add_argument("--target", action="append", default=[], help="NAME=SET:LIST")
    parser.add_argument("--arm", action="append", required=True, help="ARM=NAME[:W][,NAME[:W]...] or ARM=generic")
    args = parser.parse_args()
    if not 0 <= args.replay <= 1 / 3 + 1e-9:
        parser.error("replay is at most 1:3 (C52)")
    f = args.frames
    sources = {}
    for item in args.target:
        name, rest = item.split("=", 1)
        set_name, list_file = rest.split(":", 1)
        sources[name] = (set_name, Path(list_file))
    garage = collected("T", "garage", LISTS / "garage-town12.txt")
    generic, n_generic = take(garage, f)
    replay, n_replay = take(garage, int(args.replay * f))
    manifest = {"lane": "T", "F": f, "replay_share": args.replay, "arms": {}, "short": []}
    if n_replay < int(args.replay * f):
        manifest["short"].append({"group": "replay", "frames": n_replay, "budget": int(args.replay * f)})
    for spec in args.arm:
        arm, names = spec.split("=", 1)
        if names == "generic":
            groups = {"generic": generic}
            if n_generic < f:
                manifest["short"].append({"arm": arm, "group": "generic", "frames": n_generic, "budget": f})
        else:
            # NAME or NAME:WEIGHT (plan v2: A2 splits F by each group's failure count; other arms evenly)
            weights = {n.split(":")[0]: float(n.split(":")[1]) if ":" in n else 1.0 for n in names.split(",")}
            groups = {}
            for name, w in weights.items():
                budget = int(f * w / sum(weights.values()))
                set_name, list_file = sources[name]
                groups[name], n = take(collected("T", set_name, list_file), budget)
                if n < budget:
                    manifest["short"].append({"arm": arm, "group": name, "frames": n, "budget": budget})
        groups["replay"] = replay
        manifest["arms"][arm] = {}
        for group, routes in groups.items():
            (args.out / arm / group).mkdir(parents=True, exist_ok=False)
            for _, folder, _ in routes:
                (args.out / arm / group / folder.name).symlink_to(folder.resolve())
            manifest["arms"][arm][group] = {"frames": sum(r[2] for r in routes),
                                            "routes": [[r[0], r[2]] for r in routes]}
        manifest["arms"][arm]["total"] = sum(g["frames"] for g in manifest["arms"][arm].values())
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    for arm, groups in manifest["arms"].items():
        print(arm, {g: v if isinstance(v, int) else v["frames"] for g, v in groups.items()})
    print("short:", manifest["short"] or "none")


if __name__ == "__main__":
    main()
