"""Coverage of the floor-ratio bootstrap intervals on real sub-pools of the three-seed H27 pool (protocol.md,
committed first). Post hoc, descriptive. Every scoring, interval and coverage function is interval-calibration's
run.py, imported; only the pool changes. Nothing here chooses or tunes a method.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py shard $k 6 520 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-interval-calibration/run.py merge 6

A shard stops before a sub-pool it cannot finish in its time budget (seconds); rerun it to continue.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
H21B_TEST = REPO / "results/h21/interval-calibration"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


size_test = load("interval_calibration_size", REPO / "results/h21/interval-calibration-size/run.py")
ic = size_test.ic
ROWS, METHODS = ic.ROWS, ic.METHODS
H27_RES, H27_AXES = REPO / "results/savio/f2d-h27/res3", REPO / "results/h27/axes3"
READ3 = REPO / "results/h27/read3.json"
TRUTH_TOLERANCE, PATH_TOLERANCE = 1e-6, 1e-9
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"


def h27() -> dict:
    return ic.pool_data(H27_RES, H27_AXES)


def full_pool(data: dict) -> dict[str, float]:
    """The floor and each row's ratio on the whole pool (weight 1 on every route): the truth."""
    draws = ic.ratio_draws(data, np.ones((1, len(data["model"].routes))), None)
    return {name: float(values[0]) for name, values in draws.items()}


def truth_misses(got: dict[str, float], read3: dict) -> list[str]:
    want = {"floor": read3["floor"]["best_size_mean"]} | {row: read3["ratios"][row] for row in ROWS}
    return [f"{name}: {got[name]} vs {want[name]}" for name in want if not abs(got[name] - want[name]) <= TRUTH_TOLERANCE]


def gate() -> None:
    """Gate 1, the truth against read3.json; gate 2, the H21b test's sub-pool 0 through the changed loader."""
    full = full_pool(h27())
    misses = truth_misses(full, json.loads(READ3.read_text()))
    data = ic.h21b()
    record = ic.subpool(data, 0, ic.subpool_pairs(data["pairs"])[0])
    misses += size_test.differences(record, json.loads((H21B_TEST / "results.json").read_text())["records"][0])
    if misses:
        raise SystemExit("gate failed:\n" + "\n".join(misses))
    SHARDS.mkdir(exist_ok=True)
    out = {"truth": {row: full[row] for row in ROWS}, "floor": full["floor"],
           "subpool0_fields": len(size_test.flat(record))}
    GATE.write_text(json.dumps(out) + "\n")
    print(f"gate 1 passed: floor and {len(ROWS)} ratios equal read3.json within {TRUTH_TOLERANCE}; gate 2 passed: "
          f"{out['subpool0_fields']} H21b sub-pool-0 values within {PATH_TOLERANCE}", flush=True)


def shard(index: int, count: int, budget: float) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    data = h27()
    out = SHARDS / f"shard-{index}.json"
    done = {r["k"]: r for r in json.loads(out.read_text())} if out.exists() else {}
    deadline, longest = time.monotonic() + budget, 0.0
    for k, chosen in enumerate(ic.subpool_pairs(data["pairs"])):
        if k % count != index or k in done:
            continue
        if time.monotonic() + longest > deadline:
            print(f"shard {index}: stopped for time with {len(done)} done", flush=True)
            return
        start = time.monotonic()
        done[k] = ic.subpool(data, k, chosen)
        out.write_text(json.dumps([done[j] for j in sorted(done)]) + "\n")
        longest = max(longest, time.monotonic() - start)
        print(f"shard {index}: sub-pool {k} done ({len(done)}, {time.monotonic() - start:.0f} s)", flush=True)
    print(f"shard {index}: finished with {len(done)} done", flush=True)


def components(summary: dict) -> dict[str, bool]:
    """The protocol's three components of "H27 agrees with H21b", read on one set of ends."""
    return {"A_no_method_calibrated": all(m["call"] != "calibrated" for m in summary.values()),
            "B_corrections_overcorrect_m23": all(summary[m]["rows"]["m23"]["overcorrects"] for m in ("bca", "basic")),
            "C_percentile_never_overcorrects": not any(c["overcorrects"]
                                                       for c in summary["percentile"]["rows"].values())}


def agreement(summary: dict) -> dict:
    """The fixed reading: agrees if A, B and C hold on rescaled ends; clear if raw ends give the same B and C."""
    rescaled, raw = components(summary["rescaled"]), components(summary["raw"])
    failed = [name for name, holds in rescaled.items() if not holds]
    rests_on_rescaling = [name for name in ("B_corrections_overcorrect_m23", "C_percentile_never_overcorrects")
                          if rescaled[name] != raw[name]]
    return {"rescaled": rescaled, "raw": raw, "verdict": "agrees" if not failed else "disagrees in part",
            "failed": failed, "rests_on_rescaling": rests_on_rescaling, "clear": not rests_on_rescaling}


def concordance(mine: dict, theirs: dict) -> dict:
    """Descriptive: per set of ends, how many of the 15 cells give the same call and flags on both pools."""
    out = {}
    for scaling in ("rescaled", "raw"):
        cells = [(mine[scaling][m]["rows"][row], theirs[scaling][m]["rows"][row]) for m in METHODS for row in ROWS]
        out[scaling] = {key: sum(a[key] == b[key] for a, b in cells) for key in ("call", "overcorrects", "biased_low")}
        out[scaling]["cells"] = len(cells)
    return out


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = sorted((r for i in range(count) for r in json.loads((SHARDS / f"shard-{i}.json").read_text())),
                     key=lambda r: r["k"])
    if [r["k"] for r in records] != list(range(ic.SUBPOOLS)):
        raise SystemExit(f"have {len(records)} of {ic.SUBPOOLS} sub-pools")
    truth = gate_record["truth"]
    summary = ic.summarise(records, truth)
    h21b = json.loads((H21B_TEST / "results.json").read_text())
    out = {"label": "post hoc, descriptive; rescore of logged rows, not a try; no method is chosen or tuned",
           "protocol": "results/h21/h27-interval-calibration/protocol.md", "pool": "H27 seeds 27-29 (res3, axes3)",
           "subpools": ic.SUBPOOLS, "fraction": ic.FRACTION, "draws": ic.DRAWS, "floor_draws": ic.ci.FLOOR_DRAWS,
           "seed": ic.SEED, "shrink": ic.SHRINK, "bonferroni_level": ic.BONFERRONI_LEVEL, "gate": gate_record,
           "truth": truth, "summary": summary, "agreement": agreement(summary),
           "concordance_with_h21b": concordance(summary, h21b["summary"]),
           "h21b": {"source": "results/h21/interval-calibration/results.json", "truth": h21b["truth"],
                    "summary": h21b["summary"]},
           "records": records}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    shutil.rmtree(SHARDS)
    print(json.dumps({"calls": {m: v["call"] for m, v in summary["rescaled"].items()},
                      "agreement": out["agreement"], "concordance": out["concordance_with_h21b"]}, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("gate", "shard", "merge"))
    parser.add_argument("numbers", type=float, nargs="*")
    args = parser.parse_args()
    if args.step == "gate":
        gate()
    elif args.step == "shard":
        index, count, budget = args.numbers
        shard(int(index), int(count), budget)
    else:
        merge(int(*args.numbers))


if __name__ == "__main__":
    main()
