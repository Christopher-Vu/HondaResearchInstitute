"""D59 (post hoc, descriptive): D56's and D57's own-shape nulls with each pair's seed copies counted once.

Protocol docs/research/experiments/d59-collapsed-size-null/protocol.md (666146c8), committed before this file. Loading, rows,
units and the relabelling are D56's and D57's run.py (D55's class relabel, D54's distribution and place), imported. The collapse
is D26's run.py (results/h21/pair-collapsed-rescore), imported: its any-copy rule, and its route rule as "collapsing off". Nothing
is refit or chosen, nothing reads H28, and nothing here can change H27's locked no_conclusion. H21b chose m23: not evidence.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d59-collapsed-size-null/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d57 = load_module("d57_h27_size_null", REPO / "results/h21/d57-h27-size-null/run.py")
d26 = load_module("d26_pair_collapsed_rescore", REPO / "results/h21/pair-collapsed-rescore/run.py")
d56, d55, d54, views = d57.d56, d57.d55, d57.d54, d57.views

PROTOCOL = REPO / "docs/research/experiments/d59-collapsed-size-null/protocol.md"
PROTOCOL_COMMIT = "666146c8"
LABEL = ("post hoc, descriptive; H21b chose m23 (not evidence); cannot change H27's locked no_conclusion; not a significance "
         "test; reads no H28 file; changes no tagged row, VARIANTS.md or the method count (325)")
D56_RESULTS = REPO / "results/h21/d56-h21b-size-null/results.json"
D57_RESULTS = REPO / "results/h21/d57-h27-size-null/results.json"
D26_RESULTS = REPO / "results/h21/pair-collapsed-rescore/results.json"
POOLS = {
    "h21b": {"role": "dev pool that chose m23, not evidence", "d26": "h21b", "d26_sets": ("primary", "named")},
    "two_seed": {"role": "the main H27 reading", "d26": None, "d26_sets": ()},
    "three_seed": {"role": "descriptive only, no answer read", "d26": "h27", "d26_sets": ("primary",)},
}
LEVELS = ("route", "any")
METRICS = d54.METRICS
NULL_DRAWS, GENERATOR_SEED = 10_000, 59
TOL, TIE = 1e-9, 1e-12
MEDIAN_BAND = (0.47, 0.53)
Q1_CELL = ("primary", "rank_averaged")
Q2_CELLS = {"h21b": [("primary", "rank_averaged")],
            "two_seed": [("primary", "rank_averaged"), ("primary", "top10")]}
ABOVE = "the row scores above its own group sizes"
GateFailed = d57.GateFailed


class Level:
    """D26's score_rule in two parts: its per-pool pieces built once, then its per-run calls, at the point."""

    def __init__(self, model, rule: str, unit_sets: dict[str, list[str]]):
        items, self.keyed, self.copies = d26.items_of(model, rule)
        self.rule = rule
        self.weights = d26.item_weights(model, items, self.keyed, d54.point(model))
        self.index = {item: i for i, item in enumerate(items)}
        gaps = {name: [d26.collapse(model.failing_slice(u), self.keyed, self.copies, rule) for u in units]
                for name, units in unit_sets.items()}
        self.gap_matrix = {name: views.membership(g, self.index) for name, g in gaps.items()}
        self.unit_items = {name: dict(zip(unit_sets[name], map(len, g))) for name, g in gaps.items()}

    def axes(self, run: list) -> list[frozenset]:
        return d26.collapsed_axes(run, self.keyed, self.copies, self.rule)

    def scores(self, axes: list[frozenset], unit_set: str) -> dict[str, np.ndarray]:
        """metric -> per-unit scores at the point."""
        scored = views.run_unit_scores(views.membership(axes, self.index), self.gap_matrix[unit_set], self.weights)
        return {m: scored[m][:, 0] for m in METRICS}


def load(pool: str):
    """The pool, its unit sets and each row's one stored run, as D56 or D57 loads them."""
    if pool == "h21b":
        model, runs, units = d56.load()
        units = {name: units[name] for name in d56.UNIT_SETS}
    else:
        model, runs, units = d57.load(pool)
        units = {"primary": units}
    if any(len(run) != 1 for run in runs.values()):
        raise GateFailed(f"{pool}: a row has more than one run")
    return model, {row: run[0] for row, run in runs.items()}, units


def committed(pool: str) -> dict:
    """D56's or D57's committed cell, keyed by unit set as D56's is."""
    if pool == "h21b":
        ref = json.loads(D56_RESULTS.read_text())
        return {"routes": ref["routes"], "failing": ref["failing"], "failing_by_seed": ref["failing_by_seed"],
                "units": ref["units"], "rows": ref["gate"]["rows"], "real_units": ref["gate"]["real_units"],
                "readings": ref["readings"], "comparison": ref["comparison"]}
    ref = json.loads(D57_RESULTS.read_text())["pools"][pool]
    wrap = lambda per_row: {row: {"primary": x} for row, x in per_row.items()}  # noqa: E731
    return {"routes": ref["routes"], "failing": ref["failing"], "failing_by_seed": ref["failing_by_seed"],
            "units": {"primary": ref["units"]}, "rows": wrap(ref["gate"]["rows"]), "real_units": wrap(ref["gate"]["real_units"]),
            "readings": wrap(ref["readings"]), "comparison": {"primary": ref["comparison"]}}


def d26_points(pool: str) -> dict:
    """D26's committed any-copy points: (unit set, metric, row) -> score, and unit set -> unit item counts."""
    name = POOLS[pool]["d26"]
    if name is None:
        return {"points": {}, "unit_items": {}}
    cells = json.loads(D26_RESULTS.read_text())["pools"][name]["cells"]
    points = {(s, m, row): c["score"] for s in POOLS[pool]["d26_sets"] for m in METRICS
              for row, c in cells[s][m]["any"]["rows"].items() if row in d56.ROWS}
    return {"points": points, "unit_items": {s: cells[s]["rank_averaged"]["any"]["unit_items"] for s in POOLS[pool]["d26_sets"]}}


def check_layout(pool: str, model, units: dict, ref: dict) -> None:
    failing = [r for r in model.routes if r["failed"]]
    by_seed = {str(s): c for s, c in sorted(Counter(r["seed"] for r in failing).items())}
    if (len(model.ids), len(failing), by_seed, units) != (ref["routes"], ref["failing"], ref["failing_by_seed"], ref["units"]):
        raise GateFailed(f"{pool}: layout {len(model.ids)} routes, failing {by_seed}, units {units}")


def gate(pool: str, model, runs: dict, units: dict, levels: dict) -> dict:
    """Gate 1 to 3 of the protocol: layout, collapsing off reproduces D56/D57, the collapse is D26's."""
    ref = committed(pool)
    check_layout(pool, model, units, ref)
    real = {lv: {row: {s: levels[lv].scores(levels[lv].axes(run), s) for s in units} for row, run in runs.items()}
            for lv in LEVELS}
    checks = {}
    for row in runs:
        for s in units:
            route = real["route"][row][s]
            checks |= {f"{row} {s} {m} (D56/D57)": (float(route[m].mean()), ref["rows"][row][s][m]) for m in METRICS}
            checks |= {f"{row} {s} unit {u} (D56/D57)": (float(route["rank_averaged"][i]), ref["real_units"][row][s][i])
                       for i, u in enumerate(units[s])}
    for lv in LEVELS:
        for s, unit_list in units.items():
            scored = d26.score_rule(model, runs, unit_list, lv, d54.point(model))
            if scored["unit_items"] != levels[lv].unit_items[s]:
                raise GateFailed(f"{pool}: {lv} {s} unit items {levels[lv].unit_items[s]} against {scored['unit_items']}")
            for row in runs:
                for m in METRICS:
                    if not np.array_equal(scored["rows"][row][m][:, 0], real[lv][row][s][m]):
                        raise GateFailed(f"{pool}: {lv} {s} {row} {m} differs from D26's score_rule")
    d26_ref = d26_points(pool)
    checks |= {f"{row} {s} {m} any (D26)": (float(real["any"][row][s][m].mean()), want)
               for (s, m, row), want in d26_ref["points"].items()}
    for s, want in d26_ref["unit_items"].items():
        if levels["any"].unit_items[s] != want:
            raise GateFailed(f"{pool}: {s} unit items {levels['any'].unit_items[s]} against D26's {want}")
    by_check = {key: abs(a - b) for key, (a, b) in checks.items()}
    failed = [key for key, d in by_check.items() if d > TOL]
    if failed:
        raise GateFailed(f"{pool}: {failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check), "by_check": by_check,
            "d26_points_checked": len(d26_ref["points"]), "score_rule_equal": True,
            "real": {lv: {row: {s: {m: real[lv][row][s][m].tolist() for m in METRICS} for s in units} for row in runs}
                     for lv in LEVELS}}


def null_draws(model, runs: dict, units: dict, levels: dict, rng: np.random.Generator) -> dict:
    """Per level, row, unit set and metric: each draw's per-unit scores; per level and row: items held over kept groups."""
    scores = {lv: {row: {s: {m: np.empty((NULL_DRAWS, len(units[s]))) for m in METRICS} for s in units} for row in runs}
              for lv in LEVELS}
    held = {lv: {row: np.empty(NULL_DRAWS, dtype=int) for row in runs} for lv in LEVELS}
    for d in range(NULL_DRAWS):
        for row, run in runs.items():
            groups = d55.relabel(run, model, rng)
            for lv in LEVELS:
                axes = levels[lv].axes(groups)
                held[lv][row][d] = sum(len(a) for a in axes)
                for s in units:
                    scored = levels[lv].scores(axes, s)
                    for m in METRICS:
                        scores[lv][row][s][m][d] = scored[m]
    return {"scores": scores, "held": held}


def median_share(null: np.ndarray, median: float) -> float:
    """Mid-rank share of the draws below a committed median: (strictly below + half of equal) / draws."""
    below, equal = np.sum(null < median - TIE), np.sum(np.abs(null - median) <= TIE)
    return float((below + equal / 2) / len(null))


def median_gate(pool: str, null: dict, units: dict) -> dict:
    """Gate 4: this run's route-level null puts D56's or D57's committed null median near its middle."""
    ref = committed(pool)["readings"]
    shares = {f"{row} {s} {m}": median_share(null["route"][row][s][m].mean(axis=1), ref[row][s][m]["null"]["quantiles"]["50"])
              for row in null["route"] for s in units for m in METRICS}
    failed = {k: v for k, v in shares.items() if not MEDIAN_BAND[0] <= v <= MEDIAN_BAND[1]}
    if failed:
        raise GateFailed(f"{pool}: committed null medians outside {MEDIAN_BAND}: {failed}")
    return {"band": list(MEDIAN_BAND), "shares": shares, "furthest_from_half": max(abs(v - 0.5) for v in shares.values())}


def reading(real: float, null: np.ndarray) -> dict:
    """D55's reading without B1 random, with the margin over the null's SD beside it."""
    dist, here = d54.distribution(null), d54.place(null, real)
    median = dist["quantiles"]["50"]
    return {"null": dist, "real": here, "margin": real - median, "times_null": real / median,
            "margin_over_sd": (real - median) / dist["sd"], "answer": d55.answer(here["share_at_or_above"])}


def change_word(before: str, after: str) -> str:
    if before == after:
        return "kept"
    return "lost" if before == ABOVE else "gained"


def order_word(committed_word: str, word: str) -> str:
    return "the order is kept" if committed_word == word else "the order changes"


def readings_of(pool: str, runs: dict, units: dict, checked: dict, null: dict) -> dict:
    ref = committed(pool)
    out = {}
    for s in units:
        for m in METRICS:
            rows = {}
            for row in runs:
                cell = {lv: reading(float(np.mean(checked["real"][lv][row][s][m])), null["scores"][lv][row][s][m].mean(axis=1))
                        for lv in LEVELS}
                before = ref["readings"][row][s][m]
                cell["committed"] = {"answer": before["answer"], "place": before["real"]["word"],
                                     "null_median": before["null"]["quantiles"]["50"], "margin": before["margin"]}
                cell["change"] = change_word(before["answer"], cell["any"]["answer"])
                cell["route_answer_matches_committed"] = cell["route"]["answer"] == before["answer"]
                cell["route_place_matches_committed"] = cell["route"]["real"]["word"] == before["real"]["word"]
                rows[row] = cell
            compared = {lv: d56.compared(rows["m23"][lv], rows["B3_behaviour"][lv]) for lv in LEVELS}
            word = ref["comparison"][s][m]["word"]
            compared |= {"committed_word": word, "order": order_word(word, compared["any"]["word"]),
                         "route_word_matches_committed": compared["route"]["word"] == word}
            out.setdefault(s, {})[m] = {"rows": rows, "comparison": compared}
    return out


def q1_headline(per_row: dict) -> str:
    """Counts rows whose collapsed answer is above, not rows whose answer is unchanged (three-seed img-mean-allseq was not)."""
    lost = [row for row, c in per_row.items() if c["answer"] != ABOVE]
    if not lost:
        return "every row still scores above its own-shape null"
    return f"{len(per_row) - len(lost)} of {len(per_row)} rows still score above their own-shape null; not: {', '.join(lost)}"


def answers(pool: str, cells: dict) -> dict:
    s, m = Q1_CELL
    per_row = {row: {"answer": c["any"]["answer"], "place": c["any"]["real"]["word"], "change": c["change"]}
               for row, c in cells[s][m]["rows"].items()}
    q2 = {f"{s2}/{m2}": {k: cells[s2][m2]["comparison"][k] for k in ("committed_word", "order")}
          | {"word": cells[s2][m2]["comparison"]["any"]["word"]} for s2, m2 in Q2_CELLS.get(pool, [])}
    return {"q1_cell": f"{s}/{m}", "q1_per_row": per_row, "q1": q1_headline(per_row), "q2": q2}


def structure(model, runs: dict, units: dict, levels: dict, null: dict) -> dict:
    """Output 6: failing items per unit, and items held by the real and null groups."""
    any_level = levels["any"]
    failing_items = {any_level.keyed[r["id"]] for r in model.routes if r["failed"]}
    return {"failing_items": len(failing_items), "unit_items": any_level.unit_items,
            "rows": {row: {"route_sizes": [len(a) for a in run],
                           "item_sizes": [len(a) for a in any_level.axes(run)],
                           "items_held": sum(len(a) for a in any_level.axes(run)),
                           "null_items_held_median": float(np.median(null["held"]["any"][row])),
                           "null_items_held_range": [int(null["held"]["any"][row].min()),
                                                     int(null["held"]["any"][row].max())]}
                     for row, run in runs.items()}}


def inputs(pool: str) -> dict:
    files = {D56_RESULTS, D57_RESULTS, D26_RESULTS}
    named = {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)}
    return named | (d56.inputs() if pool == "h21b" else d57.inputs(pool))


def cell(pool: str, rng: np.random.Generator) -> dict:
    model, runs, units = load(pool)
    levels = {lv: Level(model, lv, units) for lv in LEVELS}
    checked = gate(pool, model, runs, units, levels)
    print(f"{pool} gate 1-3 passed: largest difference {checked['largest_difference']:.2e} over "
          f"{checked['values_checked']} values ({checked['d26_points_checked']} D26 points)", flush=True)
    null = null_draws(model, runs, units, levels, rng)
    medians = median_gate(pool, null["scores"], units)
    print(f"{pool} gate 4 passed: committed null medians at mid-rank shares within "
          f"{medians['furthest_from_half']:.4f} of 0.5", flush=True)
    cells = readings_of(pool, runs, units, checked, null)
    per_unit = {s: {row: d55.per_unit(checked["real"]["any"][row][s]["rank_averaged"],
                                      null["scores"]["any"][row][s]["rank_averaged"], units[s]) for row in runs}
                for s in units}
    checked.pop("real")
    failing = [r for r in model.routes if r["failed"]]
    return {"role": POOLS[pool]["role"], "routes": len(model.ids), "failing": len(failing),
            "failing_by_seed": {str(s): c for s, c in sorted(Counter(r["seed"] for r in failing).items())},
            "units": units, "inputs_sha256": inputs(pool), "gate": checked | {"median_gate": medians},
            "structure": structure(model, runs, units, levels, null), "cells": cells, "per_unit_any": per_unit,
            "answers": answers(pool, cells)}


def show(pool: str, out: dict) -> None:
    for s, metrics in out["cells"].items():
        for m, c in metrics.items():
            for row, r in c["rows"].items():
                a, q = r["any"], r["any"]["null"]["quantiles"]
                print(f"{pool} {s} {m} {row}: route {r['route']['real']['value']:.4f} p {r['route']['real']['share_at_or_above']:.4f}"
                      f" | any {a['real']['value']:.4f}; null median {q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}] "
                      f"max {a['null']['max']:.4f}; p {a['real']['share_at_or_above']:.4f} ({a['real']['at_or_above_count']}) "
                      f"{a['real']['word']}; margin {a['margin']:+.4f}; {r['change']}")
            cmp = c["comparison"]
            print(f"{pool} {s} {m} m23 vs B3_behaviour: route d {cmp['route']['difference']:+.4f} ({cmp['route']['word']}); "
                  f"any lead {cmp['any']['m23_minus_B3_behaviour']:+.4f} = d {cmp['any']['difference']:+.4f} + gap "
                  f"{cmp['any']['null_median_gap']:+.4f}; {cmp['any']['word']}; {cmp['order']}")
    print(f"{pool} answers: {json.dumps(out['answers'])}", flush=True)


def main() -> None:
    start = time.time()
    rng = np.random.default_rng(GENERATOR_SEED)
    pools = {}
    try:
        for pool in ("h21b", "two_seed"):
            pools[pool] = cell(pool, rng)
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    try:
        pools["three_seed"] = cell("three_seed", rng)
    except GateFailed as failure:
        pools["three_seed"] = {"role": POOLS["three_seed"]["role"], "gate_failed": str(failure)}
        print(f"three_seed gate failed, descriptive cell not reported: {failure}")
    for pool, out in pools.items():
        if "cells" in out:
            show(pool, out)
    result = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
              "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
              "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
              "collapse": "D26 any-copy rule: item = (pair key, role)", "pools": pools,
              "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"seconds {result['seconds']}")


if __name__ == "__main__":
    main()
