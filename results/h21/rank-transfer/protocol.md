# Does a method's rank on H21b predict its rank on H27? (protocol)

**Post hoc, exploratory, descriptive.** Written 2026-12-10 by laptop worker 20261210-000158-10082 and committed
before `run.py` exists and before any H27 axis or score is computed for a row that was not already read on H27.
Standing backlog item 4 (robustness). It changes no locked reading: H27 stays `no_conclusion`
(`results/h27/report.md`), and nothing here selects a method. These are rescores of logged rows, not new tries, so
VARIANTS.md's count (271) does not change. Dev data only; nothing reads `gaps/sealed/` or any UniAD file.

## Question

Every method search so far develops on H21b (SimLingo seeds 24 to 26, 593 routes) and treats H27 (fresh seeds 27
and 28, 393 routes) as the held-out pool. If a method's rank on H21b says little about its rank on H27, then an
H21b lead is worth little. This measures how much rank carries over.

## What was already seen before this protocol (disclosure)

- H27 scores of m23, m40, j09, query-mean, img-mean-allseq, B3-behaviour and B3-infraction are recorded and were
  read by this worker (`results/h21/top10-secondary/report.md`: rank-averaged and top-10 on H27's primary units,
  and the floor ratios). `results/h21/h27-unit-decomp/report.md` also shows m23's H27 Wall score (0.288). The H27
  score of these rows on the three named units (the VARIANTS.md metric) was not computed by this worker.
- No j row has ever been fitted or scored on H27. Their H21b scores are recorded in VARIANTS.md and in the
  `report-*.json` files below, and were read to build the candidate list.

## Candidate set

**Searched rows: the 20 best H21b scores in VARIANTS.md.** All H21b rows were ranked by their recorded top-10
score on the named units (the `mean_best` field of each `report-*.json`, full precision). Excluded from the
ranking: the rivals B3-behaviour and B3-infraction (added below), single-seed and two-seed sub-pool rows (lines
1251-1280, not the H21b pool), and m23's robustness settings W20, W100, M5, M15 (lines 1281-1284: settings of
m23, not separate methods). The top 20, with H21b score, H21b axes, and the exact fit commands from the row's
`commands.sh`:

| # | Row | H21b score | H21b axes | Fit (H27 pool in place of H21b's) |
|---:|---|---:|---|---|
| 1 | j51 | 0.4316838 | `results/h21/j51/axes/j51.json` | `j51_swd.py W50 FRAMES`; pool (source, route-L8) |
| 1 | j53 | 0.4316838 | `results/h21/j53/axes/j53.json` | `j53_dtw.py W50 FRAMES`; pool (source, route-L8) |
| 1 | j68 | 0.4316838 | `results/h21/j67/axes/j68.json` | `j67_community.py W50 FRAMES --order conductance`; pool (source, route-L8) |
| 4 | m23 | 0.3946467 | `results/h21/h21b/axes/m23.json` | recorded H27 axes `results/h27/axes/m23.json` |
| 5 | j66 | 0.3576097 | `results/h21/j65/axes/j66.json` | `j65_bicluster.py W50 FRAMES --method plaid`; pool (source, route-L8) |
| 6 | j46 | 0.3471055 | `results/h21/j45/axes/j46.json` | `j45_ssc.py W50 --unwhitened`; pool (source, route-L8) |
| 7 | j42 | 0.3298319 | `results/h21/j42/axes/j42.json` | `j42_changepoint.py FRAMES`; pool (source, route-L8) |
| 8 | j38 | 0.3274450 | `results/h21/20261201-004543-22863/axes/j38.json` | `j38_verify.py CACHE W50` (no pooling) |
| 9 | j44 | 0.3159430 | `results/h21/j42/axes/j44.json` | `j42_changepoint.py FRAMES --detector local`; pool (source, route-L8) |
| 10 | j50 | 0.3155732 | `results/h21/j48/axes/j50.json` | `j48_archetypes.py W50 --corner 0.5`; pool (source, route-L8) |
| 11 | j18 | 0.3151261 | `results/h21/j18/axes/j18.json` | `j18_gmm.py W50`; pool (route-L8, source) |
| 11 | j19 | 0.3151261 | `results/h21/j18/axes/j19.json` | `j18_gmm.py W50 --rank failure-rate`; pool (route-L8, source) |
| 13 | j48 | 0.3106012 | `results/h21/j48/axes/j48.json` | `j48_archetypes.py W50`; pool (source, route-L8) |
| 14 | m40 | 0.3101932 | `results/h21/h21b/axes/m40.json` | recorded H27 axes `results/h27/axes/m40.json` |
| 15 | j32 | 0.3100354 | `results/h21/j28/axes/j32.json` | `j28_scene.py cca CACHE W50`; pool (route-L8, source) |
| 16 | j62 | 0.3086848 | `results/h21/j62/axes/j62.json` | `j62_sig.py W50 FRAMES`; pool (source, route-L8) |
| 17 | j58 | 0.3082270 | `results/h21/j56/axes/j58.json` | `j56_dmd.py W50 FRAMES --feature moduli`; pool (source, route-L8) |
| 18 | j31 | 0.3062142 | `results/h21/j28/axes/j31.json` | `j28_scene.py matched CACHE W50 --against failing`; pool (route-L8, source) |
| 19 | j09 | 0.2982998 | `results/h21/h21b/axes/j09.json` | recorded H27 axes `results/h27/axes/j09.json` |
| 20 | j36 | 0.2953031 | `results/h21/20261201-004543-22863/axes/j36.json` | `j36_experts.py FRAMES CACHE`; pool (route-L8, source) |

The 21st is j64 (0.2941); there is no tie at the cut. Each fit command keeps its `--name` from `commands.sh`.
route-L8 is `cache_methods.py CACHE --method m03 --summary route --layer 8` on H27; it must equal the recorded
`results/h27/axes/route-L8.json` (same route-id lists in the same order), else the run stops.

**Runs on H27 inputs without change (checked before this protocol, structure only).** Every script above is in
the repo, reads only `cache.npz`, `cache-w50.npz` or `frames.npz` given on its command line, and has no hard-coded
pool path. H27's three files (`~/autoresearch-local/data/results/savio/f2d-h27/pooled/`, byte-equal to
`results/savio/f2d-h27/pooled/` in this clone) have the same keys, dtypes and trailing shapes as H21b's
(`results/savio/f2d-h21b/pool/`); only the route count (393 against 593) and the padded step width differ, and
`frames.npz` holds the same layers (5, 8, 10, 20) and site. So no top-20 row is skipped at this stage.

**Added rows:** B3-behaviour and B3-infraction (H21b `results/h21/h21b/axes/`, H27 `results/h27/axes/`), and
query-mean and img-mean-allseq (H21b `results/h21/top10-secondary/{query-mean,img-mean-allseq}.json`, H27
`results/h27/axes/`). m23, m40 and j09 are already in the top 20. These four have no VARIANTS.md H21b score; they
are scored here on both pools.

**Skipped:** caption. No caption axes exist locally for either pool (captions cover only seed 24's 52 failing
routes, VARIANTS.md line 1522, and H27 was never captioned).

So the candidate set is 24 rows.

**Run-time drops.** A row whose fit errors on H27 inputs, or whose fit takes more than 5 minutes, is dropped and
named in the report, without replacement. Fits run under `nice` with at most 3 BLAS threads and
`LOKY_MAX_CPU_COUNT=4`.

## Scores (two, both per pool, no tuning)

1. **VARIANTS.md score.** The top-10 best match on the three named units (CustomObstacles, PedestriansOnRoad,
   Wall): per unit, the best Jaccard between the unit's failing routes and any of the row's first 10 distinct axes
   (A2), mean over the three units. Read from `score_views.pooled_row(...)["top10"]` with units = the named set;
   `results/h21/top10-secondary/` showed this equals `sprint_score.py`'s `mean_best`. Same units on both pools.
2. **Floor ratio**, as `results/h21/floor-ratio-ci/` defines it: the rank-averaged best match on the pool's prereg
   primary units (`units_rule` admitted minus Wall: 6 on H21b, 7 on H27), divided by the pool's best-size random
   floor (`chance.method_free_floor`, 2,000 draws, seed 0). Point values only (draw 0).

## Gates (before anything is written)

- **H21b rescore = VARIANTS.md.** For each of the 20 searched rows, score 1 on H21b must equal the `mean_best` in
  its `report-*.json` within 1e-6 (and the 3-decimal VARIANTS.md figure after rounding). Any mismatch is reported
  row by row with its cause, not hidden; a row that cannot be explained is dropped from the analysis.
- **Recorded points.** Floors equal 0.0901444827 (H21b, `chance-floor/chance.json`) and 0.0984999610 (H27,
  `results/h27/read.json`) to 1e-9. The rank-averaged H21b and H27 scores of the seven recorded rows equal
  `results/h21/top10-secondary/top10.json` to 1e-9.
- route-L8 on H27 equals the recorded file (above).

## Statistics (for each score separately; N = rows kept)

- **Rank correlation.** Spearman's rho and Kendall's tau-b between the H21b and H27 scores (scipy, ties averaged).
  95% percentile interval from 2,000 bootstrap draws over methods (rows drawn with replacement, numpy
  `default_rng(0)`); a draw in which either pool's scores are all equal gives no value and is counted and left out.
- **Drop of the H21b top 5.** Drop = H21b score minus H27 score. Top 5 = the five highest H21b scores in the
  candidate set (by that score; ties at the cut keep every tied row and the report says how many). Report the mean
  drop of the top 5, the mean drop of the rest, and their difference (top 5 minus rest), with a 95% interval from
  2,000 draws that resample rows with replacement inside each group (seed 0).
- **Top-5 retention.** How many of the H21b top 5 are in the H27 top 5 (H27 top 5 = rows whose H27 score is at
  least the fifth-highest H27 score, so ties at the cut are kept). Beside it, the count expected if H27's order
  were random (5 x 5 / N) and the hypergeometric chance of at least the observed count.
- **Sensitivity (descriptive, not used by the reading rule):** the same rho and tau (a) on the 20 searched rows
  only, and (b) with rows whose first 10 distinct H21b axes are identical collapsed to the highest-ranked one.

## Reading rule (fixed before any number)

The question is answered by Spearman's rho, on both scores: **if the 95% interval of rho lies wholly above 0 on
both scores, H21b rank predicts H27 rank; if it contains 0 on both scores, H21b rank is not shown to predict H27
rank, and an H21b lead should not be taken as evidence of an H27 lead; if the two scores disagree, there is no
conclusion.** Separately, **an H21b lead shrinks more than the rest** if the top-5-minus-rest drop interval lies
wholly above 0 on both scores; otherwise that is not shown. Kendall's tau, top-5 retention and the sensitivity rows
are descriptive. A line goes into `research/findings.md` only when the first sentence gives a clear answer (the
two scores agree).

## Limits known now

- The 20 searched rows are selected on H21b, which narrows the range of their H21b scores and pulls rho toward 0;
  the four added rows widen it.
- The rows are not independent: 17 of the 20 pool their own axes with the same whole-route L8 view, so the method
  bootstrap treats near-copies as separate draws and its interval is too narrow. Sensitivity (b) only removes exact
  copies.
- H21b and H27 differ in seeds per pair (3 against 2), unit sets (score 2) and GPUs (seed 28 drove on A5000s).
- Every H21b score is in-sample for the searched rows; H21b's categories have been read many times.

## Outputs

`run.py` (fits H27 axes into `h27-axes/`, scores, writes `rank-transfer.json`), `check.py` (recounts the headline
statistics independently from `rank-transfer.json`), `report.md`, and a test in `tests/` for the arithmetic
`run.py` adds.
