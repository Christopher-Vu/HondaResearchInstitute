"""H27 seed pairs (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-seed-pairs/run.py

Every two-seed subset of fresh seeds 27-29, and the three-seed pool, cut from the three-seed data; rows refit per pool
with floor-ratio-ci's REFIT lines; floor-ratio-ci Part 1's pair bootstrap on the pool's own units and on U4. Paired
differences are drawn on the pairs both pools hold (amendment 2).
"""
from __future__ import annotations

import importlib.util
import json
import re
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("floor_ratio_ci", REPO / "results/h21/floor-ratio-ci/run.py")
floor_ratio_ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(floor_ratio_ci)
from chance import method_free_floor, real_pool  # noqa: E402  (on sys.path through floor_ratio_ci)
from score_views import Model, build_pool, load_model, pair_key, units_rule  # noqa: E402

ROWS = list(floor_ratio_ci.ROWS)
DATA = REPO / "results/savio/f2d-h27"
POOLS = {"s27-28": (27, 28), "s27-29": (27, 29), "s28-29": (28, 29), "s27-28-29": (27, 28, 29)}
U4 = ["F2D_BadParking", "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad"]
DIFFERENCES = [("s27-29", "s27-28"), ("s28-29", "s27-28"), ("s27-28-29", "s27-29"), ("s27-28-29", "s28-29"),
               ("s27-29", "s28-29")]
READS = {"s27-28": "read.json", "s27-28-29": "read3.json"}
FIXED_UNITS = {"s27-28": "two_seed", "s27-28-29": "three_seed"}
COMMITTED_AXES = {"s27-28": REPO / "results/h27/axes", "s27-28-29": REPO / "results/h27/axes3"}
TOLERANCE = 0.002
MIDPOINT = 2.02
SEED_SUFFIX = re.compile(r"-s(\d+)$")


def seed_of(entry: dict) -> int:
    """The manifest seed, which must agree with the base_id suffix and the route id's first two digits."""
    seeds = {entry["seed"], int(SEED_SUFFIX.search(entry["base_id"]).group(1)), int(str(entry["id"])[:2])}
    if len(seeds) != 1:
        raise ValueError(f"{entry['id']}: seeds disagree {seeds}")
    return entry["seed"]


def seed_cut(manifest: list[dict], route_lines: list[str], cache_ids: list[str], seeds: tuple[int, ...]):
    """The pool's manifest entries, routes.jsonl lines and cache-row mask. Each scored route appears once, and the
    kept cache rows are exactly the kept scored routes."""
    wanted = {str(e["id"]) for e in manifest if seed_of(e) in seeds}
    lines = [line for line in route_lines if line.strip() and str(json.loads(line)["id"]) in wanted]
    routes = [str(json.loads(line)["id"]) for line in lines]
    keep = np.array([r in wanted for r in cache_ids])
    kept = [r for r, k in zip(cache_ids, keep) if k]
    if len(set(routes)) != len(routes) or len(set(kept)) != len(kept) or sorted(kept) != sorted(routes):
        raise ValueError(f"seeds {seeds}: cache rows and scored routes differ or repeat")
    return [e for e in manifest if str(e["id"]) in wanted], lines, keep


def build(seeds: tuple[int, ...], d: Path) -> Path:
    """Cut the three-seed data to `seeds` in d and refit the four rows there; returns the axes folder."""
    manifest = json.loads((DATA / "res3/manifest.json").read_text())
    with np.load(DATA / "pooled3/cache.npz") as cache:
        cache_ids = [str(r) for r in cache["route_id"]]
    entries, lines, keep = seed_cut(manifest, (DATA / "res3/routes.jsonl").read_text().splitlines(), cache_ids, seeds)
    d.mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps(entries, indent=1) + "\n")
    (d / "routes.jsonl").write_text("\n".join(lines) + "\n")
    return floor_ratio_ci.refit_axes(DATA / "pooled3", keep, d)


def bootstrap(model: Model, axes: Path, units: list[str]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """floor-ratio-ci Part 1 with the units given: floors and ratios per draw, draw 0 the full pool."""
    pool = build_pool({"p": model}, floor_ratio_ci.DRAWS, 0)
    scores = floor_ratio_ci.row_scores(pool, units, axes)
    failing_gaps = real_pool(model, units)["failing_gaps"]
    failing_weights = pool.weights["p"][:, [r["failed"] for r in model.routes]]
    floors = np.array([method_free_floor(failing_gaps, floor_ratio_ci.FLOOR_DRAWS, 0)["best_size_mean"]] +
                      [floor_ratio_ci.weighted_floor(failing_gaps, failing_weights[b], np.random.default_rng((1, b)))
                       for b in range(1, floor_ratio_ci.DRAWS + 1)])
    return floors, {row: s / floors for row, s in scores.items()}


def on_pairs(model: Model, pairs: set[str]) -> Model:
    """The pool cut to `pairs`: the routes of any other pair are dropped."""
    cut = Model(model.name, [r for r in model.routes if pair_key(r) in pairs])
    if {pair_key(r) for r in cut.routes} != pairs:
        raise ValueError(f"{model.name} does not hold every shared pair")
    return cut


def shared_ratios(model: Model, axes: Path, units: list[str], own: dict[str, np.ndarray],
                  shared: set[str]) -> dict[str, np.ndarray]:
    """A pool's ratio draws on the shared pairs, with its own units and axes: its own draws if it holds no other
    pair, else the cut pool bootstrapped again (same draw seed, so draws pair with any pool on the same pairs)."""
    cut = on_pairs(model, shared)
    return own if len(cut.routes) == len(model.routes) else bootstrap(cut, axes, units)[1]


def paired_difference(a: np.ndarray, b: np.ndarray) -> dict:
    diff = a - b
    return {"point": float(diff[0]), "median": float(np.median(diff[1:])),
            "interval": [float(np.percentile(diff[1:], q)) for q in (2.5, 97.5)],
            "points_on_shared_pairs": [float(a[0]), float(b[0])]}


def reading(points: dict[str, float], paired: dict[str, dict]) -> str:
    """The protocol's rules (order as amended: both first), for one row on one unit set."""
    def above(a: str, b: str) -> bool:
        return paired[f"{a} - {b}"]["interval"][0] > 0

    high = [points[p] >= MIDPOINT for p in ("s27-29", "s28-29")]
    if all(above(*d) for d in DIFFERENCES[:4]):
        return "both"
    if all(high) and above("s27-29", "s27-28") and above("s28-29", "s27-28"):
        return "seed 29"
    if not any(high) and above("s27-28-29", "s27-29") and above("s27-28-29", "s28-29"):
        return "pool size"
    if any(high) and not all(high):
        return "not seed 29 alone"
    return "no clear answer"


def gate_misses(name: str, cell: dict, u4: dict) -> list[str]:
    """Every way a rebuilt pool misses the locked read and the fixed-units cell it repeats."""
    read = json.loads((REPO / "results/h27" / READS[name]).read_text())
    misses = [f"{key}: {cell[key]} vs {read[key]}" for key in ("routes", "failing", "primary_units")
              if cell[key] != read[key]]
    if abs(cell["floor"]["point"] - read["floor"]["best_size_mean"]) > TOLERANCE:
        misses.append(f"floor: {cell['floor']['point']} vs {read['floor']['best_size_mean']}")
    misses += [f"{row}: {cell['ratios'][row]['point']} vs {read['ratios'][row]}" for row in ROWS
               if abs(cell["ratios"][row]["point"] - read["ratios"][row]) > TOLERANCE]
    fixed = json.loads((REPO / "results/h27/fixed-units/results.json").read_text())["cells"][FIXED_UNITS[name]]["U4"]
    misses += [f"U4 {row}: {u4['ratios'][row]['point']} vs {fixed['ratios'][row]}" for row in ROWS
               if abs(u4["ratios"][row]["point"] - fixed["ratios"][row]) > TOLERANCE]
    return misses


def axes_equal(axes: Path, committed: Path) -> dict[str, bool]:
    def groups(path: Path) -> list[list[str]]:
        return [sorted(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]
    return {row: groups(axes / f"{stem}.json") == groups(committed / f"{stem}.json")
            for row, stem in floor_ratio_ci.ROWS.items()}


def summarise(model: Model, units: list[str], floors: np.ndarray, ratios: dict[str, np.ndarray]) -> dict:
    return {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
            "primary_units": units, "floor": floor_ratio_ci.summary(floors),
            "ratios": {row: floor_ratio_ci.summary(r) for row, r in ratios.items()}}


def main() -> None:
    cells: dict[str, dict] = {"primary": {}, "U4": {}}
    draws: dict[str, dict] = {"primary": {}, "U4": {}}
    paired: dict[str, dict] = {"primary": {}, "U4": {}}
    fitted, pairs, axes_check, rules = {}, {}, {}, {}
    with tempfile.TemporaryDirectory() as work:
        for name, seeds in POOLS.items():
            axes = build(seeds, Path(work) / name)
            model = load_model(name, Path(work) / name / "manifest.json", Path(work) / name / "routes.jsonl", None)
            fitted[name], pairs[name] = (model, axes), {pair_key(r) for r in model.routes}
            rules[name] = units_rule(model)
            if name in COMMITTED_AXES:
                axes_check[name] = axes_equal(axes, COMMITTED_AXES[name])
            for unit_set, units in (("primary", floor_ratio_ci.primary_units(model)), ("U4", U4)):
                floors, draws[unit_set][name] = bootstrap(model, axes, units)
                cells[unit_set][name] = summarise(model, units, floors, draws[unit_set][name])
            if name in READS and (misses := gate_misses(name, cells["primary"][name], cells["U4"][name])):
                raise SystemExit(f"gate failed, {name}: {misses}")
            print(name, len(model.ids), len(pairs[name]), "pairs", cells["primary"][name]["primary_units"],
                  {row: round(c["point"], 3) for row, c in cells["primary"][name]["ratios"].items()},
                  "U4", {row: round(c["point"], 3) for row, c in cells["U4"][name]["ratios"].items()}, flush=True)
        for unit_set in paired:
            for a, b in DIFFERENCES:
                shared = pairs[a] & pairs[b]
                ra, rb = (shared_ratios(*fitted[p], cells[unit_set][p]["primary_units"], draws[unit_set][p], shared)
                          for p in (a, b))
                paired[unit_set][f"{a} - {b}"] = {row: paired_difference(ra[row], rb[row]) for row in ROWS}
    readings = {unit_set: {row: reading({p: cells[unit_set][p]["ratios"][row]["point"] for p in POOLS},
                                        {d: paired[unit_set][d][row] for d in paired[unit_set]})
                           for row in ROWS} for unit_set in draws}
    clear = readings["primary"]["m23"] in ("seed 29", "pool size", "both") and \
        readings["U4"]["m23"] == readings["primary"]["m23"]
    out = {"label": "post hoc, descriptive; rescore and refit of frozen rows, not a try",
           "protocol": "results/h21/h27-seed-pairs/protocol.md", "draws": floor_ratio_ci.DRAWS,
           "floor_draws": floor_ratio_ci.FLOOR_DRAWS, "midpoint": MIDPOINT,
           "pairs": {name: len(p) for name, p in pairs.items()},
           "pairs_absent": {name: sorted(set().union(*pairs.values()) - p) for name, p in pairs.items()},
           "difference_pairs": {f"{a} - {b}": len(pairs[a] & pairs[b]) for a, b in DIFFERENCES},
           "gates_passed": True, "axes_equal_committed": axes_check, "units_rule": rules, "cells": cells,
           "paired_differences": paired, "readings": readings, "clear": clear}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("axes_equal_committed", "readings", "clear")}, indent=1))


if __name__ == "__main__":
    main()
