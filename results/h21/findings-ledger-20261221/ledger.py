"""Check every number printed in research/findings.md against its committed source.

Each entry gives the printed tokens ("line:token"), what they mean, the source file and the keyed read of
the stored values. The row, pool, unit set and key in each read were chosen by hand after reading the source;
the script then checks (1) the token is on that line, (2) the stored value rounds to it at its printed
precision, and (3) no number in the file is left without an entry or a stated reason.
No quantity is recomputed from route data. The arithmetic is limited to differences and shares of stored values.

Usage: python results/h21/findings-ledger-20261221/ledger.py [--table | --control]
"""
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FINDINGS = "research/findings.md"
AUDITED = "a7aa9855"  # entries are keyed by the line numbers of this version
H = "results/h21/"
CL = "results/closed-loop/"
TABLE = "docs/research/comparison-table.md"
INSAMPLE = "docs/research/experiments/h27-fresh-seeds/in-sample-reference.json"
PED = "F2D_PedestriansOnRoad"
ENTRIES = []
CLAIMS = []
NAMES = {}


@lru_cache(maxsize=None)
def load(path):
    if path.startswith("git:"):
        return subprocess.run(["git", "show", path[4:]], capture_output=True, text=True, cwd=ROOT, check=True).stdout
    text = (ROOT / path).read_text()
    return json.loads(text) if path.endswith(".json") else text


def dig(node, path):
    """Walk a slash path; '~' stands for a literal slash inside a key."""
    for key in path.split("/"):
        key = key.replace("~", "/")
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def flat(values):
    for value in values:
        if isinstance(value, (list, tuple)):
            yield from flat(value)
        else:
            yield value


def add(tokens, what, source, read, label="", mark="S", fix=""):
    """read: list of slash paths, or a function of the loaded source that returns the stored values."""
    ENTRIES.append(dict(tokens=tokens.split(), what=what, source=source, read=read, label=label, mark=mark, fix=fix))


def text(tokens, what, source, pattern, label="", mark="S", fix=""):
    """A source that is prose or a table: the pattern (written by hand) must match, digits included."""
    ENTRIES.append(dict(tokens=tokens.split(), what=what, source=source, read=re.compile(pattern, re.S),
                        label=label, mark=mark, fix=fix))


def claim(line, phrase, what, source, holds, mark="S", fix=""):
    """A statement whose count is written in words. holds(d) tests the printed statement on the stored values;
    for a row marked W the test must come out False."""
    CLAIMS.append(dict(line=line, phrase=phrase, what=what, source=source, holds=holds, mark=mark, fix=fix))


def cell(d, pool, pairs, row):
    return d["cells"][pool][str(pairs)]["rows"][row]["median"]


def rise(d, pool, row):
    return cell(d, pool, 100, row) - cell(d, pool, 34, row)


def statement(d, name, pool, key):
    found = [s for s in d["statements"] if s["statement"] == name and s["pool"] == pool and s["key"] == key]
    return found[0]


def raw_floor_share(d, row, table):
    return d["uniad"]["table_rows"][row]["score"] / d["uniad"]["null2"]["best_size_mean"] / (
        table / d["simlingo"]["null2"]["best_size_mean"])


from entries import register  # noqa: E402  (entries.py holds the hand-made list)
register(sys.modules[__name__])


# ---------------------------------------------------------------- checks
def as_number(token):
    body = token.replace("−", "-").replace("+", "").replace(",", "").rstrip("%x")
    return Decimal(body)


def matches(token, value):
    printed = as_number(token)
    stored = Decimal(repr(float(value)))
    if token.endswith("%"):
        stored *= 100
    half = Decimal(1).scaleb(printed.as_tuple().exponent) / 2
    signed = token[0] in "+-−"
    gap = abs(printed - stored) if signed or stored >= 0 else abs(printed - abs(stored))
    return gap <= half


IDENTIFIER = re.compile(
    r"`[^`]*`|\b\d{4}-\d{2}-\d{2}\b|\b[0-9a-f]{7,8}\b|\bf2d-\d+|\b[A-Za-z]+\d+[a-z]*(?:-[A-Za-z]?\d+)?\b"
    r"|\bLane [PT]\b|PlanT 2\.0|Fail2Drive|\bFinding \d|\bround \d+|\bseeds? \d+(?:(?:, | and |-| \+ | to )\d+)*")
NUMBER = re.compile(r"(?<![\w.])[+−-]?\d[\d,]*(?:\.\d+)?(?:%|x\b)?")


def numbers_on(line):
    bare = re.sub(r"^\s*\d+\. ", " ", line)
    bare = IDENTIFIER.sub(" ", bare)
    return [t.rstrip(",") for t in NUMBER.findall(bare)]


def norm(token):
    return token.replace("−", "-").lstrip("+").lstrip("-")


def run():
    lines = subprocess.check_output(["git", "show", f"{AUDITED}:{FINDINGS}"], cwd=ROOT, text=True).splitlines()
    left = {i: Counter(norm(t) for t in numbers_on(l)) for i, l in enumerate(lines, 1)}
    total = sum(sum(c.values()) for c in left.values())
    problems, rows, tally = [], [], defaultdict(int)
    for e in ENTRIES:
        source = load(e["source"])
        parsed = [t.split(":", 1) for t in e["tokens"]]
        if isinstance(e["read"], re.Pattern):
            ok = bool(e["read"].search(source))
            values = ["text match"] * len(parsed) if ok else ["NO MATCH"] * len(parsed)
            good = [ok] * len(parsed)
        else:
            got = e["read"](source) if callable(e["read"]) else [dig(source, p) for p in e["read"]]
            values = list(flat(got))
            if len(values) != len(parsed):
                problems.append(f"{e['what']}: {len(parsed)} tokens, {len(values)} values {values}")
                continue
            good = [matches(t, v) for (_, t), v in zip(parsed, values)]
        for (line, token), value, ok in zip(parsed, values, good):
            line = int(line)
            if norm(token) not in left[line] or left[line][norm(token)] == 0:
                if token.replace("−", "-") not in lines[line - 1].replace("−", "-"):
                    problems.append(f"line {line}: token {token} is not printed ({e['what']})")
            else:
                left[line][norm(token)] -= 1
            if not ok:
                problems.append(f"line {line}: printed {token}, stored {value} ({e['what']}, {e['source']})")
            tally[e["mark"] if ok else "CHECK"] += 1
            rows.append((line, token, value, e, ok))
    for c in CLAIMS:
        near = " ".join(" ".join(lines[c["line"] - 1:c["line"] + 2]).split())
        if c["phrase"] not in near:
            problems.append(f"line {c['line']}: phrase not printed: {c['phrase']}")
        if bool(c["holds"](load(c["source"]))) != (c["mark"] != "W"):
            problems.append(f"line {c['line']}: statement test disagrees with mark {c['mark']}: {c['phrase']}")
    for (line, token), _ in NAMES.items():
        left[line][token] = 0
    uncovered = [(i, t, n) for i, c in left.items() for t, n in c.items() if n > 0]
    return total, rows, problems, uncovered, tally


def control():
    """Negative control: every numeric token moved by one unit in its last printed place must be rejected."""
    tried = missed = 0
    for line, token, value, e, _ in run()[1]:
        if isinstance(value, str):
            continue
        unit = Decimal(1).scaleb(as_number(token).as_tuple().exponent)
        moved = f"{as_number(token) + unit:+f}" + ("%" if token.endswith("%") else "")
        tried += 1
        missed += matches(moved, value)
    print(f"negative control: {tried} tokens moved by one last-place unit, {missed} still accepted")


def main():
    if "--control" in sys.argv:
        return control()
    total, rows, problems, uncovered, tally = run()
    if "--table" in sys.argv:
        print("| Line | Printed | Stored | What it is | Source | Label | Mark |\n|---:|---|---|---|---|---|---|")
        seen = {}
        for line, token, value, e, ok in sorted(rows, key=lambda r: r[0]):
            shown = f"{value:.6g}" if isinstance(value, float) else str(value)
            seen.setdefault((line, id(e)), [e, [], []])
            seen[(line, id(e))][1].append(token)
            seen[(line, id(e))][2].append(shown)
        for (line, _), (e, tokens, shown) in seen.items():
            shown = ["text match"] if set(shown) == {"text match"} else shown
            print(f"| {line} | {', '.join(tokens)} | {', '.join(shown)} | {e['what']} | `{e['source']}` "
                  f"| {e['label']} | {e['mark']} |")
        print("\n| Line | Statement | What was tested | Source | Mark |\n|---:|---|---|---|---|")
        for c in sorted(CLAIMS, key=lambda c: c["line"]):
            print(f"| {c['line']} | {c['phrase']} | {c['what']} | `{c['source']}` | {c['mark']} |")
        return
    print(f"number tokens in {FINDINGS} (identifiers, dates, hashes and paths left out): {total}")
    print(f"tokens with an entry: {len(rows)}; by mark: {dict(tally)}")
    print(f"statements with the count in words: {len(CLAIMS)}; by mark: {dict(Counter(c['mark'] for c in CLAIMS))}")
    print(f"tokens that name a seed, a list item or a setting: {len(NAMES)}")
    print(f"problems: {len(problems)}")
    print("\n".join("  " + p for p in problems))
    print(f"number tokens without an entry: {len(uncovered)}")
    print("\n".join(f"  line {i}: {t} x{n}" for i, t, n in uncovered))


if __name__ == "__main__":
    main()
