#!/usr/bin/env bash
# LAPTOPWORKER 20261212-193628-22412, 2026-12-12. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source under bash (zsh does not split $GAPS): `source results/h21/j143/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j143
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j76/summary.py results/h21/j76/match.py results/h21/j76/floor.py $OUT/
  $PY -m pytest -q tests/test_j143_mppca.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j143_mppca.py options; the script stops unless Ward on m15's points reproduces m15-source.json
  local id=$1; shift
  $PY src/discovery/j143_mppca.py $W50 $FRAMES --m15 $OUT/axes/m15-source.json --m23 $OUT/axes/m23.json --name $id-mppca "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-mppcaL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
  labelfree $id
}
score() {  # id, try number (as results/h21/j123/commands.sh)
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS $MAN $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
  $PY $OUT/summary.py $OUT $1
  $PY $OUT/floor.py $1 $OUT/axes/$1.json
}

reproduce() {  # cheap check of the saved label-free output against the committed code: chosen fit, two grid cells, seeds
  $PY - <<'PY'
import json
from pathlib import Path
import numpy as np
from discovery import j123_aib, j143_mppca as m
from discovery.j76_sfa import load
saved = json.loads(Path("results/h21/j143/j143-labelfree.txt").read_text().splitlines()[0])["diagnostics"]
grid = {(r["k"], r["q"]): r for r in saved["bic_grid"]}
ids, failing, _, clouds = j123_aib.route_clouds(Path("results/savio/f2d-h21b/pool/cache-w50.npz"),
                                                Path("results/savio/f2d-h21b/pool/frames.npz"))
x = np.concatenate(clouds)
for k, q in [(2, 1), (8, 4)]:
    fit = m.fit_mppca(x, k, q)
    print(k, q, round(m.bic(fit, *x.shape), 1) == grid[(k, q)]["bic"], len(fit["trace"]) == grid[(k, q)]["iterations"])
(axes, partition), mixtures, fit = m.source(clouds, failing, ids, "j143-mppca", 32, 8)
src = json.loads(Path("results/h21/j143/axes/j143-source.json").read_text())["axes"]
print(32, 8, round(m.bic(fit, *x.shape), 1) == grid[(32, 8)]["bic"], [a["rollouts"] for a in axes] == [a["rollouts"] for a in src],
      m.fit_summary(fit, x) == saved["fit"], m.mixture_summary(mixtures[failing]) == saved["failing_mixtures"],
      m.cut_summary(partition) == saved["cuts"])
seeds = [[round(float(v), 2) for v in load("j71_motifs").best_match(src, m.source(clouds, failing, ids, "s", 32, 8, s)[0][0])]
         for s in (1, 2)]
print("seeds", seeds == saved["fit_seed_per_axis"])
PY
  $PY $D/pool_axes.py --name j143-mppcaL8+routeL8 --source $OUT/axes/j143-source.json --source $OUT/axes/route-L8.json --output $TMPDIR/j143-pool.json
  cmp $TMPDIR/j143-pool.json $OUT/axes/j143.json && echo pool identical
}

# q_scout, rule fixed before it ran (label-free: activations and pass/fail only). j144's route BIC put q on the grid's edge
# (q 8). Fit K 6, 8, 12 at q 10 and 12 (seed 0, j143's EM). If no cell beats j144's route BIC 66,926.2, q 8 stands and
# there is no label-free sign of another grouping from this edge, so the section stops. If one does, the least such cell's
# source is built; j145 is that cell only if its source's median best-match Jaccard to j144's source is below 0.7.
# K_SCOUT="2 3 4" Q_SCOUT=10 BEST=66238.3 AGAINST=j145 q_scout: the same check, rule fixed before it ran, for the
# cells j145's row left unfitted (K 2, 3, 4 at q 10). j146 runs only if one beats j145's route BIC 66,238.3 and its
# source's median best-match Jaccard to j145's source is below 0.7; otherwise the section stops.
q_scout() {
  $PY - <<'PY'
import json
from pathlib import Path
import numpy as np
from discovery import j123_aib, j143_mppca as m
from discovery.j76_sfa import load
ids, failing, _, clouds = j123_aib.route_clouds(Path("results/savio/f2d-h21b/pool/cache-w50.npz"),
                                                Path("results/savio/f2d-h21b/pool/frames.npz"))
x = np.concatenate(clouds)
n, d = x.shape
rows = []
import os
for k in map(int, os.environ.get("K_SCOUT", "6 8 12").split()):
    for q in map(int, os.environ.get("Q_SCOUT", "10 12").split()):
        fit = m.fit_mppca(x, k, q)
        row = {"k": k, "q": q, "loglik": round(fit["trace"][-1], 1), "params": m.parameter_count(d, k, q),
               "iterations": len(fit["trace"]), "converged": fit["converged"]}
        row["route_bic"] = round(m.route_bic(row, n, len(clouds)), 1)
        rows.append(row)
        print(json.dumps(row), flush=True)
best = min(rows, key=lambda r: r["route_bic"])
bar, against = float(os.environ.get("BEST", "66926.2")), os.environ.get("AGAINST", "j144")
if best["route_bic"] >= bar:
    print(f"no cell beats {against}'s route BIC {bar}: stop")
else:
    earlier = json.loads(Path(f"results/h21/j143/axes/{against}-source.json").read_text())["axes"]
    axes = m.source(clouds, failing, ids, "scout", best["k"], best["q"])[0][0]
    match = [round(float(v), 2) for v in load("j71_motifs").best_match(axes, earlier)]
    print("least", best["k"], best["q"], f"source to {against}'s source", match, "median", float(np.median(match)))
PY
}

# Run by worker 20261212-193628-22412, under bash:
# setup; time source_pool j143 > $OUT/j143-labelfree.txt 2>&1      # BIC picks K and q
# Run by worker 20261213-054626-31695 (outputs above copied from the first worker's saved folder), under bash:
# reproduce; $PY $OUT/components.py $W50 $FRAMES 32 8 > $OUT/j143-components.txt   # row committed before score
# score j143 305 > $OUT/j143-score.txt 2>&1
# source_pool j144 --select routes --grid $OUT/axes/j143-source.json > $OUT/j144-labelfree.txt 2>&1   # row before score
# $PY $OUT/match.py $OUT/axes/j144-source.json $OUT/axes/j143-source.json; $PY $OUT/match.py $OUT/axes/j144.json $OUT/axes/j143.json
# score j144 306 > $OUT/j144-score.txt 2>&1
# q_scout > $OUT/j144-q-scout.txt 2>&1
# source_pool j145 --select routes --grid $OUT/axes/j143-source.json --k 6 --q 10 > $OUT/j145-labelfree.txt 2>&1   # row before score
# score j145 307 > $OUT/j145-score.txt 2>&1
# K_SCOUT="2 3 4" Q_SCOUT=10 BEST=66238.3 AGAINST=j145 q_scout > $OUT/j145-k-scout.txt 2>&1
