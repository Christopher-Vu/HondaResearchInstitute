"""Code audit r41: D47's results.json and report.md against the independent recount in score.json.

Part 1 compares every number in D47's results.json that the recount also computes, at full precision. Part 2 reads
every table row of report.md and checks each printed number against the recount, rounded as printed. Part 3 checks
the numbers and words in the prose, one claim at a time. Part 4 lists what changes under the rebuilt reading.

    python results/h21/code-audit-20261224-r41/compare.py > results/h21/code-audit-20261224-r41/compare.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D47 = REPO / "results/h21/d47-customobstacles-share"
UNIT = "F2D_CustomObstacles"
NUMBER = re.compile(r"[+-]?\d+\.\d+|[+-]?\d+")
POOLS, ROUNDS = ("P5", "P3", "P2"), ("round1", "round2")


def decimals(text: str) -> int:
    return len(text.split(".")[1]) if "." in text else 0


def printed_ok(text: str, value: float) -> bool:
    """The printed number is the recount rounded to the printed decimals (half a unit in the last place)."""
    return abs(float(text) - value) <= 0.5 * 10 ** -decimals(text) + 1e-9


class Ledger:
    def __init__(self):
        self.rows, self.bad, self.worst, self.count = 0, [], {}, {}

    def check(self, section: str, where: str, text: str, value: float):
        self.rows += 1
        self.count[section] = self.count.get(section, 0) + 1
        gap = abs(float(text) - value)
        self.worst[section] = max(self.worst.get(section, 0.0), gap)
        if not printed_ok(text, value):
            self.bad.append(f"{section} | {where}: printed {text}, recount {value:.6f}")

    def same(self, section: str, where: str, printed, recount):
        self.rows += 1
        self.count[section] = self.count.get(section, 0) + 1
        if printed != recount:
            self.bad.append(f"{section} | {where}: printed {printed!r}, recount {recount!r}")


# ---------- part 1: results.json at full precision ----------

def leaves(a, b, path=""):
    """Pairs of numeric leaves present in both trees."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a.keys() & b.keys():
            yield from leaves(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            yield f"{path} length", len(a), len(b)
        for i, (x, y) in enumerate(zip(a, b)):
            yield from leaves(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        yield path, float(a), float(b)
    elif a == b or isinstance(a, (str, bool)) or a is None:
        yield path, a, b


def lead_cell(c: dict) -> dict:
    return {"delta": c["point"], "interval": c["interval"], "word": c["word"]}


def as_d47(mine: dict) -> dict:
    """The recount's round, renamed to D47's field names where they differ."""
    q2 = mine["q2"]
    w0 = q2["weight_0"]
    singles = {}
    for p, c in q2["without_pair"].items():
        singles[p] = {"unit_failing": c["unit_failing"], "routes_left": c["routes_left"],
                      "share": c["weight_0"]["share"], "share_change": c["weight_0"]["share_change"],
                      "lead": lead_cell(c["weight_0"]["lead"]), "lead_change": c["weight_0"]["lead_change"],
                      "rebuilt_pool": {"lead": lead_cell(c["rebuilt"]["lead"]), "share": c["rebuilt"]["share"],
                                       "point_difference_from_weight_0": max(c["G3_share_difference"], c["G3_lead_difference"])}}
    q1 = mine["q1"]
    return {"lead": lead_cell(mine["lead"]), "share": mine["share"], "carrier": mine["carrier"],
            "without_unit": {u: lead_cell(c) for u, c in mine["without_unit"].items()},
            "q1": {"caption_runs": q1["caption_runs"], "B3_behaviour": q1["B3_behaviour"], "middle_runs": q1["middle_runs"],
                   "caption_on_unit": q1["caption_on_unit"], "share": q1["share"], "match_part": q1["match_part"],
                   "order_part": q1["order_part"], "share_word": q1["word"], "T1_one_caption_group_per_run": q1["T1"],
                   "split_by_group": [{k: v for k, v in s.items() if k != "row" or True} for s in q1["split"]]},
            "q2": {"pairs": q2["pairs"], "share_point": q2["share_point"], "lead_point": q2["lead_point"],
                   "without_pair": singles, "share_largest_drop": w0["share_largest_drop"],
                   "share_largest_lift": w0["share_largest_lift"], "lead_largest_drop": w0["lead_largest_drop"],
                   "lead_largest_lift": w0["lead_largest_lift"], "minimum_count": w0["min"]["k"],
                   "minimum_count_word": w0["min"]["word"], "subsets_of_that_size": w0["min"]["of"],
                   "subsets_reaching_0": w0["min"]["subsets"], "lead_range_at_minimum": w0["min"]["lead_range"],
                   "subsets_reaching_0_by_size": {str(k): v for k, v in w0["min"]["by_size"].items()},
                   "greedy_path": w0["greedy"]},
            "q3": {"share": mine["q3"]["share"], "share_change": mine["q3"]["share_change"], "lead": lead_cell(mine["q3"]["lead"]),
                   "middle_runs": mine["q3"]["middle_runs"],
                   "lead_group_by_run": [{"run": m["run"], "before": m["before"], "after": m["after"],
                                          "changed": m["before"] != m["after"]} for m in mine["q3"]["lead_group_by_run"]]}}


def part1(theirs: dict, mine: dict) -> list[str]:
    out, numbers, worst, other, bad = [], 0, 0.0, 0, []
    for name in POOLS:
        for rn in ROUNDS:
            a = theirs["pools"][name][rn]
            b = as_d47(mine["pools"][name][rn])
            for i, split in enumerate(a["q1"]["split_by_group"]):
                split.pop("run", None) if split["row"] == "B3_behaviour" else None
            for path, x, y in leaves(a, b, f"{name}.{rn}"):
                if isinstance(x, float) and isinstance(y, float):
                    numbers += 1
                    worst = max(worst, abs(x - y))
                    if abs(x - y) > 1e-12:
                        bad.append(f"{path}: D47 {x!r}, recount {y!r}")
                else:
                    other += 1
                    if x != y:
                        bad.append(f"{path}: D47 {x!r}, recount {y!r}")
        st, r2 = theirs["pools"][name]["statements"], mine["pools"][name]["R2"]
        for x, y in ((st["R1_customobstacles_carries_round2"], mine["pools"][name]["R1"]),
                     (st["R2_same_groups_do_the_work"]["holds"], r2["holds"])):
            other += 1
            bad += [] if x == y else [f"{name} statement: D47 {x}, recount {y}"]
        for k, kk in (("median_jaccard", "median"), ("min", "min"), ("max", "max")):
            numbers += 1
            gap = abs(st["R2_same_groups_do_the_work"][k] - r2[kk])
            worst = max(worst, gap)
            bad += [] if gap < 1e-12 else [f"{name} R2 {k}: {gap}"]
    out.append(f"numeric leaves compared: {numbers}, largest difference {worst:.3g}")
    out.append(f"non-numeric leaves compared (names, words, ranks, route lists, flags): {other}")
    out.append(f"over 1e-12 or unequal: {len(bad)}")
    out += [f"  {b}" for b in bad]
    g = theirs["gate"]
    out.append(f"gate: D47 G1 {g['G1_d46_share']:.3g} vs recount {mine['gate']['G1']:.3g}; "
               f"G4 {g['G4_r37_reverse_ties']:.3g} vs {mine['gate']['G4']:.3g}; G3 held {g['G3_weight_0_against_rebuilt_pools']['pairs_held']} "
               f"vs {mine['gate']['G3_held']} of {mine['gate']['G3_removals']}; missed "
               f"{[(m['pool'], m['round'], m['pair'], round(m['point_difference'], 6)) for m in g['G3_weight_0_against_rebuilt_pools']['missed']]} vs "
               f"{[(m['pool'], m['round'], m['pair'], round(m['difference'], 6)) for m in mine['gate']['G3_missed']]}")
    return out


# ---------- part 2: every table row of report.md ----------

def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def interval_numbers(text: str) -> list[str]:
    return NUMBER.findall(text)


def check_cell(ledger: Ledger, section: str, where: str, text: str, values: list[float]):
    found = interval_numbers(text)
    if len(found) != len(values):
        ledger.bad.append(f"{section} | {where}: could not read {text!r} as {len(values)} numbers")
        return
    for t, v in zip(found, values):
        ledger.check(section, where, t, v)


def groups_table(ledger: Ledger, lines: list[str], rn: str, mine: dict):
    pool = None
    for line in lines:
        c = cells(line)
        pool = c[0] or pool
        r = mine["pools"][pool][rn]["q1"]
        where = f"{rn} {pool} {c[1]} {c[3]}"
        rank, name = c[3].split(", ", 1)
        if c[1] == "B3":
            g = next(x for x in r["B3_behaviour"]["groups"] if x["rank"] == int(rank))
            score = r["B3_behaviour"]["score"]
        else:
            run = int(c[1].strip("*"))
            ledger.same("1 groups", where + " bold = middle", c[1].startswith("**"), run in r["middle_runs"])
            g, score = r["caption_runs"][run]["lead_group"], r["caption_runs"][run]["score"]
            ledger.same("1 groups", where + " best match is lead", r["caption_runs"][run]["best_match"]["rank"], g["rank"])
        ledger.same("1 groups", where + " rank, name", (int(rank), name), (g["rank"], g["name"]))
        ledger.check("1 groups", where + " score", c[2], score)
        ledger.same("1 groups", where + " size", int(c[4]), g["size"])
        ledger.check("1 groups", where + " jaccard", c[5], g["jaccard"])
        ledger.check("1 groups", where + " credit", c[6], g["credit"])
        ledger.same("1 groups", where + " composition", [int(x) for x in c[7].split(" / ")],
                    [g["unit_failing"], g["other_units_failing"], g["other"]])


def parts_list(text: str) -> list[tuple[float, str]]:
    return [(float(m.group(1)), m.group(2)) for m in re.finditer(r"([+-]\d+\.\d+) \(([^)]*)\)", text)]


def split_table(ledger: Ledger, lines: list[str], mine: dict):
    for line in lines:
        c = cells(line)
        pool, rn = c[0], "round" + c[1]
        r = mine["pools"][pool][rn]
        q1, where = r["q1"], f"{pool} {rn}"
        check_cell(ledger, "1 split", where + " share", c[2], [r["share"]["point"], *r["share"]["interval"]])
        ledger.same("1 split", where + " middle runs", [int(x) for x in c[3].split(", ")], q1["middle_runs"])
        printed = parts_list(c[4]) + parts_list(c[5])
        recount = {(f"run {s['run']} rank {s['rank']}" if s["row"] == "caption" else f"rank {s['rank']}"): s["part"]
                   for s in q1["split"]}
        for value, label in printed:
            ledger.check("1 split", where + " part " + label, f"{value:+.4f}", recount.get(label, float("nan")))
        ledger.same("1 split", where + " parts listed", len(printed), len(recount))
        ledger.check("1 split", where + " match", c[6], q1["match_part"])
        ledger.check("1 split", where + " order", c[7], q1["order_part"])
        ledger.same("1 split", where + " word", c[8], q1["word"])
        ledger.same("1 split", where + " T1", c[9] == "holds", q1["T1"])


def pair_table(ledger: Ledger, lines: list[str], pool: str, mine: dict):
    for line in lines:
        c = cells(line)
        pair = c[0]
        for rn, share_col, lead_col in (("round1", 2, 3), ("round2", 4, 5)):
            q2, where = mine["pools"][pool][rn]["q2"], f"{pool} {rn} {pair}"
            if pair == "none":
                check_cell(ledger, "2 pairs", where + " share", c[share_col], [q2["share_point"]])
                lead = mine["pools"][pool][rn]["lead"]
                check_cell(ledger, "2 pairs", where + " lead", c[lead_col], [lead["point"], *lead["interval"]])
                continue
            s = q2["without_pair"][pair]
            if rn == "round1":
                ledger.same("2 pairs", where + " failing routes", int(c[1]), len(s["unit_failing"]))
            w = s["weight_0"]
            check_cell(ledger, "2 pairs", where + " share", c[share_col], [w["share"]["point"], w["share_change"]])
            main, _, rebuilt = c[lead_col].partition("; rebuilt ")
            check_cell(ledger, "2 pairs", where + " lead", main, [w["lead"]["point"], *w["lead"]["interval"], w["lead_change"]])
            if rebuilt:
                b = s["rebuilt"]["lead"]
                check_cell(ledger, "2 pairs", where + " lead rebuilt", rebuilt, [b["point"], *b["interval"]])


def pair_summary(ledger: Ledger, lines: list[str], mine: dict):
    for line in lines:
        c = cells(line)
        pool, rn = c[0], "round" + c[1]
        q2, where = mine["pools"][pool][rn]["q2"], f"{pool} {rn}"
        w0 = q2["weight_0"]
        for col, what in ((2, "share"), (3, "lead")):
            names = re.findall(r"f2d-\d+", c[col])
            ledger.same("2 summary", where + f" {what} drop, lift", names, [w0[f"{what}_largest_drop"], w0[f"{what}_largest_lift"]])
            vals = re.findall(r"\(([+-]\d+\.\d+)\)", c[col])
            for v, p in zip(vals, names):
                ledger.check("2 summary", where + f" {what} change {p}", v, q2["without_pair"][p]["weight_0"][f"{what}_change"])
        ledger.same("2 summary", where + " k*", int(c[4]), w0["min"]["k"])
        hits, of = (int(x) for x in c[5].split(" of "))
        ledger.same("2 summary", where + " subsets", (hits, of), (w0["min"]["hits"], w0["min"]["of"]))
        lo_hi = interval_numbers(c[6])
        lo, hi = w0["min"]["lead_range"]
        check_cell(ledger, "2 summary", where + " lead over them", c[6], [lo, hi] if len(lo_hi) == 2 else [lo])
        if len(lo_hi) == 1:
            ledger.check("2 summary", where + " lead over them (upper)", lo_hi[0], hi)
        ledger.same("2 summary", where + " greedy steps", int(c[7]), len(w0["greedy"]))


def ties_table(ledger: Ledger, lines: list[str], mine: dict):
    for line in lines:
        c = cells(line)
        pool, rn = c[0], "round" + c[1]
        r, where = mine["pools"][pool][rn], f"{pool} {rn}"
        q3 = r["q3"]
        for col, x in ((2, r["share"]), (3, q3["share"]), (5, r["lead"]), (6, q3["lead"])):
            check_cell(ledger, "3 ties", where + f" col {col}", c[col].replace(" above 0", "").replace(" includes 0", ""),
                       [x["point"], *x["interval"]])
            ledger.same("3 ties", where + f" col {col} word", c[col].split("] ")[1], x["word"])
        ledger.check("3 ties", where + " change", c[4], q3["share_change"])
        before, after = c[7].split(" to ")
        ledger.same("3 ties", where + " middle runs", ([int(x) for x in before.split(",")], [int(x) for x in after.split(",")]),
                    (r["q1"]["middle_runs"], q3["middle_runs"]))
        moved = [f"run {m['run']}: {m['before'][1]} to {m['after'][1]}" for m in q3["lead_group_by_run"] if m["rank_changed"]]
        ledger.same("3 ties", where + " lead groups moved", c[8], "; ".join(moved) or "none")


def r_table(ledger: Ledger, lines: list[str], mine: dict):
    for line in lines:
        c = cells(line)
        pool = c[0]
        p, r2 = mine["pools"][pool], mine["pools"][pool]["round2"]
        check_cell(ledger, "4 R1 R2", pool + " lead", c[1], [r2["lead"]["point"], *r2["lead"]["interval"]])
        ledger.check("4 R1 R2", pool + " without unit", c[2], r2["without_unit"][UNIT]["point"])
        others = {u: w["point"] for u, w in r2["without_unit"].items() if u != UNIT}
        nxt = min(others, key=others.get)
        unit, value = c[3].split(", ")
        ledger.same("4 R1 R2", pool + " next unit", "F2D_" + unit, nxt)
        ledger.check("4 R1 R2", pool + " next value", value, others[nxt])
        ledger.same("4 R1 R2", pool + " R1", c[4] == "holds", p["R1"])
        check_cell(ledger, "4 R1 R2", pool + " R2", c[5], [p["R2"]["median"], p["R2"]["min"], p["R2"]["max"]])
        ledger.same("4 R1 R2", pool + " R2 word", c[6] == "holds", p["R2"]["holds"])


def table_blocks(text: str):
    """(heading context, data rows) for every markdown table."""
    lines, blocks, context, i = text.splitlines(), [], "", 0
    while i < len(lines):
        line = lines[i]
        if not line.startswith("|"):
            if line.strip():
                context = line.strip()
            i += 1
            continue
        header, rows = cells(line), []
        i += 2
        while i < len(lines) and lines[i].startswith("|"):
            rows.append(lines[i])
            i += 1
        blocks.append((context, header, rows))
    return blocks


def part2(mine: dict) -> Ledger:
    ledger = Ledger()
    for context, header, rows in table_blocks((D47 / "report.md").read_text()):
        if header[:2] == ["Pool", "Run"]:
            groups_table(ledger, rows, "round1" if "Round 1" in context else "round2", mine)
        elif header[:3] == ["Pool", "Round", "Share"]:
            split_table(ledger, rows, mine)
        elif header[0] == "Pair":
            pair_table(ledger, rows, context.strip("*"), mine)
        elif header[2].startswith("Share: largest"):
            pair_summary(ledger, rows, mine)
        elif header[2] == "Share, locked order":
            ties_table(ledger, rows, mine)
        elif header[1] == "Round 2 lead":
            r_table(ledger, rows, mine)
        else:
            ledger.bad.append(f"unread table: {header}")
    return ledger


# ---------- part 3: prose claims ----------

def runs(mine, pools=POOLS, rounds=ROUNDS):
    return [(p, rn, i, c) for p in pools for rn in rounds for i, c in enumerate(mine["pools"][p][rn]["q1"]["caption_runs"])]


def part3(mine: dict) -> list[str]:
    P = mine["pools"]
    out = []

    def claim(text, value, verdict):
        out.append(f"- {text}\n    recount: {value}\n    {verdict}")

    allruns = runs(mine)
    same = sum(c["best_match"]["rank"] == c["lead_group"]["rank"] for *_, c in allruns)
    ranks = [c["lead_group"]["rank"] for *_, c in allruns]
    jac = [c["lead_group"]["jaccard"] for *_, c in allruns]
    claim("A1: in all 36 caption runs the best-match group is the lead group", f"{same} of {len(allruns)}",
          "holds" if same == 36 == len(allruns) else "DOES NOT HOLD")
    claim("A1: rank 1 in 27 runs, rank 2 in 8, rank 3 in 1", {k: ranks.count(k) for k in sorted(set(ranks))},
          "holds" if (ranks.count(1), ranks.count(2), ranks.count(3)) == (27, 8, 1) else "DOES NOT HOLD")
    claim("A1: lead groups have Jaccard 0.30 to 0.48", f"{min(jac):.4f} to {max(jac):.4f}",
          "holds" if printed_ok("0.30", min(jac)) and printed_ok("0.48", max(jac)) else "DOES NOT HOLD")
    names = sorted({c["lead_group"]["name"] for *_, c in allruns})
    claim("A1 and findings line: the lead group names hitting a static obstacle", names,
          "holds as text: every name has 'static'" if all("static" in n.lower() for n in names) else "check by eye")
    b3 = {p: P[p]["round1"]["q1"]["B3_behaviour"] for p in POOLS}
    claim("A1: B3-behaviour's lead axis at rank 5, Jaccard 0.174, 0.176, 0.155",
          [(b3[p]["lead_group"]["rank"], round(b3[p]["lead_group"]["jaccard"], 4)) for p in POOLS], "see values")
    claim("A1: B3-behaviour's best match at rank 10, 10, 9 (0.183, 0.197, 0.200)",
          [(b3[p]["best_match"]["rank"], round(b3[p]["best_match"]["jaccard"], 4)) for p in POOLS], "see values")
    sizes = [b3[p]["lead_group"]["size"] / c["lead_group"]["size"] for p in POOLS for rn in ROUNDS
             for c in P[p][rn]["q1"]["caption_runs"]]
    claim("A1: the rank-5 axis is 2.6 to 5.7 times the size of a caption run's lead group",
          f"{min(sizes):.3f} to {max(sizes):.3f}", "holds" if printed_ok("2.6", min(sizes)) and printed_ok("5.7", max(sizes)) else "DOES NOT HOLD")
    claim("A1: the rank-5 axis holds 42 of the unit's 44 failing routes on P5",
          f"{b3['P5']['lead_group']['unit_failing']} of {P['P5']['unit_failing']}", "see values")
    words = {(p, rn): P[p][rn]["q1"]["word"] for p in POOLS for rn in ROUNDS}
    t1 = {(p, rn): P[p][rn]["q1"]["T1"] for p in POOLS for rn in ROUNDS}
    claim("A1: match part +0.0269 of P5's +0.0270 share", (round(P["P5"]["round1"]["q1"]["match_part"], 5),
                                                         round(P["P5"]["round1"]["share"]["point"], 5)), "see values")
    claim("A1: 'from a better match' on every pool and round; T1 everywhere", (set(words.values()), set(t1.values())),
          "holds" if set(words.values()) == {"from a better match"} and set(t1.values()) == {True} else "DOES NOT HOLD")
    for reading in ("weight_0", "rebuilt"):
        ch_s = [abs(c[reading]["share_change"]) for p in POOLS for rn in ROUNDS for c in P[p][rn]["q2"]["without_pair"].values()]
        ch_l = [abs(c[reading]["lead_change"]) for p in POOLS for rn in ROUNDS for c in P[p][rn]["q2"]["without_pair"].values()]
        lows = [c[reading]["share"]["interval"][0] for p in POOLS for rn in ROUNDS for c in P[p][rn]["q2"]["without_pair"].values()]
        claim(f"A2 ({reading}): one pair moves the share by at most 0.0097 and the lead by at most 0.0111",
              f"{max(ch_s):.5f}, {max(ch_l):.5f}",
              "holds" if printed_ok("0.0097", max(ch_s)) and printed_ok("0.0111", max(ch_l)) else "DIFFERS")
        claim(f"A2 ({reading}): every single-pair removal keeps the share's interval above 0", f"lowest lower end {min(lows):.4f}",
              "holds" if min(lows) > 0 else "DOES NOT HOLD")
    for reading in ("weight_0", "rebuilt"):
        ks = {(p, rn): P[p][rn]["q2"][reading]["min"]["k"] for p in POOLS for rn in ROUNDS}
        claim(f"A2/A4 ({reading}): k* is 10, 7, 7 in round 1 and 10, 8, 7 in round 2", ks,
              "holds" if [ks[(p, r)] for r in ROUNDS for p in POOLS] == [10, 7, 7, 10, 8, 7] else "DIFFERS")
        mins = {(p, rn): (P[p][rn]["q2"][reading]["min"]["hits"], P[p][rn]["q2"][reading]["min"]["of"],
                          [round(x, 4) for x in P[p][rn]["q2"][reading]["min"]["lead_range"]]) for p in POOLS for rn in ROUNDS}
        claim(f"summary table ({reading}): subsets at k* reaching 0, and the lead over them", mins, "compare with weight 0 row")
        names = {(p, rn): [P[p][rn]["q2"][reading][f"{w}_largest_{d}"] for w in ("share", "lead") for d in ("drop", "lift")]
                 for p in POOLS for rn in ROUNDS}
        claim(f"A2 and summary table ({reading}): share drop, share lift, lead drop, lead lift", names, "compare readings")
        greedy = {(p, rn): len(P[p][rn]["q2"][reading]["greedy"]) for p in POOLS for rn in ROUNDS}
        claim(f"greedy steps ({reading})", greedy, "compare readings")
    words_changed = []
    for p in POOLS:
        for rn in ROUNDS:
            base = P[p][rn]["lead"]["word"], P[p][rn]["share"]["word"]
            for pair, c in P[p][rn]["q2"]["without_pair"].items():
                for reading in ("weight_0", "rebuilt"):
                    w = c[reading]["lead"]["word"], c[reading]["share"]["word"]
                    if w != base:
                        words_changed.append((p, rn, pair, reading, w, round(c[reading]["lead"]["interval"][0], 4)))
    claim("A2 and 'Interval words': lead word changes only on P2 round 2 (f2d-21, 23, 27; f2d-28 only at weight 0 vs rebuilt)",
          words_changed, "see list")
    q3 = {(p, rn): (round(P[p][rn]["q3"]["share_change"], 5), P[p][rn]["q3"]["share"]["word"], P[p][rn]["lead"]["word"],
                    P[p][rn]["q3"]["lead"]["word"]) for p in POOLS for rn in ROUNDS}
    claim("A3/A4: reverse ties share change and words (share word, lead word locked, lead word reversed)", q3, "see values")
    claim("A3: on P5 the lead falls 0.0052 under reverse ties",
          round(P["P5"]["round1"]["lead"]["point"] - P["P5"]["round1"]["q3"]["lead"]["point"], 5), "see value")
    r1 = {p: round(P[p]["round2"]["without_unit"][UNIT]["point"], 4) for p in POOLS}
    claim("A4: without CustomObstacles round 2's lead is -0.001, +0.009, +0.000", r1, "see values")
    claim("A4: R2 medians 0.62, 0.72, 0.74; lowest above 0.42", {p: (round(P[p]["R2"]["median"], 4), round(P[p]["R2"]["min"], 4))
                                                                 for p in POOLS}, "see values")
    r2runs = runs(mine, rounds=("round2",))
    claim("A4: round 2's lead groups at rank 1 in 16 of 18 runs", sum(c["lead_group"]["rank"] == 1 for *_, c in r2runs), "see value")
    claim("S1: 44 failing slice routes on P5 from 10 pairs, 27 on P3, 17 on P2",
          {p: (P[p]["unit_failing"], len(P[p]["round1"]["q2"]["pairs"])) for p in POOLS}, "see values")
    early = [(p, rn, i, g["name"], round(g["jaccard"], 4), round(g["credit"], 4)) for p, rn, i, c in allruns
             for g in c["groups"] if g["rank"] < c["lead_group"]["rank"]]
    claim("S1: nine caption runs give credit to an earlier group, a collision with another vehicle, Jaccard 0.021 to 0.054, "
          "credit 0.002 to 0.011", early, f"{len({e[:3] for e in early})} runs")
    from_rank1 = [P[p]["round1"]["q1"]["B3_behaviour"]["groups"][0]["jaccard"] for p in POOLS]
    claim("S1: B3-behaviour holds 0.128 to 0.147 from rank 1", [round(x, 4) for x in from_rank1], "see values")
    full = {(p, rn): round(P[p][rn]["q2"]["weight_0"]["subset_lead"][",".join(P[p][rn]["q2"]["pairs"])], 4)
            for p in ("P5",) for rn in ROUNDS}
    claim("S2: removing every pair on P5 gives a lead of +0.001 (round 1) and -0.002 (round 2)", full, "see values")
    g = P["P5"]["round1"]["q2"]["weight_0"]["greedy"]
    claim("S2: P5 round 1 greedy share goes from 0.0017 up to 0.0021 at step 9", [round(s["share"], 5) for s in g], "see values")
    pair_routes = {p: {q: P[p]["round1"]["q2"]["without_pair"][q]["unit_failing"] for q in ("f2d-21", "f2d-25", "f2d-22", "f2d-23")}
                   for p in POOLS}
    claim("S2: the failing routes of f2d-21, f2d-25 (P5, P2) and f2d-22, f2d-23 (P3)", pair_routes, "see values")
    claim("Q3 text: on P3 and P2 in round 1 neither middle run's lead group moves",
          {p: [m for m in P[p]["round1"]["q3"]["lead_group_by_run"] if m["rank_changed"]] for p in ("P3", "P2")}, "see values")
    out.append(part3_monte_carlo(mine))
    return out


def part3_monte_carlo(mine: dict) -> str:
    """Every printed interval end within 0.008 of 0, by where it sits."""
    P, near = mine["pools"], []

    def add(label, iv):
        for side, v in zip(("lower", "upper"), iv):
            if abs(v) <= 0.008:
                near.append(f"{label} {side} {v:+.4f}")

    for p in POOLS:
        for rn in ROUNDS:
            r = P[p][rn]
            add(f"{p} {rn} lead", r["lead"]["interval"])
            add(f"{p} {rn} share", r["share"]["interval"])
            add(f"{p} {rn} reverse-tie lead", r["q3"]["lead"]["interval"])
            add(f"{p} {rn} reverse-tie share", r["q3"]["share"]["interval"])
            for pair, c in r["q2"]["without_pair"].items():
                add(f"{p} {rn} without {pair} lead", c["weight_0"]["lead"]["interval"])
                add(f"{p} {rn} without {pair} share (not printed)", c["weight_0"]["share"]["interval"])
                if c["G3_lead_difference"] > 0:
                    add(f"{p} {rn} without {pair} rebuilt lead", c["rebuilt"]["lead"]["interval"])
    return "- Monte Carlo: every interval end within 0.008 of 0\n    " + "\n    ".join(near)


# ---------- part 4: the rebuilt reading ----------

def part4(mine: dict) -> list[str]:
    P, out = mine["pools"], []
    for p in POOLS:
        for rn in ROUNDS:
            q2 = P[p][rn]["q2"]
            d = q2["subsets_where_readings_differ"]
            with28 = sum("f2d-28" in s for s in d)
            out.append(f"{p} {rn}: subsets whose points differ between readings: {len(d)} of {len(q2['weight_0']['subset_share'])}"
                       f" ({with28} contain f2d-28)")
            for pair, c in q2["without_pair"].items():
                if c["G3_share_difference"] or c["G3_lead_difference"]:
                    w, b = c["weight_0"], c["rebuilt"]
                    out.append(f"  {pair}: share {w['share']['point']:+.4f} {w['share']['interval']} vs rebuilt "
                               f"{b['share']['point']:+.4f} {b['share']['interval']}; lead {w['lead']['point']:+.4f} "
                               f"{w['lead']['interval']} {w['lead']['word']} vs rebuilt {b['lead']['point']:+.4f} "
                               f"{b['lead']['interval']} {b['lead']['word']}; B3 groups {c['B3_groups']}; caption runs "
                               f"changed {c['caption_groups_change']}; scratch vs re-derived {c['scratch_vs_rederived_groups']:.2g}")
            for pair, c in q2["without_pair"].items():
                if c["scratch_vs_rederived_groups"] > 1e-12 or c["subset_point_vs_draw_point"] > 1e-12:
                    out.append(f"  CHECK {pair}: scratch vs re-derived {c['scratch_vs_rederived_groups']}, subset vs draw "
                               f"{c['subset_point_vs_draw_point']}")
    return out


def main() -> None:
    theirs = json.loads((D47 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    print("# r41 compare: D47 against the independent recount\n\n## Part 1: results.json at full precision")
    print("\n".join(part1(theirs, mine)))
    print("\n## Part 2: report.md tables, each number against the recount rounded as printed")
    ledger = part2(mine)
    print(f"cells checked: {ledger.rows}; not matching as printed: {len(ledger.bad)}")
    for section, gap in ledger.worst.items():
        print(f"  {section}: {ledger.count[section]} cells, largest printed-minus-recount {gap:.5f}")
    print("\n".join(f"  {b}" for b in ledger.bad))
    print("\n## Part 3: prose claims")
    print("\n".join(part3(mine)))
    print("\n## Part 4: weight 0 against the rebuilt pool")
    print("\n".join(part4(mine)))
    print("\n## Pool facts")
    for p in POOLS:
        x = mine["pools"][p]
        print(f"{p}: routes {x['routes']} (locked {x['locked_routes']}), failing {x['failing']}, pairs {x['pairs_in_pool']}, "
              f"own units rule equals locked: {x['own_units_rule'] == x['units']}, B3 nested: {x['B3_nested']}, B3 sizes in pool "
              f"{x['B3_sizes_in_pool']}, stored caption order locked: {x['round1_stored_order_locked']}, {x['round2_stored_order_locked']}; "
              f"caption routes outside pool: {x['round1_caption_routes_outside_pool']}, {x['round2_caption_routes_outside_pool']}; "
              f"largest share change if run-mean ties broke the other way: "
              f"{max(x[r]['share_alternative_tie_break'] for r in ROUNDS):.2g}; smallest gap between middle run means: "
              f"{min(x[r]['q1']['middle_boundary_gap'] for r in ROUNDS):.4f}")


if __name__ == "__main__":
    main()
