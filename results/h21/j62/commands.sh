#!/usr/bin/env bash
# LAPTOPWORKER 20261209-142750-25572, 2026-12-09. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j62
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j59/commands.sh)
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
cp results/h21/j59/axes/j59-source.json results/h21/j56/axes/j58-source.json $OUT/axes/
cp results/h21/j59/summary.py $OUT/summary.py
cp results/h21/j59/match.py $OUT/match.py
$PY -m pytest -q tests/test_j62_sig.py

# j62 (row committed in a81208f before its score). Try 264 + 1.
$PY $D/j62_sig.py $W50 $FRAMES --output $OUT/axes/j62-source.json
$PY $D/pool_axes.py --name j62-sigL8+routeL8 --source $OUT/axes/j62-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j62.json
$PY $OUT/match.py $OUT/axes/j62-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j62-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j62-source.json $OUT/axes/j59-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j62-source.json $OUT/axes/j58-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j62.json $OUT/axes/m23.json                # label-free, before scoring
score j62 265

# j63 (row committed in 4e222b8 before its score). Try 264 + 2.
$PY $D/j62_sig.py $W50 $FRAMES --log --name j63-logsig-ward --output $OUT/axes/j63-source.json
$PY $D/pool_axes.py --name j63-logsigL8+routeL8 --source $OUT/axes/j63-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j63.json
$PY $OUT/match.py $OUT/axes/j63-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j63-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j63-source.json $OUT/axes/j62-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j63-source.json $OUT/axes/j59-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j63.json $OUT/axes/m23.json                # label-free, before scoring
score j63 266

# Label-free check quoted in j64's row (what j62's and j63's distances read, run after j63's score). Not scored, not a try.
$PY $OUT/diag.py $W50 $FRAMES $OUT/diag/j62-j63-diag.json

# j64 (row committed in 104d52d before its score). Try 264 + 3.
cp results/h21/j59/axes/j60-source.json $OUT/axes/
$PY $D/j62_sig.py $W50 $FRAMES --log --with-point --name j64-logsig-point-ward --output $OUT/axes/j64-source.json
$PY $D/pool_axes.py --name j64-logsigpointL8+routeL8 --source $OUT/axes/j64-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j64.json
$PY $OUT/match.py $OUT/axes/j64-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j64-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j64-source.json $OUT/axes/j63-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j64-source.json $OUT/axes/j60-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j64.json $OUT/axes/m23.json                # label-free, before scoring
score j64 267
