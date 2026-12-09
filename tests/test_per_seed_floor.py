"""The decision rule of results/h21/per-seed-floor/run.py, as fixed in its protocol."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/per-seed-floor/run.py"
spec = importlib.util.spec_from_file_location("per_seed_floor", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["per_seed_floor"] = run
spec.loader.exec_module(run)


def test_unusual_means_below_the_lowest_in_sample_lower_end():
    lower_ends = [1.2, 0.9, 1.1]
    assert run.classify({27: 0.8, 28: 0.85}, lower_ends) == {"bar": 0.9, "below": [27, 28], "reading": "both unusual"}
    assert run.classify({27: 0.8, 28: 1.0}, lower_ends)["reading"] == "one unusual: seed 27"
    assert run.classify({27: 1.0, 28: 0.95}, lower_ends)["reading"] == "neither unusual"


def test_a_point_equal_to_the_bar_is_not_unusual():
    assert run.classify({27: 0.9, 28: 0.9}, [0.9, 1.0, 1.1])["below"] == []


def test_an_undefined_bar_is_an_error_not_a_reading():
    with pytest.raises(ValueError):
        run.classify({27: 0.8, 28: 0.8}, [float("nan"), 1.0, 1.1])


def test_undefined_draws_are_counted_and_left_out():
    out = run.summary(np.array([2.0, float("nan"), 1.0, 3.0]))
    assert out["undefined_draws"] == 1 and out["median"] == 2.0 and out["point"] == 2.0
