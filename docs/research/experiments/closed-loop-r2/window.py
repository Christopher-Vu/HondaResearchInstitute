#!/usr/bin/env python3
"""Window versions of Fail2Drive routes (round-1 prereg §6 "Window evaluation"; round-2 brief §4c): the same route
with its start moved to the last point at least LEAD metres before the scenario trigger, along the road the
leaderboard plans. Fail2Drive routes hold only a start and an end; the planner (CARLA's GlobalRoutePlanner, 1 m
resolution) runs offline on the town's OpenDRIVE file, so no server is needed. A route whose trigger is under LEAD
metres from its start is copied unchanged. Writes one file per input, same name, into OUT, plus window.json
(route length, trigger distance and metres cut, per route). A scenario-free base route
(31 of the 100) takes its trigger from its generalisation twin, the same road.

    PYTHONPATH=<carla PythonAPI/carla> python window.py OUT XODR ROUTE.xml... [--lead 150]
"""
import argparse
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import carla
from agents.navigation.global_route_planner import GlobalRoutePlanner


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("xodr", type=Path)
    parser.add_argument("routes", type=Path, nargs="+")
    parser.add_argument("--lead", type=float, default=150.0)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    planner = GlobalRoutePlanner(carla.Map(args.xodr.stem, args.xodr.read_text()), 1.0)
    report = {}
    for path in args.routes:
        tree = ET.parse(path)
        route = tree.getroot().find("route")
        points = list(route.find("waypoints"))
        loc = [carla.Location(float(p.get("x")), float(p.get("y")), float(p.get("z"))) for p in points]
        trace = [w.transform.location for w, _ in
                 sum((planner.trace_route(a, b) for a, b in zip(loc, loc[1:])), [])]
        along = [0.0]
        for a, b in zip(trace, trace[1:]):
            along.append(along[-1] + a.distance(b))
        t = route.find(".//scenario/trigger_point")
        if t is None:  # a scenario-free base route: its generalisation twin (same road) gives the trigger
            name, number = path.stem.removeprefix("Base_").rsplit("_", 1)
            twin = path.with_name(f"Generalization_{name}_{int(number) + 1000:04d}.xml")
            t = ET.parse(twin).getroot().find("route").find(".//scenario/trigger_point")
        trigger = carla.Location(float(t.get("x")), float(t.get("y")), float(t.get("z")))
        at = along[min(range(len(trace)), key=lambda i: trace[i].distance(trigger))]
        start = max((i for i in range(len(trace)) if along[i] <= at - args.lead), default=None)
        if start is not None and along[start] > 0:
            p = points[0]
            new = trace[start]
            p.set("x", f"{new.x:.1f}"), p.set("y", f"{new.y:.1f}"), p.set("z", f"{new.z:.1f}")
        tree.write(args.out / path.name)
        report[path.stem] = {"route_m": round(along[-1], 1), "trigger_m": round(at, 1),
                             "cut_m": round(along[start], 1) if start is not None else 0.0}
    (args.out / "window.json").write_text(json.dumps(report, indent=1) + "\n")
    cut = [r for r in report.values() if r["cut_m"] > 0]
    print(f"{len(report)} routes, {len(cut)} cut, median cut "
          f"{sorted(r['cut_m'] for r in cut)[len(cut) // 2] if cut else 0} m")


if __name__ == "__main__":
    main()
