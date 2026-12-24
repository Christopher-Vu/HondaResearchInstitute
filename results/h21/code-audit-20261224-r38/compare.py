"""Audit r38: every number printed in D46's report.md against this audit's recount (score.json).

    python results/h21/code-audit-20261224-r38/compare.py > results/h21/code-audit-20261224-r38/compare.txt

Flags a point off by more than 0.002 or an interval end off by more than 0.005 (the task's tolerances; for a number
printed to 2 decimals, more than its rounding half-step of 0.005), and separately any printed number that is not the
correct rounding of the recount at the printed precision.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REPORT = (REPO / "results/h21/d46-h28-seeds-units/report.md").read_text()
M = json.loads((HERE / "score.json").read_text())
NUM = r"([+-]?\d+\.\d+)"
CELL = re.compile(rf"\*{{0,2}}{NUM} \[{NUM}, {NUM}\]\*{{0,2}}")
UNIT = {u[4:]: u for u in M["q3"]["P5"]["shares"]["by_unit"]}
rows: list[tuple] = []


def check(label: str, printed: str, value: float, kind: str) -> None:
    decimals = len(printed.split(".")[1])
    diff = abs(float(printed) - value)
    rounding = diff > 0.5 * 10 ** -decimals + 1e-12
    over = diff > max(0.002 if kind == "point" else 0.005, 0.5 * 10 ** -decimals + 1e-12)
    rows.append((label, printed, value, diff, over, rounding))


def check_cell(label: str, text: str, cell: dict) -> None:
    point, low, high = CELL.search(text).groups()
    check(label, point, cell["delta"], "point")
    check(label + " low", low, cell["interval"][0], "end")
    check(label + " high", high, cell["interval"][1], "end")


def word(interval: list[float]) -> str:
    return "for" if interval[0] > 0 else "against" if interval[1] < 0 else "neither"


def table(after: str) -> list[list[str]]:
    block = REPORT[REPORT.index(after):]
    lines = block.splitlines()[1:]
    start = next(i for i, line in enumerate(lines) if line.startswith("|"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def section1() -> None:
    restrict = M["restrict"]["q1"]
    pool = None
    for cells in table("## 1. Leave one seed out"):
        if cells[0]:
            pool = cells[0][:2]
            check_cell(f"Q1 {pool} pooled lead", cells[0], M["q3"][pool]["lead"])
        seed = cells[1].split()[0]
        r1, r2 = restrict[pool][seed]["round1"], restrict[pool][seed]["round2"]
        routes, failing = (int(x) for x in cells[2].split(" / "))
        rows.append((f"Q1 {pool} without {seed} routes/failing", cells[2], f"{r1['routes']} / {r1['failing']}",
                     0, (routes, failing) != (r1["routes"], r1["failing"]), False))
        check_cell(f"Q1 {pool} without {seed} r1", cells[3], r1)
        check(f"Q1 {pool} without {seed} r1 change", cells[4].strip("*"), r1["change"], "point")
        check_cell(f"Q1 {pool} without {seed} r2", cells[5], r2)
        check(f"Q1 {pool} without {seed} r2 change", cells[6].strip("*"), r2["change"], "point")


def section2() -> None:
    for cells in table("## 2. Single seeds"):
        seed, pool = cells[0], cells[2]
        q = M["restrict"]["q2"][pool][seed]
        check(f"Q2 seed {seed} {pool} caption", cells[3], q["round1"]["scores"][0], "point")
        check(f"Q2 seed {seed} {pool} B3", cells[4], q["round1"]["scores"][1], "point")
        check_cell(f"Q2 seed {seed} {pool} r1", cells[5], q["round1"])
        check_cell(f"Q2 seed {seed} {pool} r2", cells[6], q["round2"])
        routes = f"{q['round1']['routes']} / {q['round1']['failing']}"
        rows.append((f"Q2 seed {seed} routes/failing", cells[1], routes, 0, cells[1] != routes, False))
    for cells in table("Failing slice routes of each P5 unit"):
        unit = UNIT[cells[0]]
        mine = [M["failing_slice_routes"][unit][s] for s in ("27", "28", "29", "30", "31")] + [M["failing_slice_pairs"][unit]]
        printed = [int(c) for c in cells[1:]]
        rows.append((f"Q2 failing slice {cells[0]}", str(printed), str(mine), 0, printed != mine, False))


def section3() -> None:
    for pool in ("P5", "P3", "P2"):
        q = M["q3"][pool]
        head = re.search(rf"\*\*{pool}\*\* \(lead {NUM}; caption ratio {NUM}, B3-behaviour {NUM}, floor {NUM}\)", REPORT)
        check(f"Q3 {pool} lead", head.group(1), q["lead"]["delta"], "point")
        check(f"Q3 {pool} caption ratio", head.group(2), q["ratios"]["all"]["caption"], "point")
        check(f"Q3 {pool} B3 ratio", head.group(3), q["ratios"]["all"]["B3_behaviour"], "point")
        check(f"Q3 {pool} floor", head.group(4), q["ratios"]["all"]["floor"], "point")
        for cells in table(head.group(0)):
            unit = UNIT[cells[0]]
            share = q["shares"]["by_unit"][unit]
            check(f"Q3 {pool} {cells[0]} caption on unit", cells[1], share["caption_on_unit"], "point")
            check(f"Q3 {pool} {cells[0]} B3 on unit", cells[2], share["B3_on_unit"], "point")
            check_cell(f"Q3 {pool} {cells[0]} share", cells[3], share)
            rows.append((f"Q3 {pool} {cells[0]} word", cells[4], word(share["interval"]), 0,
                         cells[4] != word(share["interval"]), False))
            check_cell(f"Q3 {pool} {cells[0]} lead without", cells[5], q["without_unit"][unit])
            check(f"Q3 {pool} {cells[0]} caption ratio without", cells[6].strip("*"), q["ratios"][unit]["caption"], "point")
            check(f"Q3 {pool} {cells[0]} B3 ratio without", cells[7].strip("*"), q["ratios"][unit]["B3_behaviour"], "point")


def section4() -> None:
    for cells, (pool, own) in zip(table("## 4. Which seeds do the work"), (("P3", "P3"), ("P2", "P2"))):
        a, b, c = M["q3"][own]["lead"], M["restrict"]["ladder"][pool]["b"], M["restrict"]["ladder"][pool]["c"]
        check_cell(f"Q4 {cells[0]} (a)", cells[1], a)
        check_cell(f"Q4 {cells[0]} (b)", cells[2], b)
        check_cell(f"Q4 {cells[0]} (c)", cells[3], c)
        check(f"Q4 {cells[0]} groups step", cells[4].strip("*"), b["delta"] - a["delta"], "point")
        check(f"Q4 {cells[0]} units step", cells[5].strip("*"), c["delta"] - b["delta"], "point")


def text_numbers() -> None:
    """Numbers in the prose, each tied to the recount cell it states."""
    q1, q2, q3 = M["restrict"]["q1"], M["restrict"]["q2"], M["q3"]
    share = lambda pool, unit: q3[pool]["shares"]["by_unit"]["F2D_" + unit]  # noqa: E731
    prose = [
        ("header H28 lead", "+0.021", q3["P5"]["lead"]["delta"]), ("header H28 low", "-0.027", q3["P5"]["lead"]["interval"][0]),
        ("header H28 high", "0.062", q3["P5"]["lead"]["interval"][1]),
        ("answer 1 smallest change", "-0.016", q1["P5"]["28"]["round1"]["change"]),
        ("answer 1 largest change", "+0.006", q1["P5"]["27"]["round1"]["change"]),
        ("answer 2 seed 28", "+0.041", q2["P5"]["28"]["round1"]["delta"]), ("answer 2 seed 29", "+0.038", q2["P5"]["29"]["round1"]["delta"]),
        ("answer 2 seed 30", "+0.004", q2["P5"]["30"]["round1"]["delta"]), ("answer 2 seed 31", "+0.007", q2["P5"]["31"]["round1"]["delta"]),
        ("answer 2 seed 27", "-0.009", q2["P5"]["27"]["round1"]["delta"]),
        ("answer 3 share", "+0.027", share("P5", "CustomObstacles")["delta"]),
        ("answer 3 lead", "+0.021", q3["P5"]["lead"]["delta"]),
        ("answer 3 without", "-0.010", q3["P5"]["without_unit"]["F2D_CustomObstacles"]["delta"]),
        ("answer 3 P5 share low", "0.008", share("P5", "CustomObstacles")["interval"][0]),
        ("answer 3 P3 share low", "0.006", share("P3", "CustomObstacles")["interval"][0]),
        ("answer 3 min caption ratio without a unit", "1.93",
         min(r["caption"] for p in q3 for k, r in q3[p]["ratios"].items() if k != "all")),
        ("answer 4 P2 with P5 groups and units", "+0.003", M["restrict"]["ladder"]["P2"]["c"]["delta"]),
        ("answer 4 low", "-0.033", M["restrict"]["ladder"]["P2"]["c"]["interval"][0]),
        ("answer 4 high", "0.047", M["restrict"]["ladder"]["P2"]["c"]["interval"][1]),
        ("Q2 seed 29 P3 low (-0.0001)", "-0.0001", q2["P3"]["29"]["round1"]["interval"][0]),
        ("Q3 note Animals read.py median", "0.175",
         json.loads((REPO / "results/h28/read-s27-31.json").read_text())["rows"]["caption"]["per_unit"]["h28:F2D_Animals"]),
        ("Q3 note Animals median run", "0.196", share("P5", "Animals")["caption_on_unit"]),
        ("Q3 carrier P5 caption ratio without", "2.09", q3["P5"]["ratios"]["F2D_CustomObstacles"]["caption"]),
        ("Q3 carrier P3 caption ratio without", "2.10", q3["P3"]["ratios"]["F2D_CustomObstacles"]["caption"]),
        ("Q3 carrier P2 caption ratio without", "1.93", q3["P2"]["ratios"]["F2D_CustomObstacles"]["caption"]),
        ("Q3 P3 PedestriansOnRoad ratio without", "2.11", q3["P3"]["ratios"]["F2D_PedestriansOnRoad"]["caption"]),
        ("Q3 concern 320 P5", "2.36", q3["P5"]["ratios"]["F2D_PedestriansOnRoad"]["caption"]),
        ("Q3 concern 320 P2", "2.28", q3["P2"]["ratios"]["F2D_PedestriansOnRoad"]["caption"]),
        ("Q3 PedestriansOnRoad share P5", "+0.002", share("P5", "PedestriansOnRoad")["delta"]),
        ("Q3 PedestriansOnRoad share P3", "+0.015", share("P3", "PedestriansOnRoad")["delta"]),
        ("Q3 PedestriansOnRoad share P2", "+0.001", share("P2", "PedestriansOnRoad")["delta"]),
        ("Q3 P3 FullyBlocked share low", "-0.127", share("P3", "FullyBlocked")["interval"][0]),
        ("Q3 P3 FullyBlocked share high", "0.064", share("P3", "FullyBlocked")["interval"][1]),
        ("Q3 P2 FullyBlocked share low", "0.001", share("P2", "FullyBlocked")["interval"][0]),
        ("Q3 P2 FullyBlocked share high", "0.047", share("P2", "FullyBlocked")["interval"][1]),
        ("S1 dropping 29 on P3", "-0.004", q1["P3"]["29"]["round1"]["change"]),
        ("S1 seed 29 under P3 groups", "+0.066", q2["P3"]["29"]["round1"]["delta"]),
        ("S2 dropping 30", "-0.001", q1["P5"]["30"]["round1"]["change"]),
        ("S2 dropping 31", "+0.003", q1["P5"]["31"]["round1"]["change"]),
        ("S2 largest drop seed 28", "-0.016", q1["P5"]["28"]["round1"]["change"]),
        ("S3 dropping 29 on P5", "-0.002", q1["P5"]["29"]["round1"]["change"]),
        ("S3 largest lift seed 27", "+0.006", q1["P5"]["27"]["round1"]["change"]),
        ("closing P3 lead", "+0.051", q3["P3"]["lead"]["delta"]), ("closing P2 lead", "+0.056", q3["P2"]["lead"]["delta"]),
        ("MC P2 round 2 low", "0.002", q3["P2"]["round2_lead"]["interval"][0]),
        ("MC PedestrianCrowd P5 high", "0.000", share("P5", "PedestrianCrowd")["interval"][1]),
        ("MC PedestriansOnRoad P3 low", "-0.002", share("P3", "PedestriansOnRoad")["interval"][0]),
        ("MC P2 without FullyBlocked low", "-0.002", q3["P2"]["without_unit"]["F2D_FullyBlocked"]["interval"][0]),
        ("MC ladder (b) 30 + 31 low", "-0.003", M["restrict"]["ladder"]["P2"]["b"]["interval"][0]),
        ("MC P5 without 27 round 2 low", "-0.008", q1["P5"]["27"]["round2"]["interval"][0]),
    ]
    for label, printed, value in prose:
        check("text: " + label, printed, value, "end" if "low" in label or "high" in label else "point")
    custom = sum(M["failing_slice_routes"]["F2D_CustomObstacles"].values())
    rows.append(("text: CustomObstacles failing routes (44)", "44", str(custom), 0, custom != 44, False))
    fully = sum(M["failing_slice_routes"]["F2D_FullyBlocked"][s] for s in ("27", "28", "29"))
    rows.append(("text: FullyBlocked failing routes on P3 (10)", "10", str(fully), 0, fully != 10, False))


def main() -> None:
    section1()
    section2()
    section3()
    section4()
    text_numbers()
    flagged = [r for r in rows if r[4]]
    rounding = [r for r in rows if r[5] and not r[4]]
    numeric = [r for r in rows if isinstance(r[2], float)]
    print(f"cells compared: {len(rows)} ({len(numeric)} numeric); off by more than the tolerance: {len(flagged)}; "
          f"not the correct rounding (within tolerance): {len(rounding)}")
    print(f"largest numeric difference: {max(r[3] for r in numeric):.5f} ({max(numeric, key=lambda r: r[3])[0]})")
    for label, printed, value, diff, over, bad_round in rows:
        mark = "OFF" if over else "rounding" if bad_round else "ok"
        shown = f"{value:+.5f}" if isinstance(value, float) else value
        print(f"{mark:8s} {label}: printed {printed}, recount {shown}" + (f", diff {diff:.5f}" if isinstance(value, float) else ""))


if __name__ == "__main__":
    main()
