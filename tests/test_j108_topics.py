import numpy as np

from discovery import j108_topics

STATES = 4 * np.concatenate([np.eye(6)[:4], -np.eye(6)[:4]])  # eight discrete states, far apart
EQUAL_MEANS = ((0, 4), (1, 5), (2, 3))  # A: +s0 and -s0, B: +s1 and -s1 (both mean 0), C: s2 and s3
SIX_GROUPS = ((0, 4), (1, 5), (2, 6), (3, 7), (0, 1), (2, 3))


def planted(seed: int, pairs=EQUAL_MEANS, per_group: int = 20, frames: int = 30):
    """Each group's routes alternate at random between the group's two states, with small frame noise."""
    rng = np.random.default_rng(seed)
    clouds, ids, groups = [], [], []
    for g, (first, second) in enumerate(pairs):
        members = set()
        for r in range(per_group):
            pick = rng.permutation(np.arange(frames) % 2)
            clouds.append(np.where(pick[:, None] == 0, STATES[first], STATES[second])
                          + 0.1 * rng.normal(size=(frames, 6)))
            ids.append(f"g{g}r{r:02d}")
            members.add(ids[-1])
        groups.append(members)
    return clouds, ids, groups


def test_codes_are_nearest_codewords_and_counts_sum_to_each_route_length():
    rng = np.random.default_rng(0)
    clouds = [rng.normal(size=(n, 5)) for n in (21, 50, 33, 40)]
    counts, codes = j108_topics.documents(clouds, 8)
    assert counts.shape == (4, 8) and counts.sum(1).tolist() == [21, 50, 33, 40]
    model = j108_topics.codebook(np.concatenate(clouds), 8)
    nearest = ((np.concatenate(clouds)[:, None] - model.cluster_centers_[None]) ** 2).sum(-1).argmin(1)
    assert np.array_equal(np.concatenate(codes), nearest)
    assert all(np.array_equal(np.bincount(c, minlength=8), row) for c, row in zip(codes, counts))


def test_the_size_rule_picks_the_codebook_that_matches_the_discrete_states():
    rng = np.random.default_rng(1)
    frames = np.concatenate([s + 0.1 * rng.normal(size=(200, 6)) for s in STATES])
    size, agreement = j108_topics.choose_size(frames, (8, 16, 32))
    assert size == 8 and agreement[8] > 0.99 and agreement[8] > max(agreement[16], agreement[32])


def test_dominant_topic_separates_routes_with_equal_means_but_different_states():
    for seed in range(3):
        clouds, ids, groups = planted(seed)
        means = np.stack([c.mean(0) for c in clouds])
        assert np.abs(means[:40]).max() < 0.5  # groups A and B cannot be told apart by their mean frame
        counts, _ = j108_topics.documents(clouds, 6)
        mix = j108_topics.topic_mix(counts, 3)
        assert np.allclose(mix.sum(1), 1)
        found = [{ids[i] for i in np.flatnonzero(mix.argmax(1) == t)} for t in range(3)]
        assert sorted(map(sorted, found)) == sorted(map(sorted, groups))


def test_axes_are_distinct_deterministic_and_follow_the_cut_schedule():
    clouds, ids, groups = planted(4, SIX_GROUPS, per_group=10)
    runs = [j108_topics.topic_axes(clouds, ids, "t", size=8) for _ in range(2)]
    axes, counts, _, (_, mixes) = runs[0]
    assert axes == runs[1][0] and counts.sum() == 30 * len(ids)
    sets = [frozenset(a["rollouts"]) for a in axes]
    assert len(sets) == len(set(sets)) == j108_topics.BUDGET
    assert set().union(*sets) <= set(ids) and frozenset(ids) not in sets
    cuts = [int(a["name"].split(" cut ")[1].split()[0]) for a in axes]
    assert cuts == sorted(cuts) and cuts[0] == 2 and sorted(mixes)[:3] == [2, 3, 5]
    cut2 = [set(a["rollouts"]) for a in axes if " cut 2 " in a["name"]]
    assert set().union(*cut2) == set(ids) and sum(map(len, cut2)) == len(ids)
    assert all(len(a) >= len(b) for a, b in zip(cut2, cut2[1:]))
    assert any(set(s) in groups for s in sets)


def test_ward_on_the_bags_recovers_equal_mean_groups_and_needs_no_topic_model():
    for seed in range(3):
        clouds, ids, groups = planted(seed)
        axes, counts, _, (partition, mixes) = j108_topics.topic_axes(clouds, ids, "w", size=6, group="ward")
        assert mixes == {} and all(g in [set(a["rollouts"]) for a in axes if " cut 3 " in a["name"]] for g in groups)
        sizes = j108_topics.cut_summary(partition, mixes, cuts=(3,))[0]
        assert sizes == {"k": 3, "sizes": [20, 20, 20]}
        root = j108_topics.hellinger_points(counts)
        assert np.allclose((root ** 2).sum(1), 1)
