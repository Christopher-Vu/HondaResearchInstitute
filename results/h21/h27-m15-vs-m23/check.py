"""Independent recount of the full-pool numbers in results.json, in plain Python (no run.py, score_views or inflation).

    /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23/check.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RES = REPO / "results/savio/f2d-h27/res3"


def members(path):
    return [set(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def rank_avg(axes, gap):
    best, total = 0.0, 0.0
    for k in range(10):
        if k < len(axes):
            best = max(best, jac(axes[k], gap))
        total += best
    return total / 10


failed = {}
for line in (RES / "routes.jsonl").read_text().splitlines():
    rec = json.loads(line)
    if "success" in rec:
        failed[rec["id"]] = not rec["success"]
manifest = [e for e in json.loads((RES / "manifest.json").read_text()) if e["id"] in failed]
units = json.loads((REPO / "results/h27/read3.json").read_text())["primary_units"]
src = members(REPO / "results/h27/axes3/m15-source.json")
l8 = members(REPO / "results/h27/axes3/route-L8.json")
m23 = members(REPO / "results/h27/axes3/m23.json")
labels = []
for i, axis in enumerate(m23):
    labels.append("m15" if axis in src else "L8")
kept = [a for a, lab in zip(m23, labels) if lab == "m15"]
slots = [a if lab == "m15" else set() for a, lab in zip(m23, labels)]
saved = json.loads((HERE / "results.json").read_text())["full_pool"]
worst = 0.0
rows = {k: 0.0 for k in ("src", "kept", "slots", "m23")}
for unit in units:
    gap = {e["id"] for e in manifest if failed[e["id"]] and e["role"] == "pilot_slice" and unit in e["practice_gaps"]}
    s = {"src": rank_avg(src, gap), "kept": rank_avg(kept, gap), "slots": rank_avg(slots, gap), "m23": rank_avg(m23, gap)}
    for k in rows:
        rows[k] += s[k] / len(units)
    t = saved["per_unit"][unit]["rank_averaged"]
    mine = {"G": s["src"] - s["m23"], "dropped": s["src"] - s["kept"], "delay": s["kept"] - s["slots"],
            "route_L8": s["slots"] - s["m23"]}
    worst = max([worst] + [abs(mine[k] - t[k]) for k in mine])
    print(f"{unit:26s} G {mine['G']:+.4f} dropped {mine['dropped']:+.4f} delay {mine['delay']:+.4f} L8 {mine['route_L8']:+.4f}")
r = saved["row"]["rank_averaged"]
row = {"G": rows["src"] - rows["m23"], "dropped": rows["src"] - rows["kept"], "delay": rows["kept"] - rows["slots"],
       "route_L8": rows["slots"] - rows["m23"]}
worst = max([worst] + [abs(row[k] - r[k]) for k in row])
print(f"{'row':26s} G {row['G']:+.4f} dropped {row['dropped']:+.4f} delay {row['delay']:+.4f} L8 {row['route_L8']:+.4f}")
print(f"m15-source {rows['src']:.4f}  m23 {rows['m23']:.4f}  largest gap to results.json {worst:.1e}")
assert worst < 1e-12
