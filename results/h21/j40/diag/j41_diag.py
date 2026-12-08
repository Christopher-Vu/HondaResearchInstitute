"""Label-free check after j41 (axis files only, no key): do j41's atoms match m15's small window groups, and what does
the NMF source share with whole-route L8."""
import json
from pathlib import Path

OUT = Path("results/h21/j40")
axes = lambda p: [set(a["rollouts"]) for a in json.load(open(OUT / "axes" / p))["axes"]]
jac = lambda a, b: len(a & b) / len(a | b)
src, m15, rl8 = axes("j41-source.json"), axes("m15-source.json"), axes("route-L8.json")
out = {"m15_axis_sizes": [len(a) for a in m15],
       "m15_axis_best_match_in_j41_source": [round(max(jac(a, b) for b in src), 2) for a in m15],
       "j41_source_axis_best_match_in_route_L8": [round(max(jac(a, b) for b in rl8), 2) for a in src],
       "j41_source_axis_best_match_in_j40_source": [round(max(jac(a, b) for b in axes("j40-source.json")), 2) for a in src]}
(OUT / "diag/j41-diagnostic.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
