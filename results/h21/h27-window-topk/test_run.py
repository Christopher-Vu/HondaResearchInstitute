import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("h27_window_topk_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
HAVE_DATA = all(pool["res"].exists() and pool["read"].exists() for pool in run.POOLS.values())


@pytest.mark.skipif(not HAVE_DATA, reason="H27 dev data not present")
@pytest.mark.parametrize("name", list(run.POOLS))
def test_locked_cell_reproduces_the_recorded_read(name, tmp_path):
    pool = run.POOLS[name]
    cell = run.read_cell(pool["res"], run.budget_rows(pool["axes"], 10, tmp_path), 10)
    recorded = json.loads(pool["read"].read_text())
    assert run.locked_mismatches(cell, recorded) == []
    assert run.m23_reading(cell, run.read_py.IN_SAMPLE_RATIO)["rule_a"] == recorded["result"]


@pytest.mark.skipif(not HAVE_DATA, reason="H27 dev data not present")
@pytest.mark.parametrize("k", [5, 15])
def test_budget_k_scores_match_the_hand_formula(k, tmp_path):
    pool = run.POOLS["two"]
    rows = run.budget_rows(pool["axes"], k, tmp_path, names=("m23", "B3_infraction"))
    cell = run.read_cell(pool["res"], rows, k)
    model, sv = cell["model"], run.score_views
    for name, path in rows.items():
        (axes,) = sv.read_axes(path)
        distinct = sv.first_distinct([frozenset(a) for a in axes], k)
        per_unit = [sv.rank_averaged_best_match(distinct, model.failing_slice(g), k) for g in cell["units"]]
        assert cell["rows"][name]["score"] == pytest.approx(sum(per_unit) / len(per_unit), abs=1e-12)
    m23_axes = json.loads(rows["m23"].read_text())["axes"]
    assert len(m23_axes) == 5 if k == 5 else 10 < len(m23_axes) <= 15


def test_axis_budget_is_restored():
    before = run.score_views.AXIS_BUDGET, run.chance.AXIS_BUDGET, run.floor_ci.AXIS_BUDGET
    with run.axis_budget(15):
        assert run.chance.floor_sizes(126)[0][-1] == 8
        assert run.score_views.first_distinct.__defaults__ == (15,)
    assert (run.score_views.AXIS_BUDGET, run.chance.AXIS_BUDGET, run.floor_ci.AXIS_BUDGET) == before == (10, 10, 10)
    assert run.score_views.first_distinct.__defaults__ == (10,)


def reading(a, b):
    return {"rule_a": a, "rule_b": b}


def test_answer_follows_the_protocol_rule():
    nc, locked = run.NO_CONCLUSION, run.cell_key(*run.LOCKED)
    cells = {locked: reading(nc, nc), "W20_k10": reading(nc, nc), "W50_k5": reading(nc, nc)}
    assert run.answer(cells)["answer"] == "does not depend on W or k"
    cells["W50_k5"] = reading("held", nc)
    assert run.answer(cells) == {"answer": "depends only through the bar", "flips_under_both": [],
                                 "flips_under_one": ["W50_k5"]}
    cells["W20_k10"] = reading("fell", "fell")
    assert run.answer(cells)["answer"] == "depends on W or k"
    held = {locked: reading("held", "held"), "W20_k10": reading("held", "held"), "W20_k5": reading(nc, "held")}
    assert run.answer(held) == {"answer": "depends only through the bar", "flips_under_both": [],
                                "flips_under_one": ["W20_k5"]}
    assert run.read_at(1.2, 1.7) == "fell" and run.read_at(1.7, 1.7) == "held" and run.read_at(1.5, 1.7) == nc
