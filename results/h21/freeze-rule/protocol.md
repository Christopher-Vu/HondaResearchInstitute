# Which H21b score, and which margin over m23, should freeze a new method? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-10 by laptop worker 20261210-053659-10616 and committed
before `run.py` exists and before any number in this folder is computed. Standing backlog item 4 (robustness).
Rescores only: no axis is refit and no row is added, so VARIANTS.md's count (273) does not change. Dev data only;
nothing reads `gaps/sealed/` or any UniAD file.

**This chooses no method and changes no locked reading.** H27's locked `no_conclusion` read
(`results/h27/report.md`) stands. The 24 rows' H27 scores are already known (`results/h21/rank-transfer/`, ec09af8),
so every number here describes 24 rows whose H27 outcome was read before this protocol was written. It is post hoc
and exploratory. Its use is to propose the score that a future method search freezes on, which a future H27-style
read of rows never scored on H27 would then test.

## What was already seen before this protocol (disclosure)

- `results/h21/rank-transfer/report.md` and `rank-transfer.json`: each row's VARIANTS.md score and floor ratio on
  both pools, and Spearman 0.21 [−0.25, 0.59] (VARIANTS.md score) and 0.78 [0.47, 0.92] (floor ratio).
- `results/h21/rank-transfer-why/report.md` and `why.json`: per-unit point scores of all 24 rows on both pools
  (so the point values of candidates C and D below, and every row's H27 primary margin over m23, are derivable from
  what is stored, though nobody has computed them); the floor-ratio slope 0.56 [0.32, 0.72]; and the finding that
  m23 has the most negative leave-one-out residual of the 24 rows on both scores, with intercept +0.30 on the floor
  ratio. So it is already known that most rows beat m23 on H27, which makes "positive H27 margin over m23" a low
  bar. This protocol reports the base rate beside every count for that reason.
- `results/h21/top10-secondary/report.md`: H21b pair-clustered intervals against m23 for five rows on the primary
  units (none of query-mean, B3-infraction, m40, j09, img-mean-allseq clears m23).
- No pair-clustered interval of any of the 20 searched rows against m23 has been computed.

## Rows, axes, pools (reused, not refit)

The 24 rows of `results/h21/rank-transfer/rank-transfer.json["rows"]`, with the axes files that
`results/h21/rank-transfer-why/run.py` (`row_paths`) maps them to on each pool. Pools loaded with rank-transfer's
loaders (`load_model` on `results/h21/h21b/` and `results/h27/`). m23 is the reference; the other **23 rows are
judged**.

Per row, per pool: the row's first 10 distinct axes, and per unit both the rank-averaged best match (the prereg's
primary metric, `docs/prereg-views.md`) and the top-10 best match, computed with `score_views.run_unit_scores`
under the pair bootstrap of `score_views.build_pool` (2,000 draws, seed 0, pairs keyed with the `-sNN` suffix
stripped per prereg A1; draw 0 is the point estimate with every route weighted 1). Units per pool are the primary
units recorded in `rank-transfer.json` (H21b 6, H27 7) and the three named units (CustomObstacles,
PedestriansOnRoad, Wall).

## Candidate freeze scores (fixed: four)

Each is computed on H21b alone, as a margin of a row over m23 in every bootstrap draw (draws are paired: the same
resampled pairs for the row and for m23).

- **A. Three-unit score (current practice, the baseline).** Top-10 best match averaged over the three named units
  (the VARIANTS.md score). Margin = row − m23.
- **B. Floor ratio.** Rank-averaged best match averaged over the pool's primary units, divided by the pool's random
  floor as recorded in `rank-transfer.json`. The floor is one constant per pool, so this is the same candidate as
  "rank-averaged best match over all primary units": its margin's sign, its interval's sign and its ranks are
  identical. Only one of the two is counted.
- **C. Three-unit score without PedestriansOnRoad.** Top-10 best match averaged over CustomObstacles and Wall.
- **D. Per-unit median margin.** In each draw, the median over the pool's primary units of the per-unit
  rank-averaged margin (row − m23 on that unit). With 6 units on H21b this is the mean of the third and fourth
  values. It replaces the suggested "per-unit median rank": a rank needs a field of rivals, while a freeze compares
  one new method with m23, and the median of per-unit margins keeps the point of the median rank (no single unit
  decides) while staying computable for one new method.

For each candidate and each row r: H21b point margin m_r (draw 0) and its pair-clustered 95% percentile interval
over draws 1 to 2,000, with lower end L_r. m23's own margin is 0 in every draw.

## Freeze rules

- **Default rule (nothing fitted):** freeze r if L_r > 0.
- **Fitted rule:** freeze r if L_r > δ, where δ is the margin bar fitted on the judged rows other than r:
  δ = max(0, the largest L_j among those rows whose H27 outcome is not positive). This is the lowest bar that would
  have made no false freeze on the rows it is fitted on; it never goes below the default bar of 0. The fitted δ on
  all 23 judged rows is reported as the candidate's margin for future freezes.

**H27 outcome (primary, the same for every candidate):** the row's H27 point margin over m23 on the prereg's
primary metric (rank-averaged best match over H27's 7 primary units) is above 0. Equivalently, its floor-ratio
margin is above 0.

Secondary outcomes, each with its own fitted δ, descriptive only:
- **Own score:** the candidate's own H27 margin (point) is above 0.
- **Clear on H27:** the H27 primary margin's pair-clustered 95% interval (H27 pairs, 2,000 draws, seed 0) lies
  wholly above 0.
- **Point rule:** the default and fitted rules with L_r replaced by the H21b point margin m_r, judged on the primary
  outcome.

**Leave-one-row-out.** For each judged row i, δ is fitted on the other 22 judged rows and applied to row i. Per
candidate: **hits** (frozen, outcome positive), **false freezes** (frozen, outcome not positive), misses and correct
passes. Beside each count: the base rate (judged rows with a positive outcome, of 23) and, descriptively, the
chance that the same number of rows drawn at random from the 23 contain no row with a non-positive outcome
(hypergeometric).

**Rank transfer.** Each candidate's Spearman rho between the 24 rows' H21b and H27 values (for D, the margin over
m23, which is 0 for m23), with a 95% percentile interval from 2,000 row draws
(`numpy.random.default_rng(0).integers(0, 24, (2000, 24))`, the draws rank-transfer used). A draw in which either
side is constant gives no value and is counted.

## Reading rule (fixed before any number)

A candidate **passes** if its Spearman interval lies wholly above 0, and under leave-one-row-out its fitted rule
freezes at least one row on the primary outcome and makes no false freeze. **If exactly one candidate passes, or
one passing candidate has strictly more hits than every other passing candidate, that candidate is the score future
freezes should use, with its fitted δ on all 23 judged rows as the margin over m23; otherwise the 24 rows do not
decide the freeze score, and the report says so.** Only a clear answer puts a line in `research/findings.md`. The
secondary outcomes, the point rule and the hypergeometric chances are descriptive and cannot change the reading.

## Gate (before anything is written)

`run.py` rebuilds, from draw 0, every row's VARIANTS.md score, rank-averaged primary mean and floor ratio on both
pools, and asserts each equals `rank-transfer.json` within 1e-9; and it recomputes the two stored Spearman values
(VARIANTS.md score and floor ratio) within 1e-9. On failure it stops and writes nothing.

## Limits known now

- 24 rows, not independent: 17 of the 20 searched rows pool their axes with the same whole-route L8 view
  (`route-L8`), and many share the L8 50-frame window input. Near-copies count as separate rows in every count and
  draw, so counts overstate the evidence and intervals are too narrow.
- The 20 searched rows were selected on H21b, so their H21b margins are selected high.
- m23 fell furthest of the 24 rows on H27, so a positive H27 margin over m23 is a low bar; the base rate and the
  "clear on H27" outcome are reported for that reason.
- With 23 judged rows and few expected freezes, no count here can be statistically significant; the reading is a
  choice between candidates on known rows, to be tested on rows never scored on H27.
- Pools differ in seeds per pair (3 against 2), primary units (6 against 7) and GPUs. Only SimLingo is tested.

## Outputs

`run.py` (gate, margins, rules, leave-one-row-out, Spearman; writes `freeze.json`), `check.py` (recounts the headline
counts and rhos from `freeze.json` without numpy, scipy or `run.py`'s code), `report.md`, and
`tests/test_freeze_rule.py` for the arithmetic `run.py` adds.
