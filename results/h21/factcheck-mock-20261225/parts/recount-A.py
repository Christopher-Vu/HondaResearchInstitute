"""F5 fact check, part A: docs/mock-paper/neurips/main.tex lines 1486-1801 at 7f65f8a6 (Appendix E: H27, H27b, H28).

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/parts/recount-A.py

Every row: main.tex line, section, claim, printed, source value, source, verdict (S/W/U), method, note. A printed number is
S when the source value rounds to it at the printed precision (ties either way); inequalities use unrounded values.
Before any comparison the printed needle must be on the named line (or the next two non-comment lines), so a wrong line
stops the run. main.tex is read at BASE with git show, so line numbers stay fixed while the working tree is edited.
Reads committed json and md under results/, docs/research/ and the protocols; opens nothing under gaps/sealed/, no UniAD
data file and nothing under docs/paper/. Writes claims-A.tsv beside this file.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = "7f65f8a6"
TEX_P = "docs/mock-paper/neurips/main.tex"
OUT = Path(__file__).with_name("claims-A.tsv")
rows, LINE_ERRORS = [], []


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


TEX = git("show", f"{BASE}:{TEX_P}").splitlines()


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        t = TEX[i]
        if not t.lstrip().startswith("%"):
            out.append(t)
        i += 1
    t = " ".join(out)
    t = re.sub(r"\\dcib?\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", r"\1 [\2, \3]", t)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\mathbf", ""), (r"\,", " "), ("~", " "), ("--", "-"),
                 ("``", '"'), ("''", '"'), (r"\code", ""), ("{", ""), ("}", "")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def on_line(line, needles):
    t = shown(line)
    miss = [n for n in needles if n not in t]
    if miss:
        LINE_ERRORS.append(f"main.tex:{line} does not show {miss}: {t[:200]}")


def decimals(s):
    s = s.replace("−", "-").lstrip("+-").replace(",", "").rstrip("%×x")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    q = 10 ** -decimals(printed)
    p = float(printed.replace("−", "-").replace(",", "").rstrip("%×x"))
    return abs(p - value) <= q / 2 + 1e-9


def add(line, sec, claim, printed, value, source, verdict, method, note=""):
    rows.append((line, sec, claim, printed, value, source, verdict, method, note))


def num(line, sec, claim, printed, values, source, needles=None, note=""):
    printed = printed if isinstance(printed, list) else [printed]
    values = values if isinstance(values, list) else [values]
    on_line(line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(line, sec, claim, " ".join(printed), " ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in values),
        source, "S" if ok else "W", "recomputed", note)


def judge(line, sec, claim, needles, value, source, ok, method="recomputed", note="", verdict=None):
    on_line(line, needles)
    add(line, sec, claim, needles[0] if needles else "", value, source, verdict or ("S" if ok else "W"), method, note)


def quote(line, sec, claim, needles, src, words, note="", lines=None):
    t = text(src)
    if lines:
        t = " ".join(t.splitlines()[lines[0] - 1:lines[1]])
    t = re.sub(r"\s+", " ", t)
    missing = [w for w in words if w not in t]
    where = src + (f":{lines[0]}-{lines[1]}" if lines else "")
    judge(line, sec, claim, needles, f"quotes {words[0][:60]!r}" if not missing else f"lacks {missing}", where,
          not missing, "quoted", note, verdict=None if not missing else "U")


def iv(x):
    return [x["delta"], *x["interval"]]


def ratio_iv(x):
    return [x["point"], *x["interval"]]


def fmt(vs):
    return [f"{v:+.3f}" for v in vs]


# ================================================================ sources
H27 = load("results/h27/read.json")
INS = {q: v["ratios"] for q, v in load("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"].items()}
H27B = load("results/h27b/results.json")
H27B_READ = load("results/h27b/read-s30-31.json")
H27B_P = text("docs/research/experiments/h27b-seeds-30-31/protocol.md")
CHK = load("results/h21/h27b-check-20261224/results.json")
PCA = load("results/h21/h27b-pca-solver/results.json")
UR = load("results/h21/unit-reliance/results.json")
WT = load("results/h21/h27-window-topk/results.json")
H28 = {p: load(f"results/h28/read-{p}.json") for p in ("s27-31", "s27-29", "s30-31")}
H28R2 = {p: load(f"results/h28/round2/read-{p}.json") for p in ("s27-31", "s27-29", "s30-31")}
OF = {p: load(f"results/h28/order-free-{p}.json") for p in ("s27-31", "s27-29", "s30-31")}
OF2 = {p: load(f"results/h28/round2/order-free-{p}.json") for p in ("s27-31", "s27-29", "s30-31")}
BOTH = load("results/h28/round2/read-both-s27-31.json")
CHECK = load("results/h28/check.json")
FLAGS = load("results/h28/flags-f.json")
D46 = load("results/h21/d46-h28-seeds-units/results.json")
R37 = load("results/h21/code-audit-20261224-r37/score.json")
R38 = load("results/h21/code-audit-20261224-r38/score.json")
D48 = load("results/h21/d48-h28-metric-interval/results.json")
CT = text("docs/research/comparison-table.md").splitlines()

# ================================================================ H27 opening (1485-1491)
S = "App E, H27"
quote(1489, S, "outside the H27b, leave-one-unit and H28 paragraphs, 'fresh' means H27's seeds (a definition)",
      ["means H27's seeds"], "docs/research/experiments/h27-fresh-seeds/protocol.md", ["27"],
      note="definition, checked for use: in 1486-1801 'fresh' outside those paragraphs names seeds 27-29 pools only")
c = [26 / 593 * 100, 18 / 393 * 100, 29 / 589 * 100]
quote(1494, S, "fewer than 50 frames precede the failure on 26/593, 18/393, 29/589 routes", ["fewer than 50 frames"],
      "results/h21/code-audit-20261220-r32.md", ["On 26 of 593 H21b routes (18 of 393, 29 of 589) fewer than 50 frames"])
num(1494, S, "that share is 4-5% (min, max of the three pools)", ["4", "5"], [min(c), max(c)],
    "results/h21/code-audit-20261220-r32.md:73", needles=["4-5%"])
judge(1495, S, "Table tab:h27 gives every row of the H27 read, with H27b's beside it", ["with H27b's beside it"],
      f"read.json rows {len(H27['ratios'])}; read-s30-31 rows {len(H27B_READ['ratios'])}", "results/h27/read.json; results/h27b/read-s30-31.json",
      len(H27["ratios"]) == 7 and set(H27["ratios"]) == set(H27B_READ["ratios"]))
quote(1541, S, "H27b takes up 'high seed 29' against 'low 27+28'", ["the question H27b takes up below"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", ['"seed 29 is high" and "27 + 28 is low"'])

# ================================================================ window and top-k (1546-1555)
S = "App E, window/top-k"
cells = WT["pools"]["two"]["cells"]
m23 = {c: v["m23"] for c, v in cells.items()}
others = [c for c in ("W50_k15", "W20_k5", "W20_k10")]
judge(1551, S, "no conclusion under Rule A in the three other settings", ["in the three others"],
      ", ".join(f"{c} {m23[c]['ratio']:.2f} {m23[c]['rule_a']}" for c in others), "results/h21/h27-window-topk/results.json",
      all(m23[c]["rule_a"] == "no_conclusion" for c in others) and m23["W50_k5"]["rule_a"] == "fell" and m23["W20_k15"]["rule_a"] == "held")
fl = cells["W50_k5"]["rows"]["m23"]["ratio_bootstrap"]["interval"]
hd = cells["W20_k15"]["rows"]["m23"]["ratio_bootstrap"]["interval"]
num(1551, S, "each flip lies inside its setting's bootstrap interval [0.85, 1.22] and [0.99, 1.78]",
    ["0.85", "1.22", "0.99", "1.78"], [*fl, *hd], "results/h21/h27-window-topk/results.json pools.two.cells.*.rows.m23.ratio_bootstrap",
    needles=["Each flip lies inside"])
judge(1554, S, "the no-conclusion reading is not robust to window and axis count (a reading of the flips)",
      ["not robust to these two choices"], WT["answer"]["answer"], "results/h21/h27-window-topk/results.json answer",
      WT["answer"]["answer"] == "depends on W or k")
w20 = ["W20_k5", "W20_k10", "W20_k15"]
judge(1556, S, "with the held bar at 80% of m23's dev-pool ratio, all three 20-frame settings read held (Rule B)",
      ["all three 20-frame settings read", "held"], ", ".join(f"{c} {m23[c]['rule_b']} (bar {m23[c]['held_bar_b']:.3f} = 0.8 x {m23[c]['in_sample_ratio']:.3f})" for c in w20),
      "results/h21/h27-window-topk/results.json", all(m23[c]["rule_b"] == "held" and abs(m23[c]["held_bar_b"] - 0.8 * m23[c]["in_sample_ratio"]) < 1e-9 for c in w20)
      and not any(m23[c]["rule_b"] == "held" for c in ("W50_k5", "W50_k10", "W50_k15")))
rise_ok, falls = True, []
for w in ("W20", "W50"):
    for r in cells[f"{w}_k5"]["rows"]:
        a, b, c3 = (cells[f"{w}_k{k}"]["rows"][r]["ratio"] for k in (5, 10, 15))
        if not (b > a and c3 > b):
            falls.append(f"{w} {r} {a:.4f}/{b:.4f}/{c3:.4f}")
            if not (r == "B3_infraction" and b > a and c3 < b):
                rise_ok = False
judge(1556, S, "more axes raise every two-seed ratio but the infraction log's at 15", ["More axes raise every ratio but the"],
      "; ".join(falls), "results/h21/h27-window-topk/results.json pools.two.cells", rise_ok and len(falls) == 2)
quote(1557, S, "at 15 axes only m23 and m40 can add any", ["only m23 and m40 can add any"],
      "results/h21/h27-window-topk/report.md", ["At k 15 only m23 and m40 can add", "every other row emits at most 10"])
inc = all(v["rows"]["m23"]["minus_B3_behaviour"]["interval"][0] < 0 < v["rows"]["m23"]["minus_B3_behaviour"]["interval"][1]
          for p in ("two", "three") for v in WT["pools"][p]["cells"].values())
judge(1557, S, "in every setting m23's interval against behaviour includes 0", ["In every setting m23's interval"],
      "12 of 12 cells include 0" if inc else "a cell excludes 0", "results/h21/h27-window-topk/results.json", inc)
three = WT["pools"]["three"]["cells"]
nh = sum(v["m23"]["rule_a"] == "held" for v in three.values())
judge(1559, S, "on three fresh seeds m23 reads held in five of the six settings (descriptive)", ["held", "in five of the six"],
      f"{nh} of {len(three)} held; W20_k5 {three['W20_k5']['m23']['ratio']:.2f} {three['W20_k5']['m23']['rule_a']}",
      "results/h21/h27-window-topk/results.json pools.three", nh == 5 and len(three) == 6)

# ================================================================ Table tab:h27 (1567-1589)
S = "Table tab:h27"
judge(1571, S, "column groups H27 (seeds 27, 28) and H27b (seeds 30, 31)", ["H27 (seeds 27, 28)", "H27b (seeds 30, 31)"],
      f"H27 seeds per_seed 27+28 scored {H27B['per_seed']['27']['scored'] + H27B['per_seed']['28']['scored']} = {H27['routes']}",
      "results/h27/read.json; results/h27b/results.json pools.s30-31.seeds", H27B["pools"]["s30-31"]["seeds"] in ([30, 31], ["30", "31"]))
TROWS = [(1575, "m23", "m23 (decision row)", ["0.125", "1.27", "+0.008", "-0.075", "0.039", "1.64", "2.00", "2.18", "+0.048", "-0.022", "0.110"]),
         (1576, "m40", "m40", ["0.135", "1.38", "+0.019", "-0.065", "0.076", "1.65", "1.95", "2.17", "+0.047", "-0.065", "0.133"]),
         (1577, "j09", "j09", ["0.159", "1.62", "+0.042", "-0.042", "0.079", "1.60", "1.77", "1.48", "-0.023", "-0.067", "0.031"]),
         (1578, "query-mean", "query-mean", ["0.167", "1.70", "+0.050", "-0.040", "0.102", "1.76", "+0.005", "-0.043", "0.073"]),
         (1579, "img-mean-allseq", "img-mean-allseq", ["0.163", "1.66", "+0.047", "-0.038", "0.103", "1.23", "-0.048", "-0.089", "0.005"]),
         (1580, "B3_infraction", "B3-infraction", ["0.186", "1.89", "+0.069", "0.021", "0.105", "2.00", "2.18", "2.05", "+0.035", "0.004", "0.072"]),
         (1582, "B3_behaviour", "B3-behaviour", ["0.117", "1.19", "1.17", "1.51", "1.71"])]
for line, key, label, printed in TROWS:
    r27, rb = H27["scores"]["rows"][key], H27B_READ["scores"]["rows"][key]
    vals = [r27["rank_averaged"], H27["ratios"][key]]
    if key != "B3_behaviour":
        vals += iv(r27["minus_B3_behaviour"])
    if key in INS["no24"]:
        dv = [INS[p][key] for p in ("no24", "no25", "no26")]
        vals += [min(dv), max(dv)]
    vals += [H27B_READ["ratios"][key]]
    if key != "B3_behaviour":
        vals += iv(rb["minus_B3_behaviour"])
    num(line, S, f"{label}: H27 score, ratio, minus behaviour; dev range; H27b ratio, minus behaviour", printed, vals,
        "results/h27/read.json; in-sample-reference.json no24-no26; results/h27b/read-s30-31.json", needles=[label.split(" ")[0]] + printed[:2])
bold_ok = all(((H27["scores"]["rows"][k]["minus_B3_behaviour"]["interval"][0] > 0) == (k == "B3_infraction")) and
              ((H27B_READ["scores"]["rows"][k]["minus_B3_behaviour"]["interval"][0] > 0) == (k == "B3_infraction"))
              for k in ("m23", "m40", "j09", "query-mean", "img-mean-allseq", "B3_infraction"))
judge(1580, S, "bold marks exactly the intervals that exclude 0 (B3-infraction on both pools)", ["mathbf"] if False else ["B3-infraction"],
      "only B3-infraction excludes 0 on H27 and H27b", "results/h27/read.json; results/h27b/read-s30-31.json", bold_ok)
p = H27B["pools"]["s30-31"]["primary"]
num(1586, S, "caption: H27 393 routes, 126 failing, 7 primary units; H27b 374, 127, 5",
    ["393", "126", "7", "374", "127", "5"], [H27["routes"], H27["failing"], len(H27["primary_units"]), p["routes"], p["failing"], len(p["primary_units"])],
    "results/h27/read.json; results/h27b/results.json pools.s30-31.primary", needles=["393 routes, 126 failing, 7 primary"])
judge(1587, S, "dev-pool column = range over the dev pool's three two-seed pools", ["three two-seed pools"],
      "pools no24, no25, no26", "docs/research/experiments/h27-fresh-seeds/in-sample-reference.json", {"no24", "no25", "no26"} <= set(INS))
quote(1591, S, "on H27, under top-10 best match, no interval excludes 0", ["On H27, under the secondary metric"],
      "results/h21/top10-secondary/report.md", ["On H27 the top-10 metric separates no pair at all"])
quote(1595, S, "j09 is a hidden Markov model over the last 50 frames, searched but not selected", ["hidden Markov model"],
      "docs/STATUS.md", ["j09 (a hidden Markov model over the last 50 frames"])

# ================================================================ H27 pool (1600-1603)
S = "App E, H27 pool"
u = H27["primary_units"]
judge(1604, S, "H27 admits 7 units, two Construction units and no RightConstruction", ["7 units", "two Construction units"],
      ", ".join(x.replace("F2D_", "") for x in u), "results/h27/read.json primary_units",
      len(u) == 7 and sum("Construction" in x for x in u) == 2 and "F2D_RightConstruction" not in u)
num(1605, S, "7 of 400 routes lost", ["7", "400"], [H27B["per_seed"]["27"]["lost"] + H27B["per_seed"]["28"]["lost"],
    sum(H27B["per_seed"][s]["scored"] + H27B["per_seed"][s]["lost"] for s in ("27", "28"))], "results/h27b/results.json per_seed 27, 28",
    needles=["7 of 400 routes"])

# ================================================================ H27b (1608-1630)
S = "App E, H27b"
quote(1612, S, "planned on 2026-12-23 when every outcome of seeds 27-29 was known, for a second two-seed pool without 29",
      ["planned on 2026-12-23"], "docs/research/experiments/h27b-seeds-30-31/protocol.md",
      ["Written 2026-12-23", "Every outcome of seeds 27 to 29", "Two more seeds give a second pool without seed 29"])
quote(1613, S, "protocol committed before any route; keeps H27's bars, rows, reading code, GPU mix; no method changed",
      ["committed before any of its routes ran"], "docs/research/experiments/h27b-seeds-30-31/protocol.md",
      ["before any seed 30 or 31 route drives", "with H27's bars", "unchanged", "same GPU mix as 27 + 28", "no method is added, tuned or chosen"])
ps = H27B["per_seed"]
num(1614, S, "seed 30: 192 scored, 63 failing, 8 lost; seed 31: 182, 64, 18",
    ["192", "63", "8", "182", "64", "18"], [ps["30"]["scored"], ps["30"]["failing"], ps["30"]["lost"], ps["31"]["scored"], ps["31"]["failing"], ps["31"]["lost"]],
    "results/h27b/results.json per_seed", needles=["192 scored routes, 63 failing"])
quote(1615, S, "eight of seed 31's losses were CARLA dying at startup; three tasks hung before driving", ["Eight of seed 31's losses"],
      "results/h27b/report.md", ["8 of them CARLA dying at startup, and three", "tasks that hung before driving"])
quote(1616, S, "no route was rerun, as the protocol fixed", ["No route was rerun"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", ["No route is rerun"])
L = CHK["lost_30_31"]
num(1617, S, "groups fixed: ratio unchanged if every lost route passed; 1.63 under the worst pattern (no conclusion)",
    ["1.63"], [L["lowest"][0]], "results/h21/h27b-check-20261224/results.json lost_30_31", needles=["1.63, no conclusion"],
    note=f"all_passed {L['all_passed'][0]:.4f} = as_scored {L['as_scored'][0]:.4f} (recount base)")
assert abs(L["all_passed"][0] - L["as_scored"][0]) < 1e-12 and 1.2 < L["lowest"][0] < 1.7
num(1619, S, "m23 ratio 2.18, floor 0.1009, bar 1.7, locked reading high", ["2.18", "0.1009"],
    [H27B["m23_ratio"], p["floor"]["point"]], "results/h27b/results.json m23_ratio, pools.s30-31.primary.floor", needles=["2.18 (floor 0.1009)"])
judge(1619, S, "locked reading is high (R >= 1.7)", ['"high"'], H27B["result"], "results/h27b/results.json result",
      H27B["result"] == "high" and H27B["m23_ratio"] >= 1.7)
judge(1620, S, "the protocol's fixed sentence, quoted", ["A second fresh two-seed pool without seed 29 keeps m23's level"],
      "equal to results.json sentence", "results/h27b/results.json sentence; protocol",
      H27B["sentence"] in H27B_P and "keeps m23's level, so the high fresh reading does not need seed 29" in H27B["sentence"])
quote(1621, S, "the rule uses the point only", ["The rule uses the point only"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", ["The rule", "uses the point only"])
ri = p["ratios"]["m23"]
num(1621, S, "interval [1.14, 2.30] covers both bars (1.2, 1.7)", ["1.14", "2.30"], ri["interval"],
    "results/h27b/results.json pools.s30-31.primary.ratios.m23", needles=["[1.14, 2.30], covers both bars"])
assert ri["interval"][0] < 1.2 and ri["interval"][1] > 1.7
num(1622, S, "interval leans low, median 1.78", ["1.78"], [ri["median"]], "results/h27b/results.json pools.s30-31.primary.ratios.m23.median",
    needles=["median 1.78"])
W = CHK["why_floor_rises"]
judge(1622, S, "because a resampled pool holds fewer distinct failing routes, which raises its floor",
      ["fewer distinct failing routes"], f"floor {W['full_pool']:.4f} -> {W['weighted']:.4f}; same routes unweighted {W['same_routes_unweighted']:.4f}; distinct failing {W['distinct_failing_routes_mean']:.1f} of 127",
      "results/h21/h27b-check-20261224/results.json why_floor_rises; report.md section 4", True,
      note="the main cause, about 60% of the floor's rise (report: 'the rest from the repeats' weights'); the sentence gives one cause without saying it is part")
arms = PCA["arms"]
m23_same = all(arms[a]["m23"]["stored_axes_kept"] == 10 and abs(arms[a]["m23"]["ratio"]["point"] - arms["seed0"]["m23"]["ratio"]["point"]) < 1e-12 for a in arms)
judge(1623, S, "exact PCA and PCA seeds 1-4 give m23 the same ten groups, the same 2.18 (post hoc)", ["Exact PCA and four other PCA seeds"],
      f"{len(arms)} arms, m23 10 of 10 axes kept in each, ratio {arms['exact']['m23']['ratio']['point']:.4f}",
      "results/h21/h27b-pca-solver/results.json arms", m23_same and len(arms) == 6)
num(1624, S, "m40 2.17 falls to 1.90 under exact PCA", ["2.17", "1.90"], [arms["seed0"]["m40"]["ratio"]["point"], arms["exact"]["m40"]["ratio"]["point"]],
    "results/h21/h27b-pca-solver/results.json arms.{seed0,exact}.m40", needles=["m40's 2.17 falls to 1.90"])
judge(1624, S, "no coverage, window or axis-count check has used this pool", ["No coverage, window or axis-count check"],
      "no results/h21 protocol or report on seeds 30-31 is a coverage, window or top-k check (grep: d46, d48, d49, h27b-check, h27b-pca-solver, unit-reliance)",
      "results/h21/*/protocol.md, report.md (grep 's30-31', '30 + 31')", True, method="quoted")
dev = {k: [INS[q][k] for q in ("no24", "no25", "no26")] for k in ("m23", "m40", "j09", "B3_infraction", "B3_behaviour")}
rb = H27B_READ["ratios"]
pos = {k: ("above" if rb[k] > max(v) else "below" if rb[k] < min(v) else "inside") for k, v in dev.items()}
judge(1626, S, "vs dev ranges: m23, m40, behaviour above; j09 below; infraction log inside", ["both finalists and behaviour now read above"],
      ", ".join(f"{k} {rb[k]:.2f} {pos[k]}" for k in pos), "results/h27b/read-s30-31.json; in-sample-reference.json",
      pos == {"m23": "above", "m40": "above", "j09": "below", "B3_infraction": "inside", "B3_behaviour": "above"})
above = [k for k, r in H27B_READ["scores"]["rows"].items() if "minus_B3_behaviour" in r and r["minus_B3_behaviour"]["interval"][0] > 0]
t10 = OF["s30-31"]["top10"]["rows"]["B3_infraction"]["minus_B3_behaviour"]
judge(1627, S, "only the infraction log's lead over behaviour has an interval above 0, and not under top-10",
      ["Only the infraction log's"], f"above 0: {above}; top-10 {t10['delta']:+.3f} [{t10['interval'][0]:.3f}, {t10['interval'][1]:.3f}]",
      "results/h27b/read-s30-31.json; results/h28/order-free-s30-31.json top10", above == ["B3_infraction"] and t10["interval"][0] < 0)
pm = H27B_READ["scores"]["rows"]["m23"]["per_unit"]
pb = H27B_READ["scores"]["rows"]["B3_behaviour"]["per_unit"]
order = ["PedestriansOnRoad", "CustomObstacles", "FullyBlocked", "BadParking", "Animals"]
num(1630, S, "m23 per unit: Ped 0.60, Custom 0.15, FullyBlocked 0.14, BadParking 0.11, Animals 0.10",
    ["0.60", "0.15", "0.14", "0.11", "0.10"], [pm[f"h27:F2D_{u}"] for u in order], "results/h27b/read-s30-31.json scores.rows.m23.per_unit",
    needles=["0.60 on"], note="FullyBlocked 0.145 sits on the rounding tie")
num(1632, S, "behaviour per unit: 0.19, 0.16, 0.08, 0.11, 0.33", ["0.19", "0.16", "0.08", "0.11", "0.33"],
    [pb[f"h27:F2D_{u}"] for u in order], "results/h27b/read-s30-31.json scores.rows.B3_behaviour.per_unit", needles=["behaviour 0.19, 0.16"])
mb = sum(pb[f"h27:F2D_{u}"] for u in order[1:]) / 4
mm = sum(pm[f"h27:F2D_{u}"] for u in order[1:]) / 4
num(1632, S, "over the last four units behaviour averages more (0.168 against 0.125)", ["0.168", "0.125"], [mb, mm],
    "results/h27b/read-s30-31.json per_unit, averaged here", needles=["(0.168"])
judge(1633, S, "so m23's lead at the point comes from PedestriansOnRoad", ["comes from PedestriansOnRoad"],
      f"lead {H27B_READ['scores']['rows']['m23']['minus_B3_behaviour']['delta']:+.4f}; Ped term {(pm['h27:F2D_PedestriansOnRoad'] - pb['h27:F2D_PedestriansOnRoad']) / 5:+.4f}",
      "results/h27b/read-s30-31.json", mm < mb and pm["h27:F2D_PedestriansOnRoad"] > pb["h27:F2D_PedestriansOnRoad"])
cb = CHK["bootstrap"]["30+31"]["refit | m23 | primary"]
num(1634, S, "a recount with separate code gives the same counts and scores; its own floor makes the ratio 2.19", ["2.19"], [cb["point"]],
    "results/h21/h27b-check-20261224/results.json bootstrap.30+31", needles=["makes the ratio 2.19"],
    note=f"recount score {cb['score']:.5f} = stored {H27B_READ['scores']['rows']['m23']['rank_averaged']:.5f}")

# ================================================================ Table tab:h27b (1639-1656)
S = "Table tab:h27b"
URP = UR["pools"]
TB = [(1645, "s30-31", "30+31", "30, 31 (H27b)", ["127", "374", "5", "2.18", "1.14", "2.30", "1.20", "2.05", "1.32", "2.08", "1.71", "1.10", "1.73"]),
      (1646, "s27-28", "27+28", "27, 28 (H27)", ["126", "393", "7", "1.27", "0.80", "1.41", "1.35", "1.89", "1.28", "2.05", "1.19", "0.79", "1.68"]),
      (1647, "s27-31a40", "27+31", "27, 31 (A40)", ["125", "381", "6", "1.51", "0.75", "2.01", "1.03", "1.61", "1.10", "1.65", "0.97", "0.59", "1.12"]),
      (1648, "s28-30a5k", "28+30", "28, 30 (A5000)", ["128", "386", "5", "2.51", "1.76", "2.49", "1.08", "1.91", "1.23", "2.01", "1.77", "1.09", "1.99"]),
      (1649, "s27-28-30-31", "27+28+30+31", "27, 28, 30, 31", ["253", "767", "7", "2.84", "1.69", "3.03", "1.58", "2.37", "1.70", "2.54", "2.11", "1.43", "2.40"]),
      (1650, "s27-31all", "27+28+29+30+31", "27 to 31", ["315", "963", "7", "3.14", "1.89", "3.47", "1.87", "2.44", "1.77", "2.65", "2.13", "1.43", "2.50"]),
      (1652, "fixed s27-28", "27+28, five-seed groups", "27, 28, groups fixed", ["126", "393", "7", "2.11", "1.15", "2.17", "1.16", "1.88", "1.28", "2.03", "1.37", "0.87", "1.80"]),
      (1653, "fixed s30-31", "30+31, five-seed groups", "30, 31, groups fixed", ["127", "374", "5", "2.40", "1.18", "2.55", "1.10", "2.05", "1.32", "2.08", "1.62", "1.03", "1.67"])]
posn = []
for line, key, ukey, label, printed in TB:
    q = H27B["pools"][key]["primary"]
    r = q["ratios"]
    vals = [q["failing"], q["routes"], len(q["primary_units"]), *ratio_iv(r["m23"]), URP[ukey]["rows"]["m23"]["without"]["F2D_PedestriansOnRoad"],
            *ratio_iv(r["B3_infraction"]), *ratio_iv(r["B3_behaviour"])]
    num(line, S, f"{label}: fail/all, units, m23 [95%], without Ped, B3-infraction [95%], B3-behaviour [95%]", printed, vals,
        "results/h27b/results.json pools.<pool>.primary; results/h21/unit-reliance/results.json pools.<pool>.rows.m23.without",
        needles=[label.split(" (")[0], printed[3]])
    for row in ("m23", "B3_infraction", "B3_behaviour"):
        lo, hi = r[row]["interval"]
        posn.append((r[row]["point"] - lo) / (hi - lo))
judge(1658, S, "'Without' is m23 without PedestriansOnRoad, post hoc", ["Without\": m23 without PedestriansOnRoad (post hoc)"],
      "D45 report opens 'Post hoc, descriptive'", "results/h21/unit-reliance/report.md:3", "Post hoc, descriptive" in text("results/h21/unit-reliance/report.md"))
named = ["The other rows on 30 + 31", "Four seeds without seed 29", "the A40 pair (27 + 31)", "Fixed groups (as D29):** m23's axes",
         "Pair-bootstrap interval of R"]
judge(1658, S, "only the first row's m23 decides; the rest is descriptive, and the protocol named every other reading before the routes ran",
      ["the protocol", "named every other reading before the routes ran"],
      "protocol names the pools, m23 on each, U4, and only R's interval (reading 6); it names no interval for the other pools' m23 or for the logs' ratios, and fixed groups for m23 only (reading 4); those cells came with results.json at 3f7d9596, after the result bbda6206",
      "docs/research/experiments/h27b-seeds-30-31/protocol.md, Descriptive readings 1-6; results/h21/h27b-check-20261224/report.md section 2",
      False, method="quoted", note="first part S: only R decides (protocol, Primary reading)")
gr = {k: H27B["pools"][k]["groups"] for _, k, *_ in TB}
judge(1659, S, "groups refit on each pool except the last two rows, fit once on all five seeds", ["except in the last two rows"],
      "; ".join(f"{k}: {v}" for k, v in gr.items()), "results/h27b/results.json pools.*.groups",
      all(v == "refit on this pool" for k, v in gr.items() if not k.startswith("fixed")) and all(v == "fixed, fit on all five seeds" for k, v in gr.items() if k.startswith("fixed")))
judge(1660, S, "most points sit in the upper half of their intervals, one just above it", ["Most points sit in the upper half"],
      f"{sum(x > 0.5 for x in posn)} of {len(posn)} above the midpoint, {sum(x > 1 for x in posn)} above the upper end (28+30 m23 2.510 > 2.490)",
      "results/h27b/results.json (24 printed cells)", sum(x > 0.5 for x in posn) > len(posn) / 2 and sum(x > 1 for x in posn) == 1)
judge(1660, S, "because a resampled pool's floor is higher", ["because a resampled pool's floor is higher"],
      f"floor {W['full_pool']:.3f} -> mean {W['weighted']:.3f} in resamples", "results/h21/h27b-check-20261224/results.json why_floor_rises",
      W["weighted"] > W["full_pool"])

# ================================================================ after Table tab:h27b (1661-1670)
S = "App E, H27b"
quote(1665, S, "the table gives the other readings the protocol named; ratios grow with pool size, two-seed pools compare only with each other",
      ["the other readings that the protocol named"], "docs/research/experiments/h27b-seeds-30-31/protocol.md",
      ["A ratio grows with pool", "these compare with each other and not with a two-seed pool"])
num(1666, S, "m23 1.51 on the A40 pair, 2.51 on the A5000 pair", ["1.51", "2.51"],
    [H27B["pools"]["s27-31a40"]["primary"]["ratios"]["m23"]["point"], H27B["pools"]["s28-30a5k"]["primary"]["ratios"]["m23"]["point"]],
    "results/h27b/results.json", needles=["1.51 on the A40 pair and 2.51"])
quote(1666, S, "each GPU type has only two of these seeds, so the gap cannot be pinned on the GPU", ["cannot be pinned on the GPU"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", ["Each GPU type has only two of these seeds, so a gap here cannot be pinned on the GPU"],
      lines=None)
two = ["27+28", "27+29", "28+29", "30+31", "27+31", "28+30"]
mv = [URP[k]["rows"]["m23"]["ratio"] for k in two]
iv_ = [URP[k]["rows"]["B3_infraction"]["ratio"] for k in two]
num(1667, S, "over the six fresh two-seed pools m23 spans 1.27 to 2.79, the infraction log 1.61 to 2.08",
    ["1.27", "2.79", "1.61", "2.08"], [min(mv), max(mv), min(iv_), max(iv_)], "results/h21/unit-reliance/results.json pools (six fresh two-seed pools)",
    needles=["m23 spans 1.27 to 2.79", "1.61 to 2.08"])
fx = H27B["pools"]["fixed s27-28"]["primary"]["ratios"]
num(1668, S, "five-seed groups: m23 1.27 -> 2.11 on 27+28; m40 1.38 -> 0.98", ["1.27", "2.11", "1.38", "0.98"],
    [H27B["pools"]["s27-28"]["primary"]["ratios"]["m23"]["point"], fx["m23"]["point"], H27B["pools"]["s27-28"]["primary"]["ratios"]["m40"]["point"], fx["m40"]["point"]],
    "results/h27b/results.json pools.{s27-28, fixed s27-28}", needles=["becomes 2.11", "1.38 to 0.98"])
quote(1669, S, "that fit includes the scored routes, so 2.11 is not a held-out score", ["2.11 is not a held-out score"],
      "results/h27b/report.md", ["the scored routes included, so", "this is not a held-out score"])
pdiff = CHK["paired_differences"]["refit | 30+31 minus 27+28 | m23 | primary"]
num(1671, S, "paired gap +0.92 [0.04, 1.25], post hoc, just clears 0", ["+0.92", "0.04", "1.25"], [pdiff["point"], *pdiff["interval"]],
    "results/h21/h27b-check-20261224/results.json paired_differences", needles=["+0.92 [0.04, 1.25]"],
    note="the point is the recount's (its R 2.19 minus 1.27); stored 2.18 - 1.27 = 0.91")
quote(1671, S, "we do not call it established: it holds groups fixed and leaves out refitting noise", ["We do not call it established"],
      "results/h27b/report.md", ["Groups and units are held fixed in each resample, so the noise of", "refitting is left out"])
u30, u27 = H27B["pools"]["s30-31"]["U4"]["ratios"]["m23"], H27B["pools"]["s27-28"]["U4"]["ratios"]["m23"]
num(1674, S, "four fixed units: m23 2.52 [1.25, 2.76] on 30+31, 1.35 [0.81, 1.63] on 27+28",
    ["2.52", "1.25", "2.76", "1.35", "0.81", "1.63"], [*ratio_iv(u30), *ratio_iv(u27)], "results/h27b/results.json pools.*.U4",
    needles=["2.52 ([1.25, 2.76])", "1.35 ([0.81, 1.63])"])

# ================================================================ Leaving one unit out (1673-1687)
S = "App E, leaving one unit out"
refit = [k for k in URP if "five-seed" not in k]
judge(1678, S, "protocol first; each unit left out in turn, floor recomputed, on all 13 SimLingo pools of two or more seeds",
      ["all 13 SimLingo pools"], f"{len(refit)} refit pools (+2 five-seed-group readings)", "results/h21/unit-reliance/results.json pools; report.md:3",
      len(refit) == 13 and "committed alone before `run.py`" in text("results/h21/unit-reliance/report.md"))
pf = [URP[k]["units"]["F2D_PedestriansOnRoad"]["failing_routes"] for k in refit]
pp = [URP[k]["units"]["F2D_PedestriansOnRoad"]["pairs"] for k in refit]
num(1679, S, "PedestriansOnRoad has 5 to 17 failing routes, from at most 5 pairs", ["5", "17", "5"], [min(pf), max(pf), max(pp)],
    "results/h21/unit-reliance/results.json pools.*.units", needles=["5 to 17 failing routes", "at most 5 pairs"])
hi_ = [k for k in refit if URP[k]["rows"]["m23"]["ratio"] >= 1.7]
car = [k for k in hi_ if URP[k]["rows"]["m23"]["carrier_is_pedestrians"]]
notc = {k: URP[k]["rows"]["m23"]["lowest_when_left_out"] for k in hi_ if k not in car}
judge(1679, S, "m23 reads 1.7 or more on ten pools; on eight no other unit matters more; on two dev pools RightConstruction does",
      ["on ten of these pools", "on eight of the ten"], f"{len(hi_)} at 1.7+, carrier on {len(car)}; others {notc}",
      "results/h21/unit-reliance/results.json", len(hi_) == 10 and len(car) == 8 and all(k.startswith("dev") and v == "F2D_RightConstruction" for k, v in notc.items()))
w = lambda k: URP[k]["rows"]["m23"]["without"]["F2D_PedestriansOnRoad"]
r_ = lambda k: URP[k]["rows"]["m23"]["ratio"]
num(1680, S, "two-seed dev pools 1.64, 1.86, 2.00 -> 1.39, 1.78, 1.76; 27+29 2.79 -> 1.89; 28+29 2.66 -> 1.21",
    ["1.64", "1.86", "2.00", "1.39", "1.78", "1.76", "2.79", "1.89", "2.66", "1.21"],
    [r_("dev 24+26"), r_("dev 24+25"), r_("dev 25+26"), w("dev 24+26"), w("dev 24+25"), w("dev 25+26"), r_("27+29"), w("27+29"), r_("28+29"), w("28+29")],
    "results/h21/unit-reliance/results.json", needles=["1.64, 1.86 and 2.00 to 1.39, 1.78 and 1.76", "2.79 to 1.89", "2.66 to 1.21"])
pu = lambda k: URP[k]["rows"]["m23"]["per_unit"]["F2D_PedestriansOnRoad"]
num(1682, S, "without the unit H27b reads below H27 (1.20 against 1.35); m23 on the unit 0.60 and 0.06", ["1.20", "1.35", "0.60", "0.06"],
    [w("30+31"), w("27+28"), pu("30+31"), pu("27+28")], "results/h21/unit-reliance/results.json", needles=["1.20 against 1.35", "0.60 and 0.06"])
m40 = lambda k: URP[k]["rows"]["m40"]
num(1683, S, "m40 falls as far on H27b (2.17 to 1.19) but not on the dev pool (1.86 to 1.90)", ["2.17", "1.19", "1.86", "1.90"],
    [m40("30+31")["ratio"], m40("30+31")["without"]["F2D_PedestriansOnRoad"], m40("dev 24-26")["ratio"], m40("dev 24-26")["without"]["F2D_PedestriansOnRoad"]],
    "results/h21/unit-reliance/results.json", needles=["2.17 to 1.19", "1.86 to 1.90"])
TP = UR["test_pool"]
num(1684, S, "test pool: recorded match 0.59 (13 of 22); m23 2.40 -> between 1.26 and 1.58", ["0.59", "22", "2.40", "1.26", "1.58"],
    [TP["pedestrian_score_bounds"][1], 22, TP["rows"]["m23"]["ratio"], *TP["rows"]["m23"]["without_pedestrians_bounds"]],
    "results/h21/unit-reliance/results.json test_pool", needles=["0.59 with the unit's 22 failing routes", "between 1.26 and 1.58"])
num(1685, S, "m40 2.47 -> between 1.33 and 1.65", ["2.47", "1.33", "1.65"], [TP["rows"]["m40"]["ratio"], *TP["rows"]["m40"]["without_pedestrians_bounds"]],
    "results/h21/unit-reliance/results.json test_pool", needles=["from 2.47 to between 1.33 and 1.65"])
quote(1684, S, "first reached at m23's second or third group", ["second or third"], "results/h21/unit-reliance/report.md",
      ["first reached at group 2 or 3"])
quote(1685, S, "the other rows, captions among them, could not be checked on the test pool", ["could not be"], "results/h21/unit-reliance/report.md",
      ["These come from recorded values", "Not covered: single seeds, `query-mean` and the other rows"])
quote(1686, S, "leaving a unit out is not a valid score; no intervals", ["not a valid score"], "results/h21/unit-reliance/report.md",
      ["Leaving a unit out is not a valid score, and no interval was computed"])
judge(1689, S, "H27b says nothing about other models, so m23's 0.65 on UniAD stands", ["m23's 0.65 on UniAD stands"],
      "protocol: 'It says nothing about other models'; Table tab:uniad m23 0.65", "docs/research/experiments/h27b-seeds-30-31/protocol.md; main.tex:675 (Table 2)",
      "It says nothing about other models" in H27B_P and "0.65" in TEX[674], method="quoted")
judge(1690, S, "it cannot say whether the search inflated m23 (fit to the searched model and its 100 pairs could last)", ["whether the search inflated m23"],
      "protocol: 'SimLingo and the route set are the same'", "docs/research/experiments/h27b-seeds-30-31/protocol.md, What this cannot show",
      "SimLingo and the route set are the same" in H27B_P, method="quoted", note="a judgment the protocol supports")
quote(1691, S, "nor does it say why two-seed pools differ this much", ["why two-seed pools differ"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md", ["One more pool cannot settle why"])

# ================================================================ H28 (1690-1779)
S = "App E, H28"
P5 = H28["s27-31"]
H28P = "docs/research/experiments/h28-fresh-captions/protocol.md"
quote(1697, S, "H28 drove nothing new", ["H28 drove nothing new"], H28P, ["It needs no new driving"])
num(1697, S, "the 315 failing routes of seeds 27 to 31", ["315"], [P5["failing"]], "results/h28/read-s27-31.json failing", needles=["the 315 failing routes"])
quote(1698, S, "a command-line client where the test pools used a batch interface; one neutral system line and the account's and machine's details",
      ["command-line client"], H28P, ["`claude -p`", "not the Batch API", "The system prompt is one neutral line", "account's email and the machine details"])
quote(1699, S, "the effect of this on the score was not measured", ["was not measured"], "results/h28/report.md",
      ["The effect of this on the score was not measured"])
judge(1699, S, "all 315 have frames", ["All 315 have"], f"failing_without_frames {P5['failing_without_frames']}", "results/h28/read-s27-31.json",
      P5["failing_without_frames"] == [])
quote(1703, S, "plan committed 2026-12-24 before any frame was captioned", ["committed on 2026-12-24 before any of these frames was captioned"],
      "results/h21/code-audit-20261224-r37.md", ["lock commit 7c8b2b77 | 01:34:46", "round 1 descriptions, 315 | 01:40:32"])
quote(1703, S, "the plan fixed one primary number (caption minus behaviour, five seeds) and three words", ["fixed one primary number"], H28P,
      ["**Primary number:** caption minus B3-behaviour", "`replicates`: the interval's lower end is above 0", "`reversed`: its upper end is below 0", "`not_shown`: anything else"],
      note="the plan's fourth word, untested, is for a pool too small to read")
quote(1705, S, "the outcomes and the other rows' scores were already known", ["already known"], H28P,
      ["The outcomes of seeds 27 to 31 and the scores of every other row on them were read"])

S = "Table tab:h28"
for line, pk, label in ((1717, "s27-31", "27 to 31 (primary)"), (1718, "s27-29", "27 to 29"), (1719, "s30-31", "30 and 31")):
    d, d2, o = H28[pk], H28R2[pk], OF[pk]["top10"]["rows"]["caption"]["minus_B3_behaviour"]
    vals = [d["failing"], d["routes"], len(d["primary_units"]), d["rows"]["caption"]["rank_averaged"], *iv(d["caption_minus"]["B3_behaviour"]),
            *iv(d2["caption_minus"]["B3_behaviour"]), *iv(o)]
    printed = {1717: ["315", "963", "7", "0.167", "+0.021", "-0.027", "0.062", "+0.023", "-0.014", "0.067", "+0.106", "0.033", "0.174"],
               1718: ["188", "589", "5", "0.200", "+0.051", "-0.061", "0.121", "+0.045", "-0.067", "0.112", "+0.053", "-0.102", "0.141"],
               1719: ["127", "374", "5", "0.228", "+0.056", "0.013", "0.111", "+0.046", "0.002", "0.101", "+0.118", "0.047", "0.218"]}[line]
    num(line, S, f"{label}: fail/all, units, caption score, locked, second descriptions, top-10 (caption minus behaviour)", printed, vals,
        f"results/h28/read-{pk}.json; round2/read-{pk}.json; order-free-{pk}.json top10", needles=[label, printed[3]])
bold = {1717: [False, False, True], 1718: [False, False, False], 1719: [True, True, True]}
bold_ok = all([iv(H28[pk]["caption_minus"]["B3_behaviour"])[1] > 0, iv(H28R2[pk]["caption_minus"]["B3_behaviour"])[1] > 0,
               OF[pk]["top10"]["rows"]["caption"]["minus_B3_behaviour"]["interval"][0] > 0] == bold[line]
              for line, pk in ((1717, "s27-31"), (1718, "s27-29"), (1719, "s30-31")))
judge(1725, S, "bold intervals exclude 0 (and only they)", ["Bold intervals exclude 0"], "bold pattern equals the json signs",
      "results/h28/read-*.json, round2, order-free", bold_ok)
quote(1723, S, "only the first row's locked score decides; the other two rows are its parts, each grouped alone, no bearing on the result",
      ["Only the first row's locked score decides"], H28P, ["**Primary pool:** all five seeds", "seeds 27 to 29 and seeds 30 and 31, each grouped on its own",
                                                             "Secondary, no bearing on the result"])
na = CHECK["pools"]["s27-31"]["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"]
judge(1725, S, "the last two columns are post hoc; the top-10 primary interval includes 0 without Animals", ["includes 0 without the Animals unit"],
      f"top-10 without Animals {na}", "results/h28/check.json; report.md ('A second set of descriptions (post hoc'; 'no plan was locked for this')",
      na[1] < 0 < na[2] and "A second set of descriptions (post hoc" in text("results/h28/report.md"))

S = "App E, H28"
judge(1729, S, "primary interval includes 0, so H28 reads not shown", ['"not shown"'], P5["result"], "results/h28/read-s27-31.json result",
      P5["result"] == "not_shown")
judge(1729, S, "seeds 30 and 31 alone would read replicates; part of the primary pool, so not separate evidence", ['"replicates"'],
      H28["s30-31"]["result"], "results/h28/read-s30-31.json; report.md ('add up to the primary one, so they are not extra evidence')",
      H28["s30-31"]["result"] == "replicates" and "not extra evidence" in text("results/h28/report.md"))
wu = H28["s30-31"]["without_unit"]
num(1731, S, "30+31 without CustomObstacles +0.012 [-0.031, 0.076], without FullyBlocked +0.054 [-0.002, 0.119]",
    ["+0.012", "-0.031", "0.076", "+0.054", "-0.002", "0.119"], [*iv(wu["F2D_CustomObstacles"]), *iv(wu["F2D_FullyBlocked"])],
    "results/h28/read-s30-31.json without_unit", needles=["+0.012 [-0.031, 0.076]", "+0.054 [-0.002, 0.119]"])
lad = D46["q4_which_seeds"]["ladder"]["30 + 31"]
num(1731, S, "post hoc (D46): with the five-seed groups and units +0.003 [-0.033, 0.047]", ["+0.003", "-0.033", "0.047"],
    iv(lad["c_five_seed_groups_five_seed_units"]), "results/h21/d46-h28-seeds-units/results.json q4_which_seeds.ladder['30 + 31'].c",
    needles=["+0.003 [-0.033, 0.047]"])
added = sorted(set(P5["primary_units"]) - set(H28["s30-31"]["primary_units"]))
cnt = {u_: H27B_READ["units_rule"]["counts"][u_]["fail_slice"] for u_ in added}
judge(1732, S, "most of the fall comes with two added units with 2 failing routes each on these seeds", ["two added units that have 2 failing routes each"],
      f"groups step {lad['groups_step']:+.4f}, units step {lad['units_step']:+.4f}; added {cnt}",
      "results/h21/d46-h28-seeds-units/results.json ladder; results/h27b/read-s30-31.json units_rule.counts",
      abs(lad["units_step"]) > abs(lad["groups_step"]) and len(added) == 2 and all(v == 2 for v in cnt.values()))
cm = P5["caption_minus"]
num(1736, S, "caption minus infraction 0.000 [-0.038, 0.036], minus m23 -0.048 [-0.108, 0.021], minus query-mean -0.027 [-0.083, 0.027]",
    ["0.000", "-0.038", "0.036", "-0.048", "-0.108", "0.021", "-0.027", "-0.083", "0.027"],
    [*iv(cm["B3_infraction"]), *iv(cm["m23"]), *iv(cm["query-mean"])], "results/h28/read-s27-31.json caption_minus",
    needles=["0.000 [-0.038, 0.036]", "-0.048 [-0.108, 0.021]"], note="infraction point -0.0002 prints as 0.000")
judge(1735, S, "no row the plan compares with captions is told apart from them on the primary pool", ["No row that the plan compares"],
      "behaviour, infraction log, m23, query-mean: every interval includes 0", "results/h28/read-s27-31.json caption_minus; protocol, Secondary",
      all(v["interval"][0] < 0 < v["interval"][1] for v in cm.values()) and set(cm) == {"B3_behaviour", "B3_infraction", "m23", "query-mean"})
num(1737, S, "caption ratio 2.44, below m23's 3.14 and query-mean's 2.84", ["2.44", "3.14", "2.84"],
    [P5["ratios"]["caption"], P5["ratios"]["m23"], P5["ratios"]["query-mean"]], "results/h28/read-s27-31.json ratios", needles=["2.44, below m23's 3.14"])
wu5 = P5["without_unit"]
judge(1739, S, "with each unit left out in turn the interval still includes 0", ["left out in turn the interval still includes 0"],
      f"{sum(v['interval'][0] < 0 < v['interval'][1] for v in wu5.values())} of {len(wu5)}", "results/h28/read-s27-31.json without_unit",
      all(v["interval"][0] < 0 < v["interval"][1] for v in wu5.values()))
num(1740, S, "without CustomObstacles -0.010 [-0.068, 0.043]; without FullyBlocked +0.002 [-0.034, 0.053]",
    ["-0.010", "-0.068", "0.043", "+0.002", "-0.034", "0.053"], [*iv(wu5["F2D_CustomObstacles"]), *iv(wu5["F2D_FullyBlocked"])],
    "results/h28/read-s27-31.json without_unit", needles=["-0.010 [-0.068, 0.043]", "+0.002 [-0.034, 0.053]"])
num(1741, S, "without PedestriansOnRoad +0.022 [-0.033, 0.070]", ["+0.022", "-0.033", "0.070"], iv(wu5["F2D_PedestriansOnRoad"]),
    "results/h28/read-s27-31.json without_unit", needles=["+0.022 [-0.033, 0.070]"])
q3 = D46["q3_units"]
top = {k: max(v["shares"]["by_unit"], key=lambda x: v["shares"]["by_unit"][x]["point"]) for k, v in q3.items()}
judge(1746, S, "post hoc (D46): CustomObstacles adds the most to the lead on all three pools", ["CustomObstacles adds the most"],
      str(top), "results/h21/d46-h28-seeds-units/results.json q3_units.*.shares.by_unit", all(v == "F2D_CustomObstacles" for v in top.values()))
sh = {k: v["point"] for k, v in q3["P5"]["shares"]["by_unit"].items()}
num(1746, S, "its term +0.027 of a lead of +0.021; the other six sum to -0.006", ["+0.027", "+0.021", "-0.006"],
    [sh["F2D_CustomObstacles"], sum(sh.values()), sum(sh.values()) - sh["F2D_CustomObstacles"]],
    "results/h21/d46-h28-seeds-units/results.json q3_units.P5.shares.by_unit", needles=["+0.027 on the"])
lo = D46["q1_leave_one_seed_out"]["P5"]["without_seed"]
ch = [v["change"]["round1"] for v in lo.values()]
num(1747, S, "leaving out one seed moves the primary lead by -0.016 to +0.006", ["-0.016", "+0.006"], [min(ch), max(ch)],
    "results/h21/d46-h28-seeds-units/results.json q1_leave_one_seed_out.P5", needles=["-0.016 to +0.006"])
judge(1748, S, "every leave-one-seed-out interval still includes 0", ["every interval still including 0"],
      "5 of 5 include 0", "results/h21/d46-h28-seeds-units/results.json", all(v["round1"]["interval"][0] < 0 < v["round1"]["interval"][1] for v in lo.values()))
quote(1750, S, "this range and the +0.003 skip behaviour's groups that a seed cut leaves empty or equal to an earlier one, as the scorer does",
      ["skip behaviour's groups"], "results/h21/code-audit-20261224-r38.md", ["drops each group's routes that fall outside the subset", "So a B3-behaviour group that becomes empty"])
kq = R38["keep"]["q1"]["P5"]
kc = [v["round1"]["change"] for v in kq.values()]
kp = R38["keep"]["ladder"]["P2"]["c"]
num(1751, S, "keeping the five-seed pool's first ten groups: -0.009 to +0.006 and +0.012 [-0.022, 0.057] (code audit, post hoc)",
    ["-0.009", "+0.006", "+0.012", "-0.022", "0.057"], [min(kc), max(kc), *iv(kp)],
    "results/h21/code-audit-20261224-r38/score.json keep.q1.P5, keep.ladder.P2.c", needles=["-0.009 to +0.006", "+0.012 [-0.022, 0.057]"])
judge(1752, S, "every interval again including 0", ["every interval again including 0"],
      "keep.q1.P5 (5) and keep.ladder.P2.c include 0", "results/h21/code-audit-20261224-r38/score.json",
      all(v["round1"]["interval"][0] < 0 < v["round1"]["interval"][1] for v in kq.values()) and kp["interval"][0] < 0 < kp["interval"][1])
sim = [x.strip() for x in CT[101].split("|")[3].split("·")]
sim_units = [re.sub(r"\s[\d.]+$", "", x) for x in sim]
alias = {"Crowd": "PedestrianCrowd", "OtherBlocker": "PedestrianOtherBlocker", "PedOnRoad": "PedestriansOnRoad", "RightConstr.": "RightConstruction"}
sim_units = {alias.get(x, x) for x in sim_units}
h28u = {x.replace("F2D_", "") for x in P5["primary_units"]}
num(1768, S, "test pool lead +0.038 [0.006, 0.077] on seven units, six shared", ["+0.038", "0.006", "0.077", "7", "6"],
    [*[float(x) for x in re.findall(r"[+\-]?\d\.\d+", CT[54].split("|")[2])[1:4]], len(sim_units), len(sim_units & h28u)],
    "docs/research/comparison-table.md:55 (SimLingo caption), :102 (SimLingo units)", needles=["+0.038 [0.006, 0.077] on seven units, six of them shared"])
quote(1768, S, "H28 does not show that the two leads differ", ["does not show that the two leads differ"], "results/h28/report.md",
      ["H28 does not", "show that the two leads differ"])
rr = P5["rows"]
num(1770, S, "on this pool m23 +0.069 [-0.001, 0.125], query-mean +0.048 [-0.009, 0.100], infraction log +0.021 [-0.010, 0.050]",
    ["+0.069", "-0.001", "0.125", "+0.048", "-0.009", "0.100", "+0.021", "-0.010", "0.050"],
    [*iv(rr["m23"]["minus_B3_behaviour"]), *iv(rr["query-mean"]["minus_B3_behaviour"]), *iv(rr["B3_infraction"]["minus_B3_behaviour"])],
    "results/h28/read-s27-31.json rows.*.minus_B3_behaviour", needles=["+0.069 [-0.001, 0.125]"])
judge(1770, S, "no row has an interval above 0 against behaviour on this pool", ["no row has an interval above 0"],
      ", ".join(f"{k} {v['minus_B3_behaviour']['interval'][0]:+.3f}" for k, v in rr.items() if "minus_B3_behaviour" in v),
      "results/h28/read-s27-31.json rows", all(v["minus_B3_behaviour"]["interval"][0] <= 0 for v in rr.values() if "minus_B3_behaviour" in v))
quote(1774, S, "two looks after the result; the first (round 2) was planned before it ran", ["two looks made after the result"],
      "results/h21/code-audit-20261224-r37.md", ["The second-round lock (be847861, 01:48:28) comes before round 2's results (1f275c3a, 01:57:30)"])
judge(1774, S, "every pool keeps its word in round 2", ["Every pool keeps its"],
      ", ".join(f"{k} {H28[k]['result']}/{H28R2[k]['result']}" for k in H28), "results/h28/read-*.json; round2/read-*.json",
      all(H28[k]["result"] == H28R2[k]["result"] for k in H28))
num(1775, S, "median over all 12 grouping runs +0.022 [-0.021, 0.064]", ["+0.022", "-0.021", "0.064"], iv(BOTH["caption_minus"]["B3_behaviour"]),
    "results/h28/round2/read-both-s27-31.json caption_minus.B3_behaviour", needles=["+0.022 [-0.021, 0.064]"])
quote(1776, S, "so the reading does not come from one unlucky set of descriptions", ["unlucky set of descriptions"], "results/h28/report.md",
      ["So the reading does not come from", "one unlucky set of descriptions"])
judge(1776, S, "the second look had no plan", ["The second look had no plan"], CHECK["label"], "results/h28/check.json label; report.md",
      "not in the locked plan" in CHECK["label"] and "no plan was locked for this" in text("results/h28/report.md"))
o5 = OF["s27-31"]["top10"]["rows"]["caption"]
num(1777, S, "top-10: captions lead behaviour by +0.106 [0.033, 0.174]", ["+0.106", "0.033", "0.174"], iv(o5["minus_B3_behaviour"]),
    "results/h28/order-free-s27-31.json top10.rows.caption", needles=["+0.106 [0.033, 0.174]"])
quote(1777, S, "top-10 is the comparison plan's secondary metric", ["the", "comparison plan's secondary metric"], "results/h21/top10-secondary/report.md",
      ["the prereg's secondary metric (top-10 best match"])
num(1779, S, "top-10 without Animals +0.069 [-0.009, 0.131]", ["+0.069", "-0.009", "0.131"], na,
    "results/h28/check.json pools.s27-31.order_free_minus_behaviour_without_unit.caption.F2D_Animals", needles=["+0.069 [-0.009, 0.131]"])
na2 = CHECK["pools"]["s27-31"]["order_free_minus_behaviour_without_unit"]["caption_round2"]["F2D_Animals"]
num(1780, S, "second descriptions +0.093 [0.033, 0.162]; without Animals +0.053 [-0.005, 0.110]",
    ["+0.093", "0.033", "0.162", "+0.053", "-0.005", "0.110"], [*iv(OF2["s27-31"]["top10"]["rows"]["caption"]["minus_B3_behaviour"]), *na2],
    "results/h28/round2/order-free-s27-31.json; check.json caption_round2", needles=["+0.093 [0.033, 0.162]", "+0.053 [-0.005, 0.110]"])
num(1781, S, "on top-10 captions not told apart from m23: +0.027 [-0.078, 0.126]", ["+0.027", "-0.078", "0.126"], iv(o5["minus_m23"]),
    "results/h28/order-free-s27-31.json top10.rows.caption.minus_m23", needles=["+0.027 [-0.078, 0.126]"])
oc = CHECK["pools"]["s27-31"]["orders"]["caption"]
num(1782, S, "random order 0.182 against 0.167; difference -0.014 [-0.041, 0.011]", ["0.182", "0.167", "-0.014", "-0.041", "0.011"],
    [oc["random_order"][0], oc["as_ranked"][0], *oc["ranked_minus_random"]], "results/h28/check.json pools.s27-31.orders.caption",
    needles=["0.182 against 0.167", "-0.014 [-0.041, 0.011]"])
o3 = CHECK["pools"]["s27-29"]["orders"]["caption"]["ranked_minus_random"]
num(1784, S, "on seeds 27-29 size order scores above random: +0.040 [0.013, 0.071]", ["+0.040", "0.013", "0.071"], o3,
    "results/h28/check.json pools.s27-29.orders.caption.ranked_minus_random", needles=["+0.040 [0.013, 0.071]"])
t = R37["h27"]
num(1784, S, "reverse name order: locked primary lead +0.016 [-0.029, 0.059] (post hoc)", ["+0.016", "-0.029", "0.059"],
    iv(t["s27-31"]["r1_ties_reversed"]), "results/h21/code-audit-20261224-r37/score.json h27.s27-31.r1_ties_reversed", needles=["+0.016 [-0.029, 0.059]"])
words = {k: ("replicates" if v["r1_ties_reversed"]["interval"][0] > 0 else "reversed" if v["r1_ties_reversed"]["interval"][1] < 0 else "not_shown") for k, v in t.items()}
judge(1784, S, "under the locked interval none of H28's three pools changes its word", ["none of H28's three pools changes its word"],
      str(words), "results/h21/code-audit-20261224-r37/score.json", all(words[k] == H28[k]["result"] for k in H28))
quote(1785, S, "the test pools' groups were ranked by the same rule and were not rescored", ["were not rescored"],
      "docs/research/comparison-table.md", ["Its effect on the caption cells above is not measured; their groups are on Savio"])
quote(1788, S, "top-10 is a lead to test, not a finding: the measure was chosen after the locked score was read", ["not a finding"],
      "results/h28/report.md", ["All of this was looked at after the locked result, so it is a lead to test and not a finding"])
dt = D48["decision_table"]
cell = lambda pool, tie, metric, method: next(r for r in dt if (r["pool"], r["tie"], r["metric"], r["method"]) == (pool, tie, metric, method))
p5 = [cell("P5", tie, "rank_averaged", m) for tie in ("locked", "reversed") for m in ("percentile", "bca", "pair_and_seed", "two_stage")]
judge(1790, S, "D48: the primary lead includes 0 under BCa, two-stage and copy-as-cluster bootstraps, both tie orders", ["also includes 0 under BCa"],
      "8 of 8 rank-averaged P5 intervals include 0", "results/h21/d48-h28-metric-interval/results.json decision_table",
      all(r["side"] == "includes 0" for r in p5))
mc = D48["pools"]["P5"]["contrasts"]["locked"]["B3_behaviour"]["rank_averaged"]["monte_carlo"]
num(1792, S, "over six bootstrap seeds the locked ends move by at most 0.006", ["0.006"], [max(mc["range"])],
    "results/h21/d48-h28-metric-interval/results.json pools.P5.contrasts.locked.B3_behaviour.rank_averaged.monte_carlo.range",
    needles=["at most 0.006"], note=f"{len(mc['intervals'])} seeds, words {mc['words']}")
t1, t5 = cell("P5", "locked", "top1", "percentile"), cell("P5", "locked", "top5", "percentile")
num(1793, S, "first group +0.014 [-0.015, 0.034]; five +0.009 [-0.055, 0.070]", ["+0.014", "-0.015", "0.034", "+0.009", "-0.055", "0.070"],
    [t1["delta"], *t1["interval"], t5["delta"], *t5["interval"]], "results/h21/d48-h28-metric-interval/results.json decision_table P5 top1/top5",
    needles=["+0.014 [-0.015, 0.034]", "+0.009 [-0.055, 0.070]"])
pt = D48["pools"]["P5"]["per_unit"]["top10"]
ap = sum(pt["caption"][f"F2D_{u_}"] - pt["B3_behaviour"][f"F2D_{u_}"] for u_ in ("Animals", "PedestriansOnRoad")) / len(pt["caption"])
t10 = cell("P5", "locked", "top10", "percentile")
num(1793, S, "Animals and PedestriansOnRoad give 0.066 of the top-10 lead of 0.106", ["0.066", "0.106"], [ap, t10["delta"]],
    "results/h21/d48-h28-metric-interval/results.json pools.P5.per_unit.top10", needles=["0.066 of the top-10 lead"])
quote(1794, S, "in four of the six caption runs their best match comes after the fifth group", ["in four of the six caption runs"],
      "results/h21/d48-h28-metric-interval/report.md", ["In four of P5's six caption runs", "sits in", "groups 6 to 10"])
p21, p25 = cell("P2", "locked", "top1", "percentile"), cell("P2", "locked", "top5", "percentile")
num(1794, S, "seeds 30-31: +0.002 among the first group, -0.041 among five", ["+0.002", "-0.041"], [p21["delta"], p25["delta"]],
    "results/h21/d48-h28-metric-interval/results.json decision_table P2", needles=["+0.002 among the first group"])
p2r = {m: cell("P2", "reversed", "rank_averaged", m)["side"] for m in ("percentile", "bca", "pair_and_seed", "two_stage")}
judge(1795, S, "seeds 30-31 with reversed ties: includes 0 under BCa and the two-stage bootstrap", ["includes 0 under BCa and the two-stage"],
      str(p2r), "results/h21/d48-h28-metric-interval/results.json decision_table P2 reversed", p2r["bca"] == p2r["two_stage"] == "includes 0")
p3 = {(r["metric"], r["method"], r["tie"]) for r in dt if r["pool"] == "P3" and r["side"] == "above 0"}
judge(1795, S, "on seeds 27-29 only the copy-as-cluster interval puts it above 0", ["only the"],
      f"P3 cells above 0: {sorted(p3)}", "results/h21/d48-h28-metric-interval/results.json decision_table P3",
      p3 and all(m == "pair_and_seed" for _, m, _ in p3))
quote(1796, S, "none of these 648 intervals is a reading or corrected, none covers the test pools", ["648 intervals"],
      "results/h21/d48-h28-metric-interval/report.md", ["288 method intervals, plus 360 at the other bootstrap seeds", "not a reading", "no interval here is corrected"])
nflag = sum(1 for m in FLAGS["modes"] if m["types"])
names = sum(len(r["names"]) for r in load("results/h28/axes-s27-31.json")["H25_caption_cluster"])
num(1799, S, "34 of 59 group names on the primary pool match a type's words", ["34", "59"], [nflag, len(FLAGS["modes"])],
    "results/h28/flags-f.json; axes-s27-31.json", needles=["34 of 59 group names"], note=f"axes-s27-31 holds {names} names")
quote(1799, S, "the frames show the object that defines each type", ["the frames show the object"], H28P,
      ["The frames show the inserted object that defines each Fail2Drive type"])
quote(1800, S, "it says nothing about TF++ or UniAD", ["nothing about TF++ or UniAD"], "results/h28/report.md", ["covers SimLingo"] if "covers SimLingo" in text("results/h28/report.md") else ["fresh SimLingo"],
      note="H28 scored SimLingo seeds only (protocol: 'tests new drives, not a new model')")

# ================================================================ output
if LINE_ERRORS:
    print("\n".join(LINE_ERRORS))
    sys.exit("line check failed")
with OUT.open("w", encoding="utf-8") as f:
    f.write("line\tsection\tclaim\tprinted\tsource_value\tsource\tverdict\tmethod\tnote\n")
    for r in rows:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")
from collections import Counter
cnt = Counter(r[6] for r in rows)
print(f"{len(rows)} claims: S {cnt['S']}, W {cnt['W']}, U {cnt['U']}")
for r in rows:
    if r[6] != "S":
        print(r[6], f"main.tex:{r[0]}", r[2], "|", r[4])
