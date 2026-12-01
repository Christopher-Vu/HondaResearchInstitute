"""Label-free: spread of j38's cross-view held-out AUROC over all candidates, and how much the two summaries share."""
import importlib.util, json
import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import cross_val_predict
spec = importlib.util.spec_from_file_location("j38", "docs/research/experiments/f2d-dev-simlingo/j38_verify.py")
j38 = importlib.util.module_from_spec(spec); spec.loader.exec_module(j38)
POOL = "results/savio/f2d-h21b/pool"
ids, failing, views = j38.load(f"{POOL}/cache.npz", f"{POOL}/cache-w50.npz")
groups, verifiers = [], {}
for fam, blocks in views.items():
    for x in blocks:
        z = PCA(n_components=32, random_state=0).fit_transform(x)
        groups += [(fam, g) for g in j38.candidates(z[failing])]
    verifiers[fam] = j38.standardise(np.hstack([PCA(n_components=16, random_state=0).fit_transform(x)[failing] for x in blocks]))
uniq = list(dict.fromkeys(groups))
rows = j38.verified(uniq, verifiers, int(failing.sum()))
auc = np.array([r["auroc"] for r in rows]); size = np.array([len(r["members"]) for r in rows])
out = {"candidates": len(rows), "auroc_quantiles_10_25_50_75_90": np.round(np.quantile(auc, [.1, .25, .5, .75, .9]), 3).tolist(),
       "share_auroc_above_0.95": round(float((auc > 0.95).mean()), 3),
       "spearman_auroc_size": round(float(np.corrcoef(np.argsort(np.argsort(auc)), np.argsort(np.argsort(size)))[0, 1]), 3)}
# how well the route verifier block predicts the window verifier block (cross-fitted R2 per column, mean)
r2 = []
for j in range(verifiers["window50"].shape[1]):
    y = verifiers["window50"][:, j]
    p = cross_val_predict(RidgeCV(alphas=np.logspace(-2, 3, 12)), verifiers["route"], y, cv=5)
    r2.append(1 - ((p - y) ** 2).mean() / y.var())
out["window_from_route_cv_r2_mean"] = round(float(np.mean(r2)), 3)
print(json.dumps(out, indent=1))
json.dump(out, open("results/h21/20261201-004543-22863/j38-diagnostic.json", "w"), indent=1)
