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
