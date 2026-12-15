import importlib.util
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage

SPEC = importlib.util.spec_from_file_location("d25_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run)


def toy_recipe(n=40, seed=5):
    rng = np.random.default_rng(seed)
    recipe = run.Recipe.__new__(run.Recipe)
    recipe.name = "toy"
    recipe.s = {"site": "driving_queries", "summary": "window", "dims": 32, "keep": 16, "seed": 0, "cluster": "ward",
                "cuts": [2, 3, 5]}
    recipe.ids = [f"r{i:02d}" for i in range(n)]
    recipe.failing = rng.random(n) < 0.6
    recipe.block = rng.normal(size=(n, 3, 1, 64)).astype(np.float16)
    return recipe


def test_unit_weights_equal_cache_methods_own_output():
    recipe = toy_recipe()
    got = recipe.fit(np.ones(len(recipe.ids), dtype=int))
    x = recipe.block[:, 1, 0].astype(np.float32)
    features = run.cm.standardise(run.cm.embed("m03", x, recipe.failing, 32, 16, 0))
    want = run.cm.axes_from(features, recipe.failing, recipe.ids, "toy", "ward", (2, 3, 5), 0)[:10]
    assert got == [frozenset(a["rollouts"]) for a in want]


def test_a_route_drawn_twice_is_listed_once_and_stays_with_its_copy():
    recipe = toy_recipe()
    counts = np.ones(len(recipe.ids), dtype=int)
    counts[np.flatnonzero(recipe.failing)[:3]] = 2
    counts[np.flatnonzero(recipe.failing)[3]] = 0
    axes = recipe.fit(counts)
    dropped = recipe.ids[np.flatnonzero(recipe.failing)[3]]
    assert all(dropped not in a for a in axes)
    assert all(len(a) == len(set(a)) for a in axes)
    assert len(set(axes)) == len(axes)
    rows = np.repeat(np.arange(len(recipe.ids)), counts)
    x = recipe.block[rows][:, 1, 0].astype(np.float32)
    fail = recipe.failing[rows]
    features = run.cm.standardise(run.cm.embed("m03", run.cm.standardise(x), fail, 32, 16, 0))
    tree = linkage(features[fail], method="ward")
    owner = rows[fail]
    for k in range(2, 11):
        labels = fcluster(tree, t=k, criterion="maxclust")
        for r in set(owner[np.bincount(owner).take(owner) > 1]):
            assert len(set(labels[owner == r])) == 1, (k, r)


def test_terms_sum_to_lead():
    recipes = {"m15-source": toy_recipe(seed=1), "route-L8": toy_recipe(seed=2)}
    recipes["route-L8"].failing = recipes["m15-source"].failing
    ids = recipes["m15-source"].ids
    views, _ = run.refit_views(recipes, np.ones(len(ids), dtype=int), set(ids))
    gap = frozenset(np.array(ids)[recipes["m15-source"].failing][:5])
    s = {k: run.d21.rank_averaged_best_match(v, gap) for k, v in views.items()}
    t = run.d21.terms(s)
    assert abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]) < 1e-12
