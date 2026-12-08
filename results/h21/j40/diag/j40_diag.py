"""Label-free diagnostic of j40's own outputs (no key, no routes.jsonl, no manifest): reads the w50 cache and axis files."""
import importlib.util
import json
from pathlib import Path

import numpy as np
from sklearn.decomposition import NMF, PCA

spec = importlib.util.spec_from_file_location("j40", "docs/research/experiments/f2d-dev-simlingo/j40_nmf.py")
j40 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j40)
OUT = Path("results/h21/j40")
axes = lambda p: [set(a["rollouts"]) for a in json.load(open(p))["axes"]]
jac = lambda a, b: len(a & b) / len(a | b)

with np.load("results/savio/f2d-h21b/pool/cache-w50.npz") as c:
    ids = c["route_id"].tolist()
    failing = np.array([not json.loads(m)["success"] for m in c["meta"]])
    x = j40.standardise(c["driving_queries"][:, 1, 8].astype(np.float32))
    speed = np.nanmean(np.where(c["step"] > 0, c["ego_speed"], np.nan), axis=1)
z = j40.standardise(PCA(n_components=32, random_state=0).fit_transform(x))
parts = j40.signed_parts(z)
out = {}
for k in (2, 3, 5, 6, 8, 12, 16, 24):
    m = NMF(n_components=k, init="nndsvda", random_state=0, max_iter=5000, tol=1e-6)
    w = m.fit_transform(parts) * np.linalg.norm(m.components_, axis=1)
    top2 = np.sort(w, axis=1)[:, -2:]
    atom = w.argmax(1)
    sizes = sorted(np.bincount(atom[failing], minlength=k).tolist(), reverse=True)
    resid = np.linalg.norm(parts - m.transform(parts) @ m.components_) ** 2 / np.linalg.norm(parts) ** 2
    out[k] = {"failing_group_sizes": sizes, "relative_reconstruction_error": round(float(resid), 3),
              "median_top_over_second": round(float(np.median(top2[:, 1] / np.maximum(top2[:, 0], 1e-9))), 2)}
src, m15, rl8 = axes(OUT / "axes/j40-source.json"), axes(OUT / "axes/m15-source.json"), axes(OUT / "axes/route-L8.json")
out["m15_source_sizes"] = [len(a) for a in m15]
out["m15_axis_best_match_in_j40_source"] = [round(max(jac(a, b) for b in src), 2) for a in m15]
out["j40_source_axis_best_match_in_route_L8"] = [round(max(jac(a, b) for b in rl8), 2) for a in src]
fail_ids = np.array(ids)[failing]
grp = np.isin(np.array(ids), list(axes(OUT / "axes/j40-source.json")[0]))
out["K2_largest_group_mean_route_speed_vs_rest_of_failing"] = [round(float(np.nanmean(speed[grp])), 2),
                                                                round(float(np.nanmean(speed[failing & ~grp])), 2)]
(OUT / "diag/j40-diagnostic.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
