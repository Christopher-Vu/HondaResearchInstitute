"""D50 (results/h21/d50-h28-pair-influence): the gate, and the top keep pair's removal recomputed by hand on plain
route sets under both readings."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d50-h28-pair-influence/run.py"
spec = importlib.util.spec_from_file_location("d50_h28_pair_influence_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    return run.load_pool()


def first_ten_distinct(groups):
    kept = []
    for group in groups:
        if group not in kept:
            kept.append(group)
        if len(kept) == 10:
            break
    return kept


def lead_by_hand(model, runs, units, removed, reading, rival):
    """Caption minus rival without one pair, from rank_averaged_best_match on route-id sets only."""
    all_ids = {r["id"] for r in model.routes}
    left = {r["id"] for r in model.routes if run.views.pair_key(r) != removed}
    gaps = [frozenset(r["id"] for r in model.routes if r["id"] in left and r["failed"] and r["role"] == "pilot_slice"
                      and unit in r["practice_gaps"]) for unit in units]
    scores = {}
    for row, row_runs in runs.items():
        means = []
        for groups in row_runs:
            if reading == "keep":
                kept = [g & left for g in first_ten_distinct([frozenset(a) & all_ids for a in groups])]
            else:
                kept = first_ten_distinct([frozenset(a) & left for a in groups])
            means.append(np.mean([run.views.rank_averaged_best_match(kept, gap) for gap in gaps]))
        scores[row] = float(np.median(means))
    return scores["caption"] - scores[rival]


def test_gate_passes(loaded):
    checked = run.gate(*loaded)
    assert checked["largest_difference"] <= 1e-4
    assert checked["layout"] == {"pairs": 100, "routes": 963, "failing": 315}
    assert round(checked["full"]["Q_b"], 4) == 0.0208


def test_top_keep_pair_by_hand_under_both_readings(loaded):
    """The protocol's pair (the top one under keep), and f2d-30, whose removal makes two B3-behaviour groups equal,
    so the readings differ."""
    model, runs, units, _ = loaded
    keep = run.leave_one_out(run.Scorer(model, runs, units, "keep"))
    delta = {p: keep["Q_b"]["full"] - w for p, w in keep["Q_b"]["without"].items()}
    top = run.pi.order(delta, largest=True)[0]
    for pair in (top, "f2d-30"):
        restrict = run.Scorer(model, runs, units, "restrict").values([{pair}])
        computed = {"keep": {q: keep[q]["without"][pair] for q in run.RIVAL},
                    "restrict": {q: float(restrict[q][0]) for q in run.RIVAL}}
        for reading in run.READINGS:
            for q, rival in run.RIVAL.items():
                by_hand = lead_by_hand(model, runs, units, pair, reading, rival)
                assert abs(computed[reading][q] - by_hand) < 1e-12, (reading, q, pair)


class AdditiveToy:
    """Q = full - sum of the removed pairs' shifts; f2d-2 and f2d-3 tie."""
    pairs = ["f2d-1", "f2d-2", "f2d-3"]

    def __init__(self, full, shifts):
        self.full, self.shifts = full, shifts

    def values(self, removals):
        return {"Q": np.array([self.full - sum(self.shifts[p] for p in r) for r in removals])}


def test_greedy_stops_at_zero_and_breaks_ties_by_pair_number():
    down = AdditiveToy(0.3, {"f2d-1": 0.1, "f2d-2": 0.2, "f2d-3": 0.2})
    lowest = run.greedy(down, "Q", 0.3, lower=True)
    assert lowest["set"] == ["f2d-2", "f2d-3"] and lowest["reached"]
    assert np.isclose(lowest["steps"][-1]["value"], -0.1)
    up = AdditiveToy(-0.1, {"f2d-1": -0.05, "f2d-2": -0.2, "f2d-3": -0.2})
    highest = run.greedy(up, "Q", -0.1, lower=False)
    assert highest["set"] == ["f2d-2"] and highest["reached"]
    assert run.greedy(up, "Q", -0.1, lower=True)["size"] == 0


def test_labels_follow_the_protocol_wording():
    assert run.labels(0.02, {1: 0.05, 2: 0.06, 3: 0.07}, 0.044)["half_width"] == "one pair"
    assert run.labels(0.02, {1: 0.01, 2: 0.05, 3: 0.03}, 0.044)["half_width"] == "spread"
    assert run.labels(0.02, {1: 0.01, 2: 0.05, 3: 0.03}, 0.044)["d30_code_differs"]
    assert run.labels(-0.001, {1: 0.0, 2: 0.0, 3: 0.0}, 0.037)["half_width"] == "no lead"
