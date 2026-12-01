"""Label-free diagnostic of j28's own outputs (cache arrays, pass/fail; no key): are whole-route L8's compact groups
tight in j28's co-association, and does j28's top 10 hold them."""
import importlib.util
import json

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

spec = importlib.util.spec_from_file_location("j28", "docs/research/experiments/f2d-dev-simlingo/j28_scene.py")
j = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j)
P = "results/savio/f2d-h21b/pool"
d = j.read_views(f"{P}/cache.npz", f"{P}/cache-w50.npz")
fail = d["failing"]
fid = np.array(d["ids"])[fail]
f = j.coassoc_features([d["views"]["route-dq8"], d["views"]["win-vb"]], fail, 100, (2, 20), 0)[fail]
C = f @ f.T
ax = lambda p: [set(a["rollouts"]) for a in json.load(open(p))["axes"]]
route, j28 = ax("results/h21/j28/axes/route-L8.json"), ax("results/h21/j28/axes/j28.json")
pos = {r: i for i, r in enumerate(fid)}
jac = lambda a, b: len(a & b) / len(a | b)
out = {"j28_cut2_sizes": sorted(np.bincount(fcluster(linkage(f, "ward"), 2, "maxclust"))[1:].tolist()), "route_L8_axes": []}
for a in route:
    idx = [pos[r] for r in a]
    rest = [i for i in range(len(fid)) if i not in set(idx)]
    out["route_L8_axes"].append({"size": len(a), "within_coassoc": round(float(C[np.ix_(idx, idx)].mean()), 3),
                                 "to_rest_coassoc": round(float(C[np.ix_(idx, rest)].mean()), 3),
                                 "best_jaccard_in_j28": round(max(jac(a, b) for b in j28), 3)})
D = np.clip(1 - C, 0, None)
np.fill_diagonal(D, 0)
out["average_cut2_sizes"] = sorted(np.bincount(fcluster(linkage(squareform(D, checks=False), "average"), 2, "maxclust"))[1:].tolist())
print(json.dumps(out, indent=1))
