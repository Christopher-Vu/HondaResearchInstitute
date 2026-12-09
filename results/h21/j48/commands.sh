#!/usr/bin/env bash
# LAPTOPWORKER 20261209-001551-29742, 2026-12-09. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j48
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j45/commands.sh)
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
cp results/h21/j45/summary.py $OUT/summary.py
cp results/h21/j45/match.py $OUT/match.py
$PY -m pytest -q tests/test_j48_archetypes.py

# j48 (row committed in a3a835f before its score). Try 250 + 1.
$PY $D/j48_archetypes.py $W50 --output $OUT/axes/j48-source.json
$PY $D/pool_axes.py --name j48-aaL8+routeL8 --source $OUT/axes/j48-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j48.json
$PY $OUT/match.py $OUT/axes/j48-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j48-source.json  # label-free, before scoring
score j48 251

# Label-free fit check after j48's score (reason for j49 and j50): results/h21/j48/diag/corner-diag.json
$PY $OUT/diag/corner_diag.py $W50 > $OUT/diag/corner-diag.json

# j49 (row committed in 233e905 before its score). Try 250 + 2.
$PY $D/j48_archetypes.py $W50 --unwhitened --name j49-archetypes-unwhitened --output $OUT/axes/j49-source.json
$PY $D/pool_axes.py --name j49-aaunwL8+routeL8 --source $OUT/axes/j49-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j49.json
$PY $OUT/match.py $OUT/axes/j49-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j49-source.json
$PY $OUT/match.py $OUT/axes/j49-source.json $OUT/axes/j48-source.json
score j49 252

# j50 (row written before its score, committed 11 s after it in 7172487; docs/WHAT_BROKE.md 2026-12-09). Try 250 + 3.
$PY $D/j48_archetypes.py $W50 --corner 0.5 --name j50-archetypes-corner --output $OUT/axes/j50-source.json
$PY $D/pool_axes.py --name j50-aacornerL8+routeL8 --source $OUT/axes/j50-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j50.json
$PY $OUT/match.py $OUT/axes/j50-source.json $OUT/axes/m15-source.json  # label-free, before scoring
$PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/j50-source.json
$PY $OUT/match.py $OUT/axes/j50-source.json $OUT/axes/j48-source.json
score j50 253
