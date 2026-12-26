"""For every docs/research/experiments/<name>/protocol.md added since a base commit that has a results/h21/<name>/report.md,
check from git alone that the protocol commit the report names is on main, is the commit that added the protocol file,
and was committed (by %ci date and by ancestry) before the first commit that added a result file to the folder. A result
file is anything in the folder except run.py and test_*.py. Also lists the protocol commit's other files and any later
commit that changed the protocol file.

usage: protocol_pairs.py <base commit>    (prints JSON)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HASH = re.compile(r"(?<![0-9a-zA-Z])[0-9a-f]{7,40}(?![0-9a-zA-Z])")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


def is_ancestor(older: str, newer: str) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], cwd=REPO).returncode == 0


def date(commit: str) -> str:
    return git("log", "-1", "--format=%ci", commit)


def earlier(first: str, second: str) -> bool:
    """By committer time (%ct, so time zones cannot reorder it) and by ancestry."""
    seconds = [int(git("log", "-1", "--format=%ct", c)) for c in (first, second)]
    return seconds[0] < seconds[1] and is_ancestor(first, second)


def adding_commits(folder: str) -> list[tuple[str, str]]:
    """(commit, path) for every file first added under folder, oldest first."""
    rows = []
    for block in git("log", "--reverse", "--diff-filter=A", "--format=@%H", "--name-only", "--", folder).split("@")[1:]:
        commit, *paths = block.split()
        rows += [(commit, path) for path in paths]
    return rows


def named_commits(report: str, protocol_file: str) -> list[str]:
    """Hashes in the report that resolve to a commit touching the protocol file."""
    found = []
    for token in dict.fromkeys(HASH.findall(" ".join((REPO / report).read_text(encoding="utf-8").split()))):
        full = git("rev-parse", "--verify", "--quiet", f"{token}^{{commit}}")
        if full and protocol_file in git("show", "--name-only", "--format=", full).splitlines():
            found.append(full)
    return found


def check(name: str) -> dict:
    protocol, folder = f"docs/research/experiments/{name}/protocol.md", f"results/h21/{name}"
    report = f"{folder}/report.md"
    protocol_commits = git("log", "--reverse", "--format=%H", "--", protocol).splitlines()
    first_protocol = protocol_commits[0]
    added = adding_commits(folder)
    results = [(c, p) for c, p in added if not re.search(r"(^|/)(run|test_[^/]*)\.py$", p)]
    first_result, first_result_files = results[0][0], [p for c, p in results if c == results[0][0]]
    run_py = next((c for c, p in added if p.endswith("/run.py")), None)
    named = named_commits(report, protocol)
    rows = {
        "pair": name,
        "named_protocol_commits": [c[:8] for c in named],
        "named_is_first_protocol_commit": first_protocol in named,
        "protocol_commit": first_protocol[:8],
        "protocol_date": date(first_protocol),
        "protocol_on_main": is_ancestor(first_protocol, "main"),
        "protocol_commit_files": git("show", "--name-only", "--format=", first_protocol).splitlines(),
        "run_py_commit": run_py and run_py[:8],
        "run_py_date": run_py and date(run_py),
        "first_result_commit": first_result[:8],
        "first_result_date": date(first_result),
        "first_result_files": first_result_files,
        "protocol_before_first_result": earlier(first_protocol, first_result),
        "protocol_before_run_py": bool(run_py) and earlier(first_protocol, run_py),
        "later_protocol_commits": [f"{c[:8]} {date(c)}" for c in protocol_commits[1:]],
    }
    ok = rows["named_is_first_protocol_commit"] and rows["protocol_on_main"] and rows["protocol_before_first_result"]
    return {**rows, "verdict": "ok" if ok else "fail"}


def main() -> None:
    base = sys.argv[1]
    added = git("diff", "--name-only", "--diff-filter=A", f"{base}..main", "--", "docs/research/experiments/*/protocol.md")
    names = [Path(p).parent.name for p in added.splitlines()]
    pairs = [check(n) for n in names if (REPO / "results/h21" / n / "report.md").exists()]
    unpaired = [n for n in names if not (REPO / "results/h21" / n / "report.md").exists()]
    json.dump({"base": base, "pairs": pairs, "protocols_without_a_results_h21_report": unpaired}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
