"""Audit r33 check (run from the repo root with PYTHONPATH=src). Pair bootstrap: what is resampled, how seeds cluster, weighted Jaccard vs replicated sets, an independent
bootstrap of m23 - B3-behaviour, empty-unit draws, and the percentile end rule."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, "results/h21/rescore-final")
import score_views as sv

def check_pool(name, m, r):
    model = sv.load_model(name, Path(m), Path(r), None)
    pool = sv.build_pool({name: model}, 2000, 0)
    w = pool.weights[name]
    keys = [sv.pair_key(x) for x in model.routes]
    groups = defaultdict(list)
    for i, k in enumerate(keys): groups[k].append(i)
    same = all((w[:, idx] == w[:, idx[:1]]).all() for idx in groups.values())
    # per draw, total of pair counts = n_pairs (each pair contributes its count once)
    first = [idx[0] for idx in groups.values()]
    totals = w[1:, first].sum(axis=1)
    seeds = defaultdict(set)
    for x in model.routes: seeds[sv.pair_key(x)].add(x.get("seed", re.search(r"-s(\d+)$", x["pair"]).group(1) if re.search(r"-s(\d+)$", x["pair"]) else x["id"][:2]))
    sizes = sorted({len(v) for v in groups.values()})
    print(f"{name}: pairs {pool.n_pairs} draw0 ones {bool((w[0] == 1).all())} routes-of-a-pair share weights {same} "
          f"sum of pair counts per draw min/max {totals.min():.0f}/{totals.max():.0f} routes per pair {sizes} "
          f"route-weight total per draw min/max {w[1:].sum(1).min():.0f}/{w[1:].sum(1).max():.0f}")
    return model, pool

model, pool = check_pool("h27", "results/h27/manifest.json", "results/h27/routes.jsonl")
check_pool("h21b", "results/h21/h21b/manifest.json", "results/h21/h21b/routes.jsonl")
check_pool("h27-3", "results/savio/f2d-h27/res3/manifest.json", "results/savio/f2d-h27/res3/routes.jsonl")

# the same stream for read.py: build_pool(.., 2000, 0) is called once and shared by all rows -> paired
read = json.loads(Path("results/h27/read.json").read_text())
primary = read["primary_units"]
idx = {r: i for i, r in enumerate(model.ids)}
w = pool.weights["h27"]
def axes_of(stem):
    (run,) = sv.read_axes(Path(f"results/h27/axes/{stem}.json"))
    return [frozenset(a) & set(idx) for a in run][:10]
gaps = {g: model.failing_slice(g) for g in primary}

# 1) weighted Jaccard == Jaccard on replicated sets (route copies tagged by copy number), draws 1..5
def replicated(s, weights):
    return {(r, c) for r in s for c in range(int(weights[idx[r]]))}
m23 = axes_of("m23")
mx = 0.0
gm = sv.membership([gaps[g] for g in primary], idx); am = sv.membership(m23, idx)
wj = sv.weighted_jaccard(am, gm, w[:6])
for d in range(1, 6):
    for a, ax in enumerate(m23):
        for g, gname in enumerate(primary):
            A, G = replicated(ax, w[d]), replicated(gaps[gname], w[d])
            u = A | G
            j = len(A & G) / len(u) if u else 0.0
            mx = max(mx, abs(j - wj[a, g, d]))
print("weighted Jaccard vs replicated sets, draws 1-5, max |diff|", mx)

# 2) draws in which a unit's failing slice routes all drop out (the unit scores 0 for every row)
gw = gm.astype(float) @ w[1:].T
print("draws with an empty unit:", {g: int((gw[i] == 0).sum()) for i, g in enumerate(primary)},
      "pairs holding each unit's failing slice routes:",
      {g: len({sv.pair_key(x) for x in model.routes if x["id"] in gaps[g]}) for g in primary})

# 3) independent bootstrap: own RNG, resample the 100 stripped pair keys, sets of route copies
def score(axes, weights):
    tot = 0.0
    for gname in primary:
        G = replicated(gaps[gname], weights); best = 0.0; s = 0.0
        for k in range(10):
            if k < len(axes):
                A = replicated(axes[k], weights); u = A | G
                best = max(best, len(A & G) / len(u) if u else 0.0)
            s += best
        tot += s / 10
    return tot / len(primary)
b3 = axes_of("b3_behaviour")
keys = sorted({sv.pair_key(x) for x in model.routes})
rng = np.random.default_rng(20261220)
deltas = []
for _ in range(1000):
    c = np.bincount(rng.integers(0, len(keys), len(keys)), minlength=len(keys))
    cnt = dict(zip(keys, c))
    wt = np.array([cnt[sv.pair_key(x)] for x in model.routes], float)
    deltas.append(score(m23, wt) - score(b3, wt))
deltas = np.array(deltas)
stored = read["scores"]["rows"]["m23"]["minus_B3_behaviour"]
print("independent 1,000-draw m23 - B3-behaviour: point", round(score(m23, np.ones(len(idx))) - score(b3, np.ones(len(idx))), 6),
      "interval", np.round(np.percentile(deltas, [2.5, 97.5]), 3), "stored", round(stored["delta"], 6), np.round(stored["interval"], 3))

# 4) percentile end rule sensitivity on the stored stream
rows = sv.score_unit_set(pool, {"m23": {"h27": Path("results/h27/axes/m23.json")}, "B3_behaviour": {"h27": Path("results/h27/axes/b3_behaviour.json")}},
                         {"h27": primary}, "B3_behaviour")
s = {n: sv.pooled_row(pool, {"h27": Path(f"results/h27/axes/{st}.json")}, {"h27": primary})["rank_averaged"]
     for n, st in (("m23", "m23"), ("B3", "b3_behaviour"))}
d = s["m23"][1:] - s["B3"][1:]
for meth in ("linear", "lower", "higher", "nearest"):
    print(meth, np.round(np.percentile(d, [2.5, 97.5], method=meth), 4))
