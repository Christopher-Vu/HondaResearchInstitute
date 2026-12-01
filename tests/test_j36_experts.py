import importlib.util
from pathlib import Path

import numpy as np
from sklearn.metrics import adjusted_rand_score

SPEC = importlib.util.spec_from_file_location(
    "j36", Path(__file__).resolve().parents[1] / "docs/research/experiments/f2d-dev-simlingo/j36_experts.py")
j36 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(j36)


def test_experts_split_by_failure_direction_not_by_a_shared_nuisance():
    """Two failure kinds leave passing routes along different directions; a large two-valued nuisance, shared by
    passing and failing routes, dominates distances. Ward on the inputs splits by the nuisance; the experts start
    from that split and move to the failure directions."""
    rng = np.random.default_rng(0)
    nuisance = lambda n: np.c_[np.zeros((n, 2)), 6.0 * rng.integers(0, 2, n)[:, None], np.zeros((n, 3))]
    passing = rng.normal(size=(300, 6)) + nuisance(300)
    a = rng.normal(size=(40, 6)) + [3.0, 0, 0, 0, 0, 0] + nuisance(40)
    b = rng.normal(size=(40, 6)) + [0, 3.0, 0, 0, 0, 0] + nuisance(40)
    x = np.vstack([passing, a, b])
    failing = np.r_[np.zeros(300, bool), np.ones(80, bool)]
    truth = np.r_[np.zeros(40), np.ones(40)]
    ward = j36.fcluster(j36.linkage(x[failing], "ward"), 2, "maxclust")
    labels = j36.fit_experts(x, failing, 2)["labels"]
    assert adjusted_rand_score(truth, ward) < 0.2
    assert adjusted_rand_score(truth, labels) > 0.6
