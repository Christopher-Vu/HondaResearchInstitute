#!/usr/bin/env bash
# Resource flags come from configs/cluster/savio.yaml via scripts/submit.sh.
#SBATCH --job-name=cl-train
#SBATCH --time=0-08:00:00
#SBATCH --output=cl-train-%j.out
#
# Closed-loop S5 (chris-plans EXECUTION-PLAN S5): full fine-tune of one lane's released checkpoint on one arm's data
# (assemble.py's OUT/<arm>), every arm with the same settings. From the hri-tfpp checkout:
#   LANE=T LR=3e-5 EPOCHS=2 SEED=1 bash scripts/submit.sh gpu_a40 --export=ALL \
#     docs/research/experiments/closed-loop-s4/train_arm.sbatch ARM_DIR NAME
# LANE=T: Fail2Drive's team_code/train.py from TF++ checkpoint model_0030_0.pth, every architecture flag from its
#   config.json (tfpp_args.py), --setting all (no validation: 13_withheld validates on Town13, which the arm data
#   must not hold, so its validation set is empty and train.py divides by zero), ARM_DIR as the one --root_dir (its group folders are train.py's scenario folders).
# LANE=P: plant_finetune.py from PlanT 2.0 checkpoint 1 (weights only, fresh optimiser), ARM_DIR as the dataset root.
# Output: results/savio/closed-loop-train/<lane>/NAME/{train.log,gpu.csv,...}; the trainer's own checkpoints inside.
# RESUME=<model_NNNN.pth> (lane T): continue a timed-out run from its last checkpoint with train.py's own
#   --continue_epoch (restores optimiser, scheduler and scaler; starts at epoch NNNN+1); logs to train-resume.log.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=$PWD
LANE=${LANE:?set LANE=T or P}
LR=${LR:?set LR} EPOCHS=${EPOCHS:?set EPOCHS} SEED=${SEED:-1}
ARM=$(readlink -f "$1")
OUT=$ROOT/results/savio/closed-loop-train/$LANE/${2:?name the run}
mkdir -p "$OUT"
RESUME=${RESUME:-}
[ -n "$RESUME" ] || [ ! -e "$OUT/train.log" ] || { echo "$OUT already holds a run" >&2; exit 2; }
echo "job $SLURM_JOB_ID lane $LANE arm $ARM lr $LR epochs $EPOCHS seed $SEED${RESUME:+ resume $RESUME}" | tee -a "$OUT/summary.txt"
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used --format=csv -l 10 > "$OUT/gpu${RESUME:+-resume}.csv" &
GPU_LOG=$!
trap 'kill $GPU_LOG 2>/dev/null; true' EXIT
START=$SECONDS
if [ "$LANE" = T ]; then
  F2D=$ROOT/.runtime/fail2drive-src
  CKPT=$ROOT/.runtime/tfpp-ckpt
  PY=$ROOT/.runtime/tfpp-venv/bin/python
  export PYTHONPATH=$ROOT/.runtime/carla-linux/PythonAPI/carla:$F2D/team_code  # nav_planner imports carla's agents
  mapfile -t FLAGS < <("$PY" docs/research/experiments/closed-loop-s0/tfpp_args.py flags "$CKPT" "$F2D/team_code/train.py" \
    --skip id epochs lr seed logdir load_file root_dir setting use_disk_cache continue_epoch cpu_cores local_rank)
  (cd "$F2D/team_code" && OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 "$PY" -m torch.distributed.run --nnodes=1 \
    --nproc_per_node=1 --max_restarts=0 --rdzv_backend=c10d --rdzv_endpoint=localhost:$((29000 + SLURM_JOB_ID % 1000)) \
    train.py "${FLAGS[@]}" --id "$2" --epochs "$EPOCHS" --lr "$LR" --seed "$SEED" --logdir "$OUT" \
    --load_file "${RESUME:-$CKPT/model_0030_0.pth}" --root_dir "$ARM" --setting all --use_disk_cache 0 \
    --continue_epoch $([ -n "$RESUME" ] && echo 1 || echo 0) --cpu_cores 8) > "$OUT/train${RESUME:+-resume}.log" 2>&1 \
    || echo "train exit $?" | tee -a "$OUT/summary.txt"
  grep -E "Trainable routes|Loading" "$OUT/train${RESUME:+-resume}.log" | tail -3 | tee -a "$OUT/summary.txt" || true
else
  P2=$ROOT/.runtime/plant2
  export HF_HOME=$ROOT/.runtime/hf-cache WANDB_MODE=disabled SEED
  (cd "$P2/PlanT" && "$ROOT/.runtime/plant2-venv/bin/python" -u \
    "$ROOT/docs/research/experiments/closed-loop-s0/plant_finetune.py" "$ROOT/.runtime/plant2-ckpt/epoch=029_final_1.ckpt" \
    "$ARM" "$OUT" model.training.max_epochs=$EPOCHS model.training.learning_rate=$LR model.training.num_workers=8 \
    lrDecay_epoch=999) > "$OUT/train.log" 2>&1 || echo "train exit $?" | tee -a "$OUT/summary.txt"
  grep -E "strict load|Loading .* samples|Trainable routes|without a collection log" "$OUT/train.log" | tee -a "$OUT/summary.txt" || true
fi
echo "train wall $((SECONDS - START)) s" | tee -a "$OUT/summary.txt"
awk -F', ' 'NR > 1 { gsub(/ MiB/, "", $4); if ($4 > m) m = $4 } END { print "peak gpu memory " m " MiB" }' "$OUT/gpu${RESUME:+-resume}.csv" \
  | tee -a "$OUT/summary.txt"
