"""D71: the program's ceilings against a full search over all lists of that shape on small pools, splits of types included."""
import importlib.util
import json
import sys
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run = load("d71_run", "results/h21/d71-list-ceilings/run.py")
SMALL = [((2,), 6), ((3, 2), 8), ((3, 1), 9), ((2, 2), 7), ((2, 1, 1), 7), ((4, 2), 8), ((3, 3), 7)]
LARGER = [((5,), 11), ((6,), 14), ((4, 3), 12), ((5, 2), 11), ((6, 2), 12), ((3, 2, 1), 11), ((2, 2, 2), 10), ((4, 4), 9)]


def better(best, group, types):
    """The best overlap of each type after one more group. A group is how many drives it has of each type, then of the others."""
    return tuple(max(b, round(g / (s + sum(group) - g), 12)) for b, g, s in zip(best, group, types))


def full_search(types, failing, overlap):
    """Every list of at most ten groups in size order that covers all drives. Without `overlap`, no drive is in two groups."""
    sizes = (*types, failing - sum(types))
    groups = [g for g in product(*(range(s + 1) for s in sizes)) if sum(g)]

    @lru_cache(None)
    def rest(place, largest, left, best):
        end = (run.PLACES - place) * sum(best) if not any(left) else -1.0
        if place == run.PLACES:
            return end
        for g in groups:
            if sum(g) <= largest and (overlap or all(a <= b for a, b in zip(g, left))):
                now = better(best, g, types)
                end = max(end, sum(now) + rest(place + 1, sum(g), tuple(max(0, b - a) for a, b in zip(g, left)), now))
        return end

    return rest(0, failing, sizes, (0.0,) * len(types)) / run.PLACES / len(types)


def full_tree_search(types, failing):
    """Every tree over the drives, cut into 2, 3, 5, 6, 7 ... clusters, with every order of groups that tie in size."""
    sizes = (*types, failing - sum(types))
    cuts = [k for k in (2, 3, 5) if k <= failing] + list(range(6, failing + 1))
    splits = [b - a for a, b in zip([1, *cuts], cuts)]

    def split_once(state):
        for i, whole in enumerate(state):
            for a in product(*(range(s + 1) for s in whole)):
                b = tuple(x - y for x, y in zip(whole, a))
                if sum(a) and sum(b) and a <= b:
                    yield state[:i] + state[i + 1:], (a, b)

    @lru_cache(None)
    def after(state, count):
        found = {(stay, tuple(sorted(new))) for stay, new in split_once(state)}
        if count == 2:
            found = {(tuple(c for i, c in enumerate(stay) if i != j), tuple(sorted((*new, a, b)))) for stay, new in found for j, whole in enumerate(stay)
                     for a, b in halves(whole)} | {(stay, tuple(sorted((new[1 - k], a, b)))) for stay, new in found for k in (0, 1) for a, b in halves(new[k])}
        return found

    @lru_cache(None)
    def halves(whole):
        return [new for _, new in split_once((whole,))]

    @lru_cache(None)
    def rest(state, place, step, best):
        if place == run.PLACES or step == len(splits):
            return (run.PLACES - place) * sum(best)
        end = -1.0
        for stay, new in after(state, splits[step]):
            for order in set(permutations(new)):
                if all(sum(a) >= sum(b) for a, b in zip(order, order[1:])):
                    now, earned, at = best, 0.0, place
                    for g in order[:run.PLACES - place]:
                        now, at = better(now, g, types), at + 1
                        earned += sum(now)
                    end = max(end, earned + rest(tuple(sorted((*stay, *new))), at, step + 1, now))
        return end

    return rest((sizes,), 0, 0, (0.0,) * len(types)) / run.PLACES / len(types)


@pytest.mark.parametrize("types, failing", SMALL + LARGER)
def test_the_ceilings_equal_a_full_search_on_small_pools(types, failing):
    assert run.separate_exact(types, failing) == pytest.approx(full_search(types, failing, overlap=False), abs=1e-9)
    tree, groups = run.Tree(types, failing).best_list()
    assert tree == pytest.approx(full_tree_search(types, failing), abs=1e-9)
    assert run.study_score(groups, types) == pytest.approx(tree, abs=1e-9)


@pytest.mark.parametrize("types, failing", SMALL + [((3, 2), 15), ((4, 1), 14)])
def test_overlapping_lists_lie_between_what_is_found_and_the_limit(types, failing):
    best = full_search(types, failing, overlap=True)
    assert best - 0.03 <= run.overlapping_list(types, failing)[0] <= best + 1e-9 <= run.overlapping_limit(types, failing) + 2e-9


def test_the_papers_two_examples():
    assert run.any_order((16, 11)) == pytest.approx(0.95)
    assert run.any_order((46, 24, 22, 17, 13, 7, 6)) == pytest.approx(0.70)


def test_the_main_sessions_015_is_the_softer_number_and_not_the_ceiling():
    assert run.one_group_each((16, 11), run.ten_causes((16, 11), 837)) == pytest.approx(0.15)
    assert run.separate_exact((16, 11), 837) == pytest.approx(0.85)


def test_a_tree_of_pieces_is_cut_as_the_recipe_cuts_it():
    rng = np.random.default_rng(0)
    pieces = run.Pieces((3, 2), [0, 0, 1, -1, -1, -1, -1, -1, -1], [2, 1, 2, 9, 5, 4, 3, 1, 1])
    for _ in range(30):
        splits = pieces.tree(rng)

        def partition(k):
            clusters = {pieces.full}
            for parent, part in splits[:k - 1]:
                clusters ^= {parent, part, parent ^ part}
            of_piece = {i: c for c in clusters for i in range(9) if c >> i & 1}
            return np.array([of_piece[i] for i, size in enumerate(pieces.sizes) for _ in range(size)])

        ends = np.cumsum([0, *pieces.sizes])
        axes = run.recipe.axes_from_partitions(partition, np.ones(ends[-1], bool), list(range(ends[-1])), "x")
        mine = [set().union(*(range(ends[i], ends[i + 1]) for i in range(9) if g >> i & 1)) for g in pieces.tree_list(splits)]
        assert [len(g) for g in mine] == [len(a["rollouts"]) for a in axes[:run.PLACES]]
        smallest = len(mine[-1])
        assert {frozenset(g) for g in mine if len(g) > smallest} <= {frozenset(a["rollouts"]) for a in axes}


def test_two_trees_are_merged_as_pool_axes_merges_them(tmp_path, monkeypatch):
    pool_axes = load("d71_pool_axes", "docs/research/experiments/f2d-dev-simlingo/pool_axes.py")
    rng = np.random.default_rng(1)
    for _ in range(20):
        ranked = [[frozenset(np.flatnonzero(rng.random(12) < 0.5).tolist()) | {12} for _ in range(10)] for _ in range(2)]
        ranked = [list(dict.fromkeys(groups)) for groups in ranked]
        paths = []
        for i, groups in enumerate(ranked):
            paths.append(tmp_path / f"{i}.json")
            paths[-1].write_text(json.dumps({"method": str(i), "axes": [{"name": str(p), "rollouts": sorted(map(str, g))} for p, g in enumerate(groups)]}))
        sources = [word for path in paths for word in ("--source", str(path))]
        monkeypatch.setattr(sys, "argv", ["pool_axes.py", "--name", "m", "--output", str(tmp_path / "m.json"), *sources])
        pool_axes.main()
        kept = [frozenset(map(int, a["rollouts"])) for a in json.loads((tmp_path / "m.json").read_text())["axes"]]
        assert kept == run.in_turn(ranked, run.jaccard)
