"""Recount the headline statistics of rank-transfer.json without run.py's code or scipy: average ranks and
Pearson for Spearman, pair counting for Kendall tau-b, plain sets for top-5 retention, plain means for the drop."""
import json
import sys
from pathlib import Path

import numpy as np

out = json.loads((Path(__file__).resolve().parent / "rank-transfer.json").read_text())


def average_ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    ranks = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return np.array(ranks)


def kendall_tau_b(x, y):
    concordant = discordant = tie_x = tie_y = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = np.sign(x[i] - x[j]), np.sign(y[i] - y[j])
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tie_x += 1
            elif dy == 0:
                tie_y += 1
            elif dx == dy:
                concordant += 1
            else:
                discordant += 1
    return (concordant - discordant) / np.sqrt((concordant + discordant + tie_x) * (concordant + discordant + tie_y))


def top(scores, k=5):
    cut = sorted(scores.values(), reverse=True)[k - 1]
    return {r for r, s in scores.items() if s >= cut}


failures = 0
for score in ("variants", "floor_ratio"):
    rows = out["rows"]
    x = [out["h21b"]["rows"][r][score] for r in rows]
    y = [out["h27"]["rows"][r][score] for r in rows]
    rho = np.corrcoef(average_ranks(x), average_ranks(y))[0, 1]
    tau = kendall_tau_b(x, y)
    before, after = dict(zip(rows, x)), dict(zip(rows, y))
    t5 = top(before)
    kept = len(t5 & top(after))
    drops = {r: before[r] - after[r] for r in rows}
    top_drop = np.mean([drops[r] for r in t5])
    rest_drop = np.mean([drops[r] for r in rows if r not in t5])
    s = out["statistics"][score]
    checks = {"spearman": (rho, s["all"]["spearman"]), "kendall": (tau, s["all"]["kendall"]),
              "kept": (kept, s["retention"]["kept"]), "top_drop": (top_drop, s["drop"]["top_mean_drop"]),
              "rest_drop": (rest_drop, s["drop"]["rest_mean_drop"])}
    for name, (mine, theirs) in checks.items():
        ok = abs(mine - theirs) < 1e-9
        failures += not ok
        print(f"{score:12s} {name:9s} recount {mine:+.6f}  run.py {theirs:+.6f}  {'ok' if ok else 'MISMATCH'}")
    print(f"{score:12s} H21b top 5: {sorted(t5)}  H27 top 5: {sorted(top(after))}")
sys.exit(failures)
