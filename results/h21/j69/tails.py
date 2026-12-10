"""Label-free: for FastICA at each component count, how each kept axis is made. Per axis: its size, how many routes
are beyond robust z 6 (the far tail), and its component's kurtosis. Activations, pass/fail and route ids only."""
import importlib.util
import json
import sys

import numpy as np
from scipy.stats import kurtosis, skew

spec = importlib.util.spec_from_file_location("j69", "docs/research/experiments/f2d-dev-simlingo/j69_ica.py")
j69 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j69)
cache, frames = sys.argv[1], sys.argv[2]
ids, failing, points, _ = j69.load("j59_topo").failing_clouds(cache, frames, 32, 0)
for components in [int(c) for c in sys.argv[3:]]:
    sources, converged = j69.ica_sources(points, components, 0)
    excess = kurtosis(sources, axis=0)
    rows = []
    for c in np.argsort(-excess)[:10]:
        z = j69.robust_z(sources[:, c] if skew(sources[:, c]) >= 0 else -sources[:, c])
        rows.append([round(float(excess[c]), 1), int((z > 2).sum()), int((z > 6).sum())])
    print(json.dumps({"components": components, "converged": bool(converged),
                      "top10_kurtosis_beyond2_beyond6": rows}))
