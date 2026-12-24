"""Check the hashes, dates, paths and counts that research/findings.md prints. Reads git and committed files only.

1. Every 7-8 digit commit hash printed: exists, touches the named folder, and the protocol precedes the first result.
2. Protocol-first items printed without a hash: the protocol commit precedes the first result.
3. Every printed date tied to an event: the commit that carries the event has that date.
4. Every path printed in backticks or parentheses exists.
5. The method count 325 from VARIANTS.md, and the post hoc count from the mock paper's Section 6 tag.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FINDINGS = ROOT / "research/findings.md"
VARIANTS = ROOT / "docs/research/experiments/f2d-dev-simlingo/VARIANTS.md"
MAIN_TEX = ROOT / "docs/mock-paper/neurips/main.tex"
RESULT_SUFFIXES = (".json", ".npz", ".csv", ".log", ".txt", "report.md")
SPAN = ("2026-12-07", "2026-12-23")
H = "results/h21/"

HASHES = {
    "39b0b30": H + "selection-inflation", "f62cb5e": H + "selection-inflation", "09f98d9": H + "h27-selection-inflation",
    "911673e": H + "h27-m15-vs-m23", "aade95c": H + "h27-m15-vs-m23-ci", "40294856": H + "h27-three-seed-robust",
    "be8b607b": H + "h27-three-seed-unit-decomp", "31abe4ef": H + "d27-repro", "3e2f5b93": H + "h27-three-seed-sens",
    "46f6842f": H + "h27-three-seed-bca", "8d5ca84d": H + "paired-gap-coverage", "6629ece9": H + "paired-gap-coverage-size",
    "201f1bad": H + "paired-gap-double-bootstrap", "911af721": H + "d42-seed-streams",
    "2c33d3f": "adapters/simlingo/sweep_local.py", "f231a1e": H + "pool-size", "efb2b82": H + "h27-pool-size",
    "edc3999": H + "seed-repeat-inflation", "5cb35616": H + "h27-three-seed-seed-repeat",
    "cc8f97a": H + "metric-admission-sensitivity", "8cc7ebe2": H + "h27-three-seed-metric-admission",
    "bee7d45": H + "pair-influence", "0cc98d8": H + "pair-influence-refit", "039ea994": H + "h27-pair-influence",
    "05ab021b": H + "h27-three-seed-unit-size", "e678768": H + "resample-key", "9b69fe7b": H + "h27-three-seed-resample-key",
    "27c8cc5": H + "best-of-n-null", "94f78db": H + "method-search-synthesis-20261214", "4b95a595": H + "pca-solver-sensitivity",
    "f9993b4b": H + "test-pool-local-checks"}
NOT_PROTOCOL = {"f62cb5e", "2c33d3f", "f231a1e"}
UNPRINTED = ["results/h27/fixed-units"] + [H + n for n in (
    "h27-seed-pairs", "h27-window-topk", "bca-floor", "interval-calibration", "h27-interval-calibration", "pool-size",
    "pool-size-img", "small-axis-displacement")]
# (line, date, text whose first commit in the file must carry that date, file)
DATES = [
    (3, "2026-12-07", "Goal set 2026-12-07", "research/findings.md"), (18, "2026-12-07", "Critic review 2026-12-07", "research/findings.md"),
    (31, "2026-12-14", "Superseded in part", "research/findings.md"), (63, "2026-12-19", "corrected 2026-12-19: this sentence", "research/findings.md"),
    (74, "2026-12-14", "Savio job records, read 2026-12-14", "research/findings.md"),
    (103, "2026-12-20", "corrected 2026-12-20: this said no coverage", "research/findings.md"),
    (110, "2026-12-21", "corrected 2026-12-21: this read", "research/findings.md"), (123, "2026-12-23", "added 2026-12-23", "research/findings.md"),
    (179, "2026-12-20", "corrected 2026-12-20: this line also gave", "research/findings.md"),
    (182, "2026-12-20", "corrected 2026-12-20: this read 1.61", "research/findings.md"),
    (193, "2026-12-20", "added 2026-12-20 by review r38", "research/findings.md"),
    (200, "2026-12-20", "corrected 2026-12-20: this read \"every reading", "research/findings.md"),
    (208, "2026-12-20", "corrected 2026-12-20: this read 0.37", "research/findings.md"),
    (231, "2026-12-20", "ratio +0.34) (corrected 2026-12-20", "research/findings.md"),
    (239, "2026-12-20", "corrected 2026-12-20: this read −0.17", "research/findings.md"),
    (257, "2026-12-20", "corrected 2026-12-20: this read −0.68", "research/findings.md"),
    (272, "2026-12-14", "corrected 2026-12-14: this", "research/findings.md"),
    (280, "2026-12-19", "corrected 2026-12-19: this read \"is", "research/findings.md"),
    (284, "2026-12-14", "The H21b method search is stopped", "docs/JOURNAL.md"),
    (306, "2026-12-07", "comment 7503305962", "docs/JOURNAL.md")]
FILE_DATES = [(135, "2026-12-09", "results/closed-loop/score-T.json"), (147, "2026-12-08", "results/closed-loop/checks-P.json"),
              (147, "2026-12-10", "results/closed-loop/checks-P-fixed.json")]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT).stdout.strip()


def ok(*args):
    return subprocess.run(["git", *args], capture_output=True, cwd=ROOT).returncode == 0


def first_added(folder, wanted):
    sha = None
    for line in git("log", "--diff-filter=A", "--reverse", "--format=commit %H", "--name-only", "--", folder).splitlines():
        if line.startswith("commit "):
            sha = line[7:]
        elif line and wanted(line):
            return sha
    return None


def is_result(path):
    return path.endswith(RESULT_SUFFIXES)


def order(protocol, folder):
    result = first_added(folder, is_result)
    before = result and protocol != result and ok("merge-base", "--is-ancestor", protocol, result)
    return result, bool(before)


def check_hashes():
    lines = FINDINGS.read_text().splitlines()
    printed = {}
    for number, line in enumerate(lines, 1):
        for sha in re.findall(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,8}\b|(?<=protocol )\d{7,8}\b", line):
            printed.setdefault(sha, number)
    print(f"1. hashes printed: {len(printed)}; not in the list: {sorted(set(printed) - set(HASHES))}; "
          f"listed but not printed: {sorted(set(HASHES) - set(printed))}")
    for sha, number in printed.items():
        folder = HASHES.get(sha, "")
        exists = ok("cat-file", "-e", f"{sha}^{{commit}}")
        touches = any(p.startswith(folder) for p in git("show", "--name-only", "--format=", sha).splitlines())
        note = f"exists {exists}, touches {folder} {touches}, {git('show', '-s', '--format=%ad', '--date=iso', sha)[:16]}"
        if sha not in NOT_PROTOCOL:
            full = git("rev-parse", sha)
            result, before = order(full, folder)
            is_first = first_added(folder, lambda p: p.endswith("protocol.md")) == full
            note += f", adds protocol.md {is_first}, first result {result[:8] if result else None}, protocol first {before}"
        print(f"   line {number} {sha}: {note}")
    print("2. protocol-first items without a printed hash")
    for folder in UNPRINTED:
        protocol = first_added(folder, lambda p: p.endswith("protocol.md"))
        result, before = order(protocol, folder)
        print(f"   {folder}: protocol {protocol[:8]}, first result {result[:8]}, protocol first {before}")


def check_dates():
    print("3. dates")
    for line, date, needle, path in DATES:
        got = git("log", "--reverse", "--format=%ad %h", "--date=short", f"-S{needle}", "--", path).split("\n")[0]
        print(f"   line {line} {date}: {path} first carries it {got} -> {'same' if got.startswith(date) else 'DIFFERENT'}")
    for line, date, path in FILE_DATES:
        got = git("log", "--diff-filter=A", "--format=%ad %h", "--date=short", "--", path).split("\n")[-1]
        print(f"   line {line} {date}: {path} added {got} -> {'same' if got.startswith(date) else 'DIFFERENT'}")


def check_paths():
    content = FINDINGS.read_text()
    paths = set(re.findall(r"(?:results|docs|adapters|scripts)/[\w./-]+[\w/]", content))
    missing = [p for p in sorted(paths) if not (ROOT / p).exists()]
    print(f"4. paths printed: {len(paths)}; missing: {missing}")


def check_counts():
    scored, skipped = 0, []
    for number, line in enumerate(VARIANTS.read_text().splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if number < 1100 or not line.startswith("| j") or not re.match(r"\d{3}", cells[-1]):
            continue
        rescore = re.fullmatch(r"\d{3}", cells[-1]) and int(cells[-1]) <= 219
        flagged = any(f in cells[-3] or f in cells[-1] for f in ("not scored", "(no change)"))
        if rescore or flagged:
            skipped.append(cells[0])
        else:
            scored += 1
            last = (number, cells[0], cells[-1][:30])
    print(f"5. method count: 219 + {scored} = {219 + scored}; last row {last}; rows not counted {skipped}")
    tag = next(x for x in MAIN_TEX.read_text().splitlines() if "one result folder each" in x)
    folders = [H + n.strip() for n in re.search(r"results/h21/\{([^}]*)\}", tag).group(1).split(",")] + ["results/h27/fixed-units"]
    bad = []
    for folder in folders:
        date = git("log", "--diff-filter=A", "--reverse", "--format=%ad", "--date=short", "--", folder + "/protocol.md").split("\n")[0]
        if not SPAN[0] <= date <= SPAN[1]:
            bad.append((folder, date))
    print(f"   post hoc count: tag lists {len(folders)} ({len(set(folders))} distinct), tag says "
          f"{re.search(r'fixed-units = (\d+)', tag).group(1)}; without a protocol.md in {SPAN}: {bad}")
    print(f"   findings.md prints a post hoc count: {bool(re.search(r'post hoc (?:checks|count)', FINDINGS.read_text()))}")
    others = sorted(str(p.parent.relative_to(ROOT)) for p in (ROOT / H).glob("*/protocol.md")
                    if str(p.parent.relative_to(ROOT)) not in folders and SPAN[0] <= git(
                        "log", "--diff-filter=A", "--reverse", "--format=%ad", "--date=short", "--", str(p.relative_to(ROOT))).split("\n")[0])
    cited = [o for o in others if o in FINDINGS.read_text()]
    print(f"   other folders with a protocol.md in the span: {len(others)}; of them cited in findings.md: {cited}")


if __name__ == "__main__":
    check_hashes()
    check_dates()
    check_paths()
    check_counts()
