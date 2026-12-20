"""D31: route, pair or scenario as the resampling unit on the three-seed H27 pool (protocol.md, committed first).
Post hoc, exploratory, descriptive: rescores of stored axes, nothing is refit, no method is chosen.

    export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src
    /opt/miniconda3/bin/python results/h21/h27-three-seed-resample-key/run.py > results/h21/h27-three-seed-resample-key/run.log

Keys, floors, cells and the locked rule come from resample-key/run.py, rows and metrics from top10-secondary/run.py,
both imported unchanged. New here: seven rows and both metrics under a key, the gates, the families, the survival table.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rk = load("resample_key_run", REPO / "results/h21/resample-key/run.py")
top10 = load("top10_secondary", REPO / "results/h21/top10-secondary/run.py")
from chance import real_pool  # noqa: E402  (on sys.path once resample-key is loaded)
from score_views import Model, Pool, build_pool, contrast, load_model, pooled_row, unit_sets, units_rule  # noqa: E402

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/h27-three-seed-resample-key/protocol.md"
KEYS, ALTERNATIVES = rk.KEYS, ("route", "scenario")
DRAWS, SEED, TOL = rk.DRAWS, rk.SEED, 1e-9
METRICS, RIVAL = top10.METRICS, top10.RIVAL
ROWS = tuple(top10.STEMS)
PAIRS = list(itertools.combinations(ROWS, 2))
FLOOR_ROWS = ("m23", "m40", "B3_infraction", "B3_behaviour")
POOL, CROSS = "h27x3", "h27x3-h21b"
POOLS = {POOL: {"res": REPO / "results/savio/f2d-h27/res3", "axes": REPO / "results/h27/axes3", "stems": top10.STEMS},
         "h21b": {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes", "stems": rk.ROWS}}
CLUSTERS = {"route": 589, "pair": 100, "scenario": 25}
D27 = REPO / "results/h21/h27-three-seed-robust/results.json"
RESAMPLE_KEY = REPO / "results/h21/resample-key/resample-key.json"
STATUSES = ("kept", "lost", "flipped", "new")
# resample-key's two-seed H27 decision statements and the three-seed cell that asks the same question.
TWO_SEED = {"D3": ("A", "m23 - B3_behaviour [rank_averaged]"), "D4": ("B", "m23 - B3_infraction [rank_averaged]"),
            "D11": ("C", "m23 floor ratio"), "D12": ("C", "m40 floor ratio"),
            "D14": ("C", "B3_behaviour floor ratio"), "D15": ("C", "B3_infraction floor ratio"),
            "D5": ("C", "m23 floor ratio, three seeds - h21b")}


def load_pool(name: str) -> tuple[Model, list[str]]:
    res = POOLS[name]["res"]
    model = load_model(name, res / "manifest.json", res / "routes.jsonl", None)
    return model, unit_sets(units_rule(model)["admitted"], [])["primary"]


def draws(model: Model) -> dict[str, dict]:
    """Per key: the sorted clusters, each route's cluster label and the (draws + 1, routes) weights."""
    out = {}
    for key in KEYS:
        labels = rk.cluster_labels(model, key)
        clusters, weights = rk.cluster_weights(labels, DRAWS, SEED)
        out[key] = {"clusters": clusters, "labels": labels, "weights": weights}
    return out


def score_key(model: Model, units: list[str], axes: Path, stems: dict[str, str], drawn: dict) -> dict:
    weights = drawn["weights"]
    pool = Pool({"p": model}, {"p": weights}, len(drawn["clusters"]))
    scored = {row: pooled_row(pool, {"p": axes / f"{stem}.json"}, {"p": units}) for row, stem in stems.items()}
    scores = {row: {m: s[m] for m in METRICS} for row, s in scored.items()}
    floors = rk.floors(model, units, weights)
    absent = (weights[1:] @ real_pool(model, units)["gaps"].T.astype(float) == 0).mean(axis=0)
    with np.errstate(invalid="ignore"):
        ratios = {row: scores[row]["rank_averaged"] / floors for row in stems}
    return {**drawn, "scores": scores, "floors": floors, "ratios": ratios,
            "unit_absent_share": dict(zip(units, absent.tolist()))}


# ---------- gates ----------

def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def as_summary(cell: dict) -> dict:
    return {"point": cell["point"], "median": cell["median"], "interval": [cell["lower"], cell["upper"]]}


def d27_gate(three: dict, h21b: dict, units: list[str], d27: dict) -> dict[str, bool]:
    """Pair key against D27's results.json: Part A ratios, H21b and the paired difference; Part B rows and pairs."""
    a, b = d27["A"], d27["B"]["three_seed"]
    t, h = three["pair"], h21b["pair"]
    summary = rk.summary
    checks = {"A floor": rk.same_summary(summary(t["floors"]), a["three_seed"]["floor"]),
              "A h21b floor": rk.same_summary(summary(h["floors"]), a["h21b"]["floor"]),
              "B units": units == b["units"],
              "B pair order": [(p["a"], p["b"]) for p in b["pairs"]] == PAIRS}
    for row in FLOOR_ROWS:
        checks[f"A ratio {row}"] = rk.same_summary(summary(t["ratios"][row]), a["three_seed"]["ratios"][row])
        checks[f"A h21b ratio {row}"] = rk.same_summary(summary(h["ratios"][row]), a["h21b"]["ratios"][row])
        checks[f"A three minus h21b {row}"] = rk.same_summary(summary(t["ratios"][row] - h["ratios"][row]),
                                                              a["rows"][row]["three_minus_h21b"])
    for row, by_metric in b["rows"].items():
        for m in METRICS:
            checks[f"B score {row} {m}"] = close(t["scores"][row][m][0], by_metric[m]["score"])
            if row != RIVAL:
                mine = contrast(t["scores"][row][m], t["scores"][RIVAL][m])
                checks[f"B {row} - {RIVAL} {m}"] = rk.same_contrast(mine, by_metric[m]["minus_" + RIVAL])
    for p in b["pairs"]:
        for m in METRICS:
            mine = contrast(t["scores"][p["a"]][m], t["scores"][p["b"]][m])
            checks[f"B {p['a']} - {p['b']} {m}"] = (rk.same_contrast(mine, p[m])
                                                    and top10.separated(mine["interval"]) == p[m]["separated"])
    return checks


def resample_key_gate(h21b: dict, recorded: dict) -> dict[str, bool]:
    """H21b under every key against resample-key.json: clusters, floor, five ratios, D1 and D2."""
    checks = {}
    for key in KEYS:
        s, rec = h21b[key], recorded["by_key"]["h21b"][key]
        checks[f"{key} clusters"] = len(s["clusters"]) == rec["clusters"]
        checks[f"{key} floor"] = rk.same_summary(rk.summary(s["floors"]), rec["floor"])
        for row, r in rec["ratios"].items():
            checks[f"{key} ratio {row}"] = rk.same_summary(rk.summary(s["ratios"][row]), r)
        for sid, rival in (("D1", "B3_behaviour"), ("D2", "B3_infraction")):
            (cell,) = [c for c in recorded["statements"] if c["id"] == sid and c["key"] == key]
            mine = rk.summary(s["scores"]["m23"]["rank_averaged"] - s["scores"][rival]["rank_averaged"])
            checks[f"{key} {sid}"] = rk.same_summary(mine, as_summary(cell))
    return checks


def key_free_gate(scored: dict) -> dict[str, bool]:
    """Draw 0 is the full pool under every key, so every point and the floor agree with the pair key."""
    checks = {}
    for pool, by_key in scored.items():
        ref = by_key["pair"]
        for key, s in by_key.items():
            checks[f"{pool} {key}"] = close(s["floors"][0], ref["floors"][0]) and all(
                close(s["scores"][row][m][0], ref["scores"][row][m][0]) for row in s["scores"] for m in METRICS)
    return checks


def structure_gate(models: dict[str, Model], drawn: dict[str, dict]) -> dict[str, bool]:
    """Cluster counts, pair weights equal build_pool, one scenario map, shared clusters for the joint draws."""
    checks = {f"{POOL} {key} clusters": len(drawn[POOL][key]["clusters"]) == n for key, n in CLUSTERS.items()}
    for name, model in models.items():
        checks[f"{name} pair weights equal build_pool"] = np.array_equal(
            drawn[name]["pair"]["weights"], build_pool({name: model}, DRAWS, SEED).weights[name])
    checks["scenario maps equal"] = rk.slice_scenarios(models[POOL]) == rk.slice_scenarios(models["h21b"])
    for key in ("pair", "scenario"):
        checks[f"{key} clusters shared"] = drawn[POOL][key]["clusters"] == drawn["h21b"][key]["clusters"]
    checks["route clusters differ"] = drawn[POOL]["route"]["clusters"] != drawn["h21b"]["route"]["clusters"]
    return checks


# ---------- cells, readings, survival ----------

def defined(values: np.ndarray) -> np.ndarray:
    """Drops draws whose ratio is 0/0: no unit has a failing route in the draw, so every row and the floor are 0
    (deviation from protocol.md: one scenario-key draw on three seeds, see report.md)."""
    assert not np.isnan(values[0])
    return values[~np.isnan(values)]


def ratio_cell(sid: str, text: str, pool: str, null: float, key: str, values: np.ndarray) -> dict:
    """resample-key's cell over the defined draws, with the class it would have if each undefined draw sat at
    either extreme instead."""
    undefined = np.isnan(values)
    bounds = [rk.interval_class(*rk.summary(np.where(undefined, end, values))["interval"], null)
              for end in (-np.inf, np.inf)]
    return {**rk.cell(sid, text, pool, null, key, defined(values)), "undefined_draws": int(undefined.sum()),
            "class_if_undefined_at_ends": bounds}


def contrast_cell(sid: str, a: str, b: str, metric: str, key: str, scores: dict) -> dict:
    cell = rk.cell(sid, f"{a} - {b} [{metric}]", POOL, 0.0, key, scores[a][metric] - scores[b][metric])
    return {**cell, "metric": metric, "a": a, "b": b}


def families(three: dict, h21b: dict) -> dict[str, list[dict]]:
    """A: rows minus B3-behaviour; B: all 21 pairs; C: floor ratios and three seeds minus H21b. Ids are key-free."""
    rival_rows = [(m, row) for m in METRICS for row in ROWS if row != RIVAL]
    pairs = [(m, a, b) for m in METRICS for a, b in PAIRS]
    out = {"A": [], "B": [], "C": []}
    for key in KEYS:
        s, h = three[key], h21b[key]
        out["A"] += [contrast_cell(f"A{i}", row, RIVAL, m, key, s["scores"]) for i, (m, row) in enumerate(rival_rows, 1)]
        out["B"] += [contrast_cell(f"B{i}", a, b, m, key, s["scores"]) for i, (m, a, b) in enumerate(pairs, 1)]
        out["C"] += [ratio_cell(f"C{i}", f"{row} floor ratio", POOL, 1.0, key, s["ratios"][row])
                     for i, row in enumerate(FLOOR_ROWS, 1)]
        out["C"] += [ratio_cell(f"C{i}", f"{row} floor ratio, three seeds - h21b", CROSS, 0.0, key,
                             s["ratios"][row] - h["ratios"][row]) for i, row in enumerate(FLOOR_ROWS, 5)]
    for cells in out.values():
        rk.compare_with_pair(cells)
    return out


def readings(fams: dict[str, list[dict]]) -> dict:
    keysets = {"route": ("route",), "scenario": ("scenario",), "both": ALTERNATIVES}
    out = {f: {name: rk.reading(cells, keys) for name, keys in keysets.items()} for f, cells in fams.items()}
    out["overall"] = {name: rk.reading(fams["B"] + fams["C"], keys) for name, keys in keysets.items()}
    return out


def survival(cells: list[dict]) -> dict:
    """Each pair-key separation under an alternative key: kept, lost (now includes 0) or flipped; plus new ones."""
    ref = {c["statement"]: c for c in cells if c["key"] == "pair"}
    out = {}
    for key in ALTERNATIVES:
        rows = []
        for c in (c for c in cells if c["key"] == key):
            pair_class = ref[c["statement"]]["class"]
            pair_sep, sep = pair_class != "includes", c["class"] != "includes"
            if not (pair_sep or sep):
                continue
            status = ("new" if not pair_sep else "kept" if c["class"] == pair_class else
                      "lost" if not sep else "flipped")
            rows.append({"statement": c["statement"], "metric": c["metric"], "status": status, "pair_class": pair_class,
                         "class": c["class"], "marginal": bool(c.get("marginal")), "point": c["point"],
                         "median": c["median"], "lower": c["lower"], "upper": c["upper"]})
        counts = {m: {s: sum(r["status"] == s and r["metric"] == m for r in rows) for s in STATUSES} for m in METRICS}
        out[key] = {"cells": rows, "counts": counts}
    return out


def beside(fams: dict[str, list[dict]], recorded: dict) -> list[dict]:
    """resample-key's two-seed H27 cells next to the three-seed cell asking the same question (descriptive)."""
    fields = ("statement", "point", "median", "lower", "upper", "class")
    out = []
    for sid, (family, text) in TWO_SEED.items():
        for key in KEYS:
            (two,) = [c for c in recorded["statements"] if c["id"] == sid and c["key"] == key]
            (three,) = [c for c in fams[family] if c["statement"] == text and c["key"] == key]
            out.append({"two_seed_id": sid, "key": key, "two_seed": {k: two[k] for k in fields},
                        "three_seed": {"id": three["id"], **{k: three[k] for k in fields}}})
    return out


def describe(model: Model, units: list[str], by_key: dict) -> dict:
    out = {"routes": len(model.routes), "failing": int(sum(r["failed"] for r in model.routes)), "units": units}
    pairs_per_scenario = Counter(rk.slice_scenarios(model).values())
    for key, s in by_key.items():
        sizes = sorted(Counter(s["labels"]).values())
        out[key] = {"clusters": len(s["clusters"]),
                    "routes_per_cluster": {"min": sizes[0], "median": float(np.median(sizes)), "max": sizes[-1]},
                    "floor": rk.summary(s["floors"]),
                    "floor_bias_median_minus_point": float(np.median(s["floors"][1:]) - s["floors"][0]),
                    "ratios": {row: rk.summary(defined(r)) for row, r in s["ratios"].items()},
                    "ratio_bias_median_minus_point": {row: float(np.median(defined(r)[1:]) - r[0])
                                                      for row, r in s["ratios"].items()},
                    "undefined_ratio_draws": int(np.isnan(s["ratios"][ROWS[0]]).sum()),
                    "unit_absent_share": s["unit_absent_share"]}
    out["pairs_per_scenario"] = dict(sorted(pairs_per_scenario.items()))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    models, units, drawn, scored = {}, {}, {}, {}
    for name, spec in POOLS.items():
        models[name], units[name] = load_pool(name)
        drawn[name] = draws(models[name])
        scored[name] = {key: score_key(models[name], units[name], spec["axes"], spec["stems"], drawn[name][key])
                        for key in KEYS}
        print(name, "scored", flush=True)
    recorded = json.loads(RESAMPLE_KEY.read_text())
    gates = {"d27": d27_gate(scored[POOL], scored["h21b"], units[POOL], json.loads(D27.read_text())),
             "resample_key": resample_key_gate(scored["h21b"], recorded),
             "key_free": key_free_gate(scored), "structure": structure_gate(models, drawn)}
    failed = [f"{g}: {c}" for g, checks in gates.items() for c, ok in checks.items() if not ok]
    if failed:
        raise SystemExit(f"gate failed, nothing written: {failed}")
    print("gates passed:", {g: len(c) for g, c in gates.items()}, flush=True)
    fams = families(scored[POOL], scored["h21b"])
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "floor_draws": rk.FLOOR_DRAWS, "margin": rk.MARGIN,
           "gates": {"passed": True, "tolerance": TOL, "checks": {g: len(c) for g, c in gates.items()}},
           "pools": {name: describe(models[name], units[name], scored[name]) for name in POOLS},
           "families": fams, "readings": readings(fams), "survival": survival(fams["B"]),
           "two_seed_beside_three_seed": beside(fams, recorded)}
    args.output.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    print(json.dumps({f: {k: r["verdict"] for k, r in v.items()} for f, v in out["readings"].items()}, indent=1))
    print(json.dumps({k: v["counts"] for k, v in out["survival"].items()}, indent=1))


if __name__ == "__main__":
    main()
