"""D58 (post hoc, descriptive): which units carry each row's margin over its own size-matched null, on H28, H21b and H27.

Protocol docs/research/experiments/d58-size-null-per-unit/protocol.md (953c276e), committed before this file. D57's run.py is
imported, and through it D56's, D55's and D54's: their loaders, their gates (called unchanged), D54's relabel for the caption's
six runs, D55's class relabel for every one-run row, and D54's scored_point. Nothing is refit or chosen. H21b chose m23. On
H28's pool this is a look (look 24 under review r63's count). Nothing here can change any locked word.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d58-size-null-per-unit/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from functools import cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

_spec = importlib.util.spec_from_file_location("d57_h27_size_null", REPO / "results/h21/d57-h27-size-null/run.py")
d57 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d57
_spec.loader.exec_module(d57)
d56, d55, d54 = d57.d56, d57.d55, d57.d54

PROTOCOL = REPO / "docs/research/experiments/d58-size-null-per-unit/protocol.md"
PROTOCOL_COMMIT = "953c276e"
LABEL = ("post hoc, descriptive; not a significance test; H21b is the dev pool that chose m23; a look at H28's pool (look 24 "
         "under review r63's count); changes no locked word, tagged row, VARIANTS.md or the method count (325)")
STUDIES = {"d54": "d54-h28-size-null", "d55": "d55-h28-rival-size-null", "d56": "d56-h21b-size-null",
           "d57": "d57-h27-size-null"}
METRICS = d54.METRICS
NULL_DRAWS, GENERATOR_SEED = 10_000, 58
TOL, STREAM_TOL, MC_SE, BAND, EDGE = 1e-4, 1e-3, 5, 0.01, 0.01
POR, CO, WALL = "F2D_PedestriansOnRoad", "F2D_CustomObstacles", "F2D_Wall"
PRIMARY_CELLS = ("H28", "H21b", "H27")
Q1_CELLS = {"H21b": "primary", "H21b_named": "secondary, read for Q1", "H27": "primary",
            "H27_three_seed": "secondary"}
CONTRASTS = {"H28": [("caption", "B3_behaviour"), ("caption", "B3_infraction")], "H21b": [("m23", "B3_behaviour")],
             "H21b_named": [("m23", "B3_behaviour")], "H27": [("m23", "B3_behaviour")],
             "H27_three_seed": [("m23", "B3_behaviour")]}


@cache
def study(name: str) -> dict:
    return json.loads((REPO / "results/h21" / STUDIES[name] / "results.json").read_text())


def committed_row(readings: dict, per_unit: dict, caption: bool = False) -> dict:
    """A study's committed real points, null mean and median, margin, and per-unit real scores and null means."""
    metrics = {}
    for m in METRICS:
        r = readings[m]
        metrics[m] = {"real": r["places"]["caption"]["value"] if caption else r["real"]["value"],
                      "mu": r["null"]["mean"], "nu": r["null"]["quantiles"]["50"],
                      "margin": r["members_part"] if caption else r["margin"]}
    return {"metrics": metrics, "units": {u: {"real": v["real"], "null_mean": v["null_mean"]} for u, v in per_unit.items()}}


def h28_pool() -> dict:
    """P5 as D54 and D55 load it; both studies' gates (G0)."""
    model, runs, units = d54.d52.load_pool()
    d54.gate(model, runs, units)
    d55.gate(model, runs, units)
    committed = {"caption": committed_row(study("d54")["readings"], study("d54")["per_unit"], caption=True)}
    committed |= {row: committed_row(study("d55")["readings"][row], study("d55")["per_unit"][row]) for row in d55.RIVALS}
    rows = {"caption": runs["caption"], **{row: runs[row] for row in d55.RIVALS}}
    return {"model": model, "rows": rows, "cells": {"H28": units}, "committed": {"H28": committed}}


def h21b_pool() -> dict:
    """H21b as D56 loads it, both unit sets on the same draws; D56's gate (G0)."""
    model, runs, units = d56.load()
    d56.gate(model, runs, units)
    sets = {"H21b": "primary", "H21b_named": "named"}
    out = study("d56")
    committed = {cell: {row: committed_row(out["readings"][row][s], out["per_unit"][row][s]) for row in d56.ROWS}
                 for cell, s in sets.items()}
    return {"model": model, "rows": runs, "cells": {cell: units[s] for cell, s in sets.items()}, "committed": committed}


def h27_pool(name: str, cell: str) -> dict:
    """One of D57's pools as D57 loads it; D57's gate (G0), which raises d57.GateFailed."""
    model, runs, units = d57.load(name)
    d57.gate(name, model, runs, units)
    out = study("d57")["pools"][name]
    committed = {row: committed_row(out["readings"][row], out["per_unit"][row]) for row in d57.ROWS}
    return {"model": model, "rows": runs, "cells": {cell: units}, "committed": {cell: committed}}


def relabelled(row: str, runs: list, model, rng: np.random.Generator | None) -> list:
    """D54's relabel for the caption's six disjoint runs; D55's class relabel for a one-run row. rng None shuffles nothing."""
    if row == "caption":
        return d54.relabel(runs, model, rng)
    [run] = runs
    return [d55.relabel(run, model, rng)]


def score(model, groups: list, units: list[str]) -> dict:
    """D54's scored_point: per metric the row and its unit scores; it asserts the row is their mean (1e-12)."""
    scored = d54.scored_point(model, groups, units)
    return {m: {"row": scored[m]["row"], "units": np.asarray(scored[m]["units"])} for m in METRICS}


def real_rows(pool: dict) -> dict:
    groups = {row: relabelled(row, runs, pool["model"], None) for row, runs in pool["rows"].items()}
    return {cell: {row: score(pool["model"], g, units) for row, g in groups.items()} for cell, units in pool["cells"].items()}


def gate_real(pool: dict, real: dict) -> dict:
    """G1: the cell's units, every real row point and every real per-unit rank-averaged score against the committed ones."""
    checks = {}
    for cell, rows in real.items():
        units = pool["cells"][cell]
        for row, scored in rows.items():
            want = pool["committed"][cell][row]
            if list(want["units"]) != units:
                raise SystemExit(f"gate G1 failed, nothing reported: {cell} {row} units {list(want['units'])}, {units}")
            checks |= {f"{cell} {row} {m}": abs(scored[m]["row"] - want["metrics"][m]["real"]) for m in METRICS}
            checks |= {f"{cell} {row} unit {u}": abs(float(scored["rank_averaged"]["units"][i]) - want["units"][u]["real"])
                       for i, u in enumerate(units)}
    return checks


def null_draws(pool: dict, rng: np.random.Generator, draws: int = NULL_DRAWS) -> dict:
    """Draw-major, rows in the study's order, every unit set of the pool scored on the same relabelled groups."""
    model = pool["model"]
    out = {cell: {row: {m: {"row": np.empty(draws), "units": np.empty((draws, len(units)))} for m in METRICS}
                  for row in pool["rows"]} for cell, units in pool["cells"].items()}
    for d in range(draws):
        for row, runs in pool["rows"].items():
            groups = relabelled(row, runs, model, rng)
            for cell, units in pool["cells"].items():
                scored = score(model, groups, units)
                for m in METRICS:
                    out[cell][row][m]["row"][d] = scored[m]["row"]
                    out[cell][row][m]["units"][d] = scored[m]["units"]
    return out


def split(real: dict, null: dict, want: dict, units: list[str]) -> dict:
    """One row, cell and metric: M_D = A + S + E (mean split, skew, stream) and the brief's median split B with remainder R."""
    x = null["units"]
    mu_u, nu_u, sd_u = x.mean(axis=0), np.median(x, axis=0), x.std(axis=0)
    mu, nu = float(null["row"].mean()), float(np.median(null["row"]))
    assert abs(mu - float(mu_u.mean())) < 1e-12, "null row mean is not the mean of the unit means"
    a, b = real["units"] - mu_u, real["units"] - nu_u
    big_a, big_b = float(a.mean()), float(b.mean())
    return {"real": real["row"], "mu": mu, "nu": nu, "sd": float(null["row"].std()), "nu_D": want["nu"],
            "mu_D": want["mu"], "M_D": want["margin"], "A": big_a, "S": mu - nu, "E": nu - want["nu"],
            "M": big_a + mu - nu, "B": big_b, "R": want["margin"] - big_b,
            "units": {u: {"real": float(real["units"][i]), "mu": float(mu_u[i]), "nu": float(nu_u[i]),
                          "sd": float(sd_u[i]), "a": float(a[i]), "b": float(b[i])} for i, u in enumerate(units)}}


def gate_stream(splits: dict, committed: dict) -> dict:
    """G2: |A + S - M_D| and |mu - mu_D| within 1e-3; per-unit null means within 1e-3 or 5 Monte Carlo SEs."""
    checks = {}
    for cell, rows in splits.items():
        for row, by_metric in rows.items():
            for m, s in by_metric.items():
                checks[f"{cell} {row} {m} A+S-M_D"] = (abs(s["A"] + s["S"] - s["M_D"]), STREAM_TOL)
                checks[f"{cell} {row} {m} mu-mu_D"] = (abs(s["mu"] - s["mu_D"]), STREAM_TOL)
            want = committed[cell][row]["units"]
            for u, v in by_metric["rank_averaged"]["units"].items():
                bound = max(STREAM_TOL, MC_SE * v["sd"] * float(np.sqrt(2 / NULL_DRAWS)))
                checks[f"{cell} {row} unit {u} mu_u-mu_D,u"] = (abs(v["mu"] - want[u]["null_mean"]), bound)
    return checks


def unit_word(share: float, n_units: int) -> dict:
    large = 1.5 / n_units
    if share >= 0.5:
        word, bounds = "carries the margin", (0.5,)
    elif share >= large:
        word, bounds = "holds a large part", (large, 0.5)
    elif share > -large:
        word, bounds = "holds a small part or none", (-large, large)
    else:
        word, bounds = "pulls against the margin", (-large,)
    return {"share": share, "word": word, "edge": any(abs(share - x) < EDGE for x in bounds)}


def carriers(shares: dict) -> dict:
    """Units in descending share (ties by name) until the shares add to 0.5; edge if the sum just before or at the last
    carrier is within 0.01 of 0.5."""
    chosen, total = [], 0.0
    for u in sorted(shares, key=lambda u: (-shares[u], u)):
        chosen.append(u)
        total += shares[u]
        if total >= 0.5:
            break
    before = total - shares[chosen[-1]]
    return {"units": chosen, "sum": total, "edge": total - 0.5 < EDGE or 0.5 - before < EDGE}


def read_split(s: dict) -> dict:
    """The fixed words for one split: unit words and carriers from the mean split, and whether the median split agrees."""
    if s["A"] < BAND:
        return {"read": False, "word": "margin too small to split"}
    n = len(s["units"])
    total_a, total_b = sum(v["a"] for v in s["units"].values()), sum(v["b"] for v in s["units"].values())
    shares = {u: v["a"] / total_a for u, v in s["units"].items()}
    out = {"read": True, "units": {u: unit_word(x, n) for u, x in shares.items()}, "carriers": carriers(shares)}
    if s["B"] < BAND:
        return out | {"median_split": {"read": False, "word": "margin too small to split"}}
    median = carriers({u: v["b"] / total_b for u, v in s["units"].items()})
    agree = median["units"] == out["carriers"]["units"]
    return out | {"median_split": {"read": True, "shares": {u: v["b"] / total_b for u, v in s["units"].items()},
                                   "carriers": median,
                                   "word": "the median split agrees" if agree else "the median split differs"}}


def q1(reading: dict) -> dict:
    if not reading["read"]:
        return {"word": reading["word"]}
    shares = {u: w["share"] for u, w in reading["units"].items()}
    por, named = shares[POR], sum(shares[u] for u in (POR, CO, WALL) if u in shares)
    if por >= 0.5:
        word = "PedestriansOnRoad carries m23's margin"
    elif named >= 0.5:
        word = "PedestriansOnRoad and the route-L8 units together carry it"
    else:
        word = "the named units do not carry it"
    return {"word": word, "edge": abs(por - 0.5) < EDGE or abs(named - 0.5) < EDGE, "PedestriansOnRoad": por,
            "named_units_sum": named, "route_L8": {u: shares[u] for u in (CO, WALL) if u in shares},
            "carriers": reading["carriers"]}


def q3(readings: dict) -> dict:
    out = {}
    rows = dict.fromkeys(row for cell in PRIMARY_CELLS for row in readings[cell])
    for row in rows:
        sets = {cell: readings[cell][row]["rank_averaged"]["carriers"]["units"] for cell in PRIMARY_CELLS
                if row in readings[cell] and readings[cell][row]["rank_averaged"]["read"]}
        if len(sets) < 2:
            out[row] = {"cells": sets, "word": "read on fewer than two pools"}
            continue
        values = [set(v) for v in sets.values()]
        shared = sorted(set.intersection(*values))
        word = "same carriers" if all(v == values[0] for v in values) else "a shared carrier" if shared else "different carriers"
        out[row] = {"cells": sets, "shared": shared, "word": word}
    return out


def agreement(readings: dict) -> dict:
    words = [r["rank_averaged"]["median_split"]["word"] for cell in PRIMARY_CELLS for r in readings[cell].values()
             if r["rank_averaged"]["read"] and r["rank_averaged"]["median_split"]["read"]]
    return {"read": len(words), "agree": words.count("the median split agrees")}


def contrasts(splits: dict) -> dict:
    out = {}
    for cell, pairs in CONTRASTS.items():
        if cell not in splits:
            continue
        for first, second in pairs:
            by_metric = {}
            for m in METRICS:
                one, two = splits[cell][first][m]["units"], splits[cell][second][m]["units"]
                delta = {u: one[u]["a"] - two[u]["a"] for u in one}
                by_metric[m] = {"per_unit": delta, "mean": float(np.mean(list(delta.values()))),
                                "committed_d": committed_d(cell, second, m)}
            out[f"{cell}: {first} minus {second}"] = by_metric
    return out


def committed_d(cell: str, second: str, metric: str) -> float:
    """The study's own d (margin minus margin, medians, its own streams)."""
    if cell == "H28":
        return study("d55")["comparison"][second][metric]["difference"]
    if cell.startswith("H21b"):
        return study("d56")["comparison"]["primary" if cell == "H21b" else "named"][metric]["difference"]
    return study("d57")["pools"]["two_seed" if cell == "H27" else "three_seed"]["comparison"][metric]["difference"]


def load_pools() -> tuple[list[dict], str | None]:
    """G0: every study's gate, called unchanged. A failed primary gate stops the run; a failed three-seed gate drops it."""
    try:
        pools = [h28_pool(), h21b_pool(), h27_pool("two_seed", "H27")]
    except d57.GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    try:
        pools.append(h27_pool("three_seed", "H27_three_seed"))
    except d57.GateFailed as failure:
        return pools, str(failure)
    return pools, None


def fail_if(checks: dict, name: str) -> dict:
    failed = [k for k, (d, bound) in checks.items() if d > bound]
    if failed:
        raise SystemExit(f"gate {name} failed, nothing reported: {failed}")
    worst = max(checks, key=lambda k: checks[k][0])
    return {"values_checked": len(checks), "largest": {"check": worst, "difference": checks[worst][0],
                                                       "bound": checks[worst][1]}}


def show(cell: str, row: str, s: dict, r: dict) -> str:
    head = (f"{cell} {row}: M_D {s['M_D']:+.4f} = A {s['A']:+.4f} + S {s['S']:+.4f} + E {s['E']:+.4f}; "
            f"median split B {s['B']:+.4f}, R {s['R']:+.4f}")
    if not r["read"]:
        return f"{head}; {r['word']}"
    c = r["carriers"]
    tail = ", ".join(f"{u[4:]} {r['units'][u]['share']:.3f}" for u in c["units"])
    median = r["median_split"]["word"]
    return f"{head}; carriers {tail}{' (edge)' if c['edge'] else ''}; {median}"


def main() -> None:
    start = time.time()
    pools, dropped = load_pools()
    print("G0 passed: every study's own gate" + (f"; three-seed cell dropped: {dropped}" if dropped else ""), flush=True)
    real = [real_rows(pool) for pool in pools]
    g1 = {}
    for pool, r in zip(pools, real):
        g1 |= gate_real(pool, r)
    g1_summary = fail_if({k: (v, TOL) for k, v in g1.items()}, "G1")
    print(f"G1 passed: largest difference {g1_summary['largest']['difference']:.2e} over {len(g1)} values", flush=True)
    rng = np.random.default_rng(GENERATOR_SEED)
    splits, committed, units = {}, {}, {}
    for pool, r in zip(pools, real):
        null = null_draws(pool, rng)
        for cell, cell_units in pool["cells"].items():
            committed[cell], units[cell] = pool["committed"][cell], cell_units
            splits[cell] = {row: {m: split(r[cell][row][m], null[cell][row][m], committed[cell][row]["metrics"][m],
                                           cell_units) for m in METRICS} for row in pool["rows"]}
        print(f"{list(pool['cells'])} drawn, {round(time.time() - start)} s", flush=True)
    g2_summary = fail_if(gate_stream(splits, committed), "G2")
    print(f"G2 passed: largest {g2_summary['largest']}", flush=True)
    readings = {cell: {row: {m: read_split(s) for m, s in rows_.items()} for row, rows_ in rows.items()}
                for cell, rows in splits.items()}
    answers = {"Q1": {cell: {"role": role, **q1(readings[cell]["m23"]["rank_averaged"])} for cell, role in Q1_CELLS.items()
                      if cell in readings},
               "Q2": {"CustomObstacles": readings["H28"]["caption"]["rank_averaged"]["units"][CO],
                      "carriers": readings["H28"]["caption"]["rank_averaged"]["carriers"]},
               "Q3": q3(readings), "median_split": agreement(readings)}
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
           "studies_sha256": {k: hashlib.sha256((REPO / "results/h21" / v / "results.json").read_bytes()).hexdigest()
                              for k, v in STUDIES.items()},
           "gate": {"G0": "passed", "three_seed_dropped": dropped, "G1": g1_summary, "G2": g2_summary},
           "units": units, "answers": answers, "splits": splits, "readings": readings, "contrasts": contrasts(splits),
           "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for cell, rows in splits.items():
        for row, by_metric in rows.items():
            print(show(cell, row, by_metric["rank_averaged"], readings[cell][row]["rank_averaged"]))
    print("Q1: " + "; ".join(f"{c} {a['word']}{' (edge)' if a.get('edge') else ''}" for c, a in answers["Q1"].items()))
    q2 = answers["Q2"]["CustomObstacles"]
    print(f"Q2: CustomObstacles share {q2['share']:.3f}, {q2['word']}{' (edge)' if q2['edge'] else ''}")
    print("Q3: " + "; ".join(f"{row} {a['word']}" for row, a in answers["Q3"].items()))
    print(f"median split agrees in {answers['median_split']['agree']} of {answers['median_split']['read']}; "
          f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
