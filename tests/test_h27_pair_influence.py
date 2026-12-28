"""D30 (results/h21/h27-pair-influence): full-pool reproduction of D27, the floor of a reduced pool, the half-width rule."""
import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/h27-pair-influence/run.py"
spec = importlib.util.spec_from_file_location("h27_pair_influence_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.fixture(scope="module")
def three_seed_full():
    if not (REPO / "results/savio/f2d-h27/res3/routes.jsonl").exists():
        pytest.skip("three-seed H27 dev data not present")
    model, runs, units = run.load_pool("h27x3")
    return run.RatioPool(model, runs, units, "F").values(), units


def test_full_pool_reproduces_d27_at_its_printed_precision(three_seed_full):
    full, units = three_seed_full
    printed = {"score:m23:rank_averaged": (0.234, 3), "score:m23:top10": (0.311, 3), "ratio:m23:rank_averaged": (2.78, 2),
               "score:B3_behaviour:rank_averaged": (0.149, 3), "score:B3_behaviour:top10": (0.202, 3),
               "ratio:B3_behaviour:rank_averaged": (1.77, 2), run.VERDICT["V1"]: (0.085, 3), run.VERDICT["V2"]: (0.109, 3)}
    for quantity, (value, digits) in printed.items():
        assert round(full[quantity], digits) == value, quantity
    assert run.gate_three_seed(full, units) > 0


def toy_model():
    """Pairs 1-12 fail in their slice (the floor needs at least 10 failing routes); pair 13 never fails."""
    routes = []
    for n, failed in [(n, True) for n in range(1, 13)] + [(13, False)]:
        tag = f"f2d-{n}"
        routes += [{"id": f"s{n}", "pair": tag, "role": "pilot_slice", "failed": failed, "practice_gaps": ["U"],
                    "neighbourhood_of": []},
                   {"id": f"t{n}", "pair": tag, "role": "pilot_neighbourhood", "failed": False, "practice_gaps": [],
                    "neighbourhood_of": ["U"]}]
    return run.Model("toy", routes)


def test_floor_moves_only_with_the_failing_set():
    pool = run.RatioPool(toy_model(), {"m23": [["s1", "s2"]]}, ["U"], "F")
    full = pool.values()
    assert pool.values({"f2d-13"})[run.FLOOR] == full[run.FLOOR]
    assert pool.values({"f2d-13"})["ratio:m23:rank_averaged"] == full["ratio:m23:rank_averaged"]
    without = pool.values({"f2d-3"})
    assert without[run.FLOOR] != full[run.FLOOR]
    assert without["ratio:m23:rank_averaged"] == pytest.approx(
        without["score:m23:rank_averaged"] / without[run.FLOOR])


@pytest.mark.parametrize("full, drops, expected, needed", [
    (0.1, {1: 0.11, 2: 0.12, 3: 0.13}, "one pair", 1),
    (0.1, {1: 0.05, 2: 0.11, 3: 0.12}, "two or three pairs", 2),
    (0.1, {1: 0.05, 2: 0.08, 3: 0.11}, "two or three pairs", 3),
    (0.1, {1: 0.05, 2: 0.08, 3: 0.10}, "spread", None),   # equal to h is not more than h
    (-0.01, {1: 0.5, 2: 0.5, 3: 0.5}, "no lead", None),
])
def test_concentration_label(full, drops, expected, needed):
    cell = run.concentration(full, drops, 0.10)
    assert (cell["label"], cell["k_needed"]) == (expected, needed)


def test_lead_verdict_needs_both_metrics():
    assert run.lead_verdict({"V1": "spread", "V2": "spread"}) == "spread"
    assert run.lead_verdict({"V1": "spread", "V2": "one pair"}) == "mixed"
