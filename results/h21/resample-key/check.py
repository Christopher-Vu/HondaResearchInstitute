"""Independent recount of resample-key.json's decision statements. Imports neither run.py nor the scorer: its own
units rule, plain sets for the axes, its own cluster draws, weighted Jaccard and null-2 floor (same generator
protocol as chance.py and floor-ratio-ci, so values agree to 1e-9).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/resample-key/check.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SUFFIX = re.compile(r"-s\d+$")
SIZES = (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128)
BUDGET, DRAWS, FLOOR_DRAWS, TOL = 10, 2000, 2000, 1e-9
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
RES = {"h21b": "results/h21/h21b", "h27": "results/h27"}
AXES = {"h21b": "results/h21/h21b/axes", "h27": "results/h27/axes"}


def pair(r):
    return SUFFIX.sub("", r["pair"])


def load_routes(name):
    outcome = {}
    for line in (REPO / RES[name] / "routes.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if "success" in rec:
            outcome[rec["id"]] = not rec["success"]
    return [{**e, "failed": outcome[e["id"]]} for e in json.loads((REPO / RES[name] / "manifest.json").read_text())
            if e["id"] in outcome]


def primary_units(routes):
    counts = {}
    for r in routes:
        slice_ = r["role"] == "pilot_slice"
        for gap in (r["practice_gaps"] if slice_ else r["neighbourhood_of"]):
            c = counts.setdefault(gap, [0, 0, 0, 0])
            c[0 if slice_ else 2] += r["failed"]
            c[1 if slice_ else 3] += 1
    return sorted(g for g, (fs, ns, ft, nt) in counts.items()
                  if g != "F2D_Wall" and fs >= 5 and nt > 0 and 2 * fs * nt >= 3 * ft * ns)


def axes_of(name, stem, ids):
    data = json.loads((REPO / AXES[name] / f"{stem}.json").read_text())
    data = data.get("directive", data)
    kept = []
    for a in data["axes"]:
        members = a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]]
        axis = frozenset(m for m in members if m in ids)
        if axis not in kept:
            kept.append(axis)
        if len(kept) == BUDGET:
            break
    return kept


def labels(routes, key):
    if key == "route":
        return [r["id"] for r in routes]
    if key == "pair":
        return [pair(r) for r in routes]
    scenario = {pair(r): r["scenario"] for r in routes if r["role"] == "pilot_slice"}
    return [scenario[pair(r)] for r in routes]


def draw_weights(lab):
    clusters = sorted(set(lab))
    picks = np.random.default_rng(0).integers(0, len(clusters), size=(DRAWS, len(clusters)))
    counts = np.ones((DRAWS + 1, len(clusters)))
    for d in range(DRAWS):
        counts[d + 1] = np.bincount(picks[d], minlength=len(clusters))
    col = {c: i for i, c in enumerate(clusters)}
    return counts[:, [col[l] for l in lab]]


def best_match(axis_cols, gap_cols, w):
    """Rank-averaged best match of one unit, per draw. axis_cols: list of index arrays; gap_cols: index array."""
    gap_set, best, total = set(gap_cols.tolist()), np.zeros(w.shape[0]), np.zeros(w.shape[0])
    for k in range(BUDGET):
        if k < len(axis_cols):
            a = set(axis_cols[k].tolist())
            inter = w[:, sorted(a & gap_set)].sum(axis=1)
            union = w[:, sorted(a | gap_set)].sum(axis=1)
            best = np.maximum(best, np.divide(inter, union, out=np.zeros_like(inter), where=union > 0))
        total += best
    return total / BUDGET


def row_score(routes, units, axes, w):
    index = {r["id"]: i for i, r in enumerate(routes)}
    axis_cols = [np.array(sorted(index[m] for m in a), dtype=int) for a in axes]
    per_unit = []
    for u in units:
        gap = np.array([i for i, r in enumerate(routes)
                        if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]], dtype=int)
        per_unit.append(best_match(axis_cols, gap, w))
    return np.mean(per_unit, axis=0)


def sizes_for(n):
    return [s for s in sorted(set(SIZES) | {n // BUDGET}) if BUDGET * s <= n]


def null2_mean(gaps, w, idx):
    """gaps (units, m) float, w (m,), idx (draws, 10, s) route positions: mean over draws of the floor score."""
    gw = gaps * w
    inter = gw[:, idx].sum(axis=-1)                              # (units, draws, 10)
    union = w[idx].sum(axis=-1)[None] + gw.sum(axis=1)[:, None, None] - inter
    jac = np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)
    return float(np.maximum.accumulate(jac, axis=2).mean())


def floor_point(gaps):
    n = gaps.shape[1]
    best = -1.0
    for s in sizes_for(n):
        rng = np.random.default_rng(0)
        idx = np.stack([rng.permutation(n)[:BUDGET * s] for _ in range(FLOOR_DRAWS)]).reshape(FLOOR_DRAWS, BUDGET, s)
        best = max(best, null2_mean(gaps, np.ones(n), idx))
    return best


def floor_draw(gaps, w, b):
    present = w > 0
    g, wp = gaps[:, present], w[present]
    order = np.argsort(np.random.default_rng((1, b)).random((FLOOR_DRAWS, wp.size)), axis=1)
    return max(null2_mean(g, wp, order[:, :BUDGET * s].reshape(FLOOR_DRAWS, BUDGET, s)) for s in sizes_for(wp.size))


def pool(name, key):
    routes = load_routes(name)
    units = primary_units(routes)
    ids = {r["id"] for r in routes}
    w = draw_weights(labels(routes, key))
    scores = {row: row_score(routes, units, axes_of(name, stem, ids), w) for row, stem in ROWS.items()}
    failing = [i for i, r in enumerate(routes) if r["failed"]]
    gaps = np.array([[float(routes[i]["role"] == "pilot_slice" and u in routes[i]["practice_gaps"]) for i in failing]
                     for u in units])
    floors = np.array([floor_point(gaps)] + [floor_draw(gaps, w[b, failing], b) for b in range(1, DRAWS + 1)])
    return scores, floors


def stats(values, null):
    lower, upper = np.percentile(values[1:], 2.5), np.percentile(values[1:], 97.5)
    cls = "above" if lower > null else "below" if upper < null else "includes"
    return {"point": values[0], "median": float(np.median(values[1:])), "lower": lower, "upper": upper, "class": cls}


def decision_values(scored):
    out = {}
    for pool_name, first in (("h21b", 0), ("h27", 2)):
        s, f = scored[pool_name]
        out[f"D{first + 1}"] = (s["m23"] - s["B3_behaviour"], 0.0)
        out[f"D{first + 2}"] = (s["m23"] - s["B3_infraction"], 0.0)
    out["D5"] = (scored["h21b"][0]["m23"] / scored["h21b"][1] - scored["h27"][0]["m23"] / scored["h27"][1], 0.0)
    for pool_name, first in (("h21b", 6), ("h27", 11)):
        s, f = scored[pool_name]
        for i, row in enumerate(ROWS):
            out[f"D{first + i}"] = (s[row] / f, 1.0)
    return out


def main():
    recorded = json.loads((HERE / "resample-key.json").read_text())
    stored = {(c["id"], c["key"]): c for c in recorded["statements"] if c["id"]}
    classes, worst = {}, 0.0
    for key in ("route", "pair", "scenario"):
        scored = {name: pool(name, key) for name in RES}
        for sid, (values, null) in decision_values(scored).items():
            mine, theirs = stats(values, null), stored[(sid, key)]
            for field in ("point", "median", "lower", "upper"):
                gap = abs(mine[field] - theirs[field])
                worst = max(worst, gap)
                assert gap < TOL, (sid, key, field, mine[field], theirs[field])
            assert mine["class"] == theirs["class"], (sid, key)
            classes[(sid, key)] = mine["class"]
        print(key, "agrees", flush=True)
    changed = sorted({(sid, key, classes[(sid, "pair")], c) for (sid, key), c in classes.items()
                      if key != "pair" and c != classes[(sid, "pair")]})
    print(f"check passed: 15 decision statements x 3 keys, largest difference {worst:.2e}")
    print("class changes against the pair key:", changed or "none")


if __name__ == "__main__":
    main()
