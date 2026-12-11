"""Arithmetic that results/h21/median-reversal/run.py adds on top of freeze-rule."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "results/h21/median-reversal/run.py"
spec = importlib.util.spec_from_file_location("median_reversal", PATH)
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)


def scores(**units):
    return {f"unit:{u}:rank_averaged": v for u, v in units.items()}


def test_unit_margins_subtract_the_reference_per_unit():
    table = {"r": scores(A=0.5, B=0.2), "m": scores(A=0.1, B=0.3)}
    assert mr.unit_margins(table, "r", "m", ["A", "B"]) == pytest.approx({"A": 0.4, "B": -0.1})


def test_median_units_odd_and_even_counts():
    assert mr.median_units({"A": 3.0, "B": 1.0, "C": 2.0}) == ["C"]
    assert mr.median_units({"A": 4.0, "B": 1.0, "C": 2.0, "D": 3.0}) == ["C", "D"]
    assert mr.median_units({"B": 1.0, "A": 1.0, "C": 1.0}) == ["B"]  # ties broken by name


def test_variant_takes_the_median_of_margins_and_flags_a_removed_reversal():
    rows = ["m", "x", "y", "z"]
    units = {p: ["A", "B", "C"] for p in mr.POOLS}
    pool = {"m": scores(A=0, B=0, C=0), "x": scores(A=1, B=2, C=9), "y": scores(A=3, B=4, C=-9),
            "z": scores(A=5, B=6, C=0)}
    out = mr.variant({"h21b": pool, "h27": pool}, rows, "m", units)
    assert out["values"]["h21b"] == pytest.approx([0, 2, 3, 5])
    assert out["rho"] == pytest.approx(1.0)
    assert out["reversal_removed"]
    flipped = {r: scores(**{u: -v for u, v in ((k.split(":")[1], s) for k, s in pool[r].items())}) for r in rows}
    assert not mr.variant({"h21b": pool, "h27": flipped}, rows, "m", units)["reversal_removed"]
