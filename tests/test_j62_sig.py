import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j62_sig.py"
SPEC = importlib.util.spec_from_file_location("j62_sig", PATH)
j62 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j62)


def signed_area(path: np.ndarray, i: int, j: int) -> float:
    """Levy area of a piecewise linear path: half the integral of (x_i dx_j - x_j dx_i), relative to its start."""
    x = path - path[0]
    return 0.5 * float(np.sum(x[:-1, i] * x[1:, j] - x[:-1, j] * x[1:, i]))


def test_level2_antisymmetric_part_is_the_signed_area():
    path = np.random.default_rng(0).standard_normal((12, 4))
    _, s2, _ = j62.signature(path)
    for i in range(4):
        for j in range(4):
            assert np.isclose((s2[i, j] - s2[j, i]) / 2, signed_area(path, i, j))


def test_unit_square_counterclockwise_has_area_one():
    _, s2, _ = j62.signature(np.array([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]], dtype=float))
    assert np.isclose((s2[0, 1] - s2[1, 0]) / 2, 1.0)


def test_concatenation_is_the_tensor_product():
    rng = np.random.default_rng(1)
    a = rng.standard_normal((7, 3))
    b = np.vstack([a[-1], rng.standard_normal((5, 3))])
    whole = j62.signature(np.vstack([a, b[1:]]))
    for got, want in zip(whole, j62.chen(j62.signature(a), j62.signature(b))):
        assert np.allclose(got, want)


def test_splitting_a_segment_leaves_the_signature_unchanged():
    start, end = np.array([0.3, -1.0, 2.0]), np.array([1.5, 0.5, -0.5])
    one = j62.signature(np.vstack([start, end]))
    many = j62.signature(start + np.linspace(0, 1, 9)[:, None] * (end - start))
    for got, want in zip(many, one):
        assert np.allclose(got, want)


def test_level3_matches_a_fine_riemann_sum():
    rng = np.random.default_rng(2)
    corners = rng.standard_normal((4, 2))
    fine = np.vstack([np.linspace(p, q, 400, endpoint=False) for p, q in zip(corners[:-1], corners[1:])] + [corners[-1]])
    x, dx = fine[:-1] - fine[0], np.diff(fine, axis=0)
    level2 = np.cumsum(np.einsum("ti,tj->tij", x, dx), axis=0)
    riemann = np.einsum("tij,tk->ijk", np.vstack([np.zeros((1, 2, 2)), level2[:-1]]), dx)
    assert np.allclose(j62.signature(corners)[2], riemann, atol=0.05)


def test_log_signature_of_one_segment_is_its_increment():
    h = np.array([0.4, -1.2, 0.7])
    l1, l2, l3 = j62.log_signature(j62.segment(h))
    assert np.allclose(l1, h) and np.allclose(l2, 0) and np.allclose(l3, 0)


def test_log_signature_level2_of_two_segments_is_half_their_bracket():
    a, b = np.array([1.0, 0.0, 0.5]), np.array([0.0, 2.0, -1.0])
    _, l2, _ = j62.log_signature(j62.signature(np.vstack([np.zeros(3), a, a + b])))
    assert np.allclose(l2, (np.outer(a, b) - np.outer(b, a)) / 2)


def test_lead_lag_area_is_half_the_quadratic_variation():
    x = np.random.default_rng(3).standard_normal((15, 1))
    _, s2, _ = j62.signature(j62.lead_lag(x))
    assert np.isclose((s2[0, 1] - s2[1, 0]) / 2, 0.5 * np.sum(np.diff(x[:, 0]) ** 2))


def test_augment_puts_the_basepoint_first_and_time_from_zero_to_one():
    path = j62.augment(np.ones((5, 2)), lead_lag_first=False)
    assert np.allclose(path[0], 0) and np.allclose(path[1:, 0], np.linspace(0, 1, 5)) and path.shape == (6, 3)
