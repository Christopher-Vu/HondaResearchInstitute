"""Label-free near-singleton check: group sizes of the average-linkage partition at each cut, and the cut of each axis.

    PYTHONPATH=src python results/h21/j93/partitions.py CACHE_W50 SOURCE.json [j93_isolation options as key=value]
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering

from discovery.j93_isolation import failing_only, m15_points, mass_dissimilarity

cache, source = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
settings = {k: int(v) for k, v in (a.split("=") for a in sys.argv[3:])}
ids, failing, points = m15_points(cache)
failing_points, _ = failing_only(points, failing, ids)
d = mass_dissimilarity(failing_points, **settings)
for k in range(2, 13):
    labels = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage="average").fit_predict(d)
    sizes = sorted(np.bincount(labels).tolist(), reverse=True)
    print(f"cut {k}: sizes {sizes}; groups of 1 or 2 routes: {sum(s <= 2 for s in sizes)}")
print("axes (cut, size):", [(a["name"].split(" cut ")[1].split()[0], len(a["rollouts"])) for a in source["axes"]])
