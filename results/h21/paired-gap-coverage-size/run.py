"""D41: D39's paired-gap coverage test at sub-pools of 30 and 70 pairs (protocol.md, committed first). Post hoc,
descriptive; no method is chosen or tuned, no stored axis changes. Every refit, scoring, interval, coverage and
reading function is D39's run.py (and through it interval-calibration's and the size test's), imported; this file
varies only the sub-pool size, the counts of sub-pools and draws, and the seeds.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py gate
    for k in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py shard $k 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage-size/run.py merge 5

A shard stops before a job it cannot finish in its time budget (seconds). The run is not extended (protocol).
"""
from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D39_DIR = REPO / "results/h21/paired-gap-coverage"
SIZE_DIR = REPO / "results/h21/interval-calibration-size"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d39 = load("paired_gap_coverage", D39_DIR / "run.py")
size_test, ic = d39.size_test, d39.ic
ROWS, METHODS, ARMS, POOL_NAMES = d39.ROWS, d39.METHODS, d39.ARMS, d39.POOL_NAMES
FRACTIONS = size_test.FRACTIONS
SUBPOOLS, DRAWS = 100, 1000
DECIDING = 0.7
TOLERANCE = d39.TOLERANCE
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"
LABEL = "post hoc, descriptive; protocol results/h21/paired-gap-coverage-size/protocol.md; rescore, not a try"


def jobs() -> list[tuple[int, float]]:
    """(k, fraction) for k = 0..SUBPOOLS-1, 30 pairs before 70 within each k."""
    return [(k, f) for k in range(SUBPOOLS) for f in FRACTIONS]


def shard_jobs(index: int, count: int) -> list[tuple[int, float]]:
    return [job for j, job in enumerate(jobs()) if j % count == index]


# One sub-pool: D39's subpool with the draw count and seed prefixes as arguments ---------------------------------------

def pool_arms(data: dict, k: int, chosen: np.ndarray, refit_axes: Path, draws: int, seed: tuple,
              key_seed: tuple) -> dict:
    weights = size_test.counts_for(chosen, data, np.random.default_rng((*seed, k)), draws)
    fixed = ic.ratio_draws(data, weights, lambda b: np.random.default_rng((*seed, k, b)))
    floors = fixed.pop("floor")
    scores = ic.ci.row_scores(d39.Pool({"p": data["model"]}, {"p": weights}, len(data["pairs"])), data["units"],
                              refit_axes)
    with np.errstate(invalid="ignore", divide="ignore"):
        refitted = {row: scores[row] / floors for row in ROWS}
    keys = np.random.default_rng((*key_seed, k)).random((ic.ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    return {"floor": float(floors[0]),
            "fixed": (fixed, ic.jackknife(data, chosen, keys)),
            "refit": (refitted, ic.jackknife(data | {"axes": refit_axes}, chosen, keys))}


def subpool(data: dict[str, dict], k: int, chosen: np.ndarray, work: Path, draws: int, seed: tuple,
            key_seed: tuple) -> dict:
    keep = {data["h21b"]["pairs"][i] for i in chosen}
    per_pool = {}
    for name in POOL_NAMES:
        axes = d39.refit(data[name], keep, work)
        per_pool[name] = pool_arms(data[name], k, chosen, axes, draws, seed, key_seed)
        shutil.rmtree(axes.parent)
    present = {name: np.isin(data[name]["route_pair"], chosen) for name in POOL_NAMES}
    arms = {arm: {"gap": d39.gap_cells(per_pool["h21b"][arm], per_pool["three_seed"][arm])} |
            {name: {row: ic.intervals(per_pool[name][arm][0][row], per_pool[name][arm][1][row]) for row in ROWS}
             for name in POOL_NAMES} for arm in ARMS}
    return {"k": k, "pairs": sorted(keep),
            "routes": {name: int(present[name].sum()) for name in POOL_NAMES},
            "failing": {name: int((present[name] & data[name]["failing"]).sum()) for name in POOL_NAMES},
            "floor": {name: per_pool[name]["floor"] for name in POOL_NAMES}, "arms": arms}


def size_subpools(pairs: list[str], fraction: float) -> list[np.ndarray]:
    return size_test.subpool_pairs(pairs, fraction, SUBPOOLS, size_test.streams(fraction)["subpools"])


def size_records(fraction: float) -> dict[int, dict]:
    return {r["k"]: r for r in json.loads((SIZE_DIR / "results.json").read_text())["sizes"][str(fraction)]["records"]}


def size_test_misses(records: list[dict], fraction: float) -> list[str]:
    """Gate 4 at merge: each H21b fixed-axes record equals the size test's record for the same size and k."""
    earlier, misses = size_records(fraction), []
    for record in records:
        want = earlier[record["k"]]
        want = {key: want[key] for key in ("k", "pairs", "routes", "failing", "floor")} | {
            "rows": {row: want["rows"][row] for row in ROWS}}
        got = d39.earlier_view(record, "h21b")
        misses += [f"f {fraction} k={record['k']} {m}" for m in size_test.differences(got, want)]
    return misses


# Gates ----------------------------------------------------------------------------------------------------------------

def gate() -> None:
    data = d39.pools()
    recorded = json.loads((D39_DIR / "results.json").read_text())
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        g1 = {}
        for name in POOL_NAMES:
            axes = d39.refit(data[name], None, Path(tmp))
            g1 |= {f"{name} {stem}": d39.d38.axis_sets(axes / f"{stem}.json") ==
                   d39.d38.axis_sets(d39.POOLS[name]["axes"] / f"{stem}.json") for stem in ROWS.values()}
            shutil.rmtree(axes.parent)
        if not all(g1.values()):
            raise SystemExit(f"gate 1 failed: {g1}")
        print("gate 1 passed: full-pool refits equal the stored m23, m40 and B3-behaviour axes", flush=True)
        full = {name: ic.ratio_draws(data[name], np.ones((1, len(data[name]["model"].routes))), None)
                for name in POOL_NAMES}
        truth = {row: float(full["h21b"][row][0] - full["three_seed"][row][0]) for row in ROWS}
        checks = [(f"gap {row}", truth[row], recorded["truth"][row]) for row in ROWS]
        checks += [(f"{name} {row}", float(full[name][row][0]), recorded["gate"]["full_pool_ratios"][name][row])
                   for name in POOL_NAMES for row in ROWS]
        misses = [f"{what}: {a} vs {b}" for what, a, b in checks if not abs(a - b) <= TOLERANCE]
        if misses or round(truth["m23"], 2) != -0.67:
            raise SystemExit("gate 2 failed:\n" + "\n".join(misses))
        print(f"gate 2 passed: {len(checks)} values equal D39's ({', '.join(f'{r} {v:+.4f}' for r, v in truth.items())})",
              flush=True)
        start = time.monotonic()
        chosen = ic.subpool_pairs(data["h21b"]["pairs"])[0]
        record = subpool(data, 0, chosen, Path(tmp), ic.DRAWS, (ic.SEED,), (ic.KEY_SEED,))
        seconds = time.monotonic() - start
    misses = size_test.differences(record, recorded["records"][0])
    if misses:
        raise SystemExit("gate 3 failed:\n" + "\n".join(misses[:20]))
    fields = len(size_test.flat(record))
    print(f"gate 3 passed: D39's sub-pool 0 reproduced, {fields} values within {TOLERANCE} ({seconds:.0f} s)",
          flush=True)
    pair_misses = []
    for f in FRACTIONS:
        earlier = size_records(f)
        mine = size_subpools(data["h21b"]["pairs"], f)
        pair_misses += [f"f {f} k={k}" for k, chosen in enumerate(mine)
                        if [data["h21b"]["pairs"][i] for i in chosen] != earlier[k]["pairs"]]
    if pair_misses:
        raise SystemExit("gate 4 failed (pair lists):\n" + "\n".join(pair_misses[:20]))
    print(f"gate 4 passed (pair lists): all {SUBPOOLS} sub-pools per size equal the size test's", flush=True)
    SHARDS.mkdir(exist_ok=True)
    GATE.write_text(json.dumps({"gate1_axis_lists": len(g1), "gate2_values": len(checks), "truth": truth,
                                "full_pool_ratios": {n: {r: float(full[n][r][0]) for r in ROWS} for n in POOL_NAMES},
                                "gate3_fields": fields, "gate3_seconds": seconds,
                                "gate4_pair_lists": SUBPOOLS * len(FRACTIONS)}) + "\n")


# Shards ---------------------------------------------------------------------------------------------------------------

def shard(index: int, count: int, budget: float) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    data = d39.pools()
    pairs = data["h21b"]["pairs"]
    chosen_by = {f: size_subpools(pairs, f) for f in FRACTIONS}
    out = SHARDS / f"shard-{index}.json"
    done = {(r["fraction"], r["k"]): r for r in json.loads(out.read_text())} if out.exists() else {}
    deadline, longest = time.monotonic() + budget, {f: 0.0 for f in FRACTIONS}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for k, f in shard_jobs(index, count):
            if (f, k) in done:
                continue
            if time.monotonic() + longest[f] > deadline:
                print(f"shard {index}: stopped for time before f {f} k {k} with {len(done)} done", flush=True)
                return
            start = time.monotonic()
            s = size_test.streams(f)
            done[(f, k)] = {"fraction": f} | subpool(data, k, chosen_by[f][k], Path(tmp), DRAWS, s["seed"],
                                                     s["key_seed"])
            out.write_text(json.dumps([done[key] for key in sorted(done)]) + "\n")
            longest[f] = max(longest[f], time.monotonic() - start)
            print(f"shard {index}: f {f} sub-pool {k} done ({len(done)}, {time.monotonic() - start:.0f} s)",
                  flush=True)
    print(f"shard {index}: finished with {len(done)} done", flush=True)


# Readings -------------------------------------------------------------------------------------------------------------

def complete_count(done: set[tuple[float, int]]) -> int:
    """N': the largest count with every k < N' done at both sizes."""
    n = 0
    while n < SUBPOOLS and all((f, n) in done for f in FRACTIONS):
        n += 1
    return n


def summarise(records: list[dict], truth: dict, fraction: float) -> dict:
    """The size test's summary (D39's cells with this size's rescaling) of the gap, plus mean BCa z0 per row."""
    out = size_test.summarise(records, truth, fraction)
    for row in ROWS:
        out["shift"][row]["bca_z0_mean"] = float(np.mean([r["rows"][row]["bca_z0"] for r in records]))
    return out


def gap_records(records: list[dict], arm: str) -> list[dict]:
    return [{"rows": r["arms"][arm]["gap"]} for r in records]


def favoured_ends(spread_ratio: float, fraction: float) -> str:
    """Which ends the spread ratio favours: rescaled if nearer c = sqrt(1 - f) than 1, raw otherwise."""
    return "rescaled" if abs(spread_ratio - size_test.shrink(fraction)) < abs(spread_ratio - 1) else "raw"


def size_rule(readings: dict[str, dict], spread_ratio: float) -> dict:
    """The protocol's fixed rule on the 70-pair refit reading, with the 30-pair case as the add-on."""
    deciding, small = readings[str(DECIDING)], readings[str(FRACTIONS[0])]
    outcome = 1 if deciding["case"] == 1 else 2
    out = {"outcome": outcome, "deciding_pairs": size_test.size_of(DECIDING), "case_70": deciding["case"],
           "case_70_raw": deciding["case_raw"], "clear": deciding["clear"], "case_30": small["case"],
           "case_30_raw": small["case_raw"]}
    if outcome == 1:
        out["text"] = ("the finding does not depend on size: BCa's m23 upper end sits too low at 70 pairs, so D39's "
                       "reading of D34 stands at the size nearest 100 pairs")
        out["span"] = "from 30 to 70 pairs" if small["case"] == 1 else "at 50 and 70 pairs, not at 30"
    else:
        out["text"] = ("the finding depends on size: BCa's m23 upper-end miss-rate interval includes 0.025 at 70 pairs, "
                       "so D39's reading of D34 does not carry to 100 pairs and D34's gap stays method-dependent")
        out["span"] = "the call fades with size (case 1 at 30 pairs)" if small["case"] == 1 else \
            "not case 1 at 30 pairs either"
    if not deciding["clear"]:
        out["spread_ratio_m23_70"] = spread_ratio
        out["spread_ratio_favours"] = favoured_ends(spread_ratio, DECIDING)
    return out


def any_calibrated(summary: dict) -> list[str]:
    return [f"{m} {row}" for m in METHODS for row, c in summary["rescaled"][m]["rows"].items()
            if c["call"] == "calibrated"]


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = [r for i in range(count) if (SHARDS / f"shard-{i}.json").exists()
               for r in json.loads((SHARDS / f"shard-{i}.json").read_text())]
    n = complete_count({(r["fraction"], r["k"]) for r in records})
    if n == 0:
        raise SystemExit("no sub-pool is done at both sizes")
    truth, sizes, readings = gate_record["truth"], {}, {}
    for f in FRACTIONS:
        mine = sorted((r for r in records if r["fraction"] == f and r["k"] < n), key=lambda r: r["k"])
        misses = size_test_misses(mine, f)
        if misses:
            raise SystemExit("gate 4 (records) failed:\n" + "\n".join(misses[:20]))
        summaries = {arm: summarise(gap_records(mine, arm), truth, f) for arm in ARMS}
        readings[str(f)] = d39.reading(summaries["refit"])
        sizes[str(f)] = {"pairs": size_test.size_of(f), "shrink": size_test.shrink(f),
                         "streams": size_test.streams(f), "subpools": len(mine), "gate4_records": "passed",
                         "summary": summaries, "reading": readings[str(f)],
                         "fixed_axes_reading": d39.reading(summaries["fixed"]),
                         "calibrated_cells": {arm: any_calibrated(s) for arm, s in summaries.items()},
                         "records": mine}
    d39_out = json.loads((D39_DIR / "results.json").read_text())
    first = [r for r in d39_out["records"] if r["k"] < SUBPOOLS]
    first_summary = {arm: summarise(gap_records(first, arm), truth, 0.5) for arm in ARMS}
    sizes["0.5"] = {"pairs": 50, "shrink": size_test.shrink(0.5), "source": "results/h21/paired-gap-coverage/results.json",
                    "recorded": {"subpools": d39_out["subpools"], "draws": d39_out["draws"],
                                 "summary_refit": d39_out["summary"]["refit"], "reading": d39_out["reading"]},
                    "first_100": {"summary": first_summary, "reading": d39.reading(first_summary["refit"]),
                                  "calibrated_cells": {arm: any_calibrated(s) for arm, s in first_summary.items()}}}
    spread = sizes[str(DECIDING)]["summary"]["refit"]["shift"]["m23"]["spread_ratio"]
    out = {"label": LABEL, "protocol": "results/h21/paired-gap-coverage-size/protocol.md",
           "target": "H21b floor ratio minus three-seed H27 floor ratio", "rows": list(ROWS),
           "subpools_planned": SUBPOOLS, "subpools_read": n, "draws": DRAWS, "floor_draws": ic.ci.FLOOR_DRAWS,
           "bonferroni_level": ic.BONFERRONI_LEVEL, "gate": gate_record, "truth": truth,
           "size_rule": size_rule(readings, spread), "sizes": sizes}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"subpools_read": n, "size_rule": out["size_rule"],
                      "m23_upper_miss_rescaled": {f: s["reading"]["m23_upper_miss_rescaled"]
                                                  for f, s in sizes.items() if "reading" in s}}, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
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
