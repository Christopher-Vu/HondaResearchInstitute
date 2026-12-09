"""Label-free (activations and pass/fail only): which landscape block drives j59's distance, and how each reads size."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

spec = importlib.util.spec_from_file_location("j59", "docs/research/experiments/f2d-dev-simlingo/j59_topo.py")
j59 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j59)
_, _, _, clouds = j59.failing_clouds(Path(sys.argv[1]), Path(sys.argv[2]), 32, 0)
features, _, _ = j59.topo_features(clouds, 5, 50)
half = features.shape[1] // 2
joint, branches, loops = pdist(features), pdist(features[:, :half]), pdist(features[:, half:])
spread = pdist(np.array([[np.sqrt(((c - c.mean(0)) ** 2).sum(1).mean())] for c in clouds]))
rho = lambda a, b: round(float(spearmanr(a, b)[0]), 4)
out = {"joint_vs_h0": rho(joint, branches), "joint_vs_h1": rho(joint, loops), "h0_vs_h1": rho(branches, loops),
       "h0_vs_spread_difference": rho(branches, spread), "h1_vs_spread_difference": rho(loops, spread),
       "h1_share_of_squared_pair_distance": round(float(np.mean(loops ** 2) / np.mean(joint ** 2)), 4)}
Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
print(out)
