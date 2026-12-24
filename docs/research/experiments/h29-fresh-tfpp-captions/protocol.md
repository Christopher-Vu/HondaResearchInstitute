# H29: does the caption row beat behaviour on fresh TF++ drives?

Locked by the commit that adds this file, before the 27 missing pairs are driven on seeds 107 to 112. As far as this repository
records, no failure on these seeds has been described with the caption row's prompts. Each number is recorded in the file named
beside it, or marked as an estimate.

**Read this first.** `not_shown` is the likely result if TF++'s lead shrinks on fresh drives as SimLingo's measured lead did:
from +0.038 on its test pool to +0.021 [-0.027, 0.062] in H28 (`results/h28/report.md`). `not_shown` would not show that the
lead is gone.

| True lead on fresh drives | Chance of `replicates` (estimate) |
|---|---|
| about +0.10, all of the test-pool lead | 0.82 to 0.93 |
| about +0.05, half of it | 0.14 to 0.42 |
| 0 to +0.03, little or none | 0.00 to 0.11 |

These chances come from made-up pools, built on TF++'s failure counts, whose caption groups are in size order as real ones are.
The real risk is that the true lead is smaller than the measured +0.103. Gate 3 runs the check again on TF++'s real groups.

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
  with these totals known.
- The same model has already described all 132 failures with another prompt. It asks for the scene and, in one sentence, what
  the driving AI did wrong (`DESCRIBE_SCENE` in `f2d-views-caption/api.py`). Only the scene part was grouped, together with the
  230 test-pool failures (row 5). Speed, distances and infractions were summarised per group (row 8). Public notes say what
  some groups hold (`results/closed-loop/r2/rfm-v1.md`, `rfm-v2.md`).
- Base TF++ failed 354 of 405 drives of the 27 pairs' generalisation routes on seeds 301 to 315
  (`results/closed-loop/score-T.json`, arm A0), so most of their new drives are expected to fail.
- The test pool's outcomes and scores are read. The routes here are the same as the test pool's. Only the traffic seeds are
  fresh.
- We found no record of a caption score, a B3-behaviour score or a count by type on these seeds. We cannot see Chris's own
  folders, and `CONFLICTS.md` C53 plans behaviour clusters and round 1's caption groups as extra arms. We ask him, for a yes or
  no only, whether anyone has scored any of these. If the answer is yes, H29 still runs unchanged, and the report adds right
  after the result sentence that Chris's side had already scored those rows on the 73 pairs.

## Pool

All 100 pairs on seeds 107 to 112: the 1,200 routes of `configs/rollout/f2d-r2.xml`. 73 pairs (876 routes) are driven. The 27
missing pairs (324 routes) are driven for H29 with the existing configs `f2d-r2-tfpp-s107.yaml` to `s112.yaml`, with frame
saving on. These configs match the test pool's in every policy and simulator setting.

**Why all 100.** The 27 pairs were left out because TF++ failed there on seeds 101 to 106 and those failures fell in the caption
row's own three selected groups (`docs/prereg-closed-loop.md`, section 6). Their generalisation routes failed 143 of 162 times
(`results/closed-loop/r2/power-early-30.json`). So the 73 pairs alone are a selected pool with few failures.

**Lost routes.** A route counts by its first drive with a valid outcome, among the drives with frame saving on.
- An H29 route without one is driven once more. If it still has none, it is lost.
- If that first drive skipped its scenario, the route is lost and is not driven again.
- Round 2's 3 lost routes are not driven again. Lost routes are not scored, and the report gives their number.

**A full pool or no word.** `read.py` stops without a word if any seed has under 80% of its planned routes scored. The 27 pairs
(54 routes a seed) and the 73 pairs (146) are counted apart. Ordinary losses pass: H27b's worst seed kept 47 of these 54
(measured). If the cost cap or anything else stops the drives before that, H29 is reported as not completed. Then no caption is
made, and the 73 pairs are not read alone.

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

**Changes.** The lock is the commit that adds this file. Any later change to "Pool", "Rows", "The reading" or "Planned
secondaries" is listed here as a deviation, with its time and what had been seen by then, and the word under the locked rule is
still reported first. If a bug is fixed, the report shows the result with and without the fix. Adding Chris's answers and gate
3's output is not a change.

**The drives stay closed.** Until the last array of step 2 has ended, nobody on this side exports, counts, captions or scores any
drive of seeds 107 to 112, round 2's or H29's own. Of round 2's drives, only file names, job ids and access are checked. Of
H29's, only the cost, the job states, the names of the saved frame files and the number of `result.json` files, unopened. So a
stop after seed 107 rests on cost alone.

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

## Gates, all before any drive

1. **Chris agrees in his own words** that:
   - (a) H29 may use his round 2 drives, or he runs the export himself, and the results without a type's name are published
     whatever the word is;
   - (b) H29 may read results by failure type in private, on the 65 pairs of round 2's test half too;
   - and he confirms that the files still exist.

   His answer is quoted and linked here before the first drive. Publishing a table by type is a third permission (c). It can come
   later, and nothing here waits for it.
2. **Jerry approves the Savio cost** below.
3. **The power check** runs on TF++'s real test-pool groups (step 1). If the chance of `replicates` at the full test-pool lead
   is under 0.5, H29 stops and Jerry is asked.
   - If the borrowed groups cannot reach the full lead, `power.py` says so and reads the chance at the smaller lead.
   - **A `go on` is not evidence that the drives are worth their cost.** At a measured lead like TF++'s this gate almost always
     says it. It did so in all 26 made-up pools that measured +0.09 or more, although the true chance was under 0.5 in 6 of them
     and 0.14 in two (estimates). Jerry should also weigh the chance that `power.py` prints at half the lead. A very low
     reading is not proof either: in 2 of the 15 pools that read under 0.2, the true chance was above 0.6.
   - What `power.py` prints, and any decision by Jerry to go on after a stop, are committed before the first drive.

**Kept apart from round 2.** Nothing that H29 produces reaches the closed-loop targets: not its captions, groups, scores or
counts by type, and not the outcomes of the 27 newly driven pairs. Round 2's own earlier use of its 73-pair drives is not
affected. Caption text, group names, single-route files and any table by type for the 65 pairs stay off git until Chris agrees.

## Cost

SU is Savio's unit of cost. Every total here is an estimate, built from the recorded numbers named beside it.

- **Drives:** about 590 SU and 20 GPU-hours, with a cap of 850 SU. TF++'s test pool took about 1,590 SU for 1,200 routes
  (`docs/STATUS.md`, 2026-11-10), and the 27 pairs took about 1.37 times the mean time on SimLingo. The real cost is read after
  seed 107. If it points past the cap, the other seeds wait for Jerry.
- **Jerry's own cap:** about 243 of 10,000 SU are left, so gate 2 needs a higher cap. Spend was 7,307 before H27
  (`docs/STATUS.md`), then about 1,650 for H27 and 800 for H27b (estimates in `docs/STATUS.md` and H27b's protocol).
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

**2. Drive, one array per seed, 107 to 112.** Before the first array, post a `heads-up` on issue 9 with the seeds, the number of
routes and the SU estimate. `HRI_UNPOOLED` must be unset, because 0 turns frame saving off.

Work on Savio in a new clone at the lock commit that links the account's existing `.runtime`. The old clones were last recorded at
old commits with newer files copied on top (`docs/WHAT_BROKE.md`, 2026-12-05, and H27b's protocol). There, `commit.txt` could
name the wrong code.

- **Choice A:** Chris's account, with the `.runtime` of his `hri-tfpp`, which holds the TF++ setup. The export goes to the one
  folder of his that Jerry's account can read.
- **Choice B:** Jerry's account, with its own `.runtime`, which already holds Fail2Drive's source, and a link to Chris's
  checkpoint.

```bash
R=/global/scratch/users/christophervu; J=/global/scratch/users/imhaohao
# then one of these two lines, A or B
N=$R/hri-h29; OLD=$R/hri-tfpp; SIM=$OLD/.runtime/downloads/fail2drive_simulator.tar; S=$R/share-imhaohao/h29
N=$J/hri-h29; OLD=$J/HondaResearchInstitute; SIM=$J/fail2drive_simulator.tar.gz; S=$J/h29
git clone https://github.com/Christopher-Vu/HondaResearchInstitute.git $N && cd $N && git checkout <lock commit> \
  && ln -s $OLD/.runtime .runtime
ln -s $R/hri-tfpp/.runtime/tfpp-ckpt .runtime/tfpp-ckpt     # choice B only
```

Before any array, check the clone and what the account borrows. The first line must print the lock commit and nothing else. The
others must print two Python versions and no error. The last one opens every file of round 2's job folders.

```bash
git rev-parse HEAD; git status --porcelain --untracked-files=no
head -c 1 $SIM .runtime/tfpp-ckpt/model_0030_0.pth > /dev/null
for V in $R/tfpp-venv.tar $J/policy-venv.tar; do     # the Python inside can be a link to a folder that is closed to this account
  T=$(mktemp -d); tar -xf $V -C $T --wildcards '*bin/python*' && $T/bin/python -V; done
find $R/hri-tfpp/results/savio/{<round 2 job>,[...]} -type f -exec head -c 1 {} + > /dev/null
```

```bash
SEED=107
ROUTE_IDS="$(.runtime/policy-venv/bin/python docs/research/experiments/h29-fresh-tfpp-captions/route_ids.py $SEED)" ROUNDS=3 \
  CARLA_LOCAL_TAR=$SIM CARLA_LOCAL_BUILD=fail2drive POLICY_VENV_LOCAL_TAR=$R/tfpp-venv.tar \
  bash scripts/submit.sh gpu_a40 --export=ALL --time=0-03:00:00 --output=results/savio/h29-%A_%a.out --array=0-0 \
  scripts/route_sample.sbatch configs/rollout/f2d-r2-tfpp-s$SEED.yaml 3
```

When task 0 of seed 107 ends, check that `capture/inputs` holds files, then send `--array=1-5`. The other seeds use
`--array=0-5`. Each seed has 54 routes: 6 tasks, 3 routes at a time, 3 rounds. The packing and the 3 h limit are not measured
with frame saving on.

**3. Export, one CPU job after the last drive, in the same clone with the same variables.** Pass three sets of job folders
together: round 2's ten generalisation jobs (line 11 of `closed-loop-r2/export_discovery.sh`), its base-route jobs (Chris names
them) and H29's own. Do not pass `results/savio/r2-nocapture`, whose drives saved no frames. The first line lets Jerry's account
read all that is made in `$S` later. Under choice A, Jerry's account opens `test.txt` before the job is sent.

```bash
mkdir -p $S && setfacl -R -m u:imhaohao:rX,d:u:imhaohao:rX $S && echo ok > $S/test.txt
CMD="bash docs/research/experiments/h29-fresh-tfpp-captions/export.sh $S/pool $S/frames \
  $R/hri-tfpp/results/savio/<round 2 job> [...] results/savio/<H29 job> [...]" \
  POLICY_VENV_LOCAL_TAR=$J/policy-venv.tar bash scripts/submit.sh cpu_node --export=ALL \
  --time=0-03:00:00 --output=$S/export-%j.out docs/research/experiments/f2d-dev-simlingo/cpu.sbatch
```

Then read `summary.json`, before any caption is made:

- **Lost H29 routes:** `rerun_seed_<seed>` lists the ids to drive once more. Send one command per seed: step 2's command with
  that seed's config, `ROUTE_IDS="<ids>"` and `--array=0-<ceil(ids / 9) - 1>`. The seed comes from the config, not from the id,
  and the export stops if they differ. Then export again into new folders. Only the last export is captioned.
- **Round 2's folders:** `round2_valid_drives` must be 436 generalisation (`pilot_slice`) and 437 base routes
  (`pilot_neighbourhood`), and `round2_failing` 78 and 54. If not, find the missing folder or explain the difference.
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

Under permission (b), run it again with `--per-type --output $D/read-by-type.json`. That file stays off git without (c).

## What this cannot show

- `replicates` would not cover other models, new routes, or a lead over the infraction log. The caption row says nothing about
  the driving model's insides.
- The frames show the inserted object that defines each Fail2Drive type, so a win can mean that the describer named the object.
- `not_shown` would not mean that captions are no better, that the lead shrank, or that the test-pool lead was luck.
- If the lead differs from +0.103, H29 cannot say why. The seeds, the shared fit and the route to the model all changed. The
  control checks only the last one, together with the chance of asking again.
- Different words in H28 and H29 would not show that TF++ and SimLingo differ.
- The interval holds the groups, units and descriptions fixed. The study's own check found that no interval method is calibrated
  at 100 pairs when the rows are fit again (`docs/JOURNAL.md`, `results/h21/paired-gap-double-bootstrap/`).
- The 73 pairs ran on two GPU types, V100 and A40 (`docs/STATUS.md`, 2026-12-11). The 27 pairs run later, on A40.

## Who does what

| Who | What |
|---|---|
| Chris | Gate 1, and choice A or B: whose account runs steps 2 and 3. Choice B needs read access to round 2's job folders, `tfpp-venv.tar`, the Python that it links to, and `.runtime/tfpp-ckpt` |
| Chris's agent | Names the base-route job ids. Shares step 1's four files and, for the control, `caption-frames/d` and `caption-mapping-tfpp.json` |
| Jerry | Gate 2. Approves the request to Chris before it is posted. Decides if gate 3 stops H29, and how long to wait for Chris |
| Jerry's agent | Steps 1 and 4 to 7 on the laptop, and the report. Steps 2 and 3 under choice B |
