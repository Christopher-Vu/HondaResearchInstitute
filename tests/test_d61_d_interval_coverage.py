"""D61 (results/h21/d61-d-interval-coverage): the within-pair swap makes the true d 0, the identity mask is D60's procedure on the
stored rows, a simulated pool is reproducible, and the coverage words are the protocol's."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "results/h21/d61-d-interval-coverage/run.py"
spec = importlib.util.spec_from_file_location("d61_d_interval_coverage_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
d60 = run.d60
SMALL_INNER = 30
needs_h21b = pytest.mark.skipif(not (REPO / "results/h21/h21b/routes.jsonl").exists(), reason="H21b dev data not present")
CASES = [pytest.param(pool, rival, marks=needs_h21b if pool == "h21b" else ()) for pool in run.POOLS for rival in run.RIVALS]


@pytest.mark.parametrize("pool,rival", CASES)
def test_mask_and_complement_average_to_zero(pool, rival):
    """d(1 - s) = -d(s) exactly in every outer draw, so the mean of d over a mask and its complement is exactly 0."""
    bits, seed = run.mask(pool, rival, 3), run.relabel_seed(pool, rival, 3)
    assert 0 < bits.sum() < d60.PAIRS
    forward = run.d_arrays(pool, rival, bits, seed, SMALL_INNER)
    backward = run.d_arrays(pool, rival, 1 - bits, seed, SMALL_INNER)
    assert set(forward) == {(lv, m) for lv in run.LEVELS for m in run.METRICS}
    for cell in forward:
        assert np.array_equal(forward[cell]["d"] + backward[cell]["d"], np.zeros_like(forward[cell]["d"]))
        assert np.any(forward[cell]["d"] != 0)


@pytest.mark.parametrize("pool,rival", CASES)
def test_swapped_rows_trade_whole_pairs(pool, rival):
    model, runs, _, _ = run.loaded(pool)
    bits = run.mask(pool, rival, 5)
    a, b = run.swapped_rows(model, runs["m23"], runs[rival], bits)
    a_back, b_back = run.swapped_rows(model, runs["m23"], runs[rival], 1 - bits)
    assert [set(g) for g in a] == [set(g) for g in b_back] and [set(g) for g in b] == [set(g) for g in a_back]
    swapped = {p for p, bit in zip(run.pair_order(model), bits) if bit}
    pair_of = {r["id"]: d60.views.pair_key(r) for r in model.routes}
    for k, group in enumerate(a):
        source = {True: runs[rival], False: runs["m23"]}
        for r in group:
            row = source[pair_of[r] in swapped]
            assert k < len(row) and r in row[k]


@pytest.mark.parametrize("pool,rival", CASES)
def test_identity_mask_reproduces_d60(pool, rival):
    """The all-zeros mask gives D60's stored rows, D60's d on the same relabellings, and D60's committed lead interval."""
    model, runs, _, levels = run.loaded(pool)
    zeros = np.zeros(d60.PAIRS, dtype=int)
    a, b = run.swapped_rows(model, runs["m23"], runs[rival], zeros)
    assert [set(g) for g in a] == [set(g) for g in runs["m23"]]
    assert [set(g) for g in b] == [set(g) for g in runs[rival]] + [set()] * (len(b) - len(runs[rival]))
    seed = (7, 7)
    ours = run.d_arrays(pool, rival, zeros, seed, SMALL_INNER)
    nulls = {row: d60.null_summaries(model, runs[row], levels, np.random.default_rng(seed), SMALL_INNER) for row in ("m23", rival)}
    real = d60.real_scores(runs, levels)
    committed = json.loads(run.D60_RESULTS.read_text())["pools"][pool]["cells"]
    for lv in run.LEVELS:
        for m in run.METRICS:
            margin = {row: real[lv][m][row] - nulls[row][lv][m]["median"] for row in ("m23", rival)}
            assert np.array_equal(ours[(lv, m)]["d"], margin["m23"] - margin[rival])
            lead = d60.described(levels[lv].scores(a)[m] - levels[lv].scores(b)[m])
            want = committed[lv][m]["contrasts"][rival]["lead"]
            assert abs(lead["point"] - want["point"]) < 1e-12
            assert np.allclose(lead["interval"], want["interval"], rtol=0, atol=1e-12)


def test_simulated_pool_is_reproducible():
    first = run.simulate("two_seed", "B3_behaviour", 11, inner=SMALL_INNER)
    again = run.simulate("two_seed", "B3_behaviour", 11, inner=SMALL_INNER)
    assert json.dumps(first) == json.dumps(again)
    assert first["swapped_pairs"] == int(run.mask("two_seed", "B3_behaviour", 11).sum())
    assert set(first["cells"]) == {f"{lv} {m}" for lv in run.LEVELS for m in run.METRICS}


def test_coverage_words_and_shares():
    assert run.coverage_word([0.90, 0.949]) == "undercovers"
    assert run.coverage_word([0.951, 0.99]) == "overcovers"
    assert run.coverage_word([0.93, 0.97]) == "not distinguishable from 0.95"
    assert run.coverage_word([0.93, 0.95]) == "not distinguishable from 0.95"
    exact = run.share(380, 400)
    assert exact["share"] == 0.95 and exact["interval"][0] < 0.95 < exact["interval"][1]
