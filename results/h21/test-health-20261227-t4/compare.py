"""Compare each rerun results.json with the committed one: numbers compared, largest absolute difference, other changed
fields, and whether the files are byte-identical in full and once the run-time field is removed. Also checks that the
protocol SHA-256 stored in results.json and printed in report.md equals today's protocol file.
Reuses T2's leaves() and report_misses() (results/h21/test-health-20261224-t2/diff_numbers.py).

usage: compare.py <rerun root> <folder> [<folder> ...]    (prints JSON)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

H21 = Path(__file__).resolve().parents[1]
REPO = H21.parents[1]
_spec = importlib.util.spec_from_file_location("diff_numbers", H21 / "test-health-20261224-t2/diff_numbers.py")
diff_numbers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diff_numbers)


def without_run_time(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not re.match(r'\s*"(seconds|run_seconds|elapsed)":', line))


def compare(committed: Path, rerun: Path) -> dict:
    old_text, new_text = (committed / "results.json").read_text(), (rerun / "results.json").read_text()
    old, new = dict(diff_numbers.leaves(json.loads(old_text))), dict(diff_numbers.leaves(json.loads(new_text)))
    numbers, largest, other = 0, 0.0, []
    for path in sorted(old.keys() & new.keys()):
        a, b = old[path], new[path]
        if path.rsplit("/", 1)[-1] in diff_numbers.RUN_TIME_KEYS:
            continue
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            numbers += 1
            if math.isnan(a) or math.isnan(b):
                largest = largest if math.isnan(a) and math.isnan(b) else math.inf
            else:
                largest = max(largest, abs(a - b))
        elif a != b:
            other.append(f"{path}: {a!r} -> {b!r}")
    report_decimals, report_misses = diff_numbers.report_misses(committed / "report.md", json.loads(new_text))
    stored = json.loads(old_text)
    protocol = REPO / stored["protocol"]
    sha = hashlib.sha256(protocol.read_bytes()).hexdigest()
    return {
        "folder": committed.name,
        "numbers_compared": numbers,
        "max_abs_difference": largest,
        "other_changed_fields": other,
        "only_in_committed": sorted(old.keys() - new.keys()),
        "only_in_rerun": sorted(new.keys() - old.keys()),
        "byte_identical": old_text == new_text,
        "byte_identical_without_run_time": without_run_time(old_text) == without_run_time(new_text),
        "seconds_committed_rerun": [stored.get("seconds"), json.loads(new_text).get("seconds")],
        "run_log_identical": (committed / "run.log").read_bytes() == (rerun / "run.log").read_bytes(),
        "protocol_sha256_file": sha,
        "protocol_sha256_stored_matches": stored.get("protocol_sha256") == sha,
        "protocol_sha256_prefix_in_report": sha[:8] in (committed / "report.md").read_text(encoding="utf-8"),
        "report_decimals": report_decimals,
        "report_decimals_not_in_rerun": report_misses,
    }


def main() -> None:
    root = Path(sys.argv[1])
    json.dump([compare(H21 / name, root / name) for name in sys.argv[2:]], sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
