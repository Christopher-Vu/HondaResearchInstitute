"""Pair strata, whole-block permutations and the D-rule (protocol.md)."""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("failure_type_pairs_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def test_pair_type_takes_highest_priority_crash():
    keys = [frozenset({"collisions_vehicle"}), frozenset({"collisions_pedestrian"}), frozenset({"collisions_layout"})]
    assert run.pair_type(keys, "priority") == "pedestrian"
    assert run.pair_type(keys[::2], "priority") == "vehicle"
    assert run.pair_type([frozenset({"scenario_timeouts"})], "priority") == "other"
    assert run.pair_type(keys[:2], "exact") == "collisions_pedestrian+collisions_vehicle"


def test_strata_carry_block_size():
    blocks = {"a": np.array([0, 1]), "b": np.array([2]), "c": np.array([3, 4])}
    keys = [frozenset({"collisions_vehicle"})] * 5
    assert run.pair_strata(blocks, keys, "unstratified") == {"a": (2,), "b": (1,), "c": (2,)}
    assert run.pair_strata(blocks, keys, "priority")["a"] == ("vehicle", 2)


def test_blocks_move_whole_within_stratum():
    blocks = {"a": np.array([0, 1]), "b": np.array([2, 5]), "c": np.array([3]), "d": np.array([6])}
    strata = {"a": (2,), "b": (2,), "c": (1,), "d": (1,)}
    perms = run.pair_permutations(blocks, strata, 8, 200, 0)
    run.check_blocks(perms, blocks, strata)
    assert np.all(perms[:, 4] == 4) and np.all(perms[:, 7] == 7)
    assert {tuple(sorted(p[[0, 1]])) for p in perms} == {(0, 1), (2, 5)}
    assert len({tuple(p[[0, 1]]) for p in perms}) == 4


def test_single_pair_stratum_never_moves():
    blocks = {"a": np.array([0, 1, 2]), "b": np.array([3])}
    perms = run.pair_permutations(blocks, {"a": ("x", 3), "b": ("y", 1)}, 4, 50, 0)
    assert np.all(np.sort(perms[:, :3], axis=1) == [0, 1, 2]) and np.all(perms[:, 3] == 3)


def test_d_rule():
    e_u = np.full(101, 0.1)
    assert run.reading(np.full(101, 0.02), e_u)["reading"] == "type-explained"
    assert run.reading(np.full(101, 0.08), e_u)["reading"] == "beyond type"
    assert run.reading(np.concatenate([[0.05], np.linspace(0.02, 0.08, 100)]), e_u)["reading"] == "mixed"
    bad = np.concatenate([[0.1], np.full(10, -0.1), np.full(90, 0.1)])
    assert run.reading(np.full(101, 0.05), bad)["reading"] == "no reading"


def test_d_rule_is_stable_where_ratio_is_not():
    """One draw with E_U near 0 sends the ratio to -inf-like values but leaves D finite and the reading intact."""
    e_u = np.concatenate([[0.1], np.full(99, 0.1), [1e-6]])
    e_s = np.concatenate([[0.08], np.linspace(0.07, 0.09, 100)])
    out = run.reading(e_s, e_u)
    assert out["reading"] == "beyond type" and np.all(np.isfinite(out["D_interval"]))
    interval = out["R_inverted"]["interval"]
    assert interval[0] <= 0.8 <= interval[1] and interval[0] > 0.5


def test_inverted_interval_marks_grid_edge():
    e_u = np.concatenate([[0.1], np.linspace(-0.05, 0.25, 100)])
    out = run.inverted_interval(np.full(101, 0.05), e_u)
    assert out["interval"][0] == "<= -1" or out["interval"][1] == ">= 2"
