"""img-mean-allseq at matched pool sizes (protocol.md, committed first). Post hoc, exploratory.

    python results/h21/pool-size-img/run.py --work DIR

Re-runs pool-size's 31 draws with its own code, gates them against ../pool-size/draws.json, then summarises.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POOL_SIZE = HERE.parent / "pool-size"
ROWS = ("img-mean-allseq", "m23", "query-mean", "B3_infraction")
GATED = ("m23", "query-mean")
QUESTION = "img-mean-allseq"
TOL = 1e-9
RISE_SIZE_DEPENDENT, RISE_FLAT = 0.5, 0.3


def load_pool_size():
    spec = importlib.util.spec_from_file_location("pool_size_run", POOL_SIZE / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def summarise(draws: list[dict], rows=ROWS) -> dict:
    """Per pair count: median and range of each ratio, plus median failing, units and floor."""
    out = {}
    for size in sorted({d["pairs"] for d in draws}):
        group = [d for d in draws if d["pairs"] == size]
        cell = {"draws": len(group), "failing": float(np.median([d["failing"] for d in group])),
                "units": float(np.median([len(d["units"]) for d in group])),
                "floor": float(np.median([d["floor"] for d in group]))}
        for row in rows:
            values = [d["ratios"][row] for d in group]
            cell[row] = {"median": float(np.median(values)), "min": min(values), "max": max(values)}
        out[size] = cell
    return out


def rise(summary: dict, row: str) -> float:
    """Full-pool (100-pair) ratio minus the median over the 34-pair draws."""
    return summary[100][row]["median"] - summary[34][row]["median"]


def reading(value: float) -> str:
    if value > RISE_SIZE_DEPENDENT:
        return "size_dependent"
    if value < RISE_FLAT:
        return "not_size_dependent"
    return "no_conclusion"


def gate(new: list[dict], recorded: list[dict]) -> dict:
    by_name = {d["draw"]: d for d in recorded}
    def diffs(rows):
        return {row: max(abs(d["ratios"][row] - by_name[d["draw"]]["ratios"][row]) for d in new) for row in rows}
    reproduction = diffs(GATED)
    consistency = diffs((QUESTION,))
    return {"draws_compared": len(new), "same_draw_names": sorted(d["draw"] for d in new) == sorted(by_name),
            "max_abs_diff": reproduction, "reproduced": all(v < TOL for v in reproduction.values()),
            "img_mean_allseq_max_abs_diff_vs_stored": consistency[QUESTION],
            "img_mean_allseq_matches_stored": consistency[QUESTION] < TOL}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--python", default="/opt/miniconda3/bin/python")
    args = parser.parse_args()
    pool_size = load_pool_size()
    pool = REPO / "results/savio/f2d-h21b/pooled"
    res = REPO / "results/h21/h21b"
    out_path = HERE / "draws.json"
    done = json.loads(out_path.read_text()) if out_path.exists() else []
    finished = {d["draw"] for d in done}
    for name, pairs in pool_size.draw_plan(res / "manifest.json"):
        if name in finished:
            continue
        done.append(pool_size.one_draw(name, pairs, pool, res, args.work, args.python))
        out_path.write_text(json.dumps(done, indent=1) + "\n")
        print(name, done[-1]["failing"], round(done[-1]["ratios"][QUESTION], 3), flush=True)
    checked = gate(done, json.loads((POOL_SIZE / "draws.json").read_text()))
    result = {"label": "post hoc, exploratory; protocol results/h21/pool-size-img/protocol.md", "gate": checked}
    if checked["reproduced"] and checked["same_draw_names"]:
        summary = summarise(done)
        result["by_pairs"] = summary
        result["rise_34_to_100"] = {row: rise(summary, row) for row in ROWS}
        result["reading"] = reading(result["rise_34_to_100"][QUESTION])
    (HERE / "summary.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["gate"]), result.get("reading", "GATE FAILED"))


if __name__ == "__main__":
    main()
