"""D34's new code (results/h21/h27-three-seed-bca/run.py): the paired gap, the gate's sign flip and the reading rules."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from scipy.stats import bootstrap

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h27_three_seed_bca", REPO / "results/h21/h27-three-seed-bca/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_bca"] = run
spec.loader.exec_module(run)


def test_paired_gap_bca_equals_scipy_paired_bca():
    rng = np.random.default_rng(5)
    x = rng.lognormal(0.0, 1.0, size=40)
    y = 0.6 * x + rng.lognormal(0.0, 0.5, size=40)

    def difference(a, b, axis=-1):
        return a.mean(axis=axis) - b.mean(axis=axis)

    result = bootstrap((x, y), difference, paired=True, n_resamples=2000, method="BCa", rng=np.random.default_rng(0))
    jack_x = np.array([np.delete(x, i).mean() for i in range(x.size)])
    jack_y = np.array([np.delete(y, i).mean() for i in range(y.size)])
    jack = run.gap({"r": jack_x}, {"r": jack_y})["r"]
    got = run.bca_floor.bca(float(x.mean() - y.mean()), result.bootstrap_distribution, jack)
    assert np.allclose(got["interval"], [result.confidence_interval.low, result.confidence_interval.high], rtol=1e-12)


def test_flip_is_the_percentile_summary_of_the_negated_draws():
    values = np.random.default_rng(2).gamma(2.0, size=2001)
    flipped = run.flip(run.ci.summary(values))
    negated = run.ci.summary(-values)
    assert all(abs(flipped[k] - negated[k]) < 1e-12 for k in ("point", "median"))
    assert np.allclose(flipped["interval"], negated["interval"], rtol=0, atol=1e-12)


def test_position_is_inclusive_and_names_the_deciding_ends():
    assert run.position(2.0, [1.0, 2.0])["reading"] == "inside"
    assert run.position(0.9, [1.0, 2.0]) | {"margins": None} == {"reading": "below", "rests_on": [0], "margins": None}
    assert run.position(2.1, [1.0, 2.0])["rests_on"] == [1]
    assert run.position(1.5, None)["reading"] == "undefined"


def test_rests_on_follows_the_label():
    assert run.rests_on("above", [1.5, 3.0], 1.0) == [0]
    assert run.rests_on("below", [-1.0, -0.5], 0.0) == [1]
    assert run.rests_on("includes", [-1.0, 1.0], 0.0) == [0, 1]
    assert run.rests_on("edge", [1.01, 3.0], 1.0) == [0]


def bca_cell(interval, unstable, percentile, basic):
    return {"point": 2.0, "interval": percentile, "basic": basic,
            "bca": {"interval": interval, "unstable": unstable}}


def test_labels_flag_an_unstable_deciding_end_and_method_dependence():
    stable = run.labels(bca_cell([1.5, 3.0], [False, True], [1.2, 2.5], [1.4, 2.8]), 1.0)
    assert stable["reading"] == "method-stable" and not stable["methods"]["bca"]["rests_on_unstable"]
    dependent = run.labels(bca_cell([1.5, 3.0], [True, True], [0.8, 2.5], [1.4, 2.8]), 1.0)
    assert dependent["reading"] == "method-dependent" and dependent["methods"]["bca"]["rests_on_unstable"]
    undefined = run.labels(bca_cell(None, None, [1.2, 2.5], [1.4, 2.8]), 1.0)
    assert undefined["methods"]["bca"]["label"] == "undefined" and undefined["reading"] == "method-dependent"


def test_h21b_axes_links_the_stored_files(tmp_path):
    folder = run.h21b_axes(tmp_path)
    links = {p.name: p.resolve() for p in folder.iterdir()}
    assert len(links) == 7
    assert links["query-mean.json"] == (run.TOP10 / "query-mean.json").resolve()
    assert links["m23.json"] == (run.H21B_RES / "axes/m23.json").resolve()
