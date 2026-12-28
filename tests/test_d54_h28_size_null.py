"""D54 (results/h21/d54-h28-size-null): the gate, and that one relabelling keeps every group's size on every seed."""
import importlib.util
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d54-h28-size-null/run.py"
spec = importlib.util.spec_from_file_location("d54_h28_size_null_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    return run.d52.load_pool()


def sizes_by_seed(groups: list, seed_of: dict) -> list[Counter]:
    return [Counter(seed_of[r] for r in axis) for axis in groups]


def test_gate_passes(loaded):
    checked = run.gate(*loaded)
    assert checked["largest_difference"] <= run.TOL
    assert round(checked["lead"]["delta"], 4) == 0.0208
    assert [round(x, 4) for x in checked["lead"]["interval"]] == [-0.0270, 0.0618]
    assert round(checked["caption"]["rank_averaged"], 4) == 0.1675


def test_unshuffled_keeps_the_stored_groups(loaded):
    model, runs, _ = loaded
    for stored, kept in zip(runs["caption"], run.relabel(runs["caption"], model)):
        assert [set(a) for a in stored] == [set(a) for a in kept]


def test_one_relabelling_keeps_every_size_on_every_seed(loaded):
    model, runs, _ = loaded
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    failing = {r["id"] for r in model.routes if r["failed"]}
    shuffled = run.relabel(runs["caption"], model, np.random.default_rng(run.GENERATOR_SEED))
    for stored, new in zip(runs["caption"], shuffled):
        assert len(new) == len(stored)
        assert sizes_by_seed(new, seed_of) == sizes_by_seed(stored, seed_of)
        members = [r for axis in new for r in axis]
        assert len(members) == len(set(members)) and set(members) <= failing
        left_out = Counter(seed_of[r] for r in failing - set(members))
        assert left_out == Counter(seed_of[r] for r in failing - {r for axis in stored for r in axis})
        assert [set(a) for a in new] != [set(a) for a in stored]
