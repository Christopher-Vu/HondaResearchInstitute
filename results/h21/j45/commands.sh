#!/usr/bin/env bash
# LAPTOPWORKER 20261208-225137-10787, 2026-12-08. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
W50=results/savio/f2d-h21b/pool/cache-w50.npz
H21B=results/h21/h21b
OUT=results/h21/j45
GAPS="--gaps F2D_CustomObstacles F2D_Wall F2D_PedestriansOnRoad --decoys F2D_Animals F2D_ConstructionPermutations F2D_ImageOnObject F2D_ObscuredStop F2D_PassableObstacles F2D_RightOfWay"
RIVALS="--rival B3_behaviour=$OUT/axes/b3_behaviour.json --rival m23=$OUT/axes/m23.json --reported-rival B3_infraction=$OUT/axes/b3_infraction.json --primary-rival B3_behaviour"
MAN="--manifest results/h21/j18/manifest-pair-fixed.json --routes $H21B/routes.jsonl"
score() {  # id, try number (as results/h21/j42/commands.sh)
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
cp results/h21/j42/summary.py $OUT/summary.py
$PY -m pytest -q tests/test_j45_ssc.py

# Plumbing check: Ward (cache_methods.axes_from) on j45's input gives m15-source's axes exactly (printed True).
$PY -c "
import json, numpy as np, importlib.util
s = importlib.util.spec_from_file_location('j45', '$D/j45_ssc.py'); j45 = importlib.util.module_from_spec(s); s.loader.exec_module(j45)
cm = j45.cache_methods
with np.load('$W50') as c:
    ids = c['route_id'].tolist(); failing = np.array([not json.loads(m)['success'] for m in c['meta']]); x = c['driving_queries'][:, 1, 8].astype(np.float32)
z = cm.standardise(cm.embed('m03', x, failing, 32, 16, 0))
print([a['rollouts'] for a in cm.axes_from(z, failing, ids, 't')[:10]] == [a['rollouts'] for a in json.load(open('$OUT/axes/m15-source.json'))['axes']])"

# j45 (row committed in f1f48e9 before its score). Try 247 + 1.
$PY $D/j45_ssc.py $W50 --output $OUT/axes/j45-source.json
$PY $D/pool_axes.py --name j45-sscL8+routeL8 --source $OUT/axes/j45-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j45.json
$PY $OUT/match.py $OUT/axes/j45-source.json $OUT/axes/m15-source.json  # label-free, before scoring
score j45 248

# Label-free graph diagnostic after j45's score (reason for j46): results/h21/j45/diag/graph-diag.json
$PY $OUT/diag/graph_diag.py $W50 > $OUT/diag/graph-diag.json

# j46 (row committed before its score). Try 247 + 2.
$PY $D/j45_ssc.py $W50 --unwhitened --name j46-ssc-unwhitened --output $OUT/axes/j46-source.json
$PY $D/pool_axes.py --name j46-sscunwL8+routeL8 --source $OUT/axes/j46-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j46.json
$PY $OUT/match.py $OUT/axes/j46-source.json $OUT/axes/m15-source.json  # label-free, before scoring
score j46 249

# j47 (row committed before its score). Try 247 + 3. Ratio 5 and 10 were first checked label-free (weights per route).
$PY $D/j45_ssc.py $W50 --unwhitened --ratio 10 --name j47-ssc-unwhitened-r10 --output $OUT/axes/j47-source.json
$PY $D/pool_axes.py --name j47-sscunwr10L8+routeL8 --source $OUT/axes/j47-source.json --source $OUT/axes/route-L8.json --output $OUT/axes/j47.json
$PY $OUT/match.py $OUT/axes/j47-source.json $OUT/axes/m15-source.json  # label-free, before scoring
score j47 250
