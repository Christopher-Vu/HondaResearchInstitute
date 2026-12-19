"""results/h21/h27-three-seed-sens/run.py: the full pool reproduces D27, folds drop one seed, and the stability rule."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-sens/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_sens", SCRIPT)
sens = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_sens"] = sens
spec.loader.exec_module(sens)
HAVE_DATA = (sens.POOL["res"] / "routes.jsonl").exists() and sens.POOL["read"].exists()


@pytest.fixture(scope="module")
def model():
    return sens.full_model()


@pytest.mark.skipif(not HAVE_DATA, reason="H27 dev data not present")
def test_full_pool_reproduces_d27(model):
    cell = sens.score_cell(model, sens.primary_units(model), sens.stored_rows())
    assert sens.mismatches(sens.comparable(cell), sens.from_read(json.loads(sens.POOL["read"].read_text()))) == []
    rows = cell["rows"]
    # D27 report, Part B table and Answer: 0.234 / 0.149, ratios 2.78 / 1.77, +0.085 [-0.041, +0.157].
    assert (round(rows["m23"]["score"], 3), round(rows["B3_behaviour"]["score"], 3)) == (0.234, 0.149)
    assert (round(rows["m23"]["ratio"], 2), round(rows["B3_behaviour"]["ratio"], 2)) == (2.78, 1.77)
    delta = rows["m23"]["minus_B3_behaviour"]
    assert [round(delta["delta"], 3)] + [round(x, 3) for x in delta["interval"]] == [0.085, -0.041, 0.157]


@pytest.mark.skipif(not HAVE_DATA, reason="H27 dev data not present")
@pytest.mark.parametrize("dropped", sens.SEEDS)
def test_fold_drops_exactly_one_seed(model, dropped):
    fold = sens.fold_model(model, dropped)
    seeds = {sens.d15.seed_of(r) for r in fold.routes}
    assert seeds == set(sens.SEEDS) - {dropped}
    assert len(fold.routes) == len(model.routes) - sum(sens.d15.seed_of(r) == dropped for r in model.routes)


def mark(delta, interval, ratio):
    return sens.marks({"m23": {"ratio": ratio, "minus_B3_behaviour": {"delta": delta, "interval": interval}},
                       "B3_behaviour": {"ratio": 1.5}})


def test_marks_against_the_base_reading():
    base = mark(0.085, [-0.041, 0.157], 2.78)
    assert (base["R1_point_above"], base["R2_interval"], base["R3_ratio_at_least_held"]) == (True, "includes", True)
    assert sens.broken(base) == []
    assert sens.broken(mark(-0.01, [-0.1, 0.05], 2.0)) == ["R1: m23 not above B3-behaviour at the point"]
    assert sens.broken(mark(0.08, [0.01, 0.15], 2.0)) == ["R2: interval above 0"]
    assert sens.broken(mark(0.08, [-0.05, 0.15], 1.69)) == ["R3: ratio below 1.7"]
    assert sens.broken(mark(0.08, [-0.05, 0.15], 1.7)) == []
    assert mark(0.08, [0.001, 0.15], 2.0)["R2_interval"] == "edge"


def test_family_label_rule():
    keeps, edge = mark(0.08, [-0.05, 0.15], 2.0), mark(0.08, [0.002, 0.15], 2.0)
    assert sens.family_label({"a": keeps, "b": keeps})["label"] == "stable"
    assert sens.family_label({"a": keeps, "b": edge}) == {"label": "no reading", "broken": {}, "edge": ["b"]}
    low = mark(0.08, [-0.05, 0.15], 1.44)
    out = sens.family_label({"a": low, "b": edge})
    assert out["label"] == "not stable" and out["broken"] == {"a": ["R3: ratio below 1.7"]}
