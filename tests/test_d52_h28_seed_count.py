"""D52 (results/h21/d52-h28-seed-count): the gate, and one two-seed subset's point scores recomputed by hand on plain sets."""
import importlib.util
import statistics
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d52-h28-seed-count/run.py"
spec = importlib.util.spec_from_file_location("d52_h28_seed_count_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

HAND_SUBSET = (27, 30)


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    model, runs, units = run.load_pool()
    cells = {run.key(s): run.score_subset(model, runs, units, s) for s in [*run.GATE_SUBSETS, HAND_SUBSET]}
    return model, runs, units, cells


def test_gate_passes(loaded):
    *_, cells = loaded
    checked = run.gate(cells)
    assert checked["largest_difference"] <= run.TOL
    assert round(checked["lead"], 4) == 0.0208
    assert checked["values_checked"] == 3 * 14


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def kept_groups(run_axes: list, ids: set, drop_empty: bool) -> list:
    kept = []
    for axis in run_axes:
        group = {r for r in axis if r in ids}
        if (group or not drop_empty) and group not in kept:
            kept.append(group)
        if len(kept) == 10:
            break
    return kept


def rank_averaged(groups: list, unit: set) -> float:
    best, total = 0.0, 0.0
    for k in range(10):
        if k < len(groups):
            best = max(best, jaccard(groups[k], unit))
        total += best
    return total / 10


def hand_row(runs: list, ids: set, unit_sets: list, drop_empty: bool) -> float:
    means = [statistics.mean(rank_averaged(kept_groups(r, ids, drop_empty), u) for u in unit_sets) for r in runs]
    return statistics.median(means)


def test_one_subset_by_hand(loaded):
    model, runs, units, cells = loaded
    routes = [r for r in model.routes if r["seed"] in HAND_SUBSET]
    ids = {r["id"] for r in routes}
    unit_sets = [{r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]}
                 for u in units]
    cell = cells[run.key(HAND_SUBSET)]
    assert cell["emptied_runs"]["B3_behaviour"] == 1, "the hand subset must exercise the empty-group rule"
    for rule, drop in (("scorer", False), ("empty_dropped", True)):
        hand = {row: hand_row(r, ids, unit_sets, drop) for row, r in runs.items()}
        stored = cell[rule]["rank_averaged"]
        for row, value in hand.items():
            assert stored["points"][row] == pytest.approx(value, abs=1e-12)
        for rival in run.RIVALS:
            assert stored["minus"][rival]["delta"] == pytest.approx(hand["caption"] - hand[rival], abs=1e-12)
    assert cell["scorer"]["rank_averaged"]["points"]["B3_behaviour"] != cell["empty_dropped"]["rank_averaged"]["points"]["B3_behaviour"]
