#!/usr/bin/env python3
"""The stock scenario table for the round-2 "stock" kind (round-2 brief §5.3): for each scenario type in the
leaderboard's training routes outside Town13, the number of placements and, per parameter, the values the stock
routes use: [min, max] for numbers, the set of values for words. A parameter element with no "value" (actor-flow
positions, frequency given as from/to) is listed as fixed: the compiler keeps the placement's own element.

    python stock_table.py ROUTES_TRAINING.xml OUT.json
"""
import json
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict


def main() -> None:
    routes = ET.parse(sys.argv[1]).getroot().iter("route")
    count, values, fixed = defaultdict(int), defaultdict(lambda: defaultdict(set)), defaultdict(set)
    for route in routes:
        if route.get("town") == "Town13":
            continue
        for scenario in route.iter("scenario"):
            kind = scenario.get("type")
            count[kind] += 1
            for element in scenario:
                if element.tag == "trigger_point":
                    continue
                if element.get("value") is None:
                    fixed[kind].add(element.tag)
                else:
                    values[kind][element.tag].add(element.get("value"))
    table = {}
    for kind in sorted(count):
        params = {}
        for name, seen in sorted(values[kind].items()):
            try:
                numbers = sorted(float(v) for v in seen)
                params[name] = {"range": [numbers[0], numbers[-1]]}
            except ValueError:
                params[name] = {"choices": sorted(seen)}
        table[kind] = {"placements": count[kind], "params": params, "fixed": sorted(fixed[kind])}
    with open(sys.argv[2], "w") as out:
        json.dump(table, out, indent=1)
        out.write("\n")
    print(f"{len(table)} types, {sum(count.values())} placements")


if __name__ == "__main__":
    main()
