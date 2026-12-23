"""H27b's read, checked on the seeds that already have outcomes (27 to 29) before seeds 30 and 31 do."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "docs/research/experiments/h27b-seeds-30-31/run.py"
SEED_PAIRS = REPO / "results/h21/h27-seed-pairs/run.py"
DATA = REPO / "results/savio/f2d-h27"
if not SEED_PAIRS.exists():
    pytest.skip("H27 seed-pairs code not present", allow_module_level=True)
spec = importlib.util.spec_from_file_location("h27b_run", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["h27b_run"] = run
spec.loader.exec_module(run)
needs_data = pytest.mark.skipif(not (DATA / "res3/manifest.json").exists(), reason="H27 data not present")
LOCKED = REPO / "results/h27"
THREE = run.Cell("s27-29", (27, 28, 29), DATA / "res3", LOCKED / "axes3", LOCKED / "read3.json")


@pytest.fixture(autouse=True)
def few_draws(monkeypatch):
    monkeypatch.setattr(run.seed_pairs.floor_ratio_ci, "DRAWS", 3)


@pytest.mark.parametrize("routes,units,ratio,expected", [
    (299, 5, 2.5, "untested"), (300, 1, 2.5, "untested"), (300, 2, 1.7, "high"), (400, 5, 1.2, "low"),
    (400, 5, 1.21, "no_conclusion"), (400, 5, 1.699, "no_conclusion")])
def test_decision_bars(routes, units, ratio, expected):
    assert run.decide(routes, units, ratio) == expected


def test_sentences_and_bars_are_the_protocols():
    protocol = (SCRIPT.parent / "protocol.md").read_text()
    assert all(f'"{sentence}"' in protocol for sentence in run.SENTENCES.values())
    assert f"R >= {run.HIGH}" in protocol and f"R <= {run.LOW}" in protocol


@needs_data
def test_refit_pools_reproduce_both_h27_reads():
    two = next(c for c in run.cells(DATA) if c.name == "s27-28")
    assert run.score(two)["primary"]["ratios"]["m23"]["point"] == pytest.approx(1.27, abs=0.005)
    assert run.score(THREE)["primary"]["ratios"]["m23"]["point"] == pytest.approx(2.78, abs=0.005)


@needs_data
def test_fixed_groups_reproduce_d29():
    fixed = run.Cell("fixed", (27, 28), THREE.res, THREE.axes, None)
    recorded = json.loads((REPO / "results/h21/h27-three-seed-sens/results.json").read_text())
    expected = recorded["family_2"]["folds"]["drop29"]["primary"]["rows"]["m23"]["ratio"]
    assert run.score(fixed)["primary"]["ratios"]["m23"]["point"] == pytest.approx(expected, abs=1e-9)


@needs_data
def test_a_wrong_read_stops_the_run():
    with pytest.raises(ValueError, match="gate failed"):
        run.score(run.Cell("bad", (27, 28, 29), THREE.res, THREE.axes, LOCKED / "read.json"))


@needs_data
def test_per_seed_counts_match_the_report():
    counts = run.per_seed(THREE)
    assert {s: (c["scored"], c["lost"], c["failing"]) for s, c in counts.items()} == {
        27: (199, 1, 61), 28: (194, 6, 65), 29: (196, 4, 62)}
