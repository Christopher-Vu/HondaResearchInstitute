"""D72 (results/h21/d72-one-grouping-rule): the rebuilt lists, one comparison and every fixed word worked out by hand, the checks and their guard, the
search for private names, and the whole program once on made-up pools. No private file is needed."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.sparse import csr_matrix

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d72-one-grouping-rule/run.py"
spec = importlib.util.spec_from_file_location("d72_one_grouping_rule_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
views, d62, d63 = run.views, run.d62, run.d63


def sets(groups):
    return [set(group) for group in groups]


# ---------------------------------------------------------------- lists by hand

LINE = {"a": 0.0, "b": 0.1, "c": 0.2, "i": 0.3, "d": 10.0, "e": 10.1, "j": 10.2, "f": 20.0, "g": 30.0, "h": 30.1}


def test_one_cut_gives_k_separate_groups_largest_first():
    ids, features = list(LINE), np.array(list(LINE.values()))[:, None]
    assert sets(run.cut_once(features, ids, 4)) == [set("abci"), set("dej"), set("gh"), {"f"}]
    assert sets(run.stored_recipe(features, ids))[:5] == [set("abcidej"), set("fgh"), set("abci"), set("dej"), set("gh")]  # cuts 2, 3 and 5
    assert run.list_faults(run.cut_once(features, ids, 4), 4, ids) == []


def test_a3_cuts_deeper_until_k_groups_hold_two_drives():
    ids, features = list(LINE), np.array(list(LINE.values()))[:, None]
    found = run.without_singles(features, ids, 4)  # the cut into four leaves f alone, and the cut into five also halves a, b, c, i
    assert len(found[0]) == 3 and sorted(map(sorted, found)) == [["a", "b"], ["c", "i"], ["d", "e", "j"], ["g", "h"]]
    assert run.without_singles(features, ids, 5) is None  # no cut of this tree has five such groups


def test_two_signals_stand_side_by_side_with_equal_weight():
    joined = run.side_by_side([np.ones((3, 4)), np.full((3, 9), 2.0)])
    assert joined.shape == (3, 13) and joined[0].tolist() == [0.5] * 4 + [2 / 3] * 9
    alone = np.ones((3, 4))
    assert run.side_by_side([alone]) is alone


KINDS = [("hit", ["1", "2", "3", "4"]), ("lane", ["3", "4", "5"]), ("red", ["5", "6", "2"]), ("slow", ["6"]), ("stop", ["7"])]


def test_the_log_keeps_each_drive_in_its_largest_kind():
    assert run.one_kind_each(KINDS) == [["1", "2", "3", "4"], ["5"], ["6"], ["7"]]  # lane before red by name, slow is empty and goes
    assert run.one_kind_each(KINDS, rarest=True) == [["3", "4", "5"], ["1"], ["2"], ["6"], ["7"]]  # sizes sorted again, ties by name: hit, red, slow, stop


def test_equal_sizes_in_the_opposite_order():
    assert run.other_ties([["1", "2"], ["3"], ["4"], ["5"]]) == [["1", "2"], ["5"], ["4"], ["3"]]


@pytest.mark.parametrize("path", sorted((REPO / "results/h28").glob("**/axes-s*.json")), ids=lambda path: f"{path.parent.name}-{path.stem}")
def test_the_opposite_order_is_r37s(path):
    assert [run.other_ties(groups) for groups in views.read_axes(path)] == run.flip_ties(path)


def test_nested_captions_close_each_group_and_then_join_groups():
    ids, weights = list("abcdefx"), np.array([[0, 0], [0, 2], [0, 1], [0, 2], [0, 3], [9, 9], [5, 5]], float)
    nested = run.nested_captions([["a", "b"], ["c", "d", "e"], ["f"]], weights, ids)
    assert sets(nested)[:4] == [set("abcde"), {"f"}, set("cde"), set("ab")]  # x is in no caption group and stays out
    assert all("x" not in group for group in nested)


def test_faults_of_a_list():
    ids = list("abcd")
    assert run.list_faults([["a", "b"], ["c", "d"]], 2, ids) == []
    assert run.list_faults([["a", "b"], ["b", "c", "d"]], 3, ids) == ["not separate", "sizes rise", "other number of groups"]
    assert run.list_faults([["a", "b"], ["c"]], 2, ids) == ["drives missing"]
    assert run.list_faults([["a", "b"], ["c"]], 2, ids, singles=False) == ["a group of one drive"]
    assert run.fits_tree([["a"], ["b", "c"]], [["a", "b", "c"], ["d"]]) and not run.fits_tree([["a", "b"]], [["b", "c"]])


def test_feature_files_are_joined_in_salted_order_with_empty_values_on_the_right():
    parts = [{"route_id": np.array(["1", "2"]), "ego_speed": np.array([[1.0, 1], [2, 2]])}, {"route_id": np.array(["3"]), "ego_speed": np.array([[3.0, 3, 3]])}]
    whole = run.joined(parts)
    assert whole["route_id"].tolist() == sorted(["1", "2", "3"], key=run.cache_pool.order_key)
    rows = {drive: row for drive, row in zip(whole["route_id"], whole["ego_speed"])}
    assert rows["3"].tolist() == [3, 3, 3] and rows["1"][:2].tolist() == [1, 1] and np.isnan(rows["1"][2])


# ---------------------------------------------------------------- one comparison by hand

A, B, O = ["a1", "a2", "a3", "a4"], ["b1", "b2"], ["o1", "o2", "o3", "o4"]
STORED = [A + O, B, ["a1", "a2", *O], ["a3", "a4"]]
CAPTIONS = [A, O, B]
REBUILT = [["a1", *O], ["a2", "a3", "a4"], B]


def toy_bench(captions=(CAPTIONS,) * 6, stored=STORED, draws=200) -> run.Bench:
    drives = [(d, kind) for kind, names in (("F2D_A", A), ("F2D_B", B), ("F2D_O", O)) for d in names]
    routes = [{"id": d, "pair": f"p-{d}-s2{i % 2}", "practice_gaps": [kind], "neighbourhood_of": [], "role": "pilot_slice", "failed": True, "seed": i % 2, "scenario": kind}
              for i, (d, kind) in enumerate(drives)]
    model = views.Model("toy", routes + [{**routes[0], "id": "ok", "failed": False}])
    runs = {which: list(captions) for which in run.SETS}
    return run.Bench("toy", model, ["F2D_A", "F2D_B"], dict.fromkeys(run.ROWS, [stored]), runs, runs, draws)


def toy_lists(rebuilt=REBUILT) -> dict:
    return {"rebuilt": {row: {rule: {len(rebuilt): rebuilt} for rule in run.RULES} for row in run.ROWS}}


def test_one_comparison_by_hand():
    """Captions: A at place 1 scores 1, B at place 3 scores 0.8. Stored: A is half of the first group, B at place 2 scores 0.9. Rebuilt: A has 1/8 at place 1
    and 3/4 from place 2 on, B 0.8."""
    found = run.cell(toy_bench(), toy_lists(), run.RIVAL, run.MAIN, "first", run.LOCKED)
    assert [found[name] for name in ("captions", "stored", "rebuilt")] == pytest.approx([0.9, 0.7, (0.125 + 9 * 0.75 + 8) / 20], abs=1e-12)
    points = {"L0": 0.2, "L1": 0.15625, "C": 0.04375, "G": -0.1125}
    assert {name: found[name]["point"] for name in points} == pytest.approx(points, abs=1e-12)
    assert found["groups"] == [3] * 6 and found["drives_left_out"] == [0] * 6
    free = run.cell(toy_bench(), toy_lists(), run.RIVAL, run.MAIN, "first", run.FREE)
    assert [free[name] for name in ("captions", "stored", "rebuilt")] == pytest.approx([1.0, 0.75, 0.875], abs=1e-12)


def test_the_row_is_the_median_over_six_lists_and_matches_the_locked_scorer():
    bench = toy_bench()
    runs = [CAPTIONS, REBUILT, STORED, CAPTIONS, REBUILT, REBUILT]
    weights = views.build_pool({"toy": bench.whole}, 200, 0).weights["toy"]
    theirs = views.model_row_scores(bench.whole, weights, runs, bench.units)
    mine = bench.row(runs)
    assert all(np.array_equal(mine[m], theirs[m]["score"]) for m in run.METRICS)
    parts = run.lead_parts(bench.row([CAPTIONS]), bench.row([STORED]), bench.row([REBUILT]), run.LOCKED)
    assert np.allclose(parts["L0"] - parts["L1"], parts["C"], atol=1e-12) and np.allclose(parts["C"] - parts["L1"], parts["G"], atol=1e-12)


def test_only_behaviour_has_words_on_the_order_free_score():
    bench, lists = toy_bench(), toy_lists()
    assert "word" in run.cell(bench, lists, run.RIVAL, run.MAIN, "first", run.FREE)
    assert "word" not in run.cell(bench, lists, "query-mean", run.MAIN, "first", run.FREE)
    assert "word" in run.cell(bench, lists, "query-mean", run.MAIN, "first", run.LOCKED)


def test_a_missing_a3_list_is_said():
    lists = toy_lists()
    lists["rebuilt"][run.RIVAL][run.NO_SINGLES] = {3: None}
    assert run.cell(toy_bench(), lists, run.RIVAL, run.NO_SINGLES, "first", run.LOCKED)["list"] == "none"


def test_share_of_draws_in_which_a_group_of_one_is_a_whole_type():
    bench = toy_bench()
    drawn = {d: bench.draws(0)[1:, i] > 0 for i, d in enumerate(bench.model.ids)}
    by_hand = np.mean(drawn["b1"] & ~drawn["b2"])
    assert 0 < by_hand < 1 and bench.matched_group_of_one([[A, ["b1"], O]]) == pytest.approx(by_hand)
    assert bench.matched_group_of_one([[A, B]]) == 0.0


# ---------------------------------------------------------------- the words

def cells(lead, left, change, more=(-1, 1)):
    """Each argument is (point, lower end) or, for G, (lower end, upper end)."""
    made = {name: {"point": point, "interval": [low, point + 1]} for name, (point, low) in (("L0", lead), ("L1", left), ("C", change))}
    return made | {"G": {"point": 0.0, "interval": list(more)}}


@pytest.mark.parametrize("lead, left, change, wanted", [
    ((0.05, -0.001), (0.05, 0.01), (0.0, -0.1), run.NO_LEAD),
    ((0.05, 0.0), (0.01, -0.01), (0.04, 0.01), run.NO_LEAD),  # an end of exactly 0 does not lie above 0
    ((0.05, 0.01), (0.02, -0.01), (0.03, 0.01), run.GOES),
    ((0.05, 0.01), (0.02, 0.01), (0.03, 0.01), run.GOES_LEFT),
    ((0.05, 0.01), (0.025, -0.01), (0.025, 0.001), run.GOES),  # exactly half counts as most
    ((0.05, 0.01), (0.04, 0.01), (0.01, -0.01), run.STAYS),
    ((0.05, 0.01), (0.04, -0.01), (0.01, -0.01), run.CANNOT),
    ((0.05, 0.01), (0.02, 0.01), (0.03, -0.01), run.CANNOT)])
def test_words(lead, left, change, wanted):
    assert run.word(cells(lead, left, change)) == wanted


def test_clauses():
    goes, stays = cells((0.05, 0.01), (0.02, -0.01), (0.03, 0.01)), cells((0.05, 0.01), (0.04, 0.01), (0.01, 0.001))
    assert run.clauses(run.GOES, goes, 0) == [run.CLAUSES["goes"]]
    assert run.clauses(run.STAYS, stays, 0.025) == [run.CLAUSES["stays"], run.CLAUSES["part"], run.CLAUSES["lucky"]]
    assert run.clauses(run.STAYS, stays | {"G": {"point": -1, "interval": [-2, -0.5]}}, 0.02) == [run.CLAUSES["part"]]
    assert run.clauses(run.NO_LEAD, goes, 1) == [] and run.clauses(run.CANNOT, goes, 0.5) == [run.CLAUSES["lucky"]]


def test_the_headline_needs_the_same_word_twice():
    made = [{"pool": "P2", "row": run.RIVAL, "metric": run.LOCKED, "rule": rule, "word": w} for rule, words in (
        (run.MAIN, (run.STAYS, run.STAYS)), (run.NO_SINGLES, (run.STAYS, run.GOES)), (run.OTHER_TIES, (run.NO_LEAD, run.NO_LEAD))) for w in words]
    found = run.headline(made)
    assert [found[rule]["word"] for rule in (run.MAIN, run.NO_SINGLES, run.OTHER_TIES)] == [run.STAYS, run.CANNOT, run.NO_LEAD]
    assert run.headline([]) == {}


def test_near_the_line():
    assert run.near_the_line(cells((0.05, 0.0022), (0.04, -0.02), (0.01, -0.03))) and not run.near_the_line(cells((0.05, 0.02), (0.04, -0.02), (0.01, -0.03)))


# ---------------------------------------------------------------- chance

def test_the_shuffle_is_d54s_for_captions_and_keeps_overlaps():
    bench = toy_bench(captions=(CAPTIONS, REBUILT, [A + B, O], CAPTIONS, REBUILT, [A, B, O]))
    runs = [CAPTIONS, REBUILT, [A + B, O], [O, A, B]]
    rng, found = np.random.default_rng(run.SHUFFLE_SEED), []
    for _ in range(50):
        found.append(run.d55.d54.scored_point(bench.model, run.d55.d54.relabel(runs, bench.model, rng), bench.units)[run.LOCKED]["row"])
    assert run.shuffled_medians(bench, runs, 50)[run.LOCKED] == pytest.approx(np.median(found), abs=1e-12)
    moved = run.d55.relabel(STORED, bench.model, np.random.default_rng(1))
    assert [len(g) for g in moved] == [len(g) for g in STORED] and set(moved[2]) < set(moved[0]) and not set(moved[1]) & set(moved[0])


def test_equal_lists_share_a_shuffle():
    distinct, place = run.distinct_runs([CAPTIONS, REBUILT, [list(reversed(g)) for g in CAPTIONS], REBUILT])
    assert len(distinct) == 2 and place == [0, 1, 0, 1]


def test_a_list_with_every_drive_in_one_group_cannot_gain_by_a_deal():
    """A holds 4 of 10 drives and B 2 of 10, whichever pairs they are."""
    bench = toy_bench()
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(run, "TRIES", 100)
        dealer = run.Dealer(bench)
    dealt = dealer.row([[A + B + O]])
    assert np.allclose(dealt[run.LOCKED], 0.3, atol=1e-12)
    assert dealer.row([CAPTIONS], real=True)[run.LOCKED] == pytest.approx([0.9]) and dealer.row([CAPTIONS])[run.LOCKED].std() > 0


# ---------------------------------------------------------------- private names, and the guard

def test_private_names_are_found():
    found = {"types": {"F2D_Alpha", "Alpha"}, "ids": {"2701234"}, "names": {"Hit animal", "Other", "lane_break"}}
    assert run.leaks('{"score": 0.2701234, "other": 1}', found) == ["names"]
    assert run.leaks("another score of 0.12701234 and other drives", found) == []
    assert run.leaks("drive 2701234 of alpha", found) == ["types", "ids"]
    assert run.leaks("groups that hit animal and LANE_BREAK", found) == ["names"]


def test_no_new_number_without_the_checks(tmp_path):
    with pytest.raises(run.Stop, match="no check"):
        run.score(tmp_path)
    run.saved(tmp_path, "checks", {"program_sha256": "of an older version", "failed": [], "pools": {}})
    with pytest.raises(run.Stop, match="no check"):
        run.streams(tmp_path)
    run.saved(tmp_path, "checks", {"program_sha256": run.program_sha(), "failed": ["P5 check 1"], "pools": {}})
    with pytest.raises(run.Stop, match="a check failed"):
        run.sides(tmp_path)


# ---------------------------------------------------------------- the whole program on made-up pools

TYPES, WIDTH, LAYERS = ("F2D_Alpha", "F2D_Beta", "F2D_Gamma"), 80, 24


def made_drives(seeds, rng) -> list[dict]:
    """24 pairs in three types, both drives of a pair under each seed. Drives with the object fail more often."""
    out = []
    for seed in seeds:
        for p in range(24):
            for unseen in (True, False):
                kind = TYPES[p % 3]
                out.append({"id": f"{seed}{p:02d}{int(unseen)}777", "pair": f"base{p}-s{seed}", "base_id": f"base{p}", "seed": seed, "town": "T", "scenario": kind,
                            "role": "pilot_slice" if unseen else "pilot_twin", "practice_gaps": [kind] if unseen else [], "neighbourhood_of": [] if unseen else [kind],
                            "success": bool(rng.random() > (0.8 if unseen else 0.3))})
    return out


def write_features(folder: Path, drives: list[dict], rng) -> None:
    folder.mkdir(parents=True)
    drives = sorted(drives, key=lambda d: run.cache_pool.order_key(d["id"]))
    kind = np.array([int(d["base_id"][4:]) % 3 for d in drives])
    centre = rng.normal(size=(3, WIDTH))
    blocks = {site: (centre[kind][:, None, None] + rng.normal(size=(len(drives), 3, LAYERS, WIDTH)) * 1.5).astype(np.float16) for site in ("all_tokens", "driving_queries")}
    frames = 20 + int(rng.integers(5))
    step = np.tile(np.arange(frames, dtype=np.float32) * 5, (len(drives), 1))
    meta = [json.dumps({"success": d["success"], "failure_step": None if d["success"] else 60,
                        "infractions": {} if d["success"] else {"kind_one": int(rng.integers(2)), "kind_two": int(k == 1), "kind_three": 0}}) for d, k in zip(drives, kind)]
    common = {"route_id": np.array([d["id"] for d in drives]), "meta": np.array(meta), "step": step,
              "ego_speed": (rng.random((len(drives), frames)) + kind[:, None]).astype(np.float32)}
    np.savez(folder / "cache.npz", **common, **blocks)
    np.savez(folder / "cache-w50.npz", **common, **blocks | {"driving_queries": blocks["driving_queries"] * np.float16(1.5)})


def grouped(ids, labels, k):
    return sorted(([ids[i] for i in np.flatnonzero(labels == g)] for g in range(k)), key=lambda g: -len(g))


def write_lists(axes: Path, captions: dict, pool: str, drives: list[dict], rng) -> None:
    """Stored lists by the study's recipe on the made-up features, and caption lists that mostly follow the types."""
    axes.mkdir(parents=True)
    files = {"cache": run.load_file(pool, "cache", ("ego_speed", "step", "driving_queries")), "cache-w50": run.load_file(pool, "cache-w50", ("driving_queries", "all_tokens"))}
    ids, features = run.source_features(files)
    lists = {name: run.stored_recipe(x, ids) for name, x in features.items()}
    lists |= {row: [g for pair in zip(*(lists[s] for s in run.TREES[row])) for g in pair][:10] for row in ("m23", "m40")}
    kinds = {f"kind {i}": [d for d in ids if rng.random() < 0.4] for i in range(3)}
    for name, groups in lists.items():
        (axes / f"{name}.json").write_text(json.dumps({"axes": [{"name": f"{name} {i}", "rollouts": g} for i, g in enumerate(groups)]}))
    named = sorted(({**kinds, "none": [d for d in ids if not any(d in g for g in kinds.values())]}).items(), key=lambda kv: (-len(kv[1]), kv[0]))
    (axes / "b3_infraction.json").write_text(json.dumps({"axes": [{"name": f"infraction: {k}", "rollouts": g} for k, g in named if g]}))
    kind = {d["id"]: int(d["base_id"][4:]) % 3 for d in drives}
    for folder in captions.values():
        runs = []
        for r in range(6):
            k = 10 if r else 9
            labels = np.array([kind[d] if rng.random() < 0.7 else rng.integers(k) for d in ids])
            labels[rng.permutation(len(ids))[:2 * k]] = np.repeat(np.arange(k), 2)
            runs.append({"run": r, "names": [f"Made name {g}" for g in range(k)], "axes": grouped(ids, labels, k)})
        folder.mkdir(exist_ok=True)
        (folder / f"axes-{pool}.json").write_text(json.dumps({"H25_caption_cluster": runs}))


def write_reads(bench: run.Bench, captions: dict) -> None:
    """The read files of H28 for made-up pools, by the locked scorer."""
    weights = views.build_pool({"x": bench.whole}, 2000, 0).weights["x"]

    def scored(runs):
        found = views.model_row_scores(bench.whole, weights, runs, bench.units)
        return {m: found[m]["score"] for m in run.METRICS}
    rows = {row: scored(bench.stored[row]) for row in run.ROWS}
    for which, row in run.SETS.items():
        mine = {**rows, "caption": scored(bench.captions[which])}
        read = {"routes": len(bench.whole.ids), "failing": len(bench.model.ids), "primary_units": bench.units,
                "rows": {name: {m: float(s[m][0]) for m in run.METRICS} for name, s in mine.items()},
                "caption_minus": {r: views.contrast(mine["caption"][run.LOCKED], mine[r][run.LOCKED]) for r in (run.RIVAL, run.LOG, "m23", "query-mean")}}
        free = {m: {"rows": {name: {"score": float(s[m][0])} | {f"minus_{r}": views.contrast(s[m], mine[r][m]) for r in (run.RIVAL, "m23")} for name, s in mine.items()}}
                for m in run.METRICS}
        (captions[row] / f"read-{bench.name}.json").write_text(json.dumps(read))
        (captions[row] / f"order-free-{bench.name}.json").write_text(json.dumps(free))


def stored_chance(bench: run.Bench) -> dict:
    dealer = run.Dealer(bench)
    level = {row: dealer.row(bench.stored[row]) for row in (run.RIVAL, "m23", "m40", run.LOG)} | {row: dealer.row(bench.captions[w]) for w, row in run.SETS.items()}
    return {"cells": [{"metric": m, "row": row, "rival": run.RIVAL, "lead": {"matched": {"dealt_mean": float((s[m] - level[run.RIVAL][m]).mean())}}}
                      for row, s in level.items() for m in run.METRICS if row != run.RIVAL]}


class MadeSource:
    """Stands in for D64's source: drives in another order, and groups by a made-up program."""

    def __init__(self, ids):
        self.routes = sorted(ids)

    def as_routes(self, runs):
        return [grouped(self.routes, labels, 10) for labels in runs]


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """All parts of the program, one after the other, on three made-up pools. P2's stored m40 list is spoiled on purpose."""
    home, temp, rng = tmp_path_factory.mktemp("made"), tmp_path_factory.mktemp("temp"), np.random.default_rng(5)
    by_folder = {"one": made_drives((1, 2, 3), rng), "two": made_drives((4, 5), rng)}
    pools = {"P5": ("made5", ("one", "two")), "P3": ("made3", ("one",)), "P2": ("made2", ("two",))}
    captions = {"caption": home / "captions", "caption_round2": home / "captions2"}
    with pytest.MonkeyPatch.context() as patch:
        for name, value in {"POOLS": pools, "F2D": home, "HERE": home, "TRIES": 60, "NEAR": 1.0, "OTHER_STREAMS": range(1, 3), "input_files": dict}.items():
            patch.setattr(run, name, value)
        patch.setattr(d62, "CAPTIONS", captions)
        patch.setattr(d62, "POOLS", d62.POOLS | {key: {"name": key, "res": home / key, "axes": home / f"axes-{key}", "caption": key} for key, _ in pools.values()})
        patch.setattr(d63, "HERE", home / "d63")
        patch.setattr(run.d64, "HERE", home / "d64")
        words = np.random.default_rng(8)
        for folder, drives in by_folder.items():
            write_features(home / folder, drives, rng)
        for pool, (key, folders) in pools.items():
            drives = [d for folder in folders for d in by_folder[folder]]
            (home / key).mkdir()
            (home / key / "manifest.json").write_text(json.dumps([{k: v for k, v in d.items() if k != "success"} for d in drives]))
            (home / key / "routes.jsonl").write_text("\n".join(json.dumps({"id": d["id"], "success": d["success"]}) for d in drives))
            write_lists(home / f"axes-{key}", captions, pool, drives, rng)
        for folder in captions.values():
            for pool, (key, _) in pools.items():
                (folder / f"axes-{pool}.json").rename(folder / f"axes-{key}.json")

        def texts_of(pool, which):
            source = MadeSource(run.open_bench(pool).model.ids)
            return source, csr_matrix(words.random((len(source.routes), 30)))
        patch.setattr(run, "texts_of", texts_of)
        patch.setattr(run.d64, "ranked_groups", lambda weights, seeds: [np.random.default_rng(s).permutation(np.arange(weights.shape[0]) % 10) for s in seeds])
        run.open_bench.cache_clear()
        chance = {}
        for pool, (key, _) in pools.items():
            bench = run.open_bench(pool)
            bench.name = key
            write_reads(bench, captions)
            bench.name = pool
            chance[key] = stored_chance(bench)
        patch.setattr(run, "D54_MEDIANS", {name: run.shuffled_medians(run.open_bench("P5"), runs)[run.LOCKED] for name, runs in (
            ("caption", run.open_bench("P5").captions["first"]), (run.RIVAL, run.open_bench("P5").stored[run.RIVAL]), (run.LOG, run.open_bench("P5").stored[run.LOG]))})
        (home / "d63").mkdir()
        (home / "d63/results.json").write_text(json.dumps({"pools": chance}))
        source_file = home / "axes-made2/route-L20.json"
        spoiled = json.loads(source_file.read_text())
        spoiled["axes"][3]["rollouts"] = spoiled["axes"][3]["rollouts"][:-1]
        source_file.write_text(json.dumps(spoiled))
        run.make_lists(temp)
        write_d64(home / "d64", temp, pools)
        run.check(temp)
        run.score(temp)
        for pool in pools:
            bench = run.open_bench(pool)
            left_out = run.passed_checks(temp)["pools"][pool]["rows_left_out"]
            names = run.chance_runs(bench, run.read_lists(temp, pool), left_out)
            run.saved(temp, f"chance-{pool}", dict(run.chance_of((str(temp), pool, name)) for name in names))
        run.sides(temp)
        run.streams(temp)
        run.write(temp)
        yield {"result": json.loads((home / "results.json").read_text()), "forbidden": run.forbidden(run.open_bench("P5")), "temp": temp}
        run.open_bench.cache_clear()


def write_d64(folder: Path, temp: Path, pools: dict) -> None:
    """D64's stored scores for the first descriptions, and wrong ones for the second, so that 5b is left out there."""
    folder.mkdir()
    out = {}
    for pool, (key, _) in pools.items():
        bench, lists, out[key] = run.open_bench(pool), run.read_lists(temp, pool), {}
        for which in run.SETS:
            groups, rival = bench.row(lists["program"][which]), bench.row(bench.stored[run.RIVAL])
            row = {"score": float(groups[run.LOCKED][0]) + (which == "second"), "top10": {"score": float(groups[run.FREE][0])},
                   "lead": views.contrast(groups[run.LOCKED], rival[run.LOCKED]), "top10_lead": views.contrast(groups[run.FREE], rival[run.FREE])}
            out[key][which] = {"first_seeds": {"rows": {run.d64.FULL: row}}}
    (folder / "results.json").write_text(json.dumps({"pools": out}))


def test_the_checks_pass_and_a_spoiled_source_drops_its_row_only_there(made):
    pools = made["result"]["checks"]["pools"]
    assert made["result"]["checks"]["failed"] == []
    assert {pool: found["rows_left_out"] for pool, found in pools.items()} == {"P5": [], "P3": [], "P2": ["m40"]}
    assert pools["P2"]["2 places that come back"]["route-L20"] == 9 and all(not faults for found in pools.values() for faults in found["3 faults"].values())
    assert not any(found for pool in pools.values() for found in pool["side_faults"].values())


def test_every_cell_is_there_and_adds_up(made):
    found = made["result"]["cells"]
    per_pool = 2 * (sum(len(rows) for rows in run.RULES.values()) + len(run.ROWS))
    assert {pool: sum(c["pool"] == pool for c in found) for pool in run.POOLS} == {"P5": per_pool, "P3": per_pool, "P2": per_pool - 2 * 5}  # m40 has five
    for c in (c for c in found if "L0" in c):
        assert c["L0"]["point"] - c["L1"]["point"] == pytest.approx(c["C"]["point"], abs=1e-12)
        if c["rule"] == run.MAIN:
            assert c["groups"] == ([9] + [10] * 5 if c["row"] != run.LOG else c["groups"]) and c["drives_left_out"] == [0] * 6
            for at in c["chance"].values():
                assert at["moved_by_chance"] + at["rest_of_C"] == pytest.approx(c["C"]["point"], abs=1e-12)
    assert set(made["result"]["headline"]) == {run.MAIN, run.NO_SINGLES, run.OTHER_TIES}


def test_other_streams_and_side_reads(made):
    streams, reads = made["result"]["other_streams"], made["result"]["side_reads"]
    assert set(streams) == {f"P2 {run.LOCKED}", f"P5 {run.FREE}"} and all(found["streams"] == 2 for found in streams.values())
    assert all((found == "left out") == at.endswith("second") for at, found in reads["word_groups"].items())
    assert set(reads["nested_captions"]) == {f"{pool} {which}" for pool in run.POOLS for which in run.SETS}


def test_the_output_names_nothing_private(made):
    text = json.dumps(made["result"])
    assert run.leaks(text, made["forbidden"]) == [] and run.leaks(run.tables(made["result"]), made["forbidden"]) == []
    assert run.leaks(text + " Made name 3 ", made["forbidden"]) == ["names"]


# ---------------------------------------------------------------- the committed files

@pytest.mark.parametrize("name", ["results.json", "report.md"])
def test_the_committed_files_name_nothing_private(name):
    path = RUN.parent / name
    pools = [pool for pool, (key, _) in run.POOLS.items() if (d62.POOLS[key]["res"] / "manifest.json").exists() and d62.POOLS[key]["axes"].exists()]
    if not path.exists() or not pools:
        pytest.skip("not written yet, or no private data to compare with")
    for pool in pools:
        assert run.leaks(path.read_text(), run.forbidden(run.open_bench(pool))) == []


def test_the_committed_results_follow_the_fixed_rules():
    path = RUN.parent / "results.json"
    if not path.exists():
        pytest.skip("not written yet")
    result = json.loads(path.read_text())
    for c in result["cells"]:
        if "word" in c:
            ones = [value or 0 for value in c["matched_group_of_one"].values()]
            assert (c["word"], c["clauses"]) == (run.word(c), run.clauses(run.word(c), c, max(ones)))
    assert result["headline"] == run.headline(result["cells"]) and result["checks"]["failed"] == []
