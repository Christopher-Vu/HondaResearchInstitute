"""D76 (results/h21/d76-price-of-a-clean-answer): the grid and pools are the plan's, the scorer is the study's, both parts, the coverage and every
word are read at the plan's own limits, a planted link is read off a curve made by hand, only the manifest and two stored files of totals are opened,
and no part runs without the check. The second program (second.py) gives the same scores, shares, links, numbers and words from the same input."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d76-price-of-a-clean-answer/run.py"


def loaded(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run, second = loaded("d76_price_run", RUN), loaded("d76_price_second", RUN.with_name("second.py"))
HALF_LINKS = [0.9] * 3


# ---------------------------------------------------------------- pools, texts, lists and the scorer

def test_the_grid_is_the_plans():
    assert len(run.GRID) == 73 and len(set(run.GRID)) == 73 and len(run.SIDES) == 20 and len(run.DESIGNS) == 7 and len(run.PAIRS) == 11
    assert [run.drives_a_pair(seeds) for seeds in (1, 3, 6)] == pytest.approx([1, 1.994, 3.458], abs=5e-4)
    side = [run.Cell(line, *run.SIDE_DESIGN, pairs).shape[2] for line in (run.MAIN, run.MORE) for pairs in run.SIDE_PAIRS]
    assert side == [346, 692, 1383, 2075, 714, 1071, 2142, 2856]
    assert sum(cell.shape[2] for cell in run.GRID) == 66_477
    assert [len(stage) for stage in run.stages()] == [12, 2 * (73 + 12), 4 * 93]


@pytest.mark.parametrize("cell", [run.Cell(0, 1, 2, 20), run.Cell(0, 6, 2, 60), run.Cell(0, 3, 5, 40), run.Cell(run.MORE, 6, 5, 40), run.Cell(0, 6, 10, 40)])
def test_a_pool_has_the_planned_totals(cell):
    pool, _ = cell.pool(0, 7650)
    types, pairs, failing, _, copies = cell.shape
    assert (len(pool.units), len(pool.labels), len(pool.pair), len(pool.whole.routes)) == (types, pairs, failing, 200 * cell.seeds * copies)
    assert pool.hits.min() >= 1 and pool.hits.sum() == sum(len(pool.model.failing_slice(unit)) for unit in pool.units)
    assert np.bincount(pool.labels, pool.hits).min() >= 5


def test_the_streams_are_the_plans():
    pairs = lambda pool: [pool.pairs, pool.pair.tolist()]
    main, more = run.Cell(0, 6, 5, 40), run.Cell(run.MORE, 6, 5, 40)
    for cell, planting, stream in ((main, False, 1), (main, True, 3), (more, False, 8), (more, True, 9), (run.Cell(run.NESTED, 6, 5, 40), False, 1)):
        model, units = run.d69.made_up_pool(np.random.default_rng([7651, stream, 6, 5, 40, 3]), cell.shape)
        assert pairs(cell.pool(3, 7651, planting)[0]) == pairs(run.MadeUpPool(model, units, 2))


@pytest.mark.parametrize("line", range(6))
def test_the_scorer_gives_h29s_leads_and_d63s_shuffled_scores(line):
    cell = run.Cell(line, 6, 5, 40)
    assert run.line_c([cell])["holds"]
    pool, rng = cell.pool(5, 7652)
    rows = run.made_rows(cell, pool.model, HALF_LINKS, 5, 7652)
    table = run.d63.Table(pool.model, dict(enumerate(rows)), pool.units)
    dealt = np.vstack([table.labels[None], table.deal(run.d63.MATCHED, run.DEALS, rng)])
    theirs = table.scores(dealt)
    pool, rng = cell.pool(5, 7652)
    mine = run.measured(pool, rows, run.AGAINST, rng)
    leads = np.array([theirs[run.d63.LOCKED, a] - theirs[run.d63.LOCKED, b] for a, b in run.AGAINST])
    np.testing.assert_allclose(mine["leads"][:, 0], leads[:, 0], atol=1e-12)
    assert mine["shares"].tolist() == [float(run.d63.shares(lead[1:], lead[0])) for lead in leads]
    assert mine["readable"] == (run.d66.unread(table) is None)


def test_texts_and_equal_rows():
    assert run.line_d()["holds"]


def test_a_pair_knows_as_a_whole_or_each_drive_for_itself():
    pool, _ = run.Cell(0, 6, 5, 80).pool(0, 7653)
    said = {line: run.names_a_type(pool.model, run.texts_of(pool.model, np.random.default_rng(1), 0.5, line)) for line in (run.MAIN, run.BY_DRIVE)}
    assert all(len(kinds) == 1 for kinds in said[run.MAIN].values()) and any(len(kinds) == 2 for kinds in said[run.BY_DRIVE].values())


def test_the_order_of_the_random_draws():
    """The plan's order, written out: one number a pair that fails with the object, then one for each drive that names no type."""
    pool, _ = run.Cell(0, 6, 5, 40).pool(0, 7654)
    mine, rng = run.whole_pairs(pool.model, np.random.default_rng(3), 0.3), np.random.default_rng(3)
    pairs = []
    for r in pool.model.routes:
        if r["role"] == "pilot_slice" and r["pair"] not in pairs:
            pairs.append(r["pair"])
    known = dict(zip(pairs, rng.random(len(pairs)) < 0.3))
    for r in pool.model.routes:
        if r["role"] == "pilot_slice" and known[r["pair"]]:
            assert mine[r["id"]] == r["practice_gaps"][0]
        else:
            assert mine[r["id"]] == (r["pair"] if rng.random() < 0.6 else r["id"])


def test_same_pairs_means_the_same_pairs_and_some_more():
    cell = run.Cell(run.SAME_PAIRS, 6, 5, 40)
    pool, _ = cell.pool(0, 7655)
    numbers = np.random.default_rng([7655, 2, run.SAME_PAIRS, 6, 5, 40, 0, 9]).random(len(pool.pairs))
    knows = [{pair for pair, said in run.names_a_type(pool.model, run.whole_pairs(pool.model, np.random.default_rng(seed), link, numbers)).items() if said == {True}}
             for seed, link in ((1, 0.3), (2, 0.3), (3, 0.5))]
    assert knows[0] == knows[1] < knows[2]


def known_pairs(model, texts: dict) -> set:
    return {pair for pair, said in run.names_a_type(model, texts).items() if True in said}


def test_the_nine_rows_are_the_plans(monkeypatch):
    """Rows 0 to 2 and 3 to 5 have the links of part 1, rows 6 to 8 the planted ones over rows 3 to 5. Each row draws from its own stream."""
    assert run.AGAINST == [(0, 3), (1, 4), (2, 5), (6, 3), (7, 4), (8, 5)]
    drawn = []
    monkeypatch.setattr(run, "lists_of", lambda model, names, rng, line: drawn.append(rng.random()) or names)
    knows = {}
    for line in (run.MAIN, run.SAME_PAIRS):
        cell = run.Cell(line, 6, 5, 80)
        pool, _ = cell.pool(0, 7660)
        texts = run.made_rows(cell, pool.model, [0.5, 0.7, 0.9], 0, 7660)
        knows[line] = [known_pairs(pool.model, one) for one in texts]
        shares = [len(known) / len(run.names_a_type(pool.model, texts[0])) for known in knows[line]]
        assert shares == pytest.approx([0, 0.3, 0.6, 0, 0.3, 0.6, 0.5, 0.7, 0.9], abs=0.12) and shares[0] == shares[3] == 0
        assert all(one != other for n, one in enumerate(texts) for other in texts[:n])
    own, same = knows[run.MAIN], knows[run.SAME_PAIRS]
    assert own[1] != own[4] and not own[4] <= own[7]
    assert same[1] == same[4] < same[7] and same[2] == same[5] < same[8]
    first, texts = drawn[:9], run.made_rows(run.Cell(0, 6, 5, 80), pool.model, [0.5, 0.7, 0.9], 0, 7660, again=True)
    assert drawn[18:] == [np.random.default_rng([7660, 5, 6, 5, 80, 0, row]).random() for row in range(6)] and not set(first) & set(drawn[18:])
    assert [known_pairs(pool.model, one) for one in texts] == own[:6], "second groups keep the texts"


def test_nested_lists_hold_one_another_and_waste_no_place():
    pool, _ = run.Cell(0, 6, 5, 80).pool(0, 7661)
    texts = run.whole_pairs(pool.model, np.random.default_rng(1), 0.3)
    separate, nested = (run.lists_of(pool.model, texts, np.random.default_rng(2), line) for line in (run.MAIN, run.NESTED))
    assert len(separate) == len(nested) == 6
    for groups in ([set(group) for group in one] for one in separate):
        assert sum(map(len, groups)) == len(set().union(*groups)) == len(texts)
    for groups in ([set(group) for group in one] for one in nested):
        assert len(groups) == 10 and len(groups[0] | groups[1]) == len(texts) == len(groups[0]) + len(groups[1])
        assert min(len(groups[0]), len(groups[1])) > 0.2 * len(texts), "a wasted place would hold one drive"
        assert all(not one & other or one <= other or other <= one for one in groups for other in groups)


def test_one_grouping_is_the_first_list_and_second_groups_keep_the_texts():
    main, one = run.Cell(0, 6, 5, 40), run.Cell(run.ONE, 6, 5, 40)
    pool, _ = main.pool(0, 7656)
    six, first = (run.made_rows(cell, pool.model, HALF_LINKS, 0, 7656) for cell in (main, one))
    assert [row[:1] for row in six] == first and {len(row) for row in six} == {6}
    perfect = [run.lists_of(pool.model, {r["id"]: r["pair"] for r in pool.model.routes}, np.random.default_rng(n)) for n in (1, 2)]
    pair_of = {r["id"]: r["pair"] for r in pool.model.routes}
    assert perfect[0] != perfect[1]
    for groups in (group for row in perfect for group in row):
        assert sum(len({pair_of[route] for route in group}) for group in groups) == len(pool.pairs)
    assert run.second_leads(main, pool, HALF_LINKS, 0, 7656).shape == (3,)


# ---------------------------------------------------------------- planting

def test_a_link_is_read_off_a_rising_curve():
    curve = np.array([0.10, 0.12, 0.11, 0.14, 0.18, 0.22, 0.26, 0.30, 0.34, 0.38, 0.42])
    links = run.planted_links(curve)
    assert links == pytest.approx([0.3 + 0.1 * 0.01 / 0.04, 0.4 + 0.1 * 0.01 / 0.04, 0.6 + 0.1 * 0.05 / 0.04])
    dip = np.array([0.10, 0.12, 0.14, 0.11, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36, 0.40])
    assert run.planted_links(dip)[1] == pytest.approx(0.4 + 0.1 * 0.03 / 0.04), "at 30% the curve must not lie below its value at 20%"
    short = np.linspace(0.1, 0.18, 11)
    assert run.planted_links(short)[0] == pytest.approx(0.05 / 0.08) and run.planted_links(short)[2] is None


def test_all_links_of_a_planting_pool_share_one_stream():
    cell = run.Cell(0, 6, 5, 40)
    found = run.planting_pool(cell, 1, 7657)
    pool, _ = cell.pool(1, 7657, planting=True)
    rng = np.random.default_rng([7657, 4, 0, 6, 5, 40, 1])
    rows = [run.lists_of(pool.model, run.whole_pairs(pool.model, rng, 0.7), rng)]
    six, first = run.point_scores(pool, rows)
    assert (found["six"][7], found["first"][7]) == pytest.approx((six[0], first[0]), abs=1e-15) and len(found["six"]) == 11


# ---------------------------------------------------------------- the counts

def test_both_parts_at_their_edges():
    low, high = np.array([-0.03, -0.0301, -0.018, -0.03, 0.001]), np.array([0.03, 0.02, 0.038, 0.0301, 0.032])
    assert run.near_zero(low, high).tolist() == [True, False, False, False, False]
    assert run.near_zero(low - 1e-13, high + 1e-13).tolist()[0]
    assert run.no_longer(low, high).tolist() == [True, True, True, False, True]
    assert run.above_zero(np.array([0.0, 1e-13, 1e-9, -1e-9])).tolist() == [False, False, True, False]


def test_coverage_and_the_side_of_the_misses():
    low, high = np.array([-0.1, 0.01, -0.2, 0.0, -0.3]), np.array([0.1, 0.2, -0.1, 0.1, 0.0])
    assert run.coverage(low, high, 0.0) == {"covered": 3, "interval_above_truth": 1, "interval_below_truth": 1}
    assert run.coverage(low, high, 0.05) == {"covered": 3, "interval_above_truth": 0, "interval_below_truth": 2}


def handmade(leads: np.ndarray, half: float) -> dict:
    """1,000 tries in which all six leads are alike and every interval has the same half width."""
    lead = np.repeat(leads[:, None], 6, 1)
    return {"leads": np.stack([lead, lead - half, lead + half], 2), "shares": np.full((1000, 6), 0.05), "readable": np.arange(1000) >= 10,
            "scores": np.tile([0.1, 0.12, 0.16, 0.1, 0.14, 0.18, 0, 0, 0], (1000, 1)), "again": np.where(np.arange(1000)[:, None] < 250, lead[:, :3] + 0.01, np.nan),
            "counted": np.full(1000, 40.0), "failing": np.full(1000, 100)}


def test_a_cell_is_counted_as_the_plan_says():
    leads = np.linspace(-0.02, 0.02, 1000)
    cell = run.cell_counts(handmade(leads, 0.015), [0.2, 0.5, None])
    assert cell["readable"] == 990 and cell["lift"] == pytest.approx([0, 0.03, 0.07]) and cell["share_of_counted_types"] == pytest.approx(0.4)
    part = cell["no_lead"][0]
    assert part["clean"] == (np.abs(leads) <= 0.015).sum() and part["looser"] == 1000 and part["covered"] == (np.abs(leads) <= 0.015).sum()
    reach = 1.96 * leads.std()
    assert part["yardstick"] == (np.abs(leads) <= 0.03 - reach).sum() and part["yardstick_covered"] == 1000
    assert part["kept_margin"] == pytest.approx(np.sort(np.abs(leads))[799] + 0.015) and part["spread"] == pytest.approx(leads.std())
    assert part["middle_minus_lead"] == pytest.approx(0, abs=1e-12)
    assert part["luck_reach"] == pytest.approx(3.24 * 0.01 / 2 ** 0.5) and part["luck_share"] == pytest.approx(0.00005 / leads.var())
    assert (part["yes"], part["yes_half"]) == (990, 0) and part["interval_above_truth"] == part["interval_below_truth"] == (leads > 0.015).sum()
    lead = cell["lead"][0]
    assert lead["found"] == (leads > 0.015).sum() and lead["found_at_goal"] == 1000 and lead["off_goal"] and lead["link"] == 0.2
    assert lead["yardstick"] == 0, "1.96 times the scatter is 0.0226, and no lead is above 0.02"
    further = run.cell_counts(handmade(leads + 0.01, 0.015), [0.2, 0.5, None])["lead"][0]
    assert further["yardstick"] == (leads + 0.01 > reach).sum() and further["yardstick_covered"] == 1000
    assert [cell["lead"][2][key] for key in ("found", "found_at_goal", "yardstick", "yes")] == [0] * 4


# ---------------------------------------------------------------- the numbers and the words

def cell_of(clean=(1000,) * 3, found=(1000,) * 3, covered=(950,) * 6, kept=0.02, luck=0.01, **more) -> dict:
    part = {"looser": 1000, "yardstick": 1000, "yes": 40, "kept_margin": kept, "luck_reach": luck, "luck_share": 0.5, "off_goal": False}
    return {"readable": 1000, "no_lead": [part | {"clean": n, "covered": c} | more for n, c in zip(clean, covered)],
            "lead": [part | {"found": n, "found_at_goal": n, "covered": c, "yes": 1000} | more for n, c in zip(found, covered[3:])]}


def table_of(first_good: dict, covered: dict | None = None) -> dict:
    """design -> the size from which all counts are 1,000, else 100. covered: (design, size) -> six coverage counts."""
    return {design: {pairs: cell_of(*[(1000 if first_good.get(design) and pairs >= first_good[design] else 100,) * 3] * 2,
                                    covered=(covered or {}).get((design, pairs), (950,) * 6)) for pairs in run.PAIRS if (*design, pairs) not in run.NOT_RUN}
            for design in run.DESIGNS}


@pytest.mark.parametrize("count, reached, marked", [(774, False, False), (775, False, True), (799, False, True), (800, True, True), (824, True, True), (825, True, False)])
def test_the_limit_of_800(count, reached, marked):
    cells = {20: cell_of((100,) * 3), 40: cell_of((900, count, 900)), 60: cell_of()}
    size = run.sizes({(6, 5): cells}, "review")[6, 5]
    assert size == (40 if reached else 60) and bool(run.at_the_line(cells, size)) == marked


def test_every_larger_size_must_do_it_too():
    cells = {20: cell_of(), 40: cell_of(), 60: cell_of(found=(1000, 799, 1000)), 80: cell_of(), 100: cell_of()}
    table = {(6, 5): cells}
    assert run.sizes(table, "review") == {(6, 5): 80} and run.sizes(table, "review", (0,)) == {(6, 5): 20}
    assert run.sizes(table, "part 1 alone") == {(6, 5): 20} and run.sizes(table, "part 2 alone") == {(6, 5): 80}
    cells[100] = cell_of((0, 1000, 1000))
    assert run.sizes(table, "review") == {(6, 5): None}


@pytest.mark.parametrize("count, holds", [(929, False), (930, True)])
def test_the_limit_of_930(count, holds):
    good = (950,) * 5
    table = {(6, 5): {60: cell_of(covered=(*good, count)), 80: cell_of(), 100: cell_of(covered=(*good, 929))}}
    assert run.honest_sizes(table) == {(6, 5): 60 if holds else 80}
    assert run.by_design(table | {(6, 5): table[6, 5] | {400: cell_of()}}, (6, 5))["larger_sizes_without_coverage"] == [100]


def test_the_reviews_number_and_the_one_with_coverage():
    bad = {((6, 2), pairs): (900,) * 6 for pairs in run.PAIRS}
    found = run.answers(table_of({(6, 2): 100, (6, 5): 160, (1, 5): 160}, bad))
    assert found["review"] == {"pairs": 100, "designs": [(6, 2)]} and found["with_5_or_10_types"] == {"pairs": 160, "designs": [(1, 5), (6, 5)]}
    assert found["with_coverage"]["pairs"] == 160 and (found["first_word"], found["second_word"]) == (run.ABOVE, run.MORE_PAIRS)
    shared = run.answers(table_of({(6, 2): 100, (6, 5): 100}, bad))
    assert shared["review"]["designs"] == [(6, 2), (6, 5)] and shared["second_word"] == run.KEEPS
    nowhere = run.answers(table_of({(6, 2): 100}, bad))
    assert nowhere["second_word"] == run.NONE_HONEST and nowhere["with_coverage"]["pairs"] is None
    nothing = run.answers(table_of({}))
    assert (nothing["first_word"], nothing["second_word"], nothing["review"]["pairs"]) == (run.ABOVE, run.NO_SIZE, None)
    assert nothing["margins"]["pairs_by_arithmetic"] == pytest.approx(400 * (0.02 / 0.03) ** 2) and not nothing["luck_alone_breaks_the_bar"]
    assert nothing["each_strength_alone_by_other_rules"]["matched shuffle"]["strong"]["pairs"] == 20


def test_every_word():
    assert [run.first_word(80, [20, 20, 80]), run.first_word(100, [100, 100, 100]), run.first_word(None, [None, 100, None]), run.first_word(None, [80, None, None]),
            run.first_word(100, [100, 80, 100])] == [run.BELOW, run.ABOVE, run.ABOVE, run.MIXED, run.MIXED]
    assert [run.second_word(*pair) for pair in ((100, 100), (100, 160), (100, None), (None, None))] == [run.KEEPS, run.MORE_PAIRS, run.NONE_HONEST, run.NO_SIZE]


def test_a_side_line_on_the_other_side_of_80():
    table = table_of({(6, 5): 160})
    good = lambda first: {pairs: cell_of(*[(1000 if pairs >= first else 0,) * 3] * 2) for pairs in run.SIDE_PAIRS}
    found = run.side_answers(table, {"near": good(80), "far": good(240)})
    assert found["main line"]["review"] == 160 and [found[name]["other_side_of_80"] for name in ("main line", "near", "far")] == [False, True, False]


def test_likeness_and_the_label():
    rng = np.random.default_rng(0)
    lead = rng.normal(0, 0.01, (1000, 3))
    half = np.array([0.03, 0.04, 0.06])
    tries = {"leads": np.stack([lead, lead - half, lead + half], 2), "scores": np.tile([0.1, 0.13, 0.17] * 2, (1000, 1)), "counted": np.full(1000, 100.0),
             "list_spread": np.tile([0.01, 0.02, 0.03] * 2, (1000, 1)), "always": np.full(1000, 16), "failing": np.full(1000, 250)}
    real = {"half_widths": (0.05, 0.06), "spread": 0.02, "half_width_none": 0.03, "lift": 0.05}
    pool = run.like_pool(tries, real)
    assert pool["half_width_at_real_lift"] == pytest.approx(0.05) and pool["width_ratio"] == pytest.approx(1.1) and pool["spread_ratio"] == pytest.approx(2, rel=0.1)
    assert run.like_pool(tries, real | {"lift": 0.09})["half_width_at_real_lift"] == pytest.approx(0.06)
    assert pool["narrower_made_up_intervals"][0] == [1000, 1000, 0] and pool["share"] == pytest.approx(0.4)
    kind = {"width_ratio": 0.9, "spread_ratio": 1.0, "lift": [0, 0.03, 0.062]}
    assert run.likeness({"one": kind | {"width_ratio": 1.1, "spread_ratio": 0.9}})["lower_bound"], "one ratio above 1 is enough"
    assert not run.likeness({"one": kind})["lower_bound"] and run.likeness({"one": kind | {"spread_ratio": 1.1}})["factor"] == pytest.approx(1.21)
    assert run.likeness({"one": kind})["nearest_strength"] == "strong" and run.likeness({"one": kind | {"lift": [0, 0.03, 0.1]}})["strong_outside_the_real_rows"] == ["one"]


def test_faults_are_named():
    part = {"mean_lead": 0.0012, "spread": 0.01, "yes": 50}
    fine = {"readable": 1000, "no_lead": [part, part, part]}
    assert run.faults({"cell": fine}) == []
    shifted, loud = part | {"mean_lead": -0.0013}, part | {"yes": 78}
    assert len(run.faults({"cell": fine | {"no_lead": [loud, part, shifted]}})) == 2 and not run.faults({"cell": {"readable": 99, "no_lead": [loud, part, part]}})


# ---------------------------------------------------------------- parts, files and the whole reading

def test_no_part_runs_without_the_check(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "run_part", lambda *_: pytest.fail("a part ran without the check"))
    for part in ("work", "write"):
        with pytest.raises(SystemExit, match="check has not been run"):
            run.main(part, str(tmp_path))
    good = {"program": run.program_sha()} | {line: {"holds": True} for line in "abcd"}
    for broken in ({"program": "another"}, {"c": {"holds": False}}):
        (tmp_path / "check.json").write_text(json.dumps(good | broken))
        with pytest.raises(SystemExit, match="check has not been run"):
            run.require_check(tmp_path)
    (tmp_path / "check.json").write_text(json.dumps(good))
    with pytest.raises(SystemExit, match="554 parts are missing"):
        run.main("write", str(tmp_path))
    with pytest.raises(SystemExit, match="outside the repository"):
        run.main("check", str(REPO / "results"))


def test_all_parts_are_read_and_the_words_come_out(tmp_path, monkeypatch, capsys):
    """Parts made by hand: rows without a lead lie at 0, planted ones at 0.05, and only from 160 pairs on are the intervals narrow."""
    monkeypatch.setattr(run, "RESULTS", tmp_path / "results.json")
    (tmp_path / "check.json").write_text(json.dumps({"program": run.program_sha()} | {line: {"holds": True} for line in "abcd"}))
    save = lambda part, **arrays: np.savez(run.file_of(tmp_path, part), program=run.program_sha(), **arrays)
    rng, scores = np.random.default_rng(0), np.array([0.1, 0.13, 0.17] * 3)
    like, plant, count = run.stages()
    for part in like:
        lead = rng.normal(0, 0.01, (250, 3))
        save(part, leads=np.stack([lead, lead - 0.05, lead + 0.05], 2), scores=np.tile(scores[:6], (250, 1)), list_spread=np.ones((250, 6)),
             counted=np.full(250, 80.0), always=np.zeros(250), failing=np.full(250, 200))
    for part in plant:
        save(part, six=np.tile(np.linspace(0.1, 0.3, 11), (200, 1)), first=np.tile(np.linspace(0.1, 0.14, 11), (200, 1)))
    for part in count:
        lead = rng.normal([0, 0, 0, 0.05, 0.05, 0.05], 0.004, (250, 6))
        half = 0.02 if int(part.split()[4]) >= 160 else 0.04
        save(part, leads=np.stack([lead, lead - half, lead + half], 2), shares=np.full((250, 6), 0.01 if int(part.split()[4]) >= 60 else 0.2), readable=np.ones(250, bool),
             scores=np.tile(scores, (250, 1)), again=np.full((250, 3), 0.001 if part.endswith(" 0") else np.nan), counted=np.full(250, 80.0), failing=np.full(250, 200))
    run.main("write", str(tmp_path))
    found = json.loads((tmp_path / "results.json").read_text())["answers"]
    assert (found["first_word"], found["review"]["pairs"], len(found["review"]["designs"])) == (run.ABOVE, 160, 7)
    assert found["other_rules"]["matched shuffle"]["pairs"] == 60 and found["other_rules"]["honest interval"]["pairs"] == 20
    lines = json.loads((tmp_path / "results.json").read_text())["side_lines"]
    assert lines["one grouping"]["review"] is None and lines["nested lists"]["review"] == 160, "one grouping cannot reach 0.05 on this curve"
    assert "more than 400" not in capsys.readouterr().out.split("\n\n")[0]


def test_only_the_manifest_and_two_files_of_totals_are_opened():
    watch = """
import runpy, sys
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event == "open" else None)
found = runpy.run_path(sys.argv[1], run_name="watched")
cell = found["Cell"](0, 6, 5, 40)
found["one_try"](cell, [0.9] * 3, 0, 7658), found["planting_pool"](cell, 0, 7658), found["like_try"](0, 0, 7658)
found["d69"].TRIES = found["d67"].TRIES = 2
found["line_a"](), found["line_b"]()
print(*sorted(path for path in opened if path.startswith(sys.argv[2]) and not path.endswith((".py", ".pyc")) and ".pyc." not in path), sep="\\n")
"""
    out = subprocess.run([sys.executable, "-c", watch, str(RUN), str(REPO)], capture_output=True, text=True, check=True, cwd=REPO)
    assert out.stdout.split() == [str(REPO / path) for path in ("configs/rollout/f2d-test-simlingo.manifest.json", "results/h21/d67-rule-by-pool-size/results.json",
                                                                "results/h21/d69-smallest-usable-test/results.json")]


def test_d67s_and_d69s_tries_come_out_one_by_one():
    for attempt in range(3):
        mine, before = run.d67_try(attempt), run.d67.one_try(0, attempt)
        assert mine["readable"] != before["unread"]
        for n, column in enumerate(run.d67.COLUMNS):
            assert mine["leads"][n, 0] == pytest.approx(before[column]["lead"], abs=1e-12) and (mine["shares"][n] <= 0.05) == before[column]["matched"]
            assert run.d67.d62.lead_word(mine["leads"][n, 1:].tolist()) == before[column]["word"]
        reason, yes = run.d69.one_try(list(run.d69.SHAPES).index(run.D69_CELL), attempt)
        assert (run.d69_try(attempt)["shares"] <= 0.05).tolist() == yes and reason is None


# ---------------------------------------------------------------- the two programs against each other

@pytest.mark.parametrize("line", range(6))
def test_both_programs_score_one_pool_alike(line, monkeypatch):
    """The first program's pool, lists and shuffles through the second one's scorer, interval, share and rule for unreadable pools."""
    monkeypatch.setattr(second, "PAIR_SEED", 0)
    second.pair_draws.cache_clear()
    cell = run.Cell(line, 6, 5, 40)
    pool, rng = cell.pool(1, 7670)
    rows = run.made_rows(cell, pool.model, HALF_LINKS, 1, 7670)
    mine, (can_read, dealt) = run.measured(pool, rows, run.AGAINST, rng), run.MadeUpPool.deals(*cell.pool(1, 7670))  # the same shuffles once more
    place = {pair: n for n, pair in enumerate(sorted(run.pair_draws(pool.copies)[0]))}
    same = second.Failures(None, pool.pair, None, np.where(pool.counted, pool.pair, -1), np.array([place[pair] for pair in pool.pairs]),
                           np.arange(len(pool.labels)), pool.labels, pool.hits.astype(int))
    members = [[(10 * run_ + rank, pool.index[route]) for run_, groups in enumerate(row) for rank, group in enumerate(groups) for route in group] for row in rows]
    lists = second.Lists(same, [tuple(np.array(one).T) for one in members], len(rows[0]))
    score, shuffled = second.middle(lists.drawn(second.pair_draws(pool.copies)[same.weight_row])), second.middle(lists.dealt(dealt.T))
    second.pair_draws.cache_clear()
    for (a, b), lead, share in zip(run.AGAINST, mine["leads"], mine["shares"]):
        theirs, null = score[a] - score[b], shuffled[a] - shuffled[b]
        assert lead == pytest.approx([theirs[0], *np.percentile(theirs[1:], (2.5, 97.5))], abs=1e-12)
        assert share == pytest.approx(((null[1:] >= null[0] - 1e-9).sum() + 1) / 200)
    assert mine["readable"] == can_read == second.readable(same)


def test_both_programs_plan_the_same_cells_and_links():
    names = [*run.LINES.values()]
    assert {(names[c.line - 1] if c.line else "main", *c.size, *c.shape) for c in [*run.GRID, *run.SIDES]} == {(*c, *second.shape(c)) for c in second.GRID + second.SIDE}
    rng = np.random.default_rng(7671)
    for _ in range(200):
        curve = np.sort(rng.uniform(0.1, 0.4, 11)) + rng.normal(0, 0.01, 11)
        mine, theirs = run.planted_links(curve), [second.planted_link(curve, link) for link in run.KNOWN]
        assert [link is None for link in mine] == [link is None for link in theirs]
        assert [link for link in mine if link is not None] == pytest.approx([link for link in theirs if link is not None], abs=1e-12)


def both_shapes(rng) -> tuple[dict, dict]:
    """One table of random counts near the limits of 800 and 930, as each program stores it. Counts grow with the pairs, from another start in each table."""
    table, cells, start, held = {design: {} for design in run.DESIGNS}, {}, rng.uniform(640, 860), rng.uniform(915, 965)
    for cell in run.GRID:
        first = table[cell.seeds, cell.types][cell.pairs] = {"readable": 1000, "no_lead": [], "lead": []}
        other = cells[second.slug(second.Cell("main", *cell.size))] = {}
        for part, theirs in (("no_lead", "equal"), ("lead", "led")):
            for strength in run.STRENGTHS:
                middle = start + 0.55 * cell.pairs - 60 * (strength == "strong")
                success, honest, loose = np.clip(rng.normal(middle, 40, 3), 0, 1000).astype(int).tolist()
                covered = int(min(rng.normal(held, 9), 1000))
                first[part].append({"clean": success, "found": success, "found_at_goal": success, "covered": covered, "yardstick": honest, "looser": loose,
                                    "yes": honest, "kept_margin": 0.02, "luck_reach": 0.01, "luck_share": 0.5, "off_goal": False})
                other[f"{theirs} {strength}"] = {"inside": success, "found": success, "covered": covered, "short": loose, "yes": honest,
                                                "honest_inside": honest, "honest_found": honest}
    return table, cells


def test_both_programs_read_the_same_numbers_and_words():
    seen = set()
    for number in range(60):
        table, cells = both_shapes(np.random.default_rng([7672, number]))
        mine, theirs = run.answers(table), second.answer(cells)
        numbers = theirs["numbers"]
        beside = {"review": mine["review"], "coverage": mine["with_coverage"], "yardstick": mine["other_rules"]["honest interval"],
                  "looser": mine["other_rules"]["looser reading"], "shuffle": mine["other_rules"]["matched shuffle"], "five or ten types": mine["with_5_or_10_types"],
                  **{f"{name} alone": mine["each_strength_alone"][name] for name in run.STRENGTHS}}
        for name, found in beside.items():
            size, designs = numbers[name] or (None, [])
            assert (found["pairs"], sorted(found["designs"])) == (size, sorted(designs)), name
        assert (mine["first_word"], mine["second_word"]) == (theirs["first word"], theirs["second word"])
        seen.add((mine["first_word"], mine["second_word"]))
    assert {first for first, _ in seen} == {run.ABOVE, run.MIXED, run.BELOW} and {word for _, word in seen} == {run.KEEPS, run.MORE_PAIRS, run.NONE_HONEST, run.NO_SIZE}


def test_the_stored_counts_of_both_programs_give_the_same_answer():
    first, other = (json.loads(RUN.with_name(name).read_text()) for name in ("results.json", "second.json"))
    words = second.answer(other["cells"])
    assert (first["answers"]["first_word"], first["answers"]["second_word"]) == (words["first word"], words["second word"]) == (run.MIXED, run.NONE_HONEST)
    assert first["answers"]["review"] == {"pairs": 200, "designs": [[1, 10]]} and words["numbers"]["review"] == (200, [(1, 10)])
    sides = second.side_numbers(other["cells"])
    assert {name: line["review"] for name, line in first["side_lines"].items() if name != "main line"} == {name: size for name, size in sides.items() if name != "main"}
    plain = [row for row in second.pairs_of_counts(first, other) if row[3] not in second.HANGS_ON_SPREAD]
    assert plain[0][0] > 0.001 / len(plain) and min(second.spreads(first, other)) >= 0 and max(second.spreads(first, other)) < 4
