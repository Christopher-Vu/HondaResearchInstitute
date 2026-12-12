"""H27 against matched-size two-seed H21b sub-pools (protocol.md, committed first). Post hoc, exploratory.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-pool-size/run.py --work DIR [--workers 6]

Every draw is pool-size/run.py's one_draw, imported unchanged (cut, refit with axes.sh, score with read.py).
Stops after the gates if any fails.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import Model, load_model, pair_key, unit_sets, units_rule  # noqa: E402

_spec = importlib.util.spec_from_file_location("pool_size_run", REPO / "results/h21/pool-size/run.py")
pool_size = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pool_size)

PY = "/opt/miniconda3/bin/python"
SIZES = (34, 50, 67)
FULL = 100
DRAWS_PER_SEED = 10
PLAN_SEEDS = (0, 1)
ROWS = ("m23", "m40", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
TWO_SEED = {"no24": (25, 26), "no25": (24, 26), "no26": (24, 25)}
POOLS = ("h27", *TWO_SEED, "h21b3")
CONTROL_ROWS = ("m40", "B3_infraction")
RISE_SIZE_DEPENDENT, RISE_FLAT = 0.5, 0.3
GATE_TOL, THREE_SEED_TOL = 1e-6, 1e-9
TWO_SEED_GATED = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction")

H21B_INPUTS = REPO / "results/savio/f2d-h21b/pooled"
H21B_RES = REPO / "results/h21/h21b"
CORRECTED_MANIFEST = REPO / "results/h21/robust-h21b/manifest.json"
H27_INPUTS = REPO / "results/savio/f2d-h27/pooled"
H27_RES = REPO / "results/savio/f2d-h27/res"
H27_READ = REPO / "results/h27/read.json"
TWO_SEED_RATIOS = REPO / "results/h21/two-seed-floor/ratios.json"
POOL_SIZE_DRAWS = REPO / "results/h21/pool-size/draws.json"


def draw_plan(pairs: list[str]) -> dict[str, list[str]]:
    """Pair sets by draw name: pool-size's recipe (rng.choice, sizes in order) under seed 0, then seed 1; full pool."""
    plan = {}
    for offset, seed in enumerate(PLAN_SEEDS):
        rng = np.random.default_rng(seed)
        for size in SIZES:
            for k in range(DRAWS_PER_SEED):
                chosen = rng.choice(pairs, size=size, replace=False).tolist()
                plan[f"n{size}-d{offset * DRAWS_PER_SEED + k}"] = sorted(chosen)
    plan[f"n{FULL}-full"] = list(pairs)
    return plan


def size_of(draw_name: str) -> int:
    return int(draw_name.split("-")[0][1:])


def draw_counts(model: Model, pairs: set[str]) -> dict:
    """Scored routes, failing routes and primary units of the draw, by read.py's rule."""
    routes = [r for r in model.routes if pair_key(r) in pairs]
    primary = unit_sets(units_rule(Model("draw", routes))["admitted"], [])["primary"]
    return {"routes": len(routes), "failing": int(sum(r["failed"] for r in routes)), "units": primary}


def run_draw(pool: str, name: str, pairs: list[str], inputs: Path, res: Path, work: Path) -> dict:
    """One draw keyed by its plan name; the work directory carries the pool prefix so pools never share one."""
    counts = draw_counts(load_model(pool, res / "manifest.json", res / "routes.jsonl", None), set(pairs))
    if not counts["units"]:
        return {"pool": pool, "draw": name, "pairs": len(pairs), **counts, "floor": None, "ratios": None}
    out = pool_size.one_draw(f"{pool}-{name}", set(pairs), inputs, res, work, PY)
    if (out["routes"], out["failing"], out["units"]) != (counts["routes"], counts["failing"], counts["units"]):
        raise SystemExit(f"{pool} {name}: read.py counts differ from the unit precheck")
    return {"pool": pool, **out, "draw": name}


def build_two_seed_inputs(work: Path) -> dict[str, Path]:
    """pool_inputs.py subset by seed, as two-seed-floor/run.py cut its pools."""
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "src", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    dirs = {}
    for name, seeds in TWO_SEED.items():
        d = work / "inputs" / name
        if not (d / "manifest.json").exists():
            subprocess.run([PY, "results/h21/robust-h21b/pool_inputs.py", "subset", str(H21B_INPUTS),
                            str(H21B_RES / "routes.jsonl"), str(CORRECTED_MANIFEST), "--seeds", *map(str, seeds),
                            "--out", str(d)], cwd=REPO, check=True, env=env)
        dirs[name] = d
    return dirs


def summarise(draws: list[dict]) -> dict[int, dict]:
    """One pool's draws by size: median, min and max of each row over draws with units; counts of the rest."""
    cells = {}
    for size in sorted({d["pairs"] for d in draws}):
        group = [d for d in draws if d["pairs"] == size]
        valid = [d for d in group if d["ratios"] is not None]
        untested = len(group) - len(valid) > len(group) / 2
        cell = {"draws": len(group), "left_out_no_units": len(group) - len(valid), "untested": untested,
                "failing": float(np.median([d["failing"] for d in group])),
                "units": float(np.median([len(d["units"]) for d in group])),
                "floor": float(np.median([d["floor"] for d in valid])) if valid else None, "rows": None}
        if not untested:
            cell["rows"] = {row: {"median": float(np.median([d["ratios"][row] for d in valid])),
                                  "min": min(d["ratios"][row] for d in valid),
                                  "max": max(d["ratios"][row] for d in valid)} for row in ROWS}
        cells[size] = cell
    return cells


def change(cells: dict[int, dict], row: str, start: int, end: int) -> float | None:
    if cells[start]["untested"] or cells[end]["untested"]:
        return None
    return cells[end]["rows"][row]["median"] - cells[start]["rows"][row]["median"]


def reading(rise: float | None) -> str:
    if rise is None:
        return "no_conclusion"
    if rise > RISE_SIZE_DEPENDENT:
        return "size_dependent"
    return "not_size_dependent" if rise < RISE_FLAT else "no_conclusion"


def refit_verdict(readings: dict[str, str]) -> str:
    """pool-size's test: m23 rises and the infraction log does not."""
    if readings["m23"] == "size_dependent" and readings["B3_infraction"] == "not_size_dependent":
        return "replicates"
    return "does_not_replicate" if readings["m23"] == "not_size_dependent" else "no_conclusion"


def answer_a(h27: str, two_seed: list[str]) -> str:
    if h27 == "replicates":
        return "replicates_on_fresh_seeds"
    if h27 == "does_not_replicate":
        replicating = sum(v == "replicates" for v in two_seed)
        return "fresh_seeds_differ_from_two_seed_dev" if replicating >= 2 else "not_seen_at_two_seeds_per_pair"
    return "no_conclusion"


def margin(cells: dict[str, dict[int, dict]], row: str, size: int) -> float | None:
    """H27's summary minus the smallest two-seed pool's summary at this size; None if any cell is untested."""
    if any(cells[p][size]["untested"] for p in ("h27", *TWO_SEED)):
        return None
    lowest = min(cells[p][size]["rows"][row]["median"] for p in TWO_SEED)
    return cells["h27"][size]["rows"][row]["median"] - lowest


def lower_flags(margins: dict[int, float | None]) -> dict[int, str]:
    return {s: "untested" if m is None else "lower" if m < 0 else "not_lower" for s, m in margins.items()}


def answer_b(flags: dict[int, str]) -> dict:
    lower = [s for s, f in flags.items() if f == "lower"]
    untested = [s for s, f in flags.items() if f == "untested"]
    if len(lower) == len(flags):
        verdict = "all_sizes"
    elif flags[FULL] == "lower" and lower == [FULL]:
        verdict = "only_at_100"
    else:
        verdict = "partial"
    return {"verdict": verdict, "lower_at": lower, "untested": untested}


def paired_counts(by_pool: dict[str, dict[str, dict]], row: str) -> dict[int, dict]:
    """Per size below 100: draws where H27 is below the mean of the three two-seed pools on the same pair set."""
    out = {}
    for size in SIZES:
        names = [n for n in by_pool["h27"] if size_of(n) == size]
        usable = [n for n in names if all(by_pool[p][n]["ratios"] is not None for p in ("h27", *TWO_SEED))]
        below = sum(by_pool["h27"][n]["ratios"][row] < np.mean([by_pool[p][n]["ratios"][row] for p in TWO_SEED])
                    for n in usable)
        out[size] = {"usable": len(usable), "dropped": len(names) - len(usable), "h27_below_two_seed_mean": int(below)}
    return out


def fragile(flag: str, count: dict) -> bool:
    if flag == "lower":
        return count["h27_below_two_seed_mean"] <= count["usable"] / 2
    return flag == "not_lower" and count["h27_below_two_seed_mean"] >= 0.75 * count["usable"]


def gaps(name: str, full: dict, reference: dict, rows, floor: float | None) -> list[str]:
    misses = [f"{name} {k}: {full[k]} vs {reference[k]}" for k in ("routes", "failing", "primary_units")
              if full["units" if k == "primary_units" else k] != reference[k]]
    if floor is not None and abs(full["floor"] - floor) > GATE_TOL:
        misses.append(f"{name} floor: {full['floor']} vs {floor}")
    return misses + [f"{name} {row}: {full['ratios'][row]} vs {reference['ratios'][row]}" for row in rows
                     if abs(full["ratios"][row] - reference["ratios"][row]) > GATE_TOL]


def gate(by_pool: dict[str, dict[str, dict]]) -> dict:
    full = f"n{FULL}-full"
    h27_read = json.loads(H27_READ.read_text())
    misses = gaps("h27", by_pool["h27"][full], h27_read, h27_read["ratios"], h27_read["floor"]["best_size_mean"])
    two_seed = json.loads(TWO_SEED_RATIOS.read_text())["pools"]
    for name in TWO_SEED:
        ref = two_seed[name]
        flat = {**ref, "ratios": {row: cell["point"] for row, cell in ref["ratios"].items()}}
        misses += gaps(name, by_pool[name][full], flat, TWO_SEED_GATED, ref["floor"]["point"])
    recorded = {d["draw"]: d for d in json.loads(POOL_SIZE_DRAWS.read_text())}
    largest = 0.0
    for name, old in recorded.items():
        new = by_pool["h21b3"][name]["ratios"]
        largest = max([largest] + [abs(new[row] - value) for row, value in old["ratios"].items()])
    if largest > THREE_SEED_TOL:
        misses.append(f"h21b3 differs from pool-size/draws.json by {largest}")
    return {"passed": not misses, "misses": misses, "three_seed_draws_compared": len(recorded),
            "three_seed_max_abs_diff": largest}


def analyse(by_pool: dict[str, dict[str, dict]]) -> dict:
    cells = {p: summarise(list(by_pool[p].values())) for p in POOLS}
    rises = {p: {row: change(cells[p], row, SIZES[0], FULL) for row in ROWS} for p in POOLS}
    readings = {p: {row: reading(v) for row, v in rises[p].items()} for p in POOLS}
    verdicts = {p: refit_verdict(readings[p]) for p in POOLS}
    margins = {row: {s: margin(cells, row, s) for s in (*SIZES, FULL)} for row in ("m23", *CONTROL_ROWS)}
    flags = {row: lower_flags(m) for row, m in margins.items()}
    paired = paired_counts(by_pool, "m23")
    return {"cells": cells,
            "a": {"rise_34_to_100": rises, "reading": readings, "refit_verdict": verdicts,
                  "trend_34_to_67": {p: {row: change(cells[p], row, SIZES[0], SIZES[-1]) for row in ROWS}
                                     for p in POOLS},
                  "answer": answer_a(verdicts["h27"], [verdicts[p] for p in TWO_SEED])},
            "b": {"lower": flags, "h27_minus_lowest_two_seed": margins, "answer": answer_b(flags["m23"]),
                  "paired_m23": paired, "fragile_sizes": [s for s in SIZES if fragile(flags["m23"][s], paired[s])]}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    pairs = sorted({pair_key(e) for e in json.loads(CORRECTED_MANIFEST.read_text())})
    plan = draw_plan(pairs)
    sources = {"h27": (H27_INPUTS, H27_RES), "h21b3": (H21B_INPUTS, H21B_RES)}
    sources |= {name: (d, d) for name, d in build_two_seed_inputs(args.work).items()}
    out_path = HERE / "draws.json"
    done = json.loads(out_path.read_text())["draws"] if out_path.exists() else []
    finished = {(d["pool"], d["draw"]) for d in done}
    todo = [(p, n) for p in POOLS for n in plan if (p, n) not in finished]
    with ThreadPoolExecutor(args.workers) as pool:
        futures = [pool.submit(run_draw, p, n, plan[n], *sources[p], args.work) for p, n in todo]
        for future in as_completed(futures):
            d = future.result()
            done.append(d)
            out_path.write_text(json.dumps({"plan": plan, "draws": done}, indent=1) + "\n")
            ratios = {k: round(v, 3) for k, v in d["ratios"].items()} if d["ratios"] else "no units"
            print(d["pool"], d["draw"], d["failing"], len(d["units"]), ratios, flush=True)
    order = {(p, n): i for i, (p, n) in enumerate((p, n) for p in POOLS for n in plan)}
    done.sort(key=lambda d: order[(d["pool"], d["draw"])])
    out_path.write_text(json.dumps({"plan": plan, "draws": done}, indent=1) + "\n")
    by_pool = {p: {d["draw"]: d for d in done if d["pool"] == p} for p in POOLS}
    result = {"label": "post hoc, exploratory; protocol results/h21/h27-pool-size/protocol.md", "gate": gate(by_pool)}
    if result["gate"]["passed"]:
        result |= analyse(by_pool)
    (HERE / "summary.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["gate"]))
    if result["gate"]["passed"]:
        print(json.dumps({"a": result["a"]["refit_verdict"], "a_answer": result["a"]["answer"],
                          "b": result["b"]["answer"], "fragile": result["b"]["fragile_sizes"]}))


if __name__ == "__main__":
    main()
