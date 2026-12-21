"""Code audit r35, part 2: D41's m23 gap BCa on the first K sub-pools per size, recomputed with audit_ref.py.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r35/recompute.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r35/recompute.py shard $i 5 20 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r35/recompute.py merge 5 20

Refit arm, m23 only. Shared with D41: the protocol's seeds, the pools' files, and the frozen method scripts
(cache_methods.py, pool_axes.py), run on caches cut here. Not shared: the sub-pool lists, the cache cut, pair counts,
scorer, floors, jackknife, gap, intervals (r34's bca_ref) and the miss count. Compared draw for draw with D41's
stored records, then counted on its own.
"""
from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import contextlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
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


ref = load("audit_ref", HERE / "audit_ref.py")
METHODS_DIR = REPO / "docs/research/experiments/f2d-dev-simlingo"
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "inputs": REPO / "results/savio/f2d-h21b/pooled",
             "axes": REPO / "results/h21/h21b/axes"},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "inputs": REPO / "results/savio/f2d-h27/pooled3",
                   "axes": REPO / "results/h27/axes3"},
}
# docs/research/experiments/h27-fresh-seeds/axes.sh lines 10, 11 and 17 (the same in robust-h21b/commands.sh)
M23_LINES = [
    ("cache_methods", ["{in}/cache-w50.npz", "--method", "m03", "--layer", "8", "--name", "m15-source",
                       "--output", "{ax}/m15-source.json"]),
    ("cache_methods", ["{in}/cache.npz", "--method", "m03", "--summary", "route", "--layer", "8", "--name",
                       "route-L8", "--output", "{ax}/route-L8.json"]),
    ("pool_axes", ["--name", "m23-w50L8+routeL8", "--source", "{ax}/m15-source.json", "--source",
                   "{ax}/route-L8.json", "--output", "{ax}/m23.json"]),
]
SEED, KEY_SEED = 20261209, 20261210
SIZES = (30, 70)
DRAWS = 1000
D41 = REPO / "results/h21/paired-gap-coverage-size/results.json"
OUT = HERE / "recompute"
TOLERANCE = 1e-9
_scripts: dict = {}


def script(name: str):
    if name not in _scripts:
        _scripts[name] = load(f"frozen_{name}", METHODS_DIR / f"{name}.py")
    return _scripts[name]


def pools() -> dict:
    out = {}
    for name, paths in POOLS.items():
        p = ref.load_pool(paths["res"])
        keys = sorted(set(p["pair"]))
        units = ref.primary_units(p)
        out[name] = p | {"keys": keys, "pair_idx": np.array([keys.index(k) for k in p["pair"]]),
                         "units": units, "unit_matrix": ref.unit_matrix(p, units), "paths": paths,
                         "pair_by_id": {e["id"]: ref.strip_seed(e["pair"])
                                        for e in json.loads((paths["res"] / "manifest.json").read_text())}}
    if out["h21b"]["keys"] != out["three_seed"]["keys"]:
        raise SystemExit("pools differ in pair keys")
    return out


def refit_m23(pool: dict, keep: set[str] | None, work: Path) -> Path:
    """The frozen m23 lines on the pool's caches, cut here to the routes of `keep` (None: uncut)."""
    d = Path(tempfile.mkdtemp(dir=work))
    inputs = pool["paths"]["inputs"]
    if keep is not None:
        for name in ("cache.npz", "cache-w50.npz"):
            with np.load(inputs / name) as archive:
                ids = archive["route_id"]
                mask = np.array([pool["pair_by_id"][str(r)] in keep for r in ids])
                np.savez(d / name, **{k: archive[k][mask] if archive[k].ndim and archive[k].shape[0] == ids.shape[0]
                                      else archive[k] for k in archive.files})
        inputs = d
    axes = d / "axes"
    axes.mkdir()
    for module, args in M23_LINES:
        saved, sys.argv = sys.argv, [module, *[a.format(**{"in": inputs, "ax": axes}) for a in args]]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                script(module).main()
        finally:
            sys.argv = saved
    return axes


def ratios(pool: dict, axes: Path, weights: np.ndarray, floor_seed) -> np.ndarray:
    """m23 score over floor per weight row: row 0 with the point floor, rows 1.. with each draw's floor."""
    a = ref.axes_matrix(axes / "m23.json", pool["ids"])
    scores = ref.rank_averaged(a, pool["unit_matrix"], weights)
    failing_units = pool["unit_matrix"][:, pool["failed"]]
    fw = weights[:, pool["failed"]]
    floors = [ref.point_floor(failing_units[:, fw[0] > 0])]
    floors += [ref.weighted_floor(failing_units, fw[b], np.random.default_rng((*floor_seed, b)))
               for b in range(1, len(fw))]
    with np.errstate(invalid="ignore", divide="ignore"):
        return scores / np.array(floors)


def jackknife(pool: dict, axes: Path, chosen: np.ndarray, keys: np.ndarray) -> np.ndarray:
    inside = np.isin(pool["pair_idx"], chosen)
    weights = np.array([inside & (pool["pair_idx"] != p) for p in chosen], dtype=float)
    scores = ref.rank_averaged(ref.axes_matrix(axes / "m23.json", pool["ids"]), pool["unit_matrix"], weights)
    failing_units = pool["unit_matrix"][:, pool["failed"]]
    floors = np.array([ref.keyed_floor(failing_units, w[pool["failed"]], keys) for w in weights])
    with np.errstate(invalid="ignore", divide="ignore"):
        return scores / floors


def subpool(data: dict, n: int, k: int, work: Path) -> dict:
    keys = data["h21b"]["keys"]
    chosen_keys = ref.subpool_lists(keys, n, k + 1, (SEED, n))[k]
    chosen = np.array([keys.index(p) for p in chosen_keys])
    counts = ref.pair_counts(chosen, len(keys), np.random.default_rng((SEED, n, k)), DRAWS)
    draws, jack = {}, {}
    for name, pool in data.items():
        axes = refit_m23(pool, set(chosen_keys), work)
        draws[name] = ratios(pool, axes, counts[:, pool["pair_idx"]], (SEED, n, k))
        jk = np.random.default_rng((KEY_SEED, n, k)).random((ref.FLOOR_DRAWS, int(pool["failed"].sum())))
        jack[name] = jackknife(pool, axes, chosen, jk)
        shutil.rmtree(axes.parent)
    gap, jgap = draws["h21b"] - draws["three_seed"], jack["h21b"] - jack["three_seed"]
    point, finite = float(gap[0]), gap[1:][np.isfinite(gap[1:])]
    cells = {"point": point, "median": float(np.median(finite)), "sd": float(finite.std(ddof=1)),
             "undefined_draws": int(DRAWS - finite.size),
             "percentile": ref.bca_ref.percentile(finite), "basic": ref.bca_ref.basic(point, finite)}
    for rule in ("midrank", "strict"):
        b = ref.bca_ref.bca(point, finite, jgap, z0_rule=rule, quantile_rule="linear")
        cells[f"bca_{rule}"] = {"interval": b["interval"], "z0": b["z0"], "acceleration": b["acceleration"]}
    cells["points"] = {name: float(d[0]) for name, d in draws.items()}
    return {"n": n, "k": k, "pairs": chosen_keys, "gap_m23": cells}


def gate() -> None:
    data = pools()
    d41 = json.loads(D41.read_text())
    read3 = json.loads((REPO / "results/h27/read3.json").read_text())
    stored_units = {"h21b": json.loads((REPO / "results/h21/floor-ratio-ci/ratios.json").read_text())["h21b"]["primary_units"],
                    "three_seed": read3["primary_units"]}
    out = {"units": {name: {"mine": p["units"], "stored": stored_units[name], "equal": p["units"] == stored_units[name]}
                     for name, p in data.items()}}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        full = {}
        for name, pool in data.items():
            axes = refit_m23(pool, None, Path(tmp))
            mine = [sorted(a["rollouts"]) for a in json.loads((axes / "m23.json").read_text())["axes"]]
            stored = [sorted(a["rollouts"]) for a in json.loads((pool["paths"]["axes"] / "m23.json").read_text())["axes"]]
            out.setdefault("full_pool_refit_equals_stored_m23", {})[name] = mine == stored
            full[name] = float(ratios(pool, axes, np.ones((1, len(pool["ids"]))), None)[0])
            shutil.rmtree(axes.parent)
    out["full_pool_ratio"] = {name: {"mine": v, "stored": d41["gate"]["full_pool_ratios"][name]["m23"],
                                     "diff": v - d41["gate"]["full_pool_ratios"][name]["m23"]} for name, v in full.items()}
    truth = full["h21b"] - full["three_seed"]
    out["truth_m23"] = {"mine": truth, "stored": d41["truth"]["m23"], "diff": truth - d41["truth"]["m23"]}
    ok = (all(u["equal"] for u in out["units"].values()) and all(out["full_pool_refit_equals_stored_m23"].values())
          and abs(out["truth_m23"]["diff"]) <= TOLERANCE)
    out["passed"] = ok
    OUT.mkdir(exist_ok=True)
    (OUT / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if not ok:
        raise SystemExit("gate failed")


def jobs(per_size: int) -> list[tuple[int, int]]:
    return [(k, n) for k in range(per_size) for n in SIZES]


def shard(index: int, count: int, per_size: int) -> None:
    if not (OUT / "gate.json").exists() or not json.loads((OUT / "gate.json").read_text())["passed"]:
        raise SystemExit("run the gate first")
    data = pools()
    path = OUT / f"shard-{index}.json"
    done = {(r["n"], r["k"]): r for r in json.loads(path.read_text())} if path.exists() else {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for j, (k, n) in enumerate(jobs(per_size)):
            if j % count != index or (n, k) in done:
                continue
            start = time.monotonic()
            done[(n, k)] = subpool(data, n, k, Path(tmp)) | {"seconds": time.monotonic() - start}
            path.write_text(json.dumps([done[key] for key in sorted(done)]) + "\n")
            print(f"shard {index}: n {n} k {k} done in {time.monotonic() - start:.0f} s", flush=True)


def compare(mine: dict, stored: dict) -> dict:
    """Largest absolute difference per field between this recount and D41's stored refit m23 gap cell."""
    pairs = [("point", mine["point"], stored["point"]), ("median", mine["median"], stored["median"]),
             ("sd", mine["sd"], stored["sd"]), ("z0", mine["bca_midrank"]["z0"], stored["bca_z0"]),
             ("acceleration", mine["bca_midrank"]["acceleration"], stored["bca_acceleration"])]
    pairs += [(f"{m} {i}", got[i], stored[m][i]) for m, got in
              (("percentile", mine["percentile"]), ("basic", mine["basic"]), ("bca", mine["bca_midrank"]["interval"]))
              for i in (0, 1)]
    diffs = {name: abs(a - b) for name, a, b in pairs}
    return {"max_abs_diff": max(diffs.values()), "worst": max(diffs, key=diffs.get),
            "undefined_equal": mine["undefined_draws"] == stored["undefined_draws"]}


def merge(count: int, per_size: int) -> None:
    gate_out = json.loads((OUT / "gate.json").read_text())
    d41 = json.loads(D41.read_text())
    truth = d41["truth"]["m23"]
    records = [r for i in range(count) for r in json.loads((OUT / f"shard-{i}.json").read_text())]
    out = {"label": "code audit r35, independent recount of D41's refit m23 gap", "draws": DRAWS,
           "per_size": per_size, "truth_m23": truth, "gate": gate_out, "sizes": {}}
    for n in SIZES:
        mine = sorted((r for r in records if r["n"] == n), key=lambda r: r["k"])
        if [r["k"] for r in mine] != list(range(per_size)):
            raise SystemExit(f"n {n}: have {len(mine)} of {per_size}")
        stored = {r["k"]: r for r in d41["sizes"][str(n / 100)]["records"]}
        c = math.sqrt(1 - n / 100)
        rows = []
        for r in mine:
            s = stored[r["k"]]["arms"]["refit"]["gap"]["m23"]
            cell = r["gap_m23"]
            rows.append({"k": r["k"], "pairs_equal": r["pairs"] == stored[r["k"]]["pairs"],
                         **compare(cell, s),
                         "mine": {scaling: {"bca": ref.side(truth, ref.rescale(cell["point"], cell["bca_midrank"]["interval"], f)),
                                            "bca_strict_z0": ref.side(truth, ref.rescale(cell["point"], cell["bca_strict"]["interval"], f)),
                                            "percentile": ref.side(truth, ref.rescale(cell["point"], cell["percentile"], f)),
                                            "basic": ref.side(truth, ref.rescale(cell["point"], cell["basic"], f))}
                                  for scaling, f in (("rescaled", c), ("raw", 1.0))},
                         "stored": {scaling: {m: ref.side(truth, ref.rescale(s["point"], s[m], f))
                                              for m in ("bca", "percentile", "basic")}
                                    for scaling, f in (("rescaled", c), ("raw", 1.0))},
                         "seconds": r["seconds"]})
        tallies = {}
        for who in ("mine", "stored"):
            for scaling in ("rescaled", "raw"):
                for m in rows[0][who][scaling]:
                    sides = [row[who][scaling][m] for row in rows]
                    tallies[f"{who} {scaling} {m}"] = {"above": sides.count("above"), "below": sides.count("below"),
                                                       "n": len(sides)}
        out["sizes"][str(n)] = {
            "c": c, "pairs_equal": all(r["pairs_equal"] for r in rows),
            "max_abs_diff": max(r["max_abs_diff"] for r in rows),
            "worst": max(rows, key=lambda r: r["max_abs_diff"])["worst"],
            "undefined_equal": all(r["undefined_equal"] for r in rows),
            "side_disagreements": sum(r["mine"][s][m] != r["stored"][s][m] for r in rows
                                      for s in ("rescaled", "raw") for m in ("bca", "percentile", "basic")),
            "m23_bca_upper": {s: {"mine": tallies[f"mine {s} bca"]["above"], "stored": tallies[f"stored {s} bca"]["above"],
                                  "mine_strict_z0": tallies[f"mine {s} bca_strict_z0"]["above"], "n": per_size,
                                  "mine_share": tallies[f"mine {s} bca"]["above"] / per_size}
                              for s in ("rescaled", "raw")},
            "tallies": tallies, "seconds": [r["seconds"] for r in rows], "rows": rows}
    (HERE / "recompute.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({n: {k: v for k, v in s.items() if k not in ("rows", "tallies", "seconds")}
                      for n, s in out["sizes"].items()}, indent=1))


def main() -> None:
    step, *numbers = sys.argv[1:]
    if step == "gate":
        gate()
    elif step == "shard":
        shard(*map(int, numbers))
    elif step == "merge":
        merge(*map(int, numbers))
    elif step == "one":
        n, k = map(int, numbers)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            start = time.monotonic()
            r = subpool(pools(), n, k, Path(tmp))
        s = {r2["k"]: r2 for r2 in json.loads(D41.read_text())["sizes"][str(n / 100)]["records"]}[k]
        print(json.dumps(r["gap_m23"], indent=1), compare(r["gap_m23"], s["arms"]["refit"]["gap"]["m23"]),
              f"{time.monotonic() - start:.0f} s")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
