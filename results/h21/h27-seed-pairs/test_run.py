import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location("h27_seed_pairs_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
RES, RES3 = run.DATA / "res", run.DATA / "res3"
LOCKED_AXES = run.REPO / "results/h27/axes"
needs_data = pytest.mark.skipif(not (RES3 / "manifest.json").exists() or not LOCKED_AXES.exists(),
                                reason="H27 data not present")


def res3_inputs():
    manifest = json.loads((RES3 / "manifest.json").read_text())
    lines = (RES3 / "routes.jsonl").read_text().splitlines()
    return manifest, lines, [str(json.loads(line)["id"]) for line in lines]


@needs_data
def test_seed_cuts_keep_each_route_once():
    manifest, lines, ids = res3_inputs()
    by_seed = {s: set(np.array(ids)[run.seed_cut(manifest, lines, ids, (s,))[2]]) for s in (27, 28, 29)}
    assert sum(map(len, by_seed.values())) == len(ids) == len(set(ids)) == 589
    for seeds in run.POOLS.values():
        entries, kept_lines, keep = run.seed_cut(manifest, lines, ids, seeds)
        kept = [str(json.loads(line)["id"]) for line in kept_lines]
        assert len(kept) == len(set(kept)) == int(keep.sum())
        assert set(kept) == set().union(*(by_seed[s] for s in seeds))
        assert {run.seed_of(e) for e in entries} == set(seeds)


@needs_data
def test_seed_27_28_cut_equals_locked_pool():
    manifest, lines, ids = res3_inputs()
    _, kept_lines, _ = run.seed_cut(manifest, lines, ids, (27, 28))
    assert kept_lines == (RES / "routes.jsonl").read_text().splitlines()


def test_seed_cut_refuses_a_repeated_route():
    manifest = [{"id": "2701", "base_id": "f2d-1-s27", "seed": 27, "pair": "f2d-1"}]
    line = json.dumps({"id": "2701", "success": True})
    with pytest.raises(ValueError):
        run.seed_cut(manifest, [line, line], ["2701"], (27,))


@pytest.fixture
def few_draws(monkeypatch):
    monkeypatch.setattr(run.floor_ratio_ci, "DRAWS", 3)


@needs_data
def test_reproduces_locked_read_from_res(few_draws):
    model = run.load_model("h27", RES / "manifest.json", RES / "routes.jsonl", None)
    read = json.loads((run.REPO / "results/h27/read.json").read_text())
    floors, ratios = run.bootstrap(model, LOCKED_AXES, run.floor_ratio_ci.primary_units(model))
    assert abs(floors[0] - read["floor"]["best_size_mean"]) < run.TOLERANCE
    for row in run.ROWS:
        assert abs(ratios[row][0] - read["ratios"][row]) < run.TOLERANCE


@needs_data
def test_bootstrap_is_deterministic_and_matches_floor_ratio_ci(few_draws):
    model = run.load_model("h27", RES / "manifest.json", RES / "routes.jsonl", None)
    units = run.floor_ratio_ci.primary_units(model)
    floors, ratios = run.bootstrap(model, LOCKED_AXES, units)
    again_floors, again = run.bootstrap(model, LOCKED_AXES, units)
    _, reference = run.floor_ratio_ci.bootstrap({"res": RES, "axes": LOCKED_AXES})
    assert np.array_equal(floors, again_floors) and np.array_equal(floors, reference["floors"])
    for row in run.ROWS:
        assert np.array_equal(ratios[row], again[row]) and np.array_equal(ratios[row], reference["ratios"][row])


def paired(intervals):
    names = [f"{a} - {b}" for a, b in run.DIFFERENCES]
    return {name: {"interval": list(interval)} for name, interval in zip(names, intervals)}


@pytest.mark.parametrize("points,intervals,expected", [
    ({"s27-29": 2.6, "s28-29": 2.5}, [(0.1, 2), (0.2, 2), (-1, 1), (-1, 1), (-1, 1)], "seed 29"),
    ({"s27-29": 1.4, "s28-29": 1.5}, [(-1, 1), (-1, 1), (0.3, 2), (0.2, 2), (-1, 1)], "pool size"),
    ({"s27-29": 1.9, "s28-29": 1.8}, [(0.1, 1), (0.1, 1), (0.1, 1), (0.1, 1), (-1, 1)], "both"),
    ({"s27-29": 2.5, "s28-29": 1.5}, [(0.1, 2), (-1, 1), (-1, 1), (0.1, 2), (0.1, 2)], "not seed 29 alone"),
    ({"s27-29": 1.5, "s28-29": 1.6}, [(-1, 1)] * 5, "no clear answer"),
])
def test_reading_rules(points, intervals, expected):
    assert run.reading(points, paired(intervals)) == expected


def toy_model(pairs):
    return run.Model("toy", [{"id": f"{p}-{i}", "pair": p, "failed": False} for p in pairs for i in range(2)])


def test_on_pairs_drops_only_other_pairs_and_refuses_a_missing_one():
    model = toy_model(["f2d-1", "f2d-2-s28", "f2d-3"])
    assert [r["id"] for r in run.on_pairs(model, {"f2d-1", "f2d-2"}).routes] == ["f2d-1-0", "f2d-1-1",
                                                                                  "f2d-2-s28-0", "f2d-2-s28-1"]
    with pytest.raises(ValueError):
        run.on_pairs(model, {"f2d-1", "f2d-4"})


def test_shared_ratios_reuses_own_draws_when_nothing_is_cut():
    own = {"m23": np.arange(3.0)}
    assert run.shared_ratios(toy_model(["f2d-1", "f2d-2"]), Path("unused"), [], own, {"f2d-1", "f2d-2"}) is own


@needs_data
def test_pools_cut_to_shared_pairs_get_the_same_pair_counts_in_every_draw():
    full = run.load_model("h27", RES3 / "manifest.json", RES3 / "routes.jsonl", None)
    pools = {seeds: run.Model(str(seeds), [r for r in full.routes if r["seed"] in seeds])
             for seeds in ((27, 28), (28, 29))}
    pairs = {seeds: {run.pair_key(r) for r in m.routes} for seeds, m in pools.items()}
    shared = pairs[(27, 28)] & pairs[(28, 29)]
    assert pairs[(27, 28)] - shared == {"f2d-59"} and pairs[(28, 29)] == shared
    counts = {}
    for seeds, model in pools.items():
        cut = run.on_pairs(model, shared)
        weights = run.build_pool({"p": cut}, 50, 0).weights["p"]
        counts[seeds] = {run.pair_key(r): tuple(weights[:, i]) for i, r in enumerate(cut.routes)}
    assert counts[(27, 28)] == counts[(28, 29)]
