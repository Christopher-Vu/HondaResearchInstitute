#!/usr/bin/env bash
# LAPTOPWORKER 20261212-143738-6363, 2026-12-12, resumed from worker 20261212-093455-19536 (cfcaa2c); then
# 20261212-193609-13444 (j134 option, 2bd288c) and 20261213-004116-14359 (this run). Exact commands,
# in order, from the clone root. Exploratory, dev, H21b only. Built from results/h21/j123/commands.sh.
# Source under bash (zsh does not split $GAPS): `source results/h21/j133/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j133
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j76/summary.py results/h21/j76/match.py results/h21/j76/floor.py $OUT/
  $PY -m pytest -q tests/test_j133_hyperbolic.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j133_hyperbolic.py options; the script stops unless Ward on m15's points reproduces m15-source.json
  local id=$1; shift
  $PY src/discovery/j133_hyperbolic.py $W50 --m15 $OUT/axes/m15-source.json --m23 $OUT/axes/m23.json --name $id-poincare "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-poincareL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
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

# Run in this order, under bash. Worker 20261213-054630-10450 ran setup and both label-free passes (47 min each,
# measured; saved uncommitted at the usage limit). Worker 20261213-110009-7273 copied them, refitted the embedding once
# with the committed code (one fit, 72 s; same loss 1.037 and the same source and pool axes for both groupings), and
# committed j133's row (ef8cda8) and j134's row (0920db6) before scoring either.
# setup
# { time source_pool j133; } > $OUT/j133-labelfree.txt 2>&1                    # 46 min 56 s
# { time source_pool j134 --grouping angle; } > $OUT/j134-labelfree.txt 2>&1   # 46 min 46 s
# { time score j133 309; } > $OUT/j133-score.txt 2>&1                          # 2.0 s; no lead
# { time score j134 310; } > $OUT/j134-score.txt 2>&1                          # 2.3 s; no lead; stop rule holds after 2 of 5 tries
