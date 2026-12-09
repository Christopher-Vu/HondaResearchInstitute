"""Label-free (activations and pass/fail only): how well archetypes fit the failing routes, whitened vs unwhitened."""
import importlib.util
import json
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("j48", "docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py")
j48 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j48)
with np.load(sys.argv[1]) as cache:
    failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])
    x = cache["driving_queries"][:, 1, j48.LAYER].astype(np.float32)
z = j48.cache_methods.embed("m03", x, failing, 32, 16, 0)
variance = z.var(0)
out = {"variance_share_top9_components": round(float(variance[:9].sum() / variance.sum()), 3)}
for name, view in (("whitened", j48.cache_methods.standardise(z)), ("unwhitened", z)):
    for k in (2, 3, 5):
        a, _, residual = j48.archetypes(view[failing].astype(np.float64), k)
        top = a.max(1)
        out[f"{name} k{k}"] = {"relative_residual": round(residual, 3), "median_top_weight": round(float(np.median(top)), 2),
                               "share_top_weight_at_least_0.5": round(float((top >= 0.5).mean()), 2),
                               "dominant_sizes": np.bincount(a.argmax(1), minlength=k).tolist()}
print(json.dumps(out, indent=1))
