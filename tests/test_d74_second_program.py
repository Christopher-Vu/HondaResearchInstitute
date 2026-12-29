"""D74: the second program against the first on a made-up pool, from the lists to the totals, and a few rules of the plan worked out by hand.
No private file is needed. Both programs read the plan by themselves, so a change to one of them alone shows here."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
D74 = REPO / "results/h21/d74-false-winners-equal-lists"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


second = load("d74_second_program", D74 / "second.py")
helpers = load("d74_first_tests", REPO / "tests/test_d74_false_winners_equal_lists.py")
run = helpers.run
TREES = ("B3_behaviour", "query-mean", "img-mean-allseq", "m23", "m40")


def forms_of(lists):
    """The first program's lists in the second program's order."""
    stored, made, row = lists["stored"], lists["made"], second.ROWS.index
    forms = {second.PRINTED: {row(name): runs for name, runs in stored.items()}, second.SEPARATE: {}, second.NESTED: {}, second.ONE_TREE: {}}
    for name in ("caption", "caption_round2"):
        forms[second.SEPARATE][row(name)], forms[second.NESTED][row(name)], forms[second.ONE_TREE][row(name)] = stored[name], made[name]["nested"], [made[name]["ten"]]
    for name in TREES:
        cuts = {int(k): run_ for k, run_ in made[name]["cuts"].items()}
        nested = stored[name] if name in TREES[:3] else [made[name]["nested"]]
        forms[second.SEPARATE][row(name)], forms[second.NESTED][row(name)], forms[second.ONE_TREE][row(name)] = cuts, nested, [cuts[10]]
    log = made["B3_infraction"]
    forms[second.SEPARATE][second.LOG], forms[second.NESTED][second.LOG], forms[second.ONE_TREE][second.LOG] = [log["separate"]], [log["nested"]], [log["ten"]]
    return forms


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    """The same made-up pool in both programs: (first's table, second's pool, second's lists). The four types are real, and Wall is none, by the study's rule."""
    model, folder = helpers.made_model(), tmp_path_factory.mktemp("pool")
    for route in model.routes:
        for key in ("practice_gaps", "neighbourhood_of"):
            route[key] = ["F2D_Wall" if gap == "F2D_Other" else gap for gap in route[key]]
    (folder / "manifest.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "failed"} for r in model.routes]))
    (folder / "routes.jsonl").write_text("\n".join(json.dumps({"id": r["id"], "success": not r["failed"]}) for r in model.routes))
    lists = helpers.made_lists(model)
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(second.d72.POOLS, "P5", {"res": folder, "axes": folder})
        yield run.Table(run.Bench("P5", model, sorted(helpers.KINDS)), lists, []), second.Pool("P5"), forms_of(lists)


def aligned(table, book):
    """(place in the first program's comparisons) for each form and pair of the second."""
    return [[table.comparisons.index((a, b, f)) for a, b in book.pairs] for f in range(len(second.FORMS))]


def test_the_pools_are_the_same(both):
    table, pool, _ = both
    bench = table.bench
    assert pool.ids == bench.failing and pool.pairs == bench.pairs and pool.types == sorted(helpers.KINDS) and pool.pairs_per_type == bench.per_type
    assert np.array_equal(pool.weights.T, bench.drawn) and len(pool.weights) == 2001


def test_both_programs_build_the_same_lists():
    rng = np.random.default_rng(4)
    ids = [f"drive {n}" for n in rng.permutation(60)]
    points, words = rng.normal(size=(60, 5)), rng.random((60, 9))
    theirs, tree = run.tree_lists(("x",), {"x": points}, ids, [8, 9, 10]), second.ward(points)
    assert {k: second.cut(tree, ids, k) for k in (8, 9, 10)} == theirs["cuts"] and second.many_cuts(tree, ids) == theirs["nested"]
    caption = helpers.separate(ids, 9, rng, left_out=3)
    assert second.nested_run(caption, ids, words) == run.d72.nested_captions(caption, words, ids)
    kinds = [(name, [drive for drive in ids if rng.random() < 0.4]) for name in ("late", "early", "middle")]
    assert [sorted(group) for group in run.log_lists(kinds, ids)["separate"]] == second.largest_kind_only(kinds)


def test_one_try_of_every_count_in_both_programs(both):
    table, pool, forms = both
    book = second.Catalogue(pool, forms)
    at = aligned(table, book)
    for attempt in (0, 11):
        theirs = run.one_try(table, run.Streams(table.bench, attempt))
        mine = second.one_try(pool, book, second.holders_of(pool, 74, attempt, list(range(8))), second.types_of(pool, 74, attempt))
        for c, count in enumerate(second.COUNTS):
            assert mine[c] == pytest.approx(theirs[second.FIRST_COUNTS[count]][:, at], abs=1e-12, nan_ok=True), count


def test_whole_pairs_go_where_the_plan_sends_them(both):
    """Pair i takes the place of pair order[i]."""
    table, pool, _ = both
    bench, checked = table.bench, 0
    for attempt in range(5):
        (holder,), rng = run.Streams(bench, attempt).pairs(3), np.random.default_rng([74, 4, 3, attempt, 3])
        for with_object, without in bench.classes:
            for i, to in enumerate(rng.permutation(len(with_object))):
                assert np.array_equal(holder[with_object[to]], with_object[i]) and np.array_equal(holder[without[to]], without[i])
                checked += to != i
        assert np.array_equal(holder, second.whole_pairs_order(pool, 74, attempt, 3))
    assert checked > 50


def test_doses_and_planted_leads_in_both_programs(both, monkeypatch):
    table, pool, forms = both
    monkeypatch.setattr(second, "DOSE_TRIES", 12)
    theirs = run.doses_of(table, 12)
    mine = {sizes: {form: second.doses_for(pool, forms, form, sizes) for form in second.FORMS} for sizes in second.SIZES}
    assert second.same_doses({"P5": theirs}, {"P5": mine}) == {"doses": 48, "different": 0}
    planters = {form: second.Planter(pool, forms, form) for form in second.FORMS}
    reached = 0
    for attempt in range(3):
        a, b = run.planted_try(table, theirs, attempt).reshape(4, 2, 5, 3), second.planted_try(pool, planters, mine, 74, attempt).transpose(1, 0, 2, 3)
        assert b == pytest.approx(a, abs=1e-12, nan_ok=True)
        reached += int((~np.isnan(a[..., 0])).sum())
    assert reached > 60


def test_totals_yardstick_and_goals_in_both_programs(both):
    """The yardstick of `both know` stands beside the leads of two rows that know equally much, not beside those of rows that know nothing."""
    table, _, _ = both
    rng, tries = np.random.default_rng(5), 200
    lead = rng.normal(0.0, 0.03, (tries, 4, 2, 5)) + np.array([0.05, 0.10, 0.04, 0.09, 0.14])  # equal knowledge does not mean a lead of 0 here
    planted = np.stack([lead, lead - rng.random(lead.shape) * 0.1, lead + rng.random(lead.shape) * 0.1], axis=-1)
    plain = np.full((tries, 2, len(table.comparisons), 3), np.nan)
    for form in range(4):
        plain[:, :, table.comparisons.index((0, 2, form))] = rng.normal(0, 0.02, (tries, 2, 1)) + np.array([0, -0.05, 0.05])
    doses = [{"form": form, "sizes": sizes, "behaviour_dose": 0.3, "captions": dict.fromkeys(run.SETTINGS, 0.4)} for form in range(4) for sizes in range(2)]
    theirs = run.planted_cells(table, doses, planted.reshape(tries, 8, 5, 3), plain)
    mine_plain = np.full((tries, 4, 2, 4, 1, 3), np.nan)
    for form in range(4):
        mine_plain[:, 0, :, form, 0] = plain[:, :, table.comparisons.index((0, 2, form))]
    mine = second.planted_cells(planted.transpose(0, 2, 1, 3, 4), mine_plain, 0)
    _, named = second.their_totals({"comparisons": [], "planted": theirs})
    gap = second.totals_gap(named, {("P5", *name): cell for name, cell in mine.items()})
    assert gap["cells"] == 40 and gap["wrong cells"] == 0 and gap["largest difference"] < 1e-12
    assert run.BASE == (second.BOTH_KNOW["own"], second.BOTH_KNOW["H29's"]) == (0.07, 0.02)
    assert [goal for goal in second.goals(0.1, "own").values()] == [(None, pytest.approx(0.15)), (None, pytest.approx(0.2)), (pytest.approx(0.17),) * 2,
                                                                   (pytest.approx(0.17), pytest.approx(0.22)), (pytest.approx(0.17), pytest.approx(0.27))]


def test_words_and_labels_of_both_programs_agree_around_every_limit():
    for count in (0, *range(30, 70), *range(760, 840), 1000):
        for rest in (0, 50):
            six = [count, rest, rest, rest, rest, rest]
            assert second.word(six) == run.word_of(six, 1000)
        assert second.label([1000] * 11 + [count]) == run.label_of([1000] * 11 + [count], 1000)
    assert second.label([1000, None]) == second.MISSES


def test_the_second_programs_file_holds_the_same_words_and_no_private_field():
    first, mine = (json.loads((D74 / name).read_text()) for name in ("results.json", "second.json"))
    for form, found in first["words"].items():
        plan, own = (mine["words"][streams][form] for streams in ("plan", "own"))
        assert plan["six counts"] == found["six_counts"] and plan["word"] == own["word"] == found["word"] and plan["label"] == own["label"] == found["label"]
    assert all("word" not in mine["words"][streams][form] for streams in ("plan", "own") for form in ("printed", "one Ward tree"))
    compared = mine["comparison"]
    assert compared["plan's streams, try by try"]["tries that name another row"] == 0 and compared["doses"]["different"] == 0
    assert all(same == every for same, every in compared["lists with the same hash"].values())
    assert "F2D_" not in (D74 / "second.json").read_text()
