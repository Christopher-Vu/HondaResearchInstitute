#!/usr/bin/env bash
# LAPTOPWORKER 20261208-143903-32478, 2026-12-08. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
POOL=results/savio/f2d-h21b/pool
H21B=results/h21/h21b
OUT=results/h21/j40
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS $MAN $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
}
mkdir -p $OUT/axes
cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/

# route-L8 rebuilt here equals the recorded file (printed True).
$PY $D/cache_methods.py $POOL/cache.npz --method m03 --summary route --layer 8 --name route-L8 --output $TMPDIR/routeL8.json
$PY -c "import json; a=lambda p:[x['rollouts'] for x in json.load(open(p))['axes']]; print(a('$TMPDIR/routeL8.json')==a('$OUT/axes/route-L8.json'))"
$PY -m pytest -q tests/test_j40_nmf.py

# j40 (row committed in b983dfd before its score). Try 242 + 1.
$PY $D/j40_nmf.py $POOL/cache-w50.npz --output $OUT/axes/j40-source.json
$PY $D/pool_axes.py --name j40-routeL8+nmf --source $OUT/axes/route-L8.json --source $OUT/axes/j40-source.json --output $OUT/axes/j40.json
score j40 243

# Label-free diagnostic of j40's own outputs (no key read), then j41 (row committed in 33450e6 before its score). Try 242 + 2.
$PY $OUT/diag/j40_diag.py
$PY $D/j40_nmf.py $POOL/cache-w50.npz --ks 10 --name j41-nmf-k10 --output $OUT/axes/j41-source.json
$PY $D/pool_axes.py --name j41-routeL8+nmf-k10 --source $OUT/axes/route-L8.json --source $OUT/axes/j41-source.json --output $OUT/axes/j41.json
score j41 244
$PY $OUT/diag/j41_diag.py   # after j41's score, axis files only
$PY $OUT/summary.py $OUT j40; $PY $OUT/summary.py $OUT j41
