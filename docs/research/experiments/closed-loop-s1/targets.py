"""Closed-loop S1 label-free target rule (chris-plans EXECUTION-PLAN S1), applied to one caption pool's groups.json.

1. The consensus grouping run is the one whose route partition has the highest mean adjusted Rand index with the
   other runs. 2. Its modes are ranked by number of failing routes. Steps 3-4 (top K=3 authorable) need S2's
   authorability call, so this writes the whole ranking: each mode's name, size, member ids and up to 20 member
   descriptions (the first 20 by salted id, which carries no order). Reads salted ids and caption text only, never a
   label or the salted-name mapping.

  python targets.py <groups.json> <pool key, e.g. d> <out.json>
"""
import json
import sys
from math import comb


def adjusted_rand(a: dict[str, int], b: dict[str, int]) -> float:
    ids = sorted(set(a) & set(b))  # a route a grouping run left unassigned is compared only where both placed it
    if len(ids) < 2:
        raise ValueError("partitions share fewer than 2 routes")
    table: dict[tuple[int, int], int] = {}
    for i in ids:
        table[a[i], b[i]] = table.get((a[i], b[i]), 0) + 1
    rows: dict[int, int] = {}
    cols: dict[int, int] = {}
    for (x, y), n in table.items():
        rows[x] = rows.get(x, 0) + n
        cols[y] = cols.get(y, 0) + n
    index = sum(comb(n, 2) for n in table.values())
    sum_rows, sum_cols = sum(comb(n, 2) for n in rows.values()), sum(comb(n, 2) for n in cols.values())
    expected = sum_rows * sum_cols / comb(len(ids), 2)
    top = (sum_rows + sum_cols) / 2
    return 1.0 if top == expected else (index - expected) / (top - expected)


def partition(run: dict) -> dict[str, int]:
    labels = {}
    for k, mode in enumerate(run["modes"]):
        for member in mode["members"]:
            if member in labels:
                raise ValueError(f"run {run['run']}: {member} is in two modes")
            labels[member] = k
    return labels


def targets(pool: dict) -> dict:
    runs = pool["runs"]
    parts = [partition(r) for r in runs]
    ari = [[adjusted_rand(p, q) for q in parts] for p in parts]
    means = [sum(row[j] for j in range(len(row)) if j != i) / (len(row) - 1) for i, row in enumerate(ari)]
    best = max(range(len(runs)), key=lambda i: (means[i], -i))
    captions = {c["id"]: c for c in pool["captions"]}
    ranked = sorted(runs[best]["modes"], key=lambda m: -len(m["members"]))
    return {
        "rule": "EXECUTION-PLAN S1 steps 1-2: consensus run by mean ARI; modes ranked by size",
        "ari": [[round(x, 4) for x in row] for row in ari],
        "mean_ari": [round(x, 4) for x in means],
        "consensus_run": runs[best]["run"],
        "routes": len(parts[best]),
        "modes": [{"rank": r + 1, "name": m["name"], "size": len(m["members"]), "members": sorted(m["members"]),
                   "descriptions": [{k: captions[i][k] for k in ("scene", "reason", "mode", "failure") if k in captions[i]}
                                    for i in sorted(m["members"])[:20]]}
                  for r, m in enumerate(ranked)],
    }


if __name__ == "__main__":
    pool = json.load(open(sys.argv[1]))[sys.argv[2]]
    out = targets(pool)
    json.dump(out, open(sys.argv[3], "w"), indent=1)
    print("mean ARI per run:", out["mean_ari"], "consensus run:", out["consensus_run"])
    for m in out["modes"]:
        print(f"{m['rank']:2d} {m['size']:4d}  {m['name']}")
