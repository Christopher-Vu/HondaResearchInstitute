"""Descriptive, after both scores: each named unit's Jaccard with every m23 axis, and where j193 and j194 put that axis.

    PYTHONPATH=src python results/h21/j193/diag/unit_positions.py > results/h21/j193/diag/unit_positions.txt
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import jaccard, load_model  # noqa: E402

model = load_model("h21b", REPO / "results/h21/h21b/manifest.json", REPO / "results/h21/h21b/routes.jsonl", None)
axes = lambda name: [frozenset(a["rollouts"]) for a in json.load(open(HERE.parent / "axes" / f"{name}.json"))["axes"]]
m23 = axes("m23")
where = {name: {a: i + 1 for i, a in enumerate(axes(name))} for name in ("j193", "j194")}
for gap in ("F2D_CustomObstacles", "F2D_Wall", "F2D_PedestriansOnRoad"):
    unit = model.failing_slice(gap)
    print(gap, f"{len(unit)} failing routes")
    for i, a in enumerate(m23):
        if jaccard(a, unit) > 0:
            print(f"  m23 axis {i + 1} ({len(a)} routes): Jaccard {jaccard(a, unit):.3f}; "
                  f"j193 position {where['j193'][a]}, j194 position {where['j194'][a]}")
