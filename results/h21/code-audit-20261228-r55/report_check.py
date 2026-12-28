"""Code audit r55: every table row of D61's and D62's reports, rebuilt from their results.json and looked up in the report as printed.

    /opt/miniconda3/bin/python results/h21/code-audit-20261228-r55/report_check.py > results/h21/code-audit-20261228-r55/report_check.txt
"""
import json
import re
from pathlib import Path

H21 = Path(__file__).resolve().parents[1]
STORED, MAIN = "as stored", "0.95 and 2"


def missing(name: str, rows: list, text: str) -> None:
    lines = {re.sub(r"[*`]", "", line) for line in text.splitlines()}
    lost = [row for row in rows if not any(line.startswith(row) for line in lines)]
    print(f"{name}: {len(rows) - len(lost)} of {len(rows)} rows as printed")
    for row in lost:
        print(f"  not found: {row}")


def d61() -> None:
    folder = H21 / "d61-d-interval-coverage"
    cells, text = json.loads((folder / "results.json").read_text())["cells"], (folder / "report.md").read_text()
    d60 = json.loads((H21 / "d60-margin-d-interval/results.json").read_text())["pools"]
    rows = []
    for pool, label in (("h21b", "H21b"), ("two_seed", "H27 two-seed")):
        for rival in ("B3_behaviour", "B3_infraction"):
            for level, shown in (("route", "route"), ("any", "collapsed")):
                for metric, name in (("rank_averaged", "rank-averaged"), ("top10", "top-10")):
                    c, there = cells[pool][rival][level][metric], d60[pool]["cells"][level][metric]["contrasts"][rival]["d"]
                    headline = " (headline)" if (rival, level, metric) == ("B3_behaviour", "route", "rank_averaged") else ""
                    cov, w = c["coverage"], c["width"]
                    rows.append(f"| {label}, {rival.replace('_', '-')}, {shown}, {name}{headline} | {cov['count']}, {cov['share']:.4f} [{cov['interval'][0]:.4f}, "
                                f"{cov['interval'][1]:.4f}] | {c['word']} | {c['left_miss']['count']} | {c['right_miss']['count']} | {w['mean']:.4f} ({there['width']:.4f}; "
                                f"{w['mean'] / there['width']:.3f}) | {there['word'].replace('interval ', '')} |")
    missing("D61, every cell", rows, text)


def number(x: float) -> str:
    return "0.000" if abs(x) < 0.0005 else f"{x:+.3f}"


def lead(cell: dict) -> str:
    low, high = (f"{0.0 if abs(x) < 0.0005 else x:.3f}" for x in cell["interval"])
    return f"{number(cell['point'])} [{low}, {high}]"


def d62() -> None:
    folder = H21 / "d62-wasted-list-places"
    pools, text = json.loads((folder / "results.json").read_text())["pools"], (folder / "report.md").read_text()
    names = {"h21b": "H21b (dev)", "s27_28": "27, 28", "s27_29": "27 to 29", "s30_31": "30, 31", "s27_31": "27 to 31"}
    shown = {"m23": "m23", "m40": "m40", "B3_infraction": "B3-infraction", "caption": "captions"}
    pick = lambda key, rival, metric="rank_averaged", units="primary": {c["row"]: c for c in pools[key]["cells"]  # noqa: E731
                                                                       if (c["rival"], c["metric"], c["units"]) == (rival, metric, units)}
    main, second, over, top = [], [], [], []
    for key, name in names.items():
        for row, c in pick(key, "B3_behaviour").items():
            at = c["leads"]
            shift = at[MAIN]["shift"]
            if row == "caption_round2":
                second.append(f"| {name} | {lead(at[STORED])} | {lead(at[MAIN])} | {lead(shift)} {shift['word']} | {c['word']}")
                continue
            main.append(f"| {name} | {shown[row]} | {lead(at[STORED])} | {lead(at[MAIN])} | {lead(shift)} | {shift['word']} | {c['word']} | "
                        f"{lead(at['0.80 and 2'])} | {lead(at['near copies only'])} | {lead(at['one-route only'])} |")
        for row, c in pick(key, "B3_infraction").items():
            at = c["leads"]
            if row in shown:
                same = at[MAIN]["shift"]["word"] == "same"
                over.append(f"| {name} | {shown[row]} | {lead(at[STORED])} | {'the same | 0.000' if same else lead(at[MAIN]) + ' | ' + lead(at[MAIN]['shift'])} | "
                            f"{at[MAIN]['shift']['word']} | {c['word']}")
        by_row = pick(key, "B3_behaviour", "top10")
        for rule, label in ((STORED, f"{name.replace(' (dev)', '')}, as stored"), (MAIN, "Under the rule")):
            gained = {r: " gained" if rule == MAIN and c["word"] == "gained" else "" for r, c in by_row.items()}
            top.append(f"| {label} | " + " | ".join(lead(c["leads"][rule]) + gained[r] for r, c in by_row.items()) + " |")
    missing("D62 section 2, main table", main, text)
    missing("D62 section 2, second descriptions", second, text)
    missing("D62 section 3", over, text)
    missing("D62 section 4, top-10", top, text)
    changed = [(key, c["row"], c["rival"], c["word"]) for key in names for rival in ("B3_behaviour", "B3_infraction") for c in pick(key, rival).values() if c["word"] != "kept"]
    print(f"D62 words that change, locked metric, primary units: {changed}")
    h28 = [c["leads"][rule] for row, c in pick("s27_31", "B3_behaviour").items() if row.startswith("caption") for rule in c["leads"]]
    print(f"H28's primary pool, both description sets, minus B3-behaviour: {sum(x['word'] == 'includes 0' for x in h28)} of {len(h28)} leads include 0")


if __name__ == "__main__":
    d61()
    d62()
