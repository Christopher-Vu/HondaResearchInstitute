"""Label-free: frame counts of the routes in each small j173 source group, and each failing route's mean JS distance
to the others by frame count (do short routes, with fewer windows, sit far from everyone?)."""
import json
import sys

import numpy as np
from scipy.stats import spearmanr

from discovery.j173_ordinal import source
from discovery.j158_sax import gated_inputs

cache, frames, m15, p, d, tau = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7])
ids, failing, _, clouds, _, _ = gated_inputs(*map(__import__("pathlib").Path, (cache, frames, m15)))
axes, distances, _, partition = source(clouds, failing, ids, "x", p, d, tau)
rows = np.flatnonzero(failing)
n = np.array([len(clouds[i]) for i in rows])
by_id = dict(zip([ids[i] for i in rows], n))
spread = distances.sum(1) / (len(rows) - 1)
print(json.dumps({
    "frames_in_axes_under_10_routes": [[int(by_id[r]) for r in a["rollouts"]] for a in axes if len(a["rollouts"]) < 10],
    "mean_js_to_others_short_vs_full_median": [round(float(np.median(spread[n < 50])), 4),
                                              round(float(np.median(spread[n == 50])), 4)],
    "spearman_frames_with_mean_js": round(float(spearmanr(n, spread)[0]), 4),
    "routes_under_50_frames_in_groups_under_10_at_cut_12": int(sum(
        (np.bincount(partition(12))[partition(12)] < 10)[n < 50])),
}))
