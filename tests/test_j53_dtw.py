import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j53_dtw.py"
SPEC = importlib.util.spec_from_file_location("j53_dtw", PATH)
j53 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j53)


def held_ramp(length: int, shift: int, hold: int) -> np.ndarray:
    """A 2-d ramp held flat for `hold` frames at each end, read from frame `shift` on."""
    z = np.concatenate([np.zeros(hold), np.linspace(0.0, 3.0, length + hold - 2 * hold), np.full(hold, 3.0)])
    return np.stack([z, -2 * z], axis=1)[shift:shift + length]


def test_identical_sequences_give_zero():
    x = np.random.default_rng(0).standard_normal((30, 4))
    d = j53.dtw_matrix([x, x.copy()], band=5)
    assert d[0, 1] == 0.0 and d[0, 0] == 0.0


def test_time_shift_is_free_inside_the_band_only():
    base = held_ramp(50, 0, 10)
    inside, outside = held_ramp(50, 3, 10), held_ramp(50, 8, 10)
    d = j53.dtw_matrix([base, inside, outside], band=5)
    assert d[0, 1] == 0.0
    assert d[0, 2] > 0.0
    assert np.array_equal(d, d.T)


def test_hand_computed_cases_with_unequal_lengths():
    # a = 0, 1, 2 against b = 0, 2: best sum 1 (path (0,0) (1,0) (2,1)), 3 steps
    a, b = np.array([[0.0], [1.0], [2.0]]), np.array([[0.0], [2.0]])
    # c = (0,0), (3,4) against e = (0,0), (0,0): sum 5 on 2 steps (diagonal) or 3 steps; ties go to the shorter path
    c, e = np.array([[0.0, 0.0], [3.0, 4.0]]), np.array([[0.0, 0.0], [0.0, 0.0]])
    assert np.isclose(j53.dtw_matrix([a, b], band=10)[0, 1], 1 / 3)
    assert np.isclose(j53.dtw_matrix([c, e], band=10)[0, 1], 5 / 2)


def test_chunking_does_not_change_the_matrix():
    rng = np.random.default_rng(3)
    seqs = [rng.standard_normal((int(rng.integers(21, 51)), 3)) for _ in range(7)]
    assert np.allclose(j53.dtw_matrix(seqs, band=5), j53.dtw_matrix(seqs, band=5, chunk=4))
