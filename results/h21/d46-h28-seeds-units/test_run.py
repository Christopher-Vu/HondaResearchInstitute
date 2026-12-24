"""D46's unit-share helper: the shares must add up to the locked caption score in every draw."""
import numpy as np

import run


def test_shares_add_up_to_median_of_run_means_for_odd_and_even_runs():
    rng = np.random.default_rng(3)
    for runs in (1, 3, 6):
        stacked = rng.random((runs, 7, 50))
        expected = np.median(stacked.mean(axis=1), axis=0)
        assert np.allclose(run.median_run_unit_scores(stacked).mean(axis=0), expected, atol=1e-15)


def test_even_count_averages_the_two_middle_runs_by_hand():
    # run means 0.1, 0.3, 0.5, 0.9: the middle runs are the second and third
    stacked = np.array([[0.0, 0.2], [0.2, 0.4], [0.4, 0.6], [0.8, 1.0]])[:, :, None]
    assert np.allclose(run.median_run_unit_scores(stacked)[:, 0], [0.3, 0.5])


def test_odd_count_takes_the_middle_run_per_draw():
    stacked = np.stack([np.array([[1.0, 0.0], [0.0, 0.0]]), np.array([[0.0, 1.0], [0.5, 0.5]]),
                        np.array([[0.2, 0.2], [0.9, 0.9]])], axis=0)
    # draw 0 run means 0.5, 0.25, 0.55 -> middle is run 0; draw 1 run means 0.0, 0.75, 0.55 -> middle is run 2
    assert np.allclose(run.median_run_unit_scores(stacked), [[1.0, 0.2], [0.0, 0.9]])


def test_tied_middle_runs_still_add_up():
    stacked = np.array([[[0.0], [1.0]], [[1.0], [0.0]], [[0.5], [0.5]]])
    assert np.isclose(run.median_run_unit_scores(stacked).mean(axis=0)[0], 0.5)


def test_interval_words():
    assert [run.word(i) for i in ([0.01, 0.2], [-0.2, -0.01], [-0.1, 0.1])] == ["above 0", "below 0", "includes 0"]
