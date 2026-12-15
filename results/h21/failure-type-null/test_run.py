"""Strata, stratified permutations and the reading rule (protocol.md)."""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("failure_type_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def test_priority_order():
    assert run.priority_stratum(frozenset({"collisions_vehicle", "collisions_pedestrian"})) == "pedestrian"
    assert run.priority_stratum(frozenset({"collisions_layout", "collisions_vehicle"})) == "vehicle"
    assert run.priority_stratum(frozenset({"collisions_layout", "outside_route_lanes"})) == "layout"
    assert run.priority_stratum(frozenset({"scenario_timeouts"})) == "other"
    assert run.exact_stratum(frozenset()) == "none"


def test_permutations_stay_in_stratum():
    label = np.array(["a", "a", "b", "passing", "b", "a", "c"])
    perms = run.permutations(label, 50, 0)
    for p in perms:
        assert sorted(p) == list(range(len(label)))
        assert np.all(label[p] == label)
    assert np.all(perms[:, 6] == 6)


def test_stratum_axis_keeps_its_score():
    """An axis that is exactly one stratum scores the same under every stratified permutation."""
    label = np.array(["x"] * 4 + ["y"] * 4)
    axes = np.array([[1, 1, 1, 1, 0, 0, 0, 0]], dtype=bool)
    gaps = np.array([[1, 1, 0, 0, 0, 0, 0, 0]], dtype=bool)
    weights = np.ones((1, 8))
    obs = run.scores(axes, gaps, weights)["RA"]
    null = run.null_means(axes, gaps, weights, run.permutations(label, 20, 0))["RA"]
    assert np.allclose(obs, null)


def test_reading_rule():
    e_u = np.full(101, 0.1)
    assert run.retained(np.full(101, 0.02), e_u)["reading"] == "type-explained"
    assert run.retained(np.full(101, 0.08), e_u)["reading"] == "beyond type"
    mixed = np.concatenate([[0.05], np.linspace(0.02, 0.08, 100)])
    assert run.retained(mixed, e_u)["reading"] == "mixed"
    bad = np.concatenate([[0.1], np.full(10, -0.1), np.full(90, 0.1)])
    assert run.retained(np.full(101, 0.05), bad)["reading"] == "no reading"
