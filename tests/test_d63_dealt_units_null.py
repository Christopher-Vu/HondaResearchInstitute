"""D63 (results/h21/d63-dealt-units-null): the gate, one dealt try recounted from plain sets, what each deal keeps, the share's formula and
its fixed words, the calibration's made-up lists, and the output for a pool that is not stored here."""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
import pytest

RUN = Path(__file__).resolve().parents[1] / "results/h21/d63-dealt-units-null/run.py"
spec = importlib.util.spec_from_file_location("d63_dealt_units_null_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
views, d62 = run.views, run.d62


def needs(key: str):
    present = (d62.POOLS[key]["res"] / "routes.jsonl").exists() and d62.POOLS[key]["axes"].exists()
    return pytest.param(key, marks=pytest.mark.skipif(not present, reason=f"{key}: dev data not present"))


@pytest.fixture(scope="module", params=[needs(key) for key in d62.POOLS])
def pool(request):
    return d62.Pool(request.param)


@pytest.fixture(scope="module")
def table(pool):
    return run.Table(pool.model, pool.runs, pool.units["primary"])


def toy(routes: list[tuple], units=("A", "B"), runs=None):
    """(id, pair, type, failed) per route, all with the unseen situation."""
    model = views.Model("toy", [{"id": i, "pair": p, "practice_gaps": [t], "failed": f, "role": "pilot_slice"} for i, p, t, f in routes])
    return run.Table(model, runs or {"caption": [[["1"]]]}, list(units))


def test_the_real_units_score_as_committed(pool, table):
    stored = pool.scores(d62.STORED)
    assert d62.gate(pool, stored)["largest_difference"] <= run.TOL
    assert run.gate_real_units(table, stored) <= run.TOL


@pytest.mark.parametrize("key", [needs(key) for key in run.REHEARSED])
def test_line_2_of_the_rehearsal_check_is_reproduced(key):
    pool = d62.Pool(key)
    found = run.gate_rehearsal(pool, run.Table(pool.model, pool.runs, pool.units["primary"]))
    assert found["printed_lines_equal"] and found["largest_difference"] <= run.TOL


def by_hand(pool, runs: list, units: list[set]) -> tuple[float, float]:
    """Plain sets, no shared code: the locked score and top-10 of one row on these units."""
    ids, locked, top = {r["id"] for r in pool.model.routes}, [], []
    for stored in runs:
        places: list[set] = []
        for group in stored:
            group = set(group) & ids
            if group not in places and len(places) < 10:
                places.append(group)
        overlaps = [[len(g & unit) / len(g | unit) for g in places] for unit in units]
        locked.append(sum(sum(max(o[:k + 1]) for k in range(10)) / 10 for o in overlaps) / len(units))
        top.append(sum(map(max, overlaps)) / len(units))
    return median(locked), median(top)


@pytest.mark.parametrize("kind", [run.MAIN, run.MATCHED, run.WIDE])
def test_one_try_by_hand(pool, table, kind):
    dealt = table.deal(kind, 3, np.random.default_rng(63))
    scores = table.scores(dealt)
    unit_of = dict(zip(table.pairs, dealt[2]))
    units = [{r["id"] for r in pool.model.routes if r["failed"] and r["role"] == "pilot_slice" and unit_of[views.pair_key(r)] == u}
             for u in range(len(table.units))]
    for row, runs in pool.runs.items():
        assert by_hand(pool, runs, units) == pytest.approx([scores[m, row][2] for m in run.METRICS], abs=1e-12)


def test_what_each_deal_keeps(table):
    drives = np.bincount(table.card, minlength=len(table.pairs))[:len(table.pairs)]
    real, outside = Counter(table.labels), table.labels == run.NO_UNIT
    per_unit = [drives[table.labels == u].sum() for u in range(len(table.units))]
    for kind in (run.MAIN, run.MATCHED, run.WIDE):
        dealt = table.deal(kind, 50, np.random.default_rng(1))
        assert all(Counter(row) == real for row in dealt)  # every unit keeps its number of pairs
        assert len({tuple(row) for row in dealt}) > 40
        assert all(np.array_equal(row == run.NO_UNIT, outside) for row in dealt) == (kind != run.WIDE)
        same_drives = [[drives[row == u].sum() for u in range(len(table.units))] == per_unit for row in dealt]
        assert all(same_drives) if kind == run.MATCHED else not all(same_drives)


def test_a_pair_in_two_units_stops_the_run():
    with pytest.raises(run.GateFailed) as stopped:
        toy([("1", "p1", "A", True), ("2", "p1-s2", "B", True)])
    assert "p1" not in str(stopped.value)
    table = toy([("1", "p1", "A", True), ("2", "p1-s2", "B", False), ("3", "p2", "C", True), ("4", "p3", "B", True)])
    assert table.pairs == ["p1", "p2", "p3"] and table.labels.tolist() == [0, run.NO_UNIT, 1]


def test_the_share_counts_ties_and_adds_one():
    null = np.array([0.1, 0.2, 0.3, 0.3 + 1e-14, 0.4])
    assert run.shares(null, [0.3, 0.41, 0.0]).tolist() == [4 / 6, 1 / 6, 1.0]
    found = run.beside(null, 0.4)
    assert (found["at_or_above"], found["share"], found["dealt_highest"]) == (1, 2 / 6, 0.4)


def test_words():
    assert [run.word(s) for s in (0.0001, 0.05, 0.0501)] == [run.ABOVE, run.ABOVE, run.NOT_ABOVE]
    assert [run.rate_word(r) for r in (0.039, 0.04, 0.06, 0.061)] == ["too few", "about right", "about right", "too many"]


def test_shares_of_fair_draws_are_calibrated():
    rng = np.random.default_rng(0)
    assert run.rate(run.shares(rng.normal(size=10_000), rng.normal(size=10_000)))["word"] == "about right"


def test_made_up_lists_follow_routes_and_not_types():
    """The captions keep the drives of a pair together, and the rival's infraction kind agrees within a pair about 0.70 of the time."""
    pool = d62.Pool("s27_28")
    alike = views.Model("toy", [{**r, "pair": views.pair_key(r)} for r in pool.model.routes])
    lists = run.route_lists(alike, np.random.default_rng(5))
    pair = {r["id"]: r["pair"] for r in alike.routes}
    assert len(lists["captions"]) == 6 and len(lists["rival"]) == 1
    for groups in lists["captions"]:
        homes = Counter(p for group in groups for p in {pair[route] for route in group})
        assert sum(n > 1 for n in homes.values()) <= len(groups)  # only a pair at a cut can sit in two groups
    p = run.KIND_FROM_PAIR
    assert p ** 2 + (1 - p ** 2) / 3 == pytest.approx(0.70, abs=0.005)


def test_another_pool_prints_the_same_cells_and_no_name():
    here = d62.POOLS["s27_28"]
    rows = {row: here["axes"] / f"{stem}.json" for row, stem in d62.STEMS.items()}
    text = run.another_pool(here["res"] / "manifest.json", here["res"] / "routes.jsonl", None, rows, tries=200)
    lead = json.loads(here["read"].read_text())["scores"]["rows"]["m23"]["minus_B3_behaviour"]["delta"]
    assert f"| this pool | m23 | {lead:+.3f} |" in text and "units 7, failing pairs behind them 37" in text
    assert "cannot move to another unit: 0" in text
    assert "F2D_" not in text and "f2d-" not in text


@pytest.mark.parametrize("key", [needs("s27_28")])
def test_another_pool_admits_units_before_it_drops_routes(key, tmp_path):
    """As the test pools were scored: a unit that the kept routes alone would no longer admit stays a unit."""
    here, model = d62.POOLS[key], d62.Pool(key).model
    failing = [r["id"] for r in model.routes if r["failed"] and "F2D_Animals" in r["practice_gaps"] and r["role"] == "pilot_slice"]
    kept = views.Model("kept", [r for r in model.routes if r["id"] not in failing[1:]])
    assert "F2D_Animals" in views.units_rule(model)["admitted"] and "F2D_Animals" not in views.units_rule(kept)["admitted"]
    keep = tmp_path / "keep.txt"
    keep.write_text("\n".join(kept.ids))
    text = run.another_pool(here["res"] / "manifest.json", here["res"] / "routes.jsonl", keep, {"m23": here["axes"] / "m23.json"}, tries=20)
    assert f"routes {len(kept.ids)}, " in text and "units 7, " in text


@pytest.mark.skipif(not (run.HERE / "results.json").exists(), reason="D63 has not run yet")
def test_the_stored_words_follow_from_the_stored_counts():
    stored = json.loads((run.HERE / "results.json").read_text())
    for p in stored["pools"].values():
        for c in p["cells"]:
            for kind, found in c["lead"].items():
                assert found["share"] == (found["at_or_above"] + 1) / (stored["tries"] + 1)
                assert c["words"][kind] == run.word(found["share"])
    assert stored["answers"][run.LOCKED]["B3_behaviour"]["cells"] == 18 and stored["answers"][run.LOCKED]["B3_infraction"]["cells"] == 8
