"""Label-free (activations and pass/fail only): what j62's and j63's distances read. Not scored, not a try.
Spearman of each distance with differences in path roughness (quadratic variation and path length of the 6 kept
components), cloud spread, and with the distance of the same feature after time-reversing each route."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

D = Path("docs/research/experiments/f2d-dev-simlingo")
spec = importlib.util.spec_from_file_location("j62_sig", D / "j62_sig.py")
j62 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j62)
_, _, points, clouds = j62.load("j59_topo").failing_clouds(Path(sys.argv[1]), Path(sys.argv[2]), 32, 0)
seqs = [c[:, :6] for c in clouds]
qv = np.array([np.sum(np.diff(s, axis=0) ** 2) for s in seqs])
length = np.array([np.sum(np.linalg.norm(np.diff(s, axis=0), axis=1)) for s in seqs])
spread = np.array([np.sqrt(((s - s.mean(0)) ** 2).sum(1).mean()) for s in seqs])
lag1 = np.median([np.mean([np.corrcoef(s[:-1, j] - s[:, j].mean(), s[1:, j] - s[:, j].mean())[0, 1] for j in range(6)])
                  for s in seqs])
out = {"median_lag1_autocorrelation_6_dims": round(float(lag1), 3),
       "median_quadratic_variation": round(float(np.median(qv)), 2), "median_path_length": round(float(np.median(length)), 2),
       "median_spread_6_dims": round(float(np.median(spread)), 2)}
for name, log in (("j62", False), ("j63", True)):
    dist = pdist(j62.features(seqs, log, False)[0])
    reversed_ = pdist(j62.features([s[::-1] for s in seqs], log, False)[0])
    rho = lambda x: round(float(spearmanr(dist, x)[0]), 4)
    out[name] = {"with_quadratic_variation_difference": rho(pdist(qv[:, None])),
                 "with_path_length_difference": rho(pdist(length[:, None])),
                 "with_spread_difference": rho(pdist(spread[:, None])),
                 "with_point_distance": rho(pdist(points)),
                 "with_time_reversed_feature": rho(reversed_)}
Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
