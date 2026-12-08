#!/usr/bin/env bash
# Refit the five frozen rows on a pooled input dir with build_axes of results/h21/robust-h21b/commands.sh, unchanged.
#   bash docs/research/experiments/h27-fresh-seeds/axes.sh POOL_DIR AXES_DIR   (from the repo root)
set -euo pipefail
PY=${PY:-/opt/miniconda3/bin/python}
D=docs/research/experiments/f2d-dev-simlingo
export PYTHONPATH=src
in=$1 ax=$2
mkdir -p "$ax"
"$PY" $D/cache_methods.py "$in/cache-w50.npz" --method m03 --layer 8 --name m15-source --output "$ax/m15-source.json"
"$PY" $D/cache_methods.py "$in/cache.npz" --method m03 --summary route --layer 8 --name route-L8 --output "$ax/route-L8.json"
"$PY" $D/cache_methods.py "$in/cache-w50.npz" --method m03 --layer 8 --dims 64 --name m39-source --output "$ax/m39-source.json"
"$PY" $D/cache_methods.py "$in/cache.npz" --method m03 --summary route --layer 20 --name route-L20 --output "$ax/route-L20.json"
"$PY" $D/j09_hmm.py "$in/frames.npz" --output "$ax/j09.json"
"$PY" $D/b3_behaviour.py "$in/cache.npz" --output "$ax/b3_behaviour.json"
"$PY" $D/b3_infractions.py "$in/cache.npz" --output "$ax/b3_infraction.json"
"$PY" $D/pool_axes.py --name m23-w50L8+routeL8 --source "$ax/m15-source.json" --source "$ax/route-L8.json" --output "$ax/m23.json"
"$PY" $D/pool_axes.py --name m40-w50L8pca64+routeL20 --source "$ax/m39-source.json" --source "$ax/route-L20.json" --output "$ax/m40.json"
# Amendment 2026-12-07 (before any H27 outcome): two descriptive rows, SimLingo's query-mean and the whole-sequence
# layer-10 mean, built exactly as f2d-unpooled/uniad_read.sh builds SimLingo's rows (lines 148-149).
"$PY" $D/cache_methods.py "$in/cache-w50.npz" --method m03 --site driving_queries --layer 10 --name query-mean --output "$ax/query-mean.json"
"$PY" $D/cache_methods.py "$in/cache-w50.npz" --method m03 --site all_tokens --layer 10 --name img-mean-allseq --output "$ax/img-mean-allseq.json"
