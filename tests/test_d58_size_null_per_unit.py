"""D58 (results/h21/d58-size-null-per-unit): gate G1 on every cell, and one draw per row keeps every group's per-seed size and
overlap, scores a row equal to the mean of its unit scores, and splits a margin by the identity M_D = A + S + E."""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d58-size-null-per-unit/run.py"
spec = importlib.util.spec_from_file_location("d58_size_null_per_unit_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def pools():
    if not all((REPO / "results" / d / "routes.jsonl").exists() for d in ("h21/h21b", "savio/f2d-h27/res3", "savio/f2d-h27/res-s27-31all")):
        pytest.skip("H21b, H27 or H28 dev data not present")
    loaded, dropped = run.load_pools()
    assert dropped is None
    return loaded


def patterns_by_seed(groups: list, seed_of: dict) -> Counter:
    places: dict[str, set] = {}
    for g, axis in enumerate(groups):
        for r in axis:
            places.setdefault(r, set()).add(g)
    return Counter((seed_of[r], frozenset(p)) for r, p in places.items())


def test_gate_g1_on_every_cell(pools):
    checks = {}
    for pool in pools:
        checks |= run.gate_real(pool, run.real_rows(pool))
    assert len(checks) == 204
    assert max(checks.values()) <= run.TOL


def test_one_draw_keeps_shape_and_adds_up(pools):
    rng = np.random.default_rng(run.GENERATOR_SEED)
    for pool in pools:
        seed_of = {r["id"]: r["seed"] for r in pool["model"].routes}
        for row, runs in pool["rows"].items():
            new = run.relabelled(row, runs, pool["model"], rng)
            for stored, moved in zip(runs, new):
                assert patterns_by_seed(moved, seed_of) == patterns_by_seed(stored, seed_of)
                assert [Counter(seed_of[r] for r in a) for a in moved] == [Counter(seed_of[r] for r in a) for a in stored]
            for units in pool["cells"].values():
                scored = run.score(pool["model"], new, units)
                for m in run.METRICS:
                    assert abs(scored[m]["row"] - scored[m]["units"].mean()) < 1e-12


def test_split_identity_on_a_short_null(pools):
    pool = pools[2]
    real = run.real_rows(pool)["H27"]
    null = run.null_draws(pool, np.random.default_rng(0), draws=40)
    for row in pool["rows"]:
        for m in run.METRICS:
            want = pool["committed"]["H27"][row]["metrics"][m]
            s = run.split(real[row][m], null["H27"][row][m], want, pool["cells"]["H27"])
            assert abs(s["M_D"] - (s["A"] + s["S"] + s["E"]) - (want["real"] - s["real"])) < 1e-12
            assert abs(np.mean([v["a"] for v in s["units"].values()]) - s["A"]) < 1e-12
            assert abs(s["R"] - (s["M_D"] - s["B"])) < 1e-12


def test_fixed_words():
    assert run.unit_word(0.5, 7)["word"] == "carries the margin"
    assert run.unit_word(0.3, 7)["word"] == "holds a large part"
    assert run.unit_word(0.3, 3)["word"] == "holds a small part or none"
    assert run.unit_word(-0.3, 7)["word"] == "pulls against the margin"
    assert run.carriers({"a": 0.3, "b": 0.3, "c": 0.4})["units"] == ["c", "a"]
    assert run.carriers({"a": 0.495, "b": 0.505})["edge"]
