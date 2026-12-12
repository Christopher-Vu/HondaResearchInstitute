import numpy as np
from scipy.spatial.distance import pdist
from sklearn.decomposition import PCA

from discovery import j118_rcca

CENTRES = np.array([[4.0, 0.0], [-2.0, 3.5], [-2.0, -3.5]])


def planted(seed: int, failing_per_group: int = 40, passing: int = 180):
    """A 2-dim signal shared by X and Y holds three groups of failing routes. Y adds a larger Y-only signal that
    splits the failing routes in two across those groups, and X adds its own noise. Both are mixed by rotations."""
    rng = np.random.default_rng(seed)
    n_failing = 3 * failing_per_group
    shared = np.concatenate([np.repeat(CENTRES, failing_per_group, axis=0) + 0.3 * rng.normal(size=(n_failing, 2)),
                             2.5 * rng.normal(size=(passing, 2))])
    n = len(shared)
    nuisance = rng.normal(size=(n, 4))
    nuisance[:, 0] += 8.0 * rng.choice([-1.0, 1.0], n)
    rotate = lambda d: np.linalg.qr(rng.normal(size=(d, d)))[0]
    y = np.hstack([shared, nuisance, 0.5 * rng.normal(size=(n, 2))]) @ rotate(8)
    x = np.hstack([shared + 0.3 * rng.normal(size=(n, 2)), rng.normal(size=(n, 4))]) @ rotate(6)
    failing = np.arange(n) < n_failing
    ids = [f"r{i:03d}" for i in range(n)]
    groups = [{ids[i] for i in range(g * failing_per_group, (g + 1) * failing_per_group)} for g in range(3)]
    return j118_rcca.standardise(x), j118_rcca.standardise(y), failing, ids, groups


def test_the_shared_groups_are_recovered_where_ward_on_y_finds_the_nuisance():
    for seed in range(3):
        x, y, failing, ids, groups = planted(seed)
        axes, fit = j118_rcca.rcca_axes(x, y, failing, ids, "t")
        assert fit["k"] == 2
        found = [set(a["rollouts"]) for a in axes]
        assert all(g in found for g in groups)
        on_y = [set(a["rollouts"]) for a in j118_rcca.CM.axes_from(y, failing, ids, "y")[:3]]
        assert not any(g in on_y for g in groups)


def test_on_whitened_inputs_the_ridge_changes_no_direction_and_all_variates_rotate_y():
    rng = np.random.default_rng(0)
    raw_x, raw_y = rng.normal(size=(200, 10)) @ rng.normal(size=(10, 10)), rng.normal(size=(200, 12))
    raw_y[:, :3] += raw_x[:, :3]
    whiten = lambda v: j118_rcca.standardise(PCA(n_components=6, random_state=0).fit_transform(j118_rcca.standardise(v)))
    x, y = whiten(raw_x), whiten(raw_y)
    plain, _, b0 = j118_rcca.rcca(x, y, 0.0)
    ridged, _, b1 = j118_rcca.rcca(x, y, 0.1)
    assert np.allclose(plain, ridged)
    assert np.allclose(np.abs(j118_rcca.standardise(y @ b0)), np.abs(j118_rcca.standardise(y @ b1)))
    assert np.allclose(pdist(j118_rcca.standardise(y @ b1)), pdist(y))


def test_axes_are_failing_only_deterministic_distinct_and_cut_two_partitions_the_failing_routes():
    x, y, failing, ids, _ = planted(5)
    runs = [j118_rcca.rcca_axes(x, y, failing, ids, "t") for _ in range(2)]
    assert runs[0][0] == runs[1][0] and runs[0][1]["k"] == runs[1][1]["k"]
    axes = runs[0][0]
    groups = [frozenset(a["rollouts"]) for a in axes]
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert len(groups) == len(set(groups)) == j118_rcca.BUDGET
    assert set().union(*groups) <= failing_ids
    assert groups[0] | groups[1] == failing_ids and not groups[0] & groups[1]
