"""F8 fact check: every printed sentence of docs/mock-paper/neurips/main.tex added or changed after fact check F7.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261226-f8/recount.py

F7 judged main.tex at c758ef60 and landed its one fix as 0a23a05a. The task names 7dd4cda4 (F7's merge) as the start, but
review r59 (417e4111, D53) and audit M1 (8559ec64, "three looks") landed between c758ef60 and 7dd4cda4, so F7 never judged
them. The range here is therefore PREV = 0a23a05a to BASE = origin/main: reviews r59, r60 and r61, M1 and cite audit r46.
Reads main.tex at BASE with git show, so line numbers stay fixed while the working tree is edited. Every claim asserts that
its printed needles are on the named line or the next two printed lines. Each value is read from the committed file the claim
rests on; nothing is rerun. The look ledger that the mock cites (code audit r47's 19 rows plus review r61's row for D54) is
recounted row by row: git order of each commit, and each row's locked-cell and above-0 interval read from its source.
A coverage check lists every changed printed line that no row reaches. Writes claims.tsv and ledger.tsv beside this file.
It opens nothing under gaps/sealed/, no UniAD file and nothing under docs/paper/.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "6bd5d045"
PREV = "0a23a05a"
TEXFILE = "docs/mock-paper/neurips/main.tex"
OUT = Path(__file__).with_name("claims.tsv")
LEDGER_OUT = Path(__file__).with_name("ledger.tsv")
rows, LINE_ERRORS, COVERED = [], [], set()


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


TEX = git("show", f"{BASE}:{TEXFILE}").splitlines()
WORK = (ROOT / TEXFILE).read_text(encoding="utf-8")
WORK_PRINTED = "\n".join(t for t in WORK.splitlines() if not t.lstrip().startswith("%"))
PRINTED = [i + 1 for i, t in enumerate(TEX) if t.strip() and not t.lstrip().startswith("%")]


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
        starts.append((len(joined), n, len(t)))
        joined += t + " "
    for needle in needles:
        k = joined.find(needle)
        if k < 0:
            LINE_ERRORS.append(f"main.tex:{line} does not show {needle!r}: {joined[:160]}")
            continue
        COVERED.update(n for s, n, ln in starts if s <= k + len(needle) and s + ln >= k)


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
    """file:line where words start (whitespace-normalised; the words may run onto later lines)."""
    lines = text(path).splitlines()
    for i, t in enumerate(lines, 1):
        if words in re.sub(r"\s+", " ", t):
            return f"{path}:{i}"
    for i in range(len(lines)):
        joined = re.sub(r"\s+", " ", " ".join(lines[i:i + 4]))
        if words in joined and words not in re.sub(r"\s+", " ", " ".join(lines[i + 1:i + 4])):
            return f"{path}:{i + 1}"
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


def judge(line, sec, sentence, claim, needles, value, source, ok, method="read", note=""):
    on_line(line, needles)
    add(line, sec, sentence, claim, needles[0], value, source, "S" if ok else "W", method, note)


def quote(line, sec, sentence, claim, needles, src, words, note=""):
    t = re.sub(r"\s+", " ", text(src))
    missing = [w for w in words if w not in t]
    on_line(line, needles)
    where = tline(src, words[0][:60]) if not missing else src
    add(line, sec, sentence, claim, needles[0], f"quotes {words[0][:70]!r}" if not missing else f"lacks {missing}", where,
        "S" if not missing else "U", "quoted", note)


def iv(x):
    return [x["point"] if "point" in x else x["delta"], *x["interval"]]


def ends(s):
    """the two ends of the last bracketed interval in a string such as '+0.023 [-0.014, 0.067]'."""
    lo, hi = re.findall(r"\[\s*([-+]?[\d.]+),\s*([-+]?[\d.]+)\]", s)[-1]
    return float(lo), float(hi)


def word(lo, hi):
    return "above 0" if lo > 0 else "below 0" if hi < 0 else "includes 0"


def when(sha):
    return git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", sha).strip()


def first(path, fmt="%h %ad"):
    out = git("log", "--reverse", f"--format={fmt}", "--date=format:%Y-%m-%d %H:%M:%S", BASE, "--", path).split("\n")[0]
    return out.split(" ", 1)


def alone(sha):
    return len([x for x in git("show", "--name-only", "--format=", sha).split("\n") if x.strip()]) == 1


def touches(sha, prefix):
    return any(x.startswith(prefix) for x in git("show", "--name-only", "--format=", sha).split("\n"))


# ================================================================ the post hoc count: 54 reported, at least eight not
# F5 (part R) recounted 49; F7 rechecked D50 to D52 (52). Reviews r59 and r61 add D53 and D54. Each must have a protocol
# committed alone before its code, and each must be named on a printed line.
FOLDERS_TAG = next(t for t in TEX if "and results/h27/fixed-units = 42" in t)
LISTED = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 42", FOLDERS_TAG).group(1).split(", ")
PROTOCOL = {f: f"results/h21/{f}/protocol.md" for f in LISTED}
PROTOCOL["fixed-units"] = "results/h27/fixed-units/protocol.md"
PROTOCOL.update({"h27b-pca-solver": "results/h21/h27b-pca-solver/protocol.md",
                 "unit-reliance": "results/h21/unit-reliance/protocol.md",
                 "H28 second round": "docs/research/experiments/h28-fresh-captions/second-round.md"})
D_FOLDERS = ["d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals",
             "d50-h28-pair-influence", "d51-h28-pair-collapsed", "d52-h28-seed-count", "d53-h28-run-count",
             "d54-h28-size-null"]
for d in D_FOLDERS:
    PROTOCOL[d] = f"docs/research/experiments/{d}/protocol.md"
BOOKKEEPING = re.compile(r"\d+ -> \d+|= 42 \(|uncounted|not counted|recounted here from the tags")


def named(key):
    needle = {"H28 second round": "second-round.md", "fixed-units": "results/h27/fixed-units"}.get(key, f"results/h21/{key}")
    tags = [i + 1 for i, t in enumerate(TEX) if needle in t and not BOOKKEEPING.search(t)]
    if key.startswith("d5"):  # D50-D54 are named in print as "Post hoc (D5x)"
        tags += [n for n in PRINTED if f"Post hoc (D{key[1:3]})" in TEX[n - 1]]
    return tags


present = {k: (ROOT / p).exists() for k, p in PROTOCOL.items()}
unnamed = [k for k in PROTOCOL if not named(k)]
N_REPORTED = len(PROTOCOL)
R54 = next(t for t in TEX if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
eight_txt = R54.split("are not counted:")[1].split("; also uncounted")[0]
EIGHT = [x.strip() for x in re.split(r",| and ", re.sub(r"\s*\([^)]*\)", "", eight_txt)) if x.strip()]
EIGHT_STATE = {f: (ROOT / f"results/h21/{f}/protocol.md").exists() and f not in PROTOCOL
               and not any(f in TEX[n - 1] for n in PRINTED) for f in EIGHT}
D55 = "docs/research/experiments/d55-h28-rival-size-null/protocol.md"
D55_UNPRINTED = (ROOT / D55).exists() and not any("D55" in TEX[n - 1] or "d55-" in TEX[n - 1] for n in PRINTED)
N_UNREPORTED = sum(EIGHT_STATE.values()) + D55_UNPRINTED
NEW_PROTOCOLS = [x for x in git("log", "--since=2026-12-24 18:00 -0800", "--diff-filter=A", "--name-only", "--format=",
                                BASE, "--", "*protocol.md").split("\n") if x.strip()]
COUNT_OK = len(LISTED) == 41 and N_REPORTED == 54 and all(present.values()) and not unnamed and len(EIGHT) == 8
COUNT_VALUE = (f"{N_REPORTED} reported ({len(LISTED)} listed + fixed-units + D44, D45, H28 round 2 + D46-D54; protocols "
               f"present {all(present.values())}; unnamed {unnamed})")
UNREP_VALUE = (f"{sum(EIGHT_STATE.values())} of r54's {len(EIGHT)} still unprinted with protocols; D55 (protocol 83e6b9a6, "
               f"2026-12-26 12:58 PT) unprinted {D55_UNPRINTED}; so {N_UNREPORTED} unreported; protocols added since "
               f"2026-12-24 18:00 PT: {sorted(p.split('/')[3][:3] for p in NEW_PROTOCOLS)}")
tag_line = next(i + 1 for i, t in enumerate(TEX) if "and results/h27/fixed-units = 42" in t)
r54_line = next(i + 1 for i, t in enumerate(TEX) if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
COUNT_SRC = (f"main.tex:{tag_line} (folder tag), main.tex:{r54_line} (r54's eight); protocol files; "
             f"docs/research/experiments/d5{{3,4}}-*/protocol.md:1")

H28_SHA, H28_AT = first("results/h28/read-s27-31.json")
ORDER = {}
for d in D_FOLDERS:
    psha, pat = first(f"docs/research/experiments/{d}/protocol.md")
    rsha, rat = first(f"results/h21/{d}/run.py")
    ORDER[d] = (psha, pat, alone(psha), rsha, rat, (ROOT / f"results/h21/{d}/report.md").exists())
ORDER_OK = all(p > H28_AT and a and r > p and rep for _, p, a, _, r, rep in ORDER.values())
ORDER_VALUE = f"H28 result {H28_SHA} {H28_AT}; " + "; ".join(
    f"{d[:3]} protocol {p} {pt[5:16]} alone {a}, run.py {r} {rt[5:16]}, report {rep}" for d, (p, pt, a, r, rt, rep) in ORDER.items())
descr = {d: "descriptive" in text(f"docs/research/experiments/{d}/protocol.md")[:600].lower() for d in D_FOLDERS[7:]}

S42, S61, SEC, SG, STL, SCL = "Section 4.2", "Section 6", "App. E, H28", "App. G", "App. H (Timeline)", "Checklist 7"
L725 = next(n for n in PRINTED if "dev-pool and fresh-seed" in TEX[n - 1])
judge(L725, S42, "So are Section 6's 54 dev-pool and fresh-seed checks, none corrected.",
      "54 dev-pool and fresh-seed post hoc checks reported", ["54 dev-pool and fresh-seed checks"], COUNT_VALUE, COUNT_SRC,
      COUNT_OK, "counted")
judge(L725, S42, "So are Section 6's 54 dev-pool and fresh-seed checks, none corrected.",
      "none corrected: D53 makes no correction, D54 is not a significance test and puts no interval on a contrast",
      ["none corrected"], "each protocol says so",
      tline("docs/research/experiments/d53-h28-run-count/protocol.md", "no correction is made") + "; " +
      tline("docs/research/experiments/d54-h28-size-null/protocol.md", "It is not a significance test"), True, "quoted",
      "D46-D52 and the 45 before them: F5 and F7 (unchanged words)")
L1153 = next(n for n in PRINTED if "reported here and at least eight not" in TEX[n - 1])
s_s6 = "Post hoc checks add more, all descriptive: 54 reported here and at least eight not."
judge(L1153, S61, s_s6, "54 reported here", ["54 reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L1153, S61, s_s6, "at least eight not reported", ["at least eight not"], UNREP_VALUE, COUNT_SRC + f"; {D55}:1",
      N_UNREPORTED >= 8, "counted", "r62 prints D55 in parallel")
judge(L1153, S61, s_s6, "all descriptive: D53 and D54 say descriptive in their protocol headers", ["54 reported here"],
      str(descr), "docs/research/experiments/d5{3,4}-*/protocol.md:3", all(descr.values()), "quoted",
      "the 52 before them: F5 part R and F7")

# ================================================================ Appendix E, H28's secondary pool: r42's rereading is post hoc
H28S = load("results/h28/read-s30-31.json")
s_747 = ("...or without FullyBlocked (+0.054 [-0.002, 0.119], whose lower end is above 0 in six of twelve bootstrap seeds, "
         "code audit, post hoc), and, post hoc, with the five-seed groups and units (+0.003 [...])")
num(1747, SEC, s_747, "seeds 30+31 without FullyBlocked", ["+0.054", "-0.002", "0.119"],
    iv(H28S["without_unit"]["F2D_FullyBlocked"]),
    jline("results/h28/read-s30-31.json", ["without_unit", "F2D_FullyBlocked", "delta"]), note="unchanged numbers, re-read")
r42_sha = "072733b0"
judge(1747, SEC, s_747, "r42's twelve-stream rereading was made after H28's locked read (so post hoc)",
      ["six of twelve bootstrap seeds, code audit, post hoc)"], f"r42 {r42_sha} {when(r42_sha)} after {H28_SHA} {H28_AT}",
      "git log; results/h21/code-audit-20261226-r47/ledger.tsv:14", when(r42_sha) > H28_AT, "git",
      "six of twelve: F7 C008, words unchanged")

# ================================================================ the look ledger (r47's 19 rows + r61's D54 row), row by row
# Each entry: (id, look, protocol commit or None, first number commit, locked cell source or None, above-0 source or None).
# A source is (file, words): the words are found in the file, their first bracketed interval is parsed, and its word is
# recomputed from the two ends. A callable source returns (value text, file:line, ok) from a results.json.
D46P, D49P, D51P, D52P, D53P, D54P = (f"results/h21/{d}/results.json" for d in (
    "d46-h28-seeds-units", "d49-h28-other-rivals", "d51-h28-pair-collapsed", "d52-h28-seed-count", "d53-h28-run-count",
    "d54-h28-size-null"))
D46, D49, D51, D52, D53, D54 = (load(p) for p in (D46P, D49P, D51P, D52P, D53P, D54P))
R42C = "results/h21/code-audit-20261224-r42/compare.txt"


def d46_loso():
    w = {s: v["round1"]["word"] for s, v in D46["q1_leave_one_seed_out"]["P5"]["without_seed"].items()}
    return f"P5 leave one seed out {w}", jline(D46P, ["q1_leave_one_seed_out", "P5", "without_seed"]), set(w.values()) == {"includes 0"}


def d49_loso():
    w = {s: v["word"] for s, v in D49["q2_leave_one_seed_out"]["P5"]["scorer"]["contrasts"]["B3_behaviour"]["without_seed"].items()}
    return f"P5 caption minus B3-behaviour, leave one seed out {w}", jline(
        D49P, ["q2_leave_one_seed_out", "P5", "scorer", "contrasts", "B3_behaviour"]), set(w.values()) == {"includes 0"}


def r42_streams():
    t = text(R42C).splitlines()
    a = next(i for i, x in enumerate(t) if x.startswith("interval words that differ from seed 0, second"))
    b = next(i for i, x in enumerate(t) if x.startswith("ends whose sign"))
    changed = [x.strip().split(":")[0] for x in t[a + 1:b] if x.startswith("  ")]
    hit = [c for c in changed if c.startswith("P5/q2") and "B3_behaviour" in c]
    return (f"cells whose word differs on seed 42 or seeds 1-10: {changed}; none is a P5 leave-one-seed-out B3-behaviour cell"), \
        f"{R42C}:{a + 1}-{b}", not hit


def d51_cell():
    c = D51["readings"]["any/rank_averaged"]["contrasts"]["B3_behaviour"]["pair"]
    return f"{c[0]:+.4f} [{c[1]:.4f}, {c[2]:.4f}] {c[3]}", jline(D51P, ["readings", "any/rank_averaged", "contrasts",
                                                                     "B3_behaviour", "pair"]), c[3] == "includes 0"


def d52_cell():
    cells = [s["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for s in D52["subsets"].values()]
    return f"{cells.count('includes 0')} of {len(cells)} subsets include 0", jline(D52P, ["subsets"]), cells.count("includes 0") == 31


def d53_cell():
    runs = [D53["per_run"][str(r)]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for r in range(6)]
    subs = [v["minus"]["B3_behaviour"]["word"] for v in D53["subsets"]["rank_averaged"].values()]
    return (f"runs {runs.count('includes 0')} of 6 and subsets {subs.count('includes 0')} of {len(subs)} include 0",
            jline(D53P, ["subsets", "rank_averaged"]), runs.count("includes 0") == 6 and subs.count("includes 0") == 63)


def d53_above():
    t = {r: D53["per_run"][str(r)]["top10"]["minus"]["B3_behaviour"] for r in range(6)}
    up = [r for r, c in t.items() if c["word"] == "above 0"]
    return f"top-10, runs {up} alone above 0 (run 0 {t[0]['delta']:+.4f} [{t[0]['interval'][0]:.4f}, {t[0]['interval'][1]:.4f}])", \
        jline(D53P, ["per_run", "0", "top10", "minus", "B3_behaviour"]), up == [0, 1, 2, 3]


def d54_cell():
    g, r = D54["gate"]["lead"], load("results/h28/read-s27-31.json")["caption_minus"]["B3_behaviour"]
    same = abs(g["delta"] - r["delta"]) < 1e-9 and all(abs(a - b) < 1e-9 for a, b in zip(g["interval"], r["interval"]))
    return (f"gate lead {g['delta']:+.4f} [{g['interval'][0]:.4f}, {g['interval'][1]:.4f}] equals the stored locked cell "
            f"{same}: a recount, not a new interval"), jline(D54P, ["gate", "lead"]), same


def d54_above():
    keys = set(D54["readings"]["rank_averaged"])
    return (f"no interval on a caption contrast: readings hold {sorted(keys)}"), jline(D54P, ["readings", "rank_averaged"]), \
        not any("interval" in json.dumps(D54["readings"][m]) for m in ("rank_averaged", "top10"))


H28R, CHK = "results/h28/report.md", "results/h28/check.md"
R37, R38, R40, R41 = (f"results/h21/code-audit-202612{s}.md" for s in ("24-r37", "24-r38", "24-r40", "24-r41"))
LEDGER = [
    (1, "H28 second set of descriptions", "be847861", "1f275c3a", "other", (H28R, "| Seeds 27 to 31 | +0.021 [-0.027, 0.062] | +0.023 [-0.014, 0.067]"),
     (H28R, "| Seeds 30 and 31 | +0.056 [0.013, 0.111] | +0.046 [0.002, 0.101]"), "one of the pool's two parts (P2, round 2)"),
    (2, "H28 order-free score (top-10)", None, "1f275c3a", "none: another metric", None,
     (H28R, "| Seeds 27 to 31 | +0.106 [0.033, 0.174]"), "another metric (top-10)"),
    (3, "H28 recount, other draws (600, seed 7)", None, "1f275c3a", "plain", (H28R, "gives the same scores and +0.021 [-0.024, 0.060]"),
     (H28R, "and +0.056 [0.016, 0.110]"), "one of the pool's two parts (P2)"),
    (4, "H28 order check and its own recount", None, "92ed9667", "plain", (CHK, "[-0.022, 0.061]"),
     (CHK, "[0.017, 0.109]"), "one of the pool's two parts (P2)"),
    (5, "code audit r37 (reverse tie order)", None, "bd088ec0", "plain", (R37, "the leads are +0.016 [-0.029, 0.059]"),
     (R37, "+0.045 [0.005, 0.097]"), "one of the pool's two parts (P2, reverse ties)"),
    (6, "D46 seeds and units", "5d733478", "23845874", "plain", d46_loso,
     ("results/h21/d46-h28-seeds-units/report.md", "| CustomObstacles | 0.352 | 0.163 | +0.027 [0.008, 0.053]"),
     "a unit's term (CustomObstacles share)"),
    (7, "code audit r38 of D46", None, "e2656969", "plain", (R38, "Under the keep reading -0.009 to +0.006, all include 0"),
     (R38, "(+0.074 [0.011, 0.166]"), "one seed (seed 29 alone, P3 groups)"),
    (8, "D47 inside CustomObstacles", "0e5bb005", "ded51e37", "plain",
     ("results/h21/d47-customobstacles-share/report.md", "No single-pair removal changes the word of the share or of the lead in round 1"),
     ("results/h21/d47-customobstacles-share/report.md", "| P5 | 1 | +0.027 [0.008, 0.053] |"), "a unit's term (CustomObstacles share)"),
    (9, "code audit r41 of D47", None, "e6cc3050", "none new", None, (R41, "(rebuilt P2: +0.042 [0.009, 0.074]"),
     "a unit's term on one part (rebuilt P2 share)"),
    (10, "D48 metric, interval and tie order", "ff9cc553", "358e022a", "plain",
     ("results/h21/d48-h28-metric-interval/report.md", "on P5 the locked metric gives `not_shown` under every method, tie order and bootstrap seed"),
     ("results/h21/d48-h28-metric-interval/report.md", "| P5 | top-1 | +0.014 [-0.015, +0.034] | +0.035 [+0.001, +0.060]"),
     "another rival and metric (top-1 minus B3-infraction); also top-10"),
    (11, "code audit r40 of D48", None, "8368ef0c", "plain", (R40, "The locked P5 cell stays `not_shown`"),
     (R40, "the other five streams put that end at +0.0002 to +0.0017"),
     "another rival (top-1 minus B3-infraction, two-stage method 3b, on its five new streams)"),
    (12, "D49 other rivals", "fb468311", "2ffed6ba", "plain", d49_loso,
     ("results/h21/d49-h28-other-rivals/report.md", "| PedestriansOnRoad | +0.070 [0.012, 0.143] above 0"),
     "another rival (minus m23, without PedestriansOnRoad, P2 +0.112 [0.040, 0.186])"),
    (13, "code audit r42 of D49", None, "072733b0", "plain", r42_streams,
     (R42C, "seed 42 [+0.00073, +0.11792] above 0"), "one of the pool's two parts (P2 without FullyBlocked, seed 42)"),
    (14, "D50 single pairs", "e1da2892", "3f485c71", "none: points", None, None, ""),
    (15, "code audit r43 of D50", None, "eaafbf5d", "none: points", None, None, ""),
    (16, "D51 seed copies counted once", "63a1934e", "aa63d33e", "plain", d51_cell,
     ("results/h21/d51-h28-pair-collapsed/report.md", "| any, top-10 | B3-behaviour | +0.1061 [+0.0335, +0.1736] | +0.1286 [+0.0235, +0.2010]"),
     "another metric (top-10, any-copy)"),
    (17, "code audit r44 of D51", None, "d7110a21", "none: points", None, None, ""),
    (18, "D52 every seed subset", "273598c3", "4930e044", "plain", d52_cell,
     ("results/h21/d52-h28-seed-count/report.md", "Its caption minus B3-behaviour is above 0 on 27 of 31 subsets"),
     "another metric (top-10) on seed subsets"),
    (19, "D53 each grouping run", "4e1aa9bb", "2cc220d7", "plain", d53_cell, d53_above, "another metric (top-10), one run"),
    (20, "D54 size-matched null", "2e25a8c4", "da0e3923", "plain", d54_cell, d54_above, ""),
]
R44S = "results/h21/code-audit-20261225-r44/score.json"


def r44_points():
    kept = load(R44S)["extras"]["route_middle_runs_kept"]
    return "pair-level terms with the route level's middle runs: points, no interval key", \
        jline(R44S, ["extras", "route_middle_runs_kept"]), "interval" not in json.dumps(kept)


# where a row has no locked cell or no above-0 interval, the file that shows it computed none
NONE_SRC = {
    2: ("results/h28/report.md", "`order_free.py` scores the best match among all ten groups, whatever their order"),
    9: ("results/h21/code-audit-20261226-r47/ledger.tsv", "rebuilt reading in the subset search none new"),
    14: ("results/h21/d50-h28-pair-influence/report.md", "No interval was computed under any removal"),
    15: ("results/h21/code-audit-20261225-r43.md", "| No interval under removal | `:79` | none computed | **match** |"),
    17: r44_points,
}
R47 = {r["id"]: r for r in csv.DictReader(open(ROOT / "results/h21/code-audit-20261226-r47/ledger.tsv", encoding="utf-8"),
                                            delimiter="\t")}
ledger_rows, LEDGER_FAIL = [], []


def read_source(src):
    if src is None:
        return None, "", None
    if callable(src):
        v, where, ok = src()
        return ok, where, v
    path, words = src
    where = tline(path, words)
    if "[" in words:
        lo, hi = ends(words)
        return word(lo, hi), where, words
    return True, where, words


for lid, look, psha, nsha, cell_kind, cell_src, up_src, kind in LEDGER:
    nat = when(nsha)
    after = nat > H28_AT
    plan_ok = psha is None or (when(psha) < nat and alone(psha))
    cell, cell_where, cell_val = read_source(cell_src) if cell_kind == "plain" or cell_kind == "other" else (None, "", cell_kind)
    if lid == 20:
        cell, cell_where, cell_val = read_source(cell_src)
        cell = None if cell else "differs"   # D54's gate reproduces the locked cell: a recount, so no locked cell of its own
    up, up_where, up_val = read_source(up_src) if up_src else (None, "", "none")
    if lid == 20:
        up = None if up else "has an interval"
    if lid in NONE_SRC:
        ok_none, where_none, val_none = read_source(NONE_SRC[lid])
        if cell is None:
            cell_where, cell_val = where_none, f"none: {val_none}"
        if up is None:
            up_where, up_val = where_none, f"none: {val_none}"
    locked = "includes 0" if cell in ("includes 0", True) else ("none" if cell is None else str(cell))
    above = "yes" if up in ("above 0", True) else ("no" if up is None else str(up))
    r47 = R47.get(str(lid))
    r47_locked = None if r47 is None else (r47["locked_cell"].split(",")[0].startswith("none") is False)
    r47_above = None if r47 is None else r47["above0_for_captions"].startswith("yes")
    agree = r47 is None or ((locked != "none") == r47_locked and (above == "yes") == r47_above
                            and nsha in r47["first_number_commit"])
    if lid == 20:
        agree = locked == "none" and above == "no"   # review r61's row: "none new", "no"
    ok = after and plan_ok and agree and locked in ("includes 0", "none") and above in ("yes", "no")
    if not ok:
        LEDGER_FAIL.append(f"ledger row {lid}: after {after}, plan {plan_ok}, agree {agree}, locked {locked}, above {above}")
    ledger_rows.append((lid, look, psha or "none", f"{nsha} {nat}", after, plan_ok, locked, cell_where, str(cell_val)[:120],
                        above, up_where, str(up_val)[:120], kind, "agrees" if agree else "DIFFERS"))

N_LOOKS = len(ledger_rows)
N_PLAN = sum(r[2] != "none" for r in ledger_rows)
N_AUDITS = sum(r[1].startswith("code audit") for r in ledger_rows)
N_H28 = sum(r[0] in (1, 2, 3, 4) for r in ledger_rows)
N_LOCKED = sum(r[6] == "includes 0" for r in ledger_rows)
N_LOCKED_ALL0 = all(r[6] in ("includes 0", "none") for r in ledger_rows)
N_ABOVE = sum(r[9] == "yes" for r in ledger_rows)
ALL_AFTER = all(r[4] for r in ledger_rows)
KINDS = {"another metric", "a unit's term", "one seed", "one run", "one of the pool's two parts", "an interval method",
         "another rival"}
KIND_OK = all(any(x in r[12] for x in KINDS) for r in ledger_rows if r[9] == "yes")
LEDGER_VALUE = (f"{N_LOOKS} looks: {N_H28} in H28's files (3 + recount), {N_PLAN - 1} D-checks with a protocol, "
                f"{N_AUDITS} code audits; every first number after {H28_SHA} {ALL_AFTER}; locked cell {N_LOCKED} of "
                f"{N_LOCKED}, all include 0 {N_LOCKED_ALL0}; above 0 for captions {N_ABOVE}")
LEDGER_SRC = ("results/h21/code-audit-20261226-r47/ledger.tsv:2-20; results/h21/review-20261226-r61.md:86-95; "
              "row sources in ledger.tsv here")

s_767 = ("D46 to D54 name nine checks made after H28's result, each with a protocol committed before its code and a report "
         "under results/h21/.")
judge(1767, SEC, s_767, "nine checks, D46-D54: each protocol after H28's result, committed alone before run.py, report under results/h21/",
      ["D46 to D54 name nine checks made after H28's result"], ORDER_VALUE,
      "git log of docs/research/experiments/d4{6..9},d5{0..4}-*/protocol.md and results/h21/<d>/run.py", ORDER_OK and len(ORDER) == 9,
      "counted")
s_768 = ("Counting H28's own three looks and its recount (below) and seven code audits that computed a new reading as well, at "
         "least 20 analyses looked at this pool after the result, each with the locked read known.")
judge(1768, SEC, s_768, "H28's files: three looks and the recount (ledger rows 1 to 4)",
      ["Counting H28's own three looks and its recount (below)"], f"{N_H28} rows: second round, order-free, recount, order check",
      f"{tline(H28R, '## A second set of descriptions')}; {tline(H28R, '## Where the score goes')}; "
      f"{tline(H28R, '**Recount:** separate code')}; {tline(CHK, 'Every new number here is post hoc')}", N_H28 == 4, "counted")
judge(1768, SEC, s_768, "seven code audits that computed a new reading, stream or search (r37, r38, r41, r40, r42, r43, r44)",
      ["seven code audits that computed a new reading as well"],
      f"{N_AUDITS} audit rows: " + ", ".join(r[1].split(" of ")[0].replace("code audit ", "") for r in ledger_rows if r[1].startswith("code audit")),
      "ledger.tsv rows 5, 7, 9, 11, 13, 15, 17; results/h21/code-audit-20261226-r47.md:66-67", N_AUDITS == 7, "counted",
      "r45, r46 and r48 only recount stored numbers or rerun to the same file, so they are not looks (r47.md:73-75)")
judge(1769, SEC, s_768, "at least 20 looks after the result (19 in r47's ledger + D54), a floor",
      ["at least 20 analyses looked at this pool after the result"], LEDGER_VALUE,
      LEDGER_SRC + "; results/h21/code-audit-20261226-r47.md:237 (a floor)", N_LOOKS == 20, "counted",
      "D55 (83e6b9a6) and code audit r48 (a6be1299) landed on main after r61 and are not in the 20; 'at least' holds")
judge(1769, SEC, s_768, "each with the locked read known: every row's first number is after H28's result 6bbb8252",
      ["each with the locked read known"], f"all {N_LOOKS} first-number commits after {H28_AT}: {ALL_AFTER}; second round "
      f"locked after the result was read", "ledger.tsv here (column after); " + tline(
          "docs/research/experiments/h28-fresh-captions/second-round.md", "Locked by the commit that adds this file, after H28's result"),
      ALL_AFTER, "git")
s_769 = "The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays \"not shown\"."
judge(1769, SEC, s_769, "14 looks put an interval on the locked lead or a direct variant; all include 0",
      ["The 14 that put an interval on the", "all include 0, so H28 stays \"not shown\""],
      f"rows {[r[0] for r in ledger_rows if r[6] == 'includes 0']}: {N_LOCKED}, every one includes 0",
      "ledger.tsv here (columns locked, locked source)", N_LOCKED == 14 and N_LOCKED_ALL0, "counted")
s_770 = ("Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the "
         "pool's two parts, an interval method that the plan rules out, or another rival.")
judge(1770, SEC, s_770, "16 looks put some other interval above 0 for captions",
      ["Sixteen put some other interval above 0 for"], f"rows {[r[0] for r in ledger_rows if r[9] == 'yes']}: {N_ABOVE}",
      "ledger.tsv here (columns above 0, above-0 source)", N_ABOVE == 16, "counted",
      "D54's 'above every null draw' is not an interval (results/h21/review-20261226-r61.md:93)")
judge(1771, SEC, s_770, "the six kinds cover every above-0 example", ["on another metric, a unit's term, one seed or run"],
      "; ".join(f"{r[0]}: {r[12]}" for r in ledger_rows if r[9] == "yes")[:400], "ledger.tsv here (column kind)", KIND_OK, "counted")
s_772 = ("Some took their unit or question from earlier work: D47 its unit from D46, D49 the unit it leaves out from the "
         "one-unit-out check above, and D53 its question from D52.")
quote(1772, SEC, s_772, "D47 took CustomObstacles from D46", ["D47 its unit from D46"],
      "docs/research/experiments/d47-customobstacles-share/protocol.md",
      ["D46 (`results/h21/d46-h28-seeds-units/report.md`, protocol 5d733478) found that one unit, CustomObstacles, carries"])
L_D45 = next(n for n in PRINTED if r"\paragraph{Leaving one unit out (post hoc).}" in TEX[n - 1])
quote(1772, SEC, s_772, f"D49 left out PedestriansOnRoad because D45 (main.tex:{L_D45}, 'Leaving one unit out') found it carries m23",
      ["D49 the unit it leaves out", "from the one-unit-out check above"], "docs/research/experiments/d49-h28-other-rivals/protocol.md",
      ["and is PedestriansOnRoad, which carries m23's level on every fresh pool that reads high (D45), what puts m23 ahead?"],
      f"'above' is the D45 paragraph at main.tex:{L_D45}; H28's own one-unit-out lines (main.tex:1755-1758) are also above "
      "and also name PedestriansOnRoad, but D49's protocol cites D45")
quote(1773, SEC, s_772, "D53 asked of the runs what D52 asked of the seeds", ["and D53 its question from D52"],
      "results/h21/d53-h28-run-count/report.md", ["D52 cut the same pool by seed. D53 cuts the same caption row by grouping run."])
s_773 = ("Every top-10 number below cuts one of these looks again, H28's own top-10 score, a metric first used on this pool "
         "after the locked read, so none of them is a separate result.")
OF_AT = first("results/h28/order-free-s27-31.json")
h28_proto = text("docs/research/experiments/h28-fresh-captions/protocol.md").lower()
TOP10_BELOW = [n for n in PRINTED if 1776 <= n <= 1876 and re.search(r"top-10|first ten groups", TEX[n - 1])]
judge(1773, SEC, s_773, "top-10 is H28's order-free score: no plan, first committed after the result; H28's protocol has no top-10",
      ["Every top-10 number below", "a metric first used on this pool after the locked read", "none of them is a separate result"],
      f"order-free first {OF_AT[0]} {OF_AT[1]} after {H28_AT}; 'top-10' or 'order-free' in H28 protocol: "
      f"{'top-10' in h28_proto or 'order-free' in h28_proto}; printed top-10 lines below: {TOP10_BELOW}",
      tline(H28R, "## Where the score goes (post hoc, no plan was locked for this)") + "; git log results/h28/order-free-s27-31.json",
      OF_AT[1] > H28_AT and "top-10" not in h28_proto and "order-free" not in h28_proto, "git",
      "below: D52 (1790), D53 (1798-1799), D51 (1837), look 2 itself (1852-1856), D48 (1869-1871); each is look 2's metric")

# ================================================================ Appendix E, D52 (r59's merge of F7's fix)
s_789 = ("...in its plan's words (...), where the bootstrap resamples the subset's pairs at every size (100, or 99 on the seven "
         "subsets drawn only from seeds 28 to 30).")
quote(1789, SEC, s_789, "the bootstrap resamples the subset's pairs (build_pool on the subset's routes, pairs with -sNN stripped)",
      ["where the bootstrap", "resamples the subset's pairs at every size"], "docs/research/experiments/d52-h28-seed-count/protocol.md",
      ["`build_pool` on that subset's routes, 2,000 draws, seed 0, resampling Fail2Drive pairs"])
pairs = {k: v["pairs"] for k, v in D52["subsets"].items()}
n100, n99 = sorted(k for k, v in pairs.items() if v == 100), sorted(k for k, v in pairs.items() if v == 99)
only_28_30 = sorted(k for k in pairs if set(k.split("+")) <= {"28", "29", "30"})
judge(1790, SEC, s_789, "100 pairs, or 99 on the seven subsets drawn only from seeds 28 to 30",
      ["(100, or 99 on the seven subsets drawn only from seeds 28 to 30)"],
      f"100 on {len(n100)} subsets, 99 on {len(n99)} {n99}", jline(D52P, ["subsets"]),
      len(n99) == 7 and n99 == only_28_30 and len(n100) == 24, "read", "F7 C022's numbers, now printed; re-read")

# ================================================================ Appendix E, D53 (r59, r60)
D53PR = "docs/research/experiments/d53-h28-run-count/protocol.md"
s_793 = "D53 was planned after D52's results were read, and it asks of the caption row's six grouping runs what D52 asked of the seeds."
d52_res = first("results/h21/d52-h28-seed-count/results.json")
judge(1793, SEC, s_793, "planned after D52's results were read: D52 results committed before D53's protocol, which says so",
      ["D53 was planned after D52's results were read"],
      f"D52 results {d52_res[0]} {d52_res[1]} < D53 protocol {ORDER['d53-h28-run-count'][0]} {ORDER['d53-h28-run-count'][1]}",
      tline(D53PR, "after H28's locked read and D46 to D52") + "; git log", d52_res[1] < ORDER["d53-h28-run-count"][1], "git")
judge(1793, SEC, s_793, "six grouping runs (the round-1 runs of axes-s27-31.json)", ["six grouping runs"],
      f"{len(D53['per_run'])} runs", jline(D53P, ["per_run"]) + "; " + tline(D53PR, "The six round-1 grouping runs"),
      len(D53["per_run"]) == 6)
s_794 = ("Post hoc (D53), each run leads behaviour on its own by +0.012 to +0.029, the interval includes 0 for each run and for "
         "all 63 subsets of runs, and leaving one run out moves the lead by at most 0.0005, so it is \"not carried by one run\" in "
         "its plan's words.")
rd = [D53["per_run"][str(r)]["rank_averaged"]["minus"]["B3_behaviour"]["delta"] for r in range(6)]
num(1794, SEC, s_794, "each run's own lead over B3-behaviour, smallest and largest (all six positive)", ["+0.012", "+0.029"],
    [min(rd), max(rd)], jline(D53P, ["per_run", "1", "rank_averaged", "minus", "B3_behaviour", "delta"]) + " (run 1), " +
    jline(D53P, ["per_run", "4", "rank_averaged", "minus", "B3_behaviour", "delta"]).split(":")[-1] + " (run 4)",
    needles=["each run leads behaviour on its own by +0.012 to +0.029"], note=f"all positive: {min(rd) > 0}")
cell = d53_cell()
judge(1794, SEC, s_794, "interval includes 0 for each run and for all 63 subsets", ["the interval includes 0 for each run and for all 63"],
      cell[0], cell[1] + "; " + jline(D53P, ["per_run", "0", "rank_averaged", "minus", "B3_behaviour", "word"]), cell[2])
loo = D53["readings"]["rank_averaged:B3_behaviour"]["leave_one_run_out"]
mx = max(abs(v["change"]) for v in loo["without_run"].values())
judge(1795, SEC, s_794, "leaving one run out moves the lead by at most 0.0005", ["moves the lead by at most 0.0005"],
      f"largest |change| {mx:.5f}", jline(D53P, ["readings", "rank_averaged:B3_behaviour", "leave_one_run_out"]), mx <= 0.0005)
judge(1795, SEC, s_794, "word 'not carried by one run', the plan's fixed words", ["so it is \"not carried by one run\" in its plan's words"],
      loo["word"], jline(D53P, ["readings", "rank_averaged:B3_behaviour", "leave_one_run_out", "word"]) + "; " +
      tline(D53PR, "*not carried by one run* otherwise"), loo["word"] == "not carried by one run")
sp = D53["readings"]["rank_averaged:B3_behaviour"]["spread"]
s_798 = "The runs' leads span 0.017, \"small against the interval\" of width 0.089."
num(1798, SEC, s_798, "range of the six runs' leads; six-run interval width", ["0.017", "0.089"], [sp["range"], sp["six_run_width"]],
    jline(D53P, ["readings", "rank_averaged:B3_behaviour", "spread", "range"]), needles=["The runs' leads span 0.017", "of width 0.089"])
judge(1798, SEC, s_798, "spread word 'small against the interval' (q < 0.25)", ["\"small against the interval\""],
      f"{sp['word']}, q {sp['q']:.3f}", jline(D53P, ["readings", "rank_averaged:B3_behaviour", "spread", "word"]) + "; " +
      tline(D53PR, "q < 0.25: *small against the interval*"), sp["word"] == "small against the interval")
sp10 = D53["readings"]["top10:B3_behaviour"]["spread"]
judge(1798, SEC, "On top-10 their spread is \"a sizeable part of the interval\".", "top-10 spread word",
      ["On top-10 their spread is \"a sizeable part of the"], f"{sp10['word']}, q {sp10['q']:.3f}",
      jline(D53P, ["readings", "top10:B3_behaviour", "spread", "word"]), sp10["word"] == "a sizeable part of the interval")
s_799 = ("The two runs that put people and animals in one group lead by +0.031 and +0.039, against +0.104 to +0.119 for the other "
         "four, but with four runs against two this does not show that the merge causes the gap (code audit).")
AX = load("results/h28/axes-s27-31.json")["H25_caption_cluster"]
merged = [r["run"] for r in AX if any("animal" in n.lower() and ("pedestrian" in n.lower() or "cyclist" in n.lower()) for n in r["names"])]
judge(1799, SEC, s_799, "runs 4 and 5 hold one group for people and animals; runs 0 to 3 keep them apart",
      ["The two runs that put people and animals in one group"], f"runs with a merged group {merged}",
      tline("results/h28/axes-s27-31.json", "Hit pedestrian, cyclist or animal"), merged == [4, 5])
t10 = [D53["per_run"][str(r)]["top10"]["minus"]["B3_behaviour"]["delta"] for r in range(6)]
num(1799, SEC, s_799, "top-10 leads of runs 5 and 4", ["+0.031", "+0.039"], [t10[5], t10[4]],
    jline(D53P, ["per_run", "5", "top10", "minus", "B3_behaviour", "delta"]), needles=["lead by +0.031 and +0.039"])
num(1799, SEC, s_799, "top-10 leads of runs 0 to 3, smallest and largest", ["+0.104", "+0.119"], [min(t10[:4]), max(t10[:4])],
    jline(D53P, ["per_run", "0", "top10", "minus", "B3_behaviour", "delta"]), needles=["against +0.104 to +0.119 for"])
quote(1800, SEC, s_799, "code audit r46: four runs against two cannot isolate the merge as the cause",
      ["with four runs against two this does not show that the merge causes the gap (code audit)"],
      "results/h21/code-audit-20261226-r46.md", ["a comparison of four runs with two cannot isolate the merge as the cause"])

# ================================================================ Appendix E, D54 (r61)
D54PR, D54RP = "docs/research/experiments/d54-h28-size-null/protocol.md", "results/h21/d54-h28-size-null/report.md"
d53_res = first("results/h21/d53-h28-run-count/results.json")
judge(1802, SEC, "D54 was planned after D46 to D53 were known.", "protocol written after D46 to D53; D53's results before it",
      ["D54 was planned after D46 to D53 were known"],
      f"D53 results {d53_res[0]} {d53_res[1]} < D54 protocol {ORDER['d54-h28-size-null'][0]} {ORDER['d54-h28-size-null'][1]}",
      tline(D54PR, "after H28's locked read and D46 to D53") + "; git log", d53_res[1] < ORDER["d54-h28-size-null"][1], "git")
s_802 = ("Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, "
         "score 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), near the random floor of 0.069, "
         "and no draw reaches behaviour's 0.147 or the caption row's 0.167, so \"the lead does not come from the sizes\" in its "
         "plan's words.")
quote(1802, SEC, s_802, "null: each run's groups keep their place and per-seed size; members are shuffled within seed",
      ["random members in the caption row's own groups", "and size kept on every seed"], D54PR,
      ["So every group keeps its place and, on every seed, its number of routes"])
nl = D54["readings"]["rank_averaged"]["null"]
num(1803, SEC, s_802, "null median and its 2.5% and 97.5% quantiles (rank-averaged)", ["0.073", "0.068", "0.077"],
    [nl["quantiles"]["50"], nl["quantiles"]["2.5"], nl["quantiles"]["97.5"]],
    jline(D54P, ["readings", "rank_averaged", "null", "quantiles"]), needles=["score 0.073 over 10,000 draws",
                                                                              "lie between 0.068 and 0.077"],
    note=f"mean {nl['mean']:.4f} rounds the same")
judge(1803, SEC, s_802, "10,000 draws", ["over 10,000 draws"], str(D54["null_draws"]), jline(D54P, ["null_draws"]),
      D54["null_draws"] == 10000)
pl = D54["readings"]["rank_averaged"]["places"]
num(1804, SEC, s_802, "the random floor (B1 random, H28's floor)", ["0.069"], [pl["B1_random"]["value"]],
    jline(D54P, ["readings", "rank_averaged", "places", "B1_random", "value"]) + "; " + tline(D54PR, "the random floor (`floor`) 0.06873"),
    needles=["random floor of 0.069"], note=f"equals read-s27-31.json floor {load('results/h28/read-s27-31.json')['floor']:.5f}")
num(1804, SEC, s_802, "behaviour's and the caption row's scores", ["0.147", "0.167"],
    [pl["B3_behaviour"]["value"], pl["caption"]["value"]], jline(D54P, ["readings", "rank_averaged", "places", "B3_behaviour", "value"]),
    needles=["behaviour's 0.147 or the caption row's 0.167"])
judge(1804, SEC, s_802, "no draw reaches either (0 of 10,000 at or above; null maximum below both)", ["no draw reaches behaviour's"],
      f"at or above: behaviour {pl['B3_behaviour']['at_or_above_count']}, caption {pl['caption']['at_or_above_count']}; max {nl['max']:.4f}",
      jline(D54P, ["readings", "rank_averaged", "places", "B3_behaviour", "at_or_above_count"]),
      pl["B3_behaviour"]["at_or_above_count"] == 0 and pl["caption"]["at_or_above_count"] == 0 and nl["max"] < pl["B3_behaviour"]["value"])
judge(1804, SEC, s_802, "answer in the plan's fixed words (p < 0.025 and s < 0.5)", ["\"the lead does not come from the", "in its plan's words"],
      D54["answer"], jline(D54P, ["answer"]) + "; " + tline(D54PR, "p < 0.025 and s < 0.5: *the lead does not come from the sizes*"),
      D54["answer"] == "the lead does not come from the sizes")
s_805 = "The routes are held fixed, so this describes the pool and is not a test, and H28 stays \"not shown\"."
quote(1805, SEC, s_805, "routes held fixed, a description of this pool, not a significance test",
      ["The routes are held fixed, so this describes the pool and is not a test"], D54PR,
      ["**It is not a significance test.**", "it holds the 963 routes fixed instead of resampling pairs, so a tail share below is a "
       "description of this one pool"], "the protocol gives a second reason, that D54 was designed after the scores were read; the "
      "sentence before says 'planned after D46 to D53 were known'")
quote(1805, SEC, s_805, "H28 stays not shown", ["and H28 stays \"not shown\""], D54PR, ["**It cannot change H28's locked `not_shown`**"])

# ================================================================ Appendix E, post hoc marks and H28's own looks (r60, r61, M1)
r44_sha = "d7110a21"
judge(1837, SEC, "...with the route level's two kept, the terms are -0.011 and +0.035 (code audit, post hoc).",
      "r44's pair-level terms were computed after the locked read", ["(code audit, post hoc)"],
      f"r44 {r44_sha} {when(r44_sha)} after {H28_AT}", "git log; results/h21/code-audit-20261226-r47/ledger.tsv:18",
      when(r44_sha) > H28_AT, "git", "values: F7 C044, unchanged")
s_849 = "H28's own files hold three looks made after the result, besides a recount with other random draws that changes no word."
judge(1849, SEC, s_849, "three looks in H28's files (second round, order-free, order check), each first committed after the result",
      ["H28's own files hold three looks made after the result"],
      f"1f275c3a {when('1f275c3a')}, 92ed9667 {when('92ed9667')} after {H28_AT}",
      f"{tline(H28R, '## A second set of descriptions')}; {tline(H28R, '## Where the score goes')}; {tline(H28R, '**Size order is not shown to be the cause**')}",
      when("1f275c3a") > H28_AT and when("92ed9667") > H28_AT, "git")
rc = re.search(r"other random draws \(600, seed 7\) gives the same scores and (.*?)\s+and (\S+ \[[^\]]+\])",
               re.sub(r"\s+", " ", text(H28R)))
rc_cells = re.findall(r"[-+][\d.]+ \[[^\]]+\]", rc.group(1)) + [rc.group(2)]
rc_words = [word(*ends(c)) for c in rc_cells]
locked_words = [load(f"results/h28/read-{p}.json")["result"] for p in ("s27-31", "s27-29", "s30-31")]
as_rule = ["replicates" if w == "above 0" else "not_shown" for w in rc_words]
judge(1849, SEC, s_849, "the recount uses other draws (600, seed 7) and changes no pool's word",
      ["besides a recount with other random draws that changes no word"],
      f"recount {rc_cells} -> {as_rule}; locked {locked_words}", tline(H28R, "**Recount:** separate code") + "; "
      "results/h28/read-s27-31.json, read-s27-29.json, read-s30-31.json (result)", as_rule == locked_words, "read",
      "the check's own recount (check.md:9-10) is folded into the third look, as in r47's ledger row 4; it changes no word either")
s_856 = "The third look, also without a plan, rescored the same groups in other orders."
quote(1856, SEC, s_856, "the order check had no plan and rescored the same groups in other orders",
      ["The third look, also without a plan, rescored the same groups in other orders."], CHK,
      ["Every new number here is post hoc (`check.py`, `check.json`).", "In a random order the same groups score 0.182"],
      "no protocol for check.py exists; r47 ledger row 4: 'no plan (results/h28/check.md:3-4)'")
r37t = re.sub(r"\s+", " ", text(R37))
r37c = re.search(r"With the reverse name order on ties, the leads are (\S+ \[[^\]]+\]), (\S+ \[[^\]]+\]) and (\S+ \[[^\]]+\])", r37t)
r37w = ["replicates" if word(*ends(c)) == "above 0" else "not_shown" for c in r37c.groups()]
s_860 = ("Groups of equal size are ranked by name; in reverse name order the locked primary lead is +0.016 [-0.029, 0.059] "
         "(code audit, post hoc), and under the locked interval none of H28's three pools changes its word.")
num(1860, SEC, s_860, "reverse name order on ties, primary lead (code audit r37)", ["+0.016", "-0.029", "0.059"],
    [float(r37c.group(1).split()[0]), *ends(r37c.group(1))], tline(R37, "With the reverse name order on ties, the leads are"),
    needles=["in reverse name order the locked primary lead is +0.016 [-0.029, 0.059] (code audit, post hoc)"])
judge(1860, SEC, s_860, "the rescoring is r37's, made after the locked read", ["(code audit, post hoc)"],
      f"r37 bd088ec0 {when('bd088ec0')} after {H28_AT}; check.py (92ed9667) rescored random, best and size order only",
      tline(H28R, "Groups of equal size are ranked by name. With the reverse name order") + "; git log",
      when("bd088ec0") > H28_AT and touches("bd088ec0", "results/h21/code-audit-20261224-r37"), "git")
judge(1860, SEC, s_860, "no pool changes its word", ["none of H28's three pools changes its word"], f"{r37w} against {locked_words}",
      tline(R37, "Every word stays the same"), r37w == locked_words, "read")
D48R = "results/h21/d48-h28-metric-interval/report.md"
quote(1871, SEC, "...in four of the six caption runs their best match comes after the fifth group, a note D48 added beyond its plan.",
      "the per-run note is D48's addition beyond its protocol", ["a note D48 added beyond its plan"], D48R,
      ["Added beyond the protocol: `check.py` (independent recount), and the per-unit note on where the top-10 lead sits."])
quote(1871, SEC, "...in four of the six caption runs their best match comes after the fifth group, a note D48 added beyond its plan.",
      "four of six runs: Animals 0.066 to 0.068 at top-5 against 0.636 at top-10", ["in four of the six caption runs their best match comes after the fifth group"],
      D48R, ["the best Animals match is 0.066 to 0.068 at top-5 and 0.636 at top-10 in four runs"], "unchanged words, re-read")

# ================================================================ Appendix G, Section 6 of the appendix, Timeline, checklist
s_g = ("The 54 post hoc checks reported here, at least eight more of the dev pool and fresh seeds that are not, H27b's descriptive "
       "readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of "
       "D46 to D49 add more.")
L2340 = next(n for n in PRINTED if "post hoc checks reported here, at least eight more" in TEX[n - 1])
judge(L2340, SG, s_g, "54 reported", ["The 54 post hoc checks reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L2340, SG, s_g, "at least eight more not reported", ["at least eight more of the dev pool and fresh seeds that are not"],
      UNREP_VALUE, COUNT_SRC, N_UNREPORTED >= 8, "counted")
judge(L2340, SG, s_g, "H28's recount computed new intervals with other draws", ["its recount and audits' rereadings of D46 to D49"],
      f"{rc_cells}", tline(H28R, "**Recount:** separate code"), len(rc_cells) == 3, "read",
      "audits' rereadings of D46 to D49: F7 C049; r44 (D51) gives points only and r45, r46 recount stored numbers")
L2369 = next(n for n in PRINTED if "One rerun, post hoc, has measured it" in TEX[n - 1])
s_2369 = ("One rerun, post hoc, has measured it, on the fresh SimLingo seeds: a second set of descriptions and groupings moved the "
          "lead over behaviour from +0.021 to +0.023, and by at most 0.011 on the two parts of that pool (Appendix E).")
quote(L2369, SG, s_2369, "the second round is post hoc: locked after H28's result was read",
      ["One rerun, post hoc, has measured it"], "docs/research/experiments/h28-fresh-captions/second-round.md",
      ["# H28, second round of descriptions (post hoc)", "Locked by the commit that adds this file, after H28's result"])
r1 = {p: load(f"results/h28/read-{p}.json")["caption_minus"]["B3_behaviour"]["delta"] for p in ("s27-31", "s27-29", "s30-31")}
r2 = {p: load(f"results/h28/round2/read-{p}.json")["caption_minus"]["B3_behaviour"]["delta"] for p in r1}
num(L2369, SG, s_2369, "lead over behaviour, round 1 to round 2, primary pool; largest move on the two parts",
    ["+0.021", "+0.023", "0.011"], [r1["s27-31"], r2["s27-31"], max(abs(r2[p] - r1[p]) for p in ("s27-29", "s30-31"))],
    jline("results/h28/read-s27-31.json", ["caption_minus", "B3_behaviour", "delta"]) + "; results/h28/round2/read-s27-31.json, "
    "read-s27-29.json, read-s30-31.json (caption_minus.B3_behaviour.delta)",
    needles=["from +0.021 to +0.023, and by at most 0.011 on the two parts of"], note="unchanged numbers, re-read")
L2485 = next(n for n in PRINTED if "and it depends on the grouping run" in TEX[n - 1])
s_2485 = ("For captions the choice of metric may matter: on H28's pool their lead over behaviour is not shown on the rank-averaged "
          "score and is above 0 on top-10, though not without one unit, Animals, and it depends on the grouping run (Appendix E, "
          "post hoc, where the looks are counted).")
up = d53_above()
judge(L2485, SG, s_2485, "the top-10 lead's word depends on the run: runs 0-3 alone above 0, runs 4 and 5 include 0",
      ["and it depends on the grouping run"],
      f"{up[0]}; runs 4, 5 words {[D53['per_run'][str(r)]['top10']['minus']['B3_behaviour']['word'] for r in (4, 5)]}",
      up[1] + "; " + tline("results/h21/d53-h28-run-count/report.md", "the secondary top-10 lead over behaviour depends on which runs are kept"),
      up[2] and all(D53["per_run"][str(r)]["top10"]["minus"]["B3_behaviour"]["word"] == "includes 0" for r in (4, 5)))
of_cells = [tline(H28R, "| Seeds 27 to 31 | +0.106 [0.033, 0.174]"), tline(H28R, "includes 0 without the Animals unit: +0.069 [-0.009, 0.131]")]
judge(L2485, SG, s_2485, "above 0 on top-10 (+0.106 [0.033, 0.174]), not without Animals (+0.069 [-0.009, 0.131])",
      ["is above 0 on top-10, though not without one unit, Animals"],
      f"{word(0.033, 0.174)}; without Animals {word(-0.009, 0.131)}", "; ".join(of_cells), True, "read", "unchanged words, re-read")
APP_E = next(i + 1 for i, t in enumerate(TEX) if r"\label{app:h27}" in t)
NEXT_SEC = next(i + 1 for i, t in enumerate(TEX) if i + 1 > APP_E and t.startswith(r"\section"))
judge(L2485 + 1, SG, s_2485, "the reference is the appendix that counts the looks", ["post hoc, where the looks are counted)"],
      f"app:h27 at main.tex:{APP_E}, next section at {NEXT_SEC}; the count at 1767-1775", "main.tex (labels)",
      APP_E < 1767 < 1775 < NEXT_SEC, "read")
L2607 = next(n for n in PRINTED if "54 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07" in TEX[n - 1])
d54_res = first("results/h21/d54-h28-size-null/results.json")
judge(L2607, STL, "2026-12-26 & 54 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount",
      "row dated 2026-12-26, when the count reached 54 (D54's results)", ["2026-12-26 & 54 reported post hoc checks"],
      f"{COUNT_VALUE}; D54 results {d54_res[0]} {d54_res[1]}", COUNT_SRC + "; git log results/h21/d54-h28-size-null/results.json",
      COUNT_OK and d54_res[1].startswith("2026-12-26"), "counted")
L2745 = next(n for n in PRINTED if "those of the 54 reported post hoc checks" in TEX[n - 1])
judge(L2745, SCL, "The 42 final intervals, those of the 54 reported post hoc checks and at least eight unreported ones, H27b's and "
      "H28's are not corrected for each other (Section 6).", "54 reported and at least eight unreported",
      ["those of the 54 reported post hoc checks and at least eight unreported ones"], f"{COUNT_VALUE}; {UNREP_VALUE}", COUNT_SRC,
      COUNT_OK and N_UNREPORTED >= 8, "counted")

# ================================================================ coverage: every changed printed line has a row
diff = git("diff", "-U0", PREV, BASE, "--", TEXFILE)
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
PREV_PRINTED = re.sub(r"\s+", " ", " ".join(t for t in git("show", f"{PREV}:{TEXFILE}").splitlines() if not t.lstrip().startswith("%")))
LAYOUT = {1776: "the D46 sentence, unchanged; r60 ended the line before it after its new count passage"}
LAYOUT_OK = all(re.sub(r"\s+", " ", TEX[n - 1]).strip() in PREV_PRINTED for n in LAYOUT)
uncovered = [n for n in CHANGED if n not in COVERED and n not in LAYOUT]

# ================================================================ write and report
HEAD = ["id", "section", "main.tex line at " + BASE, "sentence", "claim", "printed", "source value", "source file:line",
        "verdict", "method", "note"]
with OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(HEAD) + "\n")
    for i, r in enumerate(rows, 1):
        f.write("\t".join([f"C{i:03d}", r[1], f"main.tex:{r[0]}", *[str(x).replace("\t", " ").replace("\n", " ") for x in r[2:]]]) + "\n")
LHEAD = ["id", "look", "protocol", "first number commit (PT)", "after H28's result", "plan before numbers", "locked cell",
         "locked source", "locked value", "above 0 for captions", "above-0 source", "above-0 value", "kind", "against r47 / r61"]
with LEDGER_OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(LHEAD) + "\n")
    for r in ledger_rows:
        f.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")

count = {v: sum(r[7] == v for r in rows) for v in ("S", "W", "U")}
print(f"base {BASE}; prev {PREV}; claims {len(rows)}: S {count['S']}, W {count['W']}, U {count['U']}")
for sec in (S42, S61, SEC, SG, STL, SCL):
    sel = [r for r in rows if r[1] == sec]
    print(f"  {sec}: {len(sel)} claims, S {sum(r[7] == 'S' for r in sel)}, W {sum(r[7] == 'W' for r in sel)}, U {sum(r[7] == 'U' for r in sel)}")
print("count:", COUNT_VALUE)
print("unreported:", UNREP_VALUE)
print("order:", ORDER_VALUE)
print("ledger:", LEDGER_VALUE)
for r in ledger_rows:
    print(f"  row {r[0]:>2} {r[1][:38]:38} {r[3]} after {r[4]} plan {r[5]} locked {r[6]:10} above {r[9]:3} {r[13]}")
print(f"changed printed lines {len(CHANGED)}: {CHANGED}")
print(f"covered by a row {len([n for n in CHANGED if n in COVERED])}, layout {sorted(LAYOUT)} (in {PREV}: {LAYOUT_OK}), uncovered {uncovered}")
for r in rows:
    if r[7] != "S":
        print(f"{r[7]} main.tex:{r[0]} {r[3]} | printed {r[4]!r} | source {r[5]} | {r[6]}")
fails = LINE_ERRORS + LEDGER_FAIL + ([f"uncovered {uncovered}"] if uncovered else []) + ([] if LAYOUT_OK else ["layout line changed"]) \
    + ([] if sum(EIGHT_STATE.values()) == 8 else ["r54's eight changed"])
for e in fails:
    print("FAIL", e)
sys.exit(1 if fails else 0)
