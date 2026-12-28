"""D60 (results/h21/d60-margin-d-interval): the gate at the identity resample on every pool, one outer draw recounted by hand
from plain sets and pair counts at both levels, and the fixed words."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d60-margin-d-interval/run.py"
spec = importlib.util.spec_from_file_location("d60_margin_d_interval_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
views = run.views
SMALL_INNER = 400
NOT_IN_GIT = {"h21b": "h21/h21b", "three_seed": "savio/f2d-h27/res3"}


def needs(pool):
    missing = pool in NOT_IN_GIT and not (REPO / "results" / NOT_IN_GIT[pool] / "routes.jsonl").exists()
    return pytest.mark.skipif(missing, reason=f"{pool} dev data not present")


@pytest.fixture(scope="module", params=[pytest.param(p, marks=needs(p)) for p in run.POOLS])
def pool(request):
    model, runs, units, levels = run.load(request.param)
    return request.param, model, runs, units, levels


def test_gate_fixed_parts(pool):
    name, model, runs, units, levels = pool
    checked = run.gate_fixed(name, run.real_scores(runs, levels))
    assert checked["largest_difference"] <= run.TOL
    assert checked["lead_intervals_checked"] == {"h21b": 13, "two_seed": 5, "three_seed": 9}[name]


def test_identity_d_within_monte_carlo_error(pool):
    """Gate 4 with a small inner count: the band widens with 1/N, and the committed d sits within 4 standard errors."""
    name, model, runs, units, levels = pool
    rng = np.random.default_rng(run.GENERATOR_SEED)
    nulls = {row: run.null_summaries(model, r, levels, rng, SMALL_INNER) for row, r in runs.items()}
    run.median_gate(name, nulls, SMALL_INNER)
    real = run.real_scores(runs, levels)
    points = run.committed_points(name)
    for lv in run.LEVELS:
        for m in run.METRICS:
            by_row = {row: nulls[row][lv][m] for row in run.ROWS}
            committed = {row: points[(lv, m, row)] for row in run.ROWS}
            for rival in run.RIVALS:
                cell = run.contrast_cell({row: real[lv][m][row] for row in run.ROWS}, by_row, rival, committed, SMALL_INNER)
                identity = cell["identity"]
                assert abs(identity["difference"]) <= 4 * identity["se"] + 1e-12, (lv, m, rival, identity)


def weighted_jaccard(a: frozenset, b: frozenset, weight: dict) -> float:
    union = sum(weight[i] for i in a | b)
    return sum(weight[i] for i in a & b) / union if union else 0.0


def by_hand(model, groups: list, unit: str, counts: dict, collapsed: bool) -> dict[str, float]:
    """Plain sets: items (pair, role) under the any-copy rule or route ids; each weighs its pair's draw count."""
    item = {r["id"]: (views.pair_key(r), r["role"]) if collapsed else r["id"] for r in model.routes}
    weight = {item[r["id"]]: counts[views.pair_key(r)] for r in model.routes}
    axes = []
    for group in groups:
        mapped = frozenset(item[r] for r in group)
        if mapped and mapped not in axes and len(axes) < 10:
            axes.append(mapped)
    gap = frozenset(item[r] for r in model.failing_slice(unit))
    best, running = 0.0, []
    for k in range(10):
        if k < len(axes):
            best = max(best, weighted_jaccard(axes[k], gap, weight))
        running.append(best)
    return {"rank_averaged": sum(running) / 10, "top10": running[-1]}


def test_one_outer_draw_by_hand(pool):
    name, model, runs, units, levels = pool
    draw = 1
    pairs = sorted({views.pair_key(r) for r in model.routes})
    picks = np.random.default_rng(run.OUTER_SEED).integers(0, len(pairs), size=(run.OUTER_DRAWS, len(pairs)))
    counts = dict(zip(pairs, np.bincount(picks[draw - 1], minlength=len(pairs)).tolist()))
    rng = np.random.default_rng(0)
    for row, stored in runs.items():
        relabelled = run.d55.relabel(stored, model, rng)
        for groups in (stored, relabelled):
            for lv, level in levels.items():
                scored = level.scores(groups)
                for m in run.METRICS:
                    hand = np.mean([by_hand(model, groups, u, counts, lv == "any")[m] for u in units])
                    assert abs(scored[m][draw] - hand) < 1e-12, (name, row, lv, m)


def test_words():
    assert run.zero_word([0.001, 0.2]) == "above 0"
    assert run.zero_word([-0.2, -0.001]) == "below 0"
    assert run.zero_word([-0.001, 0.2]) == "interval includes 0"
    assert run.on_edge([-0.001, 0.2], [0.001, 0.01]) and not run.on_edge([-0.01, 0.2], [0.001, 0.01])
    assert run.width_word(1.1) == "wider than the lead's interval"
    assert run.width_word(0.9) == "narrower than the lead's interval"
    assert run.width_word(1.0) == "about as wide as the lead's interval"
    assert run.order_ranks(10_000, 0.5) == (4902, 5098)
    assert run.order_ranks(2000, 0.025) == (36, 64)
