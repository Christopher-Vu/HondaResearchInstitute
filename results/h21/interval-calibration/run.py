"""Coverage of the floor-ratio bootstrap intervals on real H21b sub-pools (protocol.md, committed first). Post hoc,
descriptive. H21b only; H27 is not read.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py gate
    for k in 0 1 2 3 4 5; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py shard $k 6 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/interval-calibration/run.py merge 6

Shards are separate processes because the sandbox blocks Python's process pool; they share no state.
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
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import beta  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bca_floor = load("bca_floor", REPO / "results/h21/bca-floor/run.py")
ci = bca_floor.ci
from chance import method_free_floor, real_pool  # noqa: E402  (on the path through floor-ratio-ci/run.py)
from score_views import Pool, build_pool, load_model, pair_key  # noqa: E402

ROWS = bca_floor.ROWS
METHODS = ("percentile", "basic", "bca")
H21B = REPO / "results/h21/h21b"
SEED, KEY_SEED = 20261209, 20261210
SUBPOOLS, FRACTION, DRAWS = 300, 0.5, 2000
SHRINK = float(np.sqrt(1 - FRACTION))
TARGET, SIDE_TARGET = 0.95, 0.025
BONFERRONI_LEVEL = 1 - 0.05 / (len(METHODS) * len(ROWS))
TOLERANCE = 1e-6
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"


def pool_data(res: Path, axes: Path) -> dict:
    """A pool's routes, primary units, pairs and failing gaps, with the folder of its fixed axes."""
    model = load_model("p", res / "manifest.json", res / "routes.jsonl", None)
    units = ci.primary_units(model)
    pairs = sorted({pair_key(r) for r in model.routes})
    position = {p: i for i, p in enumerate(pairs)}
    return {"model": model, "units": units, "pairs": pairs, "axes": axes,
            "route_pair": np.array([position[pair_key(r)] for r in model.routes]),
            "failing": np.array([r["failed"] for r in model.routes]),
            "failing_gaps": real_pool(model, units)["failing_gaps"]}


def h21b() -> dict:
    return pool_data(H21B, H21B / "axes")


def subpool_pairs(pairs: list[str]) -> list[np.ndarray]:
    """The protocol's 300 sub-pools, as sorted pair indices."""
    rng = np.random.default_rng(SEED)
    position = {p: i for i, p in enumerate(pairs)}
    size = round(FRACTION * len(pairs))
    return [np.sort([position[p] for p in rng.choice(pairs, size, replace=False)]) for _ in range(SUBPOOLS)]


def ratio_draws(data: dict, route_weights: np.ndarray, floor_rng) -> dict[str, np.ndarray]:
    """Ratios per row over weight rows; row 0 is a 0/1 pool scored with the point floor, rows 1.. are draws."""
    pool = Pool({"p": data["model"]}, {"p": route_weights}, len(data["pairs"]))
    scores = ci.row_scores(pool, data["units"], data["axes"])
    gaps, weights = data["failing_gaps"], route_weights[:, data["failing"]]
    floors = np.array([method_free_floor(gaps[:, weights[0] > 0], ci.FLOOR_DRAWS, 0)["best_size_mean"]] +
                      [ci.weighted_floor(gaps, weights[b], floor_rng(b)) for b in range(1, len(weights))])
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"floor": floors} | {row: s / floors for row, s in scores.items()}


def jackknife(data: dict, chosen: np.ndarray, keys: np.ndarray) -> dict[str, np.ndarray]:
    """Each row's ratio on the sub-pool with one of its pairs removed (bca-floor's jackknife, within the sub-pool)."""
    present = np.isin(data["route_pair"], chosen)
    weights = np.array([present & (data["route_pair"] != p) for p in chosen], dtype=float)
    scores = ci.row_scores(Pool({"p": data["model"]}, {"p": weights}, len(chosen)), data["units"], data["axes"])
    floors = np.array([bca_floor.common_keys_floor(data["failing_gaps"], w[data["failing"]], keys) for w in weights])
    with np.errstate(invalid="ignore", divide="ignore"):
        return {row: scores[row] / floors for row in ROWS}


def intervals(values: np.ndarray, jack: np.ndarray) -> dict:
    c = bca_floor.cell(values, jack)
    draws = values[1:][np.isfinite(values[1:])]
    return {"point": c["point"], "median": c["median"], "sd": float(draws.std(ddof=1)),
            "undefined_draws": int(values.size - 1 - draws.size), "percentile": c["interval"], "basic": c["basic"],
            "bca": c["bca"]["interval"], "bca_z0": c["bca"]["z0"], "bca_acceleration": c["bca"]["acceleration"]}


def counts_for(chosen: np.ndarray, data: dict, rng: np.random.Generator) -> np.ndarray:
    """Route weights: row 0 the sub-pool (0/1), rows 1..DRAWS its pairs resampled with replacement."""
    pair_counts = np.zeros((DRAWS + 1, len(data["pairs"])))
    pair_counts[0, chosen] = 1
    picks = chosen[rng.integers(0, chosen.size, size=(DRAWS, chosen.size))]
    for b, row in enumerate(picks, 1):
        pair_counts[b] = np.bincount(row, minlength=len(data["pairs"]))
    return pair_counts[:, data["route_pair"]]


def subpool(data: dict, k: int, chosen: np.ndarray) -> dict:
    draws = ratio_draws(data, counts_for(chosen, data, np.random.default_rng((SEED, k))),
                        lambda b: np.random.default_rng((SEED, k, b)))
    keys = np.random.default_rng((KEY_SEED, k)).random((ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    jack = jackknife(data, chosen, keys)
    present = np.isin(data["route_pair"], chosen)
    return {"k": k, "pairs": [data["pairs"][i] for i in chosen], "routes": int(present.sum()),
            "failing": int((present & data["failing"]).sum()), "floor": float(draws["floor"][0]),
            "rows": {row: intervals(draws[row], jack[row]) for row in ROWS}}


def gate() -> None:
    """Gates 1 and 2: the truth and bca-floor's H21b intervals, reproduced through this file's code paths."""
    data, recorded = h21b(), json.loads((REPO / "results/h21/bca-floor/ratios.json").read_text())["pools"]["H21b"]
    weights = build_pool({"p": data["model"]}, ci.DRAWS, 0).weights["p"]
    draws = ratio_draws(data, weights, lambda b: np.random.default_rng((1, b)))
    keys = np.random.default_rng(bca_floor.JACKKNIFE_KEY_SEED).random((ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    jack = jackknife(data, np.arange(len(data["pairs"])), keys)
    checks = [("floor point", draws["floor"][0], recorded["floor"]["point"])]
    for row in ROWS:
        got, want = intervals(draws[row], jack[row]), recorded["ratios"][row]
        checks += [(f"{row} point", got["point"], want["point"])]
        checks += [(f"{row} {m} {i}", got[m][i], end) for m, ends in
                   (("percentile", want["interval"]), ("basic", want["basic"]), ("bca", want["bca"]["interval"]))
                   for i, end in enumerate(ends)]
    misses = [f"{name}: {a} vs {b}" for name, a, b in checks if not abs(a - b) <= TOLERANCE]
    if misses:
        raise SystemExit("gate failed:\n" + "\n".join(misses))
    SHARDS.mkdir(exist_ok=True)
    truth = {row: float(draws[row][0]) for row in ROWS}
    GATE.write_text(json.dumps({"passed": len(checks), "truth": truth, "floor": float(draws["floor"][0])}) + "\n")
    print(f"gates 1 and 2 passed: {len(checks)} values within {TOLERANCE}", flush=True)


def shard(index: int, count: int) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    data = h21b()
    out = SHARDS / f"shard-{index}.json"
    done = {r["k"]: r for r in json.loads(out.read_text())} if out.exists() else {}
    for k, chosen in enumerate(subpool_pairs(data["pairs"])):
        if k % count != index or k in done:
            continue
        done[k] = subpool(data, k, chosen)
        out.write_text(json.dumps([done[j] for j in sorted(done)]) + "\n")
        print(f"shard {index}: sub-pool {k} done ({len(done)})", flush=True)


def rescale(point: float, ends: list[float] | None, factor: float) -> list[float] | None:
    return None if ends is None else [point + factor * (e - point) for e in ends]


def side(truth: float, ends: list[float] | None) -> str:
    if ends is None:
        return "undefined"
    if truth < ends[0]:
        return "below"
    return "above" if truth > ends[1] else "inside"


def clopper_pearson(hits: int, n: int, level: float) -> list[float]:
    tail = (1 - level) / 2
    low = float(beta.ppf(tail, hits, n - hits + 1)) if hits else 0.0
    high = float(beta.ppf(1 - tail, hits + 1, n - hits)) if hits < n else 1.0
    return [low, high]


def share(hits: int, n: int) -> dict:
    return {"hits": hits, "share": hits / n, "ci95": clopper_pearson(hits, n, 0.95),
            "ci_bonferroni": clopper_pearson(hits, n, BONFERRONI_LEVEL)}


def coverage(sides: list[str]) -> dict:
    n = len(sides)
    tally = {s: sides.count(s) for s in ("inside", "below", "above", "undefined")}
    out = {"n": n, **tally, "coverage": share(tally["inside"], n), "lower_miss": share(tally["below"], n),
           "upper_miss": share(tally["above"], n)}
    low, high = out["coverage"]["ci_bonferroni"]
    out["call"] = "under-covers" if high < TARGET else ("over-covers" if low > TARGET else "calibrated")
    out["overcorrects"] = out["lower_miss"]["ci_bonferroni"][0] > SIDE_TARGET
    out["biased_low"] = out["upper_miss"]["ci_bonferroni"][0] > SIDE_TARGET
    return out


def method_call(per_row: dict[str, dict]) -> str:
    calibrated = [row for row, c in per_row.items() if c["call"] == "calibrated"]
    if len(calibrated) == len(per_row):
        return "calibrated"
    return f"calibrated in {', '.join(calibrated)}" if calibrated else "not calibrated in any row"


def summarise(records: list[dict], truth: dict[str, float]) -> dict:
    out = {}
    for scaling, factor in (("rescaled", SHRINK), ("raw", 1.0)):
        per = {m: {row: coverage([side(truth[row], rescale(r["rows"][row]["point"], r["rows"][row][m], factor))
                                  for r in records]) for row in ROWS} for m in METHODS}
        out[scaling] = {m: {"call": method_call(rows), "rows": rows} for m, rows in per.items()}
    shift = {}
    for row in ROWS:
        cells = [r["rows"][row] for r in records]
        real = np.array([c["point"] for c in cells]) - truth[row]
        shift[row] = {"real_mean": float(real.mean()), "real_sd": float(real.std(ddof=1)),
                      "bootstrap_shift_mean": float(np.mean([c["median"] - c["point"] for c in cells])),
                      "bootstrap_sd_mean": float(np.mean([c["sd"] for c in cells])),
                      "undefined_draws": int(sum(c["undefined_draws"] for c in cells)),
                      "bca_undefined": int(sum(c["bca"] is None for c in cells))}
    return out | {"shift": shift}


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = sorted((r for i in range(count) for r in json.loads((SHARDS / f"shard-{i}.json").read_text())),
                     key=lambda r: r["k"])
    if [r["k"] for r in records] != list(range(SUBPOOLS)):
        raise SystemExit(f"have {len(records)} of {SUBPOOLS} sub-pools")
    truth = gate_record["truth"]
    out = {"label": "post hoc, descriptive; rescore of logged rows, not a try",
           "protocol": "results/h21/interval-calibration/protocol.md", "pool": "H21b", "subpools": SUBPOOLS,
           "fraction": FRACTION, "draws": DRAWS, "floor_draws": ci.FLOOR_DRAWS, "seed": SEED, "shrink": SHRINK,
           "bonferroni_level": BONFERRONI_LEVEL, "gate": gate_record, "truth": truth,
           "summary": summarise(records, truth), "records": records}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    shutil.rmtree(SHARDS)
    print(json.dumps({s: {m: v["call"] for m, v in out["summary"][s].items()} for s in ("rescaled", "raw")}, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("gate", "shard", "merge"))
    parser.add_argument("numbers", type=int, nargs="*")
    args = parser.parse_args()
    if args.step == "gate":
        gate()
    elif args.step == "shard":
        shard(*args.numbers)
    else:
        merge(*args.numbers)


if __name__ == "__main__":
    main()
