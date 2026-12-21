"""Code audit r35, part 1: D41's stored records against the protocol, recounted with audit_ref.py only.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r35/records.py

Reads results/h21/paired-gap-coverage-size/results.json, D39's results.json and the two pools' manifests and routes.
Writes records.json beside this file. Seconds; no refit, no bootstrap.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("audit_ref", HERE / "audit_ref.py")
ref = importlib.util.module_from_spec(_spec)
sys.modules["audit_ref"] = ref
_spec.loader.exec_module(ref)

D41 = REPO / "results/h21/paired-gap-coverage-size/results.json"
D39 = REPO / "results/h21/paired-gap-coverage/results.json"
POOLS = {"h21b": REPO / "results/h21/h21b", "three_seed": REPO / "results/savio/f2d-h27/res3"}
ROWS, METHODS = ("m23", "m40", "B3_behaviour"), ("percentile", "basic", "bca")
LEVEL = 1 - 0.05 / 9
SIZES = {"0.3": 30, "0.7": 70}


def streams_collide(a, b) -> bool:
    return bool(np.array_equal(np.random.default_rng(a).integers(0, 2 ** 62, 16),
                               np.random.default_rng(b).integers(0, 2 ** 62, 16)))


def tally(records: list[dict], truth: dict, c: float, row: str, method: str, skip=()) -> dict:
    sides = [ref.side(truth[row], ref.rescale(r["point"], r[method], c))
             for r in (rec["arms"]["refit"]["gap"][row] | {"k": rec["k"]} for rec in records) if r["k"] not in skip]
    n = len(sides)
    out = {s: sides.count(s) for s in ("inside", "below", "above", "undefined")}
    return out | {"n": n, "upper_call": ref.end_call(out["above"], n, LEVEL),
                  "lower_call": ref.end_call(out["below"], n, LEVEL),
                  "upper_ci": ref.clopper_pearson(out["above"], n, LEVEL)}


def case_of(cells: dict) -> int:
    if cells["bca"]["upper_call"] == "too far":
        return 1
    if cells["percentile"]["upper_call"] == cells["basic"]["upper_call"] == "too wide":
        return 2
    return 3


def calls(sides: list[str]) -> tuple[str, str, str]:
    n, inside = len(sides), sides.count("inside")
    low, high = ref.clopper_pearson(inside, n, LEVEL)
    two = "under-covers" if high < 0.95 else ("over-covers" if low > 0.95 else "calibrated")
    return ref.end_call(sides.count("below"), n, LEVEL), ref.end_call(sides.count("above"), n, LEVEL), two


def subpool0_flips(records: list[dict], truth: dict, n: int) -> list[dict]:
    """Refit-arm calls that would change if sub-pool 0 (whose count stream is the sub-pool list stream) fell on a
    different side: the bound on what the stream collision can move."""
    flips = []
    for row in ROWS:
        for m in METHODS:
            for scaling, factor in (("rescaled", math.sqrt(1 - n / 100)), ("raw", 1.0)):
                sides = [ref.side(truth[row], ref.rescale(r["arms"]["refit"]["gap"][row]["point"],
                                                          r["arms"]["refit"]["gap"][row][m], factor)) for r in records]
                for alt in ("inside", "below", "above"):
                    if calls([alt] + sides[1:]) != calls(sides):
                        flips.append({"row": row, "method": m, "scaling": scaling, "stored_side": sides[0],
                                      "if": alt, "calls": calls(sides), "would_be": calls([alt] + sides[1:])})
    return flips


def main() -> None:
    d41, d39 = json.loads(D41.read_text()), json.loads(D39.read_text())
    pools = {name: ref.load_pool(path) for name, path in POOLS.items()}
    keys = {name: sorted(set(p["pair"])) for name, p in pools.items()}
    out: dict = {"pools": {name: {"routes": len(p["ids"]), "failing": int(p["failed"].sum()), "pair_keys": len(keys[name]),
                                  "keys_with_seed_suffix": sum(bool(ref.SEED_SUFFIX.search(k)) for k in keys[name])}
                           for name, p in pools.items()},
                 "same_pair_keys": keys["h21b"] == keys["three_seed"]}
    truth = d41["truth"]
    out["bonferroni_level"] = {"stored": d41["bonferroni_level"], "nine_cells": LEVEL}
    for f, n in SIZES.items():
        recs = sorted(d41["sizes"][f]["records"], key=lambda r: r["k"])
        lists = ref.subpool_lists(keys["h21b"], n, 100, (20261209, n))
        pair_of = {name: np.array(p["pair"]) for name, p in pools.items()}
        counts_ok = all(
            rec["routes"][name] == int(np.isin(pair_of[name], rec["pairs"]).sum()) and
            rec["failing"][name] == int((np.isin(pair_of[name], rec["pairs"]) & pools[name]["failed"]).sum())
            for rec in recs for name in POOLS)
        size_out = {
            "records": len(recs), "ks": [r["k"] for r in recs] == list(range(100)),
            "pair_lists_equal_protocol_formula": all(r["pairs"] == lists[r["k"]] for r in recs),
            "pairs_distinct_and_sized": all(len(set(r["pairs"])) == n for r in recs),
            "pairs_without_seed_suffix": all(not ref.SEED_SUFFIX.search(p) for r in recs for p in r["pairs"]),
            "route_and_failing_counts_match": counts_ok,
        }
        c, c_exact = math.sqrt(1 - n / 100), math.sqrt((1 - n / 100) * n / (n - 1))
        stored = d41["sizes"][f]["summary"]["refit"]
        recount, mismatches = {}, []
        for scaling, factor in (("rescaled", c), ("raw", 1.0), ("exact_mean_factor", c_exact)):
            cells = {row: {m: tally(recs, truth, factor, row, m) for m in METHODS} for row in ROWS}
            recount[scaling] = cells
            if scaling in stored:
                for row in ROWS:
                    for m in METHODS:
                        s = stored[scaling][m]["rows"][row]
                        mine = cells[row][m]
                        got = (mine["below"], mine["above"], mine["inside"], mine["undefined"])
                        want = (s["below"], s["above"], s["inside"], s["undefined"])
                        if got != want:
                            mismatches.append(f"{scaling} {row} {m}: {got} vs {want}")
        size_out["recount_mismatches"] = mismatches
        size_out["m23_upper"] = {s: {m: {"above": recount[s]["m23"][m]["above"], "call": recount[s]["m23"][m]["upper_call"],
                                         "ci": recount[s]["m23"][m]["upper_ci"]} for m in METHODS} for s in recount}
        size_out["case"] = {s: case_of(recount[s]["m23"]) for s in recount}
        size_out["control_same_as_m23"] = all(recount["rescaled"]["B3_behaviour"][m]["upper_call"] ==
                                              recount["rescaled"]["m23"][m]["upper_call"] for m in METHODS)
        size_out["factors"] = {"protocol_c": c, "exact_mean_c": c_exact}
        gap = [r["arms"]["refit"]["gap"]["m23"] for r in recs]
        real = np.array([g["point"] for g in gap]) - truth["m23"]
        spread = float(real.std(ddof=1) / np.mean([g["sd"] for g in gap]))
        size_out["m23_refit_shift"] = {
            "real_shift": float(real.mean()), "real_sd": float(real.std(ddof=1)),
            "real_rms_about_truth": float(np.sqrt(np.mean(real ** 2))),
            "bootstrap_shift": float(np.mean([g["median"] - g["point"] for g in gap])),
            "bootstrap_sd_mean": float(np.mean([g["sd"] for g in gap])), "spread_ratio": spread,
            "favours": "rescaled" if abs(spread - c) < abs(spread - 1) else "raw",
            "rms_ratio": float(np.sqrt(np.mean(real ** 2)) / np.mean([g["sd"] for g in gap])),
            "z0_mean": float(np.mean([g["bca_z0"] for g in gap])),
            "z0_below_0": int(sum(g["bca_z0"] < 0 for g in gap)),
            "bca_upper_below_percentile_upper": int(sum(g["bca"][1] < g["percentile"][1] for g in gap)),
        }
        raw_up = {r["k"] for r in recs if ref.side(truth["m23"], r["arms"]["refit"]["gap"]["m23"]["bca"]) == "above"}
        res_up = {r["k"] for r in recs
                  if ref.side(truth["m23"], ref.rescale(r["arms"]["refit"]["gap"]["m23"]["point"],
                                                        r["arms"]["refit"]["gap"]["m23"]["bca"], c)) == "above"}
        outside = sum(not (g[m][0] <= g["point"] <= g[m][1]) for g in
                      (r["arms"][a]["gap"][row] for r in recs for a in ("refit", "fixed") for row in ROWS)
                      for m in METHODS)
        size_out["m23_bca_upper_miss_sets"] = {"raw": sorted(raw_up), "rescaled": sorted(res_up),
                                               "raw_subset_of_rescaled": raw_up <= res_up,
                                               "rescaled_only": len(res_up - raw_up)}
        size_out["gap_intervals_not_holding_their_point"] = outside
        size_out["subpool0"] = {"m23_bca_upper_raw_miss": 0 in raw_up, "m23_bca_upper_rescaled_miss": 0 in res_up,
                                "without_k0": {s: tally(recs, truth, fac, "m23", "bca", skip={0})
                                               for s, fac in (("rescaled", c), ("raw", 1.0))}}
        size_out["subpool0"]["flips_if_different"] = subpool0_flips(recs, truth, n)
        und = {name: sum(r["arms"]["refit"][name]["m23"]["undefined_draws"] for r in recs) for name in POOLS}
        size_out["undefined_draws"] = {"gap_m23": sum(g["undefined_draws"] for g in gap),
                                       "subpools_with_any": sum(g["undefined_draws"] > 0 for g in gap),
                                       "max_in_one": max(g["undefined_draws"] for g in gap)} | und
        out[f"size_{n}"] = size_out
    out["streams"] = {
        "D41_list_equals_D41_subpool0_counts_30": streams_collide((20261209, 30), (20261209, 30, 0)),
        "D41_list_equals_D41_subpool0_counts_70": streams_collide((20261209, 70), (20261209, 70, 0)),
        "D41_key_subpool0_equals_D39_key_k30": streams_collide((20261210, 30, 0), (20261210, 30)),
        "D41_counts_k_is_D39_floor_k30_draw_b_same_tuple": True,
        "D39_list_equals_D39_subpool0_counts": streams_collide((20261209,), (20261209, 0)),
        "D41_floor_b_distinct_from_counts": not streams_collide((20261209, 30, 0, 1), (20261209, 30, 1)),
        "D41_30_vs_70_distinct": not streams_collide((20261209, 30, 3), (20261209, 70, 3)),
        "numpy": np.__version__,
    }
    first = [r for r in d39["records"] if r["k"] < 100]
    out["d39_first_100_m23_bca_upper"] = {s: tally(first, truth, fac, "m23", "bca")["above"]
                                          for s, fac in (("rescaled", math.sqrt(0.5)), ("raw", 1.0))}
    (HERE / "records.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("size_")}, indent=1))
    for n in SIZES.values():
        s = out[f"size_{n}"]
        print(n, {k: s[k] for k in ("records", "ks", "pair_lists_equal_protocol_formula", "pairs_distinct_and_sized",
                                    "pairs_without_seed_suffix", "route_and_failing_counts_match",
                                    "recount_mismatches", "case", "control_same_as_m23",
                                    "gap_intervals_not_holding_their_point")})
        print("  m23 upper", json.dumps(s["m23_upper"]))
        print("  shift", json.dumps(s["m23_refit_shift"]))
        print("  miss sets", json.dumps(s["m23_bca_upper_miss_sets"]), "sub-pool 0", s["subpool0"]["m23_bca_upper_raw_miss"],
              s["subpool0"]["m23_bca_upper_rescaled_miss"],
              {k: (v["above"], v["n"], v["upper_call"]) for k, v in s["subpool0"]["without_k0"].items()})
        print("  sub-pool 0 flips", json.dumps(s["subpool0"]["flips_if_different"]))
        print("  undefined", s["undefined_draws"])


if __name__ == "__main__":
    main()
