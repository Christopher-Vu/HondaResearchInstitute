"""results/h21/paired-gap-coverage/run.py: the gap cells are D34's gap and bca-floor's cell, the end calls follow the
Bonferroni rule, and the fixed case and clear rules read as the protocol says."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/paired-gap-coverage/run.py"
spec = importlib.util.spec_from_file_location("paired_gap_coverage", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["paired_gap_coverage"] = run
spec.loader.exec_module(run)


def fake_pool(rng, shift: float, nan_at: int | None = None) -> tuple[dict, dict]:
    draws = {row: np.concatenate([[2.0 + shift], 2.0 + shift + rng.normal(0, 0.4, 2000)]) for row in run.ROWS}
    jack = {row: 2.0 + shift + rng.normal(0, 0.05, 50) for row in run.ROWS}
    if nan_at is not None:
        draws["m23"][nan_at] = np.nan
    return draws, jack


def test_gap_cells_are_d34_gap_and_cell():
    rng = np.random.default_rng(0)
    h21b, three = fake_pool(rng, 0.0, nan_at=7), fake_pool(rng, 0.6)
    cells = run.gap_cells(h21b, three)
    draws, jack = run.d34.gap(h21b[0], three[0]), run.d34.gap(h21b[1], three[1])
    for row in run.ROWS:
        want = run.d34.bca_floor.cell(draws[row], jack[row])
        got = cells[row]
        assert got["point"] == want["point"] == h21b[0][row][0] - three[0][row][0]
        assert got["percentile"] == want["interval"] and got["basic"] == want["basic"]
        assert got["bca"] == want["bca"]["interval"] and got["bca_z0"] == want["bca"]["z0"]
    assert cells["m23"]["undefined_draws"] == 1 and cells["m40"]["undefined_draws"] == 0


def miss(hits: int, n: int = 300) -> dict:
    return run.ic.share(hits, n)


def test_bonferroni_level_is_the_nine_cell_family():
    assert run.ic.BONFERRONI_LEVEL == pytest.approx(1 - 0.05 / 9)


@pytest.mark.parametrize("hits, call", [(0, "too wide"), (2, "not shown off"), (7, "not shown off"),
                                        (25, "too low")])
def test_end_call(hits, call):
    assert run.end_call(miss(hits), "too low") == call


def calls(bca="not shown off", percentile="not shown off", basic="not shown off", b3=None):
    upper = {"bca": bca, "percentile": percentile, "basic": basic}
    out = {m: {"m23": {"lower": "not shown off", "upper": upper[m]}} for m in run.METHODS}
    for m in run.METHODS:
        out[m]["B3_behaviour"] = {"lower": "not shown off", "upper": (b3 or upper)[m]}
    return out


@pytest.mark.parametrize("given, want", [
    (calls(bca="too low"), 1),
    (calls(bca="too low", percentile="too wide", basic="too wide"), 1),
    (calls(percentile="too wide", basic="too wide"), 2),
    (calls(bca="too wide", percentile="too wide", basic="too wide"), 2),
    (calls(percentile="too wide"), 3),
    (calls(), 3),
    (calls(bca="too wide", percentile="too low", basic="too wide"), 3)])
def test_case_rule(given, want):
    assert run.case(given) == want


def summary_with(upper_hits: dict[str, int], b3_hits: dict[str, int] | None = None) -> dict:
    def cell(hits):
        return {"lower_miss": miss(2), "upper_miss": miss(hits)}
    return {m: {"rows": {"m23": cell(upper_hits[m]), "m40": cell(2), "B3_behaviour": cell((b3_hits or upper_hits)[m])}}
            for m in run.METHODS}


def test_reading_is_clear_when_raw_ends_give_the_same_case():
    rescaled = summary_with({"percentile": 4, "basic": 6, "bca": 30})
    out = run.reading({"rescaled": rescaled, "raw": summary_with({"percentile": 2, "basic": 3, "bca": 40})})
    assert out["case"] == out["case_raw"] == 1 and out["clear"]
    assert out["closest_to_0.025"][0] == "basic" and out["control"].startswith("a property")


def test_reading_rests_on_rescaling_when_raw_ends_differ():
    rescaled = summary_with({"percentile": 4, "basic": 6, "bca": 30}, b3_hits={"percentile": 4, "basic": 6, "bca": 5})
    out = run.reading({"rescaled": rescaled, "raw": summary_with({"percentile": 2, "basic": 3, "bca": 9})})
    assert (out["case"], out["case_raw"], out["clear"]) == (1, 3, False)
    assert out["control"] == "specific to m23"
