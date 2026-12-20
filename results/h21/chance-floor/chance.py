"""Post hoc, not pre-registered: chance floors for the rank-averaged best match.

The metric is imported from ../rescore-final/score_views.py and is not re-implemented here.

Null 1, label permutation: a real row's first 10 distinct axes are kept, and one random bijection of route
identities is applied to them, failing routes among failing routes and passing routes among passing routes.
Axis sizes and overlaps survive; the link to Fail2Drive types does not. p = (1 + #null >= observed) / (1 + draws).

Null 2, method-free floor: 10 disjoint random axes of s failing routes each, for s in SIZES plus n // 10 (n the
failing pool; the largest size that fits). Sizes with 10 * s above the failing pool cannot be drawn and are listed
as skipped. Every size uses the same seed, so the sizes share one stream of permutations. The max over s ("best-size random") is a generous floor: it picks
the size after seeing the scores. On UniAD it is also run on each unit alone.

Null 3, mixed sizes: 10 disjoint random axes of failing routes whose sizes are drawn independently, log-uniform on
[4, 120] and rounded, redrawn if they sum above the pool. Real rows have unequal groups, and ten groups of different
sizes get more looks than ten of one size. UniAD only, per unit and joint.

    python results/h21/chance-floor/chance.py --uniad-draws 100000 --output results/h21/chance-floor/chance.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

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
UNIAD_UNIT_COLUMNS = ("F2D_PedestriansOnRoad", "F2D_RightConstruction", "F2D_Wall")
UNIAD_UNIT_ROWS = ("caption", "query-mean", "img-mean", "B3-behaviour")
UNIT_SCORE_TRIPLE = re.compile(r"(caption|`query-mean`|`img-mean`|B3-behaviour)\s+(\d\.\d\d) / (\d\.\d\d) / (\d\.\d\d)")
UNIT_ROUNDING = 0.005
JOINT_ROUNDING = 0.001
MIXED_SIZE_RANGE = (4, 120)
BONFERRONI_ALPHA = 0.05
JOINT = "two-unit mean"


def row_score(axes: np.ndarray, gaps: np.ndarray, metric: str = "rank_averaged") -> float:
    """Fixed mean over units of the best match (`metric`: rank_averaged or top10), unweighted (one draw of weight 1)."""
    return float(run_unit_scores(axes, gaps, np.ones((1, gaps.shape[1])))[metric].mean())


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


def random_floor_scores(gaps: np.ndarray, size: int, draws: int, seed: int,
                        metric: str = "rank_averaged") -> np.ndarray:
    """Scores of `draws` sets of 10 disjoint random axes of `size` routes; gaps' columns are the failing pool."""
    n = gaps.shape[1]
    rng = np.random.default_rng(seed)
    rows = np.repeat(np.arange(AXIS_BUDGET), size)
    scores = np.empty(draws)
    for i in range(draws):
        axes = np.zeros((AXIS_BUDGET, n), dtype=bool)
        axes[rows, rng.permutation(n)[:AXIS_BUDGET * size]] = True
        scores[i] = row_score(axes, gaps, metric)
    return scores


def floor_sizes(n: int) -> tuple[list[int], list[int]]:
    """Null 2's sizes on a pool of n failing routes: the drawable ones, and the ones skipped because 10 * s > n."""
    sizes = sorted(set(SIZES) | {n // AXIS_BUDGET})
    return [s for s in sizes if AXIS_BUDGET * s <= n], [s for s in sizes if AXIS_BUDGET * s > n]


def method_free_floor(gaps: np.ndarray, draws: int, seed: int, against: dict[str, float] | None = None,
                      metric: str = "rank_averaged") -> dict:
    """Mean and 97.5th percentile per size; with `against`, the share of draws scoring at or above each value."""
    n = gaps.shape[1]
    drawable, skipped = floor_sizes(n)
    scores = {s: random_floor_scores(gaps, s, draws, seed, metric) for s in drawable}
    means = {s: float(x.mean()) for s, x in scores.items()}
    best = max(means, key=means.get)
    upper = {s: float(np.percentile(x, 97.5)) for s, x in scores.items()}
    out = {"failing_pool": n, "mean_by_size": means, "p97.5_by_size": upper,
           "skipped_sizes": skipped, "best_size": best,
           "best_size_mean": means[best], "draws": draws, "seed": seed,
           "note": "max over s is a generous floor: the size is chosen after seeing the scores",
           "p97.5_max": max(upper.values())}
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


def uniad_unit_scores() -> dict:
    """Per-unit UniAD-final scores (Ped / RightConstr / Wall), 2 decimals, read from the table's Reading bullets."""
    lines = (REPO / "docs/research/comparison-table.md").read_text().splitlines()
    start = lines.index("Reading:")
    block = lines[start:lines.index("", start)]
    assert "(Ped / RightConstr / Wall)" in " ".join(block)
    rows = {}
    for name, *values in UNIT_SCORE_TRIPLE.findall(" ".join(block)):
        quoted = " / ".join(values)
        line = start + 1 + next(n for n, text in enumerate(block) if quoted in text)
        rows[name.strip("`")] = {"line": line, "quoted": f"{name} {quoted}",
                                 **dict(zip(UNIAD_UNIT_COLUMNS, map(float, values)))}
    assert tuple(rows) == UNIAD_UNIT_ROWS, rows
    return rows


def share_at_or_above(scores: np.ndarray, value: float) -> float:
    return float(np.mean(scores >= value - 1e-12))


def tail_summary(scores: np.ndarray, against: dict[str, float], rounding: float) -> dict:
    """Mean, 2.5/97.5 percentiles, and each row's share at its value and at value - rounding (the conservative one)."""
    return {"mean": float(scores.mean()), "p2.5": float(np.percentile(scores, 2.5)),
            "p97.5": float(np.percentile(scores, 97.5)),
            "share_at_score": {row: share_at_or_above(scores, v) for row, v in against.items()},
            "share_at_rounding_low": {row: share_at_or_above(scores, v - rounding) for row, v in against.items()}}


def max_over_sizes(by_size: dict[int, dict], key: str) -> dict:
    rows = next(iter(by_size.values()))[key]
    return {row: max(({"share": cell[key][row], "size": s} for s, cell in by_size.items()),
                     key=lambda c: c["share"]) for row in rows}


def binomial_ci(share: float, draws: int) -> list[float]:
    """Exact (Clopper-Pearson) 95% interval for a share estimated from `draws` random draws."""
    hits = round(share * draws)
    low = float(beta.ppf(0.025, hits, draws - hits + 1)) if hits else 0.0
    high = float(beta.ppf(0.975, hits + 1, draws - hits)) if hits < draws else 1.0
    return [low, high]


def tail_null2(gaps: np.ndarray, against: dict[str, float], rounding: float, bar: float, draws: int,
               seed: int) -> dict:
    """Null 2 on `gaps` (one unit, or both for the joint score) at every drawable size, against each row's score.

    The Bonferroni threshold at a size is the score that only `bar` of draws exceed; a cell's conservative score at
    or above its max over sizes is the same statement as clearing the bar in `multiplicity`."""
    scores = {s: random_floor_scores(gaps, s, draws, seed) for s in floor_sizes(gaps.shape[1])[0]}
    by_size = {s: tail_summary(x, against, rounding) for s, x in scores.items()}
    thresholds = {s: float(np.quantile(x, 1 - bar)) for s, x in scores.items()}
    best = max(by_size, key=lambda s: by_size[s]["mean"])
    return {"by_size": by_size, "max_share_at_score": max_over_sizes(by_size, "share_at_score"),
            "max_share_at_rounding_low": max_over_sizes(by_size, "share_at_rounding_low"),
            "bonferroni_threshold_by_size": thresholds, "bonferroni_threshold": max(thresholds.values()),
            "p97.5_max": max(cell["p97.5"] for cell in by_size.values()),
            "best_size": best, "best_size_mean": by_size[best]["mean"], "draws": draws, "rounding": rounding}


def mixed_sizes(n: int, rng: np.random.Generator) -> np.ndarray:
    """10 sizes, log-uniform on MIXED_SIZE_RANGE and rounded, redrawn until they sum to at most n."""
    low, high = MIXED_SIZE_RANGE
    if AXIS_BUDGET * low > n:
        raise ValueError(f"a pool of {n} cannot hold {AXIS_BUDGET} axes of {low}")
    while True:
        sizes = np.rint(np.exp(rng.uniform(np.log(low), np.log(high), AXIS_BUDGET))).astype(int)
        if sizes.sum() <= n:
            return sizes


def mixed_size_axes(n: int, rng: np.random.Generator) -> np.ndarray:
    """One null-3 draw: 10 disjoint random axes over n routes, of mixed sizes."""
    sizes = mixed_sizes(n, rng)
    axes = np.zeros((AXIS_BUDGET, n), dtype=bool)
    axes[np.repeat(np.arange(AXIS_BUDGET), sizes), rng.permutation(n)[:sizes.sum()]] = True
    return axes


def mixed_floor_scores(gaps: np.ndarray, draws: int, seed: int) -> np.ndarray:
    """Null 3, shape (draws, units + 1): each unit's score alone, then the joint score, on the same axes."""
    rng = np.random.default_rng(seed)
    scores = np.empty((draws, len(gaps) + 1))
    for i in range(draws):
        axes = mixed_size_axes(gaps.shape[1], rng)
        scores[i] = [*(row_score(axes, gaps[u:u + 1]) for u in range(len(gaps))), row_score(axes, gaps)]
    return scores


def mixed_size_null(gaps: np.ndarray, unit_against: dict[str, dict[str, float]], joint_against: dict[str, float],
                    draws: int, seed: int) -> dict:
    scores = mixed_floor_scores(gaps, draws, seed)
    per_unit = {unit: tail_summary(scores[:, u], unit_against[unit], UNIT_ROUNDING)
                for u, unit in enumerate(UNIAD_UNITS)}
    return {"size_range": list(MIXED_SIZE_RANGE), "draws": draws, "seed": seed, "per_unit": per_unit,
            "joint": tail_summary(scores[:, -1], joint_against, JOINT_ROUNDING),
            "joint_rounding_note": "joint absolutes are B3-behaviour plus a delta, each printed to 3 decimals"}


def multiplicity(null2: dict, null3: dict, against: dict[str, dict[str, float]], bar: float) -> dict:
    """Every comparison with chance: each table row on the two-unit mean, then each printed row-unit cell."""
    out = []
    for target, rows in against.items():
        tail3 = null3["joint"] if target == JOINT else null3["per_unit"][target]
        for row, score in rows.items():
            n2 = null2[target]["max_share_at_rounding_low"][row]
            n3 = tail3["share_at_rounding_low"][row]
            out.append({"row": row, "unit": target, "score": score, "rounding": null2[target]["rounding"],
                        "null2_max_share": null2[target]["max_share_at_score"][row]["share"],
                        "null2_max_share_rounding_low": n2["share"], "null2_size": n2["size"],
                        "null2_share_ci95": binomial_ci(n2["share"], null2[target]["draws"]),
                        "null3_share": tail3["share_at_score"][row],
                        "null3_share_rounding_low": n3, "clears_bar_null2": n2["share"] <= bar,
                        "clears_bar_null3": n3 <= bar})
    return {"cells_tested": len(out), "alpha": BONFERRONI_ALPHA, "bonferroni_bar": bar,
            "rule": "a cell clears the bar when its conservative (rounding-low) share is at most alpha / cells",
            "cells": out}


def uniad_synthetic_gaps() -> np.ndarray:
    bounds = np.cumsum([0, *UNIAD_UNITS.values()])
    gaps = np.zeros((len(UNIAD_UNITS), UNIAD_FAILING), dtype=bool)
    for u, (a, b) in enumerate(zip(bounds[:-1], bounds[1:])):
        gaps[u, a:b] = True
    return gaps


def uniad(draws: int, seed: int) -> dict:
    gaps = uniad_synthetic_gaps()
    rows = uniad_table_rows()
    joint_against = {name: cell["score"] for name, cell in rows.items()}
    floor = method_free_floor(gaps, draws, seed, against=joint_against)
    for cell in rows.values():
        cell["minus_best_size_floor"] = cell["score"] - floor["best_size_mean"]
        cell["above_best_size_floor"] = cell["score"] > floor["best_size_mean"]
    unit_scores = uniad_unit_scores()
    unit_against = {unit: {row: s[unit] for row, s in unit_scores.items()} for unit in UNIAD_UNITS}
    against = {JOINT: joint_against, **unit_against}
    bar = BONFERRONI_ALPHA / sum(map(len, against.values()))
    targets = {JOINT: (gaps, JOINT_ROUNDING),
               **{unit: (gaps[u:u + 1], UNIT_ROUNDING) for u, unit in enumerate(UNIAD_UNITS)}}
    null2 = {target: tail_null2(g, against[target], rounding, bar, draws, seed)
             for target, (g, rounding) in targets.items()}
    null3 = mixed_size_null(gaps, unit_against, joint_against, draws, seed)
    return {"synthetic_pool": {"failing": UNIAD_FAILING, "units": UNIAD_UNITS}, "null2": floor, "table_rows": rows,
            "unit_scores": unit_scores, "unit_floor_note": "F2D_Wall gets no floor: its failing count is not printed",
            "null2_joint_tail": null2[JOINT], "null2_per_unit": {unit: null2[unit] for unit in UNIAD_UNITS},
            "null3": null3, "multiplicity": multiplicity(null2, null3, against, bar)}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--uniad-draws", type=int, help="draws for the UniAD floors only; default --draws")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = {"label": LABEL, "metric": "rank-averaged best match, from rescore-final/score_views.py",
              "simlingo": simlingo(args.draws, args.seed), "h21b": h21b(args.draws, args.seed),
              "uniad": uniad(args.uniad_draws or args.draws, args.seed)}
    text = json.dumps(report, indent=1)
    if args.output:
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
