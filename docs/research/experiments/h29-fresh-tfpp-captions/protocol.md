# H29: does the caption row beat behaviour on fresh TF++ drives?

Locked by 783bd31e (2026-12-24) and **amended on 2026-12-25, before any drive** (see "Amendment"). The commit that adds the
amendment is the lock. As far as this repository records, no drive on seeds 113 to 118 exists before it. Each number is recorded in the file named beside it, or
marked as an estimate.

**Read this first.** `not_shown` is the likely result if TF++'s lead shrinks on fresh drives as SimLingo's measured lead did:
from +0.038 on its test pool to +0.021 [-0.027, 0.062] in H28 (`results/h28/report.md`). `not_shown` would not show that the
lead is gone.

| True lead on fresh drives | Chance of `replicates` (estimate) |
|---|---|
| about +0.10, all of the test-pool lead | 0.82 to 0.93 |
| about +0.05, half of it | 0.14 to 0.42 |
| 0 to +0.03, little or none | 0.00 to 0.11 |

These chances come from made-up pools, built on TF++'s failure counts, whose caption groups are in size order as real ones are.
The real risk is that the true lead is smaller than the measured +0.103. If Chris shares TF++'s real
groups in time, gate 3 runs the check again on them.

## Amendment, 2026-12-25, before any drive

The first version reused closed-loop round 2's drives of 73 pairs on seeds 107 to 112, made by Chris's side, and drove only the
other 27 pairs. Now H29 drives all 100 pairs itself, on six seeds that this repository
records no other use of. We cannot see Chris's own folders, so the notice of gate 1 asks.

- **Why.** Jerry asked to go on and to spend more compute (2026-12-25), and the request to Chris of 2026-12-24 had no answer yet.
  TF++'s code and checkpoint are public, so Jerry's account can drive it alone.
- **What had been seen.** Nothing on seeds 113 to 118: this side has made no drive on them. On seeds 107 to 112, nothing beyond
  "What is known already". No captions, groups or scores had been made for H29.
- **What changed.** The pool's seeds, who drives, the lost-route rule (now one rule for all routes), the cost and the commands.
  Secondary 5 keeps its 73 pairs, now on the new seeds. `read.py` also names the new install among the differences from the test
  pool. Two gates are weaker:
  - **Chris's consent no longer comes before the drives.** The first version asked for a yes to using the round 2 drives, which are
    no longer used, and to reading results by failure type in private on round 2's test half. The second yes now comes before the
    export instead (gate 1).
  - **The power check no longer has to run.** It was a condition for any drive. It now runs only if Chris's files come in time
    (gate 3).
- **A public promise is changed with this.** The request to Chris on issue 9 said that nothing would be submitted until both Chris
  and Jerry had said yes. The drives now need only Jerry's yes, so Chris is told first, in the words of gate 1.
- **What did not change.** The rows, the scorer, the units, the limits, the words and their sentences.
- **What it improves.** Every drive is made for this test, on one GPU type, and no one has looked at any of them.
- The first version is not read as well. Its other 27 pairs stay undriven.

## Question

On fresh drives of TransFuser++ (TF++), does the caption row score above B3-behaviour, as it does on TF++'s test pool (seeds 101
to 106)?

- **Seed:** the number that sets the random traffic of a drive.
- **Pair:** one Fail2Drive route with an unseen situation (the generalisation route) and the same route without it (the base
  twin).
- **Caption row:** a language model describes the last frames before each failure, and the descriptions are grouped.
- **B3-behaviour:** the main rival. It groups the same failures by speed and logged infractions, with no pictures.
- **Unit:** a failure type that counts. At least 5 of its generalisation routes fail, at 1.5 times the base twins' rate or more.
- **Score:** for each unit, the best overlap with a row's first 1, 2, up to 10 groups, averaged; then the mean over units.

## Why

TF++'s test pool gave the caption row its largest lead on one model: +0.103 [0.033, 0.143]
(`docs/research/comparison-table.md`). H28 tested the lead on fresh SimLingo seeds only. The repo holds no caption score on
fresh TF++ drives.

## What is known already

- Chris's side drove 73 of the 100 pairs on seeds 107 to 112 for closed-loop round 2 and read the totals: 78 of 436
  generalisation routes and 54 of 437 base routes fail (`closed-loop-r2/VARIANTS.md`, rows 2 and 7). The limits below were set
  with these totals known. Those 132 failures were also described with another prompt (`DESCRIBE_SCENE` in
  `f2d-views-caption/api.py`) and grouped by scene, and public notes say what some groups hold
  (`results/closed-loop/r2/rfm-v1.md`, `rfm-v2.md`). H29 uses none of these drives.
- Base TF++ failed 354 of 405 drives of the 27 pairs' generalisation routes on seeds 301 to 315
  (`results/closed-loop/score-T.json`, arm A0), so most of their new drives are expected to fail.
- The test pool's outcomes and scores are read. The routes here are the same as the test pool's. Only the traffic seeds are
  fresh.
- H28's result on SimLingo is read (`not_shown`), and so are the post hoc checks on it.

## Pool

All 100 pairs on seeds 113 to 118: the 1,200 routes of `configs/rollout/f2d-h29.xml`, driven with `f2d-h29-tfpp-s113.yaml` to
`s118.yaml` and with frame saving on. The routes are the test pool's, and the configs match the test pool's in every policy and
simulator setting (`tests/test_h29_fresh_tfpp_captions.py` checks both). Six seeds is the test pool's own size. More seeds would
add little: on SimLingo the interval narrows far more slowly than the number of seeds grows, because the same 100 pairs are drawn
(`results/h21/d52-h28-seed-count/report.md`).

**The 27 and the 73 pairs.** Round 2 left out 27 pairs because TF++ failed there on seeds 101 to 106 and those failures fell in
the caption row's own three selected groups (`docs/prereg-closed-loop.md`, section 6). Their generalisation routes failed 143 of
162 times (`results/closed-loop/r2/power-early-30.json`). H29 drives both parts. Secondary 5 reads the other 73 alone.

**Lost routes.** A route counts by its first drive with a valid outcome. A route without one is driven once more. If it still has
none, it is lost. If that first drive skipped its scenario, the route is lost and is not driven again. Lost routes are not scored,
and the report gives their number.

**A full pool or no word.** `read.py` stops without a word if any seed has under 80% of its planned routes scored. The 27 pairs
(54 routes a seed) and the 73 pairs (146) are counted apart. Ordinary losses pass: H27b's worst seed kept 47 of these 54
(measured). If the cost cap or anything else stops the drives before that, H29 is reported as not completed. Then no caption is
made.

## Rows

| Item | Value |
|---|---|
| Frames | `f2d-unpooled/tfpp_frames.py`, unchanged: up to 4 images that the model saw, 1 s apart, ending at the failure step, or at the last step if the log has no failure time |
| Ids | One new salt for all 100 pairs. The mapping stays outside the frames folder and is never sent |
| Prompts and model | `DESCRIBE` and `GROUP` of `f2d-views-caption/api.py`, unchanged; `claude-opus-5-5`, effort medium |
| Route to the model | `claude -p` with no tools, exactly as in H28 (`h28-fresh-captions/caption.py`), because no API key is available. The system prompt is one neutral line. The command line itself adds the account's email and the machine details of an empty folder. **TF++'s test pool used the Batch API.** Nobody has measured what this change does to the score |
| Descriptions | Two rounds. Round 1 alone decides |
| Grouping | 6 runs per round. Groups are ranked by size, and equal sizes by name (`to_axes.py`, the frozen rule) |
| B3-behaviour, B3-infraction | `f2d-dev-simlingo/b3_behaviour.py` and `b3_infractions.py`, unchanged, fit again on this pool. B3-infraction groups by infraction type |

**Both rows are fit on the same failures:** every failing route of this pool, with no filter. The test pool differed. Its frames
came from a second drive, so the captions saw only the 230 failures of pairs that failed again. B3-behaviour was fit on the
whole first drive and then cut to the kept routes. There is one exception here. B3-behaviour still sees a failing route without
frames in the fit if its activations were saved, but no row is scored on it. `scored_without_activations` in `summary.json`
lists the routes that no row sees.

**Answers.** An answer that parses is never made again, whether it is a description or a grouping. A missing one, or a grouping
with no usable group, is sent until all are there. One exception: a grouping run is void if its log does not show that it was sent
the description of every failing route with frames. It was made too early, or its log was lost (step 4). Then all 6 runs are made
again, before any score is read. `read.py` stops on a void run, and unless there are 6 runs with groups.

**Routes in no group.** A described route that no run placed stays a failing route in no group. That counts against the caption
row, and the number of such routes is reported beside the word. In H28 no route of 315 was left out by all 6 runs, but one run
left out 15 (measured).

**Checks, as in H28 and `docs/prereg-views.md`:**
- **Grey frames:** both prompts run on flat grey frames before any real frame is sent, and the answers are kept.
- **Markers:** before captioning, the last frame of the first 2 failing routes per type, by salted id, is looked at for drawn
  route lines and trigger boxes. If any is found, nothing is dropped or made again. The word is read as planned, it is flagged
  wherever it is quoted, and the report gives the number of marked frames.
- **Type words:** the number of group names that match the frozen synonym list is reported. The names are not.

No activation rows are read here. The recordings are saved, so those rows can have their own plan later.

## The reading, fixed now

**Primary number:** caption minus B3-behaviour with H28's scorer. Units come from the test pool's rule, and Wall is left out as
it was there. The caption score is the median over the 6 grouping runs in every draw. The interval is the 95% percentile
interval of 2,000 draws of whole pairs, with draw seed 0.

| Word | When | How the fixed sentence ends |
|---|---|---|
| `replicates` | the lower end is above 0 | beats B3-behaviour again. |
| `reversed` | the upper end is below 0 | scores below B3-behaviour. |
| `not_shown` | the interval includes 0 | is not shown to beat B3-behaviour. |

Each sentence begins: "With fresh traffic seeds on 100 of the test pool's Fail2Drive pairs, and captions sent through `claude -p`
instead of the test pool's Batch API, TF++'s caption row". The fourth word is `untested`: "H29 is untested: too few units, failing
pairs or frames to read."

`untested` comes first. It applies in any of these cases:

- There are fewer than 2 primary units.
- Fewer than 4 different failing pairs stand behind the units. With 3 or fewer, the lower end cannot rise above 0.
- More than 20% of any unit's failing routes have no frames.

Units are chosen before any route is dropped for missing frames. The failing pairs are counted after the drop. The report gives
planned and scored routes beside the word.

**Published whatever the word is,** on the day of the read: the word, the primary number with its interval, the coverage, the
secondaries and the control if it ran, all without a type's name. H28's word and number stand beside H29's wherever H29 is quoted.

**Changes.** The lock is the commit that adds the amendment. Any later change to "Pool", "Rows", "The reading" or "Planned
secondaries" is listed here as a deviation, with its time and what had been seen by then, and the word under the locked rule is
still reported first. If a bug is fixed, the report shows the result with and without the fix. Adding an answer from Chris or gate
3's output is not a change.

**Added on 2026-12-28 at 01:06 PST, before any caption or score. None of it can change the word.** By then the totals of scored and
failing routes, the reasons for the crashes and the 29 marker frames had been seen, and nothing by type.

- **A second count.** `results/h29/recount.py` was written from these rules by an agent that had not opened the scorer. It runs once,
  after `read.py`, with its own 20,000 draws. The word stays `read.py`'s. If the two words differ, the report says that the interval
  ends too close to 0 for the number of draws.
- **Random groups.** `results/h29/random_groups.py` fills groups of the real sizes with random failing routes, 40 times, and counts how
  often the rule says `replicates`. A rehearsal on made-up drives, where neither row held a signal, gave that word 20 times out of 20.
  On H28's three pools it gave it 0 times out of 120.

  *Note added on 2026-12-28 at 04:32 PST, after the read. It changes no rule and no word.* The rehearsal's made-up drives had a flaw that pushed
  B3-behaviour below random groups, and H28's 0 of 120 was counted against the real B3-behaviour, which holds signal. So neither is the rule's rate
  of false alarms. On H29's own drives the rule gives `replicates` in 96 of 200 tries with no signal in either row, and in 160 of 200 with both
  real lists and random units. None of them reaches H29's lead (`results/h29/rehearsal-check/report.md`).
- **Emptied groups.** The plan did not say what happens to a group that loses all its routes in a cut. In the scorer the first one
  keeps its place and scores 0. The report gives the primary number under the other rule too.

**The drives stay closed.** Until the last array of step 2 has ended, nobody on this side exports, counts, captions or scores any
drive of seeds 113 to 118. Only the cost, the job states, the names of the saved frame files and the number of `result.json` files
are looked at, unopened. So a stop after seed 113 rests on cost alone.

## Planned secondaries, no bearing on the word

1. The test pool's own six units, held fixed. A unit with no failure here scores 0 for both rows.
2. The average over all orders of equal-size groups.
3. The best match among each row's first ten groups in any order.
4. Each unit left out in turn. If one omission takes an interval that excludes 0 to one that includes it, the report says so
   next to the result.
5. The 73 pairs alone, beside the test pool cut to the same 73 pairs. The groups are not made again for either. Units are picked
   again by the same rule on each cut pool, so the two lists can differ. Both print their number of units and failing pairs.
6. Caption minus B3-infraction.
7. The second round of descriptions. If its word differs, the report says that the reading depends on the descriptions. There is
   no third round.

**Control, if Chris shares the frames (descriptive).** The 230 test-pool failures are described again through `claude -p` and
rescored, before H29's word is known. This shows how far the +0.103 lead moves when the failures are described again by the new
route. Asking again also moves a lead: H28's second round, by the same route, moved its three leads by 0.002 to 0.011
(measured, `results/h28/`). So a shift of that size says nothing about the route. The control cannot change H29's word. If the
frames are not shared, the report says that this change is unmeasured.

## Gates

1. **Chris is told before the first array, and asked before the export.** The notice on issue 9 gives the seeds, the number of
   routes and the SU estimate. It says that the request of 2026-12-24 for the round 2 drives is withdrawn, that the drives start
   without the yes which that request promised to wait for, and it asks if anyone has driven seeds 113 to 118. The question about
   reading by failure type in private stays open. The scorer needs the types, so step 3 waits for Chris's yes, or for Jerry's own
   decision to go on without it. Either is quoted here.
   **Told:** the notice was posted on 2026-12-26 at 16:29 PST, before any array (https://github.com/Christopher-Vu/HondaResearchInstitute/issues/9#issuecomment-8107520809).
   **Decided without Chris's yes:** Chris had not answered by 2026-12-27 at 23:45 PST. Jerry was asked "May I score these drives by
   failure type, in private, without Chris's yes?" and answered "Yes, privately". The message with the question said that crashed drives
   are rerun, the failures are described, grouped and scored once by the fixed rules, only the overall result is published, and
   nothing from these drives is used for the retraining. The last drives were still running then, and no outcome had been opened.
2. **Jerry approves the Savio cost before the first array.** Jerry asked on 2026-12-25 to "burn more service units". The figure and
   the cap below were then put to Jerry, as "Start the 1,200 drives without Chris's yes, up to 2,300 SU, and post the corrected
   notice?" **Approved:** Jerry answered "Run it" on 2026-12-26, before any array. The message with the question said that this yes also covers the
   download of the checkpoint and the Python packages to Savio.
3. **The power check** (step 1) needs four small test-pool files from Chris. If they come before the first array, it runs and its
   output is committed. If the chance of `replicates` at the full test-pool lead is under 0.5, H29 stops and Jerry is asked. If they
   do not come, there is no check on TF++'s real groups, and Jerry decides on the table at the top.
   - **A `go on` is not evidence that the drives are worth their cost.** At a measured lead like TF++'s this gate almost always
     says it. It did so in all 26 made-up pools that measured +0.09 or more, although the true chance was under 0.5 in 6 of them
     and 0.14 in two (estimates).

**Kept apart from round 2.** Nothing that H29 produces reaches the closed-loop targets: not its captions, groups, scores or
counts by type, and not the outcomes of its drives. 65 of the pairs are in round 2's test half. Caption text, group names, single-route files and any
table by type stay off git until Chris agrees.

## Cost

SU is Savio's unit of cost. Every total here is an estimate, built from the recorded numbers named beside it.

- **Drives:** about 1,600 to 2,000 SU, with a cap of 2,300 SU. TF++'s test pool took 54.1 GPU-hours and about 1,590 SU for 1,200
  routes (`docs/STATUS.md`, 2026-11-10), and saving frames adds time that nobody has recorded. The real cost is read after seed 113.
  If six times that passes the cap, the other seeds wait for Jerry.
- **The allowance:** 165,023 of the shared 200,000 SU were used on 2026-12-19 (`docs/STATUS.md`, measured). Jerry's own cap of
  10,000 SU has about 243 left (estimate), so gate 2 also raises that cap.
- **Captions:** about 335 describing calls and 6 grouping calls per round, and 7 grey-frame calls, on the Claude plan. The
  control adds 236 calls.
- **Deadline:** the Savio allowance ends 2027-01-30 (`docs/steps/progress.yaml`).

## Commands, in the order they run

Run from the repo root. These files name single routes and hold captions, so they are never added to git. On the laptop they stay
outside the clone. On Savio the drives and their logs go under `results/savio/`, which git ignores, and the export and its log
under `$S`, outside the clone. Files that are committed to `results/h29/` need `git add -f`. On the laptop, set these first:

```bash
export PYTHONPATH=src; E=docs/research/experiments; P=/opt/miniconda3/bin/python; D=~/autoresearch-local/data/results/h29
```

**1. Power check (gate 3).** The four files are in Chris's `hri-tfpp/results/savio/`, copied here to `$D/ref`.

```bash
$P $E/h29-fresh-tfpp-captions/power.py --caption $D/ref/f2d-views/caption-d/axes.json \
  --behaviour $D/ref/f2d-heldout/tfpp/b3_behaviour.json --routes $D/ref/f2d-test-tfpp/routes.jsonl \
  --keep $D/ref/f2d-views/caption-d/routes.txt --output $D/power.json
```

Its first line should give the recorded +0.103 [0.033, 0.143]. If it does not, find the reason before going on. It is either a
wrong file, or the two scorers' different handling of B3-behaviour groups that become equal when the pool is cut (at most 0.015
on SimLingo stand-ins, estimate).

**2. Set up and drive on Savio, in Jerry's account.** First install TF++ next to the SimLingo setup. Its Python packages are the ones
Fail2Drive pins, and the checkpoint is the public one, whose hash every drive checks against its config. Only `model_0030_0.pth` is
fetched, because the agent loads every model file in the folder as one ensemble.

```bash
J=/global/scratch/users/imhaohao; cd $J/HondaResearchInstitute/.runtime
uv venv --python 3.10 tfpp-venv && uv pip install --python tfpp-venv/bin/python -r fail2drive-src/team_code/requirements.txt
tar -cf $J/tfpp-venv.tar -C tfpp-venv .
mkdir tfpp-ckpt && for F in config.json model_0030_0.pth; do curl -fL -o tfpp-ckpt/$F \
  https://huggingface.co/SimonGer/TFv5/resolve/3fd4f084437fe66e8a0212514d85a060e450742a/all_towns/$F; done
echo "d6fbdc28f7398354beadc7cf6765d866457c957f7b470c88ba206e73311a3b44  tfpp-ckpt/model_0030_0.pth" | sha256sum -c
(uv pip freeze --python tfpp-venv/bin/python; sha256sum tfpp-ckpt/*) > $J/tfpp-install.txt
[ -f $J/fail2drive_simulator.tar ] || gunzip -c $J/fail2drive_simulator.tar.gz > $J/fail2drive_simulator.tar
```

`tfpp-install.txt` is committed to `results/h29/`, because packages that are not pinned can differ from the test pool's install and
the drives check only the checkpoint's hash. The uncompressed simulator unpacks much faster, once in each of the 138 tasks
(`docs/STATUS.md`, "Two speed-ups").

Then work in a new clone at the lock commit that links that `.runtime`, because old clones hold files copied on top
(`docs/WHAT_BROKE.md`, 2026-12-05). The first `git` line must print the lock commit and nothing else.

```bash
git clone https://github.com/Christopher-Vu/HondaResearchInstitute.git $J/hri-h29 && cd $J/hri-h29 && git checkout <lock commit> \
  && ln -s $J/HondaResearchInstitute/.runtime .runtime
git rev-parse HEAD; git status --porcelain --untracked-files=no
```

The agent and the evaluator must import before any GPU is paid for:

```bash
F=$PWD/.runtime/fail2drive-src; WORK_DIR=$F SCENARIO_RUNNER_ROOT=$F/scenario_runner \
  PYTHONPATH=$F/team_code:adapters/simlingo:$F/leaderboard:$F/scenario_runner:.runtime/fail2drive-carla/PythonAPI/carla:adapters/tfpp \
  .runtime/tfpp-venv/bin/python -c 'import leaderboard.leaderboard_evaluator, tfpp_agent, torch; print(torch.__version__, torch.version.cuda)'
```

Before the first array, post the `heads-up` of gate 1. `HRI_UNPOOLED` must be unset, because 0 turns frame saving off.

```bash
SEED=113; SIM=$J/fail2drive_simulator.tar
ROUTE_IDS="$(.runtime/policy-venv/bin/python docs/research/experiments/h29-fresh-tfpp-captions/route_ids.py $SEED)" ROUNDS=3 \
  CARLA_LOCAL_TAR=$SIM CARLA_LOCAL_BUILD=fail2drive POLICY_VENV_LOCAL_TAR=$J/tfpp-venv.tar \
  bash scripts/submit.sh gpu_a40 --export=ALL --time=0-03:00:00 --output=results/savio/h29-%A_%a.out --array=0-0 \
  scripts/route_sample.sbatch configs/rollout/f2d-h29-tfpp-s$SEED.yaml 3
```

When task 0 of seed 113 ends, check that `capture/inputs` holds files, then send `--array=1-22`. The other seeds use `--array=0-22`
once seed 113's cost is known. Each seed has 200 routes: 23 tasks, 3 routes at a time, 3 rounds. Three at a time and not four,
because four TF++ routes sat at an A40 job's limit of main memory (`docs/WHAT_BROKE.md`, 2026-11-30). The 3 h limit is not measured
with frame saving on.

**3. Export, one CPU job after the last drive and after gate 1's second half, in the same clone with the same variables.** Pass every H29 job folder together.

```bash
S=$J/h29; mkdir -p $S
CMD="bash docs/research/experiments/h29-fresh-tfpp-captions/export.sh $S/pool $S/frames results/savio/<H29 job> [...]" \
  POLICY_VENV_LOCAL_TAR=$J/policy-venv.tar bash scripts/submit.sh cpu_node --export=ALL \
  --time=0-03:00:00 --output=$S/export-%j.out docs/research/experiments/f2d-dev-simlingo/cpu.sbatch
```

Then read `summary.json`, before any caption is made:

- **Lost routes:** `rerun_seed_<seed>` lists the ids to drive once more. Send one command per seed: step 2's command with
  that seed's config, `ROUTE_IDS="<ids>"` and `--array=0-<ceil(ids / 9) - 1>`. The seed comes from the config, not from the id,
  and the export stops if they differ. Then export again into new folders. Only the last export is captioned.
- **Full pool:** `below_the_floor` must be empty.

**4. Captions.** Copy `$S/pool` and `$S/frames` to `$D`. The first line lists the marker frames, which are in `$D/frames/h29/`. Look
at them first. Round 1 goes to `A=$D/a1`. Round 2 is the same in `$D/a2`, without the grey frames.

```bash
jq -r '.marker_check[]' $D/pool/summary.json
A=$D/a1
$P $E/h28-fresh-captions/caption.py blank $A
$P $E/f2d-views-caption/agents.py inputs $A blank
$P $E/h28-fresh-captions/caption.py group $A blank
$P $E/h28-fresh-captions/caption.py describe $D/frames $A h29      # rerun until it reports 0 failed
```

Only when no description is missing:

```bash
$P $E/f2d-views-caption/agents.py inputs $A h29
$P $E/h28-fresh-captions/caption.py group $A h29                   # rerun until it reports 0 failed
$P $E/f2d-views-caption/agents.py groups $A h29                    # a run with 0 modes: delete its group-<r>.json, group again
$P $E/f2d-views-caption/agents.py flags $A/h29/groups.json h29 --output $A/flags.json
$P $E/h25-caption-cluster/to_axes.py $A/h29/groups.json $D/pool/mapping.json --pool h29 --output $A/axes.json
```

**If `caption.py` stops midway,** for example because one call passed 1,800 s, its finished answers stay but the log of that pass is
lost. A grouping that finished in that pass is void: delete all six `group-<r>.json` files. Finished descriptions are kept. Then run
the stopped line again. The report says when this happened.

**5. Control, if the frames were shared.** Run step 4 on the test pool's frames, without the grey frames: `caption-frames/d`, pool
name `d`, `A=$D/c1`, with `$D/ref/f2d-views/caption-mapping-tfpp.json` as the mapping. Then run step 1 with
`--caption $D/c1/axes.json --reps 0 --output $D/control.json`.

**6. Hash what the read uses.** The files stay off git, so push their hashes and the call counts before `read.py` runs for the
first time. The files go public only if Chris later agrees.

```bash
mkdir -p results/h29
(cd $D && shasum -a 256 pool/*.json* [ac]?/axes.json [ac]?/*/groups.json [ac]?/*-records/*.json
 jq -r '.requests | "\(map(.attempts | length) | add) calls, \(map(select(.ok)) | length) answers, \(map(.id) | unique | length) ids  \(input_filename)"' \
  [ac]?/*-records/*.json
 for L in [ac]?/*-records; do F=${L%-records}
  echo "$(ls $F | grep -c '^[0-9a-f]*[.]json') description files, $(ls $F | grep -c '^group-[0-9]') grouping files  $F"; done) \
  > results/h29/inputs.txt
```

- **More answers than ids:** an answer was made again. Only a grouping with no usable group, or a void one, allows that.
- **More files than ids:** a step stopped midway, and its calls left no record. The report gives that number.
- The list cannot show an answer that was deleted without a record, or a whole folder that was deleted before the list was made.

**7. Read.** `read.json` names no type and no route. It is committed to `results/h29/` the same day.

```bash
$P $E/h29-fresh-tfpp-captions/read.py --pool $D/pool --caption $D/a1/axes.json --second $D/a2/axes.json --output $D/read.json
```

Then run it again with `--per-type --output $D/read-by-type.json`. That file stays off git until Chris agrees to publish it.

## What this cannot show

- `replicates` would not cover other models, new routes, or a lead over the infraction log. The caption row says nothing about
  the driving model's insides.
- The frames show the inserted object that defines each Fail2Drive type, so a win can mean that the describer named the object.
- `not_shown` would not mean that captions are no better, that the lead shrank, or that the test-pool lead was luck.
- If the lead differs from +0.103, H29 cannot say why. The seeds, the shared fit, the
  installed packages and the route to the model all changed. The control checks only the last one, together with the chance of asking again.
- Different words in H28 and H29 would not show that TF++ and SimLingo differ.
- The interval holds the groups, units and descriptions fixed. The study's own check found that no interval method is calibrated
  at 100 pairs when the rows are fit again (`docs/JOURNAL.md`, `results/h21/paired-gap-double-bootstrap/`).
- The test pool was driven in Chris's account with another install of TF++. This install has the same pinned packages, but packages that
  are not pinned can differ.

## Who does what

| Who | What |
|---|---|
| Jerry | Gate 2, the Savio login, and the go-ahead for the notice to Chris. Decides if gate 3 or the cost stops H29, and whether to export if Chris has not answered |
| Jerry's agent | All steps, and the report |
| Chris | A yes or no to reading by failure type in private, before the export. Optional: step 1's four files and, for the control, `caption-frames/d` and `caption-mapping-tfpp.json`. Later, whether a table by type may be published |
