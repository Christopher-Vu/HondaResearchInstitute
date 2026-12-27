# D54: does H28's caption lead come from its group sizes? (report)

**Post hoc, descriptive, not a significance test.** Protocol `docs/research/experiments/d54-h28-size-null/protocol.md` (2e25a8c4)
was committed alone, before `run.py` and its test (caf31513) and before any D54 number existed. Run 2026-12-26 PT: 19.3 seconds on
the laptop. Every number below is **measured** and stored in `results.json` (protocol sha256 `0507912f...`). **H28 stays
`not_shown`** (+0.0208 [-0.0270, 0.0618]). Nothing was refit, chosen or added, and `VARIANTS.md` is unchanged. Nothing read
`gaps/sealed/` or any UniAD file.

It is not a test because it was designed after H28's caption scores and eight post hoc checks had been read, and it holds the 963
routes fixed, so its tail shares describe this one pool and are not an error rate for any claim.

## Answer

**In the protocol's fixed words: *the lead does not come from the sizes*.** That is, the caption groups' sizes, order and
per-seed counts, filled with random members, give neither the row's score nor any lead over behaviour on this pool. It
does not show that the point lead (+0.021, interval includes 0) is real. The guess was this answer, at 90%.

1. **Random members in the caption row's own groups score far below the real row.** Each null draw keeps every caption run's
   groups, their order, and each group's number of routes on every seed, and gives the groups random members from the same seed.
   Over 10,000 draws the null row scores **0.0727 [0.0684, 0.0774]** (median and 2.5 to 97.5% quantiles; minimum 0.0651, maximum
   0.0820). The real caption row scores 0.1675. **No draw reaches it** (0 of 10,000): it is *above every null draw*.
2. **No null draw beats B3-behaviour** (0 of 10,000; behaviour 0.1467): *sizes alone almost never beat behaviour*. The highest
   null draw is 0.065 below behaviour.
3. **The null sits just above B1 random.** B1 random, H28's best-size floor, is 0.0687. By the protocol's word it lies
   *inside the null*, but near the null's low end: 96.3% of draws are at or above it, and the null's 2.5% quantile is
   0.0684. The null median is 1.06 times B1 random; the real row is 2.44 times. On top-10, B1 random (0.0848) is near the
   null's median (55.6% of draws at or above it).
4. **Split at the null median, the +0.0208 lead is +0.0948 minus 0.0740.** The caption groups' members add +0.0948 over random
   members at the same sizes. The sizes alone leave the row 0.0740 below behaviour. These are point numbers with no interval.
5. **Top-10 (secondary) reads the same way.** The null scores 0.0852 [0.0790, 0.0926] (maximum 0.0987). The real caption row
   (0.2967) and behaviour (0.1906) are both above every null draw, and B1 random's top-10 floor (0.0848) is inside it (55.6%).

## Gate: passed (measured)

With the six runs passed through the relabelling code with no shuffle, all 9 checks agree with H28's committed files to within
5.6e-17 (tolerance 1e-4):

- the caption row's rank-averaged point 0.167498 and top-10 point 0.296703 equal `results/h28/read-s27-31.json`;
- caption minus B3-behaviour, on `build_pool`'s 2,000 pair draws with seed 0, is +0.020800 [-0.027037, 0.061781], equal to the
  committed delta and both ends;
- B3-behaviour's two points equal `read-s27-31.json`, and B1 random, recomputed with `method_free_floor`, equals its `floor`
  (0.068728) and `order-free-s27-31.json`'s top-10 `floor` (0.084753).

`tests/test_d54_h28_size_null.py` reruns the gate. It also checks that the unshuffled relabelling returns the stored groups, and
that one shuffled relabelling keeps every group's route count on every seed and the left-out count per seed, puts only failing
routes in groups, keeps the groups disjoint, and does change which routes sit where. All 3 tests pass.

## The null against each row (rank-averaged, primary)

| | Score | Share of null draws at or above it | Word |
|---|---:|---:|---|
| Null row, median [2.5%, 97.5%] | 0.0727 [0.0684, 0.0774] | | |
| Real caption row | 0.1675 | 0 of 10,000 | *above every null draw* |
| B3-behaviour | 0.1467 | 0 of 10,000 | *above every null draw* |
| B1 random (best-size floor) | 0.0687 | 9,632 of 10,000 | *inside the null* |

Null quantiles: 0.5% 0.0671, 5% 0.0691, 25% 0.0712, 50% 0.0727, 75% 0.0743, 95% 0.0767, 99.5% 0.0791; mean 0.0728, SD 0.0023.

Top-10: null 0.0852 [0.0790, 0.0926], SD 0.0034; caption 0.2967 and behaviour 0.1906 at 0 of 10,000; B1 random 0.0848 at 5,564
of 10,000.

## Per run (secondary)

Each stored run against the null of that run alone (the same relabelled runs, scored one at a time):

| Run | Real, rank-averaged | Its null, median [2.5%, 97.5%] | Real, top-10 | Its null, median [2.5%, 97.5%] |
|---:|---:|---|---:|---|
| 0 | 0.1595 | 0.0722 [0.0636, 0.0830] | 0.2951 | 0.0854 [0.0732, 0.1024] |
| 1 | 0.1583 | 0.0724 [0.0636, 0.0836] | 0.2983 | 0.0855 [0.0730, 0.1023] |
| 2 | 0.1670 | 0.0721 [0.0634, 0.0834] | 0.3086 | 0.0854 [0.0732, 0.1025] |
| 3 | 0.1696 | 0.0722 [0.0634, 0.0837] | 0.3093 | 0.0853 [0.0730, 0.1027] |
| 4 | 0.1756 | 0.0735 [0.0650, 0.0840] | 0.2294 | 0.0857 [0.0732, 0.1034] |
| 5 | 0.1680 | 0.0736 [0.0653, 0.0844] | 0.2218 | 0.0842 [0.0719, 0.1017] |

Every run is above every draw of its own null on both metrics (0 of 10,000 each). Runs 4 and 5, which hold the two largest first
groups (73 and 80 routes), have the highest rank-averaged null medians, by about 0.001; on top-10 run 5's is the
lowest.

## Per unit (secondary)

Each unit's score in the median-run split (D46's `median_run_unit_scores`; the seven average to the row score in every draw):

| Unit | Real | Null mean | Real minus null mean |
|---|---:|---:|---:|
| CustomObstacles | 0.3521 | 0.1104 | +0.2417 |
| PedestriansOnRoad | 0.2016 | 0.0721 | +0.1295 |
| Animals | 0.1960 | 0.0822 | +0.1138 |
| FullyBlocked | 0.1587 | 0.0723 | +0.0864 |
| BadParking | 0.1242 | 0.0803 | +0.0439 |
| PedestrianCrowd | 0.0840 | 0.0427 | +0.0413 |
| RightConstruction | 0.0559 | 0.0494 | +0.0065 |

The members add most on CustomObstacles, the unit D46 found carrying the lead over behaviour (D47 traced it to one group
per run), and almost nothing on RightConstruction.

## Plain reading against D52 and D53

D52 moved the seeds and D53 moved the grouping runs. Both found a small lead that changes little: its SD over single seeds is
0.0198 and over runs 0.0059, inside a locked interval 0.0888 wide. D54 moves the members and keeps the sizes. The null's SD is
0.0023 and its central 95% range (2.5% to 97.5%) is 0.0091 wide, so relabelling noise is a tenth of the locked interval. What it changes is the
level, not the spread: the row falls from 0.167 to about 0.073, and even the highest of 10,000 draws is 0.065 below behaviour.

So D52, D53 and D54 together say this. The +0.021 lead is a small difference between two rows that both score far above
caption-sized random groups. It is not an artefact of the groups' sizes in their size order: the null keeps both and scores
0.073. Why the lead's interval includes 0 is a question about route sampling, which D54 holds fixed and the
locked interval covers. None of this changes H28's `not_shown`.

## What this cannot show

- B3-behaviour is placed against the caption row's null, not against a null of its own group sizes, so "above every null draw"
  for behaviour says only that behaviour beats random groups of the caption's sizes.
- The null holds the 963 routes fixed. A row can sit above every null draw and still have a lead over behaviour whose interval
  includes 0, as here.
- Relabelling within seed breaks any link between a pair's copies on different seeds that the real groups keep, so this null may
  be narrower than one that kept it.
- 0 of 10,000 is a count, not a p-value; the resolution is 1 in 10,000.
- One pool of one model (SimLingo, P5), round 1 only; the test pools and the second description round are not covered.

## Proposed lines (not applied)

For `research/findings.md`, item 1, after the D50 entry:

> Post hoc and descriptive (D54, protocol 2e25a8c4, measured, `results/h21/d54-h28-size-null/report.md`; recounted by code
> audit r48, `results/h21/code-audit-20261226-r48.md`; not a significance test; not yet in the NeurIPS mock paper, where it
> would raise the post hoc count from 53 to 54): the caption groups' sizes alone give neither the caption row's score nor
> its five-seed point lead. With each run's groups, their order and each group's route count on every seed kept, and
> random members from the same seed (10,000 draws, routes fixed), the relabelled row scores 0.073 [0.068, 0.077], just
> above B1 random (0.069, near the null's 4th percentile). No draw reaches B3-behaviour (0.147) or the real caption row
> (0.167). At the null median the members add +0.095, and the sizes alone fall 0.074 short of behaviour (point numbers).
> This says nothing on whether the lead is real: H28 stays `not_shown` (+0.021 [-0.027, 0.062]).

For Appendix E of `docs/mock-paper/neurips/main.tex`, after the D53 sentences (it would raise the post hoc count from 53 to 54):

> Post hoc (D54), random members in the caption row's own groups, with each group's size kept on every seed, score $0.073$
> $[0.068, 0.077]$ over 10{,}000 draws, near the random floor of 0.069, and no draw reaches behaviour's 0.147 or the caption row's
> 0.167, so the lead does not come from the group sizes; the routes are held fixed, so this is a description, not a test.

## Commands

```bash
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q tests/test_d54_h28_size_null.py
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d54-h28-size-null/run.py
```

The sandbox refused `nice`'s priority change ("setpriority: Operation not permitted"), so the run went at normal priority; it
took 19.3 seconds (`results.json`, `seconds`). `run.log` holds the run's printed lines.

## Note on later edits

Code audit r48 (`results/h21/code-audit-20261226-r48.md`) proposed seven wording fixes to this report and a new findings line.
Consistency r17 applied them as r48 wrote them; no number changed. Review r61 printed this check in the NeurIPS mock paper's
Appendix E with its own wording, and consistency r17 put the findings line in `research/findings.md`.
