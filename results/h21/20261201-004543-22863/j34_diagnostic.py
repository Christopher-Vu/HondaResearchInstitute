import importlib.util, json
import numpy as np
spec = importlib.util.spec_from_file_location("j34", "docs/research/experiments/f2d-dev-simlingo/j34_consensus.py")
j34 = importlib.util.module_from_spec(spec); spec.loader.exec_module(j34)
POOL = "results/savio/f2d-h21b/pool"
ids, failing, views = j34.load_views(f"{POOL}/cache.npz", f"{POOL}/cache-w50.npz")
rng = np.random.default_rng(0); runs, used = [], []
for _ in range(j34.RUNS):
    name, view = views[int(rng.integers(len(views)))]; used.append(name); runs.append(j34.one_run(view, failing, rng))
fid = {r: i for i, r in enumerate(ids[i] for i in np.flatnonzero(failing))}
out = {}
for src in ["m23", "route-L8"]:
    axes = json.load(open(f"results/h21/20261201-004543-22863/axes/{src}.json"))["axes"]
    rows = []
    for a in axes:
        g = frozenset(fid[r] for r in a["rollouts"])
        per = {}
        for fam in ["route", "window6", "window50"]:
            sel = [r for r, u in zip(runs, used) if u.startswith(fam)]
            per[fam] = round(j34.recurrence(g, sel)[0], 3)
        allr = j34.recurrence(g, runs)
        rows.append({"size": len(g), "all": [round(x, 3) for x in allr], **per})
    out[src] = rows
j34axes = json.load(open("results/h21/20261201-004543-22863/axes/j34.json"))["axes"]
out["j34"] = []
for a in j34axes:
    g = frozenset(fid[r] for r in a["rollouts"]); per = {}
    for fam in ["route", "window6", "window50"]:
        per[fam] = round(j34.recurrence(g, [r for r, u in zip(runs, used) if u.startswith(fam)])[0], 3)
    out["j34"].append({"size": len(g), **per})
c = j34.coassociation(runs, len(fid)); off = c[np.triu_indices(len(c), 1)]
out["coassociation_quantiles_10_50_90_99"] = np.round(np.quantile(off, [.1, .5, .9, .99]), 3).tolist()
print(json.dumps(out, indent=1))
json.dump(out, open("results/h21/20261201-004543-22863/j34-diagnostic.json", "w"), indent=1)
