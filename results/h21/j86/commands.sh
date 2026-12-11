#!/usr/bin/env bash
# LAPTOPWORKER 20261211-025845-23357, 2026-12-11. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source under bash (zsh does not split $GAPS): `source results/h21/j86/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j86
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j83/summary.py results/h21/j83/match.py results/h21/j83/floor.py $OUT/
  $PY -m pytest -q tests/test_j86_grassmann.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j86_grassmann.py options
  local id=$1; shift
  $PY src/discovery/j86_grassmann.py $W50 $FRAMES --name $id-grassmann "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-grassmannL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
  labelfree $id
}
score() {  # id, try number (as results/h21/j76/commands.sh)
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








# Run by this worker, in this order, under bash. Recipe d9969e5; rows committed before each score (3553761 for j86,
# 55dc14b for j87).
# setup; time source_pool j86 > $OUT/j86-labelfree.txt 2>&1   # 3.0 s wall-clock (measured)
# score j86 284 > $OUT/j86-score.txt 2>&1                     # 2.3 s
# $PY $OUT/diag.py $W50 $FRAMES | tee $OUT/diag-q.txt        # label-free: half-split route-specificity for q = 1..6 and whitened q = 3
# source_pool j87 --window 20 > $OUT/j87-labelfree.txt 2>&1
# $PY $OUT/match.py $OUT/axes/j87-source.json $OUT/axes/j86-source.json; $PY $OUT/match.py $OUT/axes/j86-source.json $OUT/axes/j87-source.json
# $PY $OUT/match.py $OUT/axes/j87.json $OUT/axes/j86.json
# score j87 285 > $OUT/j87-score.txt 2>&1
# $PY -m pytest -q tests/test_j86_grassmann.py; $PY scripts/check_sealed_imports.py
