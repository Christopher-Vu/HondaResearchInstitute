"""Code audit r53's independent D59 recount (results/h21/code-audit-20261227-r53/recount.py): its gate (D59's protocol gates 1
to 3: layout, collapsing off reproduces D56 and D57, the any-copy points equal D26's) passes on all three pools and refuses a
row that is not the stored one; under the any-copy rule one pair's seed copies make one item."""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_r53", REPO / "results/h21/code-audit-20261227-r53/recount.py")
r53 = importlib.util.module_from_spec(spec)
sys.modules["recount_r53"] = r53
spec.loader.exec_module(r53)
NOT_IN_GIT = {"h21b": "h21/h21b", "three_seed": "savio/f2d-h27/res3"}


def needs(pool):
    missing = pool in NOT_IN_GIT and not (REPO / "results" / NOT_IN_GIT[pool] / "routes.jsonl").exists()
    return pytest.mark.skipif(missing, reason=f"{pool} dev data not present")


def real(pool, rows):
    return {row: r53.score_labels(r, r.class_of[None, :], pool) for row, r in rows.items()}


@pytest.mark.parametrize("name, values, d26_points", [
    pytest.param(*case, marks=needs(case[0])) for case in (("h21b", 175, 20), ("two_seed", 63, 0), ("three_seed", 109, 10))])
def test_gate_passes_on_every_pool(name, values, d26_points):
    pool, rows = r53.load(name)
    checked = r53.gate(pool, rows, real(pool, rows))
    assert checked["values_checked"] == values and checked["d26_points"] == d26_points
    assert checked["largest_difference"] <= r53.TOL


@needs("h21b")
def test_gate_refuses_a_row_that_is_not_the_stored_one():
    pool, rows = r53.load("h21b")
    scores = real(pool, rows)
    with pytest.raises(r53.GateFailed, match="m23"):
        r53.gate(pool, rows, scores | {"m23": scores["B3_behaviour"]})


@needs("h21b")
def test_a_pairs_seed_copies_make_one_item():
    pool, _ = r53.load("h21b")
    slices = Counter(r53.Pool.key("any", r) for r in pool.failing if r["role"] == "pilot_slice")
    item = next(k for k, n in slices.items() if n == 3)
    copies = [r["id"] for r in pool.failing if r53.Pool.key("any", r) == item]
    row = r53.Row(pool, [copies, copies[:1]])
    route = r53.collapsed(row, row.class_of[None, :], pool, "route")[0].sum(axis=1)
    collapsed = r53.collapsed(row, row.class_of[None, :], pool, "any")
    assert route.tolist() == [3, 1] and collapsed[0].sum(axis=1).tolist() == [1, 1]
    assert r53.kept_groups(collapsed)[0].tolist() == [True, False]
