"""Audit r33 check (run from the repo root with PYTHONPATH=src). Monte Carlo spread of the m23 - B3-behaviour interval ends across bootstrap seeds, and the empty-unit convention."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "results/h21/rescore-final")
import score_views as sv
model = sv.load_model("h27", Path("results/h27/manifest.json"), Path("results/h27/routes.jsonl"), None)
primary = json.loads(Path("results/h27/read.json").read_text())["primary_units"]
idx = {r: i for i, r in enumerate(model.ids)}
gm = sv.membership([model.failing_slice(g) for g in primary], idx)
def per_unit(stem, w):
    (run,) = sv.read_axes(Path(f"results/h27/axes/{stem}.json"))
    am = sv.membership(sv.first_distinct([frozenset(r for r in a if r in idx) for a in run]), idx)
    return sv.run_unit_scores(am, gm, w)["rank_averaged"]  # (units, draws)
for seed in range(6):
    w = sv.build_pool({"h27": model}, 2000, seed).weights["h27"]
    a, b = per_unit("m23", w), per_unit("b3_behaviour", w)
    d = a.mean(0)[1:] - b.mean(0)[1:]
    alive = (gm.astype(float) @ w.T) > 0  # units with a failing slice route in the draw
    d2 = ((a - b) * alive).sum(0)[1:] / alive.sum(0)[1:]
    print(f"seed {seed}: stored rule {np.round(np.percentile(d, [2.5, 97.5]), 3)}  empty units dropped "
          f"{np.round(np.percentile(d2, [2.5, 97.5]), 3)}")
