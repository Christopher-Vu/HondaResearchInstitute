#!/usr/bin/env bash
# LAPTOPWORKER 20261209-101616-17680, 2026-12-09. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j59
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j56/commands.sh)
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS $MAN $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
  $PY $OUT/summary.py $OUT $1
}
mkdir -p $OUT/axes
cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
cp results/h21/j51/axes/j52-source.json results/h21/j56/axes/j58-source.json $OUT/axes/
cp results/h21/j56/summary.py $OUT/summary.py
cp results/h21/j56/match.py $OUT/match.py
$PY -m pytest -q tests/test_j59_topo.py

# j59 (row committed in ef564df before its score). Try 261 + 1.
$PY $D/j59_topo.py $W50 $FRAMES --output $OUT/axes/j59-source.json
$PY $D/pool_axes.py --name j59-ripsL8+routeL8 --source $OUT/axes/j59-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j59.json
$PY $OUT/match.py $OUT/axes/j59-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j59-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j59-source.json $OUT/axes/j52-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j59-source.json $OUT/axes/j58-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j59.json $OUT/axes/m23.json                # label-free, before scoring
score j59 262

# j60 (row committed in 9063af0 before its score). Try 261 + 2.
$PY $D/j59_topo.py $W50 $FRAMES --with-point --name j60-rips-point-ward --output $OUT/axes/j60-source.json
$PY $D/pool_axes.py --name j60-ripspointL8+routeL8 --source $OUT/axes/j60-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j60.json
$PY $OUT/match.py $OUT/axes/j60-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j60-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j60-source.json $OUT/axes/j59-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j60.json $OUT/axes/m23.json                # label-free, before scoring
score j60 263

# Label-free check quoted in j61's row (block makeup of j59's distance, run after j60's score). Not scored, not a try.
$PY $OUT/diag.py $W50 $FRAMES $OUT/diag/j59-diag.json

# j61 (row committed in 5b666e8 before its score). Try 261 + 3.
$PY $D/j59_topo.py $W50 $FRAMES --with-point --loops-only --name j61-loops-point-ward --output $OUT/axes/j61-source.json
$PY $D/pool_axes.py --name j61-loopspointL8+routeL8 --source $OUT/axes/j61-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j61.json
$PY $OUT/match.py $OUT/axes/j61-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j61-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j61-source.json $OUT/axes/j60-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j61.json $OUT/axes/m23.json                # label-free, before scoring
score j61 264
