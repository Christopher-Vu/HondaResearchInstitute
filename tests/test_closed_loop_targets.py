import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "targets", Path(__file__).parents[1] / "docs/research/experiments/closed-loop-s1/targets.py")
targets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(targets)


def test_adjusted_rand_known_values():
    a = {"1": 0, "2": 0, "3": 1, "4": 1}
    assert targets.adjusted_rand(a, a) == 1.0
    assert targets.adjusted_rand(a, {"1": 5, "2": 5, "3": 7, "4": 7}) == 1.0  # label names do not matter
    # sklearn.metrics.adjusted_rand_score([0,0,1,1],[0,1,0,1]) == -0.5
    assert abs(targets.adjusted_rand(a, {"1": 0, "2": 1, "3": 0, "4": 1}) + 0.5) < 1e-12
    # a route one run left unassigned is dropped from that pair only
    assert targets.adjusted_rand({**a, "5": 2}, a) == 1.0


def test_consensus_is_the_run_agreeing_most_with_the_others():
    def run(k, groups):
        return {"run": k, "modes": [{"name": f"m{i}", "members": g} for i, g in enumerate(groups)]}
    pool = {"captions": [{"id": i, "scene": "", "reason": "", "mode": ""} for i in "abcdef"],
            "runs": [run(0, ["ab", "cd", "ef"]), run(1, ["ab", "cdef"]), run(2, ["ab", "cd", "ef"]),
                     run(3, ["ace", "bdf"])]}
    out = targets.targets(pool)
    assert out["consensus_run"] == 0  # ties with run 2, broken by the lower index
    assert [m["size"] for m in out["modes"]] == [2, 2, 2]
