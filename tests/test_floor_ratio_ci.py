"""Weighted random floor of results/h21/floor-ratio-ci/run.py against the scorer and chance.py it must match."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/floor-ratio-ci/run.py"
spec = importlib.util.spec_from_file_location("floor_ratio_ci", SCRIPT)
ci = importlib.util.module_from_spec(spec)
sys.modules["floor_ratio_ci"] = ci
spec.loader.exec_module(ci)
from chance import random_floor_scores  # noqa: E402  (put on the path by run.py)
from score_views import run_unit_scores  # noqa: E402


def hand_pool(n=60, units=3, seed=0):
    rng = np.random.default_rng(seed)
    gaps = np.zeros((units, n), dtype=bool)
    for u in range(units):
        gaps[u, rng.choice(n, size=6 + 2 * u, replace=False)] = True
    return gaps, rng


def test_unit_weights_reproduce_chance_null2_exactly():
    gaps, _ = hand_pool()
    rng = np.random.default_rng(0)
    order = np.stack([rng.permutation(gaps.shape[1]) for _ in range(50)])
    for size in (1, 3, 6):
        expected = random_floor_scores(gaps, size, 50, 0)
        got = ci.random_axes_scores(order, size, gaps, np.ones(gaps.shape[1]))
        assert got == pytest.approx(expected, abs=1e-12)


def test_pair_weights_match_the_scorers_weighted_jaccard():
    gaps, rng = hand_pool(seed=1)
    weights = rng.integers(1, 4, size=gaps.shape[1]).astype(float)
    order = np.stack([rng.permutation(gaps.shape[1]) for _ in range(5)])
    size = 4
    got = ci.random_axes_scores(order, size, gaps, weights)
    for d in range(5):
        axes = np.zeros((10, gaps.shape[1]), dtype=bool)
        axes[np.repeat(np.arange(10), size), order[d, :10 * size]] = True
        expected = run_unit_scores(axes, gaps, weights[None])["rank_averaged"].mean()
        assert got[d] == pytest.approx(expected, abs=1e-12)


def test_absent_routes_are_never_drawn_into_the_floor():
    gaps, _ = hand_pool()
    weights = np.ones(gaps.shape[1])
    weights[::2] = 0
    floor = ci.weighted_floor(gaps, weights, np.random.default_rng(0))
    same = ci.weighted_floor(gaps[:, 1::2], np.ones(gaps.shape[1] // 2), np.random.default_rng(0))
    assert floor == same


def test_resampled_cache_repeats_each_route_as_often_as_its_pair_was_drawn():
    model = ci.Model("p", [{"id": r, "pair": p} for r, p in (("a", "x-s27"), ("b", "x-s28"), ("c", "y-s27"))])
    rows = ci.resampled_rows(["c", "a", "b"], model, np.array([2.0, 2.0, 0.0]))
    assert rows.tolist() == [1, 1, 2, 2]
    with pytest.raises(ValueError):
        ci.resampled_rows(["a", "z"], model, np.ones(3))


def test_one_draw_pool_scores_a_draw_as_the_full_bootstrap_does(tmp_path):
    rng = np.random.default_rng(2)
    routes = [{"id": f"r{i}", "pair": f"f2d-{i // 2}-s{27 + i % 2}", "failed": bool(rng.random() < 0.6),
               "role": "pilot_slice", "practice_gaps": [g for g in ("g1", "g2") if rng.random() < 0.5]}
              for i in range(40)]
    model = ci.Model("p", routes)
    axes = [{"name": str(k), "rollouts": [r["id"] for r in routes if r["failed"]][k::3]} for k in range(3)]
    (tmp_path / "a.json").write_text(json.dumps({"axes": axes}))
    pool = ci.build_pool({"p": model}, 5, 0)
    full = ci.pooled_row(pool, {"p": tmp_path / "a.json"}, {"p": ["g1", "g2"]})["rank_averaged"]
    for b in range(6):
        one = ci.pooled_row(ci.one_draw_pool(model, pool.weights["p"][b]), {"p": tmp_path / "a.json"},
                            {"p": ["g1", "g2"]})["rank_averaged"]
        assert one[0] == pytest.approx(full[b], abs=1e-12)
