"""D55 (results/h21/d55-h28-rival-size-null): the gate, that one relabelling keeps every group's size and overlap on every
seed, and that on disjoint groups the class rule is D54's own relabelling."""
import importlib.util
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d55-h28-rival-size-null/run.py"
spec = importlib.util.spec_from_file_location("d55_h28_rival_size_null_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    return run.d54.d52.load_pool()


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
    assert round(checked["rows"]["B3_behaviour"]["rank_averaged"], 4) == 0.1467
    assert round(checked["rows"]["B3_infraction"]["rank_averaged"], 4) == 0.1677


@pytest.mark.parametrize("row", run.RIVALS)
def test_one_relabelling_keeps_every_size_and_overlap_on_every_seed(loaded, row):
    model, runs, _ = loaded
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    failing = {r["id"] for r in model.routes if r["failed"]}
    stored = runs[row][0]
    new = run.relabel(stored, model, np.random.default_rng(run.GENERATOR_SEED))
    assert len(new) == len(stored)
    assert [Counter(seed_of[r] for r in a) for a in new] == [Counter(seed_of[r] for r in a) for a in stored]
    assert patterns_by_seed(new, seed_of) == patterns_by_seed(stored, seed_of)
    assert all(len(a) == len(set(a)) and set(a) <= failing for a in new)
    assert len({frozenset(a) for a in new}) == len({frozenset(a) for a in stored})
    assert [set(a) for a in new] != [set(a) for a in stored]


def test_class_rule_is_d54_on_disjoint_groups(loaded):
    model, runs, _ = loaded
    ours = np.random.default_rng(run.d54.GENERATOR_SEED)
    theirs = run.d54.relabel(runs["caption"], model, np.random.default_rng(run.d54.GENERATOR_SEED))
    for stored, expected in zip(runs["caption"], theirs):
        assert [set(a) for a in run.relabel(stored, model, ours)] == [set(a) for a in expected]
