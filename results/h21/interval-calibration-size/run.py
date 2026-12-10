"""Coverage of the floor-ratio bootstrap intervals on real H21b sub-pools of 30 and 70 pairs (protocol.md, committed
first). Post hoc, descriptive. H21b only; H27 is not read. Every scoring, interval and coverage function is
interval-calibration's run.py, imported; this file only varies the sub-pool size, the draw count and the seeds.

    nice -n 10 python results/h21/interval-calibration-size/run.py gate
    for k in 0 1; do nice -n 10 python results/h21/interval-calibration-size/run.py shard $k 2 & done; wait
    nice -n 10 python results/h21/interval-calibration-size/run.py merge 2
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FIRST = REPO / "results/h21/interval-calibration"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ic = load("interval_calibration", FIRST / "run.py")
ROWS, METHODS = ic.ROWS, ic.METHODS
FRACTIONS = (0.3, 0.7)
SUBPOOLS, DRAWS = 100, 1000
TOLERANCE = 1e-9
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"


def shrink(fraction: float) -> float:
    """Finite-population factor: a sub-pool of a share f of the pairs varies by sqrt(1 - f) of an unlimited supply."""
    return float(np.sqrt(1 - fraction))


def size_of(fraction: float, pairs: int = 100) -> int:
    return round(fraction * pairs)


def subpool_pairs(pairs: list[str], fraction: float, count: int, seed) -> list[np.ndarray]:
    """interval-calibration's draw, with the size, count and seed as arguments."""
    rng = np.random.default_rng(seed)
    position = {p: i for i, p in enumerate(pairs)}
    size = size_of(fraction, len(pairs))
    return [np.sort([position[p] for p in rng.choice(pairs, size, replace=False)]) for _ in range(count)]


def counts_for(chosen: np.ndarray, data: dict, rng: np.random.Generator, draws: int) -> np.ndarray:
    """Route weights: row 0 the sub-pool (0/1), rows 1..draws its pairs resampled with replacement."""
    pair_counts = np.zeros((draws + 1, len(data["pairs"])))
    pair_counts[0, chosen] = 1
    picks = chosen[rng.integers(0, chosen.size, size=(draws, chosen.size))]
    for b, row in enumerate(picks, 1):
        pair_counts[b] = np.bincount(row, minlength=len(data["pairs"]))
    return pair_counts[:, data["route_pair"]]


def subpool(data: dict, k: int, chosen: np.ndarray, draws: int, seed: tuple, key_seed: tuple) -> dict:
    """interval-calibration's subpool, with the draw count and seed prefixes as arguments."""
    ratios = ic.ratio_draws(data, counts_for(chosen, data, np.random.default_rng((*seed, k)), draws),
                            lambda b: np.random.default_rng((*seed, k, b)))
    keys = np.random.default_rng((*key_seed, k)).random((ic.ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    jack = ic.jackknife(data, chosen, keys)
    present = np.isin(data["route_pair"], chosen)
    return {"k": k, "pairs": [data["pairs"][i] for i in chosen], "routes": int(present.sum()),
            "failing": int((present & data["failing"]).sum()), "floor": float(ratios["floor"][0]),
            "rows": {row: ic.intervals(ratios[row], jack[row]) for row in ROWS}}


def streams(fraction: float) -> dict:
    """Seeds per size: the sub-pool list, each sub-pool's bootstrap and floors, and its jackknife keys."""
    size = size_of(fraction)
    return {"subpools": (ic.SEED, size), "seed": (ic.SEED, size), "key_seed": (ic.KEY_SEED, size)}


def flat(value, prefix: str = "") -> dict[str, float | None]:
    if isinstance(value, dict):
        return {k: v for key, item in value.items() for k, v in flat(item, f"{prefix}{key}.").items()}
    if isinstance(value, list):
        return {k: v for i, item in enumerate(value) for k, v in flat(item, f"{prefix}{i}.").items()}
    return {prefix.rstrip("."): value}


def differences(got: dict, want: dict) -> list[str]:
    a, b = flat(got), flat(want)
    if a.keys() != b.keys():
        return [f"fields differ: {sorted(a.keys() ^ b.keys())}"]
    return [f"{key}: {a[key]} vs {b[key]}" for key in a if not (
        a[key] == b[key] or (isinstance(a[key], float) and abs(a[key] - b[key]) <= TOLERANCE))]


def gate() -> None:
    """Gate 1, the truth; gate 2, sub-pool 0 at f = 0.5 through this file's path equals interval-calibration's."""
    data, first = ic.h21b(), json.loads((FIRST / "results.json").read_text())
    full = ic.ratio_draws(data, np.ones((1, len(data["model"].routes))), None)
    truth = {row: float(full[row][0]) for row in ROWS}
    misses = [f"truth {row}: {truth[row]} vs {first['truth'][row]}" for row in ROWS
              if not abs(truth[row] - first["truth"][row]) <= TOLERANCE]
    start = time.perf_counter()
    chosen = subpool_pairs(data["pairs"], 0.5, 1, ic.SEED)[0]
    record = subpool(data, 0, chosen, ic.DRAWS, (ic.SEED,), (ic.KEY_SEED,))
    seconds = time.perf_counter() - start
    misses += differences(record, first["records"][0])
    if misses:
        raise SystemExit("gate failed:\n" + "\n".join(misses))
    SHARDS.mkdir(exist_ok=True)
    out = {"truth": truth, "floor": float(full["floor"][0]), "subpool0_fields": len(flat(record)),
           "subpool0_seconds": seconds}
    GATE.write_text(json.dumps(out) + "\n")
    print(f"gates 1 and 2 passed: truth and {out['subpool0_fields']} sub-pool-0 values within {TOLERANCE}; "
          f"sub-pool 0 took {seconds:.0f} s", flush=True)


def shard(index: int, count: int) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    data = ic.h21b()
    out = SHARDS / f"shard-{index}.json"
    done = {(r["fraction"], r["k"]): r for r in json.loads(out.read_text())} if out.exists() else {}
    jobs = [(f, k, chosen) for f in FRACTIONS
            for k, chosen in enumerate(subpool_pairs(data["pairs"], f, SUBPOOLS, streams(f)["subpools"]))]
    for j, (f, k, chosen) in enumerate(jobs):
        if j % count != index or (f, k) in done:
            continue
        s = streams(f)
        done[(f, k)] = {"fraction": f} | subpool(data, k, chosen, DRAWS, s["seed"], s["key_seed"])
        out.write_text(json.dumps([done[key] for key in sorted(done)]) + "\n")
        print(f"shard {index}: f {f} sub-pool {k} done ({len(done)})", flush=True)


def summarise(records: list[dict], truth: dict[str, float], fraction: float) -> dict:
    """interval-calibration's summary with this size's rescaling factor in place of sqrt(0.5)."""
    saved = ic.SHRINK
    ic.SHRINK = shrink(fraction)
    try:
        out = ic.summarise(records, truth)
    finally:
        ic.SHRINK = saved
    for row, s in out["shift"].items():
        s["spread_ratio"] = s["real_sd"] / s["bootstrap_sd_mean"]
        s["spread_ratio_over_shrink"] = s["spread_ratio"] / shrink(fraction)
    return out


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = [r for i in range(count) for r in json.loads((SHARDS / f"shard-{i}.json").read_text())]
    truth, sizes = gate_record["truth"], {}
    for f in FRACTIONS:
        mine = sorted((r for r in records if r["fraction"] == f), key=lambda r: r["k"])
        if [r["k"] for r in mine] != list(range(SUBPOOLS)):
            raise SystemExit(f"f {f}: have {len(mine)} of {SUBPOOLS} sub-pools")
        sizes[str(f)] = {"pairs": size_of(f), "shrink": shrink(f), "streams": streams(f),
                         "summary": summarise(mine, truth, f), "records": mine}
    first = json.loads((FIRST / "results.json").read_text())["records"]
    sizes["0.5"] = {"pairs": 50, "shrink": shrink(0.5), "source": "results/h21/interval-calibration/results.json",
                    "summary": summarise(first, truth, 0.5),
                    "summary_first_100": summarise([r for r in first if r["k"] < SUBPOOLS], truth, 0.5)}
    out = {"label": "post hoc, descriptive; rescore of logged rows, not a try",
           "protocol": "results/h21/interval-calibration-size/protocol.md", "pool": "H21b", "subpools": SUBPOOLS,
           "draws": DRAWS, "floor_draws": ic.ci.FLOOR_DRAWS, "bonferroni_level": ic.BONFERRONI_LEVEL,
           "gate": gate_record, "truth": truth, "sizes": sizes}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({f: {m: v["call"] for m, v in s["summary"]["rescaled"].items()} for f, s in sizes.items()},
                     indent=1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("gate", "shard", "merge"))
    parser.add_argument("numbers", type=int, nargs="*")
    args = parser.parse_args()
    {"gate": gate, "shard": shard, "merge": merge}[args.step](*args.numbers)


if __name__ == "__main__":
    main()
