"""Own script on committed files: fresh seeds 27 to 30, counts, units and two-seed floors."""
import json, sys
from pathlib import Path
sys.path[:0] = ["results/h21/rescore-final", "results/h21/chance-floor"]
from score_views import Model, unit_sets, units_rule, type_counts, admits
from chance import method_free_floor, real_pool
man = {s: json.loads(Path(f"configs/rollout/f2d-h27-s{s}.manifest.json").read_text()) for s in range(27, 32)}
src = json.loads(Path("results/h21/h27-three-seed-rank-transfer/h27x3-axes/j42-source.json").read_text())
scored = set(src["frames_from_split_to_end"])
failing = {r for a in json.loads(Path("results/h27/axes3/m23.json").read_text())["axes"] for r in a["rollouts"]}
table = {}
for l in open("results/h27/routes.jsonl"):
    r = json.loads(l); table[r["id"]] = not r["success"]
print("scored 27-29", len(scored), "failing", len(failing), "agrees with the route table of 27, 28:",
      all((i in scored) and ((i in failing) == f) for i, f in table.items()) and len(table) == sum(i[:2] != "29" for i in scored))
for s in (27, 28, 29): print("seed", s, "scored", sum(i[:2] == str(s) for i in scored), "failing", sum(i[:2] == str(s) for i in failing), "lost", 200 - sum(i[:2] == str(s) for i in scored))
def model(seeds): return Model("p", [{**e, "failed": e["id"] in failing} for s in seeds for e in man[s] if e["id"] in scored])
for seeds in ((27, 28), (27, 29), (28, 29)):
    m = model(seeds); units = unit_sets(units_rule(m)["admitted"], [])["primary"]
    print("A029", seeds, len(m.ids), len(units), round(method_free_floor(real_pool(m, units)["failing_gaps"], 2000, 0)["best_size_mean"], 5))
# A005: seeds 28 and 30. Seed 28 from the route table; seed 30's failing routes from the group files; its lost routes are not listed by id
f30 = {r for a in json.loads(Path("results/h21/h27b-pca-solver/axes/seed0/m23.json").read_text())["axes"] for r in a["rollouts"] if r[:2] == "30"}
print("seed 30 failing", len(f30))
