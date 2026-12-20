"""Per-axis supply and the reading labels of results/h21/h27-three-seed-unit-size/run.py (D36)."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-three-seed-unit-size/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_unit_size", SCRIPT)
d36 = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_unit_size"] = d36
spec.loader.exec_module(d36)
sv = d36.sv


def test_supply_by_hand():
    """Axes score 0.2, 0.5, 0.5, 0.1 on one unit: axis 1 holds rank 1, axis 2 ranks 2 to 10 (axis 3 ties, later)."""
    jac = np.array([0.2, 0.5, 0.5, 0.1])[:, None, None]
    who, best = d36.running(jac)
    assert who[:, 0, 0].tolist() == [0] + [1] * 9
    credited = d36.supply(jac)
    assert credited["rank_averaged"][:, 0, 0] == pytest.approx([0.02, 0.45, 0.0, 0.0])
    assert credited["top10"][:, 0, 0] == pytest.approx([0.0, 0.5, 0.0, 0.0])


def test_supply_sums_to_scorer_on_random_axes_and_padding():
    rng = np.random.default_rng(4)
    gaps = rng.random((3, 60)) < 0.2
    weights = rng.integers(0, 3, (5, 60)).astype(float)
    for n in (1, 4, 10):
        axes = rng.random((n, 60)) < 0.3
        jac = sv.weighted_jaccard(axes, gaps, weights)
        scorer = sv.run_unit_scores(axes, gaps, weights)
        credited = d36.supply(jac)
        for metric in d36.METRICS:
            assert credited[metric].sum(axis=0) == pytest.approx(scorer[metric], abs=1e-12)


def test_share_label():
    assert d36.share_label("a", {"a": 0.6, "b": 0.3, "c": 0.1}) == "majority"
    assert d36.share_label("a", {"a": 0.4, "b": 0.3, "c": 0.3}) == "largest"
    assert d36.share_label("a", {"a": 0.3, "b": 0.4, "c": 0.3}) == "minor"
    assert d36.share_label("a", {"a": 0.5, "b": 0.5}) == "minor"          # a tie is not larger
    assert d36.share_label("a", {"a": 1.2, "b": -0.2}) == "majority"      # signed shares


def test_compare_and_answer():
    assert d36.compare("majority", "majority") == "agrees"
    assert d36.compare("majority", "largest") == "differs"
    assert d36.compare("majority", "majority", same_sign=False) == "no reading"
    assert d36.answer({"U_score": "agrees", "A": "agrees"}) == "as on H21b"
    assert d36.answer({"U_score": "agrees", "A": "differs"}) == "differs: A"


def test_classes_split_origin_and_size():
    origins = [{"origin": "m15-source"}, {"origin": "both"}, {"origin": "route-L8"}, {"origin": "route-L8"}]
    sizes = np.array([4, 9, 5, 38])
    assert d36.classes(origins, sizes) == ["m15-source small", "m15-source larger", "route-L8 small", "route-L8 larger"]
