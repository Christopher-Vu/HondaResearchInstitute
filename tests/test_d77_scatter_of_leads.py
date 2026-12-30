"""D77 (results/h21/d77-scatter-of-leads): without features the pools, texts, lists and tries are D67's, D69's and D76's own, each feature does what the plan says,
D74's way of counting gives the leads of H29's reader on lists rebuilt drive by drive, the planting is D74's text, the price pools have the planned totals, every
word is read at the plan's limits, only the manifest and stored totals are opened, and no part runs without the checks."""
import ast
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d77-scatter-of-leads/run.py"
spec = importlib.util.spec_from_file_location("d77_scatter_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d76, d74_text = run.d76, (REPO / "results/h21/d74-false-winners-equal-lists/run.py").read_text()

stream = lambda *numbers: np.random.default_rng([7711, *numbers])
as_groups = lambda pool, runs: [[{pool.model.routes[n]["id"] for n in np.flatnonzero(one == place)} for place in range(one.max() + 1)] for one in runs]


def pool_and_rows(name: str, shape: int, number: int, links=(0.4, 0.5), leaves=0.05):
    setting = run.SETTINGS[name]
    pool = run.made_up(stream(0, shape, number), run.plan_of(setting, shape))
    return pool, run.made_rows(pool, run.makings_of(setting, shape, leaves), links, setting.own, [7711, 1, shape, number], number)


# ---------------------------------------------------------------- without features everything is the earlier studies' own

@pytest.mark.parametrize("shape", [*run.SHAPES, (10, 200, 500, 1, 7), (5, 40, 692, 6, 2)])
def test_without_features_a_pool_is_d69s_drive_by_drive(shape):
    for number in range(3):
        pool, (model, units) = run.made_up(stream(2, number), run.Plan(*shape)), run.d69.made_up_pool(stream(2, number), shape)
        old = d76.MadeUpPool(model, units, shape[4])
        assert pool.whole.routes == model.routes and pool.units == units and pool.pairs == old.pairs
        assert pool.model.routes == old.model.routes
        for key in ("pair", "counted", "labels", "hits"):
            np.testing.assert_array_equal(getattr(pool, key), getattr(old, key))


def test_without_features_texts_and_lists_are_d76s():
    pool = run.made_up(stream(3), run.Plan(5, 40, 692, 6, 2))
    for link in (0, 0.3, 1):
        rng, old_rng = stream(4), stream(4)
        names, old = run.texts(pool, rng, link, 0.6), list(d76.whole_pairs(pool.model, old_rng, link).values())
        number = {name: n for n, name in enumerate(dict.fromkeys(old))}
        assert names.tolist() == [number[name] for name in old]
        mine = run.row_lists(rng, names, run.Making(), 0)
        theirs = d76.lists_of(pool.model, dict(zip([r["id"] for r in pool.model.routes], old)), old_rng)
        assert as_groups(pool, mine) == [[set(group) for group in one] for one in theirs]


def test_without_features_a_price_try_is_d76s():
    cell, planted = d76.Cell(d76.MAIN, 6, 5, 40), [0.7, None, 0.9]
    mine, old = run.price_try(run.Plan(*cell.shape), [run.Making()], 0.6, [planted], 700, run.D76_STREAMS), d76.one_try(cell, planted, 700)
    for key in ("leads", "shares", "scores"):
        np.testing.assert_allclose(mine[key][0], old[key], atol=1e-12)
    assert (mine["readable"], mine["counted"], mine["failing"]) == (old["readable"], old["counted"], old["failing"])
    np.testing.assert_allclose(run.price_planting(run.Plan(*cell.shape), [run.Making()], 0.6, 1, run.D76_STREAMS)[0], d76.planting_pool(cell, 1)["six"], atol=1e-12)


def test_without_features_the_papers_cells_are_d67s_and_d69s():
    plan, columns = run.Plan(*run.d67.GRID[0][:4], 1), {0: (False, 0), 3: (True, 3)}
    mine, old = run.d67_try(plan, run.Making(), columns, [67, 3, 0, 5], [67, 4, 0])["leads"], d76.d67_try(5)["leads"]
    np.testing.assert_allclose(mine, old[[0, 3]], atol=1e-12)
    number = list(run.d69.SHAPES).index(d76.D69_CELL)
    found = run.d69_try(run.Plan(*run.d69.SHAPES[d76.D69_CELL]), run.Making(), {0: (0, True), 2: (0.3, True)}, [69, 0, number, 0, 5], [69, 1, number])
    old = d76.d69_try(5)
    assert found["shares"].tolist() == old["shares"][[0, 2]].tolist() and found["readable"] == old["readable"]


# ---------------------------------------------------------------- the features

@pytest.mark.parametrize("shape", range(3))
def test_each_feature_of_a_pool(shape):
    plan = run.plan_of(run.SETTINGS["all five"], shape)
    for number in range(10):
        pool = run.made_up(stream(5, number), plan)
        first, wall, *rest, pairs = run.lines_of(pool)
        assert np.bincount(pool.labels).tolist() == list(run.TYPE_PAIRS[shape]) and first + wall + sum(rest) == plan.failing == len(pool.pair)
        assert wall == 5 * plan.seeds and rest == run.shared_out(plan.failing - first - wall, run.OTHERS[shape]) and pairs == min(run.OTHER_PAIRS[shape], rest[0])
        assert not run.other_lines_fault(pool, plan) and run.other_lines_fault(pool, plan._replace(failing=plan.failing + 1))
    even = run.made_up(stream(5, 0), run.plan_of(run.SETTINGS["feature 5 alone"], shape))
    assert run.lines_of(even)[1] == 5 * plan.seeds and sum(run.lines_of(even)[:5]) == plan.failing


def test_a_full_line_hands_its_rest_to_the_next_one():
    plan = run.Plan(5, 27, 400, 3, 1, run.TYPE_PAIRS[1], 0.8, (1000, 1, 1), 24)
    pool = run.made_up(stream(6), plan)
    first, wall, other, twins, other_twins, pairs = run.lines_of(pool)
    assert (pairs, other) == (24, 72) and twins == 3 * run.ROOM[pool.types].sum() and first + wall + other + twins + other_twins == 400


def test_the_stored_numbers_are_the_plans():
    table = {"P5": (0.0129, 0.0349, 0.0339, 0.0555, 0.1192, 0.1041, 0.0059, 0.0169, 0.0118, 0.0141, 0.0055, 0.0067),
             "P3": (0.0192, 0.0481, 0.0445, 0.0673, 0.1393, 0.1142, 0.0083, 0.0222, 0.0182, 0.0181, 0.0088, 0.0109),
             "P2": (0.0185, 0.0462, 0.0445, 0.0619, 0.1344, 0.1211, 0.0089, 0.0251, 0.0187, 0.0188, 0.0112, 0.0140)}
    keys = ("spread", "half_width", "knowing_spread", "knowing_half_width", "level", "made_up_spread", "made_up_half_width", "second_descriptions", "one_tree", "single_drives",
            "one_shuffle")
    for label, wanted in table.items():
        found = [value for key in keys for value in np.atleast_1d(run.stored()[label][key])]
        assert found == pytest.approx(wanted, abs=5.1e-5)
    assert [round(run.stored()[label]["agreement"], 3) for label in run.LABELS] == [0.760, 0.791, 0.854]
    assert np.round([run.stored()[label]["lift"] for label in run.LABELS], 3).tolist() == [[0.048, 0.066], [0.061, 0.060], [0.094, 0.076]]
    assert run.stored()["P5"]["tree"] == (137, 60, 46, 42, 20, 6, 1, 1, 1, 1) and all(sum(sizes) == 315 for sizes in run.CAPTION_SIZES)


def test_the_stored_failure_lines_are_h28s():
    """Added up here without a name: counted types, the type that always fails, all others."""
    for shape, seeds in enumerate(("27-31", "27-29", "30-31")):
        found = json.loads((REPO / f"results/h28/read-s{seeds}.json").read_text())
        counts, counted = found["units_rule"]["counts"], set(found["primary_units"])
        total = lambda key, keep: sum(cell[key] for name, cell in counts.items() if keep(name))
        wall = run.TYPES[run.WALL]
        lines = [total("fail_slice", counted.__contains__), total("fail_slice", wall.__eq__), total("fail_slice", lambda name: name not in counted | {wall}),
                 total("fail_twin", counted.__contains__), total("fail_twin", lambda name: name not in counted)]
        assert lines == run.lines_of_h28(shape)[:5]


def test_the_lists_of_each_feature():
    pool = run.made_up(stream(7), run.plan_of(run.SETTINGS["all five"], 0))
    names, tree = np.arange(len(pool.pair)), run.stored()["P5"]["tree"]
    for turn in range(2):
        same = run.row_lists(stream(8), names, run.Making(False, run.CAPTION_SIZES, 0.0), turn)
        assert len(same) == 6 and all(np.array_equal(one, same[0]) for one in same) and same[0].max() + 1 <= len(run.CAPTION_SIZES[turn])
    one, six = (run.row_lists(stream(8), names, run.Making(True, (tree,), leaves), 0) for leaves in (0.0, None))
    assert (len(one), len(six)) == (1, 6) and not np.array_equal(six[0], six[1])
    for found in (*one, *six):
        size = np.bincount(found)
        assert (size == 1).sum() >= 4 and size.tolist() == sorted(size, reverse=True) and abs(size[0] / 311 - 137 / 311) < 0.12
    apart = run.row_lists(stream(8), names, run.Making(False, run.CAPTION_SIZES), 0)
    assert max(found.max() for found in apart[1::2]) <= 8 and max(found.max() for found in apart[::2]) == 9
    some = [run.agreement(run.row_lists(stream(8), names, run.Making(False, run.CAPTION_SIZES, leaves), 0)) for leaves in (0.0, 0.05, 0.3, 1.0)]
    assert some[0] == pytest.approx(1) and some == sorted(some, reverse=True) and abs(some[-1]) < 0.02
    theirs = np.mean([adjusted_rand_score(a, b) for n, a in enumerate(apart) for b in apart[:n]])
    assert run.agreement(apart) == pytest.approx(theirs, abs=1e-12)


def test_groups_stand_by_size_and_then_by_their_first_drive():
    assert run.placed(np.array([7, 3, 3, 9, 9, 5])).tolist() == [2, 0, 0, 1, 1, 3]
    assert run.by_appearance(np.array([40, 7, 40, 9])).tolist() == [0, 1, 0, 2]


def test_a_name_that_no_other_drive_shares_is_gone_at_the_bound():
    pool = run.made_up(stream(9), run.plan_of(run.Setting(), 0))
    names = run.texts(pool, stream(10), 0, 1.0)
    assert names.max() + 1 == len(pool.pairs) and all(len(set(names[pool.pair == p])) == 1 for p in range(len(pool.pairs)))


def test_the_largest_thousandth():
    assert run.largest_thousandth(lambda m: 1 - m / 1000, 0.75) == 250
    assert run.largest_thousandth(lambda m: 1 - m / 1000 + 0.02 * (m == 260), 0.75) == 260
    with pytest.raises(SystemExit):
        run.largest_thousandth(lambda m: 0.5, 0.75)


# ---------------------------------------------------------------- D74's way

@pytest.mark.parametrize("name, shape", [("base", 0), ("all five", 1), ("feature 2 alone", 2)])
def test_d74s_way_gives_h29s_leads_on_lists_rebuilt_drive_by_drive(name, shape):
    pool, rows = pool_and_rows(name, shape, 3)
    found, (orders, dealt) = run.kept_leads(pool, rows, stream(11), 4, 2), run.shuffles(stream(11), pool, 2, 4)
    kind = [(int((pool.with_object & (pool.pair == p)).sum()), int((~pool.with_object & (pool.pair == p)).sum())) for p in range(len(pool.column))]
    for n in range(2):
        theirs = run.as_h29_reads_it(pool, rows, [order[n] for order in orders], dealt[n])
        assert [found["leads"][n], *found["ends"][n]] == pytest.approx(theirs, abs=1e-12)
    assert all(kind[p] == kind[other] for order in orders for one in order for p, other in enumerate(one)) and any((order != np.arange(order.shape[1])).any() for order in orders)
    assert not np.array_equal(orders[0], orders[1]) and all(sorted(one) == pool.labels.tolist() for one in dealt.tolist())


def test_the_level_is_d63s_matched_deal():
    pool, rows = pool_and_rows("all five", 0, 4)
    table = run.d63.Table(pool.model, dict(enumerate([[[list(group) for group in one] for one in as_groups(pool, row)] for row in rows])), pool.units)
    theirs = table.scores(np.vstack([table.labels[None], table.deal(run.d63.MATCHED, run.DEALS, stream(12))]))
    own, dealt = run.level(pool, rows, stream(12))
    for row in range(2):
        assert (own[row], dealt[row]) == pytest.approx((theirs[run.d63.LOCKED, row][0], theirs[run.d63.LOCKED, row][1:].mean()), abs=1e-12)


def test_the_held_out_counts_move_single_drives():
    pool, rows = pool_and_rows("base", 2, 5)
    found, rng, n = run.loose_leads(pool, rows, stream(13), 3), stream(13), len(pool.pair)
    orders = [rng.permuted(np.tile(np.arange(n), (3, 1)), axis=1) for _ in range(7)]
    for t in range(3):
        for way, first in enumerate((orders[:6], orders[:1] * 6)):
            moved = [[np.empty(n, int) for _ in range(6)] for _ in rows]
            for row, own in enumerate((first, orders[6:] * 6)):
                for one, order, after in zip(rows[row], own, moved[row]):
                    after[order[t]] = one
            score = d76.point_scores(pool, moved)[0]
            assert found[way, t] == pytest.approx(score[0] - score[1], abs=1e-12)


# ---------------------------------------------------------------- the second target

def test_the_planting_is_d74s_text():
    source = lambda text: {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name in ("targets", "plant")}
    assert source(RUN.read_text()) == source(d74_text) and len(source(d74_text)) == 2 and "TEN = SLOTS" in RUN.read_text() and run.TEN == 10


@pytest.mark.parametrize("name", ["base", "all five"])
def test_planted_lists_keep_their_sizes_and_hold_what_fits(name):
    pool, rows = pool_and_rows(name, 1, 6)
    planting = run.Planting(pool, rows, stream(14))
    nothing, all_ = planting.at((0, 0)), planting.at((1, 1))
    in_type = np.bincount(pool.labels, pool.hits)
    for row, (lists, before, after) in enumerate(zip(planting.lists, nothing, all_)):
        assert len({tuple(order) for *_, order, _ in lists}) == (6 if row == 0 else 1)
        for (one, groups, target, order, _), left, right in zip(lists, before, after):
            assert np.array_equal(left[order], one) and np.bincount(right).tolist() == np.bincount(one).tolist() and len(set(target)) == 5
            assert [((right == target[t]) & (pool.label_of_drive == t)).sum() for t in range(5)] == [min(groups[target[t]].sum(), in_type[t]) for t in range(5)]
    half = planting.at((0.5, 0.0))
    assert np.array_equal(half[1][0], nothing[1][0]) and not np.array_equal(half[0][0], nothing[0][0])


# ---------------------------------------------------------------- the price

def test_type_sizes_follow_the_plans_rule():
    assert run.type_sizes(17, 170, 2)[0] == max(run.type_sizes(17, 170, 2)) and run.type_sizes(2, 80, 2) == (53, 27) and run.type_sizes(2, 10, 2) == (7, 3)
    for types, pairs, least in ((10, 80, 5), (10, 1600, 5), (10, 32, 2), (7, 20, 2), (5, 16, 2)):
        sizes = run.type_sizes(types, pairs, least)
        assert sum(sizes) == pairs and len(sizes) == types and min(sizes) >= least and list(sizes) == sorted(sizes, reverse=True)
    assert run.type_sizes(10, 80, 5) == (14, 12, 11, 8, 7, 7, 6, 5, 5, 5) and run.shared_out(10, (1, 1, 1)) == [4, 3, 3] and run.shared_out(165, (57, 50, 48)) == [61, 53, 51]


def test_price_pools_have_the_planned_totals():
    assert [sum(len(sizes) for sizes in run.DESIGNS.values()), run.planting_pools(400), run.planting_pools(560)] == [20, 400, 200]
    for seeds, pairs in ((1, 80), (1, 200), (6, 80), (6, 160)):
        plan = run.price_plan(seeds, 10, pairs)
        pool = run.made_up(stream(15), plan)
        assert plan.failing == round(pairs * {1: 1, 6: 4.0309}[seeds] / 0.4) and (len(pool.labels), len(pool.pair)) == (pairs, plan.failing)
        assert not run.other_lines_fault(pool, plan) and (run.lines_of(pool)[5] == run.lines_of(pool)[2] if seeds == 1 else run.lines_of(pool)[5] == round(0.657 * pairs))
    assert run.fits((10, 10, 10, 5), 1) and not run.fits((10, 10, 10, 6), 1) and not run.fits((11, 5), 1)


def test_both_forms_of_a_price_try():
    plan, makings = run.price_plan(1, 10, 80), run.price_makings(0.02)
    assert [making.tree for making in makings] == [False, True] and len(makings[1].sizes) == 3
    found = run.price_try(plan, makings, 0.6, [[0.9] * 3, [0.9] * 3], 1, tuple([7711, 20 + n] for n in range(4)))
    assert found["leads"].shape == (2, 6, 3) and found["scores"].shape == (2, 9) and not np.array_equal(found["leads"][0], found["leads"][1])
    curve = run.price_planting(plan, makings, 0.6, 0, tuple([7711, 20 + n] for n in range(4)))
    assert curve.shape == (2, 11) and (curve[:, -1] > curve[:, 0] + 0.02).all()


def test_the_papers_cells():
    assert len(run.D69_CELLS) == 27 and [run.paper_plan(shape).copies for shape in run.D67_CELLS.values()] == [9, 8, 8, 1]
    plan = run.paper_plan(run.D69_CELLS["H29's shape"])
    assert (plan.failing, sum(plan.per_type), plan.rate, plan.others) == (340, 16, 1.035, ())
    assert run.d69_word(1312, 0, 1600) == "enough" and run.d69_word(1311, 0, 1600) == "at the line" and run.d69_word(1600, 321, 1600) == "cannot be read"
    words = lambda low, high: {f"6 seeds, {t} types, {p} pairs": {"words": ["", "", word]} for t in (2, 3, 5, 7, 10) for p, word in ((32, low), (80, high))}
    assert [run.range_word(words(*pair), 2, 32, 80) for pair in (("too few", "enough"), ("at the line", "enough"), ("enough", "enough"), ("too few", "too few"),
                                                                 ("too few", "at the line"))] == ["holds", "holds", "moves", "moves", "at the line"]


# ---------------------------------------------------------------- the words

def reading(Q: float, ratios=None, level_fits: bool = True, half: float = 1.0) -> dict:
    return {"Q": Q, "ratios": ratios or [Q] * 3, "level_fits": level_fits, "Q_range": [Q * 0.99, Q * 1.01], "luck_range": [0.7, 1.3], "pools_middle_95": [[0.0, 0.001]] * 3,
            "half_Q": half, "half_ratios": [half] * 3, "at_the_line": any(Q * 0.99 <= line <= Q * 1.01 for line in (1 / 1.15, 1.15)), "interval_fits": run.fits_both(half, [half] * 3)}


def readings(base: float, five: dict | float, **features) -> dict:
    found = {name: reading(2.0) for name in run.SETTINGS} | {"base": reading(base), "all five": five if isinstance(five, dict) else reading(five)}
    return found | {f"feature {key[1:]} alone": reading(Q) for key, Q in features.items()}


@pytest.mark.parametrize("found, word", [
    (readings(1.1, 1.0), "the comparison was unlike"), (readings(2.0, 1.0, f1=1.1), "explained by feature 1"), (readings(2.0, 1.0, f1=1.1, f3=0.9), "explained by feature 1 and by feature 3"),
    (readings(2.0, 1.0), "explained only together"), (readings(2.0, reading(1.0, level_fits=False)), "the scatter fits at a wrong level"), (readings(2.0, 0.8), "too wide"),
    (readings(2.0, reading(1.1, [1.35, 1.0, 0.95])), "partly explained"), (readings(2.0, 1.4), "partly explained"), (readings(2.0, 1.42), "not explained"), (readings(2.0, 2.1), "not explained")])
def test_every_word_of_question_1(found, word):
    assert run.first_word(found) == word


def test_the_marks_of_question_1():
    none = {"base": {}, "all five": {}}
    assert run.marks_of(readings(1.05, 2.0), none) == ["but not with all five"]
    assert run.marks_of(readings(2.0, 1.0, f1=1.05) | {"all but feature 1": reading(1.0)}, none) == ["enough, but not needed"]
    assert run.marks_of(readings(1.25, 1.0), none) == ["the real side cannot tell"]
    assert run.marks_of(readings(2.0, 1.0), {"base": {"nothing": reading(1.0)}, "all five": {}}) == ["hangs on the lists' knowledge"]
    assert run.marks_of(readings(2.0, 1.145), none) == ["at the line"] and run.hangs_on_the_line(readings(2.0, 1.145)) == ["all five"]
    assert run.marks_of(readings(2.0, 1.4) | {"feature 2 alone": reading(1.17)}, none) == [], "not at the line, so no mark"
    lucky = reading(1.4) | {"pools_middle_95": [[0.0, 1.0]] * 3}
    assert run.marks_of(readings(2.0, lucky), none) == ["could be the luck of one pool"]
    assert not run.matches(reading(1.1, [1.31, 1.0, 1.0])) and run.matches(reading(1.15)) and not run.matches(reading(1.151))


def test_a_ratio_and_its_errors():
    pools = [np.full(200, 0.01 ** 2), np.full(200, 0.02 ** 2), np.linspace(0.0001, 0.0003, 200)]
    found = run.compared([0.015, 0.02, 0.0141421356], pools, [0.03] * 3, [np.full(200, 0.02)] * 3, [0])
    assert found["ratios"] == pytest.approx([1.5, 1, 1]) and found["Q"] == pytest.approx(3.5 / 3) and found["half_Q"] == pytest.approx(1.5)
    assert found["pools_below_the_real_one"][:2] == [200, 0] and found["Q_range"][0] < found["Q"] < found["Q_range"][1] and found["luck_range"][0] < 1 < found["luck_range"][1]


@pytest.mark.parametrize("word, marks, five, K, larger, price", [
    ("the comparison was unlike", [], reading(1.0), 1.0, 900, "D76's price stands"), ("the comparison was unlike", ["but not with all five"], reading(1.5), 1.0, 900, "price open"),
    ("explained only together", [], reading(1.0), 1.0, 800, "the arithmetic holds"), ("explained only together", [], reading(1.0), 1.0, 1200, "the arithmetic holds"),
    ("explained only together", [], reading(1.0), 1.0, 560, "the arithmetic was too high"), ("explained only together", [], reading(1.0), 1.0, None, "the arithmetic was too low"),
    ("explained only together", [], reading(1.0), 1.2, 900, "price open"), ("explained only together", [], reading(1.0, half=1.2), 1.0, 900, "price open"), ("too wide", [], reading(0.8), 1.0, 900, "price open")])
def test_every_word_of_the_price(word, marks, five, K, larger, price):
    q1 = {"word": word, "marks": marks, "settings": {"base": reading(1.0), "all five": five}}
    assert run.price_word(q1, {"base": {"Q": 1.0}, "all five": {"Q": K}}, larger) == price


# ---------------------------------------------------------------- parts, files and the gate

def test_the_parts():
    dials, work = run.dial_stages(), run.work_stages()
    assert [len(stage) for stage in dials] == [4 * 3 * (7 + 1), 6, 4 * 3 * (7 + 1)] and len(set(sum(dials + work, []))) == len(sum(dials + work, []))
    assert [len(stage) for stage in work] == [4 * 3 * 18 + 24 + 24 + 12 * 4 + 8 * 2, 6 + 20 * 4 + 27 * 8 + 4 * 3]
    assert {part.split()[0] for part in sum(dials + work, [])} == set(run.MAKERS)


def test_no_part_runs_without_the_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "run_part", lambda *_: pytest.fail("a part ran without the checks"))
    for part in ("work", "write", "tuned"):
        with pytest.raises(SystemExit, match="have not all held"):
            run.main(part, str(tmp_path))
    for letter in run.LINES:
        (tmp_path / f"check-{letter}.json").write_text(json.dumps({"program": run.program_sha(), "holds": True}))
    with pytest.raises(SystemExit, match="642 parts are missing"):
        run.main("write", str(tmp_path))
    (tmp_path / "check-d.json").write_text(json.dumps({"program": run.program_sha(), "holds": False}))
    with pytest.raises(SystemExit, match="have not all held"):
        run.main("work", str(tmp_path))
    with pytest.raises(SystemExit, match="outside the repository"):
        run.main("check", str(REPO / "results"))


def test_two_processes_share_the_parts_and_wait_for_each_other(tmp_path, monkeypatch):
    made = []
    monkeypatch.setattr(run, "run_part", lambda part, folder: made.append(part) or run.file_of(folder, part).touch())
    monkeypatch.setattr(run.time, "sleep", lambda _: [run.file_of(tmp_path, part).touch() for part in ("b 1", "d 1")])
    run.run_stages(tmp_path, 0, [["a 1", "b 1", "c 1", "d 1"], ["e 1", "f 1"]])
    assert made == ["a 1", "c 1", "e 1"]
    run.run_stages(tmp_path, 1, [["a 1", "b 1", "c 1", "d 1"], ["e 1", "f 1"]])
    assert made == ["a 1", "c 1", "e 1", "f 1"]


def test_a_small_run_from_dials_to_words(tmp_path, monkeypatch, capsys):
    """Every part with a few pools and tries, then results.json. It looks at names and shapes and at no number."""
    for name, value in {"POOLS": 2, "BLOCK": 1, "TRIES_A_POOL": 4, "INTERVALS": 2, "DEALS": 5, "KNOWING_POOLS": 2, "KNOWING_TRIES": 2, "PRICE_TRIES": 2, "PRICE_BLOCK": 1, "PLANT_BLOCK": 200,
                        "DESIGNS": {(1, 10): (80, 120), (6, 10): (80, 160)}, "D69_TRIES": (400, 400, 1600), "RESULTS": tmp_path / "results.json"}.items():
        monkeypatch.setattr(run, name, value)
    monkeypatch.setattr(run, "planting_pools", lambda pairs: 200)
    makers, rng = dict(run.MAKERS), stream(30)
    fake = {"shares": np.ones((2, 6)), "readable": True, "counted": 80.0, "failing": 200}
    monkeypatch.setitem(run.MAKERS, "count", lambda folder, *numbers: [fake | {"leads": rng.random((2, 6, 3)), "scores": rng.random((2, 9))} for _ in range(500)])
    monkeypatch.setitem(run.MAKERS, "plant", lambda folder, *numbers: [{"scores": np.linspace(0.05, 0.2, 11) * np.ones((2, 1))}])
    monkeypatch.setitem(run.MAKERS, "d69", lambda folder, cell, block: [{"readable": True, "shares": np.array([0.5, 0.01, 0.01])}] * 200)
    monkeypatch.setitem(run.MAKERS, "d67", lambda folder, cell, block: [{"leads": np.zeros((8 if cell < 3 else 1, 3))}] * 200)
    monkeypatch.setattr(run, "largest_thousandth", lambda *_: 20)
    for stage in run.dial_stages():
        for part in stage:
            run.run_part(part, tmp_path)
    for letter in run.LINES:
        (tmp_path / f"check-{letter}.json").write_text(json.dumps({"program": run.program_sha(), "holds": True}))
    for part in sum(run.work_stages(), []):
        run.run_part(part, tmp_path)
    assert len(makers["count"](tmp_path, 1, 10, 80, 60, 0)) == 1
    monkeypatch.setattr(run, "tuned_price", lambda folder: {"chance_to_name_the_pair": None})
    run.main("write", str(tmp_path))
    result = json.loads((tmp_path / "results.json").read_text())
    assert set(result["question_1"]["settings"]) == set(run.SETTINGS) and set(makers) == set(run.MAKERS)
    assert len(result["price"]["cells"]["tree form"]) == 4 and result["d69"]["word"] == "moves" and result["d67"]["word"] == "moves"
    assert "Q (error)" in capsys.readouterr().out


def test_only_the_manifest_and_stored_totals_are_opened():
    watch = """
import runpy, sys
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event == "open" else None)
found = runpy.run_path(sys.argv[1], run_name="watched")
pool = found["made_up"](found["np"].random.default_rng([7712]), found["plan_of"](found["SETTINGS"]["all five"], 0))
found["made_rows"](pool, found["makings_of"](found["SETTINGS"]["all five"], 0, 0.02), (0.3, 0.3), 0.6, [7713], 0)
pool.weights, pool.whole
print(*sorted(path for path in opened if path.startswith(sys.argv[2]) and not path.endswith((".py", ".pyc")) and ".pyc." not in path), sep="\\n")
"""
    out = subprocess.run([sys.executable, "-c", watch, str(RUN), str(REPO)], capture_output=True, text=True, check=True, cwd=REPO)
    stored = ("d64-object-words", "d72-one-grouping-rule", "d74-false-winners-equal-lists", "d76-price-of-a-clean-answer")
    assert out.stdout.split() == [str(REPO / path) for path in ("configs/rollout/f2d-test-simlingo.manifest.json", *(f"results/h21/{name}/results.json" for name in stored))]
