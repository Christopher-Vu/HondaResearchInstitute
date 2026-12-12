"""Independent recount of the refit pair-influence outputs. Imports nothing from run.py, score_views, cache_methods,
b3_behaviour or pool_axes: the four rows are rebuilt from the caches with numpy, scikit-learn and scipy, and scored
with plain Python sets, from the recipes as protocol.md states them.

    /opt/miniconda3/bin/python results/h21/pair-influence-refit/check.py > results/h21/pair-influence-refit/check.log
"""
import csv
import json
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOL = 1e-9
METRICS = ("rank_averaged", "top10")
SUFFIX = re.compile(r"-s(\d+)$")
FOCUS, UNIT = "f2d-86", "F2D_PedestriansOnRoad"
VERDICT = {"V1": "contrast:m23-B3_behaviour:rank_averaged", "V2": "contrast:m23-B3_behaviour:top10"}
SEEDS = (24, 25, 26)
POOLS = {"h21b": ("results/h21/h21b", "results/savio/f2d-h21b/pool", "results/h21/h21b/axes"),
         "h27": ("results/savio/f2d-h27/res", "results/savio/f2d-h27/pooled", "results/h27/axes")}
# source: cache file, summary slot (route 0, window 1), layer, PCA dimensions
SOURCES = {"m15-source": ("cache-w50.npz", 1, 8, 32), "route-L8": ("cache.npz", 0, 8, 32),
           "m39-source": ("cache-w50.npz", 1, 8, 64), "route-L20": ("cache.npz", 0, 20, 32)}
POOLED = {"m23": ("m15-source", "route-L8"), "m40": ("m39-source", "route-L20")}
FILES = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
CONTRASTS = [("m23", "m40"), ("m23", "B3_behaviour"), ("m23", "B3_infraction"), ("B3_infraction", "B3_behaviour")]
mismatches = []


def same(a, b, what):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            mismatches.append(f"{what}: keys {sorted(a)} vs {sorted(b)}")
            return
        for k in a:
            same(a[k], b[k], f"{what}.{k}")
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            mismatches.append(f"{what}: length {len(a)} vs {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{what}[{i}]")
    elif a is None or b is None or isinstance(a, (bool, str)) or isinstance(b, (bool, str)):
        if a != b or type(a) is not type(b):
            mismatches.append(f"{what}: check {a!r} vs run {b!r}")
    elif abs(a - b) > TOL:
        mismatches.append(f"{what}: check {a!r} vs run {b!r}")


def num(pair):
    return int(pair.split("-")[1])


# ---------- data ----------

def load_routes(res):
    outcome = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if "success" in rec:
            outcome[rec["id"]] = not rec["success"]
    out = []
    for e in json.loads((res / "manifest.json").read_text()):
        if e["id"] in outcome:
            m = SUFFIX.search(e["pair"])
            out.append({"id": e["id"], "pair": SUFFIX.sub("", e["pair"]), "seed": int(m.group(1)) if m else 24,
                        "slice": e["role"] == "pilot_slice", "gaps": e["practice_gaps"],
                        "twin_of": e["neighbourhood_of"], "failed": outcome[e["id"]]})
    return out


def load_axes(path):
    return [frozenset(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]


def admitted(routes):
    counts = {}
    for r in routes:
        for g in (r["gaps"] if r["slice"] else r["twin_of"]):
            c = counts.setdefault(g, [0, 0, 0, 0])
            k = 0 if r["slice"] else 2
            c[k] += r["failed"]
            c[k + 1] += 1
    return sorted(g for g, (fs, ns, ft, nt) in counts.items()
                  if g != "F2D_Wall" and fs >= 5 and nt > 0 and 2 * fs * nt >= 3 * ft * ns)


def kinematics(speed, step, failure_step):
    """B3-behaviour's nine route features: last 6 captured frames before failure, then the whole route."""
    ok = ~np.isnan(speed)
    v, t = speed[ok], step[ok] / 20.0
    before = step[ok] < failure_step if failure_step is not None else np.ones(len(v), bool)
    if not before.any():
        before[0] = True
    wv, wt = v[before][-6:], t[before][-6:]
    accel = np.diff(wv) / np.maximum(np.diff(wt), 1e-6) if len(wv) > 1 else np.zeros(1)
    return [wv.mean(), wv.min(), wv.max(), wv[-1], accel.mean(), accel.min(), v.mean(), (v < 0.5).mean(),
            np.log1p(len(v) * 10)]


# ---------- the four rows from scratch ----------

def zscore(x):
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1.0)


def ward_axes(features, failing, ids):
    """Ward on the failing routes; cuts 2, 3, 5 then 6, 7, ... until 10 distinct groups; largest first in a cut."""
    rows = np.flatnonzero(failing)
    tree = linkage(features[rows], method="ward")
    scheduled = [k for k in (2, 3, 5) if k <= len(rows)]
    out, seen = [], set()
    for i, k in enumerate(scheduled + list(range(6, len(rows) + 1))):
        if i >= len(scheduled) and len(out) >= 10:
            break
        labels = fcluster(tree, t=k, criterion="maxclust")
        groups = [frozenset(ids[rows[j]] for j in np.flatnonzero(labels == c)) for c in sorted(set(labels))]
        for g in sorted(groups, key=len, reverse=True):
            if g not in seen:
                seen.add(g)
                out.append(g)
    return out[:10]


def distinct10(axes):
    kept = []
    for a in axes:
        if a not in kept:
            kept.append(a)
        if len(kept) == 10:
            break
    return kept


def jac(a, b):
    u = len(a | b)
    return len(a & b) / u if u else 0.0


def round_robin(first, second):
    a, b = distinct10(first), distinct10(second)
    kept = []
    for i in range(max(len(a), len(b))):
        for axis in (a[i] if i < len(a) else None, b[i] if i < len(b) else None):
            if axis and len(kept) < 10 and all(jac(axis, k) < 0.8 for k in kept):
                kept.append(axis)
    return kept


class Data:
    def __init__(self, name):
        res, cache_dir, axes_dir = (REPO / p for p in POOLS[name])
        self.name = name
        self.routes = load_routes(res)
        self.pair_of = {r["id"]: r["pair"] for r in self.routes}
        self.pairs = sorted(set(self.pair_of.values()), key=num)
        self.units = admitted(self.routes)
        with np.load(cache_dir / "cache.npz") as c, np.load(cache_dir / "cache-w50.npz") as w:
            self.ids = [str(x) for x in c["route_id"]]
            assert [str(x) for x in w["route_id"]] == self.ids, "window cache rows differ"
            files = {"cache.npz": c, "cache-w50.npz": w}
            self.blocks = {s: files[f]["driving_queries"][:, slot, layer].astype(np.float32)
                           for s, (f, slot, layer, _) in SOURCES.items()}
            self.meta = [json.loads(m) for m in c["meta"]]
            speed, step = c["ego_speed"], c["step"]
            self.kin = [kinematics(speed[i], step[i], m["failure_step"]) for i, m in enumerate(self.meta)]
        assert set(self.ids) == set(self.pair_of), "cache ids differ from scored ids"
        self.failing = np.array([not m["success"] for m in self.meta])
        self.stored = {row: load_axes(axes_dir / f"{f}.json") for row, f in FILES.items()}
        self.stored_sources = {s: load_axes(axes_dir / f"{s}.json") for s in SOURCES}
        self.fits, self.scores = {}, {}

    def fit(self, removed):
        if removed not in self.fits:
            keep = np.array([r not in removed for r in self.ids])
            ids = [r for r, k in zip(self.ids, keep) if k]
            failing = self.failing[keep]
            sources = {}
            for s, (_, _, _, dims) in SOURCES.items():
                x = zscore(self.blocks[s][keep]).astype(np.float64)
                z = PCA(n_components=dims, random_state=0).fit_transform(zscore(x))
                sources[s] = ward_axes(zscore(z), failing, ids)
            rows = {row: round_robin(sources[a], sources[b]) for row, (a, b) in POOLED.items()}
            meta = [m for m, k in zip(self.meta, keep) if k]
            kin = [x for x, k in zip(self.kin, keep) if k]
            kinds = sorted({k for m in meta for k in m["infractions"]})
            feats = np.array([x + [float(m["infractions"].get(k, 0) or 0) for k in kinds] for x, m in zip(kin, meta)])
            rows["B3_behaviour"] = ward_axes(zscore(feats), failing, ids)
            groups = {}
            for r, m in zip(ids, meta):
                if not m["success"]:
                    for kind in [k for k, v in m["infractions"].items() if v] or ["no_recorded_infraction"]:
                        groups.setdefault(kind, set()).add(r)
            rows["B3_infraction"] = [frozenset(g) for _, g in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
            self.fits[removed] = (sources, rows)
        return self.fits[removed]

    def row_scores(self, removed, mode):
        key = (removed, mode)
        if key not in self.scores:
            ids = {r["id"] for r in self.routes if r["id"] not in removed}
            target = {u: {r["id"] for r in self.routes
                          if r["id"] in ids and r["failed"] and r["slice"] and u in r["gaps"]} for u in self.units}
            axes = self.fit(removed)[1] if mode == "refit" else self.stored
            out = {}
            for row, run in axes.items():
                kept = distinct10([frozenset(r for r in a if r in ids) for a in run])
                out[row] = {}
                for u in self.units:
                    best, running = 0.0, []
                    for a in kept:
                        best = max(best, jac(a, target[u]))
                        running.append(best)
                    running += [best] * (10 - len(running))
                    out[row][u] = (sum(running) / 10, running[-1])
            self.scores[key] = out
        return self.scores[key]

    def values(self, removed=frozenset(), mode="fixed"):
        if mode == "refit_m":
            refit, fixed = self.row_scores(removed, "refit"), self.row_scores(removed, "fixed")
            rows = {row: (refit if row in POOLED else fixed)[row] for row in FILES}
        else:
            rows = self.row_scores(removed, mode)
        out = {}
        for row, per in rows.items():
            for i, m in enumerate(METRICS):
                out[f"score:{row}:{m}"] = sum(v[i] for v in per.values()) / len(per)
                out.update({f"unit:{row}:{m}:{u}": v[i] for u, v in per.items()})
        for a, b in CONTRASTS:
            for m in METRICS:
                out[f"contrast:{a}-{b}:{m}"] = out[f"score:{a}:{m}"] - out[f"score:{b}:{m}"]
        return out

    def without_pairs(self, pairs):
        return frozenset(r for r, p in self.pair_of.items() if p in set(pairs))

    def without_seeds(self, seeds):
        return frozenset(r["id"] for r in self.routes if r["pair"] == FOCUS and r["seed"] in seeds)


# ---------- rules ----------

def ranked(deltas):
    return sorted(deltas, key=lambda p: (-round(deltas[p], 12), num(p)))


def band(shares):
    if shares[0] is None:
        return "no lead"
    if shares[0] >= 0.5:
        return "single-pair"
    return "few-pair" if max(shares[1], shares[2]) >= 0.5 else "distributed"


def flip(full, without):
    return (full > 0 and without <= 0) or (full < 0 and without >= 0)


def retention(d_fixed, d_refit, noise):
    near = abs(d_refit) <= noise
    if d_fixed <= 0:
        return {"r": None, "label": "no fixed leverage", "within_noise": near}
    r = d_refit / d_fixed
    return {"r": r, "label": "persists" if r >= 0.75 else "attenuated" if r >= 0.25 else "rebuilt",
            "within_noise": near}


def seed_label(drop):
    l3 = drop[SEEDS]
    if l3 <= 0:
        return {"L3": l3, "label": "no leverage"}
    shares = {s: drop[(s,)] / l3 for s in SEEDS}
    heavy = [s for s in SEEDS if shares[s] >= 0.5]
    label = ("copies together" if not heavy else f"one rollout (s{heavy[0]})" if len(heavy) == 1
             else "any single copy")
    return {"L3": l3, "single_shares": {f"s{s}": v for s, v in shares.items()},
            "sum_single_shares": sum(shares.values()),
            "two_seed_shares": {f"s{a}+s{b}": drop[(a, b)] / l3 for a, b in combinations(SEEDS, 2)}, "label": label}


def both(labels):
    a, b = labels.values()
    return a if a == b else "mixed"


# ---------- recount ----------

def check_gate(d, stored_top10):
    sources, rows = d.fit(frozenset())
    for s, axes in sources.items():
        same(axes == d.stored_sources[s], True, f"{d.name} refit {s} equals stored")
    for row, axes in rows.items():
        same(axes == d.stored[row], True, f"{d.name} refit {row} equals stored")
    fixed, refit = d.values(), d.values(frozenset(), "refit")
    same(refit, fixed, f"{d.name} full refit vs fixed")
    for row in FILES:
        for m in METRICS:
            same(fixed[f"score:{row}:{m}"], stored_top10[d.name]["rows"][row][m]["score"], f"{d.name} top10.json {row}")


def topk(d, mode, q, full, order):
    out = {}
    for k in (1, 2, 3):
        without = d.values(d.without_pairs(order[:k]), mode)[q]
        cell = {"pairs": order[:k], "without": without, "drop": full - without,
                "share": (full - without) / full if full > 0 else None}
        if q.startswith("contrast:"):
            cell["flips"] = flip(full, without)
        out[str(k)] = cell
    return out


def check_pool(d, cell, csv_rows):
    full = d.values()
    deltas = {mode: {q: {} for q in full} for mode in ("fixed", "refit")}
    for mode in deltas:
        for p in d.pairs:
            without = d.values(d.without_pairs([p]), mode)
            for q in full:
                deltas[mode][q][p] = full[q] - without[q]
                f, w, dl = csv_rows.pop((mode, q, p))
                same([full[q], without[q], deltas[mode][q][p]], [f, w, dl], f"{d.name} csv {mode} {q} {p}")
    same(len(csv_rows), 0, f"{d.name} csv rows not recounted")
    quiet = [p for p in d.pairs if not any(r["failed"] for r in d.routes if r["pair"] == p)]
    noise = {q: max(abs(deltas["refit"][q][p]) for p in quiet) for q in full}
    same(len(quiet), cell["quiet_pairs"], f"{d.name} quiet pairs")
    same(noise, cell["noise"], f"{d.name} noise")
    for mode in deltas:
        for q in full:
            dq, order = deltas[mode][q], ranked(deltas[mode][q])
            top = topk(d, mode, q, full[q], order)
            mine = {"full": full[q], "top_pair": order[0], "top_delta": dq[order[0]], "focus_delta": dq[FOCUS],
                    "focus_rank": order.index(FOCUS) + 1, "nonzero": sum(abs(x) > 1e-12 for x in dq.values()),
                    "top": top, "band": band([top[k]["share"] for k in "123"])}
            if mode == "refit":
                mine["fixed_top_refit"] = topk(d, mode, q, full[q], ranked(deltas["fixed"][q]))
            if q.startswith("contrast:"):
                mine["single_flips"] = [p for p in d.pairs if flip(full[q], full[q] - dq[p])]
            same(mine, cell["summaries"][mode][q], f"{d.name} {mode} {q}")
    focus = {q: retention(deltas["fixed"][q][FOCUS], deltas["refit"][q][FOCUS], noise[q]) for q in full}
    same(focus, cell["focus_retention"], f"{d.name} focus retention")
    for v, q in VERDICT.items():
        table = [{"pair": p, "fixed": deltas["fixed"][q][p], "refit": deltas["refit"][q][p],
                  **retention(deltas["fixed"][q][p], deltas["refit"][q][p], noise[q])}
                 for p in ranked(deltas["fixed"][q])[:10]]
        same(table, cell["top10"][v], f"{d.name} top10 table {v}")
        same(full[q] - d.values(d.without_pairs([FOCUS]), "refit_m")[q], cell["focus_refit_m"][v],
             f"{d.name} refit_m {v}")
    labels = {v: focus[q]["label"] for v, q in VERDICT.items()}
    same(labels, cell["verdict_a"]["labels"], f"{d.name} verdict labels")
    same(both(labels), cell["verdict_a"]["verdict"], f"{d.name} verdict (a)")
    return labels, both(labels), {v: focus[q] for v, q in VERDICT.items()}


def best_axis(d, removed):
    target = frozenset(r["id"] for r in d.routes
                       if r["id"] not in removed and r["failed"] and r["slice"] and UNIT in r["gaps"])
    axes = distinct10(d.fit(removed)[1]["m23"])
    scores = [jac(a, target) for a in axes]
    i = scores.index(max(scores))
    tally = {}
    for r in sorted(axes[i]):
        tally[d.pair_of[r]] = tally.get(d.pair_of[r], 0) + 1
    return {"rank": i + 1, "size": len(axes[i]), "jaccard": scores[i], "in_unit": len(axes[i] & target),
            "unit_size": len(target), "pairs": tally}


def check_mechanism(d, stored):
    removed = d.without_pairs([FOCUS])
    rows = {mode: d.row_scores(removed, mode) for mode in ("fixed", "refit")}
    split = {}
    for i, m in enumerate(METRICS):
        change = {u: (rows["refit"]["m23"][u][i] - rows["refit"]["B3_behaviour"][u][i]
                      - rows["fixed"]["m23"][u][i] + rows["fixed"]["B3_behaviour"][u][i]) / len(d.units)
                  for u in d.units}
        split[m] = {"per_unit": change, "largest": max(change, key=lambda u: abs(change[u]))}
    full_t10, refit_t10 = d.values()[f"unit:m23:top10:{UNIT}"], rows["refit"]["m23"][UNIT][1]
    mine = {"split": split, "full_pool_axis": best_axis(d, frozenset()), "refit_axis_without_focus": best_axis(d, removed),
            "m23_unit_top10": {"full": full_t10, "fixed_without": rows["fixed"]["m23"][UNIT][1],
                               "refit_without": refit_t10},
            "equivalent_axis_rebuilt": refit_t10 >= full_t10 - TOL}
    same(mine, stored, "h21b mechanism")
    return mine


def check_seeds(d, stored, csv_rows):
    full = d.values()
    verdicts = {}
    for mode in ("fixed", "refit", "refit_m"):
        drops = {}
        for k in (1, 2, 3):
            for subset in combinations(SEEDS, k):
                without = d.values(d.without_seeds(subset), mode)
                drops[subset] = {q: full[q] - without[q] for q in full}
                for q in full:
                    f, w, dl = csv_rows.pop((mode, q, "+".join(map(str, subset))))
                    same([full[q], without[q], drops[subset][q]], [f, w, dl], f"seeds csv {mode} {q} {subset}")
        labels = {v: seed_label({s: drops[s][q] for s in drops}) for v, q in VERDICT.items()}
        unit = {q: seed_label({s: drops[s][q] for s in drops}) for q in (f"unit:m23:{m}:{UNIT}" for m in METRICS)}
        mine = {"verdict_quantities": labels, "m23_unit": unit, "verdict": both({v: c["label"] for v, c in labels.items()})}
        same(mine, stored[mode], f"seed copies {mode}")
        verdicts[mode] = mine["verdict"]
    same(len(csv_rows), 0, "seeds csv rows not recounted")
    return verdicts


def read_csv(path, key, change):
    """{pool or None: {key tuple: (full, without, change)}}."""
    out = {}
    with open(path) as handle:
        for r in csv.DictReader(handle):
            out.setdefault(r.get("pool"), {})[tuple(r[k] for k in key)] = tuple(
                float(r[k]) for k in ("full", "without", change))
    return out


def main():
    result = json.loads((HERE / "refit.json").read_text())
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())
    lopo = read_csv(HERE / "lopo.csv", ("mode", "quantity", "pair"), "delta")
    seeds = read_csv(HERE / "seeds.csv", ("mode", "quantity", "seeds"), "drop")[None]
    data = {}
    for name in POOLS:
        d = data[name] = Data(name)
        same(d.units, result["pools"][name]["units"], f"{name} units")
        check_gate(d, top10)
        labels, verdict, focus = check_pool(d, result["pools"][name], lopo[name])
        print(f"{name}: f2d-86 retention V1 r={focus['V1']['r']} V2 r={focus['V2']['r']}; labels {labels}; "
              f"verdict (a) {verdict}")
    mech = check_mechanism(data["h21b"], result["pools"]["h21b"]["mechanism"])
    print(f"h21b mechanism: refit m23 PedestriansOnRoad top-10 without f2d-86 {mech['m23_unit_top10']['refit_without']:.4f}"
          f" (full {mech['m23_unit_top10']['full']:.4f}); equivalent axis rebuilt {mech['equivalent_axis_rebuilt']}")
    verdicts = check_seeds(data["h21b"], result["seed_copies_h21b"], seeds)
    print(f"h21b seed copies of f2d-86: {verdicts}")
    if mismatches:
        print(f"CHECK FAILED: {len(mismatches)} mismatches")
        print("\n".join(mismatches[:50]))
        sys.exit(1)
    print(f"check passed: rows rebuilt from the caches equal the stored axes; every lopo.csv and seeds.csv value, "
          f"top-k removal, share, band, flip, noise yardstick, retention, label, mechanism and verdict recounted to {TOL}")


if __name__ == "__main__":
    main()
