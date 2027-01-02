"""D82 (results/h21/d82-price-above-800): its reading gives D79's own price from D79's stored counts, its words are the plan's, and at 800 pairs
D79's two programs give the first tries of the run whose 1,000 tries equal D79's counts."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d82_price_above_800_run", REPO / "results/h21/d82-price-above-800/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d78, d77 = run.d78, run.d77


def stored_counts(listing: str, key: str) -> dict:
    found = run.stored_first()["forms"][listing][key]
    return {(seeds, 10): {int(pairs): six for pairs, six in found[d77.title((seeds, 10))].items()} for seeds in run.DESIGNS}


@pytest.mark.parametrize("listing, n", [(d78.ONE_CUT, 800), (d78.NESTED, None)])
def test_the_reading_gives_d79s_own_price_from_its_stored_counts(listing, n):
    first = run.n_and_mark(stored_counts(listing, "deciding_counts"), stored_counts(listing, "deciding_counts_moved"))
    at_800 = {name: cell for name, cell in run.stored_second().items() if name in run.names_of(run.CHECKED)}
    own = run.FORMS[listing]
    assert first["N"] == run.stored_first()["forms"][listing]["N"] == n
    assert run.n_and_mark(run.merged_second(at_800, own, "as it is"), run.merged_second(at_800, own, "moved"))["N"] == run.own_reading_of_second(at_800, own) == n


def test_the_783_of_six_seeds_is_at_the_line_and_nothing_else_at_800():
    """The mark asks if N changes when a count from 775 to 824 is read the other way. In D79 only the second program's 783 is such a count."""
    at_800 = {name: cell for name, cell in run.stored_second().items() if name in run.names_of(run.CHECKED)}
    nested = run.FORMS[d78.NESTED]
    assert run.n_and_mark(run.merged_second(at_800, nested, "as it is"), run.merged_second(at_800, nested, "moved"))[d78.AT_LINE]
    assert not run.n_and_mark(stored_counts(d78.NESTED, "deciding_counts"), stored_counts(d78.NESTED, "deciding_counts_moved"))[d78.AT_LINE]


def test_the_words_of_the_plan():
    assert run.word_of(1600, 1600, 1600) == "N = 1,600"
    assert run.word_of(None, None, 1600) == "no N up to 1,600"
    assert run.word_of(1600, None, 1600) == "the programs differ: N = 1,600 and none"


def test_800_pairs_run_first_and_the_counts_of_a_size_wait_for_its_plantings():
    stages = run.first_stages(run.NEW_SIZES)
    assert stages[0] == [part for seeds in run.DESIGNS for part in d78.plant_parts(seeds, 1000)]
    assert set(d78.count_parts(1, 1000)) <= set(stages[1]) and set(d78.plant_parts(1, 1200)) <= set(stages[1])
    assert run.first_stages((run.CHECKED,))[1] == [part for seeds in run.DESIGNS for part in d78.count_parts(seeds, run.CHECKED)]


@pytest.mark.skipif(not run.RESULTS.exists(), reason="no counts yet")
@pytest.mark.parametrize("seeds", run.DESIGNS)
def test_the_first_two_tries_at_800_pairs_come_back_in_both_programs(seeds):
    kept, name = json.loads(run.RESULTS.read_text())["kept_tries"], f"{seeds}|{run.CHECKED}"
    stored = run.stored_first()["sizes"][d77.title((seeds, 10), run.CHECKED)]["cells"]
    cells = run.first.d78s_cells(d78.price_cells(run.first.ANY_CURVES, side_line=False), stored)
    mine = [d78.one_try(run.first.price_place(seeds, run.CHECKED), cells, attempt)["leads"] for attempt in range(2)]
    np.testing.assert_allclose(mine, kept[f"first {name}"], rtol=0, atol=1e-12)
    links = run.second.d78.all_links(run.second.cells()[name][1], np.array(run.stored_second()[name]["curves"]))
    theirs = [run.second.one_try(name, links, number)[0] for number in range(2)]
    np.testing.assert_allclose(theirs, kept[f"second {name}"], rtol=0, atol=1e-12)
