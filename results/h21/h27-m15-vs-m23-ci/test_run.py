import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("d23_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run)

IDS = ["g1", "g2", "g3", "y", "z", "q"]
GAP = frozenset({"g1", "g2", "g3"})
VIEWS = {"src": [frozenset({"z"}), GAP | {"y"}, frozenset({"g1"})],
         "kept": [frozenset({"z"}), GAP | {"y"}],
         "slots": [frozenset({"z"}), frozenset(), GAP | {"y"}],
         "m23": [frozenset({"z"}), frozenset({"g1", "q"}), GAP | {"y"}]}


def scores(weights):
    return run.score_views_weighted(VIEWS, [GAP], IDS, np.asarray(weights, dtype=float))


def test_unit_weights_equal_the_unweighted_scorer():
    got = scores([[1.0] * len(IDS)])["rank_averaged"]
    for name, axes in VIEWS.items():
        assert abs(got[name][0, 0] - run.d21.rank_averaged_best_match(axes, GAP)) < 1e-12


def test_weight_two_equals_duplicating_the_route():
    got = scores([[2.0, 1, 1, 1, 1, 1]])["rank_averaged"]
    dup = {k: [a | {"g1b"} if "g1" in a else a for a in axes] for k, axes in VIEWS.items()}
    for name, axes in dup.items():
        assert abs(got[name][0, 0] - run.d21.rank_averaged_best_match(axes, GAP | {"g1b"})) < 1e-12


def test_terms_sum_to_lead_in_every_draw_and_labels():
    w = np.random.default_rng(3).integers(0, 3, size=(20, len(IDS))).astype(float)
    t = run.decompose(scores(w)["rank_averaged"])
    assert np.abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]).max() < 1e-12
    assert run.label([0.01, 0.2]) == "above 0" and run.label([-0.2, -0.01]) == "below 0"
    assert run.label([-0.01, 0.2]) == "includes 0"
    row = {"G": {"interval": [-0.01, 0.05]}, "dropped": {"interval": [0.0, 0.1]},
           "delay": {"interval": [0.01, 0.05]}, "route_L8": {"interval": [-0.05, -0.01]}}
    assert run.reading(row) == {"lead": "not shown", "terms": {"dropped": "includes 0", "delay": "above 0",
                                                               "route_L8": "below 0"}, "delay_shown": True}
