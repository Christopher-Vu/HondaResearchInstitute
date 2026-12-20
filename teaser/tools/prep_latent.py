"""Real layer-10 activations of the 738-drive pool -> 3D layouts and one drive's 896 numbers for the film.

Usage: python3 tools/prep_latent.py <h1-features.npz> public/data
Groups come from route ids (suffix 32 = blacked-out camera slice, 38 = frozen camera slice), not the sealed key.
"""
import json
import sys

import numpy as np
from sklearn.manifold import TSNE

features, out = sys.argv[1], sys.argv[2]
f = np.load(features)
X, failed, ids = f["act"], f["failed"], f["ids"]
suffix = np.array([i[-2:] for i in ids])

z = (X - X.mean(0)) / (X.std(0) + 1e-6)
_, _, vt = np.linalg.svd(z, full_matrices=False)
pca = z @ vt[:3].T
tsne = TSNE(n_components=3, perplexity=30, random_state=7, init="pca").fit_transform(z)


def unit(p):
    p = p - p.mean(0)
    return (p / np.abs(p).max()).round(4).tolist()


group = np.where(failed & (suffix == "32"), "occluded", np.where(failed & (suffix == "38"), "frozen", np.where(failed, "crash", "safe")))
json.dump({"pca": unit(pca), "tsne": unit(tsne), "group": group.tolist()}, open(f"{out}/latent.json", "w"))

example = np.where(group == "occluded")[0][0]
values = X[example]
json.dump({"id": str(ids[example]), "values": (values / np.abs(values).max()).round(4).tolist()}, open(f"{out}/neurons.json", "w"))
print({g: int((group == g).sum()) for g in set(group)}, "example", ids[example])
