"""Independent recount for D25: regenerate the pair weights, refit m15-source and route-L8 with sklearn PCA and scipy
Ward called directly, replay the round robin, and score the first 50 draws of bootstrap seed 0 in plain Python loops.
Imports none of run.py, cache_methods.py, pool_axes.py, score_views, inflation or D21's code.

    /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23-refit/check.py > results/h21/h27-m15-vs-m23-refit/check.log
"""
import json
import re
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RES = REPO / "results/savio/f2d-h27/res3"
CACHES = REPO / "results/savio/f2d-h27/pooled3"
RECIPES = (("m15-source", "cache-w50.npz", 1), ("route-L8", "cache.npz", 0))  # summary index: route 0, window 1
LAYER, DIMS, CUTS, BUDGET, CHECKED = 8, 32, (2, 3, 5), 10, 50

routes_failed = {}
for line in (RES / "routes.jsonl").read_text().splitlines():
    rec = json.loads(line)
    if "success" in rec:
        routes_failed[rec["id"]] = not rec["success"]
manifest = [e for e in json.loads((RES / "manifest.json").read_text()) if e["id"] in routes_failed]
units = json.loads((REPO / "results/h27/read3.json").read_text())["primary_units"]
gaps = [{e["id"] for e in manifest if routes_failed[e["id"]] and e["role"] == "pilot_slice" and u in e["practice_gaps"]}
        for u in units]
pair_of = {e["id"]: re.sub(r"-s\d+$", "", e["pair"]) for e in manifest}
pairs = sorted(set(pair_of.values()))

rng = np.random.default_rng(0)
picks = rng.integers(0, len(pairs), size=(2000, len(pairs)))
pair_counts = [dict.fromkeys(pairs, 1)]
for row in picks[:CHECKED]:
    c = dict.fromkeys(pairs, 0)
    for i in row:
        c[pairs[i]] += 1
    pair_counts.append(c)

blocks, ids, failing = {}, None, None
for name, file, summary in RECIPES:
    with np.load(CACHES / file) as cache:
        blocks[name] = cache["driving_queries"][:, summary, LAYER].astype(np.float32)
        ids = cache["route_id"].tolist()
        failing = np.array([not json.loads(m)["success"] for m in cache["meta"]])


def zscore(x):
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def fit(x, fail, row_ids):
    z = zscore(PCA(n_components=DIMS, random_state=0).fit_transform(zscore(x)))
    where = [i for i in range(len(fail)) if fail[i]]
    tree = linkage(z[where], method="ward")
    schedule = [k for k in CUTS if k <= len(where)]
    schedule += list(range(max(CUTS) + 1, len(where) + 1))
    axes, seen = [], set()
    for step, k in enumerate(schedule):
        if step >= len(CUTS) and len(axes) >= BUDGET:
            break
        labels = fcluster(tree, t=k, criterion="maxclust")
        groups = []
        for c in sorted(set(labels.tolist())):
            groups.append({row_ids[where[j]] for j in range(len(where)) if labels[j] == c})
        groups.sort(key=len, reverse=True)
        for g in groups:
            if frozenset(g) not in seen:
                seen.add(frozenset(g))
                axes.append(frozenset(g))
    return axes[:BUDGET]


def jac(a, b):
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def round_robin(m15, l8):
    kept = []
    for rank in range(max(len(m15), len(l8))):
        for source, axes in (("m15", m15), ("l8", l8)):
            if rank < len(axes) and len(kept) < BUDGET and all(jac(axes[rank], k) < 0.8 for k, _ in kept):
                kept.append((axes[rank], source))
    return kept


def wjac(axis, gap, w):
    inter = sum(w[r] for r in axis if r in gap)
    union = sum(w[r] for r in axis | gap)
    return inter / union if union > 0 else 0.0


def rank_avg(axes, gap, w):
    best, total = 0.0, 0.0
    for k in range(BUDGET):
        if k < len(axes):
            best = max(best, wjac(axes[k], gap, w))
        total += best
    return total / BUDGET


saved = json.loads((HERE / "results.json").read_text())["seed0_first_draws"]
stored = {n: [frozenset(a["rollouts"]) for a in json.loads((REPO / f"results/h27/axes3/{n}.json").read_text())["axes"]]
          for n in ("m15-source", "route-L8", "m23")}
worst = 0.0
for d, pc in enumerate(pair_counts):
    counts = [pc[pair_of[r]] for r in ids]
    rows = [i for i, c in enumerate(counts) for _ in range(c)]
    row_ids = [ids[i] for i in rows]
    fail = failing[rows]
    m15 = fit(blocks["m15-source"][rows], fail, row_ids)
    l8 = fit(blocks["route-L8"][rows], fail, row_ids)
    m23 = round_robin(m15, l8)
    if d == 0:
        assert m15 == stored["m15-source"] and l8 == stored["route-L8"] and [a for a, _ in m23] == stored["m23"]
    w = {r: pc[pair_of[r]] for r in ids}
    views = {"src": m15, "kept": [a for a, s in m23 if s == "m15"],
             "slots": [a if s == "m15" else frozenset() for a, s in m23], "m23": [a for a, _ in m23]}
    s = {v: sum(rank_avg(axes, gap, w) for gap in gaps) / len(gaps) for v, axes in views.items()}
    got = {"G": s["src"] - s["m23"], "dropped": s["src"] - s["kept"], "delay": s["kept"] - s["slots"],
           "route_L8": s["slots"] - s["m23"]}
    for k, v in got.items():
        worst = max(worst, abs(v - saved[k][d]))
print(f"pairs {len(pairs)}, routes {len(ids)}, draws checked 0..{CHECKED}; draw 0 refit equals stored axes")
print(f"largest difference from results.json (row G and terms, rank-averaged): {worst:.2e}")
assert worst < 1e-12, worst
print("check passed")
