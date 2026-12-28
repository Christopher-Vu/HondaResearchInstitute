"""Code audit r56's own count of D63's null (results/h21/code-audit-20261228-r56/own.py), which h29.py uses on drives that cannot be checked in public:
the matched deal keeps drives per unit, every distinct deal comes once, and a score equals the one worked out by hand."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("own_r56", REPO / "results/h21/code-audit-20261228-r56/own.py")
own = importlib.util.module_from_spec(spec)
spec.loader.exec_module(own)

FAILING = {"a1": ("A", 2), "a2": ("A", 1), "b1": ("B", 2), "b2": ("B", 1), "b3": ("B", 1), "c1": ("C", 1)}  # C is no unit


def drive(pair, seed, unseen, failed, kind):
    return {"id": f"{pair}-{seed}-{unseen}", "pair": pair, "unseen": unseen, "failed": failed, "types": [kind]}


@pytest.fixture
def pool():
    drives = [drive(pair, seed, unseen, unseen and seed < failing, kind) for pair, (kind, failing) in FAILING.items() for seed in range(2) for unseen in (True, False)]
    lists = {"one group": [[["a1-0-True", "a1-1-True", "a2-0-True"]]], "two groups": [[["b1-0-True"], ["a1-0-True", "b2-0-True"]]]}
    return own.Pool(drives, lists, units=["A", "B"])


def test_matched_deals_keep_the_failing_drives_of_every_unit(pool):
    dealt = pool.deal("matched", 2000, np.random.default_rng(0))
    for unit, pairs, drives in ((0, 2, 3), (1, 3, 4)):
        assert ((dealt == unit).sum(axis=1) == pairs).all()
        assert ((dealt == unit) @ pool.failing == drives).all()
    assert (dealt[:, pool.pairs.index("c1")] == -1).all()


def test_every_distinct_matched_deal_comes_once(pool):
    listed = np.vstack(list(pool.every_deal("matched")))
    assert len(np.unique(listed, axis=0)) == len(listed) == pool.structure("matched")["distinct"] == 2 * 3
    seen = np.unique(pool.deal("matched", 2000, np.random.default_rng(1)), axis=0)
    assert {tuple(row) for row in seen} == {tuple(row) for row in listed}


def test_score_by_hand(pool):
    found = pool.scores(pool.unit[None])
    assert found["rank_averaged", "one group"][0] == pytest.approx((1 + 0) / 2)
    # unit A: 0 of place 1, then 1/4 of place 2 on; unit B: 1/4 of place 1, and the second group's 1/5 is lower
    assert found["rank_averaged", "two groups"][0] == pytest.approx((0.25 * 9 / 10 + 0.25) / 2)
    assert found["top10", "two groups"][0] == pytest.approx(0.25)
