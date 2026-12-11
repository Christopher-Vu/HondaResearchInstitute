"""Recount the headline numbers of why.json from its stored per-row scores, without scipy, numpy or run.py's code.

    /opt/miniconda3/bin/python results/h21/rank-transfer-why/check.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "why.json").read_text())
ROWS = D["rows"]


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


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


def fit(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return my - b * mx, b


def pct(v, q):
    s = sorted(v)
    pos = q / 100 * (len(s) - 1)
    lo = int(pos)
    return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (pos - lo)


def series(key, scale=(1.0, 1.0)):
    return ([D["scores"]["h21b"][r][key] / scale[0] for r in ROWS], [D["scores"]["h27"][r][key] / scale[1] for r in ROWS])


def same(label, mine, stored):
    assert abs(mine - stored) < 1e-9, (label, mine, stored)
    print(f"{label:40s} {mine:+.4f}  ok")


for key, cell in D["cells"].items():
    x, y = series(key)
    same(f"rho {key}", pearson(ranks(x), ranks(y)), cell["spearman"])

for name, (hi, lo) in {"unit_set:top10": ("other:top10", "named:top10"),
                       "unit_set:rank_averaged": ("other:rank_averaged", "named:rank_averaged"),
                       "metric:named": ("named:rank_averaged", "named:top10"),
                       "metric:primary": ("primary:rank_averaged", "primary:top10")}.items():
    same(f"contrast {name}", D["cells"][hi]["spearman"] - D["cells"][lo]["spearman"], D["contrasts"][name]["difference"])

floors = (D["floors"]["h21b"], D["floors"]["h27"])
for score, key, scale in (("variants", "named:top10", (1.0, 1.0)), ("floor_ratio", "primary:rank_averaged", floors)):
    x, y = series(key, scale)
    ref = ROWS.index(D["reference"])
    x, y = [v - x[ref] for v in x], [v - y[ref] for v in y]
    a, b = fit(x, y)
    reg = D["regression"][score]
    same(f"{score} slope", b, reg["slope"])
    same(f"{score} intercept", a, reg["intercept"])
    resid = []
    for i in range(len(x)):
        ai, bi = fit(x[:i] + x[i + 1:], y[:i] + y[i + 1:])
        resid.append(y[i] - (ai + bi * x[i]))
    lo = pct(resid, 2.5)
    same(f"{score} d0", -a / b, reg["d0"])
    same(f"{score} d+", (-lo - a) / b, reg["d_plus"])
    same(f"{score} largest H21b margin", max(x), reg["largest_h21b_margin"])
print("all recounts match to 1e-9")
