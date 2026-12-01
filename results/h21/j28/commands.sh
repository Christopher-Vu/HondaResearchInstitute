#!/usr/bin/env bash
# LAPTOPWORKER 20261201-004541-6239, 2026-12-01. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
POOL=results/savio/f2d-h21b/pool
OUT=results/h21/j28
H21B=results/h21/h21b
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$H21B/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, axes file, try number
  $PY $D/sprint_score.py --method $2 $RIVALS $MAN $GAPS --tried $3 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $3; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$2 \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$H21B/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
}
mkdir -p $OUT/axes

# Inputs (no score read). Rivals and route-L8 compared with results/h21/h21b/axes/: identical axes.
$PY $D/j28_scene.py coassoc $POOL/cache.npz $POOL/cache-w50.npz --name j28-coassoc --output $OUT/axes/j28.json
$PY $D/j28_scene.py matched $POOL/cache.npz $POOL/cache-w50.npz --name j30-matched-source --output $OUT/axes/j30-source.json
$PY $D/j28_scene.py cca $POOL/cache.npz $POOL/cache-w50.npz --name j32-cca-source --output $OUT/axes/j32-source.json
$PY $D/cache_methods.py $POOL/cache.npz --method m03 --summary route --layer 8 --name route-L8 --output $OUT/axes/route-L8.json
$PY $D/pool_axes.py --name j30-routeL8+matched --source $OUT/axes/route-L8.json --source $OUT/axes/j30-source.json --output $OUT/axes/j30.json
$PY $D/pool_axes.py --name j32-routeL8+cca --source $OUT/axes/route-L8.json --source $OUT/axes/j32-source.json --output $OUT/axes/j32.json
$PY $D/b3_behaviour.py $POOL/cache.npz --output $OUT/axes/b3_behaviour.json
$PY $D/b3_infractions.py $POOL/cache.npz --output $OUT/axes/b3_infraction.json
for f in route-L8 b3_behaviour b3_infraction; do
  $PY -c "import json,sys; a=lambda p:[x['rollouts'] for x in json.load(open(p))['axes']]; sys.exit(a('$OUT/axes/$f.json')!=a('results/h21/h21b/axes/$f.json'))" && echo "$f equals recorded"
done
$PY -m pytest -q tests/test_j28_scene.py

# Scores, each run after its row's recipe was committed.
score j28 $OUT/axes/j28.json 233
# j29 reason, label-free, from j28's own outputs: see j29-reason.json (inline script in the worker log; reads only cache arrays, pass/fail and axes files).
$PY $D/j28_scene.py coassoc $POOL/cache.npz $POOL/cache-w50.npz --rank cohesion --name j29-coassoc-cohesion --output $OUT/axes/j29.json
score j29 $OUT/axes/j29.json 234
score j30 $OUT/axes/j30.json 235
$PY results/h21/j28/diag/j31_reason.py   # label-free reason for j31 (output kept in diag/j31-reason.json)
$PY $D/j28_scene.py matched $POOL/cache.npz $POOL/cache-w50.npz --against failing --name j31-matched-failing-source --output $OUT/axes/j31-source.json
$PY $D/pool_axes.py --name j31-routeL8+matched-failing --source $OUT/axes/route-L8.json --source $OUT/axes/j31-source.json --output $OUT/axes/j31.json
score j31 $OUT/axes/j31.json 236
score j32 $OUT/axes/j32.json 237
$PY results/h21/j28/diag/j33_reason.py   # label-free reason for j33 (output kept in diag/j33-reason.json)
$PY $D/j28_scene.py cca $POOL/cache.npz $POOL/cache-w50.npz --partial --name j33-pcca-source --output $OUT/axes/j33-source.json
$PY $D/pool_axes.py --name j33-routeL8+pcca --source $OUT/axes/route-L8.json --source $OUT/axes/j33-source.json --output $OUT/axes/j33.json
