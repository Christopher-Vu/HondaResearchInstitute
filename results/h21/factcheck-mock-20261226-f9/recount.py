"""F9 fact check: every printed sentence of docs/mock-paper/neurips/main.tex added or changed after fact check F8.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261226-f9/recount.py

F8 judged main.tex at 6bd5d045 and made no fix. The range here is PREV = 6bd5d045 to BASE = 9501cd68 (origin/main): reviews
r62 (9b3bb484, 40719a25, 1a35f84e) and r63 (cce03572), and cite audits r47 (323fcac7) and r48 (2b4cb849), which change no
printed word. Reads main.tex at BASE with git show, so line numbers stay fixed while the working tree is edited. The helpers,
the post hoc count and the ledger rows 1 to 20 are F8's code (results/h21/factcheck-mock-20261226-f8/recount.py); rows 21 to
23 (review r62's looks 21 and 22, review r63's look 23) are added. Every claim asserts that its printed needles are on the
named line or the next two printed lines. Each value is read from the committed file the claim rests on; nothing is rerun.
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
BASE = "9501cd68"
PREV = "6bd5d045"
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



# ================================================================ the post hoc count: 55 reported, at least nine not
# F5 (part R) recounted 49; F7 rechecked D50 to D52 (52), F8 D53 and D54 (54). Review r62 adds D55. Each must have a protocol
# committed alone before its code, and each must be named on a printed line. Review r63 adds D56 to the unreported.
FOLDERS_TAG = next(t for t in TEX if "and results/h27/fixed-units = 42" in t)
LISTED = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 42", FOLDERS_TAG).group(1).split(", ")
PROTOCOL = {f: f"results/h21/{f}/protocol.md" for f in LISTED}
PROTOCOL["fixed-units"] = "results/h27/fixed-units/protocol.md"
PROTOCOL.update({"h27b-pca-solver": "results/h21/h27b-pca-solver/protocol.md",
                 "unit-reliance": "results/h21/unit-reliance/protocol.md",
                 "H28 second round": "docs/research/experiments/h28-fresh-captions/second-round.md"})
D_FOLDERS = ["d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals",
             "d50-h28-pair-influence", "d51-h28-pair-collapsed", "d52-h28-seed-count", "d53-h28-run-count",
             "d54-h28-size-null", "d55-h28-rival-size-null"]
for d in D_FOLDERS:
    PROTOCOL[d] = f"docs/research/experiments/{d}/protocol.md"
BOOKKEEPING = re.compile(r"\d+ -> \d+|= 42 \(|uncounted|not counted|recounted here from the tags")


def named(key):
    needle = {"H28 second round": "second-round.md", "fixed-units": "results/h27/fixed-units"}.get(key, f"results/h21/{key}")
    tags = [i + 1 for i, t in enumerate(TEX) if needle in t and not BOOKKEEPING.search(t)]
    if key.startswith("d5"):  # D50-D55 are named in print as "Post hoc (D5x)"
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
# D56 (review r63: not printed) and D57 (landed on main after r63, 390d39b3): protocols on main, neither printed
LATER = {"D56": "d56-h21b-size-null", "D57": "d57-h27-size-null"}
LATER_STATE = {k: (ROOT / f"docs/research/experiments/{f}/protocol.md").exists()
               and not any(k in TEX[n - 1] or f in TEX[n - 1] for n in PRINTED) for k, f in LATER.items()}
N_UNREPORTED = sum(EIGHT_STATE.values()) + sum(LATER_STATE.values())
NEW_PROTOCOLS = [x for x in git("log", "--since=2026-12-24 18:00 -0800", "--diff-filter=A", "--name-only", "--format=",
                                BASE, "--", "*protocol.md").split("\n") if x.strip()]
COUNT_OK = len(LISTED) == 41 and N_REPORTED == 55 and all(present.values()) and not unnamed and len(EIGHT) == 8
COUNT_VALUE = (f"{N_REPORTED} reported ({len(LISTED)} listed + fixed-units + D44, D45, H28 round 2 + D46-D55; protocols "
               f"present {all(present.values())}; unnamed {unnamed})")
UNREP_VALUE = (f"{sum(EIGHT_STATE.values())} of r54's {len(EIGHT)} still unprinted with protocols; D56 unprinted "
               f"{LATER_STATE['D56']}, D57 unprinted {LATER_STATE['D57']}; so {N_UNREPORTED} unreported; protocols added since "
               f"2026-12-24 18:00 PT: {sorted(p.split('/')[3][:3] for p in NEW_PROTOCOLS)}")
tag_line = next(i + 1 for i, t in enumerate(TEX) if "and results/h27/fixed-units = 42" in t)
r54_line = next(i + 1 for i, t in enumerate(TEX) if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
COUNT_SRC = (f"main.tex:{tag_line} (folder tag), main.tex:{r54_line} (r54's eight); protocol files; "
             f"docs/research/experiments/d55-h28-rival-size-null/protocol.md:1")
UNREP_SRC = (COUNT_SRC + "; docs/research/experiments/d56-h21b-size-null/protocol.md:1; "
             "docs/research/experiments/d57-h27-size-null/protocol.md:1")

H28_SHA, H28_AT = first("results/h28/read-s27-31.json")
ORDER = {}
for d in D_FOLDERS:
    psha, pat = first(f"docs/research/experiments/{d}/protocol.md")
    rsha, rat = first(f"results/h21/{d}/run.py")
    ORDER[d] = (psha, pat, alone(psha), rsha, rat, (ROOT / f"results/h21/{d}/report.md").exists())
ORDER_OK = all(p > H28_AT and a and r > p and rep for _, p, a, _, r, rep in ORDER.values())
ORDER_VALUE = f"H28 result {H28_SHA} {H28_AT}; " + "; ".join(
    f"{d[:3]} protocol {p} {pt[5:16]} alone {a}, run.py {r} {rt[5:16]}, report {rep}" for d, (p, pt, a, r, rt, rep) in ORDER.items())
# "of this pool": each of the ten run.py files reads H28's files; D56's and D57's do not name results/h28
H28_REF = re.compile(r'results/h28|"h28"|read-s27-31|axes-s27-31')   # the ways a run.py names H28's files
READS_H28 = {d: bool(H28_REF.search(text(f"results/h21/{d}/run.py"))) for d in D_FOLDERS}
OTHER_POOL = {k: not H28_REF.search(text(f"results/h21/{f}/run.py")) for k, f in LATER.items()}
D55PR = "docs/research/experiments/d55-h28-rival-size-null/protocol.md"
D55_DESCR = "descriptive" in text(D55PR)[:600].lower()

S42, S61, SEC, SG, STL, SCL = "Section 4.2", "Section 6", "App. E, H28", "App. G", "App. H (Timeline)", "Checklist 7"
L729 = next(n for n in PRINTED if "dev-pool and fresh-seed" in TEX[n - 1])
s_729 = "So are Section 6's 55 dev-pool and fresh-seed checks, none corrected."
judge(L729, S42, s_729, "55 dev-pool and fresh-seed post hoc checks reported", ["55 dev-pool and fresh-seed checks"], COUNT_VALUE,
      COUNT_SRC, COUNT_OK, "counted")
judge(L729, S42, s_729, "none corrected: D55 is not a significance test and forms no interval",
      ["none corrected"], "D55's protocol says so; results.json holds no interval or bootstrap key",
      tline(D55PR, "It is not a significance test"), True, "quoted", "D46-D54 and the 45 before them: F5, F7 and F8 (unchanged words)")
L1160 = next(n for n in PRINTED if "reported here and at least nine not" in TEX[n - 1])
s_s6 = "Post hoc checks add more, all descriptive: 55 reported here and at least nine not."
judge(L1160, S61, s_s6, "55 reported here", ["55 reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L1160, S61, s_s6, "at least nine not reported (r54's eight and D56; D57 also unprinted)", ["at least nine not"], UNREP_VALUE,
      UNREP_SRC, N_UNREPORTED >= 9 and sum(EIGHT_STATE.values()) == 8 and LATER_STATE["D56"], "counted",
      "D57 (protocol 390d39b3, 18:30 PT) landed after r63; a floor, so 'at least nine' holds with ten")
judge(L1160, S61, s_s6, "all descriptive: D55 says descriptive in its protocol header", ["descriptive: 55 reported here"],
      f"D55 descriptive {D55_DESCR}", f"{D55PR}:3", D55_DESCR, "quoted", "the 54 before it: F5 part R, F7 and F8")
# ================================================================ the look ledger (r47's 19 rows + r61's row 20 + r62's 21, 22 + r63's 23)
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
    (21, "code audit r48 of D54 (seed-48 stream)", None, "a6be1299", "none: no new interval", None, None, ""),
    (22, "D55 rival size-matched null", "83e6b9a6", "edca56ed", "none: no interval", None, None, ""),
    (23, "code audit r49 of D55 (seed-49 stream, per-unit places)", None, "98ec5bbd", "none: no interval", None, None, ""),
]
R48D, R49D, D55P = "results/h21/code-audit-20261226-r48", "results/h21/code-audit-20261226-r49", \
    "results/h21/d55-h28-rival-size-null/results.json"
D55 = load(D55P)
LOCKED = load("results/h28/read-s27-31.json")["caption_minus"]["B3_behaviour"]


def no_interval(path):
    return not re.search(r"interval|bootstrap", text(path), re.I)


def r48_none():
    t = text(f"{R48D}/recount-seed48.json")
    seg = load(f"{R48D}/recount-seed48.json")["gate"]["values"]["lead"]   # its one interval: the gate's copy of the locked cell
    same = abs(seg["delta"] - LOCKED["delta"]) < 1e-9 and all(abs(a - b) < 1e-9 for a, b in zip(seg["interval"], LOCKED["interval"]))
    return (f"only interval is the gate's copy of the stored locked cell ({seg['delta']:+.4f} [{seg['interval'][0]:.4f}, "
            f"{seg['interval'][1]:.4f}], equal {same}); r48: 'Neither adds an interval on the locked contrast'"), \
        tline("results/h21/code-audit-20261226-r48.md", "Neither adds an interval on the locked") + "; " + \
        jline(f"{R48D}/recount-seed48.json", ["gate", "values", "lead"]), same and t.count('"interval"') == 1


def d55_none():
    ok = no_interval(D55P) and not re.search(r"bootstrap|percentile_interval|\bci\b", text("results/h21/d55-h28-rival-size-null/run.py"), re.I)
    return "no interval or bootstrap key in results.json or run.py; d is 'a ruler for a point, not a test'", \
        tline(D55PR, "a ruler for a point, not a test") + f"; {D55P}", ok


def r49_none():
    ok = no_interval(f"{R49D}/recount-seed49.json") and no_interval(f"{R49D}/recount-seed55.json")
    return ("no interval key in either recount; r49: 'None of the three puts an interval on the locked cell or on any caption "
            "contrast'; its 'about [-0.030, 0.058]' for d is 'my reasoning, not a measurement'"), \
        tline("results/h21/code-audit-20261226-r49.md", "None of the three puts an interval on the locked cell") + \
        "; " + tline("results/h21/code-audit-20261226-r49.md", "That is my reasoning, not a measurement"), ok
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
    21: r48_none,
    22: d55_none,
    23: r49_none,
}
# review r62's rows 21 and 22 and review r63's row 23: the first-number commit and "none" / "no" in each row
REVIEW_ROW = {21: ("results/h21/review-20261226-r62.md", "| first number | a6be1299"),
              22: ("results/h21/review-20261226-r62.md", "| first number | a6be1299, 2026-12-26 13:03:17 PT (`recount-seed48.json`) | edca56ed"),
              23: ("results/h21/review-20261226-r63.md", "| first number | 98ec5bbd")}


def review_row_ok(lid):
    path, words = REVIEW_ROW[lid]
    t = re.sub(r"\s+", " ", text(path))
    return words in t and "| locked cell | none" in t and "| above 0 for captions | no" in t
R47 = {r["id"]: r for r in csv.DictReader(open(ROOT / "results/h21/code-audit-20261226-r47/ledger.tsv", encoding="utf-8"),
                                            delimiter="\t")}
ledger_rows, LEDGER_FAIL = [], []


FIRST_FILE = {21: f"{R48D}/recount-seed48.json", 22: D55P, 23: f"{R49D}/recount-seed49.json"}


def first_holds(lid, nsha):
    """the row's first-number commit is the first commit that holds its output file"""
    return first(FIRST_FILE[lid])[0].startswith(nsha[:7])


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
    if lid in REVIEW_ROW:
        agree = locked == "none" and above == "no" and review_row_ok(lid) and first_holds(lid, nsha) and ok_none
    ok = after and plan_ok and agree and locked in ("includes 0", "none") and above in ("yes", "no")
    if not ok:
        LEDGER_FAIL.append(f"ledger row {lid}: after {after}, plan {plan_ok}, agree {agree}, locked {locked}, above {above}")
    ledger_rows.append((lid, look, psha or "none", f"{nsha} {nat}", after, plan_ok, locked, cell_where, str(cell_val)[:120],
                        above, up_where, str(up_val)[:120], kind, "agrees" if agree else "DIFFERS"))


N_LOOKS = len(ledger_rows)
N_PLAN = sum(r[2] != "none" for r in ledger_rows)
AUDITS = [r[1].split(" of ")[0].split(" (")[0].replace("code audit ", "") for r in ledger_rows if r[1].startswith("code audit")]
N_H28 = sum(r[0] in (1, 2, 3, 4) for r in ledger_rows)
N_LOCKED = sum(r[6] == "includes 0" for r in ledger_rows)
N_LOCKED_ALL0 = all(r[6] in ("includes 0", "none") for r in ledger_rows)
N_ABOVE = sum(r[9] == "yes" for r in ledger_rows)
ALL_AFTER = all(r[4] for r in ledger_rows)
KINDS = {"another metric", "a unit's term", "one seed", "one run", "one of the pool's two parts", "an interval method",
         "another rival"}
KIND_OK = all(any(x in r[12] for x in KINDS) for r in ledger_rows if r[9] == "yes")
LEDGER_VALUE = (f"{N_LOOKS} looks: {N_H28} in H28's files (3 + recount), {N_PLAN - 1} D-checks with a protocol, "
                f"{len(AUDITS)} code audits {AUDITS}; every first number after {H28_SHA} {ALL_AFTER}; locked cell {N_LOCKED}, "
                f"all include 0 {N_LOCKED_ALL0}; above 0 for captions {N_ABOVE}")
LEDGER_SRC = ("results/h21/code-audit-20261226-r47/ledger.tsv:2-20; results/h21/review-20261226-r61.md:86-95; "
              "results/h21/review-20261226-r62.md:58-68; results/h21/review-20261226-r63.md:42-52; row sources in ledger.tsv here")
M1_RULE = "results/h21/m1-h28-posthoc-chain/ledger.md"
H28R, CHK = "results/h28/report.md", "results/h28/check.md"

# ================================================================ Appendix E, the count passage (r62, r63)
L1777 = next(n for n in PRINTED if "D46 to D55 name ten checks of this pool" in TEX[n - 1])
s_777 = ("D46 to D55 name ten checks of this pool made after H28's result, each with a protocol committed before its code and a "
         "report under results/h21/.")
judge(L1777, SEC, s_777, "ten checks, D46-D55: each protocol after H28's result, committed alone before run.py, report under results/h21/",
      ["D46 to D55 name ten checks of this pool made after H28's result"], ORDER_VALUE,
      "git log of docs/research/experiments/d4{6..9},d5{0..5}-*/protocol.md and results/h21/<d>/run.py",
      ORDER_OK and len(ORDER) == 10, "git")
judge(L1777, SEC, s_777, "of this pool: each of the ten run.py files names H28's files; D56 (dev pool) and D57 (H27) do not",
      ["ten checks of this pool"], f"read results/h28: {sum(READS_H28.values())} of 10; D56, D57 name no results/h28: {OTHER_POOL}",
      "results/h21/d4{6..9},d5{0..5}-*/run.py; results/h21/d56-h21b-size-null/run.py; results/h21/d57-h27-size-null/run.py; "
      + tline("results/h21/review-20261226-r63.md", "**D56 is not a look at H28's pool.**"),
      all(READS_H28.values()) and all(OTHER_POOL.values()), "read")
L1778 = next(n for n in PRINTED if "nine code audits that computed a new reading," in TEX[n - 1])
s_778 = ("Counting H28's own three looks and its recount (below) and nine code audits that computed a new reading, random stream "
         "or search as well, at least 23 analyses looked at this pool after the result, each with the locked read known.")
judge(L1778, SEC, s_778, "H28's files: three looks and the recount (ledger rows 1 to 4)",
      ["Counting H28's own three looks and its recount (below)"], f"{N_H28} rows: second round, order-free, recount, order check",
      f"{tline(H28R, '## A second set of descriptions')}; {tline(H28R, '## Where the score goes')}; "
      f"{tline(H28R, '**Recount:** separate code')}; {tline(CHK, 'Every new number here is post hoc')}", N_H28 == 4, "counted",
      "unchanged words, re-read")
judge(L1778, SEC, s_778, "nine code audits (r37, r38, r41, r40, r42, r43, r44, r48, r49)",
      ["nine code audits that computed a new reading,"], f"{len(AUDITS)} audit rows: {AUDITS}",
      "ledger.tsv here, rows 5, 7, 9, 11, 13, 15, 17, 21, 23", len(AUDITS) == 9, "counted",
      "r45, r46 only recount stored numbers (r47.md:73-75); r50 audits D56, which reads the dev pool only")
quote(L1778, SEC, s_778, "the rule: a new reading, random stream or search (M1's words)", ["random stream or search as well"],
      M1_RULE, ["(another reading, another random stream or a new search)"])
judge(L1778 + 1, SEC, s_778, "at least 23 looks after the result (19 in r47's ledger + r61's 20 + r62's 21, 22 + r63's 23), a floor",
      ["at least 23 analyses looked at this pool after the result"], LEDGER_VALUE,
      LEDGER_SRC + "; results/h21/code-audit-20261226-r47.md:237 (a floor)", N_LOOKS == 23, "counted")
judge(L1778 + 1, SEC, s_778, "each with the locked read known: every row's first number is after H28's result 6bbb8252",
      ["each with the locked read known"], f"all {N_LOOKS} first-number commits after {H28_AT}: {ALL_AFTER}",
      "ledger.tsv here (column after)", ALL_AFTER, "git")
s_779 = "The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays \"not shown\"."
judge(L1778 + 1, SEC, s_779, "14 of 23 looks put an interval on the locked lead or a direct variant; all include 0",
      ["The 14 that put", "all include 0, so H28 stays \"not shown\""],
      f"rows {[r[0] for r in ledger_rows if r[6] == 'includes 0']}: {N_LOCKED}, every one includes 0",
      "ledger.tsv here (columns locked, locked source)", N_LOCKED == 14 and N_LOCKED_ALL0, "counted", "rows 21-23 add none")
s_780 = ("Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the "
         "pool's two parts, an interval method that the plan rules out, or another rival.")
judge(L1778 + 2, SEC, s_780, "16 of 23 looks put some other interval above 0 for captions",
      ["Sixteen put some other"], f"rows {[r[0] for r in ledger_rows if r[9] == 'yes']}: {N_ABOVE}",
      "ledger.tsv here (columns above 0, above-0 source)", N_ABOVE == 16, "counted", "rows 21-23 add none")
judge(L1778 + 3, SEC, s_780, "the six kinds cover every above-0 example", ["a unit's term, one seed or run"],
      "; ".join(f"{r[0]}: {r[12]}" for r in ledger_rows if r[9] == "yes")[:400], "ledger.tsv here (column kind)", KIND_OK, "counted",
      "unchanged words, re-read")
L1782 = next(n for n in PRINTED if "The random-member nulls of D54 and D55 below" in TEX[n - 1])
s_782 = "The random-member nulls of D54 and D55 below, and their recounts, put no new interval on any contrast."
ok20, w20, v20 = d54_above()
okc20, wc20, vc20 = d54_cell()
judge(L1782, SEC, s_782, "D54 and r48 (its recount) form no new interval: D54's one interval is its gate copy of the locked cell",
      ["The random-member nulls of D54 and D55 below, and their recounts, put no new interval on any"],
      f"D54: {vc20}; {v20}; r48: {r48_none()[0]}", f"{wc20}; {w20}; {r48_none()[1]}", ok20 and okc20 and r48_none()[2], "read")
judge(L1782, SEC, s_782, "D55 and r49 (its recount) form no interval", ["and their recounts, put no new interval on any"],
      f"D55: {d55_none()[0]}; r49: {r49_none()[0]}", f"{d55_none()[1]}; {r49_none()[1]}", d55_none()[2] and r49_none()[2], "read",
      "r49's 'about [-0.030, 0.058]' is stated as reasoning, not measured; review r63's tag at main.tex:1776 reads it the same way")
L1783 = next(n for n in PRINTED if "D47 its unit from D46, D49 the unit it leaves out" in TEX[n - 1])
s_783 = ("Some took their unit or question from earlier work: D47 its unit from D46, D49 the unit it leaves out from the "
         "one-unit-out check above, and D53 and D55 their questions from D52 and D54.")
quote(L1783, SEC, s_783, "D47 took CustomObstacles from D46", ["D47 its unit from D46"],
      "docs/research/experiments/d47-customobstacles-share/protocol.md",
      ["D46 (`results/h21/d46-h28-seeds-units/report.md`, protocol 5d733478) found that one unit, CustomObstacles, carries"],
      "unchanged words, re-read")
quote(L1783, SEC, s_783, "D49 left out PedestriansOnRoad because D45 found it carries m23", ["D49 the unit it leaves out"],
      "docs/research/experiments/d49-h28-other-rivals/protocol.md",
      ["and is PedestriansOnRoad, which carries m23's level on every fresh pool that reads high (D45), what puts m23 ahead?"],
      "unchanged words, re-read; see F8's note on 'above'")
quote(L1783, SEC, s_783, "D53 asked of the runs what D52 asked of the seeds", ["and D53 and D55"],
      "results/h21/d53-h28-run-count/report.md", ["D52 cut the same pool by seed. D53 cuts the same caption row by grouping run."])
quote(L1783 + 1, SEC, s_783, "D55 took its question from D54 (D54's limit: behaviour placed only in the caption row's null)",
      ["their questions from D52 and D54"], D55PR,
      ["D54 placed B3-behaviour against the caption row's null, not against a null of B3-behaviour's own sizes"])

# ================================================================ Appendix E, D54 (r62's wording from code audit r48)
D54PR = "docs/research/experiments/d54-h28-size-null/protocol.md"
nl = D54["readings"]["rank_averaged"]["null"]
pl = D54["readings"]["rank_averaged"]["places"]
L1815 = next(n for n in PRINTED if "score $0.073$ over 10{,}000 draws (the middle 95" in TEX[n - 1])
s_815 = ("Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, "
         "score 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), just above the random floor of "
         "0.069, and no draw reaches behaviour's 0.147 or the caption row's 0.167.")
num(L1815, SEC, s_815, "null median and its 2.5% and 97.5% quantiles (rank-averaged)", ["0.073", "0.068", "0.077"],
    [nl["quantiles"]["50"], nl["quantiles"]["2.5"], nl["quantiles"]["97.5"]],
    jline(D54P, ["readings", "rank_averaged", "null", "quantiles"]), needles=["score 0.073 over 10,000 draws",
                                                                              "lie between 0.068 and 0.077"], note="re-read")
b1 = pl["B1_random"]
judge(L1815, SEC, s_815, "just above the random floor: the null median sits 0.004 above B1 random, which is near the null's 4th percentile",
      ["just above", "the random floor of 0.069"],
      f"median {nl['quantiles']['50']:.4f} - B1 {b1['value']:.4f} = {nl['quantiles']['50'] - b1['value']:+.4f}; "
      f"{b1['at_or_above_count']} of 10,000 draws at or above B1",
      jline(D54P, ["readings", "rank_averaged", "places", "B1_random", "at_or_above_count"]) + "; " +
      tline("results/h21/code-audit-20261226-r48.md", "B1 random is near the bottom of the null"),
      0 < nl["quantiles"]["50"] - b1["value"] < 0.005 and b1["at_or_above_count"] > 9500)
num(L1815 + 1, SEC, s_815, "the random floor (B1 random, H28's floor)", ["0.069"], [b1["value"]],
    jline(D54P, ["readings", "rank_averaged", "places", "B1_random", "value"]), needles=["random floor of 0.069"], note="re-read")
num(L1815 + 1, SEC, s_815, "behaviour's and the caption row's scores", ["0.147", "0.167"],
    [pl["B3_behaviour"]["value"], pl["caption"]["value"]], jline(D54P, ["readings", "rank_averaged", "places", "B3_behaviour", "value"]),
    needles=["behaviour's 0.147 or the caption row's 0.167"], note="re-read")
s_816 = ("So the group sizes alone give neither the row's score nor any lead over behaviour (\"the lead does not come from the "
         "sizes\", in its plan's words), and a recount on another random stream agrees (code audit, post hoc).")
judge(L1815 + 1, SEC, s_816, "neither the row's score nor any lead over behaviour: no draw reaches the caption row or behaviour",
      ["So the group sizes alone give neither", "the row's score nor any lead over behaviour"],
      f"at or above: caption {pl['caption']['at_or_above_count']}, behaviour {pl['B3_behaviour']['at_or_above_count']}; "
      f"null max {nl['max']:.4f} < behaviour {pl['B3_behaviour']['value']:.4f}",
      jline(D54P, ["readings", "rank_averaged", "places", "B3_behaviour", "at_or_above_count"]) + "; " +
      tline("results/h21/code-audit-20261226-r48.md", "so the group sizes alone give neither the row's score nor its lead"),
      pl["B3_behaviour"]["at_or_above_count"] == 0 and pl["caption"]["at_or_above_count"] == 0 and nl["max"] < pl["B3_behaviour"]["value"])
judge(L1815 + 2, SEC, s_816, "answer in the plan's fixed words", ["\"the lead does not come from the sizes\", in its plan's words"],
      D54["answer"], jline(D54P, ["answer"]) + "; " + tline(D54PR, "p < 0.025 and s < 0.5: *the lead does not come from the sizes*"),
      D54["answer"] == "the lead does not come from the sizes", "read", "re-read")
R48C = text(f"{R48D}/compare.txt").splitlines()
seed48 = next(x for x in R48C if x.startswith("seed 48:"))
judge(L1815 + 2, SEC, s_816, "r48's seed-48 stream gives the same answer and fixed words", ["and a recount on",
      "another random stream agrees (code audit, post hoc)"], seed48[:140],
      f"{R48D}/compare.txt:{R48C.index(seed48) + 1}; " + tline("results/h21/code-audit-20261226-r48.md", "On another seed (48) it agrees within"),
      "answer 'the lead does not come from the sizes' equal" in seed48)
judge(L1815 + 3, SEC, s_816, "r48's recount was made after the locked read (so post hoc)", ["(code audit, post hoc)"],
      f"r48 a6be1299 {when('a6be1299')} after {H28_AT}", "git log; ledger.tsv here row 21", when("a6be1299") > H28_AT, "git")
s_818 = ("The routes are held fixed, so this describes the pool and does not test the lead, whose interval still includes 0: H28 "
         "stays \"not shown\".")
quote(L1815 + 3, SEC, s_818, "routes held fixed; a description of this pool, not a test of the lead",
      ["The routes are held fixed, so this describes the pool and does not test the"], D54PR,
      ["**It is not a significance test.**", "it holds the 963 routes fixed instead of resampling pairs"])
lw = word(*LOCKED["interval"])
judge(L1815 + 4, SEC, s_818, "the lead's locked interval includes 0; H28 reads not_shown", ["lead, whose interval still includes 0: H28 stays"],
      f"{LOCKED['delta']:+.4f} [{LOCKED['interval'][0]:.4f}, {LOCKED['interval'][1]:.4f}] {lw}; result "
      f"{load('results/h28/read-s27-31.json')['result']}",
      jline("results/h28/read-s27-31.json", ["caption_minus", "B3_behaviour", "delta"]) + "; " + jline("results/h28/read-s27-31.json", ["result"]),
      lw == "includes 0" and load("results/h28/read-s27-31.json")["result"] == "not_shown")

# ================================================================ Appendix E, D55 (r62, with code audit r49's wording from r63)
RD = D55["readings"]
L1823 = next(n for n in PRINTED if "D55 was planned after D54 and asks D54's question" in TEX[n - 1])
s_823 = "D55 was planned after D54 and asks D54's question of the two rivals."
d54_res = first("results/h21/d54-h28-size-null/results.json")
judge(L1823, SEC, s_823, "planned after D54: D54's results committed before D55's protocol, which says so",
      ["D55 was planned after D54"], f"D54 results {d54_res[0]} {d54_res[1]} < D55 protocol {ORDER['d55-h28-rival-size-null'][0]} "
      f"{ORDER['d55-h28-rival-size-null'][1]}", tline(D55PR, "after H28's locked read and D46 to D54") + "; git log",
      d54_res[1] < ORDER["d55-h28-rival-size-null"][1], "git")
quote(L1823, SEC, s_823, "D54's question (how far a row sits above a null of its own group sizes) asked of B3-behaviour and B3-infraction",
      ["and asks D54's question of the two rivals"], D55PR,
      ["D55 asks, for B3-behaviour and B3-infraction: how far does each real row sit above a null of its own group sizes"])
s_824 = ("Post hoc (D55), random members in behaviour's and the infraction log's own groups, with each group's place, size and "
         "overlaps with the others kept on every seed, score medians of 0.069 and 0.073 over 10,000 draws each, near the caption "
         "null's 0.073, and no draw reaches the real rows' 0.147 and 0.168.")
judge(L1823, SEC, s_824, "post hoc: D55's label", ["Post hoc (D55)"], D55["label"][:60], jline(D55P, ["label"]),
      D55["label"].startswith("post hoc"))
quote(L1823 + 1, SEC, s_824, "the null keeps each group's place, size and every overlap on every seed",
      ["with each group's place, size and overlaps with the others kept on every seed"], D55PR,
      ["every group keeps its place and, on every seed, its number of routes, as in D54;",
       "every overlap is kept too: on every seed, the number of routes held by any given set of groups"])
num(L1823 + 1, SEC, s_824, "null medians of B3-behaviour and B3-infraction (rank-averaged)", ["0.069", "0.073"],
    [RD["B3_behaviour"]["rank_averaged"]["null"]["quantiles"]["50"], RD["B3_infraction"]["rank_averaged"]["null"]["quantiles"]["50"]],
    jline(D55P, ["readings", "B3_behaviour", "rank_averaged", "null", "quantiles"]) + "; " +
    jline(D55P, ["readings", "B3_infraction", "rank_averaged", "null", "quantiles"]), needles=["score medians of 0.069", "and 0.073 over"])
judge(L1823 + 2, SEC, s_824, "10,000 draws for each rival", ["over 10,000 draws each"], str(D55["null_draws"]), jline(D55P, ["null_draws"]),
      D55["null_draws"] == 10000)
num(L1823 + 2, SEC, s_824, "the caption null's median (D54's, as D55 stores it)", ["0.073"],
    [D55["comparison"]["B3_behaviour"]["rank_averaged"]["caption_null_median"]],
    jline(D55P, ["caption_from_d54", "rank_averaged", "null_median"]), needles=["near the caption null's 0.073"])
num(L1823 + 2, SEC, s_824, "the real rows' scores", ["0.147", "0.168"],
    [RD["B3_behaviour"]["rank_averaged"]["real"]["value"], RD["B3_infraction"]["rank_averaged"]["real"]["value"]],
    jline(D55P, ["readings", "B3_behaviour", "rank_averaged", "real", "value"]) + "; " +
    jline(D55P, ["readings", "B3_infraction", "rank_averaged", "real", "value"]), needles=["the real rows' 0.147 and 0.168"])
reach = {r: (RD[r]["rank_averaged"]["real"]["at_or_above_count"], RD[r]["rank_averaged"]["null"]["max"],
             RD[r]["rank_averaged"]["real"]["value"]) for r in ("B3_behaviour", "B3_infraction")}
judge(L1823 + 2, SEC, s_824, "no draw reaches either real row (0 of 10,000; null maximum below each)", ["no draw reaches the real rows'"],
      "; ".join(f"{r}: at or above {c}, max {m:.4f} < {v:.4f}" for r, (c, m, v) in reach.items()),
      jline(D55P, ["readings", "B3_behaviour", "rank_averaged", "real", "at_or_above_count"]) + "; " +
      jline(D55P, ["readings", "B3_infraction", "rank_averaged", "real", "at_or_above_count"]),
      all(c == 0 and m < v for c, m, v in reach.values()))
CMP = D55["comparison"]
s_826 = ("Measured from each row's own null, the caption row's margin exceeds behaviour's by +0.017 of the +0.021 lead and differs "
         "from the infraction log's by less than 0.001.")
num(L1823 + 3, SEC, s_826, "caption margin minus behaviour's margin, and the lead it is part of", ["+0.017", "+0.021"],
    [CMP["B3_behaviour"]["rank_averaged"]["difference"], CMP["B3_behaviour"]["rank_averaged"]["caption_minus_rival"]],
    jline(D55P, ["comparison", "B3_behaviour", "rank_averaged", "difference"]) + "; " +
    jline(D55P, ["comparison", "B3_behaviour", "rank_averaged", "caption_minus_rival"]),
    needles=["exceeds behaviour's by +0.017 of the +0.021 lead"], note="+0.0208 = +0.0174 + 0.0034 (null median gap)")
R49S = load(f"{R49D}/recount-seed49.json")["readings"]["B3_infraction"]["rank_averaged"]["d"]
judge(L1823 + 3, SEC, s_826, "caption margin minus the infraction log's margin is below 0.001 (on D55's stream and on r49's seed 49)",
      ["differs from the infraction", "log's by less than 0.001"],
      f"{CMP['B3_infraction']['rank_averaged']['difference']:+.6f} (seed 55), {R49S:+.6f} (seed 49)",
      jline(D55P, ["comparison", "B3_infraction", "rank_averaged", "difference"]) + "; " +
      jline(f"{R49D}/recount-seed49.json", ["readings", "B3_infraction", "rank_averaged", "d"]),
      0 <= CMP["B3_infraction"]["rank_averaged"]["difference"] < 0.001 and 0 <= R49S < 0.001)
R49C = text(f"{R49D}/compare.txt").splitlines()
s49 = next(i for i, x in enumerate(R49C) if x.startswith("== seed 49"))
words49 = [x for x in R49C[s49:] if "words equal" in x]
s_827 = "A recount on another random stream agrees (code audit, post hoc)."
judge(L1823 + 4, SEC, s_827, "r49's seed-49 stream: every fixed word equal", ["A recount on another random stream agrees (code audit, post hoc)"],
      f"{len(words49)} reading lines on seed 49, all 'words equal True': {all('words equal True' in x for x in words49)}",
      f"{R49D}/compare.txt:{s49 + 1}; " + tline("results/h21/code-audit-20261226-r49.md", "On another seed (49) it agrees within"),
      len(words49) == 4 and all("words equal True" in x for x in words49))
judge(L1823 + 4, SEC, s_827, "r49's recount was made after the locked read (so post hoc)", ["(code audit, post hoc)"],
      f"r49 98ec5bbd {when('98ec5bbd')} after {H28_AT}", "git log; ledger.tsv here row 23", when("98ec5bbd") > H28_AT, "git")
s_828 = "These are points without an interval, with the routes held fixed."
judge(L1823 + 4, SEC, s_828, "points without an interval: D55 forms no interval", ["These are points without an interval,"],
      d55_none()[0], d55_none()[1], d55_none()[2])
quote(L1823 + 5, SEC, s_828, "the routes are held fixed", ["with the routes held fixed."], D55PR,
      ["it holds the 963 routes fixed instead of resampling pairs"])

# ================================================================ Appendix G, Timeline, checklist (r62, r63)
L2368 = next(n for n in PRINTED if "The 55 post hoc checks reported here, at least nine more" in TEX[n - 1])
s_g = ("The 55 post hoc checks reported here, at least nine more of the dev pool and fresh seeds that are not, H27b's descriptive "
       "readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of "
       "D46 to D49 add more.")
judge(L2368, SG, s_g, "55 reported", ["The 55 post hoc checks reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L2368, SG, s_g, "at least nine more not reported, of the dev pool (D56 and r54's) and fresh seeds",
      ["at least nine more of the dev pool and fresh seeds that are not"], UNREP_VALUE, UNREP_SRC,
      N_UNREPORTED >= 9 and LATER_STATE["D56"], "counted")
WITH_IV = [r[1] for r in ledger_rows if r[1].startswith("code audit") and (r[6] == "includes 0" or r[9] == "yes")]
NO_IV = [r[1] for r in ledger_rows if r[1].startswith("code audit") and r[6] == "none" and r[9] == "no"]
judge(L2368, SG, s_g, "audits with intervals reread H28 (r37, the group-order reading) and D46 to D49 only; r43, r44, r48, r49 form none",
      ["audits' rereadings of D46 to D49 add more"], f"with an interval: {WITH_IV}; none: {NO_IV}", "ledger.tsv here",
      len(WITH_IV) == 5 and len(NO_IV) == 4 and all(x.split(" of ")[0] in ("code audit r43", "code audit r44", "code audit r48",
                                                                          "code audit r49") for x in NO_IV), "counted",
      "the bullet counts uncorrected intervals (review r61's tag at main.tex:2366)")
L2636 = next(n for n in PRINTED if "55 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07" in TEX[n - 1])
d55_res = first("results/h21/d55-h28-rival-size-null/results.json")
judge(L2636, STL, "2026-12-26 & 55 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount",
      "row dated 2026-12-26, when the count reached 55 (D55's results)", ["2026-12-26 & 55 reported post hoc checks"],
      f"{COUNT_VALUE}; D55 results {d55_res[0]} {d55_res[1]}", COUNT_SRC + "; git log results/h21/d55-h28-rival-size-null/results.json",
      COUNT_OK and d55_res[1].startswith("2026-12-26"), "counted")
L2776 = next(n for n in PRINTED if "those of the 55 reported post hoc checks" in TEX[n - 1])
judge(L2776, SCL, "The 42 final intervals, those of the 55 reported post hoc checks and at least nine unreported ones, H27b's and "
      "H28's are not corrected for each other (Section 6).", "55 reported and at least nine unreported",
      ["those of the 55 reported post hoc checks and at least nine unreported ones"], f"{COUNT_VALUE}; {UNREP_VALUE}", UNREP_SRC,
      COUNT_OK and N_UNREPORTED >= 9, "counted")

# ================================================================ cite audits r47 and r48: no printed word changed
CITE = {c: [x for x in git("show", "-U0", c, "--", TEXFILE).splitlines() if x[:1] in "+-" and x[:3] not in ("+++", "---")
            and x[1:].strip() and not x[1:].lstrip().startswith("%")] for c in ("323fcac7", "2b4cb849")}
CITE_OK = not any(CITE.values())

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
LAYOUT = {}
uncovered = [n for n in CHANGED if n not in COVERED and n not in LAYOUT]
TOP10_D55 = [n for n in range(L1823, L1823 + 6) if "top-10" in TEX[n - 1]]

# ================================================================ write and report
HEAD = ["id", "section", "main.tex line at " + BASE, "sentence", "claim", "printed", "source value", "source file:line",
        "verdict", "method", "note"]
with OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(HEAD) + "\n")
    for i, r in enumerate(rows, 1):
        f.write("\t".join([f"C{i:03d}", r[1], f"main.tex:{r[0]}", *[str(x).replace("\t", " ").replace("\n", " ") for x in r[2:]]]) + "\n")
LHEAD = ["id", "look", "protocol", "first number commit (PT)", "after H28's result", "plan before numbers", "locked cell",
         "locked source", "locked value", "above 0 for captions", "above-0 source", "above-0 value", "kind",
         "against r47 / r61 / r62 / r63"]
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
print(f"cite audits r47 (323fcac7) and r48 (2b4cb849) printed lines changed: {sum(map(len, CITE.values()))}")
print(f"top-10 in D55's sentences: {TOP10_D55}")
print(f"changed printed lines {len(CHANGED)}: {CHANGED}")
print(f"covered by a row {len([n for n in CHANGED if n in COVERED])}, layout {sorted(LAYOUT)}, uncovered {uncovered}")
for r in rows:
    if r[7] != "S":
        print(f"{r[7]} main.tex:{r[0]} {r[3]} | printed {r[4]!r} | source {r[5]} | {r[6]}")
fails = LINE_ERRORS + LEDGER_FAIL + ([f"uncovered {uncovered}"] if uncovered else []) + ([] if CITE_OK else ["cite audit printed change"]) \
    + ([] if sum(EIGHT_STATE.values()) == 8 else ["r54's eight changed"])
for e in fails:
    print("FAIL", e)
sys.exit(1 if fails else 0)
