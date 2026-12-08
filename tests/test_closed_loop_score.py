import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters/simlingo"))
spec = importlib.util.spec_from_file_location("cl_score", ROOT / "docs/research/experiments/closed-loop-s6/score.py")
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def write(root: Path, route: str, seed: int, status: str | None, collisions: int = 0, composed: float = 100.0):
    run = root / f"s{seed}" / route
    run.mkdir(parents=True)
    if status is None:
        return
    record = {"status": status, "infractions": {"collisions_vehicle": ["hit"] * collisions},
              "scores": {"score_route": 100.0, "score_penalty": 1.0, "score_composed": composed}, "meta": {}}
    (run / "result.json").write_text(json.dumps({"_checkpoint": {"records": [record]}}))


def test_a_lost_rollout_drops_its_pair_from_the_comparison(tmp_path):
    for arm, fails in (("A0", 1), ("A2", 0)):
        write(tmp_path / arm, "r1", 301, "Completed", collisions=fails)
        write(tmp_path / arm, "r2", 301, "Completed", collisions=fails)
    write(tmp_path / "A0", "r3", 301, "Completed", collisions=1)
    write(tmp_path / "A2", "r3", 301, "Failed - Agent crashed")
    result = score.compare(score.outcomes(tmp_path / "A0", None), score.outcomes(tmp_path / "A2", None),
                           score.failed, 100.0)
    assert result["pairs"] == 2 and result["dropped_pairs"] == 1 and result["estimate"] == 100.0


def test_the_bootstrap_resamples_routes_with_all_their_seeds():
    # one route with 9 seeds all +1, nine routes with one seed each at 0: route resampling weights the big route by
    # its draw count, so a resample that leaves it out has mean 0 and the spread is wide.
    routes = ["big"] * 9 + [f"r{i}" for i in range(9)]
    boot = score.cluster_bootstrap(routes, np.array([1.0] * 9 + [0.0] * 9), draws=2000)
    assert boot.min() == 0.0 and boot.max() > 0.5


def test_a_clear_reduction_passes_and_no_change_does_not():
    routes = [f"r{i}" for i in range(30) for _ in range(3)]
    assert score.cluster_bootstrap(routes, np.full(90, 20.0)).min() == 20.0
    diffs = np.tile([10.0, -10.0, 0.0], 30)
    p = (np.sum(score.cluster_bootstrap(routes, diffs) <= 0) + 1) / (score.DRAWS + 1)
    assert p == 1.0


@pytest.mark.parametrize("p_t,p_p,expected", [
    (0.01, 0.04, {"T": True, "P": True}),     # 0.01 <= 0.025, then 0.04 <= 0.05
    (0.03, 0.04, {"T": False, "P": False}),   # the smaller fails 0.025, so nothing passes
    (0.02, 0.2, {"T": True, "P": False}),
])
def test_holm_across_lanes_and_h2_at_its_h1_level(p_t, p_p, expected):
    def report(lane, p):
        return {"lane": lane, "H1": {"p_one_sided": p}, "H2": {"p_one_sided": 0.03}}
    decisions = score.holm([report("T", p_t), report("P", p_p)])
    assert {k: v["H1_passes"] for k, v in decisions.items()} == expected
    if expected["T"]:
        # T's H1 tested at 0.025 (smaller p), so its H2 p of 0.03 fails there
        assert decisions["T"]["H2_passes"] is False
    if expected["P"]:
        assert decisions["P"]["H1_level"] == 0.05 and decisions["P"]["H2_passes"] is True


def test_one_lane_alone_is_tested_at_alpha():
    decisions = score.holm([{"lane": "P", "H1": {"p_one_sided": 0.04}, "H2": {"p_one_sided": 0.04}}])
    assert decisions["P"]["H1_passes"] and decisions["P"]["H2_passes"]


def test_checks_scores_h3_on_dev_routes_only_and_never_overwrites(tmp_path):
    for arm, fails in (("A0", 1), ("A2", 0)):
        write(tmp_path / arm, "dev1", 501, "Completed", collisions=fails)
        write(tmp_path / arm, "dev2", 501, "Completed", collisions=fails)
        write(tmp_path / arm, "other", 501, "Completed", collisions=1 - fails)  # not on the dev list
    routes = tmp_path / "dev.txt"
    routes.write_text("lists/dev1.xml\nlists/dev2.xml\n")
    out = tmp_path / "checks.json"
    argv = ["score.py", "checks", "P", str(out), "--dev-routes", str(routes),
            "--dev", f"A0={tmp_path / 'A0'}", "--dev", f"A2={tmp_path / 'A2'}"]
    sys.argv = argv
    score.main()
    h3 = json.loads(out.read_text())["H3"]
    assert h3["pairs"] == 2 and h3["estimate"] == 100.0 and h3["descriptive"] is True
    with pytest.raises(FileExistsError):
        score.main()
