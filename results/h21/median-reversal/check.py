"""Recount reversal.json's headline rhos, median units and supported set without numpy, scipy or run.py's code,
from the per-unit scores in ../rank-transfer-why/why.json and the D margins in ../freeze-rule/freeze.json.

    /opt/miniconda3/bin/python results/h21/median-reversal/check.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "reversal.json").read_text())
S = json.loads((HERE.parent / "rank-transfer-why/why.json").read_text())["scores"]
F = json.loads((HERE.parent / "freeze-rule/freeze.json").read_text())
ROWS, PRIMARY, POOLS = R["rows"], R["units"]["primary"], ("h21b", "h27")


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


def margins(pool, row, ref, units):
    return {u: S[pool][row][f"unit:{u}:rank_averaged"] - S[pool][ref][f"unit:{u}:rank_averaged"] for u in units}


def rho(rows, ref, units):
    x, y = ([median(list(margins(p, r, ref, units[p]).values())) for r in rows] for p in POOLS)
    return spearman(x, y), x, y


def same(label, mine, stored):
    assert abs(mine - stored) < 1e-9, (label, mine, stored)


base, x, y = rho(ROWS, "m23", PRIMARY)
for p, vals in zip(POOLS, (x, y)):
    for r, v in zip(ROWS, vals):
        same(f"D {p} {r}", v, F["margins"]["D"][p][r]["point"])
same("base rho", base, F["candidates"]["D"]["spearman"])
common = [u for u in PRIMARY["h21b"] if u in PRIMARY["h27"]]
checks = {"a_common_units": rho(ROWS, "m23", {p: common for p in POOLS})[0],
          "b_reference_B3_behaviour": rho(ROWS, "B3_behaviour", PRIMARY)[0],
          "d_searched_rows_only": rho(R["searched"], "m23", PRIMARY)[0]}
for name, mine in checks.items():
    same(name, mine, R["tests"][name]["rho"])
for u, stored in R["tests"]["c_leave_one_unit_out"].items():
    same(f"c {u}", rho(ROWS, "m23", {p: [v for v in PRIMARY[p] if v != u] for p in POOLS})[0], stored["rho"])
for r in ROWS:
    for p in POOLS:
        m = margins(p, r, "m23", PRIMARY[p])
        order = sorted(m, key=lambda u: (m[u], u))
        n = len(order)
        assert R["descriptive"]["median_units_m23"][r][p] == (order[n // 2:n // 2 + 1] if n % 2
                                                              else order[n // 2 - 1:n // 2 + 1]), (r, p)
supported = {"a": R["tests"]["a_common_units"]["interval"][1] >= 0,
             "b": R["tests"]["b_reference_B3_behaviour"]["interval"][1] >= 0,
             "c": any(v["interval"][1] >= 0 for v in R["tests"]["c_leave_one_unit_out"].values()),
             "d": R["tests"]["d_searched_rows_only"]["interval"][1] >= 0}
assert supported == R["supported"], (supported, R["supported"])
print(f"base rho {base:+.4f}; " + "; ".join(f"{k} {v:+.4f}" for k, v in checks.items()))
print("supported:", [k for k, v in supported.items() if v], " reading:", R["reading"], " ok")
