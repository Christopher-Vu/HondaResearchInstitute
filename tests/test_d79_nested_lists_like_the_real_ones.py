"""D79 (results/h21/d79-nested-lists-like-the-real-ones): names go into the tree as the plan says, the strengths are read from the right curves, every line is read from
its own pool, form and kind of lists and at the plan's limits, D78's words keep their conditions, and the held choice is the one of the pool as it stands."""
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d79_nested_lists_run", REPO / "results/h21/d79-nested-lists-like-the-real-ones/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d78, d77, d76 = run.d78, run.d77, run.d76
run.d63.interval = lru_cache(None)(run.d63.interval)  # the same exact intervals, each worked out once

stream = lambda *numbers: np.random.default_rng([7911, *numbers])
P5, P3, P2 = (run.sizes_of(tree) for tree in range(3))
Strengths = run.Strengths
NEW, OLD = range(2)
ONE_CUT, NESTED = range(2)


def keep(folder, parts: list[str], arrays: dict) -> None:
    for part, *blocks in zip(parts, *(np.split(values, len(parts)) for values in arrays.values())):
        np.savez(run.file_of(folder, part), program=run.program_sha(), **dict(zip(arrays, blocks)))


@pytest.fixture(autouse=True)
def fresh_readings():
    for one in (run.dials, run.first_setting, run.final_setting):
        one.cache_clear()
    yield
    for one in (run.dials, run.first_setting, run.final_setting):
        one.cache_clear()


# ---------------------------------------------------------------- the tree

def test_the_parts_of_the_three_trees():
    sets = lambda *texts: [frozenset(map(int, text)) for text in texts]
    assert run.sides_of(P5) == sets("0123", "45") and run.sides_of(P3) == sets("01235", "46") and run.sides_of(P2) == sets("0123457", "68")
    known = run.known_groups(P5)
    assert set(known) == set(sets("0123", "45", "013", "2", "0")) and run.parts_of(*[sets("013")[0], known]) == sets("0", "13"), "what the known group leaves over is one more part"
    assert run.parts_of(sets("13")[0], known) == sets("1", "3") and run.parts_of(sets("45")[0], known) == sets("4", "5"), "no known group inside: the leaves"
    assert run.parts_of(sets("0123")[0], known) == sets("013", "2")
    assert set(run.known_groups(P2)) == set(sets("0123457", "68", "013457", "2", "6", "8", "03", "1457"))


def test_the_chances_by_hand():
    for sizes, wanted in zip((P5, P3, P2), run.CHANCES_AT_HALF):
        assert run.counted_chances(sizes, 0.5) == pytest.approx(wanted, abs=5.1e-5)
    assert run.counted_chances(P5, 1.0) == pytest.approx([1 / 2 / 2 / 2, 1 / 16, 1 / 4, 1 / 16, 1 / 4, 1 / 4]), "every part has the same chance"
    size = np.array([137, 60, 46, 42, 20, 6])
    counted, others, cut = run.leaf_chances(P5, 0.5, 315, 100)
    left = 315 * size / 311 - 100 * counted
    assert counted is run.counted_chances(P5, 0.5) and others == pytest.approx(np.maximum(left, 0) / np.maximum(left, 0).sum()) and cut == bool((left < 0).any()) and cut
    counted, others, cut = run.leaf_chances(P5, 0.1, 315, 100)
    assert not cut and 100 * counted + 215 * others == pytest.approx(315 * size / 311)
    counted, others, cut = run.leaf_chances(P5, 0.0, 315, 100)
    assert np.array_equal(counted, size / 311) and np.array_equal(others, size / 311) and not cut


def test_a_number_is_read_against_the_running_sum():
    assert run.drawn(np.array([0, 0.19, 0.2, 0.49, 0.5, 0.99]), np.array([0.2, 0.3, 0.5])).tolist() == [0, 0, 1, 1, 2, 2]
    assert run.drawn(np.array([0, 0.5, 0.999]), np.array([0, 0.2, 0, 0.2, 0])).tolist() == [1, 3, 3], "a leaf without a chance gets no name"


@lru_cache(None)
def a_pool(tree: int, number: int = 0, link: float = 0.6):
    pool, rng = d77.made_up(stream(0, tree, number), run.plan_of(tree)), stream(1, tree, number)
    names = d77.texts(pool, rng, link, 0.6)
    return pool, names, run.tree_numbers(rng, names, run.sizes_of(tree))


def test_names_are_d77s_and_know_which_drives_say_their_type():
    pool, names, _ = a_pool(0)
    plain = run.d77_by_appearance(np.arange(5)[::-1])
    assert type(plain) is np.ndarray and run.by_appearance(np.array([9000, 3, 9000])).by_type.tolist() == [False, True, False]
    rng = stream(1, 0, 0)
    pairs, pair = np.unique(pool.route[pool.with_object], return_inverse=True)
    known = np.zeros(len(pool.route), bool)
    known[pool.with_object] = (rng.random(len(pairs)) < 0.6)[pair]
    assert np.array_equal(names.by_type, known) and 20 < known.sum() < pool.with_object.sum()
    for kind in np.unique(pool.type[known]):
        assert len(set(names[known & (pool.type == kind)].tolist())) == 1


def test_without_anything_new_the_lists_are_d78s():
    for tree, sizes in enumerate((P5, P3, P2)):
        pool, names, numbers = a_pool(tree)
        rng = stream(1, tree, 0)
        again = d77.texts(pool, rng, 0.6, 0.6)
        theirs = d77.tree_grouping(rng, again, sizes)
        groups = run.tree_groups(pool, names, sizes, numbers, run.AS_D78)
        assert np.array_equal(groups, theirs) and run.AS_D78 == (0, 0, False) and run.tree_groups(pool, names, sizes, numbers, Strengths()).tolist() == theirs.tolist()
        assert [one.tolist() for one in run.nested_groups(groups, sizes, False)] == [one.tolist() for one in d78.nested_groups(theirs, d78.cuts_by_sizes()[sizes])]


def test_counted_names_and_the_others_read_their_own_chances():
    pool, names, numbers = a_pool(0)
    strengths, counted = Strengths(0.3), set(names[pool.counted].tolist())
    groups = run.tree_groups(pool, names, P5, numbers, strengths)
    under = sum(name in counted for name in names.tolist())
    own, others, _ = run.leaf_chances(P5, 0.3, 315, under)
    for drive, name in enumerate(names.tolist()):
        chance = own if name in counted else others
        leaf = int(np.searchsorted(np.cumsum(chance) / chance.sum(), numbers.leaf[name], side="right"))
        assert groups[drive] == (6 + list(numbers.ones).index(drive) if drive in numbers.ones else leaf)
    assert len(numbers.ones) == 4 and 0 < under < 315 and pool.counted.sum() < under, "a twin under a counted name counts too"


def test_with_close_the_other_names_of_a_named_type_move_to_its_side():
    moved_somewhere = 0
    for number in range(6):
        pool, names, numbers = a_pool(0, number)
        before, after = (run.tree_groups(pool, names, P5, numbers, Strengths(0.3, close)) for close in (0, 0.5))
        own = run.counted_chances(P5, 0.3)
        named_types = {int(kind) for kind in pool.type[pool.counted & names.by_type]}
        for drive in set(range(315)) - set(numbers.ones.tolist()):
            name, kind = names[drive], int(pool.type[drive])
            of_name = names == name
            counted = bool((pool.counted & of_name).any())
            if not counted or kind not in named_types or names.by_type[drive] or numbers.moves[name] >= 0.5:
                assert after[drive] == before[drive]
                continue
            type_drive = np.flatnonzero(names.by_type & (pool.type == kind))
            type_leaf = int(run.drawn(numbers.leaf[[names[type_drive[0]]]], own)[0])
            side = [0, 1, 2, 3] if type_leaf < 4 else [4, 5]
            wanted = side[int(run.drawn(numbers.again[[name]], own[side])[0])]
            moved_somewhere += wanted != before[drive]
            assert after[drive] == wanted
    assert moved_somewhere > 5


def test_the_cutting_goes_on_with_the_leaves_that_are_missing():
    """P2's joins give nine groups if leaf 2 is empty. Its missing leaves: 0 (3 drives), 7 and 9 (1 each), 1, 3, 4, 5 (2 each)."""
    groups = np.array([5, 0, 1, 1, 3, 3, 0, 4, 4, 5, 6, 8, 7, 9, 0])
    short, longer = (run.nested_groups(groups, P2, more) for more in (False, True))
    assert len(short) < 10 and [one.tolist() for one in longer[:len(short)]] == [one.tolist() for one in short]
    left = [[1, 6, 14], [0, 9], [2, 3], [4, 5], [7, 8], [12], [13]]
    missing = [one for one in left if one not in [listed.tolist() for listed in short]]
    assert [one.tolist() for one in longer[len(short):]] == missing[:10 - len(short)] and len(longer) == min(10, len(short) + len(missing))
    few = np.array([0, 0, 1, 1, 1])
    assert [one.tolist() for one in run.nested_groups(few, P5, True)] == [[0, 1, 2, 3, 4], [0, 1], [2, 3, 4]], "no leaf is left"
    full = run.nested_groups(np.repeat(np.arange(10), P5), P5, True)
    assert [len(one) for one in full] == [288, 27, 26, 1, 240, 46, 2, 1, 1, 137]


def test_equal_leaves_go_on_by_their_first_drive():
    longer = run.nested_groups(np.array([9, 2, 9, 3, 9, 2, 6, 7, 0, 7]), P5, True)
    assert [one.tolist() for one in longer[-2:]] == [[3], [6]]
    longer = run.nested_groups(np.array([6, 7, 6, 3, 1, 7, 6, 8, 3, 0]), P2, True)
    assert [one.tolist() for one in longer[-4:]] == [[1, 5], [3, 8], [4], [9]], "larger ones first"


def test_a_chance_that_is_just_used_up_is_not_cut():
    """P5's leaf of 6 drives has the chance 1/4 for a counted name at apart 1. Of 311 drives 24 counted ones use its 6 up."""
    _, others, cut = run.leaf_chances(P5, 1.0, 311, 24)
    assert not cut and others[5] == pytest.approx(0, abs=1e-12)
    _, others, cut = run.leaf_chances(P5, 1.0, 311, 25)
    assert cut and others[5] == 0


def test_every_tree_keeps_its_own_strengths():
    place = run.with_strengths(d78.price_place(6, 80), {P5: Strengths(0.1), P3: Strengths(0.7), P2: run.AS_D78}, (1, 2, 3, 4))
    assert place.roots == (1, 2, 3, 4) and place.first == d78.price_place(6, 80).first and place.second[:3] == d78.price_place(6, 80).second
    pool = d77.made_up(stream(2), place.plan)
    names = d77.texts(pool, stream(3), 0.6, 0.6)
    for turn, (sizes, strengths) in enumerate(place.second.strengths.items()):
        for later in (0, 3):
            (one_cut,), (nested,) = run.listings(pool, stream(4), names, place.second, turn + later)
            groups = run.tree_groups(pool, names, sizes, run.tree_numbers(stream(4), names, sizes), strengths)
            assert np.array_equal(one_cut, d77.placed(groups)) and nested == [d78.drive_names(pool)[one].tolist() for one in run.nested_groups(groups, sizes, strengths.longer)]
    assert d78.listings is run.listings and len(run.listings(pool, stream(4), names, place.first, 0)[0]) == 6
    theirs = run.d78_listings(pool, stream(4), names, d78.price_place(6, 80).second, 1)
    assert run.listings(pool, stream(4), names, d78.price_place(6, 80).second, 1)[1] == theirs[1], "a tree without strengths is D78's"


# ---------------------------------------------------------------- setting the strengths

def test_one_pool_of_part_1_by_hand():
    wanted = [(Strengths(0.4, 0.5), 0.3), (run.AS_D78, 0.8), (Strengths(0.4), 0.3)]
    found = run.lifts_of_trees(1, 5, 4, wanted, True)
    pool = d77.made_up(np.random.default_rng([79, 4, 1, 5]), run.plan_of(1))
    rows, leaves = [], []
    for strengths, link in wanted:
        rng = np.random.default_rng([79, 5, 1, 5])
        names = d77.texts(pool, rng, link, 0.6)
        groups = run.tree_groups(pool, names, P3, run.tree_numbers(rng, names, P3), strengths)
        rows += [[d77.placed(groups)], [[d78.drive_names(pool)[one].tolist() for one in run.nested_groups(groups, P3, strengths.longer)]]]
        leaves.append(np.bincount(groups, minlength=10))
    own, dealt = d77.level(pool, rows, np.random.default_rng([79, 6, 1, 5]))
    assert found["own"].ravel() == pytest.approx(own) and found["dealt"].ravel() == pytest.approx(dealt) and np.array_equal(found["leaves"], leaves)
    names = d77.texts(pool, np.random.default_rng([79, 5, 1, 5]), 0.3, 0.6)
    others = names.max() + 1 - len(np.unique(names[pool.counted]))
    assert found["cut"][0].tolist() in ([others, 0], [others, others]) and found["cut"][1, 1] == 0 and found["listed"].tolist() == [len(row[0]) for row in rows[1::2]]
    assert set(run.lifts_of_trees(1, 5, 4, wanted[:1])) == {"own", "dealt", "leaves"}


def test_the_order_free_score_is_the_best_of_ten():
    pool, names, numbers = a_pool(2)
    rows = run.both_forms(pool, run.tree_groups(pool, names, P2, numbers, Strengths(0.2)), P2, True)
    own, dealt = d77.level(pool, rows, stream(5))
    lifts = run.top10_lifts(pool, rows, stream(5))
    groups = [set(np.flatnonzero(rows[0][0] == place).tolist()) for place in range(10)]
    types = [set(np.flatnonzero(pool.label_of_drive == unit).tolist()) for unit in range(5)]
    best = np.mean([max(len(group & one) / len(group | one) for group in groups) for one in types])
    with_one_deal = d76.middles(np.zeros((2, 1)), rows)
    assert with_one_deal.shape == (2, 1) and best > own[0] and d76.ranked_match is not run.best_of_ten
    real = run.best_of_ten([np.array([[2.0], [3.0], *[[0.0]] * 8])], np.array([[4.0], [5.0], *[[0.0]] * 8]), [np.array([4.0])])
    assert real == pytest.approx(np.array([[0.5]])) and lifts.shape == (2,) and np.isfinite(lifts).all()


def curves(one_cut, nested) -> np.ndarray:
    return np.stack([one_cut, nested], 1)


def test_the_link_is_read_from_the_one_cut_and_the_nested_lift_at_this_link():
    one_cut_goal, _ = run.stored_levels(0)["lift"]
    assert run.stored_levels(0)["lift"] == pytest.approx((0.0665, 0.0474), abs=5e-5) and run.stored_levels(1)["lift"] == pytest.approx((0.0602, 0.0415), abs=5e-5)
    assert run.stored_levels(2)["lift"] == pytest.approx((0.0759, 0.0571), abs=5e-5) and run.stored_levels(2)["chance"] == pytest.approx((0.1211, 0.1150), abs=5e-5)
    assert [run.stored_levels(tree, "top10")["lift"][NESTED] for tree in range(3)] == pytest.approx([0.0738, 0.0714, 0.0913], abs=5e-5)
    rising = one_cut_goal * np.linspace(0, 2, 11)
    leaves = np.linspace(1, 2, 11)[:, None] * np.array([137, 60, 46, 42, 20, 6, 1, 1, 1, 1])
    found = run.read_at_the_link(0, curves(rising, np.linspace(0, 0.04, 11)), leaves)
    assert found["link"] == pytest.approx(0.5) and found["nested lift"] == pytest.approx(0.02) and found["one cut reached"] and not found["sizes hold"]
    assert found["sizes"]["0"] == pytest.approx(1.5 * 311 / 315) and set(found["sizes"]) == {"0+1+2+3", "4+5", "0+1+3", "2", "0", "1", "3", "4"}, "the leaf of six drives is left out"
    bumpy, falling = rising.copy(), np.linspace(0, 0.04, 11)
    bumpy[4], falling[5] = bumpy[6], 0.0
    found = run.read_at_the_link(0, curves(bumpy, falling), leaves / 1.4)
    assert found["link"] == pytest.approx(0.3 + 0.1 * 0.4 / 0.6) and found["nested lift"] == pytest.approx(0.004 * found["link"] * 10)
    bent = np.arange(11)[:, None] ** 2 * np.ones(10)
    assert run.read_at_the_link(0, curves(rising * 2.5, falling), bent)["sizes"] == pytest.approx(run.size_ratios(0, 4 * np.ones(10))), "the sizes are the ones at the link, which is 0.2 here"
    early, dip = rising.copy(), np.linspace(0, 0.04, 11)
    early[2], dip[2] = one_cut_goal * 1.2, 0.0
    found = run.read_at_the_link(0, curves(early, dip), leaves)
    assert found["link"] == pytest.approx(0.18) and found["nested lift"] == pytest.approx(0.004), "both curves are made non-decreasing"
    assert not run.read_at_the_link(0, curves(rising * 0.49, rising), leaves)["one cut reached"] and run.read_at_the_link(0, curves(rising * 0.49, rising), leaves)["link"] == 1


def test_the_sizes_hold_up_to_15_percent():
    full = np.array([*(315 / 311 * np.array([137, 60, 46, 42, 20, 6])), 0, 0, 0, 0])
    ratios = lambda changed: run.size_ratios(0, full * changed)
    assert run.sizes_hold(ratios(1.149)) and not run.sizes_hold(ratios(1.151)) and run.sizes_hold(ratios(1 / 1.149)) and not run.sizes_hold(ratios(1 / 1.151))
    one_leaf = np.ones(10)
    one_leaf[4] = 1.3
    assert not run.sizes_hold(ratios(one_leaf)), "one leaf is enough"
    one_leaf[4], one_leaf[5] = 1, 1.3
    assert run.sizes_hold(ratios(one_leaf)) and ratios(one_leaf)["4+5"] == pytest.approx((20 + 7.8) / 26)
    one_leaf[5] = 1.7
    assert not run.sizes_hold(ratios(one_leaf)), "the small side grows with its small leaf"


at = lambda lift, link=0.5, holds=True, reached=True: {"nested lift": lift, "link": link, "sizes hold": holds, "one cut reached": reached}


def test_the_smallest_strength_that_is_allowed():
    grid = (0, 0.1, 0.2, 0.3)
    found = run.smallest_strength(grid, [at(0.01, 0.8), at(0.02, 0.7), at(0.04, 0.5), at(0.05)], 0.03)
    assert found == {"value": pytest.approx(0.15), "link": pytest.approx(0.6), "reached": True, "stopped by": None}
    assert run.smallest_strength(grid, [at(0.03, 0.8), at(0.02), at(0.04), at(0.05)], 0.03)["value"] == 0
    dip = run.smallest_strength(grid, [at(0.02), at(0.01), at(0.04), at(0.05)], 0.03)
    assert dip["value"] == pytest.approx(0.15), "the running maximum stands at 0.02 before the rise"
    barred = run.smallest_strength(grid, [at(0.01), at(0.02, 0.7), at(0.04, holds=False), at(0.05)], 0.03)
    assert barred == {"value": 0.1, "link": 0.7, "reached": False, "stopped by": "the sizes"}, "a value behind a forbidden one is forbidden too"
    assert run.smallest_strength(grid, [at(0.01, holds=False), at(0.04), at(0.04), at(0.05)], 0.04)["value"] == pytest.approx(0.1), "0 may always be used"
    assert run.smallest_strength(grid, [at(0.01), at(0.02), at(0.021), at(0.022, 0.4)], 0.03) == {"value": 0.3, "link": 0.4, "reached": False, "stopped by": "the largest strengths"}
    assert run.smallest_strength(grid, [at(0.01), at(0.02, reached=False), at(0.04), at(0.05)], 0.03)["stopped by"] == "the one cut's lift"


def dial_folder(folder, nested_of, holds_until=99, close_of=None, proof_off=(0.0, 0.0)) -> Path:
    """Parts in which the one cut has its stored lift at link 0.4 + apart / 2, and the nested lift grows with apart as told, beside unlike numbers for each tree."""
    for tree in range(3):
        one_cut, nested = run.stored_levels(tree)["lift"]
        size = np.array([*run.larger_sizes(run.sizes_of(tree)), *[0] * run.sizes_of(tree).count(1)])

        def arrays(settings, lift_at, grown_at) -> dict:
            own = np.empty((1000, 11 * len(settings), 2))
            leaves = np.empty((1000, 11 * len(settings), 10))
            for n, link in enumerate(run.LINKS):
                for m, one in enumerate(settings):
                    own[:, n * len(settings) + m] = one_cut * link / (0.4 + one.apart / 2), nested * lift_at(tree, one)
                    leaves[:, n * len(settings) + m] = size * (1.5 if grown_at(one) else 1)
            return {"own": own + 0.1 + 0.01 * tree, "dealt": np.full(own.shape, 0.1 + 0.01 * tree), "leaves": leaves}

        keep(folder, run.dial_parts("grid", tree), arrays(run.GRID, lambda tree, one: nested_of(tree, one.apart) - 0.1 * (not one.longer), lambda one: one.apart >= holds_until))
        if close_of:
            keep(folder, run.dial_parts("close", tree), arrays([Strengths(0.0, close) for close in run.CLOSES], lambda tree, one: close_of(one.close), lambda one: False))
        proof = {key: values[:, :2] for key, values in arrays(run.GRID, lambda *_: 0, lambda one: False).items()}
        proof["own"][:, 0], proof["own"][:, 1] = (np.array([one_cut + off, nested + other]) + 0.1 + 0.01 * tree for off, other in (proof_off, (0.0, -0.02)))
        keep(folder, run.dial_parts("proof", tree), proof)
    return folder


def test_the_strengths_come_from_their_own_tree_and_curve(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    run.settle(dial_folder(tmp_path, lambda tree, apart: 0.7 + apart * (1 + tree)))
    trees = run.dials()
    for tree, label in enumerate(("P5", "P3", "P2")):
        one = trees[label]
        value = 0.3 / (1 + tree)
        assert one["apart"] == pytest.approx(value) and one["close"] == 0 and one["reached"] and one["stopped_by"] is None and one["grid_of_close"] is None
        assert one["link"] == pytest.approx(0.4 + value / 2) and one["captions_link"] == run.d78.stored_links(tree)[0]
        assert run.setting_of(NEW, tree) == (Strengths(one["apart"], 0.0, True), one["link"]) and run.setting_of(OLD, tree) == (run.AS_D78, run.d78.stored_links(tree)[1])
        goal = run.stored_levels(tree)["lift"][NESTED]
        assert one["longer_cutting"] == {"with": pytest.approx(goal * 0.7), "without": pytest.approx(goal * 0.6)}
        assert one["proof"]["the new lists"]["holds"] and not one["proof"]["D78's lists"]["holds"] and one["proof"]["D78's lists"]["off the stored lift"]["nested list"] == pytest.approx(-0.02)
    assert run.new_strengths()[P3].apart == pytest.approx(0.15) and "chance" not in (tmp_path / "dials.json").read_text() and "dealt" not in (tmp_path / "dials.json").read_text()


def test_close_is_read_at_the_largest_allowed_apart(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    folder = dial_folder(tmp_path, lambda tree, apart: 0.7 + apart, 0.1, lambda close: 0.7 + 0.5 * close)
    first = run.first_setting(folder, 0)
    assert (first["strengths"].apart, first["reached"], first["stopped by"], first["link"]) == (0, False, "the sizes", pytest.approx(0.4))
    found = run.final_setting(folder, 1)
    assert found["strengths"] == (0, pytest.approx(0.6), True) and found["reached"] and found["stopped by"] is None and list(found["grid of close"]) == ["0.0", "0.25", "0.5", "0.75", "1.0"]
    run.settle(folder)
    assert run.dials()["P2"]["close"] == pytest.approx(0.6) and run.dials()["P2"]["stopped_by"] is None


@pytest.mark.parametrize("until, stopped", [(0.4, "the sizes"), (99, "the largest strengths")])
def test_what_stopped_a_tree(tmp_path, monkeypatch, until, stopped):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    run.settle(dial_folder(tmp_path, lambda tree, apart: 0.7 + 0.1 * apart, until, lambda close: 0.8 + 0.1 * close))
    one = run.dials()["P5"]
    assert (one["reached"], one["stopped_by"], one["close"]) == (False, stopped, 1.0) and one["apart"] == (0.3 if until == 0.4 else 0.8)
    assert run.part_1_word(run.dials(), []) == "cannot be matched"


@pytest.mark.parametrize("off, holds", [((0.0049, -0.0049), True), ((0.0051, 0), False), ((0, -0.0051), False)])
def test_the_proof_allows_five_thousandths(tmp_path, monkeypatch, off, holds):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    run.settle(dial_folder(tmp_path, lambda tree, apart: 0.7 + apart, proof_off=off))
    trees = run.dials()
    assert trees["P3"]["proof"]["the new lists"]["holds"] is holds and trees["P3"]["stopped_by"] == (None if holds else "the proof")
    assert run.part_1_word(trees, []) == ("matched, and passes" if holds else "cannot be matched") and run.part_1_word(trees, ["1"]) == ("matched, but fails" if holds else "cannot be matched")
    assert run.lift_at_the_line(trees) == [f"{label}, {form}" for label in d77.LABELS for form, one in zip(("one cut", "nested list"), off) if one]


def test_the_proof_needs_the_sizes_too(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    folder = dial_folder(tmp_path, lambda tree, apart: 0.7 + apart)
    for block in range(5):
        found = dict(np.load(run.file_of(folder, f"proof 1 {block}")))
        found["leaves"][:, 0, 4] *= 1.3
        np.savez(run.file_of(folder, f"proof 1 {block}"), **found)
    run.settle(folder)
    assert [one["stopped_by"] for one in run.dials().values()] == [None, "the proof", None] and not run.dials()["P3"]["proof"]["the new lists"]["sizes hold"]


def test_a_lift_is_at_the_line_from_four_to_six_thousandths():
    tree = lambda off: {"P5": {"proof": {"the new lists": {"off the stored lift": {"one cut": 0.0, "nested list": off}}, "D78's lists": {"off the stored lift": {"one cut": 0.005, "nested list": 0.005}}}}}
    assert [run.lift_at_the_line(tree(off)) for off in (0.0039, 0.0041, -0.0059, 0.0061)] == [[], ["P5, nested list"], ["P5, nested list"], []]


def test_dials_of_another_program_are_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    with pytest.raises(SystemExit):
        run.dials()
    (tmp_path / "dials.json").write_text(json.dumps({"program": "another", "trees": {}}))
    with pytest.raises(SystemExit):
        run.dials()


# ---------------------------------------------------------------- the tests that set nothing: how a try is made

SOME_DIALS = {label: {"apart": 0.2 + 0.1 * tree, "close": 0.5 * tree, "link": 0.5 + 0.1 * tree, "captions_link": 0.0} for tree, label in enumerate(d77.LABELS)}


@pytest.fixture
def some_dials(monkeypatch):
    monkeypatch.setattr(run, "dials", lambda: SOME_DIALS)


def rows_by_hand(pool, tree, number, captions, own):
    """The captions, D79's two forms and D78's two forms from their streams."""
    links = d78.stored_links(tree)
    first = d77.row_lists(captions, d77.texts(pool, captions, links[0], 0.6), d78.pool_place(tree).first, number)
    trees = []
    for strengths, link in ((Strengths(0.2 + 0.1 * tree, 0.5 * tree), 0.5 + 0.1 * tree), (run.AS_D78, links[1])):
        rng = own()
        names = d77.texts(pool, rng, link, 0.6)
        groups = run.tree_groups(pool, names, run.sizes_of(tree), run.tree_numbers(rng, names, run.sizes_of(tree)), strengths)
        trees.append(run.both_forms(pool, groups, run.sizes_of(tree), strengths.longer))
    return first, trees


def test_d74s_way_on_one_pool(some_dials, monkeypatch):
    monkeypatch.setattr(run, "INTERVALS", 2)
    found = run.kept_pool(1, 4)
    pool = d77.made_up(np.random.default_rng([79, 7, 0, 1, 4]), run.plan_of(1))
    captions, trees = rows_by_hand(pool, 1, 4, np.random.default_rng([79, 7, 1, 0, 1, 4]), lambda: np.random.default_rng([79, 7, 1, 1, 1, 4]))
    assert found["leads"].shape == (2, 2, 100) and found["ends"].shape == (2, 2, 2, 2) and found["listed"].tolist() == [len(forms[1][0]) for forms in trees]
    for kind in range(2):
        for form in range(2):
            theirs = d77.kept_leads(pool, [captions, trees[kind][form]], np.random.default_rng([79, 7, 2, 1, 4]), 100, 2)
            assert np.array_equal(found["leads"][kind, form], theirs["leads"]) and np.array_equal(found["ends"][kind, form], theirs["ends"])


def test_a_dose_is_found_by_halving():
    asked = []
    assert run.smallest_dose(lambda at: asked.append(at) or at / 1000, 0.0375) == 0.38 and asked == [100, 50, 25, 37, 43, 40, 38]
    assert run.smallest_dose(lambda at: at / 1000, 0.038) == 0.38 and np.isnan(run.smallest_dose(lambda at: at / 1000, 0.1001)) and run.smallest_dose(lambda at: at / 1000, 0.1) == 1


def test_planting_keeps_sizes_and_overlaps_and_is_d77s_for_separate_groups():
    faults = run.planting_faults(1)
    assert faults == {"dose 0": 0, "sizes and overlaps": 0, "unlike D77's": 0}
    pool, names, numbers = a_pool(0)
    (one_cut,), (nested,) = run.both_forms(pool, run.tree_groups(pool, names, P5, numbers, Strengths(0.2)), P5, True)
    captions = d77.row_lists(stream(6), names, d78.pool_place(0).first, 0)
    planting = run.Planting(pool, [captions, [nested]], stream(7))
    before, after = (d76.point_scores(pool, [planting.row(0, dose), planting.row(1, dose)])[0] for dose in (0, 1))
    assert (after > before + 0.1).all() and len(planting.row(0, 0.5)) == 6 and len(planting.row(1, 0.5)) == 1
    assert [len(group) for group in planting.row(1, 0.7)[0]] == [len(group) for group in nested] and run.table_of(pool, one_cut).sum() == 315


def test_lists_with_as_many_groups_as_types_are_enough(some_dials, monkeypatch):
    types = len(d77.made_up(stream(20), run.plan_of(0)).units)
    for groups, enough in ((types, True), (types - 1, False)):
        rows = [[f"d{place}"] for place in range(groups)]
        monkeypatch.setattr(run, "captions_row", lambda *_: [rows])
        monkeypatch.setattr(run, "tree_row", lambda *_: [None, [rows]])
        monkeypatch.setattr(run, "table_of", lambda pool, one: one)
        if enough:
            assert run.knowing_pool(0, NEW, 3, False)[1] == [[rows], [rows]]
        else:
            with pytest.raises(d77.Stop):
                run.knowing_pool(0, NEW, 3, False)


def test_doses_and_planted_tries(tmp_path, some_dials, monkeypatch):
    monkeypatch.setattr(run, "DOSE_POOLS", 4)
    monkeypatch.setattr(run, "KNOWING_POOLS", 2)
    monkeypatch.setattr(run, "KNOWING_TRIES", 2)
    doses, chance = (run.doses_part(tmp_path, 2, NEW)[0][key] for key in ("doses", "without a signal"))
    plantings = []
    for number in range(4):
        pool = d77.made_up(np.random.default_rng([79, 8, 1, 2, number, 0]), run.plan_of(2))
        captions, trees = rows_by_hand(pool, 2, number, np.random.default_rng([79, 8, 1, 2, number, 1, 0, 0]), lambda: np.random.default_rng([79, 8, 1, 2, number, 1, 0, 1]))
        plantings.append((pool, run.Planting(pool, [captions, trees[NEW][NESTED]], np.random.default_rng([79, 8, 1, 2, number, 2]))))
    mean = lambda row, dose: np.mean([d76.point_scores(pool, [one.row(row, dose)])[0][0] for pool, one in plantings])
    assert chance == pytest.approx([mean(1, 0), mean(0, 0)])
    for dose, row, more in zip(doses, (0, 1, 0), (0.05, 0.07, 0.12)):
        assert mean(row, dose) >= mean(1, 0) + more
    keep(tmp_path, ["doses 2 0"], {"doses": np.array([[0.3, 0.4, 0.6]])})
    keep(tmp_path, ["doses 2 1"], {"doses": np.array([[0.3, 0.4, np.nan]])})
    leads = run.knows_part(tmp_path, 2, NEW)[1]["leads"]
    pool = d77.made_up(np.random.default_rng([79, 8, 0, 2, 1, 0]), run.plan_of(2))
    captions, trees = rows_by_hand(pool, 2, 1, np.random.default_rng([79, 8, 0, 2, 1, 1, 0, 0]), lambda: np.random.default_rng([79, 8, 0, 2, 1, 1, 0, 1]))
    planted = run.Planting(pool, [captions, trees[NEW][NESTED]], np.random.default_rng([79, 8, 0, 2, 1, 2, 1]))
    for setting, (mine, theirs) in enumerate(((0.3, 0), (0.6, 0.4))):
        assert leads[1, setting] == pytest.approx(d76.measured(pool, [planted.row(0, mine), planted.row(1, theirs)], [(0, 1)])["leads"][0])
    without = run.knows_part(tmp_path, 2, OLD)[0]["leads"]
    assert np.isnan(without[:, 1]).all() and np.isfinite(without[:, 0]).all(), "a dose that does not exist gives no lead"


# ---------------------------------------------------------------- the tests that set nothing: how they are read

REAL = {"captions": (0.139, 0.252, 0.099), "one": (0.946, 0.692, 0.681), "both": (0.290, 0.205, 0.192)}


def test_the_stored_numbers_of_the_lines():
    kept = [[run.d74_kept(tree, form) for tree in range(3)] for form in range(2)]
    assert [one["captions"] for one in kept[NESTED]] == [0.139, 0.252, 0.099] and [round(one["spread"], 4) for one in kept[NESTED]] == [0.0131, 0.0194, 0.0166]
    assert [round(one["half_width"], 4) for one in kept[NESTED]] == [0.0381, 0.0580, 0.0446] and [round(one["mean_lead"], 4) for one in kept[NESTED]] == [0.0177, 0.0259, 0.0154]
    assert [round(one["spread"], 4) for one in kept[ONE_CUT]] == [0.0129, 0.0192, 0.0185] and [round(one["half_width"], 4) for one in kept[ONE_CUT]] == [0.0349, 0.0481, 0.0462]
    assert [[run.d74_found(tree, setting)["first"] for tree in range(3)] for setting in run.SETTINGS] == [[946, 692, 681], [290, 205, 192]]
    assert [round(run.d74_found(tree, setting)["mean_lead"], 4) for setting in run.SETTINGS for tree in range(3)] == [0.0520, 0.0473, 0.0486, 0.0524, 0.0448, 0.0463]


def test_folder(folder, spread=lambda kind, form, tree: 1.0, half=lambda kind, form, tree: 1.0, named=lambda kind, tree: REAL["captions"][tree], found=lambda kind, setting, tree: REAL[setting][tree],
                chance=lambda kind, form, tree: 1.0) -> Path:
    """Parts of all seven lines: every number is what is asked for, times the stored one where the plan divides by it."""
    for tree in range(3):
        leads, ends = np.empty((400, 2, 2, 100)), np.empty((400, 2, 2, 25, 2))
        wave = np.where(np.arange(100) % 2, 1.0, -1.0)
        for kind in range(2):
            for form in range(2):
                stored = run.d74_kept(tree, form)
                leads[:, kind, form] = 0.01 * (1 + kind + 2 * form) + wave * stored["spread"] * spread(kind, form, tree) * 0.99 ** 0.5
                width = stored["half_width"] * half(kind, form, tree)
                wins = (np.arange(400 * 25) < round((named(kind, tree) if form == NESTED else 0.9) * 400 * 25)).reshape(25, 400).T
                ends[:, kind, form, :, 0] = np.where(wins, 0.001, -0.001 - width)
                ends[:, kind, form, :, 1] = ends[:, kind, form, :, 0] + 2 * width
        keep(folder, run.kept_parts(tree), {"leads": leads, "ends": ends, "listed": np.tile([10, 9], (400, 1))})
        level = np.array([[run.stored_levels(tree)["chance"][form] * chance(kind, form, tree) for form in range(2)] for kind in range(2)])
        lift = np.array([run.stored_levels(tree)["lift"]] * 2)
        noise = stream(8, tree).normal(size=(1000, 2, 2)) * 0.001
        leaves = np.tile([*run.larger_sizes(run.sizes_of(tree)), *[1] * run.sizes_of(tree).count(1)], (1000, 2, 1)) + stream(9, tree).integers(-1, 2, size=(1000, 2, 10))
        keep(folder, run.dial_parts("proof", tree), {"own": level + lift + noise, "dealt": np.tile(level, (1000, 1, 1)), "leaves": leaves, "cut": np.tile([[50, 10 + tree], [40, 0]], (1000, 1, 1)),
                                                     "top10": np.tile([[0.3, 0.07 + 0.01 * tree], [0.3, 0.02]], (1000, 1, 1)), "listed": np.tile([10, 9], (1000, 1))})
        for kind in range(2):
            planted = np.full((50, 20, 2, 3), -0.01)
            for n, setting in enumerate(("one", "both")):
                planted[:, :, n, 0] = 0.05 + 0.001 * (tree + 3 * n + 6 * kind)
                planted[:, :, n, 1] = np.where((np.arange(1000) < round(found(kind, setting, tree) * 1000)).reshape(20, 50).T, 0.001, -0.001)
            keep(folder, [f"knows {tree} {kind}"], {"leads": planted})
            keep(folder, [f"doses {tree} {kind}"], {"doses": np.array([[0.1 * tree + 0.01 * kind, 0.2, 0.3]])})
    return folder


test_folder.__test__ = False


def test_all_lines_pass_with_the_stored_numbers(tmp_path):
    lines = run.read_lines(test_folder(tmp_path), NEW)
    assert list(lines) == list("1234567") and all(one["passes"] and not one["luck could do it"] for one in lines.values())
    names = {line: list(one["measures"]) for line, one in lines.items()}
    assert names == {"1": ["captions named, no signal"], "2": ["spread, nested list"], "3": ["half width, nested list"], "4": ["spread, one cut", "half width, one cut"], "5": ["one knows, +0.05"],
                     "6": ["both know, +0.05"], "7": ["chance level, nested list", "chance level, one cut"]}
    for line in "2347":
        for one in lines[line]["measures"].values():
            assert one["against_the_limits"] == pytest.approx([1, 1, 1]) and one["made_up"] == pytest.approx(one["stored"])
    for line, key in (("1", "captions"), ("5", "one"), ("6", "both")):
        one, = lines[line]["measures"].values()
        assert one["made_up"] == pytest.approx(REAL[key], abs=1e-4) and one["stored"] == list(REAL[key]) and one["real"] == pytest.approx(np.mean(REAL[key]))


def test_every_line_is_read_from_its_own_kind_form_and_tree(tmp_path):
    number = lambda kind, form, tree: 1 + 0.01 * (1 + tree + 3 * form + 6 * kind)
    folder = test_folder(tmp_path, number, lambda *at: number(*at) + 0.2, lambda kind, tree: 0.2 + 0.04 * tree + 0.2 * kind, lambda kind, setting, tree: 0.3 + 0.05 * tree + 0.2 * kind + 0.02 * (setting == "one"),
                         lambda *at: number(*at) - 0.3)
    for kind in range(2):
        lines = run.read_lines(folder, kind)
        read = lambda line, name: lines[line]["measures"][name]["against_the_limits"]
        for form, listing in enumerate(("one cut", "nested list")):
            wanted = np.array([number(kind, form, tree) for tree in range(3)])
            assert read("2" if form else "4", f"spread, {listing}") == pytest.approx(wanted) and read("3" if form else "4", f"half width, {listing}") == pytest.approx(wanted + 0.2)
            assert read("7", f"chance level, {listing}") == pytest.approx(wanted - 0.3)
        assert read("1", "captions named, no signal") == pytest.approx([0.2 + 0.04 * tree + 0.2 * kind for tree in range(3)])
        assert read("5", "one knows, +0.05") == pytest.approx([0.32 + 0.05 * tree + 0.2 * kind for tree in range(3)]) and read("6", "both know, +0.05") == pytest.approx([0.3 + 0.05 * tree + 0.2 * kind for tree in range(3)])
        beside = run.beside(folder, kind)
        assert beside["mean_lead_without_a_signal"]["nested list"] == {"made_up": pytest.approx([0.01 * (3 + kind)] * 3), "stored": pytest.approx([0.0177, 0.0259, 0.0154], abs=5e-5)}
        assert beside["order_free_lift"]["made_up"] == pytest.approx([[0.07, 0.08, 0.09], [0.02] * 3][kind]) and beside["names_with_a_chance_cut_to_0"] == pytest.approx([[0.2, 0.22, 0.24], [0] * 3][kind])
        assert beside["lists_under_ten_groups"] == [kind] * 3 and beside["doses"][2][0] == pytest.approx(0.2 + 0.01 * kind)
        assert beside["true_lead_when_planted"]["both know, +0.05"]["made_up"] == pytest.approx([0.053 + 0.001 * (tree + 6 * kind) for tree in range(3)])


def failing(tmp_path, **changed) -> list[str]:
    return [line for line, one in run.read_lines(test_folder(tmp_path, **changed), NEW).items() if not one["passes"]]


@pytest.mark.parametrize("changed, failed", [
    ({"named": lambda kind, tree: 0.082}, []), ({"named": lambda kind, tree: 0.081}, ["1"]), ({"named": lambda kind, tree: 0.326}, []), ({"named": lambda kind, tree: 0.328}, ["1"]),
    ({"named": lambda kind, tree: (0.9, 0.0, 0.0)[tree]}, []), ({"spread": lambda kind, form, tree: 1.149}, []), ({"spread": lambda kind, form, tree: 1.151}, ["2", "4"]),
    ({"spread": lambda kind, form, tree: 1 / 1.151}, ["2", "4"]), ({"spread": lambda kind, form, tree: (1.31, 1, 1)[tree] if form else 1}, ["2"]), ({"spread": lambda kind, form, tree: (1.29, 1, 1)[tree]}, []),
    ({"spread": lambda kind, form, tree: 1 if form else (1, 1, 1 / 1.31)[tree]}, ["4"]), ({"half": lambda kind, form, tree: 1.151 if form else 1}, ["3"]), ({"half": lambda kind, form, tree: 1 if form else 0.86}, ["4"]),
    ({"found": lambda kind, setting, tree: 0.672 if setting == "one" else 0.13}, ["5"]), ({"found": lambda kind, setting, tree: 0.674 if setting == "one" else 0.128}, ["6"]),
    ({"found": lambda kind, setting, tree: 0.874 if setting == "one" else 0.33}, ["5", "6"]), ({"found": lambda kind, setting, tree: 0.872 if setting == "one" else 0.328}, []),
    ({"chance": lambda kind, form, tree: 1.151 if form else 1}, ["7"]), ({"chance": lambda kind, form, tree: 1 if form else 1.151}, ["7"]), ({"chance": lambda kind, form, tree: 1.149}, []),
    ({"chance": lambda kind, form, tree: (1, 1.31, 1)[tree]}, ["7"]), ({"chance": lambda kind, form, tree: 1.4 if kind else 1}, [])])
def test_the_limits_of_every_line(tmp_path, changed, failed):
    assert failing(tmp_path, **changed) == failed


def share_measure(shares, average=(0.1, 0.3), tries=25) -> run.Measure:
    return run.Measure("a share", "share", [0.2, 0.2, 0.2], [np.asarray(shares, float)] * 3, average, None, tries)


def test_how_far_luck_reaches():
    shares = np.tile([0.0, 0.4], 200)
    one = share_measure(shares)
    wanted = (shares.var(ddof=1) - (0.4 * 0.6 / 24) / 2) ** 0.5
    assert one.scatter(0) == pytest.approx(wanted) and share_measure(np.full(400, 0.2)).scatter(1) == 0, "nothing is left of tries that scatter less than luck"
    ratio = run.Measure("a mean", "mean", [2.0, 4.0, 8.0], [np.array([1.0, 3.0]), np.array([4.0, 4.0]), np.array([8.0, 16.0])], (0.9, 1.1), (0.5, 2))
    assert ratio.values(ratio.pools) == pytest.approx([1, 1, 1.5]) and [ratio.scatter(tree) for tree in range(3)] == pytest.approx([2 ** 0.5 / 2, 0, 8 / 2 ** 0.5 / 8]) and ratio.real == 1
    spread = run.Measure("a spread", "spread", [2.0] * 3, [np.array([4.0, 16.0])] * 3, (0.9, 1.1), (0.5, 2))
    assert spread.values(spread.pools) == pytest.approx([10 ** 0.5 / 2] * 3) and spread.scatter(0) == pytest.approx(2 ** 0.5 / 2)
    found = run.luck_range(0.45, [0.1, 0.2, 0.3])
    assert found["range"] == pytest.approx([0.45 - 1.96 * 0.2, 0.45 + 1.96 * 0.2]) and found["range_for_three_pools"][1] == pytest.approx(0.45 + 1.96 * 0.14 ** 0.5 / 3)


def test_the_luck_of_a_pools_own_tries_is_counted_from_their_number(tmp_path):
    lines = run.measures(test_folder(tmp_path), NEW)
    assert [lines[line][0].tries for line in (1, 5, 6)] == [25, 20, 20]


def test_a_line_that_fails_can_be_luck_and_can_be_at_the_line():
    wide, narrow = share_measure(np.tile([0.0, 0.9], 200), (0.1, 0.4)), share_measure(np.full(400, 0.45), (0.1, 0.4))
    read = [run.read_measure(one, [0, 1, 0]) for one in (wide, narrow)]
    assert [one["passes"] for one in read] == [False, False] and [one["luck could do it"] for one in read] == [True, False] and [one["at the line"] for one in read] == [False, False]
    near = run.read_measure(share_measure(np.tile([0.0, 0.8], 200), (0.1, 0.41)), [0, 1, 0])
    assert near["passes"] and near["at the line"] and not run.read_measure(share_measure(np.tile([0.0, 0.8], 200), (0.1, 0.45)), [0, 1, 0])["at the line"]
    one_tree = run.Measure("a mean", "mean", [1.0] * 3, [np.full(400, 1.0), np.full(400, 1.0), 1.3 + stream(10).normal(size=400) * 0.1], (0.5, 1.5), (0.7, 1.3))
    assert run.read_measure(one_tree, [0, 1, 0])["at the line"], "the limit of one tree"


def test_luck_must_reach_every_failed_measure_of_a_line(monkeypatch):
    lucky, unlucky, good = share_measure(np.tile([0.0, 0.9], 200), (0.1, 0.4)), share_measure(np.full(400, 0.45), (0.1, 0.4)), share_measure(np.full(400, 0.3), (0.1, 0.4))
    monkeypatch.setattr(run, "measures", lambda folder, kind: {n: [one._replace(name=str(m)) for m, one in enumerate(both)] for n, both in enumerate(((lucky, unlucky), (lucky, good), (good, good)))})
    lines = run.read_lines(None, NEW)
    assert [(one["passes"], one["luck could do it"]) for one in lines.values()] == [(False, False), (False, True), (True, False)]


def test_the_part_of_the_one_cut_is_taken_off_the_nested_lift(tmp_path):
    x, noise = stream(11).normal(size=1000) * 0.02, stream(12).normal(size=1000) * 0.005
    assert run.beside_a_line(0.03 + 0.8 * x + noise, x) == pytest.approx(0.005, rel=0.1)
    folder = test_folder(tmp_path)
    for tree in range(3):
        own = np.zeros((1000, 2, 2))
        one, other = np.random.default_rng([7911, 13, tree]).normal(size=(2, 1000))
        own[:, 1, ONE_CUT], own[:, 1, NESTED], own[:, 0] = 0.07 + 0.02 * one, 0.025 + 0.02 * one + 0.005 * other, 0.5
        found = dict(np.load(run.file_of(folder, f"proof {tree} 0")))
        for block in range(5):
            np.savez(run.file_of(folder, f"proof {tree} {block}"), **found | {"own": own[200 * block:200 * (block + 1)], "dealt": np.zeros((200, 2, 2))})
    read = run.read_lifts(folder, OLD)
    assert read["average"] == pytest.approx(0.025, abs=0.002) and read["real"] == pytest.approx((0.0474 + 0.0415 + 0.0571) / 3, abs=5e-5)
    assert read["luck"]["beside the one-cut lift"]["scatter"] == pytest.approx([0.005] * 3, rel=0.1) and read["luck"]["plain"]["scatter"] == pytest.approx([0.0206] * 3, rel=0.1)
    assert not read["luck could do it"] and read["luck_on_the_plain_reading"], "0.024 apart: more than 1.96 x 0.005 and less than 1.96 x 0.021"


def test_the_word_and_the_marks_of_part_1(tmp_path, monkeypatch):
    proof = {kind: {"off the stored lift": {"one cut": 0.0, "nested list": 0.0}} for kind in run.LISTS}
    monkeypatch.setattr(run, "dials", lambda: {label: {"stopped_by": None, "proof": proof} for label in d77.LABELS})
    first = run.part_1(test_folder(tmp_path))
    assert first["word"] == "matched, and passes" and first["failed"] == {"the new lists": [], "D78's lists": []} and first["times_as_often_as_on_the_real_drives"] == pytest.approx(1, abs=1e-3)
    first = run.part_1(test_folder(tmp_path, named=lambda kind, tree: (0.4, 0.05)[kind], chance=lambda kind, form, tree: 1.2 if kind else 1))
    assert first["word"] == "matched, but fails" and first["failed"] == {"the new lists": ["1"], "D78's lists": ["1", "7"]} and first["times_as_often_as_on_the_real_drives"] == pytest.approx(0.4 / 0.16333, abs=1e-3)
    only_old = run.part_1(test_folder(tmp_path, named=lambda kind, tree: (0.2, 0.05)[kind]))
    assert only_old["word"] == "matched, and passes" and only_old["failed"] == {"the new lists": [], "D78's lists": ["1"]}
    assert first["marks"]["luck could do it"] == {"the new lists": [], "D78's lists": []} and first["marks"]["luck could do it, D78's lift"]
    assert "sizes vary more than D78's" in first["marks"]


def test_the_scatter_of_a_groups_size(tmp_path):
    folder = test_folder(tmp_path)
    for block in range(5):
        found = dict(np.load(run.file_of(folder, f"proof 0 {block}")))
        found["leaves"][:, 0, 4] = 20 + 3 * np.where(np.arange(200) % 2, 1, -1)
        found["leaves"][:, 1, 4] = 20 + 2 * np.where(np.arange(200) % 2, 1, -1)
        found["leaves"][:, :, 5] = 6
        np.savez(run.file_of(folder, f"proof 0 {block}"), **found)
    small = run.size_scatter(folder, 0)
    assert small["4+5"]["times"] == pytest.approx(1.5) and small["4+5"]["mean"] == [26, 26] and set(small) == {"0+1+2+3", "4+5", "0+1+3", "2", "0"}, "known groups only"
    proof = {kind: {"off the stored lift": {}} for kind in run.LISTS}
    trees = {label: {"stopped_by": None, "proof": proof} for label in d77.LABELS}
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(run, "dials", lambda: trees)
        wider = run.part_1(folder)["marks"]["sizes vary more than D78's"]
        patched.setattr(run, "VARIES_MORE", 1.6)
        assert "P5, 4+5" in wider and "P5, 4+5" not in run.part_1(folder)["marks"]["sizes vary more than D78's"]


# ---------------------------------------------------------------- part 2

def test_part_2_uses_d78s_places_with_the_new_trees(some_dials):
    for mine, theirs, roots in ((run.price_place(6, 320), d78.price_place(6, 320), range(11, 15)), (run.pool_place(4), d78.pool_place(4), range(15, 19)), (run.pool_place(1), d78.pool_place(1), range(15, 19))):
        assert (mine.plan, mine.first, mine.where, mine.second[:3]) == (theirs.plan, theirs.first, theirs.where, tuple(theirs.second)) and mine.roots == tuple([79, n] for n in roots)
        assert mine.second.strengths == {P5: (0.2, 0.0, True), P3: (pytest.approx(0.3), 0.5, True), P2: (0.4, 1.0, True)}
    assert run.PRICE_SIZES == {1: (240, 320, 400, 560, 800), 6: (200, 320, 400, 560, 800)} == d78.SIZES and d78.sizes_for_more_tries({}) == []


STEEP = np.stack([np.linspace(0.05, 0.35, 11), np.linspace(0.05, 0.15, 11), np.linspace(0.04, 0.14, 11)])


def made_tries(cells: dict, tries: int, number_of, score_of=lambda cell: 0.1) -> dict:
    """In every cell the rule names the captions in `captions` tries and the tree in `tree` tries. The mean lead is the goal."""
    leads, scores = np.zeros((tries, len(cells), 3)), np.zeros((tries, len(cells), 2))
    for column, cell in enumerate(cells.values()):
        own = number_of(cell)
        leads[:, column, 0] = (cell.goal or 0) + np.where(np.arange(tries) % 2, 0.001, -0.001)
        leads[:, column, 1:] = -0.02, 0.02
        ends = own["captions"], own["captions"] + own["tree"]
        leads[:ends[0], column, 1:], leads[ends[0]:ends[1], column, 1:] = (0.001, 0.02), (-0.02, -0.001)
        scores[:, column] = 0.3, score_of(cell)
    return {"leads": leads, "shares": np.ones((tries, len(cells), 2)), "groups": np.full((tries, len(cells)), 10), "scores": scores, "readable": np.ones(tries, bool), "counted": np.ones(tries), "failing": np.ones(tries)}


def count_of(number: int, cell) -> dict:
    goals = [None, 0, 0.03, 0.05, 0.08, 0.12, -0.05]
    return {"captions": 300 + 40 * number + 3 * goals.index(cell.goal) + cell.strength + 21 * (1 - cell.form), "tree": 10}


@pytest.fixture
def second_parts(tmp_path, some_dials, monkeypatch):
    monkeypatch.setattr(d78, "SIZES", {1: (320, 560), 6: (320, 560)})
    monkeypatch.setattr(d78, "planting_pools", lambda pairs: 200)
    monkeypatch.setattr(d78, "POOL_PLANTING", 200)
    for number in range(9):
        keep(tmp_path, d78.pool_plant_parts(number), {"scores": np.repeat(STEEP[None], 200, 0)})
        keep(tmp_path, d78.pool_count_parts(number), made_tries(d78.pool_cells(number, STEEP), 2000, lambda cell: count_of(number, cell), lambda cell: 0.2 + 0.01 * number + 0.001 * cell.strength))
    for seeds in (1, 6):
        for pairs in (320, 560):
            keep(tmp_path, d78.plant_parts(seeds, pairs), {"scores": np.repeat(STEEP[None], 200, 0)})
            keep(tmp_path, d78.count_parts(seeds, pairs), made_tries(d78.price_cells(STEEP, side_line=False), 1000, lambda cell: {"captions": 100 + seeds + cell.strength + 10 * cell.form, "tree": 0}, lambda cell: 0.3))
    return tmp_path


FIRST = {"word": "matched, and passes", "times_as_often_as_on_the_real_drives": 1.7}


def test_part_2_reads_d78s_question_from_the_new_parts(second_parts):
    second, old = run.part_2(second_parts, FIRST), run.stored_d78()
    assert second["words_may_be_used"] and second["times_as_often_as_on_the_real_drives"] == 1.7 and not run.part_2(second_parts, FIRST | {"word": "matched, but fails"})["words_may_be_used"]
    for number, (pool, own) in enumerate(zip(d78.TESTS, (2, 2, 2, 0, 2, 0))):
        for goal in (0, 0.05, None):
            name = d78.name_of(1, own, goal)
            one = second["beside_d78"]["pools"][pool][name]
            mine, theirs = count_of(number, d78.Cell(1, own, goal, 0, 0, 0))["captions"], old["question_2"]["cells"][pool][name]
            assert one["as_is"] == {"new": mine, "d78": theirs["as_is"]["captions"], "tries": 2000, "differ": run.two_shares(mine, theirs["as_is"]["captions"], 2000)["differ"]}
            assert one["moved"]["d78"] == theirs["moved"]["captions"] and one["tree_score"] == pytest.approx([0.2 + 0.01 * number + 0.001 * own, theirs["scores"][1]])
        added = second["added_to_the_pools"][pool]
        assert added["marks"][0] == "the tree knows more" and added["score_without_names"] == {"new": pytest.approx(0.2 + 0.01 * number), "d78": old["question_2"]["cells"][pool][d78.name_of(1, 0, None)]["scores"][1]}
        assert added["same_knowledge"] == "the form alone names the captions"
        assert added.get("printed_score") == {3: 0.072, 4: 0.131, 5: 0.029}.get(number) and ("behaviour scores unlike the printed score" in added["marks"]) == (number > 2)
    assert "nested list, 60%, same names" not in second["price"]["sizes"]["1 seeds, 10 types, 320 pairs"]["cells"]
    assert second["same_knowledge_of_the_price"]["nested list, 60%"] == "the form alone names the captions" and second["price"]["forms"]["nested list"]["more_tries"] == {}
    rows = {row.split("|")[1].strip(): [part.strip() for part in row.split("|")] for row in run.six_pools_table(second).splitlines()[2:]}
    share = lambda pool, name, way: f"{second['beside_d78']['pools'][pool][name][way]['new'] / 2000:.1%} / {second['beside_d78']['pools'][pool][name][way]['d78'] / 2000:.1%}"
    row = rows["SimLingo's test pool"]
    assert [one.rstrip("*") for one in row[2:9]] == [*(share("SimLingo's test pool", d78.name_of(1, 2, goal), "moved") for goal in (0, 0.03, 0.05, 0.08, 0.12)),
                                                    share("SimLingo's test pool", d78.name_of(1, 2, None), "as_is"), share("SimLingo's test pool", d78.name_of(0, 2, 0), "moved")]
    assert row[10] == "not fair, misses it at least every second time" and not [line for line in run.six_pools_table(second | {"words_may_be_used": False}).splitlines() if "not fair" in line]


def test_the_printed_score_against_the_middle_of_the_made_up_ones(second_parts):
    cells, old = d78.pool_counts(second_parts, 4), run.stored_d78()["question_2"]["cells"][d78.TESTS[4]]
    place = list(d78.pool_cells(4, STEEP)).index(d78.name_of(1, 2, None))
    for low, mark in ((0.1305, True), (0.1200, False)):
        tries = made_tries(d78.pool_cells(4, STEEP), 2000, lambda cell: count_of(4, cell))
        tries["scores"][:, place, 1] = np.linspace(low, low + 0.0205, 2000)
        keep(second_parts, d78.pool_count_parts(4), tries)
        found = run.pool_marks(second_parts, 4, cells, old, False)
        assert ("behaviour scores unlike the printed score" in found["marks"]) == mark and found["scores_middle_95"] == pytest.approx([low + 0.0205 * 0.025, low + 0.0205 * 0.975], abs=1e-5)


def test_a_printed_lead_that_no_captions_reach(second_parts):
    """On UniAD's pool the captions lead by 0.04 at most, and the printed lead is nearest to 0.05."""
    flat = np.stack([np.linspace(0.04, 0.08, 11), np.linspace(0.04, 0.07, 11), np.linspace(0.04, 0.07, 11)])
    keep(second_parts, d78.pool_plant_parts(5), {"scores": np.repeat(flat[None], 200, 0)})
    tries, name = made_tries(d78.pool_cells(5, flat), 2000, lambda cell: count_of(5, cell)), d78.name_of(1, 0, 0.05)
    column = list(d78.pool_cells(5, flat)).index(name)
    tries["leads"][:, column, 0], tries["leads"][:, column, 1:] = 0.04, 0.04 + np.linspace(0.05, 0.07, 2000)[:, None] * [-1, 1]
    keep(second_parts, d78.pool_count_parts(5), tries)
    second = run.part_2(second_parts, FIRST)
    cell, reading = second["pools"]["cells"]["UniAD"][name], second["pools"]["pools"]["UniAD"]
    assert not cell["reachable"] and cell["mean_lead"] == pytest.approx(0.04) and "as_is" not in cell and reading["printed"]["middle_95_there"] == pytest.approx([0.0505, 0.0695], abs=1e-5)
    assert reading["word_at_0.05"] == "not reachable" and "unlike the printed interval" not in reading["marks"]
    old = run.stored_d78()["question_2"]["cells"]["UniAD"][name]
    assert second["beside_d78"]["pools"]["UniAD"][name]["moved"] == {"new": None, "d78": old["moved"]["captions"], "tries": 2000, "differ": False}
    row = next(line for line in run.six_pools_table(second).splitlines() if line.startswith("| UniAD"))
    assert row.split("|")[4].strip() == f"not reachable / {old['moved']['captions'] / 2000:.1%}" and row.split("|")[5].strip() == "not reachable / not reachable"
    assert run.pool_counts(second_parts, 3) == run.d78_pool_counts(second_parts, 3), "the other pools are as D78 reads them"


def test_the_words_under_the_mark_the_tree_knows_more():
    word, captions = run.word_where_the_tree_knows_more, "the form alone names the captions"
    assert word(captions, 0.1, 0.1049, True) == captions and word(captions, 0.1, 0.1051, True) == run.NO_WORD and word(captions, 0.1, 0.2, False) == captions
    for other in ("the form alone names the tree", "named too often, no side", "not shown to be named too often"):
        assert word(other, 0.2, 0.1, True) == run.NO_WORD and word(other, 0.2, 0.1, False) == other
    assert run.moved_link(0.449) and not run.moved_link(0.451)


def test_the_price_keeps_a_word_only_if_all_four_cells_may():
    name, sizes = d78.name_of(1, 2, None), [f"{seeds} seeds, 10 types, {pairs} pairs" for seeds in (1, 6) for pairs in (320, 560)]
    reading = {listing: {"same_knowledge": {known: {"word": "the form alone names the captions", "cells": dict.fromkeys(sizes)} for known in ("0%", "30%", "60%")}} for listing in run.LISTINGS}
    cells = lambda bad: {where: {"cells": {d78.name_of(form, strength, None): {"scores": [0.2, 0.09 if (where, form, strength) == bad else 0.1]} for form in range(2) for strength in range(3)}} for where in sizes}
    found = run.same_knowledge_of_the_price({"forms": reading, "sizes": cells((sizes[3], 1, 2))}, {"sizes": cells(None)}, True)
    assert name == "nested list, 60%, same knowledge" and [key for key, word in found.items() if word == run.NO_WORD] == ["nested list, 60%"]
    unlike = iter("abcd" * 6)
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(run, "word_where_the_tree_knows_more", lambda *_: next(unlike))
        assert set(run.same_knowledge_of_the_price({"forms": reading, "sizes": cells(None)}, {"sizes": cells(None)}, True).values()) == {run.NO_WORD}


def test_two_shares_differ_if_their_intervals_lie_apart():
    assert not run.two_shares(500, 560, 2000)["differ"] and run.two_shares(500, 640, 2000)["differ"] and run.two_shares(640, 500, 2000)["differ"]


# ---------------------------------------------------------------- part 3

def test_the_held_choice_is_the_one_of_the_pool_as_it_stands():
    """One type of 4 drives, three groups. On the pool they match 0.5, 0.5 and 0.6: place 1 leads, an equal one does not replace it, then place 3 does."""
    both, groups = np.zeros((10, 3), np.float32), np.zeros((10, 3), np.float32)
    both[:3], groups[:3] = [[2, 0, 4], [2, 4, 0], [3, 3, 0]], [[2, 4, 4], [2, 4, 4], [4, 4, 4]]
    free, held = run.free_and_held([both], groups, [np.array([4.0, 4.0, 4.0], np.float32)])
    assert free[0] == pytest.approx([(0.5 + 0.5 + 8 * 0.6) / 10, (0 + 9 * 1.0) / 10, 1.0]) and held[0] == pytest.approx([free[0, 0], (0 + 0 + 8 * 0.6) / 10, (1 + 1 + 0) / 10])
    assert np.array_equal(free, d76.ranked_match([both], groups, [np.array([4.0, 4.0, 4.0], np.float32)]))


def test_every_list_holds_its_own_choice():
    rng = stream(21)
    groups, gap = rng.integers(5, 30, size=(30, 1)) * np.ones((1, 8)), np.full(8, 12.0)
    both = np.minimum(rng.integers(0, 12, size=(30, 8)), groups)
    together = run.free_and_held([both], groups, [gap])
    apart = [run.free_and_held([both[n:n + 10]], groups[n:n + 10], [gap]) for n in (0, 10, 20)]
    assert together == pytest.approx(np.concatenate(apart, axis=1)) and np.abs(together[0] - together[1]).max() > 0.01


def test_a_try_of_part_3_by_hand(some_dials):
    place = run.pool_place(5)
    cells = {name: cell for name, cell in d78.pool_cells(5, STEEP).items() if name in run.lean_names(5)}
    found = run.lean_try(place, cells, 7)
    theirs = d78.one_try(place, cells, 7)
    assert np.array_equal(found["leads"], theirs["leads"]) and found["held"].shape == (3, 2) and found["row_shifts"].shape == found["gains"].shape == (3, 2)
    _, pool, rows, against = d78.rows_of(place, cells, 7)
    free, held = run.scores_both_ways(pool, rows)
    a, b = against[1]
    assert found["held"][1] == pytest.approx(np.percentile((held[a] - held[b])[1:], (2.5, 97.5))) and found["gains"][1] == pytest.approx([(free[row] - held[row])[1:].mean() for row in (a, b)])
    assert found["row_shifts"][1] == pytest.approx([np.percentile(free[row][1:], (2.5, 97.5)).mean() - free[row][0] for row in (a, b)]) and d76.ranked_match is not run.free_and_held
    assert found["gains"].min() >= 0 and np.array_equal(free, d76.middles(pool.in_draws(*pool.drives_by_place(d77.runs_of(rows))), rows))


def test_the_cells_of_part_3():
    assert run.lean_names(0) == ["nested list, 60%, same score", "one cut, 60%, same score", "nested list, 60%, lead +0.03"]
    assert [run.lean_names(number)[2] for number in range(1, 6)] == ["nested list, 60%, lead +0.05"] * 2 + ["nested list, 0%, lead +0.08", "nested list, 60%, lead +0.03", "nested list, 0%, lead +0.05"]
    place, cells = run.lean_place(None, OLD, 3)
    stored = run.stored_d78()["question_2"]["cells"]["H29"]
    assert place == d78.pool_place(3) and place.roots == ([78, 5], [78, 6], [78, 7], [78, 8]) and list(cells) == run.lean_names(3)
    assert [[cell.first, cell.second] for cell in cells.values()] == [stored[name]["links"] for name in cells] and [cell.row for cell in cells.values()] == [6, 24, 15]


def test_the_new_cells_of_part_3_are_those_of_part_2(some_dials, monkeypatch):
    cells = d78.pool_cells(2, STEEP)
    monkeypatch.setattr(d78, "pool_cells_of", lambda folder, number: cells if (folder, number) == ("folder", 2) else None)
    place, found = run.lean_place("folder", NEW, 2)
    assert place == run.pool_place(2) and found == {name: cells[name] for name in run.lean_names(2)}


@pytest.mark.parametrize("free, held, word", [(0.005, 0.0, "no shift to explain"), (0.0051, 0.0, "yes, the new choice makes the shift"), (0.012, 0.0039, "yes, the new choice makes the shift"),
                                              (0.012, 0.0041, "partly"), (0.012, 0.0079, "partly"), (0.012, 0.0081, "no"), (0.012, -0.0039, "yes, the new choice makes the shift"),
                                              (0.012, -0.0041, "yes, the new choice makes the shift and more than the whole of it")])
def test_the_words_of_the_shift(free, held, word):
    assert run.shift_word(free, held) == word


def test_a_shift_at_the_line():
    around = lambda value: value + np.linspace(-0.0005, 0.0005, 2000)
    line = lambda free, held: run.shift_at_the_line(around(free), np.full(2000, held), run.shift_word(free, held))
    assert line(0.0052, 0.0) and not line(0.012, 0.0) and line(0.012, 0.00405) and line(0.012, 0.0079) and line(0.012, -0.00395) and not line(0.012, 0.006)
    assert not run.shift_at_the_line(around(0.004), np.full(2000, 0.004 / 3), "no shift to explain"), "without a shift no share is read"


def test_the_words_of_the_lean():
    word = lambda leaning, left: run.lean_word([True] * leaning + [False] * (6 - leaning), [True] * left + [False] * (6 - left))
    assert [word(6, left) for left in range(7)] == ["the shift makes the lean"] * 2 + ["on some pools"] * 3 + ["it does not"] * 2
    assert [word(4, left) for left in range(5)] == ["the shift makes the lean"] * 2 + ["on some pools"] + ["it does not"] * 2 and word(3, 0) == "no word, fewer than four pools lean"
    assert run.lean_word([True] * 4 + [False] * 2, [False] * 4 + [True] * 2) == "the shift makes the lean", "a pool that did not lean at first is not counted"
    assert run.leans_to_captions({"captions": 60, "tree": 10}) and not run.leans_to_captions({"captions": 10, "tree": 60}) and not run.leans_to_captions({"captions": 60, "tree": 50})


def lean_tries(tries: int, shift, held, half=0.02, off=0.0) -> dict:
    """Three cells: the middle lies `shift(cell)` above the lead, and `held(cell)` with the choice held."""
    lead = np.linspace(-0.03, 0.03, tries) + off
    leads, ends = np.empty((tries, 3, 3)), np.empty((tries, 3, 2))
    for cell in range(3):
        leads[:, cell] = np.stack([lead, lead + shift(cell) - half, lead + shift(cell) + half], 1)
        ends[:, cell] = np.stack([lead + held(cell) - half, lead + held(cell) + half], 1)
    return {"leads": leads, "held": ends, "row_shifts": np.tile([[0.01, 0.02], [0.03, 0.04], [0.05, 0.06]], (tries, 1, 1)), "gains": np.tile([[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]], (tries, 1, 1))}


def test_who_is_named_as_it_is_centred_and_held():
    tries = lean_tries(2000, lambda cell: 0.01, lambda cell: -0.005, off=0.004)
    found, lead = run.named_three_ways(tries, 0), tries["leads"][:, 0, 0]
    count = lambda above, moved: {"captions": int((lead - moved > 0.02 - above).sum()), "tree": int((lead - moved < -0.02 - above).sum())}
    for way, above in (("as it is", 0.01), ("centred", 0.0), ("held", -0.005)):
        assert found[way]["as_is"] == count(above, 0) and found[way]["moved"] == count(above, 0.004)
        assert found[way]["word"] == d78.settled(d78.fairness_of_both(found[way]["moved"], 2000), d78.fairness_of_both(found[way]["as_is"], 2000))
    assert [found[way]["leans to the captions"] for way in found] == [True, False, False]
    far = run.named_three_ways(lean_tries(2000, lambda cell: 0, lambda cell: 0, half=0.05, off=0.1), 0)["centred"]
    assert far["as_is"]["captions"] == 2000 and far["moved"]["captions"] == 0 and far["word"] == "at the line", "the counts as they stand have a say too"


def test_part_3_from_the_kept_tries_to_the_words(tmp_path, monkeypatch):
    for kind in range(2):
        for number in range(6):
            keep(tmp_path, run.lean_parts(kind, number), lean_tries(2000, lambda cell: (0.01 + 0.001 * number + 0.01 * kind, 0.002, 0.02)[cell], lambda cell: (0.002 + 0.001 * kind, 0.001, 0.0)[cell]))
    monkeypatch.setattr(run, "as_stored", lambda number, tries: True)
    for kind in range(2):
        found = run.part_3(tmp_path, kind)
        assert found["nested"]["S"] == pytest.approx(0.0125 + 0.01 * kind) and found["nested"]["H"] == pytest.approx(0.002 + 0.001 * kind) and found["nested"]["word"] == "yes, the new choice makes the shift"
        assert found["one cut"]["S"] == pytest.approx(0.002) and found["one cut"]["word"] == "no shift to explain" and found["nested"]["lean"] == "the shift makes the lean"
        one = found["nested"]["by_pool"]["UniAD"]
        assert one == {"free": pytest.approx(0.015 + 0.01 * kind), "held": pytest.approx(0.002 + 0.001 * kind), "rows": pytest.approx([0.01, 0.02]), "gains": pytest.approx([0.1, 0.2])}
        assert found["one cut"]["by_pool"]["H29"]["rows"] == pytest.approx([0.03, 0.04]) and found["printed"]["by_pool"] == pytest.approx([0.02] * 6) and found["printed"]["share_as_low"] == 0
        assert found["printed"]["mark"] == ["the printed intervals do not show this shift"] and found["printed"]["printed"] == pytest.approx(-0.000583, abs=1e-5)
    monkeypatch.setattr(run, "as_stored", lambda number, tries: number != 4)
    assert run.part_3(tmp_path, NEW)["nested"]["H"] == pytest.approx(0.002)
    with pytest.raises(SystemExit):
        run.part_3(tmp_path, OLD)


def test_the_printed_intervals_can_show_the_shift():
    tries = lambda shift: lean_tries(2000, lambda cell: shift if cell == 2 else 0.05, lambda cell: 0)
    assert run.printed_shifts() == pytest.approx([-0.0035, -0.0210, 0.0060, -0.0025, 0.0035, 0.0140])
    assert run.printed_against_the_shift([tries(-0.001)] * 6, [0])["mark"] == [] and run.printed_against_the_shift([tries(0.0)] * 6, [0])["mark"] != []
    for low, marked in ((100, False), (20, True)):
        some = tries(0.01)
        some["leads"][:low, 2, 1:] -= 1.0
        found = run.printed_against_the_shift([some] + [tries(0.01)] * 5, [0])
        assert found["share_as_low"] == pytest.approx(low / 2000, abs=0.006) and bool(found["mark"]) == marked == (low / 2000 < 0.025), "a printed average that is as low in 2.5% of the sets is not marked"


def test_d78s_counts_must_come_back_in_part_3():
    stored = run.stored_d78()["question_2"]["cells"]["UniAD"]
    tries = lean_tries(2000, lambda cell: stored[run.lean_names(5)[cell]]["middle_minus_lead"], lambda cell: 0)
    assert not run.as_stored(5, tries)
    for cell, name in enumerate(run.lean_names(5)):
        who, shift = stored[name]["as_is"], stored[name]["middle_minus_lead"]
        low = np.where(np.arange(2000) < who["captions"], 0.01, -0.05)
        high = np.where(np.arange(2000) >= 2000 - who["tree"], -0.01, 0.05)
        tries["leads"][:, cell] = np.stack([(low + high) / 2 - shift, low, high], 1)
    assert run.as_stored(5, tries)
    tries["leads"][0, 2, 1] = -0.05
    assert not run.as_stored(5, tries)


# ---------------------------------------------------------------- the checks, parts and files

def test_the_checks_can_fail(monkeypatch):
    whole = run.nested_groups(np.repeat(np.arange(10), P5), P5, True)
    assert run.nested_faults(whole) == 0 and run.nested_faults([*whole, np.array([0])]) == 1 and run.nested_faults([whole[0], whole[0]]) == 1
    assert run.nested_faults([np.array([], int)]) == 1 and run.nested_faults([np.array([0, 1]), np.array([1, 2])]) == 1
    pool, names, numbers = a_pool(0, 2)
    assert run.types_on_two_sides(pool, names, P5, numbers) == 0
    monkeypatch.setattr(run, "bring_close", lambda *_: None)
    assert run.types_on_two_sides(pool, names, P5, numbers) > 0
    monkeypatch.setattr(run, "CHANCES_AT_HALF", tuple(tuple(one + 1e-3 for one in chances) for chances in run.CHANCES_AT_HALF))
    assert not run.line_b()["holds"]


def test_line_a_needs_every_number(monkeypatch):
    monkeypatch.setattr(d78, "TRIES", 3)
    monkeypatch.setattr(d78, "POOL_TRIES", 3)
    monkeypatch.setattr(d78, "POOL_PLANTING", 2)
    monkeypatch.setattr(d78, "planting_pools", lambda pairs: 2)
    found = run.line_a()
    assert not found["holds"] and not found["five seeds"]["links"] and not any(found["320 pairs"]["cells"].values()) and len(found["five seeds"]["cells"]) == 3 and len(found["320 pairs"]["cells"]) == 4
    monkeypatch.setattr(d78, "same_numbers", lambda mine, old: True)
    assert run.line_a()["holds"]


def test_line_a_fails_with_one_wrong_cell_or_wrong_links(monkeypatch):
    for name, small in (("TRIES", 2), ("POOL_TRIES", 2), ("POOL_PLANTING", 2), ("planting_pools", lambda pairs: 2)):
        monkeypatch.setattr(d78, name, small)
    wrong = iter([False] + [True] * 99)
    monkeypatch.setattr(d78, "same_numbers", lambda mine, old: next(wrong) if isinstance(mine, dict) else True)
    assert not run.line_a()["holds"]
    monkeypatch.setattr(d78, "same_numbers", lambda mine, old: isinstance(mine, dict))
    assert not run.line_a()["holds"]


def test_line_b_fails_with_wrong_sizes_or_sums(monkeypatch):
    share = lambda sizes: run.larger_sizes(sizes) / run.larger_sizes(sizes).sum()
    with monkeypatch.context() as patched:
        patched.setattr(run, "leaf_chances", lambda sizes, apart, *_: (run.counted_chances(sizes, apart), share(sizes), False))
        found = run.line_b()
        assert found["as the plan says"] and found["largest gap of a sum"] < 1e-12 and not found["holds"]
    right = run.counted_chances
    monkeypatch.setattr(run, "counted_chances", lambda sizes, apart: right(sizes, apart) * (1 + 1e-6 * (apart == 0.7)))
    found = run.line_b()
    assert found["as the plan says"] and found["largest gap of a size"] < 1e-9 and not found["holds"]


def test_lines_c_to_f_fail_with_one_fault(monkeypatch):
    with monkeypatch.context() as patched:
        patched.setattr(run, "types_on_two_sides", lambda *_: 1)
        assert not run.line_c()["holds"]
    with monkeypatch.context() as patched:
        lead = run.d67.read.lead
        patched.setattr(run.d67.read, "lead", lambda *given: (found := lead(*given)) | {"interval": [end + 1e-6 for end in found["interval"]]})
        assert not run.line_d()["holds"]
    for pools, holds in ((19, False), (20, True)):
        with monkeypatch.context() as patched:
            patched.setattr(run, "planting_faults", lambda number: {"dose 0": 0} if number < pools else {})
            assert run.line_e()["holds"] is holds
    both_ways = run.scores_both_ways

    def held_above_free(pool, rows, only_real=False):
        free, held = both_ways(pool, rows, only_real)
        if not only_real:
            held[:, 100] = free[:, 100] + 1e-6
        return free, held

    monkeypatch.setattr(run, "scores_both_ways", held_above_free)
    assert not run.line_f()["holds"]


def test_the_stored_checks_held_with_room_to_spare():
    checks = json.loads(run.RESULTS.read_text())["checks"]
    gaps = [checks[letter][name] for letter, names in {"b": ("largest gap of a sum", "largest gap at apart 0", "largest gap of a size"), "d": ("largest gap",),
                                                       "f": ("largest gap with every pair once", "largest held minus free", "largest gap from the scorer", "largest gap from the slow way")}.items() for name in names]
    assert max(gaps) < 1e-12 and checks["c"]["faults"] == checks["c"]["types on two sides"] == 0 and checks["e"]["pools"] == 30
    assert all(checks["a"][cell]["links"] and all(checks["a"][cell]["cells"].values()) for cell in ("five seeds", "320 pairs"))


def test_the_slow_score_by_hand():
    pool, names, numbers = a_pool(2, 1)
    _, (nested,) = run.both_forms(pool, run.tree_groups(pool, names, P2, numbers, Strengths(0.2)), P2, True)
    ones = np.ones(len(pool.column))
    free, held = run.slow_scores(pool, nested, ones)
    assert free == held == pytest.approx(d76.point_scores(pool, [[nested]])[0][0])


def test_the_parts_and_their_makers(monkeypatch):
    first, second = run.answer_stages()
    tests = [part for stage in run.test_stages() for part in stage]
    dials = [part for kind in ("grid", "close", "proof") for tree in range(3) for part in run.dial_parts(kind, tree)]
    lean = [part for kind in range(2) for part in run.lean_stage(kind)]
    every = [*first, *second, *tests, *dials, *lean]
    assert len(set(every)) == len(every) and {part.split()[0] for part in every} == set(d77.MAKERS) and d77.program_sha() == run.program_sha() != d78.program_sha()
    assert (len(tests), len(dials), len(lean), len(second)) == (3 * 4 + 12, 45, 96, 72 + 40) and len(first) == 9 * 20 + 3 * 8 + 2 * 4 + 3 * 8 + 2 * 4 - 0
    assert (run.DIAL_POOLS, run.TEST_POOLS, run.INTERVALS, run.DOSE_POOLS, run.KNOWING_POOLS, run.KNOWING_TRIES, run.REDRAWS, run.SETS) == (1000, 400, 25, 200, 50, 20, 2000, 10_000)
    assert run.APARTS == (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8) and run.CLOSES == (0, 0.25, 0.5, 0.75, 1) and len(run.GRID) == 10


def test_each_part_is_made_where_its_name_says(monkeypatch):
    calls = []
    monkeypatch.setattr(run, "lifts_of_trees", lambda tree, number, root, wanted, more=False: calls.append((tree, number, root, len(wanted), wanted[0], wanted[-1], more)))
    monkeypatch.setattr(run, "first_setting", lambda folder, tree: {"strengths": Strengths(0.1 * tree)})
    monkeypatch.setattr(run, "final_setting", lambda folder, tree: {"strengths": Strengths(0.1 * tree, 0.7), "link": 0.33})
    monkeypatch.setattr(run, "kept_pool", lambda tree, number: calls.append((tree, number)))
    monkeypatch.setattr(run, "lean_place", lambda folder, kind, number: ("place", kind, number))
    monkeypatch.setattr(run, "lean_place", lambda folder, kind, number: ((kind, number), "cells"))
    monkeypatch.setattr(run, "lean_try", lambda place, cells, attempt: calls.append((place, attempt)))
    for part, size, first, last in (("grid 2 1", 200, (2, 200, 1, 110, (Strengths(0), 0), (run.AS_D78, 1), False), (2, 399, 1, 110, (Strengths(0), 0), (run.AS_D78, 1), False)),
                                    ("close 2 0", 200, (2, 0, 1, 55, (Strengths(0.2, 0), 0), (Strengths(0.2, 1), 1), False), (2, 199, 1, 55, (Strengths(0.2, 0), 0), (Strengths(0.2, 1), 1), False)),
                                    ("proof 1 4", 200, (1, 800, 4, 2, (Strengths(0.1, 0.7), 0.33), run.old_setting(1), True), (1, 999, 4, 2, (Strengths(0.1, 0.7), 0.33), run.old_setting(1), True)),
                                    ("kept 1 3", 100, (1, 300), (1, 399)), ("lean 1 4 7", 250, ((1, 4), 1750), ((1, 4), 1999))):
        calls.clear()
        kind, *numbers = part.split()
        d77.MAKERS[kind](None, *map(int, numbers))
        assert (len(calls), calls[0], calls[-1]) == (size, first, last)


def test_the_new_parts_of_part_2_use_the_new_places(some_dials, monkeypatch):
    seen = []
    monkeypatch.setattr(d78, "one_try", lambda place, cells, attempt: seen.append((place, cells, attempt)))
    monkeypatch.setattr(d78, "one_planting", lambda place, number: seen.append((place, number)))
    monkeypatch.setattr(run, "price_cells_of", lambda folder, seeds, pairs: ("cells", seeds, pairs))
    monkeypatch.setattr(d78, "pool_cells_of", lambda folder, number: ("cells", number))
    for part, wanted in (("plant 6 320 1", (run.price_place(6, 320), 200)), ("count 1 560 3", (run.price_place(1, 560), ("cells", 1, 560), 750)), ("poolplant 8 0", (run.pool_place(8), 0)),
                         ("poolcount 7 1", (run.pool_place(7), ("cells", 7), 250))):
        seen.clear()
        kind, *numbers = part.split()
        d77.MAKERS[kind](None, *map(int, numbers))
        assert seen[0] == wanted


def test_part_2_runs_only_if_the_lift_is_matched(tmp_path, monkeypatch):
    ran = []
    monkeypatch.setattr(run, "require_check", lambda folder: {})
    monkeypatch.setattr(d77, "run_stages", lambda folder, half, stages: ran.append([part.split()[0] for stage in stages for part in stage]))
    for word, kinds in (("cannot be matched", {"lean"}), ("matched, but fails", {"lean", "plant", "count", "poolplant", "poolcount"})):
        ran.clear()
        monkeypatch.setattr(run, "part_1", lambda folder, word=word: {"word": word})
        run.work(tmp_path, 0)
        assert set(ran[0]) == kinds and ran[0].count("lean") == (48 if word == "cannot be matched" else 96)


def test_close_is_run_only_for_trees_that_need_it(tmp_path, monkeypatch):
    ran = []
    monkeypatch.setattr(run, "require_check", lambda folder: {})
    monkeypatch.setattr(d77, "run_stages", lambda folder, half, stages: ran.append(stages))
    monkeypatch.setattr(run, "first_setting", lambda folder, tree: {"reached": tree != 1})
    run.run_dials(tmp_path, 1)
    assert ran[1][0] == run.dial_parts("close", 1) and len(ran[1][1]) == 15 and len(ran[0][0]) == 15


def test_a_folder_in_the_repository_is_refused_and_unmade_checks_too(tmp_path):
    with pytest.raises(SystemExit, match="outside the repository"):
        run.main("work", str(REPO / "results"))
    with pytest.raises(SystemExit):
        run.require_check(tmp_path)
    with pytest.raises(SystemExit):
        run.main("dials", str(tmp_path))
    with pytest.raises(SystemExit):
        run.main("nothing", str(tmp_path))
    for letter in "abcdef":
        (tmp_path / f"check-{letter}.json").write_text(json.dumps({"program": run.program_sha(), "holds": letter != "e"}))
    with pytest.raises(SystemExit):
        run.require_check(tmp_path)


def test_the_tables_have_the_new_lists_and_the_stored_numbers_in_their_columns(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DIALS", tmp_path / "dials.json")
    folder = dial_folder(tmp_path, lambda tree, apart: 0.7 + apart)
    run.settle(folder)
    trees = run.dials()
    grid = [[part.strip() for part in line.split("|")] for line in run.grid_table(trees, "grid").splitlines()[2:]]
    assert len(grid) == 27 and grid[10][1:5] == ["P3", "0.1", "0.450", f"{0.8 * run.stored_levels(1)['lift'][NESTED]:.4f}"] and grid[10][6] == "yes" and len(run.grid_table(trees, "grid_of_close").splitlines()) == 2
    proof = run.proof_table(trees).splitlines()[2]
    assert "0.300, 0.000, 0.550" in proof and "0.0665, 0.0474 | 0.0665, 0.0474 | yes | None" in proof
    first = run.part_1(test_folder(tmp_path, named=lambda kind, tree: (0.1 + 0.01 * tree, 0.5)[kind]))
    rows = [[part.strip() for part in line.split("|")] for line in run.lines_table(first).splitlines()[2:]]
    assert len(rows) == 18 and rows[0][1:8] == ["the new lists", "1", "captions named, no signal", "0.1390, 0.2520, 0.0990", "0.1000, 0.1100, 0.1200", "0.110 in 0.082 to 0.327", "passes"]
    assert rows[9][1:3] == ["D78's lists", "1"] and rows[9][7] == "fails"
