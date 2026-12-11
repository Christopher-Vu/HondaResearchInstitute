"""Post hoc, descriptive: running best Jaccard by pool position for one named unit, at the point estimate (H21b)."""
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("sv", "results/h21/rescore-final/score_views.py")
sv = importlib.util.module_from_spec(spec)
sys.modules["sv"] = sv  # dataclasses look the module up
spec.loader.exec_module(sv)
model = sv.load_model("h21b", Path("results/h21/h21b/manifest.json"), Path("results/h21/h21b/routes.jsonl"), None)
gap = model.failing_slice(sys.argv[1])
ids = set(model.ids)
print(sys.argv[1], "failing slice", len(gap))
for path in sys.argv[2:]:
    axes = sv.first_distinct([frozenset(r for r in a["rollouts"] if r in ids) for a in json.load(open(path))["axes"]])
    each = [round(sv.jaccard(a, gap), 3) for a in axes]
    print(Path(path).stem, "per axis", each, "rank-averaged", round(sv.rank_averaged_best_match(axes, gap), 3),
          "sizes", [len(a) for a in axes])
