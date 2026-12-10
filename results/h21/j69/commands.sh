#!/usr/bin/env bash
# LAPTOPWORKER 20261210-000142-25342, 2026-12-10. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j69
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j67/commands.sh)
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS $MAN $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
  $PY $OUT/summary.py $OUT $1
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
mkdir -p $OUT/axes
cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
cp results/h21/j67/summary.py results/h21/j67/match.py $OUT/
$PY -m pytest -q tests/test_j69_ica.py

# j69 (recipe committed in b82350e before any H21b output; row committed in 44942bf before its score). Try 271 + 1.
$PY $D/j69_ica.py $W50 $FRAMES --output $OUT/axes/j69-source.json
$PY $D/pool_axes.py --name j69-icaL8+routeL8 --source $OUT/axes/j69-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j69.json
labelfree j69  # before scoring
score j69 272
$PY $OUT/tails.py $W50 $FRAMES 32 16 8  # label-free, after j69's score, before j70's row

# j70 (row committed in fe19ba7 before its score). Try 271 + 2.
$PY $D/j69_ica.py $W50 $FRAMES --components 16 --name j70-ica16 --output $OUT/axes/j70-source.json
$PY $D/pool_axes.py --name j70-ica16L8+routeL8 --source $OUT/axes/j70-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j70.json
labelfree j70  # before scoring
$PY $OUT/match.py $OUT/axes/j70-source.json $OUT/axes/j69-source.json  # label-free, before scoring
score j70 273
# Stopped after j70 under the stop rule (see report.md).
