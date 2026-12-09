import importlib.util
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j56_dmd.py"
SPEC = importlib.util.spec_from_file_location("j56_dmd", PATH)
j56 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j56)


def rotation(angle: float, scale: float = 1.0) -> np.ndarray:
    return scale * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])


def run(operator: np.ndarray, start: np.ndarray, frames: int, offset: np.ndarray | None = None) -> np.ndarray:
    x, out = start, []
    for _ in range(frames):
        out.append(x)
        x = operator @ x + (0 if offset is None else offset)
    return np.array(out)


def test_known_operator_is_recovered_in_the_ambient_basis():
    rng = np.random.default_rng(0)
    blocks = [rotation(a, m) for a, m in [(0.3, 0.98), (0.7, 0.95), (1.1, 0.99), (0.15, 0.9)]]
    small = np.zeros((8, 8))
    for k, b in enumerate(blocks):
        small[2 * k:2 * k + 2, 2 * k:2 * k + 2] = b
    basis = np.linalg.qr(rng.standard_normal((32, 32)))[0][:, :8]
    mix = np.linalg.qr(rng.standard_normal((8, 8)))[0]
    known = mix @ small @ mix.T
    sequence = run(known, rng.standard_normal(8), 50, offset=rng.standard_normal(8)) @ basis.T
    fit = j56.exact_dmd(sequence, rank=8)
    assert np.allclose(fit["operator"], basis @ known @ basis.T, atol=1e-8)
    assert np.allclose(np.sort(np.abs(fit["eigenvalues"])), np.sort(np.abs(np.linalg.eigvals(known))))
    assert fit["fit_error"] < 1e-8


def test_rotation_gives_unit_moduli():
    fit = j56.exact_dmd(run(rotation(0.4), np.array([1.0, 0.0]), 40), rank=2)
    assert np.allclose(np.abs(fit["eigenvalues"]), 1.0)
    assert np.allclose(np.sort(np.angle(fit["eigenvalues"])), [-0.4, 0.4])


def test_decay_gives_moduli_below_one():
    fit = j56.exact_dmd(run(rotation(0.4, 0.8), np.array([1.0, 0.0]), 30), rank=2)
    assert np.allclose(np.abs(fit["eigenvalues"]), 0.8)


def test_moving_the_whole_route_leaves_the_operator_unchanged():
    sequence = np.random.default_rng(1).standard_normal((40, 6)).cumsum(0)
    a = j56.exact_dmd(sequence, rank=4)["operator"]
    b = j56.exact_dmd(sequence + 7.5, rank=4)["operator"]
    assert np.allclose(a, b)


def test_equal_blocks_give_each_block_the_same_total_variance():
    rng = np.random.default_rng(2)
    joined = j56.equal_blocks(5 * rng.standard_normal((30, 3)) + 4, 0.1 * rng.standard_normal((30, 50)))
    assert np.allclose(joined.mean(0), 0)
    assert np.isclose((joined[:, :3] ** 2).sum(1).mean(), 1) and np.isclose((joined[:, 3:] ** 2).sum(1).mean(), 1)
