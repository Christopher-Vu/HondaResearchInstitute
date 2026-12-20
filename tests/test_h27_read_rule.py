"""H27's locked decision bars (protocol.md) and the pair bootstrap's clustering of a pair's seed copies (code audit r33)."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h27_read", REPO / "docs/research/experiments/h27-fresh-seeds/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
sv = sys.modules["score_views"]


def test_decision_bars_match_the_protocol_table():
    assert read.decide(299, 7, 3.0) == "untested"
    assert read.decide(393, 1, 3.0) == "untested"
    assert read.decide(300, 2, 1.7) == "held"
    assert read.decide(300, 2, 1.2) == "fell"
    assert read.decide(393, 7, 1.2706) == "no_conclusion"
    assert read.decide(393, 7, 1.6999) == "no_conclusion"


def test_bootstrap_draws_whole_pairs_with_all_their_seeds():
    routes = [{"id": f"{seed}{i}{role}", "pair": f"f2d-{i}-s{seed}" if seed == 25 else f"f2d-{i}", "role": role,
               "practice_gaps": [], "neighbourhood_of": [], "failed": False}
              for seed in (25, 26) for i in range(5) for role in ("pilot_slice", "pilot_neighbourhood")]
    pool = sv.build_pool({"m": sv.Model("m", routes)}, 300, 0)
    weights = pool.weights["m"]
    assert pool.n_pairs == 5
    assert (weights[0] == 1).all()
    for i in range(5):
        members = [n for n, r in enumerate(routes) if sv.pair_key(r) == f"f2d-{i}"]
        assert len(members) == 4
        assert (weights[:, members] == weights[:, members[:1]]).all()
    first_route_of_each_pair = [0, 2, 4, 6, 8]
    assert np.all(weights[1:, first_route_of_each_pair].sum(axis=1) == 5)
