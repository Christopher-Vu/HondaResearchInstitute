#!/usr/bin/env bash
# LAPTOPWORKER 20261214-020422-10375, 2026-12-14. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Template: results/h21/j123/commands.sh. Source under bash (zsh does not split $GAPS):
# `source results/h21/j163/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j163
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j123/summary.py results/h21/j123/match.py results/h21/j123/floor.py $OUT/
  $PY -m pytest -q tests/test_j163_rqa.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j163_rqa.py options; the script stops unless Ward on m15's points reproduces m15-source.json
  local id=$1; shift
  $PY src/discovery/j163_rqa.py $W50 $FRAMES --m15 $OUT/axes/m15-source.json --m23 $OUT/axes/m23.json --name $id-rqa "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-rqaL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
  labelfree $id
}
score() {  # id, try number (as results/h21/j123/commands.sh)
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




# Run by this worker, in this order, under bash.
# setup; time source_pool j163 > $OUT/j163-labelfree.txt 2>&1        # 7.9 s; label-free; recipe and rule bd95631, row 9b439fd committed before score
# score j163 316 > $OUT/j163-score.txt 2>&1                          # 2.3 s; no lead
# j164 rule committed before its output (e502bc0):
# time source_pool j164 --fixed 32 0.2 2 --per-route > $OUT/j164-labelfree.txt 2>&1   # 2.3 s
# $PY $OUT/match.py $OUT/axes/j164-source.json $OUT/axes/j163-source.json >> $OUT/j164-labelfree.txt
# $PY $OUT/match.py $OUT/axes/j164.json $OUT/axes/j163.json >> $OUT/j164-labelfree.txt
# score j164 317 > $OUT/j164-score.txt 2>&1                          # 2.1 s; no lead; stop rule holds, family stops
# renumbered 2026-12-14 because j173 and j174 (another worker) landed on main first as tries 316 and 317; rerun with the new label, outputs byte-identical apart from the try number:
# score j163 318 > $OUT/j163-score.txt 2>&1
# score j164 319 > $OUT/j164-score.txt 2>&1
