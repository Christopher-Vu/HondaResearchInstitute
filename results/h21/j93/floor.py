"""Descriptive: a row's H21b floor-ratio margin over m23 (freeze-rule candidate B), with the freeze-rule code.

    PYTHONPATH=src python results/h21/j74/floor.py ROW AXES.json

Reads only the H21b section of rank-transfer.json (floor, primary units, m23's stored floor ratio as a gate).
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("freeze_rule", REPO / "results/h21/freeze-rule/run.py")
fr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fr)

row, path = sys.argv[1], Path(sys.argv[2])
h21b = json.loads((REPO / "results/h21/rank-transfer/rank-transfer.json").read_text())["h21b"]
primary, floor = h21b["primary_units"], h21b["floor"]
units = sorted(set(primary) | set(fr.rt.NAMED))
paths = {"m23": REPO / fr.rt.SEARCHED["m23"][0], row: path}
scores = fr.unit_draws("h21b", fr.rt.H21B, paths, units)
ratio = {r: fr.candidate_draws(scores[r], units, primary, floor)["B"] for r in paths}
assert abs(ratio["m23"][0] - h21b["rows"]["m23"]["floor_ratio"]) < fr.TOL, ratio["m23"][0]
margin = ratio[row] - ratio["m23"]
print(f"floor ratio {row} {ratio[row][0]:.3f}, m23 {ratio['m23'][0]:.3f}; margin {margin[0]:+.3f} "
      f"[{fr.interval(margin[1:])[0]:+.3f}, {fr.interval(margin[1:])[1]:+.3f}] (descriptive, H21b, pair bootstrap)")
