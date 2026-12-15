# Failure-type null on SimLingo's test pool: blocked, the rows' axes are not on this laptop (report)

Written 2026-12-14 by laptop worker 20261214-221500-d24 (task D24, backlog item 4, robustness). Nothing was computed.
No protocol was committed, because the check cannot run here: writing one now would be a stub for a blocked step.

## Answer

**Not feasible on this laptop.** Round 27 (`results/h21/review-20261214-r27.md`, open items) suggested running D20's
and D22's crash-type null on SimLingo's test pool, to see whether the caption row's lead over B3-behaviour (Finding 1,
`docs/mock-paper/neurips/main.tex:484-489`; SimLingo primary +0.038 [0.006, 0.077],
`docs/research/comparison-table.md`, primary-units table) is also crash type. That needs the caption row's stored
axes and B3-behaviour's stored axes on that pool. Neither is on this machine. The pool's routes, labels and
infraction records are here, and none of them is under `gaps/sealed/`, so the sealed-key stop rule does not apply.
The blocker is missing files, not sealed keys.

## What exists, and where (paths checked 2026-12-14)

| Input | Path | State |
|---|---|---|
| Route outcomes and infraction records | `results/savio/f2d-test-simlingo/routes.jsonl` (link to `~/autoresearch-local/data/results/savio/f2d-test-simlingo/`) | Present. 1,188 lines; 3 without an outcome (10301059, 10401059, 10400059, all `scenario_skipped`); 1,185 scored, 357 failing, and every failing route has at least one `infractions` key with a count above 0. Matches the table's 1,185 / 357. |
| Labels (gap types), roles, pairs | `configs/rollout/f2d-test-simlingo.manifest.json` | Present, not sealed. 1,200 entries, 600 `pilot_slice` and 600 `pilot_neighbourhood`, `practice_gaps` per entry, 100 `pair` values with no `-sNN` suffix (seeds 101-106 are in `base_id` and `seed`). |
| Unit admission | `docs/research/experiments/f2d-unpooled/units_rule.py`; independent rescorer `results/h21/rescore-final/score_views.py` | Present. The rescorer's `simlingo/score.json` gives 7 primary units (BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestrianOtherBlocker, PedestriansOnRoad, RightConstruction), matching the table. |
| B3-infraction axes | `results/h21/rescore-final/simlingo/b3_infraction.json` | Present, but rebuilt on 2026-11-28 from `routes.jsonl` with the project's `b3_infractions.py`, not the stored Savio file. Rescored 0.1474 rank-averaged against the table's 0.147. |
| Other split data | `results/savio/f2d-test-simlingo/b4-split.json` | Present (B4 level sizes and per-gap best levels; no row axes). |
| **Caption axes** (6 runs) | Savio: `hri-tfpp/results/savio/f2d-views/caption-c/axes.json`, built by `h25-caption-cluster/to_axes.py` from `caption-c/groups.json` and `f2d-views/caption-mapping-simlingo.json` (`docs/research/experiments/f2d-views-caption/score_simlingo.sh`) | **Missing.** None of the three files is on this laptop. |
| **B3-behaviour axes** | Savio: `hri-tfpp/results/savio/f2d-dev/simlingo/sprint/a3/b3_behaviour.json` | **Missing.** The per-step speed cache it is built from (1,185 routes) is also missing, so it cannot be rebuilt. |
| m23, m40 | Savio: `.../f2d-dev/simlingo/sprint/batch4/m23.json`, `.../sprint/batch4/pools/m40.json` | Missing. |
| B7-pool | Savio: `.../f2d-dev/simlingo/v1/plain/directives-ms20/B7_pool@L10_k64_s0@*.json` | Missing. |
| img-mean | Savio: `.../f2d-unpooled/simlingo-score/rows/llm10-mean.json` | Missing. |
| query-mean | Savio: `/global/scratch/users/christophervu/hri-dev/results/savio/f2d-views/simlingo/query-mean.json` | Missing. |
| Recorded scores to check against | Savio: `hri-tfpp/results/savio/f2d-views/caption-c/score-{nowall,rule,named}.json` | Missing; only the values copied into `docs/research/comparison-table.md` are here. |

How "missing" was checked: a search of `~/autoresearch-local/data`, `wip`, this worktree and
`~/Documents/HondaResearchInstitute` (every `.json`, `.jsonl`, `.txt`, `.csv` and `.npz`) for three test-pool route
ids (10100075, 10101076, 10200076, the last two failing). The only hits were `routes.jsonl`, the manifest and the
rebuilt B3-infraction file. A name search under `~` (depth 9) found no `caption-c`, `f2d-views`, `f2d-views-final`,
`simlingo-score` or `batch4` folder. Earlier records agree: `results/h21/rescore-final/report.md` ("Not checked, and
why") lists the same files as absent, and `results/h21/chance-floor/chance.py:38` hard-codes the table's SimLingo
scores for every row except B3-infraction for this reason. `docs/STATUS.md` (2026-11-29, 2026-11-30) records the copy
to `share-imhaohao/f2d-views-final/` as not yet made. No later entry says that it arrived.

Not read: anything under `gaps/sealed/`, any UniAD file (the `uniad-*` files in
`results/h21/reaudit-20261122-050757-21391/` were not opened), and `docs/paper/`.

## What the check could do with what is here

It can do only B3-infraction's null on this pool, and that does not touch Finding 1, so it was not run. Finding 1
compares caption with B3-behaviour, and both rows are missing.

## What would unblock it

Copy at least these two files from Savio to a folder that this side can read (the 11-29 issue-9 request already
lists the second):

- `hri-tfpp/results/savio/f2d-views/caption-c/axes.json`, or `groups.json` plus `caption-mapping-simlingo.json`;
- `hri-tfpp/results/savio/f2d-dev/simlingo/sprint/a3/b3_behaviour.json`;
- for the check against recorded values: `caption-c/score-nowall.json`.

Unverified: that these files still exist on Savio, and who can read them. `docs/JOURNAL.md` says that Jerry's
account can read only `share-imhaohao/` in Chris's scratch. If `hri-tfpp` is in Chris's scratch, Chris has to make
the copy. This worker may not use ssh or post on issue 9, so the request is left to the orchestrator.

## Design notes for the protocol, once the files exist (not decisions)

- Reuse D20's `run.py` and D22's `run.py` with the test manifest and routes. The scorer must then be
  `score_views.py` on the 7 primary units. The observed caption and B3-behaviour scores must equal the table's 0.169
  and 0.131, and the lead must be +0.038, to the table's 3 decimals.
- The caption row is a median over 6 runs within every bootstrap draw (`view_score.py`; `score_views.py`'s caption
  rule). A permuted caption row must apply one relabelling to all 6 runs and then take the median, or the null mixes
  runs.
- The test pool has 6 seeds per pair (101-106), not 3. D22's pair blocks can hold up to 12 failing routes, so
  size-matched pair strata will be sparser than on H21b, and more pairs may never move. That argues for D20's
  per-route null as primary and D22's per-pair null as secondary, with the fixed-route count reported. This must be
  decided in the protocol before any output, after a structural tally like D22's. No tally was run here.
