"""Code audit r50: every number in D56's report.md against D56's results.json, the committed score-seed0.json and this
audit's recounts. Tables are rebuilt cell by cell from results.json; prose numbers are listed by line with the field
that should give them. Prints each check and its result; a mismatch is printed as MISMATCH.

    python3 results/h21/code-audit-20261226-r50/report_check.py
"""
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LINES = (REPO / "results/h21/d56-h21b-size-null/report.md").read_text().splitlines()
r = json.loads((REPO / "results/h21/d56-h21b-size-null/results.json").read_text())
seed0 = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())["unit_sets"]
long = json.loads((HERE / "recount-seed5050.json").read_text())
ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction")
SHORT = {"inside the null": "*inside*", "in the null's top tail": "*top tail*", "below the null": "*below*",
         "above every null draw": None}
NUMBER = re.compile(r"[+-]?\d[\d,]*\.?\d*(?:e-?\d+)?")
mismatches = []


def cell_numbers(text: str) -> list[str]:
    return NUMBER.findall(text)


def half_up(count: int) -> str:
    """A count of 10,000 as a percentage to one place, halves rounded up (9,805 gives 98.1)."""
    return str((Decimal(count) / 100).quantize(Decimal("0.1"), ROUND_HALF_UP))


def fmt(x: float, places: int, sign: bool = False) -> str:
    return f"{x:+.{places}f}" if sign else f"{x:.{places}f}"


def check(where: str, printed: str, expected: str) -> None:
    ok = printed == expected
    if not ok:
        mismatches.append((where, printed, expected))
    print(f"{'ok      ' if ok else 'MISMATCH'} {where}: printed {printed!r}, expected {expected!r}")


def table(start: str, name: str, metric: str) -> None:
    first = next(i for i, line in enumerate(LINES) if line.startswith(start))
    rows = {line.split("|")[1].strip(): [c.strip() for c in line.split("|")[2:-1]]
            for line in LINES[first + 1:first + 12] if line.startswith("| ") and not line.startswith("| |")}
    for k, row in enumerate(ROWS):
        x = r["readings"][row][name][metric]
        q, null, here, b1 = x["null"]["quantiles"], x["null"], x["real"], x["B1_random"]
        where = f"{start[4:40]} / {row}"
        expect = {
            "Null median [2.5%, 97.5%]": f"{q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}]",
            "Null mean, SD": f"{null['mean']:.4f}, {null['sd']:.4f}",
            "Null minimum, maximum": f"{null['min']:.4f}, {null['max']:.4f}",
            "Real row": f"{here['value']:.4f}",
            "At or above the real row": f"{here['at_or_above_count']:,}" + (
                f" ({SHORT[here['word']]})" if SHORT[here["word"]] else ""),
            "Margin (real minus median)": fmt(x["margin"], 4, True),
            "Real over median": f"{x['times_null']:.2f}"}
        for label, want in expect.items():
            check(f"{where} {label}", rows[label][k], want)
        [b1_label] = [label for label in rows if label.startswith("B1 random")]
        check(f"{where} B1 header", cell_numbers(b1_label.replace("B1", ""))[0], f"{b1['value']:.4f}")
        check(f"{where} B1 place", rows[b1_label][k], f"{b1['at_or_above_count']:,} ({SHORT[b1['word']]})")


table("### Primary units, rank-averaged", "primary", "rank_averaged")
table("### Primary units, top-10", "primary", "top10")
table("### Named units (CustomObstacles", "named", "rank_averaged")
table("### Named units, top-10", "named", "top10")

other = " ".join(LINES[92:96])
for row, label in zip(ROWS, ("m23", "m40", "j09", "B3-behaviour", "B3-infraction")):
    q = r["readings"][row]["primary"]["rank_averaged"]["null"]["quantiles"]
    printed = re.search(rf"{label}: ([\d., ]+)\.", other).group(1)
    check(f"other quantiles / {row}", printed, ", ".join(f"{q[k]:.4f}" for k in ("0.5", "5", "25", "75", "95", "99.5")))

first = next(i for i, line in enumerate(LINES) if line.startswith("| Unit set, metric"))
for line, (name, metric) in zip(LINES[first + 2:first + 6], [(s, m) for s in ("primary", "named")
                                                              for m in ("rank_averaged", "top10")]):
    c = r["comparison"][name][metric]
    cells = [x.strip() for x in line.split("|")[2:-1]]
    want = [fmt(c[k], 4, True) for k in ("m23_minus_B3_behaviour", "m23_margin", "B3_behaviour_margin", "difference",
                                         "null_median_gap")] + [f"*{c['word']}*"]
    for k, (got, exp) in enumerate(zip(cells, want)):
        check(f"margins / {name} {metric} column {k + 2}", got, exp)

first = next(i for i, line in enumerate(LINES) if line.startswith("| Unit | m23"))
for line in LINES[first + 2:first + 9]:
    cells = [x.strip() for x in line.split("|")[1:-1]]
    unit = "F2D_" + cells[0].split(" ")[0]
    name = "named" if unit == "F2D_Wall" else "primary"
    for row, got in zip(ROWS, cells[1:]):
        check(f"per unit / {unit} {row}", got, fmt(r["per_unit"][row][name][unit]["real_minus_null_mean"], 3, True))
        if unit in r["per_unit"][row]["named"] and name == "primary":
            same = r["per_unit"][row]["named"][unit]["real_minus_null_mean"]
            check(f"per unit / {unit} {row} named copy", fmt(same, 3, True), got)

rd, cmp, st = r["readings"], r["comparison"], r["structure"]
named_b1 = [rd[row]["named"]["rank_averaged"]["B1_random"]["at_or_above_count"] for row in ROWS]  # of 10,000
medians = {f"{n} {m}": [rd[row][n][m]["null"]["quantiles"]["50"] for row in ROWS] for n in ("primary", "named")
           for m in ("rank_averaged", "top10")}
spread = {k: max(v) - min(v) for k, v in medians.items()}
lead = seed0["primary"]["rows"]["m23"]["minus_B3_behaviour"]["interval"]
prose = [  # (line, printed text, expected text)
    (3, "593 routes", f"{r['routes']} routes"),
    (11, "49.4 seconds", f"{r['seconds']} seconds"),
    (13, "`fd2da668...`", f"`{r['protocol_sha256'][:8]}...`"),
    (20, "+0.0570", fmt(cmp["primary"]["rank_averaged"]["m23_minus_B3_behaviour"], 4, True)),
    (21, "d = +0.0533", "d = " + fmt(cmp["primary"]["rank_averaged"]["difference"], 4, True)),
    (21, "+0.0037", fmt(cmp["primary"]["rank_averaged"]["null_median_gap"], 4, True)),
    (24, "0.395 against 0.152", f"{rd['m23']['named']['top10']['real']['value']:.3f} against "
                                f"{rd['B3_behaviour']['named']['top10']['real']['value']:.3f}"),
    (24, "+0.2424", fmt(cmp["named"]["top10"]["m23_minus_B3_behaviour"], 4, True)),
    (25, "d = +0.2390", "d = " + fmt(cmp["named"]["top10"]["difference"], 4, True)),
    (25, "+0.0034", fmt(cmp["named"]["top10"]["null_median_gap"], 4, True)),
    (32, "medians 0.0903 (B3-behaviour) to 0.0963 (j09)", f"medians {min(medians['primary rank_averaged']):.4f} "
                                                          f"(B3-behaviour) to {max(medians['primary rank_averaged']):.4f} (j09)"),
    (32, "B1 random (0.0901)", f"B1 random ({r['gate']['B1_random']['primary']['rank_averaged']:.4f})"),
    (34, "1.38 (j09) to 2.26 (B3-infraction)", f"{min(rd[x]['primary']['rank_averaged']['times_null'] for x in ROWS):.2f} "
                                               f"(j09) to {max(rd[x]['primary']['rank_averaged']['times_null'] for x in ROWS):.2f} (B3-infraction)"),
    (35, "peaks at 0.1262 against its real 0.1330", f"peaks at {rd['B3_behaviour']['primary']['rank_averaged']['null']['max']:.4f} "
                                                    f"against its real {rd['B3_behaviour']['primary']['rank_averaged']['real']['value']:.4f}"),
    (36, "1,664 of 10,000", f"{rd['B3_behaviour']['named']['rank_averaged']['real']['at_or_above_count']:,} of 10,000"),
    (37, "its 0.1157", f"its {rd['B3_behaviour']['named']['rank_averaged']['real']['value']:.4f}"),
    (37, "214 draws", f"{rd['B3_behaviour']['named']['top10']['real']['at_or_above_count']} draws"),
    (38, "its 0.1523", f"its {rd['B3_behaviour']['named']['top10']['real']['value']:.4f}"),
    (38, "0.0214", f"{rd['B3_behaviour']['named']['top10']['real']['share_at_or_above']:.4f}"),
    (38, "about 2.5 Monte Carlo standard errors (0.0014)",
     f"about {(0.025 - 0.0214) / (0.0214 * 0.9786 / 10_000) ** 0.5:.1f} Monte Carlo standard errors "
     f"({(0.0214 * 0.9786 / 10_000) ** 0.5:.4f})"),
    (40, "B3-infraction +0.1192, m23 +0.0960, m40 +0.0766, B3-behaviour",
     ", ".join(f"{n} {fmt(rd[x]['primary']['rank_averaged']['margin'], 4, True)}" for x, n in
               (("B3_infraction", "B3-infraction"), ("m23", "m23"), ("m40", "m40"))) + ", B3-behaviour"),
    (41, "+0.0427, j09 +0.0369", f"{fmt(rd['B3_behaviour']['primary']['rank_averaged']['margin'], 4, True)}, j09 "
                                 f"{fmt(rd['j09']['primary']['rank_averaged']['margin'], 4, True)}"),
    (41, "(0.2142 against", f"({rd['B3_infraction']['primary']['rank_averaged']['real']['value']:.4f} against"),
    (42, "m23's 0.1900)", f"m23's {rd['m23']['primary']['rank_averaged']['real']['value']:.4f})"),
    (47, "All 80 checked values", f"All {r['gate']['values_checked']} checked values"),
    (47, "within 5.6e-17", f"within {r['gate']['largest_difference']:.1e}"),
    (51, "0.3946 for m23 and 0.1523", f"{r['gate']['rows']['m23']['named']['top10']:.4f} for m23 and "
                                      f"{r['gate']['rows']['B3_behaviour']['named']['top10']:.4f}"),
    (55, "0.1191", f"{r['gate']['B1_random']['named']['top10']:.4f}"),
    (71, "385 memberships over the 174 failing routes", f"{st['m23']['memberships']} memberships over the "
                                                         f"{r['failing']} failing routes"),
    (72, "m23 10, m40 11, j09 6, B3-behaviour 7 and B3-infraction 18",
     f"m23 {st['m23']['classes']}, m40 {st['m40']['classes']}, j09 {st['j09']['classes']}, B3-behaviour "
     f"{st['B3_behaviour']['classes']} and B3-infraction {st['B3_infraction']['classes']}"),
    (124, "98.1 to 99.7%", f"{half_up(sorted(named_b1)[1])} to {half_up(max(named_b1))}%"),  # 9,805 is 98.05%
    (151, "[-0.0043, +0.1349], 0.139 wide", f"[{lead[0]:.4f}, {lead[1]:+.4f}], {lead[1] - lead[0]:.3f} wide"),
    (177, "within 0.006 of each other", f"within {spread['primary rank_averaged']:.3f} of each other"),
    (177, "(within 0.011 in every cell)", f"(within {max(spread.values()):.3f} in every cell)"),
    (179, "+0.053 of +0.057", f"{fmt(cmp['primary']['rank_averaged']['difference'], 3, True)} of "
                              f"{fmt(cmp['primary']['rank_averaged']['m23_minus_B3_behaviour'], 3, True)}"),
    (179, "+0.239 of +0.242", f"{fmt(cmp['named']['top10']['difference'], 3, True)} of "
                              f"{fmt(cmp['named']['top10']['m23_minus_B3_behaviour'], 3, True)}"),
    (181, "2.65 times", f"{rd['m23']['named']['rank_averaged']['times_null']:.2f} times"),
    (205, "m23 0.190 against 0.094 [0.083, 0.114]",
     "m23 {:.3f} against {:.3f} [{:.3f}, {:.3f}]".format(rd["m23"]["primary"]["rank_averaged"]["real"]["value"],
                                                         *(rd["m23"]["primary"]["rank_averaged"]["null"]["quantiles"][k]
                                                           for k in ("50", "2.5", "97.5")))),
    (206, "(0.116 against 0.106, 17% of draws", f"({rd['B3_behaviour']['named']['rank_averaged']['real']['value']:.3f} "
                                                f"against {rd['B3_behaviour']['named']['rank_averaged']['null']['quantiles']['50']:.3f}, "
                                                f"{100 * rd['B3_behaviour']['named']['rank_averaged']['real']['share_at_or_above']:.0f}% of draws"),
    (207, "(+0.053 of +0.057 primary; +0.239 of +0.242", f"({fmt(cmp['primary']['rank_averaged']['difference'], 3, True)} of "
                                                         f"{fmt(cmp['primary']['rank_averaged']['m23_minus_B3_behaviour'], 3, True)} primary; "
                                                         f"{fmt(cmp['named']['top10']['difference'], 3, True)} of "
                                                         f"{fmt(cmp['named']['top10']['m23_minus_B3_behaviour'], 3, True)}"),
    (221, "(34.7 against 49.4)", f"(34.7 against {r['seconds']})"),
]
for line, printed, expected in prose:
    found = printed in LINES[line - 1]
    check(f"line {line}", printed if found else f"<not on line {line}>", expected)

print("\nNear-boundary words on a 100,000-draw stream (recount-seed5050.json; rows j09 and B3_behaviour only):")
for row, name, metric in (("B3_behaviour", "primary", "rank_averaged"), ("j09", "primary", "rank_averaged"),
                          ("j09", "primary", "top10"), ("B3_behaviour", "named", "top10")):
    here = long["readings"][row][name][metric]["real"]
    print(f"  {row} {name} {metric}: {here['at_or_above']} of {long['draws']:,} at or above; D56: "
          f"{rd[row][name][metric]['real']['at_or_above_count']} of 10,000, '{rd[row][name][metric]['real']['word']}'")
print(f"\n{len(mismatches)} mismatches")
for m in mismatches:
    print("  ", m)
