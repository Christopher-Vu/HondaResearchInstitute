"""Code audit r48: D54's results.json against this recount, field by field, with the Monte Carlo error of each quantile.

    PYTHONPATH=src python results/h21/code-audit-20261226-r48/compare.py > results/h21/code-audit-20261226-r48/compare.txt
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
D54 = json.loads((HERE.parents[0] / "d54-h28-size-null/results.json").read_text())


def rows(recount: dict):
    for m in ("rank_averaged", "top10"):
        mine, theirs = recount["readings"][m], D54["readings"][m]
        for k in ("mean", "sd", "min", "max"):
            yield m, k, theirs["null"][k], mine[k], None
        for q, v in theirs["null"]["quantiles"].items():
            yield m, f"q{q}", v, mine["quantiles"][q], mine["quantile_mc_se"][q]
        for name in ("caption", "B3_behaviour", "B1_random"):
            yield m, f"{name} at or above", theirs["places"][name]["at_or_above_count"], mine["places"][name]["at_or_above"], None
            assert theirs["places"][name]["word"] == mine["places"][name]["word"]
        yield m, "beat B3 count", theirs["share_beating_B3_behaviour"]["count"], mine["beat_behaviour"]["count"], None
        yield m, "members part", theirs["members_part"], mine["members_part"], None
        yield m, "sizes part", theirs["sizes_part"], mine["sizes_part"], None
        yield m, "null median / B1", theirs["times_random"]["null_median"], mine["null_median_over_B1"], None
        for a, b in zip(D54["per_run"][m], recount["per_run"][m]):
            yield m, f"run{a['run']} real", a["real"], b["real"], None
            yield m, f"run{a['run']} at or above", a["at_or_above_count"], b["at_or_above"], None
            for q in ("2.5", "50", "97.5"):
                yield m, f"run{a['run']} q{q}", a["null_quantiles"][q], b["null"][q], None
    for unit, v in D54["per_unit"].items():
        yield "unit", f"{unit} real", v["real"], recount["per_unit"][unit]["real"], None
        yield "unit", f"{unit} null mean", v["null_mean"], recount["per_unit"][unit]["null_mean"], None


for seed in (54, 48):
    recount = json.loads((HERE / f"recount-seed{seed}.json").read_text())
    assert recount["answer"] == D54["answer"]
    table = list(rows(recount))
    worst = max(table, key=lambda r: abs(r[3] - r[2]))
    print(f"seed {seed}: {len(table)} fields; largest difference {abs(worst[3] - worst[2]):.3g} ({worst[0]} {worst[1]}); "
          f"answer '{recount['answer']}' equal")
    if seed == 48:
        for m, name, theirs, mine, se in table:
            z = "" if se is None else f"  se(diff) {math.sqrt(2) * se:.6f}  z {(mine - theirs) / (math.sqrt(2) * se):+.2f}"
            print(f"  {m:13s} {name:34s} D54 {theirs:.6f}  r48 {mine:.6f}  diff {mine - theirs:+.6f}{z}")
