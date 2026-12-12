from itertools import product

import numpy as np
from scipy.special import logsumexp

from discovery import j128_hmm
from discovery.j76_sfa import load

j09 = load("j09_hmm")
MEANS = np.array([[0.0, 0.0, 0.0, 0.0], [3.0, 0.0, 0.0, 0.0], [0.0, 3.0, 0.0, 0.0]])  # three shared emission states
PLANTS = [  # (start, transitions). A dwells in states 0 and 1; B alternates between them, so it has A's occupancy and
    # window mean but other transitions; C dwells in state 2 with short visits to state 1
    (np.array([0.5, 0.5, 0]), np.array([[0.9, 0.1, 0], [0.1, 0.9, 0], [0.5, 0.5, 0]])),
    (np.array([0.5, 0.5, 0]), np.array([[0.1, 0.9, 0], [0.9, 0.1, 0], [0.5, 0.5, 0]])),
    (np.array([0, 0, 1.0]), np.array([[0, 0.5, 0.5], [0, 0.5, 0.5], [0, 0.1, 0.9]]))]


def sample(rng, plant: int, length: int) -> np.ndarray:
    start, trans = PLANTS[plant]
    state, out = rng.choice(3, p=start), []
    for _ in range(length):
        out.append(MEANS[state] + 0.5 * rng.normal(size=4))
        state = rng.choice(3, p=trans[state])
    return np.array(out)


def planted(seed: int, failing_sizes=(20, 12, 8), passing_each: int = 10):
    """Failing routes drawn from three known HMMs (uneven groups), passing routes from all three; lengths 21 to 40."""
    rng = np.random.default_rng(seed)
    labels = np.r_[np.repeat(np.arange(3), failing_sizes), np.repeat(np.arange(3), passing_each)]
    sequences = [sample(rng, g, int(rng.integers(21, 41))) for g in labels]
    failing = np.arange(len(labels)) < sum(failing_sizes)
    return sequences, failing, labels, [f"r{i:02d}" for i in range(len(labels))]


def test_routes_drawn_from_three_known_hmms_are_grouped_back():
    for seed in range(5):
        sequences, failing, labels, ids = planted(seed)
        axes, points, model, bics = j128_hmm.hmm_source(sequences, failing, ids, "t")
        truth = [sorted(ids[i] for i in np.flatnonzero(failing & (labels == g))) for g in range(3)]
        assert all(group in [a["rollouts"] for a in axes] for group in truth), (seed, [len(a["rollouts"]) for a in axes])
        assert set(bics) == {4, 6, 8} and points.shape[0] == failing.sum()


def brute_loglik(obs, start, trans, means, variances) -> float:
    """log p(obs): the sum over every state path, written out."""
    log_b = -0.5 * (np.log(2 * np.pi * variances).sum(1) + (((obs[:, None] - means) ** 2) / variances).sum(2))
    paths = [log_b[0, p[0]] + np.log(start[p[0]]) + sum(np.log(trans[p[t - 1], p[t]]) + log_b[t, p[t]]
                                                       for t in range(1, len(p)))
             for p in product(range(len(start)), repeat=len(obs))]
    return float(logsumexp(paths))


def test_batched_forward_likelihood_matches_the_brute_force_sum():
    rng = np.random.default_rng(3)
    start, trans = np.array([0.6, 0.4]), np.array([[0.7, 0.3], [0.25, 0.75]])
    means, variances = rng.normal(size=(2, 2)), rng.uniform(0.3, 1.5, size=(2, 2))
    sequences = [rng.normal(size=(t, 2)) for t in (1, 2, 3, 3, 5)]  # mixed lengths, batched by length as in fitting
    got = j09._e_step(j09._batches(sequences), start, trans, means, variances)[0]
    assert np.isclose(got, sum(brute_loglik(s, start, trans, means, variances) for s in sequences), atol=1e-9)


def test_baum_welch_log_likelihood_never_decreases():
    sequences, *_ = planted(5)
    batches = j09._batches(sequences)
    start, trans, means, variances, overall = j09._init_params(np.concatenate(sequences), 4)
    lls = []
    for _ in range(25):
        stats = j09._e_step(batches, start, trans, means, variances)
        lls.append(stats[0])
        start, trans, means, variances = j09._m_step(stats, overall, means, trans)
    assert np.all(np.diff(lls) >= -1e-9 * abs(lls[0])), np.diff(lls).min()
    assert lls[-1] > lls[0]


def test_source_is_deterministic_and_groups_failing_routes_only():
    sequences, failing, _, ids = planted(7)
    runs = [j128_hmm.hmm_source(sequences, failing, ids, "s") for _ in range(2)]
    axes = runs[0][0]
    assert axes == runs[1][0] and len(axes) == j128_hmm.BUDGET
    assert np.allclose(runs[0][1], runs[1][1], rtol=0, atol=1e-10)  # threaded sums differ near 1e-14, never the axes
    failing_ids = {ids[i] for i in np.flatnonzero(failing)}
    assert all(set(a["rollouts"]) <= failing_ids for a in axes)
    cut2 = [set(a["rollouts"]) for a in axes if " cut 2 " in a["name"]]
    assert set().union(*cut2) == failing_ids and sum(map(len, cut2)) == len(failing_ids)
    assert len({frozenset(a["rollouts"]) for a in axes}) == len(axes)


def test_last_frames_read_the_whole_sequence_posteriors_at_the_end():
    sequences, failing, _, ids = planted(2)
    model = j09.fit_hmm(sequences, 3, n_iter=5)
    whole = j128_hmm.failing_points(sequences, failing, model)
    assert np.allclose(j128_hmm.failing_points(sequences, failing, model, last=60), whole)  # longer than any route
    route = np.flatnonzero(failing)[0]
    _, gamma, xi = j09.forward_backward(sequences[route], model["startprob"], model["transmat"], model["means"],
                                        model["variances"])
    point = j128_hmm.failing_points(sequences, failing, model, last=5)[0]
    assert np.allclose(point ** 2, np.r_[gamma[-5:].mean(0), (xi[-4:].sum(0) / xi[-4:].sum()).ravel()])
