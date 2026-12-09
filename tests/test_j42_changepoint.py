import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "j42", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j42_changepoint.py")
j42 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j42)


def test_mean_shift_split_finds_planted_level_shift():
    rng = np.random.default_rng(0)
    y = rng.normal(scale=0.1, size=(50, 4))
    y[31:] += 2.0
    assert j42.mean_shift_split(y, 5) == 31


def test_local_jump_finds_short_late_event_that_the_global_split_misses():
    y = np.zeros((50, 1))
    y[:, 0] = np.linspace(0.0, 20.0, 50)  # steady drift
    y[44:, 0] += 3.0  # sharp event six frames from the end
    assert j42.local_jump(y, 5) == 44
    assert j42.mean_shift_split(y, 5) != 44


def test_windows_stay_inside_the_valid_frames():
    assert j42.placed_window(25, 50, 20, "centred") == (15, 35)
    assert j42.placed_window(3, 50, 20, "centred") == (0, 20)
    assert j42.placed_window(48, 50, 20, "centred") == (30, 50)
    assert j42.placed_window(10, 15, 20, "centred") == (0, 15)
    assert j42.placed_window(31, 50, 20, "after") == (31, 50)
