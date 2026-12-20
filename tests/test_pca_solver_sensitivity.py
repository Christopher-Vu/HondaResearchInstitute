"""Arm switch and readings of results/h21/pca-solver-sensitivity/run.py (D38), checked on hand numbers."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.decomposition import PCA

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/pca-solver-sensitivity/run.py"
spec = importlib.util.spec_from_file_location("pca_solver_sensitivity", SCRIPT)
d38 = importlib.util.module_from_spec(spec)
sys.modules["pca_solver_sensitivity"] = d38
spec.loader.exec_module(d38)


@pytest.mark.parametrize("ratio, expected", [
    (1.7, "held"), (2.78, "held"), (1.2706, "no_conclusion"), (1.6999, "no_conclusion"), (1.2, "fell"), (0.9, "fell"),
])
def test_prereg_class_uses_the_locked_bars_without_a_band(ratio, expected):
    assert d38.prereg_class(ratio) == expected


def test_class_reading_compares_every_arm_with_seed0():
    same = {arm: "no_conclusion" for arm in d38.ARMS}
    assert d38.class_reading(same) == "solver-stable"
    assert d38.class_reading(same | {"seed3": "held"}) == "solver-sensitive"


@pytest.mark.parametrize("labels, expected", [
    (["above"] * 6, "stable"),
    (["above"] * 5 + ["includes"], "sensitive"),
    (["above"] * 5 + ["edge"], "no reading"),
    (["edge"] * 6, "no reading"),
    (["above", "edge", "includes", "above", "above", "above"], "sensitive"),
])
def test_kind_reading(labels, expected):
    assert d38.kind_reading(dict(zip(d38.ARMS, labels))) == expected


def test_point_label_has_an_edge_band():
    assert d38.point_label(1.03, 1, 0.02) == "above"
    assert d38.point_label(0.97, 1, 0.02) == "below"
    assert d38.point_label(1.02, 1, 0.02) == "edge"


def test_kept_counts_identical_route_sets_only():
    stored = [frozenset("ab"), frozenset("cd"), frozenset("e")]
    arm = [frozenset("ba"), frozenset("cde"), frozenset("e")]
    assert d38.kept(stored, arm) == 2


def test_pca_solver_binds_full_svd_and_restores_the_frozen_call():
    x = np.random.default_rng(0).normal(size=(60, 40)).astype(np.float32)
    failing = np.zeros(60, bool)
    frozen = d38.cache_methods.PCA
    with d38.pca_solver("full"):
        z = d38.cache_methods.embed("m03", x, failing, 5, 16, 0)
    assert d38.cache_methods.PCA is frozen
    exact = PCA(n_components=5, svd_solver="full").fit_transform(d38.cache_methods.standardise(x))
    assert np.allclose(np.abs(z), np.abs(exact), atol=1e-4)
    with d38.pca_solver("auto"):
        assert d38.cache_methods.PCA is frozen
