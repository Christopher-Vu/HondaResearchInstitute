from itertools import combinations

import numpy as np

from discovery import j123_aib

PROFILES = np.array([[0.30, 0.30, 0.20, 0.10, 0.05, 0.05, 0, 0, 0],
                     [0, 0.05, 0.10, 0.30, 0.30, 0.20, 0.05, 0, 0],
                     [0.05, 0, 0, 0, 0.05, 0.10, 0.30, 0.30, 0.20]])  # three overlapping codeword distributions


def planted_counts(seed: int, sizes=(30, 12, 5), frames: int = 40):
    """Routes whose frames are drawn from one of three known codeword distributions; group sizes uneven."""
    rng = np.random.default_rng(seed)
    labels = np.repeat(np.arange(len(sizes)), sizes)
    return np.stack([rng.multinomial(frames, PROFILES[g]) for g in labels]), labels


def test_aib_recovers_routes_drawn_from_three_codeword_distributions():
    for seed in range(5):
        counts, labels = planted_counts(seed)
        ids = [f"r{i:02d}" for i in range(len(labels))]
        axes, merges, _, partition = j123_aib.aib_axes(counts, np.ones(len(ids), bool), ids, "t")
        truth = sorted(sorted(ids[i] for i in np.flatnonzero(labels == g)) for g in range(3))
        found = partition(3)
        assert sorted(sorted(ids[i] for i in np.flatnonzero(found == c)) for c in np.unique(found)) == truth
        assert all(group in [a["rollouts"] for a in axes] for group in truth)
        assert len(merges) == len(ids) - 1


def brute_force_loss(weights, conditionals, a, b):
    """I(Z; C) before the merge minus I(Z; C) after it, each from the joint p(z, c) directly."""
    def information(w, p):
        joint = w[:, None] * p
        outer = w[:, None] * joint.sum(0)[None]
        mask = joint > 0
        return float((joint[mask] * np.log2(joint[mask] / outer[mask])).sum())
    keep = [i for i in range(len(weights)) if i not in (a, b)]
    merged_w = np.r_[weights[keep], weights[a] + weights[b]]
    merged_p = np.vstack([conditionals[keep], (weights[a] * conditionals[a] + weights[b] * conditionals[b])
                          / (weights[a] + weights[b])])
    return information(weights, conditionals) - information(merged_w, merged_p)


def test_js_merge_cost_equals_the_brute_force_information_loss():
    rng = np.random.default_rng(7)
    conditionals = rng.dirichlet(np.full(6, 0.5), size=5)
    conditionals[0, :2] = 0  # a zero cell, where 0 log 0 = 0 must hold
    conditionals[0] /= conditionals[0].sum()
    weights = rng.dirichlet(np.ones(5))
    for a, b in combinations(range(5), 2):
        cost = j123_aib.merge_cost(weights[a], conditionals[a], weights[b], conditionals[b])
        assert np.isclose(cost, brute_force_loss(weights, conditionals, a, b), atol=1e-12)
    total = j123_aib.mutual_information(weights, conditionals)
    merges = j123_aib.aib_merges(conditionals, weights)
    for k in range(1, 5):
        labels = j123_aib.labels_at(merges, 5, k)
        groups = [np.flatnonzero(labels == c) for c in np.unique(labels)]
        w = np.array([weights[g].sum() for g in groups])
        p = np.stack([weights[g] @ conditionals[g] / weights[g].sum() for g in groups])
        assert len(groups) == k
        assert np.isclose(j123_aib.mutual_information(w, p), total - sum(c for *_, c in merges[: 5 - k]), atol=1e-12)


def test_each_merge_is_the_cheapest_pair_left():
    counts, _ = planted_counts(3, sizes=(6, 4, 3))
    conditionals = counts / counts.sum(1, keepdims=True)
    weights = np.full(len(counts), 1 / len(counts))
    merges = j123_aib.aib_merges(conditionals, weights)
    clusters = {i: [i] for i in range(len(counts))}
    for a, b, cost in merges:
        w = {c: weights[m].sum() for c, m in clusters.items()}
        p = {c: weights[m] @ conditionals[m] / w[c] for c, m in clusters.items()}
        cheapest = min(j123_aib.merge_cost(w[x], p[x], w[y], p[y]) for x, y in combinations(sorted(clusters), 2))
        assert np.isclose(cost, cheapest, atol=1e-12) and a < b
        clusters[a] += clusters.pop(b)


def test_source_is_deterministic_and_uses_failing_routes_only():
    rng = np.random.default_rng(11)
    centres = 3 * rng.normal(size=(9, 4))
    counts, labels = planted_counts(5, sizes=(10, 6, 4))
    clouds = [np.concatenate([centres[c] + 0.05 * rng.normal(size=(n, 4)) for c, n in enumerate(row) if n])
              for row in counts]
    clouds += [centres[rng.integers(9, size=30)] + 0.05 * rng.normal(size=(30, 4)) for _ in range(15)]  # passing
    failing = np.r_[np.ones(len(labels), bool), np.zeros(15, bool)]
    ids = [f"r{i:02d}" for i in range(len(clouds))]
    runs = [j123_aib.source(clouds, failing, ids, "s", size=9) for _ in range(2)]
    axes = runs[0][0][0]
    assert axes == runs[1][0][0] and len(axes) == j123_aib.BUDGET
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in axes)
    cut2 = [set(a["rollouts"]) for a in axes if " cut 2 " in a["name"]]
    assert set().union(*cut2) == failing_ids and sum(map(len, cut2)) == len(failing_ids)
    counts_all = runs[0][1]
    scrambled = counts_all.copy()
    scrambled[~failing] = rng.permutation(scrambled[~failing].ravel()).reshape(scrambled[~failing].shape)
    assert j123_aib.aib_axes(scrambled, failing, ids, "s")[0] == axes  # passing bags never enter the grouping
