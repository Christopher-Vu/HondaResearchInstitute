# Independent rescore of the final comparison table: scorer ready, SimLingo checked

Laptop worker 20261128-170635-1703, 2026-11-28. Scorer: `score_views.py` (this folder). Tests:
`tests/test_rescore_views.py` (10 passed).

## Independence

`score_views.py` was written from `docs/prereg-views.md` (including its record after the tag), the unpooled
protocol's rules text (`f2d-unpooled/protocol.md`, "Units and metrics"), `docs/prereg-fail2drive.md` A1 and A2,
and reaudit N1. Its structure started from `results/h21/repro/score_repro.py`. **`view_score.py`, `units_rule.py`
and `tests/test_view_score.py` were not opened.** I did read three pipeline scripts to learn file names and
unit-set wiring: `f2d-views-caption/score_simlingo.sh`, `f2d-unpooled/uniad_read.sh` and `uniad_caption.sh`. They
show `view_score.py`'s command-line flags but none of its internals. They fixed three inputs that the prereg does
not state:

- SimLingo's named gaps are PedestriansOnRoad, FullyBlocked and BadParking. TF++'s named gaps are PedestriansOnRoad
  and FullyBlocked. UniAD's named gaps are the types marked `"class": "gap"` in the read's `classes.txt`.
- "All rule units" means the rule units plus the named gaps. On every model here the named gaps already pass the
  rule, so this choice does not change any number.
- B7-pool axes are `emit_directives.py` files (`B7_pool@<dictionary>@<variant>.json`). Each axis is its
  supporting episodes.

## What the scorer does

| Rule | Implementation |
|---|---|
| Scored routes | Manifest entries whose `routes.jsonl` record has `success`. `--keep MODEL=ids.txt` limits a model to the listed routes (the caption coverage). |
| Unit admission | At least 5 failing slice routes, and `2*fail_slice*n_twin >= 3*fail_twin*n_slice`, in integers. A type with no scored twin is not admitted. Types exactly on the ratio edge or exactly at 5 failing are listed (`ratio_edge`, `count_edge`). |
| Unit sets | all = rule units plus named gaps; primary = all minus Wall; named = the named gaps. |
| Distinct axes | An axis whose route set equals an earlier one is dropped, then the first 10 are kept. Axis members outside the scored routes are ignored. |
| Metric | Per unit, the running best Jaccard over the first k distinct axes, averaged over k = 1..10. With fewer than 10 axes, the last best value carries forward. Top-10 is the k = 10 term. A row's score is the fixed mean over all units of all models given. `jaccard(empty, empty) = 0`. |
| Caption row | Per model and per draw, the median over that model's own runs of the run's mean over the model's units. Pooled, this is the unit-weighted mean of those medians (N1). |
| Bootstrap | 2,000 draws over Fail2Drive pairs (`pair` with `-sNN` stripped), drawn jointly across models. A pair drawn n times weights its routes by n. The interval is the 2.5 and 97.5 percentiles of row minus rival. |

Hand checks in `tests/test_rescore_views.py` cover:

- empty-empty Jaccard is 0;
- the rank average worked by hand;
- a duplicate axis is dropped before ranking, and only 10 distinct axes count;
- the 1.5x edge: 6/10 against 4/10 is admitted, though `0.6 >= 1.5*0.4` is False in floats;
- the 5-failing edge, and a type with no twins;
- weighted Jaccard with a pair drawn twice;
- an end-to-end pool where seed-tagged pairs merge, with exact scores and contrast;
- the caption median over runs, unit-weighted across two models;
- a row's per-unit numbers two ways: `per_unit` is the median over runs on each unit, and `per_unit_table_run` is
  the one run the comparison table prints (the lower middle by unit mean, as in `view_score.py`). A hand pool shows
  they can differ and that the second need not average to the score;
- `--keep`, and reading directive files.

## Checks on data here

### SimLingo test pool, from `results/savio/f2d-test-simlingo/`

| Cell | Recorded | Rescored | Difference |
|---|---|---|---|
| Coverage, routes | 1,185 | 1,185 | 0 |
| Coverage, failing | 357 | 357 | 0 |
| Primary units | 7 | 7 | 0 |
| B3-infraction, primary, rank-averaged | 0.147 | 0.1474 | +0.0004 |

- `routes.jsonl` has 1,188 lines. The 3 without an outcome are 10301059, 10401059 and 10400059, all
  `scenario_skipped`, so 1,185 are scored. This also matches `b4-split.json` (`rollouts_with_states` 1,185).
- The rule admits BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestrianOtherBlocker,
  PedestriansOnRoad, RightConstruction and Wall. Without Wall, these are the 7 primary units the table's per-unit
  row lists. No type sits on the 1.5x edge. RightOfWay sits on the count edge at exactly 5 failing, and its ratio
  (0.74) fails anyway.
- Also computed, with no recorded absolute value to compare against: B3-infraction is 0.1544 on all rule units
  (8 units) and 0.1611 on the named gaps (3). Its per-unit scores on the primary units are 0.134, 0.294, 0.062,
  0.074, 0.077, 0.287 and 0.103, in the order above.
- **B3-infraction axes** come from the project's `f2d-dev-simlingo/b3_infractions.py`, run unchanged. It reads a
  `cache.npz`, so I gave it a small npz holding only `route_id` and `meta` (`success`, `infractions`), copied from
  `routes.jsonl`. On the H21 pool, where both exist, the cache's `meta` matches `routes.jsonl` on 200 of 200 routes
  (measured), so this input is equivalent. The resulting file is `simlingo/b3_infraction.json`, with 8 axes.

### H21b cross-check against the earlier independent scorer

On the three-seed H21b pool, the top-10 term matches `results/h21/repro/scores.json` to 6 decimals for all five
methods: m23 0.394647, m40 0.310193, j09 0.298300, B3-behaviour 0.152278 and B3-infraction 0.286869. Both scorers
resample the same 100 pairs. The output is `h21b-check/score-seed{0,1,2}.json`.

**Bootstrap noise.** Between bootstrap seeds 0, 1 and 2, interval ends moved by up to 0.010 (m23 minus
B3-behaviour, upper end 0.340, 0.338, 0.330). My random draws differ from the project's. So rescored intervals can
be held only to about ±0.01, not to the 0.002 bar. That bar applies to point values (scores and deltas), which
have no Monte Carlo noise.

## Not checked, and why

- **SimLingo B3-behaviour (0.131) and the +0.016 difference.** B3-behaviour clusters per-step logged state (ego
  speed and its derivatives over the approach window), and only `routes.jsonl` and `b4-split.json` are local.
  Either of these would make the check possible:
  - the axes file `hri-tfpp/results/savio/f2d-dev/simlingo/sprint/a3/b3_behaviour.json`, the row `uniad_read.sh`
    scores;
  - the SimLingo test-pool cache that `b3_behaviour.py` reads (`f2d-dev/simlingo` sprint cache, 1,185 routes).
- **Every other SimLingo row** (caption, `query-mean`, `img-mean`, m23, m40, B7-pool). Their axes are not here.
- **All UniAD and pooled cells.** The files have not arrived.
- **Best new view re-selected per draw.** It is not implemented, because the task did not ask for it and the
  prereg does not count it as a row.

## Gap in the issue-9 copy request (for the orchestrator)

The pooled columns need SimLingo's and TF++'s rival and finalist axes. `uniad_read.sh` reads them from `$REF`, and
the 2026-11-28T03:00Z request does not list them:

- SimLingo:
  - `f2d-dev/simlingo/sprint/a3/b3_behaviour.json`
  - `sprint/b3_infraction.json`
  - `sprint/batch4/m23.json`
  - `sprint/batch4/pools/m40.json`
  - `v1/plain/directives-ms20/B7_pool@L10_k64_s0@*.json`
  - `f2d-unpooled/simlingo-score/rows/llm10-mean.json` (`img-mean`)
- TF++:
  - `f2d-heldout/tfpp/{b3_behaviour,b3_infraction,m23,m40}.json`
  - `b7/directives-ms20/B7_pool@L2_k18_s0@*.json`
- Routes: `f2d-test-tfpp/routes.jsonl`

Without these, the scorer can rescore only the three UniAD columns and the pooled caption cells' caption side. I
have not posted this, as instructed.

## Commands for the final table

Set these variables first:

```bash
F=results/savio/f2d-views-final
U=$F/uniad-test-final-20261122-1744
X=$F/ref
```

`X` is wherever the copy that the previous section asks for lands.

Confirm these points before running:

- The paths below follow `uniad_read.sh` and `uniad_caption.sh`. Check them with `ls` once the copy lands.
- `NAMED_U` is the comma-joined `class: gap` types in `$U/classes.txt`. The table says PedestriansOnRoad and Wall.
- `$U/sites.txt` names the B7 layer.
- If a B7 glob matches more than one variant, the cell is ambiguous. Stop and ask.

Every command prints the primary, all-rule and named sets. One command covers three columns.

**UniAD primary, UniAD all rule, UniAD named.** All rows, caption included, run on the caption routes, which are
every passing route plus every failing route with frames (837 of 837):

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rescore-final/score_views.py \
  --model uniad $U/manifest.json $U/merge/routes.jsonl --keep uniad=$U/caption/routes-uniad.txt \
  --named uniad=$NAMED_U \
  --row caption uniad=$U/caption/axes.json \
  --row B3_behaviour uniad=$U/rows/b3_behaviour.json --row B3_infraction uniad=$U/rows/b3_infraction.json \
  --row B7_pool uniad=$(ls $U/rows/b7/directives-ms20/B7_pool@*.json) \
  --row m23 uniad=$U/rows/m23.json --row m40 uniad=$U/rows/m40.json \
  --row img-mean uniad=$U/rows/img-mean.json --row query-mean uniad=$U/rows/query-mean.json \
  --output results/h21/rescore-final/uniad/score.json
```

**Pooled primary, Pooled all rule, Pooled named: every row except caption.** This runs on the full pools
(`uniad_read.sh` step 4):

```bash
M=configs/rollout/f2d-test-simlingo.manifest.json
POOL="--model simlingo $M results/savio/f2d-test-simlingo/routes.jsonl --model tfpp $M $X/f2d-test-tfpp/routes.jsonl
  --model uniad $U/manifest.json $U/merge/routes.jsonl
  --named simlingo=F2D_PedestriansOnRoad,F2D_FullyBlocked,F2D_BadParking
  --named tfpp=F2D_PedestriansOnRoad,F2D_FullyBlocked --named uniad=$NAMED_U"
SL=$X/f2d-dev/simlingo; TF=$X/f2d-heldout/tfpp; R=$U/rows
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rescore-final/score_views.py $POOL \
  --row B3_behaviour simlingo=$SL/sprint/a3/b3_behaviour.json tfpp=$TF/b3_behaviour.json uniad=$R/b3_behaviour.json \
  --row B3_infraction simlingo=$SL/sprint/b3_infraction.json tfpp=$TF/b3_infraction.json uniad=$R/b3_infraction.json \
  --row B7_pool simlingo=$(ls $SL/v1/plain/directives-ms20/B7_pool@L10_k64_s0@*.json) \
     tfpp=$(ls $TF/b7/directives-ms20/B7_pool@L2_k18_s0@*.json) uniad=$(ls $R/b7/directives-ms20/B7_pool@*.json) \
  --row m23 simlingo=$SL/sprint/batch4/m23.json tfpp=$TF/m23.json uniad=$R/m23.json \
  --row m40 simlingo=$SL/sprint/batch4/pools/m40.json tfpp=$TF/m40.json uniad=$R/m40.json \
  --row img-mean simlingo=$X/f2d-unpooled/simlingo-score/rows/llm10-mean.json tfpp=$F/tfpp/img-mean.json uniad=$R/img-mean.json \
  --row query-mean simlingo=$F/simlingo/query-mean.json tfpp=$F/tfpp/query-mean-alljoin.json uniad=$R/query-mean.json \
  --output results/h21/rescore-final/pooled/score.json
```

**Pooled caption cells, all three columns.** The caption row and B3-behaviour run on TF++'s reproduced-pair routes:

```bash
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/rescore-final/score_views.py $POOL \
  --keep tfpp=$F/caption-d/routes.txt --keep uniad=$U/caption/routes-uniad.txt \
  --row caption simlingo=$F/caption-c/axes.json tfpp=$F/caption-d/axes.json uniad=$U/caption/axes.json \
  --row B3_behaviour simlingo=$SL/sprint/a3/b3_behaviour.json tfpp=$TF/b3_behaviour.json uniad=$R/b3_behaviour.json \
  --output results/h21/rescore-final/pooled/score-caption.json
```

Check `--keep tfpp`'s coverage against the table's TF++ coverage of 1,071 routes, 230 failing. `--keep` holds
exactly the listed routes. If `caption-d/routes.txt` lists only failing routes, TF++'s passing routes would drop
out, and the coverage will show it. This is reaudit's open question about that file.

Read each cell as `unit_sets.<primary|all_rule|named>.rows.<row>.minus_B3_behaviour` (delta and interval). The
B3-behaviour score row is `rows.B3_behaviour.rank_averaged`.

## Commands run

```bash
P=/opt/miniconda3/bin/python; O=results/h21/rescore-final; A=results/h21/h21b/axes
# B3-infraction axes from routes.jsonl via the project's b3_infractions.py
S=$TMPDIR/rescore; mkdir -p $S
$P - <<EOF
import json, numpy as np
rs=[json.loads(l) for l in open('results/savio/f2d-test-simlingo/routes.jsonl')]
rs=[r for r in rs if 'success' in r]
np.savez('$S/outcomes.npz', route_id=np.array([r['id'] for r in rs]),
         meta=np.array([json.dumps({'success': r['success'], 'infractions': r['infractions']}) for r in rs]))
EOF
PYTHONPATH=src $P docs/research/experiments/f2d-dev-simlingo/b3_infractions.py $TMPDIR/rescore/outcomes.npz \
  --output $O/simlingo/b3_infraction.json
$P $O/score_views.py --model simlingo configs/rollout/f2d-test-simlingo.manifest.json \
  results/savio/f2d-test-simlingo/routes.jsonl --named simlingo=F2D_PedestriansOnRoad,F2D_FullyBlocked,F2D_BadParking \
  --row B3_infraction simlingo=$O/simlingo/b3_infraction.json --output $O/simlingo/score.json
for seed in 0 1 2; do $P $O/score_views.py --model h21b results/h21/h21b/manifest.json results/h21/h21b/routes.jsonl \
  --named h21b=F2D_CustomObstacles,F2D_Wall,F2D_PedestriansOnRoad --seed $seed --row m23 h21b=$A/m23.json \
  --row m40 h21b=$A/m40.json --row j09 h21b=$A/j09.json --row B3_behaviour h21b=$A/b3_behaviour.json \
  --row B3_infraction h21b=$A/b3_infraction.json --output $O/h21b-check/score-seed$seed.json; done
PYTHONPATH=src $P -m pytest -q tests/test_rescore_views.py
ruff check $O/score_views.py tests/test_rescore_views.py
```
