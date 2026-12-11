"""Label-free check of j83's covariances (activations and pass/fail only, no score): are they a property of the route
or of the 20 frames they were taken over? Failing routes with at least 40 valid frames get a covariance from the 20
frames before the window (frames -40 to -21) and from the window (-20 to -1); same PCA, same eps. Prints the Spearman
of the two windows' pairwise log-Euclidean distances, each route's early-to-late distance over the median distance
between routes, and best-match Jaccard of Ward axes from the two windows. Also, for a whole-run window, the Spearman of
the number of valid frames with log det and with the first principal direction of the tangent points.

    PYTHONPATH=src python results/h21/j83/diag.py FRAMES SHRINK
"""
import json
import sys

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from discovery import j83_spd
from discovery.j76_sfa import LAYER, load

j09, j71 = load("j09_hmm"), load("j71_motifs")
shrink = float(sys.argv[2])
with np.load(sys.argv[1]) as f:
    ids = [str(v) for v in f["route_id"].tolist()]
    failing = np.array([not json.loads(str(m))["success"] for m in f["meta"]])
    n_frames = np.asarray(f["n_frames"])
    raw = j09.sequences_from_block(f["frames"][:, [int(v) for v in f["layers"]].index(LAYER)].astype(np.float64), n_frames)
sequences = j09.scale_and_project(raw)
eps = j83_spd.shrinkage(j83_spd.route_covariances(sequences, 20), shrink)
long = np.flatnonzero(failing & (n_frames >= 40))
early = j83_spd.tangent(j83_spd.log_spd(j83_spd.route_covariances([sequences[i][-40:-20] for i in long], 20), eps))
late = j83_spd.tangent(j83_spd.log_spd(j83_spd.route_covariances([sequences[i] for i in long], 20), eps))
between = np.median(pdist(late))
own = np.linalg.norm(early - late, axis=1) / between
names = [ids[i] for i in long]
axes_early, axes_late = (j83_spd.ward_axes(p, names, "w") for p in (early, late))
whole = np.stack([np.cov(s, rowvar=False) for s in sequences])
whole_points = j83_spd.tangent(j83_spd.log_spd(whole[failing], j83_spd.shrinkage(whole, shrink)))
first = np.linalg.svd(whole_points - whole_points.mean(0), full_matrices=False)[2][0]
print(json.dumps({
    "valid_frames_all_routes": {"min": int(n_frames.min()), "median": float(np.median(n_frames)),
                                "share_at_50": round(float((n_frames == 50).mean()), 3)},
    "failing_routes_with_40_frames": int(len(long)),
    "spearman_pairwise_distance_early_vs_late": round(float(spearmanr(pdist(early), pdist(late))[0]), 3),
    "own_early_to_late_distance_over_median_between_routes": [round(float(q), 2) for q in np.quantile(own, [0.1, 0.5, 0.9])],
    "share_of_routes_nearer_their_own_early_window_than_median_route": round(float((own < 1).mean()), 3),
    "ward_axes_late_vs_early_best_match": [round(v, 2) for v in j71.best_match(axes_late, axes_early)],
    "whole_run_spearman_frames_with_logdet": round(float(spearmanr(n_frames[failing], np.linalg.slogdet(
        whole[failing] + j83_spd.shrinkage(whole, shrink) * np.eye(16))[1])[0]), 3),
    "whole_run_spearman_frames_with_first_direction": round(float(spearmanr(n_frames[failing],
                                                                            whole_points @ first)[0]), 3)}))
