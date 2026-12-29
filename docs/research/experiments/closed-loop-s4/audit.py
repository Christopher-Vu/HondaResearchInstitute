#!/usr/bin/env python3
"""Fail2Drive rule audit for one lane's arm data (chris-plans EXECUTION-PLAN §8, docs/prereg-closed-loop.md §4).
Run from the hri-tfpp checkout on Savio, before the lane's fine-tunes; the output is committed with them.

    python audit.py LANE ARM_DIR OUT.json [ROUTE_LIST ...]   # ARM_DIR is assemble.py's OUT (holds manifest.json)

ROUTE_LIST: more route lists (one XML path per line) whose stems the arms may use, beside the garage and targeted
lists (round 2: closed-loop-r2's route list).

Fails (exit 1) if any route in any arm:
  - is a Fail2Drive route file: under .runtime/fail2drive-src, or byte-identical to any XML in it;
  - is in Town13 (route XML town, or a released PlanT replay folder named Town13...);
  - uses a scenario class that is not defined in the lane's stock collection tree or in authored_obstacle.py, or that
    only Fail2Drive's scenario tree defines;
  - names a blueprint off the stock CARLA 0.9.15 whitelist (results/closed-loop/blueprints-stock.txt);
  - links to data outside the lane's collected data or the released PlanT 2.0 dataset;
or if authored_obstacle.py imports a scenario-runner module the stock tree lacks.
OUT.json holds the counts checked and every violation (route stems only, no scenario text).
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

DATA = Path("results/savio/closed-loop-data")
LISTS = Path("results/closed-loop/lists")
RELEASED = Path(".runtime/plant2-data/PlanT_2_dataset")
F2D = Path(".runtime/fail2drive-src")
STOCK_TREE = {"T": Path(".runtime/simlingo/scenario_runner_autopilot"), "P": Path(".runtime/plant2/scenario_runner_autopilot")}
AUTHORED = Path("docs/research/experiments/closed-loop-s2/authored_obstacle.py")
WHITELIST = Path("results/closed-loop/blueprints-stock.txt")
BLUEPRINT = re.compile(r"^(static|vehicle|walker)\.[\w.]+$")


def classes(tree: Path) -> set[str]:
    found = set()
    for path in (tree / "srunner/scenarios").glob("*.py"):
        found |= {n.name for n in ast.parse(path.read_text(errors="replace")).body if isinstance(n, ast.ClassDef)}
    return found


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def route_problems(path: Path, allowed: set[str], fail2drive_only: set[str], whitelist: set[str],
                   fail2drive_hashes: set[str]) -> list[str]:
    problems = []
    resolved = path.resolve()
    if F2D.resolve() in resolved.parents or "fail2drive" in str(resolved).lower():
        problems.append("route file is under Fail2Drive's tree")
    if sha(path) in fail2drive_hashes:
        problems.append("route file is identical to a Fail2Drive route")
    root = ET.parse(path).getroot()
    for route in root.iter("route"):
        if route.get("town") == "Town13":
            problems.append("Town13")
    for scenario in root.iter("scenario"):
        kind = scenario.get("type")
        if kind in fail2drive_only:
            problems.append(f"Fail2Drive-only scenario class {kind}")
        elif kind not in allowed:
            problems.append(f"scenario class {kind} not in the stock tree")
        for element in scenario.iter():
            for value in element.attrib.values():
                for item in value.split(";"):
                    if BLUEPRINT.match(item) and item not in whitelist:
                        problems.append(f"blueprint {item} off the stock whitelist")
    return problems


def main() -> None:
    lane, arm_dir, out, extra = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), [Path(p) for p in sys.argv[4:]]
    manifest = json.loads((arm_dir / "manifest.json").read_text())
    assert manifest["lane"] == lane, f"{arm_dir} holds lane {manifest['lane']}"
    whitelist = set(WHITELIST.read_text().split())
    stock = classes(STOCK_TREE[lane])
    authored = {n.name for n in ast.parse(AUTHORED.read_text()).body if isinstance(n, ast.ClassDef)}
    fail2drive_only = classes(F2D / "scenario_runner") - stock
    fail2drive_hashes = {sha(p) for p in F2D.rglob("*.xml")}
    route_of = {}
    for path in [LISTS / "garage-town12.txt", LISTS / f"targeted-{lane}.txt", *extra]:
        for line in path.read_text().split():
            route_of[Path(line).stem] = Path(line)
    violations: dict[str, list[str]] = {}

    for node in ast.walk(ast.parse(AUTHORED.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("srunner"):
            target = STOCK_TREE[lane] / (node.module.replace(".", "/") + ".py")
            if not target.is_file() and not (STOCK_TREE[lane] / node.module.replace(".", "/")).is_dir():
                violations.setdefault(str(AUTHORED), []).append(f"imports {node.module}, not in the stock tree")

    allowed_data = [(DATA / lane).resolve(), RELEASED.resolve()]
    checked = {"routes": 0, "route_files": 0, "released_folders": 0, "links": 0}
    seen = set()
    for arm, groups in manifest["arms"].items():
        root = arm_dir / arm / ("data" if lane == "P" else "")
        for group, entry in groups.items():
            if group == "total":
                continue
            for link in (root / group).iterdir():
                checked["links"] += 1
                target = link.resolve()
                if not any(base in target.parents for base in allowed_data):
                    violations.setdefault(f"{arm}/{group}/{link.name}", []).append("links outside the lane's data")
            for stem, _ in entry["routes"]:
                checked["routes"] += 1
                if stem in seen:
                    continue
                seen.add(stem)
                if lane == "P" and group == "replay":
                    checked["released_folders"] += 1
                    if stem.startswith("Town13"):
                        violations.setdefault(stem, []).append("Town13")
                    continue
                if stem not in route_of:
                    violations.setdefault(stem, []).append("no route file in the lane's lists")
                    continue
                checked["route_files"] += 1
                problems = route_problems(route_of[stem], stock | authored, fail2drive_only, whitelist,
                                          fail2drive_hashes)
                if problems:
                    violations[stem] = sorted(set(problems))

    report = {"lane": lane, "arm_dir": str(arm_dir), "manifest_sha256": sha(arm_dir / "manifest.json"),
              "whitelist_sha256": sha(WHITELIST), "fail2drive_only_classes": len(fail2drive_only),
              "fail2drive_route_files": len(fail2drive_hashes), "checked": checked,
              "passed": not violations, "violations": violations}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("lane", "checked", "passed")}), f"{len(violations)} violations")
    sys.exit(0 if not violations else 1)


if __name__ == "__main__":
    main()
