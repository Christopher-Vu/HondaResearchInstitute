"""results/h21/d42-seed-streams/run.py: independent streams where D42 shared one, the fixed rule, and the shared twin."""
import importlib.util
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/d42-seed-streams/run.py"
spec = importlib.util.spec_from_file_location("d42_seed_streams", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["d42_seed_streams"] = run
spec.loader.exec_module(run)

OLD = json.loads((run.D42_DIR / "results.json").read_text())


def test_sizes_are_d42s_and_the_base_seed_is_the_protocols():
    assert (run.d42.N_PAIRS, run.d42.OUTER, run.d42.INNER) == (100, 200, 500)
    assert run.BASE == 20261243


def test_d42s_pair_was_one_stream():
    for j in (0, 7, 199):
        assert run.first_draws(run.d42_seed("counts", j)) == run.first_draws(run.d42_seed("point_floor", j))
    assert run.first_draws(run.d42_seed("slots")) == run.first_draws(run.d42_seed("counts", 0))


def test_new_streams_are_pairwise_distinct():
    seeds = run.run_seeds(outer=12, inner=30)
    assert len(seeds) == 1 + 12 * 33
    draws = [run.first_draws(s) for s in seeds]
    assert all(a != b for a, b in combinations(draws, 2))


def test_no_new_seed_ends_in_zero():
    assert all(s[-1] != 0 and s[1] != 0 for s in run.run_seeds())


def test_slots_are_sorted_and_not_d42s():
    slots = run.outer_slots()
    assert slots.shape == (200, 100) and (np.diff(slots, axis=1) >= 0).all()
    assert (slots != run.d42.outer_slots()).any(axis=1).all()


def test_d43_writes_only_to_its_own_folder():
    assert run.d42.HERE == run.d42.SHARDS.parent == run.d42.GATE.parent.parent == SCRIPT.parent


def test_twin_changes_only_the_outer_point():
    draws = {"m23": np.array([2.0, 3.0, 4.0])}
    twin = run.with_point_floor(draws, 0.5, 0.25)
    assert twin["m23"].tolist() == [4.0, 3.0, 4.0]
    assert draws["m23"].tolist() == [2.0, 3.0, 4.0]


ALLOWED = {("m23", "percentile"): (18, 46, 1, 13), ("m23", "basic"): (29, 61, 3, 20), ("m23", "bca"): (23, 53, 5, 24),
           ("m40", "percentile"): (1, 13, 9, 32), ("m40", "basic"): (8, 29, 17, 44), ("m40", "bca"): (9, 32, 17, 45),
           ("B3_behaviour", "percentile"): (24, 54, 0, 5), ("B3_behaviour", "basic"): (52, 89, 2, 16),
           ("B3_behaviour", "bca"): (42, 78, 2, 16)}


@pytest.mark.parametrize("cell", ALLOWED)
def test_rule_limits_equal_the_protocols_table(cell):
    row, method = cell
    limits = dict(zip((("lower", 0), ("lower", 1), ("upper", 0), ("upper", 1)), ALLOWED[cell]))
    for (end, side), limit in limits.items():
        for count, bad in ((limit, False), (limit + (1 if side else -1), True)):
            if count < 0:
                continue
            counts = run.miss_counts(OLD["summary"]["refit"])
            counts[row][method][end] = count
            assert run.outside(counts, OLD["summary"]["refit"], 200) == ([f"{row} {method} {end}"] if bad else [])


def test_verdict_needs_both_parts():
    assert run.verdict(3, [])["d42_call_holds"]
    assert not run.verdict(1, [])["d42_call_holds"]
    assert not run.verdict(3, ["m23 bca upper"])["d42_call_holds"]


def test_missed_counts_reproduce_d42s_stored_counts():
    counts = run.miss_counts(OLD["summary"]["refit"])
    for row in run.ROWS:
        for m in run.METHODS:
            for end in run.ENDS:
                mine = sum(run.missed(r["arms"]["refit"]["gap"][row][m], end, OLD["truth"][row]) for r in OLD["records"])
                assert mine == counts[row][m][end]
