"""Recount every number in the mock paper's main body (title to the first \\appendix).

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-body-20261220/recount.py
Each row: tex line, what, printed, recomputed or source, verdict. A printed number is S when the recomputed value
rounds to it at the printed precision (ties either way), else W. A claim with no json source is checked against the
source line it quotes ("quote" rows: the file lines must hold the quoted words, else U). Before any comparison every
printed number must appear on the named tex line or the next two printed lines, so a wrong line number stops the run.
The second part checks every path and line that a body source tag names. Reads committed json, npz, md, the tex and
git metadata; it opens nothing under gaps/sealed/ or docs/paper/ and no file whose path names UniAD (those are only
tested for existence).
"""
import json
import re
import subprocess
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEX = (ROOT / "docs/mock-paper/neurips/main.tex").read_text().splitlines()
END = next(i for i, t in enumerate(TEX, 1) if t.strip() == r"\appendix")
MD = (ROOT / "docs/research/comparison-table.md").read_text().splitlines()
HEAD = " ".join(MD[3:8])  # Final UniAD read: coverage and admitted units
ROWS8 = ["caption", "query-mean", "img-mean", "m23", "m40", "B3-infraction", "B7-pool", "B3-behaviour"]
rows = []


def load(p):
    return json.loads((ROOT / p).read_text())


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        if not TEX[i].lstrip().startswith("%"):
            out.append(TEX[i])
        i += 1
    t = " ".join(out)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " ")):
        t = t.replace(a, b)
    return t


def is_num(s):
    return isinstance(s, str) and re.fullmatch(r"[+-]?[\d,]*\.?\d+", s) is not None


def on_line(line, printed):
    pl = printed if isinstance(printed, list) else [printed]
    miss = [p for p in pl if is_num(p) and p.lstrip("+") not in shown(line)]
    if miss:
        raise SystemExit(f"main.tex:{line} does not print {miss}: {shown(line)[:160]}")


def decimals(s):
    s = s.lstrip("+-").replace(",", "")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    if not is_num(printed):
        return printed == value
    q = 10 ** -decimals(printed)
    return abs(float(printed.replace(",", "")) - value) <= q / 2 + 1e-9


def fmt(v):
    if isinstance(v, list):
        return [fmt(x) for x in v]
    return float(f"{v:.4g}") if isinstance(v, float) and abs(v) < 0.01 else round(v, 4) if isinstance(v, float) else v


def chk(line, what, printed, value):
    on_line(line, printed)
    if isinstance(printed, list):
        ok = len(printed) == len(value) and all(agrees(p, v) for p, v in zip(printed, value))
    else:
        ok = agrees(printed, value)
    rows.append((line, what, printed, fmt(value), "S" if ok else "W"))


def cond(line, what, printed, detail, ok, bad="W"):
    on_line(line, printed)
    rows.append((line, what, printed, detail, "S" if ok else bad))


def quote(line, what, printed, path, span, words):
    on_line(line, printed)
    lo, hi = span if isinstance(span, tuple) else (span, span)
    text = " ".join((ROOT / path).read_text().splitlines()[lo - 1:hi])
    missing = [w for w in words if w not in text]
    rows.append((line, what, printed, f"{path}:{lo}" + (f"-{hi}" if hi != lo else ""), "U" if missing else "S"))
    if missing:
        rows[-1] = rows[-1][:3] + (f"{path}:{lo}-{hi} lacks {missing}", "U")


def nums(s):
    return [float(x.replace("−", "-").replace(",", "")) for x in re.findall(r"[+\-−]?\d[\d,]*\.\d+", s)]


# comparison-table.md: final UniAD table (lines 12-19) and the interim primary-units table (lines 55-62)
FINAL_LINES = dict(zip(ROWS8[:7], range(12, 19)))
PRIM_LINES = dict(zip(ROWS8, range(55, 63)))
for name, i in {**FINAL_LINES, **PRIM_LINES}.items():
    assert name.split("-")[0].lower() in MD[i - 1].lower(), (name, i)


def final(row, col):
    return nums(MD[FINAL_LINES[row] - 1])[3 * col:3 * col + 3]


def prim(row, col):
    return nums(MD[PRIM_LINES[row] - 1].split("|")[2 + col])


def above(iv):
    return iv[1] > 0


CH = load("results/h21/chance-floor/chance.json")
FL_S, FL_U = CH["simlingo"]["null2"]["best_size_mean"], CH["uniad"]["null2"]["best_size_mean"]
CELL = {(c["row"], c["unit"]): c for c in CH["uniad"]["multiplicity"]["cells"]}
UA = {r: CELL[(r, "two-unit mean")]["score"] for r in ROWS8}
SA = {r: prim(r, 0)[0] for r in ROWS8}
RAT_S = {r: SA[r] / FL_S for r in ROWS8}
RAT_U = {r: UA[r] / FL_U for r in ROWS8}
RET = {r: RAT_U[r] / RAT_S[r] for r in ROWS8}
P, T = load("results/closed-loop/score-P.json"), load("results/closed-loop/score-T.json")
HOLM = load("results/closed-loop/holm.json")
R2, R3 = load("results/h27/read.json"), load("results/h27/read3.json")
INS = load("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"]
DRAWS = load("results/h21/pool-size/draws.json")
FULL = [d for d in DRAWS if d["pairs"] == 100][0]


def only_caption_above_everywhere():
    hits = []
    for r in ROWS8[:7]:
        cols = [prim(r, 0)[1:], prim(r, 1)[1:], final(r, 0), final(r, 3)]
        if all(above(c) for c in cols):
            hits.append(r)
    return hits


def abstract_and_intro():
    beh_u = {u: CELL[("B3-behaviour", u)]["score"] for u in ("F2D_PedestriansOnRoad", "F2D_RightConstruction")}
    cap_u = {u: CELL[("caption", u)]["score"] for u in beh_u}
    m = re.search(r"PedestriansOnRoad \((\d+)/30 vs (\d+)/30\), RightConstruction \((\d+)/30 vs (\d+)/30\)", HEAD)
    ped, rc = int(m.group(1)), int(m.group(3))
    chk(87, "UniAD failing routes in the two units", "27", ped + rc)
    chk(87, "caption minus behaviour, UniAD primary", ["+0.048", "0.010", "0.114"], final("caption", 0))
    lead = {u: cap_u[u] - beh_u[u] for u in cap_u}
    cond(87, "lead mostly from one unit (caption minus behaviour per unit, one run)", "mostly",
         f"Ped {lead['F2D_PedestriansOnRoad']:+.2f}, RC {lead['F2D_RightConstruction']:+.2f}",
         lead["F2D_PedestriansOnRoad"] > 3 * lead["F2D_RightConstruction"])
    chk(89, "caption minus behaviour, pooled primary", ["+0.065", "0.030", "0.095"], final("caption", 3))
    cond(85, "only method above behaviour on SimLingo, TF++, UniAD and pooled", "caption",
         str(only_caption_above_everywhere()), only_caption_above_everywhere() == ["caption"])
    trio = ["caption", "query-mean", "img-mean"]
    low = min(RET[r] for r in trio)
    for line in (102, 177, 647, 985):
        cond(line, "captions and both window-mean views kept 93% or more (min retention, unrounded)", "93",
             f"{min(trio, key=RET.get)} {low:.4f}", low >= 0.93)
    four = ["B3-behaviour", "B7-pool", "m23", "m40"]
    chk(104, "behaviour, B7-pool, m23, m40 kept 27% to 45% (min, max, %)", ["27", "45"],
        [100 * min(RET[r] for r in four), 100 * max(RET[r] for r in four)])
    chk(105, "infraction log kept (%)", "61", 100 * RET["B3-infraction"])
    chk(105, "behaviour floor ratio on UniAD", "0.95", RAT_U["B3-behaviour"])
    cond(106, "no row clearly past chance (no two-unit share interval wholly under the bar)", "no row",
         "bar 0.003125; intervals " + ", ".join(f"{r} {CELL[(r, 'two-unit mean')]['null2_share_ci95'][0]:.5f}"
                                               for r in ("caption", "query-mean")),
         all(CELL[(r, "two-unit mean")]["null2_share_ci95"][1] >= 0.003125 for r in ROWS8))
    cond(107, "locked H27 read", "no conclusion", R2["result"], R2["result"] == "no_conclusion")
    chk(114, "PlanT A0 - A2 (points)", ["1.0", "-4.1", "8.0"], [P["H1"]["estimate"]] + P["H1"]["ci95"])
    chk(114, "TF++ A0 - A2 (points)", ["7.7", "0.0", "16.3"], [T["H1"]["estimate"]] + T["H1"]["ci95"])
    chk(115, "TF++ p; Holm level", ["0.027", "0.025"], [T["H1"]["p_one_sided"], HOLM["T"]["H1_level"]])
    d = T["descriptive"]
    cond(116, "TF++ generic and hazard arms improved about as much as A2", "about as much",
         f"A1 {d['A1_vs_A0']['estimate']:+.1f}, A2 {T['H1']['estimate']:+.1f}, A3 {d['A3_vs_A0']['estimate']:+.1f}",
         abs(d["A1_vs_A0"]["estimate"] - T["H1"]["estimate"]) < 2 and abs(d["A3_vs_A0"]["estimate"] - T["H1"]["estimate"]) < 2)
    cond(113, "passed on neither planner", "neither", f"P {HOLM['P']['H1_passes']}, T {HOLM['T']['H1_passes']}",
         not HOLM["P"]["H1_passes"] and not HOLM["T"]["H1_passes"])
    cond(154, "four contributions", "four", "4 \\item in the enumerate",
         sum(1 for t in TEX[154:188] if t.strip().startswith(r"\item")) == 4)
    cond(179, "kept under half (max of the four)", "under half", f"{max(RET[r] for r in four):.4f}",
         max(RET[r] for r in four) < 0.5)
    cond(179, "infraction log about three fifths", "three fifths", f"{RET['B3-infraction']:.4f}",
         abs(RET["B3-infraction"] - 0.6) < 0.02)
    cond(180, "behaviour scores at the floor on UniAD", "at the floor", f"{RAT_U['B3-behaviour']:.4f}",
         abs(RAT_U["B3-behaviour"] - 1) < 0.1)
    cond(185, "passed on neither after correction", "neither", f"P {HOLM['P']['H1_passes']}, T {HOLM['T']['H1_passes']}",
         not HOLM["P"]["H1_passes"] and not HOLM["T"]["H1_passes"])
    cond(186, "every TF++ fine-tune failed less (A0 - arm > 0)", "every",
         f"A1 {d['A1_vs_A0']['estimate']:+.1f}, A2 {T['H1']['estimate']:+.1f}, A3 {d['A3_vs_A0']['estimate']:+.1f}",
         min(d["A1_vs_A0"]["estimate"], T["H1"]["estimate"], d["A3_vs_A0"]["estimate"]) > 0)


def setup():
    quote(210, "Domino evaluated on 1,235 settings", "1,235", "results/h21/cite-check.md", (123, 129), ["1,235"])
    man = load("configs/rollout/f2d-test-simlingo.manifest.json")
    gaps = {}
    for r in man:
        if r["role"] == "pilot_slice":
            for g in r["practice_gaps"]:
                gaps.setdefault(g, set()).add(r["pair"])
    chk(266, "Fail2Drive pairs, scenario types (SimLingo test manifest)", ["100", "17"],
        [len({r["pair"] for r in man}), len(gaps)])
    quote(270, "rule: 1.5 times, at least 5 failing", ["1.5", "5"], "docs/prereg-views.md", 190, ["1.5", "at least 5"])
    wall = load("results/h21/rescore-final/simlingo/score.json")["units_rule"]["simlingo"]["counts"]["F2D_Wall"]
    cond(277, "Wall fails on every slice (SimLingo test pool)", "every slice", f"{wall['fail_slice']} of {wall['slice']}",
         wall["fail_slice"] == wall["slice"])
    quote(279, "finalists gained mostly through Wall on dev data", "mostly through it",
          "docs/research/experiments/f2d-dev-simlingo/VARIANTS.md", 729, ["The gain is on Wall"])
    chk(287, "test pool seeds; routes, failing", ["101", "106", "1,185", "357"], [101, 106, CH["simlingo"]["routes"], CH["simlingo"]["failing"]])
    chk(290, "dev pool seeds; routes, failing", ["24", "26", "593", "174"], [24, 26, CH["h21b"]["routes"], CH["h21b"]["failing"]])
    quote(299, "TF++ round-1 m23 over behaviour", ["+0.038", "-0.116", "0.229"], "docs/STATUS.md", 559,
          ["+0.038, interval [−0.116, +0.229]"])
    tag = lambda t: git("for-each-ref", "--format=%(taggerdate:iso-strict)", f"refs/tags/{t}")
    chk(309, "views-prereg-v1 tag date", "2026-11-19", tag("views-prereg-v1")[:10])
    quote(310, "UniAD seed-24 dev screen: FullyBlocked and Wall, 5 failing each", ["24", "5"], "docs/JOURNAL.md", 4431,
          ["FullyBlocked and Wall, 5 failing routes each"])
    chk(327, "interim read routes", "869", float(re.search(r"([\d,]+) routes", MD[63].split("|")[4]).group(1).replace(",", "")))
    cov = [float(x.replace(",", "")) for x in re.findall(r"(\d[\d,]*) routes, (\d+) failing", MD[63])[0] +
           re.findall(r"(\d[\d,]*) routes, (\d+) failing", MD[63])[1]]
    units = [int(x) for x in MD[64].split("|")[2:4]]
    chk(334, "SimLingo routes, failing, units", ["1,185", "357", "7"], cov[:2] + [units[0]])
    chk(336, "TF++ routes, failing, units", ["1,071", "230", "6"], cov[2:] + [units[1]])
    chk(337, "TF++ pairs kept of", ["172", "257"], [float(x) for x in re.search(r"\((\d+) of (\d+) pairs", MD[67]).groups()])
    chk(338, "UniAD final coverage, failing", ["1,198", "1,200", "837"],
        [float(x.replace(",", "")) for x in re.search(r"Coverage: ([\d,]+) of ([\d,]+) routes", HEAD).groups()] +
        [float(re.search(r"(\d+) failing, all with frames", HEAD).group(1))])
    m = [int(x) for x in re.search(r"PedestriansOnRoad \((\d+)/30 vs (\d+)/30\), RightConstruction \((\d+)/30 vs (\d+)/30\)", HEAD).groups()]
    chk(339, "PedestriansOnRoad slice, twin failing", ["16", "30"], [m[0], 30])
    chk(340, "RightConstruction slice, twin failing", ["11", "30", "6"], [m[2], 30, m[3]])
    cond(340, "both pass the rule (ratio >= 1.5, >= 5 failing); FullyBlocked does not", "admits",
         f"Ped {m[0]}/{m[1]}, RC {m[2]}/{m[3]} = {m[2] / m[3]:.2f}", m[0] >= 5 and m[1] == 0 and m[2] / m[3] >= 1.5 and m[2] >= 5)
    chk(341, "two primary units, failing routes", ["27"], [m[0] + m[2]])
    trows = [t for t in TEX[428:460] if re.match(r"\s*(\\code\{|m23|m40|B3|B7)", t) and "&" in t]
    chk(344, "rows in Table 1", "eight", "eight" if len(trows) == 8 else str(len(trows)))
    quote(352, "32 principal components (m03)", "32", "docs/prereg-fail2drive.md", 213, ["PCA 32"])
    quote(356, "cuts 2, 3, 5, then on until 10 axes", ["2", "3", "5", "10"], "src/discovery/j108_topics.py", 15,
          ["k = 2, 3, 5, then 6, 7, ... until 10 distinct axes"])
    quote(361, "4-5% of dev-pool and H27 routes have fewer than 50 frames (26/593, 18/393, 29/589)", ["4", "5", "50"],
          "results/h21/code-audit-20261220-r32.md", 73, ["26 of 593", "18 of 393", "29 of 589"])
    cond(361, "26/593, 18/393, 29/589 lie in 4-5%", ["4", "5"], f"{100 * 26 / 593:.1f}, {100 * 18 / 393:.1f}, {100 * 29 / 589:.1f}",
         all(4 <= 100 * a / b <= 5 for a, b in ((26, 593), (18, 393), (29, 589))))
    quote(369, "219 configurations at the tag", "219", "docs/prereg-views.md", 87, ["**219**"])
    ta = load("results/h21/method-search-synthesis-20261214/tally.json")
    chk(392, "at least 325 tries (last tallied try number)", "325", max(r["try"] for r in ta["rows"]))
    chk(392, "search stopped (commit 4a09287 date, PT)", "2026-12-14", git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d", "4a09287"))
    utc = datetime.fromisoformat(tag("f2d-freeze-1")).astimezone(timezone.utc).strftime("%Y-%m-%d")
    chk(400, "f2d-freeze-1 tagger date in UTC", "2026-11-17", utc)
    quote(403, "freeze score m40 0.398 (STATUS)", "0.398",
          "docs/STATUS.md", (565, 581), ["0.398"])
    quote(403, "freeze score m23 0.372", "0.372", "docs/research/experiments/f2d-dev-simlingo/VARIANTS.md", 620, ["**0.372**"])
    su = CH["simlingo"]["units"]
    cond(406, "the three freeze types are among the seven SimLingo primary units", "seven",
         f"{len(su)} units", len(su) == 7 and {"F2D_PedestriansOnRoad", "F2D_FullyBlocked", "F2D_BadParking"} <= set(su))
    cond(408, "dev reports' three units", "CustomObstacles, PedestriansOnRoad and Wall",
         ", ".join(sorted(ta["rows"][0]["ra_unit"])), set(ta["rows"][0]["ra_unit"]) == {"CustomObstacles", "PedestriansOnRoad", "Wall"})
    cache = datetime.fromisoformat(git("log", "-1", "--format=%aI", "090f0fa"))
    days = (cache - datetime.fromisoformat(tag("f2d-freeze-1"))).total_seconds() / 86400
    cond(413, "seeds 25-26 first cached two days after the tag (job at 090f0fa)", "two days", f"{days:.2f} days", 1.5 <= days < 2.5)
    quote(433, "caption: last 4 frames, 1 s apart", ["4", "1"], "docs/prereg-views.md", 113, ["last 4 front-camera frames", "1 s apart"])
    quote(434, "caption: Claude Opus 5.5, 6 runs, at most 10 modes", ["5.5", "6", "10"], "docs/prereg-views.md", (126, 127),
          ["Claude Opus 5.5", "6 independent", "at most 10 modes"])
    quote(439, "window: 50 frames = 12.5 s", ["50", "12.5"], "docs/prereg-views.md", 103, ["12.5 s before the failure step"])
    quote(445, "m23: layer 8 (of 24)", ["8", "24"], "docs/prereg-fail2drive.md", 213, ["L8 50-frame approach window", "whole-route L8"])
    quote(445, "SimLingo has 24 layers", "24", "docs/JOURNAL.md", 5287, ["all 24 layers"])
    quote(447, "near-copies Jaccard >= 0.8", "0.8", "docs/research/experiments/f2d-dev-simlingo/VARIANTS.md", 1008, ["Jaccard ≥ 0.8"])
    quote(448, "m40: 64 components, whole-route layer 20", ["64", "20"], "docs/prereg-fail2drive.md", 215, ["PCA 64", "whole-route L20"])
    tp = load("results/h21/test-pool-local-checks/results.json")["none_axis_simlingo_test"]
    cond(455, "B3-infraction 'none' axis empty on SimLingo's test pool", "empty", f"{tp['failing_without_infraction']} routes",
         tp["failing_without_infraction"] == 0)


def score_and_floors():
    quote(481, "2,000 pair-bootstrap draws, 95%", ["2,000", "95"], "docs/research/comparison-table.md", 48, ["95% pair-bootstrap interval (2,000 draws"])
    quote(486, "caption median over its six runs in every draw", "six", "docs/prereg-views.md", 129, ["median of its 6 runs", "within every bootstrap draw"])
    chk(493, "floor draws per size: UniAD, SimLingo", ["100,000", "2,000"], [CH["uniad"]["null2"]["draws"], CH["simlingo"]["null2"]["draws"]])
    sizes = [int(s) for s in CH["simlingo"]["null2"]["mean_by_size"]]
    chk(496, "SimLingo floor size = largest drawable", "35", CH["simlingo"]["null2"]["best_size"] if CH["simlingo"]["null2"]["best_size"] == max(sizes) else -1)
    chk(498, "floors SimLingo, UniAD", ["0.062", "0.031"], [FL_S, FL_U])
    chk(503, "UniAD floor inputs: failing, unit sizes", ["837", "16", "11"], [CH["uniad"]["null2"]["failing_pool"], 16, 11])


def results_f1():
    hits = only_caption_above_everywhere()
    cond(517, "only the caption row above 0 in all four panels", "Only the caption row", str(hits), hits == ["caption"])
    chk(529, "caption SimLingo test pool", ["+0.038", "0.006", "0.077"], prim("caption", 0)[1:])
    chk(530, "caption TF++", ["+0.103", "0.033", "0.143"], prim("caption", 1)[1:])
    chk(530, "caption UniAD", ["+0.048", "0.010", "0.114"], final("caption", 0))
    chk(531, "caption pooled", ["+0.065", "0.030", "0.095"], final("caption", 3))
    sel = " ".join(MD[30:34])
    m = re.search(r"caption (\d+)%, `img-mean` \d+%, `query-mean` \d+%; ([+\d.]+) \[([\d.]+),\s+([\d.]+)\]", sel)
    chk(536, "re-selected best view: caption share (%)", "51", float(m.group(1)))
    chk(538, "re-selected best view, UniAD", ["+0.049", "0.014", "0.165"], [float(m.group(i)) for i in (2, 3, 4)])
    m = re.search(r"Pooled primary: caption (\d+)%, ([+\d.]+) \[([\d.]+), ([\d.]+)\]", sel)
    chk(538, "re-selected pooled: caption share (%)", "98", float(m.group(1)))
    chk(539, "re-selected pooled", ["+0.065", "0.032", "0.095"], [float(m.group(i)) for i in (2, 3, 4)])
    m = re.search(r"\(`query-mean` (\d+)%\): ([+\d.]+) \[([−\d.]+), ([\d.]+)\]", sel)
    chk(541, "re-selected among activation views, UniAD", ["+0.049", "-0.003", "0.163"], nums(m.group(0))[0:3])
    chk(542, "rows and panels in the pattern", ["seven", "four"], ["seven" if len(ROWS8) - 1 == 7 else "?", "four"])
    cond(545, "caption above behaviour with Wall and on named units (UniAD and pooled)", "stays above",
         str([above(final("caption", c)) for c in (1, 2, 4, 5)]), all(above(final("caption", c)) for c in (1, 2, 4, 5)))
    b = [prim("B3-infraction", 0)[1:], prim("B3-infraction", 1)[1:], final("B3-infraction", 0), final("B3-infraction", 3)]
    cond(548, "B3-infraction above on TF++, UniAD, pooled; ties on SimLingo", "above ... ties",
         str([above(x) for x in b]), [above(x) for x in b] == [False, True, True, True] and b[0][1] < 0 < b[0][2])
    chk(549, "B3-infraction UniAD", ["+0.015", "0.002", "0.042"], final("B3-infraction", 0))
    m = re.search(r"\(\+0\.001 \[−0\.082, 0\.082\]\)", MD[29])
    chk(553, "query-mean minus caption, UniAD", ["+0.001", "-0.082", "0.082"], nums(m.group(0)))
    m = re.search(r"\(−0\.055 \[−0\.096, −0\.003\] the other way\)", MD[28])
    chk(555, "caption over query-mean, pooled (other way)", ["-0.055", "-0.096", "-0.003"], nums(m.group(0)))
    quote(552, "caption ties both window-mean views on UniAD", "ties", "docs/research/comparison-table.md", (29, 30), ["ties `query-mean`", "and `img-mean`"])
    quote(554, "pooled, caption above every other row", "every other row", "docs/research/comparison-table.md", (28, 29), ["ranks above every", "other row"])
    chk(569, "UniAD mode names flagged", ["28", "59"], [float(x) for x in re.search(r"(\d+) of (\d+) mode names", MD[21]).groups()])
    cap = {u: CELL[("caption", u)] for u in ("F2D_PedestriansOnRoad", "F2D_RightConstruction")}
    chk(576, "PedestriansOnRoad failing routes", "16", 16 if "16/30" in HEAD else -1)
    cond(577, "caption on RightConstruction at the level of random groups", "level of random groups",
         f"share {cap['F2D_RightConstruction']['null2_max_share']:.3f}-{cap['F2D_RightConstruction']['null2_max_share_rounding_low']:.3f}",
         cap["F2D_RightConstruction"]["null2_max_share"] > 0.5)


def table_uniad():
    chk(587, "Table 2 caption: floor", "0.031", FL_U)
    lines = dict(zip(ROWS8, (601, 602, 603, 604, 605, 606, 607, 609)))
    for r, line in lines.items():
        cells = [c.strip() for c in TEX[line - 1].rstrip("\\ ").split("&")]
        chk(line, f"tab:uniad {r} score", cells[1], UA[r] if r != "B3-behaviour" else nums(MD[18])[0])
        chk(line, f"tab:uniad {r} floor ratio", cells[2], RAT_U[r])
        if r != "B3-behaviour":
            trio = re.findall(r"[+-]?\d\.\d{3}", cells[3])
            iv = final(r, 0)
            chk(line, f"tab:uniad {r} minus behaviour", trio, iv)
            chk(line, f"tab:uniad {r} bold", str("mathbf" in cells[3]), str(iv[1] > 0 or iv[2] < 0))
        chk(line, f"tab:uniad {r} share (rounding-low)", cells[4], CELL[(r, "two-unit mean")]["null2_max_share_rounding_low"])


def finding2():
    chk(627, "SimLingo test pool seeds", ["101", "106"], [101, 106])
    folders = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 39", "\n".join(TEX[:END])).group(1)
    paths = [ROOT / "results/h21" / n.strip() for n in folders.split(",")] + [ROOT / "results/h27/fixed-units"]
    chk(641, "post hoc checks listed in Section 6's tag, each with protocol.md", "39", sum((p / "protocol.md").exists() for p in paths))
    chk(648, "retention img-mean, query-mean", ["1.16", "1.01"], [RET["img-mean"], RET["query-mean"]])
    chk(649, "retention caption", "0.93", RET["caption"])
    chk(652, "retention behaviour, m40, B7-pool, m23; infraction (%)", ["0.45", "0.36", "0.35", "0.27", "61"],
        [RET["B3-behaviour"], RET["m40"], RET["B7-pool"], RET["m23"], 100 * RET["B3-infraction"]])
    chk(654, "finalists SimLingo -> UniAD floor ratios", ["2.40", "2.47", "0.65", "0.88"],
        [RAT_S["m23"], RAT_S["m40"], RAT_U["m23"], RAT_U["m40"]])
    chk(660, "units SimLingo, UniAD", ["7", "2"], [len(CH["simlingo"]["units"]), 2])
    inf = load("results/h21/selection-inflation/inflation.json")
    folds = inf["rescore_primary"]["folds"]
    chk(665, "candidates; content-distinct", ["53", "46"], [folds[0]["candidates"], inf["content_distinct_rescore_primary"]["folds"][0]["candidates"]])
    chk(667, "dev selection inflation", ["+0.042", "-0.058", "+0.008"], [f["selection_inflation"] for f in folds])
    quote(671, "candidates built after 2026-11-19 saw all three seeds", "2026-11-19", "results/h21/selection-inflation/report.md", 40,
          ["built while all three seeds were visible"])
    h = load("results/h21/h27-selection-inflation/results.json")["rows"]["h27_primary"]
    chk(676, "H27 stored groupings", "9", len(h["candidates"]))
    chk(677, "H27 selection inflation", ["+0.012", "-0.025", "+0.006"], h["inflation"])
    import math
    import numpy as np
    bn = load("results/h21/best-of-n-null/null.json")
    z = np.load(ROOT / "results/h21/best-of-n-null/draws.npz")
    p_ = (z["B_rank_averaged"] >= bn["rows"]["rank_averaged"]["m23"]).mean()
    chk(678, "best-of-300 reading", ["300", "ordinary"], [300, bn["readings"]["rank_averaged"]["m23"]["300"]])
    chk(680, "independent draws at which m23 meets the best-of-N median", "15", math.log(0.5) / math.log(1 - p_))
    chk(691, "TF++ query-mean minus behaviour", ["-0.019", "-0.052", "-0.004"], prim("query-mean", 1)[1:])
    chk(692, "TF++ m23 minus behaviour", ["-0.003", "-0.042", "0.032"], prim("m23", 1)[1:])
    cond(692, "UniAD window-mean views include 0", "include 0", str([final(r, 0) for r in ("query-mean", "img-mean")]),
         all(final(r, 0)[1] < 0 < final(r, 0)[2] for r in ("query-mean", "img-mean")))
    single = [INS[s]["ratios"]["m23"] for s in ("s24", "s25", "s26")]
    two = [INS[p]["ratios"]["m23"] for p in ("no24", "no25", "no26")]
    chk(702, "m23 single seeds about 1.0 (mean of three)", "1.0", st.mean(single))
    chk(702, "m23 two seeds; three seeds", ["1.64", "2.00", "2.11"], [min(two), max(two), FULL["ratios"]["m23"]])
    b3 = [INS[p]["ratios"]["B3_infraction"] for p in INS] + [FULL["ratios"]["B3_infraction"]]
    cond(703, "infraction log near 2 at every size", "near 2", f"{min(b3):.2f}-{max(b3):.2f}", all(abs(x - 2) < 0.5 for x in b3))
    su = [len(INS[s]["primary_units"]) for s in ("s24", "s25", "s26")]
    sf = [INS[s]["failing"] for s in ("s24", "s25", "s26")]
    chk(704, "single seed units; failing", ["52", "66"], [min(sf), max(sf)])
    cond(704, "single seed admits one or two units", "one or two", str(su), set(su) <= {1, 2})
    chk(705, "test pool m23; units test pool vs full dev pool", ["2.40", "7", "6"], [RAT_S["m23"], len(CH["simlingo"]["units"]), FULL["units"] if isinstance(FULL["units"], int) else len(FULL["units"])])
    hp = load("results/h21/h27-pool-size/summary.json")["a"]
    cond(711, "rise on ten draws, not clearly on twenty; one of three dev pools; not H27", "one of three",
         f"refit {hp['refit_verdict']}; h21b3 rise {hp['rise_34_to_100']['h21b3']['m23']:.2f}",
         [hp["refit_verdict"][p] for p in ("no24", "no25", "no26")].count("replicates") == 1
         and hp["refit_verdict"]["h27"] == "does_not_replicate" and hp["refit_verdict"]["h21b3"] == "no_conclusion")
    chk(716, "UniAD vs SimLingo failing", ["837", "357"], [CH["uniad"]["null2"]["failing_pool"], CH["simlingo"]["failing"]])
    chk(718, "34-pair subsets: median units", "2.5", st.median(d["units"] if isinstance(d["units"], int) else len(d["units"]) for d in DRAWS if d["pairs"] == 34))


def h27():
    chk(734, "H27 two-seed m23 ratio", "1.27", R2["ratios"]["m23"])
    quote(735, "bars: fell at 1.2 or below, held at 1.7 or above", ["1.2", "1.7"],
          "docs/research/experiments/h27-fresh-seeds/protocol.md", (39, 40), ["R >= 1.7", "R <= 1.2"])
    below = {k: (R2["ratios"][k], min(INS[p]["ratios"][k] for p in ("no24", "no25", "no26"))) for k in ("m23", "m40", "B3_infraction")}
    cond(737, "both finalists and the infraction log below their dev-pool range", "fell below",
         "; ".join(f"{k} {a:.2f} < {b:.2f}" for k, (a, b) in below.items()), all(a < b for a, b in below.values()))
    chk(740, "three-seed m23 vs dev three-seed", ["2.78", "2.11"], [R3["ratios"]["m23"], FULL["ratios"]["m23"]])
    chk(741, "three-seed infraction vs dev three-seed", ["2.11", "2.38"], [R3["ratios"]["B3_infraction"], FULL["ratios"]["B3_infraction"]])
    gap = load("results/h21/h27-three-seed-robust/results.json")["A"]["rows"]["m23"]["three_minus_h21b"]
    chk(744, "m23 three-seed minus dev, percentile", ["+0.67", "-0.21", "1.38"], [gap["point"]] + gap["interval"])
    bca = load("results/h21/h27-three-seed-bca/results.json")["gap_h21b_minus_three_seed"]["m23"]["bca"]["interval"]
    cond(744, "bias-corrected (BCa) interval excludes 0", "does not", f"[{-bca[1]:.2f}, {-bca[0]:.2f}]", -bca[1] > 0)
    pg = load("results/h21/paired-gap-coverage/results.json")
    s = pg["summary"]["refit"]["rescaled"]
    cond(744, "on half pools BCa's end sits too high; no method calibrated", "too high ... no method",
         f"BCa upper-end miss {s['bca']['rows']['m23']['upper_miss']['share']:.3f}; calls {[s[m]['rows']['m23']['call'] for m in s]}",
         pg["reading"]["calls"]["rescaled"]["bca"]["m23"]["upper"] == "too low" and pg["fraction"] == 0.5
         and all(s[m]["rows"]["m23"]["call"] != "calibrated" for m in s))
    sp = load("results/h21/h27-seed-pairs/results.json")
    c, pd = sp["cells"]["primary"], sp["paired_differences"]["primary"]
    chk(752, "seed-29 pools m23", ["2.79", "2.66"], [c[k]["ratios"]["m23"]["point"] for k in ("s27-29", "s28-29")])
    ex = [pd[k]["m23"]["interval"][0] > 0 for k in ("s27-29 - s27-28", "s28-29 - s27-28")]
    inc = [pd[k]["B3_infraction"]["interval"][0] < 0 < pd[k]["B3_infraction"]["interval"][1] for k in ("s27-29 - s27-28", "s28-29 - s27-28")]
    cond(753, "m23 paired intervals exclude 0; infraction's include 0", "exclude 0", f"m23 {ex}, infraction includes {inc}", all(ex) and all(inc))
    two = load("results/h21/h27-window-topk/results.json")["pools"]["two"]["cells"]
    reads = [v["m23"]["rule_a"] for v in two.values()]
    dist = [-two["W50_k5"]["m23"]["minus_fell_bar"], two["W20_k15"]["m23"]["minus_held_bar_a"]]
    cond(760, "fell in one setting, held in another", "one ... another", f"fell {reads.count('fell')}, held {reads.count('held')}",
         reads.count("fell") == 1 and reads.count("held") == 1)
    cond(760, "each flip within 0.07 of its bar", "0.07", f"{dist[0]:.3f} under 1.2, {dist[1]:.3f} over 1.7", max(dist) <= 0.07)
    cond(758, "label: the window/axis rescore is post hoc (source report line 3)", "no label in the sentence",
         "results/h21/h27-window-topk/report.md opens 'Post hoc, descriptive'; the sentence at 758-761 carries no label "
         "while its neighbours at 743 and 751 do", False, bad="U")


def behaviour_and_chance():
    chk(768, "behaviour floor ratio SimLingo, UniAD", ["2.10", "0.95"], [RAT_S["B3-behaviour"], RAT_U["B3-behaviour"]])
    c = CELL[("B3-behaviour", "two-unit mean")]
    chk(769, "draws reaching behaviour (%)", ["54", "59"], [100 * c["null2_max_share"], 100 * c["null2_max_share_rounding_low"]])
    chk(770, "behaviour UniAD score", "0.029", c["score"])
    c = CELL[("B3-infraction", "two-unit mean")]
    chk(772, "draws reaching B3-infraction (%)", ["12", "14"], [100 * c["null2_max_share"], 100 * c["null2_max_share_rounding_low"]])
    mult = CH["uniad"]["multiplicity"]
    two = sum(1 for x in mult["cells"] if x["unit"] == "two-unit mean")
    per = {u: sum(1 for x in mult["cells"] if x["unit"] == u) for u in ("F2D_PedestriansOnRoad", "F2D_RightConstruction")}
    chk(779, "comparisons in the family", "16", mult["cells_tested"])
    chk(779, "rows on the two-unit mean; rows per unit", ["eight", "four"],
        ["eight" if two == 8 else str(two), "four" if set(per.values()) == {4} else str(per)])
    chk(781, "bar 0.05/16 (%)", "0.31", 100 * mult["bonferroni_bar"])
    for line, r, printed in ((784, "query-mean", ["0.30", "0.27", "0.34"]), (785, "caption", ["0.33", "0.29", "0.36"])):
        x = CELL[(r, "two-unit mean")]
        chk(line, f"{r} share and sampling interval (%)", printed,
            [100 * x["null2_max_share_rounding_low"]] + [100 * v for v in x["null2_share_ci95"]])
        cond(line, f"{r} sampling interval contains the bar", "contain the bar", str(fmt(x["null2_share_ci95"])),
             x["null2_share_ci95"][0] <= mult["bonferroni_bar"] <= x["null2_share_ci95"][1])
    rc = CELL[("caption", "F2D_RightConstruction")]
    chk(789, "caption PedestriansOnRoad score", "0.11", CELL[("caption", "F2D_PedestriansOnRoad")]["score"])
    chk(791, "caption RightConstruction score; draws reaching (%)", ["0.03", "53", "62"],
        [rc["score"], 100 * rc["null2_max_share"], 100 * rc["null2_max_share_rounding_low"]])
    w = {r: (CELL[(r, "F2D_PedestriansOnRoad")]["score"], CELL[(r, "F2D_RightConstruction")]["score"]) for r in ("query-mean", "img-mean")}
    cond(792, "window-mean views score through RightConstruction", "through RightConstruction", str(w), all(b > a for a, b in w.values()))
    chk(794, "null 3 passes (count)", "four", "four" if sum(x["clears_bar_null3"] for x in mult["cells"]) == 4 else "?")


def closed_loop():
    tag = lambda t: git("for-each-ref", "--format=%(taggerdate:format:%Y-%m-%d)", f"refs/tags/{t}")
    chk(805, "closed-loop-prereg-v1 date", "2026-12-04", tag("closed-loop-prereg-v1"))
    quote(809, "Lane P fine-tunes done by 2026-12-03", "2026-12-03", "docs/STATUS.md", (306, 313), ["2026-12-03 04:40 PT", "Lane P arms A1-A3 assembled (no shortfall) and fine-tuned"])
    chk(813, "closed-loop-freeze-T date", "2026-12-06", tag("closed-loop-freeze-T"))
    quote(813, "Lane T scored on 2026-12-09", "2026-12-09", "docs/JOURNAL.md", 3262, ["2026-12-09 — Lane T scored"])
    quote(826, "discovery pool: 200 routes, seeds 101-103, 518 valid, 162 failing", ["200", "101", "103", "518", "162"],
          "docs/prereg-closed-loop.md", (91, 92), ["200 Fail2Drive routes, seeds 101-103", "518 valid", "162 failing"])
    quote(827, "three largest authorable groups", "three", "docs/prereg-closed-loop.md", (62, 63), ["Rank its modes by number of failing routes", "top K = 3"])
    quote(832, "guard flagged two of three caption specs (Lane P)", "two of the three", "docs/prereg-closed-loop.md", (93, 94), ["flagged modes 1 and", "3"])
    hz = {h["id"]: h for h in load("results/closed-loop/hazard/summary.json")}
    chk(834, "hazard specs flagged among targets 1, 4, 7", "two", "two" if sum(bool(hz[k]["guard_flag"]) for k in ("hazard01", "hazard04", "hazard07")) == 2 else "?")
    quote(835, "34,000 frames, 20% targeted", ["34,000", "20"], "docs/prereg-closed-loop.md", (41, 48), ["20% from the caption", "F = 34,000"])
    chk(842, "targeted share of a batch (1:1 replay x 20%, %)", "10", 100 * 0.5 * 0.2)
    quote(846, "lr 1e-5, 2 epochs, seed 1", ["2", "1"], "docs/prereg-closed-loop.md", (130, 132), ["1e-5 (Lane P), 2 epochs", "seed 1 only"])
    chk(854, "fresh traffic seeds", "15", P["arms"]["A0"]["rollouts"] / P["targeted_routes"])
    chk(857, "targeted routes P, T", ["34", "27"], [P["targeted_routes"], T["targeted_routes"]])
    quote(857, "TF++ targets from 118 failing drives", "118", "docs/prereg-closed-loop.md", 143, ["118 failing rollouts of consensus modes 1-3"])
    quote(862, "Lane T replay 30,535 of 34,000; target 3 1,931 of 2,266", ["30,535", "34,000", "1,931", "2,266"],
          "docs/prereg-closed-loop.md", 51, ["30,535 of 34,000", "1,931 of its 2,266"])
    quote(864, "Lane T learning rate 3e-5", "3", "docs/prereg-closed-loop.md", 130, ["3e-5 (Lane T)"])
    chk(869, "bootstrap draws; alpha", ["10,000", "0.05"], [P["draws"], P["alpha"]])
    a = P["arms"]
    chk(893, "PlanT A2, drives, A0 (%)", ["87.1", "510", "88.0"], [100 * a["A2"]["failure_rate"], a["A2"]["rollouts"], 100 * a["A0"]["failure_rate"]])
    chk(894, "PlanT H1; p", ["+1.0", "-4.1", "8.0", "0.43"], [P["H1"]["estimate"]] + P["H1"]["ci95"] + [P["H1"]["p_one_sided"]])
    cond(898, "no PlanT drive lost", "No drive was lost", f"dropped {P['H1']['dropped_pairs']}, lost {[len(v['lost']) for v in a.values()]}",
         P["H1"]["dropped_pairs"] == 0 and all(not v["lost"] for v in a.values()))
    b = T["arms"]
    chk(900, "TF++ A2, drives, A0 (%)", ["79.8", "405", "87.4"], [100 * b["A2"]["failure_rate"], b["A2"]["rollouts"], 100 * b["A0"]["failure_rate"]])
    chk(901, "TF++ H1; p", ["+7.7", "0.0", "16.3", "0.027"], [T["H1"]["estimate"]] + T["H1"]["ci95"] + [T["H1"]["p_one_sided"]])
    chk(904, "Holm first step level", "0.025", HOLM["T"]["H1_level"])
    cond(904, "Lane T's p is the smaller", "the smaller", f"T {HOLM['T']['H1_p']:.3f}, P {HOLM['P']['H1_p']:.3f}", HOLM["T"]["H1_p"] < HOLM["P"]["H1_p"])
    cond(906, "no TF++ drive lost", "No TF++ drive was lost", f"dropped {T['H1']['dropped_pairs']}", T["H1"]["dropped_pairs"] == 0 and all(not v["lost"] for v in b.values()))
    d = T["descriptive"]
    chk(908, "TF++ A1, A3 (%)", ["81.2", "78.8"], [100 * b["A1"]["failure_rate"], 100 * b["A3"]["failure_rate"]])
    chk(909, "TF++ A0-A1; A0-A3", ["+6.2", "1.0", "12.1", "+8.6", "0.5", "19.0"],
        [d["A1_vs_A0"]["estimate"]] + d["A1_vs_A0"]["ci95"] + [d["A3_vs_A0"]["estimate"]] + d["A3_vs_A0"]["ci95"])
    chk(910, "TF++ A3 - A2", ["-1.0", "-10.9", "6.9"], [T["H2"]["estimate"]] + T["H2"]["ci95"])
    cond(911, "A2 failed slightly more often than A3", "slightly more", f"A2 {100 * b['A2']['failure_rate']:.1f}, A3 {100 * b['A3']['failure_rate']:.1f}",
         b["A2"]["failure_rate"] > b["A3"]["failure_rate"] and "A3 - A2" in T["H2"]["claim"])
    quote(915, "target kinds overlap (Lane T caption, hazard; Lane P caption)", "braking", "docs/prereg-closed-loop.md", (76, 95),
          ["`lead_brake`, `in_lane_obstacle`, `in_lane_obstacle`", "occluded pedestrian crossing", "construction zone",
           "`in_lane_obstacle`, `lead_brake`, `in_lane_obstacle`"])
    pd = P["descriptive"]
    chk(923, "PlanT A1 (%)", "83.7", 100 * a["A1"]["failure_rate"])
    cond(923, "A1 is PlanT's largest drop", "largest", f"A1 {pd['A1_vs_A0']['estimate']:+.1f}, A2 {P['H1']['estimate']:+.1f}, A3 {pd['A3_vs_A0']['estimate']:+.1f}",
         pd["A1_vs_A0"]["estimate"] > max(P["H1"]["estimate"], pd["A3_vs_A0"]["estimate"]))
    chk(925, "PlanT A0-A1", ["+4.3", "-2.2", "12.7"], [pd["A1_vs_A0"]["estimate"]] + pd["A1_vs_A0"]["ci95"])
    inf = a["A0"]["infractions"]
    chk(929, "A0 layout collisions of all infractions", ["581", "821"], [inf["collisions_layout"], sum(inf.values())])
    chk(933, "layout collisions A0, A1, A2, A3", ["581", "579", "627", "664"], [a[k]["infractions"]["collisions_layout"] for k in ("A0", "A1", "A2", "A3")])
    cp, cpf = load("results/closed-loop/checks-P.json"), load("results/closed-loop/checks-P-fixed.json")
    ctf = load("results/closed-loop/checks-T-fixed.json")
    chk(939, "H3 paired drives, routes (both lanes)", ["288", "144"], [cp["H3"]["pairs"], ctf["H3"]["routes"]] if cp["H3"]["pairs"] == ctf["H3"]["pairs"] else [-1, -1])
    chk(940, "PlanT H3 A0 - A2", ["-0.35", "-3.1", "2.4"], [cp["H3"]["estimate"]] + cp["H3"]["ci95"])
    chk(941, "TF++ H3 A0 - A2", ["+2.8", "-4.2", "9.7"], [ctf["H3"]["estimate"]] + ctf["H3"]["ci95"])
    chk(949, "H4 margin", "-2", cp["H4"]["margin"])
    h4 = cp["H4"]
    chk(951, "PlanT H4 first read", ["-0.19", "-2.80", "2.40", "-2.35"], [h4["estimate"]] + h4["ci95"] + [h4["lower95_one_sided"]])
    chk(952, "PlanT H4 routes; one setup failure + 12 without files", ["47", "60", "12"], [h4["routes"], 60, 60 - h4["routes"] - 1])
    f = cpf["H4"]
    chk(953, "PlanT H4 rerun routes", "59", f["routes"])
    chk(954, "PlanT H4 rerun", ["-1.39", "-3.81", "1.01", "-3.42"], [f["estimate"]] + f["ci95"] + [f["lower95_one_sided"]])
    g = ctf["H4"]
    chk(959, "TF++ H4 corrected", ["+1.88", "-1.83", "5.30", "-1.18"], [g["estimate"]] + g["ci95"] + [g["lower95_one_sided"]])
    cond(959, "TF++ non-inferiority holds; PlanT's does not", "holds", f"T {g['non_inferior']}, P {f['non_inferior']}", g["non_inferior"] and not f["non_inferior"])
    chk(965, "PlanT upper end", "8.0", P["H1"]["ci95"][1])
    chk(967, "upper end as a share of A0's failure rate (%)", "9", 100 * P["H1"]["ci95"][1] / (100 * a["A0"]["failure_rate"]))


def discussion():
    ta = load("results/h21/method-search-synthesis-20261214/tally.json")
    chk(997, "tries tallied since j71; points above m23 on the reports' units", ["52", "none"],
        [ta["counts"]["rows"], "none" if ta["counts"]["minus_m23_point_above_0"] == 0 else "some"])
    idx = {}
    for fp in sorted((ROOT / "results/h21").glob("*/rankavg-*-vs-m23.json")):
        for k, v in json.loads(fp.read_text()).get("unit_sets", {}).get("primary", {}).get("rows", {}).items():
            if "minus_m23" in v:
                idx.setdefault(k, v["minus_m23"])
    ids = [r["id"] for r in ta["rows"]]
    pos = [i for i in ids if i in idx and idx[i]["delta"] > 0]
    chk(999, "primary-unit points above m23 among the 52", "two", "two" if len(pos) == 2 and all(i in idx for i in ids) else str(pos))
    cond(999, "both intervals include 0", "both intervals including 0", str({i: fmt(idx[i]["interval"]) for i in pos}),
         all(idx[i]["interval"][0] < 0 < idx[i]["interval"][1] for i in pos))
    man = load("configs/rollout/f2d-test-simlingo.manifest.json")
    pairs = {g: {r["pair"] for r in man if g in r["practice_gaps"]} for g in ("F2D_PedestriansOnRoad", "F2D_RightConstruction")}
    chk(1012, "UniAD unit failing routes; failures", ["27", "837"], [27, CH["uniad"]["null2"]["failing_pool"]])
    chk(1013, "at most 10 route pairs", "10", len(pairs["F2D_PedestriansOnRoad"] | pairs["F2D_RightConstruction"]))
    chk(1015, "activation upper ends on UniAD", ["0.138", "0.160"], [final("query-mean", 0)[2], final("img-mean", 0)[2]])
    ivs = [final(r, c) for r in ROWS8[:7] for c in range(6)]
    chk(1025, "intervals in the final table", "42", len(ivs))
    near = [iv for iv in ivs if (iv[1] > 0 and abs(iv[1] - 0.002) < 1e-9) or (iv[2] < 0 and abs(iv[2] + 0.002) < 1e-9)]
    closest = sorted(min(abs(iv[1]), abs(iv[2])) for iv in ivs if iv[1] > 0 or iv[2] < 0)[:3]
    chk(1026, "intervals excluding 0 by only 0.002 (count)", "two", "two" if len(near) == 2 and closest[2] > 0.002 else str(closest))
    quote(1031, "caption method run once on 200 SimLingo dev routes (H25)", "200", "docs/research/experiments/h24-error-aware-grouping/protocol.md", (3, 17), ["with H25", "H21's 200 routes"])
    chk(1033, "family of comparisons", "16", CH["uniad"]["multiplicity"]["cells_tested"])
    sr = load("results/h21/seed-repeat-inflation/seed-repeat.json")["pools"]["h21b"]["scoring"]
    lo = sr["route"]["rows"]["m23"]["ratio"]["interval"][0]
    chk(1037, "m23 dev three-seed route-counted lower end minus 1", "0.06", lo - 1)
    cond(1037, "pair and scenario counts include 1", "only if routes are counted",
         str([fmt(sr[k]["rows"]["m23"]["ratio"]["interval"]) for k in ("pair", "scenario")]),
         all(sr[k]["rows"]["m23"]["ratio"]["interval"][0] < 1 for k in ("pair", "scenario")))
    quote(1040, "secondary metric on dev pool and H27 only", "dev pool and H27", "results/h21/top10-secondary/report.md", 1, ["H21b and H27"])
    quote(1042, "independent scorer matched one row (B3-infraction, 0.147)", "one row", "results/h21/rescore-final/report.md", (52, 61),
          ["B3-infraction, primary, rank-averaged | 0.147 | 0.1474"])


# ---------------------------------------------------------------- source tags
BARE = {"comparison-table.md": "docs/research/comparison-table.md",
        "VARIANTS.md": "docs/research/experiments/f2d-dev-simlingo/VARIANTS.md",
        "CITATION_AUDIT.md": "upstream-99p/docs/CITATION_AUDIT.md"}
PATH = re.compile(r"(?<![\w/.-])((?:\.\./)?(?:results|docs|research|src|scripts|adapters|configs|tests|upstream-99p|dashboard|figures)/"
                  r"[A-Za-z0-9_.*/{}-]+|\.\./main\.tex|comparison-table\.md|VARIANTS\.md|CITATION_AUDIT\.md)((?::\d+(?:-\d+)?)?)"
                  r"((?:, :\d+(?:-\d+)?)*)")


def off_limits(rel):
    return rel.startswith(("gaps/sealed", "docs/paper")) or "uniad" in rel.lower()


def resolve(p):
    if p == "../main.tex":
        return "docs/mock-paper/main.tex"
    if p.startswith("../figures/"):
        return "docs/mock-paper/" + p[3:]
    return BARE.get(p, p).rstrip(".,;:")


def tag_links():
    out, seen = [], {}
    for i, t in enumerate(TEX[:END], 1):
        if not t.lstrip().startswith("%"):
            continue
        for m in PATH.finditer(t):
            rel = resolve(m.group(1))
            if "{" in rel:
                continue
            lines = [int(x.split("-")[-1]) for x in re.findall(r":(\d+(?:-\d+)?)", m.group(2) + m.group(3))]
            hit = list(ROOT.glob(rel)) if "*" in rel else ([ROOT / rel] if (ROOT / rel).exists() else [])
            n = None
            if hit and not off_limits(rel) and hit[0].is_file() and lines:
                n = len(hit[0].read_text(errors="replace").splitlines())
            bad = [x for x in lines if n is not None and x > n]
            key = (rel, tuple(lines))
            if key in seen:
                continue
            seen[key] = i
            out.append((i, rel, lines, bool(hit), n, bad))
    return out


def flat(t):
    t = t.replace("–", "-").replace("−", "-").replace("“", '"').replace("”", '"').replace("’", "'").replace("'", '"')
    return re.sub(r"[|\s]+", " ", re.sub(r"[^ -~]", "", t).replace("**", ""))


def quoted_drift():
    """Tags that quote words and then name path:line(s); report quotes not found on any named line (+-1)."""
    out = []
    for i, t in enumerate(TEX[:END], 1):
        if not t.lstrip().startswith("%"):
            continue
        for m in re.finditer(r'"([^"]{12,200})"\s*\(([^():,;]+?\.(?:md|json|py|txt)):(\d+(?:-\d+)?)((?:, :\d+(?:-\d+)?)*)', t):
            q, rel = m.group(1), resolve(m.group(2).strip())
            if off_limits(rel) or not (ROOT / rel).is_file():
                continue
            spans = [tuple(int(y) for y in x.split("-")) for x in re.findall(r"\d+(?:-\d+)?", m.group(3) + m.group(4))]
            lines = [flat(x) for x in (ROOT / rel).read_text(errors="replace").splitlines()]
            probe = flat(q).split("...")[0].replace('"', "").strip()[:30]
            near = " ".join(" ".join(lines[max(a - 2, 0):(b[0] if b else a) + 1]) for a, *b in spans).replace('"', "")
            if probe in near:
                continue
            where = [k + 1 for k, x in enumerate(lines) if probe in x.replace('"', "")]
            out.append((i, rel, m.group(3) + m.group(4), q[:50], where[:3]))
    return out


def consistency():
    act = ["query-mean", "img-mean", "m23", "m40", "B7-pool"]
    up = [r for r in act for c in range(3) if final(r, c)[1] > 0]
    cond(982, "no activation row ranks above behaviour on UniAD (final table, three UniAD columns)", "no activation method",
         f"rows with an interval above 0: {up or 'none'}", not up)
    cond(982, "the caption row does (all three UniAD columns)", "ranks above", str([above(final("caption", c)) for c in range(3)]),
         all(above(final("caption", c)) for c in range(3)))
    interim = ["+0.169", "0.208", "+0.062 [0.029", "0.076", "0.005, 0.081"]
    body = " ".join(shown(i, 1) for i in range(61, END) if not TEX[i - 1].lstrip().startswith("%"))
    cond(982, "interim lead did not hold: body prints no interim UniAD number; query-mean's final interval includes 0",
         "no activation method", f"interim numbers in body: {[x for x in interim if x in body] or 'none'}; final {final('query-mean', 0)}",
         not [x for x in interim if x in body] and final("query-mean", 0)[1] < 0 and "did not hold" in MD[34])
    kinds = {"frames": 0, "logs": 0, "activations": 0}
    for t in TEX[432:458]:
        if "&" not in t or t.lstrip().startswith("%") or "Row &" in t:
            continue
        reads = t.split("&")[1] if t.count("&") >= 2 else ""
        if not re.match(r"\s*(\\code\{|m23|m40|B3|B7)", t):
            continue
        k = "frames" if "camera frames" in t else "logs" if ("Logged" in t or "infraction log" in t) else "activations"
        kinds[k] += 1
    chk(344, "Table 1 rows by input: activations, logs, frames", ["Five", "two", "one"],
        ["Five" if kinds["activations"] == 5 else str(kinds), "two" if kinds["logs"] == 2 else "?", "one" if kinds["frames"] == 1 else "?"])
    chk(893, "PlanT drives per arm = 34 routes x 15 seeds", "510", 34 * 15 if P["arms"]["A2"]["rollouts"] == 34 * 15 else -1)
    chk(900, "TF++ drives per arm = 27 routes x 15 seeds", "405", 27 * 15 if T["arms"]["A2"]["rollouts"] == 27 * 15 else -1)


def main():
    for part in (abstract_and_intro, setup, score_and_floors, results_f1, table_uniad, finding2, h27,
                 behaviour_and_chance, closed_loop, discussion, consistency):
        part()
    print("| main.tex line | claim | printed | recomputed or source | verdict |")
    print("|---|---|---|---|---|")
    for line, what, printed, value, v in rows:
        print(f"| {line} | {what} | {printed} | {value} | {v} |")
    n = {k: sum(r[4] == k for r in rows) for k in "SWU"}
    print(f"\n{len(rows)} claims: {n['S']} S, {n['W']} W, {n['U']} U")
    links = tag_links()
    missing = [x for x in links if not x[3]]
    badline = [x for x in links if x[5]]
    print(f"\nsource tags: {len(links)} distinct path references in body tags; {len(missing)} missing; "
          f"{len(badline)} name a line past the file's end")
    for x in missing + badline:
        print("  ", x)
    print("\ntags whose quoted words are not on the named line (line drift, no verdict):")
    for x in quoted_drift():
        print("  ", x)


if __name__ == "__main__":
    main()
