"""Label-free scout run after j91's score, before j92's row (output: j92-scout.txt). Activations and the m15 axes file
only. The two inline scripts as run, joined, with one no-op loop dropped."""
import json

import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import AffinityPropagation

from discovery import j91_affinity as j

# part 1: preference as multiples of min S, and the compactness of the 0.01-quantile groups
ids, failing, pts = j.m15_points("results/savio/f2d-h21b/pool/cache-w50.npz")
P, F = j.failing_only(pts, failing, ids)
S = -squareform(pdist(P, "sqeuclidean"))
off = S[~np.eye(len(P), dtype=bool)]
print("S min", round(off.min(), 1), "q0.01", round(np.quantile(off, .01), 1), "median", round(np.median(off), 1))


def run(pref):
    return AffinityPropagation(damping=0.9, max_iter=1000, convergence_iter=100, preference=pref,
                               affinity="precomputed", random_state=0).fit(S)


for mult in (1, 2, 4, 8, 16, 32, 64):
    m = run(off.min() * mult)
    print("pref = %2d x min S" % mult, round(off.min() * mult, 1), "iters", m.n_iter_, "K", len(m.cluster_centers_indices_),
          sorted(np.bincount(m.labels_).tolist(), reverse=True) if len(m.cluster_centers_indices_) else [])
lev = j.exemplar_levels(P, (0.01,), 0.9, 100)[0]
m15 = [frozenset(a["rollouts"]) for a in json.load(open("results/h21/j91/axes/m15-source.json"))["axes"]]
rows = []
for c, e in enumerate(lev["exemplars"]):
    members = np.flatnonzero(lev["labels"] == c)
    g = frozenset(F[i] for i in members)
    d2 = -S[members, e]
    within = -S[np.ix_(members, members)][np.triu_indices(len(members), 1)] if len(members) > 1 else np.array([0.0])
    best = max(len(g & x) / len(g | x) for x in m15)
    rows.append((len(members), round(float(d2.mean()), 1), round(float(within.mean()), 1), round(best, 2)))
print("q0.01 groups: size, mean sq dist to exemplar, mean within-group sq dist, best match to an m15 axis")
for r in sorted(rows, key=lambda r: -r[0]):
    print(r)

# part 2: scan between 1 and 2 x min S
print("scan between 1 and 2 x min S (damping 0.9, 100 quiet iterations)")
for mult in np.linspace(1.0, 2.0, 11):
    m = run(off.min() * mult)
    k = len(m.cluster_centers_indices_)
    print(round(mult, 1), "K", k, "iters", m.n_iter_, sorted(np.bincount(m.labels_).tolist(), reverse=True) if k else [])
