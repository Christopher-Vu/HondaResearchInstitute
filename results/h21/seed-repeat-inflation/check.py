"""Independent recount of seed-repeat.json's headline numbers. Imports neither run.py nor the scorer: plain sets for
the collapse and the Jaccard, its own null-2 floor (same generator protocol as chance.py, so values agree to 1e-9).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/seed-repeat-inflation/check.py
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
BUDGET = 10
TOL = 1e-9
AXES = {
    "h21b": {"m23": "results/h21/h21b/axes/m23.json", "m40": "results/h21/h21b/axes/m40.json",
             "query-mean": "results/h21/top10-secondary/query-mean.json",
             "img-mean-allseq": "results/h21/top10-secondary/img-mean-allseq.json",
             "B3_behaviour": "results/h21/h21b/axes/b3_behaviour.json",
             "B3_infraction": "results/h21/h21b/axes/b3_infraction.json"},
    "h27": {row: f"results/h27/axes/{stem}.json" for row, stem in
            (("m23", "m23"), ("m40", "m40"), ("query-mean", "query-mean"), ("img-mean-allseq", "img-mean-allseq"),
             ("B3_behaviour", "b3_behaviour"), ("B3_infraction", "b3_infraction"))},
}
RES = {"h21b": "results/h21/h21b", "h27": "results/h27"}


def pair(r):
    return SUFFIX.sub("", r["base_id"])


KEY = {"route": lambda r: r["id"], "pair": pair, "scenario": lambda r: pair(r) + "|" + r["role"]}


def routes(name):
    outcome = {}
    for line in (REPO / RES[name] / "routes.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if "success" in rec:
            outcome[rec["id"]] = not rec["success"]
    return [{**e, "failed": outcome[e["id"]]} for e in json.loads((REPO / RES[name] / "manifest.json").read_text())
            if e["id"] in outcome]


def axes_of(path):
    data = json.loads((REPO / path).read_text())
    data = data.get("directive", data)
    return [a["rollouts"] if "rollouts" in a else [e["episode_id"] for e in a["supporting_episodes"]]
            for a in data["axes"]]


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def collapsed_axes(run, pool, key):
    keyed = {r["id"]: key(r) for r in pool}
    out = []
    for axis in run:
        s = frozenset(keyed[x] for x in axis if x in keyed)
        if s not in out:
            out.append(s)
        if len(out) == BUDGET:
            break
    return out


def unit_sets(pool, units, key):
    return [frozenset(key(r) for r in pool if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"])
            for u in units]


def rank_avg(axes, gap):
    best, total = 0.0, 0.0
    for k in range(BUDGET):
        if k < len(axes):
            best = max(best, jac(axes[k], gap))
        total += best
    return total / BUDGET


def score(axes, gaps):
    return float(np.mean([rank_avg(axes, g) for g in gaps]))


def floor(pool, gaps, key, draws=2000, seed=0):
    failing = list(dict.fromkeys(key(r) for r in pool if r["failed"]))
    n = len(failing)
    sizes = sorted(s for s in set(SIZES) | {n // BUDGET} if BUDGET * s <= n)
    means = {}
    for s in sizes:
        rng = np.random.default_rng(seed)
        total = 0.0
        for _ in range(draws):
            pick = rng.permutation(n)[:BUDGET * s]
            axes = [frozenset(failing[i] for i in pick[k * s:(k + 1) * s]) for k in range(BUDGET)]
            total += score(axes, gaps)
        means[s] = total / draws
    return max(means.values())


def main():
    out = json.loads((HERE / "seed-repeat.json").read_text())
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())
    ratio = {}
    for name in ("h21b", "h27"):
        pool, units = routes(name), top10[name]["units"]
        for key_name, key in KEY.items():
            gaps = unit_sets(pool, units, key)
            f = floor(pool, gaps, key)
            stored = out["pools"][name]["scoring"][key_name]
            assert abs(f - stored["floor"]["best_size_mean"]) < TOL, (name, key_name, "floor", f)
            for row, path in AXES[name].items():
                s = score(collapsed_axes(axes_of(path), pool, key), gaps)
                assert abs(s - stored["rows"][row]["score"]) < TOL, (name, key_name, row, s)
                if key_name == "route":
                    assert abs(s - top10[name]["rows"][row]["rank_averaged"]["score"]) < TOL, (name, row)
                ratio[name, key_name, row] = s / f
            print(name, key_name, "floor", round(f, 4), {r: round(ratio[name, key_name, r], 3) for r in AXES[name]})
    reading = out["reading"]
    lead_route = ratio["h21b", "route", "m23"] - ratio["h21b", "route", "B3_behaviour"]
    drop_route = ratio["h21b", "route", "m23"] - ratio["h27", "route", "m23"]
    for key_name in ("pair", "scenario"):
        lead = ratio["h21b", key_name, "m23"] - ratio["h21b", key_name, "B3_behaviour"]
        drop = ratio["h21b", key_name, "m23"] - ratio["h27", key_name, "m23"]
        s_lead, s_drop = 1 - lead / lead_route, 1 - drop / drop_route
        assert abs(s_lead - reading[key_name]["s_lead"]) < TOL and abs(s_drop - reading[key_name]["s_drop"]) < TOL
        print(key_name, f"lead {lead:.3f} (route {lead_route:.3f}) s_lead {s_lead:.3f};",
              f"drop {drop:.3f} (route {drop_route:.3f}) s_drop {s_drop:.3f}")
    single = [d["ratios"] for d in out["single_seed_check"]["single_seed"]["draws"]]
    control = [d["ratios"] for d in out["single_seed_check"]["control_33_pairs"]["draws"]]
    med_single = float(np.median([d["m23"] - d["B3_behaviour"] for d in single]))
    med_control = float(np.median([d["m23"] - d["B3_behaviour"] for d in control]))
    assert abs(med_single - reading["single_seed"]["median_lead"]) < TOL
    assert abs(med_control - reading["single_seed"]["control_median_lead"]) < TOL
    print(f"single-seed median lead {med_single:.3f}, control {med_control:.3f}, s_c {1 - med_single / med_control:.3f}")
    check_first_subset(out, top10["h21b"]["units"])
    print("check passed")


def check_first_subset(out, units):
    """Rebuild single-seed draw 0 from the protocol's plan and rescore it from scratch."""
    pool = routes("h21b")
    labels = {}
    for r in pool:
        labels.setdefault(pair(r), set()).add(r["base_id"])
    rng = np.random.default_rng(0)
    chosen = {p: sorted(labels[p])[rng.integers(len(labels[p]))] for p in sorted(labels)}
    subset = [r for r in pool if r["base_id"] == chosen[pair(r)]]
    gaps = unit_sets(subset, units, KEY["route"])
    f = floor(subset, gaps, KEY["route"])
    stored = out["single_seed_check"]["single_seed"]["draws"][0]
    assert abs(f - stored["floor"]) < TOL, f
    for row, path in AXES["h21b"].items():
        r = score(collapsed_axes(axes_of(path), subset, KEY["route"]), gaps) / f
        assert abs(r - stored["ratios"][row]) < TOL, (row, r)
    print("single-seed draw 0:", len(subset), "routes, floor", round(f, 4))


if __name__ == "__main__":
    main()
