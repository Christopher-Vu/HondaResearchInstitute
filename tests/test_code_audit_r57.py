"""Code audit r57's random cuts of D64's texts (results/h21/code-audit-20261228-r57/cuts.py): the fast cut takes the words that D64's own rule takes, and its weights are D64's weights."""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

AUDIT = Path(__file__).resolve().parents[1] / "results/h21/code-audit-20261228-r57"


@pytest.fixture(scope="module")
def cuts():
    sys.path.insert(0, str(AUDIT))
    spec = importlib.util.spec_from_file_location("cuts_r57", AUDIT / "cuts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    sys.path.remove(str(AUDIT))


@pytest.fixture(scope="module")
def cutter(cuts):
    d64, random = cuts.d64, np.random.default_rng(0)
    bank = ["the", "a", "of", "lane", "road", "truck", "cone", "slowly", "narrow", "bridge", "curve", "wet", "hill", "steep", "turned", "braked"]
    texts = [" ".join(random.choice(bank, 40)) + ". " + " ".join(random.choice(bank, 20)) for _ in range(30)]
    routes = [f"r{i}" for i in range(30)]
    words = [d64.words({"scene": t, "reason": t[:60], "mode": ""}) for t in texts]
    src = SimpleNamespace(words=words, texts={d64.FULL: [[w.stem for w in t] for t in words]}, routes=routes, unseen=np.arange(30) % 2 == 0,
                          model=SimpleNamespace(routes=[{"id": r, "pair": f"p{i // 6}"} for i, r in enumerate(routes)]))
    return cuts.Cutter(src)


def test_the_fast_cut_takes_what_the_rule_takes(cuts, cutter):
    for stems in (cutter.free[:3], cutter.free[3:7], cutter.free):
        listed = frozenset(cutter.stems[stems])
        by_rule = np.concatenate([cuts.d64.taken(t, listed) for t in cutter.src.words])
        assert by_rule.any()
        np.testing.assert_array_equal(~cutter.by_rule(stems), by_rule & ~cutter.never)


def test_the_weights_are_d64s(cuts, cutter):
    every = np.ones(len(cutter.stem), bool)
    np.testing.assert_allclose(cutter.weights(every).toarray(), cutter.fitted.transform(cutter.src.texts[cuts.d64.FULL]).toarray(), atol=1e-12)


def test_a_cut_takes_enough_weight_and_no_listed_word(cuts, cutter):
    for kind in ("as stored", "by the cut's own rule"):
        gone = cutter.cut(kind, np.random.default_rng(3))[1]
        assert gone >= cutter.target
        assert not np.isin(cutter.taken, cutter.names).any()
