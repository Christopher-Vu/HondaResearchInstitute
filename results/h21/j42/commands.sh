#!/usr/bin/env bash
# LAPTOPWORKER 20261208-172430-21669, 2026-12-08. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j42
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j40/commands.sh)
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
cp results/h21/j40/summary.py $OUT/summary.py

# Plumbing check: a 50-frame window gives m15-source's axes exactly (printed True).
$PY $D/j42_changepoint.py $FRAMES --window 50 --name sanity-w50 --output $TMPDIR/sanity.json
$PY -c "import json; a=lambda p:[x['rollouts'] for x in json.load(open(p))['axes']]; print(a('$TMPDIR/sanity.json')==a('$OUT/axes/m15-source.json'))"
$PY -m pytest -q tests/test_j42_changepoint.py

# j42 (row committed in 0b00d90 before its score). Try 244 + 1.
$PY $D/j42_changepoint.py $FRAMES --output $OUT/axes/j42-source.json
$PY $D/pool_axes.py --name j42-cpw20L8+routeL8 --source $OUT/axes/j42-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j42.json
score j42 245

# j43 (row committed in e364cc1 before its score). Try 244 + 2.
$PY $D/j42_changepoint.py $FRAMES --place after --name j43-changepoint-after --output $OUT/axes/j43-source.json
$PY $D/pool_axes.py --name j43-cpafterL8+routeL8 --source $OUT/axes/j43-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j43.json
score j43 246

# j44 (row committed in b57967a before its score). Try 244 + 3.
$PY $D/j42_changepoint.py $FRAMES --detector local --name j44-localjump-w20 --output $OUT/axes/j44-source.json
$PY $D/pool_axes.py --name j44-jumpw20L8+routeL8 --source $OUT/axes/j44-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j44.json
score j44 247
