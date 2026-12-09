# Single-seed floor ratios, SimLingo seeds 24 to 28 (protocol)

**Post hoc, descriptive.** Written 2026-12-09 before any single-seed ratio below exists. Standing backlog item 4.
These are rescores of rows already logged, not new tries: the `VARIANTS.md` tries count does not change. Nothing here
changes H27's locked `no_conclusion`, and no number here will be called significant or a finding.

## Question

H27 (fresh seeds 27 and 28, pooled) gave m23 a floor ratio of 1.27, against 2.11 on H21b (seeds 24 to 26, pooled)
(`results/h21/floor-ratio-ci/report.md`). Is the drop a property of seeds 27 and 28, or of how the pools are
composed? A single seed is a pool of about 200 routes in every case, so single seeds compare at matched size, which
the pooled numbers do not (`results/h21/pool-size/report.md`: refit rows' ratios grow with pool size).

## Pools

Five single-seed pools, one per seed 24, 25, 26, 27 and 28, all built the same way:

- **Rows** of the pooled archives (`cache.npz`, `cache-w50.npz`, `frames.npz`) whose seed is that seed, kept in the
  pooled order. Seeds 24 to 26 come from `results/savio/f2d-h21b/pooled/`, seeds 27 and 28 from
  `results/savio/f2d-h27/pooled/`. The seed is the `base_id` suffix `-sNN`, and no suffix is seed 24, as in
  `results/h21/robust-h21b/pool_inputs.py` (`seed_of`). `routes.jsonl` and the manifest are cut to the same routes.
  Manifests and routes: `results/h21/h21b/` for 24 to 26, `results/savio/f2d-h27/res/` for 27 and 28.
- **Why not `results/savio/f2d-h21b/s24..s26/`.** Those per-seed archives have no `cache-w50.npz` (m23 and m40 need
  it), use un-pooled route ids, and keep routes the pool dropped (s26 `routes.jsonl` has 197 lines; the pool has 195
  seed-26 routes). Seeds 27 and 28 exist only inside the pooled H27 archives. Subsetting the pooled archives builds all
  five pools one way. It is also what `results/h21/robust-h21b/commands.sh` (`subset_and_run`) recorded for 24 to 26.

## Rows, refit or fixed

Every row is rebuilt on the seed's own rows with the lines of `docs/research/experiments/h27-fresh-seeds/axes.sh`
(the same lines `floor-ratio-ci/run.py` uses, plus `j09_hmm.py`).

- **Refit on the seed's rows:** m23 and m40 (PCA and Ward clustering in `cache_methods.py`, then `pool_axes.py`),
  j09 (an HMM initialised by k-means, then Ward clustering, in `j09_hmm.py`), and B3-behaviour (features
  standardised over the seed's routes, Ward clustering of its failing routes).
- **Fixed rule, no fit:** B3-infraction. On a subset it is the same rule over fewer routes.

## Metric

As `docs/research/experiments/h27-fresh-seeds/read.py` and `floor-ratio-ci/run.py` define it: primary units by
`units_rule` on the seed's routes (Wall excluded); a row's score is `pooled_row(...)["rank_averaged"]`, the
rank-averaged best Jaccard over its top k = 1 to 10 axes, mean over units; the floor is
`method_free_floor(failing_gaps, 2000, 0)["best_size_mean"]`; the ratio is score over floor.

## Intervals

`floor-ratio-ci/run.py`'s Part 1, unchanged, on each single-seed pool: 2,000 pair-bootstrap draws
(`build_pool(models, 2000, seed=0)`, pair = manifest pair with `-sNN` stripped), axes and units held fixed at the
seed's full-pool fit, the floor recomputed inside every draw by `weighted_floor` with inner seed
`numpy.random.default_rng((1, b))`. Reported: point (draw 0), bootstrap median, 2.5th to 97.5th percentile.
Also per seed: routes, failing routes, primary units (count and names), floor.

## Gates, checked before any single-seed number is read

The run stops if any gate fails.

1. **H21b pooled.** All rows refit on `results/savio/f2d-h21b/pooled/` and scored by the same code give points equal
   (within 1e-9) to `floor-ratio-ci/ratios.json` (m23 2.107, m40 1.864, B3-infraction 2.376, B3-behaviour 1.475) and
   to `pool-size/draws.json` n100-full for j09 (1.477).
2. **H27 pooled.** The same on `results/savio/f2d-h27/pooled/` against `ratios.json` (m23 1.271, m40 1.375,
   B3-infraction 1.886, B3-behaviour 1.186) and `results/h27/read.json` for j09 (1.615).
3. **Single-seed fits, 24 to 26.** Each refit axes file equals the recorded one in `results/h21/robust-h21b/s2N/axes/`.

## Decision rule, fixed now

Let L be the lowest of the three m23 lower interval ends (2.5th percentile) of seeds 24, 25 and 26.

- **Both 27 and 28 unusual:** both seeds' m23 point ratios are below L. Then the pooled drop is at least partly a
  property of the fresh seeds themselves.
- **One unusual:** exactly one of the two is below L; the report names it.
- **Neither unusual:** both are at or above L. Then neither fresh seed alone is outside what seeds 24 to 26 show at
  single-seed size, and the pooled drop does not come from one odd seed; it appears only when seeds are pooled.

**Control.** The same rule is applied to B3-infraction, which is not fitted. If m23 and B3-infraction are both
unusual, the fresh seeds are hard for every row. If m23 is unusual and B3-infraction is not, the drop is specific to
the refit finalist. The rule is also applied, descriptively, to m40, j09 and B3-behaviour.

Also reported, without a rule: the range of the seed 24 to 26 m23 points next to the 27 and 28 points.

## Limits, known now

- The fixed-axes percentile intervals are biased low (`floor-ratio-ci/report.md`: bootstrap medians 0.13 to 0.37
  below the point, because resampled pools hold fewer distinct failing routes and the floor rises). So L sits low,
  and the rule leans toward "not unusual". The bootstrap medians are reported next to the points so the reader can see
  the size of the bias.
- A single seed holds few failing routes per unit (2 to 10 per gap in `robust-h21b/report.md`). One axis can move a
  unit's Jaccard a lot, and a seed may admit fewer units than its pool. Units differ between seeds.
- Every single-seed pool has fewer than read.py's 300 routes, so H27's own rule would call each "untested". These
  numbers do not replace H27's read.
- Seeds 24 to 26 are in-sample: m23 was selected with them visible. Seed 28 drove on A5000 GPUs.
- No multiplicity correction; five rows by five seeds are read together and no claim rides on any cell.

## Outputs

`run.py`, `ratios.json`, `report.md`. One command:

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/per-seed-floor/run.py
