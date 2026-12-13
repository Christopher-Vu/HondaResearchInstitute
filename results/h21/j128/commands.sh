#!/usr/bin/env bash
# LAPTOPWORKER 20261212-143734-10861, 2026-12-12. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
# Resumes the saved branch of worker 20261212-093450-11036 (wip 8b0ed41). Template: results/h21/j123/commands.sh.
# Source under bash (zsh does not split $GAPS): `source results/h21/j128/commands.sh`, then run the blocks at the end.
set -euo pipefail
export PATH=/opt/miniconda3/bin:$PATH PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
FRAMES=results/savio/f2d-h21b/pool/frames.npz
H21B=results/h21/h21b
OUT=results/h21/j128
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
setup() {
  mkdir -p $OUT/axes
  cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8,m15-source,j09}.json $OUT/axes/
  cp results/h21/j76/summary.py results/h21/j76/match.py results/h21/j76/floor.py $OUT/
  $PY -m pytest -q tests/test_j128_hmm.py
}
labelfree() {  # id: best-match Jaccard both ways to m15's source and m23, and of the source to j09 alone (label-free)
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/m15-source.json
  $PY $OUT/match.py $OUT/axes/m15-source.json $OUT/axes/$1-source.json
  $PY $OUT/match.py $OUT/axes/$1.json $OUT/axes/m23.json
  $PY $OUT/match.py $OUT/axes/m23.json $OUT/axes/$1.json
  $PY $OUT/match.py $OUT/axes/$1-source.json $OUT/axes/j09.json
}
source_pool() {  # id, then j128_hmm.py options; the script stops unless Ward on m15's points reproduces m15-source.json
  local id=$1; shift
  $PY src/discovery/j128_hmm.py $W50 $FRAMES --m15 $OUT/axes/m15-source.json --m23 $OUT/axes/m23.json --b3 $OUT/axes/b3_behaviour.json --name $id-hmm "$@" --output $OUT/axes/$id-source.json
  $PY $D/pool_axes.py --name $id-hmmL8+routeL8 --source $OUT/axes/$id-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/$id.json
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
# Worker 20261212-143734-10861 ran: setup; source_pool j128 > $OUT/j128-labelfree.txt 2>&1 (about 90 s; row committed
# before score, 318575c); score j128 302 into its uncommitted wip, then hit its usage limit.
# Worker 20261212-193602-9658 merged that branch, fixed a name clash in the j129 code (d9b9ddd) and reran:
# $PY -m pytest -q tests/test_j128_hmm.py                            # 5 pass, 51 s
# time source_pool j128                                              # 96 s; source and pooled axes identical to the committed ones
# score j128 303 > $OUT/j128-score.txt 2>&1                          # 3.9 s; byte-identical to the wip score; no lead
# time source_pool j129 --last 20 > $OUT/j129-labelfree.txt 2>&1     # 130 s; label-free; row committed before score
# $PY $OUT/match.py $OUT/axes/j129-source.json $OUT/axes/j128-source.json >> $OUT/j129-labelfree.txt
# $PY $OUT/match.py $OUT/axes/j129.json $OUT/axes/j128.json >> $OUT/j129-labelfree.txt
# score j129 304 > $OUT/j129-score.txt 2>&1                          # 5.8 s; no lead; stop rule holds after 2 of 5 tries
