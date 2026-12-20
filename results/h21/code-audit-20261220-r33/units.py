"""Audit r33 check (run from the repo root with PYTHONPATH=src). Both unit rules on every local pool; scored-route definitions; twins; edges; duplicate records."""
import json, sys, subprocess, collections
from pathlib import Path
sys.path.insert(0, "results/h21/rescore-final")
from score_views import load_model, units_rule
POOLS = {"h21b": ("results/h21/h21b/manifest.json", "results/h21/h21b/routes.jsonl"),
         "h27-2": ("results/h27/manifest.json", "results/h27/routes.jsonl"),
         "h27-3": ("results/savio/f2d-h27/res3/manifest.json", "results/savio/f2d-h27/res3/routes.jsonl"),
         "simlingo-test": ("configs/rollout/f2d-test-simlingo.manifest.json", "results/savio/f2d-test-simlingo/routes.jsonl")}
for name, (m, r) in POOLS.items():
    recs = [json.loads(l) for l in Path(r).read_text().splitlines() if l.strip()]
    ids = collections.Counter(str(x["id"]) for x in recs)
    nulls = sum(1 for x in recs if "success" in x and x["success"] is None)
    dup = sum(1 for v in ids.values() if v > 1)
    model = load_model(name, Path(m), Path(r), None)
    new = units_rule(model)
    out = subprocess.run([sys.executable, "docs/research/experiments/f2d-unpooled/units_rule.py", m, r, "--model", "x"],
                         capture_output=True, text=True, env={"PYTHONPATH": "src"}, check=True).stdout.splitlines()
    old = sorted(t.split(":", 1)[1] for t in out[-1].split())
    roles = collections.Counter(e["role"] for e in json.loads(Path(m).read_text()))
    no_twin = [g for g, c in new["counts"].items() if c["twin"] == 0]
    pairs = {e["pair"] for e in json.loads(Path(m).read_text())}
    print(f"{name}: scored {len(model.ids)} failing {sum(x['failed'] for x in model.routes)} records {len(recs)} "
          f"success=None {nulls} dup-ids {dup} roles {dict(roles)} raw-pair-keys {len(pairs)} e.g. {sorted(pairs)[:2]}")
    print(f"  score_views {new['admitted']}\n  units_rule.py {old}\n  same {new['admitted'] == old} "
          f"ratio_edge {new['ratio_edge']} count_edge {new['count_edge']} types-without-twins {no_twin}")
