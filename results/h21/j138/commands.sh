#!/usr/bin/env bash
# LAPTOPWORKER 20261212-093500-19961, 2026-12-12. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Source under bash (zsh does not split $GAPS): `source results/h21/j138/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j138
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source}.json $OUT/axes/
  cp results/h21/j123/summary.py results/h21/j123/match.py results/h21/j123/floor.py $OUT/
  $PY -m pytest -q tests/test_j138_consensus.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23 (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
}
source_pool() {  # id, then j138_consensus.py options; the script stops unless Ward on m15's points reproduces m15-source.json
  local id=$1; shift
  $PY src/discovery/j138_consensus.py $W50 --m15 $OUT/axes/m15-source.json --m23 $OUT/axes/m23.json --name $id-consensus "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-consensusL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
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
compare() {  # id: label-free, best-match Jaccard both ways and co-membership Spearman against j138's source and j113's
  local ids=$OUT/axes/$1-source.json
  for other in $OUT/axes/j138-source.json results/h21/j113/axes/j113-source.json; do
    $PY $OUT/match.py $ids $other
    $PY $OUT/match.py $other $ids
    $PY -c "import json, sys; from discovery.j123_aib import comembership_with
a, b = (json.load(open(p))['axes'] for p in sys.argv[1:])
print('co-membership Spearman', comembership_with(a, b, sorted(set().union(*(x['rollouts'] for x in a)))))" $ids $other
  done
}

# Run by worker 20261212-093500-19961, as its VARIANTS row records (it hit the usage limit before writing this list):
#   setup; source_pool j138 > $OUT/j138-labelfree.txt; score j138 301 > $OUT/j138-score.txt
# Run by worker 20261212-143742-27267 (resume), under bash, after `git merge --ff-only origin/lw/20261212-093500-19961`:
#   $PY $OUT/summary.py $OUT j138; $PY $OUT/floor.py j138 $OUT/axes/j138.json    # matched the committed j138 numbers
#   $PY -m pytest -q tests/test_j138_consensus.py                                 # after adding --layers (6 pass)
#   source_pool j139 --layers 5 8 10 20 > $OUT/j139-labelfree.txt; compare j139 >> $OUT/j139-labelfree.txt
#   score j139 302 > $OUT/j139-score.txt 2>&1                                         # no lead; family stops (2 of 5 tries)
