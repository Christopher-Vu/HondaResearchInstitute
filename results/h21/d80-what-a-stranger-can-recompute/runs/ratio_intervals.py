"""Own script on committed files: m23's floor ratio with the committed bootstrap. Usage: ratio_intervals.py {h27b|h27u4}"""
import importlib.util, json, sys, time
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("frc", "results/h21/floor-ratio-ci/run.py")
frc = importlib.util.module_from_spec(spec); spec.loader.exec_module(frc)
from chance import method_free_floor, real_pool
from score_views import Model, admits, build_pool, load_model, pair_key, pooled_row
which = sys.argv[1]
if which == "h27b":
    axes = Path("results/h21/h27b-pca-solver/axes/seed0/m23.json")
    manifest = [e for s in (30, 31) for e in json.loads(Path(f"configs/rollout/f2d-h27-s{s}.manifest.json").read_text())]
    failing = {r for a in json.loads(axes.read_text())["axes"] for r in a["rollouts"]}
    counts = json.loads(Path("results/h21/h27b-check-20261224/results.json").read_text())["points"]["30+31"]["counts"]
    # every route of the manifest is listed: which 26 passing or lost routes were not scored is public by type only
    model = Model("p", [{**e, "failed": e["id"] in failing} for e in manifest])
    units = sorted(g for g, c in counts.items() if admits(*c) and g != "F2D_Wall")
    got = {g: [len(model.failing_slice(g)), c[0]] for g, c in counts.items()}
    print("failing", len(failing), "failing slices by type equal the stored counts:", all(a == b for a, b in got.values()))
else:
    axes = Path("results/h27/axes/m23.json")
    model = load_model("p", Path("results/h27/manifest.json"), Path("results/h27/routes.jsonl"), None)
    units = ["F2D_BadParking", "F2D_CustomObstacles", "F2D_FullyBlocked", "F2D_PedestriansOnRoad"]
print("units", units, "pairs", len({pair_key(r) for r in model.routes}))
def floor0(us): return method_free_floor(real_pool(model, us)["failing_gaps"], frc.FLOOR_DRAWS, 0)["best_size_mean"]
pool = build_pool({"p": model}, frc.DRAWS, 0)
score = pooled_row(pool, {"p": axes}, {"p": units})["rank_averaged"]
print("point", score[0] / floor0(units), "floor", floor0(units), flush=True)
rest = [u for u in units if u != "F2D_PedestriansOnRoad"]
if which == "h27b": print("without Ped", pooled_row(pool, {"p": axes}, {"p": rest})["rank_averaged"][0] / floor0(rest), flush=True)
gaps = real_pool(model, units)["failing_gaps"]
w = pool.weights["p"][:, [r["failed"] for r in model.routes]]
t = time.time()
floors = [floor0(units)]
for b in range(1, frc.DRAWS + 1):
    floors.append(frc.weighted_floor(gaps, w[b], np.random.default_rng((1, b))))
    if b == 20: print("seconds for 20 draws", round(time.time() - t, 1), flush=True)
ratio = score / np.array(floors)
print("interval", np.percentile(ratio[1:], [2.5, 97.5]), "seconds", round(time.time() - t))
