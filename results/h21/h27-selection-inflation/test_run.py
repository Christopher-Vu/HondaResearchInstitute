import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402


@pytest.fixture(scope="module")
def h27():
    return run.h27_pool()


def test_h27_full_pool_reproduces_read3(h27):
    gate = run.h27_gate(*h27)
    assert {"m23", "m40", "j09", "B3-behaviour", "B3-infraction"} <= set(gate)


def test_candidates_fixed_by_rule(h27):
    _, _, rows, _ = h27
    assert sorted(rows) == ["img-mean-allseq", "j09", "m15-source", "m23", "m39-source", "m40", "query-mean",
                            "route-L20", "route-L8"]


def test_fold_equals_inflation_fold_on_h21b():
    model, primary, rows, baselines = run.h21b_pool(["m23", "m40", "j09", "route-L8", "query-mean"])
    for held in run.H21B_SEEDS:
        assert run.fold(model, primary, rows, baselines, held, run.H21B_SEEDS) == \
            run.inflation.fold(model, primary, rows, baselines, held)


def test_reading_and_agreement_rules():
    assert run.reading([0.041, -0.059, 0.010]) == "no conclusion"
    assert run.reading([0.01, -0.02, 0.0]) == "near 0"
    assert run.reading([0.021, 0.05, 0.03]) == "clearly above 0"
    assert run.agreement([0.021, 0.05, 0.03]) == "disagrees"
    assert run.agreement([0.041, -0.059, 0.010]) == "agrees"
    assert run.agreement([0.01, 0.015, 0.02]) == "agrees"
    assert run.agreement([0.01, 0.05, 0.03]) == "unclear"
