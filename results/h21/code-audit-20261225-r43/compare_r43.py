"""Code audit r43: compare the recount (score.json) with D50's results.json and lopo.csv, leaf by leaf.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r43/compare_r43.py > results/h21/code-audit-20261225-r43/compare.txt
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D50 = HERE.parents[0] / "d50-h28-pair-influence"
TOL = 1e-4
# fields that are labels of the run, not results, or that compare two code objects of D50 and D48
NOT_RECOUNTED = {"protocol", "protocol_commit", "label", "reading", "seconds", "gate/tolerance",
                 "gate/keep_rows_equal_d48_jackknife"}


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}" if path else str(k))
    elif isinstance(x, list) and any(isinstance(v, (dict, list)) for v in x):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def lookup(tree, path: str):
    for part in path.split("/"):
        tree = tree[int(part)] if isinstance(tree, list) else tree[part]
    return tree


def is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def compare_results(theirs: dict, mine: dict) -> dict:
    numbers, others, missing, skipped, worst, over, unequal = 0, 0, [], 0, 0.0, [], []
    for path, value in leaves(theirs):
        if path in NOT_RECOUNTED or path.split("/")[0] in NOT_RECOUNTED:
            skipped += 1
            continue
        try:
            found = lookup(mine, path)
        except (KeyError, IndexError):
            missing.append(path)
            continue
        if is_number(value) and is_number(found):
            numbers += 1
            diff = abs(value - found)
            worst = max(worst, diff)
            if diff > TOL:
                over.append((path, value, found))
        else:
            others += 1
            if value != found:
                unequal.append((path, value, found))
    return {"numbers": numbers, "largest": worst, "over_tolerance": over, "others": others, "unequal": unequal,
            "missing": missing, "skipped": skipped}


def compare_lopo(mine: dict) -> dict:
    stored = {(r["reading"], r["quantity"], r["pair"]): r for r in csv.DictReader(open(D50 / "lopo.csv"))}
    recount = {(r[0], r[1], r[2]): r[3:] for r in mine["lopo"]}
    worst, over, cells = 0.0, [], 0
    for key, row in stored.items():
        for name, value in zip(("full", "without", "delta"), recount[key]):
            cells += 1
            diff = abs(float(row[name]) - value)
            worst = max(worst, diff)
            if diff > TOL:
                over.append((key, name, row[name], value))
    return {"rows": len(stored), "rows_recounted": len(recount), "same_keys": set(stored) == set(recount),
            "cells": cells, "largest": worst, "over_tolerance": over}


def main() -> None:
    theirs = json.loads((D50 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    r = compare_results(theirs, mine)
    print("== part 1: results.json, leaf by leaf")
    print(f"numbers compared {r['numbers']}, largest difference {r['largest']:.3e}, over {TOL}: {len(r['over_tolerance'])}")
    for cell in r["over_tolerance"]:
        print("   OVER", cell)
    print(f"names, words, lists and flags compared {r['others']}, unequal: {len(r['unequal'])}")
    for cell in r["unequal"]:
        print("   UNEQUAL", cell)
    print(f"leaves with no recount: {len(r['missing'])} {r['missing']}")
    print(f"leaves not recounted by design: {r['skipped']} ({sorted(NOT_RECOUNTED)})")
    l = compare_lopo(mine)
    print("\n== part 2: lopo.csv")
    print(f"rows {l['rows']} (recount {l['rows_recounted']}, same keys {l['same_keys']}), cells {l['cells']}, "
          f"largest difference {l['largest']:.3e}, over {TOL}: {len(l['over_tolerance'])}")
    for cell in l["over_tolerance"]:
        print("   OVER", cell)


if __name__ == "__main__":
    main()
