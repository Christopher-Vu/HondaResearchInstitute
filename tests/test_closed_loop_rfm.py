import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "rfm", Path(__file__).parents[1] / "docs/research/experiments/closed-loop-r2/rfm.py")
rfm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rfm)


def test_rfm_caps_at_budget_share_and_uses_best_match_only():
    ranked = {"a": ["x", "y"], "b": ["x"], "c": ["y"], "d": []}
    fid = {"x": 5, "y": 4}
    # x: 2 of 4 failures but half the budget -> 0.5; y: 1 of 4 at fidelity 4/5 -> 0.2
    r = rfm.rfm(ranked, fid, {"x": 1, "y": 1}, 4)
    assert abs(r["rfm"] - 0.7) < 1e-12 and r["coverage"] == 0.75 and r["matched"] == {"x": 2, "y": 1}
    # budget below the failure share caps the credit: x gets 10% of frames for 50% of failures
    r = rfm.rfm(ranked, fid, {"x": 1, "y": 9}, 4)
    assert abs(r["rfm"] - (0.1 + 0.8 * 0.25)) < 1e-12
    # a failure whose best match is not in the arm falls to its next match
    assert rfm.rfm(ranked, fid, {"y": 1}, 4)["matched"] == {"y": 2}


def test_rfm_of_an_empty_arm_is_zero():
    assert rfm.rfm({"a": ["x"]}, {"x": 5}, {}, 1)["rfm"] == 0.0
