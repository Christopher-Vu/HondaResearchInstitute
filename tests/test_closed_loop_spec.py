import importlib.util
from pathlib import Path

spec_path = Path(__file__).parents[1] / "docs/research/experiments/closed-loop-s2/spec.py"
_s = importlib.util.spec_from_file_location("cl_spec", spec_path)
cl = importlib.util.module_from_spec(_s)
_s.loader.exec_module(cl)

ALLOWED = cl.whitelist()
OBSTACLE = {"authorable": True, "reason": "r", "kind": "in_lane_obstacle", "weather": ["ClearNoon"],
            "expected_behaviour": "e",
            "params": {"blueprints": ["static.prop.box01", "walker.pedestrian.0001"], "count": [1, 3],
                       "spacing_m": [1, 2], "offset": [-0.2, 0.3], "yaw_deg": [0, 90], "distance_m": [40, 80],
                       "passing_lane": "either"}}


def test_whitelist_is_stock_only():
    assert "static.prop.constructioncone" in ALLOWED["props"]
    added = (Path(__file__).parents[1] / "results/closed-loop/blueprints-fail2drive-added.txt").read_text().split()
    assert not set(added) & set(sum(ALLOWED.values(), []))
    assert not any(i.startswith("walker.animal") for i in sum(ALLOWED.values(), []))


def test_validate_accepts_a_good_spec_and_names_each_problem():
    assert cl.validate(OBSTACLE, ALLOWED) == []
    bad = {**OBSTACLE, "params": {**OBSTACLE["params"], "blueprints": ["walker.animal.1001"], "count": [3, 1]}}
    errors = cl.validate(bad, ALLOWED)
    assert any("blueprints" in e for e in errors) and any("count" in e for e in errors)
    assert cl.validate({"authorable": False, "reason": "needs an image"}, ALLOWED) == []
    crossing = {**OBSTACLE, "kind": "crossing", "params": {"occluders": ["walker.pedestrian.0001"],
                                                           "crossing_angle_deg": [0, 0], "distance_m": [10, 20],
                                                           "side": ["right"]}}
    assert any("occluders" in e for e in cl.validate(crossing, ALLOWED))  # pedestrians only stand in the lane
    assert cl.validate({**OBSTACLE, "kind": "lead_brake", "params": {}}, ALLOWED) == []


def test_guard_reads_the_frozen_synonym_list():
    words = cl.synonyms()
    assert "hardbrake" in words and "rear-end" in words and "deer" in words
    assert cl.guard({"reason": "Pedestrians cross from behind a van.", "expected_behaviour": "Slow down."},
                    words) == ["pedestrian"]
    assert cl.guard({"reason": "A sofa lies on the road.", "expected_behaviour": "Pass it."}, words) == []


def test_prompts_format():
    text = cl.prompt("a target", ALLOWED)
    assert "a target" in text and "static.prop.box01" in text and '"params": {}' in text and "{" not in \
        text.split("The situation:")[0].replace('"params": {}', "")
    assert "{n}" not in (cl.HERE / "prompts/hazard_list.md").read_text().format(n=10)
