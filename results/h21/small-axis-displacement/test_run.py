"""The pooling, fate, padding and reading rules run.py relies on (protocol.md)."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("displacement_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(_spec)
sys.modules["displacement_run"] = run
_spec.loader.exec_module(run)

S = lambda *ids: frozenset(map(str, ids))  # noqa: E731


def test_pool_round_robin_drops_at_0_8_and_stops_at_cap():
    source = [S(1, 2, 3, 4, 5), S(10), S(20)]
    route = [S(1, 2, 3, 4), S(1, 2, 3), S(30)]  # Jaccard with the first source axis: 0.8 (dropped), 0.6 (kept)
    kept, dropped = run.pool([("source", source), ("route-L8", route)], cap=4)
    assert [k["axis"] for k in kept] == [S(1, 2, 3, 4, 5), S(10), S(1, 2, 3), S(20)]
    assert [(k["origin"], k["origin_rank"]) for k in kept] == [("source", 1), ("source", 2), ("route-L8", 2),
                                                                ("source", 3)]
    assert dropped == [{"axis": S(1, 2, 3, 4), "origin": "route-L8", "origin_rank": 1, "blocked_by": 1,
                        "pool_size": 1}]
    uncapped, _ = run.pool([("source", source), ("route-L8", route)], cap=None)
    assert uncapped[-1]["axis"] == S(30) and len(uncapped) == 5


def test_fates_kept_pushed_dropped_and_whether_the_pool_was_full():
    source = [S(i) for i in range(100, 109)]
    big = S(1, 2, 3, 4, 5)
    route = [S(7, 8), big, S(200), S(1, 2, 3, 4), S(201), S(202), S(2, 3, 4, 5), S(203)]
    uncapped, dropped = run.pool([("route-L8", route), ("source", source)], cap=None)
    fates = run.route_fates(uncapped, dropped, route, {"source": source, "route-L8": route})
    assert [(f["fate"], f.get("pool_rank")) for f in fates] == [
        ("kept", 1), ("kept", 3), ("kept", 5), ("dropped", None), ("kept", 8), ("kept", 10), ("dropped", None),
        ("pushed", 13)]
    assert fates[3]["blocked_by_rank"] == 3 and fates[3]["blocked_by_origin"] == "route-L8"
    assert fates[3]["before_pool_held_10"] is True and fates[6]["before_pool_held_10"] is False
    assert run.fate_counts(fates)["small"] == {"kept": 5, "pushed": 1, "dropped": 2}


def test_a_route_set_kept_from_the_other_source_counts_as_kept_with_origin_both():
    shared = S(7, 8)
    source, route = [shared, S(100)], [shared, S(200)]
    sources = {"source": source, "route-L8": route}
    uncapped, dropped = run.pool([("source", source), ("route-L8", route)], cap=None)
    assert dropped[0]["origin"] == "route-L8" and dropped[0]["blocked_by"] == 1
    assert run.route_fates(uncapped, dropped, route, sources)[0] == {"route_l8_rank": 1, "size": 2, "fate": "kept",
                                                                     "pool_rank": 1}
    assert run.origin_of(shared, sources) == {"origin": "both", "origin_ranks": {"source": 1, "route-L8": 1}}


def test_unit_scores_pad_missing_ranks_with_the_last_value():
    a, b = S(1), S(2)
    table = {a: np.array([[0.2], [0.0], [0.1]]), b: np.array([[0.5], [0.3], [0.0]])}
    out = run.unit_scores(table, [a, b], k=4)
    assert np.allclose(out["top"][:, 0], [0.5, 0.3, 0.1])
    assert np.allclose(out["rank_averaged"][:, 0], [(0.2 + 0.5 * 3) / 4, 0.3 * 3 / 4, 0.1])


def test_first_unit_breaks_ties_in_protocol_order():
    tied = {"F2D_CustomObstacles": 0.1, "F2D_PedestriansOnRoad": 0.3, "F2D_Wall": 0.3}
    assert run.first_unit(tied) == ("F2D_PedestriansOnRoad", ["F2D_PedestriansOnRoad", "F2D_Wall"])


def test_reading_rule():
    above, across = [0.01, 0.2], [-0.01, 0.2]
    assert run.read_rule(above, 1, 24, {"rf": (0.5, above)})["reading"] == run.SUPPORTED
    assert run.read_rule(above, 1, 23, {"rf": (0.9, above)})["reading"] == run.MIXED
    assert run.read_rule(across, 1, 35, {"rf": (0.9, above)})["reading"] == run.NOT_SUPPORTED
    assert run.read_rule(above, 1, 35, {"rf": (0.1, above), "uc": (0.24, above)})["reading"] == run.NOT_SUPPORTED
    no_carrier = run.read_rule(above, 0, None, {"rf": (0.6, above)})
    assert no_carrier["reading"] == run.MIXED and not no_carrier["conditions"]["3_carrier_lost_in_24_of_35"]
    # condition 4 uses the D matching the larger fraction
    assert run.read_rule(above, 1, 30, {"rf": (0.4, above), "uc": (0.6, across)})["reading"] == run.MIXED


def test_cause_needs_every_reading_condition():
    assert run.cause(run.SUPPORTED, 1, ["route-L8"], [-1, 1]) == "displacement"
    assert run.cause(run.NOT_SUPPORTED, 0, ["source"], [0.01, 0.5]) == "source content"
    assert run.cause(run.NOT_SUPPORTED, 0, ["source"], [-0.01, 0.5]) == "not identified"
    assert run.cause(run.MIXED, 0, ["source", "both"], [0.01, 0.5]) == "not identified"
    assert run.cause(run.MIXED, 1, ["source"], [0.01, 0.5]) == "not identified"
