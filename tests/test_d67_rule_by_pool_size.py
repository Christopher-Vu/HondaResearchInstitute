"""D67 (results/h21/d67-rule-by-pool-size): the made-up pools are what the plan says, no data file but the manifest is opened, the rule has no
favourite between two rows of one shape, and the plan's words are read at its own limits."""
import importlib.util
import subprocess
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import binomtest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d67-rule-by-pool-size/run.py"
spec = importlib.util.spec_from_file_location("d67_rule_by_pool_size_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
spec = importlib.util.spec_from_file_location("d67_rule_by_pool_size_second", RUN.with_name("second.py"))
second = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = second
spec.loader.exec_module(second)


@pytest.mark.parametrize("shape", [*(shape for shape, *_ in run.GATE.values()), run.GRID[1], run.GRID[5], run.GRID[8]])
def test_a_pool_has_the_published_totals(shape):
    units, behind, failing, seeds, size = (*shape, 1)[:5]
    model, drawn = run.made_up_pool(np.random.default_rng(67), *shape)
    assert len(model.routes) == 200 * seeds * size == len(set(model.ids))
    assert sum(r["failed"] for r in model.routes) == failing and len(set(drawn)) == units and run.views.CEILING_CONTROL not in drawn
    pairs = [{r["pair"] for r in model.routes if r["id"] in model.failing_slice(unit)} for unit in drawn]
    assert sum(map(len, pairs)) == behind and min(map(len, pairs)) >= (3 if seeds == 2 else 2)
    assert min(len(model.failing_slice(unit)) for unit in drawn) >= 5


@pytest.mark.parametrize("shape", [run.GRID[0], run.GRID[3], run.GRID[8], *(shape for shape, *_ in run.GATE.values())])
def test_peels_make_the_wasted_places(shape):
    model, _ = run.made_up_pool(np.random.default_rng(1), *shape)
    for peels, wasted in enumerate((0, 1, 3, 4)):
        for routes in (False, True):
            rival = run.rival_list(model, np.random.default_rng(peels), 0, routes, peels)
            assert len(rival) == 10 and len(run.d62.tidy(rival, *run.d62.RULES[run.d62.MAIN])) == 10 - wasted


def test_lists_that_follow_routes_are_as_close_as_the_plan_says():
    together = defaultdict(list)
    for seed in range(20):
        rng = np.random.default_rng([2, seed])
        model, _ = run.made_up_pool(rng, *run.GRID[0])
        captions, rival = run.both_lists(model, rng, run.COLUMNS["C"])
        pair = {r["id"]: r["pair"] for r in model.routes if r["failed"]}
        for row, groups in (("captions", captions[0]), ("rival", rival[:2])):
            place = {route: n for n, group in enumerate(groups) for route in group}
            for a, b in combinations(pair, 2):
                together[row, pair[a] == pair[b]].append(place[a] == place[b])
    share = {key: np.mean(found) for key, found in together.items()}
    assert 0.41 <= share["captions", True] <= 0.48 and 0.12 <= share["captions", False] <= 0.16
    assert 0.70 <= share["rival", True] <= 0.80 and 0.50 <= share["rival", False] <= 0.59


def test_the_manifest_is_the_only_data_file_opened():
    watch = """
import runpy, sys
opened = set()
sys.addaudithook(lambda event, args: opened.add(str(args[0])) if event == "open" else None)
run = runpy.run_path(sys.argv[1], run_name="watched")
run["one_try"](4, 0), run["dial_lead"](3, 0, 0)
run["line_1"].__globals__["GATE_TRIES"] = 2
run["line_1"](3, 0, 0), run["line_2"](3, 0, 0)
print(*sorted(path for path in opened if path.startswith(sys.argv[2]) and not path.endswith((".py", ".pyc"))
              and ".pyc." not in path), sep="\\n")
"""
    out = subprocess.run([sys.executable, "-c", watch, str(RUN), str(REPO)], capture_output=True, text=True, check=True, cwd=REPO)
    assert out.stdout.split() == [str(REPO / "configs/rollout/f2d-test-simlingo.manifest.json")]


def test_the_rule_has_no_favourite_between_two_rows_of_one_shape():
    words = []
    for seed in range(200):
        rng = np.random.default_rng([3, seed])
        model, units = run.made_up_pool(rng, *run.GATE["H29"][0])
        first, second = (run.caption_row(model, rng, 0, False) for _ in range(2))
        words.append(run.d62.lead_word(run.read.lead(run.read.weighted(model), first, second, units)["interval"]))
    above, below = words.count("above 0"), words.count("below 0")
    assert max(above, below) <= 20 and (not above + below or binomtest(above, above + below).pvalue > 0.01)


def test_the_words_at_the_plans_limits():
    assert [run.fair(count) for count in (45, 46, 75, 76)] == ["fair enough", "in between", "in between", "not fair"]
    good, middle, bad = ({**dict.fromkeys("ABCD", "fair enough"), "B": word} for word in ("fair enough", "in between", "not fair"))
    assert run.more_routes([bad, bad, good, good]) == "size mends it"
    assert run.more_routes([good, good, good, bad]) == "size does not mend it"
    assert run.more_routes([good, middle, middle, good]) == "nothing to mend"
    assert run.more_routes([bad, good, middle, good]) == run.more_routes([good, bad, good, good]) == "cannot tell"
    assert run.clean_list([good, bad]) == "a clean list mends it" and run.clean_list([good, middle]) == "nothing to mend"
    assert run.clean_list([bad, {**good, "C": "not fair"}]) == "a clean list does not mend it"
    assert run.clean_list([bad, {**good, "A": "in between"}]) == "cannot tell"
    assert run.alike({"a": [1, 2, 3], "b": [4, 5, 6], "c": [4, 5, 6], "H29": [7, 8, 9]}, {"a": 2, "b": 5, "c": 50, "H29": 8}) == "alike"
    assert run.alike({"a": [1, 2, 3], "b": [4, 5, 6], "c": [7, 8, 9], "H29": [7, 8, 9]}, {"a": 2, "b": 5, "c": 8, "H29": 8}) == "not alike"
    assert run.leaks({"no_reading": 0, **{c: {"matched_yes": 60} for c in "ABCD"}})
    assert not run.leaks({"no_reading": 0, **{c: {"matched_yes": 40} for c in "ABCD"}})


@pytest.mark.parametrize("row", [4, 8])
def test_the_second_part_keeps_the_first_parts_pools_and_lists(row):
    before, after = run.one_try(row, 1), second.one_try(row, 1)
    for column, old in second.OLD.items():
        assert after[column]["words"][0] == before[old]["word"] and after[column]["lead"] == before[old]["lead"]


def test_the_two_parts_are_taken_off_the_interval():
    """The words are read on the moved interval, and the shift is the distance from the lead to the middle of the draws."""
    tries = [second.one_try(9, attempt) for attempt in range(6)]
    for cell in (cell for found in tries for cell in found.values()):
        low, high = cell["interval"]
        for word, moved in zip(cell["words"], (0, cell["shift"], cell["shift"] + cell["chance"])):
            assert word == ("above 0" if low - moved > 0 else "below 0" if high - moved < 0 else "includes 0")
    assert low < cell["lead"] + cell["shift"] < high


def test_the_second_parts_words():
    cells = {column: {count: [0, 0] for count in second.COUNTS} for column in second.COLUMNS}
    found = {str(row): {column: dict(cell) for column, cell in cells.items()} for row in range(len(second.SHAPES))}
    assert second.cause(found) == "the two parts explain it" and second.by_size(found, range(4), ["routes 1"]) == "nothing to mend"
    found["0"]["routes 1"]["as it is"], found["12"]["nothing 2"]["without both"] = [76, 0], [0, 76]
    assert second.by_size(found, range(4), ["routes 1"]) == "size mends it" and second.cause(found) == "the two parts do not explain it"
