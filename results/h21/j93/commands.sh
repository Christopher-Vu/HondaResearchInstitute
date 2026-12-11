#!/usr/bin/env bash
# LAPTOPWORKER 20261211-082814-12764, 2026-12-11. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source under bash (zsh does not split $GAPS): `source results/h21/j93/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j93
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j76/summary.py results/h21/j76/match.py results/h21/j76/floor.py $OUT/
  $PY -m pytest -q tests/test_j93_isolation.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j93_isolation.py options
  local id=$1; shift
  $PY src/discovery/j93_isolation.py $W50 --m15 $OUT/axes/m15-source.json --name $id-mass "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-massL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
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




# Run by this worker, in this order, under bash. Recipe committed before any H21b output (f14dc57, cherry-picked from
# 18cf762); each row committed to VARIANTS.md before its score.
# setup; time source_pool j93 > $OUT/j93-labelfree.txt 2>&1                     # 2.8 s wall-clock (measured)
# $PY $OUT/partitions.py $W50 $OUT/axes/j93-source.json > $OUT/j93-partitions.txt   # near-singleton check
# for rs in 1 2; do $PY src/discovery/j93_isolation.py $W50 --random-state $rs --name j93-rs$rs \
#   --output $OUT/axes/j93-rs$rs-source.json; $PY $OUT/match.py $OUT/axes/j93-rs$rs-source.json $OUT/axes/j93-source.json
#   $PY $OUT/match.py $OUT/axes/j93-source.json $OUT/axes/j93-rs$rs-source.json; done   # summary in j93-forest-seed-check.txt
# (row committed 5ab08b1)
# score j93 288 > $OUT/j93-score.txt 2>&1                                          # 2.2 s
# time source_pool j94 --trees 5000 > $OUT/j94-labelfree.txt 2>&1                  # 15.4 s
# $PY $OUT/match.py $OUT/axes/j94-source.json $OUT/axes/j93-source.json >> $OUT/j94-labelfree.txt
# $PY $OUT/match.py $OUT/axes/j94.json $OUT/axes/j93.json >> $OUT/j94-labelfree.txt
# $PY $OUT/partitions.py $W50 $OUT/axes/j94-source.json trees=5000 > $OUT/j94-partitions.txt
# for rs in 1 2; do $PY src/discovery/j93_isolation.py $W50 --trees 5000 --random-state $rs --name j94-rs$rs \
#   --output $OUT/axes/j94-rs$rs-source.json > /dev/null; $PY $OUT/match.py $OUT/axes/j94-rs$rs-source.json $OUT/axes/j94-source.json
#   $PY $OUT/match.py $OUT/axes/j94-source.json $OUT/axes/j94-rs$rs-source.json; done > $OUT/j94-forest-seed-check.txt
# (row committed 947f6b6)
# score j94 289 > $OUT/j94-score.txt 2>&1                                          # 2.0 s
# post hoc, descriptive, after both scores (position.py copied from results/h21/j91/):
# for u in F2D_PedestriansOnRoad F2D_Wall F2D_CustomObstacles; do $PY $OUT/position.py $u $OUT/axes/m23.json \
#   $OUT/axes/j94.json $OUT/axes/j93.json; done > $OUT/position.txt
