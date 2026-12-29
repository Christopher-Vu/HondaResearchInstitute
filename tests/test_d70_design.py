"""D70's design step (results/h21/d70-planted-causes/design.py): the pilot sums give the numbers that review r72 found with another program, the
score is the study's own, and the made-up world fails as often as the plan says."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


design = load("d70_design", "results/h21/d70-planted-causes/design.py")
views = load("d70_score_views", "results/h21/rescore-final/score_views.py")
COUNT_ONLY = design.Rule(5 / 12, None, "own")  # the old plan's sum: each model alone, no look at the clean drives


@pytest.mark.parametrize("rule, half, fails, reviewed", [
    (COUNT_ONLY, 4, 0.6, 0.93), (COUNT_ONLY, 4, 0.5, 0.47),
    (design.RULES["old"], 4, 0.6, 0.46), (design.RULES["old"], 4, 0.5, 0.11), (design.RULES["old"], 6, 0.6, 0.70)])
def test_the_exact_pilot_gives_the_reviews_numbers(rule, half, fails, reviewed):
    assert design.pilot_passes(rule, 12, half, (fails, fails)) == pytest.approx(reviewed, abs=0.005)


@pytest.mark.parametrize("name", design.RULES)
def test_the_exact_pilot_agrees_with_random_draws(name):
    rng, rule, tries, n, half = np.random.default_rng(70), design.RULES[name], 20000, 16, 6
    clean = rng.binomial(n, design.CLEAN, (tries, 2))
    failing = rng.binomial(n, 0.6, (tries, 2, 2 * half))
    stay = design.causes_that_stay(rule, n, clean, failing)
    passes = ((stay[..., :half].sum(-1) >= 3) & (stay[..., half:].sum(-1) >= 3)).all(1).mean()
    assert passes == pytest.approx(design.pilot_passes(rule, n, half, (0.6, 0.6)), abs=0.015)
    nothing = design.causes_that_stay(rule, n, clean, rng.binomial(n, np.array(design.CLEAN)[:, None], (tries, 2, 12))).mean((0, 2)).max()
    assert nothing == pytest.approx(design.cause_stays(rule, n, design.CLEAN), abs=0.006)


def test_the_old_plan_has_936_drives():
    old = next(cell for cell in design.CELLS if (cell.roads, cell.seeds) == (120, 1))
    assert (design.pilot_drives(12, 4, 1), design.pilot_drives(12, 6, 1), old.drives) == (216, 312, 720)


def test_the_made_up_world_fails_as_often_as_the_plan_says():
    cell, planted, clean, dealt = design.CELLS[4], [], [], []
    for number in range(150):
        for found in design.made_up_drives(np.random.default_rng([1, number]), cell):
            planted.append((found.cause >= 0).sum() / (2 * cell.roads))
            clean.append((found.cause < 0).sum() / cell.roads)
            dealt.append(len(set(zip(found.road, found.cause // cell.causes))) == len(found.road))
    assert np.mean(planted[::2]) == pytest.approx(0.6, abs=0.02) and np.mean(planted[1::2]) == pytest.approx(0.6, abs=0.02)
    assert np.mean(clean[::2]) == pytest.approx(0.067, abs=0.01) and np.mean(clean[1::2]) == pytest.approx(0.293, abs=0.02)
    assert all(dealt)  # one visible and one hidden cause a road
    counts, failing = design.hard_pilot(np.random.default_rng(2), 4000, 12, 4, 1)
    assert counts.mean(0) / 12 == pytest.approx(design.CLEAN, abs=0.01) and failing.mean((0, 2)) / 12 == pytest.approx([0.6, 0.6], abs=0.01)


def test_the_score_is_the_studys_own():
    rng, cell = np.random.default_rng(3), design.Cell(30, 2, 3)
    found = design.made_up_drives(rng, cell)[1]
    place = design.grouped(rng, design.texts(rng, cell, found, (0.7, 0.2)))
    weights = np.column_stack([np.ones(30), rng.multinomial(30, np.full(30, 1 / 30), 5).T]).astype(np.float32)
    causes = np.stack([found.cause == c for c in range(6)])
    for run, mine in zip(place, design.scores(cell, found, place, weights)):
        groups = np.stack([run == slot for slot in range(run.max() + 1)])
        assert (np.diff(groups.sum(1)) <= 0).all() and 1 <= len(groups) <= 10
        theirs = views.run_unit_scores(groups, causes, weights[found.road].T.astype(float))["rank_averaged"]
        assert mine == pytest.approx(np.stack([theirs[:3].mean(0), theirs[3:].mean(0)]), abs=1e-5)


def test_the_rule_needs_the_lead_and_the_same_sign_on_both_models():
    lead, error = np.array([0.10, 0.10]), np.array([0.03, 0.04])
    assert design.named(lead, np.array([[0.15, 0.1], [0.05, 0.1]]), error, 2.8).tolist() == [1, 0]
    assert design.named(lead, np.array([[0.25, 0.1], [-0.05, 0.1]]), error, 2.8).tolist() == [0, 0]
    assert design.named(-lead, np.array([[-0.1, 0], [-0.1, 0]]), error, 2.8).tolist() == [-1, 0]


def test_a_deal_moves_the_causes_and_not_the_failures():
    rng, cell = np.random.default_rng(4), design.GUARD_CELLS[0]
    found = design.made_up_drives(rng, cell)[1]
    dealt = design.deal(rng, cell)
    moved = design.relabelled(found, dealt, cell.causes)
    assert (np.bincount(dealt[:, 0]) == 30).all() and set(dealt[:, 1]) == {4, 5, 6, 7}
    assert (moved.road == found.road).all() and ((moved.cause < 0) == (found.cause < 0)).all()
    planted = found.cause >= 0
    assert (moved.cause[planted] // 4 == found.cause[planted] // 4).all() and (moved.cause != found.cause).any()


def test_the_third_condition_and_the_second_way_read_the_same_deals():
    small = design.Cell(40, 1, 3)
    clear = [design.guard_try(small, ((1, 1), (0, 0), False), 9, number) for number in range(3)]
    for side, lead, fires, as_large, dealt_lead in clear:
        assert side == 1 and lead > 0.2 and as_large == 0 and 0 <= fires <= design.DEALS and abs(dealt_lead) < lead / 2
