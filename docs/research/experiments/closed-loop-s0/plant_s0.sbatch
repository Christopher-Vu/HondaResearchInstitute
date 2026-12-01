#!/usr/bin/env bash
# Resource flags come from configs/cluster/savio.yaml via scripts/submit.sh.
#SBATCH --job-name=cl-s0-plant
#SBATCH --time=0-02:00:00
#SBATCH --output=cl-s0-plant-%j.out
#
# Closed-loop S0, Lane P (chris-plans EXECUTION-PLAN S0 items 1-2): PlanT 2.0's own expert collector
# (carla_garage/data_agent.py on its leaderboard_autopilot + scenario_runner_autopilot, CARLA -nullrhi, as
# collect_dataset_slurm.py runs it) drives the given routes, then plant_finetune.py fine-tunes released checkpoint 1 on
# that data plus SUBSET released routes, for EPOCHS epochs. Records collection seconds per route, step time, memory.
#   bash scripts/submit.sh gpu_a40 docs/research/experiments/closed-loop-s0/plant_s0.sbatch <route.xml> [...]
# Output: results/savio/closed-loop-s0/plant-$SLURM_JOB_ID/{ds,train,summary.txt}. ds/ is a PlanT dataset root:
# ds/data/<group>/<Town.._Rep.._route..>/ and ds/slurm/run_files/logs/qsub_out<...>.log (the loader's crash check).
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
P2=$ROOT/.runtime/plant2
CARLA=$ROOT/.runtime/carla-linux
PY=$ROOT/.runtime/plant2-venv/bin/python
# Collection runs in its own venv: PlanT's environment.yml pins numpy 2.2, but the expert (carla_garage/autopilot.py)
# calls np.float_, removed in numpy 2; carla_garage/requirements.txt pins numpy 1.26.4 (job 42449236).
CPY=$ROOT/.runtime/plant2-collect-venv/bin/python
OUT=$ROOT/results/savio/closed-loop-s0/plant-$SLURM_JOB_ID
SUBSET=${SUBSET:-40}
EPOCHS=${EPOCHS:-2}
mkdir -p "$OUT/ds/data/collected" "$OUT/ds/slurm/run_files/logs" "$OUT/train"
[ $# -gt 0 ] || { echo "name at least one route file" >&2; exit 2; }
set -- $(readlink -f "$@")
for ROUTE in "$@"; do
  grep -q 'town="Town13"' "$ROUTE" && { echo "$ROUTE is in Town13: never train there" >&2; exit 2; }
  case "$ROUTE" in *fail2drive*) echo "$ROUTE looks like a Fail2Drive route" >&2; exit 2;; esac
done
trap '[ -n "${SERVER:-}" ] && kill -- -$SERVER 2>/dev/null; [ -n "${GPU_LOG:-}" ] && kill $GPU_LOG 2>/dev/null; true' EXIT

PORT=$((20000 + (SLURM_JOB_ID % 1000) * 10))
setsid "$CARLA/CarlaUE4.sh" -nullrhi -nosound -carla-rpc-port=$PORT -carla-streaming-port=$((PORT + 3)) \
  > "$OUT/carla.log" 2>&1 &
SERVER=$!
sleep 60
SR=$(mktemp -d "/tmp/cl-sr-$SLURM_JOB_ID.XXXX")
cp -rs "$P2/scenario_runner_autopilot/." "$SR/"
ln -s "$ROOT/docs/research/experiments/closed-loop-s2/authored_obstacle.py" "$SR/srunner/scenarios/"
LB=$P2/leaderboard_autopilot
export CARLA_ROOT=$CARLA SCENARIO_RUNNER_ROOT=$SR LEADERBOARD_ROOT=$LB DATAGEN=1 DEBUG_CHALLENGE=0 REPETITION=0
export PYTHONPATH=$CARLA/PythonAPI:$CARLA/PythonAPI/carla:$LB:$SR:$P2/carla_garage
I=0
for ROUTE in "$@"; do
  export TOWN=$(grep -o 'town="[^"]*"' "$ROUTE" | head -1 | cut -d'"' -f2) SAVE_PATH=$OUT/ds/data/collected
  START=$SECONDS
  (cd "$P2" && exec timeout 1800 "$CPY" -u "$LB/leaderboard/leaderboard_evaluator_local.py" --port=$PORT \
    --traffic-manager-port=$((PORT + 5)) --traffic-manager-seed=$I --routes="$ROUTE" --repetitions=1 --track=MAP \
    --checkpoint="$OUT/result-$I.json" --agent="$P2/carla_garage/data_agent.py" --agent-config="$ROUTE" \
    --debug=0 --resume=0 --timeout=600) > "$OUT/collect-$I.log" 2>&1 &
  EVAL=$!
  # collect_dataset_slurm.py's watchdog: these last lines mean the evaluator hangs and never exits on its own.
  while kill -0 $EVAL 2>/dev/null; do
    sleep 10
    if tail -n 1 "$OUT/collect-$I.log" | grep -qE 'Actor.*not found!|Watchdog exception - Timeout|re-raising signal 11'; then
      echo "route $I: evaluator hung ($(tail -n 1 "$OUT/collect-$I.log" | cut -c1-80)), killed"; kill $EVAL; fi
  done
  wait $EVAL || echo "route $I evaluator exit $?"
  echo "collect $I $(basename "$ROUTE") $((SECONDS - START)) s" | tee -a "$OUT/summary.txt"
  I=$((I + 1))
done
kill -- -$SERVER 2>/dev/null || true
SERVER=
# The loader reads ds/slurm/run_files/logs/qsub_out<first parts of results.json.gz's timestamp>.log; the collection
# logs are those runs' stdout, in route order.
I=0
for ROUTE in "$@"; do
  STEM=$(basename "$ROUTE" .xml)
  for D in "$OUT"/ds/data/collected/*_Rep0_${STEM}_route*; do
    [ -f "$D/results.json.gz" ] || { echo "route dir $(basename "$D"): no results" | tee -a "$OUT/summary.txt"; continue; }
    NAME=$("$PY" -c "import gzip,json,sys;t=json.load(gzip.open(sys.argv[1]))['timestamp'];p=t.split('_');print('qsub_out'+'_'.join(p[:3] if t[:4]=='Town' else p[:2])+'.log')" "$D/results.json.gz")
    cp "$OUT/collect-$I.log" "$OUT/ds/slurm/run_files/logs/$NAME"
    echo "route dir $(basename "$D"): $(ls "$D/boxes" | wc -l) frames, $("$PY" -c "import gzip,json,sys;r=json.load(gzip.open(sys.argv[1]));print(r['status'],r['scores']['score_composed'])" "$D/results.json.gz")" | tee -a "$OUT/summary.txt"
  done
  I=$((I + 1))
done

# Fine-tune smoke on the collected routes plus SUBSET released routes (never Town13), weights only.
mkdir -p "$OUT/ds/data/released"
find "$ROOT/.runtime/plant2-data/PlanT_2_dataset/data" -mindepth 2 -maxdepth 2 -type d -name 'Town*' | grep -v Town13 \
  | sort | awk -v n="$SUBSET" 'NR % 37 == 1 && c < n { print; c++ }' | while read -r D; do
  ln -s "$D" "$OUT/ds/data/released/$(basename "$D")"
done
cp -rsn "$ROOT/.runtime/plant2-data/PlanT_2_dataset/slurm/run_files/logs/." "$OUT/ds/slurm/run_files/logs/"
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 2 > "$OUT/gpu-train.csv" &
GPU_LOG=$!
export HF_HOME=$ROOT/.runtime/hf-cache WANDB_MODE=disabled SEED=1
START=$SECONDS
(cd "$P2/PlanT" && "$PY" -u "$ROOT/docs/research/experiments/closed-loop-s0/plant_finetune.py" \
  "$ROOT/.runtime/plant2-ckpt/epoch=029_final_1.ckpt" "$OUT/ds" "$OUT/train" model.training.max_epochs=$EPOCHS \
  model.training.num_workers=8 lrDecay_epoch=999) > "$OUT/train.log" 2>&1 || echo "train exit $?" | tee -a "$OUT/summary.txt"
echo "train wall $((SECONDS - START)) s" | tee -a "$OUT/summary.txt"
grep -E "strict load|Loading .* samples|Trainable routes|without a collection log" "$OUT/train.log" | tee -a "$OUT/summary.txt"
awk -F', ' 'NR > 1 { gsub(/ MiB/, "", $4); if ($4 > m) m = $4 } END { print "peak training gpu memory " m " MiB" }' \
  "$OUT/gpu-train.csv" | tee -a "$OUT/summary.txt"
