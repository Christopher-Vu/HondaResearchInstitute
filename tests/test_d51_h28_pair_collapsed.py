"""D51 (results/h21/d51-h28-pair-collapsed): the gate, and FullyBlocked under the any-copy rule recomputed by hand on
plain sets."""
import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d51-h28-pair-collapsed/run.py"
spec = importlib.util.spec_from_file_location("d51_h28_pair_collapsed_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
views = run.views


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    model, runs, units, stored = run.load_pool()
    weights = views.build_pool({"h28": model}, run.DRAWS, run.SEED).weights["h28"]
    return model, runs, units, stored, weights


def test_gate_passes(loaded):
    model, runs, units, stored, weights = loaded
    route, _ = run.score(model, runs, units, "route", weights)
    checked = run.gate(model, runs, units, stored, route, weights)
    assert checked["lead_difference"] <= 1e-4
    assert round(checked["lead"], 4) == 0.0208
    assert checked["layout"] == {"pairs": 100, "routes": 963, "failing": 315}


def test_fullyblocked_any_copy_by_hand(loaded):
    """Items are (pair without -sNN, role); a unit or group holds an item if it holds any copy of it."""
    model, runs, units, _, weights = loaded
    by_id = {r["id"]: r for r in model.routes}

    def item(route_id):
        r = by_id[route_id]
        return views.SEED_SUFFIX.sub("", r["pair"]), r["role"]

    unit = frozenset(item(r["id"]) for r in model.routes
                     if r["failed"] and r["role"] == "pilot_slice" and run.FOCUS in r["practice_gaps"])
    assert unit == {(f"f2d-{n}", "pilot_slice") for n in (30, 31, 32, 33)}
    scored, unit_items = run.score(model, runs, units, "any", weights[:3])
    assert unit_items[run.FOCUS] == 4
    column = units.index(run.FOCUS)
    for row in ("caption", "B3_behaviour"):
        for i, groups in enumerate(runs[row]):
            mapped = [frozenset(item(r) for r in g if r in by_id) for g in groups]
            kept = []
            for g in mapped:
                if g and g not in kept:
                    kept.append(g)
            by_hand = views.rank_averaged_best_match(kept[:10], unit)
            assert abs(scored[row]["rank_averaged"][i, column, 0] - by_hand) <= 1e-12, (row, i)
