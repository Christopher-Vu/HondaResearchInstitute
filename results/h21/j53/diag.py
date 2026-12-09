"""Label-free (activations and pass/fail only): what drives j53's DTW distance. Writes diag/j53-diag.json."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

D = Path("docs/research/experiments/f2d-dev-simlingo")
load = lambda n: (lambda s: (s.loader.exec_module(m := importlib.util.module_from_spec(s)), m)[1])(
    importlib.util.spec_from_file_location(n, D / f"{n}.py"))
j51, j53 = load("j51_swd"), load("j53_dtw")
cache, frames_file, source, out = sys.argv[1:5]
with np.load(cache) as c:
    failing = np.array([not json.loads(m)["success"] for m in c["meta"]])
    window = c["driving_queries"][:, 1, 8].astype(np.float32)
    ids = c["route_id"].tolist()
with np.load(frames_file) as f:
    frames = f["frames"][:, [int(v) for v in f["layers"]].index(8)].astype(np.float64)
    n_frames = f["n_frames"]
_, seqs = j51.m15_frame_clouds(window, frames, n_frames, 32, 0)
rows = np.flatnonzero(failing)
seqs = [seqs[i] for i in rows]
upper = np.triu_indices(len(rows), 1)
means = np.stack([s.mean(0) for s in seqs])
mean_gap = np.linalg.norm(means[:, None] - means[None], axis=2)
dtw = j53.dtw_matrix(seqs, 5)
swd = j51.sliced_wasserstein_matrix(seqs, 200, 0)
scatter = np.array([np.sqrt(((s - s.mean(0)) ** 2).sum(1).mean()) for s in seqs])
lag1 = lambda s: float(np.mean([np.corrcoef(c[:-1], c[1:])[0, 1] for c in (s - s.mean(0)).T]))
dev_lag1 = np.array([lag1(s) for s in seqs])
smooth = lambda s: np.stack([np.convolve(c, np.ones(5) / 5, "valid") for c in s.T], 1)
smooth_scatter = np.array([np.sqrt(((m - m.mean(0)) ** 2).sum(1).mean()) for m in map(smooth, seqs)])
row_mean = dtw.sum(1) / (len(rows) - 1)
small = [a for a in json.load(open(source))["axes"] if len(a["rollouts"]) <= 10]
position = {ids[r]: k for k, r in enumerate(rows)}
rank = lambda v: np.argsort(np.argsort(v)) / (len(v) - 1)
out_doc = {
    "spearman_dtw_vs_mean_distance": round(float(spearmanr(dtw[upper], mean_gap[upper])[0]), 3),
    "spearman_dtw_vs_j51_sliced": round(float(spearmanr(dtw[upper], swd[upper])[0]), 3),
    "median_mean_gap": round(float(np.median(mean_gap[upper])), 3),
    "median_dtw": round(float(np.median(dtw[upper])), 3),
    "median_scatter_rms": round(float(np.median(scatter)), 3),
    "median_lag1_autocorr_of_deviations": round(float(np.median(dev_lag1)), 3),
    "median_scatter_after_5_frame_moving_average": round(float(np.median(smooth_scatter)), 3),
    "spearman_route_mean_dtw_vs_scatter": round(float(spearmanr(row_mean, scatter)[0]), 3),
    "small_source_axes_scatter_rank": [[round(float(rank(scatter)[position[r]]), 2) for r in a["rollouts"]] for a in small],
    "small_source_axes_n_frames": [[int(n_frames[rows[position[r]]]) for r in a["rollouts"]] for a in small],
}
Path(out).write_text(json.dumps(out_doc, indent=1) + "\n")
print(json.dumps(out_doc))
