"""D28: compare this folder's results.json with D27's, number by number, under protocol.md's tolerances.

Run only after results.json is committed (protocol.md, Independence). Writes compare.json and prints the table rows
that report.md quotes.
"""

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
D27 = HERE.parent / "h27-three-seed-robust" / "results.json"

STAT_SPOTS = {"point": None, "median": None, "lo": 0, "hi": 1}
TOLERANCE = {("score", "point"): 0.002, ("score", "spread"): 0.02, ("ratio", "point"): 0.02, ("ratio", "spread"): 0.2}
NOISE_FACTOR = 3 * math.sqrt(2)


def d27_name(row):
    return row.replace("-", "_") if row.startswith("B3") else row


def stat_of(cell, stat, negate=False):
    if stat == "point":
        value = cell.get("point", cell.get("delta"))
    elif stat == "median":
        value = cell.get("median")
    else:
        ends = cell["interval"]
        if negate:
            ends = [-ends[1], -ends[0]]
        return ends[STAT_SPOTS[stat]]
    if value is None:
        return None
    return -value if negate else value


def part_a(d27, mine):
    out = []
    for pool, src in (("three", "three_seed"), ("h21b", "h21b")):
        for stat in STAT_SPOTS:
            out.append((f"A.floor.{pool}.{stat}", stat_of(d27["A"][src]["floor"], stat), "score", stat))
        for row in ("m23", "m40", "B3-infraction", "B3-behaviour"):
            cell = d27["A"][src]["ratios"][d27_name(row)]
            for stat in STAT_SPOTS:
                out.append((f"A.{row}.{pool}.{stat}", stat_of(cell, stat), "ratio", stat))
    for row in ("m23", "m40", "B3-infraction", "B3-behaviour"):
        cell = d27["A"]["rows"][d27_name(row)]["three_minus_h21b"]
        for stat in STAT_SPOTS:
            out.append((f"A.{row}.gap.{stat}", stat_of(cell, stat), "ratio", stat))
    return out


def find_pair(pairs, a, b):
    for pair in pairs:
        if (pair["a"], pair["b"]) == (a, b):
            return pair, False
        if (pair["a"], pair["b"]) == (b, a):
            return pair, True
    raise KeyError((a, b))


def part_b(d27, mine):
    three = d27["B"]["three_seed"]
    out = []
    for metric, src in (("rank", "rank_averaged"), ("top10", "top10")):
        floor = three["floor"][src]
        out.append((f"B.floor.{metric}.value", floor["best_size_mean"], "score", "point"))
        out.append((f"B.floor.{metric}.p975", floor["p97.5_at_best_size"], "score", "point"))
        for key in mine:
            parts = key.split(".")
            if not key.startswith("B.") or parts[2] != metric:
                continue
            name = parts[1]
            if " - " in name:
                a, b = (d27_name(x) for x in name.split(" - "))
                pair, flipped = find_pair(three["pairs"], a, b)
                stat = parts[3]
                if stat == "median":
                    continue
                out.append((key, stat_of(pair[src], stat, negate=flipped), "score", stat))
            elif name != "floor":
                row = three["rows"][d27_name(name)][src]
                out.append((key, row[parts[3]], "score" if parts[3] == "score" else "ratio", "point"))
    return out


def part_c(d27, mine):
    pools = d27["C"]["pools"]
    out = []
    for unit in ("PedestriansOnRoad", "CustomObstacles", "RightConstruction", "FullyBlocked", "BadParking", "Animals",
                 "Wall"):
        cell = pools["h27x3"]["rows"]["m23"]["units"][f"F2D_{unit}"]
        out.append((f"C.{unit}.score", cell["rank_averaged"], "score", "point"))
        out.append((f"C.{unit}.top10", cell["top10"], "score", "point"))
        if cell["share"] is not None:
            out.append((f"C.{unit}.share", cell["share"], "score", "point"))
        out.append((f"C.{unit}.floor", cell["unit_floor"], "score", "point"))
        out.append((f"C.{unit}.ratio", cell["unit_ratio"], "ratio", "point"))
        for name, src in (("h21b", "h21b"), ("two", "h27")):
            out.append((f"C.{unit}.{name}", pools[src]["rows"]["m23"]["units"][f"F2D_{unit}"]["rank_averaged"],
                        "score", "point"))
    return out


def facts(d27, mine_facts, mine_pools):
    pools = d27["C"]["pools"]
    three = pools["h27x3"]["rows"]["m23"]["units"]
    expected = {
        "A.floor.three.size": d27["B"]["three_seed"]["floor"]["rank_averaged"]["best_size"],
        "A.floor.h21b.size": pools["h21b"]["floor"]["joint_best_size"],
        "B.floor.rank.size": d27["B"]["three_seed"]["floor"]["rank_averaged"]["best_size"],
        "B.floor.top10.size": d27["B"]["three_seed"]["floor"]["top10"]["best_size"],
        "C.joint_size": pools["h27x3"]["floor"]["joint_best_size"],
    }
    for row in ("m23", "m40", "B3-infraction", "B3-behaviour"):
        labels = d27["A"]["rows"][d27_name(row)]["labels"]["three_seed"]
        expected[f"A.{row}.three.label"] = labels["floor"]
        expected[f"A.{row}.gap.label"] = labels["h21b"]
    for metric, src in (("rank", "rank_averaged"), ("top10", "top10")):
        pairs = d27["B"]["three_seed"]["pairs"]
        expected[f"B.{metric}.separated"] = sorted(
            f"{p['a']} - {p['b']}" if p[src]["separated"] > 0 else f"{p['b']} - {p['a']}"
            for p in pairs if p[src]["separated"] != 0)
        expected[f"B.{metric}.edge"] = sorted(
            f"{p['a']} - {p['b']}" for p in pairs
            if p[src]["separated"] == 0 and min(abs(e) for e in p[src]["interval"]) <= 0.002 + 1e-12)
    for unit in ("BadParking", "CustomObstacles", "FullyBlocked", "PedestriansOnRoad", "RightConstruction", "Animals",
                 "Wall"):
        cell = three[f"F2D_{unit}"]
        expected[f"C.{unit}.best"] = {"rank": cell["best_rank"], "size": cell["best_axis_size"],
                                      "held": cell["overlap"], "unit_failing": cell["failing_slice"]}
    for name, src in (("three", "h27x3"), ("h21b", "h21b"), ("two", "h27")):
        expected[f"pool.{name}.routes"] = pools[src]["routes"]
        expected[f"pool.{name}.failing"] = pools[src]["failing"]
        expected[f"pool.{name}.primary"] = [u.removeprefix("F2D_") for u in pools[src]["primary"]]
    mine = dict(mine_facts)
    for name, pool in mine_pools.items():
        for key in ("routes", "failing", "primary"):
            mine[f"pool.{name}.{key}"] = pool[key]
    rows = []
    for key, value in expected.items():
        ours = mine[key]
        if isinstance(ours, list) and key.startswith("B."):
            ours = sorted(x.replace("B3-", "B3_") for x in ours)
        rows.append({"key": key, "d27": value, "ours": ours, "equal": ours == value})
    return rows


def verdict(diff, tol, sigma):
    if abs(diff) <= tol:
        return "match"
    if sigma > 0 and abs(diff) <= NOISE_FACTOR * sigma:
        return "noise"
    return "mismatch"


def main():
    d27 = json.loads(D27.read_text())
    mine = json.loads((HERE / "results.json").read_text())
    numbers, sigma = mine["numbers"], mine["sigma"]
    rows = []
    for key, theirs, scale, stat in part_a(d27, numbers) + part_b(d27, numbers) + part_c(d27, numbers):
        tol = TOLERANCE[(scale, "point" if stat == "point" else "spread")]
        diff = numbers[key] - theirs
        rows.append({"key": key, "d27": theirs, "ours": numbers[key], "diff": diff, "tolerance": tol,
                     "sigma": sigma[key], "verdict": verdict(diff, tol, sigma[key]),
                     "printed_equal": round(theirs, 2 if scale == "ratio" else 3)
                     == round(numbers[key], 2 if scale == "ratio" else 3)})
    fact_rows = facts(d27, mine["facts"], mine["pools"])
    counts = {}
    for row in rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    result = {"numbers": rows, "facts": fact_rows, "verdicts": counts,
              "facts_equal": sum(r["equal"] for r in fact_rows), "facts_total": len(fact_rows),
              "printed_rounding_differs": [r["key"] for r in rows if not r["printed_equal"]]}
    (HERE / "compare.json").write_text(json.dumps(result, indent=1) + "\n")
    for row in rows:
        print(f"| {row['key']} | {row['d27']:+.4f} | {row['ours']:+.4f} | {row['diff']:+.4f} | {row['tolerance']:g} "
              f"| {row['sigma']:.4f} | {row['verdict']} |")
    for row in fact_rows:
        if not row["equal"]:
            print("FACT DIFFERS", row)
    print(counts, f"facts equal {result['facts_equal']} of {result['facts_total']}")
    print("printed rounding differs:", result["printed_rounding_differs"])


if __name__ == "__main__":
    main()
