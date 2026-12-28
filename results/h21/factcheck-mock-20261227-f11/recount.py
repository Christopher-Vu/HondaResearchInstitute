"""F11 fact check: every printed sentence of docs/mock-paper/neurips/main.tex added or changed after fact check F9.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261227-f11/recount.py

F9 judged main.tex at 9501cd68 and made no fix. The range here is PREV = 9501cd68 to BASE = fe082e93 (origin/main): reviews
r64 (7d79013c, ca03e491), r65 (c378d748) and r66 (52ebd261), and cite audits r49 to r53 (8bee6b35, 752df209, 5a2ec549,
b2a5181b, d3906261), which change no printed word. Reads main.tex at BASE with git show, so line numbers stay fixed while the working
tree is edited. The helpers and ledger rows 1 to 23 are F9's code (results/h21/factcheck-mock-20261226-f9/recount.py); rows 24
and 25 (review r66's looks: D58 and code audit r52's seed-52 stream) are added, and the post hoc count gains D57 and D59. Every
claim asserts that its printed needles are on the named line or the next two printed lines. Each value is read from the
committed file the claim rests on; nothing is rerun. A coverage check lists every changed printed line that no row reaches.
Writes claims.tsv and ledger.tsv beside this file. It opens nothing under gaps/sealed/, no UniAD route, axis or sealed file
(UniAD per-unit points are read from docs/research/comparison-table.md and results/h21/chance-floor/report.md, as fact checks
since 2026-12-20 have done) and nothing under docs/paper/.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "fe082e93"
PREV = "9501cd68"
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





# ================================================================ the post hoc count: 57 reported, at least ten not
# F9 recounted 55. Review r64 printed D57 and review r66 printed D59, both in Appendix E's paragraph Reading against the dev pool.
# Each must have a protocol committed alone before its code, and each must be named on a printed line. Review r66 adds D58 to
# the unreported; D60 landed after r66 and is unprinted too.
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
DEV_FOLDERS = ["d57-h27-size-null", "d59-collapsed-size-null"]   # printed by r64 and r66
for d in D_FOLDERS + DEV_FOLDERS:
    PROTOCOL[d] = f"docs/research/experiments/{d}/protocol.md"
BOOKKEEPING = re.compile(r"\d+ -> \d+|= 42 \(|uncounted|not counted|recounted here from the tags")


def named(key):
    needle = {"H28 second round": "second-round.md", "fixed-units": "results/h27/fixed-units"}.get(key, f"results/h21/{key}")
    tags = [i + 1 for i, t in enumerate(TEX) if needle in t and not BOOKKEEPING.search(t)]
    if key.startswith("d5"):  # D50-D59 are named in print as "(D5x)"
        tags += [n for n in PRINTED if f"(D{key[1:3]})" in TEX[n - 1]]
    return tags


present = {k: (ROOT / p).exists() for k, p in PROTOCOL.items()}
unnamed = [k for k in PROTOCOL if not named(k)]
N_REPORTED = len(PROTOCOL)
R54 = next(t for t in TEX if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
eight_txt = R54.split("are not counted:")[1].split("; also uncounted")[0]
EIGHT = [x.strip() for x in re.split(r",| and ", re.sub(r"\s*\([^)]*\)", "", eight_txt)) if x.strip()]
EIGHT_STATE = {f: (ROOT / f"results/h21/{f}/protocol.md").exists() and f not in PROTOCOL
               and not any(f in TEX[n - 1] for n in PRINTED) for f in EIGHT}
# D56 (r63: not printed), D58 (r66: not printed, named in the count passage as not reported) and D60 (landed after r66)
LATER = {"D56": "d56-h21b-size-null", "D58": "d58-size-null-per-unit", "D60": "d60-margin-d-interval"}
L_COUNT = next(n for n in PRINTED if "an eleventh, D58, splits D54's and D55's margins" in TEX[n - 1])
COUNT_LINES = set(range(L_COUNT, L_COUNT + 6))


def unprinted(k, f):
    """protocol on main; no printed line names its folder or "(Dxx)"; a bare mention only in the count passage"""
    bare = [n for n in PRINTED if re.search(rf"\b{k}\b", TEX[n - 1])]
    return ((ROOT / f"docs/research/experiments/{f}/protocol.md").exists()
            and not any(f"({k})" in TEX[n - 1] or f in TEX[n - 1] for n in PRINTED) and set(bare) <= COUNT_LINES)


LATER_STATE = {k: unprinted(k, f) for k, f in LATER.items()}
D58_MENTIONS = [n for n in PRINTED if re.search(r"\bD58\b", TEX[n - 1])]
N_UNREPORTED = sum(EIGHT_STATE.values()) + sum(LATER_STATE.values())
NEW_PROTOCOLS = [x for x in git("log", "--since=2026-12-24 18:00 -0800", "--diff-filter=A", "--name-only", "--format=",
                                BASE, "--", "*protocol.md").split("\n") if x.strip()]
COUNT_OK = len(LISTED) == 41 and N_REPORTED == 57 and all(present.values()) and not unnamed and len(EIGHT) == 8
COUNT_VALUE = (f"{N_REPORTED} reported ({len(LISTED)} listed + fixed-units + D44, D45, H28 round 2 + D46-D55 + D57, D59; "
               f"protocols present {all(present.values())}; unnamed {unnamed})")
UNREP_VALUE = (f"{sum(EIGHT_STATE.values())} of r54's {len(EIGHT)} still unprinted with protocols; unprinted: "
               f"{', '.join(f'{k} {v}' for k, v in LATER_STATE.items())} (D58 named only on lines {D58_MENTIONS}); so "
               f"{N_UNREPORTED} unreported; protocols added since 2026-12-24 18:00 PT: "
               f"{sorted(p.split('/')[3][:3] for p in NEW_PROTOCOLS)}")
UNREP_OK = N_UNREPORTED >= 10 and sum(EIGHT_STATE.values()) == 8 and LATER_STATE["D56"] and LATER_STATE["D58"]
tag_line = next(i + 1 for i, t in enumerate(TEX) if "and results/h27/fixed-units = 42" in t)
r54_line = next(i + 1 for i, t in enumerate(TEX) if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
COUNT_SRC = (f"main.tex:{tag_line} (folder tag), main.tex:{r54_line} (r54's eight); protocol files; "
             "docs/research/experiments/d57-h27-size-null/protocol.md:1; docs/research/experiments/d59-collapsed-size-null/protocol.md:1")
UNREP_SRC = (COUNT_SRC + "; docs/research/experiments/d56-h21b-size-null/protocol.md:1; "
             "docs/research/experiments/d58-size-null-per-unit/protocol.md:1; docs/research/experiments/d60-margin-d-interval/protocol.md:1")

H28_SHA, H28_AT = first("results/h28/read-s27-31.json")
ORDER = {}
for d in D_FOLDERS + ["d58-size-null-per-unit"]:
    psha, pat = first(f"docs/research/experiments/{d}/protocol.md")
    rsha, rat = first(f"results/h21/{d}/run.py")
    ORDER[d] = (psha, pat, alone(psha), rsha, rat, (ROOT / f"results/h21/{d}/report.md").exists())
ORDER_OK = all(p > H28_AT and a and r > p and rep for _, p, a, _, r, rep in ORDER.values())
ORDER_VALUE = f"H28 result {H28_SHA} {H28_AT}; " + "; ".join(
    f"{d[:3]} protocol {p} {pt[5:16]} alone {a}, run.py {r} {rt[5:16]}, report {rep}" for d, (p, pt, a, r, rt, rep) in ORDER.items())
# D57 and D59: protocol committed alone, before run.py and before the first results.json
DEV_ORDER = {}
for d in DEV_FOLDERS:
    psha, pat = first(f"docs/research/experiments/{d}/protocol.md")
    rsha, rat = first(f"results/h21/{d}/run.py")
    jsha, jat = first(f"results/h21/{d}/results.json")
    DEV_ORDER[d] = (psha, pat, alone(psha), rsha, rat, jsha, jat)
DEV_ORDER_OK = all(a and p < r <= j for _, p, a, _, r, _, j in DEV_ORDER.values())
DEV_ORDER_VALUE = "; ".join(f"{d[:3]} protocol {p} {pt[5:16]} alone {a}, run.py {r} {rt[5:16]}, results {j} {jt[5:16]}"
                            for d, (p, pt, a, r, rt, j, jt) in DEV_ORDER.items())
# "of this pool": each of D46 to D55 and D58 reads H28's files (D58 through D54's and D55's loaders); D56, D57, D59 and D60 do not
H28_REF = re.compile(r'results/h28|"h28"|read-s27-31|axes-s27-31|def h28_pool')
READS_H28 = {d: bool(H28_REF.search(text(f"results/h21/{d}/run.py"))) for d in ORDER}
NOT_H28 = {f[:3]: not re.search(r'results/h28|"h28"|read-s27-31|axes-s27-31', text(f"results/h21/{f}/run.py"))
           for f in ("d56-h21b-size-null", "d57-h27-size-null", "d59-collapsed-size-null", "d60-margin-d-interval")}
D57PR, D59PR = (f"docs/research/experiments/{d}/protocol.md" for d in DEV_FOLDERS)
D57P, D59P = (f"results/h21/{d}/results.json" for d in DEV_FOLDERS)
D58P, D58PR = "results/h21/d58-size-null-per-unit/results.json", "docs/research/experiments/d58-size-null-per-unit/protocol.md"

D55PR = "docs/research/experiments/d55-h28-rival-size-null/protocol.md"
# ================================================================ the look ledger (r47's 19 rows + r61's row 20 + r62's 21, 22 + r63's 23 + r66's 24, 25)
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
    (24, "D58 per-unit split on P5", "953c276e", "9cb0266f", "none: no interval", None, None, ""),
    (25, "code audit r52 of D58 (seed-52 stream)", None, "bbd993d6", "none: no interval", None, None, ""),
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
R52D = "results/h21/code-audit-20261226-r52"


def d58_none():
    ok = no_interval("results/h21/d58-size-null-per-unit/results.json") and not re.search(
        r"bootstrap|percentile_interval|\bci\b", text("results/h21/d58-size-null-per-unit/run.py"), re.I)
    return "no interval or bootstrap key in results.json or run.py; report: 'Every number below is a point ... with no interval'", \
        tline("results/h21/d58-size-null-per-unit/report.md", "point on a fixed set of routes, with no interval"), ok


def r52_none():
    ok = no_interval(f"{R52D}/recount-seed52.json") and no_interval(f"{R52D}/recount-seed58.json")
    return "no interval key in either recount; r52: 'It forms no interval and puts nothing above 0'", \
        tline("results/h21/code-audit-20261226-r52.md", "It forms no interval and puts nothing above 0"), ok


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
    24: d58_none,
    25: r52_none,
}
# review r62's rows 21 and 22 and review r63's row 23: the first-number commit and "none" / "no" in each row
REVIEW_ROW = {21: ("results/h21/review-20261226-r62.md", "| first number | a6be1299"),
              22: ("results/h21/review-20261226-r62.md", "| first number | a6be1299, 2026-12-26 13:03:17 PT (`recount-seed48.json`) | edca56ed"),
              23: ("results/h21/review-20261226-r63.md", "| first number | 98ec5bbd"),
              24: ("results/h21/review-20261227-r66.md", "| first number | 9cb0266f"),
              25: ("results/h21/review-20261227-r66.md", "| first number | bbd993d6")}


def review_row_ok(lid):
    path, words = REVIEW_ROW[lid]
    t = re.sub(r"\s+", " ", text(path))
    k = t.find(words)
    seg = t[k:k + 1500]   # the row's own table: its locked-cell and above-0 lines follow its first-number line
    return k >= 0 and "| locked cell | none" in seg and "| above 0 for captions | no" in seg
R47 = {r["id"]: r for r in csv.DictReader(open(ROOT / "results/h21/code-audit-20261226-r47/ledger.tsv", encoding="utf-8"),
                                            delimiter="\t")}
ledger_rows, LEDGER_FAIL = [], []


FIRST_FILE = {21: f"{R48D}/recount-seed48.json", 22: D55P, 23: f"{R49D}/recount-seed49.json",
              24: "results/h21/d58-size-null-per-unit/results.json", 25: f"{R52D}/recount-seed52.json"}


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
              "results/h21/review-20261226-r62.md:58-68; results/h21/review-20261226-r63.md:42-52; "
              "results/h21/review-20261227-r66.md:49-69; row sources in ledger.tsv here")
M1_RULE = "results/h21/m1-h28-posthoc-chain/ledger.md"
R66 = "results/h21/review-20261227-r66.md"
D54PR = "docs/research/experiments/d54-h28-size-null/protocol.md"
D57, D59, D58 = load(D57P), load(D59P), load(D58P)
S42, S6, SA, SEC, SEH, SG, STL, SCL = ("Section 4.2", "Section 6", "App. A", "App. E, H28", "App. E, H27", "App. G",
                                       "App. H (Timeline)", "Checklist 7")


def R(words):
    """the one line of main.tex, printed or comment, that holds these words (raw TeX)"""
    hits = [i + 1 for i, t in enumerate(TEX) if words in t]
    assert len(hits) == 1, (words, hits)
    return hits[0]


def P(words):
    """the printed line that holds these words (raw TeX)"""
    hits = [n for n in PRINTED if words in TEX[n - 1]]
    assert len(hits) == 1, (words, hits)
    return hits[0]


def no_key(path, pat=r'"[^"]*(interval|bootstrap|ci_low|ci_high)[^"]*"\s*:'):
    return not re.search(pat, text(path), re.I)


# ================================================================ Section 4.2 (r64, r66): the reported count
L741 = P("dev-pool and fresh-seed")
s_741 = "So are Section 6's 57 dev-pool and fresh-seed checks, none corrected."
judge(L741, S42, s_741, "57 dev-pool and fresh-seed post hoc checks reported", ["57 dev-pool and fresh-seed checks"], COUNT_VALUE,
      COUNT_SRC, COUNT_OK, "counted")
NONE_IV_57_59 = no_key(D57P) and no_key(D59P)
judge(L741, S42, s_741, "none corrected: D57 and D59, the two added, are not significance tests and store no interval",
      ["none corrected"], f"D57, D59 results.json hold no interval key: {NONE_IV_57_59}",
      f"{tline(D57PR, 'It is not a significance test')}; {tline(D59PR, 'It is not a significance test')}", NONE_IV_57_59, "quoted",
      "the 55 before them: F5 to F9 (unchanged words)")

# ================================================================ Section 6 (r65): no fall of m23 is shown
H27R, H27BR, H27PR = "results/h27/report.md", "results/h27b/report.md", "docs/research/experiments/h27-fresh-seeds/protocol.md"
L1132 = P("seeds no fall of m23 is shown")
s_1132 = ("On fresh SimLingo seeds no fall of m23 is shown (no conclusion, then high at 2.18), but those seeds reuse the searched "
          "model and pairs, so they cannot rule out selection.")
h27_nc = "## Locked decision: `no_conclusion`" in text(H27R) and "m23's ratio to the random-group floor on the fresh pool is **1.27**" \
    in re.sub(r"\s+", " ", text(H27R))
judge(L1132, S6, s_1132, "no conclusion: H27's locked word for m23 (ratio 1.27, above the 'fell' bar of 1.2)",
      ["no fall of m23 is shown (no conclusion"], "no_conclusion; R 1.27; fell at 1.2 or below", f"{H27R}:7; {H27R}:12-13",
      h27_nc and 1.27 > 1.2, "quoted")
num(L1132, S6, s_1132, "then high at 2.18: H27b's locked word and ratio", ["2.18"], [2.18], f"{H27BR}:8-9",
    needles=["then high at 2.18"], note="'**2.18**' and 'Result: **`high`**' in the Decision section")
h27b_high = "Result: **`high`**" in text(H27BR)
fell_words = [ln for ln in text(H27PR).splitlines() if ln.startswith("| `fell` |")]
judge(L1132, S6, s_1132, "no fall is shown: neither locked fresh-seed test (H27, H27b) read 'fell'; the protocol's 'fell' is R <= 1.2",
      ["seeds no fall of m23 is shown"], f"H27 no_conclusion {h27_nc}; H27b high {h27b_high}; 'fell' rule: {fell_words[0][:40]}",
      f"{tline(H27PR, '| `fell` | R <= 1.2')}; {H27R}:7; {H27BR}:9", h27_nc and h27b_high and len(fell_words) == 1, "quoted",
      "H27's report says m23 descriptively fell below its in-sample range (report.md:42, :52); no locked word reads 'fell'")
quote(L1132, S6, s_1132, "those seeds reuse the searched model (SimLingo) and pairs: H21b's configs with only the route seed changed",
      ["but those seeds reuse"], H27PR, ["`f2d-h21b-s25.yaml` unchanged except `route.seed` (27, 28)"],
      "unchanged words on the changed line")

# ================================================================ Section 6 (r64, r66): the limits list
L1177 = P("reported here and at least ten not")
s_1177 = "Post hoc checks add more, all descriptive: 57 reported here and at least ten not."
judge(L1177, S6, s_1177, "57 reported here", ["57 reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L1177, S6, s_1177, "at least ten not reported (r54's eight, D56 and D58; D60 also unprinted)", ["at least ten not"],
      UNREP_VALUE, UNREP_SRC, UNREP_OK, "counted", "D60 (protocol 88d22a58) landed after r66; a floor, so 'at least ten' holds with eleven")
DESCR = {d[:3]: "post hoc, descriptive" in text(f"docs/research/experiments/{d}/protocol.md")[:400].lower() for d in DEV_FOLDERS}
judge(L1177, S6, s_1177, "all descriptive: D57 and D59 say 'Post hoc, descriptive' in their protocol headers",
      ["descriptive: 57 reported here"], f"{DESCR}", f"{D57PR}:3; {D59PR}:3", all(DESCR.values()), "quoted",
      "the 55 before them: F5 part R, F7 to F9")

# ================================================================ Appendix A (r66, concern 444): TF++ and UniAD units
CT = "docs/research/comparison-table.md"
ct = text(CT).splitlines()
tf_cap = [float(x) for x in re.findall(r"\d\.\d\d", ct[99])]
tf_beh = [float(x) for x in re.findall(r"\d\.\d\d", ct[100])]
L1298 = P("It is above behaviour on every TF++ unit")
s_1298 = ("It is above behaviour on every TF++ unit and, at the point, on both UniAD units, though on RightConstruction both are "
          "at chance (0.03 against 0.02).")
judge(L1298, SA, s_1298, "TF++: caption above B3-behaviour on all six units (per-unit points)", ["It is above behaviour on every TF++ unit"],
      f"caption {tf_cap}, behaviour {tf_beh}", f"{CT}:100-101",
      ct[99].startswith("| TF++ | caption") and ct[100].startswith("| TF++ | B3-behaviour") and len(tf_cap) == len(tf_beh) == 6
      and all(c > b for c, b in zip(tf_cap, tf_beh)), "read")
ua_cap = [float(x) for x in re.search(r"caption ([\d.]+) / ([\d.]+) / [\d.]+ \(Ped / RightConstr", ct[29]).groups()]
ua_beh = [float(x) for x in re.search(r"B3-behaviour ([\d.]+) / ([\d.]+) / [\d.]+", ct[36]).groups()]
UA_UNITS = "two primary units, PedestriansOnRoad and RightConstruction" if \
    "PedestriansOnRoad, RightConstruction." in text("results/h21/chance-floor/report.md") else "?"
judge(L1298, SA, s_1298, "UniAD: caption above B3-behaviour at the point on both primary units (PedestriansOnRoad, RightConstruction)",
      ["at the point, on both UniAD units"], f"caption {ua_cap}, behaviour {ua_beh}; {UA_UNITS}",
      f"{CT}:30; {CT}:37; results/h21/chance-floor/report.md:59; main.tex:{R('UniAD units with 16 and 11 of 837 failing routes')} (units with 16 and 11 failing routes)",
      all(c > b for c, b in zip(ua_cap, ua_beh)) and UA_UNITS != "?", "read",
      "Wall (caption 0.15, behaviour 0.07) is not a primary UniAD unit and has no floor (chance-floor/report.md:168)")
pt_rows = ct[95:103]
judge(L1298 - 2, SA, "... CustomObstacles (0.32 against 0.17), the unit that adds the most to the lead on fresh seeds (Appendix E; all "
      "point estimates, with no per-unit interval).", "the per-unit numbers are points: the per-unit table prints no interval",
      ["point estimates, with no per-unit interval)"], f"{len(pt_rows)} table lines, none with a bracketed interval", f"{CT}:96-103",
      not any("[" in x for x in pt_rows), "read", "unchanged words; r66 moved the next sentence to its own line")
num(L1298, SA, s_1298, "RightConstruction points, caption and B3-behaviour", ["0.03", "0.02"], [ua_cap[1], ua_beh[1]],
    f"{CT}:30; {CT}:37", needles=["(0.03 against 0.02)"])
CF = "results/h21/chance-floor/report.md"
cf = text(CF).splitlines()
rc_head = next(i for i, t in enumerate(cf) if t.startswith("RightConstruction (11 failing routes)"))
rc_rows = [t for t in cf[rc_head:rc_head + 18] if re.match(r"\| \d+ \|", t)]
cap_sh = [float(t.split("|")[5].split("/")[1].strip(" *")) for t in rc_rows]
beh_sh = [float(t.split("|")[8].split("/")[1].strip(" *")) for t in rc_rows]
judge(L1298, SA, s_1298, "both at chance on RightConstruction: a large share of null-2 draws reaches each score",
      ["though on RightConstruction both are at chance"],
      f"conservative shares by size: caption {min(cap_sh)} to {max(cap_sh)}, behaviour {min(beh_sh)} to {max(beh_sh)}; "
      "report: 'caption ... is at chance on RightConstruction'",
      f"{CF}:{rc_head + 5}-{rc_head + 16}; {tline(CF, 'is at chance on RightConstruction')}",
      len(rc_rows) == 12 and min(cap_sh) > 0.05 and min(beh_sh) > 0.05, "read",
      f"Section 4.2 already prints caption's 53% to 62% there (main.tex:{R('which 53\\% to 62\\% of draws reach')})")

# ================================================================ Appendix E, H28: the count passage (r66)
L1801 = P("an eleventh, D58, splits D54's and D55's margins")
s_1801 = ("D46 to D55 name ten checks of this pool made after H28's result, each with a protocol committed before its code and a "
          "report under results/h21/; an eleventh, D58, splits D54's and D55's margins below by unit and is not reported here.")
o58 = ORDER["d58-size-null-per-unit"]
judge(L1801, SEC, s_1801, "an eleventh check of this pool: D58's protocol committed alone after H28's result and before run.py; "
      "report under results/h21/; run.py reads P5 (D54's and D55's loaders)", ["an eleventh, D58"],
      f"d58 protocol {o58[0]} {o58[1]} alone {o58[2]}, run.py {o58[3]} {o58[4]}, report {o58[5]}; reads H28 "
      f"{READS_H28['d58-size-null-per-unit']}; all eleven {ORDER_OK}",
      f"git log of {D58PR} and results/h21/d58-size-null-per-unit/run.py; results/h21/d58-size-null-per-unit/run.py:65-66",
      ORDER_OK and all(READS_H28.values()), "git")
spl = D58["splits"]["H28"]
judge(L1801, SEC, s_1801, "splits D54's and D55's margins by unit: D58's H28 cell splits the caption row's, behaviour's and the "
      "infraction log's margins", ["splits D54's and D55's margins below by unit"], f"splits.H28 rows {sorted(spl)}",
      jline(D58P, ["splits", "H28"]), {"caption", "B3_behaviour", "B3_infraction"} <= set(spl), "read")
judge(L1801, SEC, s_1801, "not reported here: no D58 number is printed; 'D58' appears only in the count passage",
      ["and is not reported here"], f"printed lines naming D58: {D58_MENTIONS}; unprinted {LATER_STATE['D58']}",
      f"main.tex printed lines; {tline(R66, '**448. D58: not printed.**')}", LATER_STATE["D58"], "counted")
L1802 = P("three looks and its recount (below) and ten code audits that computed a new reading,")
s_1802 = ("Counting H28's own three looks and its recount (below) and ten code audits that computed a new reading, random stream "
          "or search as well, at least 25 analyses looked at this pool after the result, each with the locked read known.")
judge(L1802, SEC, s_1802, "H28's files: three looks and the recount (ledger rows 1 to 4)",
      ["three looks and its recount (below)"], f"{N_H28} rows: second round, order-free, recount, order check",
      f"{tline(H28R, '## A second set of descriptions')}; {tline(H28R, '## Where the score goes')}; "
      f"{tline(H28R, '**Recount:** separate code')}; {tline(CHK, 'Every new number here is post hoc')}", N_H28 == 4, "counted",
      "unchanged words, re-read")
judge(L1802, SEC, s_1802, "ten code audits (r37, r38, r40 to r44, r48, r49, r52)", ["ten code audits that computed a new reading,"],
      f"{len(AUDITS)} audit rows: {AUDITS}", "ledger.tsv here, rows 5, 7, 9, 11, 13, 15, 17, 21, 23, 25",
      len(AUDITS) == 10 and "r52" in AUDITS, "counted",
      "r51 and r53 read H27's and H21b's pools only; not looks under r47's definition (review r66, concern 445)")
quote(L1802, SEC, s_1802, "the rule: a new reading, random stream or search (M1's words)", ["random stream or search as well"],
      M1_RULE, ["(another reading, another random stream or a new search)"])
judge(L1802, SEC, s_1802, "at least 25 looks after the result (r63's 23 + r66's 24 and 25), a floor",
      ["at least 25 analyses looked at this pool after the result"], LEDGER_VALUE,
      LEDGER_SRC + "; results/h21/code-audit-20261226-r47.md:237 (a floor)", N_LOOKS == 25, "counted",
      "review r66 gives 28 under a routes-only reading (D57, r51, D59); D60 reads no H28 file")
judge(L1802, SEC, s_1802, "each with the locked read known: every row's first number is after H28's result 6bbb8252",
      ["each with the locked read known"], f"all {N_LOOKS} first-number commits after {H28_AT}: {ALL_AFTER}",
      "ledger.tsv here (column after)", ALL_AFTER, "git")
s_1803 = "The 14 that put an interval on the locked lead or on a direct variant of it all include 0, so H28 stays \"not shown\"."
judge(L1802, SEC, s_1803, "14 of 25 looks put an interval on the locked lead or a direct variant; all include 0",
      ["The 14 that put", "all include 0, so H28 stays \"not shown\""],
      f"rows {[r[0] for r in ledger_rows if r[6] == 'includes 0']}: {N_LOCKED}, every one includes 0",
      "ledger.tsv here (columns locked, locked source)", N_LOCKED == 14 and N_LOCKED_ALL0, "counted", "rows 24 and 25 add none")
s_1804 = ("Sixteen put some other interval above 0 for captions: on another metric, a unit's term, one seed or run, one of the "
          "pool's two parts, an interval method that the plan rules out, or another rival.")
judge(L1802 + 2, SEC, s_1804, "16 of 25 looks put some other interval above 0 for captions", ["Sixteen put some other"],
      f"rows {[r[0] for r in ledger_rows if r[9] == 'yes']}: {N_ABOVE}", "ledger.tsv here (columns above 0, above-0 source)",
      N_ABOVE == 16 and KIND_OK, "counted", "unchanged line, re-read because its base moved from 23 to 25; rows 24 and 25 add none")
L1806 = P("The random-member nulls of D54 and D55 below, D58 and the recounts")
s_1806 = "The random-member nulls of D54 and D55 below, D58 and the recounts put no new interval on any contrast."
ok20, w20, v20 = d54_above()
okc20, wc20, vc20 = d54_cell()
judge(L1806, SEC, s_1806, "D54 and r48 (its recount) form no new interval: D54's one interval is its gate copy of the locked cell",
      ["The random-member nulls of D54 and D55 below"], f"D54: {vc20}; {v20}; r48: {r48_none()[0]}",
      f"{wc20}; {w20}; {r48_none()[1]}", ok20 and okc20 and r48_none()[2], "read", "as F9 (C016)")
judge(L1806, SEC, s_1806, "D55 and r49 (its recount) form no interval", ["D58 and the recounts put no new interval on any contrast"],
      f"D55: {d55_none()[0]}; r49: {r49_none()[0]}", f"{d55_none()[1]}; {r49_none()[1]}", d55_none()[2] and r49_none()[2],
      "read", "as F9 (C017)")
judge(L1806, SEC, s_1806, "D58 and r52 (its recount) form no interval", ["D58 and the recounts put no new interval"],
      f"D58: {d58_none()[0]}; r52: {r52_none()[0]}", f"{d58_none()[1]}; {r52_none()[1]}", d58_none()[2] and r52_none()[2], "read")

# the scope of "the recounts": unqualified, it takes in every recount the passage names, and some of those put new intervals
RECOUNTS_IV = [r[1] for r in ledger_rows if (r[0] == 3 or r[1].startswith("code audit")) and (r[6] == "includes 0" or r[9] == "yes")]
h28_rc = tline(H28R, "gives the same scores and +0.021 [-0.024, 0.060]")
judge(L1806, SEC, s_1806, "scope: 'the recounts' (no possessive) covers the recounts the passage names, H28's own among them",
      ["D58 and the recounts put no new interval"],
      f"recounts on this pool that put a new interval: {RECOUNTS_IV}; H28's recount: +0.021 [-0.024, 0.060] with other draws",
      f"{h28_rc}; ledger.tsv here, rows 3, 5, 7, 9, 11, 13", not RECOUNTS_IV, "read",
      "wrong as worded, right as meant (D54's, D55's and D58's own recounts, r48, r49, r52, the three rows above); fixed: 'their recounts'")

# ================================================================ Appendix E, H28: D54 (r64, concern 432)
nl = D54["readings"]["rank_averaged"]["null"]
L1840 = P("score a median of $0.073$ over 10{,}000 draws")
s_1840 = ("Post hoc (D54), random members in the caption row's own groups, with each group's place and size kept on every seed, "
          "score a median of 0.073 over 10,000 draws (the middle 95% of draws lie between 0.068 and 0.077), ...")
num(L1840, SEC, s_1840, "the null's median (rank-averaged), the statistic now named", ["0.073"], [nl["quantiles"]["50"]],
    jline(D54P, ["readings", "rank_averaged", "null", "quantiles"]), needles=["score a median of 0.073 over 10,000 draws"],
    note=f"the mean {nl['mean']:.6f} rounds the same; D55's sentence sets its medians beside 'the caption null's 0.073'")

# ================================================================ Appendix E, H27 (r64, r66): D57
TWO = D57["pools"]["two_seed"]
RD7 = {r: v["rank_averaged"] for r, v in TWO["readings"].items()}
L1941 = P("The locked sentence's ``random groups'' are the floor's")
s_1941 = "The locked sentence's \"random groups\" are the floor's, disjoint and of one size (Section 3)."
quote(L1941, SEH, s_1941, "the locked sentences name 'random groups', and R is the ratio to the floor", ["The locked sentence's \"random groups\""],
      H27PR, ["the search finalist's level is between its in-sample level and random groups"],
      f"the floor: {tline(H27PR, 'null 2 best-size mean')}")
quote(L1941, SEH, s_1941, "the floor's groups are disjoint and of one size (null 2: 10 disjoint random axes of s failing routes each)",
      ["are the floor's, disjoint and of one size"], CF, ["10 disjoint random axes of s failing routes each"],
      f"main.tex:{R('Null~2 draws 10 disjoint axes of')} prints the same definition in Appendix C")
L1942 = P("Post hoc (D57), planned after this reading")
s_1942 = ("Post hoc (D57), planned after this reading and many checks of H27 were known, random members from the same seed fill each "
          "H27 row's own groups instead, with each group's place, size and overlaps with the others kept on every seed, as in D55 above.")
quote(L1942, SEH, s_1942, "post hoc, planned after H27's locked read and many checks (D15 to D45)",
      ["Post hoc (D57), planned after this reading and many checks of H27 were known"], D57PR,
      ["It was designed after H27's locked read (`no_conclusion`, m23's ratio 1.27"])
o57 = DEV_ORDER["d57-h27-size-null"]
judge(L1942, SEH, s_1942, "planned: protocol committed alone before run.py and results", ["Post hoc (D57)"],
      f"protocol {o57[0]} {o57[1]} alone {o57[2]}, run.py {o57[3]} {o57[4]}, results {o57[5]} {o57[6]}",
      f"git log of {D57PR}, results/h21/d57-h27-size-null/run.py and results.json", o57[2] and o57[1] < o57[4] <= o57[6], "git")
quote(L1942, SEH, s_1942, "same-seed members fill each row's own groups; place, size and overlaps kept on every seed (D55's class rule)",
      ["with each group's place, size and overlaps with the others kept on every seed, as in D55 above"], D57PR,
      ["So every group keeps its place, its route count on every seed and every overlap on every seed"],
      f"same-seed members: protocol.md:19-20; D55's class rule, imported through D56's run.py (tag at main.tex:{R('r64, concern 434 (decided: print)')})")
L1943 = P("10{,}000 draws per row the seven null medians are 0.93 to 1.00 times the floor")
s_1943 = "Over 10,000 draws per row the seven null medians are 0.93 to 1.00 times the floor."
ratios = [v["null_median_over_B1"] for v in RD7.values()]
num(L1943, SEH, s_1943, "draws per row; the lowest and highest null median over B1 random (the floor) of the seven rows",
    ["10,000", "0.93", "1.00"], [D57["null_draws"], min(ratios), max(ratios)],
    f"{jline(D57P, ['null_draws'])}; {D57P} pools.two_seed.readings.*.rank_averaged.null_median_over_B1",
    needles=["10,000 draws per row the seven null medians are 0.93 to 1.00 times the floor"],
    note=f"{len(RD7)} rows; B1 random is the floor: m23's real_over_B1 {RD7['m23']['real_over_B1']:.4f} is H27's printed 1.27")
s_1944 = ("Of the draws, 2 reach m23's 0.125 (1.34 times its null's median of 0.094), 27 reach m40's and 76 reach behaviour's 0.117 "
          "(1.28 times its 0.091); none reaches the other four rows.")
m, b = RD7["m23"], RD7["B3_behaviour"]
num(L1943, SEH, s_1944, "m23: draws at or above, real score, times its null's median, the median",
    ["2", "0.125", "1.34", "0.094"], [m["real"]["at_or_above_count"], m["real"]["value"], m["times_null"], m["null"]["quantiles"]["50"]],
    jline(D57P, ["pools", "two_seed", "readings", "m23", "rank_averaged", "real"]),
    needles=["2 reach m23's 0.125 (1.34 times its null's median of 0.094)"])
num(L1943 + 1, SEH, s_1944, "m40: draws at or above", ["27"], [RD7["m40"]["real"]["at_or_above_count"]],
    jline(D57P, ["pools", "two_seed", "readings", "m40", "rank_averaged", "real"]), needles=["27 reach m40's"])
num(L1943 + 1, SEH, s_1944, "B3-behaviour: draws at or above, real score, times its null's median, the median",
    ["76", "0.117", "1.28", "0.091"], [b["real"]["at_or_above_count"], b["real"]["value"], b["times_null"], b["null"]["quantiles"]["50"]],
    jline(D57P, ["pools", "two_seed", "readings", "B3_behaviour", "rank_averaged", "real"]),
    needles=["76 reach behaviour's 0.117 (1.28 times its 0.091)"])
other4 = {r: RD7[r]["real"]["at_or_above_count"] for r in ("j09", "B3_infraction", "query-mean", "img-mean-allseq")}
judge(L1943 + 1, SEH, s_1944, "none reaches the other four rows (j09, B3-infraction, query-mean, img-mean-allseq)",
      ["none reaches the other four"], f"at or above: {other4}", f"{D57P} pools.two_seed.readings.*.rank_averaged.real",
      set(other4.values()) == {0} and len(RD7) == 7, "read", "holds on r51's 100,000-draw stream too (review r66, concern 440)")
C7 = TWO["comparison"]
s_1946 = ("Measured from each row's own null, m23's margin exceeds behaviour's by 0.006 of its +0.008 lead (on top-10 behaviour's is "
          "larger by 0.036), and on PedestriansOnRoad m23 scores below its null's mean (0.061 against 0.075).")
L1946 = P("m23's margin exceeds behaviour's by 0.006 of its")
num(L1946, SEH, s_1946, "d (m23's margin minus behaviour's) and the lead it is part of", ["0.006", "+0.008"],
    [C7["rank_averaged"]["difference"], C7["rank_averaged"]["m23_minus_B3_behaviour"]],
    jline(D57P, ["pools", "two_seed", "comparison", "rank_averaged", "difference"]))
num(L1946, SEH, s_1946, "top-10 d, behaviour's margin the larger", ["0.036"], [-C7["top10"]["difference"]],
    jline(D57P, ["pools", "two_seed", "comparison", "top10", "difference"]), needles=["behaviour's is larger by 0.036"],
    note=f"word '{C7['top10']['word']}'")
pu = TWO["per_unit"]["m23"]["F2D_PedestriansOnRoad"]
num(L1946 + 2, SEH, s_1946, "m23 on PedestriansOnRoad: real score and its null's mean", ["0.061", "0.075"], [pu["real"], pu["null_mean"]],
    jline(D57P, ["pools", "two_seed", "per_unit", "m23", "F2D_PedestriansOnRoad"]),
    needles=["PedestriansOnRoad m23 scores below its null's mean (0.061 against 0.075)"])
R51D = "results/h21/code-audit-20261226-r51"
R51 = load(f"{R51D}/recount-seed51.json")["pools"]["two_seed"]
r51r = {r: v["rank_averaged"] for r, v in R51["readings"].items()}
r51_words = (agrees("0.93", min(v["null_median_over_B1"] for v in r51r.values())) and
             agrees("1.00", max(v["null_median_over_B1"] for v in r51r.values())) and agrees("1.34", r51r["m23"]["times_null"])
             and agrees("1.28", r51r["B3_behaviour"]["times_null"]) and agrees("0.006", R51["compared"]["rank_averaged"]["d"])
             and agrees("0.036", -R51["compared"]["top10"]["d"])
             and all(r51r[r]["real"]["at_or_above"] == 0 for r in other4)
             and agrees("0.061", R51["per_unit"]["m23"]["F2D_PedestriansOnRoad"]["real"])
             and agrees("0.075", R51["per_unit"]["m23"]["F2D_PedestriansOnRoad"]["null_mean"]))
r51_seed57 = "1202 fields compared; largest difference 0.00e+00" in text(f"{R51D}/compare.txt")
r51_sha, r51_at = first(f"{R51D}/recount-seed51.json")
s_1948 = "A recount on another random stream agrees (code audit, post hoc)."
judge(L1946 + 2, SEH, s_1948, "r51 (separate code) equals D57 on seed 57, and on its seed-51 stream every printed rounded number and "
      "'none of the other four' hold", ["A recount on another random stream agrees (code"],
      f"seed 57 equal {r51_seed57}; seed 51 printed values hold {r51_words}; counts there 2, 25, 85 (D57's own stream gives "
      f"2, 27, 76); call 'keep, with corrections in wording'",
      f"{R51D}/compare.txt:1; {R51D}/recount-seed51.json; {tline('results/h21/code-audit-20261226-r51.md', '**Call: keep, with corrections in wording.**')}",
      r51_seed57 and r51_words, "read")
judge(L1946 + 2, SEH, s_1948, "post hoc: r51's stream committed after H28's locked read and after D57's results",
      ["(code", "audit, post hoc)"], f"r51 {r51_sha} {r51_at}; D57 results {o57[5]} {o57[6]}",
      f"git log {R51D}/recount-seed51.json", r51_at > o57[6] > H28_AT, "git")
s_1949 = "These are points without an interval, with the routes held fixed, and the locked reading stays no conclusion."
judge(L1946 + 3, SEH, s_1949, "points without an interval: D57's results.json holds no interval key", ["These are points without an interval"],
      f"no interval key {no_key(D57P)}", D57P, no_key(D57P), "read")
quote(L1946 + 3, SEH, s_1949, "routes held fixed", ["with the routes held fixed"], D57PR, ["It holds the 393 routes fixed"])
judge(L1946 + 3, SEH, s_1949, "the locked reading stays no conclusion", ["the locked reading stays no conclusion"], D57["label"][:80],
      jline(D57P, ["label"]), "cannot change H27's locked no_conclusion" in D57["label"], "read")

# ================================================================ Appendix E, H27 (r66): D59
L1951 = P("D59, planned after D57 and its recount, asks the same")
s_1951 = "D59, planned after D57 and its recount, asks the same with each pair's seed copies counted once."
o59 = DEV_ORDER["d59-collapsed-size-null"]
quote(L1951, SEH, s_1951, "planned after D57 and its recount (code audit r51)", ["D59, planned after D57 and its recount"], D59PR,
      ["It was designed after D56 (H21b) and D57 (H27) and their code audits (r50, r51) had been read"])
judge(L1951, SEH, s_1951, "planned: protocol committed alone after D57's results and r51's stream, before run.py and results",
      ["D59, planned after D57"], f"protocol {o59[0]} {o59[1]} alone {o59[2]}, run.py {o59[3]} {o59[4]}, results {o59[5]} {o59[6]}; "
      f"D57 results {o57[6]}, r51 {r51_at}", f"git log of {D59PR}, results/h21/d59-collapsed-size-null/run.py and results.json",
      o59[2] and o57[6] < r51_at < o59[1] < o59[4] <= o59[6], "git")
quote(L1951, SEH, s_1951, "the same question with each pair's seed copies counted once", ["asks the same with each pair's seed copies counted once"],
      D59PR, ["does each row still score above random groups of its own shape when a pair's seed copies count once?"])
TW9 = D59["pools"]["two_seed"]["cells"]["primary"]
R9 = {r: v for r, v in TW9["rank_averaged"]["rows"].items()}
L1952 = P("counted by distinct scenarios (slice and twin kept apart, as in D51 above) after the same shuffle")
s_1952 = ("Post hoc and descriptive (D59), counted by distinct scenarios (slice and twin kept apart, as in D51 above) after the same "
          "shuffle, the nulls on H27 rise and widen: 108 of 10,000 draws reach m23's 0.119, but 283 reach behaviour's 0.124 and 3,760 "
          "reach m40's, so those two no longer sit in their nulls' top 2.5% (behaviour's 2.8% is two Monte Carlo standard errors from "
          "that line), and behaviour's margin exceeds m23's by 0.004 (by 0.041 on top-10).")
judge(L1951, SEH, s_1952, "post hoc and descriptive: D59's label", ["Post hoc and descriptive (D59)"], D59["label"][:60],
      jline(D59P, ["label"]), D59["label"].startswith("post hoc, descriptive"), "read")
judge(L1952, SEH, s_1952, "counted by distinct scenarios, slice and twin kept apart: D26's any-copy rule, an item is a pair with its role",
      ["counted by distinct scenarios (slice and twin kept apart, as in D51 above)"], str(D59["collapse"])[:120],
      jline(D59P, ["collapse"]), "D26" in json.dumps(D59["collapse"]) or "any" in json.dumps(D59["collapse"]), "read",
      "D51 is printed with the same phrase (main.tex, Appendix E, H28) and used D26's rule (D51 protocol)")
quote(L1952, SEH, s_1952, "after the same shuffle: D56's and D57's within-seed shuffle on routes, then the collapse",
      ["after the same shuffle"], D59PR, ["**Relabelling: D56's and D57's own-shape rule, imported**"],
      "the relabelled groups are then scored at route level and under the any-copy collapse (protocol.md:85-86)")
rise = {r: (v["route"]["null"]["quantiles"]["50"] < v["any"]["null"]["quantiles"]["50"], v["route"]["null"]["sd"] < v["any"]["null"]["sd"])
        for r, v in R9.items()}
D59R = "results/h21/d59-collapsed-size-null/report.md"
judge(L1952, SEH, s_1952, "the nulls on H27 rise and widen: every two-seed row's collapsed null median and SD exceed its route-level ones",
      ["the nulls on H27 rise and widen"], f"median up, SD up by row: {rise}; report: medians +0.004 to +0.014, SDs 1.01 to 1.39 times",
      f"{D59P} pools.two_seed.cells.primary.rank_averaged.rows.*.route/any.null; {D59R}:62-64",
      all(a and s for a, s in rise.values()), "read",
      "on H21b they 'mostly' widen (j09 0.94 times, code audit r53), but the sentence speaks of H27; three-seed not printed")
num(L1952 + 1, SEH, s_1952, "m23: draws at or above, of 10,000, and its collapsed real score", ["108", "10,000", "0.119"],
    [R9["m23"]["any"]["real"]["at_or_above_count"], D59["null_draws"], R9["m23"]["any"]["real"]["value"]],
    f"{D59P} pools.two_seed.cells.primary.rank_averaged.rows.m23.any.real", needles=["108 of 10,000 draws reach m23's 0.119"])
num(L1952 + 1, SEH, s_1952, "B3-behaviour: draws at or above and its collapsed real score; m40: draws at or above",
    ["283", "0.124", "3,760"], [R9["B3_behaviour"]["any"]["real"]["at_or_above_count"], R9["B3_behaviour"]["any"]["real"]["value"],
                                R9["m40"]["any"]["real"]["at_or_above_count"]],
    f"{D59P} pools.two_seed.cells.primary.rank_averaged.rows.{{B3_behaviour,m40}}.any.real",
    needles=["283 reach behaviour's 0.124 and 3,760 reach m40's"])
shares = {r: R9[r]["any"]["real"]["share_at_or_above"] for r in ("B3_behaviour", "m40", "m23")}
judge(L1952 + 1, SEH, s_1952, "those two no longer in their nulls' top 2.5%: shares above 0.025 collapsed, below it at route level (D57)",
      ["so those two no longer sit in"], f"collapsed shares {shares}; D57 route-level counts behaviour 76, m40 27 of 10,000",
      f"{D59P}; {D57P}", shares["B3_behaviour"] > 0.025 and shares["m40"] > 0.025 and shares["m23"] < 0.025
      and b["real"]["at_or_above_count"] < 250 and RD7["m40"]["real"]["at_or_above_count"] < 250, "read")
se = (0.025 * 0.975 / D59["null_draws"]) ** 0.5
judge(L1952 + 2, SEH, s_1952, "behaviour's 2.8%, two Monte Carlo standard errors from the 0.025 line", ["behaviour's 2.8% is two Monte Carlo standard errors"],
      f"share {shares['B3_behaviour']}; report: '0.0283, is 2.0 Monte Carlo SEs of 0.0017 above 0.025'",
      f"{D59P}; {tline(D59R, 'its share, 0.0283, is 2.0 Monte')}",
      agrees("2.8", 100 * shares["B3_behaviour"]) and "is 2.0 Monte" in text(D59R), "quoted",
      "code audit r53: 0.0289 and 0.0285 on two fresh streams, 'about 2 standard errors from the 0.025 line'")
CA, CT10 = TW9["rank_averaged"]["comparison"]["any"], TW9["top10"]["comparison"]["any"]
num(L1952 + 2, SEH, s_1952, "collapsed d: behaviour's margin minus m23's, rank-averaged and top-10", ["0.004", "0.041"],
    [-CA["difference"], -CT10["difference"]], f"{D59P} pools.two_seed.cells.primary.{{rank_averaged,top10}}.comparison.any.difference",
    needles=["behaviour's margin exceeds", "m23's by 0.004 (by 0.041 on top-10)"],
    note=f"words '{CA['word']}' and '{CT10['word']}'; margins m23 {CA['m23_margin']:.4f}, behaviour {CA['B3_behaviour_margin']:.4f}")
H9 = D59["pools"]["h21b"]["cells"]["primary"]["rank_averaged"]["rows"]
s_1955 = "On H21b, the dev pool that chose m23, 785 draws reach behaviour's score and 6 reach m23's."
num(L1952 + 3, SEH, s_1955, "H21b: draws at or above behaviour's and m23's collapsed scores", ["785", "6"],
    [H9["B3_behaviour"]["any"]["real"]["at_or_above_count"], H9["m23"]["any"]["real"]["at_or_above_count"]],
    f"{D59P} pools.h21b.cells.primary.rank_averaged.rows.{{B3_behaviour,m23}}.any.real",
    needles=["785 draws reach behaviour's score and 6 reach m23's"])
judge(L1952 + 3, SEH, s_1955, "H21b is the dev pool that chose m23 (so not evidence)", ["On H21b, the dev pool that chose m23"],
      D59["label"][:70], jline(D59P, ["label"]), "H21b chose m23" in D59["label"], "read")
s_1956 = "The routes are again held fixed, and the locked reading stays no conclusion."
quote(L1952 + 4, SEH, s_1956, "routes held fixed", ["The routes are again held fixed"], D59PR, ["Each pool's routes are held fixed"])
judge(L1952 + 4, SEH, s_1956, "the locked reading stays no conclusion", ["the locked reading stays no conclusion"], D59["label"][:90],
      jline(D59P, ["label"]), "cannot change H27's locked no_conclusion" in D59["label"] and no_key(D59P), "read",
      "D59's results.json holds no interval key")

# ================================================================ the non-looks: D57, r51, D59, r53 and D60 (review r66, concern 445)
NON_LOOK = {**NOT_H28,
            "r51": not re.search(r"results/h28|read-s27", " ".join(text(f"{R51D}/{f}") for f in ("recount.py", "compare.py"))),
            "r53": not re.search(r"results/h28|read-s27", text("results/h21/code-audit-20261227-r53/recount.py"))}
H28_3 = load("results/h28/read-s27-29.json")["rows"]
D57_3 = {r: v["rank_averaged"]["real"]["value"] for r, v in D57["pools"]["three_seed"]["readings"].items()}
SAME_3 = all(abs(H28_3[r]["rank_averaged"] - v) < 1e-12 for r, v in D57_3.items())
R47_DEF = "**H28's pool** means the caption row on SimLingo seeds 27 to 31" in text("results/h21/code-audit-20261226-r47.md")
NON_LOOK_VALUE = (f"name no H28 file: {NON_LOOK}; r47's definition present {R47_DEF}; D57's three-seed real rows equal H28's "
                  f"seeds-27-to-29 rival rows {SAME_3} ({len(D57_3)} rows), so a routes-only reading counts them (r66: 28)")

# ================================================================ Appendix G, Timeline, checklist (r64, r66)
L2413 = P("The 57 post hoc checks reported here, at least ten more")
s_g = ("The 57 post hoc checks reported here, at least ten more of the dev pool and fresh seeds that are not, H27b's descriptive "
       "readings and its recount, and H28's secondary, order-free and group-order readings, its recount and audits' rereadings of "
       "D46 to D49 add more.")
judge(L2413, SG, s_g, "57 reported", ["The 57 post hoc checks reported here"], COUNT_VALUE, COUNT_SRC, COUNT_OK, "counted")
judge(L2413, SG, s_g, "at least ten more not reported, of the dev pool (D56, D58, r54's) and fresh seeds",
      ["at least ten more of the dev pool and fresh seeds that are not"], UNREP_VALUE, UNREP_SRC, UNREP_OK, "counted")
WITH_IV = [r[1] for r in ledger_rows if r[1].startswith("code audit") and (r[6] == "includes 0" or r[9] == "yes")]
NO_IV = [r[1] for r in ledger_rows if r[1].startswith("code audit") and r[6] == "none" and r[9] == "no"]
judge(L2413, SG, s_g, "audits with intervals reread H28 (r37) and D46 to D49 only; r43, r44, r48, r49, r52 form none",
      ["audits' rereadings of D46 to D49 add more"], f"with an interval: {WITH_IV}; none: {NO_IV}", "ledger.tsv here",
      len(WITH_IV) == 5 and [x.split(" of ")[0] for x in NO_IV] == ["code audit r43", "code audit r44", "code audit r48",
                                                                    "code audit r49", "code audit r52"], "counted",
      "the bullet counts uncorrected intervals; D57, D59 and r51 form none")
L2683 = P("57 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07")
d59_res = first(D59P)
judge(L2683, STL, "2026-12-27 & 57 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07, and H27b's recount",
      "row dated 2026-12-27, when the count reached 57 (D59's results)", ["2026-12-27 & 57 reported post hoc checks"],
      f"{COUNT_VALUE}; D59 results {d59_res[0]} {d59_res[1]}", COUNT_SRC + f"; git log {D59P}",
      COUNT_OK and d59_res[1].startswith("2026-12-27"), "counted")
L2825 = P("those of the 57 reported post hoc checks")
judge(L2825, SCL, "The 42 final intervals, those of the 57 reported post hoc checks and at least ten unreported ones, H27b's and "
      "H28's are not corrected for each other (Section 6).", "57 reported and at least ten unreported",
      ["those of the 57 reported post hoc checks and at least ten unreported ones"], f"{COUNT_VALUE}; {UNREP_VALUE}", UNREP_SRC,
      COUNT_OK and UNREP_OK, "counted")

# ================================================================ cite audits r49 to r53: no printed word changed
CITES = {"r49": "8bee6b35", "r50": "752df209", "r51": "5a2ec549", "r52": "b2a5181b", "r53": "d3906261"}
CITE = {c: [x for x in git("show", "-U0", sha, "--", TEXFILE).splitlines() if x[:1] in "+-" and x[:3] not in ("+++", "---")
            and x[1:].strip() and not x[1:].lstrip().startswith("%")] for c, sha in CITES.items()}
CITE_OK = not any(CITE.values())

# ================================================================ fixes, checked on the working tree
FIXES = [("D58 and the recounts put no new interval on any contrast", "D58 and their recounts put no new interval on any contrast",
          "fact check F11 (results/h21/factcheck-mock-20261227-f11/report.md): \"D58 and the recounts\" -> \"D58 and their recounts\"")]
FIX_STATE = [(old not in WORK_PRINTED and new in WORK_PRINTED and tag in WORK) for old, new, tag in FIXES]
WORK_DIFF = [x for x in git("diff", "-U0", BASE, "--", TEXFILE).splitlines() if x[:1] in "+-" and x[:3] not in ("+++", "---")]
WORK_PRINTED_DIFF = [x for x in WORK_DIFF if x[1:].strip() and not x[1:].lstrip().startswith("%")]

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
uncovered = [n for n in CHANGED if n not in COVERED]

# ================================================================ write and report
HEAD = ["id", "section", "main.tex line at " + BASE, "sentence", "claim", "printed", "source value", "source file:line",
        "verdict", "method", "note"]
with OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(HEAD) + "\n")
    for i, r in enumerate(rows, 1):
        f.write("\t".join([f"C{i:03d}", r[1], f"main.tex:{r[0]}", *[str(x).replace("\t", " ").replace("\n", " ") for x in r[2:]]]) + "\n")
LHEAD = ["id", "look", "protocol", "first number commit (PT)", "after H28's result", "plan before numbers", "locked cell",
         "locked source", "locked value", "above 0 for captions", "above-0 source", "above-0 value", "kind",
         "against r47 / r61 / r62 / r63 / r66"]
with LEDGER_OUT.open("w", encoding="utf-8") as f:
    f.write("\t".join(LHEAD) + "\n")
    for r in ledger_rows:
        f.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")

count = {v: sum(r[7] == v for r in rows) for v in ("S", "W", "U")}
print(f"base {BASE}; prev {PREV}; claims {len(rows)}: S {count['S']}, W {count['W']}, U {count['U']}")
for sec in (S42, S6, SA, SEC, SEH, SG, STL, SCL):
    sel = [r for r in rows if r[1] == sec]
    print(f"  {sec}: {len(sel)} claims, S {sum(r[7] == 'S' for r in sel)}, W {sum(r[7] == 'W' for r in sel)}, U {sum(r[7] == 'U' for r in sel)}")
print("count:", COUNT_VALUE)
print("unreported:", UNREP_VALUE)
print("order:", ORDER_VALUE)
print("dev order:", DEV_ORDER_VALUE, DEV_ORDER_OK)
print("not H28:", NOT_H28)
print("ledger:", LEDGER_VALUE)
print("non-looks:", NON_LOOK_VALUE)
for r in ledger_rows:
    print(f"  row {r[0]:>2} {r[1][:38]:38} {r[3]} after {r[4]} plan {r[5]} locked {r[6]:10} above {r[9]:3} {r[13]}")
print(f"cite audits {CITES} printed lines changed: {sum(map(len, CITE.values()))}")
print(f"changed printed lines {len(CHANGED)}: {CHANGED}")
print(f"fixes applied in the working tree: {FIX_STATE}; working-tree diff against {BASE}: {len(WORK_DIFF)} lines, "
      f"{len(WORK_PRINTED_DIFF)} printed: {WORK_PRINTED_DIFF}")
print(f"covered by a row {len([n for n in CHANGED if n in COVERED])}, uncovered {uncovered}")
for r in rows:
    if r[7] != "S":
        print(f"{r[7]} main.tex:{r[0]} {r[3]} | printed {r[4]!r} | source {r[5]} | {r[6]}")
fails = LINE_ERRORS + LEDGER_FAIL + ([f"uncovered {uncovered}"] if uncovered else []) + ([] if CITE_OK else ["cite audit printed change"]) \
    + ([] if sum(EIGHT_STATE.values()) == 8 else ["r54's eight changed"]) + ([] if DEV_ORDER_OK else ["D57/D59 order"]) \
    + ([] if all(NON_LOOK.values()) and R47_DEF else [f"a non-look reads H28: {NON_LOOK}"]) \
    + ([] if all(FIX_STATE) and len(WORK_PRINTED_DIFF) == 2 else [f"fixes {FIX_STATE}, printed diff {WORK_PRINTED_DIFF}"])
for e in fails:
    print("FAIL", e)
sys.exit(1 if fails else 0)
