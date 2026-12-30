"""D78: the second program lists a tree, links two rows and reads every word as the first one does, on made-up input, and the stored counts of both agree by the plan's rule."""
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[1] / "results/h21/d78-captions-against-a-tree"


def load(name):
    spec = importlib.util.spec_from_file_location(f"d78_both_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


run, second = load("run"), load("second")
run.d63.interval, second.exact = lru_cache(None)(run.d63.interval), lru_cache(None)(second.exact)  # the same exact intervals, each worked out once
STORED = {name: json.loads((FOLDER / f"{name}.json").read_text()) for name in ("results", "second")}


@pytest.mark.parametrize("place, shape", list(enumerate(second.SHAPES)))
def test_both_programs_list_the_same_nested_groups(place, shape):
    sizes = run.d77.stored()[run.d77.LABELS[place]]["tree"]
    for number in range(40):
        rng = np.random.default_rng([7820, place, number])
        groups = rng.choice(10, size=rng.integers(12, 60), p=np.array(sizes) / sum(sizes))
        count, first = np.bincount(groups, minlength=10), [int(np.flatnonzero(groups == n)[0]) if (groups == n).any() else np.inf for n in range(10)]
        mine = [np.flatnonzero(np.isin(groups, parts)).tolist() for parts in second.nested_parts(count, first, shape)]
        assert mine == [one.tolist() for one in run.nested_groups(groups, run.cuts_by_sizes()[sizes])]


def test_both_programs_give_the_same_links():
    kinds = set()
    for number in range(300):
        rng = np.random.default_rng([7821, number])
        curves = np.cumsum(rng.normal(0.01, 0.01, (3, 11)), axis=1) + rng.uniform(0, 0.05, (3, 1))
        for form, strength, goal in ((f, s, g) for f in range(2) for s in range(3) for g in run.LEADS):
            cell = run.with_lead(curves, form, strength, goal, 0)
            links = second.links_for(curves[0], curves[1 + form], run.KNOWN[strength], goal)
            assert (links is not None) == cell.reachable and (links is None or links == pytest.approx((cell.first, cell.second)))
            kinds.add((cell.raised, cell.reachable))
    assert len(kinds) == 4


def test_both_programs_read_the_same_words():
    seen = set()
    for tries in (1000, 2000):
        for captions, tree in ((int(share * tries), int(other * tries)) for share in (0, 0.01, 0.03, 0.036, 0.06, 0.09, 0.12, 0.3) for other in (0, 0.012, 0.033, 0.05, 0.1, 0.5, 0.65, 0.9) if share + other <= 1):
            for a, b in ((captions, tree), (tree, captions)):
                seen |= {run.knowledge_word(a, b, tries), run.finding_word(a, tries), run.fairness_of_both({"captions": a, "tree": b}, tries)}
                assert run.knowledge_word(a, b, tries) == second.knowledge_word(a, b, tries) and run.finding_word(a, tries) == second.find_word(a, tries)
                assert run.fairness_of_both({"captions": a, "tree": b}, tries) == second.same_score_words({"tries": tries, "moved": {"captions": a, "tree": b}})[0]
                assert run.leans({"captions": a, "tree": b}) == second.leans({"moved": {"captions": a, "tree": b}}, "moved")
                assert run.knowledge_at_the_line(a, b, tries) == second.knowledge_at_the_line(a, b, tries)
                assert all(run.unlike_the_real_winners(a, tries, real) == second.unlike_real(a, tries, real) for real in (17, 96))
    assert len(seen) == 10, "`in between` belongs to two kinds of word"
    assert all(run.price_word(pairs) == second.price_word(pairs) for pairs in (*run.SIZES[1], None))


def test_the_stored_counts_of_both_programs_agree_by_the_plans_rule():
    both = second.both_programs(STORED["results"], STORED["second"])
    assert len(both) == 477 and all(a["reachable"] == ("links" in b) for _, _, a, b in both)
    counts = second.paired_counts(both)
    apart = [row for row in counts if not second.d77.overlap(*row[4:])]
    assert len(counts) == 4095 and len(apart) == 10 and counts[0][0] > 0.05 / len(counts), "luck alone gives about 1 in 200 pairs of intervals that do not overlap"
    assert not {row[3] for row in apart} & {"named captions", "named captions, moved", "clean"}, "no price and no word of question 2 hangs on one of them"
    assert second.paired_exaggerations(both)[0][0] < 4
    assert max(second.price_of(STORED["second"]["cells"], second.NESTED, seeds) for seeds in second.GRID) == 560 and STORED["results"]["question_1"]["forms"]["nested list"]["N"] == 400


def test_the_words_that_only_one_program_reads_are_at_the_line():
    different = {tuple(row[:4]): row[4:] for row in second.paired_words(STORED["results"], STORED["second"]) if row[4] != row[5]}
    price = different.pop(("price", second.ONE_CUT, "", "price"))
    assert price == (run.DEARER, run.BETWEEN) and STORED["results"]["question_1"]["forms"]["one cut"]["at_the_line"]
    assert different.pop(("1 seeds, 10 types, 320 pairs", second.NESTED, 0.3, "matched shuffle")) == ("in between", "not fair")
    assert different.pop(("H29", second.NESTED, 0.0, "marks")) == ([run.HANGS, run.LEANS], [run.LEANS])
    assert {key[:2] for key in different if key[3] == "leans"} == {("P2", second.ONE_CUT), ("H29", second.ONE_CUT)}
    leads = {key: words for key, words in different.items() if key[3] != "leans"}
    assert len(leads) == 6 and all(key[3].startswith("lead") and run.AT_LINE in words for key, words in leads.items())
