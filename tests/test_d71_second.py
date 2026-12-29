"""D71: the two programs against each other. The second one works on real sets of drives and with other arguments."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
FOLDER = "results/h21/d71-list-ceilings"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run, second = load("d71_run_b", f"{FOLDER}/run.py"), load("d71_second", f"{FOLDER}/second.py")
views = load("d71_views_b", "results/h21/rescore-final/score_views.py")
TOP = (60, 23, 15, 30, 10, 30)


def test_the_second_score_equals_the_studys_score():
    rng = np.random.default_rng(0)
    for _ in range(200):
        masks = [int(m) for m in rng.integers(1, 1 << 9, size=rng.integers(1, 14))]
        kinds = second.masks_of((3, 2))
        sets = views.first_distinct([frozenset(d for d in range(9) if m >> d & 1) for m in masks])
        want = np.mean([views.rank_averaged_best_match(sets, frozenset(kind)) for kind in ((0, 1, 2), (3, 4))])
        assert second.score(masks, kinds) == pytest.approx(want)


@pytest.mark.parametrize("types, failing, places", [((2, 1), 8, 3), ((3, 2), 8, 3), ((2, 2, 1), 7, 3), ((2, 1), 8, 4), ((2, 2, 1), 7, 4)])
def test_separate_lists_with_few_places(types, failing, places, monkeypatch):
    monkeypatch.setattr(run, "PLACES", places)
    every_list = second.small_separate(types, failing, False, places)
    assert run.separate_exact(types, failing) == pytest.approx(every_list, abs=1e-9)
    assert second.whole_types(types, failing, places)[0] == pytest.approx(every_list, abs=1e-9)
    assert second.whole_types(types, failing, places)[-1] == pytest.approx(second.small_separate(types, failing, True, places), abs=1e-9)
    assert second.price_limit(types, failing, second.price_sets(types), places)[0] >= every_list - 1e-9


@pytest.mark.parametrize("types, failing", [((2,), 6), ((2, 1), 6), ((3,), 7), ((3, 2), 7), ((2, 2, 1), 7)])
def test_one_tree_equals_every_order_of_merging(types, failing):
    assert run.Tree(types, failing).best_list()[0] == pytest.approx(second.small_tree(types, failing), abs=1e-9)


@pytest.mark.parametrize("types, failing", [((2, 1), 5), ((1, 1), 5), ((2, 2), 5)])
def test_the_search_for_two_trees_finds_the_best_pair_on_small_pools(types, failing, monkeypatch):
    owners = [t for t, size in enumerate(types) for _ in range(size)] + [-1] * (failing - sum(types))
    monkeypatch.setattr(run, "whole_pieces", lambda types, failing, singles: run.Pieces(types, owners, [1] * failing))
    assert run.two_trees(types, failing, 0, 6, 1500)[0] == pytest.approx(second.small_two_trees(types, failing), abs=1e-9)


def test_few_other_drives_need_more_than_one_part():
    """The slip of the first version: with all other drives in one part TF++'s caption ceiling came out too low."""
    assert run.separate_exact(TOP, 230) == pytest.approx(second.whole_types(TOP, 230)[0], abs=1e-9)
    assert run.separate_exact(TOP, 230) == pytest.approx((10 + 9 + 8 + 7 + 6 + 5 * 10 / 15) / 60)
    assert run.separate_list(TOP, 230)[0] < 0.67


def test_a_tree_with_equal_merge_costs_skips_cuts_and_can_score_more():
    from scipy.cluster.hierarchy import fcluster
    tied = np.array([[0, 1, 1, 2], [2, 3, 1, 2], [4, 5, 1, 4]], float)
    assert [len(set(fcluster(tied, t=k, criterion="maxclust"))) for k in (2, 3, 4)] == [1, 1, 4]
    types, failing, _ = second.SIMLINGO
    assert second.tree_ceiling(types, failing, equal_costs=True) > second.tree_ceiling(types, failing) + 0.09


def test_the_infraction_limit_holds_for_thirteen_groups():
    limit = second.infraction_limit(run.UNIAD[0], run.UNIAD[1], 13)
    assert second.infraction_list(run.UNIAD[0], run.UNIAD[1], 13) < limit < run.overlapping_limit(run.UNIAD[0], run.UNIAD[1])


def test_the_two_result_files_agree():
    first, other = (json.loads((REPO / FOLDER / name).read_text()) for name in ("results.json", "second.json"))
    for pool in ("SimLingo", "UniAD"):
        ceilings, walk = first["ceilings"][pool], other["separate"][pool]
        assert ceilings["separate"] == pytest.approx(walk["all placed, types whole"]) == pytest.approx(walk["all placed, limit for every list"])
        assert ceilings["tree"] == pytest.approx(max(v for v in other["tree"][pool].values()))
        for name in ("one tree", "two trees"):
            assert first["softer"][pool][name]["mean"] == pytest.approx(other["softer"][pool][name], abs=0.02)
        assert first["softer"][pool]["B3-behaviour"]["mean"] == pytest.approx(other["softer"][pool]["B3-behaviour"])
    assert first["tfpp"]["separate"] == pytest.approx(other["tfpp"]["captions, ceiling"])
    assert first["words"]["D67"]["signs that agree, of 9"] == other["d67"][-1]["signs that agree"]
