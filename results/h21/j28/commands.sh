#!/usr/bin/env bash
# LAPTOPWORKER 20261201-004541-6239, 2026-12-01. Exact commands, in order, from the clone root. Exploratory, dev, H21b only.
set -euo pipefail
export PYTHONPATH=src LOKY_MAX_CPU_COUNT=4
PY=/opt/miniconda3/bin/python
D=docs/research/experiments/f2d-dev-simlingo
POOL=results/savio/f2d-h21b/pool
OUT=results/h21/j28
mkdir -p $OUT/axes

# Inputs (no score read). Rivals and route-L8 compared with results/h21/h21b/axes/: identical axes.
$PY $D/j28_scene.py coassoc $POOL/cache.npz $POOL/cache-w50.npz --name j28-coassoc --output $OUT/axes/j28.json
$PY $D/j28_scene.py matched $POOL/cache.npz $POOL/cache-w50.npz --name j30-matched-source --output $OUT/axes/j30-source.json
$PY $D/j28_scene.py cca $POOL/cache.npz $POOL/cache-w50.npz --name j32-cca-source --output $OUT/axes/j32-source.json
$PY $D/cache_methods.py $POOL/cache.npz --method m03 --summary route --layer 8 --name route-L8 --output $OUT/axes/route-L8.json
$PY $D/pool_axes.py --name j30-routeL8+matched --source $OUT/axes/route-L8.json --source $OUT/axes/j30-source.json --output $OUT/axes/j30.json
$PY $D/pool_axes.py --name j32-routeL8+cca --source $OUT/axes/route-L8.json --source $OUT/axes/j32-source.json --output $OUT/axes/j32.json
$PY $D/b3_behaviour.py $POOL/cache.npz --output $OUT/axes/b3_behaviour.json
$PY $D/b3_infractions.py $POOL/cache.npz --output $OUT/axes/b3_infraction.json
for f in route-L8 b3_behaviour b3_infraction; do
  $PY -c "import json,sys; a=lambda p:[x['rollouts'] for x in json.load(open(p))['axes']]; sys.exit(a('$OUT/axes/$f.json')!=a('results/h21/h21b/axes/$f.json'))" && echo "$f equals recorded"
done
$PY -m pytest -q tests/test_j28_scene.py
