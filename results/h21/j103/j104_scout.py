"""Label-free scout after j103's score: does j103's profile follow one energy level shared across scales?

    PYTHONPATH=src python results/h21/j103/j104_scout.py FRAMES_NPZ

Prints, over the failing routes: the median over components of the Spearman between log energies at each pair of
levels; the share of the standardised profile's variance that the per-route, per-component mean over levels carries;
and the share of the first principal component of the 64-feature profile.
"""
import json
import sys

import numpy as np
from scipy.stats import spearmanr

from discovery.j103_wavelet import LAYER, LEVELS, load, log_energy

j09, cm = load("j09_hmm"), load("cache_methods")
with np.load(sys.argv[1]) as f:
    failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
    raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64),
                                   f["n_frames"])
logs = log_energy(j09.scale_and_project(raw), LEVELS)  # (routes, levels, components)
z = cm.standardise(logs.reshape(len(logs), -1)).reshape(logs.shape)[failing]
for a in range(LEVELS):
    for b in range(a + 1, LEVELS):
        rho = np.median([spearmanr(logs[failing, a, c], logs[failing, b, c])[0] for c in range(logs.shape[2])])
        print(f"levels {2 ** (a + 1)} and {2 ** (b + 1)} frames: median Spearman over components {rho:.3f}")
shared = np.repeat(z.mean(1, keepdims=True), LEVELS, axis=1)
centred = z - z.mean(0)
print(f"share of profile variance in the per-component mean over levels: "
      f"{((shared - shared.mean(0)) ** 2).sum() / (centred ** 2).sum():.3f}")
flat = centred.reshape(len(z), -1)
values = np.linalg.svd(flat, compute_uv=False) ** 2
print(f"first principal component share of the 64-feature profile: {values[0] / values.sum():.3f}; "
      f"first three {values[:3].sum() / values.sum():.3f}")
