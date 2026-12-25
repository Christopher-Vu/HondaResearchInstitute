"""Code audit r42: D49's results.json and report.md against the independent recount in score.json.

Part 1 compares every leaf of D49's results.json that the recount also computes, at full precision. Part 2 reads every
table row of report.md and checks each printed number (rounded as printed) and word. Part 3 checks the numbers and words
in the prose and the proposed findings line, one claim at a time. Part 4 compares every interval with other bootstrap
streams and lists the ends that cross 0. Part 5 checks the D49 sentences in the mock paper's Appendix E.

    python results/h21/code-audit-20261224-r42/compare.py > results/h21/code-audit-20261224-r42/compare.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D49 = REPO / "results/h21/d49-h28-other-rivals"
POOLS, RIVALS = ("P5", "P3", "P2"), ("B3_behaviour", "B3_infraction", "m23")
ROWS = ("caption",) + RIVALS
NUM = r"[+-]?\d+\.\d+"
CELL = re.compile(rf"({NUM}) \[({NUM}), ({NUM})\] (above 0|below 0|includes 0)(?: \(({NUM})\))?")


def decimals(text: str) -> int:
    return len(text.split(".")[1]) if "." in text else 0


class Ledger:
    def __init__(self):
        self.count, self.worst, self.bad = {}, {}, []

    def num(self, section: str, where: str, text: str, value: float):
        self.count[section] = self.count.get(section, 0) + 1
        gap = abs(float(text) - value)
        self.worst[section] = max(self.worst.get(section, 0.0), gap)
        if gap > 0.5 * 10 ** -decimals(text) + 1e-9:
            self.bad.append(f"{section} | {where}: printed {text}, recount {value:.6f}")

    def same(self, section: str, where: str, printed, recount):
        self.count[section] = self.count.get(section, 0) + 1
        self.worst.setdefault(section, 0.0)
        if printed != recount:
            self.bad.append(f"{section} | {where}: printed {printed!r}, recount {recount!r}")

    def claim(self, section: str, where: str, recount, claimed):
        """A word or set claim in the prose: what the report says against what the recount finds."""
        self.count[section] = self.count.get(section, 0) + 1
        self.worst.setdefault(section, 0.0)
        if recount != claimed:
            self.bad.append(f"{section} | {where}: report says {claimed!r}, recount {recount!r}")

    def report(self) -> list[str]:
        out = [f"{s}: {n} checked, largest gap {self.worst[s]:.5f}" for s, n in self.count.items()]
        out.append(f"over half a unit in the last printed place, or unequal: {len(self.bad)}")
        return out + [f"  {b}" for b in self.bad]


def short(unit: str | None) -> str:
    return unit.removeprefix("F2D_") if unit else "none"


def rename(tree):
    if isinstance(tree, dict):
        return {("point" if k == "delta" else k): rename(v) for k, v in tree.items()}
    if isinstance(tree, list):
        return [rename(x) for x in tree]
    return tree


def leaves(a, b, path=""):
    """(path, theirs, mine) for shared leaves; (path, theirs, None) for keys only D49 has."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                yield from leaves(a[k], b[k], f"{path}/{k}")
            else:
                yield f"{path}/{k} (not in recount)", a[k], None
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from leaves(x, y, f"{path}[{i}]")
    else:
        yield path, a, b


# ---------- part 1 ----------

def part1(theirs: dict, score: dict) -> list[str]:
    mine = score["pools"]
    t = rename(theirs)
    pairs = []
    for p in POOLS:
        m = mine[p]
        by_unit = {u: {r: {"share": m["q1"][r][u]["point"], "interval": m["q1"][r][u]["interval"], "word": m["q1"][r][u]["word"],
                           "without_unit": m["q3"][r]["without_unit"][u]["point"],
                           "moves": m["q4"]["movers"][r].get(u, [])} for r in RIVALS} for u in m["units"]}
        st = m["statements"]
        mine_tree = {"q1_shares": m["q1"], "q2_leave_one_seed_out": m["q2"], "q3_leave_one_unit_out": m["q3"],
                     "q4_side_by_side": {"by_unit": by_unit, **m["q4"]},
                     "statements": {"T1_infraction_catches_up_where_behaviour_trails": st["T1"],
                                    "T2_pedestrians_on_road_puts_m23_ahead": st["T2"], "T3_same_seeds_move_all_three": st["T3"]},
                     "units": m["units"], "routes": m["routes"]}
        their_tree = {k: (t[k][p]) for k in mine_tree}
        pairs += list(leaves(their_tree, mine_tree, p))
    numbers, other, worst, bad, missing = 0, 0, 0.0, [], []
    for path, a, b in pairs:
        if b is None and "not in recount" in path:
            missing.append(path)
        elif isinstance(a, float) or isinstance(b, float):
            numbers += 1
            worst = max(worst, abs(a - b))
            if abs(a - b) > 1e-12:
                bad.append(f"{path}: D49 {a!r}, recount {b!r}")
        else:
            other += 1
            if a != b:
                bad.append(f"{path}: D49 {a!r}, recount {b!r}")
    theirs_near = sorted((e["where"].replace("q1_shares/", "").replace("q2_leave_one_seed_out/", "").replace(
        "q3_leave_one_unit_out/", ""), e["end"], round(e["value"], 15)) for e in theirs["near_zero_ends"])
    mine_near = sorted((re.sub(r"^(P\d)/q\d/", r"\1/", e["where"]), e["end"], round(e["value"], 15))
                       for e in score["near_zero_ends"])
    near_same = theirs_near == mine_near
    out = [f"numeric leaves compared: {numbers}, largest difference {worst:.3g}",
           f"non-numeric leaves compared (names, words, lists, flags, counts): {other}",
           f"over 1e-12 or unequal: {len(bad)}"] + [f"  {b}" for b in bad]
    out.append(f"D49 leaves with no recount counterpart: {len(missing)}" + "".join(f"\n  {x}" for x in missing))
    out.append(f"near_zero_ends: D49 {len(theirs['near_zero_ends'])}, recount {len(score['near_zero_ends'])}, same set: {near_same}")
    for k, g in theirs["gate"].items():
        mk = {"G1_h28_cells": "G1", "G2_d46_b3_behaviour": "G2", "G3a_keep_equals_scorer_on_full_pool": "G3a",
              "G3b_keep_b3_behaviour_equals_r38": "G3b"}.get(k, "G4")
        out.append(f"gate {k}: D49 {g['values_checked']} values, largest {g['largest_difference']:.3g}; "
                   f"recount {score['gate'][mk]['values']} values ({'all pools' if mk == 'G4' else ''}), "
                   f"largest {score['gate'][mk]['largest_difference']:.3g}")
    out.append(f"run time: D49 {theirs['seconds']} s")
    return out


# ---------- part 2 ----------

def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(report: str) -> dict[str, list[list[str]]]:
    out, name = {}, None
    for line in report.splitlines():
        if line.startswith("## ") or line.startswith("### "):
            name = line.lstrip("#").strip()
        elif line.startswith("|") and not line.startswith("|---") and name:
            out.setdefault(name, []).append(cells(line))
    return {k: v[1:] for k, v in out.items()}


def check_cell(led: Ledger, sec: str, where: str, text: str, c: dict, change: float | None = None):
    m = CELL.search(text)
    if not m:
        led.bad.append(f"{sec} | {where}: cannot read {text!r}")
        return
    led.num(sec, where + " point", m.group(1), c["point"])
    led.num(sec, where + " lower", m.group(2), c["interval"][0])
    led.num(sec, where + " upper", m.group(3), c["interval"][1])
    led.same(sec, where + " word", m.group(4), c["word"])
    if m.group(5) is not None:
        led.num(sec, where + " change", m.group(5), change if change is not None else c["change"])


def part2(report: str, score: dict, theirs: dict) -> list[str]:
    """The gate table is checked against D49's own results.json (its differences are D49's run against stored files)."""
    led = Ledger()
    t = tables(report)
    gate = {r[0]: r for r in t["Gate: all checks pass"]}
    for k in ("G1", "G2", "G3a", "G3b", "G4"):
        g = [v for name, v in theirs["gate"].items() if name.startswith(k + "_")]
        led.same("gate", f"{k} values", int(gate[k][2]), sum(v["values_checked"] for v in g))
        worst = max(v["largest_difference"] for v in g)
        led.same("gate", f"{k} largest difference {worst:.3g}", float(gate[k][3]) == worst or abs(float(gate[k][3]) - worst) < 0.05 * worst, True)
    for p in POOLS:
        m = score["pools"][p]
        for row in t[f"{p}: shares (Question 1; post hoc, descriptive, measured)"]:
            if row[0].startswith("**"):
                for r, text in zip(RIVALS, row[3:6]):
                    check_cell(led, "shares", f"{p} all units {r}", text, m["q3"][r]["full"])
                continue
            u = "F2D_" + row[0]
            led.num("shares", f"{p} {row[0]} caption on unit", row[1], m["q1"]["m23"][u]["caption_on_unit"])
            for r, text in zip(RIVALS, row[2].split(" / ")):
                led.num("shares", f"{p} {row[0]} {r} on unit", text, m["q1"][r][u]["rival_on_unit"])
            for r, text in zip(RIVALS + ("catch_up",), row[3:7]):
                check_cell(led, "shares", f"{p} {row[0]} {r}", text, m["q1"][r][u])
        for row in t[f"{p}: leave one unit out (Question 3; post hoc, descriptive, measured)"]:
            if row[0].startswith("Carrier"):
                for r, text in zip(RIVALS, row[1:4]):
                    led.same("units out", f"{p} carriers {r}", text,
                             f"{short(m['q3'][r]['carrier_for_captions'])} / {short(m['q3'][r]['carrier_for_rival'])}")
                continue
            for r, text in zip(RIVALS, row[1:4]):
                check_cell(led, "units out", f"{p} without {row[0]} {r}", text, m["q3"][r]["without_unit"]["F2D_" + row[0]])
        head = f"{p}: leave one seed out (Question 2; post hoc, descriptive, measured). Scorer reading; keep reading in italics where it differs"
        for row in t[head]:
            q2 = m["q2"]
            if row[0].startswith("Largest"):
                for r, text in zip(RIVALS, row[2:5]):
                    want = (f"{q2['scorer']['contrasts'][r]['largest_lift']} / {q2['scorer']['contrasts'][r]['largest_drop']} "
                            f"({q2['keep']['contrasts'][r]['largest_lift']} / {q2['keep']['contrasts'][r]['largest_drop']})")
                    led.same("seeds out", f"{p} lift/drop {r}", text, want)
                continue
            s = row[0]
            led.same("seeds out", f"{p} without {s} routes", int(row[1]), q2["scorer"]["routes"][s])
            for r, text in zip(RIVALS, row[2:5]):
                scorer_text, _, keep_text = text.partition("; *keep ")
                check_cell(led, "seeds out", f"{p} without {s} {r} scorer", scorer_text, q2["scorer"]["contrasts"][r]["without_seed"][s])
                led.same("seeds out", f"{p} without {s} {r} keep printed iff it differs", bool(keep_text), s in q2["keep_differs"][r])
                if keep_text:
                    check_cell(led, "seeds out", f"{p} without {s} {r} keep", keep_text, q2["keep"]["contrasts"][r]["without_seed"][s])
            moved = q2["scorer"]["runs_whose_groups_differ_between_readings"][s]
            led.same("seeds out", f"{p} without {s} runs differ", row[5], ", ".join(str(moved[r]) for r in ROWS))
        for row in t[f"{p}: side by side (Question 4; post hoc, descriptive, measured)"]:
            u = "F2D_" + row[0]
            for r, text in zip(RIVALS, row[1:4]):
                share, _, roles = text.partition("; ")
                led.num("side by side", f"{p} {row[0]} {r} share", share.split()[0], m["q1"][r][u]["point"])
                led.same("side by side", f"{p} {row[0]} {r} word", share.split(" ", 1)[1], m["q1"][r][u]["word"])
                led.same("side by side", f"{p} {row[0]} {r} roles", roles, ", ".join(m["q4"]["movers"][r].get(u, [])) or "moves nothing")
    words = {True: "holds", False: "does not"}
    for row in t["Fixed statements"]:
        for p, text in zip(POOLS, row[1:4]):
            st, m = score["pools"][p]["statements"], score["pools"][p]
            if row[0].startswith("T1: the"):
                led.same("statements", f"{p} T1", text, words[st["T1"]["holds"]])
            elif row[0].startswith("T1, beside"):
                check_cell(led, "statements", f"{p} T1 beside", text, st["T1"]["carrier_share_of_minus_B3_infraction"])
            elif row[0].startswith("T2a"):
                led.same("statements", f"{p} T2a", text, words[st["T2"]["a_holds"]])
            elif row[0].startswith("T2b"):
                led.same("statements", f"{p} T2b", text, words[st["T2"]["b_holds"]])
            else:
                r = "B3_infraction" if "B3-infraction" in row[0] else "m23"
                printed = [x.split(" (")[0].strip() for x in text.split("; ")]
                led.same("statements", f"{p} T3 {r}", printed, [words[st["T3"][rd][r]["holds"]] for rd in ("scorer", "keep")])
                if "(" in text:
                    led.same("statements", f"{p} T3 {r} seeds", text.split("(")[1].split(")")[0],
                             f"{st['T3']['scorer'][r]['lift']} / {st['T3']['scorer'][r]['drop']} against "
                             f"{st['T3']['scorer']['B3_behaviour']['lift']} / {st['T3']['scorer']['B3_behaviour']['drop']}")
    return led.report()


# ---------- part 3 ----------

def part3(score: dict, theirs: dict) -> list[str]:
    led = Ledger()
    P = score["pools"]

    def share(p, r, u):
        return P[p]["q1"][r]["F2D_" + u]

    def full(p, r):
        return P[p]["q3"][r]["full"]

    def wo(p, r, u):
        return P[p]["q3"][r]["without_unit"]["F2D_" + u]

    def nums(sec, where, printed: list[str], values: list[float]):
        for i, (a, b) in enumerate(zip(printed, values, strict=True)):
            led.num(sec, f"{where} [{i}]", a, b)

    # header
    led.num("header", ":6 run seconds", "2.4", theirs["seconds"])
    nums("header", ":6 H28 lead", ["+0.021", "-0.027", "0.062"], [full("P5", "B3_behaviour")["point"], *full("P5", "B3_behaviour")["interval"]])
    # answer 1
    led.claim("answer 1", ":32 no B3-infraction share above or below 0, any pool",
             all(c["word"] == "includes 0" for p in POOLS for c in P[p]["q1"]["B3_infraction"].values()), True)
    nums("answer 1", ":33 CustomObstacles share of minus B3-infraction", ["+0.001", "-0.003", "+0.010"],
         [share(p, "B3_infraction", "CustomObstacles")["point"] for p in POOLS])
    nums("answer 1", ":33 B3-infraction on CustomObstacles", ["0.346", "0.350", "0.340"],
         [share(p, "B3_infraction", "CustomObstacles")["rival_on_unit"] for p in POOLS])
    nums("answer 1", ":34 caption on CustomObstacles", ["0.352", "0.333", "0.389"],
         [share(p, "B3_infraction", "CustomObstacles")["caption_on_unit"] for p in POOLS])
    nums("answer 1", ":34 B3-behaviour on CustomObstacles", ["0.163", "0.167", "0.158"],
         [share(p, "B3_behaviour", "CustomObstacles")["rival_on_unit"] for p in POOLS])
    for p, printed in zip(POOLS, (["+0.026", "0.012", "0.045"], ["+0.037", "0.013", "0.064"], ["+0.036", "0.011", "0.064"])):
        c = share(p, "catch_up", "CustomObstacles")
        nums("answer 1", f":35 {p} CustomObstacles catch-up", printed, [c["point"], *c["interval"]])
        led.claim("answer 1", f":36 {p} catch-up above 0 and largest (T1)", (c["word"], P[p]["statements"]["T1"]["holds"]), ("above 0", True))
    gap = {p: P[p]["rows"]["B3_infraction"] - P[p]["rows"]["B3_behaviour"] for p in POOLS}
    nums("answer 1", ":37 B3-infraction minus B3-behaviour", ["+0.021", "+0.028", "+0.035"], [gap[p] for p in POOLS])
    for p in POOLS:
        c = share(p, "catch_up", "CustomObstacles")["point"]
        led.claim("answer 1", f":36-37 {p} catch-up {c:.4f} more than the whole {gap[p]:.4f}",
                  c > gap[p], p in ("P5", "P3"))
    for p, printed in zip(POOLS, (["-0.077", "-0.116", "-0.025"], ["-0.075", "-0.138", "-0.003"], ["-0.081", "-0.123", "-0.023"])):
        c = share(p, "m23", "PedestriansOnRoad")
        nums("answer 1", f":39 {p} PedestriansOnRoad share of minus m23", printed, [c["point"], *c["interval"]])
        led.claim("answer 1", f":40 {p} below 0 and lowest", (c["word"], P[p]["statements"]["T2"]["b_holds"]), ("below 0", True))
        led.claim("answer 1", f":40-41 {p} larger in size than the contrast",
                  abs(c["point"]) > abs(full(p, "m23")["point"]) and full(p, "m23")["point"] < 0, p in ("P5", "P3"))
    nums("answer 1", ":41 m23 contrast P5, P3", ["-0.048", "-0.034"], [full("P5", "m23")["point"], full("P3", "m23")["point"]])
    nums("answer 1", ":41 m23 on PedestriansOnRoad", ["0.742", "0.663", "0.598"],
         [share(p, "m23", "PedestriansOnRoad")["rival_on_unit"] for p in POOLS])
    nums("answer 1", ":42 caption on PedestriansOnRoad", ["0.202", "0.288", "0.194"],
         [share(p, "m23", "PedestriansOnRoad")["caption_on_unit"] for p in POOLS])
    nums("answer 1", ":42 other units together", ["+0.029", "+0.041", "+0.090"],
         [full(p, "m23")["point"] - share(p, "m23", "PedestriansOnRoad")["point"] for p in POOLS])
    nums("answer 1", ":43 CustomObstacles share of minus m23", ["+0.025", "+0.034", "+0.048"],
         [share(p, "m23", "CustomObstacles")["point"] for p in POOLS])
    led.claim("answer 1", ":43 above 0 on P3 and P2 only", [share(p, "m23", "CustomObstacles")["word"] for p in POOLS],
             ["includes 0", "above 0", "above 0"])
    nums("answer 1", ":43-44 Animals share of minus m23, P5 and P2", ["+0.017", "+0.038", "0.079", "0.100"],
         [share("P5", "m23", "Animals")["point"], share("P2", "m23", "Animals")["point"],
          share("P5", "m23", "Animals")["rival_on_unit"], share("P2", "m23", "Animals")["rival_on_unit"]])
    led.claim("answer 1", ":44 T2 both halves, all pools", all(P[p]["statements"]["T2"]["a_holds"] and P[p]["statements"]["T2"]["b_holds"]
                                                             for p in POOLS), True)
    # answer 2
    for r, lo, hi in (("B3_infraction", "-0.013", "+0.013"), ("m23", "-0.025", "+0.029")):
        changes = [c["change"] for p in POOLS for rd in ("scorer", "keep") for c in P[p]["q2"][rd]["contrasts"][r]["without_seed"].values()]
        nums("answer 2", f":46-47 {r} seed-out change range, both readings", [lo, hi], [min(changes), max(changes)])
        led.claim("answer 2", f":47 no word change, {r}", any(c["word_changes"] for p in POOLS for rd in ("scorer", "keep")
                                                              for c in P[p]["q2"][rd]["contrasts"][r]["without_seed"].values()), False)
    lifts = {p: {r: (P[p]["q2"]["scorer"]["contrasts"][r]["largest_lift"], P[p]["q2"]["scorer"]["contrasts"][r]["largest_drop"]) for r in RIVALS}
             for p in POOLS}
    led.claim("answer 2", ":48-49 lift/drop", {p: lifts[p] for p in POOLS},
             {"P5": {"B3_behaviour": ("27", "28"), "B3_infraction": ("27", "28"), "m23": ("30", "31")},
              "P3": {"B3_behaviour": ("27", "28"), "B3_infraction": ("27", "28"), "m23": ("28", "27")},
              "P2": {"B3_behaviour": ("30", "31"), "B3_infraction": ("30", "31"), "m23": ("30", "31")}})
    led.claim("answer 2", ":53 the two readings give the same numbers for both new contrasts",
             max(P[p]["q2"]["largest_point_gap_between_readings"][r] for p in POOLS for r in ("B3_infraction", "m23")), 0.0)
    moved = {(p, s, row): n for p in POOLS for s, d in P[p]["q2"]["scorer"]["runs_whose_groups_differ_between_readings"].items()
             for row, n in d.items() if n}
    led.claim("answer 2", ":54-55 runs whose groups differ", sorted(moved),
             sorted([("P2", "30", "m23")] + [(p, s, "B3_behaviour") for p in POOLS for s in P[p]["q2"]["keep_differs"]["B3_behaviour"]]))
    led.claim("answer 2", ":55 m23 on P2 without 30, both readings, same score",
             P["P2"]["q2"]["scorer"]["rows"]["30"]["m23"] == P["P2"]["q2"]["keep"]["rows"]["30"]["m23"], True)
    led.claim("answer 2", ":55 six B3-behaviour cells move", sum(len(P[p]["q2"]["keep_differs"]["B3_behaviour"]) for p in POOLS), 6)
    # answer 3
    b3i = [c["change"] for p in POOLS for c in P[p]["q3"]["B3_infraction"]["without_unit"].values()]
    led.num("answer 3", ":57 B3-infraction moves by at most", "0.024", max(abs(x) for x in b3i))
    led.claim("answer 3", ":57 no word change, B3-infraction", any(c["word_changes"] for p in POOLS
                                                                   for c in P[p]["q3"]["B3_infraction"]["without_unit"].values()), False)
    led.claim("answer 3", ":58 FullyBlocked carrier for captions", [P[p]["q3"]["B3_infraction"]["carrier_for_captions"] for p in POOLS],
             ["F2D_FullyBlocked"] * 3)
    nums("answer 3", ":58 its drops", ["0.021", "0.024", "0.012"], [-wo(p, "B3_infraction", "FullyBlocked")["change"] for p in POOLS])
    led.claim("answer 3", ":58-59 carriers for the rival", [P[p]["q3"]["B3_infraction"]["carrier_for_rival"] for p in POOLS],
             ["F2D_Animals", "F2D_RightConstruction", "F2D_PedestriansOnRoad"])
    nums("answer 3", ":59-60 their lifts and the P2 runner-up", ["+0.011", "+0.012", "+0.0115", "+0.0111", "0.0005"],
         [wo("P5", "B3_infraction", "Animals")["change"], wo("P3", "B3_infraction", "RightConstruction")["change"],
          wo("P2", "B3_infraction", "PedestriansOnRoad")["change"], wo("P2", "B3_infraction", "Animals")["change"],
          wo("P2", "B3_infraction", "PedestriansOnRoad")["change"] - wo("P2", "B3_infraction", "Animals")["change"]])
    for p in POOLS:
        ch = {u: c["change"] for u, c in P[p]["q3"]["m23"]["without_unit"].items()}
        led.claim("answer 3", f":60 {p} m23 moves most without PedestriansOnRoad", max(ch, key=lambda u: abs(ch[u])), "F2D_PedestriansOnRoad")
    nums("answer 3", ":60 by", ["+0.082", "+0.085", "+0.103"], [wo(p, "m23", "PedestriansOnRoad")["change"] for p in POOLS])
    for p, printed, w in zip(POOLS, (["+0.034", "-0.016", "0.080"], ["+0.051", "-0.008", "0.119"], ["+0.112", "0.040", "0.186"]),
                             ("includes 0", "includes 0", "above 0")):
        c = wo(p, "m23", "PedestriansOnRoad")
        nums("answer 3", f":61 {p} minus m23 without PedestriansOnRoad", printed, [c["point"], *c["interval"]])
        led.claim("answer 3", f":61 {p} word", c["word"], w)
    led.claim("answer 3", ":62 CustomObstacles carrier for captions, m23", [P[p]["q3"]["m23"]["carrier_for_captions"] for p in POOLS],
             ["F2D_CustomObstacles"] * 3)
    nums("answer 3", ":62 its changes", ["-0.040", "-0.052", "-0.059"], [wo(p, "m23", "CustomObstacles")["change"] for p in POOLS])
    c = wo("P5", "m23", "CustomObstacles")
    nums("answer 3", ":62-63 P5 minus m23 without CustomObstacles", ["-0.088", "-0.158", "-0.004"], [c["point"], *c["interval"]])
    led.claim("answer 3", ":63 below 0, upper end within 0.008", (c["word"], abs(c["interval"][1]) <= 0.008), ("below 0", True))
    word_changes = sorted((p, r, short(u)) for p in POOLS for r in RIVALS for u, c in P[p]["q3"][r]["without_unit"].items() if c["word_changes"])
    led.claim("answer 3", "word changes on unit removal (named: P5 m23 CustomObstacles, P2 m23 PedestriansOnRoad)", word_changes,
             [("P2", "m23", "PedestriansOnRoad"), ("P5", "m23", "CustomObstacles")])
    # answer 4
    mv = {p: P[p]["q4"]["movers"] for p in POOLS}
    both = ["share for captions", "carrier for captions"]
    led.claim("answer 4", ":67 CustomObstacles, B3-behaviour, share and carrier on every pool",
             [mv[p]["B3_behaviour"].get("F2D_CustomObstacles") for p in POOLS], [both] * 3)
    led.claim("answer 4", ":67 CustomObstacles, m23, share and carrier on every pool",
             [mv[p]["m23"].get("F2D_CustomObstacles") for p in POOLS], [both] * 3)
    led.claim("answer 4", ":68 CustomObstacles moves minus B3-infraction on no pool",
             [mv[p]["B3_infraction"].get("F2D_CustomObstacles") for p in POOLS], [None] * 3)
    led.claim("answer 4", ":69 PedestriansOnRoad, m23, share and carrier on every pool",
             [mv[p]["m23"].get("F2D_PedestriansOnRoad") for p in POOLS], [["share for the rival", "carrier for the rival"]] * 3)
    led.claim("answer 4", ":69-70 PedestriansOnRoad, minus B3-infraction, only P2 as rival carrier",
             [mv[p]["B3_infraction"].get("F2D_PedestriansOnRoad") for p in POOLS], [None, None, ["carrier for the rival"]])
    led.claim("answer 4", ":70-71 PedestriansOnRoad moves minus B3-behaviour on no pool",
             [mv[p]["B3_behaviour"].get("F2D_PedestriansOnRoad") for p in POOLS], [None] * 3)
    led.claim("answer 4", ":72-73 FullyBlocked", [[mv[p][r].get("F2D_FullyBlocked") for r in RIVALS] for p in POOLS],
             [[None, ["carrier for captions"], None], [None, ["carrier for captions"], None],
              [["share for captions"], ["carrier for captions"], None]])
    led.claim("answer 4", ":72 FullyBlocked share of minus B3-infraction includes 0 everywhere",
             [share(p, "B3_infraction", "FullyBlocked")["word"] for p in POOLS], ["includes 0"] * 3)
    c = share("P2", "B3_behaviour", "FullyBlocked")
    nums("answer 4", ":73 FullyBlocked P2 B3-behaviour share", ["+0.013", "0.001", "0.047"], [c["point"], *c["interval"]])
    led.claim("answer 4", ":75-76 Animals", [[mv[p][r].get("F2D_Animals") for r in RIVALS] for p in ("P5", "P2")],
             [[None, ["carrier for the rival"], ["share for captions"]], [["carrier for the rival"], None, ["share for captions"]]])
    led.claim("answer 4", ":75 P3 has no Animals unit", "F2D_Animals" in P["P3"]["units"], False)
    led.claim("answer 4", ":76-77 PedestrianCrowd", [[mv[p][r].get("F2D_PedestrianCrowd") for r in RIVALS] for p in POOLS if "F2D_PedestrianCrowd" in P[p]["units"]],
             [[["carrier for the rival"], None, None]])
    led.claim("answer 4", ":77 RightConstruction", [[mv[p][r].get("F2D_RightConstruction") for r in RIVALS] for p in POOLS if "F2D_RightConstruction" in P[p]["units"]],
             [[None, None, None], [["carrier for the rival"], ["carrier for the rival"], None]])
    led.claim("answer 4", ":78 BadParking moves nothing", [mv[p][r].get("F2D_BadParking") for p in POOLS for r in RIVALS], [None] * 9)
    # Monte Carlo section
    pc = P["P5"]["q1"]
    led.claim("Monte Carlo", ":248-249 PedestrianCrowd ends exactly 0",
             (pc["B3_behaviour"]["F2D_PedestrianCrowd"]["interval"][1], pc["catch_up"]["F2D_PedestrianCrowd"]["interval"][1]), (0.0, 0.0))
    nums("Monte Carlo", ":249 share of draws at exactly 0 (percent)", ["12.75", "12.75"],
         [100 * pc["B3_behaviour"]["F2D_PedestrianCrowd"]["draws_at_exactly_0"], 100 * pc["catch_up"]["F2D_PedestrianCrowd"]["draws_at_exactly_0"]])
    listed = {  # report.md:236-247, as printed
        ("P5", "q1/m23/F2D_Animals", "lower"): "0.0055", ("P5", "q1/catch_up/F2D_Animals", "lower"): "0.0003",
        ("P5", "q1/catch_up/F2D_PedestriansOnRoad", "lower"): "0.0008", ("P5", "q3/m23/without_unit/F2D_CustomObstacles", "upper"): "-0.0040",
        ("P3", "q1/B3_behaviour/F2D_CustomObstacles", "lower"): "0.0061", ("P3", "q1/m23/F2D_CustomObstacles", "lower"): "0.0067",
        ("P3", "q1/m23/F2D_PedestriansOnRoad", "upper"): "-0.0032", ("P2", "q1/B3_behaviour/F2D_FullyBlocked", "lower"): "0.0012",
        ("P5", "q1/B3_infraction/F2D_Animals", "upper"): "0.0073", ("P5", "q1/B3_infraction/F2D_BadParking", "lower"): "-0.0055",
        ("P5", "q1/B3_infraction/F2D_PedestrianCrowd", "upper"): "0.0026", ("P5", "q1/m23/F2D_CustomObstacles", "lower"): "-0.0049",
        ("P5", "q1/m23/F2D_PedestrianCrowd", "upper"): "0.0041", ("P5", "q1/m23/F2D_RightConstruction", "upper"): "0.0044",
        ("P5", "q1/catch_up/F2D_BadParking", "upper"): "0.0056", ("P5", "q1/catch_up/F2D_RightConstruction", "upper"): "0.0037",
        ("P3", "q1/B3_behaviour/F2D_PedestriansOnRoad", "lower"): "-0.0023", ("P3", "q1/catch_up/F2D_PedestriansOnRoad", "lower"): "-0.0003",
        ("P2", "q1/B3_infraction/F2D_BadParking", "lower"): "-0.0053", ("P2", "q1/B3_infraction/F2D_FullyBlocked", "lower"): "-0.0019",
        ("P2", "q1/catch_up/F2D_Animals", "upper"): "0.0030", ("P2", "q1/catch_up/F2D_FullyBlocked", "lower"): "-0.0041",
        ("P2", "q1/catch_up/F2D_PedestriansOnRoad", "lower"): "-0.0066",
        ("P2", "q2/scorer/contrasts/B3_infraction/without_seed/30", "lower"): "-0.0043",
        ("P2", "q2/keep/contrasts/B3_infraction/without_seed/30", "lower"): "-0.0043",
        ("P5", "q3/m23/without_unit/F2D_Animals", "upper"): "0.0067", ("P2", "q3/B3_behaviour/without_unit/F2D_FullyBlocked", "lower"): "-0.0018",
        ("P5", "q1/B3_behaviour/F2D_PedestrianCrowd", "upper"): "0.0", ("P5", "q1/catch_up/F2D_PedestrianCrowd", "upper"): "0.0"}
    found = {}
    for e in score["near_zero_ends"]:
        p, rest = e["where"].split("/", 1)
        found[(p, rest, e["end"])] = e["value"]
    for key, text in listed.items():
        if key in found:
            led.num("Monte Carlo", f"{key}", text, found[key])
        else:
            led.bad.append(f"Monte Carlo | {key}: listed, but not within 0.008 in the recount")
    led.claim("Monte Carlo", "every recount end within 0.008 is listed", sorted(set(found) - set(listed)), [])
    # proposed findings line, :279-284
    c = share("P5", "B3_infraction", "CustomObstacles")
    nums("findings line", "0.346 against 0.352", ["0.346", "0.352"], [c["rival_on_unit"], c["caption_on_unit"]])
    c = share("P5", "catch_up", "CustomObstacles")
    nums("findings line", "catch-up, whole", ["+0.026", "0.012", "0.045", "+0.021"], [c["point"], *c["interval"], gap["P5"]])
    led.claim("findings line", "no P5 share of the tie above or below 0",
             all(c["word"] == "includes 0" for c in P["P5"]["q1"]["B3_infraction"].values()), True)
    led.claim("findings line", "P5 minus B3-infraction includes 0 with any one seed or unit left out",
             all(c["word"] == "includes 0" for c in list(P["P5"]["q3"]["B3_infraction"]["without_unit"].values())
                 + [x for rd in ("scorer", "keep") for x in P["P5"]["q2"][rd]["contrasts"]["B3_infraction"]["without_seed"].values()]), True)
    c = share("P5", "m23", "PedestriansOnRoad")
    nums("findings line", "PedestriansOnRoad share, contrast, m23 on unit", ["-0.077", "-0.116", "-0.025", "-0.048", "0.742"],
         [c["point"], *c["interval"], full("P5", "m23")["point"], c["rival_on_unit"]])
    led.claim("findings line", "without PedestriansOnRoad the caption row leads m23 at the point on all three pools",
             all(wo(p, "m23", "PedestriansOnRoad")["point"] > 0 for p in POOLS), True)
    c, c2 = wo("P5", "m23", "PedestriansOnRoad"), wo("P2", "m23", "PedestriansOnRoad")
    nums("findings line", "+0.034 [-0.016, 0.080]; +0.112 [0.040, 0.186]", ["+0.034", "-0.016", "0.080", "+0.112", "0.040", "0.186"],
         [c["point"], *c["interval"], c2["point"], *c2["interval"]])
    return led.report()


# ---------- part 4 ----------

def word(iv: list[float]) -> str:
    return "above 0" if iv[0] > 0 else "below 0" if iv[1] < 0 else "includes 0"


def part4(score: dict) -> list[str]:
    base, streams = score["seed0_intervals"], score["streams"]
    near = {(e["where"], e["end"]) for e in score["near_zero_ends"]}
    out = [f"intervals per stream: {sum(len(v) for v in base.values())} (Questions 1 to 3, both readings in Question 2)"]
    moves = []
    for s, pools in streams.items():
        for p in POOLS:
            for where, iv in pools[p].items():
                for i, side in enumerate(("lower", "upper")):
                    moves.append((abs(iv[i] - base[p][where][i]), s, where, side, base[p][where][i], iv[i]))
    out.append("largest moves of any end (seed 0 -> other stream):")
    out += [f"  {m:.4f} seed {s} {w} {side}: {a:+.5f} -> {b:+.5f}" for m, s, w, side, a, b in sorted(moves, reverse=True)[:8]]
    within = [m for m in moves if abs(m[4]) <= 0.008]
    out.append(f"largest move of an end within 0.008 of 0 at seed 0: {max(within)[0]:.4f}")
    for label, chosen in (("second stream (seed 42, 2,000 draws)", ["42"]), ("ten more streams (seeds 1 to 10, 2,000 draws each)",
                                                                             [s for s in streams if s != "42"])):
        out.append(f"interval words that differ from seed 0, {label}:")
        changed = {}
        for s in chosen:
            for p in POOLS:
                for where, iv in streams[s][p].items():
                    if word(iv) != word(base[p][where]):
                        changed.setdefault(where, []).append((s, iv))
        for where, rows in sorted(changed.items()):
            p, b = where.split("/")[0], base[where.split("/")[0]][where]
            ends = [side for i, side in enumerate(("lower", "upper")) if any((iv[i] > 0) != (b[i] > 0) or (iv[i] < 0) != (b[i] < 0) for _, iv in rows)]
            named = all((where, side) in near for side in ends)
            out.append(f"  {where}: seed 0 [{b[0]:+.5f}, {b[1]:+.5f}] {word(b)}; "
                       + "; ".join(f"seed {s} [{iv[0]:+.5f}, {iv[1]:+.5f}] {word(iv)}" for s, iv in rows)
                       + f"; end named in D49's band list: {named}")
        if not changed:
            out.append("  none")
    sign = lambda x: (x > 0) - (x < 0)
    out.append("ends whose sign (-, 0, +) differs from seed 0, second stream (seed 42):")
    for p in POOLS:
        for where, iv in streams["42"][p].items():
            for i, side in enumerate(("lower", "upper")):
                b = base[p][where][i]
                if sign(iv[i]) != sign(b):
                    out.append(f"  {where} {side}: {b:+.5f} -> {iv[i]:+.5f}; word {word(base[p][where])} -> {word(iv)}; "
                               f"named in D49's band list: {(where, side) in near}")
    out.append("every end within 0.008 of 0 at seed 0: value at seed 42, range over seeds 1 to 10, words that differ:")
    for e in score["near_zero_ends"]:
        p, i = e["where"].split("/")[0], 0 if e["end"] == "lower" else 1
        vals = {s: streams[s][p][e["where"]] for s in streams}
        others = [v[i] for s, v in vals.items() if s != "42"]
        flips = [s for s, v in vals.items() if word(v) != word(base[p][e["where"]])]
        out.append(f"  {e['where']} {e['end']}: seed 0 {e['value']:+.5f}; seed 42 {vals['42'][i]:+.5f}; "
                   f"seeds 1-10 {min(others):+.5f} to {max(others):+.5f}; word differs in {flips or 'none'}")
    return out


PAPER = REPO / "docs/mock-paper/neurips/main.tex"
PAPER_D49 = ("the infraction log nearly matches captions on that unit (0.346 against 0.352; behaviour 0.163)",
             r"term alone gives it $+0.026$ $[0.012, 0.045]$ over behaviour, more than its whole lead of $+0.021$",
             "no unit's term in caption minus the infraction log excludes 0",
             "m23 leads captions through PedestriansOnRoad, where it scores 0.742 against 0.202",
             r"unit's term is $-0.077$ $[-0.116, -0.025]$ of the $-0.048$",
             r"without it captions lead m23 at the point ($+0.034$",
             "Leaving out one seed moves either contrast by at most 0.013 and changes neither word")


def part5(score: dict, theirs: dict) -> list[str]:
    """The D49 sentences review r54 printed in the mock paper's Appendix E (P5, the primary pool)."""
    led = Ledger()
    text = " ".join(line.strip() for line in PAPER.read_text().splitlines() if not line.lstrip().startswith("%"))
    for phrase in PAPER_D49:
        led.claim("paper", f"phrase in main.tex: {phrase[:50]}...", phrase in text, True)
    P, streams = score["pools"]["P5"], score["streams"]
    co, ped = P["q1"]["B3_infraction"]["F2D_CustomObstacles"], P["q1"]["m23"]["F2D_PedestriansOnRoad"]
    catch, out_ped = P["q1"]["catch_up"]["F2D_CustomObstacles"], P["q3"]["m23"]["without_unit"]["F2D_PedestriansOnRoad"]
    gap = P["rows"]["B3_infraction"] - P["rows"]["B3_behaviour"]
    for printed, value in zip(("0.346", "0.352", "0.163", "+0.026", "0.012", "0.045", "+0.021", "0.742", "0.202",
                               "-0.077", "-0.116", "-0.025", "-0.048", "+0.034", "-0.016", "0.080"),
                              (co["rival_on_unit"], co["caption_on_unit"], P["q1"]["B3_behaviour"]["F2D_CustomObstacles"]["rival_on_unit"],
                               catch["point"], *catch["interval"], gap, ped["rival_on_unit"], ped["caption_on_unit"],
                               ped["point"], *ped["interval"], P["q3"]["m23"]["full"]["point"], out_ped["point"], *out_ped["interval"])):
        led.num("paper", f"P5 {printed}", printed, value)
    led.claim("paper", "catch-up more than the whole lead", catch["point"] > gap, True)
    led.claim("paper", "no B3-infraction share excludes 0, any pool",
              all(c["word"] == "includes 0" for p in POOLS for c in score["pools"][p]["q1"]["B3_infraction"].values()), True)
    led.claim("paper", "captions lead m23 at the point without PedestriansOnRoad", out_ped["point"] > 0, True)
    changes = [c for rd in ("scorer", "keep") for r in ("B3_infraction", "m23")
               for c in P["q2"][rd]["contrasts"][r]["without_seed"].values()]
    led.num("paper", "P5 seed-out move, at most (both readings)", "0.013", max(abs(c["change"]) for c in changes))
    led.claim("paper", "P5 seed-out changes neither word", any(c["word_changes"] for c in changes), False)
    printed_iv = {"q1/catch_up/F2D_CustomObstacles": "above 0", "q1/m23/F2D_PedestriansOnRoad": "below 0",
                  "q3/m23/without_unit/F2D_PedestriansOnRoad": "includes 0"}
    for where, w in printed_iv.items():
        led.claim("paper", f"{where} word in all 12 streams", sorted({word(s["P5"][f"P5/{where}"]) for s in streams.values()} | {w}), [w])
    seed_out = [word(s["P5"][k]) == word(score["seed0_intervals"]["P5"][k]) for s in streams.values()
                for k in s["P5"] if "/q2/" in k and ("B3_infraction" in k or "m23" in k)]
    led.claim("paper", "P5 seed-out words in all 12 streams equal seed 0", all(seed_out), True)
    return led.report()


def main():
    theirs = json.loads((D49 / "results.json").read_text())
    score = json.loads((HERE / "score.json").read_text())
    report = (D49 / "report.md").read_text()
    for title, lines in (("PART 1: results.json at full precision", part1(theirs, score)),
                         ("PART 2: report.md tables", part2(report, score, theirs)),
                         ("PART 3: report.md prose and proposed findings line", part3(score, theirs)),
                         ("PART 4: other bootstrap streams", part4(score)),
                         ("PART 5: the D49 sentences in docs/mock-paper/neurips/main.tex", part5(score, theirs))):
        print(f"\n{title}\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
