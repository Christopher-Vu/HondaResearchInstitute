#!/usr/bin/env bash
# Resource flags come from configs/cluster/savio.yaml via scripts/submit.sh.
#SBATCH --job-name=cl-collect
#SBATCH --time=0-08:00:00
#SBATCH --output=cl-collect-%j.out
#
# Closed-loop S4 expert data (chris-plans EXECUTION-PLAN S4), both lanes: the expert (PDM-Lite) drives the routes
# of a list in the lane's own training format, K workers per job, each with its own CARLA restarted for every route.
#   LANE=T K=4 bash scripts/submit.sh gpu_a40 --export=ALL docs/research/experiments/closed-loop-s4/collect.sbatch \
#     LIST.txt SET [FIRST LAST]
# LANE=T: TF++ format, Fail2Drive's team_code/data_agent.py on stock CARLA rendering off-screen (as tfpp_s0.sbatch).
# LANE=P: PlanT 2.0 format, PlanT's carla_garage/data_agent.py on stock CARLA -nullrhi (as plant_s0.sbatch); needs
#   no GPU. Both run the stock garage-derived scenario trees plus our authored_obstacle.py, never Fail2Drive's.
# LIST.txt holds route files (relative to the checkout or absolute), one per line, already in the order to run them
# (a seeded shuffle, so a list cut short is still a random sample). FIRST..LAST picks lines (1-based, inclusive).
# Output per route: results/savio/closed-loop-data/<lane>/SET/<stem>/{result.json,collect.log,carla.log,data/},
# and for LANE=P also logs/qsub_out<...>.log (the PlanT loader's crash check reads it). A route with a driving
# outcome is skipped, so a rerun resumes; a crashed one is redone.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
LANE=${LANE:?set LANE=T or P}
K=${K:-4}
FIRST=${3:-1}
SET=${2:?name the output set}
CARLA=$ROOT/.runtime/carla-linux
OUT=${OUT_ROOT:-$ROOT/results/savio/closed-loop-data/$LANE}/$SET
# Evaluation (S6 dev sets), LANE=T only: CKPT_DIR=<a TF++ checkpoint folder: config.json + model*.pth> drives
# Fail2Drive's team_code/sensor_agent.py instead of the expert, saves no data and runs the default track.
# OUT_ROOT replaces results/savio/closed-loop-data/<lane>; SET then names the run; SEED fixes the traffic seed.
# BENCH=f2d (with CKPT_DIR only; S6 Fail2Drive eval): Fail2Drive's CARLA build and scenario tree, as the TF++
# discovery pool ran, for Fail2Drive route lists; the log is then evaluator.log, as the harness's scorer reads.
# ROUTE_WALL=<s>: wall-clock limit per route (default 2400); heavy Fail2Drive routes need more, and a route cut
# off leaves no outcome (redone on rerun).
BENCH=${BENCH:-stock}
[ "$BENCH" = stock ] || [ -n "${CKPT_DIR:-}" ] || { echo "BENCH=$BENCH is for evaluation only (set CKPT_DIR)" >&2; exit 2; }
LOG=collect.log; [ "$BENCH" = stock ] || LOG=evaluator.log
mkdir -p "$OUT"
mapfile -t ROUTES < <(sed -n "${3:-1},${4:-\$}p" "$1")
for ROUTE in "${ROUTES[@]}"; do
  [ -z "${CKPT_DIR:-}" ] || break  # a checkpoint driving is evaluation (Fail2Drive, Bench2Drive's Town13 routes); nothing from it is trained on
  grep -q 'town="Town13"' "$ROUTE" && { echo "$ROUTE is in Town13: never train there" >&2; exit 2; }
  case "$ROUTE" in *fail2drive*) echo "$ROUTE looks like a Fail2Drive route" >&2; exit 2;; esac
done
echo "job $SLURM_JOB_ID lane $LANE set $SET K $K routes ${#ROUTES[@]} ($1 lines ${3:-1}-${4:-end})"
[ ${#ROUTES[@]} -gt 0 ] || { echo "no routes in $1" >&2; exit 1; }
if command -v nvidia-smi > /dev/null && nvidia-smi -L > /dev/null 2>&1; then
  nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 10 > "$OUT/gpu-$SLURM_JOB_ID.csv" &
  GPU_LOG=$!
fi
SR=$(mktemp -d "/tmp/cl-sr-$SLURM_JOB_ID.XXXX")
trap 'kill ${GPU_LOG:-} 2>/dev/null; pkill -P $$ 2>/dev/null; case "$SR" in /tmp/*) rm -rf "$SR";; esac; true' EXIT

export DATAGEN=1 DEBUG_CHALLENGE=0 REPETITION=0 CARLA_ROOT=$CARLA
if [ "$LANE" = T ]; then
  F2D=$ROOT/.runtime/fail2drive-src
  PY=$ROOT/.runtime/tfpp-venv/bin/python
  AGENT=$F2D/team_code/data_agent.py RUN_DIR=$F2D RENDER=-RenderOffScreen
  if [ -z "${CKPT_DIR:-}" ]; then
    LB=$ROOT/.runtime/simlingo/leaderboard_autopilot
    cp -rs "$ROOT/.runtime/simlingo/scenario_runner_autopilot/." "$SR/"
  else
    # The garage autopilot leaderboard calls agents as agent(sensor_list_names), which TF++'s sensor agent does not
    # take (job 42512659: every route "Agent crashed"). Policies run on Fail2Drive's leaderboard, as TF++ always has,
    # with stock Bench2Drive scenario classes (SimLingo's copy), never Fail2Drive's.
    LB=$F2D/leaderboard AGENT=$F2D/team_code/sensor_agent.py
    export DATAGEN=0
    if [ "$BENCH" = f2d ]; then
      CARLA=$ROOT/.runtime/fail2drive-carla CARLA_ROOT=$ROOT/.runtime/fail2drive-carla
      rmdir "$SR"; SR=$F2D/scenario_runner
    else
      cp -rs "$ROOT/.runtime/simlingo/Bench2Drive/scenario_runner/." "$SR/"
    fi
  fi
  [ "$BENCH" = f2d ] || ln -s "$ROOT/.runtime/simlingo/team_code/speed_limits" "$SR/speed_limits"
  export WORK_DIR=$F2D PYTHONPATH=$CARLA/PythonAPI/carla:$LB:$SR:$F2D/team_code
else
  P2=$ROOT/.runtime/plant2
  PY=$ROOT/.runtime/plant2-collect-venv/bin/python  # numpy 1.x: the expert calls np.float_
  LB=$P2/leaderboard_autopilot
  cp -rs "$P2/scenario_runner_autopilot/." "$SR/"
  AGENT=$P2/carla_garage/data_agent.py RUN_DIR=$P2 RENDER=-nullrhi
  export PYTHONPATH=$CARLA/PythonAPI:$CARLA/PythonAPI/carla:$LB:$SR:$P2/carla_garage
fi
[ "$BENCH" = f2d ] || ln -s "$ROOT/docs/research/experiments/closed-loop-s2/authored_obstacle.py" "$SR/srunner/scenarios/"
export SCENARIO_RUNNER_ROOT=$SR LEADERBOARD_ROOT=$LB

worker() {
  local w=$1 port i
  for ((i = w; i < ${#ROUTES[@]}; i += K)); do
    local route stem dir server eval start town
    route=$(readlink -f "${ROUTES[$i]}"); stem=$(basename "$route" .xml); dir=$OUT/$stem
    # a result.json with no "status" was cut off mid-route: redo it
    [ -f "$dir/result.json" ] && grep -q '"status"' "$dir/result.json" && ! grep -qE "Agent crashed|Simulation crashed|couldn't be set up" "$dir/result.json" \
      && continue
    rm -rf "$dir"; mkdir -p "$dir/data"; start=$SECONDS
    AGENT_CONFIG=${CKPT_DIR:-$route}; TRACK=--track=MAP; [ -z "${CKPT_DIR:-}" ] || TRACK=
    town=$(grep -o 'town="[^"]*"' "$route" | head -1 | cut -d'"' -f2)
    # Another process on the node can hold a worker's port, and CARLA then dies on bind for every route that worker
    # takes (job 42468330: 85 of 144 routes lost). Take the first block of six ports, from the worker's own up in
    # steps of 3000, that all bind now.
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
    # TOWN names the saved folder (<TOWN>_Rep0_..._route0), which both trainers require to start with Town.
    # Fail2Drive's evaluator ignores --traffic-manager-port and scans from 2000 (job 42451287); pin it. Harmless
    # for the garage evaluator, which has no find_free_port.
    # Fail2Drive's evaluator also seeds through CarlaDataProvider.set_random_seed, which the stock scenario tree
    # lacks (job 42512911); add it there, as Fail2Drive defines it.
    (cd "$RUN_DIR" && { [ -n "${CKPT_DIR:-}" ] || export SAVE_PATH=$dir/data; } && TOWN=$town HRI_TM_PORT=$((port + 5)) exec timeout ${ROUTE_WALL:-2400} "$PY" -u -c "import os
import numpy
import leaderboard.leaderboard_evaluator_local as m
from srunner.scenariomanager.carla_data_provider import CarlaDataProvider as C
if not hasattr(C, 'set_random_seed'):
    C.set_random_seed = staticmethod(lambda s: setattr(C, '_rng', numpy.random.RandomState(s)))
m.LeaderboardEvaluator.find_free_port = lambda self, *a, **k: int(os.environ['HRI_TM_PORT'])
m.main()" --port=$port --traffic-manager-port=$((port + 5)) \
      --traffic-manager-seed=${SEED:-$((FIRST + i))} --routes="$route" --repetitions=1 $TRACK \
      --checkpoint="$dir/result.json" --agent="$AGENT" --agent-config="$AGENT_CONFIG" --debug=0 --resume=0 --timeout=600) \
      > "$dir/$LOG" 2>&1 &
    eval=$!
    # PlanT's collector kills on these last lines: the evaluator hangs and never exits (WHAT_BROKE 2026-11-30).
    while kill -0 $eval 2>/dev/null; do
      sleep 15
      if tail -n 1 "$dir/$LOG" | grep -qE 'Actor.*not found!|Watchdog exception - Timeout|re-raising signal 11'; then
        echo "worker $w $stem: evaluator hung, killed"; kill $eval 2>/dev/null || true; fi  # it may have just exited; under set -e a failed kill ended the worker (WHAT_BROKE 2026-12-06)
    done
    wait $eval || echo "worker $w $stem: evaluator exit $?"
    kill -- -$server 2>/dev/null || true
    sleep 10
    kill -9 -- -$server 2>/dev/null || true  # a CARLA that ignores TERM keeps its ports
    if [ "$LANE" = P ]; then
      # The PlanT loader reads slurm/run_files/logs/qsub_out<first parts of results.json.gz's timestamp>.log.
      for d in "$dir"/data/*/; do
        [ -f "$d/results.json.gz" ] || continue
        mkdir -p "$dir/logs"
        cp "$dir/collect.log" "$dir/logs/$("$PY" -c "import gzip,json,sys;t=json.load(gzip.open(sys.argv[1]))['timestamp'];p=t.split('_');print('qsub_out'+'_'.join(p[:3] if t[:4]=='Town' else p[:2])+'.log')" "$d/results.json.gz")"
      done
    fi
    echo "worker $w $stem $((SECONDS - start)) s $(find "$dir/data" -mindepth 2 -maxdepth 2 -type d | head -1 | xargs -r -I{} sh -c 'ls {}/boxes 2>/dev/null || ls {}/rgb' 2>/dev/null | wc -l) frames $(grep -o '"status": "[^"]*"' "$dir/result.json" 2>/dev/null | tail -1)"
  done
}
WORKERS=()
for ((w = 0; w < K; w++)); do worker $w & WORKERS+=($!); sleep 20; done
wait "${WORKERS[@]}"  # a bare wait would also wait on the GPU logger, which never ends (job 42451610 hung)
echo "done: $(ls "$OUT"/*/result.json 2>/dev/null | wc -l) results under $OUT"
