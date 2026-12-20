"""D34: BCa and basic intervals for the floor ratios on the three-seed H27 pool (protocol.md, committed first).
Post hoc, descriptive: it changes no locked reading and selects no method.

    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src \
        /opt/miniconda3/bin/python results/h21/h27-three-seed-bca/run.py --workers 2

The draws are floor-ratio-ci's, the intervals bca-floor's and the labels D27's, all imported unchanged. Every gate
passes before a new number is written.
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

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bca_floor = load("bca_floor", REPO / "results/h21/bca-floor/run.py")
d27 = load("h27_three_seed_robust", REPO / "results/h21/h27-three-seed-robust/run.py")
ci = bca_floor.ci
from score_views import pair_key  # noqa: E402  (on the path through floor-ratio-ci/run.py)

ROWS = d27.top10.STEMS
ci.ROWS = ROWS          # ci.row_scores reads its module-level ROWS, as bca-floor sets it
bca_floor.ROWS = ROWS   # bca_floor.jackknife reads its module-level ROWS
D27_ROWS = list(d27.frc.ROWS)  # D27 Part A's four rows, from its own floor-ratio-ci instance
LABEL = "post hoc, descriptive; protocol results/h21/h27-three-seed-bca/protocol.md"
RATIO_EDGE = d27.RATIO_EDGE
THREE = d27.THREE
H21B_RES = REPO / "results/h21/h21b"
TOP10 = REPO / "results/h21/top10-secondary"
D27_RESULTS = REPO / "results/h21/h27-three-seed-robust/results.json"
BCA_RESULTS = REPO / "results/h21/bca-floor/ratios.json"
POOL_SIZE_DRAWS = REPO / "results/h21/pool-size/draws.json"


def h21b_axes(work: Path) -> Path:
    """H21b's seven stored axes files in one folder (links): five from h21b/axes, the two refit rows from
    top10-secondary, whose refit gate passed there."""
    folder = work / "h21b-axes"
    folder.mkdir()
    for row, stem in ROWS.items():
        source = TOP10 if row in d27.top10.REFIT_ROWS else H21B_RES / "axes"
        (folder / f"{stem}.json").symlink_to(source / f"{stem}.json")
    return folder


def bootstrap(paths: dict) -> dict:
    with np.errstate(invalid="ignore"):
        _, draws = ci.bootstrap(paths)
    print(f"bootstrap done: {paths['res']}", flush=True)
    return {"paths": paths, **draws}


def gap(minuend: dict[str, np.ndarray], subtrahend: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Per row, element by element: draw b minus draw b, or leave-one-pair-out i minus leave-one-pair-out i."""
    return {row: minuend[row] - subtrahend[row] for row in minuend}


def flip(summary: dict) -> dict:
    """A percentile summary of x turned into that of -x: point and median negated, ends negated and swapped."""
    return {"point": -summary["point"], "median": -summary["median"],
            "interval": [-summary["interval"][1], -summary["interval"][0]]}


def percentile_part(summary: dict) -> dict:
    return {k: summary[k] for k in ("point", "median", "interval")}


def draw_gates(three: dict, h21b: dict, d27_out: dict, n100: dict) -> dict[str, bool]:
    """Gates 1, 2, 4 and 5: points and percentile summaries that earlier runs recorded."""
    summary, same = bca_floor.per_seed.summary, d27.same_numbers
    a, b = d27_out["A"], d27_out["B"]["three_seed"]["rows"]
    gaps = gap(h21b["ratios"], three["ratios"])
    return {
        "1_three_seed_floor_point": d27.close(float(three["floors"][0]), a["three_seed"]["floor"]["point"]),
        "1_three_seed_row_points": all(d27.close(float(three["ratios"][r][0]), b[r]["rank_averaged"]["ratio"])
                                       for r in ROWS),
        "2_three_seed_floor_draws": same(percentile_part(summary(three["floors"])), a["three_seed"]["floor"]),
        "2_three_seed_row_draws": all(same(percentile_part(summary(three["ratios"][r])), a["three_seed"]["ratios"][r])
                                      for r in D27_ROWS),
        "4_h21b_refit_row_points": all(d27.close(float(h21b["ratios"][r][0]), n100["ratios"][r])
                                       for r in d27.top10.REFIT_ROWS),
        "5_gap_draws": all(same(percentile_part(summary(gaps[r])), flip(a["rows"][r]["three_minus_h21b"]))
                           for r in D27_ROWS)}


def h21b_gate(cells: dict, floors: np.ndarray, recorded: dict) -> dict[str, bool]:
    """Gate 3: bca-floor's H21b cells, every number, which also checks the jackknife."""
    want = recorded["pools"]["H21b"]
    return {"3_h21b_floor": d27.same_numbers(bca_floor.per_seed.summary(floors), want["floor"]),
            "3_h21b_bca_floor_cells": all(d27.same_numbers(cells[r], want["ratios"][r]) for r in want["ratios"])}


def rests_on(label: str, interval: list[float], bar: float) -> list[int]:
    """The ends (0 lower, 1 upper) that decide a label against the bar."""
    if label == "edge":
        return [i for i, end in enumerate(interval) if abs(end - bar) <= RATIO_EDGE + 1e-12]
    return {"above": [0], "below": [1], "includes": [0, 1]}[label]


def labels(cell: dict, bar: float) -> dict:
    """R1 and R3: each method's interval labelled against the bar; a BCa label says if it rests on an unstable end."""
    out = {m: {"interval": cell[k], "label": d27.label(cell[k], bar, RATIO_EDGE)}
           for m, k in (("percentile", "interval"), ("basic", "basic"))}
    b = cell["bca"]
    if b["interval"] is None:
        out["bca"] = {"interval": None, "label": "undefined", "rests_on_unstable": None}
    else:
        lab = d27.label(b["interval"], bar, RATIO_EDGE)
        out["bca"] = {"interval": b["interval"], "label": lab,
                      "rests_on_unstable": any(b["unstable"][i] for i in rests_on(lab, b["interval"], bar))}
    found = {m: c["label"] for m, c in out.items()}
    return {"point": cell["point"], "methods": out,
            "reading": "method-stable" if len(set(found.values())) == 1 else "method-dependent"}


def position(point: float, interval: list[float] | None) -> dict:
    """R2: inside (ends inclusive), below or above a range, and the ends that decide it."""
    if interval is None:
        return {"reading": "undefined", "rests_on": []}
    low, high = interval
    reading = "below" if point < low else "above" if point > high else "inside"
    return {"reading": reading, "rests_on": {"below": [0], "above": [1], "inside": [0, 1]}[reading],
            "margins": [point - low, high - point]}


def against_range(point: float, cell: dict) -> dict:
    """R2 for one point against one cell's three ranges; BCa also says whether a deciding end is unstable."""
    out = {"percentile": position(point, cell["interval"]), "basic": position(point, cell["basic"])}
    b = cell["bca"]
    out["bca"] = position(point, b["interval"]) | {
        "rests_on_unstable": None if b["interval"] is None else any(b["unstable"][i]
                                                                     for i in position(point, b["interval"])["rests_on"])}
    return {"point": point, "ranges": {"percentile": cell["interval"], "basic": cell["basic"],
                                       "bca": b["interval"]}, **out}


def flag_counts(groups: list[dict]) -> dict:
    """R4: undefined BCa intervals and unstable lower and upper ends over every cell."""
    cells = [c["bca"] for g in groups for c in g.values()]
    defined = [c for c in cells if c["interval"] is not None]
    return {"cells": len(cells), "undefined": len(cells) - len(defined),
            "unstable_lower": sum(c["unstable"][0] for c in defined),
            "unstable_upper": sum(c["unstable"][1] for c in defined)}


def pool_record(boot: dict, cells: dict) -> dict:
    model = boot["model"]
    return {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)),
            "pairs": len({pair_key(r) for r in model.routes}), "primary_units": boot["units"],
            "floor": bca_floor.per_seed.summary(boot["floors"]), "ratios": cells}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    d27_out = json.loads(D27_RESULTS.read_text())
    recorded_bca = json.loads(BCA_RESULTS.read_text())
    n100 = next(d for d in json.loads(POOL_SIZE_DRAWS.read_text()) if d["draw"] == "n100-full")
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        h21b_paths = {"res": H21B_RES, "axes": h21b_axes(Path(tmp))}
        with ThreadPoolExecutor(args.workers) as executor:
            three, h21b = executor.map(bootstrap, [THREE, h21b_paths])
        pairs = d27.assert_paired(three["model"], h21b["model"])
        gates = {"6_same_pair_keys": len(pairs) == 100} | draw_gates(three, h21b, d27_out, n100)
        if not all(gates.values()):
            raise SystemExit(f"gate failed: {gates}")
        with ThreadPoolExecutor(args.workers) as executor:
            jack_three, jack_h21b = executor.map(bca_floor.jackknife, [three, h21b])
    h21b_cells = {r: bca_floor.cell(h21b["ratios"][r], jack_h21b[r]) for r in ROWS}
    gates |= h21b_gate(h21b_cells, h21b["floors"], recorded_bca)
    if not all(gates.values()):
        raise SystemExit(f"gate failed: {gates}")
    print("gates 1-6 passed: every recorded point, percentile summary and H21b corrected interval reproduced",
          flush=True)
    three_cells = {r: bca_floor.cell(three["ratios"][r], jack_three[r]) for r in ROWS}
    gap_draws, gap_jack = gap(h21b["ratios"], three["ratios"]), gap(jack_h21b, jack_three)
    gap_cells = {r: bca_floor.cell(gap_draws[r], gap_jack[r]) for r in ROWS}
    r1 = {r: labels(c, 1.0) for r, c in three_cells.items()}
    r3 = {r: labels(c, 0.0) for r, c in gap_cells.items()}
    readings = {
        "R1_three_seed_floor_ratio": r1,
        "R2_three_seed_m23_in_h21b_range": against_range(three_cells["m23"]["point"], h21b_cells["m23"]),
        "R2_reverse_h21b_m23_in_three_seed_range": against_range(h21b_cells["m23"]["point"], three_cells["m23"]),
        "R3_gap_h21b_minus_three_seed": r3,
        "R4_flags": flag_counts([three_cells, h21b_cells, gap_cells]),
        "findings_line_warranted": "method-dependent" in (r1["m23"]["reading"], r3["m23"]["reading"])}
    out = {"label": LABEL, "draws": ci.DRAWS, "floor_draws": ci.FLOOR_DRAWS, "seed": 0, "level": bca_floor.LEVEL,
           "unstable_tail": bca_floor.UNSTABLE_TAIL, "ratio_edge": RATIO_EDGE, "gates": gates,
           "pools": {"three_seed": pool_record(three, three_cells), "h21b": pool_record(h21b, h21b_cells)},
           "gap_h21b_minus_three_seed": gap_cells, "readings": readings}
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"R1": {r: [c["reading"], {m: v["label"] for m, v in c["methods"].items()}] for r, c in r1.items()},
                      "R2": {m: readings["R2_three_seed_m23_in_h21b_range"][m]["reading"]
                             for m in ("percentile", "basic", "bca")},
                      "R3": {r: [c["reading"], {m: v["label"] for m, v in c["methods"].items()}] for r, c in r3.items()},
                      "R4": readings["R4_flags"], "findings_line": readings["findings_line_warranted"]}, indent=1))


if __name__ == "__main__":
    main()
