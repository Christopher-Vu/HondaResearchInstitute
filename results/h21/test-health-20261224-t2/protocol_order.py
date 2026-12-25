"""For every results/h21/*/report.md, find each commit hash written within 100 characters after the word "protocol" in the
same sentence, and check that it is a commit on main made before the report was first committed (by date and by ancestry).
A hash counts as a protocol commit when its subject names a protocol or preregistration or it touches such a file; the
others (review rounds, result commits named in passing) are listed apart for reading by hand. Separately, every folder with
its own protocol.md is checked the same way from git alone, without reading the report's text."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HASH = re.compile(r"(?<![0-9a-zA-Z])[0-9a-f]{7,40}(?![0-9a-zA-Z])")


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def protocol_hashes(text: str) -> list[str]:
    flat = " ".join(text.split())
    found = []
    for word in re.finditer(r"protocol", flat, re.IGNORECASE):
        window = re.split(r"[.;] ", flat[word.end():word.end() + 100])[0]
        for token in HASH.findall(window):
            if re.search(r"\d", token) and token not in found:
                found.append(token)
    return found


def check(report: Path, token: str, report_commit: str) -> dict:
    full = git("rev-parse", "--verify", "--quiet", f"{token}^{{commit}}")
    row = {"report": str(report.relative_to(REPO)), "hash": token, "commit": full[:12] or None}
    if not full:
        return {**row, "verdict": "not a commit"}
    on_main = subprocess.run(["git", "merge-base", "--is-ancestor", full, "main"], cwd=REPO).returncode == 0
    before = subprocess.run(["git", "merge-base", "--is-ancestor", full, report_commit], cwd=REPO).returncode == 0
    files = git("show", "--name-only", "--format=", full).splitlines()
    subject = git("log", "-1", "--format=%s", full)
    row.update(protocol_date=git("log", "-1", "--format=%ci", full), report_date=git("log", "-1", "--format=%ci", report_commit),
               report_commit=report_commit[:12], on_main=on_main, ancestor_of_report=before,
               subject=subject, is_protocol_commit=bool(re.search(r"protocol|prereg", subject, re.IGNORECASE)) or any(
                   "protocol" in f.lower() or "prereg" in f.lower() for f in files))
    late = row["protocol_date"] > row["report_date"] or not before
    row["verdict"] = "not on main" if not on_main else "after report" if late else "ok"
    return row


def first_commit(path: Path) -> str:
    added = git("log", "--diff-filter=A", "--format=%H", "--", str(path.relative_to(REPO))).splitlines()
    return added[-1] if added else ""


def folder_protocol(report: Path, report_commit: str) -> dict | None:
    """A folder with its own protocol.md: was that file first committed before the report, and does the report name it?"""
    protocol = report.parent / "protocol.md"
    commit = first_commit(protocol) if protocol.exists() else ""
    if not commit:
        return None
    before = subprocess.run(["git", "merge-base", "--is-ancestor", commit, report_commit], cwd=REPO).returncode == 0
    late = git("log", "-1", "--format=%ci", commit) > git("log", "-1", "--format=%ci", report_commit) or not before
    return {"report": str(report.relative_to(REPO)), "protocol_commit": commit[:12], "report_commit": report_commit[:12],
            "named_in_report": commit[:7] in report.read_text(encoding="utf-8"), "verdict": "after report" if late else "ok"}


def main() -> None:
    named, folders = [], []
    for report in sorted((REPO / "results/h21").glob("*/report.md")):
        first = first_commit(report)
        if not first:
            continue
        named += [check(report, token, first) for token in protocol_hashes(report.read_text(encoding="utf-8"))]
        folders += [row for row in [folder_protocol(report, first)] if row]
    json.dump({"named": named, "folder_protocols": folders}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
