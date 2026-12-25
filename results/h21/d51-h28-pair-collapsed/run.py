"""D51 (post hoc, descriptive): H28's caption row against B3-behaviour, B3-infraction and m23 when a pair's seed copies
count once.

Protocol docs/research/experiments/d51-h28-pair-collapsed/protocol.md (63a1934e), committed before this file. Loading,
units and the route-level scorer are H28's read.py through D46's and D48's run.py; the collapse rules are the
pair-collapsed rescore's (D26) run.py, imported unchanged. Nothing is refit, and nothing here can change H28's locked
not_shown.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d51-h28-pair-collapsed/run.py > results/h21/d51-h28-pair-collapsed/run.log
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d48 = load("d48_h28_metric_interval", REPO / "results/h21/d48-h28-metric-interval/run.py")
d26 = load("d26_pair_collapsed_rescore", REPO / "results/h21/pair-collapsed-rescore/run.py")
d46, views, h27 = d48.d46, d48.views, d48.h27

PROTOCOL = REPO / "docs/research/experiments/d51-h28-pair-collapsed/protocol.md"
PROTOCOL_COMMIT = "63a1934e"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown"
POOL = d46.POOLS["P5"]
STORED = d46.H28 / f"read-{POOL['stem']}.json"
ROWS = {"caption": d46.H28 / f"axes-{POOL['stem']}.json",
        **{row: POOL["axes"] / f"{stem}.json" for row, stem in h27.ROWS.items()}}
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
QUESTION_ROWS = ("caption", *RIVALS)
RULES = d26.RULES
PAIR_RULES = tuple(r for r in RULES if r != "route")
METRICS = ("rank_averaged", "top10")
PRIMARY = ("any", "rank_averaged")
FOCUS = "F2D_FullyBlocked"
DRAWS, SEED = h27.DRAWS, 0
LAYOUT = {"pairs": 100, "routes": 963, "failing": 315}
GATE_TOL, ROW_TOL = 1e-4, 1e-9


def load_pool() -> tuple:
    model = d46.load(POOL)
    stored = json.loads(STORED.read_text())
    assert stored["failing_without_frames"] == [], "a failing route lacks frames"
    runs = {row: views.read_axes(path) for row, path in ROWS.items()}
    return model, runs, stored["primary_units"], stored


def score(model, runs: dict, units: list[str], rule: str, weights: np.ndarray) -> tuple[dict, dict]:
    """row -> metric -> (runs, units, draws) under one collapse rule (D26's score_rule, one call per pool), and the
    number of failing items per unit."""
    flat = {(row, i): run for row, row_runs in runs.items() for i, run in enumerate(row_runs)}
    scored = d26.score_rule(model, flat, units, rule, weights)
    out = {row: {m: np.stack([scored["rows"][(row, i)][m] for i in range(len(row_runs))]) for m in METRICS}
           for row, row_runs in runs.items()}
    return out, scored["unit_items"]


def gate(model, runs: dict, units: list[str], stored: dict, route: dict, weights: np.ndarray) -> dict:
    """The protocol's gate, in its order; any failure stops the run before anything is written."""
    caption = d48.row_score(route["caption"]["rank_averaged"])
    rival = d48.row_score(route["B3_behaviour"]["rank_averaged"])
    lead = float(caption[0] - rival[0])
    want = stored["caption_minus"]["B3_behaviour"]["delta"]
    print(f"gate 1: route-level lead {lead:+.6f}, committed {want:+.6f}, difference {abs(lead - want):.2e}", flush=True)
    if abs(lead - want) > GATE_TOL:
        raise SystemExit(f"gate 1 failed: route-level lead {lead} differs from H28's {want} by more than {GATE_TOL}")
    diffs = {}
    for row in runs:
        for metric in METRICS:
            diffs[f"{row}/{metric}"] = abs(float(d48.row_score(route[row][metric])[0]) - stored["rows"][row][metric])
    for name in RIVALS:
        mine = views.contrast(caption, d48.row_score(route[name]["rank_averaged"]))
        theirs = stored["caption_minus"][name]
        diffs[f"caption_minus_{name}"] = max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]],
                                                                         [theirs["delta"], *theirs["interval"]]))
    worst = max(diffs.values())
    assert worst <= ROW_TOL, f"gate 2 failed: {diffs}"
    for row, row_runs in runs.items():
        ref = d48.unit_scores(model, weights, row_runs, units)
        for metric in METRICS:
            assert np.array_equal(route[row][metric], ref[metric]), f"gate 3 failed: identity key differs, {row} {metric}"
    layout = {"pairs": len({views.pair_key(r) for r in model.routes}), "routes": len(model.routes),
              "failing": int(sum(r["failed"] for r in model.routes))}
    assert layout == LAYOUT, f"gate 4 failed: layout {layout}"
    ids = set(model.ids)
    for row, row_runs in runs.items():
        assert all(any(r in ids for r in group) for run in row_runs for group in run), f"gate 4 failed: {row} group"
    return {"lead": lead, "committed_lead": want, "lead_difference": abs(lead - want), "lead_tolerance": GATE_TOL,
            "rows_and_contrasts_largest_difference": worst, "rows_tolerance": ROW_TOL,
            "identity_key_equals_h28_scorer": True, "layout": layout}


def side(interval: list[float]) -> str:
    return d46.word(interval)


def describe(route: dict, pair: dict) -> str:
    if route["side"] != pair["side"]:
        return "side changes"
    return "sign flips" if np.sign(route["delta"]) != np.sign(pair["delta"]) else "position kept"


def headline(descriptions: list[str]) -> str:
    if all(d == "position kept" for d in descriptions):
        return "position kept"
    return "side changes" if "side changes" in descriptions else "sign flips"


def cell(scored: dict, units: list[str], metric: str) -> dict:
    draws = {row: d48.row_score(s[metric]) for row, s in scored.items()}
    points = {row: float(d[0]) for row, d in draws.items()}
    per_unit = {row: dict(zip(units, d46.median_run_unit_scores(s[metric])[:, 0].tolist())) for row, s in scored.items()}
    contrasts = {}
    for name in RIVALS:
        c = views.contrast(draws["caption"], draws[name])
        c["side"] = side(c["interval"])
        c["unit_terms"] = {u: (per_unit["caption"][u] - per_unit[name][u]) / len(units) for u in units}
        contrasts[name] = c
    return {"rows": {row: {"score": points[row], "rank": r, "per_unit": per_unit[row]}
                     for row, r in d26.ranks(points).items()},
            "contrasts": contrasts, "draws": draws}


def tau(route: dict, pair: dict, rows) -> float:
    return float(kendalltau([route["rows"][r]["score"] for r in rows], [pair["rows"][r]["score"] for r in rows])[0])


def reading(route: dict, pair: dict) -> dict:
    out = {}
    for name in RIVALS:
        r, p = route["contrasts"][name], pair["contrasts"][name]
        change = views.contrast(pair["draws"]["caption"] - pair["draws"][name],
                                route["draws"]["caption"] - route["draws"][name])
        h = (r["interval"][1] - r["interval"][0]) / 2
        out[name] = {"route": [r["delta"], *r["interval"], r["side"]], "pair": [p["delta"], *p["interval"], p["side"]],
                     "change": change, "h": h, "size_over_h": change["delta"] / h, "description": describe(r, p)}
    all_tau, question_tau = tau(route, pair, route["rows"]), tau(route, pair, QUESTION_ROWS)
    return {"contrasts": out, "headline": headline([c["description"] for c in out.values()]),
            "tau_b": all_tau, "order": d26.order_band(all_tau), "tau_b_question_rows": question_tau,
            "caption_rank": [route["rows"]["caption"]["rank"], pair["rows"]["caption"]["rank"]]}


def focus_groups(model, runs: dict, rule: str) -> dict:
    """Descriptive: for B3-behaviour and each caption run, every kept group's size and point Jaccard with FOCUS."""
    _, keyed, copies = d26.items_of(model, rule)
    unit = d26.collapse(model.failing_slice(FOCUS), keyed, copies, rule)
    out = {}
    for row in ("caption", "B3_behaviour"):
        out[row] = [[[len(g), views.jaccard(g, unit)] for g in d26.collapsed_axes(run, keyed, copies, rule)]
                    for run in runs[row]]
    return {"unit_items": sorted(map(str, unit)), "rows": out}


def run() -> dict:
    start = time.time()
    model, runs, units, stored = load_pool()
    weights = views.build_pool({"h28": model}, DRAWS, SEED).weights["h28"]
    scored, unit_items = {}, {}
    for rule in RULES:
        scored[rule], unit_items[rule] = score(model, runs, units, rule, weights)
        if rule == "route":
            checked = gate(model, runs, units, stored, scored["route"], weights)
    cells = {rule: {m: cell(scored[rule], units, m) for m in METRICS} for rule in RULES}
    readings = {f"{rule}/{m}": reading(cells["route"][m], cells[rule][m]) for rule in PAIR_RULES for m in METRICS}
    primary = readings["/".join(PRIMARY)]
    differ = {k: r["headline"] for k, r in readings.items() if r["headline"] != primary["headline"]}
    for rule_cells in cells.values():
        for c in rule_cells.values():
            c.pop("draws")
    print(f"scored at {time.time() - start:.0f} s", flush=True)
    return {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
            "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
            "draws": DRAWS, "seed": SEED,
            "pool": {"res": str(POOL["res"].relative_to(REPO)), **checked["layout"], "units": units,
                     "items": {rule: len(d26.items_of(model, rule)[0]) for rule in RULES},
                     "failing_items_per_unit": unit_items},
            "gate": checked, "cells": cells, "readings": readings,
            "answer": {"cell": "/".join(PRIMARY), "headline": primary["headline"],
                       "contrasts": {n: c["description"] for n, c in primary["contrasts"].items()},
                       "other_cells_differing": differ},
            "focus_groups": {FOCUS: {rule: focus_groups(model, runs, rule) for rule in RULES}}}


def fmt(c: list) -> str:
    return f"{c[0]:+.4f} [{c[1]:+.4f}, {c[2]:+.4f}] {c[3]}"


def main() -> None:
    out = run()
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(LABEL)
    print("gate:", json.dumps(out["gate"]))
    print("items:", json.dumps(out["pool"]["items"]), "\nfailing items per unit:", json.dumps(out["pool"]["failing_items_per_unit"]))
    print("answer:", json.dumps(out["answer"]))
    for key, r in out["readings"].items():
        print(f"\n== {key}: {r['headline']}; tau {r['tau_b']:+.3f} {r['order']} (question rows {r['tau_b_question_rows']:+.3f});"
              f" caption rank {r['caption_rank']}")
        for name, c in r["contrasts"].items():
            print(f"   caption - {name:13s} route {fmt(c['route'])} | pair {fmt(c['pair'])} | change "
                  f"{c['change']['delta']:+.4f} [{c['change']['interval'][0]:+.4f}, {c['change']['interval'][1]:+.4f}]"
                  f" = {c['size_over_h']:+.2f} h -> {c['description']}")
    for rule in RULES:
        rows = out["cells"][rule]["rank_averaged"]["rows"]
        print(f"\n{rule} rank-averaged:", {row: (round(c["score"], 4), c["rank"]) for row, c in rows.items()})


if __name__ == "__main__":
    main()
