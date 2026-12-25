"""Compare a rerun's results.json with the committed one, number by number, and check that every decimal printed in the
committed report.md is some number of the rerun's JSON at the report's precision.

usage: diff_numbers.py <committed folder> <rerun folder>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TOLERANCE = 0.0005
RUN_TIME_KEYS = {"seconds", "run_seconds", "elapsed"}
DECIMAL = re.compile(r"(?<![\w.])[-+−]?\d+\.\d+(?![\w.]*\d)")


def leaves(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from leaves(value, f"{path}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from leaves(value, f"{path}[{index}]")
    else:
        yield path, node


def json_diffs(old: dict, new: dict) -> tuple[int, list[str]]:
    old_leaves, new_leaves = dict(leaves(old)), dict(leaves(new))
    found = [f"only in committed: {p}" for p in old_leaves.keys() - new_leaves.keys()]
    found += [f"only in rerun: {p}" for p in new_leaves.keys() - old_leaves.keys()]
    numbers = 0
    for path in sorted(old_leaves.keys() & new_leaves.keys()):
        a, b = old_leaves[path], new_leaves[path]
        if path.rsplit("/", 1)[-1] in RUN_TIME_KEYS:
            continue
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            numbers += 1
            if abs(a - b) > TOLERANCE or (a != a) != (b != b):
                found.append(f"{path}: {a} -> {b}")
        elif a != b:
            found.append(f"{path}: {a!r} -> {b!r}")
    return numbers, found


def report_misses(report: Path, new: dict) -> tuple[int, list[str]]:
    values = [v for _, v in leaves(new) if isinstance(v, (int, float)) and not isinstance(v, bool)]
    misses, total = [], 0
    for line_no, line in enumerate(report.read_text(encoding="utf-8").splitlines(), 1):
        for text in DECIMAL.findall(line):
            total += 1
            value = float(text.replace("−", "-").lstrip("+"))
            half_step = 0.5 * 10 ** -len(text.split(".")[1]) + 1e-9
            if not any(abs(abs(v) - abs(value)) <= half_step or abs(abs(100 * v) - abs(value)) <= half_step for v in values):
                misses.append(f"{report.name}:{line_no}: {text}")
    return total, misses


def main() -> None:
    committed, rerun = Path(sys.argv[1]), Path(sys.argv[2])
    numbers, diffs = json_diffs(json.loads((committed / "results.json").read_text()), json.loads((rerun / "results.json").read_text()))
    print(f"results.json: {numbers} numbers compared, {len(diffs)} differences beyond {TOLERANCE} (run time ignored)")
    print("\n".join(diffs))
    total, misses = report_misses(committed / "report.md", json.loads((rerun / "results.json").read_text()))
    print(f"report.md: {total} decimals, {total - len(misses)} equal a rerun number at the printed precision, {len(misses)} do not")
    print("\n".join(misses))


if __name__ == "__main__":
    main()
