"""Post hoc, not pre-registered: chance floors for the rank-averaged best match.

The metric is imported from ../rescore-final/score_views.py and is not re-implemented here.

Null 1, label permutation: a real row's first 10 distinct axes are kept, and one random bijection of route
identities is applied to them, failing routes among failing routes and passing routes among passing routes.
Axis sizes and overlaps survive; the link to Fail2Drive types does not. p = (1 + #null >= observed) / (1 + draws).

Null 2, method-free floor: 10 disjoint random axes of s failing routes each. Sizes with 10 * s above the failing
pool cannot be drawn and are listed as skipped. The max over s ("best-size random") is a generous floor: it picks
the size after seeing the scores.

    python results/h21/chance-floor/chance.py --output results/h21/chance-floor/chance.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rescore-final"))
from score_views import (AXIS_BUDGET, first_distinct, load_model, membership, read_axes,  # noqa: E402
                         run_unit_scores, unit_sets, units_rule)

LABEL = "post hoc, not pre-registered"
REPO = Path(__file__).resolve().parents[3]
SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
SIMLINGO_ORACLE = 0.312
SIMLINGO_TABLE_ROWS = {"caption": 0.169, "query-mean": 0.157, "img-mean": 0.121, "m23": 0.150, "m40": 0.154,
                       "B7-pool": 0.076, "B3-behaviour": 0.131}
SIMLINGO_NAMED = ["F2D_BadParking", "F2D_FullyBlocked", "F2D_PedestriansOnRoad"]
H21B_ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour",
             "B3_infraction": "b3_infraction"}
UNIAD_FAILING = 837
UNIAD_UNITS = {"F2D_PedestriansOnRoad": 16, "F2D_RightConstruction": 11}


def row_score(axes: np.ndarray, gaps: np.ndarray) -> float:
    """Fixed mean over units of the rank-averaged best match, unweighted (one draw of weight 1)."""
    return float(run_unit_scores(axes, gaps, np.ones((1, gaps.shape[1])))["rank_averaged"].mean())


def permutation_null(axes: np.ndarray, gaps: np.ndarray, failed: np.ndarray, draws: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    failing, passing = np.flatnonzero(failed), np.flatnonzero(~failed)
    relabel = np.arange(len(failed))
    null = np.empty(draws)
    for i in range(draws):
        relabel[failing] = rng.permutation(failing)
        relabel[passing] = rng.permutation(passing)
        null[i] = row_score(axes[:, relabel], gaps)
    observed = row_score(axes, gaps)
    return {"observed": observed, "null_mean": float(null.mean()),
            "null_2.5": float(np.percentile(null, 2.5)), "null_97.5": float(np.percentile(null, 97.5)),
            "p": float((1 + np.sum(null >= observed - 1e-12)) / (1 + draws)), "draws": draws, "seed": seed}


def random_floor_scores(gaps: np.ndarray, size: int, draws: int, seed: int) -> np.ndarray:
    """Scores of `draws` sets of 10 disjoint random axes of `size` routes; gaps' columns are the failing pool."""
    n = gaps.shape[1]
    rng = np.random.default_rng(seed)
    rows = np.repeat(np.arange(AXIS_BUDGET), size)
    scores = np.empty(draws)
    for i in range(draws):
        axes = np.zeros((AXIS_BUDGET, n), dtype=bool)
        axes[rows, rng.permutation(n)[:AXIS_BUDGET * size]] = True
        scores[i] = row_score(axes, gaps)
    return scores


def method_free_floor(gaps: np.ndarray, draws: int, seed: int, against: dict[str, float] | None = None) -> dict:
    """Mean and 97.5th percentile per size; with `against`, the share of draws scoring at or above each value."""
    n = gaps.shape[1]
    sizes = sorted(set(SIZES) | {n // AXIS_BUDGET})
    drawable = [s for s in sizes if AXIS_BUDGET * s <= n]
    scores = {s: random_floor_scores(gaps, s, draws, seed) for s in drawable}
    means = {s: float(x.mean()) for s, x in scores.items()}
    best = max(means, key=means.get)
    out = {"failing_pool": n, "mean_by_size": means,
           "p97.5_by_size": {s: float(np.percentile(x, 97.5)) for s, x in scores.items()},
           "skipped_sizes": [s for s in sizes if s not in drawable], "best_size": best,
           "best_size_mean": means[best], "draws": draws, "seed": seed,
           "note": "max over s is a generous floor: the size is chosen after seeing the scores"}
    if against:
        out["share_at_or_above"] = {name: {s: float(np.mean(x >= v - 1e-12)) for s, x in scores.items()}
                                    for name, v in against.items()}
    return out


def row_axes(path: Path, index: dict[str, int]) -> np.ndarray:
    (run,) = read_axes(path)
    return membership(first_distinct([frozenset(r for r in axis if r in index) for axis in run]), index)


def real_pool(model, units: list[str]) -> dict:
    """Matrices on the scorer's index (all scored routes) and on the failing-only pool."""
    index = {r: i for i, r in enumerate(model.ids)}
    failing_index = {r: i for i, r in enumerate(r["id"] for r in model.routes if r["failed"])}
    unit_members = [model.failing_slice(g) for g in units]
    return {"index": index, "failed": np.array([r["failed"] for r in model.routes]),
            "gaps": membership(unit_members, index), "failing_gaps": membership(unit_members, failing_index)}


def normalised(score: float, floor: float, ceiling: float) -> float:
    return (score - floor) / (ceiling - floor)


def simlingo(draws: int, seed: int) -> dict:
    model = load_model("simlingo", REPO / "configs/rollout/f2d-test-simlingo.manifest.json",
                       REPO / "results/savio/f2d-test-simlingo/routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], SIMLINGO_NAMED)["primary"]
    recorded = json.loads((REPO / "results/h21/rescore-final/simlingo/score.json").read_text())["unit_sets"]["primary"]
    assert units == recorded["units"]["simlingo"], (units, recorded["units"])
    pool = real_pool(model, units)
    axes = row_axes(REPO / "results/h21/rescore-final/simlingo/b3_infraction.json", pool["index"])
    perm = permutation_null(axes, pool["gaps"], pool["failed"], draws, seed)
    assert abs(perm["observed"] - recorded["rows"]["B3_infraction"]["rank_averaged"]) < 1e-9
    floor = method_free_floor(pool["failing_gaps"], draws, seed)
    rows = {**SIMLINGO_TABLE_ROWS, "B3-infraction (rescored)": perm["observed"]}
    return {"units": units, "routes": len(model.ids), "failing": int(pool["failed"].sum()),
            "null1": {"B3_infraction": perm}, "null2": floor, "oracle_ceiling": SIMLINGO_ORACLE,
            "normalised_vs_best_size_floor": {name: {"score": s, "normalised": normalised(
                s, floor["best_size_mean"], SIMLINGO_ORACLE)} for name, s in rows.items()}}


def h21b_unit_sets(model) -> dict[str, list[str]]:
    reported = sorted(json.loads((REPO / "results/h21/h21b/report-m23.json").read_text())["gaps"])
    sets = unit_sets(units_rule(model)["admitted"], reported)
    return {"reports": sets["named"], "rescore_primary": sets["primary"]}


def h21b_unit_set(model, units: list[str], draws: int, seed: int) -> dict:
    pool = real_pool(model, units)
    null1 = {row: permutation_null(row_axes(REPO / f"results/h21/h21b/axes/{stem}.json", pool["index"]),
                                   pool["gaps"], pool["failed"], draws, seed) for row, stem in H21B_ROWS.items()}
    return {"units": units, "null1": null1, "null2": method_free_floor(pool["failing_gaps"], draws, seed)}


def h21b(draws: int, seed: int) -> dict:
    model = load_model("h21b", REPO / "results/h21/h21b/manifest.json", REPO / "results/h21/h21b/routes.jsonl", None)
    out = {"routes": len(model.ids), "failing": sum(r["failed"] for r in model.routes),
           "unit_sets": {name: h21b_unit_set(model, units, draws, seed)
                         for name, units in h21b_unit_sets(model).items()}}
    check = json.loads((REPO / "results/h21/rescore-final/h21b-check/score-seed0.json").read_text())["unit_sets"]
    for name, recorded in (("reports", check["named"]), ("rescore_primary", check["primary"])):
        for row, cell in out["unit_sets"][name]["null1"].items():
            assert abs(cell["observed"] - recorded["rows"][row]["rank_averaged"]) < 1e-9, (name, row)
    return out


def signed(cell: str) -> float:
    return float(re.search(r"[+\-−]?\d+\.\d+", cell).group().replace("−", "-"))


def uniad_table_rows() -> dict:
    """UniAD-final primary absolutes: the B3-behaviour score plus each row's delta, read from the table text."""
    lines = (REPO / "docs/research/comparison-table.md").read_text().splitlines()
    start = lines.index("## Final UniAD read (result of record)")
    table = []
    for n in range(start, len(lines)):
        if lines[n].startswith("|"):
            table.append((n + 1, lines[n].split("|")))
        elif table:
            break
    cells = {re.sub(r"[*`]", "", cols[1]).strip(): (n, cols[2].strip()) for n, cols in table[2:]}
    base_line, base_cell = cells.pop("B3-behaviour (score)")
    base = signed(base_cell)
    rows = {"B3-behaviour": {"score": base, "line": base_line, "cell": base_cell}}
    for name, (n, cell) in cells.items():
        rows[name] = {"score": round(base + signed(cell), 3), "delta": signed(cell), "line": n, "cell": cell}
    return rows


def uniad(draws: int, seed: int) -> dict:
    ids = [f"u{i:03d}" for i in range(UNIAD_FAILING)]
    bounds = np.cumsum([0, *UNIAD_UNITS.values()])
    unit_members = [frozenset(ids[a:b]) for a, b in zip(bounds[:-1], bounds[1:])]
    rows = uniad_table_rows()
    floor = method_free_floor(membership(unit_members, {r: i for i, r in enumerate(ids)}), draws, seed,
                              against={name: cell["score"] for name, cell in rows.items()})
    for cell in rows.values():
        cell["minus_best_size_floor"] = cell["score"] - floor["best_size_mean"]
        cell["above_best_size_floor"] = cell["score"] > floor["best_size_mean"]
    return {"synthetic_pool": {"failing": UNIAD_FAILING, "units": UNIAD_UNITS}, "null2": floor, "table_rows": rows}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = {"label": LABEL, "metric": "rank-averaged best match, from rescore-final/score_views.py",
              "simlingo": simlingo(args.draws, args.seed), "h21b": h21b(args.draws, args.seed),
              "uniad": uniad(args.draws, args.seed)}
    text = json.dumps(report, indent=1)
    if args.output:
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
