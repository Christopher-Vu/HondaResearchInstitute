"""Label-free check of j86's subspaces (activations and pass/fail only, no score): how much is a failing route's
top-q frame subspace a property of the route, for q = 1 to 6 and for q = 3 after whitening the frames on every valid
frame of all routes? For each, on the 174 failing routes: the Spearman of the two halves' pairwise projector
distances (first and second half of each route's valid frames), each route's distance between its halves over the
median distance between routes, the median ratio of the q-th to the (q+1)-th squared singular value, and the Spearman
of whole-route projector distance with j86's (q = 3, unwhitened) and with m15's point distance.

    PYTHONPATH=src python results/h21/j86/diag.py CACHE_W50 FRAMES
"""
import json
import sys

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from discovery import j86_grassmann as g
from discovery.j76_sfa import LAYER, load

j09 = load("j09_hmm")
with np.load(sys.argv[2]) as f:
    failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
    raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                   f["n_frames"])
sequences = j09.scale_and_project(raw)
frames = np.concatenate(sequences)
values, vectors = np.linalg.eigh(np.cov(frames, rowvar=False))
whitened = [(s - frames.mean(0)) @ (vectors / np.sqrt(values)) for s in sequences]
m15_points = load("j59_topo").failing_clouds(sys.argv[1], sys.argv[2], 32, 0)[2]
rows = np.flatnonzero(failing)


def check(routes, q):
    bases, spectra = g.route_subspaces([routes[i] for i in rows], q, 0)
    whole = pdist(g.projector_coordinates(bases))
    first, second = (g.projector_coordinates(g.route_subspaces(
        [routes[i][half(len(routes[i]))] for i in rows], q, 0)[0]) for half in (lambda n: slice(0, n // 2),
                                                                                lambda n: slice(n // 2, n)))
    return whole, {"half_split_spearman": round(float(spearmanr(pdist(first), pdist(second))[0]), 3),
                   "half_split_within_over_between_median": round(float(
                       np.median(np.linalg.norm(first - second, axis=1)) / np.median(whole)), 3),
                   "ratio_q_to_next_median": round(float(np.median(spectra[:, q - 1] / spectra[:, q])), 2),
                   "captured_variance_share_median": round(float(np.median(spectra[:, :q].sum(1))), 3),
                   "spearman_with_m15_point_distance": round(float(spearmanr(whole, pdist(m15_points))[0]), 3)}


reference, _ = check(sequences, 3)
out = {}
for label, routes, q in [*((f"q{q}", sequences, q) for q in range(1, 7)), ("q3_whitened", whitened, 3)]:
    whole, row = check(routes, q)
    out[label] = row | {"spearman_with_j86_distance": round(float(spearmanr(whole, reference)[0]), 3)}
print(json.dumps(out, indent=1))
