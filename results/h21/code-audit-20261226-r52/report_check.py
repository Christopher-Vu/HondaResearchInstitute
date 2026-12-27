"""Code audit r52: every table cell of D58's report.md rebuilt from the recount (seed 58), and its prose numbers checked.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261226-r52/report_check.py > .../report_check.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REPORT = (REPO / "results/h21/d58-size-null-per-unit/report.md").read_text().splitlines()
MINE = json.loads((HERE / "recount-seed58.json").read_text())
SPLITS, READ = MINE["splits"], MINE["readings"]
NAMES = {"caption": "caption", "B3-behaviour": "B3_behaviour", "B3-infraction": "B3_infraction", "m23": "m23",
         "m40": "m40", "j09": "j09", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
TABLES = {"### H28 (": "H28", "### H21b, primary": "H21b", "### H21b, named": "H21b_named", "### H27, two-seed": "H27",
          "### H27, three-seed": "H27_three_seed"}
ROW_FIELDS = {"margin M_D": "M_D", "A, mean split": "A", "S, skew": "S", "E, stream": "E", "B, median split": "B",
              "R = M_D - B": "R"}
results = {"checked": 0, "failed": []}


def check(where: str, printed: str, expected: str) -> None:
    results["checked"] += 1
    if printed.strip() != expected.strip():
        results["failed"].append(f"{where}: printed {printed.strip()!r}, recount gives {expected.strip()!r}")


def short(u: str) -> str:
    return u.removeprefix("F2D_")


def carriers_text(r: dict) -> str:
    c = r["carriers"]
    text = ", ".join(f"{short(u)} {r['shares'][u]:.2f}" for u in c["units"])
    return text + (" (edge)" if c["edge"] or c["edge_before"] else "")


def unit_cell(cell: str, row: str, unit: str) -> str:
    s, r = SPLITS[cell][row]["rank_averaged"], READ[cell][row]["rank_averaged"]
    part = f"({s['units'][unit]['a']:+.3f})"
    if not r["read"]:
        return part
    share = f"{r['shares'][unit]:+.2f}"
    return f"{'**' + share + '**' if unit in r['carriers']['units'] else share} {part}"


def median_word(cell: str, row: str) -> str:
    r = READ[cell][row]["rank_averaged"]
    if not r["read"] or not r["median"]["read"]:
        return "not read"
    return "agrees" if r["median"]["agrees_as_list"] else "differs"


def tables() -> None:
    cell, columns = None, None
    for i, line in enumerate(REPORT, 1):
        for head, name in TABLES.items():
            if line.startswith(head):
                cell, columns = name, None
        if cell is None or not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if parts[0] == "unit":
            columns = [NAMES[p] for p in parts[1:]]
            continue
        if columns is None or set(parts[0]) <= {"-", ":"}:
            continue
        label, values = parts[0], parts[1:]
        for row, printed in zip(columns, values):
            where = f"report.md:{i} {cell} {row} {label}"
            if label in ROW_FIELDS:
                check(where, printed, f"{SPLITS[cell][row]['rank_averaged'][ROW_FIELDS[label]]:+.4f}")
            elif label == "median split":
                check(where, printed, median_word(cell, row))
            elif label == "top-10 carriers (secondary)":
                r = READ[cell][row]["top10"]
                check(where, printed, carriers_text(r) if r["read"] else "not read")
            else:
                check(where, printed, unit_cell(cell, row, "F2D_" + label))
        if label == "top-10 carriers (secondary)":
            cell = None


def contrasts() -> None:
    names = {"H28 caption minus B3-behaviour": ("H28", "caption", "B3_behaviour"),
             "H28 caption minus B3-infraction": ("H28", "caption", "B3_infraction"),
             "H21b m23 minus B3-behaviour, primary": ("H21b", "m23", "B3_behaviour"),
             "H21b m23 minus B3-behaviour, named": ("H21b_named", "m23", "B3_behaviour"),
             "H27 m23 minus B3-behaviour": ("H27", "m23", "B3_behaviour"),
             "H27 three-seed m23 minus B3-behaviour": ("H27_three_seed", "m23", "B3_behaviour")}
    d = {"H28": ("d55-h28-rival-size-null", lambda x, r: x["comparison"][r]["rank_averaged"]["difference"]),
         "H21b": ("d56-h21b-size-null", lambda x, r: x["comparison"]["primary"]["rank_averaged"]["difference"]),
         "H21b_named": ("d56-h21b-size-null", lambda x, r: x["comparison"]["named"]["rank_averaged"]["difference"]),
         "H27": ("d57-h27-size-null", lambda x, r: x["pools"]["two_seed"]["comparison"]["rank_averaged"]["difference"]),
         "H27_three_seed": ("d57-h27-size-null",
                            lambda x, r: x["pools"]["three_seed"]["comparison"]["rank_averaged"]["difference"])}
    for i, line in enumerate(REPORT, 1):
        parts = [p.strip() for p in line.strip("|").split("|")]
        if parts[0] not in names:
            continue
        cell, first, second = names[parts[0]]
        one, two = SPLITS[cell][first]["rank_averaged"]["units"], SPLITS[cell][second]["rank_averaged"]["units"]
        delta = {short(u): one[u]["a"] - two[u]["a"] for u in one}
        check(f"report.md:{i} {parts[0]} mean", parts[1], f"{np.mean(list(delta.values())):+.4f}")
        folder, get = d[cell]
        committed = get(json.loads((REPO / "results/h21" / folder / "results.json").read_text()), second)
        check(f"report.md:{i} {parts[0]} committed d", parts[2], f"{committed:+.4f}")
        listed = [x.rsplit(" ", 1) for x in parts[3].split(", ")]
        ranked = sorted(delta, key=lambda u: -abs(delta[u]))[:len(listed)]
        check(f"report.md:{i} {parts[0]} largest units in order", " ".join(u for u, _ in listed), " ".join(ranked))
        for u, v in listed:
            check(f"report.md:{i} {parts[0]} {u}", v, f"{delta[u]:+.3f}")


def share(cell: str, row: str, unit: str, metric: str = "rank_averaged") -> float:
    return READ[cell][row][metric]["shares"]["F2D_" + unit]


def prose() -> None:
    """(line, printed, value, format): the prose numbers, each against the recount field it names."""
    ra = lambda c, r, k: SPLITS[c][r]["rank_averaged"][k]  # noqa: E731
    delta = lambda c, a, b, u: SPLITS[c][a]["rank_averaged"]["units"]["F2D_" + u]["a"] - \
        SPLITS[c][b]["rank_averaged"]["units"]["F2D_" + u]["a"]  # noqa: E731
    q1 = MINE["answers"]["Q1"]
    primary = [(c, r) for c in ("H28", "H21b", "H27") for r in SPLITS[c]]
    rs = [ra(c, r, "R") for c, r in primary]
    rt = [SPLITS[c][r]["top10"]["R"] for c, r in primary]
    s_all = [ra(c, r, "S") for c in SPLITS for r in SPLITS[c]]
    gate = MINE["gate"]
    items = [
        (12, "0.44", share("H21b", "m23", "PedestriansOnRoad"), ".2f"), (13, "0.31", share("H21b", "m23", "RightConstruction"), ".2f"),
        (13, "0.05", share("H21b", "m23", "CustomObstacles"), ".2f"), (14, "0.48", q1["H21b"]["named_sum"], ".2f"),
        (15, "0.48", share("H21b_named", "m23", "Wall"), ".2f"), (15, "0.47", share("H21b_named", "m23", "PedestriansOnRoad"), ".2f"),
        (16, "0.05", share("H21b_named", "m23", "CustomObstacles"), ".2f"),
        (17, "0.46", share("H27", "m23", "ConstructionPedestrian"), ".2f"), (17, "0.36", share("H27", "m23", "BadParking"), ".2f"),
        (17, "-0.06", share("H27", "m23", "PedestriansOnRoad"), ".2f"), (17, "0.10", share("H27", "m23", "CustomObstacles"), ".2f"),
        (18, "0.80", share("H27_three_seed", "m23", "PedestriansOnRoad"), ".2f"),
        (19, "0.36", share("H28", "caption", "CustomObstacles"), ".2f"), (20, "0.21", 1.5 / 7, ".2f"),
        (20, "0.20", share("H28", "caption", "PedestriansOnRoad"), ".2f"),
        (21, "+0.031", delta("H28", "caption", "B3_behaviour", "CustomObstacles") / 7, "+.3f"),
        (21, "+0.219", delta("H28", "caption", "B3_behaviour", "CustomObstacles"), "+.3f"),
        (22, "+0.018", ra("H28", "caption", "A") - ra("H28", "B3_behaviour", "A"), "+.3f"),
        (23, "0.15", share("H28", "caption", "CustomObstacles", "top10"), ".2f"),
        (29, "+0.063", delta("H27", "m23", "B3_behaviour", "ConstructionPedestrian"), "+.3f"),
        (29, "-0.027", delta("H27", "m23", "B3_behaviour", "PedestriansOnRoad"), "+.3f"),
        (50, "204", gate["G1"]["values"], "d"), (51, "0.0", gate["G1"]["largest"], ".1f"),
        (52, "0.00035", gate["G2"]["largest_E"]["rank_averaged"], ".5f"), (52, "0.00048", gate["G2"]["largest_E"]["top10"], ".5f"),
        (53, "0.00037", max(gate["G2"]["largest_mu"].values()), ".5f"),
        (54, "0.00065", gate["G2"]["largest"]["difference"], ".5f"), (54, "0.00145", gate["G2"]["largest"]["bound"], ".5f"),
        (54, "258", gate["G2"]["values"], "d"),
        (58, "15", len(primary), "d"), (58, "-0.0075", min(rs), "+.4f"), (58, "-0.0007", max(rs), "+.4f"),
        (59, "13", sum(abs(x) > 0.001 for x in rs), "d"), (59, "-0.0147", min(rt), "+.4f"), (59, "-0.0014", max(rt), "+.4f"),
        (59, "15", sum(abs(x) > 0.001 for x in rt), "d"),
        (61, "+0.0001", min(s_all), "+.4f"), (61, "+0.0029", max(s_all), "+.4f"),
        (90, "0.216", share("H28", "B3_behaviour", "Animals"), ".3f"), (90, "0.214", 1.5 / 7, ".3f"),
        (111, "0.501", share("H21b", "m40", "RightConstruction"), ".3f"), (111, "0.252", share("H21b", "j09", "BadParking"), ".3f"),
        (111, "0.252", share("H21b", "j09", "Animals"), ".3f"), (129, "0.0073", ra("H21b_named", "B3_behaviour", "A"), ".4f"),
        (151, "0.510", READ["H27"]["j09"]["rank_averaged"]["carriers"]["sum"], ".3f"),
        (151, "0.22", share("H27", "m23", "FullyBlocked"), ".2f"), (151, "0.213", share("H27", "B3_behaviour", "ConstructionPedestrian"), ".3f"),
        (152, "0.21", share("H27", "B3_infraction", "Animals"), ".2f"),
        (172, "0.501", share("H27_three_seed", "m40", "BadParking"), ".3f"),
        (193, "0.48", q1["H21b"]["named_sum"], ".2f"), (193, "0.018", 0.5 - q1["H21b"]["named_sum"], ".3f"),
        (219, "0.365", share("H28", "caption", "CustomObstacles"), ".3f"), (219, "0.195", share("H28", "caption", "PedestriansOnRoad"), ".3f"),
        (219, "0.248", share("H28", "B3_behaviour", "PedestrianCrowd"), ".3f"),
        (219, "0.228", share("H28", "B3_behaviour", "PedestriansOnRoad"), ".3f"),
        (219, "0.216", share("H28", "B3_behaviour", "Animals"), ".3f"),
        (219, "0.323", share("H28", "B3_infraction", "CustomObstacles"), ".3f"),
        (219, "0.257", share("H28", "B3_infraction", "PedestriansOnRoad"), ".3f"),
        (219, "-0.0009", ra("H28", "caption", "R"), "+.4f"), (219, "-0.0023", ra("H28", "B3_behaviour", "R"), "+.4f"),
        (219, "-0.0023", ra("H28", "B3_infraction", "R"), "+.4f"),
        (219, "+0.219", delta("H28", "caption", "B3_behaviour", "CustomObstacles"), "+.3f"),
        (232, "0.44", share("H21b", "m23", "PedestriansOnRoad"), ".2f"), (232, "0.31", share("H21b", "m23", "RightConstruction"), ".2f"),
        (233, "0.48", share("H21b_named", "m23", "Wall"), ".2f"), (233, "0.47", share("H21b_named", "m23", "PedestriansOnRoad"), ".2f"),
        (233, "0.46", share("H27", "m23", "ConstructionPedestrian"), ".2f"),
        (234, "0.36", share("H27", "m23", "BadParking"), ".2f"), (234, "-0.06", share("H27", "m23", "PedestriansOnRoad"), ".2f"),
        (234, "0.10", share("H27", "m23", "CustomObstacles"), ".2f"),
        (234, "0.36", share("H28", "caption", "CustomObstacles"), ".2f"),
    ]
    for line, printed, value, fmt in items:
        text = REPORT[line - 1]
        found = printed in text or printed.lstrip("+") in text
        expected = format(value, fmt)
        check(f"report.md:{line} prose {printed} on its line", "found" if found else "not found", "found")
        check(f"report.md:{line} prose {printed}", printed.lstrip("+"), expected.lstrip("+"))
    for line, words in ((24, ("different carriers",)), (25, ("a shared carrier",)), (14, ("the named units do not carry it",)),
                        (15, ("PedestriansOnRoad and the route-L8 units together carry it",)),
                        (18, ("PedestriansOnRoad carries m23's margin",)),
                        (19, ("CustomObstacles holds a large part of the caption row's margin",))):
        for w in words:
            check(f"report.md:{line} word {w!r}",
                  "present" if w.lower() in " ".join(REPORT[line - 2:line + 1]).lower() else "absent", "present")
    a = MINE["answers"]
    expected_words = {
        "Q1 H21b": a["Q1"]["H21b"]["word"] == "the named units do not carry it",
        "Q1 H21b_named": a["Q1"]["H21b_named"]["word"] == "PedestriansOnRoad and the route-L8 units together carry it",
        "Q1 H27": a["Q1"]["H27"]["word"] == "the named units do not carry it",
        "Q1 H27_three_seed": a["Q1"]["H27_three_seed"]["word"] == "PedestriansOnRoad carries m23's margin",
        "Q2": a["Q2"]["word"] == "holds a large part",
        "Q3 m23, m40, B3-behaviour": all(a["Q3"][r]["word"] == "different carriers" for r in ("m23", "m40", "B3_behaviour")),
        "Q3 B3-infraction, j09": all(a["Q3"][r]["word"] == "a shared carrier" for r in ("B3_infraction", "j09")),
        "Q3 B3-infraction shared CustomObstacles": all("F2D_CustomObstacles" in v for v in a["Q3"]["B3_infraction"]["cells"].values()),
        "Q3 j09 shared Animals": all("F2D_Animals" in v for v in a["Q3"]["j09"]["cells"].values()),
        "Observation: H27 m23 and B3-behaviour same carriers": set(READ["H27"]["m23"]["rank_averaged"]["carriers"]["units"]) ==
        set(READ["H27"]["B3_behaviour"]["rank_averaged"]["carriers"]["units"]) == {"F2D_ConstructionPedestrian", "F2D_BadParking"},
        "Observation: H28 caption and B3-infraction same carriers": set(READ["H28"]["caption"]["rank_averaged"]["carriers"]["units"]) ==
        set(READ["H28"]["B3_infraction"]["rank_averaged"]["carriers"]["units"]) == {"F2D_CustomObstacles", "F2D_PedestriansOnRoad"},
        "Top-10: caption carried by Animals and PedestriansOnRoad": set(READ["H28"]["caption"]["top10"]["carriers"]["units"]) ==
        {"F2D_Animals", "F2D_PedestriansOnRoad"},
    }
    for name, ok in expected_words.items():
        check(f"answer word {name}", "holds" if ok else "does not hold", "holds")


def main() -> None:
    tables()
    contrasts()
    prose()
    print(f"report.md checks: {results['checked']}, mismatches {len(results['failed'])}")
    for f in results["failed"]:
        print("  ", f)


if __name__ == "__main__":
    main()
