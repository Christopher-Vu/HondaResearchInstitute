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
# Evaluation (S6, dev sets) uses the same job with these, all optional:
#   CKPT=<.ckpt>      a fine-tuned checkpoint instead of released checkpoint 1;
#   OUT_ROOT=<dir>    write OUT_ROOT/s$SEED/<stem>/ instead of the pool's folder;
#   BENCH=stock       stock CARLA 0.9.15 and the stock garage trees plus authored_obstacle.py (training/dev towns),
#                     instead of Fail2Drive's build and trees;
#   HRI_FRAME_EVERY=0 no camera and CARLA -nullrhi (only outcomes, controls and collisions are recorded).
#   ROUTE_WALL=<s>    wall-clock limit per route (default 2400). On CPU nodes heavy routes run at 0.02-0.05x real
#                     time and need several hours; a route cut off leaves no outcome and is redone on rerun.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
P2=$ROOT/.runtime/plant2
F2D=$ROOT/.runtime/fail2drive-src
PY=$ROOT/.runtime/plant2-collect-venv/bin/python  # numpy 1.x: PlanT's agent runs carla_garage's autopilot
SEED=${SEED:?set SEED}
K=${K:-4}
OUT=${OUT_ROOT:-$ROOT/results/savio/closed-loop-plant-f2d}/s$SEED
mkdir -p "$OUT"
RENDER=-RenderOffScreen; [ "${HRI_FRAME_EVERY:-20}" = 0 ] && RENDER=-nullrhi
SR=$(mktemp -d "/tmp/cl-sr-$SLURM_JOB_ID.XXXX")
if [ "${BENCH:-f2d}" = stock ]; then
  CARLA=$ROOT/.runtime/carla-linux LB=$P2/leaderboard_autopilot
  cp -rs "$P2/scenario_runner_autopilot/." "$SR/"
  ln -s "$ROOT/docs/research/experiments/closed-loop-s2/authored_obstacle.py" "$SR/srunner/scenarios/"
  # Bench2Drive scenario classes the garage tree lacks; without them 12 Bench2Drive routes skip their scenario
  # (WHAT_BROKE 2026-12-09). TF++ gets them from the same files.
  for f in left_turn_enter_flow pedestrian_on_road sequentially_lane_change t_junction vanilla_turn; do
    ln -s "$ROOT/.runtime/simlingo/Bench2Drive/scenario_runner/srunner/scenarios/$f.py" "$SR/srunner/scenarios/"
  done
else
  CARLA=$ROOT/.runtime/fail2drive-carla LB=$F2D/leaderboard
  rmdir "$SR"; SR=$F2D/scenario_runner
fi
mapfile -t ROUTES < <(sed -n "${2:-1},${3:-\$}p" "$1")
echo "job $SLURM_JOB_ID seed $SEED K $K routes ${#ROUTES[@]} ($1 lines ${2:-1}-${3:-end})"
[ ${#ROUTES[@]} -gt 0 ] || { echo "no routes in $1" >&2; exit 1; }
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 10 > "$OUT/gpu-$SLURM_JOB_ID.csv" &
GPU_LOG=$!
trap 'kill $GPU_LOG 2>/dev/null; pkill -P $$ 2>/dev/null; true' EXIT

export CARLA_ROOT=$CARLA SCENARIO_RUNNER_ROOT=$SR LEADERBOARD_ROOT=$LB
export PYTHONPATH=$CARLA/PythonAPI:$CARLA/PythonAPI/carla:$SR:$LB:$P2/PlanT:$P2/carla_garage
export PLANT_CHECKPOINT=${CKPT:-$ROOT/.runtime/plant2-ckpt/epoch=029_final_1.ckpt} PLANT_VIZ= DATAGEN=0 DEBUG_CHALLENGE=0
echo "checkpoint $PLANT_CHECKPOINT bench ${BENCH:-f2d} render $RENDER out $OUT"
export WORK_DIR=$P2 IS_BENCH2DRIVE=0

worker() {
  local w=$1 port i
  for ((i = w; i < ${#ROUTES[@]}; i += K)); do
    local route stem dir server eval start
    route=$(readlink -f "${ROUTES[$i]}")
    stem=$(basename "$route" .xml); dir=$OUT/$stem
    # resume: skip a route with a driving outcome; redo one whose agent or simulator crashed (PlanT's own rule), or
    # one cut off mid-route (its result.json has no record yet, so no "status")
    [ -f "$dir/result.json" ] && grep -q '"status"' "$dir/result.json" && ! grep -qE "Agent crashed|Simulation crashed|couldn't be set up" "$dir/result.json" \
      && continue
    rm -rf "$dir"; mkdir -p "$dir"; start=$SECONDS
    # first block of six ports, from the worker's own up, that all bind now (WHAT_BROKE 2026-12-03)
    port=$("$PY" -c "import socket, sys
for base in range(int(sys.argv[1]), 65530, 3000):
    try:
        for p in range(base, base + 6):
            s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('', p)); s.close()
        print(base); break
    except OSError:
        continue" $((20000 + (SLURM_JOB_ID % 300) * 60 + w * 10)))
    setsid "$CARLA/CarlaUE4.sh" $RENDER -nosound -carla-rpc-port=$port -carla-streaming-port=$((port + 3)) \
      > "$dir/carla.log" 2>&1 &
    server=$!
    sleep 45
    # Fail2Drive's evaluator ignores --traffic-manager-port and takes the first port from 2000 up that binds on
    # localhost, so parallel workers collide (bind error, job 42451287); this pins it to the worker's own port.
    (cd "$P2/PlanT" && HRI_OUT=$dir HRI_TM_PORT=$((port + 5)) exec timeout ${ROUTE_WALL:-2400} "$PY" -u -c "import os, sys
import leaderboard.leaderboard_evaluator_local as m
m.LeaderboardEvaluator.find_free_port = lambda self, *a, **k: int(os.environ['HRI_TM_PORT'])
m.main()" \
      --port=$port --traffic-manager-port=$((port + 5)) --traffic-manager-seed=$SEED --routes="$route" \
      --repetitions=1 --track=MAP --checkpoint="$dir/result.json" --timeout=300 \
      --agent="$ROOT/adapters/plant/plant_capture_agent.py" --agent-config="") > "$dir/evaluator.log" 2>&1 &
    eval=$!
    # PlanT's collector kills on these last lines: the evaluator hangs and never exits (WHAT_BROKE 2026-11-30).
    while kill -0 $eval 2>/dev/null; do
      sleep 15
      if tail -n 1 "$dir/evaluator.log" | grep -qE 'Actor.*not found!|Watchdog exception - Timeout|re-raising signal 11'; then
        echo "worker $w $stem: evaluator hung, killed"; kill $eval 2>/dev/null || true; fi  # it may have just exited; under set -e a failed kill ended the worker (WHAT_BROKE 2026-12-06)
    done
    wait $eval || echo "worker $w $stem: evaluator exit $?"
    kill -- -$server 2>/dev/null || true
    sleep 10
    kill -9 -- -$server 2>/dev/null || true
    echo "worker $w $stem $((SECONDS - start)) s $(ls "$dir/frames" 2>/dev/null | wc -l) frames $(grep -o '"status": "[^"]*"' "$dir/result.json" 2>/dev/null | tail -1)"
  done
}
WORKERS=()
for ((w = 0; w < K; w++)); do worker $w & WORKERS+=($!); sleep 20; done
wait "${WORKERS[@]}"  # a bare wait would also wait on the GPU logger, which never ends (job 42451610 hung)
echo "done: $(ls "$OUT"/*/result.json 2>/dev/null | wc -l) results under $OUT"
