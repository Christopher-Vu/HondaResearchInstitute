#!/usr/bin/env bash
# LAPTOPWORKER 20261201-004543-22863, 2026-12-01. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
POOL=results/savio/f2d-h21b/pool
H21B=results/h21/h21b
OUT=results/h21/20261201-004543-22863
MANIFEST=results/h21/j18/manifest-pair-fixed.json
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
mkdir -p $OUT/axes
cp $H21B/axes/{m23,b3_behaviour,b3_infraction,route-L8}.json $OUT/axes/

# Rivals, rank-averaged (not a try).
$PY docs/research/experiments/f2d-unpooled/view_score.py --manifest $MANIFEST --model h21b $H21B/routes.jsonl --gaps h21b:F2D_CustomObstacles h21b:F2D_Wall h21b:F2D_PedestriansOnRoad --row m23 h21b=$OUT/axes/m23.json --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row B3_infraction h21b=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour --replicates 2000 --label "EXPLORATORY DEV H21b: rivals, rank-averaged, not a try" --output $OUT/rivals-rabm.json

score() {  # $1 id, $2 tried
  $PY $D/sprint_score.py --method $OUT/axes/$1.json $RIVALS --manifest $MANIFEST --routes $H21B/routes.jsonl $GAPS --tried $2 --label "EXPLORATORY DEV: SimLingo H21b pool only, seeds 24-26; $1, try $2; pair seed suffix stripped" --output $OUT/report-$1.json
  $PY docs/research/experiments/f2d-unpooled/view_score.py --manifest $MANIFEST --model h21b $H21B/routes.jsonl --gaps h21b:F2D_CustomObstacles h21b:F2D_Wall h21b:F2D_PedestriansOnRoad --row $1 h21b=$OUT/axes/$1.json --row B3_behaviour h21b=$OUT/axes/b3_behaviour.json --row m23 h21b=$OUT/axes/m23.json --primary-rival B3_behaviour --replicates 2000 --label "EXPLORATORY DEV H21b: $1 rank-averaged, try $2" --output $OUT/rabm-$1.json
}

# j34 (row committed before its score). Try 232 + 1.
$PY $D/j34_consensus.py $POOL/cache.npz $POOL/cache-w50.npz --output $OUT/axes/j34.json
score j34 233

# j34 label-free diagnostic after its score: recurrence of m23's and route-L8's own axes under j34's runs.
$PY $OUT/j34_diagnostic.py

# j36 (row committed before its score). Try 232 + 2.
$PY $D/j36_experts.py $POOL/frames.npz $POOL/cache.npz --output $OUT/axes/j36-source.json
$PY $D/pool_axes.py --name j36-routeL8+experts --source $OUT/axes/route-L8.json --source $OUT/axes/j36-source.json --output $OUT/axes/j36.json
score j36 234

# j38 (row committed before its score). Try 232 + 3.
$PY $D/j38_verify.py $POOL/cache.npz $POOL/cache-w50.npz --output $OUT/axes/j38.json
$PY $OUT/j38_diagnostic.py
score j38 235

# j39 (row committed before its score). Try 232 + 4. j38's axes were rebuilt after adding --verifier and are identical.
$PY $D/j38_verify.py $POOL/cache.npz $POOL/cache-w50.npz --verifier early --name j39-verify-early --output $OUT/axes/j39.json
$PY $OUT/j39_diagnostic.py
score j39 236
