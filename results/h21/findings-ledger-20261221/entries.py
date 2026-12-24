"""The hand-made entry list for ledger.py: every number in research/findings.md, its meaning and its stored read."""


def register(L):
    add, text, dig, H, CL = L.add, L.text, L.dig, L.H, L.CL
    TABLE, INSAMPLE, PED = L.TABLE, L.INSAMPLE, L.PED
    cell, rise, statement = L.cell, L.rise, L.statement
    B3B = "minus_B3_behaviour"

    def before(sha):
        return f"git:{sha}^:research/findings.md"

    # ---- item 1 and 2: the test-pool table
    add("11:+0.048", "caption minus B3-behaviour, UniAD primary units, final read", H + "chance-floor/chance.json",
        ["uniad/table_rows/caption/delta"], "pre-registered, blind")
    text("11:0.010 11:0.114", "its 95% pair-bootstrap interval", TABLE, r"\*\*caption\*\* \| \*\*\+0\.048 \[0\.010, 0\.114\]")
    text("11:+0.065 11:0.030 11:0.095", "caption minus B3-behaviour, pooled, primary units", TABLE,
         r"\*\*caption\*\* \|(?: [^|]+\|){3} \*\*\+0\.065 \[0\.030, 0\.095\]", "pre-registered; dev-model caveat missing", "L",
         "add that two of the three pooled models are dev models")
    share = L.raw_floor_share
    add("14:116% 15:101% 15:93% 15:61% 15:45% 15:36% 15:35% 15:27%",
        "UniAD floor ratio as a share of the SimLingo floor ratio, table scores over best-size floors",
        H + "chance-floor/chance.json",
        lambda d: [share(d, r, s) for r, s in (("img-mean", .121), ("query-mean", .157), ("caption", .169),
                   ("B3-infraction", .147), ("B3-behaviour", .131), ("m40", .154), ("B7-pool", .076), ("m23", .150))],
        "post hoc, descriptive", "T", "name the source inline")
    add("19:+0.042 19:-0.058 20:+0.008", "selection inflation per held-out seed 24, 25, 26",
        H + "selection-inflation/inflation.json",
        [f"rescore_primary/folds/{i}/selection_inflation" for i in range(3)], "post hoc (item heading)")
    add("20:53", "candidates per fold", H + "selection-inflation/inflation.json",
        ["rescore_primary/folds/0/candidates"])
    add("24:+0.012 24:-0.025 24:+0.006", "selection inflation, three-seed H27, prereg primary units",
        H + "h27-selection-inflation/results.json", ["rows/h27_primary/inflation"], "measured")
    add("24:9", "stored groupings per fold", H + "h27-selection-inflation/results.json",
        ["rows/h27_primary/folds/0/candidates"])
    add("26:+0.019 26:-0.012 26:+0.013", "same check on the reports' three units",
        H + "h27-selection-inflation/results.json", ["rows/h27_reports_units/inflation"], "measured")
    full = "full_pool/row/rank_averaged/"
    add("27:0.027 27:0.262 27:0.234 28:0.02 28:+0.034 29:+0.010 29:−0.017",
        "D21 m15-source minus m23: lead, both scores, the bar, delay, dropped and route-L8 terms",
        H + "h27-m15-vs-m23/results.json",
        [full + "G", full + "S_src", full + "S_m23", "bar", full + "delay", full + "dropped", full + "route_L8"],
        "post hoc, measured")
    add("29:55% 29:9", "PedestriansOnRoad's share of the lead; size of the shared axis",
        H + "h27-m15-vs-m23/results.json",
        ["reading/leading_unit_share", f"full_pool/per_unit/{PED}/m15_best/size"], "post hoc, measured")
    add("31:0.027", "the same lead, quoted by the correction", H + "h27-m15-vs-m23/results.json", [full + "G"])
    ci = "bootstrap/0/rank_averaged/row/"
    add("34:+0.027 34:-0.012 34:+0.056 34:0 34:+0.034 35:+0.014 35:+0.059", "D23 intervals on the lead and the delay term",
        H + "h27-m15-vs-m23-ci/results.json",
        lambda d: [dig(d, ci + "G/point"), dig(d, ci + "G/interval"),
                   0 if dig(d, ci + "G/interval/0") < 0 < dig(d, ci + "G/interval/1") else 1,
                   dig(d, ci + "delay/point"), dig(d, ci + "delay/interval")], "post hoc, measured")

    # ---- items 3 and 4
    add("37:0.95x", "B3-behaviour's UniAD score over the UniAD best-size floor", H + "chance-floor/chance.json",
        lambda d: [dig(d, "uniad/table_rows/B3-behaviour/score") / dig(d, "uniad/null2/best_size_mean")],
        "post hoc label missing", "L", "add 'post hoc' and the source")
    add("38:+1.0 38:-4.1 38:8.0 38:0.43", "Lane P H1, A0 minus A2 in points, 95% interval and one-sided p",
        CL + "score-P.json", ["H1/estimate", "H1/ci95", "H1/p_one_sided"], "pre-registered")
    infractions = "arms/{}/infractions"
    add("39:581 39:821 40:627 40:664", "layout collisions of A0, all A0 infractions, layout collisions of A2 and A3",
        CL + "score-P.json",
        lambda d: [dig(d, infractions.format("A0"))["collisions_layout"], sum(dig(d, infractions.format("A0")).values()),
                   dig(d, infractions.format("A2"))["collisions_layout"], dig(d, infractions.format("A3"))["collisions_layout"]],
        "descriptive")

    # ---- item 5: H27
    pools = ("no24", "no25", "no26")
    add("43:1.27 44:1.38 44:1.89", "two-seed H27 floor ratios of m23, m40, B3-infraction", "results/h27/read.json",
        ["ratios/m23", "ratios/m40", "ratios/B3_infraction"], "protocol-first, locked read")

    def spread(row):
        return lambda d: [f([d["pools"][p]["ratios"][row] for p in pools]) for f in (min, max)]
    add("43:1.64 43:2.00", "range of m23's ratio over the two-seed dev pools", INSAMPLE, spread("m23"), "in-sample")
    add("44:2.00 44:2.18", "range of B3-infraction's ratio over the two-seed dev pools", INSAMPLE,
        spread("B3_infraction"), "in-sample")
    add("43:1.33", "lowest m23 ratio over the 67-pair dev draws", H + "h27-pool-size/summary.json",
        ["cells/h21b3/67/rows/m23/min"], "in-sample")
    add("46:2.78 47:2.11 47:2.00 47:2.11", "three-seed H27 ratios: m23, in-sample m23, m40, B3-infraction",
        "results/h27/read3.json", ["ratios/m23", "in_sample_ratio_m23", "ratios/m40", "ratios/B3_infraction"], "descriptive")
    add("47:1.86", "in-sample three-seed m40 ratio", H + "resample-key/resample-key.json",
        lambda d: [statement(d, "m40 floor ratio", "h21b", "pair")["point"]], "in-sample")
    add("47:2.38", "in-sample three-seed B3-infraction ratio", H + "pool-size-img/summary.json",
        ["by_pairs/100/B3_infraction/median"], "in-sample")
    add("48:0", "how many of the six rows' three-seed intervals against B3-behaviour exclude 0", "results/h27/read3.json",
        lambda d: [sum(not r["minus_B3_behaviour"]["interval"][0] < 0 < r["minus_B3_behaviour"]["interval"][1]
                       for n, r in d["scores"]["rows"].items() if "minus_B3_behaviour" in r)])
    fu = "cells/{}/{}/ratios/{}"
    add("50:1.35 50:2.92 50:0.08 50:0.69 51:1.89 51:2.23", "fixed-units rescore: m23 on the four shared units, the unit effect "
        "per pool, B3-infraction's range over the cells", "results/h27/fixed-units/results.json",
        lambda d: [dig(d, fu.format("two_seed", "U4", "m23")), dig(d, fu.format("three_seed", "U4", "m23")),
                   dig(d, fu.format("two_seed", "U4", "m23")) - dig(d, fu.format("two_seed", "U7", "m23")),
                   dig(d, fu.format("three_seed", "U4", "m23")) - dig(d, fu.format("three_seed", "U7", "m23")),
                   *[f(dig(d, fu.format(p, u, "B3_infraction")) for p in ("two_seed", "three_seed") for u in ("U7", "U5", "U4"))
                     for f in (min, max)]], "post hoc, protocol first, descriptive")
    c, pd = "cells/primary/{}/ratios/m23/point", "paired_differences/primary/{} - s27-28/m23/"
    add("54:2.79 54:2.66 54:1.27", "m23 on seeds 27+29, 28+29 and 27+28", H + "h27-seed-pairs/results.json",
        [c.format(s) for s in ("s27-29", "s28-29", "s27-28")], "post hoc, protocol first, descriptive, measured")
    add("55:0 55:+1.52 55:+0.31 55:+2.24 55:+1.39 55:+0.38 55:+1.78", "paired differences against 27+28",
        H + "h27-seed-pairs/results.json",
        lambda d: [0 if min(dig(d, pd.format(s) + "interval/0") for s in ("s27-29", "s28-29")) > 0 else 1,
                   *[dig(d, pd.format(s) + k) for s in ("s27-29", "s28-29") for k in ("point", "interval")]])
    a = "A/rows/m23/"
    add("59:+0.67 59:−0.21 59:+1.38 60:−0.70 60:−1.70 60:−0.16", "D27 m23 minus H21b, three seeds and two seeds",
        H + "h27-three-seed-robust/results.json",
        [a + "three_minus_h21b/point", a + "three_minus_h21b/interval", a + "two_minus_h21b_67/difference",
         a + "two_minus_h21b_67/interval"], "post hoc, measured")
    st = "C/decomposition/{}/m23/share_of_total/" + PED
    add("62:70% 62:112%", "PedestriansOnRoad's share of the two-seed drop and of the three-seed rise",
        H + "h27-three-seed-robust/results.json", [st.format("h21b_to_two_seed"), st.format("h21b_to_three_seed")])
    add("62:9", "size of the carrying axis", H + "h27-three-seed-unit-size/results.json",
        [f"pools/h27x3/rows/m23/units/{PED}/main_supplier/size"])
    r3 = f"R3_term_intervals/rows/m23/terms/{PED}/"
    loo = f"R2_leave_one_unit_out/rows/m23/by_unit/{PED}/"
    add("65:112%", "the same point share, quoted by D37", H + "h27-three-seed-robust/results.json", [st.format("h21b_to_three_seed")])
    add("66:1.50 67:1.78", "m23 with PedestriansOnRoad left out: three seeds, H21b", H + "h27-three-seed-unit-decomp/results.json",
        [loo + "three_seed", loo + "h21b"], "post hoc, descriptive, measured")

    def term(d):
        t = dig(d, r3 + "term")
        return [t["point"], t["interval"], 0 if t["interval"][0] < 0 < t["interval"][1] else 1]
    add("66:+0.749 66:−0.036 66:+1.554 66:0", "the PedestriansOnRoad term", H + "h27-three-seed-unit-decomp/results.json",
        term, "post hoc, descriptive, measured")
    add("71:207 71:199 71:8 73:33", "D28 reproduction: numbers compared, matches, Monte Carlo noise, counts and labels",
        H + "d27-repro/compare.json",
        lambda d: [len(d["numbers"]), d["verdicts"]["match"], d["verdicts"]["noise"], d["facts_total"]], "descriptive, measured")
    text("71:5 72:3", "split of the 8 noise numbers", H + "d27-repro/report.md",
         r"(?=.*(?:5|five)[^.]{0,60}interval ends)(?=.*(?:3|three)[^.]{0,60}per-unit)")
    text("72:+0.668 72:−0.242 72:+1.429", "the reproduction's m23 gap", H + "d27-repro/report.md",
         r"0\.668 \[−0\.242, \+1\.429\]")
    w = "pools/two/cells/{}/m23/ratio"
    text("77:20 77:50 77:5 77:10 77:15 78:50 78:5 79:20 79:15", "window and top-k grid settings",
         H + "h27-window-topk/protocol.md", r"(?=.*20)(?=.*50)(?=.*\b5\b)(?=.*\b10\b)(?=.*\b15\b)")
    add("78:1.14 79:1.73", "m23 ratio at W 50 / k 5 and W 20 / k 15", H + "h27-window-topk/results.json",
        [w.format("W50_k5"), w.format("W20_k15")], "post hoc, protocol first, descriptive, measured")
    add("79:0.07", "largest distance of the two cells to their bar (1.2, 1.7), bound", H + "h27-window-topk/results.json",
        lambda d: [0.07 if max(1.2 - dig(d, w.format("W50_k5")), dig(d, w.format("W20_k15")) - 1.7) <= 0.07 else 1])
    s29 = H + "h27-three-seed-sens/results.json"
    fold = "family_2/folds/{}/primary/rows/{}/"

    def holds(d):
        w50 = d["family_1"]["rescored_W50"]
        cells = [w50[k]["rows"]["m23"] for k in ("W50_k5", "W50_k10", "W50_k15")]
        cells += [dig(d, fold.format(f, "m23").strip("/")) for f in ("drop27", "drop28", "drop29")]
        ok = all(x["ratio"] >= 1.7 and x[B3B]["delta"] > 0 and x[B3B]["interval"][0] < 0 < x[B3B]["interval"][1] for x in cells)
        return [0, 1.7, 50, 5, 15] if ok else ["reading does not hold"] * 5
    add("81:0 81:1.7 82:50 82:5 82:15", "the reading holds at W 50 for k 5, 10, 15 and in the three folds", s29, holds,
        "post hoc, descriptive, measured")
    add("83:1.44 83:1.93 83:1.27 84:2.14 84:2.79 86:+0.039 86:+0.003 86:+0.087 86:+0.002",
        "D29: W 20 / k 5 refit; no seed 29 fixed and refit; no seed 28 fixed and refit; B3-infraction without 28; its lower end without 29",
        s29, ["family_1/recorded_W20/W20_k5/rows/m23/ratio", fold.format("drop29", "m23") + "ratio",
              "family_2/folds/drop29/d15_refit_ratio_points/m23", fold.format("drop28", "m23") + "ratio",
              "family_2/folds/drop28/d15_refit_ratio_points/m23", fold.format("drop28", "B3_infraction") + B3B + "/delta",
              fold.format("drop28", "B3_infraction") + B3B + "/interval",
              fold.format("drop29", "B3_infraction") + B3B + "/interval/0"], "post hoc, descriptive, measured")
    text("83:20 83:5", "the D17 setting", H + "h27-three-seed-sens/protocol.md", r"(?=.*W ?=? ?20)(?=.*k ?=? ?5)")
    m = "pools/no24/ratios/m23/"
    add("88:1.54 88:1.44", "seeds-25-26 pool: BCa and basic lower ends of m23's ratio", H + "bca-floor/ratios.json",
        [m + "bca/interval/0", m + "basic/0"], "post hoc, measured")
    add("89:1.27", "two-seed H27 m23 ratio", "results/h27/read.json", ["ratios/m23"])
    lm = "summary/rescaled/{}/rows/m23/lower_miss/{}"
    text("91:50 92:0.025", "sub-pool size; nominal one-sided miss rate", H + "interval-calibration/report.md",
         r"(?=.*50[- ]pair)(?=.*0\.025)")
    add("92:0.123 92:0.103", "BCa and basic lower-end miss rates of m23, H21b sub-pools", H + "interval-calibration/results.json",
        [lm.format("bca", "share"), lm.format("basic", "share")], "post hoc, measured")
    add("95:18 96:15 96:300", "BCa and basic lower-end misses of m23, three-seed H27 sub-pools", H + "h27-interval-calibration/results.json",
        lambda d: [dig(d, "summary/rescaled/bca/rows/m23/below"), dig(d, "summary/rescaled/basic/rows/m23/below"),
                   round(dig(d, lm.format("bca", "hits")) / dig(d, lm.format("bca", "share")))], "post hoc, protocol first, measured")
    t = "pools/three_seed/ratios/m23/"
    g = "gap_h21b_minus_three_seed/m23/"
    add("100:1", "m23's ratio stays above 1 under all three methods", H + "h27-three-seed-bca/results.json",
        lambda d: [1 if min(dig(d, t + "interval/0"), dig(d, t + "basic/0"), dig(d, t + "bca/interval/0")) > 1 else 0])
    add("101:2.40 101:3.57 101:2.43 101:4.04 102:−0.67 102:0 102:−1.38 102:+0.21 102:−1.55 102:+0.04 103:−1.68 103:−0.10",
        "D34: BCa and basic intervals of the ratio; the paired gap under three methods", H + "h27-three-seed-bca/results.json",
        lambda d: [dig(d, t + "bca/interval"), dig(d, t + "basic"), dig(d, g + "point"), 0, dig(d, g + "interval"),
                   dig(d, g + "basic"), dig(d, g + "bca/interval")], "post hoc, descriptive, measured")
    um = "summary/refit/rescaled/{}/rows/m23/upper_miss/share"
    add("105:300 108:0.007 108:0.110 108:0.123 109:0.93 106:1", "D39: sub-pools; upper-end miss rates; raw percentile coverage; case",
        H + "paired-gap-coverage/results.json",
        ["subpools", um.format("percentile"), um.format("basic"), um.format("bca"),
         "summary/refit/raw/percentile/rows/m23/coverage/share", "reading/case"], "post hoc, descriptive, measured")
    text("105:50 107:0 108:0.025", "sub-pool size and nominal rate", H + "paired-gap-coverage/protocol.md", r"(?=.*50)(?=.*0\.025)")
    sz = "sizes/{}/summary/refit/{}/bca/rows/m23/"
    add("112:30 112:70 112:100 113:1 114:30 114:11 114:100 114:0.110 114:70 114:14 114:100 114:0.140 114:70 115:7 115:100 115:3 115:1.06",
        "D41: sizes, sub-pools, outcome, BCa upper-end misses, raw count and case, spread ratio",
        H + "paired-gap-coverage-size/results.json",
        lambda d: [d["sizes"]["0.3"]["streams"]["subpools"][1], d["sizes"]["0.7"]["streams"]["subpools"][1], d["sizes"]["0.3"]["subpools"],
                   d["size_rule"]["outcome"], 30, dig(d, sz.format("0.3", "rescaled") + "above"), d["sizes"]["0.3"]["subpools"],
                   dig(d, sz.format("0.3", "rescaled") + "upper_miss/share"), 70, dig(d, sz.format("0.7", "rescaled") + "above"),
                   d["sizes"]["0.7"]["subpools"], dig(d, sz.format("0.7", "rescaled") + "upper_miss/share"), 70,
                   dig(d, sz.format("0.7", "raw") + "above"), d["sizes"]["0.7"]["subpools"], d["size_rule"]["case_70_raw"],
                   d["size_rule"]["spread_ratio_m23_70"]], "post hoc, descriptive, measured")
    raw = "summary/refit/raw/{}/rows/m23/{}"
    db = H + "paired-gap-double-bootstrap/results.json"
    add("117:200 118:500 119:30 119:43 119:36 119:200 120:12 120:200 120:0.060 120:3", "D42: outer pools, inner draws, lower-end misses "
        "(percentile, basic, BCa), BCa upper-end misses, case", db,
        lambda d: [d["outer_read"], d["inner_draws"], *[dig(d, raw.format(k, "below")) for k in ("percentile", "basic", "bca")],
                   d["outer_read"], dig(d, raw.format("bca", "above")), d["outer_read"],
                   dig(d, raw.format("bca", "above")) / d["outer_read"], dig(d, "reading/case")], "post hoc, descriptive, measured")
    text("117:100 121:100", "the full pool's pair count", H + "paired-gap-double-bootstrap/report.md", r"100 pairs")
    add("123:3", "D42's case", db, ["reading/case"])
    add("124:18 124:20", "r36: floor streams in which pool 182 becomes a miss, which makes 13", H + "code-audit-20261221-r36/floor_swap.json",
        ["misses", "of"], "post hoc, measured")
    text("124:13 124:200 124:1", "r36: the count those streams give", H + "code-audit-20261221-r36.md",
         r"at least 13 misses, hence case 1, in 18 of 20 streams")
    d43 = H + "d42-seed-streams/results.json"
    add("128:200 128:15 128:200 129:1 129:3 130:1 130:16 130:200",
        "D43: outer pools, BCa upper-end misses, cases of D43 and D42, shared-stream twin", d43,
        lambda d: [d["outer_read"], dig(d, raw.format("bca", "above")), d["outer_read"], dig(d, "reading/case"),
                   dig(d, "comparison/d42_case"), dig(d, "comparison/d43_cases/refit_shared"),
                   dig(d, raw.replace("refit", "refit_shared").format("bca", "above")), d["outer_read"]],
        "post hoc, descriptive, measured")
    add("129:18", "D43: refit counts compared, all inside D42's intervals", d43,
        lambda d: [sum(len(e) for r in d["comparison"]["d43_counts"]["refit"].values() for e in r.values())
                   if d["comparison"]["rule"]["b_counts_inside"] else -1])
    text("129:13 130:100", "the bar and the pair count", H + "d42-seed-streams/report.md", r"(?=.*\b13\b)(?=.*100 pairs)")

    # ---- item 6: Lane T
    T, TF = CL + "score-T.json", CL + "checks-T-fixed.json"
    add("136:79.8% 136:87.4% 136:+7.7 136:0.0 136:16.3 136:0.027", "A2 and A0 failure rates; H1 estimate, interval and p", T,
        ["arms/A2/failure_rate", "arms/A0/failure_rate", "H1/estimate", "H1/ci95", "H1/p_one_sided"], "pre-registered")
    add("137:0.025 137:0.43", "Holm level for Lane T; Lane P's p", CL + "holm.json", ["T/H1_level", "P/H1_p"], "pre-registered")
    add("138:-1.0 138:-10.9 138:6.9 138:81.2% 138:+6.2 138:1.0 138:12.1 139:78.8% 139:+8.6 139:0.5 139:19.0",
        "H2; A1 and A3 rates and differences from A0", T,
        ["H2/estimate", "H2/ci95", "arms/A1/failure_rate", "descriptive/A1_vs_A0/estimate", "descriptive/A1_vs_A0/ci95",
         "arms/A3/failure_rate", "descriptive/A3_vs_A0/estimate", "descriptive/A3_vs_A0/ci95"], "descriptive, uncorrected")
    add("140:27 140:15 140:405", "routes, seeds per route and drives per arm", T,
        lambda d: [d["targeted_routes"], d["arms"]["A0"]["rollouts"] / d["targeted_routes"], d["arms"]["A0"]["valid"]])
    add("142:288 142:144 143:+2.78 143:-4.17 143:9.72 143:0.234 143:60.4% 143:57.6%", "Lane T H3", TF,
        ["H3/pairs", "H3/routes", "H3/estimate", "H3/ci95", "H3/p_one_sided", "H3/arms/A0/failure_rate",
         "H3/arms/A2/failure_rate"], "descriptive")
    add("144:-195.1", "H4 first read, invalid", CL + "checks-T.json", ["H4/estimate"], "recorded as invalid")
    text("145:33,296 145:0 145:100", "highest single route score of the invalid read", "docs/WHAT_BROKE.md",
         r"up to 33,296 out of 100", "recorded; tag points at checks-T.json", "T", "cite docs/WHAT_BROKE.md:268-271")
    text("144:100%", "the runner's minimum-speed event above 100%", "docs/WHAT_BROKE.md", r"(?i)minimum.?speed|above-traffic|min_speed")
    add("145:+1.88 145:-1.83 145:5.30 145:-1.18 145:-2 146:59 146:118", "H4 corrected", TF,
        ["H4/estimate", "H4/ci95", "H4/lower95_one_sided", "H4/margin", "H4/routes", "H4/pairs"], "post hoc corrected")
    add("146:60", "size of the Bench2Drive subset", CL + "checks-P.json",
        lambda d: [d["H4"]["routes"] + d["H4"]["dropped_pairs"] // 2])

    # ---- item 7: Lane P secondary
    P, PF = CL + "checks-P.json", CL + "checks-P-fixed.json"
    add("148:-0.35 148:-3.1 148:2.4 148:47 148:60 148:-0.19 148:-2.80 148:2.40 148:-2.35 148:-2 149:13 149:60",
        "Lane P H3 and the first H4 read", P,
        lambda d: [d["H3"]["estimate"], d["H3"]["ci95"], d["H4"]["routes"], d["H4"]["routes"] + d["H4"]["dropped_pairs"] // 2,
                   d["H4"]["estimate"], d["H4"]["ci95"], d["H4"]["lower95_one_sided"], d["H4"]["margin"],
                   d["H4"]["dropped_pairs"] // 2, d["H4"]["routes"] + d["H4"]["dropped_pairs"] // 2], "pre-registered (H3 descriptive)")
    add("149:12", "routes restored: 59 minus 47", PF, lambda d: [d["H4"]["routes"] - 47])
    add("150:59 150:60 150:118 150:-1.39 150:-3.81 150:1.01 150:-3.42", "Lane P H4 rescore", PF,
        lambda d: [d["H4"]["routes"], d["H4"]["routes"] + d["H4"]["dropped_pairs"] // 2, d["H4"]["pairs"], d["H4"]["estimate"],
                   d["H4"]["ci95"], d["H4"]["lower95_one_sided"]], "post hoc rescore")

    # ---- lessons
    bp = "by_pairs/{}/{}/median"
    img = H + "pool-size-img/summary.json"
    add("154:1.51 155:2.11", "m23 median floor ratio at 34 pairs (10 draws) and 100 pairs", img,
        [bp.format(34, "m23"), bp.format(100, "m23")], "post hoc label missing", "L", "add label and path")
    add("154:34 155:100", "pair counts", H + "pool-size/draws.json",
        lambda d: [min(x["pairs"] for x in d), max(x["pairs"] for x in d)])
    text("155:2", "B3-infraction 'flat near 2': medians 2.20, 2.11, 2.09, 2.38, a rise of 0.18 under the 0.3 bar", H + "pool-size/report.md",
         r"moves by 0\.18, under the 0\.3 bar.*2\.20 .*2\.11 .*2\.09 .*2\.38.*stays near 2", "post hoc label missing", "L", "add label and path")
    hp = H + "h27-pool-size/summary.json"
    add("157:34 157:100 157:+0.02 157:+0.72 157:+0.19 158:+0.48", "m23 rise from 34 to 100 pairs: H27, no24, no25, no26", hp,
        lambda d: [34, 100, *[rise(d, p, "m23") for p in ("h27",) + pools]], "post hoc, measured")
    add("158:20 159:10 159:0.35 159:+0.62 160:+0.59", "draws; three-seed rise of m23 and query-mean; H27 query-mean", hp,
        lambda d: [d["cells"]["h21b3"]["34"]["draws"], 10, rise(d, "h21b3", "m23"), rise(d, "h21b3", "query-mean"),
                   rise(d, "h27", "query-mean")])
    text("159:0.5", "the locked bar", H + "pool-size/report.md", r"0\.5 bar")
    add("160:−0.015 160:−0.20 160:−0.31 160:−0.37", "H27 minus the lowest two-seed dev pool, m23, at 34, 50, 67, 100 pairs", hp,
        lambda d: [cell(d, "h27", n, "m23") - min(cell(d, p, n, "m23") for p in pools) for n in (34, 50, 67, 100)])

    def lower_at(d):
        low = [n for n in (34, 50, 67, 100) if cell(d, "h27", n, "B3_infraction") < min(cell(d, p, n, "B3_infraction") for p in pools)]
        return low + [n for n in (50, 67) if n not in low]
    add("161:34 161:100 161:50 161:67", "sizes at which B3-infraction is also below every dev pool, then those at which it is not", hp, lower_at)
    sd, s = H + "small-axis-displacement/displacement.json", "summary/top10/"
    text("162:10", "top-10 budget", H + "small-axis-displacement/protocol.md", r"top.?10")
    add("163:35 164:+0.086 164:-0.037 164:0.219 164:0.444 164:4 165:0.068 166:-0.003",
        "rows; top-10 deficit; m23's PedestriansOnRoad match and its axis size; best route-L8 match; recovery", sd,
        [s + "rows_in_R", s + "deficit_G/point", s + "deficit_G/interval", s + "m23_best_for_U1/jaccard",
         s + "m23_best_for_U1/axes/0/size", f"reference_route_l8_alone/top/per_unit/{PED}", s + "recovery_D/route_first/point"],
        "post hoc, protocol first, measured")
    text("163:10 164:10", "top-10 budget", H + "small-axis-displacement/protocol.md", r"top.?10")
    add("167:1.79 167:34 167:1.81 168:100 168:+0.01", "img-mean-allseq medians and rise", img,
        lambda d: [d["by_pairs"]["34"]["img-mean-allseq"]["median"], 34, d["by_pairs"]["100"]["img-mean-allseq"]["median"], 100,
                   d["rise_34_to_100"]["img-mean-allseq"]], "post hoc, measured")
    sr, q = H + "seed-repeat-inflation/seed-repeat.json", "pools/h21b/scoring/{}/"
    con = f"pools/h21b/concentration/units/{PED}/failing_slice/"
    add("171:9 171:4 171:0.190 172:0.193 172:0.090 172:0.134 172:0.63 172:0.33 174:0.38 174:0.37",
        "PedestriansOnRoad routes and pairs; m23 score and floor by route and by pair; lead by route and pair; one-seed and control leads",
        sr, [con + "routes", con + "pairs", q.format("route") + "rows/m23/score", q.format("pair") + "rows/m23/score",
             q.format("route") + "floor/best_size_mean", q.format("pair") + "floor/best_size_mean", "reading/lead_route",
             "reading/pair/lead", "reading/single_seed/median_lead", "reading/single_seed/control_median_lead"], "post hoc, measured in its report")
    d33, sh = H + "h27-three-seed-seed-repeat/results.json", ("scenario-any", "scenario-majority", "pair-any")
    lead = "part3/pools/{}/{}/m23_minus/B3_behaviour/median"
    add("174:0.34 185:0.38 185:0.57 185:0.34 186:0.63", "m23's ratio lead at a matched failing count: control (H21b), then one seed per "
        "pair and whole pairs on both pools", d33,
        [lead.format("h21b", "matched_control"), lead.format("h21b", "single_seed"), lead.format("h27x3", "single_seed"),
         lead.format("h21b", "matched_control"), lead.format("h27x3", "matched_control")], "post hoc, measured")
    add("178:2,000", "random draws per row, none reaching any row", d33,
        lambda d: [d["random_draws"] if not any(r[k]["share_random_at_or_above"] for p in d["part1"]["pools"].values()
                   for r in p["rows"].values() for k in ("scenario", "role_merged")) else -1])

    def shifts(d):
        s_ = [d["part2"]["shifts"][p][c_] for p in ("h21b", "h27x3") for c_ in sh]
        cut = [-x["rows"]["m23"]["ratio_shift"]["point"] for x in s_]
        gaps = [d["part2"]["paired_gap_three_minus_h21b"][c_]["m23"] for c_ in sh]
        route = d["part2"]["paired_gap_three_minus_h21b"]["route"]["m23"]
        return [min(x["floor_factor"] for x in s_), max(x["floor_factor"] for x in s_), min(cut), max(cut),
                max(x["floor_factor"] for x in s_), 0 if all(x["interval"][0] < 0 < x["interval"][1] for x in gaps) else 1,
                min(x["point"] for x in gaps), max(x["point"] for x in gaps), route["point"], route["interval"]]
    add("181:1.25 181:1.60 181:0.53 181:0.98 183:1.6047 183:0 183:+0.36 184:+0.56 184:+0.67 184:−0.21 184:+1.38",
        "counting copies once: floor factor range, m23's ratio cut range, gap range over the collapsed cells", d33, shifts, "post hoc, measured")
    text("182:1.61", "the superseded value quoted by the correction", before("09c02d24"), r"1\.61 times")
    ms, gs = H + "metric-admission-sensitivity/sensitivity.json", H + "grid-shares-merged/counts.json"
    add("189:144", "rescorings per pool: 144 on H21b, 120 defined on two-seed H27", ms, ["full_grid/h21b/defined_cells"],
        "post hoc, measured", "L", "say 144 on H21b and 120 defined on two-seed H27")
    add("190:7% 191:94% 191:75%", "share of cells that keep each separation", ms,
        ["full_grid/h21b/C1_kept/query-mean", "full_grid/h21b/C1_kept/B3_infraction", "full_grid/h27/C1_kept/B3_infraction"])
    qb, ib = "h21b/query-mean > B3_behaviour/", "h21b/B3_infraction > B3_behaviour/"
    i2, i3 = "h27_two_seed/B3_infraction > B3_behaviour/", "h27_three_seed/B3_infraction > B3_behaviour/"
    add("192:10% 192:10 192:104 192:91% 192:95 192:104 192:75% 192:42 192:56", "the same shares with repeated scorings merged", gs,
        [p + k for p in (qb, ib, i2) for k in ("share_distinct", "held_distinct", "distinct")])

    def drops(d):
        x = [d["cells"][c_]["drop"]["ratio_drop"]["m23"] for c_ in d["decision"]["drop"]["cells_checked"]]
        return [min(x), max(x)]
    add("194:0.19 195:1.02", "range of m23's ratio drop over the 13 one-factor cells", ms, drops, "post hoc, measured", "L",
        "the intervals are on the score drop")
    d32 = H + "h27-three-seed-metric-admission/results.json"
    add("202:72 202:−0.001 203:118 203:144 204:113 204:19 204:11", "D32 readings 1 and 2: cells with m23 ahead under A0, A1, A5; "
        "the A2 lead; cells with a clearing row, and by row", d32,
        lambda d: [sum(v["three_seed"] > 0 for k, v in d["readings"]["1"]["leads"].items() if k[:2] in ("A0", "A1", "A5")),
                   d["readings"]["1"]["leads"]["A2/W0/J-RA10"]["three_seed"], d["readings"]["2"]["three_seed"]["any_row"],
                   d["readings"]["2"]["three_seed"]["cells"],
                   *[d["readings"]["2"]["three_seed"]["per_row"][n]["cells"] for n in ("B3_infraction", "m23", "query-mean")]],
        "post hoc, measured, descriptive")
    add("205:49 205:80 205:61% 205:78.5%", "B3-infraction, three-seed H27, merged and per cell", gs,
        [i3 + "held_distinct", i3 + "distinct", i3 + "share_distinct", i3 + "share"])

    def d32_slices(d):
        s_, g_ = d["readings"]["3"]["slices"], d["readings"]["4"]["slices"]
        at = "{}/{}/J-RA10".format
        ped = [v["pedestrians"]["share"] for k, v in s_.items() if "share" in v["pedestrians"] and k.endswith("J-RA10")]
        return [s_[at("A0", "W1")]["m23_ratio"]["point"], s_[at("A0", "W2")]["m23_ratio"]["point"], s_[at("A2", "W0")]["m23_ratio"]["point"],
                min(ped), max(ped), min(ped), 0 if all(v["interval"][0] < 0 < v["interval"][1] for v in g_.values()) else 1,
                g_[at("A2", "W0")]["point"], g_[at("A4", "W0")]["point"]]
    add("206:2.47 206:2.60 206:1.57 207:0.36 207:0.64 208:0.3646 209:0 210:−0.24 210:−0.15", "D32 readings 3 and 4", d32, d32_slices,
        "post hoc, measured, descriptive")
    text("208:0.37", "the superseded value quoted by the correction", before("08705d11"), r"0\.37 to 0\.64")
    pi, top = H + "pair-influence/influence.json", "pools/h21b/modes/F/quantities/{}/top/{}/share"
    C, Ctop = "contrast:m23-B3_behaviour:rank_averaged", "contrast:m23-B3_behaviour:top10"
    I, Itop = C.replace("m23", "B3_infraction"), Ctop.replace("m23", "B3_infraction")
    add("213:0.190 213:0.133", "m23 and B3-behaviour, rank-averaged, H21b", pi,
        lambda d: [d["pools"]["h21b"]["modes"]["F"]["quantities"]["score:m23:rank_averaged"]["full"],
                   d["pools"]["h21b"]["modes"]["F"]["quantities"]["score:m23:rank_averaged"]["full"]
                   - d["pools"]["h21b"]["modes"]["F"]["quantities"][C]["full"]], "post hoc, measured")
    add("213:+0.057 213:−0.004 213:+0.135", "its pair-bootstrap interval", H + "resample-key/resample-key.json",
        lambda d: [statement(d, "m23 - B3_behaviour (score)", "h21b", "pair")[k] for k in ("point", "lower", "upper")])
    add("214:0", "the interval includes 0", H + "resample-key/resample-key.json",
        lambda d: [0 if statement(d, "m23 - B3_behaviour (score)", "h21b", "pair")["class"] == "includes" else 1])
    add("215:45% 215:47% 216:67% 216:79% 217:15% 217:6 217:8%", "shares of the leads held by the top pair, the top 3 pairs; of m23's own "
        "score; of B3-infraction's lead (top-10, rank-averaged; the 6 is a share times 100)", pi,
        lambda d: [dig(d, top.format(C, 1)), dig(d, top.format(Ctop, 1)), dig(d, top.format(C, 3)), dig(d, top.format(Ctop, 3)),
                   dig(d, top.format("score:m23:rank_averaged", 1)), 100 * dig(d, top.format(Itop, 1)), dig(d, top.format(I, 1))],
        "post hoc, measured")
    add("218:+0.008", "m23's lead on two-seed H27, negative without f2d-32", pi,
        lambda d: [d["pools"]["h27"]["modes"]["F"]["quantities"][C]["full"]
                   if d["pools"]["h27"]["modes"]["F"]["quantities"][C]["top"]["1"]["without"] < 0 else -1])
    pr, rs = H + "pair-influence-refit/refit.json", "pools/h21b/summaries/refit/{}/"
    add("221:49% 221:65% 221:1.09 221:1.36 223:0.064 223:0.097", "refit without f2d-86: shares, retention, refit noise", pr,
        [rs.format(C) + "fixed_top_refit/1/share", rs.format(Ctop) + "fixed_top_refit/1/share",
         f"pools/h21b/focus_retention/{C}/r", f"pools/h21b/focus_retention/{Ctop}/r", f"pools/h21b/noise/{C}", f"pools/h21b/noise/{Ctop}"],
        "post hoc, measured")
    add("223:5 223:36", "single refit removals that reverse the lead", pr,
        lambda d: [len(dig(d, rs.format(k) + "single_flips")) for k in (C, Ctop)])
    text("221:0.073 221:0.444", "best top-10 match on PedestriansOnRoad without and with the pair", H + "pair-influence-refit/report.md",
         r"top-10 match of 0\.073, against 0\.444", "post hoc, measured")
    d30, vq = H + "h27-pair-influence/results.json", "pools/h27x3/modes/F/verdict_quantities/"
    pp = "pools/h27x3/pedestrians/pairs/f2d-{}/{}/delta"
    jr = "pools/h27x3/pedestrians/joint_removal/"
    add("228:0.032 228:0.053 228:0.24 229:0.099 229:0.144 229:0.81 230:0.098", "D30: change without the top 3 pairs, half-widths, "
        "f2d-86's effect on the ratio", d30,
        [vq + "V1/drops/3", vq + "V2/drops/3", vq + "V3/drops/3", vq + "V1/h", vq + "V2/h", vq + "V3/h", pp.format(86, "V3")],
        "post hoc, descriptive, measured")
    add("231:+0.031 231:+0.038 231:+0.34", "effect of removing f2d-85 (influence with the sign turned)", d30,
        lambda d: [-dig(d, pp.format(85, v)) for v in ("V1", "V2", "V3")])
    add("232:−0.098 232:+0.098", "influence of f2d-86 quoted by the correction (first printed with the removal sign)", d30,
        lambda d: [-dig(d, pp.format(86, "V3")), dig(d, pp.format(86, "V3"))])
    add("233:2.78 234:1.48 234:+0.085 234:−0.004", "ratio and lead with and without all five PedestriansOnRoad pairs", d30,
        [jr + "ratio:m23:rank_averaged/full", jr + "ratio:m23:rank_averaged/without", jr + C + "/full", jr + C + "/without"])
    add("235:17 235:21% 235:45 235:47%", "top pair's share of the lead: three seeds, then H21b (17 and 45 are shares times 100)", d30,
        lambda d: [100 * dig(d, vq + "V1/shares/1"), dig(d, vq + "V2/shares/1"),
                   100 * dig(d, "pools/h21b/modes/F/verdict_quantities/V1/shares/1"),
                   dig(d, "pools/h21b/modes/F/verdict_quantities/V2/shares/1")])
    d36, gp = H + "h27-three-seed-unit-size/results.json", "pools/{}/gaps/rank_averaged/B3_behaviour/"
    mu = f"pools/{{}}/rows/m23/units/{PED}/"
    add("238:+0.090 238:+0.043", "PedestriansOnRoad's part of the lead", d36,
        [gp.format(p) + f"units/{PED}/point" for p in ("h27x3", "h21b")], "post hoc, descriptive, measured")
    add("238:+0.085 238:+0.057", "the lead on both pools", d30, ["comparison/V1/h27x3/full", "comparison/V1/h21b/full"])
    add("239:−0.16 239:0.24 240:−0.165 240:−0.1648 241:0.57 241:0.29 242:0.655 242:0.663 242:0.089 243:0.325 242:9 244:1.58 244:2.10",
        "D36: shares of axes of 5 routes or fewer; the unit's share of m23's score; the supplier's part; the 10-route cut", d36,
        lambda d: [dig(d, gp.format("h27x3") + "size/le5/small_share"), dig(d, gp.format("h21b") + "size/le5/small_share"),
                   dig(d, gp.format("h27x3") + "size/le5/small_share"), dig(d, gp.format("h27x3") + "size/le5/small_share"),
                   dig(d, mu.format("h27x3") + "share_of_row"), dig(d, mu.format("h21b") + "share_of_row"),
                   dig(d, mu.format("h27x3") + "main_supplier/supply_rank_averaged"), dig(d, mu.format("h27x3") + "rank_averaged"),
                   dig(d, mu.format("h21b") + "top10_axis/supply_rank_averaged"), dig(d, mu.format("h21b") + "rank_averaged"),
                   dig(d, mu.format("h27x3") + "main_supplier/size"), dig(d, gp.format("h27x3") + "size/le10/small_share"),
                   dig(d, gp.format("h21b") + "size/le10/small_share")], "post hoc, descriptive, measured")
    add("242:4 243:0.444", "the H21b axis size and the unit's top-10", d36,
        [mu.format("h21b") + "top10_axis/size", mu.format("h21b") + "top10"])
    text("239:−0.17", "the superseded value quoted by the correction", before("08705d11"), r"−0\.17 and 0\.24")
    text("238:5 241:5 243:4 243:10 244:10 244:10", "size cuts and the top-10 metric", H + "h27-three-seed-unit-size/report.md",
         r"(?=.*5 routes)(?=.*10)")
    rk = H + "resample-key/resample-key.json"
    add("247:25 247:100", "scenario classes and pairs", rk, ["by_key/h21b/scenario/clusters", "by_key/h21b/pair/clusters"])
    add("248:−0.061 248:−0.133 248:+0.010", "m23 minus B3-infraction, two-seed H27, scenario key", rk,
        lambda d: [statement(d, "m23 - B3_infraction (score)", "h27", "scenario")[k] for k in ("point", "lower", "upper")], "post hoc, measured")
    add("249:+0.057 249:+0.007 249:+0.103 250:0 250:0.837 250:0.107 250:1.229", "route key: m23 minus B3-behaviour on H21b; the ratio drop", rk,
        lambda d: [*[statement(d, "m23 - B3_behaviour (score)", "h21b", "route")[k] for k in ("point", "lower", "upper")],
                   0 if d["drops"]["route"]["ratio"]["m23"]["interval"][0] > 0 else 1, d["drops"]["route"]["ratio"]["m23"]["point"],
                   d["drops"]["route"]["ratio"]["m23"]["interval"]], "post hoc, measured")
    d31 = H + "h27-three-seed-resample-key/results.json"
    add("254:10 255:5 255:5", "D27's pair-key separations, lost under the scenario key by metric", d31,
        lambda d: [sum(x["lost"] for x in d["survival"]["scenario"]["counts"].values()),
                   *[x["lost"] for x in d["survival"]["scenario"]["counts"].values()]], "post hoc, descriptive, measured")
    text("255:10 255:25", "top-10 metric; scenario classes", H + "h27-three-seed-resample-key/report.md", r"(?=.*top.?10)(?=.*\b25\b)")

    def gap(d):
        x = next(s_ for s_ in d["families"]["C"] if s_["id"] == "C5" and s_["key"] == "scenario")
        return [x["point"], x["lower"], x["upper"], x["lower"]]
    add("257:+0.67 257:−0.67 257:+1.44 258:−0.6748", "m23 three seeds minus H21b, scenario key", d31, gap)
    text("257:−0.68", "the superseded value quoted by the correction", before("08705d11"), r"−0\.68, \+1\.44")

    def qm(d):
        x = next(s_ for s_ in d["families"]["A"] if s_["statement"] == "query-mean - B3_behaviour [rank_averaged]" and s_["key"] == "scenario")
        return [x["median"], x["lower"], x["upper"]]
    add("261:+0.059 261:+0.002 261:+0.148", "query-mean minus B3-behaviour, scenario key, bootstrap median", d31, qm)
    bn, nb = H + "best-of-n-null/null.json", "nulls/B/rank_averaged/best_of_n/"
    add("263:300 264:0.288 264:0 264:20,000 264:4.6% 265:300 265:0.346", "N; m23's score; null A draws at or above it; draws; null B tail; "
        "best of 300 median", bn,
        lambda d: [d["settings"]["ns"][-1], d["rows"]["rank_averaged"]["m23"], dig(d, "nulls/A/rank_averaged/best_of_n/1/tail/m23"),
                   d["settings"]["single_draws"], dig(d, nb + "1/tail_closed_form/m23"), d["settings"]["ns"][-1], dig(d, nb + "300/quantiles/0.5")],
        "post hoc, measured")
    ty = H + "method-search-synthesis-20261214/tally.json"
    text("267:325", "tries counted by VARIANTS.md (recounted by check_counts.py)", TABLE, r"325")
    add("268:52 268:26 269:50 269:52 270:12 270:0.529", "synthesis: tries, families, tries that pool a new source, all tries, Wall's axis and match", ty,
        lambda d: [d["counts"]["rows"], d["counts"]["families"], d["counts"]["rows"] - sum(r["id"] in ("j193", "j194") for r in d["rows"]),
                   d["counts"]["wall_top10_equals_m23"],
                   12 if d["counts"]["rows_holding_each_m23_axis"]["route-L8 #4 (12)"] == 52 else -1,
                   next(r for r in d["rows"] if r["id"] == "j138")["top10_unit"]["Wall"]], "post hoc, descriptive, tallies")
    text("270:10 271:10 273:10", "top-10 metric", H + "method-search-synthesis-20261214/report.md", r"top-10")
    jr138 = "rows/j138-consensusL8+routeL8/"
    add("271:0.432 271:0.395 271:+0.037 272:−0.001 272:+0.327", "j138 and m23 on top-10", H + "j138/report-j138.json",
        [jr138 + "mean_best", "rows/m23/mean_best", jr138 + "vs/m23/delta", jr138 + "vs/m23/interval"], "descriptive")
    add("273:46 274:82% 277:0.217 277:0.266 277:0.288 282:0.134", "rows below m23 on the unit; its share of the deficit; three orders; "
        "median distance from point to lower end", ty,
        lambda d: [d["counts"]["ped_top10_below_m23"], d["counts"]["ped_share_of_deficit_median"],
                   *[next(r for r in d["rows"] if r["id"] == i)["ra"] for i in ("j194", "j193")], d["counts"]["ra_range"][1],
                   d["counts"]["point_minus_lower_end_median"]], "tallies; extrapolation labelled")
    add("282:0.13", "the same distance, 'about'", ty, ["counts/point_minus_lower_end_median"])
    text("275:7 275:4 275:4 276:88", "m15's group sizes and the pairs in the 4-route group", H + "method-search-synthesis-20261214/report.md",
         r"The 4-route group is three\s+seed copies of `f2d-86` and one route of `f2d-88`")
    add("280:0.090 280:0.134", "H21b floor by route and with copies merged", sr,
        [q.format("route") + "floor/best_size_mean", q.format("pair") + "floor/best_size_mean"])
    ps, ar = H + "pca-solver-sensitivity/results.json", "pools/h27/arms/{}/{}/ratio/point"
    ex = "pools/h27/exact_minus_seed0/m15-source/"
    add("290:1.271 290:1.252 293:1.589 293:1.330 293:−0.260 293:−0.483 293:−0.004", "D38: two-seed H27 ratios of m23 and m15-source, stored and "
        "exact PCA; the paired difference", ps,
        [ar.format("seed0", "m23"), ar.format("exact", "m23"), ar.format("seed0", "m15-source"), ar.format("exact", "m15-source"),
         ex + "point", ex + "interval"], "post hoc, descriptive, measured")
    text("289:1 289:4 290:0 291:1 292:1", "PCA arms and the interval reading of m40", H + "pca-solver-sensitivity/report.md",
         r"clears 1 under seed 0, exact PCA and seeds 1 and 4, and includes 1 under seeds 2 and 3")
    add("297:0 297:357", "failing test-pool routes with no infraction; failing routes", H + "test-pool-local-checks/results.json",
        ["none_axis_simlingo_test/failing_without_infraction", "gates/N1/failing"], "post hoc, descriptive, measured")
    text("306:7503305962", "comment id of the request to Chris (the comment itself is on GitHub, not opened)", "docs/JOURNAL.md",
         r"Asked Chris on issue 9 \(comment 7503305962\)", "recorded")

    # ---- statements with the count in words
    claim = L.claim
    chance = H + "chance-floor/chance.json"
    claim(10, "is the only row whose interval clears B3-behaviour on SimLingo, TF++, UniAD and pooled",
          "caption bold in all four cells; B3-infraction, the only other row clear on UniAD, includes 0 on SimLingo", TABLE,
          lambda d: "+0.038 [0.006, 0.077]** | 0.169<br>**+0.103 [0.033, 0.143]**" in d and "+0.016 [−0.011, 0.051]" in d)

    def furthest(d):
        rows = (("img-mean", .121), ("query-mean", .157), ("caption", .169), ("B3-infraction", .147), ("B3-behaviour", .131),
                ("m40", .154), ("B7-pool", .076), ("m23", .150))
        return {r for r, _ in sorted(rows, key=lambda x: share(d, *x))[:2]} == {"m23", "m40"}
    claim(15, "The finalists fell furthest and ended below the floor", "are m23 and m40 the two lowest shares", chance, furthest, "W",
          "m23 fell furthest; B7-pool (35%) fell slightly further than m40 (36%)")
    claim(20, "m23 stays on top in most folds", "winner in 2 of 3 folds", H + "selection-inflation/inflation.json",
          lambda d: sum(f["winner"] == "h21b/m23" for f in d["rescore_primary"]["folds"]) == 2)
    d19 = H + "h27-selection-inflation/results.json"
    claim(25, "m23 wins no fold and its ingredient m15-source wins all three", "fold winners", d19,
          lambda d: [f["winner"] for f in d["rows"]["h27_primary"]["folds"]] == ["m15-source"] * 3)
    claim(26, "m23 wins all three folds", "m23_wins on the reports' units", d19, lambda d: d["rows"]["h27_reports_units"]["m23_wins"] == 3)
    claim(29, "the same on each seed", "leading term per seed", H + "h27-m15-vs-m23/results.json",
          lambda d: {x["leading_term"] for x in d["reading"]["per_seed"].values()} == {"delay"})
    claim(30, "m23 puts it third instead of second", "position of the shared axis", H + "h27-m15-vs-m23/results.json",
          lambda d: [d["full_pool"]["per_unit"][PED][k]["position"] for k in ("m23_best", "m15_best")] == [3, 2])
    claim(56, "three seeds add no clear rise over either seed-29 pair, and the infraction log shows no seed-29 rise",
          "paired intervals that include 0", H + "h27-seed-pairs/results.json",
          lambda d: all(x["interval"][0] < 0 < x["interval"][1] for x in (
              d["paired_differences"]["primary"][k][r] for k, r in (("s27-28-29 - s27-29", "m23"), ("s27-28-29 - s28-29", "m23"),
              ("s27-29 - s27-28", "B3_infraction"), ("s28-29 - s27-28", "B3_infraction")))))
    claim(67, "leaving out any other unit keeps it", "sign of the rise per left-out unit", H + "h27-three-seed-unit-decomp/results.json",
          lambda d: all((x["difference"] > 0) == (u != PED) for u, x in d["R2_leave_one_unit_out"]["rows"]["m23"]["by_unit"].items()))
    claim(73, "Two of 33 counts and labels differ", "facts_equal is 31 of 33", H + "d27-repro/compare.json",
          lambda d: (d["facts_equal"], d["facts_total"]) == (31, 33))
    claim(90, "every BCa upper end is unstable", "all rows of all pools", H + "bca-floor/ratios.json",
          lambda d: all(x["bca"]["unstable"][1] for p in d["pools"].values() for x in p["ratios"].values()))
    claim(101, "every single-pool BCa upper end is unstable", "all rows of both pools", H + "h27-three-seed-bca/results.json",
          lambda d: all(x["bca"]["unstable"][1] for p in d["pools"].values() for x in p["ratios"].values()))
    claim(121, "with stored axes held fixed all three methods are calibrated on m23's gap", "fixed-axes calls, raw ends", db,
          lambda d: all(dig(d, f"summary/fixed/raw/{k}/rows/m23/call") == "calibrated" for k in ("percentile", "basic", "bca")))
    claim(131, "with fixed axes only the percentile method is calibrated", "fixed-axes calls, raw ends", d43,
          lambda d: [dig(d, f"summary/fixed/raw/{k}/rows/m23/call") == "calibrated" for k in ("percentile", "basic", "bca")] == [True, False, False])
    claim(181, "the floor carries the cut in every cell on both pools", "carrier per cell", d33,
          lambda d: all(d["part2"]["shifts"][p][c_]["rows"]["m23"]["carrier"] == "floor" for p in ("h21b", "h27x3") for c_ in sh))
    claim(189, "reverse no ordering", "cells_with_reversal is empty", ms, lambda d: d["full_grid"]["cells_with_reversal"] == {})
    claim(194, "never clears its interval", "the score drop's interval includes 0 in all 13 one-factor cells", ms,
          lambda d: all(x["interval"][0] < 0 < x["interval"][1] for x in
                        (d["cells"][c_]["drop"]["m23_score_drop"] for c_ in d["decision"]["drop"]["cells_checked"])))
    claim(203, "No row clears B3-behaviour at the base", "base_clears is empty", d32, lambda d: d["readings"]["2"]["base_clears"] == [])
    claim(204, "m23 19, all under A5, query-mean 11, all weighted", "admission and weighting of the clearing cells", d32,
          lambda d: all(k.startswith("A5") for k, v in d["cells"].items() if "m23" in v["h27x3"]["clears"])
          and all("/W0/" not in k for k, v in d["cells"].items() if "query-mean" in v["h27x3"]["clears"]))
    claim(216, "no single removal reverses it", "single_flips of the rank-averaged and top-10 lead", pi,
          lambda d: not any(d["pools"]["h21b"]["modes"]["F"]["quantities"][k].get("single_flips") for k in (C, Ctop)))
    claim(229, "re-evaluated admission gives the same labels", "labels in mode R", d30,
          lambda d: {d["pools"]["h27x3"]["modes"]["R"]["verdict_quantities"][v]["label"] for v in ("V1", "V2", "V3")} == {"spread"})
    claim(252, "The ties and most floor-ratio verdicts hold under all three units", "do all statements that tie under the pair key also tie "
          "under the route key (m23 against B3-behaviour on H21b does not)", rk,
          lambda d: all(s_["class"] == "includes" for s_ in d["statements"] if s_["id"] in ("D1", "D2", "D3")), "W",
          "name the two ties: m23 against B3-infraction on H21b and m23 against B3-behaviour on two-seed H27")
    claim(256, "holds under all three units", "class of every floor ratio and ratio difference by key", d31,
          lambda d: not any(s_["verdict_change"] for s_ in d["families"]["C"]))
    claim(260, "Row orderings on three seeds hold under the pair key only", "are any of the 10 separations kept under the route key "
          "(stored: 10 kept, 0 lost)", d31,
          lambda d: sum(x["kept"] for x in d["survival"]["route"]["counts"].values()) == 0, "W", "the route key keeps all 10 and adds 15")
    claim(261, "separation, query-mean above B3-behaviour", "new separations under the scenario key: 1, marginal", d31,
          lambda d: sum(x["new"] for x in d["survival"]["scenario"]["counts"].values()) == 1)
    claim(270, "None has a point estimate above m23 on the rank-averaged", "rows above m23", ty, lambda d: d["counts"]["minus_m23_point_above_0"] == 0)
    claim(276, "The six rows that match m23 on that unit all hold that group", "do all six rows hold the 4-route group (stored: 5; j138 holds "
          "its routes inside a 5-route group and scores 0.556, above m23's 0.444)", ty,
          lambda d: set(d["counts"]["rows_ped_top10_at_least_m23"]) <= set(d["counts"]["rows_holding_m15_4"]), "W",
          "five of the six hold it exactly")

    def arms(pool, row):
        return lambda d: {a_ for a_, x in d["pools"][pool]["arms"].items() if x[row]["ratio"]["interval"][0] > 1}
    claim(258, "it holds in four of six PCA arms", "arms where m40's interval is above 1", ps,
          lambda d: arms("h27x3", "m40")(d) == {"seed0", "exact", "seed1", "seed4"})
    claim(291, "clears 1 under four arms (exact PCA included) and includes 1 under seeds 2 and 3", "the same arms", ps,
          lambda d: arms("h27x3", "m40")(d) == {"seed0", "exact", "seed1", "seed4"})

    names = {"seed number": "46:29 54:28 54:29 54:27 55:27 55:28 56:29 57:27 57:28 74:28 74:29 75:28 75:29 88:25 88:26 258:0",
             "list item or reading number": "201:2 202:1 203:2 206:3 208:4", "Holm's alpha/2": "137:2",
             "top-3 or top-10 as a name": "216:10 216:3 221:10 223:10 228:3 228:10", "issue number": "306:9"}
    for reason, tokens in names.items():
        for item in tokens.split():
            line, token = item.split(":")
            L.NAMES[(int(line), token)] = reason
    claim(5, "every number below is copied from them", "most entries here read a file the header does not name", "research/findings.md",
          lambda d: sum(not any(k in e["source"] for k in ("comparison-table", "chance-floor", "score-P", "score-T", "holm"))
                        for e in L.ENTRIES) > len(L.ENTRIES) / 2, "T", "name the inline tags as sources of record too")
    claim(139, "at equal frame budget, failed less", "the shared budget was planned; the dry run fell short of it", "docs/prereg-closed-loop.md",
          lambda d: "caption target 3 has 1,931 of its 2,266" in d, "L", "say 'at the same planned frame budget'")
