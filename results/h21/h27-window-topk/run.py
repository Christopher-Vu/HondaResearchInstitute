"""H27 sensitivity to the window W and the top-k (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-window-topk/run.py

Gates first (window rebuild, refits, round-robin at cap 10, the locked read); then H21b's in-sample m23 ratio per
cell; then each H27 pool's six cells with ratio intervals. results.json is written after each part, and a rerun
skips the parts already in it.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for folder in ("rescore-final", "chance-floor"):
    sys.path.insert(0, str(REPO / "results/h21" / folder))
import chance  # noqa: E402
import score_views  # noqa: E402


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


read_py = load("h27_read", REPO / "docs/research/experiments/h27-fresh-seeds/read.py")
floor_ci = load("floor_ratio_ci", REPO / "results/h21/floor-ratio-ci/run.py")
pool_inputs = load("pool_inputs", REPO / "results/h21/robust-h21b/pool_inputs.py")

WINDOWS = (20, 50)
BUDGETS = (5, 10, 15)
LOCKED = (50, 10)
DRAWS = 2000
TOLERANCE = 1e-12
IN_SAMPLE_SHARE = 0.8
NO_CONCLUSION = "no_conclusion"
D = "docs/research/experiments/f2d-dev-simlingo"
SAVIO = REPO / "results/savio"
POOLS = {
    "two": {"res": SAVIO / "f2d-h27/res", "axes": REPO / "results/h27/axes", "inputs": SAVIO / "f2d-h27/pooled",
            "read": REPO / "results/h27/read.json"},
    "three": {"res": SAVIO / "f2d-h27/res3", "axes": REPO / "results/h27/axes3", "inputs": SAVIO / "f2d-h27/pooled3",
              "read": REPO / "results/h27/read3.json"},
}
H21B = {"res": REPO / "results/h21/h21b", "axes": REPO / "results/h21/h21b/axes", "inputs": SAVIO / "f2d-h21b/pooled"}
ROBUST_H21B = REPO / "results/h21/robust-h21b/sensitivity"
# The lines of docs/research/experiments/h27-fresh-seeds/axes.sh that read the driving-queries window slot.
WINDOW_SOURCES = {
    "m15-source": ["cache_methods.py", "{cache}", "--method", "m03", "--layer", "8", "--name", "m15-source"],
    "m39-source": ["cache_methods.py", "{cache}", "--method", "m03", "--layer", "8", "--dims", "64", "--name",
                   "m39-source"],
    "query-mean": ["cache_methods.py", "{cache}", "--method", "m03", "--site", "driving_queries", "--layer", "10",
                   "--name", "query-mean"],
}
POOLED = {"m23": ("m23-w50L8+routeL8", "m15-source", "route-L8"),
          "m40": ("m40-w50L8pca64+routeL20", "m39-source", "route-L20")}


@contextmanager
def axis_budget(k: int):
    """Score, floor and bootstrap floor at budget k, as if AXIS_BUDGET were k; nothing on disk is edited."""
    saved = score_views.AXIS_BUDGET, chance.AXIS_BUDGET, floor_ci.AXIS_BUDGET, score_views.first_distinct.__defaults__
    score_views.AXIS_BUDGET = chance.AXIS_BUDGET = floor_ci.AXIS_BUDGET = k
    score_views.first_distinct.__defaults__ = (k,)
    try:
        yield
    finally:
        (score_views.AXIS_BUDGET, chance.AXIS_BUDGET, floor_ci.AXIS_BUDGET,
         score_views.first_distinct.__defaults__) = saved


def cell_key(w: int, k: int) -> str:
    return f"W{w}_k{k}"


def axes_of(path: Path) -> list:
    return json.loads(path.read_text())["axes"]


def members(path: Path) -> list[list[str]]:
    """Axis memberships without names: robust-h21b named its W 20 sources differently."""
    return [axis["rollouts"] for axis in axes_of(path)]


def refit(stem: str, cache: Path, output: Path) -> None:
    args = [a.format(cache=cache) for a in WINDOW_SOURCES[stem]] + ["--output", str(output)]
    subprocess.run([sys.executable, f"{D}/{args[0]}", *args[1:]], cwd=REPO, check=True, capture_output=True,
                   env={"PATH": "/usr/bin:/bin", "PYTHONPATH": "src"})


def window_axes(pool: dict, w: int, work: Path) -> Path:
    """The recorded axes, with the window rows refit on the last-w cache unless w is the locked 50."""
    if w == LOCKED[0]:
        return pool["axes"]
    d = work / f"w{w}"
    d.mkdir(parents=True)
    for path in pool["axes"].glob("*.json"):
        shutil.copy(path, d / path.name)
    cache = d / "cache.npz"
    pool_inputs.window_cache(pool["inputs"] / "frames.npz", pool["inputs"] / "cache.npz", w, cache, None)
    for stem in WINDOW_SOURCES:
        refit(stem, cache, d / f"{stem}.json")
    cache.unlink()
    return d


def budget_rows(axes: Path, k: int, out: Path, names=tuple(read_py.ROWS)) -> dict[str, Path]:
    """read.py's rows over `axes`, with m23 and m40 rebuilt by pool_axes.py's round-robin at cap k."""
    out.mkdir(parents=True, exist_ok=True)
    rows = {}
    for name in names:
        if name in POOLED:
            method, *sources = POOLED[name]
            rows[name] = out / f"{name}.json"
            pool_inputs.round_robin([str(axes / f"{s}.json") for s in sources], k, method, rows[name])
        elif (axes / f"{read_py.ROWS[name]}.json").exists():
            rows[name] = axes / f"{read_py.ROWS[name]}.json"
    return rows


def read_cell(res: Path, rows: dict[str, Path], k: int) -> dict:
    """read.py's computation at axis budget k, keeping every row's per-draw scores."""
    with axis_budget(k):
        model = score_views.load_model("h27", res / "manifest.json", res / "routes.jsonl", None)
        units = score_views.unit_sets(score_views.units_rule(model)["admitted"], [])["primary"]
        pool = score_views.build_pool({"h27": model}, DRAWS, 0)
        scored = {name: score_views.pooled_row(pool, {"h27": path}, {"h27": units}) for name, path in rows.items()}
        floor = chance.method_free_floor(chance.real_pool(model, units)["failing_gaps"], DRAWS, 0)
    table = {}
    for name, s in scored.items():
        cell = {"score": float(s["rank_averaged"][0]), "top_k": float(s["top10"][0]),
                "ratio": float(s["rank_averaged"][0]) / floor["best_size_mean"]}
        if "B3_behaviour" in scored and name != "B3_behaviour":
            cell["minus_B3_behaviour"] = score_views.contrast(s["rank_averaged"], scored["B3_behaviour"]["rank_averaged"])
        table[name] = cell
    return {"model": model, "units": units, "weights": pool.weights["h27"], "floor": floor, "rows": table,
            "draws": {name: s["rank_averaged"] for name, s in scored.items()}}


def locked_mismatches(cell: dict, recorded: dict) -> list[str]:
    """Where the W 50 / k 10 cell differs from read.py's recorded output by more than TOLERANCE."""
    bad = []
    if len(cell["model"].ids) != recorded["routes"]:
        bad.append("routes")
    if sum(r["failed"] for r in cell["model"].routes) != recorded["failing"]:
        bad.append("failing")
    if cell["units"] != recorded["primary_units"]:
        bad.append("primary_units")
    pairs = [("floor", cell["floor"]["best_size_mean"], recorded["floor"]["best_size_mean"])]
    for name, row in cell["rows"].items():
        was = recorded["scores"]["rows"][name]
        pairs += [(f"{name} score", row["score"], was["rank_averaged"]), (f"{name} top10", row["top_k"], was["top10"]),
                  (f"{name} ratio", row["ratio"], recorded["ratios"][name])]
        if "minus_B3_behaviour" in row:
            now, then = row["minus_B3_behaviour"], was["minus_B3_behaviour"]
            pairs += [(f"{name} delta", now["delta"], then["delta"])]
            pairs += [(f"{name} interval {i}", a, b) for i, (a, b) in enumerate(zip(now["interval"], then["interval"]))]
    if set(cell["rows"]) != set(recorded["scores"]["rows"]):
        bad.append("row set")
    return bad + [label for label, a, b in pairs if abs(a - b) > TOLERANCE]


def bootstrap_floors(cell: dict, k: int) -> np.ndarray:
    """floor-ratio-ci Part 1's floors at budget k: draw 0 is the point floor, draw b recomputes it on the pair weights."""
    model = cell["model"]
    failing_gaps = chance.real_pool(model, cell["units"])["failing_gaps"]
    failing_weights = cell["weights"][:, [r["failed"] for r in model.routes]]
    with axis_budget(k):
        return np.array([cell["floor"]["best_size_mean"]] +
                        [floor_ci.weighted_floor(failing_gaps, failing_weights[b], np.random.default_rng((1, b)))
                         for b in range(1, DRAWS + 1)])


def read_at(ratio: float, held: float) -> str:
    if ratio >= held:
        return "held"
    return "fell" if ratio <= read_py.FELL else NO_CONCLUSION


def m23_reading(cell: dict, in_sample: float) -> dict:
    ratio, held_b = cell["rows"]["m23"]["ratio"], IN_SAMPLE_SHARE * in_sample
    return {"ratio": ratio, "rule_a": read_py.decide(len(cell["model"].ids), len(cell["units"]), ratio),
            "rule_b": read_at(ratio, held_b), "held_bar_a": read_py.HELD, "held_bar_b": held_b,
            "fell_bar": read_py.FELL, "in_sample_ratio": in_sample, "minus_held_bar_a": ratio - read_py.HELD,
            "minus_held_bar_b": ratio - held_b, "minus_fell_bar": ratio - read_py.FELL}


def answer(readings: dict[str, dict]) -> dict:
    """protocol.md, "How it will be read": m23 on the two-seed pool, the five cells other than W 50 / k 10.
    A cell flips under a rule when it reads differently from the locked cell under that rule. On the two-seed pool the
    locked cell reads no_conclusion under both rules, as the protocol assumes; the three-seed locked cell reads held."""
    locked = readings[cell_key(*LOCKED)]
    others = {key: r for key, r in readings.items() if key != cell_key(*LOCKED)}
    flips = {key: (r["rule_a"] != locked["rule_a"], r["rule_b"] != locked["rule_b"]) for key, r in others.items()}
    both = sorted(key for key, (a, b) in flips.items() if a and b)
    one = sorted(key for key, (a, b) in flips.items() if a != b)
    text = ("depends on W or k" if both else "depends only through the bar" if one
            else "does not depend on W or k")
    return {"answer": text, "flips_under_both": both, "flips_under_one": one}


def gates(work: Path) -> dict:
    """The W 50 rebuild, the refits on cache-w50.npz and the cap-10 round-robin must equal the recorded files, the
    locked cell must reproduce read.json and read3.json, and H21b's m23 ratio at W 50 / k 10 must be 2.11."""
    out, failures = {}, []
    for name, pool in {**POOLS, "h21b": H21B}.items():
        d = work / f"gate-{name}"
        d.mkdir()
        inputs = pool["inputs"]
        pool_inputs.window_cache(inputs / "frames.npz", inputs / "cache.npz", 50, d / "cache-w50.npz",
                                 inputs / "cache-w50.npz")
        (d / "cache-w50.npz").unlink()
        checks = {"w50_rebuild_equals_cache_w50": True}
        for stem in WINDOW_SOURCES:
            if (pool["axes"] / f"{stem}.json").exists():
                refit(stem, inputs / "cache-w50.npz", d / f"{stem}.json")
                checks[f"refit_{stem}"] = axes_of(d / f"{stem}.json") == axes_of(pool["axes"] / f"{stem}.json")
        rows = budget_rows(pool["axes"], 10, d / "k10", names=tuple(POOLED))
        for row, path in rows.items():
            checks[f"cap10_{row}"] = axes_of(path) == axes_of(pool["axes"] / f"{row}.json")
        if name in POOLS:
            cell = read_cell(pool["res"], budget_rows(pool["axes"], 10, d / "locked"), 10)
            checks["locked_read_mismatches"] = locked_mismatches(cell, json.loads(pool["read"].read_text()))
            checks["locked_read_reproduced"] = not checks["locked_read_mismatches"]
        else:
            ratio = read_cell(pool["res"], rows, 10)["rows"]["m23"]["ratio"]
            checks["m23_ratio"] = ratio
            checks["m23_ratio_is_2.11"] = round(ratio, 2) == round(read_py.IN_SAMPLE_RATIO, 2)
        failures += [f"{name}: {label}" for label, ok in checks.items() if ok is False]
        out[name] = checks
    if failures:
        raise SystemExit(f"gate failed: {failures}; {out}")
    return out


def h21b_in_sample(work: Path) -> tuple[dict, dict]:
    """m23's ratio on the full H21b pool at every cell, and the robust-h21b cross-checks (reported, not gates)."""
    ratios, axes = {}, {}
    for w in WINDOWS:
        d = window_axes(H21B, w, work / "h21b")
        for k in BUDGETS:
            rows = budget_rows(d, k, work / "h21b" / cell_key(w, k), names=("m23",))
            axes[cell_key(w, k)] = rows["m23"]
            ratios[cell_key(w, k)] = read_cell(H21B["res"], rows, k)["rows"]["m23"]["ratio"]
        if w == 20:
            axes["m15-source-w20"] = d / "m15-source.json"
    checks = {label: members(axes[key]) == members(ROBUST_H21B / f"{label}.json")
              for label, key in (("m15-source-w20", "m15-source-w20"), ("m23-W20", "W20_k10"),
                                 ("m23-M5", "W50_k5"), ("m23-M15", "W50_k15"))}
    return ratios, checks


def fresh_pool(name: str, in_sample: dict, work: Path) -> dict:
    pool = POOLS[name]
    cells, floors, windows = {}, {}, {}
    for w, k in [LOCKED] + [(w, k) for w in WINDOWS for k in BUDGETS if (w, k) != LOCKED]:
        if w not in windows:
            windows[w] = window_axes(pool, w, work / name)
        key = cell_key(w, k)
        cell = read_cell(pool["res"], budget_rows(windows[w], k, work / name / key), k)
        if k not in floors:
            floors[k] = bootstrap_floors(cell, k)
        cells[key] = {"floor": {"best_size": cell["floor"]["best_size"],
                                "best_size_mean": cell["floor"]["best_size_mean"],
                                "bootstrap": floor_ci.summary(floors[k])},
                      "rows": {row: v | {"ratio_bootstrap": floor_ci.summary(cell["draws"][row] / floors[k])}
                               for row, v in cell["rows"].items()},
                      "m23": m23_reading(cell, in_sample[key])}
        m23 = cells[key]["m23"]
        print(f"{name} {key}: m23 ratio {m23['ratio']:.3f} A {m23['rule_a']} B {m23['rule_b']} "
              f"(held bar B {m23['held_bar_b']:.3f})", flush=True)
    return {"routes": len(cell["model"].ids), "failing": int(sum(r["failed"] for r in cell["model"].routes)),
            "primary_units": cell["units"], "cells": cells}


def main() -> None:
    path = HERE / "results.json"
    out = json.loads(path.read_text()) if path.exists() else {
        "label": "post hoc, descriptive", "protocol": "results/h21/h27-window-topk/protocol.md",
        "grid": {"W": list(WINDOWS), "k": list(BUDGETS), "locked": list(LOCKED),
                 "not_run": {"W100": "frames.npz stores at most 50 frames per route"}},
        "draws": DRAWS, "pools": {}}

    def save() -> None:
        path.write_text(json.dumps(out, indent=1) + "\n")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if "gates" not in out:
            out["gates"] = gates(work)
            save()
            print("gates passed", flush=True)
        if "h21b_m23_ratio" not in out:
            out["h21b_m23_ratio"], out["robust_h21b_cross_checks"] = h21b_in_sample(work)
            save()
            print("h21b", json.dumps(out["h21b_m23_ratio"]), flush=True)
        for name in POOLS:
            if name not in out["pools"]:
                out["pools"][name] = fresh_pool(name, out["h21b_m23_ratio"], work)
                save()
    out["answer"] = answer({key: c["m23"] for key, c in out["pools"]["two"]["cells"].items()})
    out["three_seed_descriptive"] = answer({key: c["m23"] for key, c in out["pools"]["three"]["cells"].items()})
    save()
    print(json.dumps({"answer": out["answer"], "three_seed_descriptive": out["three_seed_descriptive"]}, indent=1))


if __name__ == "__main__":
    main()
