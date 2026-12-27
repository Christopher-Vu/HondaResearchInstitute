"""Code audit r51: every number in D57's report.md against D57's results.json, the committed read files and this audit's
recount. Tables are rebuilt cell by cell from results.json; prose numbers are listed by line with the field that should
give them. Prints each check; a mismatch is printed as MISMATCH.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261226-r51/report_check.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D57 = REPO / "results/h21/d57-h27-size-null"
LINES = (D57 / "report.md").read_text().splitlines()
r = json.loads((D57 / "results.json").read_text())
read = json.loads((REPO / "results/h27/read.json").read_text())
mine = json.loads((HERE / "recount-seed57.json").read_text())
ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction", "query-mean", "img-mean-allseq")
SHORT = {"inside the null": "*inside*", "in the null's top tail": "*top tail*", "below the null": "*below*",
         "above every null draw": None}
mismatches = []


def check(where: str, printed: str, expected: str) -> None:
    ok = printed == expected
    if not ok:
        mismatches.append((where, printed, expected))
    print(f"{'ok      ' if ok else 'MISMATCH'} {where}: printed {printed!r}, expected {expected!r}")


def sign(x: float, places: int) -> str:
    return f"{x:+.{places}f}".replace("+-", "-")


def count_cell(place: dict) -> str:
    word = SHORT[place["word"]]
    return f"{place['at_or_above_count']:,}" + (f" ({word})" if word else "")


def table(start: str, pool: str, metric: str, expect) -> None:
    first = next(i for i, line in enumerate(LINES) if line.startswith(start))
    rows = {}
    for line in LINES[first + 1:]:
        if line.startswith("#"):
            break
        if line.startswith("| ") and not line.startswith("| |"):
            rows[line.split("|")[1].strip()] = [c.strip() for c in line.split("|")[2:-1]]
    for k, row in enumerate(ROWS):
        x = r["pools"][pool]["readings"][row][metric]
        for label, want in expect(x).items():
            got = rows[label][k] if label in rows else "<row missing>"
            check(f"{pool} {metric} / {row} / {label}", got, want)


def two_seed_rank(x: dict) -> dict:
    q, null = x["null"]["quantiles"], x["null"]
    return {"Null median": f"{q['50']:.4f}", "[2.5%, 97.5%]": f"[{q['2.5']:.4f}, {q['97.5']:.4f}]",
            "Null mean, SD": f"{null['mean']:.4f}, {null['sd']:.4f}", "Null minimum, maximum": f"{null['min']:.4f}, {null['max']:.4f}",
            "Real row": f"{x['real']['value']:.4f}", "At or above the real row": count_cell(x["real"]),
            f"B1 random ({x['B1_random']['value']:.4f}): at or above it": f"{x['B1_random']['at_or_above_count']:,}",
            "Margin (real minus median)": sign(x["margin"], 4), "Real over null median": f"{x['times_null']:.2f}",
            "Null median over B1 random": f"{x['null_median_over_B1']:.2f}",
            "Real over B1 random (locked ratio)": f"{x['real_over_B1']:.2f}"}


def two_seed_top10(x: dict) -> dict:
    q = x["null"]["quantiles"]
    return {"Null median": f"{q['50']:.4f}", "[2.5%, 97.5%]": f"[{q['2.5']:.4f}, {q['97.5']:.4f}]",
            "Null maximum": f"{x['null']['max']:.4f}", "Real row": f"{x['real']['value']:.4f}",
            "At or above the real row": count_cell(x["real"]),
            f"B1 random ({x['B1_random']['value']:.4f}): at or above it": f"{x['B1_random']['at_or_above_count']:,}",
            "Margin (real minus median)": sign(x["margin"], 4)}


def three_seed_rank(x: dict) -> dict:
    q = x["null"]["quantiles"]
    return {"Null median [2.5%, 97.5%]": f"{q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}]",
            "Null maximum": f"{x['null']['max']:.4f}", "Real row": f"{x['real']['value']:.4f}",
            "At or above the real row": count_cell(x["real"]), "Margin": sign(x["margin"], 4),
            "Real over null median": f"{x['times_null']:.2f}"}


table("### Rank-averaged (primary)", "two_seed", "rank_averaged", two_seed_rank)
table("### Top-10 (secondary)", "two_seed", "top10", two_seed_top10)
table("## Each null, three-seed pool", "three_seed", "rank_averaged", three_seed_rank)

first = next(i for i, line in enumerate(LINES) if line.startswith("| Cell | m23 minus"))
for line, (pool, metric) in zip(LINES[first + 2:first + 6], [(p, m) for p in ("two_seed", "three_seed")
                                                             for m in ("rank_averaged", "top10")]):
    c = r["pools"][pool]["comparison"][metric]
    cells = [x.strip() for x in line.split("|")[2:-1]]
    want = [sign(c[k], 4) for k in ("m23_minus_B3_behaviour", "difference", "null_median_gap")] + [f"*{c['word']}*"]
    for k, (got, exp) in enumerate(zip(cells, want)):
        check(f"margins / {pool} {metric} column {k + 2}", got, exp)

for header, pool in (("**Two-seed pool**", "two_seed"), ("**Three-seed pool**", "three_seed")):
    first = next(i for i, line in enumerate(LINES) if line == header)
    body = [line for line in LINES[first + 1:first + 12] if line.startswith("| ") and not line.startswith("| Unit")]
    units = r["pools"][pool]["units"]
    check(f"per unit / {pool} unit count", str(len(body)), str(len(units)))
    for line in body:
        cells = [x.strip() for x in line.split("|")[1:-1]]
        unit = "F2D_" + cells[0]
        for row, got in zip(ROWS, cells[1:]):
            check(f"per unit / {pool} {unit} {row}", got, sign(r["pools"][pool]["per_unit"][row][unit]["real_minus_null_mean"], 3))

t2, t3 = r["pools"]["two_seed"], r["pools"]["three_seed"]
rd2, rd3 = t2["readings"], t3["readings"]
c2, c3 = t2["comparison"], t3["comparison"]
lead = read["scores"]["rows"]["m23"]["minus_B3_behaviour"]["interval"]
medians2 = [rd2[row]["rank_averaged"]["null"]["quantiles"]["50"] for row in ROWS]
ratio2 = [rd2[row]["rank_averaged"]["null_median_over_B1"] for row in ROWS]
b1_top10 = [rd2[row]["top10"]["B1_random"]["share_at_or_above"] for row in ROWS]
se = {row: math.sqrt(rd2[row]["rank_averaged"]["real"]["share_at_or_above"]
                     * (1 - rd2[row]["rank_averaged"]["real"]["share_at_or_above"]) / r["null_draws"])
      for row in ("m23", "m40", "B3_behaviour")}
pu2, pu3 = t2["per_unit"], t3["per_unit"]
por3 = {row: pu3[row]["F2D_PedestriansOnRoad"]["real_minus_null_mean"] for row in ROWS}
other3 = max(v for row, v in por3.items() if row not in ("m23", "query-mean"))
above_three = sum(rd3[row]["rank_averaged"]["real"]["at_or_above_count"] == 0 for row in ROWS)
above_two = [row for row in ROWS if rd2[row]["rank_averaged"]["real"]["at_or_above_count"] == 0]
two_seed_word = {row: rd2[row]["rank_averaged"]["answer"] for row in ROWS}


def q(row: str, k: str, pool=rd2) -> str:
    return f"{pool[row]['rank_averaged']['null']['quantiles'][k]:.4f}"


prose = [  # (line, printed text, expected text)
    (3, "393 routes", f"{t2['routes']} routes"),
    (4, "1.27 times", f"{read['ratios']['m23']:.2f} times"),
    (9, "(390d39b3)", f"({r['protocol_commit']})"),
    (10, "52.1 seconds", f"{r['seconds']} seconds"),
    (12, "`3acf62b8...`", f"`{r['protocol_sha256'][:8]}...`"),
    (16, "for all seven rows, *the row scores above its own group",
     "for all seven rows, *the row scores above its own group"
     if set(two_seed_word.values()) == {"the row scores above its own group sizes"} else "<not all seven>"),
    (17, "Four rows (j09, B3-infraction, query-mean, img-mean-allseq)", "Four rows (" + ", ".join(
        {"B3_infraction": "B3-infraction"}.get(x, x) for x in above_two) + ")"),
    (18, "m23 (2 draws of 10,000", f"m23 ({rd2['m23']['rank_averaged']['real']['at_or_above_count']} draws of 10,000"),
    (18, "m40 (27) and B3-behaviour (76)", f"m40 ({rd2['m40']['rank_averaged']['real']['at_or_above_count']}) and "
                                           f"B3-behaviour ({rd2['B3_behaviour']['rank_averaged']['real']['at_or_above_count']})"),
    (20, "*about the same margin*", f"*{c2['rank_averaged']['word']}*"),
    (20, "+0.0316", sign(c2["rank_averaged"]["m23_margin"], 4)),
    (21, "B3-behaviour +0.0256", "B3-behaviour " + sign(c2["rank_averaged"]["B3_behaviour_margin"], 4)),
    (21, "d = +0.0060", "d = " + sign(c2["rank_averaged"]["difference"], 4)),
    (21, "+0.0083", sign(c2["rank_averaged"]["m23_minus_B3_behaviour"], 4)),
    (22, "+0.0024", sign(c2["rank_averaged"]["null_median_gap"], 4)),
    (30, "(d = -0.0362)", f"(d = {sign(c2['top10']['difference'], 4)})"),
    (30, "(7 of 10,000)", f"({rd2['m23']['top10']['real']['at_or_above_count']} of 10,000)"),
    (31, "B3-behaviour is above every draw", "B3-behaviour is above every draw"
     if rd2["B3_behaviour"]["top10"]["real"]["at_or_above_count"] == 0 else "<reached>"),
    (32, "(d = +0.0810; m23 +0.1468 against", f"(d = {sign(c3['rank_averaged']['difference'], 4)}; m23 "
                                             f"{sign(c3['rank_averaged']['m23_margin'], 4)} against"),
    (33, "B3-behaviour +0.0658)", f"B3-behaviour {sign(c3['rank_averaged']['B3_behaviour_margin'], 4)})"),
    (33, "Six rows sit above every draw", f"{['None', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven'][above_three]} rows sit above every draw"),
    (33, "(416 of 10,000", f"({rd3['img-mean-allseq']['rank_averaged']['real']['at_or_above_count']} of 10,000"),
    (40, "All 90 checked values", f"All {t2['gate']['values_checked']} checked values"),
    (40, "(largest difference 0.0;", f"(largest difference {t2['gate']['largest_difference']};"),
    (42, "393 routes and 126 failing (61 on seed 27, 65 on seed 28)",
     f"{t2['routes']} routes and {t2['failing']} failing ({t2['failing_by_seed']['27']} on seed 27, "
     f"{t2['failing_by_seed']['28']} on seed 28)"),
    (45, "(14 values)", f"({2 * len(ROWS)} values)"),
    (45, "(49)", f"({len(ROWS) * len(t2['units'])})"),
    (46, "(18 values)", f"({3 * (len(ROWS) - 1)} values)"),
    (48, "floor (0.09850)", f"floor ({t2['gate']['B1_random']['rank_averaged']:.5f})"),
    (48, "top-10 floor (0.12845)", f"top-10 floor ({t2['gate']['B1_random']['top10']:.5f})"),
    (49, "(7 values; m23 1.2706)", f"({len(ROWS)} values; m23 {read['ratios']['m23']:.4f})"),
    (51, "All 76 values", f"All {t3['gate']['values_checked']} values"),
    (51, "(589 routes, 188 failing: 61, 65 and 62", f"({t3['routes']} routes, {t3['failing']} failing: "
                                                   f"{t3['failing_by_seed']['27']}, {t3['failing_by_seed']['28']} and "
                                                   f"{t3['failing_by_seed']['29']}"),
    (52, "five units", "five units" if len(t3["units"]) == 5 else "<units>"),
    (52, "(0.10675,", f"({t3['gate']['B1_random']['top10']:.5f},"),
    (87, "0.0001 (m23), 0.0005 (m40) and", f"{se['m23']:.4f} (m23), {se['m40']:.4f} (m40) and"),
    (88, "0.0009 (B3-behaviour)", f"{se['B3_behaviour']:.4f} (B3-behaviour)"),
    (88, "m23 0.0794,", f"m23 {q('m23', '0.5')},"),
    (89, "0.0837, 0.0892, 0.0986, 0.1070, 0.1157; B3-behaviour 0.0767, 0.0801, 0.0859, 0.0977, 0.1081, 0.1184;",
     ", ".join(q("m23", k) for k in ("5", "25", "75", "95", "99.5")) + "; B3-behaviour "
     + ", ".join(q("B3_behaviour", k) for k in ("0.5", "5", "25", "75", "95", "99.5")) + ";"),
    (89, "B3-infraction 0.0794,", f"B3-infraction {q('B3_infraction', '0.5')},"),
    (90, "0.0851, 0.0919, 0.1025, 0.1114, 0.1203;", ", ".join(q("B3_infraction", k) for k in ("5", "25", "75", "95", "99.5")) + ";"),
    (104, "(shares 0.046 to 0.183)", f"(shares {min(b1_top10):.3f} to {max(b1_top10):.3f})"),
    (115, "[-0.0748, +0.0385], 0.113", f"[{lead[0]:.4f}, {lead[1]:+.4f}], {lead[1] - lead[0]:.3f}"),
    (116, "+0.0083", sign(c2["rank_averaged"]["m23_minus_B3_behaviour"], 4)),
    (117, "0.0017", f"{0.01 - c2['rank_averaged']['m23_minus_B3_behaviour']:.4f}"),
    (118, "0.0183", f"{0.01 + c2['rank_averaged']['m23_minus_B3_behaviour']:.4f}"),
    (118, "+0.0024", sign(c2["rank_averaged"]["null_median_gap"], 4)),
    (131, "B1 random (0.0844) is *inside* every null", f"B1 random ({t3['gate']['B1_random']['rank_averaged']:.4f}) is *inside* every null"
     if all(rd3[row]["rank_averaged"]["B1_random"]["word"] == "inside the null" for row in ROWS) else "<not inside every null>"),
    (131, "(135 of 10,000", f"({rd3['img-mean-allseq']['top10']['real']['at_or_above_count']} of 10,000"),
    (160, "BadParking (+0.079), ConstructionPedestrian (+0.100) and FullyBlocked (+0.047)",
     "BadParking ({}), ConstructionPedestrian ({}) and FullyBlocked ({})".format(
         *(sign(pu2["m23"][f"F2D_{u}"]["real_minus_null_mean"], 3) for u in ("BadParking", "ConstructionPedestrian", "FullyBlocked")))),
    (161, "(-0.014; 0.061 against 0.075)", "({}; {:.3f} against {:.3f})".format(
        sign(pu2["m23"]["F2D_PedestriansOnRoad"]["real_minus_null_mean"], 3), pu2["m23"]["F2D_PedestriansOnRoad"]["real"],
        pu2["m23"]["F2D_PedestriansOnRoad"]["null_mean"])),
    (162, "+0.584, more than three times", f"{sign(por3['m23'], 3)}, more than three times"
     if por3["m23"] > 3 * other3 else "<not three times>"),
    (162, "query-mean's (+0.376)", f"query-mean's ({sign(por3['query-mean'], 3)})"),
    (169, "within 0.008 of each other (0.0912 to 0.0988)", f"within {max(medians2) - min(medians2):.3f} of each other "
                                                          f"({min(medians2):.4f} to {max(medians2):.4f})"),
    (169, "(0.93 to 1.00 times it)", f"({min(ratio2):.2f} to {max(ratio2):.2f} times it)"),
    (170, "m23 is 1.34 times", f"m23 is {rd2['m23']['rank_averaged']['times_null']:.2f} times"),
    (170, "behaviour 1.28", f"behaviour {rd2['B3_behaviour']['rank_averaged']['times_null']:.2f}"),
    (171, "differ by 0.006", f"differ by {c2['rank_averaged']['difference']:.3f}"),
    (173, "more than twice behaviour's", "more than twice behaviour's"
     if c3["rank_averaged"]["m23_margin"] > 2 * c3["rank_averaged"]["B3_behaviour_margin"] else "<not twice>"),
    (195, "(0.125 against a null median of 0.094, 2 of 10,000", "({:.3f} against a null median of {:.3f}, {} of 10,000".format(
        rd2["m23"]["rank_averaged"]["real"]["value"], rd2["m23"]["rank_averaged"]["null"]["quantiles"]["50"],
        rd2["m23"]["rank_averaged"]["real"]["at_or_above_count"])),
    (196, "(0.117 against 0.091, 76 of 10,000)", "({:.3f} against {:.3f}, {} of 10,000)".format(
        rd2["B3_behaviour"]["rank_averaged"]["real"]["value"], rd2["B3_behaviour"]["rank_averaged"]["null"]["quantiles"]["50"],
        rd2["B3_behaviour"]["rank_averaged"]["real"]["at_or_above_count"])),
    (197, "(+0.032 and +0.026; d +0.006,", f"({sign(c2['rank_averaged']['m23_margin'], 3)} and "
                                          f"{sign(c2['rank_averaged']['B3_behaviour_margin'], 3)}; d {sign(c2['rank_averaged']['difference'], 3)},"),
    (198, "(+0.147 against +0.066)", f"({sign(c3['rank_averaged']['m23_margin'], 3)} against "
                                     f"{sign(c3['rank_averaged']['B3_behaviour_margin'], 3)})"),
]
for line, printed, expected in prose:
    found = printed in LINES[line - 1]
    check(f"line {line}", printed if found else f"<not on line {line}>", expected)

print("\nAgainst the recount (seed 57) and the committed files, not results.json:")
st = mine["pools"]["two_seed"]["structure"]
scored = {json.loads(x)["id"] for x in (REPO / "results/h27/routes.jsonl").read_text().splitlines() if "success" in json.loads(x)}
seeds_of_pair: dict[str, set] = {}
for e in json.loads((REPO / "results/h27/manifest.json").read_text()):
    if e["id"] in scored:
        seeds_of_pair.setdefault(e["pair"], set()).add(e["seed"])
check("line 181: 99 of the 100 pairs have routes on both seeds",
      "99 of the 100" if "99 of the 100" in LINES[180] else "<not on line 181>",
      f"{sum(len(s) == 2 for s in seeds_of_pair.values())} of the {len(seeds_of_pair)}")
check("structure: every row covers all 126 failing routes (protocol)", "0",
      str(max(v["routes_in_none"] for v in st.values())))
check("structure: classes (protocol table)", "8, 11, 7, 6, 14, 6, 7", ", ".join(str(st[row]["classes"]) for row in ROWS))
check("structure: memberships (protocol table)", "318, 280, 329, 358, 163, 379, 407",
      ", ".join(str(st[row]["memberships"]) for row in ROWS))
check("structure: routes in 2+ groups (protocol table)", "126, 124, 98, 126, 26, 126, 124",
      ", ".join(str(st[row]["routes_in_two_or_more"]) for row in ROWS))
st3 = mine["pools"]["three_seed"]["structure"]
check("three-seed structure: classes 6 to 15 (protocol)", "6 to 15",
      f"{min(v['classes'] for v in st3.values())} to {max(v['classes'] for v in st3.values())}")
print(f"\n{len(mismatches)} mismatches")
for m in mismatches:
    print("  ", m)
