"""D28's scorer on cases small enough to compute by hand (results/h21/d27-repro/score.py)."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results" / "h21" / "d27-repro" / "score.py"
spec = importlib.util.spec_from_file_location("d27_repro_score", SCRIPT)
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def test_row_score_by_hand():
    # Routes a b c d. Axes {a, b} then {c}; unit {b, c}. Jaccard 1/3 then 1/2.
    axes = np.array([[1, 1, 0, 0], [0, 0, 1, 0]], dtype=bool)
    unit = np.array([[0, 1, 1, 0]], dtype=bool)
    rank, top = score.row_scores(axes, unit, np.ones((1, 4)))
    # k = 1 sees 1/3; k = 2..10 see 1/2 (two axes only, so k > 2 keeps all of them).
    assert rank[0, 0] == pytest.approx((1 / 3 + 9 * 0.5) / 10)
    assert top[0, 0] == pytest.approx(0.5)


def test_row_score_weights_count_a_route_per_draw():
    # b's pair drawn twice: {a, b} vs {b, c} is 2 / 4, {c} vs {b, c} is 1 / 3.
    axes = np.array([[1, 1, 0, 0], [0, 0, 1, 0]], dtype=bool)
    unit = np.array([[0, 1, 1, 0]], dtype=bool)
    rank, top = score.row_scores(axes, unit, np.array([[1.0, 2.0, 1.0, 1.0]]))
    assert rank[0, 0] == pytest.approx(0.5)
    assert top[0, 0] == pytest.approx(0.5)


def test_empty_with_empty_is_zero():
    axes = np.array([[1, 0]], dtype=bool)
    unit = np.array([[0, 1]], dtype=bool)
    rank, top = score.row_scores(axes, unit, np.array([[1.0, 0.0]]))
    assert rank[0, 0] == 0 and top[0, 0] == 0


def test_null_blocks_by_hand():
    # Ten failing routes in identity order, size 1: ten single-route axes; unit {3, 7}.
    unit = np.zeros((1, 10), dtype=bool)
    unit[0, [3, 7]] = True
    perms = np.arange(10)[None]
    rank, top = score.null_scores(np.ones(10), unit, perms, [1])[1]
    # Route 3 is the fourth axis: Jaccard 1 / 2 from k = 4 on, so 7 of 10 terms.
    assert rank[0, 0] == pytest.approx(0.35)
    assert top[0, 0] == pytest.approx(0.5)
    weights = np.ones(10)
    weights[3] = 2.0
    rank, top = score.null_scores(weights, unit, perms, [1])[1]
    # {3} against {3, 7} weighted: 2 / (2 + 3 - 2).
    assert rank[0, 0] == pytest.approx(7 * (2 / 3) / 10)
    assert top[0, 0] == pytest.approx(2 / 3)


def test_null_blocks_of_two():
    # Twenty routes, size 2: blocks {0,1}, {2,3}, ...; unit {3, 7} meets {2,3} and {6,7} at 1 / 3.
    unit = np.zeros((1, 20), dtype=bool)
    unit[0, [3, 7]] = True
    rank, top = score.null_scores(np.ones(20), unit, np.arange(20)[None], [2])[2]
    assert rank[0, 0] == pytest.approx(9 * (1 / 3) / 10)
    assert top[0, 0] == pytest.approx(1 / 3)


def test_floor_sizes():
    assert score.floor_sizes(188) == [1, 2, 3, 5, 8, 12, 16, 18]
    assert score.floor_sizes(174) == [1, 2, 3, 5, 8, 12, 16, 17]
    assert score.floor_sizes(160) == [1, 2, 3, 5, 8, 12, 16]
    assert score.floor_sizes(10) == [1]


def test_units_rule():
    counts = {
        "A": [5, 10, 3, 10],  # 0.5 against 0.3: admitted
        "B": [4, 10, 0, 10],  # four failing: not admitted
        "C": [6, 10, 4, 10],  # exactly 1.5 times: admitted
        "D": [6, 10, 5, 10],  # 1.2 times: not admitted
    }
    assert score.admitted(counts) == ["A", "C"]


def test_unit_counts_reads_slice_and_twins():
    manifest = [
        {"role": "pilot_slice", "practice_gaps": ["F2D_Wall"], "neighbourhood_of": []},
        {"role": "pilot_slice", "practice_gaps": ["F2D_Wall"], "neighbourhood_of": []},
        {"role": "pilot_neighbourhood", "practice_gaps": [], "neighbourhood_of": ["F2D_Wall"]},
        {"role": "pilot_neighbourhood", "practice_gaps": [], "neighbourhood_of": ["F2D_Wall"]},
    ]
    counts, slices = score.unit_counts(manifest, np.array([True, False, True, True]))
    assert counts == {"Wall": [1, 2, 2, 2]}
    assert slices["Wall"].tolist() == [True, False, False, False]


def test_first_distinct_axes_skips_repeats(tmp_path):
    path = tmp_path / "row.json"
    path.write_text(json.dumps({"axes": [{"rollouts": ["a", "b"]}, {"rollouts": ["b", "a"]}, {"rollouts": ["c"]}]}))
    assert score.first_distinct_axes(path, ["a", "b", "c"]).tolist() == [[True, True, False], [False, False, True]]


def test_label_band_is_inclusive():
    assert score.label(1.02, 2.0, 1.0, 0.02) == "edge"
    assert score.label(1.03, 2.0, 1.0, 0.02) == "above"
    assert score.label(-1.0, -0.03, 0.0, 0.02) == "below"
    assert score.label(-0.5, 0.5, 0.0, 0.02) == "includes"
