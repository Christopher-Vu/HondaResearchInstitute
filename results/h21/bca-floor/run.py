"""Bias-corrected intervals for the floor ratios (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/bca-floor/run.py --workers 3

The draws are floor-ratio-ci Part 1's, imported. Every recorded point and percentile summary is reproduced first; the
run stops before any corrected interval if one differs by more than 1e-6.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


per_seed = load("per_seed_floor", REPO / "results/h21/per-seed-floor/run.py")
ci, pool_inputs = per_seed.ci, per_seed.pool_inputs
from chance import floor_sizes, real_pool  # noqa: E402  (on the path through floor-ratio-ci/run.py)
from score_views import Pool, pair_key  # noqa: E402

ROWS = per_seed.ROWS
ci.ROWS = ROWS  # ci.row_scores reads its module-level ROWS; the five rows, as two-seed-floor/run.py sets them.
TOLERANCE = 1e-6
LEVEL = 0.95
UNSTABLE_TAIL = 0.005
JACKKNIFE_KEY_SEED = (2, 0)
H21B_POOLED, H27_POOLED = REPO / "results/savio/f2d-h21b/pooled", REPO / "results/savio/f2d-h27/pooled"
H21B_ROUTES = REPO / "results/h21/h21b/routes.jsonl"
H21B_MANIFEST, ROBUST_MANIFEST = REPO / "results/h21/h21b/manifest.json", REPO / "results/h21/robust-h21b/manifest.json"
H27_RES = REPO / "results/savio/f2d-h27/res"
ROBUST = REPO / "results/h21/robust-h21b"
PRIOR = REPO / "results/h21"


def subset_spec(seeds: list[int], manifest: Path, axes: Path | None) -> dict:
    fresh = seeds[0] >= 27
    return {"seeds": seeds, "inputs": H27_POOLED if fresh else H21B_POOLED,
            "routes": H27_RES / "routes.jsonl" if fresh else H21B_ROUTES,
            "manifest": H27_RES / "manifest.json" if fresh else manifest, "axes": axes}


POOLS = {
    "H21b": {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes"},
    "H27": {"res": REPO / "results/h27", "axes": REPO / "results/h27/axes"},
    **{f"no{s}": subset_spec([t for t in (24, 25, 26) if t != s], ROBUST_MANIFEST, ROBUST / f"no{s}/axes")
       for s in (24, 25, 26)},
    **{f"s{s}": subset_spec([s], H21B_MANIFEST, ROBUST / f"s{s}/axes") for s in (24, 25, 26)},
    **{f"s{s}": subset_spec([s], H27_RES / "manifest.json", None) for s in (27, 28)},
}


def prepare(name: str, work: Path) -> dict:
    """Routes, manifest and axes of a pool. Subset pools are cut as the prior runs cut them; s27 and s28 are refit
    with axes.sh, as per-seed-floor did, having no committed axes."""
    spec = POOLS[name]
    if "res" in spec:
        return spec
    d = work / name
    pool_inputs.subset(spec["inputs"], spec["routes"], spec["manifest"], set(spec["seeds"]), d)
    axes = spec["axes"]
    if axes is None:
        axes = d / "axes"
        per_seed.refit(d, axes)
    for archive in ("cache.npz", "cache-w50.npz", "frames.npz"):
        (d / archive).unlink()
    return {"res": d, "axes": axes}


def recorded() -> dict[str, dict]:
    """The prior analyses' summaries per pool: {"floor": summary, "ratios": {row: summary or {"point": x}}}."""
    ci_out = json.loads((PRIOR / "floor-ratio-ci/ratios.json").read_text())
    two = json.loads((PRIOR / "two-seed-floor/ratios.json").read_text())["pools"]
    one = json.loads((PRIOR / "per-seed-floor/ratios.json").read_text())["seeds"]
    n100 = next(d for d in json.loads((PRIOR / "pool-size/draws.json").read_text()) if d["draw"] == "n100-full")
    h27_j09 = json.loads((REPO / "results/h27/read.json").read_text())["ratios"]["j09"]
    out = {"H21b": ci_out["h21b"], "H27": ci_out["h27"], **two, **{f"s{s}": v for s, v in one.items()}}
    out["H21b"]["ratios"]["j09"] = {"point": n100["ratios"]["j09"]}
    out["H27"]["ratios"]["j09"] = {"point": h27_j09}
    return out


def bootstrap(name: str, work: Path) -> dict:
    paths = prepare(name, work)
    with np.errstate(invalid="ignore"):
        _, draws = ci.bootstrap(paths)
    print(f"{name} bootstrap done", flush=True)
    return {"paths": paths, **draws}


def reproduction_misses(name: str, got: dict, want: dict) -> list[str]:
    """Gates 1 and 2: points always, percentile summaries wherever the prior analysis recorded one."""
    misses = []
    cells = {"floor": (got["floors"], want["floor"])} | {row: (got["ratios"][row], want["ratios"][row]) for row in ROWS}
    for cell, (values, prior) in cells.items():
        mine = per_seed.summary(values)
        checks = [("point", mine["point"], prior["point"])]
        if "interval" in prior:
            checks += [("median", mine["median"], prior["median"]), ("2.5", mine["interval"][0], prior["interval"][0]),
                       ("97.5", mine["interval"][1], prior["interval"][1])]
        misses += [f"{name} {cell} {what}: {a} vs {b}" for what, a, b in checks if not abs(a - b) <= TOLERANCE]
    return misses


def common_keys_floor(failing_gaps: np.ndarray, weights: np.ndarray, keys: np.ndarray) -> float:
    """ci.weighted_floor with fixed uniform keys per failing route instead of fresh ones, so floors on pools that
    differ by a few routes share their random partitions (common random numbers)."""
    present = weights > 0
    order = np.argsort(keys[:, present], axis=1)
    sizes, _ = floor_sizes(int(present.sum()))
    return max(float(ci.random_axes_scores(order, s, failing_gaps[:, present], weights[present]).mean())
               for s in sizes)


def jackknife(boot: dict) -> dict[str, np.ndarray]:
    """Each row's ratio on the pool with one pair (all its seeds) removed, one value per pair."""
    model, units = boot["model"], boot["units"]
    route_pairs = [pair_key(r) for r in model.routes]
    pairs = sorted(set(route_pairs))
    weights = np.array([[float(p != removed) for p in route_pairs] for removed in pairs])
    scores = ci.row_scores(Pool({"p": model}, {"p": weights}, len(pairs)), units, boot["paths"]["axes"])
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing_weights = weights[:, [r["failed"] for r in model.routes]]
    keys = np.random.default_rng(JACKKNIFE_KEY_SEED).random((ci.FLOOR_DRAWS, failing_gaps.shape[1]))
    floors = np.array([common_keys_floor(failing_gaps, w, keys) for w in failing_weights])
    with np.errstate(invalid="ignore", divide="ignore"):
        return {row: scores[row] / floors for row in ROWS}


def bca(point: float, draws: np.ndarray, jack: np.ndarray, level: float = LEVEL) -> dict:
    """BCa interval (Efron and Tibshirani 1993, 14.3) from defined bootstrap draws and jackknife values, with scipy's
    conventions: mid-rank share of draws below the point, linear-interpolated percentiles."""
    share = (np.sum(draws < point) + np.sum(draws <= point)) / (2 * draws.size)
    deviation = jack.mean() - jack
    with np.errstate(invalid="ignore", divide="ignore"):
        acceleration = float(np.sum(deviation ** 3) / (6 * np.sum(deviation ** 2) ** 1.5))
    if not 0 < share < 1 or not np.isfinite(jack).all() or not np.isfinite(acceleration):
        return {"interval": None, "z0": None, "acceleration": None, "levels": None, "unstable": None}
    z0 = float(ndtri(share))
    levels = []
    for z in ndtri([(1 - level) / 2, (1 + level) / 2]):
        levels.append(float(ndtr(z0 + (z0 + z) / (1 - acceleration * (z0 + z)))))
    return {"interval": [float(v) for v in np.percentile(draws, [100 * q for q in levels])], "z0": z0,
            "acceleration": acceleration, "levels": levels,
            "unstable": [levels[0] < UNSTABLE_TAIL, levels[1] > 1 - UNSTABLE_TAIL]}


def basic(point: float, draws: np.ndarray, level: float = LEVEL) -> list[float]:
    low, high = np.percentile(draws, [50 * (1 - level), 50 * (1 + level)])
    return [float(2 * point - high), float(2 * point - low)]


def cell(values: np.ndarray, jack: np.ndarray) -> dict:
    point, draws = float(values[0]), values[1:][np.isfinite(values[1:])]
    return per_seed.summary(values) | {"basic": basic(point, draws), "bca": bca(point, draws, jack)}


def side(end: float | None, point: float, bar_name: str) -> str:
    if end is None:
        return "undefined"
    return f"below {bar_name}" if point < end else "inside"


def rechecks(cells: dict) -> dict:
    """The three conclusions fixed in protocol.md, read with BCa (primary) and basic (secondary) lower ends."""
    def lower(pool: str, row: str, method: str) -> float | None:
        c = cells[pool][row]
        return c["basic"][0] if method == "basic" else (c["bca"]["interval"] or [None])[0]

    out = {"a": {}, "b": {}, "c": {}}
    h27 = cells["H27"]["m23"]["point"]
    for method in ("bca", "basic"):
        end = lower("no24", "m23", method)
        out["a"][method] = {"h27_m23_point": h27, "no24_m23_lower": end,
                            "reading": side(end, h27, "no24's corrected range")}
        ends_c = lower("H21b", "m23", method)
        out["c"][method] = {"h21b_m23_lower": ends_c,
                            "reading": "undefined" if ends_c is None else
                            ("still excludes 1.0" if ends_c > 1.0 else "no longer excludes 1.0")}
        out["b"][method] = {}
        for row in ROWS:
            ends = [lower(f"s{s}", row, method) for s in per_seed.IN_SAMPLE]
            fresh = {s: cells[f"s{s}"][row]["point"] for s in per_seed.FRESH}
            out["b"][method][row] = ({"reading": "undefined", "lower_ends": ends} if None in ends
                                     else per_seed.classify(fresh, ends) | {"fresh_points": fresh})
    out["unstable_ends_used"] = {p: cells[p]["m23"]["bca"]["unstable"] for p in ("no24", "H21b")} | {
        f"s{s}": {row: cells[f"s{s}"][row]["bca"]["unstable"] for row in ROWS} for s in per_seed.IN_SAMPLE}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    prior = recorded()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        with ThreadPoolExecutor(args.workers) as executor:
            futures = {name: executor.submit(bootstrap, name, Path(tmp)) for name in POOLS}
            boots = {name: future.result() for name, future in futures.items()}
        misses = [m for name, boot in boots.items() for m in reproduction_misses(name, boot, prior[name])]
        if misses:
            raise SystemExit("gate failed:\n" + "\n".join(misses))
        print("gates 1 and 2 passed: every recorded point and percentile summary reproduced", flush=True)
        with ThreadPoolExecutor(args.workers) as executor:
            jacks = dict(zip(POOLS, executor.map(jackknife, boots.values())))
    cells = {name: {row: cell(boots[name]["ratios"][row], jacks[name][row]) for row in ROWS} for name in POOLS}
    pools = {name: {"routes": len(b["model"].ids), "failing": int(sum(r["failed"] for r in b["model"].routes)),
                    "pairs": len({pair_key(r) for r in b["model"].routes}), "primary_units": b["units"],
                    "floor": per_seed.summary(b["floors"]), "ratios": cells[name]} for name, b in boots.items()}
    out = {"label": "post hoc, descriptive; rescore of logged rows, not a try",
           "protocol": "results/h21/bca-floor/protocol.md", "draws": ci.DRAWS, "floor_draws": ci.FLOOR_DRAWS,
           "level": LEVEL, "gates": "passed", "pools": pools, "rechecks": rechecks(cells)}
    (HERE / "ratios.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["rechecks"], indent=1))


if __name__ == "__main__":
    main()
