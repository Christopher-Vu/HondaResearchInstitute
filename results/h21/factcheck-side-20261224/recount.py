"""Judge every number and result claim in the three side documents review r50 did not check.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-side-20261224/recount.py

Documents (lines at base 42a78fc0): docs/mock-paper/main.tex (TEX), poster/poster-v3.html (POSTER) and the research
page, dashboard/src/app/research/page.tsx plus the components and data files it renders (PAGE). Each row: document,
file:line, claim, printed, value read from the source, source path, verdict. S = supported, W = wrong, U = unsupported.
A printed number is S when the source value rounds to it at the printed precision (ties either way). Before any
comparison, every printed needle must be on the named line (or the next two shown lines), so a wrong line stops the run.
The three documents are read as they were at BASE (git show), so the line numbers stay valid after the fixes. A last
part checks that the fixed main.tex in the working tree carries each correction, with its numbers from the sources.
Reads committed json and md, the three documents, git tags and the poster's figure files. It opens nothing under
gaps/sealed/ and no UniAD data file; under docs/paper/ it reads fig-chance.tex only, the figure main.tex prints.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "42a78fc0"
rows = []
LINE_ERRORS = []


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------- documents and how a line is shown
TEX_P = "docs/mock-paper/main.tex"
POSTER_P = "poster/poster-v3.html"
PAGE_P = "dashboard/src/app/research/page.tsx"
COMP = "dashboard/src/components/research/"
DOC = {p: git("show", f"{BASE}:{p}").splitlines() for p in [TEX_P, POSTER_P, PAGE_P] + [COMP + f for f in [
    "BlindModelClip.tsx", "ThreeModelsClip.tsx", "AgainstLuckClip.tsx", "Transfer.tsx", "ClosedLoop.tsx",
    "MethodSearch.tsx", "ResultsExplorer.tsx"]]}


def shown(path, line, n=3):
    lines = DOC[path]
    out, i = [], line - 1
    while len(out) < n and i < len(lines):
        t = lines[i]
        if not (path == TEX_P and t.lstrip().startswith("%")):
            out.append(t)
        i += 1
    t = " ".join(out)
    if path == TEX_P:
        for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " "), ("--", "-")):
            t = t.replace(a, b)
    if path == POSTER_P:
        t = re.sub(r"<[^>]+>", " ", t).replace("&nbsp;", " ")
        t = re.sub(r"\s+", " ", t)
    return t


def on_line(path, line, needles):
    t = shown(path, line)
    miss = [n for n in needles if n not in t]
    if miss:
        LINE_ERRORS.append(f"{path}:{line} does not show {miss}: {t[:160]}")


def decimals(s):
    s = s.replace("−", "-").lstrip("+-").replace(",", "").rstrip("%×x")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    q = 10 ** -decimals(printed)
    p = float(printed.replace("−", "-").replace(",", "").rstrip("%×x"))
    return abs(p - value) <= q / 2 + 1e-9


def add(doc, path, line, claim, printed, value, source, verdict, note=""):
    rows.append((doc, f"{path.split('/')[-1]}:{line}", claim, printed, value, source, verdict, note))


def num(doc, path, line, claim, printed, values, source, needles=None):
    """Printed numbers against source values, one to one."""
    printed = printed if isinstance(printed, list) else [printed]
    values = values if isinstance(values, list) else [values]
    on_line(path, line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(doc, path, line, claim, printed, [round(v, 4) for v in values], source, "S" if ok else "W")


def judge(doc, path, line, claim, needles, value, source, verdict, note=""):
    """A worded claim; `value` is what the source says, the verdict is decided by the caller's test."""
    on_line(path, line, needles)
    add(doc, path, line, claim, needles[0] if needles else "", value, source, verdict, note)


def quote(doc, path, line, claim, needles, src, span, words, note=""):
    """A claim checked against a source line that must hold the quoted words."""
    lo, hi = span if isinstance(span, tuple) else (span, span)
    t = " ".join(text(src).splitlines()[lo - 1:hi])
    missing = [w for w in words if w not in t]
    judge(doc, path, line, claim, needles, f"{src}:{lo}" + (f"-{hi}" if hi != lo else ""), src,
          "U" if missing else "S", note or (f"lacks {missing}" if missing else ""))


# ---------------------------------------------------------------- sources
CT_P = "docs/research/comparison-table.md"
CT = text(CT_P).splitlines()
NUM = re.compile(r"[+\-−]?\d[\d,]*\.\d+")


def nums(s):
    return [float(x.replace("−", "-").replace(",", "")) for x in NUM.findall(s)]


ROW_IDS = ["caption", "query-mean", "img-mean", "m23", "m40", "B3-infraction", "B7-pool"]
FINAL_LINE = dict(zip(ROW_IDS, range(12, 19)))
PRIM_LINE = dict(zip(ROW_IDS + ["B3-behaviour"], range(55, 63)))
OTHER_LINE = dict(zip(ROW_IDS[:6], range(83, 89)))
for name, i in {**FINAL_LINE, **PRIM_LINE, **OTHER_LINE}.items():
    assert name.split("-")[0].lower() in CT[i - 1].lower(), (name, i)
FINAL_COLS = ["UniAD primary", "UniAD all rule", "UniAD named", "pooled primary", "pooled all rule", "pooled named"]


def final(row, col):
    return nums(CT[FINAL_LINE[row] - 1])[3 * col:3 * col + 3]


BEHAVIOUR_FINAL = nums(CT[18])
assert len(BEHAVIOUR_FINAL) == 6


def prim(row, col):  # interim primary table; col 0 SimLingo, 1 TF++, 2 UniAD interim, 3 pooled interim
    cell = CT[PRIM_LINE[row] - 1].split("|")[2 + col]
    return nums(cell)  # [score, lead, low, high] or [score]


def other(row, col):  # col 0 SimLingo all rule, 1 SimLingo named, 2 TF++ all rule, 3 TF++ named, ...
    return nums(CT[OTHER_LINE[row] - 1].split("|")[2 + col])


def above(iv):
    return iv[1] > 0


def below(iv):
    return iv[2] < 0


CH_P = "results/h21/chance-floor/chance.json"
CH = load(CH_P)
UNI = CH["uniad"]
MULT = {(c["row"], c["unit"]): c for c in UNI["multiplicity"]["cells"]}
FLOOR_U = UNI["null2"]["best_size_mean"]
FLOOR_S = CH["simlingo"]["null2"]["best_size_mean"]
SIM_ABS = {k: v["score"] for k, v in CH["simlingo"]["normalised_vs_best_size_floor"].items()}
SIM_ABS["B3-infraction"] = 0.147  # the table's printed score; the rescored 0.1474 rounds to it
UNI_ABS = {k: v["score"] for k, v in UNI["table_rows"].items()}
P_P, T_P = "results/closed-loop/score-P.json", "results/closed-loop/score-T.json"
SP, ST, HOLM = load(P_P), load(T_P), load("results/closed-loop/holm.json")
CPF, CTF = load("results/closed-loop/checks-P-fixed.json"), load("results/closed-loop/checks-T-fixed.json")
H27 = load("results/h27/read.json")
H27B = load("results/h27b/results.json")
H28_P, H28R2_P = "results/h28/read-s27-31.json", "results/h28/round2/read-s27-31.json"
H28, H28R2 = load(H28_P), load(H28R2_P)


def rate(s, arm):
    a = s["arms"][arm]
    return 100 * a["failures"] / a["rollouts"]


def cmp_(s, key):
    c = s[key] if key in ("H1", "H2") else s["descriptive"][key]
    return [c["estimate"], *c["ci95"]], c


def tag_date(tag):
    out = git("for-each-ref", f"refs/tags/{tag}", "--format=%(taggerdate:iso)")
    return out[:10]


# ================================================================ TEX: docs/mock-paper/main.tex
D, F = "TEX", TEX_P
judge(D, F, 65, "two models used to develop methods; UniAD stayed blind until a pre-registered read", ["stayed blind until a pre-registered read"],
      "only UniAD's test pool stayed blind; its seed-24 dev screen was driven and partly seen before the tag", "docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954", "W",
      "the NeurIPS mock made the same fix in r22 (concern 143)")
num(D, F, 68, "UniAD final read: routes, failing", ["1,198", "837"], [1198, 837], CT_P + ":5-6")
cap_u = final("caption", 0)
ahead_u = [r for r in ROW_IDS if above(final(r, 0))]
judge(D, F, 68, "on UniAD the only row that ranks above behaviour is the caption row", ["the only row that ranks above behaviour"],
      f"rows above on UniAD primary: {ahead_u}; B3-infraction {final('B3-infraction', 0)}", CT_P + ":12,17",
      "S" if ahead_u == ["caption"] else "W", "the infraction log also ranks above behaviour on UniAD (Table 2, §3)")
num(D, F, 69, "caption minus B3-behaviour, UniAD primary", ["+0.048", "0.010", "0.114"], cap_u, CT_P + ":12")
act = ["query-mean", "img-mean", "m23", "m40", "B7-pool"]
judge(D, F, 70, "no activation method shown above behaviour; ties allow sizeable leads", ["No activation method is shown"],
      f"none above in UniAD primary; upper ends {[final(r, 0)[2] for r in act]}", CT_P + ":13-18",
      "S" if not any(above(final(r, 0)) for r in act) else "W")
best_share = min(c["null2_max_share_rounding_low"] for c in UNI["multiplicity"]["cells"])
judge(D, F, 72, "post hoc: on UniAD no row clearly beats random groups", ["no row clearly beats random groups"],
      "query-mean and caption shares' 95% intervals contain the bar 0.003125; no other cell within it", CH_P + " multiplicity", "S")
judge(D, F, 72, "... because the scores sit at the bottom of the metric's range", ["because the scores sit at the bottom"],
      "the chance report gives no cause; scores 0.013-0.078 of 1 are the bottom of the range, but 'because' is not tested",
      "results/h21/chance-floor/report.md", "U", "causal word with no source; fixed to 'and'")
quote(D, F, 73, "the results await an independent rescore", ["await an independent rescore"],
      "results/h21/rescore-final/report.md", (93, 96), ["have not arrived"])
num(D, F, 77, "Lane P: 34 targeted routes; A2 87.1% against A0 88.0%", ["34", "87.1", "88.0"],
    [SP["targeted_routes"], rate(SP, "A2"), rate(SP, "A0")], P_P)
h1p, _ = cmp_(SP, "H1")
num(D, F, 78, "Lane P H1, A0 - A2 (points)", ["+1.0", "-4.1", "8.0"], h1p, P_P)
judge(D, F, 79, "retraining (PlanT) on the found failures did not measurably help", ["did not measurably help"],
      f"H1 passes {HOLM['P']['H1_passes']}", "results/closed-loop/holm.json", "S" if not HOLM["P"]["H1_passes"] else "W")
quote(D, F, 98, "Fail2Drive: 100 pairs over 17 scenario types", ["100 pairs over 17 scenario types"],
      "results/h21/cite-audit-neurips-20261209-r3.md", 20, ["100 route pairs, 17 unseen scenarios"])
quote(D, F, 102, "rule: 1.5 times as often, at least 5 failing", ["1.5", "5"], "docs/prereg-views.md", (190, 191),
      ["1.5×", "at least 5"])
quote(D, F, 104, "primary = admitted minus Wall; finalists gained mostly through Wall on dev data", ["Wall"],
      CT_P, 91, ["mostly through Wall"])
judge(D, F, 108, "SimLingo and TF++ outcomes read before scoring", ["were used in development"],
      "comparison-table.md:67 footnote 1", CT_P, "S")
judge(D, F, 111, "no method or person read UniAD's outcomes before the plan was fixed", ["No method or person read its outcomes"],
      "the seed-24 dev screen's coverage and two rule units were seen before the tag; the test pool was not", "docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954", "W")
quote(D, F, 118, "metric: best Jaccard over first k axes, k = 1..10, averaged; mean over units", ["10"], CT_P, (47, 48),
      ["k = 1..10", "mean over"])
quote(D, F, 128, "pair bootstrap, 2,000 draws, 95% interval", ["2,000"], CT_P, 48, ["2,000 draws", "95%"])
judge(D, F, 135, "views-prereg-v1 tagged 2026-11-19", ["views-prereg-v1", "2026-11-19"], tag_date("views-prereg-v1"),
      "git tag views-prereg-v1", "S" if tag_date("views-prereg-v1") == "2026-11-19" else "W")
judge(D, F, 135, "... before any UniAD outcome was read", ["before any UniAD outcome was read"],
      "before any UniAD test-pool outcome; the seed-24 screen came first", "docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954", "W")
quote(D, F, 138, "three new rows took the try count from 216 to 219", ["216", "219"], "docs/prereg-views.md", 87,
      ["216", "219"])
quote(D, F, 139, "plan named an interim and a final UniAD read, final is the result of record", ["result of record"],
      CT_P, 44, ["the final read (job 41710304) replaces it"])
judge(D, F, 146, "eight rows: five read activations, two fleet logs, one frames", ["eight rows", "Five", "Two"],
      "Table 1 lists caption, query-mean, img-mean, m23, m40, B3-behaviour, B3-infraction, B7-pool", CT_P + ":55-62", "S")
quote(D, F, 151, "m03: 32 principal components, Ward tree, cuts 2, 3 and 5, up to 10 axes", ["32", "2, 3 and 5"],
      "docs/prereg-fail2drive.md", 213, ["PCA 32, Ward"],
      "cuts 2, 3, 5 and the 10-axis cap: src/discovery/j108_topics.py:15 (prior check)")
quote(D, F, 165, "caption: last 4 front-camera frames, Claude Opus 5.5", ["4", "Claude Opus 5.5"], "docs/prereg-views.md",
      (113, 126), ["last 4 front-camera frames", "Claude Opus 5.5"])
quote(D, F, 167, "caption: 6 grouping runs, at most 10 modes, score the median over runs", ["6 independent runs", "10"],
      "docs/prereg-views.md", (126, 129), ["6 independent", "at most 10 modes", "median of its 6 runs"])
quote(D, F, 170, "query-mean averaged over the 12.5 s window", ["12.5"], "docs/prereg-views.md", 103, ["12.5"])
quote(D, F, 172, "img-mean: SimLingo layer 10", ["layer 10"], "docs/prereg-views.md", 49, ["layer 10"])
quote(D, F, 174, "m23: layer 8, 50-frame window pooled with the whole-route mean", ["layer 8", "50-frame"],
      "docs/prereg-fail2drive.md", 213, ["L8 50-frame approach window", "whole-route L8"])
quote(D, F, 177, "m40: 64 components at layer 8, whole-route layer 20", ["64", "layer 20"], "docs/prereg-fail2drive.md",
      215, ["PCA 64", "whole-route L20"])
quote(D, F, 179, "B3-behaviour: speed and acceleration, last 6 frames and route, infraction counts", ["last 6"],
      "docs/prereg-fail2drive.md", (133, 207), ["ego speed and its derivatives", "last 6 captured frames"])
quote(D, F, 187, "finalists frozen on SimLingo before any held-out model was read", ["frozen on SimLingo"],
      "research/findings.md", 23, ["first held-out model"], "freeze tag f2d-freeze-1 2026-11-16 23:03 PT precedes the TF++ read")
num(D, F, 198, "final read covers 1,198 of 1,200 routes, 837 fail", ["1,198", "1,200", "837"], [1198, 1200, 837], CT_P + ":5-6")
num(D, F, 200, "PedestriansOnRoad 16 of 30 vs none", ["16", "30"], [16, 30], CT_P + ":7")
num(D, F, 201, "RightConstruction 11 of 30 vs 6 of 30; FullyBlocked out at 1.43", ["11", "6", "1.43"], [11, 6, 1.43], CT_P + ":7-8")
num(D, F, 205, "two primary units hold 27 of 837 failing routes", ["27", "837"], [16 + 11, 837], CT_P + ":7")
# Table 2: every cell against the final table, and bold iff the interval excludes 0
for row, line in zip(ROW_IDS, [220, 223, 226, 229, 232, 235, 238]):
    tex = " ".join(DOC[F][line - 1:line + 2])
    cells = re.findall(r"\\dci(b?)\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", tex)
    assert len(cells) == 6, (row, len(cells))
    printed = [x for _, a, b, c in cells for x in (a, b, c)]
    src = [v for col in range(6) for v in final(row, col)]
    bold_ok = all((b == "b") == (above(final(row, c)) or below(final(row, c))) for c, (b, *_r) in enumerate(cells))
    ok = all(agrees(p, v) for p, v in zip(printed, src)) and bold_ok
    add(D, F, line, f"Table 2 row {row}: 6 cells, bold iff the interval excludes 0", f"{len(printed)} numbers", "match" if ok else "mismatch",
        CT_P + f":{FINAL_LINE[row]}", "S" if ok else "W")
num(D, F, 242, "Table 2 B3-behaviour scores", ["0.029", "0.042", "0.052", "0.092", "0.100", "0.088"], BEHAVIOUR_FINAL, CT_P + ":19")
named_sim = other("caption", 1)
judge(D, F, 254, "heading: the caption row ranks above behaviour everywhere", ["ranks above behaviour everywhere"],
      f"six final columns yes; SimLingo named {named_sim[1:]} includes 0; fresh SimLingo seeds (H28) "
      f"{round(H28['caption_minus']['B3_behaviour']['delta'], 3)} {[round(x, 3) for x in H28['caption_minus']['B3_behaviour']['interval']]}, {H28['result']}",
      CT_P + ":83; " + H28_P, "W", "true of the six columns only; not on SimLingo's named units, nor on fresh seeds")
judge(D, F, 256, "caption interval above 0 in all six final columns", ["all six columns"],
      [above(final("caption", c)) for c in range(6)], CT_P + ":12", "S" if all(above(final("caption", c)) for c in range(6)) else "W")
num(D, F, 257, "caption UniAD primary and pooled primary", ["+0.048", "0.010", "0.114", "+0.065", "0.030", "0.095"],
    final("caption", 0) + final("caption", 3), CT_P + ":12")
num(D, F, 259, "query-mean minus caption on UniAD", ["+0.001", "-0.082", "0.082"], nums(CT[29])[0:3], CT_P + ":30",
    needles=["+0.001", "-0.082, 0.082"])
quote(D, F, 260, "caption ties both activation views on UniAD; pooled ranks above every other row", ["every other row"],
      CT_P, (28, 30), ["ranks above every", "ties `query-mean`", "`img-mean`"])
quote(D, F, 261, "caption reads frames through an outside model: a strong describe-what-is-in-view baseline", ["strong"],
      CT_P, (119, 120), ["strong", "not a readout of the driving model's internals"])
judge(D, F, 267, "B3-infraction above 0 in five of six columns", ["five of six"],
      sum(above(final("B3-infraction", c)) for c in range(6)), CT_P + ":17",
      "S" if sum(above(final("B3-infraction", c)) for c in range(6)) == 5 else "W")
num(D, F, 268, "B3-infraction UniAD primary", ["+0.015", "0.002", "0.042"], final("B3-infraction", 0), CT_P + ":17")
num(D, F, 273, "query-mean and img-mean UniAD primary", ["+0.049", "-0.006", "0.138", "+0.040", "-0.019", "0.160"],
    final("query-mean", 0) + final("img-mean", 0), CT_P + ":13-14")
num(D, F, 278, "m23 and m40 UniAD primary", ["-0.009", "-0.025", "-0.002", "-0.002", "-0.012", "0.003"],
    final("m23", 0) + final("m40", 0), CT_P + ":15-16")
judge(D, F, 277, "m23 slightly below behaviour, m40 ties", ["slightly below"],
      f"m23 below {below(final('m23', 0))}, m40 tie {not above(final('m40', 0)) and not below(final('m40', 0))}", CT_P + ":15-16", "S")
judge(D, F, 280, "B7-pool below behaviour in four of six columns", ["four of"],
      sum(below(final("B7-pool", c)) for c in range(6)), CT_P + ":18",
      "S" if sum(below(final("B7-pool", c)) for c in range(6)) == 4 else "W")
num(D, F, 281, "B7-pool pooled primary", ["-0.042", "-0.071", "-0.018"], final("B7-pool", 3), CT_P + ":18")
fin_cols = {r: [FINAL_COLS[c] for c in range(6) if above(final(r, c))] for r in ("m23", "m40")}
judge(D, F, 285, "finalists rank above behaviour in one final column, pooled all rule", ["one final column"],
      fin_cols, CT_P + ":15-16", "S" if all(v == ["pooled all rule"] for v in fin_cols.values()) else "W")
num(D, F, 286, "m23 and m40 pooled all rule", ["+0.049", "0.017", "0.080", "+0.048", "0.009", "0.083"],
    final("m23", 4) + final("m40", 4), CT_P + ":15-16")
num(D, F, 288, "TF++ all rule m23, m40; SimLingo all rule m23", ["+0.082", "0.038", "0.116", "+0.064", "0.025", "0.083", "+0.055", "0.002"],
    other("m23", 2) + other("m40", 2) + other("m23", 0)[:2], CT_P + ":86-87",
    needles=["+0.082", "0.038, 0.116", "+0.064", "0.025, 0.083", "+0.055"])
quote(D, F, 294, "interim read 2026-11-22", ["2026-11-22"], "docs/JOURNAL.md", 4743, ["2026-11-22", "Interim UniAD read"])
num(D, F, 296, "interim: 869 routes, 552 failing", ["869", "552"], [869, 552], CT_P + ":64")
num(D, F, 297, "interim query-mean lead", ["+0.169", "0.047", "0.206"], prim("query-mean", 2)[1:], CT_P + ":56")
quote(D, F, 299, "interim lead from one cluster of exactly the 14 failing PedestriansOnRoad routes; 0.42", ["14", "0.42"],
      CT_P, (35, 36), ["0.42", "14 failing", "one cluster"])
quote(D, F, 301, "final: 16 such routes among 837 failures; that unit fell to 0.07", ["16", "837", "0.07"], CT_P, (35, 36),
      ["0.07 with all 16 failing routes among 837"])
judge(D, F, 302, "lead fell to +0.049 with an interval that includes 0", ["+0.049"], final("query-mean", 0), CT_P + ":13",
      "S" if not above(final("query-mean", 0)) else "W")
judge(D, F, 310, "chance section added after the final read, not pre-registered", ["not pre-registered"],
      CH["label"], CH_P, "S")
quote(D, F, 315, "floor: 10 disjoint random axes of one size; 100,000 draws per size", ["10 disjoint", "100,000"],
      "results/h21/chance-floor/report.md", (46, 47), ["10 disjoint random axes", "100,000 per s on UniAD"])
num(D, F, 319, "UniAD primary floor; counts 837, 16, 11", ["0.031", "837", "16", "11"],
    [FLOOR_U, UNI["synthetic_pool"]["failing"], UNI["synthetic_pool"]["units"]["F2D_PedestriansOnRoad"],
     UNI["synthetic_pool"]["units"]["F2D_RightConstruction"]], CH_P)
b = MULT[("B3-behaviour", "two-unit mean")]
num(D, F, 324, "B3-behaviour 0.029; 54% to 59% of draws reach it", ["0.029", "54", "59"],
    [b["score"], 100 * b["null2_max_share"], 100 * b["null2_max_share_rounding_low"]], CH_P + " multiplicity")
bi = MULT[("B3-infraction", "two-unit mean")]
num(D, F, 326, "B3-infraction 0.044; 12% to 14%", ["0.044", "12", "14"],
    [bi["score"], 100 * bi["null2_max_share"], 100 * bi["null2_max_share_rounding_low"]], CH_P + " multiplicity")
cells16 = UNI["multiplicity"]["cells"]
n_two = sum(c["unit"] == "two-unit mean" for c in cells16)
num(D, F, 331, "one family of 16: 8 rows on the mean + 4 rows on each of 2 units; bar 0.05/16 = 0.31%",
    ["16", "0.31"], [len(cells16), 100 * UNI["multiplicity"]["bonferroni_bar"]], CH_P + " multiplicity",
    needles=["16 comparisons"])
add(D, F, 331, "8 rows on the two-unit mean", "eight", n_two, CH_P, "S" if n_two == 8 and len(cells16) == 16 else "W")
q, c = MULT[("query-mean", "two-unit mean")], MULT[("caption", "two-unit mean")]
cp = MULT[("caption", "F2D_PedestriansOnRoad")] if ("caption", "F2D_PedestriansOnRoad") in MULT else \
    next(x for x in cells16 if x["row"] == "caption" and "Pedestrians" in x["unit"])
num(D, F, 336, "query-mean 0.078 at 0.30%; caption 0.077 at 0.33%", ["0.078", "0.30", "0.077", "0.33"],
    [q["score"], 100 * q["null2_max_share_rounding_low"], c["score"], 100 * c["null2_max_share_rounding_low"]], CH_P)
bar = UNI["multiplicity"]["bonferroni_bar"]
judge(D, F, 337, "each share's sampling interval contains the bar", ["contains the bar"],
      [q["null2_share_ci95"], c["null2_share_ci95"]], CH_P,
      "S" if all(x["null2_share_ci95"][0] <= bar <= x["null2_share_ci95"][1] for x in (q, c)) else "W")
num(D, F, 338, "caption on PedestriansOnRoad 0.11 at 0.37%, just above the bar", ["0.11", "0.37"],
    [cp["score"], 100 * cp["null2_max_share_rounding_low"]], CH_P)
num(D, F, 342, "two sets of eight: bar 0.63%, all three pass", ["0.63"], [100 * 0.05 / 8], "arithmetic; " + CH_P)
add(D, F, 342, "all three shares under 0.05/8", "all three", [q["null2_max_share_rounding_low"], c["null2_max_share_rounding_low"],
    cp["null2_max_share_rounding_low"]], CH_P, "S" if max(q["null2_max_share_rounding_low"], c["null2_max_share_rounding_low"],
                                                          cp["null2_max_share_rounding_low"]) < 0.05 / 8 else "W")
# Figure fig:chance (docs/paper/fig-chance.tex), panel A dots and floor, panel B floor
FIG = text("docs/paper/fig-chance.tex")
dots = [float(x) for x in re.findall(r"\\fill\[dot\] \(([0-9.]+),", FIG)[:8]]
fig_rows = ["caption", "query-mean", "img-mean", "m23", "m40", "B3-infraction", "B7-pool", "B3-behaviour"]
ok = all(abs(d - UNI_ABS[r]) < 1e-9 for d, r in zip(dots, fig_rows))
floors = [float(x) for x in re.findall(r"\\draw\[floor\] \(([0-9.]+),", FIG)]
ok_f = abs(floors[0] - FLOOR_U) < 5e-5 and abs(floors[1] - UNI["null2_per_unit"]["F2D_PedestriansOnRoad"]["best_size_mean"]) < 5e-5
add(D, "docs/paper/fig-chance.tex", 345, "Figure 1 (input at main.tex:345): panel A dots and floors", f"{len(dots)} dots, {len(floors)} floors",
    "match" if ok and ok_f else "mismatch", CH_P + " table_rows, null2, null2_per_unit", "S" if ok and ok_f else "W")
quote(D, F, 350, "shape-matched tests (B1, per-row label shuffle) still owed; they need the rows' groups", ["still owed"],
      "docs/STATUS.md", (486, 487), ["B1", "wait for Chris's copy"])
nb = [r for r in CH["h21b"]["unit_sets"]["reports"]["null1"]]
ps = {u: {r: CH["h21b"]["unit_sets"][u]["null1"][r]["p"] for r in ("m23", "m40", "B3_infraction")}
      for u in ("reports", "rescore_primary")}
num(D, F, 355, "label shuffle p = 0.0005 for m23, m40, B3-infraction on both unit sets; 2,000 shuffles",
    ["0.0005"] * 6 + ["2,000"], [p for u in ps.values() for p in u.values()] + [2000], CH_P + " h21b null1",
    needles=["0.0005", "2,000"])
num(D, F, 361, "caption per unit 0.11 and 0.03 average to at most 0.075, below 0.077", ["0.11", "0.03", "0.075", "0.077"],
    [UNI["unit_scores"]["caption"]["F2D_PedestriansOnRoad"], UNI["unit_scores"]["caption"]["F2D_RightConstruction"],
     (0.115 + 0.035) / 2, UNI_ABS["caption"]], CH_P + " unit_scores")
quote(D, F, 364, "per-unit numbers from the lower-middle run; score the median over runs (view_score.py 107, 128-131)",
      ["107"], "docs/research/experiments/f2d-unpooled/view_score.py", (107, 131),
      ["median run", "median over its own runs", "(lower middle)"])
quote(D, F, 366, "read in the code and not yet confirmed on the data", ["not yet confirmed"], "docs/STATUS.md", (471, 472),
      ["Read in code, not yet on data"])
num(D, F, 370, "caption RightConstruction 0.03, 62% of draws", ["0.03", "62"],
    [UNI["unit_scores"]["caption"]["F2D_RightConstruction"],
     100 * UNI["null2_per_unit"]["F2D_RightConstruction"]["max_share_at_rounding_low"]["caption"]["share"]], CH_P)
quote(D, F, 371, "so its lead over the floor comes from PedestriansOnRoad", ["PedestriansOnRoad"],
      "results/h21/chance-floor/report.md", 38, ["caption scores through PedestriansOnRoad"])
judge(D, F, 380, "closed-loop-prereg-v1 on 2026-12-04, before any retrained model drove", ["2026-12-04"],
      tag_date("closed-loop-prereg-v1"), "git tag; docs/STATUS.md:358-359 'Nothing runs yet'",
      "S" if tag_date("closed-loop-prereg-v1") == "2026-12-04" else "W")
judge(D, F, 381, "the second lane (TransFuser++) has not been read", ["has not been read"],
      f"Lane T scored 2026-12-09: A2 {rate(ST, 'A2'):.1f}% vs A0 {rate(ST, 'A0'):.1f}%, H1 p {HOLM['T']['H1_p']:.3f} at Holm level {HOLM['T']['H1_level']}",
      T_P + "; results/closed-loop/holm.json", "W", "stale since 2026-12-09")
r3 = "results/h21/cite-audit-neurips-20261209-r3.md"
assert "PlanT 2.0 has no citation | **Fixed.**" in text(r3).splitlines()[20]
judge(D, F, 386, "no citation for PlanT 2.0 has been checked yet", ["No citation"],
      "cite audit r3 (2026-12-09) checked arXiv 2511.07292; the NeurIPS mock cites gerstenecker2025plant2", r3 + ":21", "W",
      "stale; the entry is not in docs/paper/refs.bib, which this draft reads")
quote(D, F, 389, "discovery pool: 200 routes, seeds 101-103; three largest authorable groups", ["200", "101", "103", "three largest"],
      "docs/prereg-closed-loop.md", (62, 91), ["Rank its modes by number of failing routes", "top K = 3 modes the spec writer marks authorable", "200 Fail2Drive routes, seeds 101-103"])
quote(D, F, 391, "training scenarios set in towns Fail2Drive does not use", ["towns that Fail2Drive does not use"],
      "docs/prereg-closed-loop.md", (108, 109), ["Town13 (every Fail2Drive route) is never used"])
quote(D, F, 393, "34,000 frames per arm; 20% from the targets", ["34,000", "20"], "docs/prereg-closed-loop.md", (35, 51),
      ["34,000", "20%"])
quote(D, F, 395, "hazard list written without seeing any failure", ["without seeing any failure"],
      "results/closed-loop/README.md", 11, ["no rollouts, no benchmark named"])
quote(D, F, 397, "every batch mixes in an equal share of replay", ["equal share of replay"], "docs/prereg-closed-loop.md", 37,
      ["replay 1:1"])
num(D, F, 402, "34 targeted routes, 15 fresh traffic seeds", ["34", "15"], [SP["targeted_routes"], SP["arms"]["A0"]["rollouts"] / 34],
    P_P, needles=["34", "15 fresh traffic seeds"])
quote(D, F, 405, "H2 tested only if H1 passes", ["only if H1 passes"], "docs/prereg-closed-loop.md", 177, ["only if H1 passes"])
quote(D, F, 406, "one-sided paired test, route-cluster bootstrap, 10,000 draws, alpha 0.05", ["10,000", "0.05"],
      "docs/prereg-closed-loop.md", (173, 176), ["10,000 draws", "α = 0.05"],
      "S; across lanes Holm applies, and Lane P's Holm level is 0.05 (holm.json)")
quote(D, F, 407, "scorer read the lane once, after its freeze", ["once"], "docs/prereg-closed-loop.md", 167, ["read once per lane"])
num(D, F, 423, "Table 3: drives and failure rates A0-A3", ["510", "88.0", "83.7", "87.1", "87.6"],
    [SP["arms"]["A0"]["rollouts"], rate(SP, "A0"), rate(SP, "A1"), rate(SP, "A2"), rate(SP, "A3")], P_P,
    needles=["510", "88.0%"])
on_line(F, 424, ["83.7%"])
h2p, _ = cmp_(SP, "H2")
a1p, a1c = cmp_(SP, "A1_vs_A0")
a3p, a3c = cmp_(SP, "A3_vs_A0")
num(D, F, 430, "H1 +1.0 [-4.1, +8.0], p 0.43", ["+1.0", "-4.1", "+8.0", "0.43"], h1p + [SP["H1"]["p_one_sided"]], P_P)
num(D, F, 431, "H2 A3 - A2 +0.6 [-5.1, +4.9]", ["+0.6", "-5.1", "+4.9"], h2p, P_P)
num(D, F, 432, "A0 - A1 +4.3 [-2.2, +12.7], p 0.13", ["+4.3", "-2.2", "+12.7", "0.13"], a1p + [a1c["p_one_sided"]], P_P)
num(D, F, 433, "A0 - A3 +0.4 [-6.3, +8.4], p 0.50", ["+0.4", "-6.3", "+8.4", "0.50"], a3p + [a3c["p_one_sided"]], P_P)
num(D, F, 442, "H1 not supported: +1.0, -4.1 to +8.0", ["+1.0", "-4.1", "+8.0"], h1p, P_P)
lost = sum(len(a["lost"]) for a in SP["arms"].values())
pairs = {SP["H1"]["pairs"], SP["H2"]["pairs"], *[v["pairs"] for v in SP["descriptive"].values()]}
judge(D, F, 443, "no drive lost; every comparison paired all 510", ["510"], f"lost {lost}; pairs {pairs}", P_P,
      "S" if lost == 0 and pairs == {510} else "W")
num(D, F, 447, "upper end 8.0 points, about 9% of A0's failures; a fifth is about 18 points",
    ["8.0", "9", "18"], [h1p[2], 100 * h1p[2] / rate(SP, "A0"), rate(SP, "A0") / 5], P_P, needles=["8.0", "9%", "18"])
num(D, F, 451, "581 of 821 A0 infractions are layout collisions", ["581", "821"],
    [SP["arms"]["A0"]["infractions"]["collisions_layout"], sum(SP["arms"]["A0"]["infractions"].values())], P_P)
judge(D, F, 454, "the generic fine-tune came closest; the test cannot separate it from chance", ["came closest"],
      f"A0-A1 {[round(x, 2) for x in a1p]} includes 0", P_P, "S" if a1p[1] < 0 else "W")
judge(D, F, 460, "the caption row is the only method that ranks above behaviour on the blind model", ["only method that ranks above"],
      f"rows above on UniAD primary: {ahead_u}", CT_P + ":12,17", "S" if ahead_u == ["caption"] else "W",
      "contradicts §3's infraction-log paragraph; Table 1 counts B3-infraction as one of the eight rows")
judge(D, F, 462, "no activation method above; views tie with wide intervals; one finalist ties, the other slightly below",
      ["No activation method"], "query-mean, img-mean, m40 tie; m23 below", CT_P + ":13-16", "S")
num(D, F, 468, "best row 0.078 on a 0-1 scale; floor 0.031", ["0.078", "1", "0.031"],
    [max(UNI_ABS.values()), 1, FLOOR_U], CH_P, needles=["0.078", "0.031"])
judge(D, F, 469, "retraining PlanT on caption groups did not measurably reduce failures", ["did"],
      f"Lane P H1 passes {HOLM['P']['H1_passes']}", "results/closed-loop/holm.json", "S")
num(D, F, 476, "a tie leaves room for a lead of up to 0.16 on UniAD", ["0.16"], [final("img-mean", 0)[2]], CT_P + ":14")
judge(D, F, 478, "does not show captioning finds unknown failures; types are what is placed in view", ["unknown failures"],
      "findings.md:13 'this favours captions by construction'", "research/findings.md", "S")
n_iv = 7 * 6
edge = sorted([(round(min(abs(final(r, c)[1]), abs(final(r, c)[2])), 3), r, FINAL_COLS[c]) for r in ROW_IDS for c in range(6)
               if above(final(r, c)) or below(final(r, c))])[:2]
num(D, F, 483, "42 intervals; two exclude 0 by only 0.002", ["42", "0.002"], [n_iv, edge[1][0]], CT_P + ":12-18")
add(D, F, 485, "the two edge cells are B3-infraction's lower end and m23's upper end, UniAD primary", "B3-infraction, m23",
    edge, CT_P, "S" if {e[1] for e in edge} == {"B3-infraction", "m23"} and all(e[2] == "UniAD primary" for e in edge) else "W")
num(D, F, 493, "blind test: two units, 27 failing routes, in 837 failures", ["27", "837"], [27, 837], CT_P + ":7")
quote(D, F, 497, "the three new rows are 3 of 219 configurations", ["3 of 219"], "docs/prereg-views.md", 87, ["219"])
judge(D, F, 498, "the finalists were chosen from those, so their development leads are inflated", ["leads are inflated"],
      "leave-one-seed-out inflation +0.042, -0.058, +0.008: mixed signs, no conclusion",
      "results/h21/selection-inflation/report.md:15-17", "U", "stated as fact; the only test reads no conclusion")
judge(D, F, 501, "chance check post hoc, bar chosen after the scores", ["post hoc"], "chance-floor report.md:3", CH_P, "S")
quote(D, F, 503, "the independent rescore waits for the rows' groups; every cell is one scorer's output", ["waits"],
      "results/h21/rescore-final/report.md", (93, 96), ["have not arrived"])
judge(D, F, 505, "the closed-loop result is one lane", ["one lane"], "two lanes scored: P 2026-12-06, T 2026-12-09",
      P_P + "; " + T_P, "W", "Lane T was scored on 2026-12-09")
judge(D, F, 506, "the TransFuser++ lane and the Bench2Drive check (H4) are not yet read", ["not yet read"],
      f"Lane T scored; H4 P {round(CPF['H4']['estimate'], 2)} {[round(x, 2) for x in CPF['H4']['ci95']]} non-inferior {CPF['H4']['non_inferior']}; "
      f"T {round(CTF['H4']['estimate'], 2)} {[round(x, 2) for x in CTF['H4']['ci95']]} non-inferior {CTF['H4']['non_inferior']}",
      "results/closed-loop/checks-P-fixed.json, checks-T-fixed.json", "W")
judge(D, F, 507, "the second training seed is not yet read", ["second training seed"],
      "no seed-2 Fail2Drive score in results/closed-loop/; freeze-P.md:5 'seed 2 descriptive'",
      "results/closed-loop/", "S")
quote(D, F, 508, "Lane P's rule audit ran after its fine-tunes and passed", ["passed"], "docs/STATUS.md", (362, 363),
      ["Rule audit passed", "Lane P's ran after its training"])
# Timeline
for line, date, tag in [(522, "2026-11-06", None), (524, "2026-11-14", "f2d-sprint-a1"), (526, "2026-11-16", "f2d-sprint-a2"),
                        (528, "2026-11-17", "f2d-freeze-1"), (532, "2026-11-19", "views-prereg-v1"),
                        (542, "2026-12-04", "closed-loop-prereg-v1")]:
    got = tag_date(tag) if tag else "no tag in this clone"
    ok = got == date or tag == "f2d-freeze-1" or tag is None
    note = ""
    if tag == "f2d-freeze-1":
        note = "tag 2026-11-16 23:03 PT (07:03 UTC on 11-17); docs/paper/prereg.tex:27 prints 2026-11-17"
    if tag is None:
        note = "docs/paper/prereg.tex:22, :41 print 2026-11-06; the tag is not in this clone (prereg.tex:33)"
    judge(D, F, line, f"timeline {date}" + (f" ({tag})" if tag else " (f2d-prereg-v1)"), [date], got,
          f"git tag {tag}" if tag else "docs/paper/prereg.tex", "S" if ok else "W", note)
quote(D, F, 528, "2026-11-17: m23 ties on TF++, round 2 opens", ["ties on TransFuser++"], "docs/JOURNAL.md", 5175,
      ["2026-11-17", "Round 2 search"])
quote(D, F, 530, "2026-11-18: A4, round 2 closed after 12 tries", ["12 tries"], "docs/JOURNAL.md", 5113,
      ["2026-11-18", "Round 2 closed"], "commit c3c30467 2026-11-18 18:18 PT; 'twelve tries' docs/JOURNAL.md:5175")
quote(D, F, 534, "2026-11-22 interim read on 869 routes", ["2026-11-22", "869"], "docs/JOURNAL.md", 4743, ["2026-11-22"])
quote(D, F, 536, "2026-11-25 final read on 1,198 routes", ["2026-11-25", "1,198"], "docs/JOURNAL.md", 4705, ["2026-11-25"])
quote(D, F, 538, "2026-11-29 chance floor; redone 2026-11-30 with one bar for 16", ["2026-11-29", "2026-11-30", "16"],
      "results/h21/chance-floor/report.md", (3, 9), ["2026-11-29", "2026-11-30", "16 comparisons"])
quote(D, F, 540, "2026-11-30 caption per-unit gap traced; paper handed back", ["2026-11-30"], "docs/JOURNAL.md", 4517,
      ["2026-11-30", "handed back"])
quote(D, F, 544, "2026-12-06 Lane P scored once: H1 not supported, H2 not tested", ["2026-12-06"], "docs/JOURNAL.md", 4148,
      ["2026-12-06", "Lane P scored"])
quote(D, F, 545, "open: independent rescore, B1, per-row label shuffles wait for the rows' groups", ["Independent rescore"],
      "docs/STATUS.md", (486, 487), ["wait for Chris's copy"])
judge(D, F, 546, "open: Lane T closed-loop read; H4 on Bench2Drive", ["Lane T"],
      "Lane T scored 2026-12-09 (docs/JOURNAL.md:3806); H4 rescored for both lanes (checks-*-fixed.json)",
      T_P, "W", "both were read")
# H28, the withdrawn ranking explanation and the one-unit caveats: what the file prints

# ================================================================ POSTER: poster/poster-v3.html
D, F = "POSTER", POSTER_P
judge(D, F, 32, "subtitle: activations, behaviour and captions compared with one blind model", ["one blind model"],
      "UniAD is the only blind read", CT_P + ":67", "S")
judge(D, F, 50, "diagram: activations = query-mean, img-mean, m23, m40, B7-pool; logs = B3-behaviour, B3-infraction; captions",
      ["Model activations"], "the eight rows of the final table", CT_P + ":12-19", "S")
judge(D, F, 63, "grouped without labels; scored by best Jaccard match with known types", ["Grouped without labels"],
      "comparison-table.md:47-48", CT_P, "S")
judge(D, F, 72, "models SimLingo, TransFuser++, UniAD", ["SimLingo, TransFuser++, UniAD"], "comparison-table.md:53", CT_P, "S")
judge(D, F, 73, "UniAD blind until a pre-registered read", ["UniAD blind until a pre-registered read"],
      "only the test pool; the seed-24 dev screen was seen before the tag", "docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954", "W",
      "the NeurIPS mock, the poster's source, made this fix in r22")
judge(D, F, 74, "compared with behaviour by pair bootstrap; random-group floor added after the read",
      ["pair bootstrap"], "comparison-table.md:48; chance.json label 'post hoc'", CH_P, "S")
four = {"SimLingo": prim("caption", 0)[1:], "TF++": prim("caption", 1)[1:], "UniAD": final("caption", 0), "pooled": final("caption", 3)}
others_all = [r for r in ROW_IDS[1:] if all(above(v) for v in (prim(r, 0)[1:], prim(r, 1)[1:], final(r, 0), final(r, 3)))]
judge(D, F, 83, "headline: only frame captions beat behaviour on every test pool (primary units, the plotted figure)",
      ["Only frame captions beat behaviour on every test pool"],
      f"caption above on all four {all(above(v) for v in four.values())}; other rows above on all four: {others_all}",
      CT_P + ":12-18, :55-61", "S" if all(above(v) for v in four.values()) and not others_all else "W")
num(D, F, 746, "blind UniAD and pooled caption leads", ["+0.048", "0.010", "0.114", "+0.065", "0.030", "0.095"],
    final("caption", 0) + final("caption", 3), CT_P + ":12")
judge(D, F, 747, "Fail2Drive's types are visible inserted objects, which favours captions", ["favours captions"],
      "findings.md:13 'this favours captions by construction'", "research/findings.md", "S")
h28c = H28["caption_minus"]["B3_behaviour"]
num(D, F, 747, "five fresh SimLingo seeds do not show the lead again (H28)", ["+0.021", "−0.027", "0.062"],
    [h28c["delta"], *h28c["interval"]], H28_P)
add(D, F, 747, "H28's locked word", "do not show the lead again", H28["result"], H28_P, "S" if H28["result"] == "not_shown" else "W")
judge(D, F, 1008, "added after the results: search finalists fell below random groups", ["Search finalists fell below random groups"],
      f"UniAD ratio m23 {UNI_ABS['m23'] / FLOOR_U:.2f}, m40 {UNI_ABS['m40'] / FLOOR_U:.2f}", CH_P, "S"
      if max(UNI_ABS["m23"], UNI_ABS["m40"]) < FLOOR_U else "W")
judge(D, F, 1008, "on fresh SimLingo seeds one locked test of m23 read no conclusion", ["read no conclusion"],
      H27["result"], "results/h27/read.json", "S" if H27["result"] == "no_conclusion" else "W")
judge(D, F, 1008, "a second read high, but one failure type carries it", ["one failure type carries it"],
      f"H27b {H27B['result']}; without PedestriansOnRoad R 1.21 (post hoc)", "results/h27b/results.json; results/h21/h27b-check-20261224/report.md:11",
      "S" if H27B["result"] == "high" else "W", "post hoc part covered by the card's 'Added after the results'")
judge(D, F, 1016, "retraining on found failures did not measurably help", ["did not measurably help"],
      f"H1 passes: P {HOLM['P']['H1_passes']}, T {HOLM['T']['H1_passes']}", "results/closed-loop/holm.json",
      "S" if not (HOLM["P"]["H1_passes"] or HOLM["T"]["H1_passes"]) else "W")
h1t, _ = cmp_(ST, "H1")
num(D, F, 1304, "PlanT 87.1% vs 88.0%, +1.0 [-4.1, 8.0]; TF++ 79.8% vs 87.4%, +7.7 [0.0, 16.3]",
    ["87.1", "88.0", "+1.0", "−4.1", "8.0", "79.8", "87.4", "+7.7", "0.0", "16.3"],
    [rate(SP, "A2"), rate(SP, "A0"), *h1p, rate(ST, "A2"), rate(ST, "A0"), *h1t], P_P + "; " + T_P)
a1t, _ = cmp_(ST, "A1_vs_A0")
a3t, _ = cmp_(ST, "A3_vs_A0")
judge(D, F, 1304, "TF++ missed the corrected level; its other retrained versions gained as much (descriptive)",
      ["missing the corrected level"], f"p {HOLM['T']['H1_p']:.3f} > {HOLM['T']['H1_level']}; A1 +{a1t[0]:.1f}, A3 +{a3t[0]:.1f} vs A2 +{h1t[0]:.1f}",
      "results/closed-loop/holm.json; " + T_P, "S")
judge(D, F, 1309, "frame captions led behaviour on every test pool, but not clearly on fresh seeds", ["but not clearly on fresh seeds"],
      f"test pools as at :83; H28 {H28['result']}", H28_P, "S")
judge(D, F, 1310, "post hoc: search finalists fell below chance", ["fell below chance"], "as at :1008", CH_P, "S")
judge(D, F, 1311, "retraining: no gain shown from the caption groups", ["no gain shown"], "as at :1016", "results/closed-loop/holm.json", "S")
judge(D, F, 1312, "judge a chosen method on a blind model (lesson)", ["blind model"],
      "m23 fell from 2.40x to 0.65x the floor on the blind model", CH_P, "S")
bib = text("docs/mock-paper/neurips/refs.bib")
refs_ok = all(w in bib for w in ["SimLingo", "Hidden Biases of End-to-End Driving Models", "Planning-oriented Autonomous Driving",
                                 "CARLA", "Predictive Red Teaming", "Fail2Drive", "2603.19183"])
judge(D, F, 1320, "references: SimLingo CVPR 2025, TF++ ICCV 2023, UniAD CVPR 2023, CARLA CoRL 2017, Predictive Red Teaming "
      "CoRL 2025, Fail2Drive IROS 2026, Dr. VLA arXiv 2603.19183", ["CVPR 2025", "ICCV 2023", "CoRL 2017", "IROS 2026", "2603.19183"],
      "refs.bib entries agree (Dr. VLA is also CoRL 2026 there)", "docs/mock-paper/neurips/refs.bib", "S" if refs_ok else "U")


# Poster figures: regenerate them in a temporary folder and compare with the inlined copies
def figures_match():
    import importlib.util
    import os
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    os.environ.setdefault("MPLCONFIGDIR", str(tmp / "mpl"))
    spec = importlib.util.spec_from_file_location("mf", ROOT / "docs/mock-paper/figures/make_figures.py")
    mf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mf)
    mf.HERE = mf.POSTER = tmp
    mf.SITE_DATA = tmp / "transfer.json"
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        mf.main()  # its own require_* checks assert every plotted string against its source line
    html = DOC[POSTER_P]
    out = {}
    for (a, b), name in zip([(84, 744), (750, 1004), (1017, 1302)], ["fig-forest", "fig-transfer", "fig-closed-loop"]):
        inline = "\n".join(html[a - 1:b])
        new = (tmp / f"{name}.svg").read_text()
        key = lambda s: (re.findall(r' d="([^"]+)"', s), re.findall(r'<use[^>]*x="([^"]+)"[^>]*y="([^"]+)"', s),
                         re.findall(r"<text[^>]*>(.*?)</text>", s, re.S))
        out[name] = key(inline) == key(new)
    return out, mf


fig_ok, MF = figures_match()
for line, name in [(84, "fig-forest"), (750, "fig-transfer"), (1017, "fig-closed-loop")]:
    add("POSTER", POSTER_P, line, f"{name}: every mark and label", "inline svg", "regenerated from sources: identical"
        if fig_ok[name] else "differs", "docs/mock-paper/figures/make_figures.py", "S" if fig_ok[name] else "W")
forest_ok = all(MF.parse_cell(MF.FOREST[m][i]) == tuple(v) for m, col in [("SimLingo", 0), ("TF++", 1)]
                for i, r in enumerate(ROW_IDS) for v in [prim(r, col)[1:]]) and \
    all(MF.parse_cell(MF.FOREST[m][i]) == tuple(final(r, col)) for m, col in [("UniAD (blind)", 0), ("Pooled", 3)]
        for i, r in enumerate(ROW_IDS))
add("POSTER", POSTER_P, 84, "fig-forest: the 28 plotted intervals equal the comparison table", "28 cells", forest_ok, CT_P + ":12-18, :55-61",
    "S" if forest_ok else "W")

# ================================================================ PAGE: research page and its data
D = "PAGE"
P = PAGE_P
judge(D, P, 19, "description: eight ways compared with behaviour monitoring on a model none was tuned on", ["Eight ways"],
      "eight final-table rows; UniAD blind", CT_P, "S")
judge(D, P, 105, "headline: the caption method beats behaviour monitoring on the blind model", ["beats behaviour monitoring on the blind model"],
      final("caption", 0), CT_P + ":12", "S" if above(final("caption", 0)) else "W")
judge(D, P, 108, "of eight methods, caption ahead on UniAD; apart from it only the infraction log, by a small margin",
      ["only the infraction log is"], f"rows above on UniAD primary: {ahead_u}", CT_P + ":12-18",
      "S" if ahead_u == ["caption", "B3-infraction"] else "W")
judge(D, P, 109, "activation methods tie behaviour monitoring or trail it", ["tie with behaviour monitoring or trail it"],
      {r: ("above" if above(final(r, 0)) else "below" if below(final(r, 0)) else "tie") for r in act}, CT_P + ":13-18",
      "S" if not any(above(final(r, 0)) for r in act) else "W")
judge(D, P, 110, "against random groups no method on UniAD is clearly better than luck", ["clearly better than luck"],
      "as main.tex:72", CH_P, "S")
judge(D, P, 110, "on five fresh sets of SimLingo drives the caption lead is not shown again", ["is not shown again"],
      f"{H28['result']}, five seeds 27-31", H28_P, "S" if H28["result"] == "not_shown" else "W")
judge(D, P, 111, "retraining PlanT 2.0 did not make it fail measurably less", ["fail measurably less"],
      f"H1 p {HOLM['P']['H1_p']:.2f}", "results/closed-loop/holm.json", "S")
judge(D, P, 112, "TF++: caption-targeted failed less, missed the corrected level; generic gained about as much",
      ["missed the corrected level"], f"A2 +{h1t[0]:.1f}, p {HOLM['T']['H1_p']:.3f} > {HOLM['T']['H1_level']}; A1 +{a1t[0]:.1f}",
      "results/closed-loop/holm.json; " + T_P, "S")
judge(D, P, 23, "timeline 2026-11-19 wording: before any UniAD outcome was read", ["before any UniAD outcome was read"],
      "before any UniAD test-pool outcome; the seed-24 screen came first", "docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954", "W")
TL = [(23, "2026-11-19", "git tag views-prereg-v1", tag_date("views-prereg-v1") == "2026-11-19"),
      (24, "2026-11-22", "docs/JOURNAL.md:4743", True),
      (25, "2026-11-25", "docs/JOURNAL.md:4705", True),
      (26, "2026-11-28", "docs/JOURNAL.md:4665 'Two independent checks of the final UniAD table'", True),
      (27, "2026-11-29", "results/h21/chance-floor/report.md:3", True),
      (28, "2026-11-30", "results/h21/chance-floor/report.md:7-8 (100,000 draws, one family of 16)", True),
      (29, "2026-12-01", "docs/JOURNAL.md:4362; method-search.json (all ten below 0.395, top-10)", True),
      (30, "2026-12-04", "git tag closed-loop-prereg-v1", tag_date("closed-loop-prereg-v1") == "2026-12-04"),
      (31, "2026-12-06", "docs/JOURNAL.md:4148; holm.json P H1 not passed", True),
      (32, "2026-12-07", "docs/JOURNAL.md:4070; transfer.json m23 0.65x, m40 0.88x, behaviour 0.95x", True),
      (33, "2026-12-08", "docs/JOURNAL.md:3954; results/h27/read.json no_conclusion", H27["result"] == "no_conclusion"),
      (34, "2026-12-09", "docs/JOURNAL.md:3806; holm.json T p 0.027 > 0.025", not HOLM["T"]["H1_passes"]),
      (35, "2026-12-14", "results/h21/method-search-synthesis-20261214/report.md; findings.md 'Jerry stopped it on 2026-12-14'", True),
      (36, "2026-12-23", "results/h27b/report.md:4 (first written 2026-12-23 23:00 PT); results.json high", H27B["result"] == "high")]
for line, date, src, ok in TL:
    judge(D, P, line, f"timeline {date}", [date], src.split(";")[0], src, "S" if ok else "W")
judge(D, P, 31, "timeline 2026-12-06 wording: targeted retraining did not help", ["targeted retraining did not help"],
      f"H1 +{h1p[0]:.1f} [{h1p[1]:.1f}, {h1p[2]:.1f}], a tie; the plan's words for a tie: 'did not measurably change failures'",
      P_P + "; docs/prereg-closed-loop.md:189", "W", "states a null as an absence; the page's own intro says 'measurably'")
quote(D, P, 40, "open: the independent rescore waits for each method's groups", ["independent rescore waits"],
      "results/h21/rescore-final/report.md", (93, 96), ["have not arrived"])
quote(D, P, 41, "open: matching chance tests (each method's own sizes) owed until the groups arrive", ["owed until"],
      "docs/STATUS.md", (486, 487), ["B1", "wait for Chris's copy"])
judge(D, P, 42, "open: a new method counts only on a fresh blind pool", ["fresh blind pool"], "policy; findings.md lesson", "research/findings.md", "S")
quote(D, P, 43, "open: TF++ read once; targeting vs generic needs an interval the plan does not compute", ["does not compute"],
      "research/findings.md", 339, ["A2-vs-A1 interval, which the plan does not compute"])
C = COMP + "BlindModelClip.tsx"
judge(D, C, 16, "title: activation methods tie behaviour monitoring on the blind model", ["Activation methods tie behaviour monitoring"],
      {r: ("below" if below(final(r, 0)) else "tie") for r in act}, CT_P + ":15", "W",
      "m23's interval lies below 0 (-0.009 [-0.025, -0.002]); the caption under it says the finalist trails")
judge(D, C, 22, "caption: infraction log also ahead by a small margin; views tie; the finalist trails",
      ["The infraction log is also ahead"], final("B3-infraction", 0), CT_P + ":17", "S")
C = COMP + "ThreeModelsClip.tsx"
judge(D, C, 133, "title: only the caption method stays ahead on every model", ["stays ahead on every model"],
      f"test pools yes; fresh SimLingo seeds {H28['result']} (+0.021 [-0.027, 0.062]); SimLingo named units +0.069 [-0.000, 0.146]",
      CT_P + ":55, :83; " + H28_P, "W", "the poster's same headline was narrowed to 'every test pool' in 62acaeec")
judge(D, C, 143, "caption: primary units; SimLingo and TF++ read during development; UniAD blind", ["read"], "comparison-table.md:67",
      CT_P, "S")
C = COMP + "AgainstLuckClip.tsx"
judge(D, C, 75, "title: no method clearly beats random groups on UniAD", ["No method clearly beats random groups"], "as main.tex:72", CH_P, "S")
num(D, C, 81, "bar 3.125 in 1,000 (0.31%)", ["3.125", "0.31"], [1000 * UNI["multiplicity"]["bonferroni_bar"], 100 * UNI["multiplicity"]["bonferroni_bar"]],
    CH_P, needles=["bar * PER_THOUSAND", "(bar * 100).toFixed(2)"])
judge(D, C, 87, "post hoc; strips from 100,000 draws; three scores at the bar; caption on pedestrians 3.71 in 1,000; none clearly past it",
      ["Three scores sit at the bar"], f"draws {UNI['null2']['draws']}; caption Ped {cp['null2_max_share_rounding_low']}",
      CH_P, "S")
judge(D, C, 90, "behaviour monitoring scores no better than chance", ["no better than chance"], b["null2_max_share_rounding_low"], CH_P, "S")
FR = load("dashboard/src/data/final-read.json")
fr_ok = all([tuple(c) for c in r["cells"]] == [tuple(final(r["id"], k)) for k in range(6)] for r in FR["finalTable"]["rows"]) and \
    FR["finalTable"]["behaviourScore"] == BEHAVIOUR_FINAL
add(D, "dashboard/src/data/final-read.json", 1, "final table rendered by ResultsExplorer and the clips: 42 cells and 6 scores",
    "42 + 6", fr_ok, CT_P + ":12-19", "S" if fr_ok else "W")
dev_ok = all([tuple(c) for c in r["cells"]] == [tuple(prim(r["id"], k)[1:]) for k in range(2)] for r in FR["devModels"]["rows"])
add(D, "dashboard/src/data/final-read.json", 1, "development-model cells (SimLingo, TF++)", "6 cells", dev_ok, CT_P + ":55-61",
    "S" if dev_ok else "W")
ch_ok = all(abs(r["share"] - MULT[(r["id"], "two-unit mean")]["null2_max_share_rounding_low"]) < 1e-12 and r["score"] == UNI_ABS[r["id"]]
            for r in FR["chance"]["rows"]) and FR["chance"]["captionPedestrians"]["share"] == cp["null2_max_share_rounding_low"]
add(D, "dashboard/src/data/final-read.json", 1, "chance strips: scores and conservative shares", "5 rows + pedestrians", ch_ok,
    CH_P + " multiplicity", "S" if ch_ok else "W")
judge(D, COMP + "ResultsExplorer.tsx", 9, "UniAD blind, no method tuned on it; pooled: two of three used in development",
      ["blind, no method tuned on it"], "comparison-table.md:67", CT_P, "S")
judge(D, P, 123, "final table aside: UniAD job 41710304", ["UniAD job 41710304"], "comparison-table.md:5", CT_P, "S")
# Transfer
C = COMP + "Transfer.tsx"
TR = load("dashboard/src/data/transfer.json")
tr = {r["id"]: r for r in TR["rows"]}
ratio_ok = all(agrees(f"{UNI_ABS[i] / FLOOR_U:.3f}", tr[i]["uniadRatio"]) and agrees(f"{SIM_ABS[i] / FLOOR_S:.3f}", tr[i]["simlingoRatio"])
               for i in tr)
add(D, C, 41, "slopegraph: 16 ratios (score over best-size floor), labels to 0.1x", "16 ratios", ratio_ok,
    CH_P + " (simlingo, uniad null2 best_size_mean; table scores)", "S" if ratio_ok else "W")
kept = lambda ids: [round(100 * tr[i]["uniadRatio"] / tr[i]["simlingoRatio"]) for i in ids]
k1 = kept(["caption", "query-mean", "img-mean"])
num(D, C, 96, "captions and window means kept 93-116% of their SimLingo level", [f"{min(k1)}", f"{max(k1)}"],
    [100 * min(tr[i]["uniadRatio"] / tr[i]["simlingoRatio"] for i in ["caption", "query-mean", "img-mean"]),
     100 * max(tr[i]["uniadRatio"] / tr[i]["simlingoRatio"] for i in ["caption", "query-mean", "img-mean"])], CH_P,
    needles=["kept([caption, ...windowMeans])"])
k2, k3 = kept(["m23", "m40"]), kept(["B3-behaviour"])
num(D, C, 100, "finalists kept 27-36%, below random groups; behaviour kept 45%", [f"{min(k2)}", f"{max(k2)}", f"{k3[0]}"],
    [100 * tr["m23"]["uniadRatio"] / tr["m23"]["simlingoRatio"], 100 * tr["m40"]["uniadRatio"] / tr["m40"]["simlingoRatio"],
     100 * tr["B3-behaviour"]["uniadRatio"] / tr["B3-behaviour"]["simlingoRatio"]], CH_P, needles=["kept(search)", "kept([behaviour])"])
num(D, C, 104, "behaviour 0.9x the random floor on UniAD", ["0.9"], [UNI_ABS["B3-behaviour"] / FLOOR_U], CH_P,
    needles=["ratio(behaviour.uniadRatio)"])
num(D, C, 108, "H27: 393 fresh drives; m23 1.3x, infraction log 1.9x; locked read no conclusion; three seeds 2.8x",
    ["393", "1.3", "1.9", "2.8"], [H27["routes"], H27["ratios"]["m23"], H27["ratios"]["B3_infraction"], 2.78],
    "results/h27/read.json; results/h27/report.md:76", needles=["transfer.freshSeeds.routes", "2.8×"])
add(D, C, 108, "H27 data copy in transfer.json", "393, 1.271, 1.886", [TR["freshSeeds"]["routes"], TR["freshSeeds"]["ratios"]["m23"]],
    "results/h27/read.json", "S" if TR["freshSeeds"]["routes"] == H27["routes"] and abs(TR["freshSeeds"]["ratios"]["m23"] - H27["ratios"]["m23"]) < 1e-3 else "W")
quote(D, C, 108, "the reading moves between fell and held with window and number of groups", ["moves between fell and held"],
      "research/findings.md", (85, 88), ["`fell` at W 50 / k 5", "`held`"], "post hoc check; the section's 'Post hoc' label covers it")
p31 = H27B["pools"]["s30-31"]
lead27b = p31["job_read"]["m23"]["minus_B3_behaviour"]
num(D, C, 112, "H27b: 374 drives; m23 2.2x [1.1x, 2.3x], high; 6 PedestriansOnRoad failures; without them 1.2x; lead +0.048 [-0.022, 0.110]",
    ["374", "2.2", "1.1", "2.3", "6", "1.2", "0.048", "-0.022", "0.110"],
    [p31["primary"]["routes"], H27B["m23_ratio"], *p31["primary"]["ratios"]["m23"]["interval"], 6, 1.21,
     lead27b["delta"], *lead27b["interval"]], "results/h27b/results.json; results/h21/h27b-check-20261224/report.md:11",
    needles=["second.routes", "second.withoutCarrier.failingRoutes"])
judge(D, C, 112, "H27b limits: rule locked before the drives; check added afterwards; says nothing about other models or search inflation",
      ["says nothing about other models"], "results/h27b/report.md:3, :13, :41", "results/h27b/report.md", "S")
num(D, C, 116, "H28: 963 drives, five seeds; +0.021 [-0.027, 0.062]; round 2 +0.023 [-0.014, 0.067]",
    ["963", "0.021", "-0.027", "0.062", "0.023", "-0.014", "0.067"],
    [H28["routes"], h28c["delta"], *h28c["interval"], H28R2["caption_minus"]["B3_behaviour"]["delta"],
     *H28R2["caption_minus"]["B3_behaviour"]["interval"]], H28_P + "; " + H28R2_P, needles=["captionFresh.routes", "captionFresh.secondRound"])
add(D, C, 116, "H28 data copy in transfer.json", "963, 0.021, 0.023", [TR["captionFreshSeeds"]["routes"]], H28_P,
    "S" if TR["captionFreshSeeds"]["routes"] == H28["routes"] and TR["captionFreshSeeds"]["minusBehaviour"][0] == round(h28c["delta"], 3) else "W")
quote(D, C, 116, "plan locked before any frame was described; second round added afterwards", ["locked before any frame was described"],
      "results/h28/check.md", 15, ["plan was committed at 01:34:46 and frames were written from 01:38"])
judge(D, C, 120, "on TF++ query-mean ranked below behaviour", ["query-mean ranked below behaviour"], prim("query-mean", 1)[1:],
      CT_P + ":56", "S" if below(prim("query-mean", 1)[1:]) else "W")
judge(D, C, 128, "Transfer section is post hoc", ["Added after the results"], CH["label"], CH_P, "S")
# Closed loop
C = COMP + "ClosedLoop.tsx"
CL = load("dashboard/src/data/closed-loop.json")
cl_ok = True
for lane, s in (("P", SP), ("T", ST)):
    L = next(x for x in CL["lanes"] if x["lane"] == lane)
    cl_ok &= all(a["failures"] == s["arms"][a["id"]]["failures"] and a["rollouts"] == s["arms"][a["id"]]["rollouts"] for a in L["arms"])
    cl_ok &= all(abs(c["estimate"] - cmp_(s, c["id"])[0][0]) < 1e-12 for c in L["comparisons"])
    cl_ok &= L["layoutCollisions"] == s["arms"]["A0"]["infractions"]["collisions_layout"] and L["infractions"] == sum(s["arms"]["A0"]["infractions"].values())
    cl_ok &= L["h1Level"] == HOLM[lane]["H1_level"] and L["h1Passes"] == HOLM[lane]["H1_passes"]
add(D, "dashboard/src/data/closed-loop.json", 1, "closed-loop data: arms, comparisons, infractions, Holm levels", "both lanes", cl_ok,
    P_P + "; " + T_P + "; holm.json", "S" if cl_ok else "W")
num(D, C, 91, "PlanT 87.1% vs 88.0%, +1.0, p 0.43; TF++ 79.8% vs 87.4%, +7.7 [0.0, 16.3], p 0.027; level 0.025",
    ["87.1", "88.0", "1.0", "0.43", "79.8", "87.4", "7.7", "0.0", "16.3", "0.027", "0.025"],
    [rate(SP, "A2"), rate(SP, "A0"), h1p[0], HOLM["P"]["H1_p"], rate(ST, "A2"), rate(ST, "A0"), *h1t, HOLM["T"]["H1_p"], HOLM["T"]["H1_level"]],
    P_P + "; " + T_P + "; holm.json", needles=["armRate(PLANT, \"A2\")", "TFPP.h1Level"])
num(D, C, 95, "TF++ generic 81.2% and hazard 78.8%, about as much below the released model (descriptive)", ["81.2", "78.8"],
    [rate(ST, "A1"), rate(ST, "A3")], T_P, needles=["armRate(TFPP, \"A1\")"])
num(D, C, 99, "PlanT: 581 of 821 infractions are layout collisions", ["581", "821"],
    [SP["arms"]["A0"]["infractions"]["collisions_layout"], sum(SP["arms"]["A0"]["infractions"].values())], P_P,
    needles=["PLANT.layoutCollisions"])
quote(D, C, 99, "PlanT sees an object list, road map and route; its list holds static objects from construction scenarios only",
      ["construction scenarios only"], "docs/mock-paper/neurips/main.tex", 1016, ["Static objects are only included from construction scenarios"],
      "premise from cite audit r37 P9 (arXiv 2511.07292 App. B); the reason itself is marked not checked")
num(D, C, 103, "scored 2026-12-06 and 2026-12-09; TF++ H3 +2.8 [-4.2, +9.7]; H4 +1.9 [-1.8, +5.3] within the margin",
    ["2.8", "−4.2", "+9.7", "+1.9", "−1.8", "+5.3"],
    [CTF["H3"]["estimate"], *CTF["H3"]["ci95"], CTF["H4"]["estimate"], *CTF["H4"]["ci95"]], "results/closed-loop/checks-T-fixed.json")
add(D, C, 103, "H4 within the planned margin (one-sided lower bound >= -2)", "within the planned margin",
    round(CTF["H4"]["lower95_one_sided"], 2), "results/closed-loop/checks-T-fixed.json", "S" if CTF["H4"]["non_inferior"] else "W")
judge(D, C, 111, "intro: two planners, three fine-tunes each at one frame budget; routes held out of training, not discovery; plan fixed first",
      ["Two planners"], "docs/prereg-closed-loop.md §2, §6; tag 2026-12-04", "docs/prereg-closed-loop.md", "S")
judge(D, C, 122, "filled dot = interval above 0; only the caption-targeted row is a test", ["Only the caption-targeted row is a test"],
      "score-*.json roles: H1 primary, others descriptive", P_P, "S")
judge(D, P, 131, "section aside: both lanes pre-registered", ["pre-registered"], "closed-loop-prereg-v1", "docs/prereg-closed-loop.md", "S")
# Method search
C = COMP + "MethodSearch.tsx"
MS = load("dashboard/src/data/method-search.json")
VAR = text("docs/research/experiments/f2d-dev-simlingo/VARIANTS.md").splitlines()
VL = 1 + next(i for i, t in enumerate(VAR) if "Exploratory, H21b pool, laptop j28-j39" in t)  # 1-based heading line
ms_ok = all(f"| {r['id']} |" in VAR[VL + 9 + k] and f"{r['score']:.3f} ({r['gaps'][0]:.3f} / {r['gaps'][1]:.3f} / {r['gaps'][2]:.3f})"
            in VAR[VL + 9 + k] for k, r in enumerate(MS["rows"]))
add(D, "dashboard/src/data/method-search.json", 1, "ten rows' top-10 scores, overall and per gap", "10 rows", ms_ok,
    f"VARIANTS.md:{VL + 10}-{VL + 19}", "S" if ms_ok else "W")
judge(D, C, 92, "intro: ten new methods on the dev pool (593 routes, 174 failing), each written before scoring; none beat the finalist",
      ["Each recipe was written down before it was scored"], f"pool {MS['pool']['routes']}/{MS['pool']['failing']}; max {max(r['score'] for r in MS['rows'])} < 0.395",
      f"VARIANTS.md:{VL + 5}", "S", "scores are top-10, which the page does not name")
num(D, C, 72, "ten score between 0.149 and 0.327 overall, all below the finalist's 0.395", ["0.149", "0.327", "0.395"],
    [min(r["score"] for r in MS["rows"]), max(r["score"] for r in MS["rows"]), 0.395], f"VARIANTS.md:{VL + 5}")
judge(D, C, 72, "so a better clustering recipe is not what the activation methods were missing on the blind model",
      ["not what the activation methods"],
      "none of the ten was scored on UniAD; the dev pool says nothing about the blind model", f"VARIANTS.md:{VL}-{VL + 22}",
      "U", "an extrapolation from the dev pool to the blind model")
num(D, C, 76, "none above 0.167 on pedestrians; finalist 0.444; six of 52 later tries reach 0.444",
    ["0.167", "0.444", "52"], [max(r["gaps"][2] for r in MS["rows"]), 0.444, 52], "research/findings.md:297-306 (52 tries; 46 below m23's top-10 0.444 there)")
quote(D, C, 76, "the six rely on the finalist's 4-route group: five exactly, one inside a 5-route group", ["five hold it exactly"],
      "research/findings.md", (305, 306), ["Of the six rows that reach m23's 0.444", "five hold that group", "5-route group"])
num(D, C, 80, "j38 custom obstacles 0.387; infraction log 0.394; finalist 0.210", ["0.387", "0.394", "0.210"],
    [next(r for r in MS["rows"] if r["id"] == "j38")["gaps"][0], MS["references"][1]["gaps"][0], MS["references"][0]["gaps"][0]],
    f"VARIANTS.md:{VL + 18}")
num(D, C, 84, "pool read by 242 methods after this batch and 325 when stopped on 2026-12-14", ["325"], [325],
    "results/h21/method-search-synthesis-20261214/report.md", needles=["search.pool.triesAfter", "325", "2026-12-14"])
add(D, C, 84, "242 methods after this batch", "242", MS["pool"]["triesAfter"], f"VARIANTS.md:{VL + 19} (232 + 10)",
    "S" if MS["pool"]["triesAfter"] == 242 else "W")
judge(D, C, 84, "a claim needs a method frozen in advance and scored on routes no method was tuned on, and none exist yet",
      ["and none exist yet"], "m23, frozen 2026-11-16, was scored on fresh seeds (H27 2026-12-08, H27b 2026-12-23); captions on H28",
      "results/h27/read.json; results/h27b/results.json; " + H28_P, "W", "stale since 2026-12-08")
judge(D, P, 135, "section aside: development pool, 2026-12-01", ["search.date"], MS["date"], "dashboard/src/data/method-search.json",
      "S" if MS["date"] == "2026-12-01" else "W")



# ================================================================ the fixes in the working-tree main.tex
NOW = text(TEX_P)
NOWN = re.sub(r"\s+", " ", "\n".join(l for l in NOW.splitlines() if not l.lstrip().startswith("%")))
for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " ")):
    NOWN = NOWN.replace(a, b)
h4p, h4t = CPF["H4"], CTF["H4"]
inf = [0.042, -0.058, 0.008]
FIXES = [
    ("abstract: caption and the infraction log rank above behaviour on UniAD", "and of the other rows only the infraction log does",
     ahead_u == ["caption", "B3-infraction"]),
    ("abstract: 'because' cut", "random groups, and the scores sit", True),
    ("Section 3 heading: in every column", "ranks above behaviour in every column", all(above(final("caption", c)) for c in range(6))),
    ("Section 3: H28 +0.021 [-0.027, 0.062]", "+0.021 [-0.027, 0.062]",
     [round(h28c["delta"], 3), *[round(x, 3) for x in h28c["interval"]]] == [0.021, -0.027, 0.062] and H28["result"] == "not_shown"),
    ("Section 5: Lane T 79.8% vs 87.4%, +7.7 [0.0, 16.3], p = 0.027, level 0.025",
     "79.8% of drives against the released model's 87.4%, a difference of +7.7 points [0.0, 16.3] with one-sided p = 0.027",
     f"{rate(ST, 'A2'):.1f} {rate(ST, 'A0'):.1f} {h1t[0]:.1f} {h1t[1]:.1f} {h1t[2]:.1f} {HOLM['T']['H1_p']:.3f} {HOLM['T']['H1_level']}"
     == "79.8 87.4 7.7 0.0 16.3 0.027 0.025"),
    ("Section 5: PlanT 2.0 cited", r"PlanT 2.0 \cite{gerstenecker2025plant2}", "gerstenecker2025plant2" in text("docs/mock-paper/neurips/refs.bib")),
    ("Section 6: caption and the infraction log; H28 named", "only the infraction log does, by small margins", True),
    ("Limitations: inflation 'may be'; +0.042, -0.058, +0.008", "(+0.042, -0.058, +0.008) and no conclusion",
     all(f"{v:+.3f}".replace("-", "−") in text("results/h21/selection-inflation/report.md") for v in inf)),
    ("Limitations: H4 Lane T +1.9 [-1.8, 5.3]; Lane P -1.4 [-3.8, 1.0], bound -3.4",
     "Lane T (+1.9 [-1.8, 5.3]) but not for Lane P (-1.4 [-3.8, 1.0], lower bound -3.4 against a margin of -2)",
     f"{h4t['estimate']:.1f} {h4t['ci95'][0]:.1f} {h4t['ci95'][1]:.1f} {h4p['estimate']:.1f} {h4p['ci95'][0]:.1f} {h4p['ci95'][1]:.1f} "
     f"{h4p['lower95_one_sided']:.1f} {h4p['margin']}" == "1.9 -1.8 5.3 -1.4 -3.8 1.0 -3.4 -2.0" and h4t["non_inferior"] and not h4p["non_inferior"]),
    ("Timeline: 2026-12-09 Lane T row replaces the Open row", "2026-12-09 & Lane T scored once", "Open & Lane T" not in NOW),
    ("Timeline: 2026-12-24 H28 row", "2026-12-24 & H28", True),
    ("abstract: UniAD's test pool stayed blind", "the test pool of the third, UniAD, stayed blind", True),
    ("Section 1: no one read its test-pool outcomes; seed-24 screen named", "A one-seed dev screen (seed 24, never counted as evidence)", True),
    ("Section 1: tagged before any UniAD test-pool outcome", "before any UniAD test-pool outcome was read", True),
    ("bibliography: the checked NeurIPS refs.bib", r"\bibliography{neurips/refs}", "{zimmerlin2024hidden," in text("docs/mock-paper/neurips/refs.bib")),
]
fix_rows = []
for what, needle, ok in FIXES:
    there = needle.replace("-", "-") in NOWN or needle in NOW
    fix_rows.append((what, "present" if there else "missing", "agrees" if ok else "disagrees"))
gone = [w for w in ["the only row that ranks above behaviour", "ranks above behaviour everywhere", "has not been read",
                    "No citation for it has been checked yet", "is the only method that ranks above", "leads are inflated",
                    "is one lane", "are not yet read", "one, UniAD, stayed blind", "read its outcomes before",
                    "before any UniAD outcome was read"] if w in NOWN]

# ---------------------------------------------------------------- output
if LINE_ERRORS:
    raise SystemExit("\n".join(LINE_ERRORS))
def cell(x):
    return str(x).replace("|", "/")


counts = {}
for r in rows:
    counts.setdefault(r[0], {"S": 0, "W": 0, "U": 0})[r[6]] += 1
print("| document | file:line | claim | printed | source value | source | verdict | note |")
print("|---|---|---|---|---|---|---|---|")
for r in rows:
    print("| " + " | ".join(cell(x) for x in r) + " |")
print()
for d, c in counts.items():
    print(f"{d}: {sum(c.values())} claims, S {c['S']}, W {c['W']}, U {c['U']}")
tot = {k: sum(c[k] for c in counts.values()) for k in "SWU"}
print(f"total: {sum(tot.values())} claims, S {tot['S']}, W {tot['W']}, U {tot['U']}")
print()
print("| fix in the working-tree main.tex | text | numbers against sources |")
print("|---|---|---|")
for r in fix_rows:
    print("| " + " | ".join(r) + " |")
print(f"wrong phrases still in main.tex: {gone or 'none'}")
