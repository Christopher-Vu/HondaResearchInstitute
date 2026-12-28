"""D56 (results/h21/d56-h21b-size-null): the gate, the seed rule, and that one shuffled relabelling keeps every group's size
and every overlap on every seed for each H21b row."""
import importlib.util
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

RUN = Path(__file__).resolve().parents[1] / "results/h21/d56-h21b-size-null/run.py"
spec = importlib.util.spec_from_file_location("d56_h21b_size_null_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def loaded():
    if not (run.H21B / "routes.jsonl").exists():
        pytest.skip("H21b dev data not present")
    return run.load()


def patterns_by_seed(groups: list, seed_of: dict) -> Counter:
    """How many routes of each seed carry each set of group places: sizes and every overlap at once."""
    places: dict[str, set] = {}
    for g, axis in enumerate(groups):
        for r in axis:
            places.setdefault(r, set()).add(g)
    return Counter((seed_of[r], frozenset(p)) for r, p in places.items())


def test_gate_passes(loaded):
    checked = run.gate(*loaded)
    assert checked["largest_difference"] <= run.TOL
    assert round(checked["rows"]["m23"]["named"]["top10"], 3) == 0.395
    assert round(checked["rows"]["B3_behaviour"]["named"]["top10"], 3) == 0.152


def test_seed_rule(loaded):
    model, _, _ = loaded
    assert Counter(r["seed"] for r in model.routes) == {24: 200, 25: 198, 26: 195}
    assert Counter(r["seed"] for r in model.routes if r["failed"]) == {24: 52, 25: 56, 26: 66}


@pytest.mark.parametrize("row", list(run.ROWS))
def test_one_relabelling_keeps_every_size_and_overlap_on_every_seed(loaded, row):
    model, runs, _ = loaded
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    failing = {r["id"] for r in model.routes if r["failed"]}
    stored = runs[row][0]
    new = run.d55.relabel(stored, model, np.random.default_rng(run.GENERATOR_SEED))
    assert len(new) == len(stored)
    assert [Counter(seed_of[r] for r in a) for a in new] == [Counter(seed_of[r] for r in a) for a in stored]
    assert patterns_by_seed(new, seed_of) == patterns_by_seed(stored, seed_of)
    assert all(len(a) == len(set(a)) and set(a) <= failing for a in new)
    assert len({frozenset(a) for a in new}) == len({frozenset(a) for a in stored})
    assert [set(a) for a in new] != [set(a) for a in stored]
