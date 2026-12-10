"""Label-free: where m15's axes sit in j67's graph. Best-match Jaccard of each m15 axis to the graph's connected
components and to every gamma 1 community (not only the 10 kept), and the conductance of each gamma 1 community
(share of its edge ends that leave it; 0 = a whole component). Activations, pass/fail and route ids only."""
import importlib.util
import json
import sys

import networkx as nx
import numpy as np

spec = importlib.util.spec_from_file_location("j67", "docs/research/experiments/f2d-dev-simlingo/j67_community.py")
j67 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j67)
cache, frames, m15, k = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
ids, failing, points, _ = j67.load("j59_topo").failing_clouds(cache, frames, 32, 0)
fid = [ids[i] for i in np.flatnonzero(failing)]
graph = j67.mutual_knn_graph(points, k)
names = lambda parts: [{fid[i] for i in p} for p in parts]
components = names(c for c in nx.connected_components(graph) if len(c) > 1)
gamma1 = j67.communities(graph, 1.0, 0)
best = lambda axis, parts: round(max(len(axis & p) / len(axis | p) for p in parts), 2)
m15_axes = [set(a["rollouts"]) for a in json.load(open(m15))["axes"]]
norm = np.linalg.norm(points, axis=1)
print(json.dumps({
    "m15_sizes": [len(a) for a in m15_axes],
    "m15_best_jaccard_to_components": [best(a, components) for a in m15_axes],
    "m15_best_jaccard_to_all_gamma1": [best(a, names(gamma1)) for a in m15_axes],
    "gamma1_sizes": [len(c) for c in gamma1],
    "gamma1_conductance": [round(nx.conductance(graph, c), 3) if len(c) < len(graph) else 0 for c in gamma1],
    "gamma1_median_norm": [round(float(np.median(norm[list(c)])), 1) for c in gamma1],
    "median_norm_all_failing": round(float(np.median(norm)), 1),
    "median_norm_routes_in_no_gamma1_part": round(float(np.median(norm[[i for i in range(len(fid)) if all(i not in c for c in gamma1)]])), 1),
}))
