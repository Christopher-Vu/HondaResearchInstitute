"""Label-free: spread of the early-route verifier's held-out AUROC over j38's candidates (j39)."""
import importlib.util, json
import numpy as np
from sklearn.decomposition import PCA
spec = importlib.util.spec_from_file_location("j38", "docs/research/experiments/f2d-dev-simlingo/j38_verify.py")
j38 = importlib.util.module_from_spec(spec); spec.loader.exec_module(j38)
POOL = "results/savio/f2d-h21b/pool"
ids, failing, views = j38.load(f"{POOL}/cache.npz", f"{POOL}/cache-w50.npz")
groups = []
for fam in j38.FAMILIES:
    for x in views[fam]:
        groups += [(fam, g) for g in j38.candidates(PCA(n_components=32, random_state=0).fit_transform(x)[failing])]
early = j38.standardise(np.hstack([PCA(n_components=16, random_state=0).fit_transform(x)[failing] for x in views["early"]]))
rows = j38.verified(list(dict.fromkeys(groups)), {"early": early}, int(failing.sum()), "early")
auc = np.array([r["auroc"] for r in rows])
out = {"candidates": len(rows), "auroc_quantiles_10_25_50_75_90": np.round(np.quantile(auc, [.1, .25, .5, .75, .9]), 3).tolist(),
       "share_auroc_above_0.95": round(float((auc > 0.95).mean()), 3)}
print(json.dumps(out)); json.dump(out, open("results/h21/20261201-004543-22863/j39-diagnostic.json", "w"), indent=1)
