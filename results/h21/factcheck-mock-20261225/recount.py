"""F5: every claim in docs/mock-paper/neurips/main.tex added or changed since the 2026-12-20 fact checks, judged.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/recount.py

1. Runs the five parts under parts/. M: lines 1-1485; A: Appendix E to the end of H28; B: the rest to the checklist's end;
   R: what review r54 and cite audit r40 added, the post hoc count recounted, and changed sentences the others left
   without a row. These four read main.tex at BASE (7f65f8a6, r54). N reads it at NEW (dacf1307, main with review r55)
   and judges what r55 changed. Writes claims.tsv: every row, its line at NEW, and the commit and line it was judged at.
2. r55. A BASE row whose line r55 replaced must have an N row inside the replacing lines. A BASE row whose three-line
   window reaches a replaced line is listed with the reason it still holds (WINDOW_OK).
3. Coverage, at NEW. A sentence is changed if its whitespace-normalised text is not in the version the 2026-12-20 checks
   read: 012d44bc for the body (title to \\appendix), 1a0898c0 for the appendices and checklist. Every changed sentence
   must hold a claim row (a row's line inside the sentence's lines, or up to two lines before it), be layout, or be
   listed in NO_ROW with the reason it needs none. A changed sentence in none of these stops the run.
4. Fixes. Each wrong phrase must be in main.tex at BASE and at NEW; the working-tree main.tex must carry each fix with
   its source comment, and none of the wrong phrases.
Opens nothing under gaps/sealed/, no UniAD data file and nothing under docs/paper/.
"""
import csv
import difflib
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE, NEW = "7f65f8a6", "dacf1307"
TEX_P = "docs/mock-paper/neurips/main.tex"
PARTS = "MABRN"


def git_show(commit):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{TEX_P}"], capture_output=True, text=True,
                          check=True).stdout.splitlines()


# ---------------------------------------------------------------- 1. parts
env = dict(os.environ, PYTHONPATH="src")
rows = []
for p in PARTS:
    run = subprocess.run([sys.executable, str(HERE / "parts" / f"recount-{p}.py")], cwd=ROOT, env=env, capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"part {p} failed:\n{run.stdout[-2000:]}{run.stderr[-2000:]}")
    with (HERE / "parts" / f"claims-{p}.tsv").open(encoding="utf-8") as f:
        rows += [{"part": p, **r} for r in csv.DictReader(f, delimiter="\t")]

OLD_TEX, TEX = git_show(BASE), git_show(NEW)
line_map, replaced = {}, {}
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, OLD_TEX, TEX, autojunk=False).get_opcodes():
    for k in range(i1, i2):
        line_map[k + 1] = j1 + 1 + (k - i1 if op == "equal" else min(k - i1, max(j2 - j1 - 1, 0)))
        if op != "equal":
            replaced[k + 1] = range(j1 + 1, j2 + 1)
for r in rows:
    at = NEW if r["part"] == "N" else BASE
    r["judged_at"] = f"{at}:{r['line']}"
    if r["line"].isdigit() and at == BASE:
        r["line"] = str(line_map[int(r["line"])])
rows.sort(key=lambda r: (not r["line"].isdigit(), int(r["line"]) if r["line"].isdigit() else 0, r["part"]))
cols = ["part", "line", "judged_at", "section", "claim", "printed", "source_value", "source", "verdict", "method", "note"]
with (HERE / "claims.tsv").open("w", encoding="utf-8") as f:
    f.write("\t".join(cols) + "\n")
    for r in rows:
        f.write("\t".join(r[c] for c in cols) + "\n")

# ---------------------------------------------------------------- 2. what r55 replaced
n_lines = [int(r["line"]) for r in rows if r["part"] == "N"]
base_rows = [(int(r["judged_at"].split(":")[1]), r) for r in rows if r["judged_at"].startswith(BASE) and r["line"].isdigit()]
stale = [(b, r) for b, r in base_rows if b in replaced]
unbacked = [(b, r["claim"]) for b, r in stale if not any(n in replaced[b] for n in n_lines)]


def window(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(OLD_TEX):
        if not OLD_TEX[i].lstrip().startswith("%"):
            out.append(i + 1)
        i += 1
    return out


WINDOW_OK = {  # BASE line: why the row still holds at NEW although its window reaches a line r55 replaced
    1793: "its needles (+0.014, +0.009, 0.066, 0.106) sit on BASE 1793-1794, which r55 left unchanged",
    1794: "'+0.002 among the first group' is on unchanged BASE 1794 and '-0.041 among five' is still printed at NEW 1798",
}
crossing = sorted({b for b, r in base_rows if b not in replaced and any(w in replaced for w in window(b))})
unexplained = [b for b in crossing if b not in WINDOW_OK]

# ---------------------------------------------------------------- 3. coverage at NEW
APPENDIX = next(i for i, t in enumerate(TEX) if t.startswith("\\appendix")) + 1
SPLIT = re.compile(r"(?<=[.?!}])\s+(?=[A-Z\\(])|\\\\\s|\\item\s|\\paragraph")


def sentences(lines):
    buf, where = [], []
    for i, s in enumerate(lines):
        if not s.strip() or s.lstrip().startswith("%"):
            continue
        for ch in re.sub(r"(?<!\\)%.*", "", s).strip() + " ":
            buf.append(ch)
            where.append(i + 1)
    text, out, start = "".join(buf), [], 0
    for m in SPLIT.finditer(text):
        if text[start:m.start()].strip():
            out.append((re.sub(r"\s+", " ", text[start:m.start()].strip()), where[start], where[m.start() - 1]))
        start = m.start() if text[m.start()] == "\\" else m.end()
    if text[start:].strip():
        out.append((re.sub(r"\s+", " ", text[start:].strip()), where[start], where[-1]))
    return out


LAYOUT = re.compile(r"^(\\(makeatletter|makeatother|newcommand|item \{\\bf|clearpage|bibliographystyle|begin|end|centering|"
                    r"footnotesize|setlength|toprule|midrule|cmidrule|bottomrule|vspace|checkitem|paragraph)|"
                    r"\\\\|& & &|Seeds & Fail / all)")
NO_ROW_BASE = {  # BASE line of a changed sentence: why it needs no row of its own
    804: "heading naming H27 and H27b; their claims are rows 816-860",
    1608: "heading naming H27b; its claims are rows 1612-1634",
    1677: "heading; 'post hoc' is judged in row 1678 (unit-reliance report: protocol first, post hoc)",
    1694: "heading naming H28; its claims are rows 1697-1783",
    2227: "item heading 'Untested interval coverage'; the item's claims are row 2228",
    2235: "second half of the item judged in row 2232 (H28 not shown; no TF++ or UniAD test, research/findings.md)",
    2257: "item heading 'The failure rule'; the item's claims are rows 2258 and 2262",
    2390: "lead-in to row 2391, which judges the H27b-pool top-10 intervals it introduces",
}
NO_ROW = {line_map[b]: why for b, why in NO_ROW_BASE.items()}
row_lines = [int(r["line"]) for r in rows if r["line"].isdigit() and not (r["part"] != "N" and
             int(r["judged_at"].split(":")[1]) in replaced)]
old_body = {s for s, _, _ in sentences(git_show("012d44bc"))}
old_app = {s for s, _, _ in sentences(git_show("1a0898c0"))}
changed = [(s, a, z) for s, a, z in sentences(TEX) if s not in (old_body if a < APPENDIX else old_app)]
judged = [x for x in changed if any(x[1] - 2 <= n <= x[2] for n in row_lines)]
layout = [x for x in changed if x not in judged and (LAYOUT.match(x[0]) or not re.search(r"[A-Za-z]{3}", x[0]))]
named = [x for x in changed if x not in judged and x not in layout and x[1] in NO_ROW]
orphans = [x for x in changed if x not in judged and x not in layout and x not in named]
for s, a, z in orphans:
    print(f"no row for changed sentence at NEW {a}-{z}: {s[:200]}")

# r54 and r40 touched BASE lines 1-1485 only at the post hoc count (718, 1139-1140) and in source tags
old = git_show("19351e90")
r54_body = [i + 1 for i, t in enumerate(OLD_TEX[:1485]) if t.strip() and not t.lstrip().startswith("%") and t not in old]

# ---------------------------------------------------------------- 4. fixes in the working tree
WT = (ROOT / TEX_P).read_text(encoding="utf-8")
WT_TEXT = "\n".join(t for t in WT.splitlines() if not t.lstrip().startswith("%"))
FIXES = [  # (BASE line of the wrong row, wrong phrase, fixed phrase, words of its source comment)
    (870, "The infraction log loses at most 0.27 on", "The infraction log loses at most about 0.27 on",
     "the largest fall is 0.2711, on seeds 27 + 29"),
    (1658, "and the protocol\nnamed every other reading before the routes ran",
     "The protocol\nnamed every pool before the routes ran, but of the intervals only the first row's m23.",
     "of the intervals only R's (reading 6, the first row's m23)"),
    (2549, "come from their own reports under \\code{results/h21/} (one, \\code{fixed-units}, under \\code{results/h27/})",
     "come from files under \\code{results/h21/}, \\code{results/h27/fixed-units} and \\code{results/h28/}.",
     "missed two H28 looks under results/h28/"),
    (2716, "the paper states no licence\n  outside this item.", "the paper states no existing asset's licence\n  outside this item.",
     "item 5 states the study repository's own MIT licence")]
old_text, new_text = "\n".join(OLD_TEX), "\n".join(TEX)
fix_state = [(line, wrong in old_text, wrong in new_text, fixed in WT_TEXT, wrong not in WT_TEXT, words in WT)
             for line, wrong, fixed, words in FIXES]
wrong_rows = sorted(int(r["judged_at"].split(":")[1]) for r in rows if r["verdict"] != "S")
fix_ok = all(all(s[1:]) for s in fix_state) and wrong_rows == [f[0] for f in FIXES]

# ---------------------------------------------------------------- summary
cnt = Counter(r["verdict"] for r in rows)
print(f"Supported {cnt['S']} / wrong {cnt['W']} / unsupported {cnt['U']} ({len(rows)} claims; lines at {NEW})")
for p in PARTS:
    c = Counter(r["verdict"] for r in rows if r["part"] == p)
    print(f"  part {p}: {sum(c.values())} claims, S {c['S']}, W {c['W']}, U {c['U']} (judged at {NEW if p == 'N' else BASE})")
print(f"r55: BASE lines replaced {sorted(replaced)}; {len(stale)} BASE rows on them, {len(unbacked)} without an N row; "
      f"rows whose window reaches them {crossing}, unexplained {unexplained}")
print(f"coverage: {len(changed)} changed sentences since the 2026-12-20 checks; {len(judged)} hold a row, "
      f"{len(layout)} are layout, {len(named)} need none ({sorted(x[1] for x in named)}), {len(orphans)} have no row")
print(f"r54 non-comment lines changed in BASE 1-1485 against 19351e90: {r54_body}")
for r in rows:
    if r["verdict"] != "S":
        print(f"  {r['verdict']} main.tex:{r['line']} ({r['judged_at']}) {r['claim']} | {r['source_value'][:160]}")
for line, *state in fix_state:
    print(f"  fix at BASE {line}: wrong at BASE {state[0]}, at NEW {state[1]}, fixed in tree {state[2]}, "
          f"wrong gone {state[3]}, source comment {state[4]}")
if orphans or unbacked or unexplained or not fix_ok or r54_body != [718, 1139, 1140]:
    sys.exit("check failed")
print("check passed")
