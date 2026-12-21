"""Code audit r35, part 3: H27's three-seed read (results/h27/read3.json, report "Three-seed read") recomputed with
audit_ref.py, and the pieces the H27 protocol and docs/prereg-views.md fix checked against it.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r35/h27_read.py

Writes h27_read.json beside this file. About a minute.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("audit_ref", HERE / "audit_ref.py")
ref = importlib.util.module_from_spec(_spec)
sys.modules["audit_ref"] = ref
_spec.loader.exec_module(ref)

RES3, AXES3 = REPO / "results/savio/f2d-h27/res3", REPO / "results/h27/axes3"
H21B, H21B_AXES = REPO / "results/h21/h21b", REPO / "results/h21/h21b/axes"
READ3 = REPO / "results/h27/read3.json"
LOG = REPO / "results/h27/f2d-dev-cpu-42759542.out"
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction",
        "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
IN_SAMPLE_ROWS = ("m23", "m40", "B3_infraction", "B3_behaviour")
DRAWS = 2000


def pair_bootstrap(pool: dict) -> np.ndarray:
    """2,000 draws of the sorted pair keys with replacement from default_rng(0), row 0 all ones; route weights."""
    keys = sorted(set(pool["pair"]))
    picks = np.random.default_rng(0).integers(0, len(keys), size=(DRAWS, len(keys)))
    counts = np.vstack([np.ones(len(keys)), np.array([np.bincount(p, minlength=len(keys)) for p in picks])])
    index = {k: i for i, k in enumerate(keys)}
    return counts[:, [index[p] for p in pool["pair"]]]


def read(res: Path, axes: Path, rows: dict) -> dict:
    pool = ref.load_pool(res)
    units = ref.primary_units(pool)
    matrix = ref.unit_matrix(pool, units)
    weights = pair_bootstrap(pool)
    scores = {row: ref.rank_averaged(ref.axes_matrix(axes / f"{stem}.json", pool["ids"]), matrix, weights)
              for row, stem in rows.items() if (axes / f"{stem}.json").exists()}
    floor = ref.point_floor(matrix[:, pool["failed"]])
    out = {"routes": len(pool["ids"]), "failing": int(pool["failed"].sum()), "units": units,
           "admitted": ref.admitted_units(pool["routes"], pool["failed"]), "floor": floor,
           "score": {r: float(s[0]) for r, s in scores.items()}, "ratio": {r: float(s[0] / floor) for r, s in scores.items()}}
    if "B3_behaviour" in scores:
        rival = scores["B3_behaviour"]
        out["minus_B3_behaviour"] = {r: {"delta": float(s[0] - rival[0]),
                                         "interval": ref.bca_ref.percentile(s[1:] - rival[1:])}
                                     for r, s in scores.items() if r != "B3_behaviour"}
    w = weights[1:]
    by_pair = {}
    for p, col in zip(pool["pair"], w.T):
        by_pair.setdefault(p, []).append(col)
    out["clusters"] = {"pairs": len(by_pair),
                       "routes_of_a_pair_share_weights": all(np.array_equal(c[0], x) for c in by_pair.values() for x in c),
                       "draw_totals_are_100_pairs": bool(np.all([sum(c[0][b] for c in by_pair.values()) == 100
                                                                 for b in range(0, DRAWS, 97)]))}
    return out


def main() -> None:
    stored = json.loads(READ3.read_text())
    three = read(RES3, AXES3, ROWS)
    h21b = read(H21B, H21B_AXES, {r: ROWS[r] for r in IN_SAMPLE_ROWS})
    pool = ref.load_pool(RES3)
    seeds = Counter(int(i) // 100000 for i in pool["ids"])
    failing_by_seed = Counter(int(i) // 100000 for i, f in zip(pool["ids"], pool["failed"]) if f)
    manifest = json.loads((RES3 / "manifest.json").read_text())
    seeds_per_pair = Counter(len({int(e["id"]) // 100000 for e in pool["routes"] if ref.strip_seed(e["pair"]) == p})
                             for p in set(pool["pair"]))
    logged = {}
    for line in LOG.read_text().splitlines():
        if line.startswith('{"method"') or line.startswith('{"S"') or line.startswith('{"failing"'):
            record = json.loads(line)
            if isinstance(record.get("axes"), list) and "method" in record:
                logged[record["method"]] = record["axes"]
    sizes = {stem: [len(a["rollouts"]) for a in json.loads((AXES3 / f"{stem}.json").read_text())["axes"]]
             for stem in ("m15-source", "route-L8", "m39-source", "route-L20", "m23", "m40", "query-mean",
                          "img-mean-allseq")}
    by_name = {"m15-source": "m15-source", "route-L8": "route-L8", "m39-source": "m39-source", "route-L20": "route-L20",
               "m23": "m23-w50L8+routeL8", "m40": "m40-w50L8pca64+routeL20", "query-mean": "query-mean",
               "img-mean-allseq": "img-mean-allseq"}
    out = {
        "pool": {"routes": three["routes"], "failing": three["failing"], "routes_by_seed": dict(sorted(seeds.items())),
                 "failing_by_seed": dict(sorted(failing_by_seed.items())),
                 "raw_pair_values_with_seed_suffix": sum(bool(re.search(r"-s\d+$", e["pair"])) for e in manifest),
                 "base_id_values_with_seed_suffix": sum(bool(re.search(r"-s\d+$", e["base_id"])) for e in manifest),
                 "pairs_by_seed_count": dict(sorted(seeds_per_pair.items()))},
        "units": {"mine_admitted": three["admitted"], "stored_admitted": stored["units_rule"]["admitted"],
                  "mine_primary": three["units"], "stored_primary": stored["primary_units"]},
        "floor": {"mine": three["floor"], "stored": stored["floor"]["best_size_mean"],
                  "draws": stored["floor"]["draws"], "seed": stored["floor"]["seed"]},
        "ratios": {r: {"mine": v, "stored": stored["ratios"][r], "diff": v - stored["ratios"][r]}
                   for r, v in three["ratio"].items()},
        "minus_B3_behaviour": {r: {"mine": v, "stored": {"delta": stored["scores"]["rows"][r]["minus_B3_behaviour"]["delta"],
                                                          "interval": stored["scores"]["rows"][r]["minus_B3_behaviour"]["interval"]}}
                               for r, v in three["minus_B3_behaviour"].items()},
        "clusters": three["clusters"],
        "axes_sizes_equal_job_log": {stem: sizes[stem] == logged.get(by_name[stem]) for stem in sizes},
        "decision_on_three_seeds": {"ratio_m23": three["ratio"]["m23"], "stored_result": stored["result"],
                                    "bars": "held >= 1.7, fell <= 1.2"},
        "h21b_in_sample": {"units": h21b["units"], "floor": h21b["floor"], "ratio": h21b["ratio"],
                           "clusters": h21b["clusters"]},
    }
    diffs = [abs(v["diff"]) for v in out["ratios"].values()]
    diffs += [abs(v["mine"]["delta"] - v["stored"]["delta"]) for v in out["minus_B3_behaviour"].values()]
    diffs += [abs(a - b) for v in out["minus_B3_behaviour"].values() for a, b in zip(v["mine"]["interval"], v["stored"]["interval"])]
    out["max_abs_diff"] = max(diffs) + abs(out["floor"]["mine"] - out["floor"]["stored"])
    (HERE / "h27_read.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
