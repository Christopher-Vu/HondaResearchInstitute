"""Top-10 best match, the prereg secondary metric, on H21b and H27 (protocol.md, committed first). Post hoc,
exploratory, descriptive: it changes no locked reading and selects no method.

Refit the two missing H21b rows first, with axes.sh unchanged and at most 3 threads, then keep its two new files:

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    bash docs/research/experiments/h27-fresh-seeds/axes.sh results/savio/f2d-h21b/pooled SCRATCH
    cp SCRATCH/query-mean.json SCRATCH/img-mean-allseq.json results/h21/top10-secondary/
    python results/h21/top10-secondary/run.py --refit SCRATCH
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
sys.path.insert(0, str(REPO / "results/h21/chance-floor"))
from score_views import build_pool, contrast, load_model, pooled_row, read_axes, unit_sets, units_rule  # noqa: E402
from chance import method_free_floor, real_pool  # noqa: E402

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/top10-secondary/protocol.md"
METRICS = ("rank_averaged", "top10")
DRAWS, SEED = 2000, 0
RIVAL = "B3_behaviour"
STEMS = {"m23": "m23", "m40": "m40", "j09": "j09", "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq",
         "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
REFIT_ROWS = ("query-mean", "img-mean-allseq")
SHARED_STEMS = ("b3_behaviour", "b3_infraction", "j09", "m15-source", "m23", "m39-source", "m40", "route-L20",
                "route-L8")
SPRINT_ROWS = {"m23": "m23-w50L8+routeL8", "B3_behaviour": "B3_behaviour", "B3_infraction": "B3_infraction"}
TOL = 1e-9


def close(a: float, b: float) -> bool:
    return abs(a - b) < TOL


def row_arrays(name: str, model, units: list[str], paths: dict[str, Path]) -> dict[str, dict[str, np.ndarray]]:
    """Per row and metric, the score on draw 0 (full pool) and draws 1..2000 resampling pairs (prereg A1)."""
    pool = build_pool({name: model}, DRAWS, SEED)
    scored = {row: pooled_row(pool, {name: path}, {name: units}) for row, path in paths.items()}
    return {row: {m: s[m] for m in METRICS} for row, s in scored.items()}


def floors(model, units: list[str]) -> dict[str, dict]:
    gaps = real_pool(model, units)["failing_gaps"]
    return {m: method_free_floor(gaps, DRAWS, SEED, metric=m) for m in METRICS}


def floor_summary(floor: dict) -> dict:
    best = floor["best_size"]
    return {"best_size": best, "best_size_mean": floor["best_size_mean"], "p97.5_at_best_size": floor["p97.5_by_size"][best],
            "failing_pool": floor["failing_pool"], "draws": floor["draws"], "seed": floor["seed"]}


def separated(interval: list[float]) -> int:
    """+1 when A ranks above B (interval above 0), -1 when below, 0 when not separated."""
    return 1 if interval[0] > 0 else -1 if interval[1] < 0 else 0


def pair_table(arrays: dict) -> list[dict]:
    out = []
    for a, b in itertools.combinations(arrays, 2):
        cell = {"a": a, "b": b}
        for m in METRICS:
            c = contrast(arrays[a][m], arrays[b][m])
            cell[m] = {**c, "separated": separated(c["interval"])}
        out.append(cell)
    return out


def row_table(arrays: dict, floor_means: dict[str, float]) -> dict:
    table = {}
    for row, by_metric in arrays.items():
        table[row] = {}
        for m in METRICS:
            score = float(by_metric[m][0])
            cell = {"score": score, "ratio": score / floor_means[m]}
            if row != RIVAL:
                cell["minus_" + RIVAL] = contrast(by_metric[m], arrays[RIVAL][m])
            table[row][m] = cell
    return table


def point_order(rows: dict, metric: str) -> list[str]:
    return sorted(rows, key=lambda r: -rows[r][metric]["score"])


def readings(rows: dict, pairs: list[dict]) -> dict:
    """The protocol's four descriptive readings, computed mechanically; none is a decision."""
    def sign(cell, m):
        return np.sign(cell[m]["delta"])
    above = {m: sorted(r for r, c in rows.items() if r != RIVAL and c[m]["minus_" + RIVAL]["interval"][0] > 0)
             for m in METRICS}
    return {
        "point_order": {m: point_order(rows, m) for m in METRICS},
        "point_swaps": [[p["a"], p["b"]] for p in pairs if sign(p, "rank_averaged") != sign(p, "top10")],
        "separated": {m: [[p["a"], p["b"], p[m]["separated"]] for p in pairs if p[m]["separated"]] for m in METRICS},
        "partial_order_changes": [{"a": p["a"], "b": p["b"], **{m: p[m]["separated"] for m in METRICS}}
                                  for p in pairs if p["rank_averaged"]["separated"] != p["top10"]["separated"]],
        "above_" + RIVAL: above,
        "above_rival_changes": sorted(set(above["rank_averaged"]) ^ set(above["top10"])),
        "above_floor": {m: sorted(r for r, c in rows.items() if c[m]["ratio"] > 1) for m in METRICS},
        "floor_crossings": sorted(r for r, c in rows.items()
                                  if (c["rank_averaged"]["ratio"] > 1) != (c["top10"]["ratio"] > 1)),
    }


def describe(name: str, model, units: list[str], arrays: dict, floor: dict) -> dict:
    floor_means = {m: floor[m]["best_size_mean"] for m in METRICS}
    rows = row_table(arrays, floor_means)
    pairs = pair_table(arrays)
    return {"pool": name, "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
            "units": units, "floor": {m: floor_summary(floor[m]) for m in METRICS}, "rows": rows, "pairs": pairs,
            "readings": readings(rows, pairs)}


def h27() -> dict:
    res = REPO / "results/h27"
    model = load_model("h27", res / "manifest.json", res / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    recorded = json.loads((res / "read.json").read_text())
    assert units == recorded["primary_units"], units
    arrays = row_arrays("h27", model, units, {row: res / "axes" / f"{stem}.json" for row, stem in STEMS.items()})
    floor = floors(model, units)
    for row, cell in recorded["scores"]["rows"].items():
        assert close(arrays[row]["rank_averaged"][0], cell["rank_averaged"]), ("h27", row)
    m23 = contrast(arrays["m23"]["rank_averaged"], arrays[RIVAL]["rank_averaged"])
    recorded_m23 = recorded["scores"]["rows"]["m23"]["minus_" + RIVAL]
    assert close(m23["delta"], recorded_m23["delta"]) and all(map(close, m23["interval"], recorded_m23["interval"]))
    assert close(floor["rank_averaged"]["best_size_mean"], recorded["floor"]["best_size_mean"])
    return describe("h27", model, units, arrays, floor)


def refit_gate(refit: Path, model, units: list[str], floor_mean: float) -> dict:
    """Protocol gate for the two refit H21b rows: shared rows identical, ratios equal pool-size's n100-full draw."""
    recorded_axes = REPO / "results/h21/h21b/axes"
    shared = {stem: read_axes(recorded_axes / f"{stem}.json") == read_axes(refit / f"{stem}.json")
              for stem in SHARED_STEMS}
    kept = {row: read_axes(HERE / f"{row}.json") == read_axes(refit / f"{row}.json") for row in REFIT_ROWS}
    draws = json.loads((REPO / "results/h21/pool-size/draws.json").read_text())
    (full,) = [d for d in draws if d["draw"] == "n100-full"]
    arrays = row_arrays("h21b", model, units, {row: HERE / f"{row}.json" for row in REFIT_ROWS})
    ratios = {row: float(arrays[row]["rank_averaged"][0]) / floor_mean for row in REFIT_ROWS}
    ratio_match = {row: close(ratios[row], full["ratios"][row]) for row in REFIT_ROWS}
    passed = all(shared.values()) and all(kept.values()) and all(ratio_match.values()) and units == full["units"]
    return {"passed": passed, "shared_rows_identical": shared, "kept_files_match_refit": kept,
            "rank_averaged_ratios": ratios, "n100_full_ratios": {r: full["ratios"][r] for r in REFIT_ROWS},
            "ratios_match": ratio_match}


def h21b(refit: Path) -> dict:
    res = REPO / "results/h21/h21b"
    model = load_model("h21b", res / "manifest.json", res / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    check = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())["unit_sets"]
    assert units == check["primary"]["units"]["h21b"], units
    floor = floors(model, units)
    chance_floor = json.loads((REPO / "results/h21/chance-floor/chance.json").read_text())
    assert close(floor["rank_averaged"]["best_size_mean"],
                 chance_floor["h21b"]["unit_sets"]["rescore_primary"]["null2"]["best_size_mean"])
    gate = refit_gate(refit, model, units, floor["rank_averaged"]["best_size_mean"])
    paths = {row: res / "axes" / f"{stem}.json" for row, stem in STEMS.items() if row not in REFIT_ROWS}
    if gate["passed"]:
        paths.update({row: HERE / f"{row}.json" for row in REFIT_ROWS})
    arrays = row_arrays("h21b", model, units, {row: paths[row] for row in STEMS if row in paths})
    for row, cell in check["primary"]["rows"].items():
        assert close(arrays[row]["rank_averaged"][0], cell["rank_averaged"]), ("h21b primary", row)
    named = check["named"]["units"]["h21b"]
    sprint = json.loads((res / "report-m23.json").read_text())["rows"]
    named_arrays = row_arrays("h21b", model, named, {row: paths[row] for row in SPRINT_ROWS})
    for row, sprint_name in SPRINT_ROWS.items():
        assert close(named_arrays[row]["top10"][0], sprint[sprint_name]["mean_best"]), ("h21b named top10", row)
    return {**describe("h21b", model, units, arrays, floor), "refit_gate": gate,
            "named_top10_reproduced": {row: float(named_arrays[row]["top10"][0]) for row in SPRINT_ROWS}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refit", type=Path, required=True, help="axes.sh output on results/savio/f2d-h21b/pooled")
    parser.add_argument("--output", type=Path, default=HERE / "top10.json")
    args = parser.parse_args()
    out = {"label": LABEL, "draws": DRAWS, "seed": SEED, "rival": RIVAL, "h21b": h21b(args.refit), "h27": h27()}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    for pool in ("h21b", "h27"):
        print(pool, json.dumps(out[pool]["readings"]))


if __name__ == "__main__":
    main()
