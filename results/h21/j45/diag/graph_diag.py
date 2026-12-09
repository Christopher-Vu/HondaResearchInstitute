"""Label-free diagnostic of j45's self-expressive graph (activations and pass/fail only; no route type read).

For PCA widths 32, 64, 128 and the raw 896 standardised units: nonzero weights per failing route, connected
components of the affinity graph, the residual of each route's own sparse rebuild, and the PCA variance share kept.
"""
import importlib.util
import json
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.decomposition import PCA

spec = importlib.util.spec_from_file_location("j45", "docs/research/experiments/f2d-dev-simlingo/j45_ssc.py")
j45 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j45)
cm = j45.cache_methods
with np.load(sys.argv[1]) as c:
    failing = np.array([not json.loads(m)["success"] for m in c["meta"]])
    x = cm.standardise(c["driving_queries"][:, 1, 8].astype(np.float32))
pca = PCA(random_state=0).fit(x)
share = np.cumsum(pca.explained_variance_ratio_)
out = {"pca_dims_for_variance": {f"{p}": int(np.searchsorted(share, p) + 1) for p in (0.5, 0.8, 0.9, 0.95)}}
for dims in (32, 64, 128, None):
    z = x if dims is None else cm.standardise(cm.embed("m03", x, failing, dims, 16, 0))
    u = j45.unit_rows(z[failing])
    coef = j45.self_expression(u, 20.0)
    nonzero = (np.abs(coef) > 1e-8).sum(0)
    n_comp, labels = connected_components(j45.subspace_affinity(coef) > 0, directed=False)
    sizes = sorted(np.bincount(labels).tolist(), reverse=True)
    resid = np.linalg.norm(u - (u.T @ coef).T, axis=1)
    out[str(dims or 896)] = {"variance_kept": round(float(share[dims - 1]) if dims else 1.0, 3),
                             "nonzero_median": float(np.median(nonzero)), "nonzero_max": int(nonzero.max()),
                             "components": n_comp, "component_sizes_top5": sizes[:5],
                             "rebuild_residual_median": round(float(np.median(resid)), 3)}
print(json.dumps(out, indent=1))
