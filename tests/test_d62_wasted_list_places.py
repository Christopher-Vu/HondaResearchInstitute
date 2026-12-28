"""D62 (results/h21/d62-wasted-list-places): the gate against every committed lead, the drop rule on a toy list, one pair draw
recounted by hand under the main rule, the claim that a later group never lowers a score, the two additions, and the fixed words."""
import importlib.util
from pathlib import Path
from statistics import median

import numpy as np
import pytest

RUN = Path(__file__).resolve().parents[1] / "results/h21/d62-wasted-list-places/run.py"
spec = importlib.util.spec_from_file_location("d62_wasted_list_places_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
views = run.views


@pytest.fixture(scope="module", params=list(run.POOLS))
def pool(request):
    if request.param != "s27_28" and not (run.POOLS[request.param]["res"] / "routes.jsonl").exists():  # seeds 27 and 28 are in git
        pytest.skip(f"{request.param} dev data not present")
    return run.Pool(request.param)


def test_gate_reproduces_every_committed_lead(pool):
    checked = run.gate(pool, pool.scores(run.STORED))
    assert checked["largest_difference"] <= run.TOL
    leads = {source: cell["leads"] for source, cell in checked["by_file"].items()}
    assert leads == {"h21b": {"score-seed0.json": 6, "top10.json": 10},
                     "s27_28": {"read.json": 3, "top10.json": 10},
                     "s27_29": {"read3.json": 3, "h28/read-s27-29.json": 5, "h28/order-free-s27-29.json": 8,
                                "round2/read-s27-29.json": 5, "round2/order-free-s27-29.json": 8},
                     "s30_31": {"read-s30-31.json": 3, "h28/read-s30-31.json": 5, "h28/order-free-s30-31.json": 8,
                                "round2/read-s30-31.json": 5, "round2/order-free-s30-31.json": 8},
                     "s27_31": {"read-s27-31all.json": 3, "h28/read-s27-31.json": 5, "h28/order-free-s27-31.json": 8,
                                "round2/read-s27-31.json": 5, "round2/order-free-s27-31.json": 8}}[pool.key]


def test_the_rule_on_a_toy_list():
    routes = [f"r{i:03d}" for i in range(100)]
    whole, copy, chain = routes, routes[:96], routes[:92]  # 0.96 of whole; 0.92 of whole but 0.958 of the dropped copy
    toy = [whole, copy, whole, ["r000"], chain, ["r001", "r002"], ["lost", "r003"]]
    ids = set(routes)
    assert [len(g) for g in run.counted(toy, ids)] == [100, 96, 1, 92, 2, 1]
    assert [len(g) for g in run.keep(toy, ids, run.MAIN)] == [100, 92, 2]
    assert [len(g) for g in run.keep(toy, ids, "0.96 and 2")] == [100, 96, 92, 2]  # above the cut-off, not at it
    assert [len(g) for g in run.keep(toy, ids, "0.80 and 2")] == [100, 2]
    assert [len(g) for g in run.keep(toy, ids, "one-route only")] == [100, 96, 92, 2]
    assert [(w["place"], w["why"], w.get("of_place")) for w in run.wasted(toy, ids, run.MAIN)] == [
        (2, "near copy", 1), (3, "one route", None), (6, "one route", None)]


def test_an_overlap_of_exactly_19_in_20_is_kept_by_the_main_rule_only():
    routes = [f"r{i:02d}" for i in range(20)]
    toy = [routes, routes[:19]]
    assert [len(run.keep(toy, set(routes), rule)) for rule in (run.MAIN, run.EDGE)] == [2, 1]


def test_a_one_route_group_can_match_a_whole_unit_in_a_draw():
    """Why some lower ends rise: on seeds 27 and 28 one draw in thirty leaves a unit with one drawn failing route."""
    pool = run.Pool("s27_28")
    cell = run.one_route_matches(pool, {rule: pool.scores(rule) for rule in (run.STORED, "one-route only")})["B3_behaviour"]
    assert 0.025 < cell["share_of_draws_with_a_perfect_match"] < 0.04
    assert cell["change_there"][1] < -0.05


def weighted_overlap(a: set, b: set, weight: dict) -> float:
    union = sum(weight[r] for r in a | b)
    return sum(weight[r] for r in a & b) / union if union else 0.0


def by_hand(pool, runs: list, weight: dict) -> float:
    """Plain sets, no shared code: drop by the main rule, then the locked metric on the primary units."""
    per_run = []
    for stored in runs:
        places: list[set] = []
        for group in stored:
            group = set(group) & pool.ids
            if group not in places and len(places) < 10:
                places.append(group)
        kept: list[set] = []
        for group in places:
            if len(group) > 1 and all(len(group & k) / len(group | k) <= 0.95 for k in kept):
                kept.append(group)
        units = []
        for unit in pool.units["primary"]:
            target = {r["id"] for r in pool.model.routes if r["failed"] and r["role"] == "pilot_slice" and unit in r["practice_gaps"]}
            matches = [weighted_overlap(g, target, weight) for g in kept]
            units.append(sum(max(matches[:k + 1]) for k in range(10)) / 10)
        per_run.append(sum(units) / len(units))
    return median(per_run)


@pytest.mark.parametrize("draw", [0, 7])
def test_one_draw_by_hand(pool, draw):
    scores = pool.scores(run.MAIN)
    pairs = sorted({views.pair_key(r) for r in pool.model.routes})
    drawn = np.random.default_rng(0).integers(0, len(pairs), size=(run.h27.DRAWS, len(pairs)))[draw - 1]
    times = dict.fromkeys(pairs, 1) if draw == 0 else {p: int((drawn == i).sum()) for i, p in enumerate(pairs)}
    weight = {r["id"]: times[views.pair_key(r)] for r in pool.model.routes}
    for row, runs in pool.runs.items():
        assert by_hand(pool, runs, weight) == pytest.approx(scores["primary", "rank_averaged", row][draw], abs=1e-12)


def test_a_group_added_at_the_end_never_lowers_a_score(pool):
    weights = views.build_pool({"p": pool.model}, 200, 0).weights["p"]
    failing = sorted(r["id"] for r in pool.model.routes if r["failed"])
    kept = run.keep(pool.runs["B3_behaviour"][0], pool.ids, run.MAIN)[:9]
    extra = np.random.default_rng(62).choice(failing, 12, replace=False).tolist()
    before, after = (views.model_row_scores(pool.model, weights, [groups], pool.units["primary"]) for groups in (kept, kept + [extra]))
    assert all((after[m]["score"] >= before[m]["score"] - 1e-15).all() for m in run.METRICS)


def test_words():
    assert [run.lead_word(i) for i in ([0.01, 0.2], [0.0, 0.2], [-0.2, -0.01])] == ["above 0", "includes 0", "below 0"]
    pairs = [("above 0", "above 0"), ("above 0", "includes 0"), ("includes 0", "above 0"), ("includes 0", "below 0")]
    assert [run.cell_word(*p) for p in pairs] == ["kept", "lost", "gained", "changed"]
    assert run.shift_word(np.zeros(3), [0.0, 0.0]) == "same"
    assert run.shift_word(np.array([-0.1, -0.2]), [-0.2, -0.1]) == "shrinks"
    assert run.shift_word(np.array([0.1, -0.2]), [-0.2, 0.1]) == "no clear move"
