#!/bin/bash
# Every run behind the entries of class A. From the root of a clone: bash results/h21/d80-what-a-stranger-can-recompute/runs/run_all.sh OUT [quick|made-up]
# It makes a new export of the public commit 106703f9 in OUT and works with an empty home folder. "made-up" runs the made-up pools alone, 2.5 hours on our laptop, and "quick" runs the rest, 31 minutes.
set -euo pipefail
R=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; O=$(cd "$1" && pwd); P=${PYTHON:-python}
rm -rf "$O/export" "$O/clean"; mkdir -p "$O/export" "$O/clean" "$O/home" "$O/log"
cd "$R/../../../.."; for d in export clean; do git archive 106703f9 -- . ':(exclude)gaps/sealed' | tar -x -C "$O/$d"; done
cd "$O/export"; export HOME=$O/home OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
run(){ n=$1; shift; s=$SECONDS; "$P" "$@" > "$O/log/$n.txt" 2>&1 && echo "$n: done in $((SECONDS-s)) s" || echo "$n: FAILED, see $O/log/$n.txt"; }

if [ "${2:-}" != made-up ]; then
run test_pool "$R/test_pool.py"
run dev_ratios "$R/dev_ratios.py"
run dev_pairs "$R/dev_pairs.py"
run pool_sizes "$R/pool_sizes.py"
run bca_bar "$R/bca_bar.py"
run h27_read docs/research/experiments/h27-fresh-seeds/read.py --res results/h27 --axes results/h27/axes --output "$O/h27-read.json"
run fresh_floors "$R/fresh_floors.py"
run ratio_h27u4 "$R/ratio_intervals.py" h27u4
run ratio_h27b "$R/ratio_intervals.py" h27b
run window_topk "$R/window_topk.py" "$O"
run fresh_contrast "$R/fresh_contrast.py"
run fresh_units "$R/fresh_units.py"
run fresh_captions "$R/fresh_captions.py"
run first_three_files "$R/first_three_files.py" "$O"
run fresh_deals "$R/fresh_deals.py" "$O"
run real_pool results/h29/rehearsal-check/real_pool.py --pool "$O" --caption results/h28/axes-s27-29.json --axes results/h27/axes3 --mapping results/h28/mapping.json
run dev_pool_files "$R/dev_pool_files.py"
run dev_pool "$R/dev_pool.py"
run metric_choices results/h21/metric-admission-sensitivity/run.py --output "$O/sensitivity.json"
rm results/h21/d71-list-ceilings/results.json
run ceilings results/h21/d71-list-ceilings/run.py ceilings
run softer results/h21/d71-list-ceilings/run.py softer
run list_ceilings "$R/list_ceilings.py" "$O/clean" "$O/sensitivity.json"
run uniad_floor "$R/uniad_floor.py"
fi
[ "${2:-}" = quick ] && exit 0

cells(){ n=$1; shift; run "$n" "$R/made_up_cells.py" "$O" "$@"; }
for job in A069 A053 A020 A062 A077; do run "d69_$job" "$R/d69.py" $job; done
cells d76_last_size d76
cells d76_second d76second
cells d77_deal d77deal
cells d77_second d77second
cells d77_cells d77 '1|80' '1|320' '1|560' '6|560'
cells d78_cells d78 '1|320;nested list, 60%, same knowledge' '1|560;nested list, 60%, same knowledge' '6|320;nested list, 60%, same knowledge' '6|560;one cut, 60%, same score;nested list, 60%, same knowledge;extra'
cells d78_second d78second '1|320;nested, 60%, same knowledge' '1|560;nested, 60%, same knowledge' '6|320;nested, 60%, same knowledge' '6|560;one cut, 60%, 0.0;nested, 60%, same knowledge'
cells d78_pools d78pool 'H28, all five seeds;nested list, 0%, same knowledge' 'H28, seeds 27 to 29;nested list, 0%, same knowledge' 'H29;nested list, 0%, same score;nested list, 60%, same score'
cells d78_pools_second d78second 'P5;nested, 0%, same knowledge' 'P3;nested, 0%, same knowledge' 'H29;nested, 0%, 0.0;nested, 60%, 0.0'
cells d79_pool d79pool 'H29;nested list, 60%, same score'
cells d79_second d79second 'H29;nested, 60%, 0.0' "SimLingo's test pool;nested, 0%, 0.0" '1|800;nested, 60%, 0.0' '6|800;nested, 60%, 0.0'
cells d79_last_size d79 '1|800;nested list, 60%, same score' '6|800;nested list, 60%, same score'
cells d79_middle d79lean
run pools_d78 "$R/made_up_pools.py" d78 "$O"
run pools_d79 "$R/made_up_pools.py" d79 "$O"
for part in first planted cell; do run "d79_$part" "$R/made_up_more.py" $part "$O"; done
