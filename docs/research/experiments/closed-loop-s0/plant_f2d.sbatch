#!/usr/bin/env bash
# Resource flags come from configs/cluster/savio.yaml via scripts/submit.sh.
#SBATCH --job-name=cl-plant-f2d
#SBATCH --time=0-08:00:00
#SBATCH --output=cl-plant-f2d-%j.out
#
# Closed-loop Lane P discovery pool (chris-plans EXECUTION-PLAN S0 item 3, S1): base PlanT 2.0 (released checkpoint 1)
# drives Fail2Drive routes on the Fail2Drive CARLA build and scenario tree, with rendering on so the capture agent
# (adapters/plant/plant_capture_agent.py) can save a front frame a second for the caption pipeline. K workers per
# GPU, each with its own CARLA, restarted for every route; each worker takes every K-th line of ROUTES.
#   SEED=301 K=4 bash scripts/submit.sh gpu_a40 --exclude=n0264.savio3 \
#     docs/research/experiments/closed-loop-s0/plant_f2d.sbatch ROUTES.txt [FIRST LAST]
# ROUTES.txt lists Fail2Drive route files (.runtime/fail2drive-src/fail2drive_split/*.xml); FIRST..LAST (1-based,
# inclusive) picks lines, so an array or several jobs can split one list. Output per route and seed:
# results/savio/closed-loop-plant-f2d/s$SEED/<route stem>/{result.json,controls.jsonl,collisions.json,frames/,evaluator.log}.
# A route with a driving outcome is skipped, so a rerun resumes.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
P2=$ROOT/.runtime/plant2
F2D=$ROOT/.runtime/fail2drive-src
CARLA=$ROOT/.runtime/fail2drive-carla
PY=$ROOT/.runtime/plant2-collect-venv/bin/python  # numpy 1.x: PlanT's agent runs carla_garage's autopilot
SEED=${SEED:?set SEED}
K=${K:-4}
OUT=$ROOT/results/savio/closed-loop-plant-f2d/s$SEED
mkdir -p "$OUT"
mapfile -t ROUTES < <(sed -n "${2:-1},${3:-\$}p" "$1")
echo "job $SLURM_JOB_ID seed $SEED K $K routes ${#ROUTES[@]} ($1 lines ${2:-1}-${3:-end})"
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 10 > "$OUT/gpu-$SLURM_JOB_ID.csv" &
GPU_LOG=$!
trap 'kill $GPU_LOG 2>/dev/null; pkill -P $$ 2>/dev/null; true' EXIT

export CARLA_ROOT=$CARLA SCENARIO_RUNNER_ROOT=$F2D/scenario_runner LEADERBOARD_ROOT=$F2D/leaderboard
export PYTHONPATH=$CARLA/PythonAPI:$CARLA/PythonAPI/carla:$F2D/scenario_runner:$F2D/leaderboard:$P2/PlanT:$P2/carla_garage
export PLANT_CHECKPOINT=$ROOT/.runtime/plant2-ckpt/epoch=029_final_1.ckpt PLANT_VIZ= DATAGEN=0 DEBUG_CHALLENGE=0
export WORK_DIR=$P2 IS_BENCH2DRIVE=0

worker() {
  local w=$1 port=$((20000 + (SLURM_JOB_ID % 300) * 60 + $1 * 10)) i
  for ((i = w; i < ${#ROUTES[@]}; i += K)); do
    local route=${ROUTES[$i]} stem dir server eval start
    stem=$(basename "$route" .xml); dir=$OUT/$stem
    # resume: skip a route with a driving outcome; redo one whose agent or simulator crashed (PlanT's own rule)
    [ -f "$dir/result.json" ] && ! grep -qE "Agent crashed|Simulation crashed|couldn't be set up" "$dir/result.json" \
      && continue
    rm -rf "$dir"; mkdir -p "$dir"; start=$SECONDS
    setsid "$CARLA/CarlaUE4.sh" -RenderOffScreen -nosound -carla-rpc-port=$port -carla-streaming-port=$((port + 3)) \
      > "$dir/carla.log" 2>&1 &
    server=$!
    sleep 45
    # Fail2Drive's evaluator ignores --traffic-manager-port and takes the first port from 2000 up that binds on
    # localhost, so parallel workers collide (bind error, job 42451287); this pins it to the worker's own port.
    (cd "$P2/PlanT" && HRI_OUT=$dir HRI_TM_PORT=$((port + 5)) exec timeout 2400 "$PY" -u -c "import os, sys
import leaderboard.leaderboard_evaluator_local as m
m.LeaderboardEvaluator.find_free_port = lambda self, *a, **k: int(os.environ['HRI_TM_PORT'])
m.main()" \
      --port=$port --traffic-manager-port=$((port + 5)) --traffic-manager-seed=$SEED --routes="$ROOT/$route" \
      --repetitions=1 --track=MAP --checkpoint="$dir/result.json" --timeout=300 \
      --agent="$ROOT/adapters/plant/plant_capture_agent.py" --agent-config="") > "$dir/evaluator.log" 2>&1 &
    eval=$!
    # PlanT's collector kills on these last lines: the evaluator hangs and never exits (WHAT_BROKE 2026-11-30).
    while kill -0 $eval 2>/dev/null; do
      sleep 15
      if tail -n 1 "$dir/evaluator.log" | grep -qE 'Actor.*not found!|Watchdog exception - Timeout|re-raising signal 11'; then
        echo "worker $w $stem: evaluator hung, killed"; kill $eval; fi
    done
    wait $eval || echo "worker $w $stem: evaluator exit $?"
    kill -- -$server 2>/dev/null || true
    sleep 5
    echo "worker $w $stem $((SECONDS - start)) s $(ls "$dir/frames" 2>/dev/null | wc -l) frames $(grep -o '"status": "[^"]*"' "$dir/result.json" 2>/dev/null | tail -1)"
  done
}
WORKERS=()
for ((w = 0; w < K; w++)); do worker $w & WORKERS+=($!); sleep 20; done
wait "${WORKERS[@]}"  # a bare wait would also wait on the GPU logger, which never ends (job 42451610 hung)
echo "done: $(ls "$OUT"/*/result.json 2>/dev/null | wc -l) results under $OUT"
