"""Audit r38's recount: the two readings of a group that reaches outside a seed subset, and the additive unit shares."""
import numpy as np

import score_r38 as s


def test_restrict_drops_a_second_emptied_group_and_moves_later_groups_up():
    run = [["a", "x"], ["y"], ["z"], ["b"]]
    ids = {"a", "b"}
    assert s.first_ten(run, ids, "restrict") == [frozenset("a"), frozenset(), frozenset("b")]
    assert s.first_ten(run, ids, "keep") == [frozenset("a"), frozenset(), frozenset(), frozenset("b")]


def test_shares_add_up_to_the_lead_in_every_draw():
    scored = object.__new__(s.Scored)
    rng = np.random.default_rng(38)
    scored.units = ["u1", "u2", "u3"]
    scored.caption = rng.random((6, 3, 40))
    scored.b3 = rng.random((3, 40))
    shares = scored.shares()
    assert shares["sum_error"] < 1e-12
    total = sum(np.array(v["delta"]) for v in shares["by_unit"].values())
    assert np.isclose(total, scored.lead()[0])
