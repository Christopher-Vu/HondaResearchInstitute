"""Best-of-N resampling, null draws, pooling, the scorer and the reading rule (protocol.md)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location("best_of_n_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
from score_views import build_pool, load_model, pooled_row  # noqa: E402  (on sys.path once run.py is loaded)

M15 = run.H21B / "axes/m15-source.json"


@pytest.mark.parametrize("n", [1, 5, 53, 300])
def test_resampled_best_of_n_matches_closed_form(n):
    single = np.arange(1000) / 1000
    resamples = 200_000
    maxima = run.resampled_maxima(single, n, resamples, [9, n])
    for x in (0.5, 0.9, 0.99, 0.995, 0.999):
        p = np.mean(single >= x)
        closed = 1 - (1 - p) ** n
        assert run.closed_form_tail(single, x, n) == pytest.approx(closed)
        se = np.sqrt(closed * (1 - closed) / resamples)
        assert abs(np.mean(maxima >= x) - closed) <= 4 * se + 1e-12
    for q in (0.5, 0.9, 0.95):
        resampled = np.quantile(maxima, q, method="inverted_cdf")
        assert abs(resampled - run.closed_form_quantile(single, q, n)) <= 0.001 + 1e-12


def toy_space(n_routes=40, n_failing=30, dims=6):
    space = run.Space.__new__(run.Space)
    space.ids = [f"r{i}" for i in range(n_routes)]
    space.failing = np.arange(n_routes) < n_failing
    space.points = np.random.default_rng(0).standard_normal((n_routes, dims))
    return space


def toy_nulls():
    space = toy_space()
    failing_ids = sorted(np.array(space.ids)[space.failing].tolist())
    source = space.ward_axes(space.points)
    second = [set(failing_ids[:25]), set(failing_ids[25:]), set(failing_ids[:3])]
    return run.Nulls(source, second, failing_ids, space)


def test_null_draws_are_deterministic():
    nulls = toy_nulls()
    for draw in (nulls.draw_a, nulls.draw_b):
        assert draw(7) == draw(7)
        assert draw(7) != draw(8)
    assert nulls.projection(3)[0] in run.PROJECTION_DIMS
    assert np.array_equal(nulls.projection(3)[1], nulls.projection(3)[1])


def test_null_a_keeps_m15_size_profile_and_nesting():
    source = run.axis_sets(M15)
    failing_ids = sorted(source[0] | source[1])
    assert len(failing_ids) == 174
    overlaps = np.array([[len(a & b) for b in source] for a in source])
    for d in range(5):
        permutation = np.random.default_rng([1, d]).permutation(len(failing_ids))
        relabelled = run.relabel(source, failing_ids, permutation)
        assert [len(a) for a in relabelled] == [len(a) for a in source]
        assert np.array_equal(np.array([[len(a & b) for b in relabelled] for a in relabelled]), overlaps)
        assert set().union(*relabelled) == set(failing_ids)
        assert relabelled != source


def test_null_b_partitions_cover_failing_routes_only():
    nulls = toy_nulls()
    _, matrix = nulls.projection(0)
    axes = nulls.space.ward_axes(nulls.space.points @ matrix)
    failing = set(nulls.failing_ids)
    assert len(axes) == run.BUDGET and all(a <= failing for a in axes)
    assert axes[0] | axes[1] == failing and not axes[0] & axes[1]


def test_pool_source_first_order_overlap_and_budget():
    source = [{"a", "b", "c", "d", "e"}, {"f"}]
    second = [{"a", "b", "c", "d"}, {"g"}, {"h"}]
    assert run.pool_source_first(source, second) == [{"a", "b", "c", "d", "e"}, {"f"}, {"g"}, {"h"}]
    many = [{f"s{i}"} for i in range(10)]
    pooled = run.pool_source_first(many, [{f"t{i}"} for i in range(10)])
    assert len(pooled) == 10 and pooled[0] == {"s0"} and pooled[1] == {"t0"}


def test_identity_relabelling_pools_to_m23():
    source = run.axis_sets(M15)
    failing_ids = sorted(source[0] | source[1])
    relabelled = run.relabel(source, failing_ids, np.arange(len(failing_ids)))
    pooled = run.pool_source_first(relabelled, run.axis_sets(run.H21B / "axes/route-L8.json"))
    assert pooled == run.axis_sets(run.H21B / "axes/m23.json")


def test_scorer_equals_score_views_on_bootstrap_draws():
    model = load_model("h21b", run.H21B / "manifest.json", run.H21B / "routes.jsonl", None)
    pool = build_pool({"h21b": model}, 30, 0)
    scorer = run.PairScorer(model, run.UNITS, pool.weights["h21b"])
    paths = [run.H21B / f"axes/{stem}.json" for stem in ("m23", "b3_behaviour", "j09")]
    ra, top = scorer.score_axes([run.axis_sets(p) for p in paths])
    for i, path in enumerate(paths):
        reference = pooled_row(pool, {"h21b": path}, {"h21b": run.UNITS})
        assert np.max(np.abs(ra[i] - reference["rank_averaged"])) < 1e-12
        assert np.max(np.abs(top[i] - reference["top10"])) < 1e-12


def mc(q50, q95, n=300):
    return {"mc": {(n, 0.5): q50, (n, 0.95): q95}}


def test_reading_rule():
    a, b = mc([0.10, 0.12], [0.15, 0.20]), mc([0.20, 0.22], [0.25, 0.30])
    assert run.reading(0.31, {"A": a, "B": b}, 300) == "unusual"
    assert run.reading(0.29, {"A": a, "B": b}, 300) == "inconclusive"
    assert run.reading(0.19, {"A": a, "B": b}, 300) == "ordinary"
    assert run.reading(0.21, {"A": a, "B": b}, 300) == "inconclusive"


def test_family_parser_reads_score_cell_and_breaks_ties_to_lower_id():
    text = "\n".join([
        "### Exploratory, H21b pool, laptop j50+ (2026-12-09), toy family, rows written before any score",
        "| j50 | 2026-12-09 | H21b | mechanism \\| rank-averaged 0.999 quoted | 0.300 (0.1 / 0.2 / 0.3); rank-averaged 0.200 | x |",
        "| j51 | 2026-12-09 | H21b | mechanism | 0.310 (0.1 / 0.2 / 0.3); rank-averaged 0.200 | x |",
        "| j52 | 2026-12-09 | H21b | mechanism | not scored | not scored | x |",
        "### Exploratory, H21b pool, laptop j30+ (2026-12-01), before j40",
        "| j30 | 2026-12-01 | H21b | mechanism | 0.400 (0.1 / 0.2 / 0.3); rank-averaged 0.300 | x |",
    ])
    (family,) = run.family_bests(text)
    assert family["family"] == "j50+" and family["title"] == "toy family" and family["tried"] == ["j50", "j51"]
    assert family["best"] == {"id": "j50", "line": 2, "rank_averaged": 0.2, "top10": 0.3}
