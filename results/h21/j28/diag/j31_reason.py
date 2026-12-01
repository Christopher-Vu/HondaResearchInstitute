"""Label-free diagnostic of j30's own outputs (cache arrays, pass/fail, failure step; no key): what splits j30's tree."""
import importlib.util
import json

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold, cross_val_predict

spec = importlib.util.spec_from_file_location("j28", "docs/research/experiments/f2d-dev-simlingo/j28_scene.py")
j = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j)
P = "results/savio/f2d-h21b/pool"
d = j.read_views(f"{P}/cache.npz", f"{P}/cache-w50.npz")
fail, beh, vb = d["failing"], d["behaviour"], d["views"]["win-vb"]
res = j.matched_residual(vb, beh, fail, 10)[fail]
raw = vb[fail]


def eta2(labels, y):
    return float(sum((labels == c).sum() * (y[labels == c].mean() - y.mean()) ** 2 for c in set(labels)) / ((y - y.mean()) ** 2).sum())


def r2(x, y):
    p = cross_val_predict(RidgeCV(alphas=np.logspace(-2, 3, 12)), x, y, cv=KFold(5))
    return float(1 - ((p - y) ** 2).sum() / ((y - y.mean()) ** 2).sum())


out = {}
for name, f in (("raw_win_vb", raw), ("j30_residual", res)):
    tree = linkage(f, "ward")
    labs = {k: fcluster(tree, k, "maxclust") for k in (2, 3, 5)}
    norm = np.linalg.norm(f, axis=1)
    out[name] = {"cut2_sizes": sorted(np.bincount(labs[2])[1:].tolist()),
                 "behaviour_R2_from_features_failing": round(float(np.mean([r2(f, beh[fail][:, c]) for c in range(beh.shape[1])])), 3),
                 "eta2_behaviour_on_cut5": round(float(np.mean([eta2(labs[5], beh[fail][:, c]) for c in range(beh.shape[1])])), 3),
                 "eta2_norm_on_cut2": round(eta2(labs[2], norm), 3),
                 "pc1_share": round(float(np.linalg.svd(f - f.mean(0), compute_uv=False)[0] ** 2 / ((f - f.mean(0)) ** 2).sum()), 3)}
nn_d = []
passing = np.flatnonzero(~fail)
for i in np.flatnonzero(fail):
    dist = np.sqrt(((beh[passing] - beh[i]) ** 2).sum(1))
    nn_d.append(np.sort(dist)[:10].mean())
pp = [np.sort(np.sqrt(((beh[passing] - beh[i]) ** 2).sum(1)))[1:11].mean() for i in passing]
out["mean_behaviour_distance_to_10_matches"] = {"failing": round(float(np.mean(nn_d)), 3), "passing_leave_one_out": round(float(np.mean(pp)), 3)}
print(json.dumps(out, indent=1))

ff = []
fi = np.flatnonzero(fail)
for i in fi:
    others = fi[fi != i]
    ff.append(np.sort(np.sqrt(((beh[others] - beh[i]) ** 2).sum(1)))[:10].mean())
out["mean_behaviour_distance_to_10_failing_matches"] = round(float(np.mean(ff)), 3)
print(json.dumps({"mean_behaviour_distance_to_10_failing_matches": out["mean_behaviour_distance_to_10_failing_matches"]}))
