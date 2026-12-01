#!/usr/bin/env bash
# Resource flags come from configs/cluster/savio.yaml via scripts/submit.sh.
#SBATCH --job-name=cl-s0-tfpp
#SBATCH --time=0-02:00:00
#SBATCH --output=cl-s0-tfpp-%j.out
#
# Closed-loop S0, Lane T (chris-plans EXECUTION-PLAN S0 items 1-2): PDM-Lite with Fail2Drive's data_agent.py drives
# the given training routes (garage or closed-loop-s2/compile.py output; never Town13; stock CARLA 0.9.15) in TF++'s training format, then train.py
# fine-tunes the released TF++ checkpoint on that data for STEPS optimizer steps. Records collection minutes per
# route, step time and peak GPU memory. From the hri-tfpp checkout:
#   bash scripts/submit.sh gpu_a40 docs/research/experiments/closed-loop-s0/tfpp_s0.sbatch <route.xml> [<route.xml> ...]
# Output: results/savio/closed-loop-s0/tfpp-$SLURM_JOB_ID/{data,train,gpu.csv,summary.txt}. train.py reads
# data/<folder>/<Town.._Rep.._route>/, so data/ holds only folders. DATA=<an earlier data/> skips collection.
# The scenarios come from SimLingo's garage-derived leaderboard_autopilot and scenario_runner_autopilot, which hold
# none of Fail2Drive's added or modified scenario classes; only the agent (team_code) is Fail2Drive's. TREES=fail2drive
# runs Fail2Drive's own trees instead (S0 smoke 42413829 did; never for training data).
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
F2D=$ROOT/.runtime/fail2drive-src
CARLA=$ROOT/.runtime/carla-linux
CKPT=$ROOT/.runtime/tfpp-ckpt
PY=$ROOT/.runtime/tfpp-venv/bin/python
OUT=$ROOT/results/savio/closed-loop-s0/tfpp-$SLURM_JOB_ID
STEPS=${STEPS:-100}
mkdir -p "$OUT/data" "$OUT/train"
[ $# -gt 0 ] || [ -n "${DATA:-}" ] || { echo "name at least one route file, or DATA" >&2; exit 2; }
[ $# -eq 0 ] || set -- $(readlink -f "$@")  # the evaluator runs from the Fail2Drive tree
for ROUTE in "$@"; do
  grep -q 'town="Town13"' "$ROUTE" && { echo "$ROUTE is in Town13: never train there" >&2; exit 2; }
  case "$ROUTE" in *fail2drive*) echo "$ROUTE looks like a Fail2Drive route" >&2; exit 2;; esac
done

nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 2 > "$OUT/gpu.csv" &
GPU_LOG=$!
trap 'kill $GPU_LOG 2>/dev/null; [ -n "${SERVER:-}" ] && kill -- -$SERVER 2>/dev/null; true' EXIT

if [ -n "${DATA:-}" ]; then rmdir "$OUT/data"; ln -s "$(readlink -f "$DATA")" "$OUT/data"; set --; fi
PORT=$((20000 + (SLURM_JOB_ID % 1000) * 10))
if [ $# -gt 0 ]; then
  setsid "$CARLA/CarlaUE4.sh" -RenderOffScreen -nosound -carla-rpc-port=$PORT > "$OUT/carla.log" 2>&1 &
  SERVER=$!
  sleep 60
fi

if [ "${TREES:-stock}" = fail2drive ]; then LB=$F2D/leaderboard SR=$F2D/scenario_runner
else
  # Fail2Drive's route planner reads $SCENARIO_RUNNER_ROOT/speed_limits/<town>_speed_limits.npy, which the stock tree
  # lacks; SimLingo's team_code holds the same garage files (byte-identical to Fail2Drive's, checked 2026-11-30).
  # So the job runs a node-local symlinked copy of the stock tree with those files added.
  LB=$ROOT/.runtime/simlingo/leaderboard_autopilot SR=$(mktemp -d "/tmp/cl-sr-$SLURM_JOB_ID.XXXX")
  cp -rs "$ROOT/.runtime/simlingo/scenario_runner_autopilot/." "$SR/"
  ln -s "$ROOT/.runtime/simlingo/team_code/speed_limits" "$SR/speed_limits"
  # Our authored scenario classes (closed-loop S2), found by the scenario loader's glob of srunner/scenarios/.
  ln -s "$ROOT/docs/research/experiments/closed-loop-s2/authored_obstacle.py" "$SR/srunner/scenarios/"
fi
echo "trees: $LB $SR" | tee -a "$OUT/summary.txt"
export CARLA_ROOT=$CARLA WORK_DIR=$F2D SCENARIO_RUNNER_ROOT=$SR LEADERBOARD_ROOT=$LB
export PYTHONPATH=$CARLA/PythonAPI/carla:$LB:$SR:$F2D/team_code
export DATAGEN=1 DEBUG_CHALLENGE=0
I=0
for ROUTE in "$@"; do
  # Each route file numbers its route 0, and data_agent refuses an existing folder, so each route gets its own root.
  # TOWN only names the saved folder (TOWN_Rep.._route), which train.py requires to start with Town.
  export REPETITION=0 SAVE_PATH=$OUT/data/r$I TOWN=$(grep -o 'town="[^"]*"' "$ROUTE" | head -1 | cut -d'"' -f2)
  mkdir -p "$SAVE_PATH"
  START=$SECONDS
  (cd "$F2D" && timeout 1800 "$PY" -u "$LB/leaderboard/leaderboard_evaluator_local.py" \
    --port=$PORT --traffic-manager-port=$((PORT + 5)) --traffic-manager-seed=$I --routes="$ROUTE" --repetitions=1 \
    --track=MAP --checkpoint="$OUT/result-$I.json" --agent="$F2D/team_code/data_agent.py" --agent-config="$ROUTE" \
    --debug=0 --resume=0 --timeout=600) > "$OUT/collect-$I.log" 2>&1 || echo "route $I evaluator exit $?"
  echo "collect $I $(basename "$ROUTE") $((SECONDS - START)) s" | tee -a "$OUT/summary.txt"
  I=$((I + 1))
done
[ -z "${SERVER:-}" ] || kill -- -$SERVER 2>/dev/null || true
SERVER=
find -L "$OUT/data" -maxdepth 2 -mindepth 2 -type d | while read -r D; do
  echo "route dir $(basename "$D"): $(ls "$D/rgb" 2>/dev/null | wc -l) frames, results $(test -f "$D/results.json.gz" && echo yes || echo no)"
done | tee -a "$OUT/summary.txt"

# Fine-tune smoke: every flag from the checkpoint's config.json, then the smoke overrides.
(cd "$F2D/team_code" && "$PY" "$ROOT/docs/research/experiments/closed-loop-s0/tfpp_args.py" check "$CKPT" \
  "$CKPT/model_0030_0.pth" train.py) 2>&1 | tee -a "$OUT/summary.txt"
mapfile -t FLAGS < <("$PY" docs/research/experiments/closed-loop-s0/tfpp_args.py flags "$CKPT" "$F2D/team_code/train.py" \
  --skip id epochs logdir load_file root_dir setting use_disk_cache continue_epoch cpu_cores local_rank)
FRAMES=$(find -L "$OUT/data" -path '*/lidar/*.laz' | wc -l)
BATCH=$("$PY" -c "import json;print(json.load(open('$CKPT/config.json'))['batch_size'])")
EPOCHS=$(( (STEPS * BATCH + FRAMES - 1) / (FRAMES > 0 ? FRAMES : 1) ))
echo "frames $FRAMES batch $BATCH epochs $EPOCHS for ~$STEPS steps" | tee -a "$OUT/summary.txt"
kill $GPU_LOG
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 2 > "$OUT/gpu-train.csv" &
GPU_LOG=$!
START=$SECONDS
(cd "$F2D/team_code" && OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 "$PY" -m torch.distributed.run --nnodes=1 \
  --nproc_per_node=1 --max_restarts=0 --rdzv_backend=c10d --rdzv_endpoint=localhost:$((PORT + 7)) train.py \
  "${FLAGS[@]}" --id smoke --epochs "$EPOCHS" --logdir "$OUT/train" --load_file "$CKPT/model_0030_0.pth" \
  --root_dir "$OUT/data" --setting all --use_disk_cache 0 --continue_epoch 0 --cpu_cores 8) > "$OUT/train.log" 2>&1 \
  || echo "train exit $?" | tee -a "$OUT/summary.txt"
echo "train wall $((SECONDS - START)) s for $EPOCHS epochs over $FRAMES frames" | tee -a "$OUT/summary.txt"
awk -F', ' 'NR > 1 { gsub(/ MiB/, "", $4); if ($4 > m) m = $4 } END { print "peak training gpu memory " m " MiB" }' "$OUT/gpu-train.csv" \
  | tee -a "$OUT/summary.txt"
