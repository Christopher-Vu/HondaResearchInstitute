"""Code audit r50: the recount against D56's results.json, field by field.

Seed 56 is D56's own stream, so every field should match. Seed 50 is a new stream: each quantile gap is divided by the
standard error of a difference of two streams (sqrt(2) x the recount's resampled quantile error), each count gap by the
binomial error of a difference, and every fixed word is compared.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261226-r50/compare.py
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
d56 = json.loads((REPO / "results/h21/d56-h21b-size-null/results.json").read_text())
ROWS, SETS, METRICS = list(d56["structure"]), ("primary", "named"), ("rank_averaged", "top10")
N = d56["null_draws"]


def fields(theirs: dict, mine: dict) -> dict:
    """(D56 value, recount value, kind) for every comparable field."""
    out = {}
    for row in ROWS:
        for s in SETS:
            for m in METRICS:
                t, r, key = theirs["readings"][row][s][m], mine["readings"][row][s][m], f"{row} {s} {m}"
                for k in ("mean", "sd", "min", "max"):
                    out[f"{key} {k}"] = (t["null"][k], r[k], k)
                for q, v in t["null"]["quantiles"].items():
                    out[f"{key} q{q}"] = (v, r["quantiles"][q], f"q{q}", r["quantile_se"][q])
                out[f"{key} real"] = (t["real"]["value"], r["real"]["value"], "point")
                for part in ("real", "B1_random"):
                    out[f"{key} {part} at or above"] = (t[part]["at_or_above_count"], r[part]["at_or_above"], "count")
                    out[f"{key} {part} strictly above"] = (round(t[part]["share_strictly_above"] * N),
                                                           r[part]["strictly_above"], "count")
                    out[f"{key} {part} word"] = (t[part]["word"], r[part]["word"], "word")
                out[f"{key} B1 value"] = (t["B1_random"]["value"], r["B1_random"]["value"], "point")
                out[f"{key} margin"] = (t["margin"], r["margin"], "margin")
                out[f"{key} times null"] = (t["times_null"], r["times_null"], "ratio")
                out[f"{key} answer"] = (t["answer"], r["answer"], "word")
                c, rc = theirs["comparison"][s][m], mine["compared"][f"{s} {m}"]
                out[f"{s} {m} d"] = (c["difference"], rc["d"], "margin")
                out[f"{s} {m} null-median gap"] = (c["null_median_gap"], rc["null_median_gap"], "margin")
                out[f"{s} {m} lead"] = (c["m23_minus_B3_behaviour"], rc["lead"], "point")
                out[f"{s} {m} d word"] = (c["word"], rc["word"], "word")
            for u, cell in theirs["per_unit"][row][s].items():
                mu = mine["per_unit"][row][s]["rank_averaged"][u]
                out[f"{row} {s} unit {u} real"] = (cell["real"], mu["real"], "point")
                out[f"{row} {s} unit {u} null mean"] = (cell["null_mean"], mu["null_mean"], "unit mean")
        st, ms = theirs["structure"][row], mine["structure"][row]
        for k in ("sizes", "memberships", "classes", "routes_in_two_or_more"):
            out[f"{row} structure {k}"] = (st[k], ms[k], "exact")
    for s in SETS:
        for m in METRICS:
            out[f"B1 {s} {m}"] = (theirs["gate"]["B1_random"][s][m], mine["gate"]["B1_random"][s][m], "point")
    out["failing by seed"] = (theirs["failing_by_seed"], mine["failing_by_seed"], "exact")
    out["answers"] = (theirs["answers"], mine["answers"], "word")
    return out


def numeric_gap(a, b) -> float:
    return abs(float(a) - float(b))


def report(seed: int) -> None:
    mine = json.loads((HERE / f"recount-seed{seed}.json").read_text())
    rows = fields(d56, mine)
    words = [(k, a, b) for k, (a, b, kind, *_) in rows.items() if kind in ("word", "exact") and a != b]
    numbers = {k: v for k, v in rows.items() if v[2] not in ("word", "exact")}
    largest = max(numbers.items(), key=lambda kv: numeric_gap(kv[1][0], kv[1][1]))
    print(f"seed {seed}: {len(rows)} fields; words or exact fields that differ: {len(words)}")
    for k, a, b in words:
        print(f"  differs: {k}: D56 {a!r} recount {b!r}")
    print(f"  largest numeric gap: {largest[0]} {numeric_gap(largest[1][0], largest[1][1]):.3g}")
    point_gap = max(numeric_gap(a, b) for a, b, kind, *_ in numbers.values() if kind == "point")
    print(f"  largest gap on real points, B1 values and leads: {point_gap:.3g}")
    z = {k: numeric_gap(a, b) / (np.sqrt(2) * se) for k, (a, b, kind, *rest) in numbers.items()
         if kind.startswith("q") and (se := rest[0]) > 0}
    worst = sorted(z.items(), key=lambda kv: -kv[1])[:5]
    print(f"  quantiles: {len(z)}; over 2 SE: {sum(v > 2 for v in z.values())}; over 3 SE: {sum(v > 3 for v in z.values())}")
    for k, v in worst:
        print(f"    {k}: {v:.2f} SE")
    counts = {}
    for k, (a, b, kind, *_) in rows.items():
        if kind == "count" and (a or b):
            p = (a + b) / (2 * N)
            se = np.sqrt(2 * p * (1 - p) / N) * N
            counts[k] = (a, b, abs(a - b) / se if se else 0.0)
    worst_count = max(counts.items(), key=lambda kv: kv[1][2])
    print(f"  nonzero counts: {len(counts)}; largest gap {worst_count[0]}: D56 {worst_count[1][0]} recount "
          f"{worst_count[1][1]} ({worst_count[1][2]:.2f} SE)")
    for k in ("margin", "unit mean", "ratio"):
        gaps = [numeric_gap(a, b) for a, b, kind, *_ in numbers.values() if kind == k]
        print(f"  largest gap, {k}: {max(gaps):.3g}")
    for k in ("mean", "sd", "min", "max"):
        gaps = [numeric_gap(a, b) for a, b, kind, *_ in numbers.values() if kind == k]
        print(f"  largest gap, null {k}: {max(gaps):.3g}")


for seed in (56, 50):
    report(seed)
