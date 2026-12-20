"""In-draw floor, share arithmetic and label rules of results/h21/h27-three-seed-metric-admission/run.py."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-metric-admission/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_metric_admission", SCRIPT)
d32 = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_metric_admission"] = d32
spec.loader.exec_module(d32)


def synthetic(seed=3, units=4, routes=90):
    rng = np.random.default_rng(seed)
    gaps = rng.random((units, routes)) < 0.3
    weights = rng.integers(0, 3, routes).astype(float)
    return gaps, weights


def test_in_draw_floor_equals_weighted_floor_at_equal_weights():
    gaps, weights = synthetic()
    means = d32.inner_unit_means(gaps, weights, np.random.default_rng((1, 7)))
    j_ra10 = d32.METRICS.index("J-RA10")
    mine = max(m[j_ra10].mean() for m in means.values())
    assert mine == pytest.approx(d32.frc.weighted_floor(gaps, weights, np.random.default_rng((1, 7))), abs=1e-12)


def test_in_draw_floor_drops_absent_routes_and_sizes_follow_present_count():
    gaps, weights = synthetic()
    means = d32.inner_unit_means(gaps, weights, np.random.default_rng((1, 2)))
    assert sorted(means) == d32.floor_sizes(int((weights > 0).sum()))[0]
    assert all(m.shape == (len(d32.METRICS), gaps.shape[0]) for m in means.values())


def test_dice_never_below_jaccard_and_top10_never_below_rank_average():
    gaps, weights = synthetic(seed=5)
    for m in d32.inner_unit_means(gaps, weights, np.random.default_rng((1, 1))).values():
        for h in d32.mas.HORIZONS:
            assert np.all(m[d32.METRICS.index(f"D-{h}")] >= m[d32.METRICS.index(f"J-{h}")] - 1e-12)
        assert np.all(m[d32.METRICS.index("J-T10")] >= m[d32.METRICS.index("J-RA10")] - 1e-12)


@pytest.mark.parametrize("shares, expected", [
    ([0.57, 0.2, 0.23], "dominant"), ([0.5, 0.5, 0.0], "dominant"), ([0.45, 0.3, 0.25], "largest"),
    ([0.3, 0.4, 0.3], "minor"),
])
def test_pedestrians_share_label(shares, expected):
    assert d32.share_label(np.array(shares), 0) == expected


@pytest.mark.parametrize("ratio, expected", [(2.78, "held"), (1.7, "held"), (1.69, "between"), (1.2, "fell"),
                                              (0.9, "fell")])
def test_ratio_level_uses_the_h27_bars(ratio, expected):
    assert d32.ratio_level(ratio) == expected


@pytest.mark.parametrize("count, total, expected", [(0, 120, "never"), (10, 120, "minority"), (60, 120, "majority"),
                                                     (119, 120, "majority"), (120, 120, "all")])
def test_share_class(count, total, expected):
    assert d32.share_class(count, total) == expected


def test_defined_summary_leaves_out_undefined_draws_and_counts_them():
    values = np.array([2.0, 1.0, np.nan, 3.0, 2.0])
    out = d32.defined_summary(values)
    assert out == {**d32.frc.summary(np.array([2.0, 1.0, 3.0, 2.0])), "undefined_draws": 1}
    assert d32.defined_summary(np.array([1.0, 2.0, 3.0]))["undefined_draws"] == 0
    assert np.isnan(d32.ratio_draws(np.array([0.0, 1.0]), np.array([0.0, 2.0]))[0])


def test_near_zero_edge_band():
    assert d32.near_zero([-0.0015, 0.2]) and d32.near_zero([0.002, 0.1])
    assert not d32.near_zero([-0.05, 0.1])


def cells_with(leads):
    out = {}
    for cell in d32.mas.itertools.product(d32.mas.ADMISSIONS, d32.mas.WEIGHTINGS, d32.METRICS):
        k = d32.key(cell)
        lead = leads.get(k, 0.05)
        out[k] = {d32.THREE: None if lead is None else {"lead": lead, "near_tie": abs(lead) <= d32.SCORE_EDGE}}
    return out


def test_reading_1_labels():
    assert d32.reading_1(cells_with({}))["label"] == "holds everywhere"
    assert d32.reading_1(cells_with({"A3/W1/D-T5": -0.01}))["label"] == "holds in the slices"
    failing = d32.reading_1(cells_with({"A0/W2/J-RA10": 0.0, "A4/W0/J-RA10": None}))
    assert failing["label"] == "fails in a slice" and failing["slice_cells_not_above"] == ["A0/W2/J-RA10"]
    assert failing["near_ties"] == ["A0/W2/J-RA10"] and failing["slice_cells"] == 14


def gap(point, low, high):
    return {"m23": {"point": point, "interval": [low, high],
                    "label": d32.robust.label([low, high], 0, d32.RATIO_EDGE)},
            **{r: {"point": 0.1, "interval": [-1, 1], "label": "includes"} for r in d32.RATIO_ROWS if r != "m23"}}


def gap_cells(override):
    out = {}
    for cell in d32.mas.itertools.product(d32.mas.ADMISSIONS, d32.mas.WEIGHTINGS, d32.METRICS):
        k = d32.key(cell)
        out[k] = {"gaps": override.get(k, gap(0.67, -0.21, 1.38))}
    return out


def test_reading_4_labels():
    assert d32.reading_4(gap_cells({}))["label"] == "robust"
    assert d32.reading_4(gap_cells({"A0/W1/J-RA10": gap(0.5, -0.015, 1.2)}))["label"] == "robust up to edge"
    out = d32.reading_4(gap_cells({"A2/W0/J-RA10": gap(-0.1, -0.9, 0.5), "A0/W0/D-T5": gap(0.9, 0.1, 1.5)}))
    assert out["label"] == "not robust"
    assert out["sign_changes"] == ["A2/W0/J-RA10"] and out["separates"] == ["A0/W0/D-T5"]


def ped_cells(labels):
    out = {}
    for cell in d32.SLICE_CELLS + [d32.BASE]:
        k = d32.key(cell)
        out[k] = {d32.THREE: {"pedestrians": {"label": labels.get(k, "dominant")}, "m23_level": "held"}}
    return out


def test_pedestrians_factor_reading():
    assert d32.factor_pedestrians(ped_cells({"A2/W0/J-RA10": "absent"}), "a")["label"] == "kept"
    assert d32.factor_pedestrians(ped_cells({"A0/W1/J-RA10": "largest"}), "b")["label"] == "weakened"
    lost = d32.factor_pedestrians(ped_cells({"A0/W1/J-RA10": "largest", "A0/W2/J-RA10": "minor"}), "b")
    assert lost["label"] == "lost"
