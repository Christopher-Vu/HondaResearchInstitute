"""Label-free: per component of the chosen MPPCA fit, its frames, routes, noise variance and the frames' spread.

    PYTHONPATH=src python results/h21/j143/components.py CACHE_W50 FRAMES K Q

Refits j143's mixture (seed 0, as j143_mppca.source) and prints, smallest noise first, each component's weight, its
hard-assigned frames, the routes those frames come from, the largest single route's share, and its noise variance.
Reads activations only; outcomes are not read.
"""
import sys
from pathlib import Path

import numpy as np

from discovery import j123_aib, j143_mppca

cache, frames, k, q = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
_, _, _, clouds = j123_aib.route_clouds(cache, frames)
fit = j143_mppca.fit_mppca(np.concatenate(clouds), k, q)
owner = np.repeat(np.arange(len(clouds)), [len(c) for c in clouds])
hard = fit["resp"].argmax(1)
p = fit["params"]
print(f"K {k}, q {q}: log-likelihood {fit['trace'][-1]:.1f}, {len(fit['trace'])} iterations, noise floor "
      f"{j143_mppca.NOISE_FLOOR}")
print("component weight frames routes top_route_share noise_variance subspace_variance")
for i in np.argsort(p["noises"]):
    routes = np.bincount(owner[hard == i], minlength=len(clouds))
    frames_i = int(routes.sum())
    top = routes.max() / frames_i if frames_i else float("nan")
    print(i, round(float(p["weights"][i]), 4), frames_i, int((routes > 0).sum()), round(float(top), 2),
          f"{p['noises'][i]:.3g}", round(float(np.sum(p["tops"][i])), 2))
