"""Hand-checkable pools for the independent views rescorer (results/h21/rescore-final/score_views.py)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/rescore-final/score_views.py"
spec = importlib.util.spec_from_file_location("score_views", SCRIPT)
sv = importlib.util.module_from_spec(spec)
sys.modules["score_views"] = sv
spec.loader.exec_module(sv)

F = frozenset


def test_jaccard_of_two_empty_sets_is_zero():
    assert sv.jaccard(F(), F()) == 0.0


def test_rank_average_over_k_by_hand():
    gap = F("abcd")
    first, second = F("abxy"), F("abcx")
    assert sv.jaccard(first, gap) == pytest.approx(2 / 6)
    assert sv.jaccard(second, gap) == pytest.approx(3 / 5)
    # k = 1 sees 1/3; k = 2..10 see 3/5.
    assert sv.rank_averaged_best_match([first, second], gap) == pytest.approx((1 / 3 + 9 * 3 / 5) / 10)


def test_repeated_axis_is_dropped_before_ranking():
    gap, low, high = F("abcd"), F("ab"), F("abcd")
    axes = sv.first_distinct([low, low, high])
    assert axes == [low, high]
    assert sv.rank_averaged_best_match(axes, gap) == pytest.approx((0.5 + 9 * 1.0) / 10)


def test_only_ten_distinct_axes_count():
    gap = F("z")
    axes = sv.first_distinct([F(str(i)) for i in range(10)] + [gap])
    assert len(axes) == 10 and gap not in axes


def test_ratio_edge_admits_where_floats_would_not():
    # 6/10 against 4/10 is exactly 1.5x; in floats 0.6 >= 1.5 * 0.4 is False.
    assert not (6 / 10 >= 1.5 * (4 / 10))
    assert sv.admits(6, 10, 4, 10)
    assert not sv.admits(6, 10, 5, 12)  # 0.600 vs 1.5 * 0.417 = 0.625
    assert not sv.admits(4, 4, 0, 4)    # fewer than 5 failing
    assert sv.admits(5, 5, 0, 5)        # exactly 5 failing
    assert not sv.admits(5, 5, 0, 0)    # no twins scored


def test_weighted_jaccard_counts_repeated_routes():
    axes = np.array([[1, 1, 0]], dtype=bool)   # {a, b}
    gaps = np.array([[0, 1, 1]], dtype=bool)   # {b, c}
    weights = np.array([[1.0, 1.0, 1.0], [1.0, 2.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    got = sv.weighted_jaccard(axes, gaps, weights)[0, 0]
    assert got == pytest.approx([1 / 3, 2 / 3, 0.0, 0.0])


def write_pool(root: Path, name: str, routes: list[tuple]) -> tuple[str, str, str]:
    """routes: (id, role, gap, pair, failed); role is 'slice' or 'twin'."""
    manifest, outcomes = [], []
    for rid, role, gap, pair, failed in routes:
        manifest.append({"id": rid, "role": "pilot_slice" if role == "slice" else "pilot_neighbourhood",
                         "practice_gaps": [gap] if role == "slice" else [],
                         "neighbourhood_of": [gap] if role == "twin" else [], "pair": pair})
        outcomes.append({"id": rid, "success": not failed})
    outcomes.append({"id": "unscored", "scenario_skipped": True})
    (root / f"{name}-manifest.json").write_text(json.dumps(manifest))
    (root / f"{name}-routes.jsonl").write_text("\n".join(json.dumps(o) for o in outcomes))
    return name, str(root / f"{name}-manifest.json"), str(root / f"{name}-routes.jsonl")


def hand_pool(prefix: str = "") -> list[tuple]:
    """X: 6/10 slices fail vs 4/10 twins (exactly 1.5x). Y and Wall: 5/5 vs 0/5."""
    routes = []
    for i in range(10):
        routes += [(f"{prefix}xs{i}", "slice", "F2D_X", f"f2d-x{i}-s25", i < 6),
                   (f"{prefix}xt{i}", "twin", "F2D_X", f"f2d-x{i}-s26", i < 4)]
    for gap in ("Y", "Wall"):
        for i in range(5):
            routes += [(f"{prefix}{gap}s{i}", "slice", f"F2D_{gap}", f"f2d-{gap}{i}", True),
                       (f"{prefix}{gap}t{i}", "twin", f"F2D_{gap}", f"f2d-{gap}{i}", False)]
    return routes


def axes_file(root: Path, name: str, axes: list[list[str]]) -> str:
    path = root / f"{name}.json"
    path.write_text(json.dumps({"method": name, "axes": [{"name": str(i), "rollouts": a} for i, a in enumerate(axes)]}))
    return str(path)


def test_end_to_end_units_scores_and_pairs(tmp_path):
    model = write_pool(tmp_path, "m", hand_pool())
    row = axes_file(tmp_path, "row", [["xs0", "xs1", "xs2"], [f"Ys{i}" for i in range(5)]])
    rival = axes_file(tmp_path, "rival", [["xs0", "xs1", "xs2"]])
    report = sv.score(sv.parse_args(["--model", *model, "--row", "R", f"m={row}", "--row", "B3_behaviour",
                                     f"m={rival}", "--draws", "50"]))
    rule = report["units_rule"]["m"]
    assert rule["admitted"] == ["F2D_Wall", "F2D_X", "F2D_Y"]
    assert rule["ratio_edge"] == ["F2D_X"]
    assert rule["count_edge"] == ["F2D_Wall", "F2D_Y"]
    assert report["pairs_resampled"] == 20  # f2d-x{i}-s25 and -s26 are one pair
    assert report["coverage"]["m"] == {"routes": 40, "failing": 20}
    primary = report["unit_sets"]["primary"]["rows"]
    # X: 3/6 from k = 1. Y: 0 at k = 1, then 1. Wall is out of the primary set.
    assert primary["R"]["rank_averaged"] == pytest.approx((0.5 + 0.9) / 2)
    assert primary["R"]["top10"] == pytest.approx((0.5 + 1.0) / 2)
    assert primary["B3_behaviour"]["rank_averaged"] == pytest.approx(0.25)
    assert primary["R"]["minus_B3_behaviour"]["delta"] == pytest.approx(0.45)
    assert report["unit_sets"]["all_rule"]["rows"]["R"]["rank_averaged"] == pytest.approx(1.4 / 3)
    assert report["unit_sets"]["named"]["n_units"] == 0


def caption_file(root: Path, runs: list[list[list[str]]]) -> str:
    path = root / "caption.json"
    path.write_text(json.dumps({"caption": [{"run": r, "names": [], "axes": a} for r, a in enumerate(runs)]}))
    return str(path)


def test_caption_is_each_models_median_over_its_own_runs(tmp_path):
    one = write_pool(tmp_path, "one", hand_pool())
    two = write_pool(tmp_path, "two", hand_pool("b"))
    x_half, x_all = ["xs0", "xs1", "xs2"], [f"xs{i}" for i in range(6)]
    # Model one, primary units X and Y; run scores (0.5 + 0)/2, (1 + 0)/2, (0 + 0)/2 -> median 0.25.
    runs_one = caption_file(tmp_path, [[x_half], [x_all], []])
    runs_two_path = tmp_path / "two-caption.json"
    # Model two: X then Y: (1 + 0.9)/2 in every run -> 0.95.
    run = [["b" + r for r in x_all], [f"bYs{i}" for i in range(5)]]
    runs_two_path.write_text(json.dumps({"caption": [{"run": r, "axes": run} for r in range(3)]}))
    report = sv.score(sv.parse_args(["--model", *one, "--model", *two, "--draws", "20",
                                     "--row", "caption", f"one={runs_one}", f"two={runs_two_path}"]))
    cell = report["unit_sets"]["primary"]["rows"]["caption"]
    assert cell["rank_averaged"] == pytest.approx((2 * 0.25 + 2 * 0.95) / 4)
    assert cell["per_unit"]["one:F2D_X"] == pytest.approx(0.5)


def test_table_run_per_unit_numbers_need_not_average_to_the_score(tmp_path):
    one = write_pool(tmp_path, "one", hand_pool())
    x_half, x_all, y_all = ["xs0", "xs1", "xs2"], [f"xs{i}" for i in range(6)], [f"Ys{i}" for i in range(5)]
    # Runs on (X, Y): (0.5, 0.9), (1, 0), (0, 0). The run means are 0.7, 0.5, 0, so the lower-middle run is the second.
    runs = caption_file(tmp_path, [[x_half, y_all], [x_all], []])
    report = sv.score(sv.parse_args(["--model", *one, "--draws", "20", "--row", "caption", f"one={runs}"]))
    cell = report["unit_sets"]["primary"]["rows"]["caption"]
    assert cell["rank_averaged"] == pytest.approx(0.5)
    assert cell["per_unit"] == pytest.approx({"one:F2D_X": 0.5, "one:F2D_Y": 0.0})
    assert cell["per_unit_table_run"] == pytest.approx({"one:F2D_X": 1.0, "one:F2D_Y": 0.0})


def test_keep_limits_a_model_to_listed_routes(tmp_path):
    model = write_pool(tmp_path, "m", hand_pool())
    keep = tmp_path / "keep.txt"
    keep.write_text("\n".join(f"xs{i}" for i in range(10)))
    report = sv.score(sv.parse_args(["--model", *model, "--keep", f"m={keep}", "--draws", "5"]))
    assert report["coverage"]["m"] == {"routes": 10, "failing": 6}
    assert report["units_rule"]["m"]["admitted"] == []  # no twins left


def test_directive_files_are_read_by_supporting_episode(tmp_path):
    path = tmp_path / "B7_pool@L10_k64_s0@plain.json"
    path.write_text(json.dumps({"family": "B7_pool", "directive": {"method": "B7_pool", "axes": [
        {"supporting_episodes": [{"episode_id": "a"}, {"episode_id": "b"}]}]}}))
    assert sv.read_axes(path) == [[["a", "b"]]]
