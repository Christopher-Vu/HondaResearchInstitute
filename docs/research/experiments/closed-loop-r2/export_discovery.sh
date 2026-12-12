#!/usr/bin/env bash
# Round 2 discovery pool frames (closed loop round 2 §4a): base TF++ on the 73 unseen generalisation routes x seeds
# 107-112. CPU only, from the hri-tfpp clone, once every discovery array has ended:
#   CMD='bash docs/research/experiments/closed-loop-r2/export_discovery.sh' POLICY_VENV_LOCAL_TAR=... \
#     bash scripts/submit.sh cpu_node --export=ALL --time=0-03:00:00 docs/research/experiments/f2d-dev-simlingo/cpu.sbatch
# Each route's chosen attempt (score_routes.py: the first with a valid outcome, in job order) goes to shards; every
# failing route's frames go to tfpp_frames.py (4 frames, 1 s apart, ending at the failure). No reproduction filter:
# with six seeds per route, recurrence across seeds is read from the grouping, not imposed before it. Base-model
# outcomes only. The salt is new, so these ids share nothing with round 1's pool d.
set -euo pipefail
JOBS=${JOBS:-"42902691 42921071 42902695 42902696 42921096 42921097 42902705 42965702 42902710 42978756"}
MANIFEST=configs/rollout/f2d-r2.manifest.json
O=${O:-/global/scratch/users/christophervu/r2/discovery}  # base routes (variant 7): O=.../r2/discovery-base FRAMES=r2b
F=/global/scratch/users/christophervu/caption-frames FRAMES=${FRAMES:-r2}
export PYTHONPATH=src:adapters/simlingo
mkdir -p $O
git rev-parse HEAD > $O/commit.txt
python - $JOBS <<'PY' > $O/dirs.txt
import sys
from pathlib import Path
sys.path.insert(0, "adapters/simlingo")
import score_routes as s
attempts = s.attempts_by_route([Path(f"results/savio/{j}") for j in sys.argv[1:] if Path(f"results/savio/{j}").is_dir()])
chosen = {r: s.chosen_attempt(a) for r, a in attempts.items()}
print("\n".join(str(p) for r, p in sorted(chosen.items()) if p is not None))
print(f"{sum(p is not None for p in chosen.values())} of {len(chosen)} routes have a valid attempt", file=sys.stderr)
PY
rm -rf $O/shards
xargs -P 8 -n 20 python adapters/simlingo/export_activations.py --output $O/shards --manifest $MANIFEST \
  < $O/dirs.txt > $O/export.log
SALT=$O/caption-salt.txt
[ -s $SALT ] || python -c "import secrets; print(secrets.token_hex(16))" > $SALT
rm -rf $F/$FRAMES
python docs/research/experiments/f2d-unpooled/tfpp_frames.py $O/shards --salt-file $SALT --frames-out $F/$FRAMES \
  --mapping $O/caption-mapping.json | tee $O/frames.log
python - $O/shards <<'PY' | tee $O/outcomes.txt
import json, sys
from collections import Counter
from pathlib import Path
c = Counter(json.loads(p.read_text()).get("success") for p in Path(sys.argv[1]).glob("*.json"))
print(f"routes {sum(c.values())}: passed {c[True]}, failed {c[False]}, no valid outcome {c[None]}")
PY
du -sh $F/$FRAMES; ls $F/$FRAMES | wc -l
