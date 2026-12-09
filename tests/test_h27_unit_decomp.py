"""Per-unit decomposition of H27's m23 drop (results/h21/h27-unit-decomp/run.py), checked on hand numbers."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-unit-decomp/run.py"
spec = importlib.util.spec_from_file_location("h27_unit_decomp", SCRIPT)
decomp = importlib.util.module_from_spec(spec)
sys.modules["h27_unit_decomp"] = decomp
spec.loader.exec_module(decomp)
from score_views import Model  # noqa: E402  (on sys.path once run.py is loaded)


def test_terms_sum_to_the_ratio_change_with_unit_set_change():
    u21 = {"A": 0.3, "B": 0.1, "R": 0.2}
    u27 = {"A": 0.1, "B": 0.1, "N": 0.05}
    out = decomp.decompose(u21, u27, ["A", "B", "R"], ["A", "B", "N"], f21=0.1, f27=0.12)
    r21, r27 = 0.2 / 0.1, (0.25 / 3) / 0.12
    assert out["total"] == pytest.approx(r27 - r21)
    assert sum(out["terms"].values()) == pytest.approx(r27 - r21)
    assert out["terms"]["A"] == pytest.approx((0.1 - 0.3) / (2 * 0.1))
    assert out["terms"]["B"] == 0
    assert out["terms"]["N"] == pytest.approx((0.05 - 0.1) / (3 * 0.1))   # below H27's common mean pulls down
    assert out["terms"]["R"] == pytest.approx(-(0.2 - 0.2) / (3 * 0.1))   # equal to H21b's common mean: no effect
    assert out["h21b_only"] == ["R"] and out["h27_only"] == ["N"]


def test_same_units_and_floor_give_only_unit_terms():
    out = decomp.decompose({"A": 0.4, "B": 0.2}, {"A": 0.2, "B": 0.2}, ["A", "B"], ["A", "B"], 0.1, 0.1)
    assert out["terms"]["floor"] == 0
    assert out["share_of_total"]["A"] == pytest.approx(1.0)
    reading = decomp.carriers(out)
    assert reading["one_unit"] == "A" and not reading["unit_set_carries"] and not reading["spread"]


def test_spread_when_no_term_reaches_half():
    u21 = {u: 0.3 for u in "ABCD"}
    u27 = {u: 0.2 for u in "ABCD"}
    reading = decomp.carriers(decomp.decompose(u21, u27, list("ABCD"), list("ABCD"), 0.1, 0.1))
    assert reading["one_unit"] is None and reading["spread"]


def test_level_and_timing_parts_sum_to_the_unit_change():
    cell21 = {"rank_averaged": 0.36, "top10": 0.4, "timing": 0.9}
    cell27 = {"rank_averaged": 0.1, "top10": 0.2, "timing": 0.5}
    parts = decomp.level_timing(cell21, cell27)
    assert parts["level"] + parts["timing"] == pytest.approx(parts["change"])
    assert parts["level"] == pytest.approx(-0.2 * 0.9)


def test_best_axis_rank_size_and_overlap(tmp_path):
    routes = [{"id": f"r{i}", "pair": f"p{i // 2}-s{i % 2}", "failed": i < 6, "role": "pilot_slice", "practice_gaps": ["G"] if i < 4 else ["H"],
               "neighbourhood_of": []} for i in range(8)]
    model = Model("toy", routes)
    axes = tmp_path / "axes.json"
    axes.write_text(json.dumps({"axes": [{"rollouts": ["r4", "r5"]}, {"rollouts": ["r0", "r1", "r6"]},
                                         {"rollouts": ["r0", "r1", "r2", "r3"]}]}))
    out = decomp.unit_scores(model, axes, ["G", "H"])
    g = out["G"]
    assert g["top10"] == 1.0 and g["best_rank"] == 3 and g["best_axis_size"] == 4 and g["overlap"] == 4
    assert g["overlap_pairs"] == ["p0", "p0", "p1", "p1"]
    assert g["rank_averaged"] == pytest.approx((0 + 0.4 + 8 * 1.0) / 10)
    assert g["timing"] == pytest.approx(g["rank_averaged"])
    assert out["H"]["best_rank"] == 1 and out["H"]["top10"] == 1.0
