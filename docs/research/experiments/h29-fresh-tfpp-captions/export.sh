#!/usr/bin/env bash
# H29's pool, from finished TF++ drives of configs/rollout/f2d-r2.xml: closed loop round 2's job folders (generalisation and
# base routes) plus H29's own: export.sh OUT FRAMES JOB_DIR [JOB_DIR ...]. One Savio CPU job after the last drive has ended.
# protocol.md, step 3, has the command, which also sends the job's log out of the clone.
# OUT gets manifest.json, routes.jsonl, mapping.json, b3_behaviour.json and b3_infraction.json, all that read.py needs.
# FRAMES/h29 gets the pictures that caption.py describes, under one new salt. Both folders must be new, so an old salt or
# shard is never reused. A route's attempt is the first with a valid outcome, in job order, as in score_routes.py. If that
# drive skipped its scenario, the route is lost: it is not scored, and a later drive of it never counts.
# Folders of another clone or account work by their full path if this account can read them. Joining two exports that were
# made in two accounts is not supported: B3-behaviour is one clustering of all failing routes, so it needs them in one place.
# routes.jsonl, summary.json and this job's log name single routes of round 2's test half: keep them off git.
set -euo pipefail
[ $# -ge 3 ] || { echo "usage: export.sh OUT FRAMES JOB_DIR [JOB_DIR ...]" >&2; exit 2; }
OUT=$1 FRAMES=$2/h29
shift 2
for path in "$OUT" "$FRAMES"; do [ ! -e "$path" ] || { echo "$path is already there" >&2; exit 2; }; done
for job in "$@"; do [ -d "$job" ] || { echo "no job folder $job" >&2; exit 2; }; done
export PYTHONPATH=src:adapters/simlingo:docs/research/experiments/h29-fresh-tfpp-captions
python -c 'import PIL, scipy, sklearn, torch, yaml'  # a venv without one of these fails here, not after an hour
METHODS=docs/research/experiments/f2d-dev-simlingo
mkdir -p "$OUT"
git rev-parse HEAD > "$OUT/commit.txt"
cp configs/rollout/f2d-r2.manifest.json "$OUT/manifest.json"

python - "$OUT" "$@" <<'PY'
import json, sys
from pathlib import Path
from score_routes import attempts_by_route, chosen_attempt, route_outcome

out = Path(sys.argv[1])
seed = {entry["id"]: entry["seed"] for entry in json.loads((out / "manifest.json").read_text())}
attempts = attempts_by_route([Path(job) for job in sys.argv[2:]])
if stray := sorted(attempts.keys() - seed.keys()):
    sys.exit(f"{len(stray)} routes are not in f2d-r2, for example {stray[0]}")
chosen = {route: attempt for route, tried in sorted(attempts.items()) if (attempt := chosen_attempt(tried))}
wrong = [str(attempt) for route, attempt in chosen.items() if (ready := attempt / "readiness.json").is_file()
         and json.loads(ready.read_text())["config"]["route"]["seed"] != seed[route]]
if wrong:
    sys.exit(f"{len(wrong)} drives ran under the traffic seed of another config. Move them out of their job folder: {wrong}")
success = {route: route_outcome(attempt).get("success") for route, attempt in chosen.items()}  # None: scenario skipped
(out / "dirs.txt").write_text("".join(f"{chosen[route]}\n" for route in chosen if success[route] is not None))
(out / "routes.jsonl").write_text("".join(json.dumps({"id": route, "success": success[route]}) + "\n" for route in chosen))
PY

xargs -P 8 -n 20 python adapters/simlingo/export_activations.py --output "$OUT/shards" --manifest "$OUT/manifest.json" \
  < "$OUT/dirs.txt" > "$OUT/export.log"
python $METHODS/cache_pool.py "$OUT/shards" --window 50 --output "$OUT/cache-w50.npz"
python $METHODS/b3_behaviour.py "$OUT/cache-w50.npz" --output "$OUT/b3_behaviour.json"
python $METHODS/b3_infractions.py "$OUT/cache-w50.npz" --output "$OUT/b3_infraction.json"
python -c "import secrets; print(secrets.token_hex(16))" > "$OUT/caption-salt.txt"
python docs/research/experiments/f2d-unpooled/tfpp_frames.py "$OUT/shards" --salt-file "$OUT/caption-salt.txt" \
  --frames-out "$FRAMES" --mapping "$OUT/mapping.json"

python - "$OUT" <<'PY'
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
from route_ids import below_floor, missing_pairs

out = Path(sys.argv[1])
manifest = json.loads((out / "manifest.json").read_text())
role = {entry["id"]: entry["role"] for entry in manifest}
missing = missing_pairs()
driven_for_h29 = {entry["id"]: entry["seed"] for entry in manifest if entry["pair"] in missing}
success = {r["id"]: r["success"] for r in map(json.loads, (out / "routes.jsonl").read_text().splitlines())}
scored = {route for route, passed in success.items() if passed is not None}
failing = {route for route in scored if not success[route]}
no_valid_drive = role.keys() - success.keys()
mapping = json.loads((out / "mapping.json").read_text())["mapping"]
described = {m["route"]: m["frames"] for m in mapping.values()}
kind = {entry["id"]: (entry["practice_gaps"] or entry["neighbourhood_of"])[0] for entry in manifest}
last_frames = defaultdict(list)
for name, m in sorted(mapping.items()):  # the names are salted hashes, so this is the marker check's salted order
    last_frames[kind[m["route"]]].append(f"{name}/f{m['frames'] - 1}.png")
exported = {path.stem for path in (out / "shards").glob("*.json")}
by_role = lambda routes: Counter(role[route] for route in routes)
summary = {
    "planned": len(role), "scored": len(scored), "scored_by_role": by_role(scored),
    "failing": len(failing), "failing_by_role": by_role(failing), "below_the_floor": below_floor(manifest, scored),
    "round2_valid_drives": by_role(success.keys() - driven_for_h29.keys()),
    "round2_failing": by_role(failing - driven_for_h29.keys()),
    "failing_with_under_4_frames": sum(frames < 4 for frames in described.values()),
    "marker_check": sorted(frame for frames in last_frames.values() for frame in frames[:2]),
    "failing_without_frames": sorted(failing - described.keys()),
    "scored_without_activations": sorted(scored - exported), "scenario_skipped": sorted(success.keys() - scored),
    "round2_without_a_valid_drive": sorted(no_valid_drive - driven_for_h29.keys())}
for seed in sorted(set(driven_for_h29.values())):
    summary[f"rerun_seed_{seed}"] = sorted(route for route in no_valid_drive & driven_for_h29.keys()
                                           if driven_for_h29[route] == seed)
(out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
for name, value in summary.items():
    print(f"{name}: {len(value)} {' '.join(value)}" if isinstance(value, list) else f"{name}: {json.dumps(value)}")
PY
