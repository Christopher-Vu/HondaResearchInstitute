#!/usr/bin/env bash
# LAPTOPWORKER 20261211-025855-2236, 2026-12-11. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source under bash (zsh does not split $GAPS): `source results/h21/j91/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j91
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j76/summary.py results/h21/j76/match.py results/h21/j76/floor.py $OUT/
  $PY -m pytest -q tests/test_j91_affinity.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j91_affinity.py options
  local id=$1; shift
  $PY src/discovery/j91_affinity.py $W50 --name $id-ap "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-apL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
  labelfree $id
}
score() {  # id, try number (as results/h21/j78/commands.sh)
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




# Run by this worker, in this order, under bash. Rows committed before each score (6986b47 and f193809 for j91,
# ec82cf3 for j92); recipe committed before any H21b output (0392134), the j92 option before j92's output (867ffc7).
# setup; time source_pool j91 > $OUT/j91-labelfree.txt 2>&1      # 2.4 s wall-clock (measured)
# for ci in 30 200; do $PY src/discovery/j91_affinity.py $W50 --convergence-iter $ci --name j91-ci$ci \
#   --output $OUT/axes/j91-ci$ci-source.json; $PY $OUT/match.py $OUT/axes/j91-ci$ci-source.json $OUT/axes/j91-source.json; done
#   # printed summary in j91-convergence-check.txt; both sources identical to j91's
# score j91 284 > $OUT/j91-score.txt 2>&1                         # 2.2 s
# $PY -W ignore $OUT/j92_scout.py > $OUT/j92-scout.txt            # label-free, after j91's score
# source_pool j92 --min-multiples 2.0 1.9 1.8 1.7 1.6 1.5 1.4 1.3 1.2 1.1 1.0 > $OUT/j92-labelfree.txt 2>&1
# $PY $OUT/match.py $OUT/axes/j92-source.json $OUT/axes/j91-source.json >> $OUT/j92-labelfree.txt
# $PY $OUT/match.py $OUT/axes/j92.json $OUT/axes/j91.json >> $OUT/j92-labelfree.txt
# score j92 285 > $OUT/j92-score.txt 2>&1
# post hoc, descriptive, after both scores:
# $PY $OUT/position.py F2D_PedestriansOnRoad $OUT/axes/m23.json $OUT/axes/j92.json $OUT/axes/j91.json results/h21/j78/axes/j78.json > $OUT/position.txt
