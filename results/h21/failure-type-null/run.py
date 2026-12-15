"""Failure-type null on H21b: permute failing routes only within crash-type strata (protocol.md).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/failure-type-null/run.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("chance", HERE.parent / "chance-floor/chance.py")
chance = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(chance)
from score_views import build_pool, load_model, run_unit_scores  # noqa: E402  (on sys.path once chance is loaded)

REPO = chance.REPO
H21B = REPO / "results/h21/h21b"
ROWS = chance.H21B_ROWS
PERMS, DRAWS, SEED = 1000, 2000, 0
PRIORITY = (("pedestrian", "collisions_pedestrian"), ("vehicle", "collisions_vehicle"),
            ("layout", "collisions_layout"))
EXPECTED_PRIORITY = {"pedestrian": 29, "vehicle": 84, "layout": 49, "other": 12}
METRICS = {"RA": "rank_averaged", "T10": "top10"}
LEADS = (("m23", "B3_behaviour"), ("m23", "B3_infraction"), ("m40", "B3_behaviour"), ("B3_infraction", "B3_behaviour"))
HALF = 0.5


def crash_keys(record: dict) -> frozenset:
    return frozenset(k for k, v in record.get("infractions", {}).items() if v)


def priority_stratum(keys: frozenset) -> str:
    return next((name for name, key in PRIORITY if key in keys), "other")


def exact_stratum(keys: frozenset) -> str:
    return "+".join(sorted(keys)) or "none"


def labels(model, keys: dict[str, frozenset], kind: str) -> np.ndarray:
    """One label per scored route; every passing route shares the label 'passing'."""
    def one(route):
        if not route["failed"]:
            return "passing"
        if kind == "unstratified":
            return "failing"
        return (priority_stratum if kind == "priority" else exact_stratum)(keys[route["id"]])
    return np.array([one(r) for r in model.routes])


def permutations(label: np.ndarray, n: int, seed: int) -> np.ndarray:
    """(n, routes) bijections that move each route only within its label."""
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(label == g) for g in sorted(set(label))]
    out = np.tile(np.arange(len(label)), (n, 1))
    for i in range(n):
        for idx in groups:
            out[i, idx] = rng.permutation(idx)
    return out


def scores(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray) -> dict[str, np.ndarray]:
    """Mean over units per weight row, for both metrics."""
    per_unit = run_unit_scores(axes, gaps, weights)
    return {m: per_unit[key].mean(axis=0) for m, key in METRICS.items()}


def null_means(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray, perms: np.ndarray) -> dict[str, np.ndarray]:
    total = {m: np.zeros(weights.shape[0]) for m in METRICS}
    for relabel in perms:
        for m, s in scores(axes[:, relabel], gaps, weights).items():
            total[m] += s
    return {m: t / len(perms) for m, t in total.items()}


def interval(x: np.ndarray) -> list[float]:
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def retained(e_s: np.ndarray, e_u: np.ndarray) -> dict:
    """R = E_S / E_U at the point (index 0) and over bootstrap rows 1..; undefined if E_U <= 0 too often."""
    boot_s, boot_u = e_s[1:], e_u[1:]
    nonpositive = float(np.mean(boot_u <= 0))
    out = {"point": float(e_s[0] / e_u[0]) if e_u[0] > 0 else None, "share_E_U_nonpositive": nonpositive}
    if nonpositive > 0.025:
        out["interval"] = "undefined"
        out["reading"] = "no reading"
        return out
    lo, hi = interval(np.where(boot_u > 0, boot_s / np.where(boot_u > 0, boot_u, 1), -np.inf))
    out["interval"] = [lo, hi]
    out["reading"] = "type-explained" if hi < HALF else "beyond type" if lo > HALF else "mixed"
    return out


def summarise(cell: dict[str, dict[str, np.ndarray]]) -> dict:
    rows = {}
    for row, v in cell.items():
        e_u, e_s = v["obs"] - v["N_U"], v["obs"] - v["N_S"]
        rows[row] = {"obs": float(v["obs"][0]), "N_U": float(v["N_U"][0]), "N_S": float(v["N_S"][0]),
                     "E_U": float(e_u[0]), "E_U_interval": interval(e_u[1:]),
                     "E_S": float(e_s[0]), "E_S_interval": interval(e_s[1:]), "R": retained(e_s, e_u)}
    leads = {}
    for a, b in LEADS:
        raw = cell[a]["obs"] - cell[b]["obs"]
        cond = (cell[a]["obs"] - cell[a]["N_S"]) - (cell[b]["obs"] - cell[b]["N_S"])
        leads[f"{a} - {b}"] = {"raw": float(raw[0]), "raw_interval": interval(raw[1:]),
                               "conditioned": float(cond[0]), "conditioned_interval": interval(cond[1:])}
    return {"rows": rows, "leads": leads}


def lead_reading(lead: dict) -> str:
    return "lead survives conditioning" if lead["conditioned_interval"][0] > 0 else "lead not shown"


def axis_purity(axes: np.ndarray, label: np.ndarray) -> list[dict]:
    out = []
    for axis in axes:
        members = label[axis]
        counts = {g: int(np.sum(members == g)) for g in sorted(set(members))}
        out.append({"size": int(axis.sum()), "strata": counts,
                    "purity": max(counts.values()) / axis.sum() if axis.sum() else None})
    return out


def main() -> None:
    model = load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    records = {json.loads(l)["id"]: json.loads(l) for l in (H21B / "routes.jsonl").read_text().splitlines()}
    keys = {r["id"]: crash_keys(records[r["id"]]) for r in model.routes if r["failed"]}
    label = {k: labels(model, keys, k) for k in ("unstratified", "priority", "exact")}
    priority_counts = {g: int(np.sum(label["priority"] == g)) for g in EXPECTED_PRIORITY}
    assert priority_counts == EXPECTED_PRIORITY, priority_counts
    exact_counts = {g: int(np.sum(label["exact"] == g)) for g in sorted(set(label["exact"])) if g != "passing"}
    perms = {k: permutations(v, PERMS, SEED) for k, v in label.items()}
    weights = build_pool({"h21b": model}, DRAWS, SEED).weights["h21b"]
    assert np.all(weights[0] == 1)
    recorded = json.loads((REPO / "results/h21/chance-floor/chance.json").read_text())["h21b"]["unit_sets"]

    out = {"label": "post hoc, exploratory, descriptive (protocol.md)", "routes": len(model.ids),
           "failing": int(sum(r["failed"] for r in model.routes)), "permutations": PERMS, "bootstrap_draws": DRAWS,
           "seed": SEED, "priority_strata": priority_counts, "exact_strata": exact_counts,
           "checks": {}, "unit_sets": {}}
    for set_name, units in chance.h21b_unit_sets(model).items():
        pool = chance.real_pool(model, units)
        composition = {}
        for unit, row in zip(units, pool["gaps"]):
            members = label["priority"][row]
            composition[unit] = {g: int(np.sum(members == g)) for g in EXPECTED_PRIORITY}
        raw = {}
        for row, stem in ROWS.items():
            axes = chance.row_axes(H21B / f"axes/{stem}.json", pool["index"])
            obs = scores(axes, pool["gaps"], weights)
            nulls = {k: null_means(axes, pool["gaps"], weights, perms[k]) for k in perms}
            raw[row] = {"axes": axes, "obs": obs, "nulls": nulls}
            assert abs(obs["RA"][0] - recorded[set_name]["null1"][row]["observed"]) < 1e-9, (set_name, row)
            gap = abs(nulls["unstratified"]["RA"][0] - recorded[set_name]["null1"][row]["null_mean"])
            out["checks"][f"{set_name}/{row}"] = {"N_U_minus_chance_json": float(gap), "passes": bool(gap <= 0.005)}
        cells = {}
        for strata in ("priority", "exact"):
            for m in METRICS:
                cell = {row: {"obs": v["obs"][m], "N_U": v["nulls"]["unstratified"][m], "N_S": v["nulls"][strata][m]}
                        for row, v in raw.items()}
                cells[f"{strata}/{m}"] = summarise(cell)
        out["unit_sets"][set_name] = {
            "units": units, "composition_priority": composition, "cells": cells,
            "axis_purity_priority": {row: axis_purity(v["axes"], label["priority"]) for row, v in raw.items()}}

    primary = out["unit_sets"]["rescore_primary"]["cells"]["priority/RA"]
    out["locked"] = {"cell": "rescore_primary / priority / RA",
                     "readings": {row: v["R"]["reading"] for row, v in primary["rows"].items()},
                     "m23_lead_over_B3_behaviour": lead_reading(primary["leads"]["m23 - B3_behaviour"]),
                     "raw_lead_interval_includes_0": bool(primary["leads"]["m23 - B3_behaviour"]["raw_interval"][0] <= 0)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["locked"], indent=1))
    print(json.dumps(out["checks"], indent=1))
    for set_name, s in out["unit_sets"].items():
        for cell_name, cell in s["cells"].items():
            print(f"\n== {set_name} {cell_name}")
            for row, v in cell["rows"].items():
                r = v["R"]
                print(f"{row:14s} obs {v['obs']:.4f} N_U {v['N_U']:.4f} N_S {v['N_S']:.4f} "
                      f"E_U {v['E_U']:+.4f} E_S {v['E_S']:+.4f} R {r['point']} {r['interval']} {r['reading']}")
            for name, v in cell["leads"].items():
                print(f"  {name}: raw {v['raw']:+.4f} {np.round(v['raw_interval'], 4)} "
                      f"cond {v['conditioned']:+.4f} {np.round(v['conditioned_interval'], 4)}")


if __name__ == "__main__":
    main()
