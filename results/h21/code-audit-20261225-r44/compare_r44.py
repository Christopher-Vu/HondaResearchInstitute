"""Code audit r44: compare D51's results.json with the recount (score.json), leaf by leaf, then check the numbers and
words of D51's report.md against the recount.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r44/compare_r44.py > results/h21/code-audit-20261225-r44/compare.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
D51 = REPO / "results/h21/d51-h28-pair-collapsed"
TOL = 1e-6
NOT_RECOUNTED = {"protocol", "protocol_commit", "label", "gate.lead_tolerance", "gate.rows_tolerance",
                 "gate.identity_key_equals_h28_scorer"}


def leaves(x, path=()):
    """(path as a tuple of keys and indices, value); a list of plain values is one leaf."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, (*path, k))
    elif isinstance(x, list) and any(isinstance(v, (dict, list)) for v in x):
        for i, v in enumerate(x):
            yield from leaves(v, (*path, i))
    else:
        yield path, x


def lookup(x, path: tuple):
    for part in path:
        x = x[part]
    return x


def show(path: tuple) -> str:
    return "".join(f"[{p}]" if isinstance(p, int) else (f".{p}" if i else p) for i, p in enumerate(path))


def part_a(d51: dict, mine: dict) -> list[str]:
    lines, numbers, others, largest, mismatches, missing, skipped = [], 0, 0, (0.0, ""), [], [], []
    for key, theirs in leaves(d51):
        path = show(key)
        if path in NOT_RECOUNTED:
            skipped.append(path)
            continue
        try:
            ours = lookup(mine, key)
        except (KeyError, IndexError, TypeError):
            missing.append(path)
            continue
        values = theirs if isinstance(theirs, list) else [theirs]
        recounted = ours if isinstance(ours, list) else [ours]
        if len(values) != len(recounted):
            mismatches.append(f"{path}: length {len(values)} != {len(recounted)}")
            continue
        for i, (a, b) in enumerate(zip(values, recounted)):
            where = f"{path}[{i}]" if isinstance(theirs, list) else path
            if isinstance(a, bool) or isinstance(a, str) or a is None:
                others += 1
                if a != b:
                    mismatches.append(f"{where}: {a!r} != recount {b!r}")
            else:
                numbers += 1
                gap = abs(a - b)
                if gap > largest[0]:
                    largest = (gap, where)
                if gap > TOL:
                    mismatches.append(f"{where}: {a!r} != recount {b!r} (gap {gap:.2e})")
    lines.append("== Part A: every leaf of D51's results.json against the recount ==")
    lines.append(f"numbers compared: {numbers}; largest difference {largest[0]:.2e} at {largest[1]}")
    lines.append(f"names, words, lists and flags compared: {others}")
    lines.append(f"leaves with no recount: {len(missing)} {missing}")
    lines.append(f"leaves not recounted by design: {len(skipped)} {skipped}")
    lines.append(f"mismatches (numbers beyond {TOL:g}, or unequal words): {len(mismatches)}")
    lines.extend(f"  {m}" for m in mismatches)
    return lines


# ---------- part B: report.md ----------

RULE = {"any": "any", "majority": "majority", "merged": "merged"}
METRIC = {"rank-avg": "rank_averaged", "top-10": "top10"}
RIVAL = {"B3-behaviour": "B3_behaviour", "B3-infraction": "B3_infraction", "m23": "m23"}
ROW = {"m23": "m23", "query-mean": "query-mean", "B3-infraction": "B3_infraction", "caption": "caption",
       "B3-behaviour": "B3_behaviour", "m40": "m40", "img-mean-allseq": "img-mean-allseq", "j09": "j09"}
UNIT = {"Animals": "F2D_Animals", "BadParking": "F2D_BadParking", "CustomObstacles": "F2D_CustomObstacles",
        "FullyBlocked": "F2D_FullyBlocked", "PedestrianCrowd": "F2D_PedestrianCrowd",
        "PedestriansOnRoad": "F2D_PedestriansOnRoad", "RightConstruction": "F2D_RightConstruction"}
NUM = re.compile(r"[+-]?\d+\.\d+|[+-]?\d+")


class Checker:
    def __init__(self):
        self.results: list[tuple[bool, str]] = []

    def num(self, where: str, printed: str, value: float) -> None:
        p = float(printed)
        decimals = len(printed.split(".")[1]) if "." in printed else 0
        ok = abs(value - p) <= 0.5 * 10 ** -decimals + 1e-12
        self.results.append((ok, f"{where}: printed {printed}, recount {value:+.6f}"))

    def nums(self, where: str, text: str, values: list[float]) -> None:
        printed = NUM.findall(text)
        if len(printed) != len(values):
            self.results.append((False, f"{where}: cannot parse {text!r}"))
            return
        for p, v in zip(printed, values):
            self.num(where, p, v)

    def fact(self, where: str, claim: str, ok: bool, detail: str = "") -> None:
        self.results.append((bool(ok), f"{where}: {claim}" + (f" [{detail}]" if detail else "")))


def cells(line: str) -> list[str]:
    return [c.strip().strip("*").strip() for c in line.strip().strip("|").split("|")]


def part_b(s: dict, report: list[str]) -> list[str]:
    ck = Checker()
    cell = lambda rule, m: s["cells"][rule][m]
    rd = lambda rule, m, r: s["readings"][f"{rule}/{m}"]["contrasts"][r]
    unit_ra = lambda rule, row, u: s["cells"][rule]["rank_averaged"]["rows"][row]["per_unit"][UNIT[u]]
    term = lambda rule, rival, u, m="rank_averaged": s["cells"][rule][m]["contrasts"][rival]["unit_terms"][UNIT[u]]
    ex = s["extras"]

    # contrast table
    for i, line in enumerate(report, 1):
        c = cells(line)
        if len(c) == 7 and c[1] in RIVAL and "," in c[0]:
            rule_text, metric_text = [t.strip() for t in c[0].replace("(primary)", "").split(",")]
            rule, m, r = RULE[rule_text], METRIC[metric_text], RIVAL[c[1]]
            x = rd(rule, m, r)
            ck.nums(f"report:{i} {rule}/{m} {r} route", c[2], x["route"][:3])
            ck.nums(f"report:{i} {rule}/{m} {r} pair", c[3], x["pair"][:3])
            ck.nums(f"report:{i} {rule}/{m} {r} change", c[4], [x["change"]["delta"], *x["change"]["interval"]])
            ck.num(f"report:{i} {rule}/{m} {r} change/h", c[5], x["size_over_h"])
            ck.fact(f"report:{i} {rule}/{m} {r}", f"description {c[6]!r}", c[6] == x["description"], x["description"])
        if len(c) == 6 and "," in c[0] and c[1] in ("sign flips", "position kept", "side changes"):
            rule_text, metric_text = [t.strip() for t in c[0].replace("(primary)", "").split(",")]
            key = f"{RULE[rule_text]}/{METRIC[metric_text]}"
            r = s["readings"][key]
            ck.fact(f"report:{i} {key}", f"headline {c[1]!r}", c[1] == r["headline"], r["headline"])
            ck.num(f"report:{i} {key} tau-b", c[2], r["tau_b"])
            ck.fact(f"report:{i} {key}", f"order {c[3]!r}", r["order"] == f"order {c[3]}", r["order"])
            ck.num(f"report:{i} {key} tau-b question rows", c[4], r["tau_b_question_rows"])
            a, b = c[5].split(" to ")
            ck.fact(f"report:{i} {key}", f"caption rank {c[5]}", [int(a), int(b)] == r["caption_rank"], str(r["caption_rank"]))
        if len(c) == 9 and c[0] in ROW:
            row = ROW[c[0]]
            for j, (rule, m) in enumerate([(r, "rank_averaged") for r in ("route", "any", "majority", "merged")]
                                          + [(r, "top10") for r in ("route", "any", "majority", "merged")]):
                value, rank = re.match(r"([\d.]+) \((\d)\)", c[j + 1]).groups()
                x = cell(rule, m)["rows"][row]
                ck.num(f"report:{i} {row} {rule}/{m} score", value, x["score"])
                ck.fact(f"report:{i} {row} {rule}/{m}", f"rank {rank}", int(rank) == x["rank"], str(x["rank"]))
        if len(c) == 8 and c[0] in UNIT:
            u = c[0]
            ck.num(f"report:{i} {u} routes", c[1], s["pool"]["failing_items_per_unit"]["route"][UNIT[u]])
            items, maj = re.match(r"(\d+) \((\d+)\)", c[2]).groups()
            ck.num(f"report:{i} {u} items", items, s["pool"]["failing_items_per_unit"]["any"][UNIT[u]])
            ck.num(f"report:{i} {u} items majority", maj, s["pool"]["failing_items_per_unit"]["majority"][UNIT[u]])
            ck.nums(f"report:{i} {u} caption", c[3], [unit_ra("route", "caption", u), unit_ra("any", "caption", u)])
            ck.nums(f"report:{i} {u} B3-behaviour", c[4], [unit_ra("route", "B3_behaviour", u),
                                                            unit_ra("any", "B3_behaviour", u)])
            t0, t1 = term("route", "B3_behaviour", u), term("any", "B3_behaviour", u)
            ck.num(f"report:{i} {u} term route", c[5], t0)
            ck.num(f"report:{i} {u} term pair", c[6], t1)
            ck.num(f"report:{i} {u} change", c[7], t1 - t0)

    # prose: Answer
    p = rd("any", "rank_averaged", "B3_behaviour")
    ck.nums("report:5 lead route", "+0.0208 -0.0270 +0.0618", p["route"][:3])
    ck.nums("report:5 lead pair", "+0.0215 -0.0490 +0.0717", p["pair"][:3])
    ck.nums("report:5 change", "+0.0007 -0.0415 +0.0436 0.01", [p["change"]["delta"], *p["change"]["interval"], p["size_over_h"]])
    m23c = rd("any", "rank_averaged", "m23")
    ck.nums("report:6-7 m23", "-0.0483 -0.1084 +0.0215 -0.0424 -0.1133 +0.0449", [*m23c["route"][:3], *m23c["pair"][:3]])
    q = rd("any", "rank_averaged", "B3_infraction")
    ck.nums("report:7-8 B3-infraction points, h", "-0.0002 +0.0038 0.11", [q["route"][0], q["pair"][0], q["size_over_h"]])
    ck.fact("report:8", "both B3-infraction intervals include 0", q["route"][3] == q["pair"][3] == "includes 0")
    primary = [rd("any", "rank_averaged", r) for r in RIVAL.values()]
    ck.fact("report:8", "all six intervals include 0", all(x[k][3] == "includes 0" for x in primary for k in ("route", "pair")))
    ck.fact("report:9", "caption row 4th to 3rd", s["readings"]["any/rank_averaged"]["caption_rank"] == [4, 3])
    ck.num("report:9 tau-b", "0.857", s["readings"]["any/rank_averaged"]["tau_b"])
    differing = s["answer"]["other_cells_differing"]
    ck.fact("report:12", "four of five other cells differ from the primary headline", len(differing) == 4, str(differing))
    for key, word in (("any/top10", "position kept"), ("majority/top10", "position kept"),
                      ("merged/rank_averaged", "position kept"), ("merged/top10", "side changes"),
                      ("majority/rank_averaged", "sign flips")):
        ck.fact("report:12-16", f"{key} reads {word!r}", s["readings"][key]["headline"] == word)
    for r, text in (("B3_behaviour", "+0.1061 +0.0335 +0.1736 +0.0867 -0.0227 +0.1722"),
                    ("B3_infraction", "+0.0921 +0.0164 +0.1619 +0.0804 -0.0222 +0.1703")):
        x = rd("merged", "top10", r)
        ck.nums(f"report:13-15 merged top-10 {r}", text, [*x["route"][:3], *x["pair"][:3]])
        ck.fact("report:14-15", f"merged top-10 {r}: route above 0, pair includes 0",
                x["route"][3] == "above 0" and x["pair"][3] == "includes 0")
    x = rd("majority", "rank_averaged", "B3_behaviour")
    ck.nums("report:16-17 majority lead", "+0.0048 -0.0658 +0.1082", x["pair"][:3])
    ck.num("report:17 majority B3-infraction", "+0.0084", rd("majority", "rank_averaged", "B3_infraction")["pair"][0])

    # prose: against D50
    b3_any = s["focus_groups"]["F2D_FullyBlocked"]["any"]
    ck.fact("report:21-22", "B3-behaviour's group 4 is the one item f2d-30, one of FullyBlocked's 4 items",
            b3_any["rows"]["B3_behaviour"][0][3][0] == 1 and len(b3_any["unit_items"]) == 4
            and "('f2d-30', 'pilot_slice')" in b3_any["unit_items"])
    ck.nums("report:22 group 4 Jaccard", "0.059 0.250",
            [s["focus_groups"]["F2D_FullyBlocked"]["route"]["rows"]["B3_behaviour"][0][3][1], b3_any["rows"]["B3_behaviour"][0][3][1]])
    ck.nums("report:23 B3-behaviour FullyBlocked", "0.062 0.192", [unit_ra("route", "B3_behaviour", "FullyBlocked"),
                                                                  unit_ra("any", "B3_behaviour", "FullyBlocked")])
    ck.nums("report:23 caption FullyBlocked", "0.159 0.129", [unit_ra("route", "caption", "FullyBlocked"),
                                                             unit_ra("any", "caption", "FullyBlocked")])
    ck.nums("report:24 FullyBlocked term", "+0.0138 -0.0089", [term("route", "B3_behaviour", "FullyBlocked"),
                                                               term("any", "B3_behaviour", "FullyBlocked")])
    ck.nums("report:24 CustomObstacles term", "+0.0270 +0.0434", [term("route", "B3_behaviour", "CustomObstacles"),
                                                                  term("any", "B3_behaviour", "CustomObstacles")])
    ck.nums("report:25 CustomObstacles scores", "0.352 0.418 0.163 0.114",
            [unit_ra("route", "caption", "CustomObstacles"), unit_ra("any", "caption", "CustomObstacles"),
             unit_ra("route", "B3_behaviour", "CustomObstacles"), unit_ra("any", "B3_behaviour", "CustomObstacles")])
    fb_change = term("any", "B3_behaviour", "FullyBlocked") - term("route", "B3_behaviour", "FullyBlocked")
    co_change = term("any", "B3_behaviour", "CustomObstacles") - term("route", "B3_behaviour", "CustomObstacles")
    ck.fact("report:24-25", "CustomObstacles' term change 'makes up the difference' of FullyBlocked's",
            abs(co_change + fb_change) < 0.001, f"FullyBlocked {fb_change:+.4f}, CustomObstacles {co_change:+.4f}, "
            f"share made up {co_change / -fb_change:.2f}")

    # prose: how measured, gate
    ck.fact("report:34-35", "963 routes, 315 failing, 100 pairs",
            (s["pool"]["routes"], s["pool"]["failing"], s["pool"]["pairs"]) == (963, 315, 100))
    ck.fact("report:38", "caption median over 6 runs", s["checks"]["caption_runs"] == 6)
    ck.fact("report:47", "200 items any and majority, 100 merged",
            (s["pool"]["items"]["any"], s["pool"]["items"]["majority"], s["pool"]["items"]["merged"]) == (200, 200, 100))
    ck.num("report:56 gate lead", "+0.020800", s["gate"]["lead"])
    ck.num("report:56 committed", "+0.020800", s["gate"]["committed_lead"])
    ck.fact("report:56", "difference 2.8e-17", f"{s['gate']['lead_difference']:.1e}" == "2.8e-17", f"{s['gate']['lead_difference']:.1e}")
    ck.fact("report:58", "largest difference 5.6e-17",
            f"{s['gate']['rows_and_contrasts_largest_difference']:.1e}" == "5.6e-17",
            f"{s['gate']['rows_and_contrasts_largest_difference']:.1e}")
    ck.fact("report:61", "every stored group has a scored route",
            not any(s["checks"]["stored_groups_without_scored_route"].values()))
    ck.fact("report:65", "FullyBlocked any-copy unit is f2d-30 to f2d-33",
            b3_any["unit_items"] == [f"('f2d-{n}', 'pilot_slice')" for n in (30, 31, 32, 33)])

    # prose: h, widths
    for metric, text in (("rank_averaged", "0.0444 0.0373 0.0650"), ("top10", "0.0700 0.0727 0.1021")):
        ck.nums(f"report:71-72 h {metric}", text, [rd("any", metric, r)["h"] for r in RIVAL.values()])
    changes = [rd(rule, mm, r)["change"]["interval"] for rule in RULE for mm in METRIC.values() for r in RIVAL.values()]
    ck.fact("report:104", "no change interval excludes 0", all(lo <= 0 <= hi for lo, hi in changes))
    ck.fact("report:104-105", "only any/rank_averaged B3-infraction is not wider at pair level",
            ex["narrower_at_pair_level"] == ["any/rank_averaged/B3_infraction"], str(ex["narrower_at_pair_level"]))
    w = ex["interval_widths"]
    ck.nums("report:105 width", "0.0745 0.0717", [w["route/rank_averaged/B3_infraction"], w["any/rank_averaged/B3_infraction"]])
    ck.nums("report:106 width", "0.0888 0.1207", [w["route/rank_averaged/B3_behaviour"], w["any/rank_averaged/B3_behaviour"]])

    # prose: per unit, B3-infraction and m23
    ck.nums("report:140", "-0.0002 +0.0038", [q["route"][0], q["pair"][0]])
    for u, text in (("Animals", "-0.0065 -0.0218"), ("CustomObstacles", "+0.0008 +0.0128"),
                    ("FullyBlocked", "+0.0125 +0.0033"), ("PedestriansOnRoad", "-0.0052 +0.0051")):
        ck.nums(f"report:140-142 B3-infraction term {u}", text, [term("route", "B3_infraction", u), term("any", "B3_infraction", u)])
    others = {u: term("any", "B3_infraction", u) - term("route", "B3_infraction", u)
              for u in ("BadParking", "PedestrianCrowd", "RightConstruction")}
    ck.fact("report:142", "other three units' terms move by 0.004 or less", all(abs(v) <= 0.0045 for v in others.values()),
            ", ".join(f"{u} {v:+.4f}" for u, v in others.items()))
    ck.nums("report:142-143 B3-infraction scores", "0.241 0.328 0.346 0.328",
            [unit_ra("route", "B3_infraction", "Animals"), unit_ra("any", "B3_infraction", "Animals"),
             unit_ra("route", "B3_infraction", "CustomObstacles"), unit_ra("any", "B3_infraction", "CustomObstacles")])
    ck.nums("report:145", "-0.0483 -0.0424", [m23c["route"][0], m23c["pair"][0]])
    ck.nums("report:145-146 m23 PedestriansOnRoad", "-0.0772 -0.0689 0.742 0.721",
            [term("route", "m23", "PedestriansOnRoad"), term("any", "m23", "PedestriansOnRoad"),
             unit_ra("route", "m23", "PedestriansOnRoad"), unit_ra("any", "m23", "PedestriansOnRoad")])
    ck.nums("report:146-147 m23 FullyBlocked", "0.098 0.208 +0.0087 -0.0113",
            [unit_ra("route", "m23", "FullyBlocked"), unit_ra("any", "m23", "FullyBlocked"),
             term("route", "m23", "FullyBlocked"), term("any", "m23", "FullyBlocked")])
    ck.nums("report:147 m23 CustomObstacles", "+0.0253 +0.0374", [term("route", "m23", "CustomObstacles"),
                                                                  term("any", "m23", "CustomObstacles")])
    ck.fact("report:145", "PedestriansOnRoad still decides the m23 contrast (largest absolute term at both levels)",
            all(max(UNIT, key=lambda u: abs(term(rule, "m23", u))) == "PedestriansOnRoad" for rule in ("route", "any")))

    # prose: other rules
    f30 = ex["f2d30_slice"]
    ck.fact("report:150", "f2d-30 has 2 failing copies of 5 and is not a majority FullyBlocked item",
            f30["scored_copies"] == 5 and f30["failing"] == 2 and not f30["majority_fails_fullyblocked"], str(f30))
    sizes = ex["b3_behaviour_route_group_sizes"]
    mapping = ex["b3_behaviour_majority_mapping"]
    emptied = [sizes[i] for i, g in enumerate(mapping) if not g]
    ck.fact("report:151", "B3-behaviour's three one-route groups and its two-route group become empty",
            sorted(emptied) == [1, 1, 1, 2], f"emptied groups' sizes {emptied}")
    ck.fact("report:151-152", "its 27- and 26-route groups become the same 4 items",
            mapping[sizes.index(27)] == mapping[sizes.index(26)] and len(mapping[sizes.index(27)]) == 4)
    ck.fact("report:152", "5 of its 10 groups are left", len(ex["b3_behaviour_majority_groups"]) == 5)
    ck.nums("report:152-153 majority FullyBlocked", "+0.0190 0.064",
            [term("majority", "B3_behaviour", "FullyBlocked"), unit_ra("majority", "B3_behaviour", "FullyBlocked")])
    ck.nums("report:153 majority PedestrianCrowd", "1 -0.0179",
            [s["pool"]["failing_items_per_unit"]["majority"]["F2D_PedestrianCrowd"],
             term("majority", "B3_behaviour", "PedestrianCrowd")])
    ck.num("report:153 majority PedestriansOnRoad term", "-0.0126", term("majority", "B3_behaviour", "PedestriansOnRoad"))
    ck.num("report:154 majority lead", "+0.0048", x["pair"][0])
    ck.nums("report:155 merged", "-0.0092 +0.0276 +0.0105",
            [term("merged", "B3_behaviour", "FullyBlocked"), term("merged", "B3_behaviour", "CustomObstacles"),
             rd("merged", "rank_averaged", "B3_behaviour")["pair"][0]])

    # prose: FullyBlocked groups
    route_b3 = s["focus_groups"]["F2D_FullyBlocked"]["route"]["rows"]["B3_behaviour"][0]
    best = max(range(len(route_b3)), key=lambda i: route_b3[i][1])
    ck.num("report:162 unit routes", "17", len(s["focus_groups"]["F2D_FullyBlocked"]["route"]["unit_items"]))
    ck.nums("report:162 B3 best at route level", "0.066 5 240", [route_b3[best][1], best + 1, route_b3[best][0]])
    ck.nums("report:163 group 4", "4 0.059", [4, route_b3[3][1]])
    run = ex["any_b3_fullyblocked_running_best"]
    ck.fact("report:165", "from k = 4 on group 4 is B3-behaviour's best match", all(v == 0.25 for v in run[3:]), str(run))
    ck.nums("report:165-166 sum", "0.041 0.062 0.062 0.250 0.192", [run[0], run[1], run[2], run[3], sum(run) / 10])
    cb = ex["caption_best_fullyblocked"]
    ck.nums("report:166-167 caption best any", "0.097 0.231", [min(b["jaccard"] for b in cb["any"]),
                                                              max(b["jaccard"] for b in cb["any"])])
    ck.nums("report:167 caption best route", "0.128 0.229", [min(b["jaccard"] for b in cb["route"]),
                                                            max(b["jaccard"] for b in cb["route"])])
    ck.nums("report:167 best groups' items", "12 30", [min(b["size"] for b in cb["any"]), max(b["size"] for b in cb["any"])])

    # prose: plain reading
    ck.nums("report:172-173", "+0.021 +0.022", [p["route"][0], p["pair"][0]])
    ratio = w["any/rank_averaged/B3_behaviour"] / w["route/rank_averaged/B3_behaviour"]
    ck.fact("report:173", "interval about a third wider at pair level", 1.25 <= ratio <= 1.42, f"ratio {ratio:.3f}")
    ck.nums("report:174-175", "0.0002 0.004", [-q["route"][0], q["change"]["delta"]])
    ck.nums("report:177", "+0.014 +0.021", [term("route", "B3_behaviour", "FullyBlocked"), p["route"][0]])
    share = term("route", "B3_behaviour", "FullyBlocked") / p["route"][0]
    ck.fact("report:177", "two thirds", abs(share - 2 / 3) < 0.03, f"{share:.3f}")
    ck.nums("report:181", "+0.043 +0.022", [term("any", "B3_behaviour", "CustomObstacles"), p["pair"][0]])
    ck.num("report:185", "+0.005", x["pair"][0])
    ck.fact("report:184-185", "under majority FullyBlocked supports the caption row again",
            term("majority", "B3_behaviour", "FullyBlocked") > 0)
    ck.fact("report:185-186", "no rule moves the locked lead's interval off 0",
            all(rd(r, "rank_averaged", "B3_behaviour")["pair"][3] == "includes 0" for r in RULE))
    ck.fact("report:186-187", "top-10 lead above 0 under any and majority, includes 0 under merged",
            rd("any", "top10", "B3_behaviour")["pair"][3] == "above 0"
            and rd("majority", "top10", "B3_behaviour")["pair"][3] == "above 0"
            and rd("merged", "top10", "B3_behaviour")["pair"][3] == "includes 0")

    # proposed findings line and Appendix E
    ck.nums("report:194-195 findings", "+0.022 -0.049 0.072 +0.021", [*p["pair"][:3], p["route"][0]])
    ck.nums("report:195 findings ties", "+0.004 -0.042", [q["pair"][0], m23c["pair"][0]])
    ck.nums("report:196 findings FullyBlocked term", "+0.014 -0.009", [term("route", "B3_behaviour", "FullyBlocked"),
                                                                       term("any", "B3_behaviour", "FullyBlocked")])
    ck.num("report:197 findings CustomObstacles", "+0.043", term("any", "B3_behaviour", "CustomObstacles"))
    ck.num("report:197 findings majority", "+0.005", x["pair"][0])
    mt = rd("merged", "top10", "B3_behaviour")
    ck.nums("report:198 findings merged top-10", "+0.087 -0.023 0.172", mt["pair"][:3])
    ck.nums("report:203 Appendix E", "+0.022 -0.049 0.072", p["pair"][:3])
    parts = ex["fullyblocked_term_change_parts"]
    ck.fact("report:196, :204", "'because' B3-behaviour's group: its rise is most of the FullyBlocked term change",
            parts["B3_behaviour"] / (parts["B3_behaviour"] + parts["caption"]) > 0.5,
            f"B3-behaviour {parts['B3_behaviour']:+.4f}, caption {parts['caption']:+.4f}")

    # limits
    ck.fact("report:224", "units 2 to 10 items (1 to 9 under majority)",
            ex["unit_item_range"]["any"] == [2, 10] and ex["unit_item_range"]["majority"] == [1, 9], str(ex["unit_item_range"]))
    taus = [r["tau_b"] * 28 for r in s["readings"].values()]
    ck.fact("report:229", "tau-b over eight rows moves in steps of 1/28",
            all(abs(t - round(t)) < 1e-9 and round(t) % 2 == 0 for t in taus),
            "values are " + ", ".join(f"{round(t)}/28" for t in taus) + "; one swap moves tau by 2/28 = 1/14")
    qt = [r["tau_b_question_rows"] * 6 for r in s["readings"].values()]
    ck.fact("report:229-230", "over four rows in steps of 1/6", all(abs(t - round(t)) < 1e-9 and round(t) % 2 == 0 for t in qt),
            "values are " + ", ".join(f"{round(t)}/6" for t in qt) + "; one swap moves tau by 2/6 = 1/3")

    passed = sum(ok for ok, _ in ck.results)
    lines = ["", "== Part B: numbers and words of D51's report.md against the recount ==",
             f"checked {len(ck.results)}; hold {passed}; fail {len(ck.results) - passed}"]
    lines += [f"  FAIL {text}" for ok, text in ck.results if not ok]
    lines += ["", "-- all checks --"] + [f"  {'ok  ' if ok else 'FAIL'} {text}" for ok, text in ck.results]
    return lines


def main() -> None:
    d51 = json.loads((D51 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    report = (D51 / "report.md").read_text().splitlines()
    lines = part_a(d51, mine) + part_b(mine, report)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
