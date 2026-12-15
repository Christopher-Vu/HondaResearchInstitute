"""Independent recount of the point and the first 50 bootstrap draws (seed 0) of the row lead and its terms, in
plain Python loops (no run.py, score_views, inflation or D21 code). Weights are regenerated in plain numpy.

    /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23-ci/check.py > results/h21/h27-m15-vs-m23-ci/check.log
"""
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RES = REPO / "results/savio/f2d-h27/res3"
AXES = REPO / "results/h27/axes3"


def members(path):
    return [set(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]


def wjac(a, b, w):
    inter = sum(w[r] for r in a & b)
    union = sum(w[r] for r in a | b)
    return inter / union if union > 0 else 0.0


def rank_avg(axes, gap, w):
    best, total = 0.0, 0.0
    for k in range(10):
        if k < len(axes):
            best = max(best, wjac(axes[k], gap, w))
        total += best
    return total / 10


failed = {}
for line in (RES / "routes.jsonl").read_text().splitlines():
    rec = json.loads(line)
    if "success" in rec:
        failed[rec["id"]] = not rec["success"]
manifest = [e for e in json.loads((RES / "manifest.json").read_text()) if e["id"] in failed]
pair_of = {e["id"]: re.sub(r"-s\d+$", "", e["pair"]) for e in manifest}
pairs = sorted(set(pair_of.values()))
rng = np.random.default_rng(0)
picks = rng.integers(0, len(pairs), size=(2000, len(pairs)))
counts = [dict.fromkeys(pairs, 1.0)] + [dict(zip(pairs, np.bincount(row, minlength=len(pairs)).astype(float)))
                                        for row in picks[:50]]

units = json.loads((REPO / "results/h27/read3.json").read_text())["primary_units"]
src = members(AXES / "m15-source.json")
m23 = members(AXES / "m23.json")
labels = ["m15" if axis in src else "L8" for axis in m23]
views = {"src": src, "kept": [a for a, lab in zip(m23, labels) if lab == "m15"],
         "slots": [a if lab == "m15" else set() for a, lab in zip(m23, labels)], "m23": m23}
gaps = [{e["id"] for e in manifest if failed[e["id"]] and e["role"] == "pilot_slice" and u in e["practice_gaps"]}
        for u in units]

saved = json.loads((HERE / "results.json").read_text())["seed0_first_draws"]
worst = 0.0
for d, pc in enumerate(counts):
    w = {r: pc[pair_of[r]] for r in pair_of}
    s = {k: sum(rank_avg(axes, g, w) for g in gaps) / len(gaps) for k, axes in views.items()}
    mine = {"G": s["src"] - s["m23"], "dropped": s["src"] - s["kept"], "delay": s["kept"] - s["slots"],
            "route_L8": s["slots"] - s["m23"]}
    worst = max([worst] + [abs(mine[k] - saved[k][d]) for k in mine])
    if d < 4:
        print(f"draw {d:2d} G {mine['G']:+.4f} dropped {mine['dropped']:+.4f} delay {mine['delay']:+.4f} "
              f"L8 {mine['route_L8']:+.4f}")
print(f"pairs {len(pairs)}, draws checked {len(counts)}, largest gap to results.json {worst:.1e}")
assert worst < 1e-12
