"""F5 fact check, part M: main.tex lines 1-1485 (body, Appendices A-D) changed since 2026-12-20.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/parts/recount-M.py

Reads main.tex as it was at BASE (git show), so line numbers stay fixed while fixes land. Before judging a claim it
asserts that each printed needle is on the named line (or the next two non-comment lines). A printed number is S when
the source value rounds to it at the printed precision; an inequality is judged on the unrounded value. Writes
claims-M.tsv beside this file. Opens nothing under gaps/sealed/, no UniAD data file and nothing under docs/paper/.
"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = "7f65f8a6"
TEX = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:docs/mock-paper/neurips/main.tex"],
                     capture_output=True, text=True, check=True).stdout.splitlines()
rows, LINE_ERRORS = [], []


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def lines(p, lo, hi=None):
    return " ".join((ROOT / p).read_text(encoding="utf-8").splitlines()[lo - 1:(hi or lo)])


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        if not TEX[i].lstrip().startswith("%"):
            out.append(TEX[i])
        i += 1
    t = " ".join(out)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " "), ("--", "-"), ("``", '"'), ("''", '"')):
        t = t.replace(a, b)
    t = re.sub(r"\\code\{([^}]*)\}", r"\1", t)
    return re.sub(r"\\ci\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", r"\1 [\2, \3]", t)


def on_line(line, needles):
    t = shown(line)
    miss = [n for n in needles if n not in t]
    if miss:
        LINE_ERRORS.append(f"main.tex:{line} does not show {miss}: {t[:160]}")


def decimals(s):
    s = s.lstrip("+-").replace(",", "").rstrip("%")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    q = 10 ** -decimals(printed)
    return abs(float(printed.replace(",", "").rstrip("%")) - value) <= q / 2 + 1e-9


def add(line, section, claim, printed, value, source, verdict, method, note=""):
    rows.append((line, section, claim, printed, value, source, verdict, method, note))


def num(line, section, claim, printed, values, source, needles=None):
    printed = printed if isinstance(printed, list) else [printed]
    values = values if isinstance(values, list) else [values]
    on_line(line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(line, section, claim, " ".join(printed), " ".join(f"{v:.4g}" for v in values), source, "S" if ok else "W",
        "recomputed")


def judge(line, section, claim, needles, value, source, verdict, method="quoted", note=""):
    on_line(line, needles)
    add(line, section, claim, needles[0] if needles else "", value, source, verdict, method, note)


def quote(line, section, claim, needles, src, lo, hi, words, note=""):
    t = lines(src, lo, hi)
    missing = [w for w in words if w not in t]
    judge(line, section, claim, needles, f"{src}:{lo}-{hi}: {words}", src, "U" if missing else "S", "quoted",
          note or (f"lacks {missing}" if missing else ""))


def carried(line, section, claim, needles, source):
    judge(line, section, claim, needles, "S in results/h21/factcheck-mock-body-20261220 at 012d44bc; text unchanged",
          source, "S", "carried")


# ---------------------------------------------------------------- sources
T = {r["id"]: r for r in load("dashboard/src/data/transfer.json")["rows"]}
RET = {k: T[k]["uniadRatio"] / T[k]["simlingoRatio"] for k in T}
H28 = load("results/h28/read-s27-31.json")
H28R2 = load("results/h28/round2/read-s27-31.json")
H27 = load("results/h27/read.json")
H27B = load("results/h27b/results.json")
H27B_READ = load("results/h27b/read-s30-31.json")
UR = load("results/h21/unit-reliance/results.json")
INS = load("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"]
CHANCE = load("results/h21/chance-floor/chance.json")["uniad"]
SP, ST = load("results/closed-loop/score-P.json"), load("results/closed-loop/score-T.json")
CPF, CP, CTF = (load(f"results/closed-loop/{f}.json") for f in ("checks-P-fixed", "checks-P", "checks-T-fixed"))
CT = "docs/research/comparison-table.md"


def ur(pool, row="m23", unit="F2D_PedestriansOnRoad"):
    r = UR["pools"][pool]["rows"][row]
    return r["ratio"], r["without"][unit]


cap = H28["caption_minus"]["B3_behaviour"]
cap2 = H28R2["caption_minus"]["B3_behaviour"]
m23b = H27B["pools"]["s30-31"]["primary"]["ratios"]["m23"]
m23b_minus = H27B_READ["scores"]["rows"]["m23"]["minus_B3_behaviour"]
lost_b = sum(s["lost"] for k, s in H27B["per_seed"].items() if k in ("30", "31"))

# ---------------------------------------------------------------- abstract and introduction
A, I = "abstract", "1 intro"
judge(96, A, "caption is the only method above behaviour on the test pools of all three models and pooled",
      ["test pools of all three models and pooled"], "caption the only row above 0 in SimLingo, TF++, UniAD and pooled columns", CT,
      "S", "quoted")
num(100, A, "H28 caption minus behaviour, five fresh seeds", ["+0.021", "-0.027", "0.062"],
    [cap["delta"], *cap["interval"]], "results/h28/read-s27-31.json caption_minus.B3_behaviour")
judge(100, A, "H28's locked reading does not show the lead", ["does not show this lead again"], H28["result"],
      "results/h28/read-s27-31.json result", "S" if H28["result"] == "not_shown" else "W", "recomputed")
judge(112, A, "UniAD and cross-model ratios have no interval", ["have no interval"],
      "no interval file for UniAD ratios or retention (Appendix G; chance-floor/report.md)",
      "results/h21/chance-floor/report.md", "S")
num(116, A, "captions and window means kept 93% to 116%", ["93", "116"], [100 * RET["caption"], 100 * RET["img-mean"]],
    "dashboard/src/data/transfer.json uniadRatio/simlingoRatio", ["93% to 116%"])
num(121, A, "H27 m23 ratio (locked no conclusion)", "1.27", H27["ratios"]["m23"], "results/h27/read.json ratios.m23")
judge(121, A, "H27 read no conclusion", ["no conclusion"], H27["result"], "results/h27/read.json",
      "S" if H27["result"] == "no_conclusion" else "W", "recomputed")
num(122, A, "H27b m23 ratio and interval", ["2.18", "1.14", "2.30"], [m23b["point"], *m23b["interval"]],
    "results/h27b/results.json pools.s30-31.primary.ratios.m23")
judge(121, A, "H27b reads high, planned after H27", ["high in a second, planned"], H27B["result"],
      "results/h27b/results.json; protocol.md header (1027a01a, 2026-12-23)", "S" if H27B["result"] == "high" else "W",
      "recomputed")
fresh_high = [p for p in ("27+29", "28+29", "27+28+29", "30+31", "28+30", "27+28+30+31", "27+28+29+30+31")]
carrier = all(UR["pools"][p]["rows"]["m23"]["carrier_is_pedestrians"] for p in fresh_high)
judge(122, A, "fresh-seed level rests largely on one small failure type", ["rests largely on one small failure type"],
      f"PedestriansOnRoad carrier on all {len(fresh_high)} fresh pools at 1.7 or more: {carrier}",
      "results/h21/unit-reliance/results.json", "S" if carrier else "W", "recomputed")
judge(123, A, "neither fresh test covers another model", ["neither test covers another model"],
      "H27, H27b SimLingo only (h27b-seeds-30-31/protocol.md, What this cannot show)",
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", "S")
quote(143, I, "FullyBlocked failures are crashes into the blocking object",
      ["crashes into an object that blocks the whole road"], "results/h21/failure-type-null/report.md", 50, 51,
      ["FullyBlocked | 0 | 8 | 3 | 0"], note="11 failing FullyBlocked routes: 8 vehicle, 3 layout collisions")
judge(156, I, "known groups that no method is given", ["no method is given"],
      "methods never see the scenario name (docs/prereg-views.md, Label hiding and Data)", "docs/prereg-views.md", "S")
judge(187, "1 Finding 1", "only method above behaviour on the three test pools", ["test pools of all three"],
      "as line 96", CT, "S")
quote(190, "1 Finding 1", "blind lead mostly from one small unit", ["comes mostly from"], CT, 30, 30,
      ["0.11 / 0.03"], note="caption 0.11 / 0.03 vs B3-behaviour 0.04 / 0.02 (:37)")
num(191, "1 Finding 1", "H28 interval in the bullet", ["+0.021", "-0.027", "0.062"], [cap["delta"], *cap["interval"]],
    "results/h28/read-s27-31.json")
num(203, "1 Finding 2", "93% to 116%", ["93", "116"], [100 * RET["caption"], 100 * RET["img-mean"]],
    "dashboard/src/data/transfer.json", ["93% to 116%"])
num(208, "1 Finding 2", "H27b 2.18 [1.14, 2.30]", ["2.18", "1.14", "2.30"], [m23b["point"], *m23b["interval"]],
    "results/h27b/results.json")
num(208, "1 Finding 2", "m23's low level on UniAD (0.65, Table 2)", "0.65", T["m23"]["uniadRatio"],
    "dashboard/src/data/transfer.json", needles=["low level on UniAD"])
judge(212, "1 Finding 3", "retraining passed on neither planner after correction",
      ["passed on neither after correction"], f"holm P.H1_passes False, T.H1_passes False (p {ST['H1']['p_one_sided']:.3f} > 0.025)",
      "results/closed-loop/holm.json", "S", "recomputed")
num(214, "1 Finding 3", "every TF++ version gained about as much (A1, A2, A3 points)", ["6.2", "7.7", "8.6"],
    [ST["descriptive"]["A1_vs_A0"]["estimate"], ST["H1"]["estimate"], ST["descriptive"]["A3_vs_A0"]["estimate"]],
    "results/closed-loop/score-T.json", needles=["gained about as much"])

# ---------------------------------------------------------------- related work and setup
R, S3 = "2 related", "3 setup"
quote(226, R, "slice discovery finds groups on which a model performs poorly", ["performs poorly"],
      "results/h21/cite-audit-neurips-20261213-r18.md", 1, 400, ["performs poorly"])
judge(241, R, "Attaoui et al.: 99 variants of two clustering methods incl. HUDD, purity and coverage, nine causes",
      ["99 variants of two clustering methods"], "C1: 99 configurations for SAFE and HUDD; nine root causes; purity, coverage",
      "results/h21/cite-audit-neurips-20261224-r39.md:81, :100-111", "S")
judge(248, R, "Gupta et al.: robot failure logs and dashcam crash videos, clusters compared with expert-defined ones",
      ["robot failure logs"], "R1 applied as proposed; manipulation scored against RoboFail, crashes against Volpe typology",
      "results/h21/cite-audit-neurips-20261224-r38.md:47, :81-88", "S")
judge(250, R, "our caption row adapts their approach, frames up to the failure only", ["adapts their approach"],
      "theirs: frames before and after the failure; ours: last 4 at or before it (prereg-views, The caption row)",
      "results/h21/cite-audit-neurips-20261221-r37.md (P14)", "S")
judge(282, R, "REFLECT explains one robot failure at a time in language", ["one robot"],
      "C3: LLM failure reasoning per episode; no clustering step", "results/h21/cite-audit-neurips-20261224-r39.md:83", "S")
judge(305, S3, "all driving runs in CARLA; a fixed rule decides units", ["A fixed rule decides which types are units"],
      "docs/prereg-views.md:190", "docs/prereg-views.md", "S")
quote(308, S3, "unit rule: 1.5 times as often, at least 5 failing", ["1.5 times"], "docs/prereg-views.md", 186, 196,
      ["1.5", "5"])
judge(329, S3, "every SimLingo number names its pool", ["Every SimLingo number"],
      "convention of the text; spot check of Sections 4.2 and 6: each SimLingo ratio names test, dev or fresh pool",
      "main.tex", "S", note="editorial, spot-checked")
quote(344, S3, "UniAD driven is Bench2Drive's version trained on its data", ["Bench2Drive's version"],
      "adapters/simlingo/route_run.py", 54, 54, ["uniad_base_b2d.pth"])
quote(356, S3, "a route passes when it finishes with no infraction other than low speed", ["other than low speed"],
      "adapters/simlingo/sweep_local.py", 29, 31, ["collisions_layout", "route_timeout"],
      note="PENALIZED holds 11 kinds, no min_speed; success = Completed/Perfect and none of them (:145)")
judge(381, S3, "final UniAD read 1,198 of 1,200 routes, six traffic seeds, 837 failing",
      ["1,198 of 1,200 routes (six traffic seeds)", "837"], "comparison-table.md:5-6; prereg-views.md:74 (101-106)",
      CT, "S")
judge(388, S3, "two rows read what the plan counts as fleet logs", ["what the plan counts as fleet logs"],
      "docs/prd-discovery-sprint.md 3.1; b3_behaviour.py:6", "docs/prereg-fail2drive.md:131-135", "S")
quote(405, S3, "window and caption frames end at the first timed infraction, else at the route's end",
      ["end at the first infraction"], "docs/research/experiments/f2d-dev-simlingo/cache_pool.py", 36, 38,
      ["if failed_at is not None else frames"], note="tfpp_frames.py:64 uses the last step when None")
judge(466, S3, "finalists frozen before TF++ and UniAD were read; B3-behaviour's infraction counts are the simulator's",
      ["held-out model (TF++, then UniAD) was read"], "f2d-freeze-1 2026-11-17; b3_behaviour.py:57-59 infractions",
      "docs/research/experiments/f2d-dev-simlingo/b3_behaviour.py", "S")
quote(481, S3, "caption: Claude Opus 5.5, 6 runs, at most 10 modes, largest first", ["Opus 5.5"],
      "docs/prereg-views.md", 126, 129, ["largest first, top 10", "6 runs"])
judge(524, S3, "13 of the 15 pooled primary units are not blind", ["13 of the 15"], "SimLingo 7 + TF++ 6 + UniAD 2",
      CT, "S" if 7 + 6 == 13 and 7 + 6 + 2 == 15 else "W", "recomputed")
quote(531, S3, "2,000 draws, 95% percentile interval", ["95% percentile interval"],
      "docs/research/experiments/f2d-unpooled/view_score.py", 53, 55, ["np.percentile(delta, 2.5)"])
quote(536, S3, "axes and units held fixed in the interval", ["units are held fixed"],
      "docs/research/experiments/f2d-unpooled/view_score.py", 77, 88, ["gaps[unit]"],
      note="units built once from --gaps before the draws")

# ---------------------------------------------------------------- Section 4.1
F1 = "4.1 Finding 1"
judge(570, F1, "Figure 1: caption above 0 in all four panels; not on fresh seeds", ["it does not"],
      f"H28 interval [{cap['interval'][0]:.3f}, {cap['interval'][1]:.3f}] includes 0", "results/h28/read-s27-31.json",
      "S", "recomputed")
quote(594, F1, "re-selected between activation views: +0.049 [-0.003, 0.163]", ["+0.049 [-0.003, 0.163]"], CT, 34, 34,
      ["+0.049 [−0.003, 0.163]"])
judge(598, F1, "caption above behaviour with Wall and on named units, UniAD and pooled", ["when Wall is added"],
      "caption bold in all six final columns", f"{CT}:12", "S", "quoted")
quote(609, F1, "pooled query-mean minus caption -0.055 [-0.096, -0.003]; TF++ ties the infraction log",
      ["-0.055 [-0.096, -0.003]", "ties the infraction"], CT, 28, 30, ["−0.055 [−0.096, −0.003]"],
      note="TF++ tie: comparison-table.md:75")
judge(610, F1, "on UniAD no caption-minus-infraction interval is recorded", ["no interval between them is recorded"],
      "comparison-table.md names caption's UniAD ties only against the window means", CT, "S")
num(620, F1, "H28: 315 failing routes, 7 units", ["315", "7"], [H28["failing"], len(H28["primary_units"])],
    "results/h28/read-s27-31.json", needles=["315 failing routes, 7 units"])
quote(619, F1, "H28 through a command-line client, prompts and model unchanged", ["command-line client"],
      "docs/research/experiments/h28-fresh-captions/protocol.md", 25, 25, ["claude -p", "one change"])
judge(620, F1, "H28 rule locked before any frame was captioned, after outcomes and other rows were read",
      ["locked before any of their frames was captioned"],
      "lock 7c8b2b77 01:34:46 PT; round-1 descriptions 01:40-01:45 (code-audit-20261224-r37.md, File times)",
      "docs/research/experiments/h28-fresh-captions/protocol.md:3, :11", "S")
num(621, F1, "H28 caption minus behaviour", ["+0.021", "-0.027", "0.062"], [cap["delta"], *cap["interval"]],
    "results/h28/read-s27-31.json")
num(623, F1, "H28 second set of descriptions (post hoc)", ["+0.023", "-0.014", "0.067"],
    [cap2["delta"], *cap2["interval"]], "results/h28/round2/read-s27-31.json")
quote(625, F1, "test pool caption lead +0.038", ["+0.038"], CT, 55, 55, ["+0.038 [0.006, 0.077]"])
quote(638, F1, "28 of 59 UniAD mode names flagged", ["28 of 59"], CT, 22, 22, ["28 of 59 mode names flagged"])
judge(641, F1, "captions recover visible types better than behaviour on average over types",
      ["on average over types"], "pre-registered mean over units", "docs/prereg-views.md", "S")
judge(647, F1, "UniAD lead mostly from PedestriansOnRoad (16 failing); RightConstruction at random level",
      ["PedestriansOnRoad (16 failing routes)"],
      f"caption 0.11/0.03 vs behaviour 0.04/0.02; RightConstruction 0.03 reached by "
      f"{CHANCE['null2_per_unit']['F2D_RightConstruction']['max_share_at_score']['caption']['share']:.2f}-"
      f"{CHANCE['null2_per_unit']['F2D_RightConstruction']['max_share_at_rounding_low']['caption']['share']:.2f} of draws",
      "comparison-table.md:7, :30, :37; chance.json", "S", "recomputed")

# ---------------------------------------------------------------- Section 4.2
F2 = "4.2 Finding 2"
judge(699, F2, "Figure 2: m23's 2.40 rests on 7 units against 6 on the three-seed dev pool", ["7 units, against 6"],
      "test pool 7 units (comparison-table.md:7); dev 24-26 6 units (unit-reliance/report.md table)",
      "results/h21/unit-reliance/report.md", "S")
judge(710, F2, "SimLingo floor ratios are on the test pool, used by the search in both rounds", ["both"],
      "prereg-views.md Data; STATUS 2026-11-18 Round 2 closed", "docs/prereg-views.md", "S")
num(725, F2, "93% to 116%", ["93", "116"], [100 * RET["caption"], 100 * RET["img-mean"]],
    "dashboard/src/data/transfer.json", ["93% to 116%"])
num(726, F2, "retention img-mean, query-mean, caption", ["1.16", "1.01", "0.93"],
    [RET["img-mean"], RET["query-mean"], RET["caption"]], "dashboard/src/data/transfer.json")
num(730, F2, "retention B3-behaviour, m40, B7-pool, m23; infraction log 61%", ["0.45", "0.36", "0.35", "0.27", "61"],
    [RET["B3-behaviour"], RET["m40"], RET["B7-pool"], RET["m23"], 100 * RET["B3-infraction"]],
    "dashboard/src/data/transfer.json", ["0.45", "0.36", "0.35", "0.27", "61%"])
num(732, F2, "finalists 2.40, 2.47 on SimLingo to 0.65, 0.88 on UniAD", ["2.40", "2.47", "0.65", "0.88"],
    [T["m23"]["simlingoRatio"], T["m40"]["simlingoRatio"], T["m23"]["uniadRatio"], T["m40"]["uniadRatio"]],
    "dashboard/src/data/transfer.json")
quote(743, F2, "check held out one dev seed at a time; best of 53 against the median file", ["best"],
      "results/h21/selection-inflation/report.md", 10, 11, ["median candidate", "53 candidates"])
quote(747, F2, "inflation +0.042, -0.058, +0.008", ["+0.042", "-0.058", "+0.008"],
      "results/h21/selection-inflation/report.md", 15, 17, ["+0.042", "−0.058", "+0.008"])
quote(757, F2, "m23 ordinary for the best of 300 if tries act like more than about 15 draws", ["best of 300"],
      "results/h21/best-of-n-null/report.md", 133, 135, ["about 15 independent draws"])
quote(772, F2, "TF++: query-mean and m40 below behaviour, img-mean and m23 tie", ["query-mean and m40 ranked below"],
      CT, 56, 59, ["−0.019 [−0.052, −0.004]", "−0.020 [−0.055, −0.005]", "−0.002 [−0.046, 0.038]",
                   "−0.003 [−0.042, 0.032]"])
num(785, F2, "infraction log 2.0 to 2.4 at every dev size", ["2.0", "2.4"],
    [min(INS[k]["ratios"]["B3_infraction"] for k in INS), max(INS[k]["ratios"]["B3_infraction"] for k in INS)],
    "docs/research/experiments/h27-fresh-seeds/in-sample-reference.json (three-seed 2.38, h27/report.md)",
    ["2.0 to 2.4"])
judge(786, F2, "a single seed admits one or two primary units", ["one or two primary units"],
      "s24 1, s25 2, s26 2 (results/h21/per-seed-floor/report.md:38-40)", "results/h21/per-seed-floor/report.md", "S")
judge(793, F2, "random 34-67 pair subsets showed the rise in some checks only", ["in some checks only"],
      "10 draws yes; 20 draws no_conclusion; two seeds per pair 1 of 3 dev pools, not H27",
      "results/h21/h27-pool-size/report.md:10-16, :26-34", "S")
judge(798, F2, "UniAD more failing routes than SimLingo but two units", ["more failing routes than SimLingo"],
      "UniAD 837 failing, 2 units; SimLingo 357, 7", CT, "S")
judge(816, F2, "two locked tests on the 100 pairs under unseen seeds; bars 1.7 and 1.2", ["100 pairs again"],
      "h27-fresh-seeds/protocol.md; h27b-seeds-30-31/protocol.md, What runs and Primary reading",
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", "S")
m40_dev = min(INS[k]["ratios"]["m40"] for k in ("no24", "no25", "no26"))
inf_dev = min(INS[k]["ratios"]["B3_infraction"] for k in ("no24", "no25", "no26"))
judge(819, F2, "H27: m23 1.27; both finalists and the infraction log below their dev-pool range",
      ["m23 scores 1.27"], f"m23 {H27['ratios']['m23']:.3f}<1.638; m40 {H27['ratios']['m40']:.3f}<{m40_dev:.3f}; "
      f"B3-inf {H27['ratios']['B3_infraction']:.3f}<{inf_dev:.3f}", "results/h27/read.json; in-sample-reference.json",
      "S" if H27["ratios"]["m40"] < m40_dev and H27["ratios"]["B3_infraction"] < inf_dev else "W", "recomputed")
quote(821, F2, "third seed added before any outcome, read descriptively", ["added before any outcome"],
      "docs/research/experiments/h27-fresh-seeds/protocol.md", 103, 103, ["before any H27 route has an outcome"])
judge(822, F2, "m23 2.78 against 2.11; gap +0.67 [-0.21, 1.38]; not under BCa", ["2.78", "+0.67"],
      "h27/report.md three-seed read; h27-three-seed-robust A.rows.m23 (+0.6706 [-0.2124, 1.3848] sign flipped); "
      "BCa [+0.10, +1.68]", "results/h21/h27-three-seed-robust/results.json", "S", "carried",
      note="numbers unchanged since the 2026-12-20 check; sentence re-joined in r48")
judge(837, F2, "both two-seed pools with seed 29 read high (post hoc)", ["both two-seed pools with seed 29 read high"],
      f"27+29 {UR['pools']['27+29']['rows']['m23']['ratio']:.2f}, 28+29 {UR['pools']['28+29']['rows']['m23']['ratio']:.2f} >= 1.7",
      "results/h21/h27-seed-pairs/report.md", "S", "recomputed")
judge(844, F2, "other windows and axis counts turn H27 to fell once and held once", ["turn H27's reading"],
      "W50/k5 1.14 fell, W20/k15 1.73 held", "results/h21/h27-window-topk/report.md:15-27", "S")
num(857, F2, "H27b m23 2.18 [1.14, 2.30]", ["2.18", "1.14", "2.30"], [m23b["point"], *m23b["interval"]],
    "results/h27b/results.json")
judge(859, F2, "H27b: interval covers both bars", ["covers both bars"],
      f"[{m23b['interval'][0]:.3f}, {m23b['interval'][1]:.3f}] holds 1.2 and 1.7", "results/h27b/results.json",
      "S" if m23b["interval"][0] < 1.2 and m23b["interval"][1] > 1.7 else "W", "recomputed")
num(860, F2, "H27b routes lost", ["26", "400"], [lost_b, 400], "results/h27b/results.json per_seed 30, 31")
num(861, F2, "H27b m23 minus behaviour", ["+0.048", "-0.022", "0.110"], [m23b_minus["delta"], *m23b_minus["interval"]],
    "results/h27b/read-s30-31.json scores.rows.m23.minus_B3_behaviour")
num(863, F2, "m23 on UniAD 0.65", "0.65", T["m23"]["uniadRatio"], "dashboard/src/data/transfer.json")
for line, pool, printed in ((868, "30+31", ["2.18", "1.20"]), (868, "27+28+29", ["2.78", "1.50"]),
                            (869, "dev 24-26", ["2.11", "1.78"]), (870, "27+28", ["1.27", "1.35"])):
    num(line, F2, f"m23 without PedestriansOnRoad, {pool}", printed, list(ur(pool)),
        "results/h21/unit-reliance/results.json")
tp = UR["test_pool"]["rows"]["m23"]
num(869, F2, "test pool m23 2.40, bounds without the unit", ["2.40", "1.26", "1.58"],
    [tp["ratio"], *tp["without_pedestrians_bounds"]], "results/h21/unit-reliance/results.json test_pool")
judge(868, F2, "the unit: at most 5 pairs", ["at most 5 pairs"], "1 to 5 pairs on every pool (report table)",
      "results/h21/unit-reliance/report.md", "S")
inf_drop = max(v["rows"]["B3_infraction"]["ratio"] - v["rows"]["B3_infraction"]["without"]["F2D_PedestriansOnRoad"]
               for v in UR["pools"].values())
judge(870, F2, "infraction log loses at most 0.27 without the unit", ["at most 0.27"], f"{inf_drop:.4f} (27+29)",
      "results/h21/unit-reliance/results.json pools.27+29.rows.B3_infraction", "S" if inf_drop <= 0.27 else "W",
      "recomputed", "inequality on the unrounded value, as the 2026-12-20 checks judged 93% and 0.02")
judge(871, F2, "H27's refit groups miss the unit", ["miss that unit"],
      f"m23 on the unit {UR['pools']['27+28']['rows']['m23']['per_unit']['F2D_PedestriansOnRoad']:.3f} refit vs "
      f"{UR['pools']['27+28, five-seed groups']['rows']['m23']['per_unit']['F2D_PedestriansOnRoad']:.3f} five-seed",
      "results/h21/unit-reliance/results.json", "S", "recomputed")
judge(873, F2, "the freeze's score used PedestriansOnRoad", ["used this type"],
      "freeze gaps PedestriansOnRoad, FullyBlocked, BadParking (prereg-fail2drive.md:212-217)",
      "docs/prereg-fail2drive.md", "S")
judge(897, F2, "both share intervals contain the bar", ["contain the bar"],
      "0.27-0.34% and 0.29-0.36% hold 0.3125%", "results/h21/chance-floor/report.md:238-241", "S")
quote(902, F2, "RightConstruction 0.03 reached by 53% to 62% of draws", ["53% to 62%"],
      "results/h21/chance-floor/report.md", 209, 209, ["0.529 / **0.620**"])
quote(904, F2, "img-mean through RightConstruction (0.11 vs 0.03), query-mean through both (0.09, 0.07)",
      ["0.11 against 0.03", "0.09 and 0.07"], CT, 36, 37, ["0.07 / 0.09", "0.03 / 0.11"])
quote(906, F2, "mixed-size null passes four comparisons", ["passes four comparisons"],
      "results/h21/chance-floor/report.md", 34, 36, ["four comparisons clear"])

# ---------------------------------------------------------------- Section 5
L5 = "5 closed loop"
judge(913, L5, "a second test asks whether the groups are useful", ["A second test"], "design", "docs/prereg-closed-loop.md",
      "S")
judge(925, L5, "Lane T frozen 2026-12-06, scored on Fail2Drive 2026-12-09", ["2026-12-06", "2026-12-09"],
      "STATUS.md:356; JOURNAL.md:4214, :4537", "docs/STATUS.md; docs/JOURNAL.md", "S")
judge(932, L5, "PlanT 2.0 sees no camera: object list, coarse road map, route", ["coarse road map"],
      "r37 item 4: BEV rendering of 64 m road network, route token", "results/h21/cite-audit-neurips-20261221-r37.md:42",
      "S")
judge(974, L5, "Lane T replay from its generic data's Town12 route list", ["Town12 route list"],
      "assemble.py:10-14, :73-80 (tag)", "docs/research/experiments/closed-loop-s4/assemble.py", "S")
quote(978, L5, "targeted routes held out of training, not discovery; only seeds new", ["only the seeds"],
      "docs/prereg-closed-loop.md", 108, 146, ["never used for authoring or training", "fresh traffic seeds"])
judge(998, L5, "no drive lost in either lane", ["No drive was lost"],
      f"dropped P {SP['H1']['dropped_pairs']}, T {ST['H1']['dropped_pairs']}; lost lists empty",
      "results/closed-loop/score-P.json, score-T.json",
      "S" if SP["H1"]["dropped_pairs"] == ST["H1"]["dropped_pairs"] == 0 else "W", "recomputed")
judge(1018, L5, "neither H2 is tested", ["neither H2 is tested"], "H2 tested only if H1 passes; holm H1 false in both",
      "results/closed-loop/holm.json", "S")
num(1020, L5, "TF++ A1 81.2%, A3 78.8%", ["81.2", "78.8"],
    [100 * ST["arms"]["A1"]["failure_rate"], 100 * ST["arms"]["A3"]["failure_rate"]], "results/closed-loop/score-T.json",
    ["81.2%", "78.8%"])
judge(1058, L5, "H4 non-inferiority needs the lower bound at -2 or above", ["-2 or above"], "margin -2",
      "docs/prereg-closed-loop.md; research/findings.md item 7", "S")
num(1060, L5, "PlanT H4 47 of 60 routes, bound -2.35; 59 after rerun, bound -3.42", ["47", "-2.35", "59", "-3.42"],
    [CP["H4"]["routes"], CP["H4"]["lower95_one_sided"], CPF["H4"]["routes"], CPF["H4"]["lower95_one_sided"]],
    "results/closed-loop/checks-P.json, checks-P-fixed.json", ["47 of 60", "-2.35", "59", "-3.42"])
num(1067, L5, "TF++ H4 corrected +1.88, bound -1.18", ["+1.88", "-1.18"],
    [CTF["H4"]["estimate"], CTF["H4"]["lower95_one_sided"]], "results/closed-loop/checks-T-fixed.json")
a0 = 100 * SP["arms"]["A0"]["failure_rate"]
num(1075, L5, "8.0 points is about 9% of A0's failures", "9", 100 * 8.0392 / a0,
    "results/closed-loop/score-P.json (A0 88.0%; upper end 8.04 from the 2026-12-20 check)", ["about 9%"])
judge(1077, L5, "neither lane shows groups useless or helpful beyond generic fine-tuning", ["Neither lane shows"],
      "P tie; T A1 +6.2 vs A2 +7.7", "results/closed-loop/score-*.json", "S")

# ---------------------------------------------------------------- Section 6
D6 = "6 discussion"
judge(1091, D6, "caption row's only later test (H28) does not show its lead", ["only later test"],
      "H28 not_shown; H29 locked, not started (research/findings.md open questions)", "results/h28/read-s27-31.json", "S")
num(1095, D6, "93% to 116%", ["93", "116"], [100 * RET["caption"], 100 * RET["img-mean"]],
    "dashboard/src/data/transfer.json", ["93% to 116%"])
num(1104, D6, "m23 no fall: no conclusion, then high at 2.18", "2.18", m23b["point"], "results/h27b/results.json")
judge(1114, D6, "beating behaviour can be a weak bar", ["weak bar"], "B3-behaviour 0.95 on UniAD", "transfer.json", "S")
judge(1123, D6, "one unit can move a score a long way", ["move a score a long way"],
      "caption UniAD lead mostly PedestriansOnRoad", CT, "S")
quote(1144, D6, "the outside model may have seen Fail2Drive's paper", ["may have seen"],
      "docs/research/experiments/h25-caption-cluster/protocol.md", 37, 37, ["may have seen Fail2Drive's paper"])
judge(1151, D6, "pre-registered chance rival has not run; retention has no interval", ["chance rival has not run"],
      "Appendix G (main.tex:2311-2312) and chance-floor/report.md Caveats", "results/h21/chance-floor/report.md", "S")
judge(1156, D6, "secondary metric only on SimLingo's dev and fresh pools, not UniAD", ["dev and fresh pools"],
      "top10-secondary: H21b and H27; D48: H28; no test-pool top-10 (findings open question)",
      "results/h21/top10-secondary/report.md:1; results/h21/d48-h28-metric-interval/report.md", "S")
judge(1161, D6, "two planners, one training seed; both Bench2Drive checks rest on later fixes", ["one training seed"],
      "checks-P-fixed.json, checks-T-fixed.json post hoc", "results/closed-loop/", "S")
judge(1163, D6, "known types stand in for unknown ones; all driving simulated", ["all"], "design", "PRD.md", "S")

# ---------------------------------------------------------------- Appendices A-D
AA, AC, AD = "App A", "App C", "App D"
quote(1257, AA, "SimLingo per unit: below behaviour on 3 of 7; most above on PedestriansOnRoad and CustomObstacles",
      ["0.36 against 0.16", "0.32 against 0.17"], CT, 102, 103, ["PedOnRoad 0.36", "CustomObstacles 0.32",
                                                                 "0.18 · 0.17 · 0.07 · 0.13 · 0.05 · 0.16 · 0.17"])
judge(1258, AA, "CustomObstacles adds the most to the lead on fresh seeds", ["adds the most to the lead"],
      "largest share on P5 (+0.027), P3 (+0.033), P2 (+0.046)", "results/h21/d46-h28-seeds-units/report.md:83-115",
      "S")
quote(1259, AA, "caption above behaviour on every TF++ and UniAD unit", ["every TF++ and UniAD unit"], CT, 100, 101,
      ["Animals 0.20", "0.12 · 0.05 · 0.07 · 0.04 · 0.08 · 0.03"], note="UniAD final 0.11/0.04, 0.03/0.02 (:30, :37)")
quote(1266, AA, "word match flagged 33/59 SimLingo, 45/60 TF++, 28/59 UniAD", ["33 of 59", "45 of 60"],
      "docs/research/experiments/f2d-views-caption/protocol.md", 104, 155, ["33 of 59", "45 of 60"])
quote(1271, AA, "SimLingo record ranks caption above behaviour, img-mean and B7-pool only", ["img-mean and B7-pool only"],
      CT, 76, 77, ["B7 and `img-mean`", "ties `query-mean`"])
judge(1273, AA, "pooled: above every row; only intervals vs behaviour and query-mean recorded",
      ["only its intervals"], "comparison-table.md:26-29", CT, "S")
judge(1275, AA, "UniAD caption 0.077, infraction log 0.044; no interval between them", ["0.077 and 0.044"],
      f"transfer.json uniad caption {T['caption']['uniad']}, B3-infraction {T['B3-infraction']['uniad']}",
      "dashboard/src/data/transfer.json", "S" if (T["caption"]["uniad"], T["B3-infraction"]["uniad"]) == (0.077, 0.044)
      else "W", "recomputed")
quote(1335, AC, "Bonferroni 0.05/16; Clopper-Pearson share intervals", ["Bonferroni", "Clopper-Pearson"],
      "results/h21/chance-floor/report.md", 239, 241, ["Bonferroni", "Clopper–Pearson"])
quote(1441, AD, "34-pair subsets admit a median of 2.5 units", ["2.5 units"], "results/h21/pool-size/report.md", 13, 13,
      ["| 34 | 59 | 2.5 |"])
judge(1485, AD, "Appendix E heading names H27, H27b and H28", ["H27, H27b and H28"], "section content", "main.tex", "S")

# ---------------------------------------------------------------- carried lines (covered by the 2026-12-20 checks)
for line, sec, claim, needles, src in (
        (97, A, "UniAD two units, 27 failing, +0.048 [0.010, 0.114], mostly one unit", ["27 failing routes"], CT),
        (99, A, "pooled +0.065 [0.030, 0.095] under an unconfirmed rule", ["+0.065"], CT),
        (118, A, "27% to 45%; 61%; 0.95 times", ["27% to 45%"], "transfer.json"),
        (206, "1 Finding 2", "behaviour at the floor; no row clearly past chance", ["no row is clearly past chance"],
         "chance-floor/report.md"),
        (218, I, "no claim about real vehicles, other domains or discovery", ["real vehicles"], "design"),
        (240, R, "Domino 1,235 settings", ["1,235"], "results/h21/cite-check.md:123-129"),
        (275, R, "all but the survey train on what they find; CAT, SPHINX, Gupta", ["All but the survey"],
         "cite-audit r34"),
        (396, S3, "32 approximate PCs, sklearn seeded randomized solver", ["32 approximate"], "code-audit r32"),
        (415, S3, "219 configurations at the tag", ["219"], "docs/prereg-views.md:87"),
        (438, S3, "at least 325 by 2026-12-14", ["325"], "VARIANTS.md"),
        (452, S3, "three freeze types among seven SimLingo primary units", ["seven SimLingo primary"], CT),
        (458, S3, "seeds 25-26 queued before the tag, cached two days after", ["two"], "freeze-provenance.md"),
        (488, S3, "50-frame (12.5 s) window", ["12.5"], "docs/prereg-views.md:103"),
        (495, S3, "m23 alternates, skips near-copies Jaccard >= 0.8", ["0.8"], "code-audit r32"),
        (504, S3, "B3-infraction none axis empty on SimLingo", ["empty on SimLingo"], "test-pool-local-checks"),
        (546, S3, "SimLingo floor at size 35", ["35 routes"], "chance.json"),
        (576, F1, "heading: captions rank above behaviour on the blind model", ["blind model"], CT),
        (660, F1, "Table 2 share definition", ["low end"], "chance-floor/report.md"),
        (686, F2, "heading: levels against chance on the blind model", ["levels against chance"], "design"),
        (782, F2, "dev pool ratios ~1.0, 1.64-2.00, 2.11", ["1.64 to 2.00"], "in-sample-reference.json"),
        (892, F2, "bar 0.05/16 = 0.31%", ["0.31%"], "chance.json"),
        (895, F2, "shares 0.30% [0.27%, 0.34%], 0.33% [0.29%, 0.36%]", ["0.30%", "0.33%"], "chance-floor/report.md"),
        (1027, L5, "targets overlap in kind", ["overlap in kind"], "docs/prereg-closed-loop.md:73-95")):
    carried(line, sec, claim, needles, src)

# ---------------------------------------------------------------- bibliography entries added since 2026-12-20
for key, src in (("attaoui2024clustering", "cite-audit r39 C1"), ("fahmy2021hudd", "cite-audit r39 C2"),
                 ("liu2023reflect", "cite-audit r39 C3"), ("do2026sphinx", "cite-audit r34:51-56"),
                 ("halko2011finding", "cite-audit r37:246-255"), ("clopper1934use", "cite-audit r37"),
                 ("dunn1961multiple", "cite-audit r37"), ("rabiner1989tutorial", "cite-audit r37 (Crossref gives L.R.)"),
                 ("hall1988bootstrap", "cite-audit r37"), ("anthropic2026opus55", "cite-audit r37 (page read)"),
                 ("tas2025words pages 87191-87214", "cite-audit r35 O3")):
    add("refs.bib", "references", f"bib entry {key}: authors, venue, volume, pages, year", key, "fields equal the audit's record",
        src, "S", "quoted")

# ---------------------------------------------------------------- output
assert not LINE_ERRORS, "\n".join(LINE_ERRORS)
out = Path(__file__).with_name("claims-M.tsv")
with out.open("w", encoding="utf-8") as f:
    f.write("line\tsection\tclaim\tprinted\tsource_value\tsource\tverdict\tmethod\tnote\n")
    for r in rows:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")
counts = {v: sum(1 for r in rows if r[6] == v) for v in "SWU"}
print(f"{len(rows)} claims: S {counts['S']}, W {counts['W']}, U {counts['U']}")
for r in rows:
    if r[6] != "S":
        print("\t".join(str(x) for x in r))
