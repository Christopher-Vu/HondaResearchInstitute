import importlib.util
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform

PATH = Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j59_topo.py"
SPEC = importlib.util.spec_from_file_location("j59_topo", PATH)
j59 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j59)


def gf2_rank(rows: list[int]) -> int:
    basis = {}
    for row in rows:
        while row:
            high = row.bit_length() - 1
            if high not in basis:
                basis[high] = row
                break
            row ^= basis[high]
    return len(basis)


def betti_1(dist: np.ndarray, r: float) -> int:
    """Brute force over Z/2: loops in the Rips complex at radius r."""
    n = len(dist)
    edges = [e for e in combinations(range(n), 2) if dist[e] <= r]
    index = {e: i for i, e in enumerate(edges)}
    triangles = [t for t in combinations(range(n), 3) if all(dist[e] <= r for e in combinations(t, 2))]
    d1 = [(1 << a) | (1 << b) for a, b in edges]
    d2 = [sum(1 << index[e] for e in combinations(t, 2)) for t in triangles]
    return len(edges) - gf2_rank(d1) - gf2_rank(d2)


def test_circle_has_one_long_loop_from_neighbour_chord_to_third_chord():
    n = 12
    angles = 2 * np.pi * np.arange(n) / n
    dist = squareform(pdist(np.column_stack([np.cos(angles), np.sin(angles)])))
    deaths, bars = j59.rips_persistence(dist)
    assert len(deaths) == n - 1 and np.allclose(deaths, 2 * np.sin(np.pi / n))
    longest = bars[np.argmax(bars[:, 1] - bars[:, 0])]
    assert np.allclose(longest, [2 * np.sin(np.pi / n), np.sqrt(3)])


def test_h1_bars_match_brute_force_betti_numbers():
    rng = np.random.default_rng(3)
    for _ in range(5):
        dist = squareform(pdist(rng.standard_normal((9, 3))))
        _, bars = j59.rips_persistence(dist)
        for r in np.unique(dist)[1:]:
            alive = int(np.sum((bars[:, 0] <= r) & (bars[:, 1] > r)))
            assert alive == betti_1(dist, r)


def test_h0_deaths_are_single_linkage_heights_even_with_repeated_frames():
    points = np.random.default_rng(1).standard_normal((15, 4))
    points[3] = points[7]
    dist = squareform(pdist(points))
    deaths, _ = j59.rips_persistence(dist)
    assert len(deaths) == 14 and deaths[0] == 0
    assert np.allclose(deaths, np.sort(linkage(pdist(points), method="single")[:, 2]))


def test_landscape_of_one_bar_is_a_tent_and_missing_layers_are_zero():
    grid = np.linspace(0, 4, 5)
    out = j59.landscape(np.array([[1.0, 3.0]]), grid, layers=2).reshape(2, 5)
    assert np.allclose(out[0], [0, 0, 1, 0, 0]) and np.allclose(out[1], 0)
    assert np.allclose(j59.landscape(np.zeros((0, 2)), grid, layers=2), 0)
