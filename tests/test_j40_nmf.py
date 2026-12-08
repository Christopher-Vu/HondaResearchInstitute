import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "j40", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j40_nmf.py")
j40 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j40)


def test_signed_parts_keep_sign_as_separate_columns():
    parts = j40.signed_parts(np.array([[1.5, -2.0]]))
    assert parts.tolist() == [[1.5, 0.0, 0.0, 2.0]]


def test_dominant_atom_recovers_planted_parts():
    rng = np.random.default_rng(0)
    centres = np.zeros((3, 12))
    centres[0, :4], centres[1, 4:8], centres[2, 8:] = 3.0, 3.0, 3.0
    labels = np.repeat([0, 1, 2], 40)
    x = j40.signed_parts(centres[labels] + rng.normal(scale=0.3, size=(120, 12)))
    atom = j40.dominant_atoms(x, 3, 0)
    for c in range(3):
        assert len(set(atom[labels == c])) == 1
    assert len(set(atom)) == 3


def test_axes_are_failing_routes_only_distinct_and_capped():
    rng = np.random.default_rng(1)
    x = rng.random((60, 8))
    failing = np.r_[np.zeros(20, bool), np.ones(40, bool)]
    ids = [f"r{i}" for i in range(60)]
    axes = j40.axes_from_atoms(x, failing, ids, "toy")
    sets = [frozenset(a["rollouts"]) for a in axes]
    assert len(axes) == 10 and len(set(sets)) == 10
    assert all(int(r[1:]) >= 20 for s in sets for r in s)
