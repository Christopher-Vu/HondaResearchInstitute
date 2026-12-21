"""Recount every number in the mock paper's appendices that a committed json holds.

Run from the repo root: python results/h21/factcheck-mock-appendices-20261220/recount.py
Each line: tex line, what, printed, recomputed, S or W. A printed value is S when the recomputed value
rounds to it at the printed precision (ties allowed either way). Values with no json source are checked
by quoting the report line in report.md, not here.
"""
import json
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H21 = ROOT / "results/h21"
TEX = (ROOT / "docs/mock-paper/neurips/main.tex").read_text().splitlines()
rows = []


def load(p):
    return json.loads((ROOT / p).read_text())


def decimals(s):
    s = s.lstrip("+-").replace(",", "")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    if isinstance(printed, str) and not re.fullmatch(r"[+-]?[\d,]*\.?\d+", printed):
        return printed == value
    p = float(str(printed).replace(",", ""))
    q = 10 ** -decimals(str(printed))
    return abs(p - value) <= q / 2 + 1e-9


def chk(line, what, printed, value):
    ok = all(agrees(p, v) for p, v in zip(printed, value)) if isinstance(printed, list) else agrees(printed, value)
    shown = [round(v, 4) if isinstance(v, float) else v for v in value] if isinstance(value, list) else (
        round(value, 4) if isinstance(value, float) else value)
    rows.append((line, what, printed, shown, "S" if ok else "W"))


def iv(d):
    return [d["point"]] + list(d["interval"]) if "point" in d else list(d["interval"])


def appendix_a():
    md = (ROOT / "docs/research/comparison-table.md").read_text().splitlines()
    num = r"[+\-−]?\d*\.\d+"

    def cells(line):
        return [x.replace("−", "-") for x in re.findall(num, line)]

    names = {"caption": 12, "query-mean": 13, "img-mean": 14, "m23": 15, "m40": 16, "B3-infraction": 17, "B7-pool": 18}
    for i in range(1072, 1093):
        t = TEX[i - 1]
        m = re.match(r"\\code\{(.+?)\}|^(m23|m40|B3-infraction|B7-pool)$", t.strip())
        if not m:
            continue
        name = m.group(1) or m.group(2)
        tex_cells = []
        for j in (i, i + 1):
            for mm in re.finditer(r"\\dci(b?)\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", TEX[j]):
                tex_cells.append((mm.group(1) == "b", [mm.group(2), mm.group(3), mm.group(4)]))
        src = cells(md[names[name] - 1])
        for k, (bold, trio) in enumerate(tex_cells):
            val = [float(x) for x in src[3 * k:3 * k + 3]]
            chk(i + 1 + k // 3, f"tab:final {name} col {k + 1}", trio, val)
            excl = val[1] > 0 or val[2] < 0
            chk(i + 1 + k // 3, f"tab:final {name} col {k + 1} bold", str(bold), str(excl))
    chk(1094, "tab:final B3-behaviour scores", ["0.029", "0.042", "0.052", "0.092", "0.100", "0.088"],
        [float(x) for x in cells(md[18])])
    a = load("results/h21/chance-floor/chance.json")["uniad"]
    m = a["multiplicity"]
    chk(1194, "bar as score two-unit mean", "0.0764", a["null2_joint_tail"]["bonferroni_threshold"])
    pu = a["null2_per_unit"]
    chk(1195, "bar PedestriansOnRoad", "0.1053", pu["F2D_PedestriansOnRoad"]["bonferroni_threshold"])
    chk(1195, "bar RightConstruction", "0.1286", pu["F2D_RightConstruction"]["bonferroni_threshold"])
    chk(1194, "comparisons in family", "16", m["cells_tested"])
    chk(1197, "null 3 clears bar (count)", "4", sum(c["clears_bar_null3"] for c in m["cells"]))
    chk(1197, "null 3 clearing cells", "caption/2u, query-mean/2u, caption/Ped, img-mean/RC",
        ", ".join(f"{c['row']}/{c['unit']}" for c in m["cells"] if c["clears_bar_null3"])
        .replace("two-unit mean", "2u").replace("F2D_PedestriansOnRoad", "Ped").replace("F2D_RightConstruction", "RC"))
    chk(1203, "bar 0.05/8 in %", "0.63", 100 * 0.05 / 8)
    eight = [f"{c['row']}/{c['unit']}" for c in m["cells"] if c["null2_max_share_rounding_low"] <= 0.05 / 8]
    chk(1204, "cells passing 0.05/8 (count)", "3", len(eight))
    cap = [c for c in m["cells"] if c["row"] == "caption"]
    chk(1209, "caption per-unit scores", ["0.11", "0.03"], [cap[1]["score"], cap[2]["score"]])
    chk(1210, "caption per-unit mean at most", "0.075", (0.115 + 0.035) / 2)
    chk(1210, "caption two-unit score", "0.077", cap[0]["score"])
    beh = [c for c in m["cells"] if c["row"] == "B3-behaviour" and c["unit"] == "two-unit mean"][0]
    chk(1874, "behaviour minus floor", "-0.002", beh["score"] - a["null2_joint_tail"]["best_size_mean"])
    chk(1875, "share of draws reaching behaviour (about half)", "0.5", beh["null2_max_share"])


def appendix_d():
    inf = load("results/h21/selection-inflation/inflation.json")
    folds = inf["rescore_primary"]["folds"]
    chk(1221, "dev candidates", "53", folds[0]["candidates"])
    chk(1222, "dev candidates distinct", "46", inf["content_distinct_rescore_primary"]["folds"][0]["candidates"])
    chk(1229, "dev winners", "m23, m23, m15-source", ", ".join(f["winner"].split("/")[-1] for f in folds))
    chk(1230, "dev winner held-out ranks", ["9", "1", "3"], [f["winner_rank_on_held_out"] for f in folds])
    chk(1231, "dev inflation", ["+0.042", "-0.058", "+0.008"], [f["selection_inflation"] for f in folds])
    chk(1232, "dev mean inflation", "-0.003", st.mean(f["selection_inflation"] for f in folds))
    chk(1232, "content-distinct inflation (same reading: mixed signs)", "mixed",
        "mixed" if len({x["selection_inflation"] > 0 for x in inf["content_distinct_rescore_primary"]["folds"]}) > 1 else "one sign")
    rep = inf["reports"]["folds"]
    chk(1233, "reports units: winners and held-out ranks", "m23 m23 m23 1 1 1",
        " ".join([f["winner"].split("/")[-1] for f in rep] + [str(f["winner_rank_on_held_out"]) for f in rep]))
    chk(1236, "B3-infraction held-out", ["0.200", "0.233", "0.208"], [f["baselines"]["B3-infraction"]["out"] for f in folds])
    chk(1237, "winner held-out", ["0.167", "0.256", "0.170"], [f["winner_out"] for f in folds])

    h = load("results/h21/h27-selection-inflation/results.json")
    chk(1248, "H27 routes, failing", ["589", "188"], [h["pool"]["routes"], h["pool"]["failing"]])
    p = h["rows"]["h27_primary"]
    chk(1249, "H27 candidates", "9", len(p["candidates"]))
    chk(1251, "H27 primary units count", "5", len(p["units"]))
    chk(1251, "H27 inflation", ["+0.012", "-0.025", "+0.006"], p["inflation"])
    chk(1252, "H27 primary reading", "no conclusion", p["reading"])
    chk(1253, "H27 agreement", "agrees", h["agreement"])
    chk(1254, "H27 primary winners and ranks", "m15-source x3, rank 1 x3, m23 wins 0",
        f"{p['folds'][0]['winner']} x{sum(f['winner'] == 'm15-source' for f in p['folds'])}, rank 1 x"
        f"{sum(f['winner_rank_on_held_out'] == 1 for f in p['folds'])}, m23 wins {p['m23_wins']}")
    r = h["rows"]["h27_reports_units"]
    chk(1255, "H27 reports units: m23 wins every fold", "3", r["m23_wins"])
    chk(1256, "H27 reports units: max |inflation| within 0.02", "True", str(max(abs(x) for x in r["inflation"]) < 0.02))
    hm = h["rows"]["h21b_matched"]["inflation"]
    chk(1256, "same 9 on dev pool: mixed signs", "mixed", "mixed" if min(hm) < 0 < max(hm) else "one sign")
    chk(1258, "H27 winner held-out", ["0.257", "0.291", "0.261"], [f["winner_out"] for f in p["folds"]])
    chk(1259, "H27 B3-infraction held-out", ["0.230", "0.174", "0.164"],
        [f["baselines"]["B3-infraction"]["out"] for f in p["folds"]])

    m = load("results/h21/h27-m15-vs-m23/results.json")
    ra = m["full_pool"]["row"]["rank_averaged"]
    chk(1268, "m15-source, m23 rank-averaged", ["0.2615", "0.2344"], [ra["S_src"], ra["S_m23"]])
    chk(1268, "lead G", "0.027", ra["G"])
    chk(1268, "lead above bar 0.02", "0.007", ra["G"] - m["bar"])
    ci = load("results/h21/h27-m15-vs-m23-ci/results.json")["bootstrap"]["0"]["rank_averaged"]["row"]
    rf = load("results/h21/h27-m15-vs-m23-refit/results.json")["bootstrap"]["0"]["rank_averaged"]["row"]
    chk(1269, "G fixed-axes interval", ["-0.012", "0.056"], ci["G"]["interval"])
    chk(1271, "G refit interval", ["-0.103", "0.045"], rf["G"]["interval"])
    chk(1273, "delay term", "0.034", ra["delay"])
    chk(1273, "delay fixed interval", ["0.014", "0.059"], ci["delay"]["interval"])
    chk(1274, "delay refit interval", ["0.001", "0.078"], rf["delay"]["interval"])
    chk(1276, "dropped term", "0.010", ra["dropped"])
    chk(1276, "route-L8 term", "-0.017", ra["route_L8"])
    rd = m["reading"]
    chk(1280, "reading: delay, same on every seed", "delay; same on every seed", f"{rd['mechanism']}; {rd['seeds']}")
    chk(1281, "PedestriansOnRoad share of G (%)", "55", 100 * rd["leading_unit_share"])
    best = m["full_pool"]["per_unit"]["F2D_PedestriansOnRoad"]["m15_best"]
    chk(1281, "PedestriansOnRoad axis size, m15 position", ["9", "2"], [best["size"], best["position"]])
    chk(1282, "same axis is 3rd in m23", "3", m["full_pool"]["m23_order"].index("m15-source #2 (9)") + 1)
    t = m["full_pool"]["row"]["top10"]
    chk(1283, "top-10 lead", "0.022", t["G"])
    chk(1283, "top-10 lead is dropped axes (dropped term > G, delay 0)", "True", str(t["dropped"] > t["G"] and t["delay"] == 0))

    import math
    import numpy as np
    bn = load("results/h21/best-of-n-null/null.json")
    z = np.load(ROOT / "results/h21/best-of-n-null/draws.npz")
    m23 = bn["rows"]["rank_averaged"]["m23"]
    chk(1330, "m23 rank-averaged; null A draws reaching it; draws", ["0.288", "0", "20000"],
        [m23, int((z["A_rank_averaged"] >= m23).sum()), len(z["A_rank_averaged"])])
    chk(1332, "null B share reaching m23 (%)", "4.6", 100 * (z["B_rank_averaged"] >= m23).mean())
    chk(1332, "best of 300 median", "0.346", bn["nulls"]["B"]["rank_averaged"]["best_of_n"]["300"]["quantiles"]["0.5"])
    rd = bn["readings"]["rank_averaged"]["m23"]
    chk(1334, "readings at 300 and 53", "ordinary ordinary", f"{rd['300']} {rd['53']}")
    p_ = (z["B_rank_averaged"] >= m23).mean()
    chk(1337, "N where m23 meets null B's best-of-N median", "15", math.log(0.5) / math.log(1 - p_))

    draws = load("results/h21/pool-size/draws.json")
    med = {}
    for n in (34, 50, 67, 100):
        sub = [d for d in draws if d["pairs"] == n]
        med[n] = {k: st.median(d["ratios"][k] for d in sub) for k in sub[0]["ratios"]}
    get = lambda k: [med[n][k] for n in (34, 50, 67, 100)]
    chk(1295, "pool-size m23 medians", ["1.51", "1.85", "2.02", "2.11"], get("m23"))
    chk(1296, "pool-size m40 34 and 100", ["1.50", "1.86"], [med[34]["m40"], med[100]["m40"]])
    chk(1296, "pool-size query-mean 34 and 100", ["1.46", "2.32"], [med[34]["query-mean"], med[100]["query-mean"]])
    b3i = get("B3_infraction")
    chk(1297, "pool-size B3-infraction range", ["2.09", "2.38"], [min(b3i), max(b3i)])
    chk(1301, "pool-size j09 34 and 100", ["1.69", "1.48"], [med[34]["j09"], med[100]["j09"]])
    chk(1303, "pool-size img-mean-allseq 34 and 100", ["1.79", "1.81"], [med[34]["img-mean-allseq"], med[100]["img-mean-allseq"]])
    chk(1310, "pool-size B3-behaviour 34 and 100", ["1.57", "1.48"], [med[34]["B3_behaviour"], med[100]["B3_behaviour"]])
    m23_34 = [d["ratios"]["m23"] for d in draws if d["pairs"] == 34]
    chk(1312, "m23 34-pair single-draw range", ["0.83", "2.71"], [min(m23_34), max(m23_34)])


def appendix_b():
    md = (ROOT / "docs/research/comparison-table.md").read_text().splitlines()
    num = r"[+\-−]?\d*\.\d+"
    src = {"caption": 55, "query-mean": 56, "img-mean": 57, "m23": 58, "m40": 59, "B3-infraction": 60, "B7-pool": 61}
    for i in range(1167, 1174):
        t = TEX[i - 1]
        name = re.match(r"\s*(?:\\code\{)?([\w-]+)", t).group(1)
        cells = [x.replace("−", "-") for x in re.findall(num, md[src[name] - 1])][:8]
        score_s, score_t = re.findall(r"& (\d\.\d{3}) &", t)
        trios = re.findall(r"\\dci(b?)\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", t)
        chk(i, f"tab:dev {name} SimLingo score", score_s, float(cells[0]))
        chk(i, f"tab:dev {name} TF++ score", score_t, float(cells[4]))
        for k, (b, *trio) in enumerate(trios):
            val = [float(x) for x in cells[1 + 4 * k:4 + 4 * k]]
            chk(i, f"tab:dev {name} {'SimLingo' if k == 0 else 'TF++'} minus behaviour", trio, val)
            chk(i, f"tab:dev {name} bold", str(b == "b"), str(val[1] > 0 or val[2] < 0))
    chk(1175, "tab:dev B3-behaviour", ["0.131", "0.066"], [float(x) for x in re.findall(num, md[61])][:2])
    chk(1179, "SimLingo test pool routes, failing", ["1185", "357"],
        [float(x) for x in re.findall(r"\d[\d,]*", md[63].split("|")[2].replace(",", ""))][:2])


def appendix_e():
    r2, r3 = load("results/h27/read.json"), load("results/h27/read3.json")
    ins = load("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"]
    sel = load("results/h21/h27-selection-inflation/results.json")
    m15 = load("results/h21/h27-m15-vs-m23/results.json")["single_seed"]
    chk(1345, "seed 27 scored, failing", ["199", "61"], [m15["27"]["routes"], m15["27"]["failing"]])
    chk(1346, "seed 28 scored, failing", ["194", "65"], [m15["28"]["routes"], m15["28"]["failing"]])
    chk(1347, "lost routes (1 + 6 = 7 of 400)", "7", 400 - r2["routes"])
    chk(1348, "two-seed floor", "0.0985", r2["floor"]["best_size_mean"])
    chk(1359, "three-seed routes, failing", ["589", "188"], [r3["routes"], r3["failing"]])
    chk(1356, "seed 29 scored, failing (tag)", ["196", "62"], [m15["29"]["routes"], sel["pool"]["failing_by_seed"]["29"]])
    chk(1359, "three-seed floor", "0.0844", r3["floor"]["best_size_mean"])
    chk(1360, "three-seed ratios m23, m40, B3-infraction", ["2.78", "2.00", "2.11"],
        [r3["ratios"]["m23"], r3["ratios"]["m40"], r3["ratios"]["B3_infraction"]])
    draws = load("results/h21/pool-size/draws.json")
    full = [d for d in draws if d["pairs"] == 100][0]["ratios"]
    chk(1361, "in-sample three-seed m23, m40, B3-infraction", ["2.11", "1.86", "2.38"],
        [full["m23"], full["m40"], full["B3_infraction"]])
    mb = r3["scores"]["rows"]["m23"]["minus_B3_behaviour"]
    chk(1363, "three-seed m23 minus behaviour", ["+0.085", "-0.041", "0.157"], [mb["delta"]] + mb["interval"])
    chk(1363, "three-seed units drop Animals and both Construction, RightConstruction returns", "True",
        str(set(r2["primary_units"]) - set(r3["primary_units"]) == {"F2D_Animals", "F2D_ConstructionPedestrian",
                                                                    "F2D_ConstructionPermutations"}
            and set(r3["primary_units"]) - set(r2["primary_units"]) == {"F2D_RightConstruction"}))
    sens = load("results/h21/h27-three-seed-sens/results.json")["family_2"]["folds"]["drop29"]
    chk(1367, "fixed three-seed groups on 27+28 vs refit", ["1.93", "1.27"],
        [sens["primary"]["rows"]["m23"]["ratio"], sens["d15_refit_ratio_points"]["m23"]])
    fu = load("results/h27/fixed-units/results.json")["cells"]
    chk(1371, "U4 m23 two-seed, three-seed", ["1.35", "2.92"],
        [fu["two_seed"]["U4"]["ratios"]["m23"], fu["three_seed"]["U4"]["ratios"]["m23"]])
    moves = []
    for p in ("two_seed", "three_seed"):
        v = [fu[p][u]["ratios"]["m23"] for u in ("U7", "U5", "U4")]
        moves += [x - y for x in v for y in v if x > y]
    chk(1372, "units on a fixed pool move m23 by (min, max)", ["0.08", "0.69"], [min(moves), max(moves)])
    b3 = [fu[p][u]["ratios"]["B3_infraction"] for p in fu for u in fu[p]]
    chk(1373, "B3-infraction range in six cells", ["1.89", "2.23"], [min(b3), max(b3)])
    sp = load("results/h21/h27-seed-pairs/results.json")
    c, pd = sp["cells"]["primary"], sp["paired_differences"]["primary"]
    chk(1381, "m23 27+29, 28+29, 27+28", ["2.79", "2.66", "1.27"],
        [c[k]["ratios"]["m23"]["point"] for k in ("s27-29", "s28-29", "s27-28")])
    for line, key, printed in [(1382, "s27-29 - s27-28", ["+1.52", "0.31", "2.24"]),
                               (1383, "s28-29 - s27-28", ["+1.39", "0.38", "1.78"]),
                               (1384, "s27-28-29 - s27-29", ["-0.01", "-0.62", "0.63"]),
                               (1384, "s27-28-29 - s28-29", ["+0.11", "-0.17", "0.48"])]:
        chk(line, f"m23 {key}", printed, iv(pd[key]["m23"]))
    fl = [c[k]["floor"]["point"] for k in ("s27-28", "s27-29", "s28-29")]
    chk(1389, "two-seed floors range", ["0.098", "0.101"], [min(fl), max(fl)])
    chk(1390, "B3-infraction 27+29 - 27+28", ["+0.19", "-0.20", "0.42"], iv(pd["s27-29 - s27-28"]["B3_infraction"]))
    chk(1391, "B3-infraction 28+29 - 27+28", ["-0.06", "-0.38", "0.30"], iv(pd["s28-29 - s27-28"]["B3_infraction"]))
    above = [r for k in ("s27-29 - s27-28", "s28-29 - s27-28") for r in ("m40", "B3_infraction", "B3_behaviour")
             if pd[k][r]["interval"][0] > 0]
    chk(1390, "controls with a seed-29 rise wholly above 0", "0", len(above))
    devm23 = [ins[p]["ratios"]["m23"] for p in ("no24", "no25", "no26")]
    chk(1393, "dev two-seed m23 range", ["1.64", "2.00"], [min(devm23), max(devm23)])

    wt = load("results/h21/h27-window-topk/results.json")["pools"]
    two = wt["two"]["cells"]
    chk(1402, "W50/k5 ratio and distance under 1.2", ["1.14", "0.065"],
        [two["W50_k5"]["m23"]["ratio"], -two["W50_k5"]["m23"]["minus_fell_bar"]])
    chk(1403, "W20/k15 ratio and distance over 1.7", ["1.73", "0.033"],
        [two["W20_k15"]["m23"]["ratio"], two["W20_k15"]["m23"]["minus_held_bar_a"]])
    chk(1403, "Rule A readings (fell, held, 3 no conclusion)", "fell 1, held 1, no_conclusion 4",
        "fell {}, held {}, no_conclusion {}".format(*[sum(v["m23"]["rule_a"] == x for v in two.values())
                                                     for x in ("fell", "held", "no_conclusion")]))
    chk(1405, "flip intervals", ["0.85", "1.22", "0.99", "1.78"],
        two["W50_k5"]["rows"]["m23"]["ratio_bootstrap"]["interval"] + two["W20_k15"]["rows"]["m23"]["ratio_bootstrap"]["interval"])
    chk(1409, "Rule B: held in all three W20 cells, no W50 cell", "W20 3, W50 0",
        f"W20 {sum(two[f'W20_k{k}']['m23']['rule_b'] == 'held' for k in (5, 10, 15))}, "
        f"W50 {sum(two[f'W50_k{k}']['m23']['rule_b'] == 'held' for k in (5, 10, 15))}")
    falls = [f"{r} W{w} k10->15 {two[f'W{w}_k10']['rows'][r]['ratio']:.4f}->{two[f'W{w}_k15']['rows'][r]['ratio']:.4f}"
             for w in (20, 50) for r in two["W50_k10"]["rows"]
             if not two[f"W{w}_k5"]["rows"][r]["ratio"] < two[f"W{w}_k10"]["rows"][r]["ratio"] < two[f"W{w}_k15"]["rows"][r]["ratio"]]
    chk(1409, "more axes raise every row's ratio (rows that do not rise)", "none", "; ".join(falls) or "none")
    inc = all(v["rows"]["m23"]["minus_B3_behaviour"]["interval"][0] < 0 < v["rows"]["m23"]["minus_B3_behaviour"]["interval"][1]
              for p in ("two", "three") for v in wt[p]["cells"].values())
    chk(1410, "m23 vs behaviour includes 0 in every cell of both pools", "True", str(inc))
    chk(1412, "three-seed: held in five of six", "5", sum(v["m23"]["rule_a"] == "held" for v in wt["three"]["cells"].values()))

    names = {"m23": "m23", "m40": "m40", "j09": "j09", "query-mean": "query-mean",
             "img-mean-allseq": "img-mean-allseq", "B3-infraction": "B3_infraction", "B3-behaviour": "B3_behaviour"}
    for i in range(1424, 1432):
        cells = [x.strip() for x in TEX[i - 1].rstrip("\\ ").split("&")]
        if len(cells) < 5:
            continue
        name = re.sub(r"\\code\{(.+?)\}", r"\1", cells[0]).replace(" (decision row)", "")
        key = names[name]
        row = r2["scores"]["rows"][key]
        chk(i, f"tab:h27 {name} score, ratio", [cells[1], cells[2]], [row["rank_averaged"], r2["ratios"][key]])
        if cells[3] != "---":
            lo, hi = cells[3].split("--")
            dev = [ins[p]["ratios"][key] for p in ("no24", "no25", "no26")]
            chk(i, f"tab:h27 {name} dev-pool range", [lo, hi], [min(dev), max(dev)])
        if "minus_B3_behaviour" in row:
            trio = re.findall(r"[+-]?\d\.\d{3}", cells[4])
            chk(i, f"tab:h27 {name} minus behaviour", trio, [row["minus_B3_behaviour"]["delta"]] + row["minus_B3_behaviour"]["interval"])
            ex = row["minus_B3_behaviour"]["interval"][0] > 0
            chk(i, f"tab:h27 {name} bold", str("mathbf" in cells[4]), str(ex))
    chk(1434, "tab:h27 caption routes, failing, units", ["393", "126", "7"], [r2["routes"], r2["failing"], len(r2["primary_units"])])
    t10 = load("results/h21/top10-secondary/top10.json")["h27"]
    chk(1439, "two-seed top-10: no interval vs behaviour excludes 0", "0",
        sum(1 for v in t10["rows"].values() if "minus_B3_behaviour" in v["top10"]
            and not v["top10"]["minus_B3_behaviour"]["interval"][0] < 0 < v["top10"]["minus_B3_behaviour"]["interval"][1]))
    rb = load("results/h21/h27-three-seed-robust/results.json")
    rows3 = rb["B"]["three_seed"]["rows"]
    chk(1440, "three seeds: intervals vs behaviour excluding 0 (both metrics)", "0",
        sum(1 for v in rows3.values() for m in ("rank_averaged", "top10") if "minus_B3_behaviour" in v[m]
            and not v[m]["minus_B3_behaviour"]["interval"][0] < 0 < v[m]["minus_B3_behaviour"]["interval"][1]))
    x = rows3["B3_infraction"]["rank_averaged"]["minus_B3_behaviour"]
    chk(1441, "three-seed infraction minus behaviour", ["+0.028", "-0.034", "0.077"], [x["delta"]] + x["interval"])
    chk(1453, "units: 7, two Construction, no RightConstruction", "7 True",
        f"{len(r2['primary_units'])} {'F2D_RightConstruction' not in r2['primary_units'] and sum('Construction' in u for u in r2['primary_units']) == 2}")
    chk(1464, "held bar 80% of 2.11", "1.7", 0.8 * r2["in_sample_ratio_m23"])
    chk(1465, "no25 two-seed m23 and its reading", "1.64 no_conclusion",
        f"{ins['no25']['ratios']['m23']:.2f} {ins['no25']['rule_reading']}")
    rt = [ins[p]["routes"] for p in ("no24", "no25", "no26")]
    fl = [ins[p]["failing"] for p in ("no24", "no25", "no26")]
    chk(1469, "dev two-seed pools routes, failing", ["393", "398", "108", "122"], [min(rt), max(rt), min(fl), max(fl)])
    for key, printed in [("j09", "0.02"), ("B3_behaviour", "0.02")]:
        lo = min(ins[p]["ratios"][key] for p in ("no24", "no25", "no26"))
        gap = r2["ratios"][key] - lo
        chk(1476, f"{key} fresh minus dev lower end, within 0.02 (unrounded {gap:.4f})", "True", str(abs(gap) <= 0.02))

    hp = load("results/h21/h27-pool-size/summary.json")
    a, b = hp["a"], hp["b"]
    chk(1317, "three-seed 34-pair m23 median (20 draws)", "1.76", hp["cells"]["h21b3"]["34"]["rows"]["m23"]["median"])
    chk(1318, "three-seed rises m23, m40, query-mean", ["0.35", "0.16", "0.62"],
        [a["rise_34_to_100"]["h21b3"][k] for k in ("m23", "m40", "query-mean")])
    chk(1320, "two-seed m23 rises no24, no25, no26, H27", ["0.72", "0.19", "0.48", "0.02"],
        [a["rise_34_to_100"][k]["m23"] for k in ("no24", "no25", "no26", "h27")])
    chk(1321, "answer: not seen at two seeds per pair", "not_seen_at_two_seeds_per_pair", a["answer"])
    g = b["h27_minus_lowest_two_seed"]["m23"]
    chk(1489, "H27 m23 lower at all four sizes", "all_sizes", b["answer"]["verdict"])
    chk(1490, "by 0.015 to 0.37", ["0.015", "0.37"], [-g["34"], -g["100"]])
    chk(1490, "infraction lower at 34 and 100 only", "34 100",
        " ".join(k for k, v in b["lower"]["B3_infraction"].items() if v == "lower"))
    pm = b["paired_m23"]
    chk(1492, "paired below mean 34, 50, 67", ["8", "12", "14", "20", "16", "20"],
        [pm["34"]["h27_below_two_seed_mean"], pm["34"]["usable"], pm["50"]["h27_below_two_seed_mean"], pm["50"]["usable"],
         pm["67"]["h27_below_two_seed_mean"], pm["67"]["usable"]])

    pca = load("results/h21/pca-solver-sensitivity/results.json")["pools"]
    chk(1514, "exact PCA m23 two-seed", "1.25", pca["h27"]["arms"]["exact"]["m23"]["ratio"]["point"])
    moves = {arm: pca["h27x3"]["arms"][arm]["m40"]["ratio"]["interval"][0] > 1 for arm in pca["h27x3"]["arms"]}
    chk(1515, "m40 three-seed interval vs 1 moves with PCA seed", "True", str(len(set(moves.values())) > 1))
    chk(1710, "m23 two-seed top-10 under exact PCA", "1.66", pca["h27"]["arms"]["exact"]["m23"]["top10"]["ratio"])

    fr = load("results/h21/floor-ratio-ci/ratios.json")
    d = fr["h27_minus_h21b_67"]
    chk(1520, "67-pair draws", "2000", fr["h21b_67"]["draws"])
    chk(1523, "share at or below: m23, m40, behaviour, infraction (%)", ["1.8", "4.2", "4.6", "7.5"],
        [100 * d[k]["h21b_67_share_at_or_below_h27_point"] for k in ("m23", "m40", "B3_behaviour", "B3_infraction")])
    chk(1525, "m23 fresh minus draws", ["-0.70", "-1.70", "-0.16"], [d["m23"]["difference"]] + d["m23"]["interval"])
    chk(1526, "m40, behaviour, infraction include 0", "True",
        str(all(d[k]["interval"][0] < 0 < d[k]["interval"][1] for k in ("m40", "B3_behaviour", "B3_infraction"))))
    chk(1535, "finite-population factor", "1.74", 1 / 0.33 ** 0.5)
    chk(1535, "sensitivity interval", ["-2.21", "0.29"], d["m23"]["sensitivity_interval"])
    chk(1537, "D1 refit interval", ["-1.50", "0.50"], fr["deviation_d1_h27_refit"]["h27_minus_h21b_67"]["m23"]["interval"])
    h = fr["h27"]["ratios"]["m23"]
    chk(1538, "fresh bootstrap median, point, interval", ["1.08", "1.27", "0.80", "1.41"], [h["median"], h["point"]] + h["interval"])
    uc = fr["h21b_67"]["units_counts"]
    chk(1539, "draws admitting 4 to 6 units (most)", "1805", sum(uc[k] for k in ("4", "5", "6")))
    chk(1539, "fresh pool units", "7", len(fr["h27"]["primary_units"]))
    gap = rb["A"]["rows"]["m23"]["three_minus_h21b"]
    chk(1530, "three-seed paired gap", ["+0.67", "-0.21", "1.38"], iv(gap))
    bca = load("results/h21/h27-three-seed-bca/results.json")["gap_h21b_minus_three_seed"]["m23"]["bca"]["interval"]
    chk(1531, "D34 BCa (sign flipped)", ["0.10", "1.68"], [-bca[1], -bca[0]])
    pg = load("results/h21/paired-gap-coverage/results.json")
    bm = pg["summary"]["refit"]["rescaled"]["bca"]["rows"]["m23"]
    chk(1531, "BCa end misses in 300; expected", ["37", "300", "8"], [bm["upper_miss"]["hits"], bm["n"], 0.025 * bm["n"]])
    calls = [pg["summary"]["refit"]["rescaled"][m]["rows"]["m23"]["call"] for m in ("percentile", "basic", "bca")]
    chk(1531, "no method calibrated on the gap (rescaled, protocol's primary)", "True", str("calibrated" not in calls))

    tf = load("results/h21/two-seed-floor/ratios.json")
    chk(1546, "dev two-seed m23 percentile intervals", ["1.02", "2.55", "0.79", "2.06", "0.93", "2.19"],
        sum((tf["pools"][p]["ratios"]["m23"]["interval"] for p in ("no24", "no25", "no26")), []))
    chk(1548, "no24 - no25", ["+0.36", "-0.20", "0.99"], iv(tf["paired_differences"]["no24-no25"]["m23"]))
    bc = load("results/h21/bca-floor/ratios.json")["pools"]
    n24 = bc["no24"]["ratios"]["m23"]
    chk(1553, "no24 (seeds 25-26) m23 lower end BCa, basic", ["1.54", "1.44"], [n24["bca"]["interval"][0], n24["basic"][0]])
    chk(1556, "H27 BCa", ["1.16", "1.75"], bc["H27"]["ratios"]["m23"]["bca"]["interval"])
    chk(1557, "every BCa upper end unstable", "True",
        str(all(v["bca"]["unstable"][1] for p in bc.values() for v in p["ratios"].values() if "bca" in v)))
    ic = load("results/h21/interval-calibration/results.json")
    s = ic["summary"]["rescaled"]
    chk(1560, "sub-pools, pairs, draws", ["300", "50", "2000"], [ic["subpools"], int(100 * ic["fraction"]), ic["draws"]])
    chk(1562, "m23 lower-end miss BCa, basic (%)", ["12.3", "10.3"],
        [100 * s["bca"]["rows"]["m23"]["lower_miss"]["share"], 100 * s["basic"]["rows"]["m23"]["lower_miss"]["share"]])
    chk(1564, "m23 percentile lower-end misses", "0", s["percentile"]["rows"]["m23"]["lower_miss"]["hits"])
    chk(1566, "no overcorrection for j09, behaviour, infraction", "True",
        str(not any(s[m]["rows"][r]["overcorrects"] for m in ("basic", "bca") for r in ("j09", "B3_behaviour", "B3_infraction"))))
    chk(1569, "percentile biased low in every row", "True", str(all(v["biased_low"] for v in s["percentile"]["rows"].values())))
    sz = load("results/h21/interval-calibration-size/results.json")["sizes"]
    g = lambda z, sc, m: sz[z]["summary"][sc][m]["rows"]["m23"]
    chk(1572, "30 pairs: rescaled BCa and basic misses of 100", ["6", "6"], [g("0.3", "rescaled", "bca")["lower_miss"]["hits"], g("0.3", "rescaled", "basic")["lower_miss"]["hits"]])
    chk(1573, "70 pairs: rescaled misses, overcorrects; raw not called", "15 15 True False",
        f"{g('0.7', 'rescaled', 'bca')['lower_miss']['hits']} {g('0.7', 'rescaled', 'basic')['lower_miss']['hits']} "
        f"{g('0.7', 'rescaled', 'bca')['overcorrects']} {g('0.7', 'raw', 'bca')['overcorrects']}")
    chk(1574, "percentile m23 lower-end misses at 30 and 70", ["0", "0"], [g("0.3", "rescaled", "percentile")["lower_miss"]["hits"], g("0.7", "rescaled", "percentile")["lower_miss"]["hits"]])
    hc = load("results/h21/h27-interval-calibration/results.json")["summary"]
    hr, hw = hc["rescaled"], hc["raw"]
    chk(1578, "H27: no method calibrated (rescaled)", "True", str(all(hr[m]["call"].startswith("not calibrated") for m in hr)))
    chk(1579, "H27 percentile m23 lower misses", "0", hr["percentile"]["rows"]["m23"]["lower_miss"]["hits"])
    chk(1581, "H27 BCa, basic misses; called BCa only", "18 15 True False",
        f"{hr['bca']['rows']['m23']['lower_miss']['hits']} {hr['basic']['rows']['m23']['lower_miss']['hits']} "
        f"{hr['bca']['rows']['m23']['overcorrects']} {hr['basic']['rows']['m23']['overcorrects']}")
    chk(1582, "H27 raw ends 9 and 8, neither called", "9 8 False False",
        f"{hw['bca']['rows']['m23']['lower_miss']['hits']} {hw['basic']['rows']['m23']['lower_miss']['hits']} "
        f"{hw['bca']['rows']['m23']['overcorrects']} {hw['basic']['rows']['m23']['overcorrects']}")
    chk(1583, "both corrections too high for m40 on both pools", "True",
        str(all(sm[sc][m]["rows"]["m40"]["overcorrects"] for sm in (ic["summary"], hc) for sc in ("rescaled", "raw") for m in ("basic", "bca"))))

    rk = load("results/h21/rank-transfer/rank-transfer.json")
    st_ = rk["statistics"]
    chk(1590, "rows rescored", "24", len(rk["rows"]))
    chk(1595, "Spearman dev score", ["0.21", "-0.25", "0.59"], [st_["variants"]["all"]["spearman"]] + st_["variants"]["all"]["spearman_interval"])
    chk(1596, "Spearman floor ratio", ["0.78", "0.47", "0.92"], [st_["floor_ratio"]["all"]["spearman"]] + st_["floor_ratio"]["all"]["spearman_interval"])
    chk(1597, "top-5 drop, dev score", ["0.091", "0.018", "0.158"], [st_["variants"]["drop"]["difference"]] + st_["variants"]["drop"]["difference_interval"])
    chk(1597, "top-5 drop, floor ratio", ["0.30", "0.17", "0.45"], [st_["floor_ratio"]["drop"]["difference"]] + st_["floor_ratio"]["drop"]["difference_interval"])
    chk(1598, "floor-ratio top 5 holds infraction log and query-mean", "True",
        str({"B3_infraction", "query-mean"} <= set(st_["floor_ratio"]["retention"]["top_before"])))
    pooled = sum(1 for v in rk["fits"].values() if v["pool"]) + 1
    chk(1612, "searched rows pooling whole-route L8 (16 j fits + m23)", "17", pooled)
    chk(1615, "searched rows fit on H27", "17", len(rk["fits"]))
    w = load("results/h21/rank-transfer-why/why.json")
    vs = w["post_protocol_descriptive"]["named_top10_variance_shares"]
    chk(1607, "PedestriansOnRoad share of spread H21b, H27 (%)", ["100", "98"],
        [100 * vs["h21b:searched"]["F2D_PedestriansOnRoad"], 100 * vs["h27:searched"]["F2D_PedestriansOnRoad"]])
    fr_ = w["regression"]["floor_ratio"]
    chk(1609, "slope", ["0.56", "0.32", "0.72"], [fr_["slope"]] + fr_["slope_interval"])
    fz = load("results/h21/freeze-rule/freeze.json")
    lows = [max(v["interval"][0] for r, v in fz["margins"][c]["h21b"].items() if r != "m23") for c in "ABCD"]
    chk(1620, "no row's interval above m23 on any of four scores", "True", str(all(x <= 0 for x in lows)))
    mB = fz["margins"]["B"]["h21b"]
    widths = [v["interval"][1] - v["interval"][0] for r, v in mB.items() if r != "m23"]
    chk(1622, "median width, largest lead", ["1.59", "0.40"], [st.median(widths), max(v["point"] for r, v in mB.items() if r != "m23")])
    chk(1622, "rows frozen", "0", sum(fz["candidates"][c]["primary"]["default"]["frozen"] for c in "ABCD"))

    sr = load("results/h21/seed-repeat-inflation/seed-repeat.json")
    con = sr["pools"]["h21b"]["concentration"]["units"]["F2D_PedestriansOnRoad"]
    chk(1631, "rows in the seed-copy check", "6", len(sr["drop_h21b_minus_h27"]["pair"]))
    chk(1635, "PedestriansOnRoad failing routes, pairs", ["9", "4"], [con["failing_slice"]["routes"], con["failing_slice"]["pairs"]])
    ax = con["rows"]["m23"]["axis"]
    chk(1635, "m23 best group size, f2d-86 routes", ["4", "3"], [ax["routes"], ax["max_pair_routes"]])
    chk(1637, "max pair", "f2d-86", ax["max_pair"])
    rf = load("results/h21/pair-influence-refit/refit.json")["pools"]["h21b"]["mechanism"]
    chk(1642, "refit without f2d-86 vs full", ["0.073", "0.444"], [rf["m23_unit_top10"]["refit_without"], rf["m23_unit_top10"]["full"]])
    seeds = {}
    for ln in (ROOT / "results/h21/pair-influence-refit/seeds.csv").read_text().splitlines()[1:]:
        mode, q, s_, full_, without, drop = ln.split(",")
        if mode == "refit" and q == "unit:m23:top10:F2D_PedestriansOnRoad":
            seeds[s_] = float(drop)
    chk(1644, "one-copy drop each seed, three-copy drop", ["0.069", "0.069", "0.069", "0.371"],
        [seeds["24"], seeds["25"], seeds["26"], seeds["24+25+26"]])
    dp = load("results/h21/small-axis-displacement/displacement.json")
    t = dp["summary"]["top10"]
    chk(1646, "later tries in R", "35", t["rows_in_R"])
    chk(1649, "mean deficit", ["0.086", "-0.037", "0.219"], iv(t["deficit_G"]))
    ud = t["unit_deficits"]
    chk(1650, "unit deficits Ped, Custom, Wall", ["0.263", "-0.004", "0.000"],
        [ud["F2D_PedestriansOnRoad"], ud["F2D_CustomObstacles"], ud["F2D_Wall"]])
    chk(1651, "best route-L8 group on Ped", "0.068", dp["reference_route_l8_alone"]["top"]["per_unit"]["F2D_PedestriansOnRoad"])
    ta = load("results/h21/method-search-synthesis-20261214/tally.json")
    cn = ta["counts"]
    chk(1655, "tally rows", "52", cn["rows"])
    chk(1656, "points above m23; wholly below", ["0", "21"], [cn["minus_m23_point_above_0"], cn["minus_m23_interval_below_0"]])
    chk(1657, "match the unit worse; median share (%)", ["46", "82"], [cn["ped_top10_below_m23"], 100 * cn["ped_share_of_deficit_median"]])
    j138 = load("results/h21/j138/rankavg-j138-vs-m23.json")["unit_sets"]["named"]["rows"]
    chk(1659, "top-10 j138, m23", ["0.432", "0.395"], [j138["j138"]["top10"], j138["m23"]["top10"]])
    p74 = load("results/h21/j74/rankavg-j74-vs-m23.json")["unit_sets"]["primary"]["rows"]["j74"]["minus_m23"]
    p139 = load("results/h21/j138/rankavg-j139-vs-m23.json")["unit_sets"]["primary"]["rows"]["j139"]["minus_m23"]
    chk(1660, "primary units j74, j139 minus m23", ["+0.019", "+0.009"], [p74["delta"], p139["delta"]])
    chk(1660, "j74 and j139 intervals include 0", "True",
        str(all(x["interval"][0] < 0 < x["interval"][1] for x in (p74, p139))))
    pc = load("results/h21/pair-collapsed-rescore/results.json")
    cc = pc["pools"]["h21b"]["cells"]["named"]["rank_averaged"]
    below = {k: sum(v["vs_m23"].get("label") == "below m23" for r, v in cc[k]["rows"].items() if r != "m23") for k in ("any", "route")}
    chk(1664, "m23 first at pair level", "1", cc["any"]["rows"]["m23"]["rank"])
    chk(1665, "rows wholly below m23: pair, route, of", ["2", "11", "33"], [below["any"], below["route"], len(cc["any"]["rows"]) - 1])
    chk(1666, "locked reading clear", "False", str(pc["locked"]["clear"]))
    sc = sr["pools"]["h21b"]["scoring"]
    chk(1669, "m23 score route, pair", ["0.190", "0.193"], [sc["route"]["rows"]["m23"]["score"], sc["pair"]["rows"]["m23"]["score"]])
    chk(1669, "m23 ratio route, pair", ["2.11", "1.44"], [sc["route"]["rows"]["m23"]["ratio"]["point"], sc["pair"]["rows"]["m23"]["ratio"]["point"]])
    chk(1670, "failing routes, failing pairs", ["174", "59"], [sc["route"]["failing_items"], sc["pair"]["failing_items"]])
    chk(1670, "floor route, pair", ["0.090", "0.134"], [sc["route"]["floor"]["best_size_mean"], sc["pair"]["floor"]["best_size_mean"]])
    s27 = sr["pools"]["h27"]["scoring"]["pair"]
    chk(1671, "pair floors H21b, H27", ["0.134", "0.137"], [sc["pair"]["floor"]["best_size_mean"], s27["floor"]["best_size_mean"]])
    for r, printed in [("m23", ["1.44", "1.07"]), ("B3_infraction", ["1.56", "1.63"]), ("B3_behaviour", ["1.12", "1.23"])]:
        chk(1672 if r == "m23" else 1673, f"pair ratio {r} H21b -> H27", printed, [sc["pair"]["rows"][r]["ratio"]["point"], s27["rows"][r]["ratio"]["point"]])
    dr = sr["drop_h21b_minus_h27"]
    chk(1675, "m23 pair drop", ["0.376", "-0.162", "0.844"], iv(dr["pair"]["m23"]))
    chk(1678, "m23 scenario drop", ["0.530", "-0.194", "1.038"], iv(dr["scenario"]["m23"]))
    chk(1679, "infraction scenario drop", ["0.086", "-0.282", "0.288"], iv(dr["scenario"]["B3_infraction"]))
    chk(1680, "bands differ", "most part", f"{sr['reading']['pair']['drop_band']} {sr['reading']['scenario']['drop_band']}")
    ms = load("results/h21/metric-admission-sensitivity/sensitivity.json")
    fd = ms["full_grid"]["drop"]
    chk(1682, "choices", "120", fd["cells"])
    chk(1684, "m23 fell more in; interval above 0 in", ["114", "1"], [fd["beyond_sign_kept"] * fd["cells"], fd["beyond_interval_above_0"] * fd["cells"]])
    pl = ms["cells"]["A0/W0/J-RA10"]["drop"]["m23_drop_beyond_B3_infraction"]
    chk(1685, "plan's cell", ["+0.036", "-0.041", "0.136"], [pl["delta"]] + pl["interval"])

    ps = load("results/h21/per-seed-floor/ratios.json")["seeds"]
    r = lambda s_, k: ps[s_]["ratios"][k]["point"]
    chk(1694, "m23 seeds 27, 28", ["0.93", "1.32"], [r("27", "m23"), r("28", "m23")])
    chk(1693, "m23 near 1 on every seed (max |ratio-1|)", "0.32", max(abs(r(s_, "m23") - 1) for s_ in ps))
    lower = all(max(r(f, k) for f in ("27", "28")) < min(r(d_, k) for d_ in ("24", "25", "26")) for k in ("B3_infraction", "B3_behaviour"))
    chk(1695, "infraction and behaviour lower on both fresh seeds than every dev seed", "True", str(lower))
    chk(1695, "units per seed (min, max)", ["1", "2"], [min(len(v["primary_units"]) for v in ps.values()), max(len(v["primary_units"]) for v in ps.values())])
    chk(1702, "no24 pool m23, m40, reading", "2.00 1.95 held",
        f"{ins['no24']['ratios']['m23']:.2f} {ins['no24']['ratios']['m40']:.2f} {ins['no24']['rule_reading']}")
    h = t10["rows"]
    chk(1709, "top-10 m23, behaviour, m40", ["1.29", "1.57", "1.32"],
        [h["m23"]["top10"]["ratio"], h["B3_behaviour"]["top10"]["ratio"], h["m40"]["top10"]["ratio"]])
    chk(1710, "top-10 separates no pair", "0", sum(p["top10"]["separated"] != 0 for p in t10["pairs"]))


def appendix_f():
    P, T = load("results/closed-loop/score-P.json"), load("results/closed-loop/score-T.json")
    holm = load("results/closed-loop/holm.json")
    for lane, sc, lines, printed in [("P", P, (1724, 1731), ["88.0", "83.7", "87.1", "87.6"]),
                                     ("T", T, (1765, 1772), ["87.4", "81.2", "79.8", "78.8"])]:
        chk(lines[0], f"Lane {lane} drives per arm", "510" if lane == "P" else "405",
            sc["arms"]["A0"]["rollouts"] if len({a["rollouts"] for a in sc["arms"].values()}) == 1 else -1)
        chk(lines[0], f"Lane {lane} failure rates A0-A3", printed, [100 * sc["arms"][a]["failure_rate"] for a in ("A0", "A1", "A2", "A3")])
        chk(lines[0], f"Lane {lane} routes x seeds", "34 x 15" if lane == "P" else "27 x 15",
            f"{sc['targeted_routes']} x {sc['arms']['A0']['rollouts'] // sc['targeted_routes']}")
    chk(1731, "P H1", ["+1.0", "-4.1", "+8.0", "0.43"], [P["H1"]["estimate"]] + P["H1"]["ci95"] + [P["H1"]["p_one_sided"]])
    chk(1732, "P H2", ["+0.6", "-5.1", "+4.9"], [P["H2"]["estimate"]] + P["H2"]["ci95"])
    d = P["descriptive"]
    chk(1733, "P A0-A1", ["+4.3", "-2.2", "+12.7", "0.13"], [d["A1_vs_A0"]["estimate"]] + d["A1_vs_A0"]["ci95"] + [d["A1_vs_A0"]["p_one_sided"]])
    chk(1734, "P A0-A3", ["+0.4", "-6.3", "+8.4", "0.50"], [d["A3_vs_A0"]["estimate"]] + d["A3_vs_A0"]["ci95"] + [d["A3_vs_A0"]["p_one_sided"]])
    cp, cpf = load("results/closed-loop/checks-P.json"), load("results/closed-loop/checks-P-fixed.json")
    h3 = cp["H3"]
    chk(1737, "P H3", ["-0.35", "-3.1", "+2.4", "0.64"], [h3["estimate"]] + h3["ci95"] + [h3["p_one_sided"]])
    chk(1747, "P H3 pairs, routes, A0, A2 %", ["288", "144", "45.8", "46.2"],
        [h3["pairs"], h3["routes"], 100 * h3["arms"]["A0"]["failure_rate"], 100 * h3["arms"]["A2"]["failure_rate"]])
    h4 = cp["H4"]
    chk(1738, "P H4", ["-0.19", "-2.80", "+2.40", "-2.35"], [h4["estimate"]] + h4["ci95"] + [h4["lower95_one_sided"]])
    h4f = cpf["H4"]
    chk(1740, "P H4 rescored", ["-1.39", "-3.81", "+1.01", "-3.42"], [h4f["estimate"]] + h4f["ci95"] + [h4f["lower95_one_sided"]])
    chk(1749, "P H4 routes first read, rescored; rerun 12", ["47", "59", "12"], [h4["routes"], h4f["routes"], h4f["routes"] - h4["routes"]])
    chk(1772, "T H1", ["+7.7", "0.0", "+16.3", "0.027", "0.025"], [T["H1"]["estimate"]] + T["H1"]["ci95"] + [T["H1"]["p_one_sided"], holm["T"]["H1_level"]])
    chk(1773, "T H2", ["-1.0", "-10.9", "+6.9"], [T["H2"]["estimate"]] + T["H2"]["ci95"])
    d = T["descriptive"]
    chk(1774, "T A0-A1", ["+6.2", "+1.0", "+12.1", "0.007"], [d["A1_vs_A0"]["estimate"]] + d["A1_vs_A0"]["ci95"] + [d["A1_vs_A0"]["p_one_sided"]])
    chk(1775, "T A0-A3", ["+8.6", "+0.5", "+19.0", "0.021"], [d["A3_vs_A0"]["estimate"]] + d["A3_vs_A0"]["ci95"] + [d["A3_vs_A0"]["p_one_sided"]])
    ct, ctf = load("results/closed-loop/checks-T.json"), load("results/closed-loop/checks-T-fixed.json")
    h3 = ctf["H3"]
    chk(1778, "T H3", ["+2.8", "-4.2", "+9.7", "0.23"], [h3["estimate"]] + h3["ci95"] + [h3["p_one_sided"]])
    chk(1787, "T H3 A0, A2 %", ["60.4", "57.6"], [100 * h3["arms"]["A0"]["failure_rate"], 100 * h3["arms"]["A2"]["failure_rate"]])
    h4 = ctf["H4"]
    chk(1779, "T H4 corrected", ["+1.88", "-1.83", "+5.30", "-1.18"], [h4["estimate"]] + h4["ci95"] + [h4["lower95_one_sided"]])
    chk(1788, "T H4 routes, dropped", ["59", "0"], [h4["routes"], h4["dropped_pairs"]])
    chk(1789, "T H4 first read invalid (estimate)", "invalid", "invalid" if abs(ct["H4"]["estimate"]) > 100 else "valid")
    chk(1813, "Holm: T p, first-step level, passes", ["0.027", "0.025", "False"],
        [holm["T"]["H1_p"], holm["T"]["H1_level"], str(holm["T"]["H1_passes"])])
    chk(1814, "neither H2 tested", "False False", f"{holm['T']['H2_tested']} {holm['P']['H2_tested']}")
    chk(1815, "P listed level; P p", ["0.05", "0.43"], [holm["P"]["H1_level"], holm["P"]["H1_p"]])
    hz = {h["id"]: h for h in load("results/closed-loop/hazard/summary.json")}
    chk(1805, "flagged hazard targets 1, 4, 7", "hazard01 hazard07",
        " ".join(k for k in ("hazard01", "hazard04", "hazard07") if hz[k]["guard_flag"]))
    chk(1829, "about 64,500 new frames per arm (34,000 + 30,535 replay), to the hundred", "64500", round(34000 + 30535, -2))
    chk(1830, "targeted share 6,800 / 64,535", "0.1", 6800 / (34000 + 30535))


def appendix_g():
    md = (ROOT / "docs/research/comparison-table.md").read_text()
    chk(1841, "UniAD unit failing 16 + 11 = 27", "27", 16 + 11)
    chk(1841, "UniAD failing routes", "837", int(re.search(r"(\d+) failing, all with frames", md).group(1)))
    sim = load("results/h21/rescore-final/simlingo/score.json")
    u = sim["unit_sets"]["primary"]["units"]["simlingo"]
    cnt = [sim["units_rule"]["simlingo"]["counts"][k]["fail_slice"] for k in u]
    chk(1846, "SimLingo seven units range", ["7", "6", "46"], [len(u), min(cnt), max(cnt)])
    man = load("configs/rollout/f2d-test-simlingo.manifest.json")
    pairs = {}
    for r in man:
        if r["role"] == "pilot_slice":
            for g in r["practice_gaps"]:
                pairs.setdefault(g, set()).add(r["pair"])
    chk(1849, "pairs per UniAD type, seeds", ["5", "5", "6"],
        [len(pairs["F2D_PedestriansOnRoad"]), len(pairs["F2D_RightConstruction"]), len({r["seed"] for r in man})])
    chk(1859, "intervals in the final table", "42", 7 * 6)
    chk(1987, "rescore: SimLingo coverage, B3-infraction", ["1185", "357", "0.147"],
        [sim["coverage"]["simlingo"]["routes"], sim["coverage"]["simlingo"]["failing"],
         sim["unit_sets"]["primary"]["rows"]["B3_infraction"]["rank_averaged"]])
    sr = load("results/h21/seed-repeat-inflation/seed-repeat.json")["pools"]["h21b"]["scoring"]
    rk = load("results/h21/resample-key/resample-key.json")["by_key"]["h21b"]
    chk(1921, "dev m23 percentile pair interval", ["2.11", "1.06", "2.63"], [sr["route"]["rows"]["m23"]["ratio"]["point"]] + sr["route"]["rows"]["m23"]["ratio"]["interval"])
    bca = load("results/h21/bca-floor/ratios.json")["pools"]["H21b"]["ratios"]["m23"]["bca"]["interval"]
    chk(1924, "dev m23 BCa", ["1.68", "3.27"], bca)
    chk(1935, "pair and scenario ratios", ["1.44", "0.72", "1.63", "1.58", "0.68", "1.82"],
        [sr[k]["rows"]["m23"]["ratio"][x] if x == "point" else sr[k]["rows"]["m23"]["ratio"]["interval"][x]
         for k in ("pair", "scenario") for x in ("point", 0, 1)])
    chk(1943, "lower ends by route key and class key", ["1.16", "1.22"],
        [rk["route"]["ratios"]["m23"]["interval"][0], rk["scenario"]["ratios"]["m23"]["interval"][0]])
    st_ = {(s["statement"], s["key"]): s for s in load("results/h21/resample-key/resample-key.json")["statements"] if s["pool"] == "h27"}
    a, b_ = st_[("m23 - B3_infraction (score)", "pair")], st_[("m23 - B3_infraction (score)", "scenario")]
    chk(1964, "m23 minus infraction pair key", ["-0.061", "-0.120", "-0.019"], [a["point"], a["lower"], a["upper"]])
    chk(1965, "class key", ["-0.133", "0.010"], [b_["lower"], b_["upper"]])
    chk(1966, "infraction over behaviour holds under both keys", "above above",
        " ".join(st_[("B3_infraction - B3_behaviour (score)", k)]["class"] for k in ("pair", "scenario")))
    gs = load("results/h21/grid-shares-merged/counts.json")
    chk(1975, "query-mean over behaviour, dev (%)", ["7", "10"], [100 * gs["h21b"]["query-mean > B3_behaviour"][k] for k in ("share", "share_distinct")])
    chk(1976, "infraction over behaviour, dev (%)", ["94", "91"], [100 * gs["h21b"]["B3_infraction > B3_behaviour"][k] for k in ("share", "share_distinct")])
    chk(1976, "infraction over behaviour, H27 (%)", ["75", "75"], [100 * gs["h27_two_seed"]["B3_infraction > B3_behaviour"][k] for k in ("share", "share_distinct")])
    chk(1977, "infraction over m23, H27 (%)", ["67", "66"], [100 * gs["h27_two_seed"]["B3_infraction > m23"][k] for k in ("share", "share_distinct")])
    chk(1982, "three seeds (%)", ["78", "61"], [100 * gs["h27_three_seed"]["B3_infraction > B3_behaviour"][k] for k in ("share", "share_distinct")])
    ms = load("results/h21/metric-admission-sensitivity/sensitivity.json")["full_grid"]
    chk(1970, "choices per pool; no reversal", "144 0", f"{ms['h21b']['defined_cells']} {len(ms['cells_with_reversal'])}")
    pw = [load(f"results/closed-loop/power/proxy-simlingo-{x}.json") for x in "PT"]
    chk(1997, "stand-in failure rates P, T (%)", ["58.5", "78.5"], [100 * p["pool_failure_rate"] for p in pw])
    chk(1997, "stand-in routes P, T", ["34", "27"], [p["routes"] for p in pw])
    P, T = load("results/closed-loop/score-P.json"), load("results/closed-loop/score-T.json")
    chk(1998, "released planners failed (%)", ["88.0", "87.4"], [100 * P["arms"]["A0"]["failure_rate"], 100 * T["arms"]["A0"]["failure_rate"]])
    chk(2003, "P caption vs generic; T caption vs generic (%)", ["87.1", "83.7", "79.8", "81.2"],
        [100 * P["arms"][a]["failure_rate"] for a in ("A2", "A1")] + [100 * T["arms"][a]["failure_rate"] for a in ("A2", "A1")])
    ft = load("results/h21/failure-type-null/results.json")
    cell = ft["unit_sets"]["rescore_primary"]["cells"]["priority/RA"]
    lead = cell["leads"]["B3_infraction - B3_behaviour"]
    chk(2027, "infraction lead raw", ["+0.081", "0.036", "0.121"], [lead["raw"]] + lead["raw_interval"])
    chk(2031, "conditioned", ["-0.008", "-0.033", "0.012"], [lead["conditioned"]] + lead["conditioned_interval"])
    R = cell["rows"]["m23"]["R"]
    chk(2032, "m23 R and interval, reading", ["0.79", "-0.79", "0.90"], [R["point"]] + R["interval"])
    chk(2032, "m23 reading", "mixed", R["reading"])
    ml = cell["leads"]["m23 - B3_behaviour"]
    chk(2036, "m23 minus behaviour raw", ["+0.057", "-0.004", "0.135"], [ml["raw"]] + ml["raw_interval"])
    fp = load("results/h21/failure-type-null-pairs/results.json")["unit_sets"]["rescore_primary"]["cells"]["priority/RA"]
    e = fp["rows"]["m23"]["pair"]
    chk(2038, "pair null m23 excess", ["+0.064", "-0.022", "0.128"], [e["E_U"]] + e["E_U_interval"])
    l2 = fp["leads"]["B3_infraction - B3_behaviour"]
    chk(2040, "pair null infraction lead", ["+0.013", "-0.015", "0.042"], [l2["conditioned_pair"]] + l2["conditioned_pair_interval"])


def appendix_a_text():
    md = (ROOT / "docs/research/comparison-table.md").read_text().splitlines()
    vals = lambda line: [float(x) for x in re.findall(r"\b\d\.\d{2,3}\b", line)]
    cap, beh = vals(md[101]), vals(md[102])
    below = [i for i, (c, b) in enumerate(zip(cap, beh)) if c < b]
    chk(1129, "SimLingo units where caption is below behaviour (count of 7)", "3", len(below))
    chk(1130, "BadParking, Crowd, RightConstruction caption vs behaviour",
        ["0.11", "0.18", "0.09", "0.13", "0.09", "0.17"], [cap[0], beh[0], cap[3], beh[3], cap[6], beh[6]])
    tc, tb = vals(md[99]), vals(md[100])
    uc = [float(x) for x in re.search(r"caption (\S+) / (\S+) / \S+ \(Ped", md[29]).groups()]
    ub = [float(x) for x in re.search(r"B3-behaviour (\S+) / (\S+) /", md[36]).groups()]
    chk(1131, "caption above behaviour on every TF++ and UniAD primary unit", "True",
        str(all(c > b for c, b in zip(tc + uc, tb + ub)) and len(tc) == 6))
    chk(1134, "B2 on SimLingo primary; caption", ["0.312", "0.169"], [vals(md[62])[0], vals(md[54])[0]])
    chk(1141, "interim routes, failing", ["869", "552"],
        [float(x.replace(",", "")) for x in re.findall(r"(\d[\d,]*) routes, (\d+) failing", md[63])[2]])
    chk(1142, "interim query-mean lead", ["+0.169", "0.047", "0.206"], [float(x) for x in re.findall(r"[+-]?\d\.\d{3}", md[55].split("|")[4])[1:4]])
    chk(1143, "interim Ped routes and score; final", ["14", "0.42", "16", "0.07"],
        [14 if "14 failing" in md[34] else -1, 0.42 if "0.42" in md[34] else -1, 16 if "all 16 failing" in md[35] else -1,
         0.07 if "to 0.07 with all 16" in md[34] + md[35] else -1])


def timeline():
    import subprocess

    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()

    tag = lambda t: git("for-each-ref", "--format=%(taggerdate:format:%Y-%m-%d %H:%M)", f"refs/tags/{t}")
    chk(2058, "f2d-freeze-1 tagger date (PT)", "2026-11-16 23:03", tag("f2d-freeze-1"))
    chk(2060, "views-prereg-v1 date", "2026-11-19", tag("views-prereg-v1")[:10])
    chk(2069, "closed-loop-prereg-v1 date (PT)", "2026-12-04 14:22", tag("closed-loop-prereg-v1"))
    chk(2102, "closed-loop-freeze-P (PT)", "2026-12-04 15:16", tag("closed-loop-freeze-P"))
    chk(2103, "closed-loop-freeze-T date", "2026-12-06", tag("closed-loop-freeze-T")[:10])
    c = git("rev-parse", "closed-loop-prereg-v1^{commit}")
    anc = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", c, "HEAD"]).returncode == 0
    chk(2098, "tagged commit outside main history", "True", str(not anc))
    chk(2100, "9b9bb92 same author time as tagged commit", "True",
        str(git("log", "-1", "--format=%ad", c) == git("log", "-1", "--format=%ad", "9b9bb92")))
    chk(2101, "byte-identical plan file", "True",
        str(git("rev-parse", f"{c}:docs/prereg-closed-loop.md") == git("rev-parse", "9b9bb92:docs/prereg-closed-loop.md")))
    chk(2101, "plan unchanged since 9b9bb92", "9b9bb92", git("log", "-1", "--format=%h", "--abbrev=7", "--", "docs/prereg-closed-loop.md"))
    for line, sha, day in [(2073, "caee3cc", "2026-12-06"), (2075, "92a34d3", "2026-12-08"), (2075, "e73777d", "2026-12-08"),
                           (2077, "c7a310c", "2026-12-09"), (2079, "4b3d72e", "2026-12-10"), (2079, "3a15710", "2026-12-10"),
                           (2081, "5402347", "2026-12-11"), (2083, "4a09287", "2026-12-14")]:
        chk(line, f"commit {sha} date (PT)", day, git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d", sha))
    cf = git("log", "--reverse", "--format=%ad %s", "--date=format:%Y-%m-%d", "--", "results/h21/chance-floor").splitlines()
    k100 = [x for x in cf if "100k" in x][0]
    chk(2066, "chance floor first commit; 100k-draw, one-bar commit", ["2026-11-29", "2026-11-30"], [cf[0][:10], k100[:10]])
    jn = (ROOT / "docs/JOURNAL.md").read_text()
    chk(2062, "interim read journal entry", "2026-11-22", "2026-11-22" if "## 2026-11-22 — Interim UniAD read" in jn else "missing")
    chk(2064, "final read journal entry, 1,198 routes", "2026-11-25 1198",
        ("2026-11-25" if "## 2026-11-25 — Final blind UniAD read" in jn else "missing") + " " +
        re.search(r"Coverage: ([\d,]+) of 1,200", (ROOT / "docs/research/comparison-table.md").read_text()).group(1).replace(",", ""))
    folders = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 39", "\n".join(TEX)).group(1)
    first = sorted(git("log", "--reverse", "--format=%ad", "--date=format:%Y-%m-%d", "--", p).splitlines()[0]
                   for p in [f"results/h21/{n.strip()}" for n in folders.split(",")] + ["results/h27/fixed-units"])
    chk(2089, "post hoc checks first committed from, to", ["2026-12-07", "2026-12-20"], [first[0], first[-1]])


def counts():
    folders = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 39", "\n".join(TEX)).group(1)
    names = [x.strip() for x in folders.split(",")]
    paths = [H21 / n for n in names] + [ROOT / "results/h27/fixed-units"]
    chk(1870, "post hoc folders listed in Section 6's tag", "39", len(paths))
    chk(1870, "listed folders that exist with protocol.md", "39", sum((p / "protocol.md").exists() for p in paths))
    ta = load("results/h21/method-search-synthesis-20261214/tally.json")["rows"]
    tries = [r["try"] for r in ta]
    chk(2083, "tries: 273 before j71 + 52 tallied rows", "325", 273 + len(ta))
    chk(2083, "tally try numbers span", ["274", "325"], [min(tries), max(tries)])


def main():
    appendix_a()
    appendix_a_text()
    appendix_b()
    appendix_d()
    appendix_e()
    appendix_f()
    appendix_g()
    timeline()
    counts()
    for r in rows:
        print(*r, sep=" | ")
    print("S", sum(r[4] == "S" for r in rows), "W", sum(r[4] == "W" for r in rows))


if __name__ == "__main__":
    main()
