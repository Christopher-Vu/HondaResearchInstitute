import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "docs/research/experiments/h28-fresh-captions"


def load(name):
    spec = importlib.util.spec_from_file_location(f"h28_{name}", ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("routes,units,missing,interval,expected", [
    (963, 7, 0.0, [0.001, 0.1], "replicates"),
    (963, 7, 0.0, [0.0, 0.1], "not_shown"),
    (963, 7, 0.0, [-0.1, -0.001], "reversed"),
    (299, 7, 0.0, [0.1, 0.2], "untested"),
    (963, 1, 0.0, [0.1, 0.2], "untested"),
    (963, 7, 0.21, [0.1, 0.2], "untested"),
])
def test_decide(routes, units, missing, interval, expected):
    assert load("read").decide(routes, units, missing, interval) == expected


def test_failed_calls_are_repeated_and_counted(tmp_path, monkeypatch):
    caption = load("caption")
    replies = iter([({}, {"models": [], "error": True}),
                    ({"scene": "s", "reason": "r", "mode": "m"}, {"models": ["x"], "error": False})])
    monkeypatch.setattr(caption, "ask", lambda content: next(replies))
    record = caption.answer("a", [], tmp_path / "a.json", "describe")
    assert record["ok"] and len(record["attempts"]) == 2
    assert json.loads((tmp_path / "a.json").read_text())["model"] == "x"
