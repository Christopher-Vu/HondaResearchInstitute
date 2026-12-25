"""Code audit r43: compare the recount (score.json) with D50's results.json and lopo.csv, leaf by leaf.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r43/compare_r43.py > results/h21/code-audit-20261225-r43/compare.txt
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D50 = HERE.parents[0] / "d50-h28-pair-influence"
TOL = 1e-4
# fields that are labels of the run, not results, or that compare two code objects of D50 and D48
NOT_RECOUNTED = {"protocol", "protocol_commit", "label", "reading", "seconds", "gate/tolerance",
                 "gate/keep_rows_equal_d48_jackknife"}


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}" if path else str(k))
    elif isinstance(x, list) and any(isinstance(v, (dict, list)) for v in x):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def lookup(tree, path: str):
    for part in path.split("/"):
        tree = tree[int(part)] if isinstance(tree, list) else tree[part]
    return tree


def is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def compare_results(theirs: dict, mine: dict) -> dict:
    numbers, others, missing, skipped, worst, over, unequal = 0, 0, [], 0, 0.0, [], []
    for path, value in leaves(theirs):
        if path in NOT_RECOUNTED or path.split("/")[0] in NOT_RECOUNTED:
            skipped += 1
            continue
        try:
            found = lookup(mine, path)
        except (KeyError, IndexError):
            missing.append(path)
            continue
        if is_number(value) and is_number(found):
            numbers += 1
            diff = abs(value - found)
            worst = max(worst, diff)
            if diff > TOL:
                over.append((path, value, found))
        else:
            others += 1
            if value != found:
                unequal.append((path, value, found))
    return {"numbers": numbers, "largest": worst, "over_tolerance": over, "others": others, "unequal": unequal,
            "missing": missing, "skipped": skipped}


def compare_lopo(mine: dict) -> dict:
    stored = {(r["reading"], r["quantity"], r["pair"]): r for r in csv.DictReader(open(D50 / "lopo.csv"))}
    recount = {(r[0], r[1], r[2]): r[3:] for r in mine["lopo"]}
    worst, over, cells = 0.0, [], 0
    for key, row in stored.items():
        for name, value in zip(("full", "without", "delta"), recount[key]):
            cells += 1
            diff = abs(float(row[name]) - value)
            worst = max(worst, diff)
            if diff > TOL:
                over.append((key, name, row[name], value))
    return {"rows": len(stored), "rows_recounted": len(recount), "same_keys": set(stored) == set(recount),
            "cells": cells, "largest": worst, "over_tolerance": over}


def rounds_to(printed: str, value: float) -> bool:
    """A printed number holds if the recount, rounded as printed, gives it (half a unit in the last place)."""
    places = len(printed.split(".")[1]) if "." in printed else 0
    return abs(float(printed) - value) <= 0.5 * 10 ** -places + 1e-12


def claims(s: dict) -> list[tuple]:
    """(report.md line, claim, printed, recount). A printed string is checked by rounding; anything else by equality."""
    kq, rq = (s["readings"][r]["quantities"] for r in ("keep", "restrict"))
    kb, ki, rb, ri = kq["Q_b"], kq["Q_i"], rq["Q_b"], rq["Q_i"]
    f, g, co, cor = s["facts"], s["gate"], s["readings"]["keep"]["customobstacles"], s["readings"]["restrict"]["customobstacles"]
    fp = s["failing_pairs"]
    split = kb["greedy"]["unit_scores"]
    steps = kb["greedy"]["steps"]
    fb_pairs = [p for p, c in fp.items() if "F2D_FullyBlocked" in c["failing_slice_units"]]
    co_pairs = list(co["pairs"])
    unit_change = {u: (split["without_set"]["caption"][u] - split["full"]["caption"][u])
                   - (split["without_set"]["B3_behaviour"][u] - split["full"]["B3_behaviour"][u]) for u in s["pool"]["units"]}
    ex4 = s["exhaustive"]["keep"]["4"]
    out = [
        (4, "Q_b without one pair, lowest", "+0.013", kb["without_spread"]["min"]),
        (4, "Q_b without one pair, highest", "+0.031", kb["without_spread"]["max"]),
        (5, "full Q_b", "+0.0208", kb["full"]),
        (5, "no single removal to <= 0, keep and restrict", [], kb["single_at_or_below_zero"] + rb["single_at_or_below_zero"]),
        (5, "top two pairs by shift", ["f2d-32", "f2d-31"], kb["top_k"]["sets"]["2"]["pairs"]),
        (5, "both are FullyBlocked pairs", True, all(p in fb_pairs for p in ("f2d-31", "f2d-32"))),
        (6, "they hold three quarters (share of the top two, 0.70 to 0.80)", True, 0.70 <= kb["top_k"]["shares"]["2"] <= 0.80),
        (6, "Q_b without both", "+0.0054", kb["top_k"]["sets"]["2"]["without"]),
        (7, "greedy set", ["f2d-32", "f2d-31", "f2d-33"], kb["greedy"]["set"]),
        (7, "Q_b without the greedy set", "-0.034", steps[-1]["value"]),
        (8, "FullyBlocked's pairs", ["f2d-30", "f2d-31", "f2d-32", "f2d-33"], fb_pairs),
        (8, "failing FullyBlocked slice routes in the greedy set, of all", [15, 17],
         [sum(f["fullyblocked_failing_slice_by_pair"][p] for p in kb["greedy"]["set"]),
          sum(f["fullyblocked_failing_slice_by_pair"].values())]),
        (8, "readings: same top pair, greedy set and description", True,
         all(s["agreement"]["Q_b"][k] for k in ("top_pair", "greedy_set", "outcome"))),
        (11, "most of step 3 comes from B3-behaviour (its share of the step's fall)", True,
         (steps[2]["rows"]["score:B3_behaviour"] - steps[1]["rows"]["score:B3_behaviour"]) / (steps[1]["value"] - steps[2]["value"]) > 0.5),
        (11, "B3-behaviour group 4: one failing FullyBlocked slice route of f2d-30 on seed 28", [["f2d-30", 28, True, ["F2D_FullyBlocked"]]],
         [[r["pair"], r["seed"], r["failed"], r["gaps"]] for r in f["b3_behaviour_small_groups"]["4"]]),
        (12, "FullyBlocked after the greedy set: only f2d-30's 2 routes", ["f2d-30", "f2d-30"], [r["pair"] for r in f["fullyblocked_after_greedy_left"]]),
        (13, "group 4 matches half of them (Jaccard)", "0.5", f["b3_fullyblocked_jaccard_by_group_after_greedy"][3]),
        (14, "B3-behaviour FullyBlocked, full", "0.062", split["full"]["B3_behaviour"]["F2D_FullyBlocked"]),
        (14, "B3-behaviour FullyBlocked, without the set", "0.358", split["without_set"]["B3_behaviour"]["F2D_FullyBlocked"]),
        (14, "caption FullyBlocked, full (median-run split)", "0.159", split["full"]["caption"]["F2D_FullyBlocked"]),
        (14, "caption FullyBlocked, without the set (median-run split)", "0.034", split["without_set"]["caption"]["F2D_FullyBlocked"]),
        (15, "FullyBlocked decides the sign (Q_b without the set, FullyBlocked's change left out, stays > 0)", True,
         steps[-1]["value"] - unit_change["F2D_FullyBlocked"] / 7 > 0),
        (17, "CustomObstacles pairs", 10, len(co_pairs)),
        (18, "of them hold Q_b up / down", [6, 4], [sum(c["Q_b"]["delta"] > 0 for c in co["pairs"].values()),
                                                  sum(c["Q_b"]["delta"] < 0 for c in co["pairs"].values())]),
        (18, "their ranks, lowest and highest", [7, 96], [min(c["Q_b"]["rank"] for c in co["pairs"].values()),
                                                          max(c["Q_b"]["rank"] for c in co["pairs"].values())]),
        (19, "Q_b without all ten", "+0.0005", co["joint_removal"]["Q_b"]["without"]),
        (19, "full Q_i", "-0.0002", ki["full"]),
        (20, "mirror set, a CustomObstacles pair", [["f2d-25"], True], [ki["greedy_mirror"]["set"], "f2d-25" in co_pairs]),
        (20, "Q_i without f2d-25", "+0.0061", ki["greedy_mirror"]["steps"][0]["value"]),
        (32, "routes, failing, pairs", [963, 315, 100], [s["pool"]["routes"], s["pool"]["failing"], s["pool"]["pairs"]]),
        (54, "h for Q_b", "0.0444", s["half_widths"]["Q_b"]), (54, "h for Q_i", "0.0373", s["half_widths"]["Q_i"]),
        (58, "gate: Q_b", "+0.020800", g["full"]["Q_b"]), (58, "gate: Q_i", "-0.000169", g["full"]["Q_i"]),
        (59, "gate: caption", "0.16750", g["full"]["score:caption"]),
        (59, "gate: B3-behaviour", "0.14670", g["full"]["score:B3_behaviour"]),
        (59, "gate: B3-infraction", "0.16767", g["full"]["score:B3_infraction"]),
        (59, "gate: recount's own largest difference from H28's read is below 1e-4", True, g["largest_difference"] < 1e-4),
        (61, "the readings' full pools differ by 0 (to 1e-15)", True, g["readings_largest_difference"] < 1e-15),
        (64, "layout", {"pairs": 100, "routes": 963, "failing": 315}, g["layout"]),
        (66, "D48 acceleration, Q_b", "-0.0150089", g["d48_acceleration"]["Q_b"]["recomputed"]),
        (66, "D48 acceleration, Q_i", "+0.0025060", g["d48_acceleration"]["Q_i"]["recomputed"]),
        (73, "pairs with a failing route; pairs that move Q_b, keep and restrict", [65, 65, 65],
         [len(fp), kb["moves"], rb["moves"]]),
        (73, "exactly those 65 move Q_b", True, {p for p, d in kb["delta"].items() if abs(d) > 1e-12} == set(fp)),
        (74, "keep: hold Q_b up / down", [40, 25], f["keep_q_b_up_down"]),
        (75, "restrict: hold Q_b up / down", [41, 24], f["restrict_q_b_up_down"]),
        (75, "lowest without one pair, and its pair", ["+0.0131", "f2d-32"], [kb["without_spread"]["min"], kb["without_spread"]["min_pair"]]),
        (76, "highest without one pair, and its pair", ["+0.0313", "f2d-94"], [kb["without_spread"]["max"], kb["without_spread"]["max_pair"]]),
        (76, "median without one pair", "+0.0208", kb["without_spread"]["median"]),
    ]
    table = {"f2d-32": ("+0.0077", "+0.0131", "+0.0055", "-0.0021", 8, {"F2D_FullyBlocked": 5}),
             "f2d-31": ("+0.0075", "+0.0133", "+0.0056", "-0.0019", 6, {"F2D_FullyBlocked": 5}),
             "f2d-12": ("+0.0036", "+0.0172", "-0.0029", "-0.0065", 4, {}),
             "f2d-90": ("+0.0032", "+0.0176", "+0.0010", "-0.0022", 3, {"F2D_RightConstruction": 3}),
             "f2d-11": ("+0.0029", "+0.0179", "-0.0005", "-0.0034", 10, {})}
    out.append((84, "top five pairs (keep), in order", list(table), [c["pair"] for c in kb["top"]]))
    for c in kb["top"]:
        printed = table[c["pair"]]
        out += [(84, f"{c['pair']} shift", printed[0], c["delta"]), (84, f"{c['pair']} Q_b without", printed[1], c["without"]),
                (84, f"{c['pair']} caption falls by", printed[2], c["row_shifts"]["caption"]),
                (84, f"{c['pair']} B3-behaviour falls by", printed[3], c["row_shifts"]["B3_behaviour"]),
                (84, f"{c['pair']} failing, failing slice units", [printed[4], printed[5]], [c["failing"], c["failing_slice_units"]])]
    out += [
        (90, "restrict top five", ["f2d-32", "f2d-31", "f2d-30", "f2d-12", "f2d-90"], [c["pair"] for c in rb["top"]]),
        (90, "f2d-30 restrict shift, failing routes", ["+0.0073", 2], [rb["delta"]["f2d-30"], fp["f2d-30"]["failing"]]),
        (91, "each FullyBlocked top pair lifts the caption and lowers B3-behaviour", True,
         all(c["row_shifts"]["caption"] > 0 > c["row_shifts"]["B3_behaviour"] for c in kb["top"][:2])),
        (92, "f2d-12 and f2d-11 lower B3-behaviour more than the caption row", True,
         all(c["row_shifts"]["B3_behaviour"] < c["row_shifts"]["caption"] < 0 for c in kb["top"] if c["pair"] in ("f2d-12", "f2d-11"))),
    ]
    bottom = {"f2d-94": ("-0.0105", {"F2D_RightConstruction": 4}), "f2d-69": ("-0.0065", {"F2D_PedestrianCrowd": 4}),
              "f2d-95": ("-0.0050", {}), "f2d-87": ("-0.0044", {"F2D_PedestriansOnRoad": 4}),
              "f2d-25": ("-0.0038", {"F2D_CustomObstacles": 4})}
    out += [(95, "bottom five, keep and restrict", [list(bottom)] * 2, [[c["pair"] for c in kb["bottom"]], [c["pair"] for c in rb["bottom"]]]),
            (95, "lead without f2d-94", "+0.0313", kb["bottom"][0]["without"])]
    for c in kb["bottom"]:
        out += [(96, f"{c['pair']} shift", bottom[c["pair"]][0], c["delta"]),
                (96, f"{c['pair']} units", bottom[c["pair"]][1], c["failing_slice_units"])]
    greedy_table = [("+0.0131", "0.1620", "0.1488"), ("+0.0054", "0.1605", "0.1551"), ("-0.0342", "0.1572", "0.1914")]
    out += [(103, "greedy step 0", ["+0.0208", "0.1675", "0.1467"], [kb["full"], g["full"]["score:caption"], g["full"]["score:B3_behaviour"]])]
    for i, (st, printed) in enumerate(zip(steps, greedy_table)):
        out.append((104 + i, f"greedy step {i + 1}", list(printed), [st["value"], st["rows"]["score:caption"], st["rows"]["score:B3_behaviour"]]))
    out += [
        (108, "greedy size, pairs with a failing route", [3, 65], [kb["greedy"]["size"], len(fp)]),
        (108, "description", "rests on a few pairs", kb["outcome"]),
        (109, "FullyBlocked failing slice routes by pair", {"f2d-30": 2, "f2d-31": 5, "f2d-32": 5, "f2d-33": 5},
         f["fullyblocked_failing_slice_by_pair"]),
        (111, "other six units: largest move of any row is at most 0.092", True, f["keep_greedy_other_units_largest_move"] <= 0.092),
        (112, "caption CustomObstacles, full (median-run split)", "0.352", split["full"]["caption"]["F2D_CustomObstacles"]),
        (112, "caption CustomObstacles, without the set (median-run split)", "0.444", split["without_set"]["caption"]["F2D_CustomObstacles"]),
    ]
    labels = {"keep": (["f2d-32", "f2d-31", "f2d-12"], ["+0.0131", "+0.0054", "+0.0010"], ["0.0077", "0.0154", "0.0198"],
                       ["0.37", "0.74", "0.95"]),
              "restrict": (["f2d-32", "f2d-31", "f2d-30"], ["+0.0131", "+0.0054", "+0.0104"], ["0.0077", "0.0154", "0.0104"],
                           ["0.37", "0.74", "0.50"])}
    for reading, (pairs, without, drops, shares) in labels.items():
        t = (kb if reading == "keep" else rb)["top_k"]
        line = 120 if reading == "keep" else 121
        out += [(line, f"{reading}: top 1, 2, 3", pairs, t["sets"]["3"]["pairs"]),
                (line, f"{reading}: Q_b without them", without, [t["sets"][k]["without"] for k in "123"]),
                (line, f"{reading}: joint drops", drops, [t["sets"][k]["drop"] for k in "123"]),
                (line, f"{reading}: h", "0.0444", t["h"]),
                (line, f"{reading}: labels", ["spread", "few-pair"], [t["half_width"], t["share_band"]]),
                (line, f"{reading}: shares", shares, [t["shares"][k] for k in "123"])]
    out += [
        (123, "the lead is less than half of h", True, kb["full"] < s["half_widths"]["Q_b"] / 2),
        (124, "a drop above h needs Q_b below", "-0.0236", kb["full"] - s["half_widths"]["Q_b"]),
        (125, "no ranked top-k set gets there (keep and restrict)", True,
         all(t["sets"][k]["drop"] <= s["half_widths"]["Q_b"] for t in (kb["top_k"], rb["top_k"]) for k in "123")),
        (125, "greedy drop", "0.055", kb["full"] - steps[-1]["value"]),
        (126, "f2d-33 alone: shift and rank", ["-0.0013", 91], [kb["delta"]["f2d-33"], kb["rank"]["f2d-33"]]),
        (127, "top two hold (per cent)", "74", 100 * kb["top_k"]["shares"]["2"]),
        (128, "restrict: adding f2d-30 raises the lead from +0.0054 to +0.0104", True,
         rb["top_k"]["sets"]["3"]["without"] > rb["top_k"]["sets"]["2"]["without"]),
        (129, "drop_2 > h >= drop_3 does not happen (both quantities, both readings)", False,
         any(q["top_k"]["d30_code_differs"] for q in (kb, ki, rb, ri))),
        (134, "Q_i: greedy size, labels", [0, "no lead", "no lead"], [ki["greedy"]["size"], ki["top_k"]["half_width"], ki["top_k"]["share_band"]]),
        (135, "Q_i single removals at or below zero / above", [78, 22], [len(ki["single_at_or_below_zero"]), ki["single_above_zero"]]),
        (136, "Q_i mirror size and pair", [1, ["f2d-25"]], [ki["greedy_mirror"]["size"], ki["greedy_mirror"]["set"]]),
        (137, "Q_i: pairs that hold it up most", ["f2d-31", "f2d-11", "f2d-32", "f2d-13", "f2d-12"], [c["pair"] for c in ki["top"]]),
        (137, "Q_i: f2d-31's shift", "+0.0088", ki["top"][0]["delta"]),
        (138, "Q_i: pairs that hold it down most", ["f2d-25", "f2d-94", "f2d-87", "f2d-33", "f2d-26"], [c["pair"] for c in ki["bottom"]]),
        (138, "Q_i: f2d-25's shift", "-0.0063", ki["bottom"][0]["delta"]),
        (139, "the readings agree on every Q_i value to 1e-12", True, f["q_i_readings_largest_difference"] <= 1e-12),
        (144, "CustomObstacles failing slice routes, pairs", [44, 10],
         [sum(c["failing_slice_units"][r"F2D_CustomObstacles"] for c in co["pairs"].values()), len(co_pairs)]),
    ]
    co_table = {"f2d-20": (8, 5, "+0.0020", 10, "-0.0031", 93), "f2d-21": (6, 5, "+0.0022", 7, "+0.0002", 34),
                "f2d-22": (9, 5, "-0.0010", 87, "-0.0020", 91), "f2d-23": (6, 5, "+0.0021", 9, "+0.0001", 36),
                "f2d-24": (9, 5, "-0.0017", 92, "-0.0024", 92), "f2d-25": (8, 4, "-0.0038", 96, "-0.0063", 100),
                "f2d-26": (6, 4, "-0.0023", 93, "-0.0038", 96), "f2d-27": (5, 5, "+0.0019", 11, "+0.0000", 38),
                "f2d-28": (4, 2, "+0.0010", 16, "+0.0015", 12), "f2d-29": (4, 4, "+0.0001", 39, "-0.0002", 81)}
    out.append((148, "CustomObstacles pairs", list(co_table), co_pairs))
    for p, (fail, slice_, qb, rk, qi, rki) in co_table.items():
        c = co["pairs"][p]
        out += [(148, f"{p}: failing, CustomObstacles slice, ranks", [fail, slice_, rk, rki],
                 [c["failing"], c["failing_slice_units"]["F2D_CustomObstacles"], c["Q_b"]["rank"], c["Q_i"]["rank"]]),
                (148, f"{p}: Q_b shift", qb, c["Q_b"]["delta"]), (148, f"{p}: Q_i shift", qi, c["Q_i"]["delta"])]
    j = co["joint_removal"]
    out += [
        (158, "all ten removed: Q_b, Q_i", ["+0.0005", "+0.0117"], [j["Q_b"]["without"], j["Q_i"]["without"]]),
        (160, "restrict ranks of f2d-20, 21, 23, 27, 28, 29", [11, 8, 10, 12, 17, 41],
         [cor["pairs"][p]["Q_b"]["rank"] for p in ("f2d-20", "f2d-21", "f2d-23", "f2d-27", "f2d-28", "f2d-29")]),
        (161, "f2d-28's restrict shift", "+0.0012", rb["delta"]["f2d-28"]),
        (162, "all ten removed: caption, B3-behaviour, B3-infraction (full then without)",
         ["0.1675", "0.1407", "0.1467", "0.1402", "0.1677", "0.1290"],
         [j[k][w] for k in ("score:caption", "score:B3_behaviour", "score:B3_infraction") for w in ("full", "without")]),
        (164, "all ten removed: CustomObstacles scores 0 for every row", True,
         all(v["F2D_CustomObstacles"] == 0 for v in s["after_customobstacles_removal"].values())),
        (170, "single removals where the readings differ", ["f2d-28", "f2d-30", "f2d-57"], sorted(f["q_b_readings_differ"])),
        (171, "B3-behaviour group sizes", [288, 27, 26, 1, 240, 46, 2, 1, 1, 137], f["b3_behaviour_group_sizes"]),
        (172, "groups 4, 8, 9: single routes of f2d-30, f2d-57, f2d-28", [["f2d-30"], ["f2d-57"], ["f2d-28"]],
         [[r["pair"] for r in f["b3_behaviour_small_groups"][k]] for k in ("4", "8", "9")]),
        (173, "f2d-30: keep shift and rank", ["-0.0003", 82], [kb["delta"]["f2d-30"], kb["rank"]["f2d-30"]]),
        (174, "f2d-30: restrict shift and rank", ["+0.0073", 3], [rb["delta"]["f2d-30"], rb["rank"]["f2d-30"]]),
        (174, "f2d-30: B3-behaviour restrict minus keep", "0.0076", f["q_b_readings_differ"]["f2d-30"]["B3_restrict_minus_keep"]),
        (174, "group 2 is group 3 plus f2d-30's route", [["f2d-30"], []],
         [[r["pair"] for r in f["b3_group2_minus_group3"]], f["b3_group3_minus_group2"]]),
        (175, "f2d-28 and f2d-57 differ by", ["0.0002", "0.0002"],
         [abs(f["q_b_readings_differ"][p]["keep"] - f["q_b_readings_differ"][p]["restrict"]) for p in ("f2d-28", "f2d-57")]),
        (183, "lead turns negative only with three FullyBlocked pairs gone: sets of up to 3 pairs", True,
         all(len(set(h) & set(fb_pairs)) >= 3 for k in "123" for h in s["exhaustive"]["keep"][k]["sets"])),
        (183, "... and sets of 4 pairs (4-sets at or below 0 without a third FullyBlocked pair)", 0,
         ex4["at_or_below_zero"] - ex4["with_three_fullyblocked"]),
        (183, "the top four by shift, removed together (none a third FullyBlocked pair)", [["f2d-32", "f2d-31", "f2d-12", "f2d-90"], "-0.0026"],
         [f["keep_top_four_by_shift"]["set"], f["keep_top_four_by_shift"]["Q_b"]]),
        (184, "'matches the two routes that remain': it matches both (Jaccard 1)", True,
         f["b3_fullyblocked_jaccard_by_group_after_greedy"][3] == 1.0),
        (220, "hand check: greedy Q_b and Q_i", ["-0.034206", "-0.019805"],
         [steps[-1]["value"], steps[-1]["rows"]["score:caption"] - steps[-1]["rows"]["score:B3_infraction"]]),
        (221, "hand check: mirror, joint Q_b, joint Q_i", ["+0.006102", "+0.000509", "+0.011655"],
         [ki["greedy_mirror"]["steps"][0]["value"], j["Q_b"]["without"], j["Q_i"]["without"]]),
        (237, "a 2-pair set that turns the lead negative (exhaustive: count; lowest)", [0, "+0.0054"],
         [s["exhaustive"]["keep"]["2"]["at_or_below_zero"], s["exhaustive"]["keep"]["2"]["lowest"]["Q_b"]]),
    ]
    return out


def holds(printed, recount) -> bool:
    if isinstance(printed, str) and isinstance(recount, (int, float)) and not isinstance(recount, bool):
        return rounds_to(printed, recount)
    if isinstance(printed, list) and isinstance(recount, list) and len(printed) == len(recount):
        return all(holds(a, b) for a, b in zip(printed, recount))
    return printed == recount


def main() -> None:
    theirs = json.loads((D50 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    r = compare_results(theirs, mine)
    print("== part 1: results.json, leaf by leaf")
    print(f"numbers compared {r['numbers']}, largest difference {r['largest']:.3e}, over {TOL}: {len(r['over_tolerance'])}")
    for cell in r["over_tolerance"]:
        print("   OVER", cell)
    print(f"names, words, lists and flags compared {r['others']}, unequal: {len(r['unequal'])}")
    for cell in r["unequal"]:
        print("   UNEQUAL", cell)
    print(f"leaves with no recount: {len(r['missing'])} {r['missing']}")
    print(f"leaves not recounted by design: {r['skipped']} ({sorted(NOT_RECOUNTED)})")
    l = compare_lopo(mine)
    print("\n== part 2: lopo.csv")
    print(f"rows {l['rows']} (recount {l['rows_recounted']}, same keys {l['same_keys']}), cells {l['cells']}, "
          f"largest difference {l['largest']:.3e}, over {TOL}: {len(l['over_tolerance'])}")
    for cell in l["over_tolerance"]:
        print("   OVER", cell)
    print("\n== part 3: claims in report.md (line, claim, printed, recount, verdict)")
    rows = claims(mine)
    for line, what, printed, recount in rows:
        shown = recount if not isinstance(recount, float) else round(recount, 6)
        if isinstance(recount, list):
            shown = [round(x, 6) if isinstance(x, float) else x for x in recount]
        print(f"{line:4d} {'ok  ' if holds(printed, recount) else 'FAIL'} {what}: printed {printed}; recount {shown}")
    print(f"claims checked {len(rows)}, failing {sum(not holds(p, r) for _, _, p, r in rows)}")


if __name__ == "__main__":
    main()
