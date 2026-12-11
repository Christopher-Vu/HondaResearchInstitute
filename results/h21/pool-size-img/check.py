"""Recount pool-size-img's headline numbers from draws.json alone, without run.py's code.

    python results/h21/pool-size-img/check.py
"""
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
new = json.loads((HERE / "draws.json").read_text())
old = {d["draw"]: d for d in json.loads((HERE.parent / "pool-size/draws.json").read_text())}
summary = json.loads((HERE / "summary.json").read_text())

assert len(new) == 31 and {d["draw"] for d in new} == set(old)
for d in new:
    for row in ("m23", "query-mean"):
        assert d["ratios"][row] == old[d["draw"]]["ratios"][row], (d["draw"], row)
print("gate: all 31 draws reproduce m23 and query-mean exactly (==)")

for row in ("img-mean-allseq", "m23", "query-mean", "B3_infraction"):
    by_size = {}
    for d in new:
        by_size.setdefault(d["pairs"], []).append(d["ratios"][row])
    medians = {n: statistics.median(v) for n, v in sorted(by_size.items())}
    recount = medians[100] - medians[34]
    assert abs(recount - summary["rise_34_to_100"][row]) < 1e-12, row
    cells = "  ".join(f"{n}: {m:.2f} ({min(by_size[n]):.2f}-{max(by_size[n]):.2f})" for n, m in medians.items())
    print(f"{row:16s} {cells}  rise {recount:+.2f}")

stored = max(abs(d["ratios"]["img-mean-allseq"] - old[d["draw"]]["ratios"]["img-mean-allseq"]) for d in new)
print(f"img-mean-allseq max |new - pool-size stored| = {stored:.3g}")
rise = summary["rise_34_to_100"]["img-mean-allseq"]
expected = "size_dependent" if rise > 0.5 else "not_size_dependent" if rise < 0.3 else "no_conclusion"
assert summary["reading"] == expected
print("reading:", expected)
