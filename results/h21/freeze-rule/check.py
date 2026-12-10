"""Recount freeze.json's headline numbers without numpy, scipy or run.py's code. Point margins are rebuilt from the
per-unit point scores stored in ../rank-transfer-why/why.json, a separate run.

    /opt/miniconda3/bin/python results/h21/freeze-rule/check.py
"""
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "freeze.json").read_text())
W = json.loads((HERE.parent / "rank-transfer-why/why.json").read_text())
ROWS, JUDGED, REF = D["rows"], D["judged"], D["reference"]
NAMED, NO_PED, PRIMARY = D["units"]["named"], D["units"]["without_pedestrians"], D["units"]["primary"]


def mean(v):
    return sum(v) / len(v)


def median(v):
    s, n = sorted(v), len(v)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    out, i = [0.0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    x, y = ranks(x), ranks(y)
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


def unit(pool, row, u, metric):
    return W["scores"][pool][row][f"unit:{u}:{metric}"]


def value(c, pool, row):
    if c == "A":
        return mean([unit(pool, row, u, "top10") for u in NAMED])
    if c == "B":
        return mean([unit(pool, row, u, "rank_averaged") for u in PRIMARY[pool]]) / D["floors"][pool]
    if c == "C":
        return mean([unit(pool, row, u, "top10") for u in NO_PED])
    return median([unit(pool, row, u, "rank_averaged") - unit(pool, REF, u, "rank_averaged") for u in PRIMARY[pool]])


def margin(c, pool, row):
    return value(c, pool, row) if c == "D" else value(c, pool, row) - value(c, pool, REF)


def same(label, mine, stored):
    assert abs(mine - stored) < 1e-9, (label, mine, stored)


def counts(lower, positive):
    def tally(frozen):
        k, p = sum(frozen), sum(positive)
        return (k, sum(f and q for f, q in zip(frozen, positive)), sum(f and not q for f, q in zip(frozen, positive)),
                comb(p, k) / comb(len(positive), k))
    default = tally([v > 0 for v in lower])
    bars = [max([0.0] + [lower[j] for j in range(len(lower)) if j != i and not positive[j]]) for i in range(len(lower))]
    return default, tally([v > b for v, b in zip(lower, bars)])


for c, cand in D["candidates"].items():
    for pool in ("h21b", "h27"):
        for r in ROWS:
            same(f"{c} {pool} {r}", margin(c, pool, r), D["margins"][c][pool][r]["point"])
    x = [margin(c, "h21b", r) for r in ROWS]
    y = [margin(c, "h27", r) for r in ROWS]
    same(f"rho {c}", spearman(x, y), cand["spearman"])
    primary = [margin("B", "h27", r) > 0 for r in JUDGED]
    lower = [D["margins"][c]["h21b"][r]["interval"][0] for r in JUDGED]
    point = [margin(c, "h21b", r) for r in JUDGED]
    for name, low in (("primary", lower), ("point_rule", point)):
        default, loo = counts(low, primary)
        stored = cand[name]
        assert default[:3] == (stored["default"]["frozen"], stored["default"]["hits"], stored["default"]["false_freezes"])
        assert loo[:3] == (stored["loo_fitted"]["frozen"], stored["loo_fitted"]["hits"], stored["loo_fitted"]["false_freezes"])
        same(f"chance {c} {name}", loo[3], stored["loo_fitted"]["chance_no_false_freeze_if_random"])
    print(f"{c}  rho {cand['spearman']:+.3f}  max H21b lower end {max(lower):+.4f}  "
          f"base {sum(primary)}/{len(primary)}  primary default/loo {default[:3]}/{loo[:3]} (point rule)  ok")
assert D["reading"]["answer"] is None and not D["reading"]["passing"]
print("reading:", D["reading"]["reading"], " ok")
