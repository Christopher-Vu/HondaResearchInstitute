"""Code audit r52 (results/h21/code-audit-20261226-r52): the recount's gate G1. Rebuilt with no shuffle, every real row point
(both metrics) and every real per-unit rank-averaged score equals the studies' committed one within 1e-4 on all five cells
(204 values), and the gate refuses a row whose groups are out of order. One shuffled draw keeps every per-seed shape."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RECOUNT = REPO / "results/h21/code-audit-20261226-r52/recount.py"
spec = importlib.util.spec_from_file_location("code_audit_r52_recount", RECOUNT)
recount = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = recount
spec.loader.exec_module(recount)


@pytest.fixture(scope="module")
def pools():
    if not all((REPO / "results" / d / "routes.jsonl").exists() for d in ("h21/h21b", "savio/f2d-h27/res3", "savio/f2d-h27/res-s27-31all")):
        pytest.skip("H21b, H27 or H28 dev data not present")
    return [recount.pool_h28(), recount.pool_h21b(), recount.pool_h27(True), recount.pool_h27(False)]


@pytest.fixture(scope="module")
def committed():
    return recount.committed()


def test_gate_g1_passes_on_every_cell(pools, committed):
    checks = {}
    for pool in pools:
        checks |= recount.run_pool(pool, np.random.default_rng(0), 0, committed)["g1"]
    assert len(checks) == 204
    assert max(checks.values()) <= recount.GATE_TOL


def test_gate_g1_refuses_groups_out_of_order(pools, committed):
    pool = pools[2]
    [run] = pool["rows"]["m23"]
    swapped = {**pool, "rows": {"m23": [[run[1], run[0], *run[2:]]]}}
    got = recount.run_pool(swapped, np.random.default_rng(0), 0, committed)["g1"]
    assert max(got.values()) > recount.GATE_TOL


def test_one_draw_keeps_every_shape(pools, committed):
    for pool in pools:
        got = recount.run_pool(pool, np.random.default_rng(52), 1, committed)
        assert all(v == "1 of 1" for v in got["shape_kept"].values())
