"""Code audit r54's independent D60 recount (results/h21/code-audit-20261227-r54/recount.py): its gate (D60's protocol gates 1
to 3: layout, real points at the identity, every committed lead interval on the locked bootstrap's own 2,000 draws) passes on
all three pools and refuses a row that is not the stored one."""
import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_r54", REPO / "results/h21/code-audit-20261227-r54/recount.py")
r54 = importlib.util.module_from_spec(spec)
sys.modules["recount_r54"] = r54
spec.loader.exec_module(r54)
NOT_IN_GIT = {"h21b": "h21/h21b", "three_seed": "savio/f2d-h27/res3"}


def needs(pool):
    missing = pool in NOT_IN_GIT and not (REPO / "results" / NOT_IN_GIT[pool] / "routes.jsonl").exists()
    return pytest.mark.skipif(missing, reason=f"{pool} dev data not present")


def real(pool, rows):
    return {row: {lv: {m: x[0] for m, x in r54.score_labels(r, r.class_of[None, :], pool, lv).items()} for lv in r54.LEVELS}
            for row, r in rows.items()}


@pytest.fixture(scope="module", params=[pytest.param(p, marks=needs(p)) for p in ("h21b", "two_seed", "three_seed")])
def loaded(request):
    pool, rows = r54.load(request.param)
    return pool, rows, real(pool, rows)


def test_gate_reproduces_every_committed_lead_interval(loaded):
    pool, _, scores = loaded
    checked = r54.gate(pool, scores)
    values, leads = {"h21b": (51, 13), "two_seed": (27, 5), "three_seed": (39, 9)}[pool.name]
    assert (checked["values_checked"], checked["lead_intervals"]) == (values, leads)
    assert checked["largest_difference"] <= r54.TOL


def test_gate_refuses_a_row_that_is_not_the_stored_one(loaded):
    pool, _, scores = loaded
    with pytest.raises(r54.GateFailed, match="m23"):
        r54.gate(pool, scores | {"m23": scores["B3_infraction"]})
