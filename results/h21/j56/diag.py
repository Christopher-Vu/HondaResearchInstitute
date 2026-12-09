"""Label-free (activations and pass/fail only): the checks quoted in rows j56-j58. Writes diag/j56-diag.json."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

D = Path("docs/research/experiments/f2d-dev-simlingo")
spec = importlib.util.spec_from_file_location("j56_dmd", D / "j56_dmd.py")
j56 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j56)
j51 = j56.load("j51_swd")
cache, frames_file, out = sys.argv[1:4]
with np.load(cache) as c:
    failing = np.array([not json.loads(m)["success"] for m in c["meta"]])
    window = c["driving_queries"][:, 1, 8].astype(np.float32)
with np.load(frames_file) as f:
    frames = f["frames"][:, [int(v) for v in f["layers"]].index(8)].astype(np.float64)
    n_frames = f["n_frames"]
points, sequences = j51.m15_frame_clouds(window, frames, n_frames, 32, 0)
rows = np.flatnonzero(failing)
r2 = lambda x: round(float(x), 3)

# Before j56: how much of each route's centred motion the leading r singular directions hold (why r = 8).
spectra = [np.linalg.svd(sequences[i][:-1] - sequences[i][:-1].mean(0), compute_uv=False) for i in rows]
energy = np.array([np.cumsum(s ** 2)[[3, 7, 11, 15]] / np.sum(s ** 2) for s in spectra])
condition = np.array([s[0] / s[[3, 7, 11, 15]] for s in spectra])
rank_choice = {f"r{r}": {"median_energy": r2(np.median(energy[:, k])), "p10_energy": r2(np.percentile(energy[:, k], 10)),
                         "median_condition": r2(np.median(condition[:, k])), "max_condition": r2(condition[:, k].max())}
               for k, r in enumerate((4, 8, 12, 16))}

# Before j57's score: what the joined distance is made of.
fits = [j56.exact_dmd(sequences[i], 8) for i in rows]
operators = np.stack([fit["operator"].ravel() for fit in fits])
joined = j56.equal_blocks(points[rows], operators)
point_sq, operator_sq = pdist(joined[:, :32]) ** 2, pdist(joined[:, 32:]) ** 2
spread = lambda d: r2(np.percentile(d, 90) / np.percentile(d, 10))
j57_blocks = {"point_share_of_joined_sq_distance_variance": r2(np.var(point_sq) / (np.var(point_sq) + np.var(operator_sq))),
              "corr_point_vs_operator_sq_distances": r2(np.corrcoef(point_sq, operator_sq)[0, 1]),
              "p90_over_p10_operator": spread(pdist(operators)), "p90_over_p10_point": spread(pdist(points[rows]))}

# After j57's score: which part of the operator follows the route means.
projectors = []
for i in rows:
    before = sequences[i][:-1] - sequences[i][:-1].mean(0)
    u = np.linalg.svd(before.T, full_matrices=False)[0][:, :8]
    projectors.append((u @ u.T).ravel())
moduli = np.sort(np.abs(np.stack([fit["eigenvalues"] for fit in fits])), axis=1)[:, ::-1]
mean_gap, operator_gap = pdist(points[rows]), pdist(operators)
parts = {name: {"spearman_with_mean_distance": r2(spearmanr(pdist(x), mean_gap)[0]),
                "spearman_with_operator_distance": r2(spearmanr(pdist(x), operator_gap)[0])}
         for name, x in (("operator", operators), ("motion_subspace_projector", np.array(projectors)),
                         ("sorted_moduli", moduli))}
result = {"failing_routes": len(rows), "before_j56_rank_choice": rank_choice, "before_j57_score_blocks": j57_blocks,
          "after_j57_score_operator_parts": parts}
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result))
