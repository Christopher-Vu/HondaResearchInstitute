"""Code audit r52: the recount against D58's results.json, field by field (seed 58), and within Monte Carlo error (seed 52).

Also: the studies' committed per-unit parts against their margins (from their results.json alone), the median split's answers,
the protocol's carrier edge rule against D58's, the input files against D56's and D57's recorded hashes.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261226-r52/compare.py > .../compare.txt
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D58 = json.loads((REPO / "results/h21/d58-size-null-per-unit/results.json").read_text())
MINE = {s: json.loads((HERE / f"recount-seed{s}.json").read_text()) for s in (58, 52)}
STUDY = {k: json.loads((REPO / "results/h21" / v / "results.json").read_text()) for k, v in
         {"d54": "d54-h28-size-null", "d55": "d55-h28-rival-size-null", "d56": "d56-h21b-size-null",
          "d57": "d57-h27-size-null"}.items()}
METRICS = ("rank_averaged", "top10")
ROW_KEYS = ("real", "mu", "nu", "sd", "nu_D", "mu_D", "M_D", "A", "S", "E", "M", "B", "R")
UNIT_KEYS = ("real", "mu", "nu", "sd", "a", "b")
PRIMARY = ("H28", "H21b", "H27")
CONTRASTS = {"H28": [("caption", "B3_behaviour"), ("caption", "B3_infraction")], "H21b": [("m23", "B3_behaviour")],
             "H21b_named": [("m23", "B3_behaviour")], "H27": [("m23", "B3_behaviour")],
             "H27_three_seed": [("m23", "B3_behaviour")]}


def cells(splits: dict):
    for cell, rows in splits.items():
        for row, by_metric in rows.items():
            for m in METRICS:
                yield cell, row, m


def same_stream(mine: dict) -> None:
    """Seed 58: every number and word of D58's results.json against the recount."""
    diffs, words, n_num, n_word = [], [], 0, 0

    def num(name, a, b):
        nonlocal n_num
        n_num += 1
        diffs.append((abs(a - b), name))

    def word(name, a, b):
        nonlocal n_word
        n_word += 1
        if a != b:
            words.append(f"{name}: D58 {a!r}, recount {b!r}")

    for cell, row, m in cells(D58["splits"]):
        theirs, ours = D58["splits"][cell][row][m], mine["splits"][cell][row][m]
        for k in ROW_KEYS:
            num(f"{cell} {row} {m} {k}", theirs[k], ours[k])
        for u, v in theirs["units"].items():
            for k in UNIT_KEYS:
                num(f"{cell} {row} {m} {u} {k}", v[k], ours["units"][u][k])
        rt, ro = D58["readings"][cell][row][m], mine["readings"][cell][row][m]
        word(f"{cell} {row} {m} read", rt["read"], ro["read"])
        if not rt["read"]:
            continue
        for u, v in rt["units"].items():
            num(f"{cell} {row} {m} {u} share", v["share"], ro["shares"][u])
            word(f"{cell} {row} {m} {u} word", v["word"], ro["words"][u][0])
            word(f"{cell} {row} {m} {u} edge", v["edge"], ro["words"][u][1])
        word(f"{cell} {row} {m} carriers", rt["carriers"]["units"], ro["carriers"]["units"])
        num(f"{cell} {row} {m} carriers sum", rt["carriers"]["sum"], ro["carriers"]["sum"])
        word(f"{cell} {row} {m} carriers edge (D58 rule)", rt["carriers"]["edge"],
             ro["carriers"]["edge"] or ro["carriers"]["edge_before"])
        ms, mo = rt["median_split"], ro["median"]
        word(f"{cell} {row} {m} median read", ms["read"], mo["read"])
        if ms["read"]:
            for u, x in ms["shares"].items():
                num(f"{cell} {row} {m} {u} median share", x, mo["shares"][u])
            word(f"{cell} {row} {m} median carriers", ms["carriers"]["units"], mo["carriers"]["units"])
            word(f"{cell} {row} {m} median word (list)", ms["word"] == "the median split agrees", mo["agrees_as_list"])
    a, b = D58["answers"], mine["answers"]
    for cell, v in a["Q1"].items():
        word(f"Q1 {cell}", v["word"], b["Q1"][cell]["word"])
        num(f"Q1 {cell} PedestriansOnRoad", v["PedestriansOnRoad"], b["Q1"][cell]["PedestriansOnRoad"])
        num(f"Q1 {cell} named sum", v["named_units_sum"], b["Q1"][cell]["named_sum"])
    word("Q2 word", a["Q2"]["CustomObstacles"]["word"], b["Q2"]["word"])
    num("Q2 share", a["Q2"]["CustomObstacles"]["share"], b["Q2"]["share"])
    word("Q2 carriers", a["Q2"]["carriers"]["units"], b["Q2"]["carriers"])
    for row, v in a["Q3"].items():
        word(f"Q3 {row}", v["word"], b["Q3"][row]["word"])
        word(f"Q3 {row} cells", v["cells"], b["Q3"][row]["cells"])
    agree = [mine["readings"][c][r]["rank_averaged"]["median"]["agrees_as_list"] for c in PRIMARY
             for r in mine["readings"][c] if mine["readings"][c][r]["rank_averaged"]["read"]
             and mine["readings"][c][r]["rank_averaged"]["median"]["read"]]
    word("median split agreement (read, agree)", (a["median_split"]["read"], a["median_split"]["agree"]),
         (len(agree), sum(agree)))
    for key, by_metric in D58["contrasts"].items():
        cell, pair = key.split(": ")
        first, second = pair.split(" minus ")
        for m, v in by_metric.items():
            one, two = mine["splits"][cell][first][m]["units"], mine["splits"][cell][second][m]["units"]
            delta = {u: one[u]["a"] - two[u]["a"] for u in one}
            for u, x in v["per_unit"].items():
                num(f"contrast {key} {m} {u}", x, delta[u])
            num(f"contrast {key} {m} mean", v["mean"], float(np.mean(list(delta.values()))))
            num(f"contrast {key} {m} committed d", v["committed_d"], committed_d(cell, second, m))
    g = D58["gate"]
    word("G1 values", g["G1"]["values_checked"], mine["gate"]["G1"]["values"])
    num("G1 largest", g["G1"]["largest"]["difference"], mine["gate"]["G1"]["largest"])
    word("G2 values", g["G2"]["values_checked"], mine["gate"]["G2"]["values"])
    word("G2 largest check", g["G2"]["largest"]["check"].replace("mu_u-mu_D,u", ""),
         mine["gate"]["G2"]["largest"]["check"].replace("mu_u-mu_D,u", ""))
    num("G2 largest", g["G2"]["largest"]["difference"], mine["gate"]["G2"]["largest"]["difference"])
    num("G2 bound", g["G2"]["largest"]["bound"], mine["gate"]["G2"]["largest"]["bound"])
    worst = max(diffs)
    print(f"Seed 58 against D58: {n_num} numbers, largest difference {worst[0]:.3g} ({worst[1]}); "
          f"{n_word} words, flags and sets, {len(words)} differ")
    for w in words:
        print("  differs:", w)


def committed_d(cell: str, second: str, m: str) -> float:
    if cell == "H28":
        return STUDY["d55"]["comparison"][second][m]["difference"]
    if cell.startswith("H21b"):
        return STUDY["d56"]["comparison"]["primary" if cell == "H21b" else "named"][m]["difference"]
    return STUDY["d57"]["pools"]["two_seed" if cell == "H27" else "three_seed"]["comparison"][m]["difference"]


def se_of(mcse: dict, k: str, u: str | None = None) -> float | None:
    """The Monte Carlo SE of a field, from the resampled draws; None where no SE is formed."""
    if u is None:
        return {"nu": mcse["nu"], "E": mcse["nu"], "S": mcse["S"], "A": mcse["A"], "M": mcse["A"],
                "B": mcse["B"], "R": mcse["B"], "mu": None}.get(k)
    return {"mu": mcse["mu_u"][u], "a": mcse["mu_u"][u], "nu": mcse["nu_u"][u], "b": mcse["nu_u"][u]}.get(k)


def fresh_stream(new: dict, old: dict) -> None:
    """Seed 52 against D58 (seed 58): each gap over the combined SE of the two streams, and every word change."""
    z, gaps, changes, kept = [], {}, [], []
    for cell, row, m in cells(D58["splits"]):
        theirs, ours = D58["splits"][cell][row][m], new["splits"][cell][row][m]
        se_new, se_old = new["mcse"][cell][row][m], old["mcse"][cell][row][m]
        for k in ROW_KEYS:
            gap = abs(theirs[k] - ours[k])
            gaps[k] = max(gaps.get(k, 0.0), gap)
            s = se_of(se_new, k)
            if s:
                z.append((gap / np.hypot(s, se_of(se_old, k)), f"{cell} {row} {m} {k}"))
        for u, v in theirs["units"].items():
            for k in UNIT_KEYS:
                gap = abs(v[k] - ours["units"][u][k])
                gaps[f"unit {k}"] = max(gaps.get(f"unit {k}", 0.0), gap)
                s = se_of(se_new, k, u)
                if s:
                    z.append((gap / np.hypot(s, se_of(se_old, k, u)), f"{cell} {row} {m} {u} {k}"))
        rt, ro = D58["readings"][cell][row][m], new["readings"][cell][row][m]
        if rt["read"] != ro["read"]:
            changes.append(f"{cell} {row} {m}: read {rt['read']} -> {ro['read']}")
            continue
        if not rt["read"]:
            continue
        for u, v in rt["units"].items():
            s = np.hypot(se_new["shares"][u], old["mcse"][cell][row][m]["shares"][u])
            z.append((abs(v["share"] - ro["shares"][u]) / s, f"{cell} {row} {m} {u} share"))
            gaps["share"] = max(gaps.get("share", 0.0), abs(v["share"] - ro["shares"][u]))
            if v["word"] != ro["words"][u][0]:
                changes.append(f"{cell} {row} {m} {u}: {v['word']} ({v['share']:.4f}) -> {ro['words'][u][0]} "
                               f"({ro['shares'][u]:.4f})")
        if set(rt["carriers"]["units"]) != set(ro["carriers"]["units"]):
            changes.append(f"{cell} {row} {m} carriers: {rt['carriers']['units']} -> {ro['carriers']['units']}")
        if rt["median_split"]["read"] and ro["median"]["read"] and \
                (rt["median_split"]["word"] == "the median split agrees") != ro["median"]["agrees_as_list"]:
            changes.append(f"{cell} {row} {m} median split: {rt['median_split']['word']} -> agrees "
                           f"{ro['median']['agrees_as_list']}")
        kept.append((old["mcse"][cell][row][m]["carriers_kept"], f"{cell} {row} {m}"))
    for q in ("Q1",):
        for cell, v in D58["answers"][q].items():
            if v["word"] != new["answers"][q][cell]["word"]:
                changes.append(f"Q1 {cell}: {v['word']} -> {new['answers'][q][cell]['word']}")
    if D58["answers"]["Q2"]["CustomObstacles"]["word"] != new["answers"]["Q2"]["word"]:
        changes.append("Q2 word changes")
    for row, v in D58["answers"]["Q3"].items():
        if v["word"] != new["answers"]["Q3"][row]["word"]:
            changes.append(f"Q3 {row}: {v['word']} -> {new['answers']['Q3'][row]['word']}")
    z.sort(reverse=True)
    vals = np.array([x for x, _ in z])
    print(f"\nSeed 52 against D58 (seed 58), 10,000 draws each: {len(z)} numbers with an SE; largest gap "
          f"{z[0][0]:.2f} combined SEs ({z[0][1]}); {int((vals > 2).sum())} above 2, {int((vals > 3).sum())} above 3")
    print("  largest absolute gaps: " + ", ".join(f"{k} {v:.5f}" for k, v in gaps.items()))
    print(f"  word, carrier-set and answer changes: {len(changes)}")
    for c in changes:
        print("   ", c)
    print("  Carrier set kept under resampling of seed 58's draws (fraction of 200), lowest five:")
    for frac, name in sorted(kept)[:5]:
        print(f"    {name}: {frac:.2f}")


def mc_sizes(mine: dict) -> None:
    """The Monte Carlo SEs that set the tolerance."""
    take = {"nu": [], "A": [], "S": [], "B": [], "mu_u": [], "nu_u": [], "shares": []}
    for cell, row, m in cells(mine["splits"]):
        e = mine["mcse"][cell][row][m]
        for k in ("nu", "A", "S", "B"):
            take[k].append(e[k])
        take["mu_u"] += list(e["mu_u"].values())
        take["nu_u"] += list(e["nu_u"].values())
        if "shares" in e and m == "rank_averaged":
            take["shares"] += list(e["shares"].values())
    print("\nMonte Carlo SE of one 10,000-draw stream (seed 58, resampled 200 times), range over all fields:")
    for k, v in take.items():
        print(f"  {k}: {min(v):.6f} to {max(v):.6f}")


def committed_parts() -> None:
    """From each study's results.json alone: mean of per-unit (real - null mean) = real - null mean; plus the committed
    skew (mean - median) it is the margin; mean of per-unit real = real row."""
    worst = {"parts vs real-mean": 0.0, "parts + skew vs margin": 0.0, "unit reals vs row": 0.0, "margin vs real-median": 0.0}
    count = 0

    def check(readings: dict, per_unit: dict, real: float, margin_key: str):
        nonlocal count
        r = readings["rank_averaged"]
        parts = np.mean([v["real_minus_null_mean"] for v in per_unit.values()])
        mean, median = r["null"]["mean"], r["null"]["quantiles"]["50"]
        worst["parts vs real-mean"] = max(worst["parts vs real-mean"], abs(parts - (real - mean)))
        worst["parts + skew vs margin"] = max(worst["parts + skew vs margin"], abs(parts + mean - median - r[margin_key]))
        worst["unit reals vs row"] = max(worst["unit reals vs row"], abs(np.mean([v["real"] for v in per_unit.values()]) - real))
        worst["margin vs real-median"] = max(worst["margin vs real-median"], abs(real - median - r[margin_key]))
        count += 1

    d54 = STUDY["d54"]
    check(d54["readings"], d54["per_unit"], d54["readings"]["rank_averaged"]["places"]["caption"]["value"], "members_part")
    for row in ("B3_behaviour", "B3_infraction"):
        x = STUDY["d55"]["readings"][row]
        check(x, STUDY["d55"]["per_unit"][row], x["rank_averaged"]["real"]["value"], "margin")
    for row, sets in STUDY["d56"]["readings"].items():
        for s, x in sets.items():
            check(x, STUDY["d56"]["per_unit"][row][s], x["rank_averaged"]["real"]["value"], "margin")
    for pool in STUDY["d57"]["pools"].values():
        for row, x in pool["readings"].items():
            check(x, pool["per_unit"][row], x["rank_averaged"]["real"]["value"], "margin")
    print(f"\nCommitted per-unit parts against the studies' own margins ({count} rank-averaged row-cells, read from "
          "D54 to D57's results.json, no recount):")
    for k, v in worst.items():
        print(f"  largest |{k}|: {v:.2e}")


def identity(mine: dict) -> None:
    worst = max(abs(s["A"] + s["S"] + s["E"] - s["M_D"]) for c, r, m in cells(mine["splits"])
                for s in [mine["splits"][c][r][m]])
    mean_a = max(abs(np.mean([v["a"] for v in s["units"].values()]) - s["A"]) for c, r, m in cells(mine["splits"])
                 for s in [mine["splits"][c][r][m]])
    real_mean = max(abs(np.mean([v["real"] for v in s["units"].values()]) - s["real"]) for c, r, m in cells(mine["splits"])
                    for s in [mine["splits"][c][r][m]])
    print(f"\nRecount identity (seed 58, every cell, row and metric): |A + S + E - M_D| <= {worst:.1e}; "
          f"|mean a_u - A| <= {mean_a:.1e}; |mean real_u - real| <= {real_mean:.1e}")
    rs = [mine["splits"][c][r]["rank_averaged"]["R"] for c in PRIMARY for r in mine["splits"][c]]
    top = [mine["splits"][c][r]["top10"]["R"] for c in PRIMARY for r in mine["splits"][c]]
    print(f"  median-split remainder R, primary rank-averaged: {min(rs):+.4f} to {max(rs):+.4f}, |R| > 0.001 in "
          f"{sum(abs(x) > 0.001 for x in rs)} of {len(rs)}; top-10 {min(top):+.4f} to {max(top):+.4f}, "
          f"{sum(abs(x) > 0.001 for x in top)} of {len(top)}")
    s_all = [mine["splits"][c][r][m]["S"] for c, r, m in cells(mine["splits"])]
    s_ra = [mine["splits"][c][r]["rank_averaged"]["S"] for c in mine["splits"] for r in mine["splits"][c]]
    print(f"  skew S: rank-averaged {min(s_ra):+.4f} to {max(s_ra):+.4f}; both metrics {min(s_all):+.4f} to {max(s_all):+.4f}")


def median_answers(mine: dict) -> None:
    a, b = mine["answers"], mine["answers_median_split"]
    print("\nAnswers from the brief's median split (seed 58) against the mean split:")
    for cell in a["Q1"]:
        print(f"  Q1 {cell}: {b['Q1'][cell]['word']} (mean split: {a['Q1'][cell]['word']}; PedestriansOnRoad "
              f"{b['Q1'][cell].get('PedestriansOnRoad', float('nan')):.3f} against {a['Q1'][cell].get('PedestriansOnRoad', float('nan')):.3f})")
    print(f"  Q2: {b['Q2']['word']} ({b['Q2']['share']:.3f}; mean split {a['Q2']['share']:.3f}); carriers "
          f"{b['Q2']['carriers']} against {a['Q2']['carriers']}")
    for row in a["Q3"]:
        print(f"  Q3 {row}: {b['Q3'][row]['word']} (mean split: {a['Q3'][row]['word']}); median-split cells "
              f"{b['Q3'][row]['cells']}")
    print("  Where the median split's carriers differ from the mean split's (every cell, rank-averaged):")
    for cell, rows in mine["readings"].items():
        for row, r in rows.items():
            x = r["rank_averaged"]
            if x["read"] and x["median"]["read"] and not x["median"]["agrees_as_set"]:
                print(f"    {cell} {row}: mean {x['carriers']['units']} ({x['carriers']['sum']:.4f}) median "
                      f"{x['median']['carriers']['units']} ({x['median']['carriers']['sum']:.4f})")
            elif x["read"] and x["median"]["read"] and not x["median"]["agrees_as_list"]:
                print(f"    {cell} {row}: same set, different order: {x['carriers']['units']} {x['median']['carriers']['units']}")


def edges(mine: dict) -> None:
    print("\nEdge marks (seed 58, rank-averaged), protocol rule against D58's:")
    for cell, rows in mine["readings"].items():
        for row, r in rows.items():
            x = r["rank_averaged"]
            if not x["read"]:
                continue
            c = x["carriers"]
            if c["edge"] or c["edge_before"]:
                print(f"  {cell} {row} carriers {[u[4:] for u in c['units']]} sum {c['sum']:.4f}: protocol edge {c['edge']}, "
                      f"sum before the last carrier within 0.01 {c['edge_before']}")
            for u, (w, e) in x["words"].items():
                if e:
                    print(f"  {cell} {row} {u[4:]} share {x['shares'][u]:.4f} {w} (edge)")


def inputs() -> None:
    recorded = dict(STUDY["d56"]["inputs_sha256"])
    for pool in STUDY["d57"]["pools"].values():
        recorded |= pool["inputs_sha256"]
    bad = [p for p, h in recorded.items() if hashlib.sha256((REPO / p).read_bytes()).hexdigest() != h]
    print(f"\nInput files against D56's and D57's recorded sha256: {len(recorded)} files, {len(bad)} differ {bad}")


def main() -> None:
    same_stream(MINE[58])
    fresh_stream(MINE[52], MINE[58])
    mc_sizes(MINE[58])
    committed_parts()
    identity(MINE[58])
    median_answers(MINE[58])
    edges(MINE[58])
    inputs()
    for s, m in MINE.items():
        g = m["gate"]
        print(f"\nSeed {s} gates: G1 {g['G1']['values']} values, largest {g['G1']['largest']:.1e}, failed {g['G1']['failed']}; "
              f"G2 {g['G2']['values']} values, largest {g['G2']['largest']}, failed {g['G2']['failed']}; largest |E| "
              f"{g['G2']['largest_E']}, largest |mu - mu_D| {g['G2']['largest_mu']}; shapes kept in every checked draw "
              f"{all(v.split(' of ')[0] == v.split(' of ')[1] for p in g['shape_kept'].values() for v in p.values())}; "
              f"middle-run ties {g['middle_run_ties']}; {m['seconds']} s")


if __name__ == "__main__":
    main()
