"""Audit r33 check (run from the repo root with PYTHONPATH=src). Independent recompute of H27 scores from stored axes and route labels. Imports nothing from the scorer.
Units written from the prereg sentence; metric from protocol 'mean over k=1..10 of best Jaccard among top-k axes'."""
import json, sys
from fractions import Fraction
from pathlib import Path

res, axes_dir, read = map(Path, sys.argv[1:4])
fail = {}
for line in (res / "routes.jsonl").read_text().splitlines():
    r = json.loads(line)
    if "success" in r:
        fail[str(r["id"])] = not r["success"]
man = [e for e in json.loads((res / "manifest.json").read_text()) if str(e["id"]) in fail]
# units: >=5 failing slice routes and slice failure rate >= 1.5 x twin rate (exact fractions)
sl, tw = {}, {}
for e in man:
    d, gs = (sl, e["practice_gaps"]) if e["role"] == "pilot_slice" else (tw, e.get("neighbourhood_of", []))
    for g in gs:
        d.setdefault(g, []).append(fail[str(e["id"])])
units = []
for g in sorted(sl):
    fs, ns = sum(sl[g]), len(sl[g]); t = tw.get(g, []); ft, nt = sum(t), len(t)
    rate_t = Fraction(ft, nt) if nt else None
    ok = fs >= 5 and (rate_t is None or Fraction(fs, ns) >= Fraction(3, 2) * rate_t)
    if nt == 0: print("no twins:", g, fs, ns)
    if ok: units.append(g)
primary = [g for g in units if g != "F2D_Wall"]
stored = json.loads(read.read_text())
print("units", units == stored["units_rule"]["admitted"], "primary", primary == stored["primary_units"])
gaps = {g: {str(e["id"]) for e in man if e["role"] == "pilot_slice" and g in e["practice_gaps"] and fail[str(e["id"])]} for g in primary}
def J(a, b):
    u = a | b
    return Fraction(len(a & b), len(u)) if u else Fraction(0)
names = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction",
         "query-mean": "query-mean", "img-mean-allseq": "img-mean-allseq"}
worst = 0
for row, stem in names.items():
    axes = [set(map(str, a["rollouts"])) & set(fail) for a in json.loads((axes_dir / f"{stem}.json").read_text())["axes"]]
    dist = []
    for a in axes:
        if a not in dist: dist.append(a)
    dups = len(axes[:10]) - len(dist[:10])
    dist = dist[:10]
    ra, t10 = [], []
    for g in primary:
        best, tot = Fraction(0), Fraction(0)
        for k in range(10):
            if k < len(dist): best = max(best, J(dist[k], gaps[g]))
            tot += best
        ra.append(tot / 10); t10.append(best)
    s_ra, s_t = float(sum(ra) / len(ra)), float(sum(t10) / len(t10))
    cell = stored["scores"]["rows"][row]
    d = max(abs(s_ra - cell["rank_averaged"]), abs(s_t - cell["top10"]),
            *(abs(float(v) - cell["per_unit"][f"h27:{g}"]) for g, v in zip(primary, ra)))
    worst = max(worst, d)
    print(f"{row:16s} n_axes {len(axes)} dups_in_first10 {dups} ra {s_ra:.6f} top10 {s_t:.6f} max|diff| {d:.2e} "
          f"ratio {s_ra / stored['floor']['best_size_mean']:.4f}")
print("worst", worst)
