"""D53 (results/h21/d53-h28-run-count): the gate, one grouping run's point scores by hand on plain sets, and the median rule."""
import importlib.util
import itertools
import json
import statistics
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d53-h28-run-count/run.py"
spec = importlib.util.spec_from_file_location("d53_h28_run_count_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

HAND_RUN = 5  # 9 groups, so the scorer's padding to 10 is exercised


@pytest.fixture(scope="module")
def loaded():
    if not (REPO / "results/savio/f2d-h27/res-s27-31all/routes.jsonl").exists():
        pytest.skip("H28 dev data not present")
    model, runs, units = run.d52.load_pool()
    weights = run.h27.build_pool({"h28": model}, run.DRAWS, run.SEED).weights["h28"]
    scored = run.score_rows(model, runs, units, weights)
    return model, runs, units, weights, scored, run.subset_cells(scored)


def test_gate_passes(loaded):
    checked = run.gate(*loaded)
    assert checked["largest_difference"] <= run.TOL
    assert checked["row_score_against_scorer"] <= run.ROW_TOL
    assert round(checked["lead"], 4) == 0.0208
    assert checked["values_checked"] == 3 * 4


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def kept_groups(groups: list, ids: set) -> list:
    kept = []
    for axis in groups:
        group = {r for r in axis if r in ids}
        if group not in kept:
            kept.append(group)
        if len(kept) == 10:
            break
    return kept


def rank_averaged(groups: list, unit: set) -> float:
    best, total = 0.0, 0.0
    for k in range(10):
        if k < len(groups):
            best = max(best, jaccard(groups[k], unit))
        total += best
    return total / 10


def top10(groups: list, unit: set) -> float:
    return max((jaccard(g, unit) for g in groups), default=0.0)


def test_one_run_by_hand(loaded):
    model, runs, units, *_, cells = loaded
    ids = set(model.ids)
    unit_sets = [{r["id"] for r in model.routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]}
                 for u in units]
    caption = json.loads(run.CAPTION_FILE.read_text())["H25_caption_cluster"][HAND_RUN]["axes"]
    assert len(caption) == 9
    for metric, score in (("rank_averaged", rank_averaged), ("top10", top10)):
        rows = {"caption": caption, **{rival: runs[rival][0] for rival in run.RIVALS}}
        hand = {row: statistics.mean(score(kept_groups(groups, ids), u) for u in unit_sets) for row, groups in rows.items()}
        cell = cells[metric][str(HAND_RUN)]
        assert cell["caption"] == pytest.approx(hand["caption"], abs=1e-12)
        for rival in run.RIVALS:
            assert cell["minus"][rival]["delta"] == pytest.approx(hand["caption"] - hand[rival], abs=1e-12)


def test_median_rule_at_the_point(loaded):
    """Even sizes take the mean of the two middle runs; every leave-one-out point is the third or fourth of six."""
    *_, cells = loaded
    for metric in run.METRICS:
        single = {r: cells[metric][str(r)]["caption"] for r in run.RUN_IDS}
        ordered = sorted(single.values())
        for a, b in itertools.combinations(run.RUN_IDS, 2):
            assert cells[metric][run.key((a, b))]["caption"] == pytest.approx((single[a] + single[b]) / 2, abs=1e-12)
        assert cells[metric][run.key(run.ALL)]["caption"] == pytest.approx((ordered[2] + ordered[3]) / 2, abs=1e-12)
        for r in run.RUN_IDS:
            left = cells[metric][run.key(run.without(r))]["caption"]
            assert min(abs(left - ordered[2]), abs(left - ordered[3])) < 1e-12
