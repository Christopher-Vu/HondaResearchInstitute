"""F7 fact check: every printed sentence of docs/mock-paper/neurips/main.tex added or changed after F5 (fb45acbd).

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261226-f7/recount.py

Reads main.tex as committed at BASE (git show), so line numbers stay fixed while the working tree is edited. The changed
lines come from `git diff -U0 fb45acbd BASE`; they hold reviews r56, r57 and r58 (D50, D51, D52, code audits r42 and r44).
Every claim asserts that its printed needles are on the named line or the next two non-comment lines. Each value is read
from the committed file the claim rests on; nothing is rerun. Each source is named as file:line (for a JSON value, the line
that holds its key). A coverage check lists every changed printed line that no row reaches. A fix check asserts that each
wrong phrase is in BASE and gone from the working tree, and that its fix and source tag are there. Writes claims.tsv
beside this file. It opens nothing under gaps/sealed/, no UniAD file and nothing under docs/paper/.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "c758ef60"
F5 = "fb45acbd"
TEXFILE = "docs/mock-paper/neurips/main.tex"
OUT = Path(__file__).with_name("claims.tsv")
rows, LINE_ERRORS, COVERED = [], [], set()


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


TEX = git("show", f"{BASE}:{TEXFILE}").splitlines()
WORK = (ROOT / TEXFILE).read_text(encoding="utf-8")
WORK_PRINTED = "\n".join(t for t in WORK.splitlines() if not t.lstrip().startswith("%"))


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def norm(t):
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " "), ("--", "-"), (r"\_", "_"),
                 (r"\code", ""), (r"\text", ""), (r"\sqrt", "sqrt"), ("``", '"'), ("''", '"'), ("{", ""), ("}", "")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def window(line, n=3):
    parts, i = [], line - 1
    while len(parts) < n and i < len(TEX):
        if TEX[i].strip() and not TEX[i].lstrip().startswith("%"):
            parts.append((i + 1, norm(TEX[i])))
        i += 1
    return parts


def on_line(line, needles):
    parts = window(line)
    joined, starts = "", []
    for n, t in parts:
        starts.append((len(joined), n))
        joined += t + " "
    for needle in needles:
        k = joined.find(needle)
        if k < 0:
            LINE_ERRORS.append(f"main.tex:{line} does not show {needle!r}: {joined[:160]}")
            continue
        COVERED.update(n for s, n in starts if k - len(TEX[n - 1]) <= s <= k + len(needle) and s <= k + len(needle))
        COVERED.add(max(n for s, n in starts if s <= k))


def jline(path, keys, value=None):
    """file:line of the key path in a pretty-printed JSON file; checks a scalar value on that line."""
    lines, i = text(path).splitlines(), 0
    for key in keys:
        pat = f'"{key}":'
        while i < len(lines) and pat not in lines[i]:
            i += 1
        if i == len(lines):
            raise KeyError(f"{path}: {keys}")
        i += 1
    if value is not None and isinstance(value, (int, float)) and not isinstance(value, bool):
        assert repr(value)[:8] in lines[i - 1], (path, keys, value, lines[i - 1])
    return f"{path}:{i}"


def tline(path, words):
    """file:line of the first line that holds words (whitespace-normalised within the line)."""
    for i, t in enumerate(text(path).splitlines(), 1):
        if words in re.sub(r"\s+", " ", t):
            return f"{path}:{i}"
    raise KeyError(f"{path} lacks {words!r}")


def agrees(printed, value):
    s = printed.replace("−", "-").replace(",", "").lstrip("+").rstrip("%")
    q = 10 ** -(len(s.split(".")[1]) if "." in s else 0)
    return abs(float(s) - value) <= q / 2 + 1e-9


def add(line, sec, sentence, claim, printed, value, source, verdict, method, note=""):
    rows.append((line, sec, sentence, claim, printed, value, source, verdict, method, note))


def num(line, sec, sentence, claim, printed, values, source, needles=None, note=""):
    on_line(line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(line, sec, sentence, claim, " ".join(printed),
        " ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in values), source, "S" if ok else "W", "read", note)


def judge(line, sec, sentence, claim, needles, value, source, ok, method="read", note="", verdict=None):
    on_line(line, needles)
    add(line, sec, sentence, claim, needles[0], value, source, verdict or ("S" if ok else "W"), method, note)


def quote(line, sec, sentence, claim, needles, src, words, note=""):
    t = re.sub(r"\s+", " ", text(src))
    missing = [w for w in words if w not in t]
    on_line(line, needles)
    where = tline(src, words[0][:60]) if not missing else src
    add(line, sec, sentence, claim, needles[0], f"quotes {words[0][:70]!r}" if not missing else f"lacks {missing}", where,
        "S" if not missing else "U", "quoted", note)


def iv(x):
    return [x["point"] if "point" in x else x["delta"], *x["interval"]]


# ================================================================ the post hoc count: 52 reported, at least eight not
# F5 (part R) recounted 49 at 7f65f8a6: Section 6's folder tag (41 results/h21 folders + results/h27/fixed-units) plus
# D44, D45, H28's second round and D46 to D49. Reviews r56, r57 and r58 add D50, D51 and D52. Each must have a protocol
# committed alone before its code, and each must be named on a printed line.
FOLDERS_TAG = next(t for t in TEX if "and results/h27/fixed-units = 42" in t)
LISTED = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 42", FOLDERS_TAG).group(1).split(", ")
PROTOCOL = {f: f"results/h21/{f}/protocol.md" for f in LISTED}
PROTOCOL["fixed-units"] = "results/h27/fixed-units/protocol.md"
PROTOCOL.update({"h27b-pca-solver": "results/h21/h27b-pca-solver/protocol.md",
                 "unit-reliance": "results/h21/unit-reliance/protocol.md",
                 "H28 second round": "docs/research/experiments/h28-fresh-captions/second-round.md"})
D_FOLDERS = ["d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals",
             "d50-h28-pair-influence", "d51-h28-pair-collapsed", "d52-h28-seed-count"]
for d in D_FOLDERS:
    PROTOCOL[d] = f"docs/research/experiments/{d}/protocol.md"
BOOKKEEPING = re.compile(r"\d+ -> \d+|= 42 \(|uncounted|not counted|recounted here from the tags")
PRINTED = [i + 1 for i, t in enumerate(TEX) if t.strip() and not t.lstrip().startswith("%")]


def named(key):
    if key == "H28 second round":
        needle = "second-round.md"
    elif key == "fixed-units":
        needle = "results/h27/fixed-units"
    else:
        needle = f"results/h21/{key}"
    tags = [i + 1 for i, t in enumerate(TEX) if needle in t and not BOOKKEEPING.search(t)]
    if key.startswith("d5"):  # D50-D52 are named in print as "Post hoc (D5x)"
        tags += [n for n in PRINTED if f"Post hoc (D{key[1:3]})" in TEX[n - 1]]
    return tags


present = {k: (ROOT / p).exists() for k, p in PROTOCOL.items()}
unnamed = [k for k in PROTOCOL if not named(k)]
N_REPORTED = len(PROTOCOL)

R54 = next(t for t in TEX if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
eight_txt = R54.split("are not counted:")[1].split("; also uncounted")[0]
EIGHT = [x.strip() for x in re.split(r",| and ", re.sub(r"\s*\([^)]*\)", "", eight_txt)) if x.strip()]


def printed_nowhere(f):
    lines = [n for n in PRINTED if f in TEX[n - 1]]
    return not lines


EIGHT_STATE = {f: (ROOT / f"results/h21/{f}/protocol.md").exists() and f not in PROTOCOL and printed_nowhere(f)
               for f in EIGHT}
D53 = "docs/research/experiments/d53-h28-run-count/protocol.md"
D53_UNPRINTED = (ROOT / D53).exists() and not any("D53" in TEX[n - 1] or "d53-" in TEX[n - 1] for n in PRINTED)
N_UNREPORTED = sum(EIGHT_STATE.values()) + D53_UNPRINTED
COUNT_OK = len(LISTED) == 41 and N_REPORTED == 52 and all(present.values()) and not unnamed and len(EIGHT) == 8
COUNT_VALUE = (f"{N_REPORTED} reported ({len(LISTED)} listed + fixed-units + D44, D45, H28 round 2 + D46-D52; protocols "
               f"present {all(present.values())}; unnamed {unnamed})")
UNREP_VALUE = (f"{sum(EIGHT_STATE.values())} of r54's {len(EIGHT)} still unprinted with protocols; D53 (protocol "
               f"4e1aa9bb, 2026-12-25 21:35 PT) unprinted {D53_UNPRINTED}; so {N_UNREPORTED} unreported")
EIGHT_OK = sum(EIGHT_STATE.values()) == 8
tag_line = next(i + 1 for i, t in enumerate(TEX) if "and results/h27/fixed-units = 42" in t)
r54_line = next(i + 1 for i, t in enumerate(TEX) if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
COUNT_SRC = (f"main.tex:{tag_line} (folder tag), main.tex:{r54_line} (r54's eight); protocol files; "
             f"docs/research/experiments/d5{{0,1,2}}-*/protocol.md:1")


def first(path, fmt="%h %ad"):
    out = git("log", "--reverse", f"--format={fmt}", "--date=format:%Y-%m-%d %H:%M:%S", BASE, "--", path).split("\n")[0]
    return out.split(" ", 1)


def alone(sha):
    return len([x for x in git("show", "--name-only", "--format=", sha).split("\n") if x.strip()]) == 1


H28_SHA, H28_AT = first("results/h28/read-s27-31.json")
ORDER = {}
for d in D_FOLDERS:
    psha, pat = first(f"docs/research/experiments/{d}/protocol.md")
    rsha, rat = first(f"results/h21/{d}/run.py")
    ORDER[d] = (psha, pat, alone(psha), rsha, rat, (ROOT / f"results/h21/{d}/report.md").exists())
ORDER_OK = all(p > H28_AT and a and r > p and rep for _, p, a, _, r, rep in ORDER.values())
ORDER_VALUE = f"H28 result {H28_SHA} {H28_AT}; " + "; ".join(
    f"{d[:3]} protocol {p} {pt[5:16]} alone {a}, run.py {r} {rt[5:16]}, report {rep}" for d, (p, pt, a, r, rt, rep) in ORDER.items())

descr = {d: "descriptive" in text(f"docs/research/experiments/{d}/protocol.md")[:600].lower() for d in D_FOLDERS[4:]}
CORR = {d: tline(f"docs/research/experiments/{d}/protocol.md", w) for d, w in (
    ("d50-h28-pair-influence", "corrects for multiplicity"), ("d51-h28-pair-collapsed", "Nothing is corrected for multiplicity"),
    ("d52-h28-seed-count", "no correction is made"))}

ADD_MORE = next(i + 1 for i, t in enumerate(TEX) if "Post hoc checks add more, all" in t and not t.lstrip().startswith("%"))
S42, S61, SG, STL, SCL = "Section 4.2", "Section 6", "App. G", "App. H (Timeline)", "Checklist 7"
judge(722, S42, "So are Section 6's 52 dev-pool and fresh-seed checks, none corrected.",
      "52 dev-pool and fresh-seed post hoc checks reported", ["52 dev-pool and fresh-seed checks"], COUNT_VALUE, COUNT_SRC,
      COUNT_OK, "counted")
judge(722, S42, "So are Section 6's 52 dev-pool and fresh-seed checks, none corrected.",
      "none corrected: D50-D52, the three added, make no multiplicity correction", ["none corrected"],
      "each protocol says so", "; ".join(CORR.values()), True, "quoted", "D46-D49 and the 45 before them: F5 (unchanged words)")
judge(1148, S61, "Post hoc checks add more, all descriptive: 52 reported here and at least eight not.",
      "52 reported here", ["52 reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(1148, S61, "Post hoc checks add more, all descriptive: 52 reported here and at least eight not.",
      "at least eight not reported", ["at least eight not"], UNREP_VALUE, COUNT_SRC + f"; {D53}:1", N_UNREPORTED >= 8,
      "counted")
judge(ADD_MORE, S61, "Post hoc checks add more, all descriptive: 52 reported here and at least eight not.",
      "all descriptive: the three added (D50-D52) say descriptive in their protocol headers", ["Post hoc checks add more, all descriptive"],
      str(descr), "docs/research/experiments/d5{0,1,2}-*/protocol.md:3", all(descr.values()), "quoted",
      "the 49 before them: F5 part R")

# ================================================================ Appendix E, H28's secondary pool (line 1741)
SEC = "App. E, H28"
H28S = load("results/h28/read-s30-31.json")
s_741 = "...there too the interval includes 0 without CustomObstacles (...) or without FullyBlocked (+0.054 [-0.002, 0.119], whose lower end is above 0 in six of twelve bootstrap seeds, code audit), and, post hoc, with the five-seed groups and units (+0.003 [...])"
wu = H28S["without_unit"]
num(1741, SEC, s_741, "seeds 30+31 without CustomObstacles", ["+0.012", "-0.031", "0.076"], iv(wu["F2D_CustomObstacles"]),
    jline("results/h28/read-s30-31.json", ["without_unit", "F2D_CustomObstacles", "delta"]), note="unchanged numbers, re-read")
num(1741, SEC, s_741, "seeds 30+31 without FullyBlocked", ["+0.054", "-0.002", "0.119"], iv(wu["F2D_FullyBlocked"]),
    jline("results/h28/read-s30-31.json", ["without_unit", "F2D_FullyBlocked", "delta"]), note="unchanged numbers, re-read")
CMP42 = "results/h21/code-audit-20261224-r42/compare.txt"
c42 = text(CMP42)
ends = {"0": -0.00176}
m = re.search(r"P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked: seed 0 \[[^\]]*\] includes 0; seed 42 \[([-+.\d]+),", c42)
ends["42"] = float(m.group(1))
m = re.search(r"P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked: seed 0 \[[^\]]*\] includes 0; (seed 1 .*?); end named", c42)
for s, lo in re.findall(r"seed (\d+) \[([-+.\d]+),", m.group(1)):
    ends[s] = float(lo)
m = re.search(r"P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked lower: seed 0 ([-+.\d]+); seed 42 ([-+.\d]+); seeds 1-10 "
              r"([-+.\d]+) to ([-+.\d]+); word differs in \[([^\]]*)\]", c42)
differs = [x.strip(" '") for x in m.group(5).split(",")]
streams = 1 + 1 + 10
above = [s for s, v in ends.items() if v > 0]
judge(1741, SEC, s_741, "its lower end is above 0 in 6 of 12 bootstrap seeds (seed 0, seed 42, seeds 1-10)",
      ["whose lower end is above 0 in six of twelve bootstrap seeds, code audit"],
      f"above 0 at seeds {sorted(above, key=int)} ({len(above)} of {streams}); word differs from seed 0 in {differs}",
      f"{tline(CMP42, 'P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked: seed 0 [-0.00176, +0.11911] includes 0; seed 1')}, "
      f"{tline(CMP42, 'P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked lower: seed 0 -0.00176; seed 42')}",
      len(above) == 6 and len(differs) == 6 and set(differs) == set(above))
D46 = load("results/h21/d46-h28-seeds-units/results.json")
lad = D46["q4_which_seeds"]["ladder"]["30 + 31"]["c_five_seed_groups_five_seed_units"]
num(1741, SEC, s_741, "post hoc (D46): five-seed groups and units on 30+31", ["+0.003", "-0.033", "0.047"], iv(lad),
    jline("results/h21/d46-h28-seeds-units/results.json", ["q4_which_seeds", "ladder", "30 + 31", "c_five_seed_groups_five_seed_units", "delta"], lad["delta"]),
    note="unchanged numbers, re-read")

# ================================================================ Appendix E, D46 to D52 (line 1758)
judge(1758, SEC, "D46 to D52 name seven checks made after H28's result, each with a protocol committed before its code and a report under results/h21/.",
      "seven checks (D46-D52), each protocol after H28's result, committed alone before run.py, report under results/h21/",
      ["D46 to D52 name seven checks made after H28's result"], ORDER_VALUE,
      "git log of docs/research/experiments/d4{6..9},d5{0,1,2}-*/protocol.md and results/h21/<d>/run.py, results/h28/read-s27-31.json",
      ORDER_OK and len(ORDER) == 7, "git")

# ================================================================ Appendix E, the scorer's empty-group rule (1764-1766)
s_764 = "This range and the +0.003 above follow the scorer: after a seed cut it skips each group of behaviour's that equals an earlier one, so the first group the cut leaves empty keeps its place and matches nothing."
SV = "results/h21/rescore-final/score_views.py"
sv = text(SV).splitlines()
fd = "\n".join(sv[57:65])
cut = sv[202]
fd_ok = ("if axis not in kept:" in fd and "kept.append(axis)" in fd and "if r in index" in cut and "first_distinct(" in cut)
judge(1764, SEC, s_764, "the scorer cuts each group to the subset's routes, then skips only a group equal to one already kept",
      ["follow the scorer: after a seed cut it skips each group of behaviour's that equals an earlier one"],
      "first_distinct keeps a group unless it equals a kept one; model_row_scores cuts each group to the subset first",
      f"{SV}:58-65, {SV}:203", fd_ok, "quoted")
D52R = "results/h21/d52-h28-seed-count/report.md"
quote(1764, SEC, s_764, "so the first emptied group keeps its place (and later empty ones equal it and are skipped)",
      ["so the first group the cut leaves empty keeps its place and matches nothing"], D52R,
      ["The first emptied group keeps its place (on seed 27, B3-behaviour's kept groups are 56, 5, 0, 51, 5 and 30 routes)"],
      "matches nothing: an empty group has intersection 0, so its weighted Jaccard is 0 (results/h21/rescore-final/score_views.py:157-162)")
judge(1764, SEC, s_764, "it applies to 'this range' (D46 leave one seed out) and the +0.003 (D46's ladder on 30+31)",
      ["This range and the +0.003 above"], "D52's gate reproduces D46's committed values through this scorer to 5.6e-17",
      jline("results/h21/d52-h28-seed-count/results.json", ["gate", "largest_difference"]),
      load("results/h21/d52-h28-seed-count/results.json")["gate"]["largest_difference"] < 1e-12)
R38 = load("results/h21/code-audit-20261224-r38/score.json")
k1 = R38["keep"]["q1"]["P5"]
k1v = [v["round1"]["change"] for v in k1.values()]
k1_all0 = all(v["round1"]["interval"][0] < 0 < v["round1"]["interval"][1] for v in k1.values())
kl = R38["keep"]["ladder"]["P2"]["c"]
num(1765, SEC, "Keeping the five-seed pool's first ten groups instead gives -0.009 to +0.006 and +0.012 [-0.022, 0.057] (code audit, post hoc), every interval again including 0.",
    "keep reading (code audit r38): leave-one-seed-out range and 30+31", ["-0.009", "+0.006", "+0.012", "-0.022", "0.057"],
    [min(k1v), max(k1v), *iv(kl)], "results/h21/code-audit-20261224-r38.md:117; " +
    jline("results/h21/code-audit-20261224-r38/score.json", ["keep", "ladder", "P2", "c"]),
    needles=["-0.009 to", "+0.006 and +0.012 [-0.022, 0.057] (code audit, post hoc)"],
    note=f"unchanged numbers, rewrapped; re-read; every keep-reading interval includes 0: {k1_all0 and kl['interval'][0] < 0}")

# ================================================================ Appendix E, D52 (1768-1772)
D52P = "results/h21/d52-h28-seed-count/results.json"
D52 = load(D52P)
s_d52a = "Post hoc (D52), on all 31 subsets of the five seeds, scored with the five-seed groups and units, every interval of the lead includes 0, and the five-seed point lies \"inside the spread\" of each smaller size."
s_d52b = "The interval \"shrinks slower than 1/sqrt(seeds)\", in its plan's words (mean width 0.124 on one seed and 0.089 on five; slope -0.19 on log scales, against -0.5), with the same pairs resampled at every size."
s_d52c = "On top-10 the lead is above 0 on 27 of the 31."
s_d52d = "Dropping every emptied group instead moves no subset's lead by more than 0.010 and changes no interval's word."
subs = D52["subsets"]
words = [s["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for s in subs.values()]
judge(1768, SEC, s_d52a, "31 subsets of the five seeds", ["on all 31 subsets of the five seeds"],
      f"{len(subs)} subsets, sizes {sorted({s['size'] for s in subs.values()})}", jline(D52P, ["subsets"]), len(subs) == 31)
D52PROT = "docs/research/experiments/d52-h28-seed-count/protocol.md"
quote(1768, SEC, s_d52a, "scored with the five-seed groups and units", ["scored with the five-seed groups and units"], D52PROT,
      ["seven `primary_units` of `read-s27-31.json`, held fixed on every subset", "`results/savio/f2d-h27/axes-s27-31all/`"])
judge(1768, SEC, s_d52a, "every interval of the lead (rank-averaged, caption minus B3-behaviour, scorer's rule) includes 0",
      ["every interval of the lead includes 0"], f"{words.count('includes 0')} of {len(words)} 'includes 0'",
      jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "per_size"]), words.count("includes 0") == 31)
af = D52["readings"]["scorer:rank_averaged:B3_behaviour"]["against_five"]["by_size"]
judge(1769, SEC, s_d52a, "the five-seed point is 'inside the spread' at sizes 1 to 4",
      ['and the five-seed point lies "inside the spread" of each smaller size'], str({k: v["place"] for k, v in af.items()}),
      jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "against_five", "by_size"]) + f"; {tline(D52PROT, '**Inside the spread.**')}",
      all(v["place"] == "inside the spread" for v in af.values()) and len(af) == 4)
wf = D52["readings"]["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]
judge(1769, SEC, s_d52b, "the width word is 'shrinks slower than 1/sqrt(seeds)', the plan's word for -0.35 < b <= -0.10",
      ['The interval "shrinks slower than 1/sqrtseeds"', "in its plan's words"], wf["word"],
      jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "width_fit", "primary_per_size_means", "word"]) +
      f"; {tline(D52PROT, '-0.35 < b <= -0.10')}", wf["word"] == "shrinks slower than 1/sqrt(seeds)" and -0.35 < wf["slope"] <= -0.10)
ps = D52["readings"]["scorer:rank_averaged:B3_behaviour"]["per_size"]
num(1770, SEC, s_d52b, "mean interval width on one seed and on five", ["0.124", "0.089"], [ps["1"]["mean_width"], ps["5"]["mean_width"]],
    jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "per_size", "1", "mean_width"]) + ", :" +
    jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "per_size", "5", "mean_width"]).split(":")[-1],
    needles=["mean width 0.124 on one seed and 0.089 on five"])
num(1770, SEC, s_d52b, "slope of log mean width on log size, beside -0.5", ["-0.19", "-0.5"], [wf["slope"], -0.5],
    jline(D52P, ["readings", "scorer:rank_averaged:B3_behaviour", "width_fit", "primary_per_size_means", "slope"]) +
    f"; {tline(D52PROT, 'Ordinary least squares of log(mean width at size n) on log(n)')}",
    needles=["slope -0.19 on log scales, against -0.5"])
pairs = {k: s["pairs"] for k, s in subs.items()}
short = sorted(k for k, v in pairs.items() if v != 100)
judge(1770, SEC, s_d52b, "the same pairs are resampled at every size", ["with the same pairs", "resampled at every size"],
      f"100 pairs on {sum(v == 100 for v in pairs.values())} subsets, 99 on {len(short)} ({', '.join(short)}): one pair is "
      "absent from every subset drawn only from seeds 28 to 30", jline(D52P, ["subsets", "28", "pairs"], 99) +
      f"; {tline(D52PROT, 'a pair whose routes were all lost')}",
      False, note="W: the set is not the same on 7 of 31 subsets; r58 concern 372 caught '100' but kept 'the same pairs'")
t10 = D52["readings"]["scorer:top10:B3_behaviour"]["per_size"]
n_above = sum(v["words"].get("above 0", 0) for v in t10.values())
judge(1771, SEC, s_d52c, "top-10 lead above 0 on 27 of 31", ["On top-10 the lead is above 0 on 27 of the 31"],
      f"above 0 by size {[t10[k]['words'].get('above 0', 0) for k in sorted(t10)]} = {n_above}",
      jline(D52P, ["readings", "scorer:top10:B3_behaviour", "per_size"]), n_above == 27)
rd = D52["rule_dependence"]
judge(1771, SEC, s_d52d, "the other empty-group rule moves no subset's lead by more than 0.010",
      ["Dropping every emptied group instead moves no subset's lead by", "more than 0.010"],
      f"largest_delta_difference {rd['rank_averaged:B3_behaviour']['largest_delta_difference']:.5f} (rank-averaged), "
      f"{rd['top10:B3_behaviour']['largest_delta_difference']:.5f} (top-10)",
      jline(D52P, ["rule_dependence", "rank_averaged:B3_behaviour", "largest_delta_difference"]),
      round(max(rd[k]["largest_delta_difference"] for k in ("rank_averaged:B3_behaviour", "top10:B3_behaviour")), 3) <= 0.010)
judge(1772, SEC, s_d52d, "and changes no interval's word", ["changes no interval's word"],
      f"word_changes empty for all {len(rd)} metric-rival cells: {all(not v['word_changes'] for v in rd.values())}",
      jline(D52P, ["rule_dependence"]), all(not v["word_changes"] for v in rd.values()))

# ================================================================ Appendix E, D49 sentence (1787)
D49P = "results/h21/d49-h28-other-rivals/results.json"
q2 = load(D49P)["q2_leave_one_seed_out"]["P5"]
mv = {(rd_, c): max(abs(x["change"]) for x in q2[rd_]["contrasts"][c]["without_seed"].values()) for rd_ in ("scorer", "keep") for c in ("B3_infraction", "m23")}
flip = any(x["word_changes"] for rd_ in ("scorer", "keep") for c in ("B3_infraction", "m23") for x in q2[rd_]["contrasts"][c]["without_seed"].values())
judge(1787, SEC, "On the primary pool, leaving out one seed moves either contrast by at most 0.013 and changes neither word.",
      "P5: caption minus B3-infraction and minus m23 move by at most 0.013 without one seed, no word changes",
      ["On the primary pool, leaving out one seed moves either contrast by at most 0.013 and changes neither word."],
      f"largest move {max(mv.values()):.4f} ({max(mv, key=mv.get)}); a word changes: {flip}",
      jline(D49P, ["q2_leave_one_seed_out", "P5"]), round(max(mv.values()), 3) <= 0.013 and not flip,
      note="'On the primary pool' added by r56 (code audit r42 item 7: on P2 caption minus m23 moves up to 0.029)")

# ================================================================ Appendix E, D50 (1790-1793)
D50P = "results/h21/d50-h28-pair-influence/results.json"
D50 = load(D50P)
qb = D50["readings"]["keep"]["quantities"]["Q_b"]
s_d50a = "Post hoc (D50), the lead \"rests on a few pairs\", in its plan's fixed words: leaving out one of the 100 pairs keeps it between +0.013 and +0.031, but two FullyBlocked pairs hold up three quarters of it, and without three of that type's four pairs it is -0.034, mostly because one of behaviour's one-route groups then matches half of what is left of the unit."
s_d50b = "CustomObstacles' ten pairs pull both ways: six hold the lead up and four hold it down."
s_d50c = "These are points with the groups held fixed, without intervals."
D50PROT = "docs/research/experiments/d50-h28-pair-influence/protocol.md"
judge(1790, SEC, s_d50a, "outcome 'rests on a few pairs', the plan's fixed word (greedy size 2 or 3)",
      ['the lead "rests on a few pairs", in its plan\'s fixed words'], f"outcome {qb['outcome']!r}, greedy size {qb['greedy']['size']}",
      jline(D50P, ["readings", "keep", "quantities", "Q_b", "outcome"]) + f"; {tline(D50PROT, '**rests on a few pairs**')}",
      qb["outcome"] == "rests on a few pairs")
num(1790, SEC, s_d50a, "one of 100 pairs left out: lead between", ["100", "+0.013", "+0.031"],
    [D50["pool"]["pairs"], qb["without_spread"]["min"], qb["without_spread"]["max"]],
    jline(D50P, ["readings", "keep", "quantities", "Q_b", "without_spread", "min"]) + "; " + jline(D50P, ["pool", "pairs"]),
    needles=["leaving out one of the 100 pairs keeps it between", "+0.013 and +0.031"])
FB = sorted(p for p, v in D50["failing_pairs"].items() if "F2D_FullyBlocked" in v["failing_slice_units"])
top2 = qb["top_k"]["sets"]["2"]["pairs"]
judge(1791, SEC, s_d50a, "two FullyBlocked pairs hold up three quarters of the lead", ["two FullyBlocked pairs hold up three quarters of it"],
      f"top-2 set {top2}, share {qb['top_k']['shares']['2']:.3f}; FullyBlocked pairs with failing routes {FB}",
      jline(D50P, ["readings", "keep", "quantities", "Q_b", "top_k", "shares", "2"]),
      set(top2) <= set(FB) and abs(qb["top_k"]["shares"]["2"] - 0.75) < 0.125 / 2)
gr = qb["greedy"]
num(1791, SEC, s_d50a, "without three of FullyBlocked's four pairs (greedy set) the lead is", ["-0.034"], [gr["steps"][-1]["value"]],
    jline(D50P, ["readings", "keep", "quantities", "Q_b", "greedy", "steps"]),
    needles=["without three of that type's four pairs it is", "-0.034"],
    note=f"greedy set {gr['set']}, all in {FB}")
st2, st3 = gr["steps"][1]["rows"], gr["steps"][2]["rows"]
d_cap, d_b3 = st3["score:caption"] - st2["score:caption"], st3["score:B3_behaviour"] - st2["score:B3_behaviour"]
judge(1792, SEC, s_d50a, "mostly because behaviour's one-route group then matches half of what is left of FullyBlocked",
      ["mostly because one of behaviour's one-route groups then matches half of what is left of the unit"],
      f"last step: caption {d_cap:+.4f}, B3-behaviour {d_b3:+.4f} ({abs(d_b3) / (abs(d_b3) + abs(d_cap)):.0%} of the move); group 4 is one "
      "f2d-30 route, Jaccard 0.5 with the 2 routes left",
      jline(D50P, ["readings", "keep", "quantities", "Q_b", "greedy", "steps"]) + "; results/h21/d50-h28-pair-influence/report.md:11-13; "
      "results/h21/code-audit-20261225-r43.md:187", abs(d_b3) > abs(d_cap) and "matches half of them" in text("results/h21/d50-h28-pair-influence/report.md"))
co = D50["readings"]["keep"]["customobstacles"]["pairs"]
up, down = sum(v["Q_b"]["delta"] > 0 for v in co.values()), sum(v["Q_b"]["delta"] < 0 for v in co.values())
judge(1792, SEC, s_d50b, "CustomObstacles' ten pairs: six hold the lead up, four hold it down (delta = full - without)",
      ["CustomObstacles' ten", "pairs pull both ways: six hold the lead up and four hold it down."], f"{len(co)} pairs, {up} positive, {down} negative",
      jline(D50P, ["readings", "keep", "customobstacles", "pairs"]) + "; results/h21/d50-h28-pair-influence/run.py:199",
      (len(co), up, down) == (10, 6, 4))
quote(1793, SEC, s_d50c, "points with groups held fixed, no interval under any removal", [s_d50c],
      "results/h21/d50-h28-pair-influence/report.md", ["No interval was computed under any removal"])

# ================================================================ Appendix E, D51 (1795-1799)
D51P = "results/h21/d51-h28-pair-collapsed/results.json"
D51 = load(D51P)
pr = D51["readings"]["any/rank_averaged"]["contrasts"]
s_d51a = "Post hoc (D51), counted by distinct scenarios (slice and twin kept apart), the primary lead stays at +0.021 with a wider interval ([-0.049, 0.072]), \"position kept\" in its plan's words; the plan's headline, \"sign flips\", comes only from caption minus the infraction log, which moves from 0.000 to +0.004 [-0.030, 0.042]."
s_d51b = "FullyBlocked's term turns from +0.014 to -0.009, mostly because that one-route group of behaviour's then stands for one of the unit's four scenarios, and CustomObstacles' grows from +0.027 to +0.043, more than the whole lead."
D51PROT = "docs/research/experiments/d51-h28-pair-collapsed/protocol.md"
quote(1795, SEC, s_d51a, "distinct scenarios, slice and twin apart = the any-copy rule, the primary cell",
      ["counted by distinct scenarios (slice and twin kept apart)"], D51PROT,
      ["**Any-copy rule: primary.**", "a pair's slice and twin routes stay apart"])
b3 = pr["B3_behaviour"]
num(1795, SEC, s_d51a, "primary lead at pair level, interval", ["+0.021", "-0.049", "0.072"], b3["pair"][:3],
    jline(D51P, ["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "pair"]),
    needles=["the primary lead stays at +0.021 with a wider", "interval ([-0.049, 0.072])"])
judge(1795, SEC, s_d51a, "wider than the route-level interval", ["with a wider"],
      f"width {b3['pair'][2] - b3['pair'][1]:.4f} against route {b3['route'][2] - b3['route'][1]:.4f}",
      jline(D51P, ["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "route"]),
      b3["pair"][2] - b3["pair"][1] > b3["route"][2] - b3["route"][1])
judge(1796, SEC, s_d51a, "'position kept' for the lead", ['"position kept" in its plan\'s words'], b3["description"],
      jline(D51P, ["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "description"]) + f"; {tline(D51PROT, 'position kept')}",
      b3["description"] == "position kept")
hl = D51["readings"]["any/rank_averaged"]["headline"]
flips = [c for c, v in pr.items() if v["description"] == "sign flips"]
judge(1796, SEC, s_d51a, "headline 'sign flips' comes only from caption minus B3-infraction",
      ['the plan\'s headline, "sign flips", comes only from caption', "minus the infraction log"],
      f"headline {hl!r}; contrasts with 'sign flips': {flips}; others {[(c, v['description']) for c, v in pr.items() if c not in flips]}",
      jline(D51P, ["readings", "any/rank_averaged", "headline"]) + f"; {tline(D51PROT, '**Headline for the cell:**')}",
      hl == "sign flips" and flips == ["B3_infraction"])
inf = pr["B3_infraction"]
num(1797, SEC, s_d51a, "caption minus B3-infraction: route point, pair point and interval", ["0.000", "+0.004", "-0.030", "0.042"],
    [inf["route"][0], *inf["pair"][:3]], jline(D51P, ["readings", "any/rank_averaged", "contrasts", "B3_infraction", "pair"]),
    needles=["which moves from 0.000 to +0.004 [-0.030, 0.042]"], note="route point -0.000169 prints as 0.000")
ut = {c: D51["cells"][c]["rank_averaged"]["contrasts"]["B3_behaviour"]["unit_terms"] for c in ("route", "any")}
num(1797, SEC, s_d51b, "FullyBlocked's term, route to any-copy", ["+0.014", "-0.009"],
    [ut["route"]["F2D_FullyBlocked"], ut["any"]["F2D_FullyBlocked"]],
    jline(D51P, ["cells", "any", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_FullyBlocked"]) + "; " +
    jline(D51P, ["cells", "route", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_FullyBlocked"]),
    needles=["FullyBlocked's term turns from +0.014 to -0.009"])
fg = D51["focus_groups"]["F2D_FullyBlocked"]["any"]["rows"]["B3_behaviour"][0]
nfail = D51["pool"]["failing_items_per_unit"]["any"]["F2D_FullyBlocked"]
D51R = "results/h21/d51-h28-pair-collapsed/report.md"
judge(1798, SEC, s_d51b, "mostly because behaviour's one-route group then stands for one of the unit's four scenarios",
      ["mostly because that one-route group of behaviour's then stands for one of the unit's four scenarios"],
      f"group 4 is {fg[3][0]} item with Jaccard {fg[3][1]}; FullyBlocked failing items {nfail}; behaviour 0.062 to 0.192, caption 0.159 "
      "to 0.129, so 0.130 of the 0.160 move is behaviour's", jline(D51P, ["focus_groups", "F2D_FullyBlocked", "any"]) + "; " +
      tline(D51R, "So B3-behaviour's FullyBlocked score rises from 0.062 to 0.192"),
      fg[3][0] == 1 and abs(fg[3][1] - 1 / nfail) < 1e-12 and nfail == 4)
num(1798, SEC, s_d51b, "CustomObstacles' term, route to any-copy, more than the whole lead", ["+0.027", "+0.043"],
    [ut["route"]["F2D_CustomObstacles"], ut["any"]["F2D_CustomObstacles"]],
    jline(D51P, ["cells", "any", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_CustomObstacles"]),
    needles=["CustomObstacles' grows", "from +0.027 to +0.043, more than the whole lead."],
    note=f"more than the lead: {ut['any']['F2D_CustomObstacles']:.4f} > {b3['pair'][0]:.4f}")

# ================================================================ Appendix E, code audit r44 on D51 (1801-1803)
R44P = "results/h21/code-audit-20261225-r44/score.json"
R44 = load(R44P)["extras"]
s_r44a = "The caption's terms come from its two middle runs of six, which change between the two ways of counting; with the route level's two kept, the terms are -0.011 and +0.035 (code audit)."
s_r44b = "On top-10 the lead stays above 0 unless slice and twin are merged as well (+0.087 [-0.023, 0.172])."
mr = R44["caption_middle_runs"]
judge(1801, SEC, s_r44a, "the caption's per-unit score is the mean of its two middle runs of six; they differ by counting rule",
      ["The caption's terms come from its two middle runs of six, which change between the two ways of counting"],
      f"middle runs {mr}", jline(R44P, ["extras", "caption_middle_runs"]) + "; results/h21/code-audit-20261225-r44.md:22",
      mr["route"] != mr["any"] and len(mr["route"]) == 2)
rk = R44["route_middle_runs_kept"]
num(1802, SEC, s_r44a, "with runs 3 and 6 kept at pair level: FullyBlocked and CustomObstacles terms (code audit r44)", ["-0.011", "+0.035"],
    [rk["units"]["F2D_FullyBlocked"]["term"], rk["units"]["F2D_CustomObstacles"]["term"]],
    jline(R44P, ["extras", "route_middle_runs_kept", "units", "F2D_FullyBlocked", "term"]) + ", :" +
    jline(R44P, ["extras", "route_middle_runs_kept", "units", "F2D_CustomObstacles", "term"]).split(":")[-1],
    needles=["two kept, the terms are -0.011 and +0.035 (code audit)"], note="order as in the sentence before: FullyBlocked, CustomObstacles")
top = {c: D51["readings"][f"{c}/top10"]["contrasts"]["B3_behaviour"] for c in ("any", "majority", "merged")}
words10 = {c: v["pair"][3] for c, v in top.items()} | {"route": top["any"]["route"][3]}
num(1802, SEC, s_r44b, "top-10 lead with slice and twin merged", ["+0.087", "-0.023", "0.172"], top["merged"]["pair"][:3],
    jline(D51P, ["readings", "merged/top10", "contrasts", "B3_behaviour", "pair"]), needles=["(+0.087 [-0.023, 0.172])"])
judge(1802, SEC, s_r44b, "on top-10 the lead stays above 0 under every other counting", ["On top-10 the lead stays above 0 unless slice and twin are merged as well"],
      str(words10), jline(D51P, ["readings", "any/top10", "contrasts", "B3_behaviour", "pair"]) + "; " +
      jline(D51P, ["readings", "majority/top10", "contrasts", "B3_behaviour", "pair"]),
      words10 == {"any": "above 0", "majority": "above 0", "merged": "includes 0", "route": "above 0"})

# ================================================================ Appendix G, Timeline, checklist
s_g = "The 52 post hoc checks reported here, at least eight more of the dev pool and fresh seeds that are not, H27b's descriptive readings and its recount, and H28's secondary, order-free and group-order readings and audits' rereadings of D46 to D49 add more."
judge(2298, SG, s_g, "52 reported", ["The 52 post hoc checks reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(2298, SG, s_g, "at least eight more not reported", ["at least eight more of the dev pool and fresh seeds that are not"],
      UNREP_VALUE, COUNT_SRC, N_UNREPORTED >= 8, "counted")
AUD = {"D46": ("r38", "results/h21/code-audit-20261224-r38.md", "(code audit, post hoc)", "first ten groups instead gives"),
       "D47": ("r41", "results/h21/code-audit-20261224-r41.md", "(code audit, post hoc)", "found each statement here the same"),
       "D48": ("r40", "results/h21/code-audit-20261224-r40.md", "(code audit, post hoc)", "three of six bootstrap seeds"),
       "D49": ("r42", "results/h21/code-audit-20261224-r42.md", "code audit", "six of twelve bootstrap seeds")}
aud_lines = {}
for k, (r, p, mark, words_) in AUD.items():
    ln = [n for n in PRINTED if words_ in norm(TEX[n - 1]) and mark in " ".join(t for _, t in window(n, 2))]
    aud_lines[k] = (r, ln[:1], (ROOT / p).exists() and not (ROOT / p.replace(".md", "/protocol.md")).exists())
judge(2298, SG, s_g, "audits' rereadings of D46 to D49 are printed (and none has a protocol, so none is counted)",
      ["audits' rereadings of D46 to D49 add more"], "; ".join(f"{k}: {r} at main.tex:{ln}" for k, (r, ln, _) in aud_lines.items()),
      "results/h21/code-audit-20261224-r{38,41,40,42}.md:1", all(ln and ok for _, ln, ok in aud_lines.values()), "counted",
      "r44 (D51) prints points, not intervals, so it adds none to this item's list (r58's tag)")
d52_day = ORDER["d52-h28-seed-count"]
judge(2560, STL, "2026-12-25 & 52 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount",
      "row dated 2026-12-25, when the count reached 52 (D52's results)", ["2026-12-25 & 52 reported post hoc checks"],
      f"{COUNT_VALUE}; D52 results 4930e044 {first('results/h21/d52-h28-seed-count/results.json')[1]}",
      COUNT_SRC + "; git log results/h21/d52-h28-seed-count/results.json",
      COUNT_OK and first("results/h21/d52-h28-seed-count/results.json")[1].startswith("2026-12-25"), "counted")
s_ck = "The 42 final intervals, those of the 52 reported post hoc checks and at least eight unreported ones, H27b's and H28's are not corrected for each other (Section 6)."
judge(2696, SCL, s_ck, "52 reported and at least eight unreported", ["those of the 52 reported post hoc checks and at least eight unreported ones"],
      f"{COUNT_VALUE}; {UNREP_VALUE}", COUNT_SRC, COUNT_OK and N_UNREPORTED >= 8, "counted")

# ================================================================ coverage: every changed printed line has a row
diff = git("diff", "-U0", F5, BASE, "--", TEXFILE)
CHANGED, cur = [], 0
for ln in diff.splitlines():
    h = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", ln)
    if h:
        cur = int(h.group(1))
        continue
    if ln.startswith("+") and not ln.startswith("+++"):
        body = ln[1:]
        if body.strip() and not body.lstrip().startswith("%"):
            CHANGED.append(cur)
        cur += 1
LAYOUT = {1785: "'$[-0.016, 0.080]$).' is the end of an unchanged D49 sentence; r56 moved the next sentence to its own line"}
uncovered = [n for n in CHANGED if n not in COVERED and n not in LAYOUT]

# ================================================================ fixes: wrong phrase in BASE, gone from the tree, fix tagged
FIXES = [(1770, "with the same pairs\nresampled at every size.",
          "with the same pairs resampled at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30).",
          "fact check 2026-12-26 (F7)")]
fix_state = []
base_txt = "\n".join(TEX)
for line, wrong, fixed, tag in FIXES:
    wrong_flat = re.sub(r"\s+", " ", wrong)
    fix_state.append((line, wrong_flat in re.sub(r"\s+", " ", base_txt), wrong_flat not in re.sub(r"\s+", " ", WORK_PRINTED),
                      re.sub(r"\s+", " ", fixed) in re.sub(r"\s+", " ", WORK_PRINTED), tag in WORK))

# ================================================================ write and report
HEAD = ["id", "section", "main.tex line at " + BASE, "sentence", "claim", "printed", "source value", "source file:line",
        "verdict", "method", "note"]
with OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(HEAD) + "\n")
    for i, r in enumerate(rows, 1):
        f.write("\t".join([f"C{i:03d}", r[1], f"main.tex:{r[0]}", *[str(x).replace("\t", " ").replace("\n", " ") for x in r[2:]]]) + "\n")

count = {v: sum(r[7] == v for r in rows) for v in ("S", "W", "U")}
print(f"base {BASE}; F5 {F5}; claims {len(rows)}: S {count['S']}, W {count['W']}, U {count['U']}")
for sec in (S42, S61, SEC, SG, STL, SCL):
    sel = [r for r in rows if r[1] == sec]
    print(f"  {sec}: {len(sel)} claims, S {sum(r[7] == 'S' for r in sel)}, W {sum(r[7] == 'W' for r in sel)}, U {sum(r[7] == 'U' for r in sel)}")
print("count:", COUNT_VALUE)
print("unreported:", UNREP_VALUE, {k: v for k, v in EIGHT_STATE.items()})
print("order:", ORDER_VALUE)
print(f"changed printed lines {len(CHANGED)}: {CHANGED}")
print(f"covered by a row {len([n for n in CHANGED if n in COVERED])}, layout {sorted(LAYOUT)}, uncovered {uncovered}")
for r in rows:
    if r[7] != "S":
        print(f"{r[7]} main.tex:{r[0]} {r[3]} | printed {r[4]!r} | source {r[5]} | {r[6]}")
for line, in_base, gone, fixed, tagged in fix_state:
    print(f"fix main.tex:{line}: wrong phrase in base {in_base}, gone from tree {gone}, fix present {fixed}, tag present {tagged}")
fails = LINE_ERRORS + ([f"uncovered {uncovered}"] if uncovered else []) + \
    [f"fix {f[0]} not applied" for f in fix_state if not all(f[1:])] + ([] if EIGHT_OK else ["r54's eight changed"])
for e in fails:
    print("FAIL", e)
sys.exit(1 if fails else 0)
