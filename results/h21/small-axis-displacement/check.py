"""Recount displacement.json's headline numbers in plain Python, without numpy or run.py's code.

Every point score is recomputed from the axis files, the manifest and routes.jsonl; G, D, F, U1, C, the carrier loss,
the source contrast's point, the route-L8 fate counts over R and the readings are recounted from those scores, with
only the bootstrap intervals taken from the output JSON.

    /opt/miniconda3/bin/python results/h21/small-axis-displacement/check.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
H21 = REPO / "results/h21"
D = json.loads((HERE / "displacement.json").read_text())
UNITS = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
FAMILY = {"j40": "j40 j41", "j42": "j42 j43 j44", "j45": "j45 j46 j47", "j48": "j48 j49 j50", "j51": "j51 j52",
          "j53": "j53 j54 j55", "j56": "j56 j57 j58", "j59": "j59 j60 j61", "j62": "j62 j63 j64", "j65": "j65 j66",
          "j67": "j67 j68", "j69": "j69 j70", "j71": "j71 j73", "j74": "j74 j75", "j76": "j76 j77"}


def axes_of(path):
    out = []
    for axis in json.loads(path.read_text())["axes"]:
        s = frozenset(str(r) for r in axis["rollouts"])
        if s not in out:
            out.append(s)
    return out[:10]


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def pooled(first, second, cap):
    kept = []
    for i in range(max(len(first), len(second))):
        for src in (first, second):
            if i < len(src) and src[i] and len(kept) < cap and all(jac(src[i], k) < 0.8 for k in kept):
                kept.append(src[i])
    return kept


def scores(axes, k):
    top, ra = {}, {}
    for u in UNITS:
        best, total = 0.0, 0.0
        for i in range(k):
            if i < len(axes):
                best = max(best, jac(axes[i], UNIT[u]))
            total += best
        top[u], ra[u] = best, total / k
    return {"top": top, "rank_averaged": ra}


def mean(values):
    return sum(values) / len(values)


def same(label, mine, stored, quiet=False):
    assert abs(mine - stored) < 1e-9, (label, mine, stored)
    if not quiet:
        print(f"{label:58s} {mine:+.4f}  ok")


failed = {}
for line in (H21 / "h21b/routes.jsonl").read_text().splitlines():
    rec = json.loads(line)
    if "success" in rec:
        failed[rec["id"]] = not rec["success"]
UNIT = {u: frozenset(e["id"] for e in json.loads((H21 / "h21b/manifest.json").read_text())
                     if failed.get(e["id"]) and e["role"] == "pilot_slice" and u in e["practice_gaps"])
        for u in UNITS}
ROUTE = axes_of(H21 / "h21b/axes/route-L8.json")

paths = {"m23": (H21 / "h21b/axes/m15-source.json", H21 / "h21b/axes/m23.json")}
for fam, names in FAMILY.items():
    for n in names.split():
        paths[n] = (H21 / fam / f"axes/{n}-source.json", H21 / fam / f"axes/{n}.json")

point, lists = {}, {}
for name, (source_path, pooled_path) in paths.items():
    source = axes_of(source_path)
    route_first = json.loads(pooled_path.read_text())["sources"][0].endswith("route-L8.json")
    stored_order = (ROUTE, source) if route_first else (source, ROUTE)
    lists[name] = {"stored": axes_of(pooled_path), "source_alone": source,
                   "source_first": pooled(source, ROUTE, 10), "route_first": pooled(ROUTE, source, 10),
                   "uncapped": pooled(*stored_order, 20), "route_first_stored": route_first}
    point[name] = {a: scores(lists[name][a], 20 if a == "uncapped" else 10)
                   for a in ("stored", "source_alone", "source_first", "route_first", "uncapped")}
    for a, s in point[name].items():
        cell = D["rows"][name]["ablations"][a]
        for metric in ("top", "rank_averaged"):
            same(f"{name} {a} {metric}", mean(list(s[metric].values())), cell[metric]["point"], quiet=True)
            for u in UNITS:
                same(f"{name} {a} {metric} {u}", s[metric][u], cell[metric]["per_unit"][u], quiet=True)
print(f"{'point scores: 38 rows x 5 ablations x 2 metrics x (mean + 3 units)':58s} all ok")
ref = scores(ROUTE, 10)
for metric in ("top", "rank_averaged"):
    same(f"route-L8 alone {metric}", mean(list(ref[metric].values())), D["reference_route_l8_alone"][metric]["point"])

R = [n for n in paths if n != "m23" and not lists[n]["route_first_stored"]]
assert R == D["R"] and len(R) == 35, R
total = lambda n, a, m: mean(list(point[n][a][m].values()))  # noqa: E731

for metric, key in (("top", "top10"), ("rank_averaged", "rank_averaged")):
    s = D["summary"][key]
    g = mean([total("m23", "stored", metric) - total(r, "stored", metric) for r in R])
    same(f"{key} G", g, s["deficit_G"]["point"])
    recov = {"route_first": mean([total(r, "route_first", metric) - total(r, "stored", metric) for r in R])}
    if metric == "top":
        recov["uncapped"] = mean([total(r, "uncapped", metric) - total(r, "stored", metric) for r in R])
    for n, d in recov.items():
        same(f"{key} D_{n}", d, s["recovery_D"][n]["point"])
        same(f"{key} F_{n}", d / g, s["recovered_fraction_F"][n])
    deficits = {u: mean([point["m23"]["stored"][metric][u] - point[r]["stored"][metric][u] for r in R]) for u in UNITS}
    u1 = next(u for u in UNITS if deficits[u] >= max(deficits.values()) - 1e-12)
    assert u1 == s["U1"], (u1, s["U1"])
    m23_axes = lists["m23"]["stored"]
    best = max(jac(a, UNIT[u1]) for a in m23_axes)
    reach = [a for a in m23_axes if jac(a, UNIT[u1]) >= best - 1e-12]
    source = lists["m23"]["source_alone"]
    origin = lambda a: "both" if a in source and a in ROUTE else "source" if a in source else "route-L8"  # noqa: E731
    carriers = [a for a in reach if origin(a) in ("route-L8", "both") and len(a) <= 12]
    assert [sorted(c) for c in carriers] == [c["routes"] for c in s["carrier_set_C"]]
    lost = [r for r in R if not any(c in lists[r]["stored"] for c in carriers)] if carriers else []
    assert (len(lost) if carriers else None) == s["carrier_loss"]["count"]
    contrast = mean([point["m23"]["source_alone"][metric][u1] - point[r]["source_alone"][metric][u1] for r in R])
    same(f"{key} source contrast on {u1}", contrast, s["source_contrast_U1"]["point"])
    fractions = {n: d / g for n, d in recov.items()}
    top_f = max(fractions.values())
    conditions = [s["deficit_G"]["interval"][0] > 0, bool(carriers), bool(carriers) and len(lost) >= 24,
                  any(f == top_f and f >= 0.5 and s["recovery_D"][n]["interval"][0] > 0 for n, f in fractions.items())]
    reading = ("SUPPORTED" if all(conditions) else
               "NOT SUPPORTED" if not conditions[0] or top_f < 0.25 else "MIXED")
    assert reading == s["reading"] and conditions == list(s["conditions"].values()), (reading, conditions)
    contrast_above = s["source_contrast_U1"]["interval"][0] > 0
    why = ("displacement" if reading == "SUPPORTED" else "source content"
           if not carriers and all(origin(a) == "source" for a in reach) and contrast_above else "not identified")
    assert why == s["cause"], (why, s["cause"])
    print(f"{key}: U1 {u1}, C {len(carriers)} axes, reaching origins {[origin(a) for a in reach]}, "
          f"reading {reading}, cause {why}  ok")

counts = {f: 0 for f in ("kept", "pushed", "dropped")}
for r in R:
    unc = lists[r]["uncapped"]
    for a in ROUTE:
        if len(a) <= 12:
            counts["kept" if a in unc[:10] else "pushed" if a in unc else "dropped"] += 1
mine = {f: sum(D["rows"][r]["route_l8_fate_counts"]["small"][f] for r in R) for f in counts}
assert counts == mine, (counts, mine)
print(f"small route-L8 axes over R (35 rows x {sum(len(a) <= 12 for a in ROUTE)}): {counts}  ok")
bullet = D["readings"]["top10"] in ("SUPPORTED", "NOT SUPPORTED") and D["readings"]["rank_averaged"] == D["readings"]["top10"]
assert bullet == D["findings_bullet"]
print(f"findings bullet allowed: {bullet}  ok")
