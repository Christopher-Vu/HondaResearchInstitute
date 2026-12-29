"""D72: the second program against the first one and against the study's scorer, on made-up drives, and the second program's committed numbers."""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.cluster.hierarchy import linkage

REPO = Path(__file__).resolve().parents[1]
FOLDER = REPO / "results/h21/d72-one-grouping-rule"


def load(name):
    spec = importlib.util.spec_from_file_location(f"d72_b_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


run, second = load("run"), load("second")
IDS = [f"r{i:02d}" for i in range(24)]


@pytest.mark.parametrize("seed", range(5))
def test_both_programs_build_the_same_lists(seed):
    x = np.random.default_rng(seed).normal(size=(24, 3)) ** 3
    tree = linkage(x, method="ward")
    for k in (4, 8, 10):
        assert second.one_cut(tree, IDS, k) == run.cut_once(x, IDS, k)
        assert second.cut_without_singles(tree, IDS, k) == run.without_singles(x, IDS, k)
    assert second.nested(tree, IDS) == run.stored_recipe(x, IDS)
    assert np.allclose(second.side_by_side(x, x[:, :2]), run.side_by_side([x, x[:, :2]]))


def test_both_programs_put_each_drive_of_the_log_in_one_kind():
    kinds = [("hit", ["1", "2", "3", "4"]), ("lane", ["3", "4", "5"]), ("red", ["2", "5", "6"]), ("slow", ["6"]), ("stop", ["7"])]
    for rarest in (False, True):
        assert second.separate_log([(name, set(drives)) for name, drives in kinds], rarest) == run.one_kind_each(kinds, rarest=rarest)
    assert second.flipped([["1", "2"], ["3"], ["4"]]) == run.other_ties([["1", "2"], ["3"], ["4"]]) == [["1", "2"], ["4"], ["3"]]


def test_a_draw_scores_like_a_pool_with_the_drives_of_its_pairs_repeated():
    rng = np.random.default_rng(1)
    pool = SimpleNamespace(type_sets=np.array([[1, 1, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 1, 0, 0, 0]], bool), pairs=list("abcd"), by_pair=np.repeat(np.eye(4), 2, axis=0))
    for _ in range(50):
        groups, times = np.unique(rng.random((4, 8)) < 0.4, axis=0), rng.integers(0, 3, size=4)
        copies = [(d, c) for d in range(8) for c in range(times[d // 2])]
        lists, kinds = ([frozenset(copy for copy in copies if row[copy[0]]) for row in rows] for rows in (groups, pool.type_sets))
        found = second.drawn_scores(pool, times[None].astype(float), [groups])[:, 0]
        overlap = np.array([[len(g & kind) / len(g | kind) if g | kind else 0.0 for g in lists] for kind in kinds])
        best = np.maximum.accumulate(overlap, axis=1)
        assert found == pytest.approx([np.mean([best[:, min(k, len(lists) - 1)] for k in range(10)]), best[:, -1].mean()])


def test_the_words_of_both_programs_are_the_same():
    rng = np.random.default_rng(2)
    seen = set()
    for _ in range(500):
        ends = {name: (point, point - wide) for name, point, wide in zip(("L0", "L1", "C"), rng.normal(0.04, 0.03, 3), rng.uniform(0, 0.06, 3))}
        theirs = run.word({name: {"point": point, "interval": [low, point]} for name, (point, low) in ends.items()})
        assert second.word(*({"point": point, "low": low} for point, low in ends.values())) == theirs
        seen.add(theirs)
    assert len(seen) == 5


def test_captions_joined_at_random_give_a_nested_list_of_whole_groups():
    captions = [IDS[:9], IDS[9:15], IDS[15:20], IDS[20:22], IDS[22:]]
    found = [set(g) for g in second.nested_union(captions, second.random_tree(5, np.random.default_rng(3)))]
    assert all(a <= b or b <= a or not a & b for a in found for b in found)
    assert all(g == set().union(*(c for c in captions if g & set(c))) for g in found) and {frozenset(c) for c in captions} <= {frozenset(g) for g in found}
    assert len(found) == 7  # five leaves and three joins that hold not everything, but the recipe has no cut at four, and here the first join shows only there


def test_small_groups_join_the_nearest_one_and_no_drive_is_lost():
    x, ids = np.array([0, 0.1, 0.2, 5, 5.1, 7, 20, 20.1])[:, None], list("abcdefgh")
    found = second.joined_small(x, ids, linkage(x, method="ward"), 3, 2)
    assert sorted(map(sorted, found)) == [["a", "b", "c"], ["d", "e", "f"], ["g", "h"]]
    assert second.joined_small(x, ids, linkage(x, method="ward"), 5, 2) is None


def test_the_committed_numbers_agree():
    theirs, mine = (json.loads((FOLDER / name).read_text()) for name in ("results.json", "second.json"))
    found = mine["compare"]
    assert found["cells"] == len(theirs["cells"]) and found["words that differ"] == 0
    assert max(found["largest gap"], found["largest gap in the side reads"]) < 1e-12
    assert all(kind["largest gap"] < 0.001 for kind in found["chance, other random streams"].values())
    assert theirs["headline"][run.MAIN]["by_descriptions"] == [mine["main"]["P2"]["stream 0"][f"{which} | B3-behaviour | main"]["locked"]["word"] for which in second.SETS]


def test_the_second_programs_file_names_nothing_private():
    pools = [pool for pool, (key, _) in run.POOLS.items() if (run.d62.POOLS[key]["res"] / "manifest.json").exists() and run.d62.POOLS[key]["axes"].exists()]
    if not pools:
        pytest.skip("no private data to compare with")
    for pool in pools:
        assert run.leaks((FOLDER / "second.json").read_text(), run.forbidden(run.open_bench(pool))) == []
