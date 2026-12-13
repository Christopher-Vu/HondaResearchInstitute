import warnings

import numpy as np
from scipy.linalg import subspace_angles
from sklearn.exceptions import ConvergenceWarning
from sklearn.mixture import GaussianMixture

from discovery import j143_mppca

D, Q = 10, 2


def low_rank_components(seed: int):
    """Three Gaussians in 10 dimensions, each a 2-dimensional subspace plus isotropic noise, means apart."""
    rng = np.random.default_rng(seed)
    bases = [np.linalg.qr(rng.normal(size=(D, Q)))[0] for _ in range(3)]
    means = 6 * rng.normal(size=(3, D))
    return means, bases, np.array([4.0, 2.5]), 0.05


def draw(means, bases, scales, noise, labels, rng):
    latent = rng.normal(size=(len(labels), Q)) * np.sqrt(scales)
    return np.stack([means[g] + bases[g] @ z for g, z in zip(labels, latent)]) + np.sqrt(noise) * rng.normal(
        size=(len(labels), D))


def test_frames_from_three_low_rank_gaussians_are_recovered():
    for seed in range(5):
        rng = np.random.default_rng(seed)
        means, bases, scales, noise = low_rank_components(seed)
        labels = rng.permutation(np.repeat(np.arange(3), (600, 300, 150)))
        fit = j143_mppca.fit_mppca(draw(means, bases, scales, noise, labels, rng), 3, Q)
        found = fit["resp"].argmax(1)
        match = {g: int(np.bincount(found[labels == g]).argmax()) for g in range(3)}
        assert sorted(match.values()) == [0, 1, 2]
        assert all((found[labels == g] == match[g]).all() for g in range(3))  # every frame assigned to its own source
        p = fit["params"]
        for g, i in match.items():  # sampling error at 150 frames is up to about 3 degrees and 26% of a variance
            assert np.degrees(subspace_angles(p["bases"][i], bases[g])).max() < 5
            assert abs(p["noises"][i] - noise) < 0.2 * noise
            assert np.allclose(p["tops"][i], scales + noise, rtol=0.35)
        assert np.allclose(sorted(p["weights"]), [150 / 1050, 300 / 1050, 600 / 1050], atol=0.01)


def test_em_log_likelihood_never_decreases():
    rng = np.random.default_rng(3)
    means, bases, scales, noise = low_rank_components(3)
    x = draw(means, bases, 4 * scales, 1.0, rng.integers(3, size=800), rng)  # overlapping, so EM takes many steps
    for k, q in ((2, 1), (4, 3), (6, 2)):
        trace = j143_mppca.fit_mppca(x, k, q, seed=1, tol=0, max_iter=60)["trace"]
        assert len(trace) == 60 and np.diff(trace).min() >= -1e-8 * abs(trace[-1])


def test_q_of_full_rank_is_a_full_covariance_gaussian_mixture():
    rng = np.random.default_rng(5)
    x = np.concatenate([rng.normal(size=(80, 4)) @ rng.normal(size=(4, 4)) + 3 * rng.normal(size=4) for _ in range(3)])
    resp = j143_mppca.initial_responsibilities(x, 3, 0)
    ours = j143_mppca.fit_mppca(x, 3, 3, resp=resp, tol=-np.inf, max_iter=20)  # q = d - 1: C = S exactly
    start = j143_mppca.m_step(x, resp, 3)
    covariances = [b @ np.diag(t) @ b.T + s * (np.eye(4) - b @ b.T)
                   for b, t, s in zip(start["bases"], start["tops"], start["noises"])]
    reference = GaussianMixture(3, covariance_type="full", reg_covar=0, tol=0, max_iter=19,
                                weights_init=start["weights"], means_init=start["means"],
                                precisions_init=np.linalg.inv(covariances))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        reference.fit(x)
    assert np.allclose(ours["params"]["means"], reference.means_, atol=1e-8)
    assert np.allclose(ours["params"]["weights"], reference.weights_, atol=1e-10)
    assert np.allclose(ours["resp"], reference.predict_proba(x), atol=1e-8)
    assert np.isclose(ours["trace"][-1] / len(x), reference.score(x), atol=1e-10)


def routes_from_components(seed: int, sizes=(12, 8, 5), passing: int = 15):
    """Failing routes whose frames come mostly from one of three components; passing routes from any."""
    rng = np.random.default_rng(seed)
    means, bases, scales, noise = low_rank_components(seed)
    labels = np.repeat(np.arange(3), sizes)
    clouds = [draw(means, bases, scales, noise, np.where(rng.random(30) < 0.8, g, rng.integers(3, size=30)), rng)
              for g in labels]
    clouds += [draw(means, bases, scales, noise, rng.integers(3, size=30), rng) for _ in range(passing)]
    failing = np.r_[np.ones(len(labels), bool), np.zeros(passing, bool)]
    return clouds, failing, labels, [f"r{i:02d}" for i in range(len(clouds))]


def test_routes_are_grouped_by_their_dominant_component():
    clouds, failing, labels, ids = routes_from_components(2)
    (axes, partition), mixtures, _ = j143_mppca.source(clouds, failing, ids, "s", 3, Q)
    truth = sorted(sorted(ids[i] for i in np.flatnonzero(labels == g)) for g in range(3))
    found = partition(3)
    assert sorted(sorted(ids[i] for i in np.flatnonzero(found == c)) for c in np.unique(found)) == truth
    assert np.allclose(mixtures.sum(1), 1)


def test_source_is_deterministic_and_uses_failing_routes_only():
    clouds, failing, _, ids = routes_from_components(4)
    runs = [j143_mppca.source(clouds, failing, ids, "s", 3, Q) for _ in range(2)]
    axes = runs[0][0][0]
    assert axes == runs[1][0][0] and np.array_equal(runs[0][1], runs[1][1])
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert axes and all(set(a["rollouts"]) <= failing_ids for a in axes)
    scrambled = runs[0][1].copy()
    scrambled[~failing] = np.random.default_rng(0).dirichlet(np.ones(3), size=(~failing).sum())
    assert j143_mppca.mppca_axes(scrambled, failing, ids, "s")[0] == axes  # passing mixtures never enter the grouping


def test_parameter_count_and_bic_choice():
    assert j143_mppca.parameter_count(D, 3, D - 1) == 3 * (D + D * (D + 1) // 2) + 2  # full covariance GMM
    grid = [{"k": 2, "q": 1, "bic": 5.0}, {"k": 4, "q": 3, "bic": 1.0}, {"k": 32, "q": 8, "bic": 3.0}]
    assert j143_mppca.choose(grid) == {"k": 4, "q": 3, "criterion": "frame BIC", "at_grid_edge_k": False,
                                       "at_grid_edge_q": False}


def test_route_bic_counts_each_route_once():
    big = {"k": 32, "q": 8, "loglik": -10000.0, "params": 300}
    small = {"k": 4, "q": 2, "loglik": -12000.0, "params": 20}
    for row in (big, small):
        row["bic"] = -2 * row["loglik"] + row["params"] * np.log(10000)
        assert np.isclose(j143_mppca.route_bic(row, 10000, 10000), row["bic"])  # one frame per route: the frame BIC
    assert j143_mppca.choose([big, small])["k"] == 32
    assert j143_mppca.choose([big, small], 10000, 100) == {"k": 4, "q": 2, "criterion": "route BIC",
                                                              "at_grid_edge_k": False, "at_grid_edge_q": False}
