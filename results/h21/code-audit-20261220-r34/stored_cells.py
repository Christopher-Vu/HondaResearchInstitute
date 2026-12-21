"""Code audit r34: every stored BCa cell read back. Stored levels against the adjusted-level formula applied to the
stored z0 and a, and the margin to the formula's pole (a (z0 + z) = 1), which bca-floor's bca() does not guard.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261220-r34/stored_cells.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from scipy.stats import norm

REPO = Path(__file__).resolve().parents[3]
FILES = ["results/h21/bca-floor/ratios.json", "results/h21/h27-three-seed-bca/results.json",
         "results/h21/interval-calibration/results.json", "results/h21/h27-interval-calibration/results.json",
         "results/h21/interval-calibration-size/results.json", "results/h21/paired-gap-coverage/results.json"]
Z = (norm.ppf(0.025), norm.ppf(0.975))


def cells(value):
    """(z0, a, stored levels or None) for every BCa cell in a JSON tree, in either stored layout."""
    if isinstance(value, dict):
        if "z0" in value and "acceleration" in value and "levels" in value:
            yield value["z0"], value["acceleration"], value["levels"]
        elif "bca_z0" in value and "bca_acceleration" in value:
            yield value["bca_z0"], value["bca_acceleration"], None
        for item in value.values():
            yield from cells(item)
    elif isinstance(value, list):
        for item in value:
            yield from cells(item)


def levels(z0: float, a: float) -> list[float]:
    return [float(norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z)))) for z in Z]


def main() -> None:
    out = {}
    for name in FILES:
        found = [c for c in cells(json.loads((REPO / name).read_text())) if c[0] is not None and c[1] is not None]
        with_levels = [c for c in found if c[2] is not None]
        worst = max((abs(x - y) for z0, a, lv in with_levels for x, y in zip(levels(z0, a), lv)), default=None)
        pole = max(a * (z0 + z) for z0, a, _ in found for z in Z) if found else None
        out[name] = {"bca_cells": len(found), "cells_with_levels": len(with_levels),
                     "largest_level_difference": worst, "largest_a_times_z0_plus_z": pole,
                     "largest_abs_a": max((abs(a) for _, a, _ in found), default=None),
                     "non_finite": sum(not (math.isfinite(z0) and math.isfinite(a)) for z0, a, _ in found)}
    text = (REPO / "results/h21/floor-ratio-ci/ratios.json").read_text()
    out["floor-ratio-ci NaN or Infinity in ratios.json"] = text.count("NaN") + text.count("Infinity")
    (Path(__file__).parent / "stored_cells.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
