"""Own script on committed files: dev-pool ratios (seeds 24 to 26). Run from the export's root."""
import json, sys
import numpy as np
sys.path[:0] = ["results/h21/rescore-final", "results/h21/chance-floor"]
from pathlib import Path
from score_views import Model, Pool, pair_key, pooled_row, unit_sets, units_rule
from chance import method_free_floor, real_pool
R = Path("results/h21/robust-h21b")
manifest = json.loads((R / "manifest.json").read_text())
s24 = {}
for l in open("docs/research/data/h21_routes.jsonl"):
    r = json.loads(l); s24[r["id"]] = not r["success"]
groups = lambda p: [set(a["rollouts"]) for a in json.loads(Path(p).read_text())["axes"]]
failing = set().union(*groups(R / "full/axes/m23.json"))
scored = set(json.loads(Path("results/h21/j42/axes/j42-source.json").read_text())["frames_from_split_to_end"]) | set(s24)
seed = lambda e: int(e["base_id"].rsplit("-s", 1)[1]) if "-s" in e["base_id"] else 24
print("scored", len(scored), "failing", len(failing), "seed-24 table and groups agree:",
      {i for i, f in s24.items() if f} == {e["id"] for e in manifest if seed(e) == 24 and e["id"] in failing})
full = Model("p", [{**e, "failed": e["id"] in failing} for e in manifest if e["id"] in scored])
def level(model, axes, drop=None):
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    units = [u for u in units if u != drop]
    floor = method_free_floor(real_pool(model, units)["failing_gaps"], 2000, 0)["best_size_mean"]
    pool = Pool({"p": model}, {"p": np.ones((1, len(model.ids)))}, 100)
    return float(pooled_row(pool, {"p": Path(axes)}, {"p": units})["rank_averaged"][0]) / floor
for s in (24, 25, 26):
    m = Model("p", [r for r in full.routes if seed(r) == s])
    print("M147 seed", s, len(m.ids), sum(r["failed"] for r in m.routes), "m23", round(level(m, R / f"s{s}/axes/m23.json"), 4))
print("M148 m23 three seeds", round(level(full, R / "full/axes/m23.json"), 4))
print("A030 m40", round(level(full, R / "full/axes/m40.json"), 4), "without Ped", round(level(full, R / "full/axes/m40.json", "F2D_PedestriansOnRoad"), 4))
