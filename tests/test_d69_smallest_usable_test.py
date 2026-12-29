"""D69 (results/h21/d69-smallest-usable-test): the pools have the planned totals, D67's yeses come out again with D67's random numbers, only the
manifest is opened, a list that names the types is found, and the plan's words are read at its own limits."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d69-smallest-usable-test/run.py"
spec = importlib.util.spec_from_file_location("d69_smallest_usable_test_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)


def cell(yes: int, unread: int = 0, false: int = 40) -> dict:
    return {"no_reading": {"it has too few different deals for a share below 0.05": unread}, "yes": [false, yes, yes, yes]}


def test_the_grid_is_the_plans():
    reasons = [run.left_out(s, t, p) for s in run.SEEDS for t in run.TYPES for p in run.PAIRS]
    assert [reasons.count(why) for why in (None, run.NO_TYPE, run.UNEVEN, run.SLOW)] == [84, 13, 6, 2] and len(run.SHAPES) == 89
    assert sum(made in run.d67.GRID for made in run.GRID.values()) == 6 and run.ROUTES and run.PEELS == 3


@pytest.mark.parametrize("name", ["1 seeds, 2 types, 10 pairs", "1 seeds, 7 types, 40 pairs", "3 seeds, 5 types, 10 pairs", "6 seeds, 10 types, 32 pairs",
                                  *run.NAMED])
def test_a_pool_has_the_planned_totals(name):
    types, pairs, failing, seeds, copies = run.SHAPES[name]
    model, units = run.made_up_pool(np.random.default_rng(69), run.SHAPES[name])
    behind = [{r["pair"] for r in model.routes if r["id"] in model.failing_slice(unit)} for unit in units]
    assert len(set(units)) == types and sum(map(len, behind)) == pairs and min(map(len, behind)) >= 2
    assert len(model.routes) == 200 * seeds * copies and sum(r["failed"] for r in model.routes) == failing
    assert min(len(model.failing_slice(unit)) for unit in units) >= 5


def test_d67s_yeses_come_out_again_with_its_random_numbers():
    d67 = run.d67
    for row in (0, 4, 5):
        for attempt in range(3):
            rng = np.random.default_rng([67, 3, row, attempt])
            model, units = run.made_up_pool(rng, d67.GRID[row])
            lists = [d67.both_lists(model, np.random.default_rng([67, 4, row, n, attempt]), made) for n, made in enumerate(d67.COLUMNS.values())]
            reason, yes = run.matched_deal(model, units, lists, rng)
            before = d67.one_try(row, attempt)
            assert bool(reason) == before["unread"] and yes == [before[column]["matched"] for column in d67.COLUMNS]


def test_a_list_that_names_the_types_is_found():
    rng = np.random.default_rng(0)
    model, units = run.made_up_pool(rng, run.SHAPES["3 seeds, 5 types, 40 pairs"])
    truth = [[sorted(model.failing_slice(unit)) for unit in units]] * run.d67.read.RUNS
    rival = run.d67.rival_list(model, rng, 0, True, 3)
    assert run.matched_deal(model, units, [(truth, rival)], rng) == (None, [True])


def test_the_manifest_is_the_only_data_file_opened():
    watch = """
import runpy, sys
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event == "open" else None)
runpy.run_path(sys.argv[1], run_name="watched")["one_try"](0, 0)
print(*sorted(path for path in opened if path.startswith(sys.argv[2]) and not path.endswith((".py", ".pyc"))
              and ".pyc." not in path), sep="\\n")
"""
    out = subprocess.run([sys.executable, "-c", watch, str(RUN), str(REPO)], capture_output=True, text=True, check=True, cwd=REPO)
    assert out.stdout.split() == [str(REPO / "configs/rollout/f2d-test-simlingo.manifest.json")]


def test_the_words_at_the_plans_limits():
    assert [run.word(cell(yes), 1) for yes in (617, 618, 662, 663)] == [run.TOO_FEW, run.AT_LINE, run.AT_LINE, run.ENOUGH]
    assert [run.word(cell(0, unread), 1) for unread in (160, 161)] == [run.TOO_FEW, run.NOT_READ]
    assert run.smallest({10: "a", 16: "b", 20: "a", 32: "a"}, lambda w: w == "a") == 20 and run.smallest({10: "a", 16: "b"}, lambda w: w == "a") is None
    assert [run.prediction("UniAD's size", w) for w in (run.NOT_READ, run.TOO_FEW)] == ["holds", "is wrong"]
    assert [run.prediction("H29's shape", w) for w in (run.NOT_READ, run.TOO_FEW, run.AT_LINE, run.ENOUGH)] == ["holds", "holds", "undecided", "is wrong"]


def test_false_alarms_are_read_in_each_shape_and_over_all():
    fair = {str(n): cell(0) for n in range(20)}
    assert run.false_alarms(fair)["word"] == "as chance allows"
    assert run.false_alarms({**fair, "bad": cell(0, 0, 63)})["shapes"] == ["bad"] and not run.false_alarms({**fair, "good": cell(0, 0, 62)})["shapes"]
    assert run.false_alarms({str(n): cell(0, 0, 50) for n in range(20)})["word"] == "too many false alarms"
    assert not run.false_alarms({**fair, "too few to read": cell(0, 701, 60)})["shapes"]


def test_drives_follow_from_d67s_failure_rates():
    rng = np.random.default_rng(1)
    for seeds in run.SEEDS:
        share = np.mean([(rng.random(seeds) < rng.beta(0.8, 0.9)).any() for _ in range(20_000)])
        assert run.drives(seeds, 1000) == pytest.approx(2 * seeds * 1000 / share, rel=0.03)


def test_the_second_program_scores_deals_and_reads_as_the_first():
    """The same pools, lists and deals through both programs. second.py shares no code with run.py, so this covers what a count can only suggest."""
    second_spec = importlib.util.spec_from_file_location("d69_second", RUN.with_name("second.py"))
    second = importlib.util.module_from_spec(second_spec)
    sys.modules[second_spec.name] = second
    second_spec.loader.exec_module(second)
    assert all(second.CELLS[name] == run.SHAPES[name] for name in second.CELLS)
    assert second.TYPE_PAIRS[:-1].tolist() == sorted((len(p) for t, p in run.d67.TYPES.items() if t != run.views.CEILING_CONTROL), reverse=True)
    reasons = set()
    for number, name in enumerate(["UniAD's size", "H29's shape", "3 seeds, 2 types, 10 pairs", "1 seeds, 3 types, 16 pairs"] * 5):
        rng = np.random.default_rng([69, 9, number])
        model, units = run.made_up_pool(rng, run.SHAPES[name])
        captions, rival = run.d67.both_lists(model, rng, (0.3, 0, run.ROUTES, run.PEELS))
        failing = run.d67.read.subset(model, lambda route: route["failed"])
        table = run.d63.Table(failing, {"captions": captions, "rival": [rival]}, units)
        behind = np.flatnonzero(table.labels != run.d63.NO_UNIT)
        place = np.full(len(table.pairs) + 1, -1)
        place[behind] = np.arange(len(behind))
        card = place[table.card]
        label, hits = table.labels[behind], np.bincount(card[card >= 0])
        dealt = np.vstack([table.labels[None], table.deal(run.d63.MATCHED, 20, rng)])
        theirs, one_hot = table.scores(dealt), np.eye(len(units))[dealt[:, behind]]
        for row, matrices in table.lists.items():
            mine = np.median([second.scores(groups, card, hits, one_hot) for groups in matrices], axis=0)
            np.testing.assert_allclose(mine, theirs[run.d63.LOCKED, row], atol=1e-12)
        reason = run.d66.unread(table)
        assert second.no_reading(label, hits) == (reason and ("cannot trade" if "move" in reason else "too few deals"))
        own = second.deals(rng, label, hits, 50)
        assert (own[0].argmax(axis=1) == label).all()
        for size in np.unique(hits):
            assert (own[:, hits == size].sum(axis=1) == own[0, hits == size].sum(axis=0)).all()
        reasons.add(reason)
    assert len(reasons) == 3
