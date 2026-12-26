"""D53 (post hoc, descriptive): H28's caption lead by grouping run, and on every non-empty subset of its six runs.

Protocol docs/research/experiments/d53-h28-run-count/protocol.md (4e1aa9bb), committed before this file. Loading is D52's
load_pool, per-run scores are D48's unit_scores and a subset's score is D48's row_score (score_views.py line 206's median),
contrasts are D52's. Nothing is refit, and nothing here can change H28's locked not_shown.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d53-h28-run-count/run.py
"""
from __future__ import annotations

import importlib.util
import itertools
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


d52 = load_module("d52_h28_seed_count", REPO / "results/h21/d52-h28-seed-count/run.py")
d48 = load_module("d48_h28_metric_interval", REPO / "results/h21/d48-h28-metric-interval/run.py")
d46, h27, views = d52.d46, d52.h27, d52.views

PROTOCOL = "docs/research/experiments/d53-h28-run-count/protocol.md"
PROTOCOL_COMMIT = "4e1aa9bb"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown"
CAPTION_FILE = d46.H28 / "axes-s27-31.json"
RIVALS = tuple(d52.RIVALS)
METRICS = ("rank_averaged", "top10")
PRIMARY = ("rank_averaged", "B3_behaviour")
DRAWS, SEED, TOL, ROW_TOL, CENTRE = h27.DRAWS, 0, 1e-4, 1e-12, 0.01


def run_entries() -> list[dict]:
    entries = json.loads(CAPTION_FILE.read_text())["H25_caption_cluster"]
    assert [e["run"] for e in entries] == list(range(len(entries))), "runs are not in file order"
    return entries


RUN_IDS = tuple(e["run"] for e in run_entries())
ALL = RUN_IDS
SUBSETS = [s for n in range(1, len(RUN_IDS) + 1) for s in itertools.combinations(RUN_IDS, n)]


def key(runs) -> str:
    return "+".join(map(str, runs))


def without(run: int) -> tuple:
    return tuple(r for r in RUN_IDS if r != run)


def score_rows(model, runs: dict, units: list[str], weights: np.ndarray) -> dict:
    """Per row and metric, D48's (runs, units, draws) array; the rivals have one run."""
    return {row: {m: s for m, s in d48.unit_scores(model, weights, r, units).items() if m in METRICS}
            for row, r in runs.items()}


def subset_cells(scored: dict) -> dict:
    """Per metric and run subset: the caption score (median over the subset's runs, per draw) and each contrast."""
    out = {}
    for metric in METRICS:
        rivals = {rival: d48.row_score(scored[rival][metric]) for rival in RIVALS}
        out[metric] = {}
        for runs in SUBSETS:
            row = d48.row_score(scored["caption"][metric][list(runs)])
            out[metric][key(runs)] = {"runs": list(runs), "size": len(runs), "caption": float(row[0]),
                                      "minus": {rival: d52.contrast(row, r) for rival, r in rivals.items()}}
    return out


def six_run_draws(scored: dict, metric: str, rival: str) -> np.ndarray:
    return d48.row_score(scored["caption"][metric]) - d48.row_score(scored[rival][metric])


def gate(model, runs: dict, units: list[str], weights: np.ndarray, scored: dict, cells: dict) -> dict:
    """The protocol's gate: the six-run subset against H28's committed read, and D48's row_score against the scorer."""
    read = json.loads((d46.H28 / "read-s27-31.json").read_text())["caption_minus"]
    order_free = json.loads((d46.H28 / "order-free-s27-31.json").read_text())["top10"]["rows"]["caption"]
    full = {metric: cells[metric][key(ALL)]["minus"] for metric in METRICS}
    checks = [(f"minus {rival}", full["rank_averaged"][rival], read[rival]) for rival in RIVALS]
    checks.append(("top-10 minus B3_behaviour", full["top10"]["B3_behaviour"], order_free["minus_B3_behaviour"]))
    by_check = {name: max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [ref["delta"], *ref["interval"]]))
                for name, mine, ref in checks}
    locked = views.model_row_scores(model, weights, runs["caption"], units)
    row_rule = max(float(np.abs(d48.row_score(scored["caption"][m]) - locked[m]["score"]).max()) for m in METRICS)
    failed = [name for name, d in by_check.items() if d > TOL] + (["row_score against model_row_scores"] if row_rule > ROW_TOL else [])
    if failed:
        raise SystemExit(f"gate failed, nothing reported: {failed}")
    return {"largest_difference": max(by_check.values()), "values_checked": 3 * len(checks), "by_check": by_check,
            "row_score_against_scorer": row_rule, "lead": full["rank_averaged"]["B3_behaviour"]["delta"]}


def per_run(scored: dict, cells: dict) -> dict:
    entries = run_entries()
    primary = {run: cells[PRIMARY[0]][str(run)]["minus"][PRIMARY[1]]["delta"] for run in RUN_IDS}
    places = {run: place for place, run in enumerate(sorted(RUN_IDS, key=lambda r: -primary[r]), start=1)}
    out = {}
    for run in RUN_IDS:
        out[str(run)] = {"groups": len(entries[run]["axes"]), "place_primary": places[run],
                         "per_unit_point": {m: scored["caption"][m][run, :, 0].tolist() for m in METRICS},
                         **{metric: {"caption": cells[metric][str(run)]["caption"], "minus": cells[metric][str(run)]["minus"]}
                            for metric in METRICS}}
    return out


def spread_word(q: float) -> str:
    if q < 0.25:
        return "small against the interval"
    return "a sizeable part of the interval" if q < 1 else "as wide as the interval or wider"


def spread(scored: dict, cells: dict, metric: str, rival: str) -> dict:
    singles = [cells[metric][str(run)]["minus"][rival] for run in RUN_IDS]
    points = np.array([c["delta"] for c in singles])
    full = cells[metric][key(ALL)]["minus"][rival]
    q = float(points.max() - points.min()) / full["width"]
    return {"points": points.tolist(), "range": float(points.max() - points.min()), "sd": float(points.std()),
            "six_run_width": full["width"], "mean_single_width": float(np.mean([c["width"] for c in singles])),
            "q": q, "word": spread_word(q),
            "sd_over_bootstrap_sd": float(points.std() / six_run_draws(scored, metric, rival)[1:].std())}


def centre(mean: float, six: float) -> str:
    gap = mean - six
    if abs(gap) <= CENTRE:
        return "centred on the six-run point"
    return f"{'above' if gap > 0 else 'below'} by {abs(gap):.4f}"


def summarise(cells: dict, metric: str, rival: str) -> dict:
    six = cells[metric][key(ALL)]["minus"][rival]["delta"]
    out = {}
    for n in range(1, len(RUN_IDS) + 1):
        group = [c["minus"][rival] for c in cells[metric].values() if c["size"] == n]
        points, widths = np.array([g["delta"] for g in group]), np.array([g["width"] for g in group])
        out[str(n)] = {"subsets": len(group), "mean_point": float(points.mean()), "min": float(points.min()),
                       "max": float(points.max()), "range": float(points.max() - points.min()), "sd": float(points.std()),
                       "mean_width": float(widths.mean()), "min_width": float(widths.min()),
                       "max_width": float(widths.max()), "words": dict(Counter(g["word"] for g in group))}
        if n < len(RUN_IDS):
            out[str(n)] |= {"place": d52.place(six, points.min(), points.max()),
                            "points_below_six": int((points < six).sum()), "centre": centre(float(points.mean()), six)}
    return {"six_run_point": six, "by_size": out}


def carried(cells: dict, metric: str, rival: str) -> dict:
    six = cells[metric][key(ALL)]["minus"][rival]["delta"]
    left = {str(run): cells[metric][key(without(run))]["minus"][rival] for run in RUN_IDS}
    points = [c["delta"] for c in left.values()]
    word = None
    if six > 0:
        if min(points) <= 0:
            word = "carried by one run"
        else:
            word = "leans on one run" if max(abs(p - six) for p in points) > six / 2 else "not carried by one run"
    return {"six_run_point": six, "without_run": {run: {**c, "change": c["delta"] - six} for run, c in left.items()},
            "word": word}


def d52_reference() -> dict:
    """D52's committed single-seed spread and widths, for the plain reading; not recomputed."""
    readings = json.loads((REPO / "results/h21/d52-h28-seed-count/results.json").read_text())["readings"]
    out = {}
    for metric, rival in itertools.product(METRICS, RIVALS):
        size = readings[f"scorer:{metric}:{rival}"]["per_size"]
        one, five = size["1"], size["5"]
        out[f"{metric}:{rival}"] = {"single_seed_range": one["max"] - one["min"], "single_seed_sd": one["sd"],
                                    "single_seed_mean_width": one["mean_width"], "five_seed_width": five["mean_width"],
                                    "q": (one["max"] - one["min"]) / five["mean_width"]}
    return out


def main() -> None:
    start = time.time()
    model, runs, units = d52.load_pool()
    weights = h27.build_pool({"h28": model}, DRAWS, SEED).weights["h28"]
    scored = score_rows(model, runs, units, weights)
    cells = subset_cells(scored)
    checked = gate(model, runs, units, weights, scored, cells)
    readings = {f"{metric}:{rival}": {"spread": spread(scored, cells, metric, rival),
                                      "per_size": summarise(cells, metric, rival),
                                      "leave_one_run_out": carried(cells, metric, rival)}
                for metric, rival in itertools.product(METRICS, RIVALS)}
    out = {"protocol": PROTOCOL, "protocol_commit": PROTOCOL_COMMIT, "label": LABEL, "draws": DRAWS, "seed": SEED,
           "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)), "units": units,
           "rival_scores": {rival: {m: float(d48.row_score(scored[rival][m])[0]) for m in METRICS} for rival in RIVALS},
           "gate": checked, "per_run": per_run(scored, cells), "subsets": cells, "readings": readings,
           "d52_reference": d52_reference(), "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    primary = readings[":".join(PRIMARY)]
    print(json.dumps({"gate": {k: checked[k] for k in ("largest_difference", "values_checked", "row_score_against_scorer", "lead")},
                      "single_runs": {run: round(c["delta"], 4) for run, c in
                                      ((r, cells["rank_averaged"][str(r)]["minus"]["B3_behaviour"]) for r in RUN_IDS)},
                      "spread": {k: primary["spread"][k] for k in ("range", "sd", "six_run_width", "q", "word")},
                      "carried": primary["leave_one_run_out"]["word"], "seconds": out["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
