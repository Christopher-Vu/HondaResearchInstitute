#!/usr/bin/env bash
# LAPTOPWORKER 20261214-194500-a33, 2026-12-14. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Template: results/h21/j183/commands.sh. Source under bash (zsh does not split $GAPS):
# `source results/h21/j193/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j193
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j123/summary.py results/h21/j123/match.py results/h21/j123/floor.py $OUT/
  $PY -m pytest -q -p no:cacheprovider tests/test_j193_order.py
}
score() {  # id, try number (as results/h21/j173/commands.sh)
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

CACHE=results/savio/f2d-h21b/pool/cache.npz
order() {  # id; j193_order.py stops unless the two Ward gates and the m23 replay pass
  $PY src/discovery/j193_order.py $W50 $CACHE --m15 $OUT/axes/m15-source.json --route-l8 $OUT/axes/route-L8.json \
    --m23 $OUT/axes/m23.json --name $1-order "${@:2}" --output $OUT/axes/$1.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}

# Run by this worker, in this order, under bash. Row and recipe committed before any output (a864902).
# setup  (with tests/test_j193_order.py in place of the j183 test)
# time order j193 > $OUT/j193-labelfree.txt 2>&1
# score j193 327 > $OUT/j193-score.txt 2>&1
# j194 row and recipe committed before its output (5cc7fe2):
# time order j194 --score stability > $OUT/j194-labelfree.txt 2>&1
# $PY $OUT/match.py $OUT/axes/j194.json $OUT/axes/j193.json >> $OUT/j194-labelfree.txt
# score j194 328 > $OUT/j194-score.txt 2>&1
# Renumbered (coordinator, 2026-12-14): the density-peak worker landed j188-j189 as tries 322-323, so main holds 323.
# score j193 324 > $OUT/j193-score.txt 2>&1                          # byte-identical to try 327 apart from the try label
# score j194 325 > $OUT/j194-score.txt 2>&1                          # byte-identical to try 328 apart from the try label
