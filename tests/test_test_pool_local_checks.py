"""The none-axis count, the window proxy and the input check of results/h21/test-pool-local-checks/run.py (D40),
checked on hand records."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/test-pool-local-checks/run.py"
spec = importlib.util.spec_from_file_location("test_pool_local_checks", SCRIPT)
d40 = importlib.util.module_from_spec(spec)
sys.modules["test_pool_local_checks"] = d40
spec.loader.exec_module(d40)

RECORDS = [
    {"id": "a", "success": False, "infractions": {"collisions_vehicle": 1}},
    {"id": "b", "success": False, "infractions": {}},
    {"id": "c", "success": False, "infractions": {"collisions_vehicle": 0}},
    {"id": "d", "success": False, "infractions": {"collisions_vehicle": 2, "route_dev": 1}},
    {"id": "e", "success": True, "infractions": {}},
    {"id": "f", "success": True, "infractions": {"red_light": 1}},
]


def test_failing_without_infraction_ignores_passing_routes_and_zero_counts():
    assert d40.failing_without_infraction(RECORDS) == ["b", "c"]


def test_frozen_b3_infraction_forms_the_none_axis_from_outcome_records():
    axes = d40.b3_infraction_axes(RECORDS)
    assert [(a["name"], a["rollouts"]) for a in axes] == [
        ("infraction: collisions_vehicle", ["a", "d"]),
        ("infraction: no_recorded_infraction", ["b", "c"]),
        ("infraction: route_dev", ["d"]),
    ]
    assert d40.none_axis_members(axes) == d40.failing_without_infraction(RECORDS)


def test_none_axis_members_is_empty_when_every_failure_has_an_infraction():
    every = [r for r in RECORDS if r["id"] not in ("b", "c")]
    assert d40.none_axis_members(d40.b3_infraction_axes(every)) == []


def test_scored_records_drop_routes_without_an_outcome(tmp_path):
    routes = tmp_path / "routes.jsonl"
    routes.write_text('{"id": "x", "success": false, "infractions": {}}\n{"id": "y", "scenario_skipped": true}\n')
    assert [r["id"] for r in d40.scored_records(routes)] == ["x"]


def test_whole_route_proxy_flags_routes_shorter_than_fifty_frames():
    assert d40.whole_route_short(np.array([12.4, 12.5, 30.0])).tolist() == [True, False, False]


def test_present_lists_only_existing_inputs(tmp_path):
    there = d40.REPO / "results/h21/test-pool-local-checks/protocol.md"
    assert d40.present([there, tmp_path / "missing"]) == ["results/h21/test-pool-local-checks/protocol.md"]
