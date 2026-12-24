"""D48's new helpers (results/h21/d48-h28-metric-interval/run.py): top-k by budget, the cluster keys, the two-stage and
jackknife weights, and the side-of-zero rule."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d48_h28_metric_interval", REPO / "results/h21/d48-h28-metric-interval/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules["d48_h28_metric_interval"] = run
spec.loader.exec_module(run)
views = run.views


def toy_model():
    routes = []
    for pair in range(4):
        for seed in (27, 28, 29):
            for role in ("pilot_slice", "pilot_neighbourhood"):
                gap = ["A"] if pair < 2 else ["B"]
                routes.append({"id": f"{pair}{seed}{role[6]}", "pair": f"f2d-{pair}-s{seed}", "seed": seed, "role": role,
                               "failed": role == "pilot_slice" and (pair + seed) % 2 == 0,
                               "practice_gaps": gap if role == "pilot_slice" else [],
                               "neighbourhood_of": gap if role == "pilot_neighbourhood" else []})
    return views.Model("toy", routes)


def brute_top_k(axes, gap, k):
    kept = views.first_distinct([frozenset(a) for a in axes])[:k]
    return max([views.jaccard(a, gap) for a in kept], default=0.0)


def test_top_k_is_the_best_match_among_the_first_k_distinct_groups():
    model = toy_model()
    ids = model.ids
    runs = [[ids[0:3], ids[0:3], ids[6:9], ids[12:20], ids[1:2], ids[18:24]], [ids[12:14]]]
    weights = np.ones((1, len(ids)))
    got = run.unit_scores(model, weights, runs, ["A", "B"])
    for r, axes in enumerate(runs):
        for u, unit in enumerate(["A", "B"]):
            gap = model.failing_slice(unit)
            for metric, k in (("top1", 1), ("top5", 5), ("top10", 10)):
                assert got[metric][r, u, 0] == pytest.approx(brute_top_k(axes, gap, k))
            expected = views.rank_averaged_best_match(views.first_distinct([frozenset(a) for a in axes]), gap)
            assert got["rank_averaged"][r, u, 0] == pytest.approx(expected)


def test_pair_and_seed_clusters_move_one_seed_copy_together():
    model = toy_model()
    weights = run.h27.build_pool({"t": run.cluster_keyed(model, run.pair_and_seed)}, 200, 0).weights["t"]
    copies = [run.pair_and_seed(r) for r in model.routes]
    assert len(set(copies)) == 12 and copies[0] == "f2d-0|27"
    for copy in set(copies):
        columns = [i for i, c in enumerate(copies) if c == copy]
        assert (weights[:, columns] == weights[:, [columns[0]]]).all()
    same_pair = [i for i, r in enumerate(model.routes) if views.pair_key(r) == "f2d-0"]
    assert not (weights[:, same_pair] == weights[:, [same_pair[0]]]).all()


def test_two_stage_weights_resample_seed_copies_within_each_drawn_pair():
    model = toy_model()
    first = run.h27.build_pool({"t": model}, 300, 0).weights["t"]
    out = run.two_stage_weights(model, first, np.random.default_rng([48, 0]))
    again = run.two_stage_weights(model, first, np.random.default_rng([48, 0]))
    assert (out == again).all() and (out[0] == 1).all()
    pairs = [views.pair_key(r) for r in model.routes]
    for pair in set(pairs):
        columns = [i for i, p in enumerate(pairs) if p == pair]
        per_copy = {}
        for i in columns:
            per_copy.setdefault(model.routes[i]["seed"], []).append(i)
        for members in per_copy.values():
            assert (out[:, members] == out[:, [members[0]]]).all()
        copy_sum = sum(out[1:, members[0]] for members in per_copy.values())
        assert (copy_sum == first[1:, columns[0]] * len(per_copy)).all()
        assert (out[1:, columns][first[1:, columns[0]] == 0] == 0).all()


def test_leave_one_pair_out_drops_exactly_one_pair_with_all_its_seeds():
    model = toy_model()
    jack = run.leave_one_pair_out(model)
    pairs = [views.pair_key(r) for r in model.routes]
    assert jack.shape == (4, len(model.routes))
    for row, removed in zip(jack, sorted(set(pairs))):
        assert all((w == 0) == (p == removed) for w, p in zip(row, pairs))


def test_sides_rest_on_the_deciding_ends():
    assert [run.rests_on(run.d46.word(i)) for i in ([0.01, 0.2], [-0.2, -0.01], [-0.1, 0.1])] == [[0], [1], [0, 1]]


@pytest.mark.skipif(not (run.POOLS["P2"]["res"] / "routes.jsonl").exists(), reason="H28 dev data not present")
def test_rank_averaged_is_the_mean_of_top_1_to_10_on_real_groups():
    pool = run.POOLS["P2"]
    model = run.d46.load(pool)
    units = run.json.loads((run.H28 / "read-s30-31.json").read_text())["primary_units"]
    weights = np.ones((1, len(model.ids)))
    for name, runs in run.row_runs(pool).items():
        index = {r: i for i, r in enumerate(model.ids)}
        gaps = views.membership([model.failing_slice(g) for g in units], index)
        locked = run.unit_scores(model, weights, runs, units)["rank_averaged"]
        for r, axes in enumerate(runs):
            kept = [frozenset(x for x in axis if x in index) for axis in axes]
            top = [views.run_unit_scores(views.membership(views.first_distinct(kept, k), index), gaps, weights)["top10"]
                   for k in range(1, 11)]
            assert np.allclose(np.mean(top, axis=0), locked[r], atol=1e-12), name
