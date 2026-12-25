"""F5 fact check, part B: main.tex lines 1802-2771 (Appendix E from "Reading against the dev pool" to the checklist).

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/parts/recount-B.py

Reads main.tex as committed at 7f65f8a6 (git show), so line numbers stay fixed while the working tree is edited.
Every claim asserts that its printed needles are on the named line (or the next two non-comment lines) before it is
judged. Recomputed claims read the committed json named in `source`; quoted and carried claims name the line of the
source that holds the words. Writes claims-B.tsv beside this file and prints the counts. It opens nothing under
gaps/sealed/, no UniAD data file and nothing under docs/paper/.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = "7f65f8a6"
OUT = Path(__file__).with_name("claims-B.tsv")
TEX = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:docs/mock-paper/neurips/main.tex"],
                     capture_output=True, text=True, check=True).stdout.splitlines()
rows, line_errors = [], []


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def git_date(c):
    return subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%ad", "--date=format:%Y-%m-%d %H:%M", c],
                          capture_output=True, text=True).stdout.strip()


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        if not TEX[i].lstrip().startswith("%"):
            out.append(TEX[i])
        i += 1
    t = " ".join(out)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " "), ("--", "-"), (r"\_", "_")):
        t = t.replace(a, b)
    return t


def r(x, d):
    return round(x, d)


def add(line, section, claim, printed, value, source, verdict, method, note="", needles=None):
    t = shown(line)
    for n in (needles if needles is not None else [printed]):
        if n and n not in t:
            line_errors.append(f"{line}: '{n}' not in: {t[:140]}")
    rows.append([str(line), section, claim, printed, str(value), source, verdict, method, note])


def agrees(printed, value):
    s = printed.replace("−", "-").replace(",", "").lstrip("+").rstrip("%")
    dec = len(s.split(".")[1]) if "." in s else 0
    return abs(float(s) - value) <= 10 ** -dec / 2 + 1e-9


def nums(line, section, claim, printed, values, source, note="", needles=None):
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(line, section, claim, " ".join(printed), [r(v, 4) for v in values], source, "S" if ok else "W",
        "recomputed", note, needles if needles is not None else printed)


E, F, G, H, C = "App. E", "App. F", "App. G", "App. H (Timeline)", "Checklist"

# ---------------------------------------------------------------- Appendix E, reading against the dev pool
read = load("results/h27/read.json")
ref = load("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"]
two = ["no24", "no25", "no26"]
rng = {k: (min(ref[p]["ratios"][k] for p in two), max(ref[p]["ratios"][k] for p in two))
       for k in ["m23", "m40", "j09", "B3_behaviour", "B3_infraction"]}
add(1804, E, "H27's locked reading is no conclusion, quoted in the protocol's fixed words", "no conclusion",
    f"{read['result']}; sentence matches: {'between its in-sample level and random groups' in read['sentence']}",
    "results/h27/read.json result, sentence; h27-fresh-seeds/protocol.md:41", "S", "recomputed",
    needles=["no conclusion", "fixed words"])
nums(1818, E, "m40 two-seed dev range (carried, c line)", ["1.65", "1.95"], list(rng["m40"]),
     "h27-fresh-seeds/in-sample-reference.json pools.no24-26.ratios.m40", "carried from the 2026-12-20 check, rechecked")
nums(1821, E, "infraction log fresh 1.89 against dev range 2.00 to 2.18 (carried)", ["1.89", "2.00", "2.18"],
     [read["ratios"]["B3_infraction"], *rng["B3_infraction"]], "results/h27/read.json; in-sample-reference.json")
nums(1822, E, "j09 and behaviour within about 0.02 of their lower ends (1.62 vs 1.60-1.77; 1.19 vs 1.17-1.51)",
     ["1.62", "1.60", "1.77", "1.19", "1.17", "1.51"],
     [read["ratios"]["j09"], *rng["j09"], read["ratios"]["B3_behaviour"], *rng["B3_behaviour"]],
     "results/h27/read.json ratios; in-sample-reference.json",
     f"gaps {r(read['ratios']['j09'] - rng['j09'][0], 4)} and {r(read['ratios']['B3_behaviour'] - rng['B3_behaviour'][0], 4)} ('about 0.02')")
h27b = load("results/h27b/results.json")
jr = h27b["pools"]["s30-31"]["job_read"]
fit = read["ratios"]["m23"] < rng["m23"][0] and read["ratios"]["m40"] < rng["m40"][0] \
    and jr["m23"]["ratio"] > rng["m23"][1] and jr["m40"]["ratio"] > rng["m40"][1]
add(1825, E, "finalists fall below their range in H27 but not in H27b; the infraction log (by route) also falls in H27",
    "though not in H27b", f"H27 m23 {r(read['ratios']['m23'], 3)}, m40 {r(read['ratios']['m40'], 3)}; H27b m23 "
    f"{r(jr['m23']['ratio'], 3)}, m40 {r(jr['m40']['ratio'], 3)} vs ranges {[r(x, 3) for x in rng['m23']]}, "
    f"{[r(x, 3) for x in rng['m40']]}; infraction {r(read['ratios']['B3_infraction'], 3)} < {r(rng['B3_infraction'][0], 3)}",
    "results/h27/read.json; results/h27b/results.json pools.s30-31.job_read", "S" if fit else "W", "recomputed",
    needles=["The finalists fit that in H27, though not in H27b"])
add(1833, E, "pool-size check labelled post hoc, protocol first (carried)", "A later post hoc check, protocol first",
    "results/h21/h27-pool-size/report.md:3 'Post hoc'", "results/h21/h27-pool-size/report.md", "S", "carried")
add(1846, E, "interval checks labelled post hoc, each protocol first (carried)", "Post hoc interval checks, each protocol first",
    "floor-ratio-ci, two-seed-floor, bca-floor, interval-calibration reports open 'Post hoc'", "results/h21/*/report.md:3",
    "S", "carried")
pca = load("results/h21/pca-solver-sensitivity/results.json")["pools"]
ex = pca["h27"]["arms"]["exact"]["m23"]["ratio"]["point"]
nums(1861, E, "exact PCA gives m23 1.25, still no conclusion (between 1.2 and 1.7)", ["1.25"], [ex],
     "results/h21/pca-solver-sensitivity/results.json pools.h27.arms.exact.m23.ratio", f"1.2 < {r(ex, 4)} < 1.7")
add(1861, E, "PCA is a randomized solver (Halko et al.)", "randomized solver", "sklearn PCA docstring 'randomized truncated SVD by the method of Halko et al.'",
    "results/h21/cite-audit-neurips-20261224-r38.md:69 (item 24, S)", "S", "quoted", needles=["randomized solver"])
m40 = {a: v["m40"]["ratio"]["interval"] for a, v in pca["h27x3"]["arms"].items()}
moves = any(lo <= 1 for lo, _ in m40.values()) and any(lo > 1 for lo, _ in m40.values())
add(1862, E, "m40's three-seed interval against 1 moves with the PCA seed (carried)", "moves with the PCA seed",
    {a: r(v[0], 3) for a, v in m40.items()}, "pca-solver-sensitivity/results.json pools.h27x3.arms.*.m40.ratio.interval",
    "S" if moves else "W", "carried", needles=["moves with the PCA seed"])
add(1862, E, "test-pool, TF++ and UniAD axes unchecked under exact PCA (carried)", "UniAD axes are",
    "report: 'The test pool, TF++ and UniAD axes ... are not checked'", "results/h21/pca-solver-sensitivity/report.md, What this cannot show",
    "S", "carried")

# ---------------------------------------------------------------- against random dev-pool sets (floor-ratio-ci, D27, D34, D39, D41-D43)
fr = load("results/h21/floor-ratio-ci/ratios.json")
d = fr["h27_minus_h21b_67"]
add(1867, E, "random-set check labelled post hoc, protocol first (carried)", "A post hoc check, protocol first",
    "floor-ratio-ci/report.md:3 'Post hoc, descriptive'; protocol 07efa8e before run.py", "results/h21/floor-ratio-ci/report.md", "S", "carried")
nums(1870, E, "share of draws at or below the fresh ratio: m23, m40, behaviour, infraction log (%)",
     ["1.8", "4.2", "4.6", "7.5"], [100 * d[k]["h21b_67_share_at_or_below_h27_point"] for k in ["m23", "m40", "B3_behaviour", "B3_infraction"]],
     "results/h21/floor-ratio-ci/ratios.json h27_minus_h21b_67.*.h21b_67_share_at_or_below_h27_point",
     "1.85 and 4.15 are rounding ties (taken either way, as in the 2026-12-20 checks)", needles=["1.8", "4.2", "4.6", "7.5"])
nums(1871, E, "fresh minus draws for m23", ["-0.70", "-1.70", "-0.16"], [d["m23"]["difference"], *d["m23"]["interval"]],
     "floor-ratio-ci/ratios.json h27_minus_h21b_67.m23", needles=["-0.70", "-1.70", "-0.16"])
ok = all(d[k]["interval"][0] < 0 < d[k]["interval"][1] for k in ["m40", "B3_behaviour", "B3_infraction"])
add(1872, E, "the intervals of m40, behaviour and the infraction log include 0", "include 0",
    {k: [r(x, 3) for x in d[k]["interval"]] for k in ["m40", "B3_behaviour", "B3_infraction"]},
    "floor-ratio-ci/ratios.json h27_minus_h21b_67", "S" if ok else "W", "recomputed", needles=["include 0"])
d27 = load("results/h21/h27-three-seed-robust/results.json")["A"]["rows"]["m23"]["three_minus_h21b"]
nums(1876, E, "D27 three-seed minus full dev pool for m23, includes 0", ["+0.67", "-0.21", "1.38"], [d27["point"], *d27["interval"]],
     "results/h21/h27-three-seed-robust/results.json A.rows.m23.three_minus_h21b", needles=["+0.67", "-0.21", "1.38"])
d34 = load("results/h21/h27-three-seed-bca/results.json")["gap_h21b_minus_three_seed"]["m23"]
nums(1879, E, "D34 BCa interval of the three-seed gap (sign flipped), excludes 0", ["0.10", "1.68"],
     [-d34["bca"]["interval"][1], -d34["bca"]["interval"][0]], "results/h21/h27-three-seed-bca/results.json gap_h21b_minus_three_seed.m23.bca")
d39 = load("results/h21/paired-gap-coverage/results.json")
d41 = load("results/h21/paired-gap-coverage-size/results.json")["sizes"]
s50 = d39["summary"]["refit"]
s30, s70 = d41["0.3"]["summary"]["refit"], d41["0.7"]["summary"]["refit"]
cnt = [s30["rescaled"]["bca"]["rows"]["m23"]["above"], s30["raw"]["bca"]["rows"]["m23"]["above"],
       s50["rescaled"]["bca"]["rows"]["m23"]["above"], s50["raw"]["bca"]["rows"]["m23"]["above"],
       s70["rescaled"]["bca"]["rows"]["m23"]["above"], s70["raw"]["bca"]["rows"]["m23"]["above"]]
calls = [d41["0.3"]["reading"]["calls"]["rescaled"]["bca"]["m23"]["upper"], d41["0.3"]["reading"]["calls"]["raw"]["bca"]["m23"]["upper"],
         d39["reading"]["calls"]["rescaled"]["bca"]["m23"]["upper"], d39["reading"]["calls"]["raw"]["bca"]["m23"]["upper"],
         d41["0.7"]["reading"]["calls"]["rescaled"]["bca"]["m23"]["upper"], d41["0.7"]["reading"]["calls"]["raw"]["bca"]["m23"]["upper"]]
ok = cnt[2] == 37 and cnt[4] == 14 and cnt[5] == 7 and calls == ["too low"] * 5 + ["not shown off"] and round(0.025 * 300) == 8
add(1879, E, "refit coverage tests: that lower end too high at 30 and 50 pairs (37 of 300 at 50, about 8), at 70 only rescaled (14 of 100; raw 7)",
    "37 misses in 300", f"BCa upper-end misses (D39/D41 orientation) 30r/30raw/50r/50raw/70r/70raw = {cnt}; calls {calls}",
    "paired-gap-coverage/results.json summary.refit; paired-gap-coverage-size/results.json sizes.{0.3,0.7}", "S" if ok else "W",
    "recomputed", "true of the refit arm, which these tests' readings use; see the next row", needles=["37 misses in 300", "14 of 100", "unrescaled, 7"])
cov = {}
for name, summ in [("30", d41["0.3"]["summary"]), ("50", d39["summary"]), ("70", d41["0.7"]["summary"])]:
    for arm in ["refit", "fixed"]:
        for sc in ["rescaled", "raw"]:
            cov[f"{name}/{arm}/{sc}"] = [m for m in ["percentile", "basic", "bca"] if summ[arm][sc][m]["rows"]["m23"]["call"] == "calibrated"]
refit_ok = all(cov[f"{s}/refit/rescaled"] == [] and cov[f"{s}/refit/raw"] == ["percentile"] for s in ["30", "50", "70"])
fixed_ok = all(cov[f"{s}/fixed/rescaled"] == [] and cov[f"{s}/fixed/raw"] == ["percentile"] for s in ["30", "50", "70"])
add(1879, E, "Rescaled, no method has calibrated two-sided coverage; unrescaled, only the percentile one does (unscoped)",
    "only the percentile one does", {k: v for k, v in cov.items()},
    "paired-gap-coverage/results.json and paired-gap-coverage-size/results.json summary.{refit,fixed}.*.*.rows.m23.call",
    "S" if refit_ok else "W", "recomputed",
    f"holds on the refit arm ({refit_ok}), the tests' primary arm, whose numbers the sentence before prints (37 of 300, 14 of 100); "
    f"the fixed-axes arm, 'descriptive only' (paired-gap-coverage/report.md:143-160), differs ({fixed_ok})",
    needles=["Rescaled, no method has calibrated two-sided coverage", "only the percentile one does"])
d42 = load("results/h21/paired-gap-double-bootstrap/results.json")["summary"]
d43 = load("results/h21/d42-seed-streams/results.json")["summary"]
a42, a43 = d42["refit"]["raw"]["bca"]["rows"]["m23"]["above"], d43["refit"]["raw"]["bca"]["rows"]["m23"]["above"]
ok = a42 == 12 and a43 == 15 and 0.025 * 200 == 5 and a42 < 13 <= a43
add(1879, E, "two double bootstraps (refit) on either side of the bar: 12, then 15 in a rerun; about 5 expected, 13 too high",
    "12 misses in 200", f"BCa misses {a42} (D42), {a43} (D43); 0.025 x 200 = 5; bar 13 (d42-seed-streams/report.md:16)",
    "paired-gap-double-bootstrap and d42-seed-streams results.json summary.refit.raw.bca.rows.m23.above", "S" if ok else "W",
    "recomputed", needles=["12 misses in 200", "15 in a rerun", "about 5 are expected", "13 counts as too high"])
below = [s["refit"]["raw"][m]["rows"]["m23"]["below"] for s in (d42, d43) for m in ["percentile", "basic", "bca"]]
ok = min(below) == 30 and max(below) == 57 and min(below) >= 13
add(1879, E, "in both runs every method's upper end is too low (30 to 57 misses)", "30 to 57 misses", below,
    "D42/D43 results.json summary.refit.raw.*.rows.m23.below", "S" if ok else "W", "recomputed", needles=["30 to 57 misses"])
f42, f43 = d42["fixed"]["raw"]["bca"]["rows"]["m23"]["above"], d43["fixed"]["raw"]["bca"]["rows"]["m23"]["above"]
pc = [[m for m in ["percentile", "basic", "bca"] if s["fixed"]["raw"][m]["rows"]["m23"]["call"] == "calibrated"] for s in (d42, d43)]
ok = (f42, f43) == (10, 8) and max(f42, f43) < 13 and set(pc[0]) & set(pc[1]) == {"percentile"}
add(1879, E, "with original groups kept, that lower end not called (10 and 8 misses); only the percentile method calibrated in both runs",
    "10 and 8 misses", f"fixed BCa misses {f42}, {f43}; calibrated D42 {pc[0]}, D43 {pc[1]}",
    "D42/D43 results.json summary.fixed.raw.*.rows.m23", "S" if ok else "W", "recomputed", needles=["10 and 8 misses"])
add(1879, E, "double bootstrap cited to Hall and Martin (1988)", "double bootstraps", "abstract: 'a very general form of bootstrap iteration'",
    "results/h21/cite-audit-neurips-20261224-r38.md:70 (item 25, S)", "S", "quoted", needles=["double bootstraps"])
nums(1885, E, "finite-population factor and m23 sensitivity interval (carried)", ["1.74", "-2.21", "0.29"],
     [fr["fpc_stretch"], *d["m23"]["sensitivity_interval"]], "floor-ratio-ci/ratios.json fpc_stretch, h27_minus_h21b_67.m23.sensitivity_interval",
     needles=["1.74"])
d1 = fr["deviation_d1_h27_refit"]["h27_minus_h21b_67"]["m23"]["interval"]
nums(1887, E, "refitting m23 on the fresh pool in every draw (D1) gives an interval including 0", ["-1.50", "0.50"], d1,
     "floor-ratio-ci/ratios.json deviation_d1_h27_refit.h27_minus_h21b_67.m23.interval", needles=["Refitting m23"])
rows_in = sorted(fr["h27_minus_h21b_67"].keys())
add(1891, E, "query-mean, j09 and img-mean-allseq were left out of the check", "were left out", rows_in,
    "floor-ratio-ci/ratios.json h27_minus_h21b_67 rows", "S" if rows_in == sorted(["m23", "m40", "B3_infraction", "B3_behaviour"]) else "W",
    "recomputed", needles=["were left out"])

# ---------------------------------------------------------------- intervals inside the dev pools
add(1910, E, "third check: 300 sub-pools of 50 of 100 pairs; m23 below BCa lower end 12.3%, basic 10.3%, vs 2.5%; percentile 0 of 300",
    "A third check", "BCa 0.123, basic 0.103 of 300; percentile 0 of 300",
    "results/h21/interval-calibration/report.md:13-16 (tag at main.tex:1909)", "S", "quoted",
    "only the opening words changed (r46); numbers on 1892-1894 unchanged", needles=["A third check"])
add(1923, E, "30 and 70 pairs: overcorrection not shown at 30 (6 of 100 each), found at 70 (15 of 100) only on rescaled ends",
    "6 of 100", "30: 6 of 100 each [0.012, 0.164]; 70: 15 of 100 rescaled, 7 of 100 raw [0.017, 0.178]",
    "results/h21/interval-calibration-size/report.md, Answer", "S", "quoted", needles=["6 of 100", "15 of 100", "rescaled for overlap"])
add(1928, E, "these single-pool tests used no 100-pair pool and held groups fixed", "held each row's groups fixed",
    "50-pair (300) and 30/70-pair (100) sub-pools; fixed axes", "interval-calibration report (tag main.tex:1909, 'fixed axes'); interval-calibration-size report:10-11",
    "S", "quoted", needles=["held each row's groups fixed"])
add(1932, E, "three fresh seeds: percentile 0 of 300; BCa 18, basic 15, rule calls BCa only; raw 9 and 8, neither called",
    "18 and 15", "BCa 18/300 [0.027, 0.111] called; basic 15/300 [0.021, 0.098] not; raw 9 and 8 not called; percentile 0",
    "results/h21/h27-interval-calibration/report.md, Answer (B, C)", "S", "quoted", needles=["0 of 300", "18 and 15"])

# ---------------------------------------------------------------- rank transfer, freeze rule
add(1943, E, "rank transfer: protocol first, 24 rows on the dev pool and H27 (carried)", "24 rows",
    "24 rows: 20 best H21b rows + 4", "results/h21/rank-transfer/report.md:25", "S", "carried")
add(1945, E, "four rows not chosen on the dev pool: behaviour, infraction log, query-mean, img-mean-allseq", "not chosen there",
    "'plus B3-behaviour, B3-infraction, query-mean and img-mean-allseq'", "results/h21/rank-transfer/report.md:25", "S", "quoted",
    needles=["not chosen there"])
why = load("results/h21/rank-transfer-why/why.json")["post_protocol_descriptive"]["named_top10_variance_shares"]
nums(1960, E, "PedestriansOnRoad carries 100% and 98% of the dev score's spread among the 20 searched rows (post_protocol_descriptive)",
     ["100", "98"], [100 * why["h21b:searched"]["F2D_PedestriansOnRoad"], 100 * why["h27:searched"]["F2D_PedestriansOnRoad"]],
     "results/h21/rank-transfer-why/why.json post_protocol_descriptive.named_top10_variance_shares.*:searched",
     "9 and 6 failing routes: report Answer; 'computed outside that check's protocol' = post_protocol_descriptive", needles=["100%"])
add(1973, E, "freeze rule: no row's interval against m23 wholly above 0 on any of four scores; median width 1.59; largest lead 0.40",
    "1.59", "highest lower ends -0.004, -0.29, 0.000, -0.004; width 1.59; lead +0.40 (j68); 0 rows frozen",
    "results/h21/freeze-rule/report.md, Answer", "S", "quoted", needles=["four candidate scores", "1.59", "0.40"])

# ---------------------------------------------------------------- seed copies, single seeds, secondary metric
sr = load("results/h21/seed-repeat-inflation/seed-repeat.json")["pools"]
pr = {p: sr[p]["scoring"]["pair"]["rows"] for p in ["h21b", "h27"]}
nums(2026, E, "pair-counted ratios dev pool to H27: infraction log 1.56 to 1.63, behaviour 1.12 to 1.22",
     ["1.56", "1.63", "1.12", "1.22"], [pr["h21b"]["B3_infraction"]["ratio"]["point"], pr["h27"]["B3_infraction"]["ratio"]["point"],
                                        pr["h21b"]["B3_behaviour"]["ratio"]["point"], pr["h27"]["B3_behaviour"]["ratio"]["point"]],
     "results/h21/seed-repeat-inflation/seed-repeat.json pools.*.scoring.pair.rows")
add(2047, E, "split by seed (post hoc): 52 to 66 failing on dev seeds; m23 near 1 on every seed; fresh 0.93 and 1.32",
    "52 to 66", "failing 52, 56, 66 (seeds 24-26); m23 1.09, 1.01, 1.04, 0.93, 1.32; report opens 'Post hoc, descriptive'",
    "results/h21/per-seed-floor/report.md:3, Table", "S", "quoted", needles=["post hoc", "52 to 66", "0.93", "1.32"])
nums(2064, E, "m23's two-seed top-10 ratio under exact PCA (carried)", ["1.66"], [pca["h27"]["arms"]["exact"]["m23"]["top10"]["ratio"]],
     "pca-solver-sensitivity/results.json pools.h27.arms.exact.m23.top10.ratio")

# ---------------------------------------------------------------- Appendix F, closed loop
sp = load("results/closed-loop/score-P.json")["arms"]
inf0 = sp["A0"]["infractions"]
nums(2157, F, "PlanT A0: layout collisions 581 of 821 infractions", ["581", "821"], [inf0["collisions_layout"], sum(inf0.values())],
     "results/closed-loop/score-P.json arms.A0.infractions")
add(2158, F, "PlanT's list holds static objects from construction scenarios only (PlanT 2.0 App. B)", "construction scenarios only",
    "'Static objects are only included from construction scenarios'", "results/h21/cite-audit-neurips-20261224-r38.md:64 (item 19, S); main.tex:1041 tag (r37 P9)",
    "S", "quoted", "labelled 'unchecked on these drives' in the text")
lay = [sp[a]["infractions"]["collisions_layout"] for a in ["A0", "A1", "A2", "A3"]]
ok = lay == [581, 579, 627, 664] and lay[2] > lay[0] and lay[3] > lay[0]
add(2160, F, "layout collisions more frequent in the targeted arms (A2, A3): 581, 579, 627, 664", "581 (A0)", lay,
    "results/closed-loop/score-P.json arms.*.infractions.collisions_layout", "S" if ok else "W", "recomputed",
    needles=["581 (A0)", "579 (A1), 627 (A2) and 664 (A3)"])
add(2170, F, "hazard list saw no failure and no benchmark name; a flag marks a shared driving word, not a leak", "no benchmark name",
    "hazards.json: 'no rollouts, no benchmark named'; guard flags after one rewrite for hazard01 and hazard07",
    "results/closed-loop/README.md:11; results/closed-loop/hazard/summary.json (tag main.tex:2166)", "S", "quoted",
    needles=["no benchmark name", "shared driving word"])
holm = load("results/closed-loop/holm.json")
ok = holm["T"]["H1_p"] < holm["P"]["H1_p"] and holm["T"]["H1_level"] == 0.025 and not holm["T"]["H1_passes"] \
    and not holm["T"]["H2_tested"] and not holm["P"]["H2_tested"] and holm["P"]["H1_p"] > 0.05
add(2173, F, "Holm over the two lanes' H1: Lane T p 0.027 misses 0.025, neither H2 tested; Lane P's listed 0.05 is the unreached second step; p 0.43 fails any level",
    "p = 0.027", f"T p {r(holm['T']['H1_p'], 4)} level {holm['T']['H1_level']} passes {holm['T']['H1_passes']}; P p {r(holm['P']['H1_p'], 3)} level {holm['P']['H1_level']}; H2 tested {holm['T']['H2_tested']}, {holm['P']['H2_tested']}",
    "results/closed-loop/holm.json", "S" if ok else "W", "recomputed", needles=["Holm's method"])
nums(2177, F, "Lane T p and first-step level", ["0.027", "0.025"], [holm["T"]["H1_p"], holm["T"]["H1_level"]], "results/closed-loop/holm.json T")
nums(2180, F, "Lane P p", ["0.43"], [holm["P"]["H1_p"]], "results/closed-loop/holm.json P.H1_p")
add(2184, F, "H4 runners keep CARLA Leaderboard 2.0's minimum-speed penalty, which Bench2Drive's score drops", "minimum-speed penalty",
    "B2D Sec. 3.3 speed check 'excluded from the driving score calculation'; Table 7 'Too Slow 0.70' designed by Leaderboard v2",
    "results/h21/cite-audit-neurips-20261224-r38.md:65 (item 20); cite audit r15 tag main.tex:2146", "S", "quoted")
add(2195, F, "Lane T dry run: replay 30,535 of 34,000 frames, same in every arm; A2's third target 1,931 of 2,266", "30,535",
    "'replay 30,535 of 34,000 frames, the same replay for every arm; caption target 3 has 1,931 of its 2,266'",
    "docs/prereg-closed-loop.md:49-52", "S", "quoted", needles=["30,535", "34,000", "1,931", "2,266"])
add(2194, F, "Lane T replay from the generic data's Town12 list; differs only in the targeted tenth; Lane P replay a sample of PlanT's set (carried)",
    "Town12", "prereg-closed-loop.md:47-54; 20% of 34,000 of about 64,500 frames", "docs/prereg-closed-loop.md", "S", "carried")

# ---------------------------------------------------------------- Appendix G
sim = load("results/h21/rescore-final/simlingo/score.json")["units_rule"]["simlingo"]
units = [u for u in sim["admitted"] if u != "F2D_Wall"]
fs = [sim["counts"][u]["fail_slice"] for u in units]
ct = text("docs/research/comparison-table.md").splitlines()
ok = len(units) == 7 and min(fs) == 6 and max(fs) == 46 and "16/30" in ct[6] and "11/30" in ct[6] and "837 failing" in ct[5]
add(2209, G, "UniAD's two units hold 16 and 11 of 837 failing routes; SimLingo's seven hold 6 to 46", "16 and 11 of 837",
    f"SimLingo primary fail_slice {sorted(fs)}; UniAD 16/30, 11/30, 837 failing", "rescore-final/simlingo/score.json units_rule; comparison-table.md:6-7",
    "S" if ok else "W", "recomputed", needles=["16 and 11 of 837", "6 to 46"])
qm, im = ct[12].split("|")[2], ct[13].split("|")[2]
ok = "0.138]" in qm and "0.160]" in im
add(2221, G, "a tie is not evidence of no difference: activation upper ends 0.138 and 0.160 on UniAD", "0.138 and 0.160",
    f"query-mean {qm.strip()}; img-mean {im.strip()}", "docs/research/comparison-table.md:13-14", "S" if ok else "W", "recomputed",
    needles=["A tie is not evidence"])
add(2228, G, "coverage tests score floor ratios (or their gap) on SimLingo; none tests Finding 1's score differences (UniAD units on at most 10 pairs) or H28; none uses H27b's pool",
    "at most 10 pairs", "7 coverage protocols score floor ratios or their gap; UniAD units 5 pairs each; all predate H27b's routes (2026-12-23 15:24)",
    "protocols of interval-calibration(-size), h27-interval-calibration, paired-gap-coverage(-size), paired-gap-double-bootstrap, d42-seed-streams",
    "S", "quoted", needles=["None tests the", "at most 10 pairs", "none uses H27b's pool"])
h28 = load("results/h28/read-s27-31.json")
cm = h28["caption_minus"]["B3_behaviour"]
ok = h28["result"] == "not_shown" and agrees("0.06", cm["interval"][1])
add(2232, G, "H28, Finding 1's only test after the final read, does not show the lead; interval allows 0.06; no TF++/UniAD test",
    "0.06", f"{h28['result']}, +{r(cm['delta'], 4)} [{r(cm['interval'][0], 4)}, {r(cm['interval'][1], 4)}]; H29 locked, not started",
    "results/h28/read-s27-31.json; research/findings.md Open questions", "S" if ok else "W", "recomputed",
    needles=["Finding 1 is not shown again on new drives", "0.06"])
add(2258, G, "leaving the lane fails here as in Bench2Drive's rule; Fail2Drive's parser ignores it; B2D paper asks no rule infractions, drops the speed check; exemption in merge script",
    "f2d_result_parser.py", "IGNORED_INFRACTIONS_FOR_SUCCESS = {min_speed_infractions, outside_route_lanes}; merge_route_json.py:20-25; B2D Sec. 3.3",
    "results/h21/cite-audit-neurips-20261224-r38.md:51, :53 (items 6, 8); r52 tag main.tex:2256", "S", "quoted",
    needles=["f2d_result_parser.py", "exemption for low speed itself is in its merge script"])


def lane_only(path):
    n = f = k = 0
    for ln in (ROOT / path).read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        rec = json.loads(ln)
        n += 1
        if rec.get("success") is False:
            f += 1
            if {a for a, v in (rec.get("infractions") or {}).items() if v} == {"outside_route_lanes"}:
                k += 1
    return k, f


lo = [lane_only(p) for p in ["results/savio/f2d-test-simlingo/routes.jsonl", "results/h21/h21b/routes.jsonl",
                             "results/h27/routes.jsonl", "results/savio/f2d-h27/res-s30-31/routes.jsonl"]]
ok = lo == [(3, 357), (3, 174), (4, 126), (0, 127)]
add(2262, G, "lane-only failures: 3 of 357 (test), 3 of 174 (dev), 4 of 126 (H27), 0 of 127 (H27b)", "3 of the test pool's 357", lo,
    "routes.jsonl of the four SimLingo pools (success false, infractions == {outside_route_lanes})", "S" if ok else "W", "recomputed",
    needles=["3 of the test pool's 357", "3 of the dev pool's 174", "4 of H27's 126", "none of H27b's 127"])
add(2273, G, "Fail2Drive's paper was public five months before the model's release", "five months",
    "arXiv 2604.08535v1 published 2026-04-09; model announced 2026-09-22: 5.4 months", "results/h21/cite-audit-neurips-20261224-r38.md:61 (item 16)",
    "S", "quoted", needles=["five months"])
add(2274, G, "it saw frames and never a type name; on blank frames it named no type", "blank frames",
    "four grey frames, 0 names matched", "docs/research/experiments/f2d-views-caption/protocol.md:109-116", "S", "quoted",
    needles=["blank frames it named no type"])
r1 = {p: load(f"results/h28/read-{p}.json")["caption_minus"]["B3_behaviour"]["delta"] for p in ["s27-31", "s27-29", "s30-31"]}
r2 = {p: load(f"results/h28/round2/read-{p}.json")["caption_minus"]["B3_behaviour"]["delta"] for p in ["s27-31", "s27-29", "s30-31"]}
part = max(abs(r1[p] - r2[p]) for p in ["s27-29", "s30-31"])
nums(2281, G, "a second description round moved the lead +0.021 to +0.023, and by at most 0.011 on the two parts",
     ["+0.021", "+0.023", "0.011"], [r1["s27-31"], r2["s27-31"], part], "results/h28/read-*.json; results/h28/round2/read-*.json caption_minus.B3_behaviour",
     "only rerun recorded; none on the test pools or another model", needles=["+0.021", "+0.023"])
pi, bi = d34["interval"], d34["bca"]["interval"]
ok = pi[0] < 0 < pi[1] and bi[1] < 0
add(2346, G, "the three-seed gap's reading depends on the interval method", "depends on the interval method",
    f"percentile {[r(x, 3) for x in pi]} includes 0; BCa {[r(x, 3) for x in bi]} does not", "h27-three-seed-bca/results.json", "S" if ok else "W",
    "recomputed", needles=["depends on the interval method"])
add(2355, G, "secondary metric computed post hoc, protocol first, on the dev pool and H27, not UniAD or pooled (carried)", "protocol first",
    "results/h21/top10-secondary/report.md:1-3", "results/h21/top10-secondary/report.md", "S", "carried")
gs = load("results/h21/grid-shares-merged/counts.json")
nums(2378, G, "grid shares: query-mean 7% (10%), infraction log 94% (91%), H27 75% (75%), over m23 67% (66%) (carried)",
     ["7", "10", "94", "91", "75", "75", "67", "66"],
     [100 * gs["h21b"]["query-mean > B3_behaviour"]["share"], 100 * gs["h21b"]["query-mean > B3_behaviour"]["share_distinct"],
      100 * gs["h21b"]["B3_infraction > B3_behaviour"]["share"], 100 * gs["h21b"]["B3_infraction > B3_behaviour"]["share_distinct"],
      100 * gs["h27_two_seed"]["B3_infraction > B3_behaviour"]["share"], 100 * gs["h27_two_seed"]["B3_infraction > B3_behaviour"]["share_distinct"],
      100 * gs["h27_two_seed"]["B3_infraction > m23"]["share"], 100 * gs["h27_two_seed"]["B3_infraction > m23"]["share_distinct"]],
     "results/h21/grid-shares-merged/counts.json", needles=["7%", "94%"])
nums(2385, G, "three fresh seeds: infraction log's lead held in 78% (61%) (carried)", ["78", "61"],
     [100 * gs["h27_three_seed"]["B3_infraction > B3_behaviour"]["share"], 100 * gs["h27_three_seed"]["B3_infraction > B3_behaviour"]["share_distinct"]],
     "results/h21/grid-shares-merged/counts.json h27_three_seed", needles=["78%"])
add(2387, G, "the caption row was not in the metric-admission grid", "The caption row was not in it.",
    "six rows: m23, m40, query-mean, img-mean-allseq, both B3 rows; no caption axes on these pools",
    "results/h21/metric-admission-sensitivity/report.md (tag main.tex:2370)", "S", "quoted")
of = load("results/h28/order-free-s30-31.json")
ra, tt = of["rank_averaged"]["rows"], of["top10"]["rows"]
nums(2391, G, "H27b pool: infraction log over behaviour, rank-averaged and top-10; m23 top-10 (post hoc)",
     ["+0.035", "0.004", "0.072", "+0.014", "-0.025", "0.060", "+0.059", "-0.044", "0.153"],
     [ra["B3_infraction"]["minus_B3_behaviour"]["delta"], *ra["B3_infraction"]["minus_B3_behaviour"]["interval"],
      tt["B3_infraction"]["minus_B3_behaviour"]["delta"], *tt["B3_infraction"]["minus_B3_behaviour"]["interval"],
      tt["m23"]["minus_B3_behaviour"]["delta"], *tt["m23"]["minus_B3_behaviour"]["interval"]],
     "results/h28/order-free-s30-31.json {rank_averaged,top10}.rows.*.minus_B3_behaviour", needles=["+0.035", "+0.014"])
ofp = load("results/h28/order-free-s27-31.json")
ra5, tt5 = ofp["rank_averaged"]["rows"]["caption"]["minus_B3_behaviour"], ofp["top10"]["rows"]["caption"]["minus_B3_behaviour"]
ok = ra5["interval"][0] < 0 < ra5["interval"][1] and tt5["interval"][0] > 0 and "+0.069 [-0.009, 0.131]" in text("results/h28/report.md")
add(2394, G, "H28 pool: caption lead not shown rank-averaged, above 0 at top-10, not without Animals (post hoc)", "Animals",
    f"rank-avg [{r(ra5['interval'][0], 3)}, {r(ra5['interval'][1], 3)}]; top-10 +{r(tt5['delta'], 3)} [{r(tt5['interval'][0], 3)}, {r(tt5['interval'][1], 3)}]; without Animals +0.069 [-0.009, 0.131]",
    "results/h28/order-free-s27-31.json; results/h28/report.md:53", "S" if ok else "W", "recomputed", needles=["rank-averaged score and is above 0 on top-10"])
add(2395, G, "no committed file gives a caption top-10 score on the three test pools", "No committed file gives",
    "comparison-table.md:129-131 'The test pools' cells were not scored at other metrics'; git grep of results json finds caption top-10 only on H28 pools",
    "docs/research/comparison-table.md:129-131", "S", "quoted")
add(2443, G, "crash-type null: infraction lead +0.081 [0.036, 0.121] falls to -0.008 [-0.033, 0.012]; m23 0.79 (carried)", "+0.081",
    "report Leads table and Answer", "results/h21/failure-type-null/report.md:14-15, :63, :81", "S", "carried", needles=[])
add(2454, G, "both crash-type checks descriptive, dev-pool only, without caption groups (carried)", "dev-pool only",
    "failure-type-null and -pairs reports", "results/h21/failure-type-null*/report.md", "S", "carried")

# ---------------------------------------------------------------- Appendix H, timeline
ok = git_date("1027a01a").startswith("2026-12-23") and git_date("bbda6206").startswith("2026-12-23") and h27b["result"] == "high"
add(2504, H, "2026-12-23: H27b planned, driven and read on seeds 30 and 31: high", "2026-12-23",
    f"protocol 1027a01a {git_date('1027a01a')}; read bbda6206 {git_date('bbda6206')}; result {h27b['result']}; drives on 2026-12-23 (report:38)",
    "git log; results/h27b/results.json; results/h27b/report.md:4, :38", "S" if ok else "W", "recomputed")
ok = git_date("7c8b2b77").startswith("2026-12-24") and git_date("6bbb8252").startswith("2026-12-24") and h28["result"] == "not_shown"
add(2507, H, "2026-12-24: H28 planned and read on seeds 27 to 31: caption lead not shown", "2026-12-24",
    f"protocol 7c8b2b77 {git_date('7c8b2b77')}; result 6bbb8252 {git_date('6bbb8252')}; {h28['result']}",
    "git log; results/h28/read-s27-31.json", "S" if ok else "W", "recomputed")

# ---------------------------------------------------------------- checklist
ok = git_date("a101bb5c") < "2026-12-09" and "before any frame of seeds 27 to 31 is exported or shown to a model" in text(
    "docs/research/experiments/h28-fresh-captions/protocol.md")
add(2543, C, "fresh-seed tests locked: H27's and H27b's rules before their routes ran, H28's before its frames were captioned", "called locked",
    f"H27 protocol a101bb5c {git_date('a101bb5c')} 'before any route drives', seed 27 started 2026-12-09; H27b 1027a01a 'before any route'; H28 7c8b2b77 01:34, captions from 01:40 (code audit r37)",
    "h27-fresh-seeds/protocol.md:3; h28-fresh-captions/protocol.md:3; results/h21/code-audit-20261224-r37.md, File times", "S" if ok else "W",
    "recomputed", needles=["called locked"])
outside = {"H28 second round (one of the 49, r53 recount tag main.tex:2249)": (ROOT / "results/h28/round2/read-s27-31.json").exists()
           and not (ROOT / "results/h28/round2/report.md").exists(),
           "H28 order-free check (post hoc, no plan)": "Every new number here is post hoc" in " ".join(text("results/h28/check.md").split())}
add(2549, C, "post hoc checks and audits come from their own reports under results/h21/ (one, fixed-units, under results/h27/)",
    "(one, fixed-units, under results/h27/)",
    f"also outside results/h21/: {[k for k, v in outside.items() if v]}; round 2 has no report of its own (results/h28/round2/read-*.json, "
    "numbers in results/h28/report.md, plan h28-fresh-captions/second-round.md); the order-free check is results/h28/check.md, check.json, order-free-*.json",
    "results/h28/round2/; results/h28/check.md:3-4; main.tex:2249", "W" if any(outside.values()) else "S", "recomputed",
    "the exception list names one folder outside results/h21/ and misses two H28 looks under results/h28/",
    needles=["their own reports under", "fixed-units}, under"])
pd = h28["ratios"]
ok = not any(isinstance(v, dict) for v in pd.values())
add(2630, C, "ratio intervals exist only for SimLingo's dev pool, its subsets, H27 and H27b", "H27 and H27b",
    "results/h28/read-*.json ratios are points only; D45/D46/D48 results.json hold no ratio interval", "results/h28/read-s27-31.json ratios",
    "S" if ok else "W", "recomputed")
gpu = [i + 1 for i, t in enumerate(TEX) if not t.lstrip().startswith("%") and ("A40" in t or "A5000" in t)]
ok = all(1484 <= ln <= 1704 or ln in (2658, 2667) for ln in gpu)
add(2658, C, "apart from this item, GPU types only for H27 and H27b (Appendix E)", "A40 and A5000",
    f"non-comment lines naming A40/A5000: {gpu}", "main.tex at 7f65f8a6 (grep)", "S" if ok else "W", "recomputed")
add(2665, C, "H27 and H27b costs only estimates (about 1,650 and 800 SU); H28's model calls have no recorded cost", "1,650",
    "H27: about 1,100 SU + about 550 SU (seed 29 amendment); H27b: about 800 SU (estimate); H28 protocol Cost gives call counts only",
    "h27-fresh-seeds/protocol.md:55, :112; h27b-seeds-30-31/protocol.md:78; h28-fresh-captions/protocol.md:62-65", "S", "quoted",
    needles=["1,650", "800 SU"])
add(2702, C, "no model released, nothing packaged (item 5); repo holds code, reports and some simulated driving outcomes", "nothing is packaged",
    "item 5 (main.tex:2593-2595); git ls-files results (r22 tag main.tex:2700)", "main.tex:2593; :2700", "S", "quoted")
keys = {"carla2017", "gerstenecker2026fail2drive", "jia2024bench2drive", "Renz2025cvpr", "jaeger2023hidden", "gerstenecker2025plant2",
        "hu2023uniad", "anthropic2026opus55"}
cited = " ".join(TEX)
ok = all(k in cited for k in keys)
add(2715, C, "every benchmark, simulator and driving model is cited, the language model by its announcement page", "Every benchmark",
    f"cited keys present: {ok} ({sorted(keys)})", "main.tex \\cite keys; refs.bib", "S" if ok else "W", "recomputed")
lic = [i + 1 for i, t in enumerate(TEX) if not t.lstrip().startswith("%") and "licence" in t.lower() and not 2706 <= i + 1 <= 2728]
add(2716, C, "the paper states no licence outside this item", "states no licence", f"non-comment lines outside item 12 naming a licence: {lic}",
    "main.tex:2593 'The study repository is public under an MIT licence'", "W" if lic else "S", "recomputed",
    "item 5 states the repository's own licence; the claim holds for existing assets' licences only (item 13: the repository is not offered as an asset)")
add(2720, C, "project records SimLingo's dataset under a Wayve non-commercial licence", "Wayve non-commercial",
    "'SimLingo dataset: Wayve non-commercial licence.'", "upstream-99p/docs/MASTER_HANDOFF.md:218", "S", "quoted")
add(2721, C, "assets' pages (read 2026-12-23): Bench2Drive CC BY-NC-ND; CARLA MIT/CC BY; TF++ weights CC BY; PlanT MIT/Apache-2.0; UniAD weights Apache-2.0, code CC BY-NC-ND",
    "CC BY-NC-ND", "matches cite audit r37 item 5 and the r47 tag (each read again 2026-12-23)",
    "results/h21/cite-audit-neurips-20261221-r37.md:43; main.tex:2728", "S", "quoted", needles=["read 2026-12-23", "CC BY-NC-ND"])
add(2725, C, "language model's terms of use not recorded; sponsorship fit awaits confirmation", "awaits confirmation",
    "'Ryan to confirm compatibility' (:201); open question O4 (:266)", "upstream-99p/docs/MASTER_HANDOFF.md:201, :266", "S", "quoted")

# ---------------------------------------------------------------- write
with OUT.open("w", encoding="utf-8") as fh:
    fh.write("line\tsection\tclaim\tprinted\tsource_value\tsource\tverdict\tmethod\tnote\n")
    for row in rows:
        fh.write("\t".join(c.replace("\t", " ").replace("\n", " ") for c in row) + "\n")
counts = {v: sum(1 for x in rows if x[6] == v) for v in "SWU"}
print(f"claims {len(rows)}: S {counts['S']} / W {counts['W']} / U {counts['U']}")
for x in rows:
    if x[6] != "S":
        print(x[6], x[0], x[2], "|", x[4][:200])
if line_errors:
    print("LINE ERRORS:")
    print("\n".join(line_errors))
