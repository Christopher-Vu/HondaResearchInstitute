import numpy as np
from scipy.spatial.distance import pdist, squareform

from discovery import j153_som


def three_gaussians(seed: int, per: int = 200, dims: int = 5):
    rng = np.random.default_rng(seed)
    centres = np.eye(dims)[:3] * 20
    return np.concatenate([rng.normal(c, 1.0, size=(per, dims)) for c in centres]), np.repeat(np.arange(3), per)


def test_frames_from_three_separated_gaussians_take_three_disjoint_node_regions():
    frames, labels = three_gaussians(0)
    weights = j153_som.train_som(frames, 6, 6, 30, seed=0)
    best = j153_som.nearest_two(frames, weights)[0]
    regions = [set(best[labels == g].tolist()) for g in range(3)]
    assert all(regions) and not (regions[0] & regions[1] or regions[0] & regions[2] or regions[1] & regions[2])
    assert j153_som.map_quality(frames, weights, 6, 6)["topographic_error"] < 0.1


def test_map_and_source_are_deterministic_for_a_fixed_seed():
    frames, _ = three_gaussians(1)
    first, again = (j153_som.train_som(frames, 5, 4, 10, seed=3) for _ in range(2))
    assert np.array_equal(first, again)
    assert not np.array_equal(first, j153_som.train_som(frames, 5, 4, 10, seed=4))
    clouds = np.split(frames, 30)
    failing, ids = np.ones(30, bool), [f"r{i:02d}" for i in range(30)]
    one, two = (j153_som.source(clouds, failing, ids, "t", 4, 4, 10)[0][0] for _ in range(2))
    assert one == two


def test_emd_is_zero_to_itself_and_the_lattice_distance_between_point_masses():
    ground = squareform(pdist(j153_som.lattice(8, 8)))
    rng = np.random.default_rng(0)
    p = rng.dirichlet(np.ones(64)) * (rng.random(64) < 0.3)
    p /= p.sum()
    assert abs(j153_som.emd(p, p, ground)) < 1e-9
    mass = lambda node: np.eye(64)[node]
    assert np.isclose(j153_som.emd(mass(0), mass(3 * 8 + 4), ground), 5.0)  # (0, 0) to (3, 4)
    # adjacent nodes are closer than far ones; a flat codebook (total variation) sees both pairs as equally far
    assert j153_som.emd(mass(0), mass(1), ground) < j153_som.emd(mass(0), mass(63), ground)
    # half the mass moves one node, half stays: cost 0.5
    assert np.isclose(j153_som.emd((mass(0) + mass(9)) / 2, (mass(0) + mass(10)) / 2, ground), 0.5)


def test_emd_matches_a_brute_force_transport_on_a_small_case():
    ground = squareform(pdist(j153_som.lattice(2, 3)))
    p = np.array([0.5, 0.0, 0.25, 0.0, 0.25, 0.0])
    q = np.array([0.0, 0.5, 0.0, 0.25, 0.0, 0.25])
    # the supports are disjoint and every node of p has a node of q one step away, with a plan using only such steps
    # (0 -> 1, 2 -> 5, 4 -> 3), so the distance is exactly the total mass, 1
    assert np.isclose(j153_som.emd(p, q, ground), 1.0)


def test_source_holds_failing_routes_only_and_ignores_passing_histograms():
    rng = np.random.default_rng(2)
    hists = rng.dirichlet(np.full(16, 0.3), size=40)
    failing = np.zeros(40, bool)
    failing[::2] = True
    ids = [f"r{i:02d}" for i in range(40)]
    ground = squareform(pdist(j153_som.lattice(4, 4)))
    axes = j153_som.som_axes(hists, failing, ids, "t", ground)[0]
    scrambled = hists.copy()
    scrambled[~failing] = rng.permutation(scrambled[~failing], axis=1)
    assert axes == j153_som.som_axes(scrambled, failing, ids, "t", ground)[0]
    kept = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= kept for a in axes) and len(axes) == 10


def test_rule_takes_the_largest_lattice_that_passes_and_the_fewest_converged_epochs():
    row = lambda g, e, qe, te, used=1.0, routes=10.0: {"grid": [g, g], "epochs": e, "quantisation_error": qe,
                                                       "topographic_error": te, "nodes_used_by_failing": used,
                                                       "failing_routes_per_node_median": routes}
    rows = [row(6, 20, 2.00, 0.10), row(6, 50, 1.99, 0.10), row(6, 100, 1.99, 0.10),
            row(8, 20, 2.00, 0.12), row(8, 50, 1.80, 0.13), row(8, 100, 1.79, 0.13),
            row(10, 20, 1.70, 0.30), row(10, 50, 1.70, 0.30), row(10, 100, 1.70, 0.30)]
    assert j153_som.choose(rows) == row(8, 50, 1.80, 0.13)  # 10x10's topographic error is too high
    rows[4]["nodes_used_by_failing"] = 0.5  # 8x8's converged pick now uses too few nodes
    assert j153_som.choose(rows) == row(6, 20, 2.00, 0.10)


def test_classical_scaling_of_euclidean_distances_is_exact_and_ward_on_it_is_ward_on_the_points():
    from scipy.cluster.hierarchy import fcluster, linkage
    points = np.random.default_rng(5).normal(size=(40, 6))
    distances = squareform(pdist(points))
    coords, negative = j153_som.classical_mds(distances)
    assert negative < 1e-9 and np.allclose(squareform(pdist(coords)), distances)
    tree = linkage(points, method="ward")
    partition = j153_som.partition_of(distances, "ward")
    for k in (2, 3, 5, 8):
        assert (np.unique(np.c_[partition(k), fcluster(tree, t=k, criterion="maxclust")], axis=0).shape[0] == k)


def test_classical_scaling_reports_a_negative_share_for_a_non_euclidean_distance():
    star = np.array([[0, 1, 1, 1], [1, 0, 2, 2], [1, 2, 0, 2], [1, 2, 2, 0]], dtype=float)  # three leaves on one hub
    coords, negative = j153_som.classical_mds(star)
    assert negative > 0.01 and coords.shape[0] == 4
