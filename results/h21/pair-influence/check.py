"""Independent recount of pair-influence outputs with plain Python sets. Imports nothing from run.py or score_views.

    /opt/miniconda3/bin/python results/h21/pair-influence/check.py > results/h21/pair-influence/check.log
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOL = 1e-9
SUFFIX = re.compile(r"-s\d+$")
METRICS = ("rank_averaged", "top10")
AXES = {
    "h21b": {"m23": "results/h21/h21b/axes/m23.json", "m40": "results/h21/h21b/axes/m40.json",
             "B3_behaviour": "results/h21/h21b/axes/b3_behaviour.json",
             "B3_infraction": "results/h21/h21b/axes/b3_infraction.json", "j92": "results/h21/j91/axes/j92.json"},
    "h27": {"m23": "results/h27/axes/m23.json", "m40": "results/h27/axes/m40.json",
            "B3_behaviour": "results/h27/axes/b3_behaviour.json",
            "B3_infraction": "results/h27/axes/b3_infraction.json"},
}
RES = {"h21b": "results/h21/h21b", "h27": "results/savio/f2d-h27/res"}
CONTRASTS = [("m23", "m40"), ("m23", "B3_behaviour"), ("m23", "B3_infraction"), ("m23", "j92"),
             ("B3_infraction", "B3_behaviour")]
mismatches = []


def same(a, b, what):
    if a is None or b is None:
        ok = a is b
    elif isinstance(a, float) or isinstance(b, float):
        ok = abs(a - b) <= TOL
    else:
        ok = a == b
    if not ok:
        mismatches.append(f"{what}: check {a!r} vs run {b!r}")


def load_routes(name):
    folder = REPO / RES[name]
    outcome = {}
    for line in (folder / "routes.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if "success" in rec:
            outcome[rec["id"]] = not rec["success"]
    return [{"id": e["id"], "pair": SUFFIX.sub("", e["pair"]), "slice": e["role"] == "pilot_slice",
             "gaps": e["practice_gaps"], "twin_of": e["neighbourhood_of"], "failed": outcome[e["id"]]}
            for e in json.loads((folder / "manifest.json").read_text()) if e["id"] in outcome]


def load_axes(path):
    data = json.loads((REPO / path).read_text())
    data = data.get("directive", data)
    return [a["rollouts"] if "rollouts" in a else [s["episode_id"] for s in a["supporting_episodes"]]
            for a in data["axes"]]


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


def row_unit_scores(axes, unit):
    best, running = 0.0, []
    for axis in axes:
        union = len(axis | unit)
        best = max(best, len(axis & unit) / union if union else 0.0)
        running.append(best)
    running += [best] * (10 - len(running))
    return sum(running) / 10, running[-1]


def score(routes, axes_by_row, removed, units):
    pool = [r for r in routes if r["pair"] not in removed]
    ids = {r["id"] for r in pool}
    if units is None:
        units = admitted(pool)
    failing = {u: {r["id"] for r in pool if r["failed"] and r["slice"] and u in r["gaps"]} for u in units}
    out = {}
    for row, axes in axes_by_row.items():
        kept = []
        for axis in axes:
            s = {r for r in axis if r in ids}
            if s not in kept:
                kept.append(s)
            if len(kept) == 10:
                break
        per = {u: row_unit_scores(kept, failing[u]) for u in units}
        for i, m in enumerate(METRICS):
            out[f"score:{row}:{m}"] = sum(v[i] for v in per.values()) / len(units)
            for u, v in per.items():
                out[f"unit:{row}:{m}:{u}"] = v[i]
    for a, b in CONTRASTS:
        if a in axes_by_row and b in axes_by_row:
            for m in METRICS:
                out[f"contrast:{a}-{b}:{m}"] = out[f"score:{a}:{m}"] - out[f"score:{b}:{m}"]
    return out, units


def num(pair):
    return int(pair.split("-")[1])


def ranked(deltas, largest):
    sign = -1 if largest else 1
    return sorted(deltas, key=lambda p: (sign * round(deltas[p], 12), num(p)))


def band(shares):
    if shares[0] is None:
        return "no lead"
    if shares[0] >= 0.5:
        return "single-pair"
    return "few-pair" if max(shares[1], shares[2]) >= 0.5 else "distributed"


def flip(full, without):
    return (full > 0 and without <= 0) or (full < 0 and without >= 0)


def check_removal(get, q, full, order, k, stored, what):
    without = get(order[:k])[q]
    same(order[:k], stored["pairs"], f"{what} pairs")
    same(without, stored["without"], f"{what} without")
    share = (full - without) / full if full > 0 else None
    same(share, stored["share"], f"{what} share")
    if q.startswith("contrast:"):
        same(flip(full, without), stored["flips"], f"{what} flips")
    return share


def check_mode(name, mode, routes, axes, units_full, run_mode, csv_rows):
    fixed = units_full if mode == "F" else None
    cache = {}

    def get(removed):
        key = frozenset(removed)
        if key not in cache:
            values, _ = score(routes, axes, key, fixed)
            cache[key] = values if mode == "F" else {q: v for q, v in values.items() if not q.startswith("unit:")}
        return cache[key]

    full = get(())
    pairs = sorted({r["pair"] for r in routes}, key=num)
    deltas = {q: {p: full[q] - get({p})[q] for p in pairs} for q in full}
    for (q, p), (f, w, d) in csv_rows.items():
        same(f, full[q], f"{name} {mode} {q} full")
        same(w, get({p})[q], f"{name} {mode} {q} {p} without")
        same(d, deltas[q][p], f"{name} {mode} {q} {p} delta")
    same(len(csv_rows), len(full) * len(pairs), f"{name} {mode} csv rows")
    bands = {}
    for q, stored in run_mode["quantities"].items():
        order = ranked(deltas[q], True)
        same(order[0], stored["top_pair"], f"{name} {mode} {q} top pair")
        shares = [check_removal(get, q, full[q], order, k, stored["top"][str(k)], f"{name} {mode} {q} top{k}")
                  for k in (1, 2, 3)]
        same(band(shares), stored["band"], f"{name} {mode} {q} band")
        bands[q] = band(shares)
        if q.startswith("contrast:"):
            low = ranked(deltas[q], False)
            for k in (1, 2, 3):
                check_removal(get, q, full[q], low, k, stored["bottom"][str(k)], f"{name} {mode} {q} bottom{k}")
            same([p for p in pairs if flip(full[q], full[q] - deltas[q][p])], stored["single_flips"],
                 f"{name} {mode} {q} single flips")
    changes = {}
    if mode == "R":
        for p in pairs:
            now = set(score(routes, axes, {p}, None)[1])
            if now != set(units_full):
                changes[p] = {"dropped": sorted(set(units_full) - now), "added": sorted(now - set(units_full))}
        same(changes, run_mode["admission_changes"], f"{name} R admission changes")
    return {m: bands[f"contrast:m23-B3_behaviour:{m}"] for m in METRICS}, full


def check_stored(name, full):
    top10 = json.loads((REPO / "results/h21/top10-secondary/top10.json").read_text())[name]
    for row in ("m23", "m40", "B3_behaviour", "B3_infraction"):
        for m in METRICS:
            same(full[f"score:{row}:{m}"], top10["rows"][row][m]["score"], f"{name} stored {row} {m}")


def main():
    result = json.loads((HERE / "influence.json").read_text())
    rows = {}
    with open(HERE / "lopo.csv") as handle:
        for r in csv.DictReader(handle):
            rows.setdefault((r["pool"], r["mode"]), {})[(r["quantity"], r["pair"])] = (
                float(r["full"]), float(r["without"]), float(r["delta"]))
    for name in ("h21b", "h27"):
        routes = load_routes(name)
        axes = {row: load_axes(path) for row, path in AXES[name].items()}
        units = admitted(routes)
        cell = result["pools"][name]
        same(units, cell["units"], f"{name} units")
        bands = {}
        for mode in ("F", "R"):
            bands[mode], full = check_mode(name, mode, routes, axes, units, cell["modes"][mode],
                                           rows[(name, mode)])
            if mode == "F":
                check_stored(name, full)
        first, second = bands["F"].values()
        same(first if first == second else "mixed", cell["verdict"]["verdict"], f"{name} verdict")
        same(bands["F"] != bands["R"], cell["verdict"]["admission_sensitive"], f"{name} admission sensitive")
        print(f"{name}: verdict {cell['verdict']['verdict']} (F bands {bands['F']}, R bands {bands['R']})")
    if mismatches:
        print(f"CHECK FAILED: {len(mismatches)} mismatches")
        print("\n".join(mismatches[:50]))
        sys.exit(1)
    print("check passed: every csv delta, top-k and bottom-k removal, share, band, flip, admission change and "
          f"verdict recounted to {TOL}")


if __name__ == "__main__":
    main()
