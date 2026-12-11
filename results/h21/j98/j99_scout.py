"""Label-free scout after j98's score: every xi-0.05 hierarchy group with its size, mean internal reachability, and
best-match Jaccard to m15's and m23's axes; then the order the source would take by density instead of size."""
import json
import sys

import numpy as np

from discovery import j98_optics
from discovery.j91_affinity import failing_only, m15_points

cache, m15_path, m23_path = sys.argv[1:4]
ids, failing, points = m15_points(cache)
fp, fids = failing_only(points, failing, ids)
model = j98_optics.fit(fp)
plot = model.reachability_[model.ordering_]
axes = lambda p: [frozenset(a["rollouts"]) for a in json.load(open(p))["axes"]]
m15, m23 = axes(m15_path), axes(m23_path)
J = lambda x, y: len(x & y) / len(x | y)
for xi in j98_optics.XI_SCHEDULE:
    clusters = j98_optics.hierarchy(model, xi)
    rows = []
    for s, e in clusters.tolist():
        g = j98_optics.interval_routes(model.ordering_, s, e, fids)
        dens = float(plot[s + 1:e + 1].mean()) if e > s else 0.0
        rows.append((len(g), round(dens, 2), round(float(plot[s]), 2), round(max(J(g, a) for a in m15), 2),
                     round(max(J(g, a) for a in m23), 2)))
    print(json.dumps({"xi": xi, "columns": "size, mean internal reachability, entry reachability, best m15, best m23",
                      "groups_by_size": sorted(rows, key=lambda r: (-r[0], r[1]))}))
    by_density = sorted((r for r in rows if r[0] < len(fids)), key=lambda r: (r[1], -r[0]))
    print(json.dumps({"xi": xi, "first_10_by_density": by_density[:10]}))
hier = [j98_optics.interval_routes(model.ordering_, s, e, fids) for s, e in j98_optics.hierarchy(model, 0.01).tolist()]
print(json.dumps({"m15_axis_best_match_anywhere_in_xi0.01_hierarchy":
                  [(len(a), round(max(J(a, g) for g in hier), 2)) for a in m15]}))
