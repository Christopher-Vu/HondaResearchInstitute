"""D39: coverage of the three interval methods on the paired H21b-minus-three-seed floor-ratio gap, on real 50-pair
sub-pools (protocol.md, committed first). Post hoc, descriptive; no method is chosen or tuned, no stored axis changes.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py shard $k 6 3000 & done; wait   # repeat until done
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-coverage/run.py merge 6

Each pool's sub-pool is scored with interval-calibration's code (pair counts, floors, jackknife, intervals), the gap
and its intervals are D34's `gap` and bca-floor's `cell`, and the rows are refit with the frozen scripts run
in-process on axes.sh's lines (floor-ratio-ci's REFIT list, D38's run_main). A shard stops before a sub-pool it
cannot finish in its time budget (seconds); rerun it to continue.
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


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


size_test = load("interval_calibration_size", REPO / "results/h21/interval-calibration-size/run.py")
ic = size_test.ic
d34 = load("h27_three_seed_bca", REPO / "results/h21/h27-three-seed-bca/run.py")
d38 = load("pca_solver_sensitivity", REPO / "results/h21/pca-solver-sensitivity/run.py")
pool_size = load("pool_size_run", REPO / "results/h21/pool-size/run.py")
b3_behaviour = load("b3_behaviour", d38.METHODS / "b3_behaviour.py")
from score_views import Pool, pair_key  # noqa: E402  (on the path through floor-ratio-ci/run.py)

ROWS = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour"}
METHODS = ic.METHODS
ARMS = ("refit", "fixed")
POOL_NAMES = ("h21b", "three_seed")
# interval-calibration's functions read these module names; this test scores three rows with a nine-cell family.
ic.ROWS = ROWS
ic.ci.ROWS = ROWS
ic.BONFERRONI_LEVEL = 1 - 0.05 / (len(METHODS) * len(ROWS))
SIDE_TARGET = ic.SIDE_TARGET
TOLERANCE = 1e-9
FIT_STEMS = ("m15-source", "route-L8", "m39-source", "route-L20", "b3_behaviour", "m23", "m40")
LINES = [line for line in d38.frc.REFIT if Path(line[line.index("--output") + 1]).stem in FIT_STEMS]
SCRIPTS = {"cache_methods.py": d38.cache_methods, "pool_axes.py": d38.pool_axes, "b3_behaviour.py": b3_behaviour}
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "inputs": REPO / "results/savio/f2d-h21b/pooled",
             "axes": REPO / "results/h21/h21b/axes"},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "inputs": REPO / "results/savio/f2d-h27/pooled3",
                   "axes": REPO / "results/h27/axes3"},
}
EARLIER = {"h21b": REPO / "results/h21/interval-calibration/results.json",
           "three_seed": REPO / "results/h21/h27-interval-calibration/results.json"}
D34_RESULTS = REPO / "results/h21/h27-three-seed-bca/results.json"
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"
LABEL = "post hoc, descriptive; protocol results/h21/paired-gap-coverage/protocol.md; rescore, not a try"


# Pools and refits -----------------------------------------------------------------------------------------------------

def pools() -> dict[str, dict]:
    """Both pools through interval-calibration's pool_data, with each cache route's pair key from the manifest."""
    out = {}
    for name, paths in POOLS.items():
        data = ic.pool_data(paths["res"], paths["axes"])
        manifest = json.loads((paths["res"] / "manifest.json").read_text())
        out[name] = data | {"inputs": paths["inputs"], "pair_of": {e["id"]: pair_key(e) for e in manifest}}
    if out["h21b"]["pairs"] != out["three_seed"]["pairs"] or len(out["h21b"]["pairs"]) != 100:
        raise SystemExit("the pools do not hold the same 100 pair keys")
    return out


def refit(data: dict, keep_pairs: set[str] | None, work: Path) -> Path:
    """axes.sh's lines for the three rows, run in-process on the pool's caches cut to `keep_pairs` (None: uncut).
    The cut caches are deleted before returning; the axes folder stays in `work`."""
    d = Path(tempfile.mkdtemp(dir=work))
    inputs = data["inputs"]
    if keep_pairs is not None:
        for name in ("cache.npz", "cache-w50.npz"):
            with np.load(data["inputs"] / name) as archive:
                keep = np.array([data["pair_of"][str(r)] in keep_pairs for r in archive["route_id"]])
            pool_size.cut_npz(data["inputs"] / name, d / name, keep)
        inputs = d
    axes = d / "axes"
    axes.mkdir()
    for line in LINES:
        d38.run_main(SCRIPTS[line[0]], [a.format(**{"in": inputs, "ax": axes}) for a in line[1:]])
    for name in ("cache.npz", "cache-w50.npz"):
        (d / name).unlink(missing_ok=True)
    return axes


# One sub-pool ---------------------------------------------------------------------------------------------------------

def pool_arms(data: dict, k: int, chosen: np.ndarray, refit_axes: Path) -> dict[str, tuple[dict, dict]]:
    """Draws and jackknife per arm for one pool: interval-calibration's streams, floors shared by both arms."""
    weights = ic.counts_for(chosen, data, np.random.default_rng((ic.SEED, k)))
    fixed = ic.ratio_draws(data, weights, lambda b: np.random.default_rng((ic.SEED, k, b)))
    floors = fixed.pop("floor")
    scores = ic.ci.row_scores(Pool({"p": data["model"]}, {"p": weights}, len(data["pairs"])), data["units"], refit_axes)
    with np.errstate(invalid="ignore", divide="ignore"):
        refitted = {row: scores[row] / floors for row in ROWS}
    keys = np.random.default_rng((ic.KEY_SEED, k)).random((ic.ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    return {"floor": float(floors[0]),
            "fixed": (fixed, ic.jackknife(data, chosen, keys)),
            "refit": (refitted, ic.jackknife(data | {"axes": refit_axes}, chosen, keys))}


def gap_cells(h21b: tuple[dict, dict], three: tuple[dict, dict]) -> dict:
    """D34's gap, draw b minus draw b and leave-pair-i-out minus leave-pair-i-out, in interval-calibration's cells."""
    draws, jack = d34.gap(h21b[0], three[0]), d34.gap(h21b[1], three[1])
    return {row: ic.intervals(draws[row], jack[row]) for row in ROWS}


def subpool(data: dict[str, dict], k: int, chosen: np.ndarray, work: Path) -> dict:
    keep = {data["h21b"]["pairs"][i] for i in chosen}
    per_pool = {}
    for name in POOL_NAMES:
        d = data[name]
        axes = refit(d, keep, work)
        per_pool[name] = pool_arms(d, k, chosen, axes)
        shutil.rmtree(axes.parent)
    present = {name: np.isin(data[name]["route_pair"], chosen) for name in POOL_NAMES}
    arms = {arm: {"gap": gap_cells(per_pool["h21b"][arm], per_pool["three_seed"][arm])} |
            {name: {row: ic.intervals(per_pool[name][arm][0][row], per_pool[name][arm][1][row]) for row in ROWS}
             for name in POOL_NAMES} for arm in ARMS}
    return {"k": k, "pairs": sorted(keep),
            "routes": {name: int(present[name].sum()) for name in POOL_NAMES},
            "failing": {name: int((present[name] & data[name]["failing"]).sum()) for name in POOL_NAMES},
            "floor": {name: per_pool[name]["floor"] for name in POOL_NAMES}, "arms": arms}


def earlier_view(record: dict, name: str) -> dict:
    """One pool's fixed-axes record in the earlier coverage tests' layout."""
    return {"k": record["k"], "pairs": record["pairs"], "routes": record["routes"][name],
            "failing": record["failing"][name], "floor": record["floor"][name], "rows": record["arms"]["fixed"][name]}


def same_path_misses(records: list[dict]) -> list[str]:
    """Gate 3: each pool's fixed-axes intervals equal the earlier test's record for the same sub-pool."""
    misses = []
    for name, path in EARLIER.items():
        earlier = {r["k"]: r for r in json.loads(path.read_text())["records"]}
        for record in records:
            want = earlier[record["k"]] | {"rows": {row: earlier[record["k"]]["rows"][row] for row in ROWS}}
            misses += [f"{name} k={record['k']} {m}" for m in size_test.differences(earlier_view(record, name), want)]
    return misses


# Gates ----------------------------------------------------------------------------------------------------------------

def gate() -> None:
    data = pools()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        g1 = {}
        for name in POOL_NAMES:
            axes = refit(data[name], None, Path(tmp))
            g1 |= {f"{name} {stem}": d38.axis_sets(axes / f"{stem}.json") ==
                   d38.axis_sets(POOLS[name]["axes"] / f"{stem}.json") for stem in ROWS.values()}
        if not all(g1.values()):
            raise SystemExit(f"gate 1 failed: {g1}")
        print("gate 1 passed: full-pool refits equal the stored m23, m40 and B3-behaviour axes", flush=True)
        recorded = json.loads(D34_RESULTS.read_text())
        full = {name: ic.ratio_draws(data[name], np.ones((1, len(data[name]["model"].routes))), None)
                for name in POOL_NAMES}
        truth = {row: float(full["h21b"][row][0] - full["three_seed"][row][0]) for row in ROWS}
        checks = [(f"gap {row}", truth[row], recorded["gap_h21b_minus_three_seed"][row]["point"]) for row in ROWS]
        checks += [(f"{name} {row}", float(full[name][row][0]), recorded["pools"][name]["ratios"][row]["point"])
                   for name in POOL_NAMES for row in ROWS]
        misses = [f"{what}: {a} vs {b}" for what, a, b in checks if not abs(a - b) <= TOLERANCE]
        if misses or round(truth["m23"], 2) != -0.67:
            raise SystemExit("gate 2 failed:\n" + "\n".join(misses))
        print(f"gate 2 passed: full-pool gaps equal D34's ({', '.join(f'{r} {v:+.4f}' for r, v in truth.items())})",
              flush=True)
        start = time.monotonic()
        chosen = ic.subpool_pairs(data["h21b"]["pairs"])[0]
        record = subpool(data, 0, chosen, Path(tmp))
        seconds = time.monotonic() - start
    misses = same_path_misses([record])
    if misses:
        raise SystemExit("gate 3 failed:\n" + "\n".join(misses[:20]))
    print(f"gate 3 passed: sub-pool 0's fixed-axes intervals equal both earlier tests' ({seconds:.0f} s)", flush=True)
    SHARDS.mkdir(exist_ok=True)
    GATE.write_text(json.dumps({"gate1_axis_lists": len(g1), "gate2_values": len(checks), "truth": truth,
                                "full_pool_ratios": {n: {r: float(full[n][r][0]) for r in ROWS} for n in POOL_NAMES},
                                "subpool0_seconds": seconds}) + "\n")


# Shards ---------------------------------------------------------------------------------------------------------------

def shard(index: int, count: int, budget: float) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    data = pools()
    out = SHARDS / f"shard-{index}.json"
    done = {r["k"]: r for r in json.loads(out.read_text())} if out.exists() else {}
    deadline, longest = time.monotonic() + budget, 0.0
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for k, chosen in enumerate(ic.subpool_pairs(data["h21b"]["pairs"])):
            if k % count != index or k in done:
                continue
            if time.monotonic() + longest > deadline:
                print(f"shard {index}: stopped for time with {len(done)} done", flush=True)
                return
            start = time.monotonic()
            done[k] = subpool(data, k, chosen, Path(tmp))
            out.write_text(json.dumps([done[j] for j in sorted(done)]) + "\n")
            longest = max(longest, time.monotonic() - start)
            print(f"shard {index}: sub-pool {k} done ({len(done)}, {time.monotonic() - start:.0f} s)", flush=True)
    print(f"shard {index}: finished with {len(done)} done", flush=True)


# Readings -------------------------------------------------------------------------------------------------------------

def end_call(miss: dict, too_far: str) -> str:
    """One end on the Bonferroni interval of its miss rate: too far in, too wide, or not shown off."""
    low, high = miss["ci_bonferroni"]
    if low > SIDE_TARGET:
        return too_far
    return "too wide" if high < SIDE_TARGET else "not shown off"


def end_calls(cells: dict) -> dict:
    """Per method and row: the lower end's and upper end's calls."""
    return {m: {row: {"lower": end_call(c["lower_miss"], "too high"), "upper": end_call(c["upper_miss"], "too low")}
                for row, c in cells[m]["rows"].items()} for m in METHODS}


def case(calls: dict, row: str = "m23") -> int:
    """The protocol's fixed reading of D34's gap, from each method's upper-end call on `row`."""
    upper = {m: calls[m][row]["upper"] for m in METHODS}
    if upper["bca"] == "too low":
        return 1
    if upper["percentile"] == upper["basic"] == "too wide":
        return 2
    return 3


CASES = {1: "BCa's upper end sits too low: the test supports the percentile and basic reading; the gap is not shown "
            "and 'three seeds above H21b' is not supported",
         2: "the percentile and basic upper ends sit too wide and BCa's is not undermined: the test supports BCa's "
            "reading, three seeds above H21b",
         3: "the test does not decide between the methods; D34's gap stays method-dependent"}


def reading(summary: dict) -> dict:
    calls = {scaling: end_calls(summary[scaling]) for scaling in ("rescaled", "raw")}
    cases = {scaling: case(c) for scaling, c in calls.items()}
    upper = {m: summary["rescaled"][m]["rows"]["m23"]["upper_miss"]["share"] for m in METHODS}
    control_same = all(calls["rescaled"][m]["B3_behaviour"]["upper"] == calls["rescaled"][m]["m23"]["upper"]
                       for m in METHODS)
    return {"calls": calls, "case": cases["rescaled"], "case_raw": cases["raw"], "text": CASES[cases["rescaled"]],
            "clear": cases["rescaled"] == cases["raw"],
            "m23_upper_miss_rescaled": upper,
            "m23_upper_miss_raw": {m: summary["raw"][m]["rows"]["m23"]["upper_miss"]["share"] for m in METHODS},
            "closest_to_0.025": sorted(METHODS, key=lambda m: abs(upper[m] - SIDE_TARGET)),
            "control": "a property of the interval methods on this pair of pools" if control_same
            else "specific to m23"}


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = sorted((r for i in range(count) for r in json.loads((SHARDS / f"shard-{i}.json").read_text())),
                     key=lambda r: r["k"])
    if [r["k"] for r in records] != list(range(ic.SUBPOOLS)):
        raise SystemExit(f"have {len(records)} of {ic.SUBPOOLS} sub-pools")
    misses = same_path_misses(records)
    if misses:
        raise SystemExit("gate 3 (all sub-pools) failed:\n" + "\n".join(misses[:20]))
    truth = gate_record["truth"]
    summaries = {arm: ic.summarise([{"rows": r["arms"][arm]["gap"]} for r in records], truth) for arm in ARMS}
    out = {"label": LABEL, "protocol": "results/h21/paired-gap-coverage/protocol.md",
           "target": "H21b floor ratio minus three-seed H27 floor ratio", "rows": list(ROWS),
           "subpools": ic.SUBPOOLS, "fraction": ic.FRACTION, "draws": ic.DRAWS, "floor_draws": ic.ci.FLOOR_DRAWS,
           "seed": ic.SEED, "shrink": ic.SHRINK, "bonferroni_level": ic.BONFERRONI_LEVEL, "gate": gate_record,
           "gate3_all_subpools": "passed", "truth": truth, "summary": summaries,
           "reading": reading(summaries["refit"]), "fixed_axes_reading": reading(summaries["fixed"]),
           "records": records}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    shutil.rmtree(SHARDS)
    print(json.dumps({"reading": {k: v for k, v in out["reading"].items() if k != "calls"},
                      "calls": out["reading"]["calls"]["rescaled"]}, indent=1))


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
