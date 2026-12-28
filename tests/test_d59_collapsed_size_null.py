"""D59 (results/h21/d59-collapsed-size-null): the gate's fixed parts on every pool, and one relabelled draw recounted by hand
from plain sets, at route level and under D26's any-copy collapse."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d59-collapsed-size-null/run.py"
spec = importlib.util.spec_from_file_location("d59_collapsed_size_null_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
views = run.views
NOT_IN_GIT = {"h21b": "h21/h21b", "three_seed": "savio/f2d-h27/res3"}


def needs(pool):
    missing = pool in NOT_IN_GIT and not (REPO / "results" / NOT_IN_GIT[pool] / "routes.jsonl").exists()
    return pytest.mark.skipif(missing, reason=f"{pool} dev data not present")


@pytest.fixture(scope="module", params=[pytest.param(p, marks=needs(p)) for p in run.POOLS])
def pool(request):
    model, runs, units = run.load(request.param)
    levels = {lv: run.Level(model, lv, units) for lv in run.LEVELS}
    return request.param, model, runs, units, levels


def test_gate_passes(pool):
    name, model, runs, units, levels = pool
    checked = run.gate(name, model, runs, units, levels)
    assert checked["largest_difference"] <= run.TOL
    assert checked["d26_points_checked"] == {"h21b": 20, "two_seed": 0, "three_seed": 10}[name]


def by_hand(model, groups: list, unit: str) -> dict[str, float]:
    """Any-copy rule from plain sets: item = (pair, role); a group or unit holds an item if it holds any copy."""
    item = {r["id"]: (views.pair_key(r), r["role"]) for r in model.routes}
    axes = []
    for group in groups:
        mapped = frozenset(item[r] for r in group)
        if mapped and mapped not in axes and len(axes) < 10:
            axes.append(mapped)
    gap = frozenset(item[r] for r in model.failing_slice(unit))
    return {"rank_averaged": views.rank_averaged_best_match(axes, gap),
            "top10": max(views.jaccard(a, gap) for a in axes)}


def test_one_draw_by_hand(pool):
    name, model, runs, units, levels = pool
    rng = np.random.default_rng(run.GENERATOR_SEED)
    for row, stored in runs.items():
        groups = run.d55.relabel(stored, model, rng)
        assert [set(a) for a in groups] != [set(a) for a in stored]
        for s, unit_list in units.items():
            locked = run.d55.scored_point(model, groups, unit_list)
            route = levels["route"].scores(levels["route"].axes(groups), s)
            collapsed = levels["any"].scores(levels["any"].axes(groups), s)
            for m in run.METRICS:
                np.testing.assert_allclose(route[m], locked[m]["units"], rtol=0, atol=1e-12)
                hand = [by_hand(model, groups, u)[m] for u in unit_list]
                np.testing.assert_allclose(collapsed[m], hand, rtol=0, atol=1e-12)


def test_q1_headline_names_every_row_not_above_even_if_unchanged():
    below = "the row is not told apart from its own group sizes"
    per_row = {"a": {"answer": run.ABOVE, "change": "kept"}, "b": {"answer": below, "change": "kept"}}
    assert run.q1_headline(per_row) == "1 of 2 rows still score above their own-shape null; not: b"
    assert run.q1_headline({"a": per_row["a"]}) == "every row still scores above its own-shape null"


def test_median_share_counts_ties_as_half():
    null = np.array([0.1, 0.2, 0.2, 0.3])
    assert run.median_share(null, 0.2) == 0.5
    assert run.median_share(null, 0.25) == 0.75
