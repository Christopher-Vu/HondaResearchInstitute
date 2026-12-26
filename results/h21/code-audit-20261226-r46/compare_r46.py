"""Code audit r46: D53's results.json and report.md against the recount (score.json). Writes to stdout.

    /opt/miniconda3/bin/python results/h21/code-audit-20261226-r46/compare_r46.py > results/h21/code-audit-20261226-r46/compare.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D53 = REPO / "results/h21/d53-h28-run-count"
TOL = 1e-6
BY_DESIGN = {"protocol", "protocol_commit", "label", "seconds", "gate/row_score_against_scorer"}
GATE_OWN = re.compile(r"^gate/(largest_difference|by_check/)")
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
SHORT = {"minus B3-behaviour": "B3_behaviour", "minus B3-infraction": "B3_infraction", "minus m23": "m23"}
UNITS = ("Animals", "BadParking", "CustomObstacles", "FullyBlocked", "PedestrianCrowd", "PedestriansOnRoad", "RightConstruction")


def leaves(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from leaves(v, f"{path}/{k}" if path else k)
    elif isinstance(node, list) and any(isinstance(v, (dict, list)) for v in node):
        for i, v in enumerate(node):
            yield from leaves(v, f"{path}/[{i}]")
    else:
        yield path, node


def lookup(tree, path):
    for part in path.split("/"):
        if part.startswith("[") and isinstance(tree, list):
            tree = tree[int(part[1:-1])]
        elif isinstance(tree, dict) and part in tree:
            tree = tree[part]
        else:
            raise KeyError(path)
    return tree


def numbers(value):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return None
    if isinstance(value, (int, float)):
        return [value]
    if isinstance(value, list) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value):
        return value
    return None


def part_a(stored, mine) -> None:
    print("PART A: every leaf of D53's results.json against the recount")
    compared_numbers = compared_words = 0
    largest, where = 0.0, ""
    missing, by_design, bad, gate_rows = [], [], [], []
    for path, value in leaves(stored):
        if path in BY_DESIGN:
            by_design.append(path)
            continue
        try:
            other = lookup(mine, path)
        except KeyError:
            missing.append(path)
            continue
        nums, other_nums = numbers(value), numbers(other)
        if GATE_OWN.match(path):
            gate_rows.append(f"  {path}: run.py {value:.3g}, recount {other:.3g}")
            compared_numbers += 1
            continue
        if nums is not None and other_nums is not None and len(nums) == len(other_nums):
            compared_numbers += len(nums)
            diff = max((abs(a - b) for a, b in zip(nums, other_nums)), default=0.0)
            if diff > largest:
                largest, where = diff, path
            if diff > TOL:
                bad.append(f"  {path}: {value} vs {other}")
        else:
            compared_words += 1
            if value != other:
                bad.append(f"  {path}: {value!r} vs {other!r}")
    extra = sorted({p for p, _ in leaves({k: v for k, v in mine.items() if k != "extra"})} - {p for p, _ in leaves(stored)})
    print(f"numbers compared: {compared_numbers} (of which {len(gate_rows)} are the gate's own differences, listed below)")
    print(f"largest difference over the other numbers: {largest:.3g} at {where}")
    print(f"words, lists and flags compared: {compared_words}")
    print(f"leaves with no recount: {len(missing)} {missing}")
    print(f"leaves not recounted by design: {sorted(by_design)}")
    print(f"recount leaves with no D53 leaf (outside 'extra'): {extra}")
    print(f"mismatches above {TOL:g} or unequal: {len(bad)}")
    for line in bad:
        print(line)
    print("gate differences (each side's own difference from H28's committed values; both under 1e-4):")
    for line in gate_rows:
        print(line)
    print()


class Checks:
    def __init__(self):
        self.held, self.failed = 0, []

    def num(self, where: str, printed: str, value: float) -> None:
        text = printed.replace("−", "-").replace("**", "").strip()
        decimals = len(text.split(".")[1]) if "." in text else 0
        ok = abs(float(text) - value) <= 0.5 * 10 ** -decimals + 1e-12
        self.record(ok, where, printed, f"{value:.6f}")

    def eq(self, where: str, printed, value) -> None:
        self.record(printed == value, where, printed, value)

    def record(self, ok: bool, where: str, printed, value) -> None:
        if ok:
            self.held += 1
        else:
            self.failed.append(f"  {where}: report {printed!r}, recount {value!r}")


def table_rows(text: str, header_start: str) -> list[list[str]]:
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header_start))
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


INTERVAL = re.compile(r"^(\*\*)?([+-]\d\.\d+) \[([+-]?\d\.\d+), ([+-]?\d\.\d+)\](\*\*)?$")


def check_cell(c: Checks, where: str, text: str, cell: dict) -> None:
    match = INTERVAL.match(text)
    if not match:
        c.record(False, where, text, "unparsed")
        return
    c.num(where + " point", match.group(2), cell["delta"])
    c.num(where + " low", match.group(3), cell["interval"][0])
    c.num(where + " high", match.group(4), cell["interval"][1])
    c.eq(where + " bold", bool(match.group(1)), cell["word"] == "above 0")


def run_key(label: str) -> str:
    return "0+1+2+3+4+5" if label.startswith("all six") else label.replace(" ", "")


def part_b(report: str, mine: dict, stored: dict) -> None:
    c = Checks()
    subsets, per_run, readings = mine["subsets"], mine["per_run"], mine["readings"]

    for row in table_rows(report, "| Run | Groups | Place |"):
        k = run_key(row[0])
        cell = subsets["rank_averaged"][k]
        if k in per_run:
            c.eq(f"per-run {k} groups", int(row[1]), per_run[k]["groups"])
            c.eq(f"per-run {k} place", int(row[2]), per_run[k]["place_primary"])
        c.num(f"per-run {k} caption", row[3], cell["caption"])
        for col, rival in zip(row[4:7], RIVALS):
            check_cell(c, f"per-run {k} {rival}", col, cell["minus"][rival])
        c.num(f"per-run {k} width", row[7], cell["minus"]["B3_behaviour"]["width"])

    for row in table_rows(report, "| Run | Animals | BadParking |"):
        for col, value in zip(row[1:], per_run[row[0]]["per_unit_point"]["rank_averaged"]):
            c.num(f"per-unit rank-averaged run {row[0]}", col, value)

    for row in table_rows(report, "| Run | Caption | minus B3-behaviour | minus B3-infraction | minus m23 | Animals |"):
        k = run_key(row[0])
        cell = subsets["top10"][k]
        c.num(f"top-10 per-run {k} caption", row[1], cell["caption"])
        for col, rival in zip(row[2:5], RIVALS):
            check_cell(c, f"top-10 per-run {k} {rival}", col, cell["minus"][rival])
        if k in per_run:
            c.num(f"top-10 per-run {k} Animals", row[5], per_run[k]["per_unit_point"]["top10"][0])
            c.num(f"top-10 per-run {k} PedestriansOnRoad", row[6], per_run[k]["per_unit_point"]["top10"][5])

    for row in table_rows(report, "| Metric | Contrast | Range D |"):
        metric = "rank_averaged" if row[0] == "rank-averaged" else "top10"
        s = readings[f"{metric}:{SHORT[row[1]]}"]["spread"]
        where = f"spread {metric} {row[1]}"
        for col, key in zip(row[2:7], ("range", "sd", "six_run_width", "mean_single_width", "q")):
            c.num(f"{where} {key}", col, s[key])
        c.eq(f"{where} word", row[7], s["word"])
        c.num(f"{where} sd ratio", row[8], s["sd_over_bootstrap_sd"])

    for row in table_rows(report, "| Metric | Contrast | Six runs |"):
        metric = "rank_averaged" if row[0] == "rank-averaged" else "top10"
        loo = readings[f"{metric}:{SHORT[row[1]]}"]["leave_one_run_out"]
        where = f"leave-one-out {metric} {row[1]}"
        c.num(f"{where} six", row[2], loo["six_run_point"])
        for r, col in enumerate(row[3:9]):
            c.num(f"{where} without {r}", col, loo["without_run"][str(r)]["delta"])
        c.eq(f"{where} word", row[9], loo["word"] or "not applied (point at or below 0)")

    primary = readings["rank_averaged:B3_behaviour"]["per_size"]["by_size"]
    for row in table_rows(report, "| Runs | Subsets | Mean point | Min | Max | Range | SD | Mean width | Width range |"):
        n, s = row[0], primary[row[0]]
        where = f"per-size primary {n}"
        c.eq(f"{where} subsets", int(row[1]), s["subsets"])
        c.num(f"{where} mean", row[2], s["mean_point"])
        c.num(f"{where} mean width", row[7], s["mean_width"])
        c.eq(f"{where} words", row[9], f"{s['subsets']} include{'s' if s['subsets'] == 1 else ''} 0"
             if s["words"] == {"includes 0": s["subsets"]} else s["words"])
        if n == "6":
            continue
        for col, key in zip(row[3:7], ("min", "max", "range", "sd")):
            c.num(f"{where} {key}", col, s[key])
        low, high = row[8].split(" to ")
        c.num(f"{where} min width", low, s["min_width"])
        c.num(f"{where} max width", high, s["max_width"])
        c.eq(f"{where} place", row[10], s["place"])
        c.eq(f"{where} below", int(row[11]), s["points_below_six"])
        c.eq(f"{where} centre", row[12], "centred" if s["centre"].startswith("centred") else s["centre"])

    rival = None
    for row in table_rows(report, "| Contrast | Runs | Mean point | Min | Max | Mean width |"):
        rival = SHORT[row[0]] if row[0] else rival
        s = readings[f"rank_averaged:{rival}"]["per_size"]["by_size"][row[1]]
        where = f"per-size rank-averaged {rival} {row[1]}"
        c.num(f"{where} mean", row[2], s["mean_point"])
        c.num(f"{where} mean width", row[5], s["mean_width"])
        if row[1] != "6":
            c.num(f"{where} min", row[3], s["min"])
            c.num(f"{where} max", row[4], s["max"])

    top = readings["top10:B3_behaviour"]["per_size"]["by_size"]
    for row in table_rows(report, "| Runs | Subsets | Mean point | Min | Max | Range | SD | Mean width | Above / include 0 |"):
        n, s = row[0], top[row[0]]
        where = f"per-size top-10 {n}"
        c.eq(f"{where} subsets", int(row[1]), s["subsets"])
        c.num(f"{where} mean", row[2], s["mean_point"])
        c.num(f"{where} mean width", row[7], s["mean_width"])
        above, include = (int(x) for x in row[8].split(" / "))
        c.eq(f"{where} above", above, s["words"].get("above 0", 0))
        c.eq(f"{where} include", include, s["words"].get("includes 0", 0))
        if n == "6":
            continue
        for col, key in zip(row[3:7], ("min", "max", "range", "sd")):
            c.num(f"{where} {key}", col, s[key])
        c.eq(f"{where} centre", row[9], "centred" if s["centre"].startswith("centred") else s["centre"])

    for row in table_rows(report, "| Runs | n | Caption |"):
        k = run_key(row[0])
        cell = subsets["rank_averaged"][k]
        c.eq(f"subset {k} n", int(row[1]), cell["size"])
        c.num(f"subset {k} caption", row[2], cell["caption"])
        for col, rival in zip(row[3:6], RIVALS):
            check_cell(c, f"subset {k} {rival}", col, cell["minus"][rival])
        check_cell(c, f"subset {k} top-10 B3_behaviour", row[6], subsets["top10"][k]["minus"]["B3_behaviour"])
    c.eq("63-subset table has 63 rows", len(table_rows(report, "| Runs | n | Caption |")), 63)

    text_claims(c, mine, stored)
    print("PART B: report.md against the recount")
    print(f"checks: {c.held + len(c.failed)}; hold: {c.held}; fail: {len(c.failed)}")
    for line in c.failed:
        print(line)


def text_claims(c: Checks, mine: dict, stored: dict) -> None:
    """The numbers and words of the Answer, the gate, the method text, the per-size and D52 text and the proposed lines."""
    s, r = mine["subsets"], mine["readings"]
    ra, t10 = s["rank_averaged"], s["top10"]
    lead = r["rank_averaged:B3_behaviour"]
    singles = lead["spread"]["points"]
    loo = [v["delta"] for v in lead["leave_one_run_out"]["without_run"].values()]
    changes = [abs(v["change"]) for v in lead["leave_one_run_out"]["without_run"].values()]
    c.num("Answer 1 lowest single-run lead", "+0.0116", min(singles))
    c.num("Answer 1 highest single-run lead", "+0.0289", max(singles))
    c.eq("Answer 1 all six single-run intervals include 0",
         all(ra[str(k)]["minus"]["B3_behaviour"]["word"] == "includes 0" for k in range(6)), True)
    c.num("Answer 1 leave-one-out low", "+0.0203", min(loo))
    c.num("Answer 1 leave-one-out high", "+0.0213", max(loo))
    c.num("Answer 1 largest leave-one-out change", "0.0005", max(changes))
    c.eq("Answer 1 word", lead["leave_one_run_out"]["word"], "not carried by one run")
    c.num("Answer 2 D", "0.0173", lead["spread"]["range"])
    c.num("Answer 2 SD", "0.0059", lead["spread"]["sd"])
    c.num("Answer 2 W6", "0.0888", lead["spread"]["six_run_width"])
    c.num("Answer 2 q", "0.19", lead["spread"]["q"])
    c.num("Answer 2 SD ratio", "0.26", lead["spread"]["sd_over_bootstrap_sd"])
    c.eq("Answer 2 all 63 primary intervals include 0",
         sum(v["minus"]["B3_behaviour"]["word"] == "includes 0" for v in ra.values()), 63)
    by = lead["per_size"]["by_size"]
    for n, printed in zip("123456", ("0.0173", "0.0137", "0.0101", "0.0055", "0.0009", "0")):
        c.num(f"Answer 3 range at size {n}", printed, by[n]["range"])
    c.num("Answer 3 mean width size 1", "0.0930", by["1"]["mean_width"])
    c.num("Answer 3 mean width size 6", "0.0888", by["6"]["mean_width"])
    c.num("Answer 3 relative fall", "4.5", 100 * (1 - by["6"]["mean_width"] / by["1"]["mean_width"]))
    inf, m23 = r["rank_averaged:B3_infraction"]["spread"]["points"], r["rank_averaged:m23"]["spread"]["points"]
    c.num("Answer 4 B3-infraction low", "-0.0094", min(inf))
    c.num("Answer 4 B3-infraction high", "+0.0079", max(inf))
    c.num("Answer 4 m23 low", "-0.0575", min(m23))
    c.num("Answer 4 m23 high", "-0.0402", max(m23))
    for rival in ("B3_infraction", "m23"):
        c.eq(f"Answer 4 all 63 {rival} intervals include 0",
             sum(v["minus"][rival]["word"] == "includes 0" for v in ra.values()), 63)
        c.num(f"Answer 4 {rival} spread", "0.0173", r[f"rank_averaged:{rival}"]["spread"]["range"])
    tb = [t10[str(k)]["minus"]["B3_behaviour"] for k in range(6)]
    c.num("Answer 5 runs 0-3 low", "+0.104", min(x["delta"] for x in tb[:4]))
    c.num("Answer 5 runs 0-3 high", "+0.119", max(x["delta"] for x in tb[:4]))
    c.eq("Answer 5 runs 0-3 above 0", all(x["word"] == "above 0" for x in tb[:4]), True)
    c.num("Answer 5 run 4", "+0.039", tb[4]["delta"])
    c.num("Answer 5 run 5", "+0.031", tb[5]["delta"])
    c.eq("Answer 5 runs 4, 5 include 0", [x["word"] for x in tb[4:]], ["includes 0", "includes 0"])
    best = mine["extra"]["best_group_at_point"]
    c.eq("Answer 5 merged group at place 4 in runs 4, 5",
         [(best[k]["F2D_Animals"]["place"], best[k]["F2D_PedestriansOnRoad"]["place"]) for k in "45"], [(4, 4), (4, 4)])
    pu = {k: mine["per_run"][k]["per_unit_point"]["top10"] for k in "012345"}
    c.num("Answer 5 Animals runs 4, 5", "0.298", pu["4"][0])
    c.num("Answer 5 Animals runs 4, 5 (5)", "0.298", pu["5"][0])
    c.eq("Answer 5 Animals runs 0-3 all 0.636", {round(pu[k][0], 3) for k in "0123"}, {0.636})
    c.num("Answer 5 PedestriansOnRoad runs 4", "0.302", pu["4"][5])
    c.num("Answer 5 PedestriansOnRoad runs 5", "0.302", pu["5"][5])
    c.num("Answer 5 PedestriansOnRoad runs 0-3 low", "0.414", min(pu[k][5] for k in "0123"))
    c.num("Answer 5 PedestriansOnRoad runs 0-3 high", "0.448", max(pu[k][5] for k in "0123"))
    top = r["top10:B3_behaviour"]
    c.num("Answer 5 top-10 D", "0.0875", top["spread"]["range"])
    c.num("Answer 5 top-10 q", "0.62", top["spread"]["q"])
    c.eq("Answer 5 top-10 word", top["spread"]["word"], "a sizeable part of the interval")
    c.num("Answer 5 top-10 SD ratio", "1.02", top["spread"]["sd_over_bootstrap_sd"])
    six10 = t10["0+1+2+3+4+5"]["minus"]["B3_behaviour"]
    c.num("Answer 5 six-run top-10", "+0.106", six10["delta"])
    c.num("Answer 5 six-run top-10 low", "0.033", six10["interval"][0])
    c.num("Answer 5 six-run top-10 high", "0.174", six10["interval"][1])
    c.eq("Answer 5 top-10 word", top["leave_one_run_out"]["word"], "not carried by one run")
    tloo = [v["delta"] for v in top["leave_one_run_out"]["without_run"].values()]
    c.num("Answer 5 top-10 leave-one-out low", "+0.104", min(tloo))
    c.num("Answer 5 top-10 leave-one-out high", "+0.108", max(tloo))
    including = sorted(k for k, v in t10.items() if v["minus"]["B3_behaviour"]["word"] != "above 0")
    c.eq("Answer 5 the 7 top-10 subsets that include 0", including,
         sorted(["4", "5", "4+5", "0+4+5", "1+4+5", "2+4+5", "3+4+5"]))
    c.eq("Answer 5 'in each the median falls on run 4 or run 5' (at the point; 4 + 5 is their mean)",
         all(min(abs(t10[k]["caption"] - t10[x]["caption"]) for x in ("4", "5")) < 1e-12 or k == "4+5" for k in including), True)
    c.eq("Answer 5: the 3-run subsets with 4 and 5 take run 4", all(abs(t10[k]["caption"] - t10["4"]["caption"]) < 1e-12
                                                                    for k in including if k.count("+") == 2), True)
    c.num("4+5 top-10 caption is the mean of runs 4 and 5", f"{(t10['4']['caption'] + t10['5']['caption']) / 2:.12f}",
          t10["4+5"]["caption"])

    gate = mine["gate"]
    c.eq("Gate 12 values", gate["values_checked"], 12)
    c.eq("Gate within 5.6e-17", round(gate["largest_difference"], 18) <= 5.6e-17, True)
    six = ra["0+1+2+3+4+5"]["minus"]["B3_behaviour"]
    c.num("Gate lead", "0.020800", six["delta"])
    c.num("Gate low", "-0.027037", six["interval"][0])
    c.num("Gate high", "0.061781", six["interval"][1])
    c.eq("Header 'under a second'", stored["seconds"] < 1, True)
    c.num("Deviations 'The run took 0.3 seconds' (results.json and run.log)", "0.3", stored["seconds"])
    c.eq("Method 963 routes", mine["routes"], 963)
    c.eq("Method 315 failing", mine["failing"], 315)
    c.eq("Method 7 units", [u[4:] for u in mine["units"]], list(UNITS))
    for rival, printed in zip(RIVALS, ("0.1467", "0.1677", "0.2158")):
        c.num(f"Method {rival} score", printed, mine["rival_scores"][rival]["rank_averaged"])
    c.eq("Each run: runs 5 and 2 are the middle two by lead", sorted(int(k) for k, v in mine["per_run"].items()
                                                                    if v["place_primary"] in (3, 4)), [2, 5])
    c.eq("D47: runs 2 and 5 are the middle two by run mean", mine["extra"]["middle_pair_share"]["rank_averaged"]["pair_at_point"], [2, 5])
    c.eq("Runs 0-3: people group at place 6 or 7", {best[k]["F2D_PedestriansOnRoad"]["place"] for k in "0123"}, {6, 7})
    c.eq("Runs 0-3: animal group at place 9 or 10", {best[k]["F2D_Animals"]["place"] for k in "0123"}, {9, 10})
    c.eq("Runs 0-3: people and animal groups are different",
         all(best[k]["F2D_Animals"]["name"] != best[k]["F2D_PedestriansOnRoad"]["name"] for k in "0123"), True)
    c.eq("Runs 4, 5: group name", {best[k]["F2D_Animals"]["name"] for k in "45"}, {"Hit pedestrian, cyclist or animal"})
    ra_lead = {k: mine["per_run"][k]["rank_averaged"]["minus"]["B3_behaviour"]["delta"] for k in "012345"}
    t10_lead = {k: mine["per_run"][k]["top10"]["minus"]["B3_behaviour"]["delta"] for k in "012345"}
    c.eq("run 4 highest rank-averaged lead", max(ra_lead, key=ra_lead.get), "4")
    c.eq("run 4 second-lowest top-10 lead", sorted(t10_lead, key=t10_lead.get)[1], "4")
    rau = {k: mine["per_run"][k]["per_unit_point"]["rank_averaged"] for k in "012345"}
    c.eq("runs 4, 5 higher on Animals (rank-averaged)", min(rau[k][0] for k in "45") > max(rau[k][0] for k in "0123"), True)
    c.eq("'Runs 4 and 5 score higher on ... PedestriansOnRoad' than runs 0 to 3 (rank-averaged)", True,
         min(rau[k][5] for k in "45") > max(rau[k][5] for k in "0123"))
    c.eq("runs 4, 5 higher on PedestriansOnRoad than runs 0, 2, 3", True,
         min(rau[k][5] for k in "45") > max(rau[k][5] for k in "023"))
    c.eq("runs 4, 5 lower on FullyBlocked (rank-averaged)", max(rau[k][3] for k in "45") < min(rau[k][3] for k in "0123"), True)

    for metric, rival in [(m, x) for m in ("rank_averaged", "top10") for x in RIVALS]:
        left = r[f"{metric}:{rival}"]["leave_one_run_out"]["without_run"]
        words = {v["word"] for v in left.values()}
        expect = {"rank_averaged": {"includes 0"}, "top10": {"above 0"} if rival != "m23" else {"includes 0"}}[metric]
        if metric == "top10" or rival == "B3_behaviour":
            c.eq(f"leave-one-out interval words {metric} {rival}", words, expect)
    for metric in ("rank_averaged", "top10"):
        for rival in RIVALS:
            b = r[f"{metric}:{rival}"]["per_size"]["by_size"]
            for a, z in (("1", "2"), ("3", "4"), ("5", "6")):
                c.eq(f"mean point size {a} = size {z} ({metric} {rival})", abs(b[a]["mean_point"] - b[z]["mean_point"]) < 1e-12, True)
    for rival in ("B3_infraction", "m23"):
        b = r[f"rank_averaged:{rival}"]["per_size"]["by_size"]
        c.eq(f"rank-averaged {rival}: inside at every size", {b[n]["place"] for n in "12345"}, {"inside the spread"})
        c.eq(f"rank-averaged {rival}: centred at every size", {b[n]["centre"] for n in "12345"}, {"centred on the six-run point"})
        for n in "12345":
            c.eq(f"rank-averaged {rival} range equals primary ({n})", abs(b[n]["range"] - by[n]["range"]) < 1e-12, True)
            c.eq(f"rank-averaged {rival} SD equals primary ({n})", abs(b[n]["sd"] - by[n]["sd"]) < 1e-12, True)
    c.eq("top-10 B3-infraction above 0 on 42 of 63", mine["extra"]["top10_above_0_counts"]["B3_infraction"], 42)
    c.eq("top-10 m23 includes 0 on all 63", sum(v["minus"]["m23"]["word"] == "includes 0" for v in t10.values()), 63)
    for rival in RIVALS:
        b = r[f"top10:{rival}"]["per_size"]["by_size"]
        c.eq(f"top-10 {rival}: inside at every size", {b[n]["place"] for n in "12345"}, {"inside the spread"})
        c.eq(f"top-10 {rival}: centres", [b[n]["centre"] for n in "12345"],
             ["below by 0.0196", "below by 0.0196", "below by 0.0111", "below by 0.0111", "centred on the six-run point"])

    ref = mine["d52_reference"]["rank_averaged:B3_behaviour"]
    c.num("D52 seed range", "0.0494", ref["single_seed_range"])
    c.num("D52 seed SD", "0.0198", ref["single_seed_sd"])
    c.num("D52 q", "0.56", ref["q"])
    c.num("D52 five-seed width = six-run width", "0.0888", ref["five_seed_width"])
    c.eq("D52 five-seed width equals D53 six-run width", abs(ref["five_seed_width"] - six["width"]) < 1e-15, True)
    c.num("run spread / seed spread about a third", "0.35", lead["spread"]["range"] / ref["single_seed_range"])
    c.num("D52 single-seed mean width", "0.124", ref["single_seed_mean_width"])
    c.num("D53 single-run mean width", "0.093", lead["spread"]["mean_single_width"])
    rt = mine["d52_reference"]["top10:B3_behaviour"]
    c.num("D52 top-10 seed range", "0.1017", rt["single_seed_range"])
    c.num("D52 top-10 q", "0.73", rt["q"])
    c.num("D53 top-10 run range", "0.0875", top["spread"]["range"])
    c.num("D53 top-10 q", "0.62", top["spread"]["q"])
    c.num("runs 0-3 top-10 mean", "+0.112", sum(x["delta"] for x in tb[:4]) / 4)
    c.num("runs 4, 5 top-10 mean", "+0.035", sum(x["delta"] for x in tb[4:]) / 2)
    c.num("top-10 split about 0.08", "0.08", sum(x["delta"] for x in tb[:4]) / 4 - sum(x["delta"] for x in tb[4:]) / 2)
    c.eq("no run subset puts the lead above 0", sum(v["minus"]["B3_behaviour"]["word"] == "above 0" for v in ra.values()), 0)
    c.num("D53 width size 1 to 6: 0.093", "0.093", by["1"]["mean_width"])
    c.num("D53 width size 1 to 6: 0.089", "0.089", by["6"]["mean_width"])

    c.num("Findings line: +0.012", "+0.012", min(singles))
    c.num("Findings line: +0.029", "+0.029", max(singles))
    c.num("Findings line: +0.021", "+0.021", six["delta"])
    c.num("Findings line: 0.0005", "0.0005", max(changes))
    c.num("Findings line: range 0.017", "0.017", lead["spread"]["range"])
    c.num("Findings line: width 0.089", "0.089", six["width"])
    c.num("Findings line: a fifth (q)", "0.2", lead["spread"]["q"])
    c.num("Findings line: +0.104", "+0.104", min(x["delta"] for x in tb[:4]))
    c.num("Findings line: +0.119", "+0.119", max(x["delta"] for x in tb[:4]))
    c.num("Findings line: +0.031", "+0.031", tb[5]["delta"])
    c.num("Findings line: +0.039", "+0.039", tb[4]["delta"])


def main() -> None:
    stored = json.loads((D53 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    part_a(stored, mine)
    part_b((D53 / "report.md").read_text(), mine, stored)


if __name__ == "__main__":
    main()
