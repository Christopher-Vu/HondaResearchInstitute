"""D73 (results/h21/d73-list-rule-test-pools): D72's stored numbers again on H28's pools, lists and words worked out by hand, made-up pools whose files
the study's own scripts write, and what the output may say. No test pool is read, and no number of H28's is printed."""
import importlib.util
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d73_list_rule_test_pools_run", REPO / "results/h21/d73-list-rule-test-pools/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d66, d72, d62, views = run.d66, run.d72, run.d62, run.views
ROW, RIVAL, LOCKED = run.ROW, run.RIVAL, run.LOCKED
RECIPES, SCORER = REPO / "docs/research/experiments/f2d-dev-simlingo", REPO / "docs/research/experiments/f2d-unpooled/view_score.py"
TO_AXES = REPO / "docs/research/experiments/h25-caption-cluster/to_axes.py"


def sets(groups):
    return [set(group) for group in groups]


# ---------------------------------------------------------------- H28's pools: stored numbers only, and none is printed

LETTERS = {"P5": "f", "P3": "g", "P2": "h"}
LOCKED_2 = "locked"  # the name that D72's second program gives the locked score


def h28_files(folder: Path, pool: str, which: str) -> dict:
    source, texts = d62.POOLS[d72.POOLS[pool][0]], run.d64.STORED / ("" if which == "first" else "round2")
    np.savez(folder / "features.npz", **d72.load_file(pool, "cache", ("ego_speed", "step")))
    return {"manifest": source["res"] / "manifest.json", "routes": source["res"] / "routes.jsonl", "features": [folder / "features.npz"],
            ROW: d62.CAPTIONS[d72.SETS[which]] / f"axes-{source['caption']}.json", RIVAL: source["axes"] / "b3_behaviour.json",
            "texts": texts / f"groups-{LETTERS[pool]}.json", "pool": LETTERS[pool], "mapping": run.d64.STORED / "mapping.json"}


def ends(cell: dict) -> list[float]:
    return [cell["point"], *(cell["interval"] if "interval" in cell else (cell["low"], cell["high"]))]


def far(mine: dict, theirs: dict, names: str) -> float:
    return max(np.abs(np.subtract(ends(mine[name]), ends(theirs[name]))).max() for name in names.split())


def turned(cell: dict) -> dict:
    return {"point": -cell["point"], "interval": [-end for end in cell["interval"][::-1]]}


def main_gaps(board, way: dict, old: dict, nested: dict) -> dict[str, float]:
    """Both ways on both scores: how far D73's numbers lie from D72's."""
    gaps = {}
    for metric in d72.METRICS:
        theirs = {"L0": old["main", metric]["L0"], "L1": nested[metric][f"minus_stored_{RIVAL}"], "C": turned(nested[metric]["minus_captions"])}
        gaps[f"way 1, {metric}"] = far(board.cells(way[1], metric), old["main", metric], "L0 L1 C G")
        gaps[f"way 2, {metric}"] = far(board.cells(way[2], metric), theirs, "L0 L1 C")
    return gaps


def side_gaps(board, made, cases: dict, old: dict, second: dict) -> dict[str, float]:
    sides = {name: board.cells(case, metric) for name, case, metric, _ in run.side_cases(made, run.ONE, cases) if metric == LOCKED}
    joins, stored = run.random_joins(made) - board.bench.row(cases[1, run.ONE].before[1])[LOCKED][0], second["captions joined at random, minus stored behaviour"][LOCKED_2]
    return {"A3": far(sides["way 1 without groups of one drive"], old["A3", LOCKED], "L1 C"),
            "A4": far(sides["way 1 with equally large groups in the opposite order"], old["A4", LOCKED], "L0 L1 C"),
            "six groups": far(sides["way 1 with the six groups that the stored list holds"], second["captions separate as they are"]["one cut into 6 groups"][LOCKED_2], "L1 C"),
            "random joins": max(abs(np.median(joins) - stored["middle"]), abs(joins.max() - stored["highest"]))}


def level_gap(board, made, way: dict, kept: dict, nested: float) -> float:
    levels = [(made.captions, kept["captions"]), (way[1].before[1], kept["stored"]), (way[1].after[1], kept["rebuilt"]), (way[2].after[0], nested)]
    return max(abs(board.score(runs)[1] - level) for runs, level in levels)


@pytest.mark.skipif(not (run.d64.STORED / "mapping.json").exists() or not (d62.POOLS["s27_31"]["res"] / "routes.jsonl").exists(), reason="dev data not present")
@pytest.mark.parametrize("which", d72.SETS)
@pytest.mark.parametrize("pool", d72.POOLS)
def test_d72_stored_numbers_come_out_again(pool, which, tmp_path):
    first, other = (json.loads((REPO / f"results/h21/d72-one-grouping-rule/{name}.json").read_text()) for name in ("results", "second"))
    old, side = {(c["rule"], c["metric"]): c for c in first["cells"] if (c["pool"], c["descriptions"], c["row"]) == (pool, which, RIVAL)}, first["side_reads"]
    made, failed = run.read_made(pool, h28_files(tmp_path, pool, which))
    with run.places_kept():
        board = run.Board(made.bench)
        found = run.read_ways(board, made)
        way = {number: found["cases"][number, run.ONE] for number in run.WAYS}
        gaps = main_gaps(board, way, old, side["nested_captions"][f"{pool} {which}"]) | side_gaps(board, made, found["cases"], old, other["open"][f"{pool} | {which}"])
        gaps["chance levels"] = level_gap(board, made, way, old["main", LOCKED]["chance"]["pairs_kept"],
                                          side["chance_of_nested_captions"][f"{pool} {which}"]["pairs_kept"][LOCKED])
        (cut,), read = run.cut_lists(made, run.B, [run.SIX]), found["reads"][1, run.ONE]
    same = {"word": read["streams"] is not None or read["size"] == old["main", LOCKED]["word"], "one version": run.versions_of(made) == (run.ONE,),
            "all checks pass": failed + found["failed"] == [], "six groups of the stored list": sorted(map(sorted, run.six_groups(made.stored))) == sorted(map(sorted, cut))}
    assert [name for name, gap in gaps.items() if not gap <= 1e-9] + [name for name, equal in same.items() if not equal] == []  # names, and no number of H28's


# ---------------------------------------------------------------- sixteen drives by hand: eight types with two pairs each

LETTERS_8 = "abcdefgh"
TYPES = [f"F2D_{letter}" for letter in LETTERS_8]
DRIVES = [f"{letter}{pair}" for letter in LETTERS_8 for pair in (0, 1)]
PERFECT = [[f"{letter}0", f"{letter}1"] for letter in LETTERS_8]
SAME = np.array([place + 0.01 * pair for place in (0, 1, 10, 11.1, 100, 101.2, 112, 113.3) for pair in (0, 1)])[:, None]  # two halves, four quarters, eight types
SINGLES = 100 * np.array([[pair == 0 and i == j for j in range(7)] for i in range(8) for pair in (0, 1)], float)  # a0 to g0 far from all, the rest in one place
SAME_NESTED = 0.4625  # 37 / 80, worked out in the first test


def by_hand(points: np.ndarray, seen: np.ndarray, more: tuple = (), at: tuple = (), captions: list = PERFECT) -> "run.Made":
    """Captions with one group a type in all six runs, joined by `seen`. Behaviour's tree stands on `points`. The drives `more` fail and are not scored."""
    routes = [{"id": drive, "pair": f"pair-{drive}", "practice_gaps": [f"F2D_{drive[0]}"], "neighbourhood_of": [], "role": "pilot_slice", "failed": True,
               "seed": 1, "scenario": drive[0]} for drive in DRIVES]
    model = views.Model("by hand", [*routes, {**routes[0], "id": "ok", "failed": False}])
    tree = np.vstack([points, np.reshape(at, (len(more), points.shape[1]))]), [*DRIVES, *more]
    stored = d72.stored_recipe(*tree)
    bench = d72.Bench("by hand", model, TYPES, {RIVAL: d66.places([stored], set(DRIVES))}, {ROW: [captions] * 6}, {ROW: [captions] * 6}, 200)
    return run.Made(bench, DRIVES, stored, tree, [seen] * 6)


def read_by_hand(made) -> dict:
    with run.places_kept():
        return run.read_ways(run.Board(made.bench), made)


@pytest.fixture(autouse=True)
def few_deals(request, monkeypatch):
    if "stored_numbers" not in request.node.name:
        monkeypatch.setattr(d72, "TRIES", 200)
        monkeypatch.setattr(run, "JOINS", 20)
        monkeypatch.setattr(d66, "TRIES", 20)
        monkeypatch.setattr(run, "d75_part", lambda *_: None)  # D75 has its own test, with the whole command


def test_a_lead_that_is_only_the_list_rule():
    """One signal in both rows. In the separate list type t stands at place t and scores (11 - t) / 10, so the mean over eight types is 52 / 80 = 0.65.
    The nested list holds two halves (each type overlaps its own by 2 of 8), four quarters (2 of 4) and four types. The eight types together score
    1, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5 and 6 at the ten places, in any order of equally large groups, so the mean is 37 / 80 = 0.4625."""
    found = read_by_hand(by_hand(SAME, SAME))
    for way in (1, 2):
        read = found["reads"][way, run.ONE]
        assert [round(read["cells"][name]["point"], 12) for name in ("L0", "L1", "C")] == [0.1875, 0, 0.1875]
        assert not read["above"] and read["dealt"] == run.d63.NOT_ABOVE
    assert found["joint"] == run.NEITHER and found["failed"] == []
    nested, _ = found["cases"][2, run.ONE].after
    assert sorted(map(len, nested[0])) == [2] * 4 + [4] * 4 + [8] * 2
    close = {**found["reads"][1, run.ONE], "streams": 5}
    assert run.joint_line({**found, "reads": {(1, run.B): close}}) == "joint word: above 0 neither way (close to the line, above 0: way 1 b in 5 of 11 streams)"


def test_a_lead_that_stays_when_the_captions_know_more():
    """Behaviour's tree cut into eight: nine drives in one place, and a0 to g0 alone. Type h scores 2 / 9 at all ten places. A type whose drive stands
    alone at place p (2 to 8) scores 1 / 10 before it and 1 / 2 from there on. That is 0.1 x 28 + 0.5 x 42 = 23.8 for the seven types."""
    found = read_by_hand(by_hand(SINGLES, SAME))
    cut = found["cases"][1, run.ONE].after[1][0]
    assert set(cut[0]) == {"h0", *(f"{letter}1" for letter in LETTERS_8)} and [len(group) for group in cut] == [9] + [1] * 7
    first, second = (found["reads"][way, run.ONE] for way in (1, 2))
    assert first["cells"]["L1"]["point"] == pytest.approx(0.65 - (10 * 2 / 9 + 23.8) / 80, abs=1e-12)
    assert second["cells"]["C"]["point"] == pytest.approx(0.65 - SAME_NESTED, abs=1e-12)
    assert found["joint"] == run.BOTH == "above 0 both ways" and run.joint_line(found) == "joint word: above 0 both ways"
    assert [(read["dealt"], read["streams"]) for read in (first, second)] == [(run.d63.ABOVE, None)] * 2


def test_two_versions_where_the_captions_saw_fewer_failures():
    """x0 to x2 fail too, but they are not scored. In version a they are not in the tree. In version b x2 takes one of the eight places, so two near types
    stay together, and x2's group is empty after the cut: one group of four and six types score (2 x 5 + 39) / 80 = 0.6125."""
    made = by_hand(SAME, SAME, ("x0", "x1", "x2"), (0.02, 0.03, 5000.0))
    assert run.versions_of(made) == (run.A, run.B)
    assert [set(run.tree_of(made, version)[1]) for version in (run.A, run.B)] == [set(DRIVES), {*DRIVES, "x0", "x1", "x2"}]
    a, b = (run.cut_lists(made, version, [8])[0] for version in (run.A, run.B))
    assert sorted(a) == PERFECT and [len(group) for group in b] == [4] + [2] * 6
    found = read_by_hand(made)
    points = {(way, version, name): round(read["cells"][name]["point"], 12) for (way, version), read in found["reads"].items() for name in ("L0", "L1")}
    assert points[1, run.A, "L0"] == points[2, run.A, "L0"] == 0.1875 and points[1, run.A, "L1"] == 0 and points[1, run.B, "L1"] == 0.0375
    assert points[1, run.B, "L0"] == points[2, run.B, "L0"] != 0.1875 and found["failed"] == []
    assert points[2, run.A, "L1"] == 0 and points[2, run.B, "L1"] == pytest.approx(points[2, run.B, "L0"] - (0.65 - SAME_NESTED), abs=1e-9)  # each version has its own rival


def test_a_nested_list_that_cuts_through_a_caption_group_is_not_read():
    """With four caption groups the recipe's cut into five parts must split one of them. The check says so, and nothing is repaired."""
    four = [PERFECT[i] + PERFECT[i + 1] for i in (0, 2, 4, 6)]
    found = read_by_hand(by_hand(SAME, SAME, captions=four))
    assert found["failed"] == ["check 4: a new list of way 2 is not right"] and found["reads"][2, run.ONE] is None and found["joint"] == run.CANNOT
    assert found["reads"][1, run.ONE] is not None


def test_a_tree_without_a_scored_drive_is_not_read():
    made = by_hand(SAME, SAME)
    fewer = made._replace(tree=(SAME[:-1], DRIVES[:-1]), stored=d72.stored_recipe(SAME[:-1], DRIVES[:-1]))
    found = read_by_hand(fewer)
    assert run.versions_of(fewer) == (run.A, run.B) and found["reads"][1, run.A] is found["reads"][2, run.A] is found["reads"][1, run.B] is None
    assert len(found["failed"]) == 3 and found["joint"] == run.CANNOT


def test_fewer_groups_than_the_captions_have_are_allowed_after_drives_left_only():
    made = by_hand(SAME, SAME)
    seven = [[PERFECT[0] + PERFECT[1], *PERFECT[2:]]]
    assert not run.cut_is_right(made, run.ONE, seven, [8]) and not run.cut_is_right(made, run.A, seven, [8]) and run.cut_is_right(made, run.B, seven, [8])
    assert run.cut_is_right(made, run.ONE, [PERFECT], [8]) and not run.cut_is_right(made, run.B, [PERFECT[1:]], [8])


def test_three_types_get_no_word_no_streams_and_no_dealt_word(monkeypatch):
    made = by_hand(SAME, SAME)
    made.bench.units = TYPES[:3]
    monkeypatch.setattr(d72, "NEAR", 1.0)  # everything is close to the line
    found = read_by_hand(made)
    assert [(read["streams"], read["dealt"]) for read in found["reads"].values()] == [(None, None)] * 2
    assert found["joint"] == run.CANNOT and found["sizes"] == {1: run.CANNOT, 2: run.CANNOT}


def test_drives_leave_and_the_rest_is_sorted_again():
    assert run.still_scored([["1", "2", "9"], ["3", "4"], ["8"], ["5", "6"], ["7"]], list("234567")) == [["3", "4"], ["5", "6"], ["2"], ["7"]]


def test_the_six_groups_are_found_in_the_stored_list_alone():
    line = {"a": 0.0, "b": 0.1, "c": 0.2, "i": 0.35, "d": 10.0, "e": 10.1, "j": 10.25, "f": 20.0, "g": 30.0, "h": 30.05}
    ids, features = list(line), np.array(list(line.values()))[:, None]
    stored = d72.stored_recipe(features, ids)
    assert sorted(map(sorted, run.six_groups(stored))) == sorted(map(sorted, d72.cut_once(features, ids, 6)))
    assert run.six_groups(stored[:5]) is None and run.six_groups([["a", "b"], ["c"]]) is None


# ---------------------------------------------------------------- the words

@pytest.mark.parametrize("versions, answer", [([True], True), ([True, True], True), ([True, False], False), ([None, False], False), ([None, True], None), ([None], None)])
def test_a_way_needs_every_version(versions, answer):
    assert run.way_above(versions) is answer


@pytest.mark.parametrize("types, first, second, word", [
    (4, True, True, "above 0 both ways"), (4, True, False, "above 0 one way only (way 1)"), (4, False, True, "above 0 one way only (way 2)"),
    (4, False, False, "above 0 neither way"), (3, True, True, "cannot tell"), (4, None, True, "cannot tell"), (4, False, None, "cannot tell")])
def test_joint_words(types, first, second, word):
    assert run.joint_word(types, {1: first, 2: second}) == word


def made_cell(point: float, low: float, high: float) -> dict:
    return {"point": point, "interval": [low, high]}


def one_case(low: float, streams: int, words: bool = True, six: bool = False) -> dict:
    cells = {"L0": made_cell(0.05, 0.02, 0.08), "L1": made_cell(0.02, low, 0.05), "C": made_cell(0.03, 0.01, 0.05), "G": made_cell(0.01, -0.02, 0.04)}
    board = SimpleNamespace(cells=lambda case: cells, streams_above=lambda rows: streams, unread=None, dealt_word=lambda rows: "a dealt word")
    return run.read_case(board, run.Case((), ()), words, six)


def test_close_to_the_line_most_streams_decide():
    assert (one_case(0.003, 5)["above"], one_case(0.003, 6)["above"], one_case(-0.002, 6)["above"]) == (False, True, True)
    assert one_case(0.004, 0)["above"] and one_case(0.004, 0)["streams"] is None and not one_case(-0.004, 11)["above"]
    assert (one_case(-0.002, 6)["size"], one_case(0.003, 5)["size"]) == (d72.GOES_LEFT, d72.GOES)  # the size word uses the same answer
    assert one_case(0.001, 0, words=False)["above"] and one_case(0.001, 0, words=False)["dealt"] is None  # a pool without a word needs no streams


def test_six_groups_can_only_say_no():
    assert one_case(0.004, 0, six=True)["above"] is None and one_case(-0.004, 0, six=True)["above"] is False


def test_size_words_need_both_versions_and_four_types():
    goes, stays, unread = one_case(-0.01, 0), one_case(0.004, 0), one_case(0.004, 0, six=True)
    assert run.way_size(4, [goes]) == run.way_size(4, [goes, goes]) == d72.GOES
    assert run.way_size(4, [goes, stays]) == run.way_size(3, [goes]) == run.way_size(4, [goes, None]) == run.way_size(4, [unread]) == d72.CANNOT


# ---------------------------------------------------------------- made-up files, written by the study's own scripts

MARK = "ZQX"


def outcomes(names: list[str], rng) -> tuple[list[dict], dict[str, int], dict[str, bool]]:
    """60 pairs with two seeds: the manifest, each drive's failure type by its number, and which drives fail."""
    manifest = []
    for pair, s, role in itertools.product(range(60), (1, 2), ("pilot_slice", "neighbour")):
        of = [names[pair % len(names)]]
        manifest.append({"id": f"{MARK}{pair:02d}{s}{role[0]}", "pair": f"{MARK}pair{pair:02d}", "seed": s, "role": role,
                         "practice_gaps": of if role == "pilot_slice" else [], "neighbourhood_of": of if role == "neighbour" else []})
    kind = {r["id"]: names.index((r["practice_gaps"] + r["neighbourhood_of"])[0]) for r in manifest}
    return manifest, kind, {r["id"]: bool(rng.random() < (0.6 if r["role"] == "pilot_slice" else 0.1)) for r in manifest}


def feature_file(path: Path, kind: dict[str, int], fails: dict[str, bool], rng) -> None:
    meta = [json.dumps({"success": not f, "failure_step": 50 if f else None, "infractions": {f"{MARK} rule": int(f and kind[r] == 1)}}) for r, f in fails.items()]
    np.savez(path, route_id=np.array(list(fails)), step=np.tile(np.arange(12) * 5, (len(fails), 1)), meta=np.array(meta),
             ego_speed=np.array([kind[r] % 3 + rng.normal(0, 0.8, 12) for r in fails]))


def descriptions(numbers: dict[str, str], kind: dict[str, int], rng) -> dict:
    """A description for each drive, and six runs that sort them. One run has eleven groups, and to_axes.py keeps ten."""
    def scene(r: str) -> str:
        return f"{MARK}word{chr(97 + kind[r])} road {rng.choice(['wet', 'dry'])} {MARK}sign{rng.choice(list('abcd'))}"

    def modes(groups: int) -> list[dict]:
        place = {number: kind[r] if rng.random() < 0.6 else int(rng.integers(groups)) for r, number in numbers.items()}
        return [{"name": f"{MARK} mode {g}", "members": [number for number, at in place.items() if at == g]} for g in range(groups)]
    return {"captions": [{"id": number, "scene": scene(r), "reason": f"{MARK}reason", "mode": "stopped"} for r, number in numbers.items()],
            "runs": [{"run": n, "modes": modes(groups)} for n, groups in enumerate((8, 9, 10, 11, 9, 8))]}


def made_up(folder: Path, types: int, dropped: int, seed: int) -> list[str]:
    """Marked everywhere. Behaviour saw every failing drive, and the captions all but `dropped` of them. The types that count."""
    folder.mkdir()
    rng, names = np.random.default_rng([73, seed]), [*(f"F2D_{MARK}{i}" for i in range(types)), "F2D_Wall"]
    manifest, kind, fails = outcomes(names, rng)
    failing = [r for r, failed in fails.items() if failed]
    gone = set(rng.permutation(failing)[:dropped].tolist())
    numbers = {r: f"{MARK}id{i:03d}" for i, r in enumerate(failing) if r not in gone}
    feature_file(folder / "features.npz", kind, fails, rng)
    files = {"manifest.json": manifest, "texts.json": {"c": descriptions(numbers, kind, rng)}, "mapping.json": {"mapping": {n: {"route": r} for r, n in numbers.items()}}}
    for name, content in files.items():
        (folder / name).write_text(json.dumps(content))
    (folder / "routes.jsonl").write_text("\n".join(json.dumps({"id": r, "success": not f}) for r, f in fails.items()))
    (folder / "keep.txt").write_text("\n".join(r for r in fails if r not in gone))
    return [f"toy:{name}" for name in names[:-1]]


def script(*parts) -> None:
    subprocess.run([sys.executable, *map(str, parts)], check=True, capture_output=True, cwd=REPO)


def written(folder: Path, types: int, dropped: int, seed: int) -> tuple[dict, str, dict]:
    """D66's files, the comparison table's line for them, and D73's files."""
    units = made_up(folder, types, dropped, seed)
    script(RECIPES / "b3_behaviour.py", folder / "features.npz", "--output", folder / "behaviour.json")
    script(TO_AXES, folder / "texts.json", folder / "mapping.json", "--pool", "c", "--output", folder / "captions.json")
    keep = ["--restrict", f"toy={folder / 'keep.txt'}"] if dropped else []
    script(SCORER, "--manifest", folder / "manifest.json", "--model", "toy", folder / "routes.jsonl", *keep, "--gaps", *units, "--row", ROW,
           f"toy=runs:{folder / 'captions.json'}", "--row", RIVAL, f"toy={folder / 'behaviour.json'}", "--label", "toy", "--output", folder / "score.json")
    score = json.loads((folder / "score.json").read_text())
    rows = score["rows"]
    line = (f"{score['routes']} routes, {score['failing']['toy']} failing, {len(score['units'])} units, {rows[ROW]['rabm']:.3f} vs {rows[RIVAL]['rabm']:.3f}, "
            + d66.shown(rows[ROW]["vs_primary"]["rabm"]))
    files = {"manifest": folder / "manifest.json", "routes": folder / "routes.jsonl", ROW: folder / "captions.json", RIVAL: folder / "behaviour.json"}
    more = {"features": [folder / "features.npz"], "texts": folder / "texts.json", "pool": "c", "mapping": folder / "mapping.json"}
    return files | ({"keep": folder / "keep.txt"} if dropped else {}), line, more


@pytest.fixture(scope="module")
def pools(tmp_path_factory):
    folder = tmp_path_factory.mktemp("d73")
    return {name: written(folder / name, *numbers) for name, numbers in {"one version": (5, 0, 1), "two versions": (5, 15, 2), "two types": (2, 0, 3)}.items()}


def text_of(whole: tuple, **changed) -> str:
    """D73's part for one pool that passed D66's gate, with some of its files changed."""
    files, line, more = whole
    captions, (rival,) = (views.read_axes(files[row]) for row in (ROW, RIVAL))
    full = d66.read.load_pool(files["manifest"], files["routes"])
    kept = set(files["keep"].read_text().split()) if "keep" in files else None
    full = full if kept is None else d66.read.subset(full, lambda r: r["id"] in kept)
    scored = d66.read.failing_ids(full)
    with run.places_kept():
        bench = d72.Bench("gate", full, d66.read.primary_units(full), {}, {}, {})
        lead = d72.summary(np.subtract(*(bench.row(d66.places(runs, scored))[LOCKED] for runs in (captions, [rival]))))
    found = {"line": line, "as_read": {"delta": lead["point"], "interval": lead["interval"]}}
    return run.pool_text("made up", {**files, **more, **changed}, found)


def test_d66s_text_comes_first_and_nothing_names_a_drive(pools, monkeypatch, capsys):
    files, line, more = pools["one version"]
    crash = files["manifest"].parent / "crash.json"
    crash.write_text(files["manifest"].read_text().replace(f'"pair": "{MARK}pair07"', f'"pair": ["{MARK}"]'))
    shown = {"first": (files, line), "kept": pools["two versions"][:2], "wrong table": (files, line.replace("routes", "drives")),
             "crash": ({**files, "manifest": crash}, line), "few": pools["two types"][:2]}
    monkeypatch.setattr(d66, "test_pools", lambda *_: shown)
    monkeypatch.setattr(run, "more_files", lambda *_: dict.fromkeys(shown, more) | {"kept": pools["two versions"][2], "few": pools["two types"][2]})
    d66.main(REPO, REPO)
    d66_text = capsys.readouterr().out
    run.main(REPO, REPO)
    out = capsys.readouterr().out
    assert out.startswith(d66_text + "D73: ") and not re.search(f"{MARK}|F2D_|wet|dry|stopped\"|pair\\d", out, re.IGNORECASE)
    first, kept, table, crashed, few = out[len(d66_text):].strip().split("\n\n")[1:]
    assert first.startswith(f"first: {line}, as in the comparison table") and "version" not in first and "groups in a caption run: 8 to 10" in first
    captions, behaviour = re.search(r"units, (\S+) vs (\S+),", line).groups()
    assert f"captions {captions} (" in first and f"behaviour's list {behaviour} (" in first and first.count(f"    L0 {line.split(', ', 4)[4]}, L1 ") == 2
    assert "version a, same failures: L0" in kept and "version b, as stored: L0" in kept and "failed" not in first + kept + few
    assert all("nothing is printed. check 1" in text and "L0" not in text for text in (table, crashed))
    assert few.endswith("joint word: cannot tell") and few.count("size word: cannot tell") == 2
    assert not re.search("dealt units|streams|beside|random|order-free|six", few)  # two types: the main lists only


def test_a_crash_after_the_gate_shows_its_kind_only(pools, monkeypatch, capsys):
    files, line, more = pools["one version"]
    monkeypatch.setattr(d66, "test_pools", lambda *_: {"first": (files, line), "second": (files, line)})
    monkeypatch.setattr(run, "more_files", lambda *_: {"first": more, "second": more})
    monkeypatch.setattr(run, "d66_part", lambda *_: [{"line": line}, None])
    monkeypatch.setattr(run, "read_made", lambda *_: {}[f"{MARK}001p"])
    run.main(REPO, REPO)
    first, second = capsys.readouterr().out.strip().split("\n\n")[1:]
    start = "first: stopped, nothing is printed. KeyError, its message is withheld because it could hold a name. This pool's files: "
    assert first.startswith(start) and "check 1" in second and "This pool's files" not in second
    assert all(str(path) in first for path in [*files.values(), *more["features"], more["texts"], more["mapping"]])


def test_the_stored_lists_of_two_versions_take_ten_groups_before_the_cut(pools):
    files, _, more = pools["two versions"]
    made, failed = run.read_made("kept", files | more)
    (raw,), kept = views.read_axes(files[RIVAL]), set(made.ids)
    (stored,) = made.bench.stored[RIVAL]
    assert failed == [] and sets(stored) == [set(group) & kept for group in raw[:10]] and drives_of_all(raw) > kept
    again = d72.stored_recipe(*run.tree_of(made, run.A))
    assert sets(run.own_list(made, run.A)[0]) == sets(again) != sets(stored)
    assert run.versions_of(run.read_made("one", pools["one version"][0] | pools["one version"][2])[0]) == (run.ONE,)


def drives_of_all(groups) -> set:
    return {drive for group in groups for drive in group}


def test_the_word_groups_of_way_2_join_what_the_descriptions_share(pools):
    """Each run's list joins whole groups, and the points are D64's word weights in the order of the drives."""
    files, _, more = pools["one version"]
    made, _ = run.read_made("one", files | more)
    texts, route_of = (json.loads(more[name].read_text()) for name in ("texts", "mapping"))
    by_route = {route_of["mapping"][item["id"]]["route"]: item for item in texts["c"]["captions"]}
    ids = sorted(by_route, key=lambda route: next(k for k, v in route_of["mapping"].items() if v["route"] == route))
    weights = run.d64.weigher().fit_transform([[w.stem for w in run.d64.words(by_route[route])] for route in ids]).toarray()
    assert np.allclose(made.points[0], weights[[ids.index(drive) for drive in made.ids]], atol=0) and len(made.points) == 6
    assert run.nested_is_right(made, run.nested_lists(made))
    assert not run.nested_is_right(made, [[made.ids[:3], made.ids[3:]]] * 6)  # these cut through caption groups


def broken(pools) -> dict:
    """What to change in the first pool's files -> the words of the message, and what is still read."""
    folder, other = pools["one version"][0]["manifest"].parent, pools["two types"][2]
    odd = folder / "odd"
    odd.mkdir(exist_ok=True)
    (odd / "half.npz").write_bytes((folder / "features.npz").read_bytes()[:900])
    with np.load(folder / "features.npz") as whole:
        np.savez(odd / "no-speed.npz", **{name: whole[name] for name in ("route_id", "step", "meta")})
    texts, mapping = (json.loads((folder / f"{name}.json").read_text()) for name in ("texts", "mapping"))
    swapped = json.loads(json.dumps(texts))
    modes = swapped["c"]["runs"][0]["modes"]
    modes[0]["members"], modes[1]["members"] = modes[0]["members"][1:], modes[1]["members"] + modes[0]["members"][:1]
    for name, content in {"no-runs": {"c": {"captions": texts["c"]["captions"]}}, "list": [MARK], "swapped": swapped,
                          "other-ids": {"mapping": dict(list(mapping["mapping"].items())[1:])}, "no-route": {"mapping": {MARK: {}}}}.items():
        (odd / f"{name}.json").write_text(json.dumps(content))
    (odd / "not-json.json").write_text(MARK + "{")
    shape, foreign = "is missing or does not have the shape", f"placed by {folder}/mapping.json, do not belong to the scored caption groups and failing drives"
    return {("features", (odd / "nowhere.npz",)): f"check 2: {odd}/nowhere.npz {shape}", ("features", (odd / "half.npz",)): f"check 2: {odd}/half.npz {shape}",
            ("features", (odd / "no-speed.npz",)): f"check 2: {odd}/no-speed.npz {shape}",
            ("features", tuple(other["features"])): f"check 2: {other['features'][0]} does not give behaviour's stored list again",
            ("texts", odd / "nowhere.json"): f"check 3: {odd}/nowhere.json {shape}", ("texts", odd / "no-runs.json"): f"check 3: {odd}/no-runs.json {shape}",
            ("texts", odd / "list.json"): f"check 3: {odd}/list.json {shape}", ("texts", odd / "swapped.json"): f"{odd}/swapped.json, {foreign}",
            ("texts", other["texts"]): f"{other['texts']}, {foreign}", ("pool", "d"): f"check 3: {folder}/texts.json {shape}",
            ("mapping", odd / "not-json.json"): f"check 3: {odd}/not-json.json {shape}", ("mapping", odd / "no-route.json"): f"check 3: {odd}/no-route.json {shape}",
            ("mapping", odd / "other-ids.json"): f"check 3: the descriptions in {folder}/texts.json, placed by {odd}/other-ids.json, do not belong"}


def test_a_broken_file_is_named_and_the_rest_is_read(pools):
    whole = text_of(pools["one version"])
    assert "failed" not in whole
    for (name, value), message in broken(pools).items():
        text = text_of(pools["one version"], **{name: list(value) if name == "features" else value})
        first, second = text.split("Way 1, ")[1].split("Way 2, ")
        assert message in text and not re.search(MARK, text), name
        assert text.splitlines()[-1].startswith("  files of the failed checks: ") and all(str(path) in text for path in d66.paths_of(pools["one version"][0])
                                                                                          if path.endswith(("captions.json", "behaviour.json"))), name
        if name == "features":
            assert "way 1 read with six groups" in text and "behaviour's six groups" in text and "L0" in first and "L0" in second.split("size word")[0]
            assert "without groups of one drive" not in text and second.split("size word")[0] == whole.split("Way 2, ")[1].split("size word")[0]
        else:
            assert "not read" in second and "joint word: cannot tell" in text and "joined at random" in text and first == whole.split("Way 1, ")[1].split("Way 2, ")[0]


def test_a_second_feature_file_is_tried(pools):
    files, _, more = pools["one version"]
    text = text_of(pools["one version"], features=[files["manifest"].parent / "gone.npz", *more["features"]])
    assert "failed" not in text and "six groups for" not in text


def test_with_two_versions_and_no_features_version_a_is_not_read(pools):
    text = text_of(pools["two versions"], features=[])
    assert text.count("version a, same failures: not read") == 2 and text.count("version b, as stored: L0") == 2


def test_two_types_without_descriptions_show_nothing_for_way_2(pools):
    text = text_of(pools["two types"], texts=pools["one version"][2]["texts"])
    assert "not read" in text.split("Way 2, ")[1] and "random" not in text


def test_a_lead_that_differs_from_d66s_stops_the_pool(pools):
    files, line, more = pools["one version"]
    with pytest.raises(run.Stop, match="check 1"):
        run.pool_text("made up", files | more, {"line": line, "as_read": {"delta": 0.5, "interval": [0.4, 0.6]}})


def test_a_scorer_that_moves_by_itself_stops_the_pool(pools, monkeypatch):
    row, calls = d72.Bench.row, itertools.count()
    monkeypatch.setattr(d72.Bench, "row", lambda bench, runs, seed=0: {metric: values + 1e-6 * next(calls) for metric, values in row(bench, runs, seed).items()})
    monkeypatch.setattr(run, "same_as_d66", lambda *_: None)
    with pytest.raises(run.Stop, match="check 5"):
        text_of(pools["one version"])


def test_the_deals_are_d66s(pools, monkeypatch):
    monkeypatch.setattr(d72, "TRIES", 10_000)
    files, line, more = pools["two versions"]
    theirs, (made, _) = d66.read_pool(files, line), run.read_made("made up", files | more)
    rows, matched = (made.captions, made.bench.stored[RIVAL]), run.d63.MATCHED
    with run.places_kept():
        board = run.Board(made.bench)
        (_, captions), (_, behaviour) = map(board.score, rows)
        assert captions - behaviour == pytest.approx(theirs["dealt"]["lead"][matched]["dealt_mean"], abs=1e-12)
        assert board.dealt_word(rows) == theirs["dealt"]["words"][matched] and board.unread == theirs["unread"]


def test_the_deals_are_those_of_the_plan():
    drawn = []
    with patch.object(d72.np.random, "default_rng", lambda seed: drawn.append(seed) or np.random.Generator(np.random.PCG64(0))):
        d72.Dealer(by_hand(SAME, SAME).bench)
    assert drawn == [[63, 5, 1]]


# ---------------------------------------------------------------- the trial on made-up pools

trial_spec = importlib.util.spec_from_file_location("d73_list_rule_test_pools_trial", REPO / "results/h21/d73-list-rule-test-pools/trial.py")
trial = importlib.util.module_from_spec(trial_spec)
sys.modules[trial_spec.name] = trial
trial_spec.loader.exec_module(trial)


def test_whole_pairs_of_one_traffic_seed_leave_until_the_number_is_left():
    whole, scored, types = trial.drawn_pool(trial.SIZES[1], np.random.default_rng([73, 99]))
    unit = {r["id"]: (r["pair"], r["id"].split()[-1]) for r in whole.routes}
    stay = {r["id"] for r in scored.routes}
    assert (sum(r["failed"] for r in whole.routes), sum(r["failed"] for r in scored.routes), len(types)) == (355, 230, 6)
    assert not {unit[r] for r in stay} & {unit[r] for r in unit if r not in stay} and all(scored.failing_slice(t) for t in types)


def test_made_up_rows_have_the_plans_shape():
    size = trial.SIZES[1]
    made = trial.made_up(size, trial.lines_of(size)[2], np.random.default_rng([73, 98]))
    assert run.versions_of(made) == (run.A, run.B) and made.counts == [10] * 6 and made.tree[0].shape == (355, 9) and made.points[0].shape == (230, 9)
    assert len(made.stored) == 10 and all(d72.list_faults(groups, 10, made.ids) == [] for groups in made.captions)
    assert not np.allclose(made.points[0], made.points[1])  # the noise is drawn again for each run


def test_the_lines_are_the_plans():
    table = {size.name: [(line.world, line.p, line.q, line.noise) for line in trial.lines_of(size)] for size in trial.SIZES}
    assert [len(lines) for lines in table.values()] == [10, 10, 10]
    assert table["SimLingo"][3:8] == [("A", (0.6, 0.6), (0.6, 0.6), 0.3), ("A", (0.6, 0.6), (0.6, 0.6), 0.9), ("B", (0.3, 0), (0.6, 0.6), 0.5),
                                      ("B", (0.4, 0), (0.6, 0.6), 0.5), ("B", (0.5, 0), (0.6, 0.6), 0.5)]
    assert table["TF++"][8:] == table["UniAD"][8:] == [("C", (0, 0), (0.9, 0.3), 0.5), ("D", (0.3, 0.3), (0.9, 0.3), 0.5)]
    assert [line[1] for line in table["UniAD"][5:8]] == [(0.3, 0), (0.7, 0), (0.8, 0)]


def test_uniads_size_gets_its_dealt_words_in_the_trial():
    """Without them its count of `both ways` with three dealt words would be 0 whatever the lists hold."""
    size = trial.SIZES[2]
    found = trial.one_pool(size, trial.lines_of(size)[7], np.random.default_rng([73, 2, 7, 57]))
    assert found["three_words"] and found["joint"] == run.BOTH and run.LEAST_TYPES == 4


def test_counts_of_the_trial_by_hand():
    pool = {"picked": True, "joint": run.BOTH, "failing_way": [], "sizes": [d72.GOES, d72.STAYS], "first_word": True, "three_words": False, "L0": 0.1,
            "L1": {"1": 0.0, "2": 0.2}, "random_joins": True, "six": False}
    found = trial.tally([pool, {**pool, "joint": run.ONE_WAY, "failing_way": [1], "L0": 0.3, "six": True}])
    assert (found["pools"], found["joint"], found["one_way_only"]) == (2, {run.BOTH: 1, run.ONE_WAY: 1}, {1: 0, 2: 1})
    assert (found["both_ways_and_the_first_dealt_word"], found["both_ways_and_three_dealt_words"], found["first_dealt_word"]) == (1, 0, 2)
    assert (found["way_1_above"], found["way_2_above"], found["six_groups_above"], found["six_groups_not_above_but_way_1_is"]) == (1, 2, 1, 1)
    assert found["sizes"] == {1: {d72.GOES: 2}, 2: {d72.STAYS: 2}} and found["mean_L0"] == pytest.approx(0.2) and found["mean_L1"]["2"] == pytest.approx(0.2)


def test_pools_counted_twice_stop_the_trial(tmp_path):
    trial.state_file(tmp_path, 0, 0).write_text('{"pool": 0}\n{"pool": 1}\n')
    assert len(trial.pools_of(tmp_path, 0, 0)) == 2 and trial.pools_of(tmp_path, 0, 1) == []
    trial.state_file(tmp_path, 0, 0).write_text('{"pool": 0}\n{"pool": 1}\n{"pool": 1}\n')
    with pytest.raises(SystemExit, match="not numbered in order"):
        trial.pools_of(tmp_path, 0, 0)


def test_no_limit_of_the_plan_was_passed():
    """The plan holds words back above 20%: `both ways` in world A at a size that gets a word, and support in worlds C and D at any size."""
    sizes = json.loads(trial.RESULTS.read_text())["sizes"]
    rate = {(name, line["world"], i): (line["picked"]["joint"].get(run.BOTH, 0) / line["picked"]["pools"],
                                       line["picked"]["both_ways_and_three_dealt_words"] / line["picked"]["pools"])
            for name, lines in sizes.items() for i, line in enumerate(lines)}
    assert all(line["picked"]["pools"] >= 200 or line["all"]["pools"] == 2000 for lines in sizes.values() for line in lines) and len(rate) == 30
    assert [at for at, (both, _) in rate.items() if at[1] == "A" and at[0] != "UniAD" and both > trial.LIMIT] == []
    assert [at for at, (_, support) in rate.items() if at[1] in "CD" and support > trial.LIMIT] == []
