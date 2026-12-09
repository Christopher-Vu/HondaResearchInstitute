#!/usr/bin/env bash
# LAPTOPWORKER 20261209-055901-14829, 2026-12-09. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j53
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j51/commands.sh)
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
cp results/h21/j51/axes/j51-source.json $OUT/axes/
cp results/h21/j51/summary.py $OUT/summary.py
cp results/h21/j51/match.py $OUT/match.py
$PY -m pytest -q tests/test_j53_dtw.py

# j53 (row committed in ce260fe before its score). Try 255 + 1.
$PY $D/j53_dtw.py $W50 $FRAMES --output $OUT/axes/j53-source.json
$PY $D/pool_axes.py --name j53-dtwL8+routeL8 --source $OUT/axes/j53-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j53.json
$PY $OUT/match.py $OUT/axes/j53-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j53-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j53-source.json $OUT/axes/j51-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j53.json results/h21/j51/axes/j51.json     # label-free, before scoring
score j53 256

# Label-free check after j53's score, not scored, not a try (reason for j54).
mkdir -p $OUT/diag
$PY $OUT/diag.py $W50 $FRAMES $OUT/axes/j53-source.json $OUT/diag/j53-diag.json

# j54 (row committed in 27d3390, its quoted matches fixed in 8da16bb, both before its score). Try 255 + 2.
$PY $D/j53_dtw.py $W50 $FRAMES --linkage ward --name j54-dtw-ward --output $OUT/axes/j54-source.json
$PY $D/pool_axes.py --name j54-dtwwardL8+routeL8 --source $OUT/axes/j54-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j54.json
$PY $OUT/match.py $OUT/axes/j54-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j54-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j54-source.json $OUT/axes/j53-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j54.json $OUT/axes/m23.json                # label-free, before scoring
score j54 257

# j55 (row committed in 5b2a8b1 before its score). Try 255 + 3.
$PY $D/j53_dtw.py $W50 $FRAMES --linkage ward --centre --name j55-dtw-centred-ward --output $OUT/axes/j55-source.json
$PY $D/pool_axes.py --name j55-dtwcwardL8+routeL8 --source $OUT/axes/j55-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j55.json
$PY $OUT/match.py $OUT/axes/j55-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j55-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j55-source.json $OUT/axes/j54-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/j55.json $OUT/axes/m23.json                # label-free, before scoring
score j55 258
$PY -m pytest -q tests/test_j53_dtw.py tests/test_j51_swd.py
