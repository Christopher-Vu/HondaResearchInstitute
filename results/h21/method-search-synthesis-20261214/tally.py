"""Tallies for the method-search synthesis (protocol.md). Reads committed JSON only; scores nothing."""
import glob
import json
import os
import re
import statistics
import sys

ROOT = "results/h21"
OUT = "results/h21/method-search-synthesis-20261214"
UNITS = ("CustomObstacles", "Wall", "PedestriansOnRoad")


def load(path):
    with open(path) as f:
        return json.load(f)


def axis_sets(path):
    return [frozenset(a["rollouts"]) for a in load(path)["axes"]]


def row_scores(fam, rid):
    named = load(f"{ROOT}/{fam}/rankavg-{rid}-vs-m23.json")["unit_sets"]["named"]["rows"]
    beh = load(f"{ROOT}/{fam}/rankavg-{rid}-vs-B3_behaviour.json")["unit_sets"]["named"]["rows"]
    rep = load(f"{ROOT}/{fam}/report-{rid}.json")
    method = [v for v in rep["rows"].values() if v.get("role") == "method"][0]
    unit = lambda d, u: d[f"h21b:F2D_{u}"]
    r = named[rid]
    return {
        "family": fam, "id": rid, "try": rep.get("methods_tried"),
        "ra": r["rank_averaged"], "ra_unit": {u: unit(r["per_unit"], u) for u in UNITS},
        "minus_m23": r["minus_m23"], "minus_b3_behaviour": beh[rid]["minus_B3_behaviour"],
        "top10": method["mean_best"], "top10_unit": {u: method["per_gap"][f"F2D_{u}"] for u in UNITS},
        "m23": {"ra": named["m23"]["rank_averaged"], "ra_unit": {u: unit(named["m23"]["per_unit"], u) for u in UNITS},
                "top10_unit": {u: rep["rows"]["m23"]["per_gap"][f"F2D_{u}"] for u in UNITS}},
    }


REF = f"{ROOT}/j193/axes"  # every family's copy of these three files is byte-identical (checked in the report)


def label_m23_axes():
    m23 = axis_sets(f"{REF}/m23.json")
    m15 = axis_sets(f"{REF}/m15-source.json")
    l8 = axis_sets(f"{REF}/route-L8.json")
    labels = []
    for a in m23:
        if a in m15:
            labels.append(f"m15-source #{m15.index(a) + 1} ({len(a)})")
        elif a in l8:
            labels.append(f"route-L8 #{l8.index(a) + 1} ({len(a)})")
        else:
            labels.append(f"other ({len(a)})")
    return m23, l8, labels


def reference_check():
    out = {}
    for name in ("m23", "m15-source", "route-L8"):
        ref = axis_sets(f"{REF}/{name}.json")
        copies = sorted(glob.glob(f"{ROOT}/j*/axes/{name}.json"))
        out[name] = {"family_copies": len(copies), "same_ordered_axes": sum(axis_sets(c) == ref for c in copies)}
    return out


def row_axes(fam, rid):
    pool = axis_sets(f"{ROOT}/{fam}/axes/{rid}.json")
    m23, l8, labels = label_m23_axes()
    held = {labels[i]: (pool.index(a) + 1 if a in pool else None) for i, a in enumerate(m23)}
    return {"pool_sizes": [len(a) for a in pool], "m23_axes_held_at": held,
            "pool_axes_equal_route_L8": sum(a in l8 for a in pool)}


def rows():
    out = []
    for f in glob.glob(f"{ROOT}/j*/rankavg-*-vs-m23.json"):
        fam = f.split("/")[-2]
        rid = re.match(r".*rankavg-(.+)-vs-m23\.json$", f).group(1)
        if int(re.sub(r"\D", "", rid)) < 71 or not os.path.exists(f"{ROOT}/{fam}/report-{rid}.json"):
            continue
        row = row_scores(fam, rid)
        if os.path.exists(f"{ROOT}/{fam}/axes/{rid}.json"):
            row.update(row_axes(fam, rid))
        out.append(row)
    return sorted(out, key=lambda r: int(re.sub(r"\D", "", r["id"])))


def counts(rs):
    m = rs[-1]["m23"]
    below = [r for r in rs if r["minus_m23"]["delta"] < 0]
    m15_4 = next(k for k in rs[-1]["m23_axes_held_at"] if k.startswith("m15-source") and k.endswith("(4)"))
    m15_7 = next(k for k in rs[-1]["m23_axes_held_at"] if k.startswith("m15-source") and k.endswith("(7)"))
    has = lambda r, k: r.get("m23_axes_held_at", {}).get(k) is not None
    return {
        "rows": len(rs), "families": len({r["family"] for r in rs}),
        "m23_identical_across_files": len({json.dumps(r["m23"], sort_keys=True) for r in rs}) == 1,
        "wall_top10_equals_m23": sum(abs(r["top10_unit"]["Wall"] - m["top10_unit"]["Wall"]) < 1e-3 for r in rs),
        "custom_top10_within_0.02_of_m23": sum(
            abs(r["top10_unit"]["CustomObstacles"] - m["top10_unit"]["CustomObstacles"]) <= 0.02 for r in rs),
        "ped_top10_below_m23": sum(r["top10_unit"]["PedestriansOnRoad"] < m["top10_unit"]["PedestriansOnRoad"] - 1e-3
                                   for r in rs),
        "ped_top10_at_or_below_0.068": sum(r["top10_unit"]["PedestriansOnRoad"] <= 0.0685 for r in rs),
        "ped_ra_unit_range": [min(r["ra_unit"]["PedestriansOnRoad"] for r in rs),
                              max(r["ra_unit"]["PedestriansOnRoad"] for r in rs)],
        "ra_range": [min(r["ra"] for r in rs), max(r["ra"] for r in rs)],
        "minus_m23_interval_above_0": sum(r["minus_m23"]["interval"][0] > 0 for r in rs),
        "minus_m23_interval_below_0": sum(r["minus_m23"]["interval"][1] < 0 for r in rs),
        "minus_m23_point_above_0": sum(r["minus_m23"]["delta"] > 0 for r in rs),
        "minus_b3_behaviour_interval_above_0": sum(r["minus_b3_behaviour"]["interval"][0] > 0 for r in rs),
        "ped_share_of_deficit_median": statistics.median(
            (r["ra_unit"]["PedestriansOnRoad"] - m["ra_unit"]["PedestriansOnRoad"]) / 3 / r["minus_m23"]["delta"]
            for r in below),
        "point_minus_lower_end_median": statistics.median(
            r["minus_m23"]["delta"] - r["minus_m23"]["interval"][0] for r in rs),
        "point_minus_lower_end_median_rows_without_m15_4": statistics.median(
            r["minus_m23"]["delta"] - r["minus_m23"]["interval"][0] for r in rs if not has(r, m15_4)),
        "rows_with_axes_files": sum("m23_axes_held_at" in r for r in rs),
        "rows_pool_holds_every_route_L8_axis_of_m23": sum(
            all(v is not None for k, v in r["m23_axes_held_at"].items() if k.startswith("route-L8"))
            for r in rs if "m23_axes_held_at" in r),
        "rows_holding_each_m23_axis": {k: sum(has(r, k) for r in rs) for k in rs[-1]["m23_axes_held_at"]},
        "m15_4_route_axis": m15_4, "m15_7_route_axis": m15_7,
        "rows_holding_m15_4": [r["id"] for r in rs if has(r, m15_4)],
        "rows_holding_m15_7": [r["id"] for r in rs if has(r, m15_7)],
        "rows_ped_top10_at_least_m23": [r["id"] for r in rs if r["top10_unit"]["PedestriansOnRoad"]
                                         >= m["top10_unit"]["PedestriansOnRoad"] - 1e-3],
    }


def table(rs):
    f = lambda x: f"{x:6.3f}"
    lines = ["id     try  RA(CO/W/P)                      top10(CO/W/P)                   RA-m23 [95%]              "
             "RA-B3beh [95%]            m15#4@ m15#7@ L8axes"]
    for r in rs:
        u, t, d, b = r["ra_unit"], r["top10_unit"], r["minus_m23"], r["minus_b3_behaviour"]
        held = r.get("m23_axes_held_at", {})
        p4 = next((v for k, v in held.items() if k.startswith("m15-source") and k.endswith("(4)")), "-")
        p7 = next((v for k, v in held.items() if k.startswith("m15-source") and k.endswith("(7)")), "-")
        lines.append(f"{r['id']:6s} {str(r['try']):4s} {f(r['ra'])} ({f(u['CustomObstacles'])}/{f(u['Wall'])}/"
                     f"{f(u['PedestriansOnRoad'])})  {f(r['top10'])} ({f(t['CustomObstacles'])}/{f(t['Wall'])}/"
                     f"{f(t['PedestriansOnRoad'])})  {f(d['delta'])} [{f(d['interval'][0])},{f(d['interval'][1])}]  "
                     f"{f(b['delta'])} [{f(b['interval'][0])},{f(b['interval'][1])}]  {str(p4):6s} {str(p7):6s} "
                     f"{r.get('pool_axes_equal_route_L8', '-')}")
    return "\n".join(lines)


if __name__ == "__main__":
    rs = rows()
    m23_labels = label_m23_axes()[2]
    result = {"m23_axis_labels": m23_labels, "reference_axes_check": reference_check(), "counts": counts(rs), "rows": rs}
    with open(f"{OUT}/tally.json", "w") as f:
        json.dump(result, f, indent=1, default=str)
    text = (table(rs) + "\n\nm23 axes: " + ", ".join(m23_labels) + "\n\nreference axes check: "
            + json.dumps(result["reference_axes_check"]) + "\n\n" + json.dumps(result["counts"], indent=1))
    with open(f"{OUT}/tally.txt", "w") as f:
        f.write(text + "\n")
    print(text)
    sys.exit(0)
