"""Rules of results/h21/h27-three-seed-seed-repeat/run.py (D33), checked on hand-made data."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-seed-repeat/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_seed_repeat", SCRIPT)
d33 = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_seed_repeat"] = d33
spec.loader.exec_module(d33)
from score_views import Model  # noqa: E402  (on sys.path once run.py is loaded)


def route(rid, pair, role, seed, failed=True):
    return {"id": rid, "pair": f"{pair}-s{seed}", "base_id": f"{pair}-s{seed}", "role": role, "failed": failed,
            "practice_gaps": ["G"], "neighbourhood_of": ["G"]}


ROUTES = [route("a1", "p", "pilot_slice", 1), route("a2", "p", "pilot_slice", 2),
          route("t1", "p", "twin", 1), route("t3", "p", "twin", 3, failed=False),
          route("b1", "q", "pilot_slice", 1), route("b2", "q", "pilot_slice", 2, failed=False),
          route("c1", "r", "twin", 1)]
GROUP = {name: {r["id"]: fn(r) for r in ROUTES} for name, fn in d33.GROUPS.items()}
SEED = {r["id"]: r["base_id"] for r in ROUTES}


def test_accompanied_needs_another_seed_label_in_the_same_scenario():
    assert d33.accompanied(["a1", "a2", "b1"], GROUP["scenario"], SEED) == 2
    # a1 and t1 share a pair and a seed label but not a scenario
    assert d33.accompanied(["a1", "t1"], GROUP["scenario"], SEED) == 0


def test_role_merged_rate_counts_other_seeds_of_either_role_only():
    # same pair, same seed label, other role: not a seed copy
    assert d33.accompanied(["a1", "t1"], GROUP["role_merged"], SEED) == 0
    # t3 brings a second seed label to pair p, so all three are accompanied
    assert d33.accompanied(["a1", "t1", "t3"], GROUP["role_merged"], SEED) == 3


def test_pooled_rate_weights_axes_by_routes():
    axes = [["a1", "a2"], ["b1", "c1", "t1"]]
    assert d33.pooled_rate(axes, GROUP["scenario"], SEED) == pytest.approx(2 / 5)


def test_random_reference_keeps_axis_sizes_and_draws_only_failing_routes():
    failing = [r["id"] for r in ROUTES if r["failed"]]
    rng = np.random.default_rng(0)
    rates = d33.random_rates([2, 3], failing, GROUP["scenario"], SEED, 300, rng)
    assert rates.shape == (300,) and rates.min() >= 0 and rates.max() <= 1
    # whole failing pool in one axis: the rate is fixed (a1, a2 accompanied of 5)
    full = d33.random_rates([len(failing)], failing, GROUP["scenario"], SEED, 5, np.random.default_rng(1))
    assert np.allclose(full, 2 / 5)


def test_rate_cell_excess_and_band():
    cell = d33.rate_cell(0.5, np.array([0.1, 0.2, 0.3, 0.2]))
    assert cell["excess"] == pytest.approx(0.5 / 0.2) and cell["above_p97.5"]
    assert cell["share_random_at_or_above"] == 0


def test_majority_failing_set_needs_more_than_half_of_scored_copies():
    model = Model("m", ROUTES)
    items, keyed, copies = d33.d26.items_of(model, "majority")
    failing = d33.failing_items(model, keyed, copies, "majority")
    # (p, slice) 2/2, (p, twin) 1/2 out, (q, slice) 1/2 out, (r, twin) 1/1
    assert failing == [("p", "pilot_slice"), ("r", "twin")]
    _, keyed, copies = d33.d26.items_of(model, "any")
    assert d33.failing_items(model, keyed, copies, "any") == [("p", "pilot_slice"), ("p", "twin"),
                                                              ("q", "pilot_slice"), ("r", "twin")]


def test_split_sums_to_the_shift_and_names_the_carrier():
    parts = d33.split(0.20, 0.08, 0.19, 0.12)
    assert parts["floor_part"] + parts["score_part"] == pytest.approx(parts["shift"])
    assert parts["floor_part"] == pytest.approx(0.20 * (1 / 0.12 - 1 / 0.08))
    assert d33.carrier(parts) == "floor"
    assert d33.carrier({"shift": 0.05, "floor_part": 1, "score_part": -0.95}) == "no reading"
    assert d33.carrier({"shift": -0.3, "floor_part": -0.1, "score_part": -0.2}) == "score"


def test_matched_control_hits_the_failing_count_with_whole_pairs():
    routes = [route(f"{p}{s}{role[0]}", p, role, s, failed=(p != "z"))
              for p in ("p", "q", "r", "z") for s in (1, 2, 3) for role in ("pilot_slice", "twin")]
    model = Model("m", routes)
    controls = d33.matched_controls(model, [6, 12], np.random.default_rng(1))
    for target, chosen in zip([6, 12], controls):
        assert sum(r["failed"] for r in chosen) == target
        pairs = {d33.pair_key(r) for r in chosen}
        assert len(chosen) == 6 * len(pairs)  # every seed and role of each chosen pair
    with pytest.raises(SystemExit):
        d33.matched_controls(model, [5], np.random.default_rng(1))


def test_decomposition_and_r3_bands():
    d = d33.decompose(2.8, 2.4, 1.8)
    assert d["size_part"] + d["copy_part"] == pytest.approx(d["total"])
    assert d["copy_share"] == pytest.approx(0.6) and d["reading"] == "seed copies carry most of it"
    assert d33.decompose(2.0, 1.9, 1.6)["reading"] == "seed copies carry most of it"
    assert d33.decompose(2.0, 1.65, 1.6)["reading"] == "pool size carries it"
    assert d33.decompose(2.0, 1.75, 1.6)["reading"] == "seed copies carry part of it"
    assert d33.decompose(2.0, 1.5, 1.6)["reading"] == "pool size carries it"  # negative copy share
    assert d33.decompose(2.0, 2.0, 1.95)["reading"] == "no reading"


def test_r1_readings():
    def pool(above, excess):
        return {"rows": {row: {"scenario": {"above_p97.5": row in above, "excess": excess.get(row, 1.0)}}
                         for row in d33.ROWS}}
    a = pool({"m23", "m40"}, {"m23": 3.0, "B3_behaviour": 2.0, "B3_infraction": 1.5})
    b = pool({"m23", "m40"}, {"m23": 1.8, "B3_behaviour": 2.0, "B3_infraction": 1.5})
    r = d33.part1_readings({"h21b": a, "h27x3": b})
    assert r["pools"]["h21b"]["R1_random"] == "some rows" and r["R1_random"] == "agrees" and r["clear"]
    assert r["pools"]["h21b"]["R1_m23"] == "above both" and r["pools"]["h27x3"]["R1_m23"] == "between"
    assert r["R1_m23"] == "differs"
    c = pool(set(d33.ROWS), {})
    assert d33.part1_readings({"h21b": a, "h27x3": c})["R1_random"] == "differs"
    assert d33.random_label([], list(d33.ROWS)) == "no row"


def test_r2_rules():
    def shift(c):
        return {"rows": {"m23": {"carrier": c}}}
    assert d33.r2_carrier({c: shift("floor") for c in d33.COLLAPSED})["clear"]
    mixed = {"scenario-any": shift("floor"), "scenario-majority": shift("score"), "pair-any": shift("floor")}
    assert not d33.r2_carrier(mixed)["clear"]
    assert not d33.r2_carrier({c: shift("no reading") for c in d33.COLLAPSED})["clear"]
    gaps = {"route": {"m23": {"label": "includes", "point": 0.6}}}
    gaps.update({c: {"m23": {"label": "includes", "point": 0.3}} for c in d33.COLLAPSED})
    out = d33.r2_gap(gaps)
    assert out["clear"] and out["cells"]["pair-any"]["versus_route"] == "agrees"
    assert out["cells"]["pair-any"]["share_of_route_gap"] == pytest.approx(0.5)
    gaps["pair-any"]["m23"]["label"] = "edge"
    out = d33.r2_gap(gaps)
    assert not out["clear"] and out["cells"]["pair-any"]["versus_route"] == "no reading"
