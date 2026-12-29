"""D74 (results/h21/d74-false-winners-equal-lists): the list forms, the shuffles, the planted leads, the words and the counts worked out by hand, the guard
of the gate, and the whole program once on a made-up pool. No private file is needed."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d74-false-winners-equal-lists/run.py"
spec = importlib.util.spec_from_file_location("d74_false_winners_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
views, d72, d63 = run.views, run.d72, run.d63
KINDS = ("F2D_Alpha", "F2D_Beta", "F2D_Gamma", "F2D_Delta")


def sets(groups):
    return [set(group) for group in groups]


# ---------------------------------------------------------------- a made-up pool

def made_model(pairs=32, seeds=(1, 2, 3), seed=0):
    """Pairs in four types and eight pairs in none. Drives with the object fail more often."""
    rng, routes = np.random.default_rng(seed), []
    for p in range(pairs):
        kind = KINDS[p % 4] if p < pairs - 8 else "F2D_Other"
        for s in seeds:
            for unseen in (True, False):
                routes.append({"id": f"d{s}{p:02d}{int(unseen)}777", "pair": f"road{p:02d}-s{s}", "role": "pilot_slice" if unseen else "pilot_neighbourhood", "scenario": kind,
                               "practice_gaps": [kind] if unseen else [], "neighbourhood_of": [] if unseen else [kind], "failed": bool(rng.random() < (0.7 if unseen else 0.25))})
    return views.Model("made up", routes)


def separate(ids, k, rng, left_out=0):
    """k separate groups, largest first. Every group holds at least one drive."""
    order = list(rng.permutation(ids))[left_out:]
    ends = np.sort(rng.choice(np.arange(1, len(order)), k - 1, replace=False))
    return sorted(([str(drive) for drive in group] for group in np.split(np.array(order), ends)), key=len, reverse=True)


def made_lists(model, seed=1):
    rng = np.random.default_rng(seed)
    ids = sorted(r["id"] for r in model.routes if r["failed"])
    points = {row: rng.normal(size=(len(ids), 4)) for row in d72.TREES}
    captions = {"caption": [separate(ids, k, rng, gap) for k, gap in ((10, 0), (10, 2), (8, 0), (10, 0), (9, 0), (10, 0))], "caption_round2": [separate(ids, 10, rng) for _ in range(6)]}
    kinds = [(f"{name} break", [drive for drive in ids if rng.random() < 0.4]) for name in ("one", "two", "three", "four", "five")]
    kinds.append(("no break", [drive for drive in ids if not any(drive in group for _, group in kinds)]))
    words = rng.random((len(ids), 12))
    stored = {**captions, "B3_infraction": [sorted((group for _, group in kinds), key=len, reverse=True)]}
    stored |= {row: [d72.stored_recipe(x, ids)] for row, x in points.items()}
    stored |= {row: [[g for two in zip(d72.stored_recipe(points[row], ids), d72.stored_recipe(points["query-mean"], ids)) for g in two][:10]] for row in ("m23", "m40")}
    made = {row: {"nested": [d72.nested_captions(one, words, ids) for one in runs], "ten": d72.cut_once(words, ids, 10)} for row, runs in captions.items()}
    made |= {row: {"cuts": {k: d72.cut_once(x, ids, k) for k in (8, 9, 10)}, "nested": d72.stored_recipe(x, ids)} for row, x in points.items()}
    made["B3_infraction"] = run.log_lists(kinds, ids)
    return json.loads(json.dumps({"ids": ids, "stored": stored, "made": made, "again": {}}))


@pytest.fixture(scope="module")
def table():
    model = made_model()
    return run.Table(run.Bench("P5", model, list(KINDS), 300), made_lists(model), [])


@pytest.fixture(scope="module")
def lists():
    return made_lists(made_model())


# ---------------------------------------------------------------- the four forms

def test_the_log_in_four_forms_by_hand():
    named, ids = [("hit", ["a", "b", "c", "d"]), ("lane", ["c", "d", "e"]), ("stop", ["f"])], list("fabcde")
    assert run.log_table(named, ids).tolist() == [[0, 0, 1], [1, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 0], [0, 1, 0]]
    assert run.log_table(named[::-1], ids).tolist() == run.log_table(named, ids).tolist()  # columns go by name
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(run, "TEN", 3)
        found = run.log_lists(named, ids)
    assert found["separate"] == [["a", "b", "c", "d"], ["e"], ["f"]]
    assert found["ten"] == [["c", "d", "e"], ["a", "b"], ["f"]]  # e lies 1.15 from c and d, a and b lie 1.41 from them (Ward's distance)
    assert d72.fits_tree(found["nested"], found["nested"]) and {"c", "d"} in sets(found["nested"])


def test_two_signals_become_one_tree_with_one_cut_or_many():
    ids = list("abcdefghijkl")
    near = {"one": np.repeat([0.0, 10.0], 6)[:, None] + np.arange(12)[:, None] * 0.01, "two": np.tile([0.0, 5.0], 6)[:, None]}
    found = run.tree_lists(("one", "two"), near, ids, [2, 4])
    assert sets(found["cuts"][2]) == [set("abcdef"), set("ghijkl")]
    assert sorted(map(sorted, found["cuts"][4])) == [list("ace"), list("bdf"), list("gik"), list("hjl")]
    assert sets(found["nested"])[:2] == [set("abcdef"), set("ghijkl")] and len(found["nested"]) == 10 and d72.fits_tree(found["nested"], found["nested"])


def test_which_lists_stand_behind_a_row(lists):
    of = {form: number for number, form in enumerate(run.FORMS)}
    behaviour, m23 = run.BEHAVIOUR, run.ROWS.index("m23")
    assert run.runs_of(lists, run.FIRST, of["separate"], run.FIRST) is lists["stored"]["caption"]
    assert [len(one) for one in run.runs_of(lists, behaviour, of["separate"], run.FIRST)] == [10, 10, 8, 10, 9, 10]  # as many groups as each caption run
    assert [len(one) for one in run.runs_of(lists, behaviour, of["separate"], None)] == [10]
    assert run.runs_of(lists, behaviour, of["nested"], run.FIRST) is lists["stored"]["B3_behaviour"]
    assert run.runs_of(lists, m23, of["nested"], None) == [lists["made"]["m23"]["nested"]]
    assert run.runs_of(lists, m23, of["one Ward tree"], run.FIRST) == [lists["made"]["m23"]["cuts"]["10"]]
    assert run.runs_of(lists, run.LOG, of["separate"], run.FIRST) == [lists["made"]["B3_infraction"]["separate"]]
    assert len(run.runs_of(lists, run.FIRST, of["one Ward tree"], run.FIRST)) == 1


def test_every_pair_of_rows_but_captions_with_captions(table, lists):
    assert len(table.comparisons) == 27 * 4 and (run.FIRST, run.SECOND, 0) not in table.comparisons
    less = json.loads(json.dumps(lists))
    for row in ("caption", "caption_round2"):
        del less["stored"][row]
    assert len(run.Table(table.bench, less, []).comparisons) == 15 * 4
    assert len(run.Table(table.bench, less, [["m23", 1], ["m23", 3]]).comparisons) == 15 * 4 - 2 * 5


def test_the_gate_finds_a_wrong_list(table, lists):
    assert run.line_g(table.bench, lists)["passed"]
    spoiled = json.loads(json.dumps(lists))
    spoiled["made"]["m40"]["nested"][3] = [spoiled["ids"][0], spoiled["ids"][-1]]
    spoiled["made"]["query-mean"]["cuts"]["9"][0].pop()
    assert run.line_g(table.bench, spoiled)["left_out"] == [["query-mean", run.SEPARATE], ["m40", run.NESTED]]


# ---------------------------------------------------------------- the scorer

def test_the_fast_scorer_is_the_locked_one(table, lists):
    bench = table.bench
    weights, model = views.build_pool({"x": bench.whole}, 300, 0).weights["x"], bench.whole
    types = [bench.types(bench.labels, 4)]
    for runs in (lists["stored"]["caption"], lists["stored"]["B3_infraction"], [lists["made"]["m23"]["nested"]]):
        theirs = views.model_row_scores(model, weights, runs, list(KINDS))["rank_averaged"]["score"]
        mine = np.median([bench.score(bench.matrix(one), types)[0] for one in runs], axis=0)
        assert np.abs(mine - theirs).max() <= 1e-12


def test_gate_lines_h_i_and_j_hold_on_a_made_up_pool(lists):
    model = made_model()
    whole = run.Table(run.Bench("P5", model, list(KINDS)), lists, [])
    whole.comparisons = [c for c in whole.comparisons if c[0] in (run.FIRST, run.LOG) and c[1] in (run.BEHAVIOUR, run.LOG, 6)]
    whole.sides = {key: side for key, side in whole.sides.items() if key[0] in (run.FIRST, run.BEHAVIOUR, run.LOG, 6) and key[2] in (run.FIRST, None)
                   and any(key[0] in c[:2] and key[1] == c[2] for c in whole.comparisons)}
    locked = run.ByViews(whole.bench)
    assert run.line_h(whole, lists, locked)["passed"] and run.line_i(whole, lists, locked, shuffles=1)["passed"] and run.line_j(whole)["passed"]


# ---------------------------------------------------------------- the shuffles

def test_a_shuffle_keeps_sizes_overlaps_and_gaps(table):
    streams, n = run.Streams(table.bench, 3), len(table.bench.failing)
    gaps = 0
    for groups in table.matrices:
        for order in (streams.drives(run.FIRST)[1], streams.pairs(run.BEHAVIOUR)[0]):
            held = run.seated(groups, order)
            assert np.array_equal(held @ held.T, groups @ groups.T) and (held.sum(axis=0) == 0).sum() == (groups.sum(axis=0) == 0).sum()
            assert all(np.array_equal(held[:, order[i]], groups[:, i]) for i in range(n))  # drive i's place now holds drive order[i]
            gaps += int((groups.sum(axis=0) == 0).any())
    assert gaps > 0


def test_whole_pairs_move_and_only_within_their_class(table):
    bench, moved = table.bench, 0
    size = {p: (int((bench.unseen & (bench.pair == p)).sum()), int((~bench.unseen & (bench.pair == p)).sum())) for p in range(len(bench.pairs))}
    for attempt in range(20):
        (occupant,) = run.Streams(bench, attempt).pairs(run.LOG)
        assert sorted(occupant) == list(range(len(occupant))) and np.array_equal(bench.unseen[occupant], bench.unseen)
        for p in size:
            (now,) = set(bench.pair[occupant[bench.pair == p]].tolist())  # one pair sits in all the places of pair p
            assert size[now] == size[p]
            moved += now != p
            for side in (True, False):
                assert np.all(np.diff(occupant[(bench.pair == p) & (bench.unseen == side)]) > 0)  # in sorted order
    assert moved > 100


def test_a_row_has_one_shuffle_in_all_forms_and_against_every_rival(table):
    streams = run.Streams(table.bench, 5)
    again = run.Streams(table.bench, 5)
    assert all(np.array_equal(a, b) for a, b in zip(streams.drives(run.FIRST), again.drives(run.FIRST), strict=True)) and len(streams.drives(run.FIRST)) == 6
    assert not np.array_equal(streams.drives(run.FIRST)[0], streams.drives(run.SECOND)[0]) and not np.array_equal(streams.drives(2)[0], streams.drives(3)[0])
    by_hand = np.random.default_rng([74, 4, 0, 5, 2]).permutation(len(table.bench.failing))
    assert np.array_equal(streams.drives(run.BEHAVIOUR)[0], by_hand)
    assert {side[0][0] for (row, form, _), side in table.sides.items() if row not in run.SETS or form == run.ONE_TREE} == {0}
    assert [r for r, _ in table.sides[run.FIRST, run.NESTED, run.FIRST]] == list(range(6))


def test_the_deal_is_real_pools(table):
    bench, pair = table.bench, {r["id"]: views.pair_key(r) for r in table.bench.whole.routes}
    for sizes, counts in ((run.OWN, bench.per_type), (run.H29, run.H29_PAIRS)):
        for attempt in range(5):
            theirs, names = run.real_pool.dealt(bench.whole, bench.units, pair, counts, np.random.default_rng([74, 4, 1 + sizes, attempt, 0]))
            labels = run.Streams(bench, attempt).dealt(sizes)
            drives = [{bench.failing[i] for i in np.flatnonzero(bench.unseen & (labels[bench.pair] == t))} for t in range(len(names))]
            assert drives == [set(theirs.failing_slice(name)) for name in names] and np.bincount(labels[labels >= 0]).tolist() == counts


def test_one_try_by_the_locked_scorer(table, lists):
    """Every count of one comparison again, with lists of drive ids and the locked scorer."""
    bench, streams = table.bench, run.Streams(table.bench, 7)
    pair, weights = {r["id"]: views.pair_key(r) for r in bench.whole.routes}, views.build_pool({"x": bench.whole}, 300, 0).weights["x"]
    own, own_names = run.real_pool.dealt(bench.whole, bench.units, pair, bench.per_type, streams.rng(1))
    other, other_names = run.real_pool.dealt(bench.whole, bench.units, pair, run.H29_PAIRS, streams.rng(2))
    index, found = table.comparisons.index((run.FIRST, run.BEHAVIOUR, run.SEPARATE)), run.one_try(table, streams)
    captions, rival = lists["stored"]["caption"], run.runs_of(lists, run.BEHAVIOUR, run.SEPARATE, run.FIRST)

    def move(runs, orders):
        return [[[bench.failing[order[bench.place[drive]]] for drive in group] for group in one] for one, order in zip(runs, orders)]

    def by_hand(a, b, model, names):
        lead = views.contrast(*(views.model_row_scores(model, weights, runs, names)["rank_averaged"]["score"] for runs in (a, b)))
        return [lead["delta"], *lead["interval"]]
    loose, (behaviour,) = streams.drives(run.FIRST), streams.drives(run.BEHAVIOUR)
    shuffled = move(rival, [behaviour] * 6)
    pairs = move(captions, streams.pairs(run.FIRST) * 6), move(rival, streams.pairs(run.BEHAVIOUR) * 6)
    wanted = {run.PLAIN: ((move(captions, loose), shuffled), (bench.whole, bench.units)), run.ONE_SHUFFLE: ((move(captions, loose[:1] * 6), shuffled), (bench.whole, bench.units)),
              run.KEPT: (pairs, (own, own_names)), run.TYPES: ((captions, rival), (own, own_names))}
    for count, (runs, types) in wanted.items():
        assert found[count][run.OWN, index] == pytest.approx(by_hand(*runs, *types), abs=1e-12)
        assert found[count][run.H29, index] == pytest.approx(by_hand(*runs, other, other_names), abs=1e-12)
    assert np.isnan(found[run.ONE_SHUFFLE][0, table.comparisons.index((run.FIRST, run.BEHAVIOUR, run.ONE_TREE))]).all()


# ---------------------------------------------------------------- planted leads by hand

def seats(groups, n):
    return np.array([[float(i in group) for i in range(n)] for group in groups])


def test_targets_by_hand():
    assert run.targets((4, 3), (3, 2)) == [1, 0]  # 0.9 x 3/3 beats 1.0 x 3/4, and the second type takes what is left
    assert run.targets((6, 2, 4), (3, 2)) == [1, 2]  # 0.9 x 2/3 and 0.8 x 3/4 are equal, so the earlier place
    assert run.targets((5, 5, 5), (2, 4, 4)) == [2, 0, 1]  # the largest first, equal ones in the order of the types
    with pytest.raises(run.Stop, match="fewer groups"):
        run.targets((5,), (2, 4))


def test_planting_in_separate_groups_by_hand():
    groups, n = seats([{0, 1, 2, 3}, {4, 5, 6}], 8), 8  # seat 7 is a gap
    type_of = np.array([0, 1, -1, -1, 0, 0, -1, 1])  # drives 0, 4, 5 and drives 1, 7
    order = np.arange(n)
    planted = run.plant(groups, [1, 0], type_of, np.ones(n, bool), order, order, np.array([3, 2, 1, 0, 7, 6, 5, 4]))
    assert planted.tolist() == [6, 1, 2, 7, 4, 5, 0, 3]  # 0 and 6 change seats, then 7 comes out of the gap into seat 3 and drive 3 goes there
    nobody = run.plant(groups, [1, 0], type_of, np.zeros(n, bool), order, order, order)
    only_7 = run.plant(groups, [1, 0], type_of, order == 7, order, order, order)
    assert nobody.tolist() == list(range(n)) and only_7.tolist() == [7, 1, 2, 3, 4, 5, 6, 0]  # drive 0 is not at home in seat 0
    assert order.tolist() == list(range(n))


def test_planting_in_nested_groups_by_hand():
    groups, n, order = seats([{0, 1, 2, 3, 4, 5}, {0, 1}], 8), 8, np.arange(8)
    type_of = np.array([0, 0, -1, -1, -1, 1, 1, 1])
    assert run.targets((6, 2), (2, 3)) == [0, 1]
    planted = run.plant(groups, [0, 1], type_of, np.ones(n, bool), order, np.array([6, 7, 5, 0, 1, 2, 3, 4]), np.array([5, 0, 1, 2, 3, 4, 6, 7]))
    # The inner group is filled first: 6 and 7 push 0 and 1 out. Then 0 and 1 go to the outer group, but not into the seats where 6 and 7 are at home.
    assert planted.tolist() == [6, 7, 1, 3, 4, 0, 5, 2]


def test_the_dose_is_the_smallest_hundredth_that_reaches_the_goal():
    asked = []

    def mean(hundredths):
        asked.append(hundredths)
        return hundredths / 100
    assert run.smallest_dose(mean, 0.37) == 0.37 and asked[:3] == [100, 50, 25] and run.smallest_dose(mean, 0.3701) == 0.38
    assert run.smallest_dose(mean, 1.0) == 1.0 and run.smallest_dose(mean, 1.01) is None


def test_doses_and_planted_leads_on_a_made_up_pool(table):
    doses = run.doses_of(table, 25)
    assert [(cell["form"], cell["sizes"]) for cell in doses] == [(form, sizes) for form in range(4) for sizes in range(2)]
    for cell in doses:
        found = cell["captions"]
        assert found["one knows, +0.05"] <= (found["one knows, +0.10"] or 1) and (cell["behaviour_dose"] is not None or found[run.EQUAL] is None)
    leads = np.array([run.planted_try(table, doses, attempt) for attempt in range(25)])
    reached = [j for j, name in enumerate(run.SETTINGS) if doses[0]["captions"][name] is not None]
    wanted = [run.SETTINGS[name][1] for name in run.SETTINGS]
    assert reached and all(abs(leads[:, 0, j, 0].mean() - wanted[j]) < 0.03 for j in reached)
    none = [dict(cell, captions=dict.fromkeys(cell["captions"])) for cell in doses]
    assert np.isnan(run.planted_try(table, none, 0)).all()


# ---------------------------------------------------------------- words, labels, counts

@pytest.mark.parametrize("six, wanted", [
    ([36] * 6, run.REPAIRS), ([0] * 5 + [36], run.REPAIRS), ([0] * 5 + [37], run.CANNOT), ([0] * 5 + [64], run.CANNOT), ([0] * 5 + [65], run.DOES_NOT),
    ([50] * 6, run.CANNOT), ([10, None, 10, 10, 10, 10], run.NOT_MEASURED), ([10, None, 65, 10, 10, 10], run.NOT_MEASURED), ([0] * 5, run.NOT_MEASURED)])
def test_the_word(six, wanted):
    assert run.word_of(six, 1000) == wanted


@pytest.mark.parametrize("worst, wanted", [(774, run.MISSES), (775, run.AT_THE_LINE), (824, run.AT_THE_LINE), (825, run.SEES), (None, run.MISSES)])
def test_the_label(worst, wanted):
    assert run.label_of([1000] * 11 + [worst], 1000) == wanted


def test_both_sides_are_counted_and_an_end_at_0_names_nobody():
    found = run.summary(np.array([[0.1, 0.01, 0.2], [0.1, 0.0, 0.2], [-0.1, -0.3, -0.05], [0.0, -0.1, 0.1], [0.3, 5e-10, 0.4]]))
    assert (found["first"], found["second"], found["either"], found["ends_near_0"]) == (2, 1, 3, 2)
    assert found["interval"] == run.exact(3, 5) and found["mean_lead"] == pytest.approx(0.08) and found["highest_lead"] == 0.3
    assert found["half_width"] == pytest.approx(np.mean([0.095, 0.1, 0.125, 0.1, 0.2 - 2.5e-10]))
    assert found["width_over_spread"] == pytest.approx(found["half_width"] / 1.96 / np.std([0.1, 0.1, -0.1, 0.0, 0.3]))


def test_the_yardstick_by_hand():
    without = np.arange(1000) / 1000  # its 97.5th percentile is 0.974025
    assert run.yardstick(np.array([0.97, 0.974, 0.9741, 2.0]), without) == 2
    assert run.yardstick(np.array([1.0]), np.array([np.nan, 1.0])) is None


def made_cell(pool, form, first="caption", **numbers):
    """`numbers`: count name -> (captions named, behaviour named) for both kinds of type sizes."""
    counts = {name: {sizes: {"first": a, "second": b, "either": a + b} for sizes in run.SIZES} for name, (a, b) in numbers.items()}
    return {"pool": pool, "first": first, "second": "B3_behaviour", "form": form, "counts": counts}


def test_the_headline_and_what_stands_beside_it():
    form = "separate"
    base = {run.PLAIN: (20, 10), run.ONE_SHUFFLE: (40, 24), run.KEPT: (70, 0), run.TYPES: (300, 0)}
    cells = [made_cell(pool, form, **base) for pool in run.WORD_POOLS] + [made_cell(pool, form, "caption_round2", **base | {run.PLAIN: (60, 5)}) for pool in run.WORD_POOLS]
    planted = [{"pool": pool, "form": form, "sizes": sizes, "setting": name, "found": {"first": 700, "either": 20}, "yardstick": 790 + 20 * (sizes == "own")}
               for pool in run.WORD_POOLS for sizes in run.SIZES for name in run.SETTINGS]
    found = run.headline(cells, planted, form)
    assert (found["word"], found["label"]) == (run.REPAIRS, run.MISSES) and found["six_counts"] == [30] * 6 and found["beside"]["captions alone"] == [20] * 6
    assert found["starts_above_5_percent"] == [run.KEPT]  # 64 does not start above 5%, 70 does
    assert found["other_words"] == {"second set": run.DOES_NOT}
    assert found["rule_loses_100_or_more"] == dict.fromkeys(run.FINDS, 3)
    planted[0]["found"] = run.NOT_REACHABLE
    assert run.headline(cells, planted, form)["finds"][run.FINDS[0]][0] is None
    assert run.headline(cells[1:], planted, form)["word"] == run.NOT_MEASURED


def test_the_known_counts_come_from_the_stored_text():
    assert [run.old_counts(pool) for pool in run.WORD_POOLS] == [[(20, 0), (4, 0), (28, 0)], [(17, 0), (11, 0), (22, 0)], [(32, 0), (18, 0), (58, 0)]]


def test_the_matched_deals_are_d63s(table, lists):
    bench = table.bench
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(run, "DEALS", 200)
        deals = run.Deals(bench)
        model = views.Model("x", [r for r in bench.whole.routes if r["failed"]])
        theirs = d63.Table(model, {row: lists["stored"][row] for row in ("caption", "B3_infraction")}, list(KINDS))
        dealt = theirs.scores(theirs.deal(d63.MATCHED, 200, np.random.default_rng([63, 4, 1])))
    for row in ("caption", "B3_infraction"):
        assert np.abs(deals.side([bench.matrix(one) for one in lists["stored"][row]]) - dealt["rank_averaged", row]).max() <= 1e-12
    leads = np.array([0.1, 0.2, -0.3, 0.0])
    assert run.share(leads, 0.1) == 3 / 5 and run.share(leads, -0.1) == 2 / 5  # a lead below 0 is turned round


# ---------------------------------------------------------------- the guard, and the whole program once

def test_no_new_number_without_the_gate(tmp_path):
    for part in (run.counts, run.dose, run.plant_blocks, run.shares):
        with pytest.raises(run.Stop, match="is missing"):
            part(tmp_path, "P5")
    gate = {"lines": {}, "failed": [], "left_out": [], "pool_left_out": False}
    for pool in run.POOLS:
        run.put(tmp_path / f"check-{pool}.json", gate)
    assert set(run.passed_gate(tmp_path)) == set(run.POOLS)
    run.put(tmp_path / "check-H27.json", gate | {"failed": ["h"]})
    with pytest.raises(run.Stop, match="gate line"):
        run.counts(tmp_path, "P5")
    (tmp_path / "check-H27.json").write_text(json.dumps(gate | {"program": "an older version"}))
    with pytest.raises(run.Stop, match="another version"):
        run.shares(tmp_path, "P5")
    with pytest.raises(run.Stop, match="outside the repository"):
        run.main(["--temp", str(REPO / "results"), "counts", "P5"])


@pytest.fixture(scope="module")
def whole_program(tmp_path_factory, lists):
    temp, home, model = tmp_path_factory.mktemp("temp"), tmp_path_factory.mktemp("home"), made_model()
    private = {"types": {*KINDS, "Alpha"}, "ids": {r["id"] for r in model.routes}, "names": {f"{name} break" for name in ("no", "one", "two", "three", "four", "five")}}
    small = json.loads(json.dumps(lists))
    for row in ("caption", "caption_round2"):
        del small["stored"][row]
    with pytest.MonkeyPatch.context() as patch:
        for name, value in {"TRIES": 4, "BLOCK": 2, "DOSE_TRIES": 3, "DEALS": 50, "HERE": home, "input_files": dict, "against_old": lambda cells: [], "forbidden": lambda: private}.items():
            patch.setattr(run, name, value)
        patch.setattr(run, "open_pool", lambda pool: (model, list(KINDS), lists["stored"]))
        for pool in run.POOLS:
            mine = lists if pool in run.WORD_POOLS else small
            table = run.Table(run.Bench(pool, model, list(KINDS)), mine, [])
            run.put(temp / f"lists-{pool}.json", mine)
            run.put(temp / f"hashes-{pool}.json", {"lists": run.hashes(table, mine)})
            run.put(temp / f"check-{pool}.json", {"lines": {"h": {"passed": True}}, "failed": [], "left_out": [], "pool_left_out": pool == "Dev"})
        for pool in run.POOLS:
            for part in ("counts", "shares", *(("dose", "plant") if pool in run.WORD_POOLS else ())):
                run.main(["--temp", str(temp), part, pool])
        yield temp, home, private


def test_the_whole_program_on_a_made_up_pool(whole_program, capsys):
    temp, home, private = whole_program
    kept = {path.name: path.stat().st_mtime_ns for path in temp.glob("counts-*")}
    run.main(["--temp", str(temp), "counts", "P5"])
    assert kept == {path.name: path.stat().st_mtime_ns for path in temp.glob("counts-*")} and len(kept) == 8  # done blocks are skipped, and Dev is left out
    run.main(["--temp", str(temp), "write"])
    text = (home / "results.json").read_text()
    result = json.loads(text)
    assert len(result["comparisons"]) == 4 * (27 * 3 + 15) and len(result["planted"]) == 3 * 4 * 2 * 5
    assert set(result["words"]) == {"separate", "nested"} and result["words"]["nested"]["word"] == run.CANNOT  # four tries cannot tell
    assert all("word" not in found for found in result["without_a_word"].values())
    cell = next(c for c in result["comparisons"] if (c["pool"], c["first"], c["second"], c["form"]) == ("P3", "caption", "B3_behaviour", "nested"))
    with np.load(temp / "counts-P3-01.npz") as found:
        assert found[run.PLAIN].shape == (2, 2, 108, 3)
    assert set(cell["counts"]) == set(run.COUNTS) and 0 < cell["matched_share"] <= 1 and cell["interval"][0] <= cell["interval"][1]
    capsys.readouterr()
    run.main(["--temp", str(temp), "tables"])
    printed = capsys.readouterr().out
    assert "captions, set 1 against behaviour, no signal" in printed
    assert d72.leaks(text, private) == [] and d72.leaks(printed, private) == [] and not any(drive in text or drive in printed for drive in private["ids"])


def test_write_refuses_old_counts_that_do_not_fit_and_private_names(whole_program):
    temp, _, _ = whole_program
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(run, "against_old", lambda cells: [{"p": 0.0005}, {"p": 0.5}])
        with pytest.raises(run.Stop, match="1 of the nine"):
            run.write(temp)
        patch.setattr(run, "against_old", lambda cells: [])
        patch.setattr(run, "forbidden", lambda: {"types": {"one ward tree"}, "ids": set(), "names": set()})
        with pytest.raises(run.Stop, match="private names"):
            run.write(temp)
