"""Label-free diagnostic of j32's own outputs (cache arrays, pass/fail, failure step; no key): what its canonical pairs
carry. Per canonical dimension, cross-fitted ridge R^2 from the behaviour block (B3's nine kinematic features plus log
window-end step), over all routes."""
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
fail, beh = d["failing"], d["behaviour"]
shared, corr = j.cca_shared(d["views"]["win-vb"], d["views"]["win-dq8"], 8, 0.1)


def r2(x, y):
    p = cross_val_predict(RidgeCV(alphas=np.logspace(-2, 3, 12)), x, y, cv=KFold(5))
    return float(1 - ((p - y) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def eta2(labels, y):
    return float(sum((labels == c).sum() * (y[labels == c].mean() - y.mean()) ** 2 for c in set(labels)) / ((y - y.mean()) ** 2).sum())


labs = fcluster(linkage(shared[fail], "ward"), 5, "maxclust")
raw = d["views"]["win-vb"]
out = {"canonical_correlations": np.round(corr, 3).tolist(),
       "behaviour_R2_per_canonical_dim": [round(r2(beh, shared[:, c]), 3) for c in range(shared.shape[1])],
       "behaviour_R2_win_vb_pc1_to_8": [round(r2(beh, raw[:, c]), 3) for c in range(8)],
       "cut2_sizes_failing": sorted(np.bincount(fcluster(linkage(shared[fail], "ward"), 2, "maxclust"))[1:].tolist()),
       "eta2_behaviour_on_cut5_failing": round(float(np.mean([eta2(labs, beh[fail][:, c]) for c in range(beh.shape[1])])), 3)}
print(json.dumps(out, indent=1))
