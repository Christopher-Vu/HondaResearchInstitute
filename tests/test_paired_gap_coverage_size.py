"""results/h21/paired-gap-coverage-size/run.py: the rescaling factor and streams per size, the job order and shard
split, the time-stop count, and the fixed size rule read as the protocol says."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/paired-gap-coverage-size/run.py"
spec = importlib.util.spec_from_file_location("paired_gap_coverage_size", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["paired_gap_coverage_size"] = run
spec.loader.exec_module(run)


def test_sizes_and_rescaling_factors():
    assert run.FRACTIONS == (0.3, 0.7) and run.DECIDING == 0.7
    assert run.size_test.shrink(0.3) == pytest.approx(0.837, abs=5e-4)
    assert run.size_test.shrink(0.5) == pytest.approx(0.707, abs=5e-4)
    assert run.size_test.shrink(0.7) == pytest.approx(0.548, abs=5e-4)


def test_streams_carry_the_size():
    assert run.size_test.streams(0.3) == {"subpools": (20261209, 30), "seed": (20261209, 30),
                                          "key_seed": (20261210, 30)}
    assert run.size_test.streams(0.7) == {"subpools": (20261209, 70), "seed": (20261209, 70),
                                          "key_seed": (20261210, 70)}
    assert (run.ic.SEED, run.ic.KEY_SEED) == (20261209, 20261210)


def test_nine_cell_family_and_counts():
    assert run.ic.BONFERRONI_LEVEL == pytest.approx(1 - 0.05 / 9)
    assert (run.SUBPOOLS, run.DRAWS) == (100, 1000)


def test_job_order_and_shard_split():
    jobs = run.jobs()
    assert jobs[:4] == [(0, 0.3), (0, 0.7), (1, 0.3), (1, 0.7)] and len(jobs) == 200
    split = [run.shard_jobs(i, 5) for i in range(5)]
    assert sorted(j for s in split for j in s) == sorted(jobs)
    for s in split:
        assert [k for k, _ in s] == sorted(k for k, _ in s)
        assert {sum(f == size for _, f in s) for size in run.FRACTIONS} == {20}


def test_complete_count_needs_both_sizes():
    done = {(f, k) for f in run.FRACTIONS for k in range(40)} | {(0.3, 40), (0.3, 41), (0.7, 41)}
    assert run.complete_count(done) == 40
    assert run.complete_count({(f, k) for f in run.FRACTIONS for k in range(100)}) == 100


def test_zero_misses_of_100_cannot_be_called_too_wide():
    assert run.d39.end_call(run.ic.share(0, 100), "too low") == "not shown off"
    assert run.d39.end_call(run.ic.share(9, 100), "too low") == "too low"
    assert run.d39.end_call(run.ic.share(8, 100), "too low") == "not shown off"


def reading(case: int, case_raw: int | None = None) -> dict:
    return {"case": case, "case_raw": case if case_raw is None else case_raw,
            "clear": case == (case if case_raw is None else case_raw)}


@pytest.mark.parametrize("r30, r70, outcome, span", [
    (reading(1), reading(1), 1, "from 30 to 70 pairs"),
    (reading(3), reading(1), 1, "at 50 and 70 pairs, not at 30"),
    (reading(1), reading(3), 2, "the call fades with size (case 1 at 30 pairs)"),
    (reading(3), reading(3), 2, "not case 1 at 30 pairs either")])
def test_size_rule(r30, r70, outcome, span):
    out = run.size_rule({"0.3": r30, "0.7": r70}, 1.0)
    assert (out["outcome"], out["span"], out["clear"]) == (outcome, span, True)
    assert "spread_ratio_favours" not in out


@pytest.mark.parametrize("ratio, favours", [(0.6, "rescaled"), (0.7, "rescaled"), (0.8, "raw"), (1.15, "raw")])
def test_unclear_reading_names_the_ends_the_spread_ratio_favours(ratio, favours):
    out = run.size_rule({"0.3": reading(1), "0.7": reading(1, 3)}, ratio)
    assert out["outcome"] == 1 and not out["clear"] and out["spread_ratio_favours"] == favours


def test_calibrated_cells_are_listed():
    def cell(call):
        return {"call": call}
    summary = {"rescaled": {m: {"rows": {row: cell("under-covers") for row in run.ROWS}} for m in run.METHODS}}
    assert run.any_calibrated(summary) == []
    summary["rescaled"]["percentile"]["rows"]["m40"] = cell("calibrated")
    assert run.any_calibrated(summary) == ["percentile m40"]


def test_subpool_draws_match_the_size_test():
    pairs = [f"p{i:03d}" for i in range(100)]
    for f, n in ((0.3, 30), (0.7, 70)):
        draws = run.size_subpools(pairs, f)
        assert len(draws) == 100 and all(len(set(d.tolist())) == n for d in draws)
        again = run.size_test.subpool_pairs(pairs, f, 100, (20261209, n))
        assert all(np.array_equal(a, b) for a, b in zip(draws, again))
