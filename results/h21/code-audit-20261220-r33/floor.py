"""Audit r33 check (run from the repo root with PYTHONPATH=src). Null 2 written again from chance.py's docstring and the H27 protocol, sharing no code or stream with chance.py:
10 disjoint random axes of s failing routes, metric by sets, own RNG. Then the floor's Monte Carlo error and the
ratio's spread across floor seeds."""
import json, sys
from pathlib import Path
import numpy as np
read = json.loads(Path(sys.argv[1]).read_text())
fail = {}
for line in Path(sys.argv[2], "routes.jsonl").read_text().splitlines():
    r = json.loads(line)
    if "success" in r: fail[str(r["id"])] = not r["success"]
man = [e for e in json.loads(Path(sys.argv[2], "manifest.json").read_text()) if str(e["id"]) in fail]
failing = sorted(str(e["id"]) for e in man if fail[str(e["id"])])
gaps = [frozenset(str(e["id"]) for e in man if e["role"] == "pilot_slice" and g in e["practice_gaps"] and fail[str(e["id"])])
        for g in read["primary_units"]]
n = len(failing)
def score(axes):
    tot = 0.0
    for G in gaps:
        best = s = 0.0
        for A in axes:
            best = max(best, len(A & G) / len(A | G)); s += best
        tot += s / 10
    return tot / len(gaps)
rng = np.random.default_rng(777)
stored = read["floor"]
print("failing", n, "stored sizes", list(stored["mean_by_size"]), "skipped", stored["skipped_sizes"], "best", stored["best_size"])
for s in map(int, stored["mean_by_size"]):
    x = []
    for _ in range(4000):
        p = rng.permutation(n)
        x.append(score([frozenset(failing[j] for j in p[k * s:(k + 1) * s]) for k in range(10)]))
    x = np.array(x)
    st = stored["mean_by_size"][str(s)]
    se_own, se_st = x.std(ddof=1) / np.sqrt(len(x)), x.std(ddof=1) / np.sqrt(stored["draws"])
    print(f"size {s:3d}: own mean {x.mean():.5f}  stored {st:.5f}  diff {st - x.mean():+.5f}  "
          f"in combined SEs {(st - x.mean()) / np.hypot(se_own, se_st):+.2f}  stored mean's SE {se_st:.5f}")
