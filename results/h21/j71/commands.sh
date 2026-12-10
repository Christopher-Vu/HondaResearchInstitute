#!/usr/bin/env bash
# LAPTOPWORKER 20261210-002840-32281, 2026-12-10. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source as `source results/h21/j71/commands.sh` to get the functions; the try blocks below were run one at a time.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j71
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j69/commands.sh)
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS $MAN $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  for rival in B3_behaviour m23; do
    $PY results/h21/rescore-final/score_views.py --model h21b $H21B/manifest.json $H21B/routes.jsonl \
      --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json \
      --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json \
      --row B3_infraction h21b=$OUT/axes/b3_infraction.json --rival $rival --output $OUT/rankavg-$1-vs-$rival.json
  done
  $PY $OUT/summary.py $OUT $1
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j69/summary.py results/h21/j69/match.py $OUT/
  $PY -m pytest -q tests/test_j71_motifs.py
}
# `nice -n 10` was refused by the sandbox (setpriority: Operation not permitted); each source run takes about 7 s.

try_j71() {  # recipe committed in 191d40b before any H21b output. Try 273 + 1.
  $PY $D/j71_motifs.py $W50 $FRAMES --output $OUT/axes/j71-source.json
  $PY $D/pool_axes.py --name j71-motifsL8+routeL8 --source $OUT/axes/j71-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j71.json
  labelfree j71  # before scoring
  $PY $OUT/pairs.py $OUT/axes/j71-source.json  # label-free: distinct pairs per axis (route id and pair only)
}

# LAPTOPWORKER 20261210-053645-26593 finished the section from here (j72-j73 recipes as in VARIANTS.md rows committed in 9cbc0dc).
try_j72() {  # not scored: its pool repeats j71's
  $PY $D/j71_motifs.py $W50 $FRAMES --exclusion --name j72-motifs --output $OUT/axes/j72-source.json
  $PY $D/pool_axes.py --name j72-motifsL8+routeL8 --source $OUT/axes/j72-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j72.json
  labelfree j72
}
try_j73() {  # row committed in 9cbc0dc before its score. Try 273 + 2.
  $PY $D/j71_motifs.py $W50 $FRAMES --exclusion --length 20 --name j73-motifs --output $OUT/axes/j73-source.json
  $PY $D/pool_axes.py --name j73-motifsL8+routeL8 --source $OUT/axes/j73-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j73.json
  labelfree j73
  $PY $OUT/pairs.py $OUT/axes/j73-source.json
  $PY $OUT/match.py $OUT/axes/j73-source.json $OUT/axes/j71-source.json
  $PY $OUT/match.py $OUT/axes/j73.json $OUT/axes/j71.json
}
# Run by 20261210-053645-26593, in this order, under bash (zsh does not split $GAPS): the axes were not committed, so
setup; try_j71 > $OUT/j71-labelfree.txt  # rebuilt: matches the committed j71 row
try_j73 > $OUT/j73-labelfree.txt         # matches the committed j73 row
score j73 275 > $OUT/j73-score.txt
score j71 274 > $OUT/j71-score.txt       # reproduces the committed j71 score
