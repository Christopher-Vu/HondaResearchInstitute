"""D57 (post hoc, descriptive): H27's seven rows against random relabellings of their own groups, sizes and overlaps kept.

Protocol docs/research/experiments/d57-h27-size-null/protocol.md (390d39b3), committed before this file. D56's run.py is
imported: through it D55's relabel (D54's relabel on membership classes), scored_point, reading and per_unit, D56's compared
(m23 against B3-behaviour, with its fixed words), and D54's b1_random and point. Loading, units, rows, the pair draws and the
floor are H27's read.py (docs/research/experiments/h27-fresh-seeds/read.py). Nothing is refit or chosen, and nothing here can
change H27's locked no_conclusion.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d57-h27-size-null/run.py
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

_spec = importlib.util.spec_from_file_location("d56_h21b_size_null", REPO / "results/h21/d56-h21b-size-null/run.py")
d56 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d56
_spec.loader.exec_module(d56)
d55, d54, views = d56.d55, d56.d54, d56.views
h27 = d54.h27
assert Path(h27.__file__).resolve() == REPO / "docs/research/experiments/h27-fresh-seeds/read.py", h27.__file__

PROTOCOL = REPO / "docs/research/experiments/d57-h27-size-null/protocol.md"
PROTOCOL_COMMIT = "390d39b3"
LABEL = ("post hoc, descriptive; cannot change H27's locked no_conclusion; not a significance test; "
         "changes no tagged row, VARIANTS.md or the method count (325)")
ROWS = h27.ROWS
METRICS = d54.METRICS
NULL_DRAWS, GENERATOR_SEED = 10_000, 57
DRAWS, POOL_SEED, TOL = d54.DRAWS, d54.POOL_SEED, d54.TOL
H27 = REPO / "results/h27"
POOLS = {
    "two_seed": {"role": "primary", "res": H27, "axes": H27 / "axes", "read": H27 / "read.json",
                 "failing_by_seed": {27: 61, 28: 65},
                 "top10_floor": (REPO / "results/h21/top10-secondary/top10.json", ("h27", "floor", "top10"))},
    "three_seed": {"role": "secondary, descriptive", "res": REPO / "results/savio/f2d-h27/res3", "axes": H27 / "axes3",
                   "read": H27 / "read3.json", "failing_by_seed": {27: 61, 28: 65, 29: 62},
                   "top10_floor": (REPO / "results/h21/h27-three-seed-robust/results.json",
                                   ("B", "three_seed", "floor", "top10"))},
}


class GateFailed(Exception):
    pass


def load(name: str):
    """As read.py: the pool's scored routes, its primary units, and each row's one stored run."""
    pool = POOLS[name]
    model = h27.load_model("h27", pool["res"] / "manifest.json", pool["res"] / "routes.jsonl", None)
    units = h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]
    runs = {row: views.read_axes(pool["axes"] / f"{stem}.json") for row, stem in ROWS.items()}
    return model, runs, units


def committed_top10_floor(name: str) -> float:
    path, keys = POOLS[name]["top10_floor"]
    cell = json.loads(path.read_text())
    for key in keys:
        cell = cell[key]
    return cell["best_size_mean"]


def check_pool(name: str, model, runs: dict, units: list[str], read: dict) -> None:
    failing = [r for r in model.routes if r["failed"]]
    by_seed = dict(sorted(Counter(r["seed"] for r in failing).items()))
    if (len(model.ids), len(failing)) != (read["routes"], read["failing"]) or by_seed != POOLS[name]["failing_by_seed"]:
        raise GateFailed(f"{name}: {len(model.ids)} routes, failing {by_seed}")
    if not all(r["id"].startswith(str(r["seed"])) for r in model.routes):
        raise GateFailed(f"{name}: a route id does not start with its seed")
    if units != read["primary_units"]:
        raise GateFailed(f"{name}: units {units}")
    for row, run in runs.items():
        if len(run) != 1 or [set(a) for a in d55.relabel(run[0], model)] != [set(a) for a in run[0]]:
            raise GateFailed(f"{name}: unshuffled {row} does not rebuild its one stored run")


def lead_checks(model, runs: dict, units: list[str], stored: dict) -> dict:
    """Each row minus B3-behaviour with read.py's pair draws, against the locked read's minus_B3_behaviour."""
    pool = h27.build_pool({"h27": model}, DRAWS, POOL_SEED)
    if pool.n_pairs != 100:
        raise GateFailed(f"{pool.n_pairs} pairs")
    weights = pool.weights["h27"]
    scores = {row: views.model_row_scores(model, weights, [d55.relabel(run[0], model)], units)["rank_averaged"]["score"]
              for row, run in runs.items()}
    checks = {}
    for row in ROWS:
        if row == "B3_behaviour":
            continue
        lead, want = views.contrast(scores[row], scores["B3_behaviour"]), stored[row]["minus_B3_behaviour"]
        checks |= {f"{row} minus B3_behaviour {k}": (a, b) for k, a, b in
                   zip(("delta", "low", "high"), [lead["delta"], *lead["interval"]], [want["delta"], *want["interval"]])}
    return checks


def gate(name: str, model, runs: dict, units: list[str]) -> dict:
    """The protocol's gate for one pool: counts, units, unshuffled rebuilds, every locked point, lead, floor and ratio."""
    read = json.loads(POOLS[name]["read"].read_text())
    check_pool(name, model, runs, units, read)
    stored = read["scores"]["rows"]
    real = {row: d55.scored_point(model, d55.relabel(run[0], model), units) for row, run in runs.items()}
    checks = {}
    for row in ROWS:
        checks |= {f"{row} {m}": (real[row][m]["row"], stored[row][m]) for m in METRICS}
        checks |= {f"{row} unit {u}": (float(real[row]["rank_averaged"]["units"][i]), stored[row]["per_unit"][f"h27:{u}"])
                   for i, u in enumerate(units)}
    checks |= lead_checks(model, runs, units, stored)
    floors = d54.b1_random(model, units)
    checks |= {"B1 rank_averaged": (floors["rank_averaged"], read["floor"]["best_size_mean"]),
               "B1 top10": (floors["top10"], committed_top10_floor(name))}
    checks |= {f"{row} ratio": (real[row]["rank_averaged"]["row"] / floors["rank_averaged"], read["ratios"][row])
               for row in ROWS}
    by_check = {key: abs(a - b) for key, (a, b) in checks.items()}
    failed = [key for key, d in by_check.items() if d > TOL]
    if failed:
        raise GateFailed(f"{name}: {failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check), "by_check": by_check,
            "rows": {row: {m: real[row][m]["row"] for m in METRICS} for row in ROWS},
            "real_units": {row: real[row]["rank_averaged"]["units"].tolist() for row in ROWS}, "B1_random": floors}


def null_draws(model, runs: dict, units: list[str], rng: np.random.Generator) -> dict:
    out = {row: {m: {"row": np.empty(NULL_DRAWS), "units": np.empty((NULL_DRAWS, len(units)))} for m in METRICS}
           for row in ROWS}
    for d in range(NULL_DRAWS):
        for row, run in runs.items():
            scored = d55.scored_point(model, d55.relabel(run[0], model, rng), units)
            for m in METRICS:
                out[row][m]["row"][d] = scored[m]["row"]
                out[row][m]["units"][d] = scored[m]["units"]
    return out


def reading(real: float, null: np.ndarray, b1: float) -> dict:
    """D55's reading, with output 3's two ratios to B1 random beside it."""
    out = d55.reading(real, null, b1)
    return out | {"null_median_over_B1": float(np.median(null)) / b1, "real_over_B1": real / b1}


def structure(model, runs: dict) -> dict:
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    seeds = sorted({r["seed"] for r in model.routes})
    out = {}
    for row, run in runs.items():
        keys, members = d55.classes(run[0])
        out[row] = {"groups": len(run[0]), "sizes": [len(a) for a in run[0]],
                    "memberships": sum(len(a) for a in run[0]), "classes": len(keys),
                    "routes_in_two_or_more": sum(len(m) for k, m in zip(keys, members) if len(k) > 1),
                    "sizes_by_seed": [{str(s): sum(seed_of[r] == s for r in a) for s in seeds} for a in run[0]]}
    return out


def inputs(name: str) -> dict:
    pool = POOLS[name]
    files = [pool["res"] / "manifest.json", pool["res"] / "routes.jsonl",
             *(pool["axes"] / f"{stem}.json" for stem in ROWS.values()), pool["read"], pool["top10_floor"][0]]
    return {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def cell(name: str, rng: np.random.Generator) -> dict:
    model, runs, units = load(name)
    checked = gate(name, model, runs, units)
    print(f"{name} gate passed: largest difference {checked['largest_difference']:.2e} over "
          f"{checked['values_checked']} values", flush=True)
    null = null_draws(model, runs, units, rng)
    readings = {row: {m: reading(checked["rows"][row][m], null[row][m]["row"], checked["B1_random"][m]) for m in METRICS}
                for row in ROWS}
    comparison = {m: d56.compared(readings["m23"][m], readings["B3_behaviour"][m]) for m in METRICS}
    failing = [r for r in model.routes if r["failed"]]
    return {"role": POOLS[name]["role"], "routes": len(model.ids), "failing": len(failing),
            "failing_by_seed": {str(s): c for s, c in sorted(Counter(r["seed"] for r in failing).items())},
            "units": units, "inputs_sha256": inputs(name), "structure": structure(model, runs), "gate": checked,
            "readings": readings, "comparison": comparison,
            "answers": {"per_row": {row: readings[row]["rank_averaged"]["answer"] for row in ROWS},
                        "margins": comparison["rank_averaged"]["word"]},
            "per_unit": {row: d55.per_unit(checked["real_units"][row], null[row]["rank_averaged"]["units"], units)
                         for row in ROWS}}


def show(name: str, out: dict) -> None:
    for m in METRICS:
        for row in ROWS:
            r = out["readings"][row][m]
            q = r["null"]["quantiles"]
            print(f"{name} {m} {row}: real {r['real']['value']:.4f}; null median {q['50']:.4f} [{q['2.5']:.4f}, "
                  f"{q['97.5']:.4f}] max {r['null']['max']:.4f}; p {r['real']['share_at_or_above']:.4f} "
                  f"({r['real']['at_or_above_count']}) {r['real']['word']}; margin {r['margin']:+.4f}; "
                  f"B1 {r['B1_random']['value']:.4f} p {r['B1_random']['share_at_or_above']:.4f}")
        c = out["comparison"][m]
        print(f"{name} {m} m23 vs B3_behaviour: lead {c['m23_minus_B3_behaviour']:+.4f} = d {c['difference']:+.4f} "
              f"+ null-median gap {c['null_median_gap']:+.4f}; {c['word']}")
    print(f"{name} answers: {json.dumps(out['answers'])}", flush=True)


def main() -> None:
    start = time.time()
    rng = np.random.default_rng(GENERATOR_SEED)
    try:
        pools = {"two_seed": cell("two_seed", rng)}
    except GateFailed as failure:
        raise SystemExit(f"gate failed, nothing reported: {failure}")
    show("two_seed", pools["two_seed"])
    try:
        pools["three_seed"] = cell("three_seed", rng)
        show("three_seed", pools["three_seed"])
    except GateFailed as failure:
        pools["three_seed"] = {"role": POOLS["three_seed"]["role"], "gate_failed": str(failure)}
        print(f"three_seed gate failed, secondary cell not reported: {failure}")
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})", "pools": pools,
           "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
