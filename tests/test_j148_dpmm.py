import numpy as np
from scipy.special import betaln, digamma

from discovery import j148_dpmm

CENTRES = np.array([[0.0, 0.0, 0.0, 0.0], [8.0, 0.0, 0.0, 0.0], [0.0, 8.0, 0.0, 0.0]])
ROUTE_TYPES = np.array([[0.7, 0.3, 0.0], [0.3, 0.7, 0.0], [0.0, 0.2, 0.8]])  # share of a route's frames per Gaussian


def gaussian_frames(rng, counts, centres=CENTRES):
    return np.concatenate([centres[g] + rng.normal(size=(n, centres.shape[1])) for g, n in enumerate(counts) if n])


def planted_routes(seed: int, failing_sizes=(15, 10, 6), passing: int = 20, frames: int = 30):
    """Failing routes of three known types (uneven groups), each a mix of the three Gaussians; passing routes of random
    types. Returns clouds, the failing mask, the type per route and ids."""
    rng = np.random.default_rng(seed)
    types = np.r_[np.repeat(np.arange(3), failing_sizes), rng.integers(3, size=passing)]
    clouds = [gaussian_frames(rng, rng.multinomial(frames, ROUTE_TYPES[t])) for t in types]
    failing = np.arange(len(types)) < sum(failing_sizes)
    return clouds, failing, types, [f"r{i:02d}" for i in range(len(types))]


def test_three_known_gaussians_use_three_components_under_truncation_20():
    frames = gaussian_frames(np.random.default_rng(0), (300, 200, 100))
    model, grid, binds = j148_dpmm.choose(frames, truncations=(20,))
    assert j148_dpmm.used(model) == 3 and model.n_components == 20 and not binds
    assert all(row["used_above_1pct"] == 3 for row in grid)
    assert sorted(np.round(np.sort(model.weights_)[::-1][:3], 1)) == [0.2, 0.3, 0.5]


def test_truncation_rule_moves_past_a_binding_truncation():
    corners = 5.0 * np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    frames = gaussian_frames(np.random.default_rng(1), [100] * 8, corners)
    model, grid, binds = j148_dpmm.choose(frames, truncations=(8, 20))
    assert [row["T"] for row in grid] == [8, 8, 8, 20, 20, 20]
    assert model.n_components == 20 and j148_dpmm.used(model) == 8 and not binds


def test_elbo_correction_is_the_stick_prior_normaliser():
    """With q(v_k) = Beta(1 + n_k, gamma + n_>k), E[log p(z | v)] + E[log p(v | gamma)] - E[log q(v)] equals
    sum_k log B(a_k, b_k) + T log gamma. sklearn's bound keeps only the first sum, so `elbo` adds T log gamma."""
    rng = np.random.default_rng(3)
    for gamma in (0.1, 1.0, 10.0):
        nk = rng.gamma(2.0, 50.0, size=12)
        nk[-4:] = 0
        tail = np.r_[np.cumsum(nk[::-1])[-2::-1], 0]
        a, b = 1 + nk, gamma + tail
        elog_v, elog_rest = digamma(a) - digamma(a + b), digamma(b) - digamma(a + b)
        expected_z = np.sum(nk * elog_v + tail * elog_rest)
        prior = np.sum((gamma - 1) * elog_rest - betaln(1, gamma))
        entropy = np.sum(betaln(a, b) - (a - 1) * elog_v - (b - 1) * elog_rest)
        assert np.isclose(expected_z + prior + entropy, np.sum(betaln(a, b)) + len(nk) * np.log(gamma))
    model = j148_dpmm.fit_mixture(gaussian_frames(rng, (60, 40, 20)), 6, 0.1)
    assert np.isclose(j148_dpmm.elbo(model) - model.lower_bound_, 6 * np.log(0.1))


def test_source_is_deterministic_with_unit_length_hellinger_rows():
    clouds, failing, _, ids = planted_routes(2)
    runs = [j148_dpmm.source(clouds, failing, ids, "s", 10, 1.0, seed=0) for _ in range(2)]
    assert runs[0][0] == runs[1][0] and len(runs[0][0]) == j148_dpmm.BUDGET
    assert np.allclose(runs[0][1], runs[1][1], atol=1e-10)
    assert np.allclose(np.linalg.norm(runs[0][1], axis=1), 1.0, atol=1e-12)
    assert len(runs[0][1]) == failing.sum()


def test_failing_routes_of_three_types_are_grouped_back_from_failing_rows_only():
    for seed in range(3):
        clouds, failing, types, ids = planted_routes(seed)
        model = j148_dpmm.fit_mixture(np.concatenate(clouds), 10, 1.0)
        vectors = j148_dpmm.route_vectors(clouds, model)
        axes, _ = j148_dpmm.failing_axes(vectors, failing, ids, "t")
        failing_ids = {ids[i] for i in np.flatnonzero(failing)}
        assert all(set(a["rollouts"]) <= failing_ids for a in axes)
        cut2 = [set(a["rollouts"]) for a in axes if " cut 2 " in a["name"]]
        assert set().union(*cut2) == failing_ids and sum(map(len, cut2)) == len(failing_ids)
        truth = [sorted(ids[i] for i in np.flatnonzero(failing & (types == t))) for t in range(3)]
        assert all(group in [a["rollouts"] for a in axes] for group in truth)
        scrambled = vectors.copy()
        scrambled[~failing] = np.random.default_rng(seed).dirichlet(np.ones(vectors.shape[1]), size=(~failing).sum())
        assert j148_dpmm.failing_axes(scrambled, failing, ids, "t")[0] == axes  # passing rows never enter the grouping


def test_restarts_keep_the_highest_bound_in_each_seed_block():
    frames = gaussian_frames(np.random.default_rng(4), (60, 40, 20))
    singles = j148_dpmm.fit_all([(frames, 6, 1.0, seed) for seed in range(6)])
    best = j148_dpmm.fit_all([(frames, 6, 1.0, 0), (frames, 6, 1.0, 1)], restarts=3)
    for block, model in zip((singles[:3], singles[3:]), best):
        top = max(block, key=j148_dpmm.elbo)
        assert model.random_state == top.random_state and j148_dpmm.elbo(model) == j148_dpmm.elbo(top)
    assert [m.random_state for m in singles] == list(range(6))  # restarts 1 is the seed itself (j148)
    model, grid, _ = j148_dpmm.choose(frames, truncations=(6,), concentrations=(1.0, 10.0), restarts=2)
    assert [(row["gamma"], row["seed"]) for row in grid] == [(1.0, 0), (1.0, 1), (10.0, 0), (10.0, 1)]
    assert j148_dpmm.fit_row(model)["elbo"] == max(row["elbo"] for row in grid)
