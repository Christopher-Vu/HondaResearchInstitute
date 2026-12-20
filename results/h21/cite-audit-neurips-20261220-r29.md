# Citation audit round 29: method block j48-j55 and mock-paper Appendices A-H, 2026-12-20

Scope: (1) the citations and method attributions of the block that r28 named as next, j48 to j55 (archetypal analysis,
sliced Wasserstein distances between frame clouds, dynamic time warping); (2) every `\citep` and `\citet` in
Appendices A to H of `docs/mock-paper/neurips/main.tex` that no earlier round covered, checked against `refs.bib`,
the evidence ledger and the cited works' records. Worker branch `lw/20261220-035232-2901`, cloned from
`~/autoresearch-local/land` at 7923d62f (origin/main). Line numbers are those of 7923d62f. `docs/paper/`,
`docs/mock-paper/`, `gaps/sealed/` and UniAD files were not touched. No algorithm, score or tagged row changed:
every edit is to a docstring, a report, a `VARIANTS.md` recipe bullet or `docs/WHAT_BROKE.md`, and the two edited
modules parse to the same syntax tree as HEAD (`ast.dump` with docstrings removed: True for `j48_archetypes.py` and
`j51_swd.py`).

Status: done.

## Summary

- **Task 1: block j48-j55.** 8 scored rows in three families: archetypal analysis (j48-j50), sliced Wasserstein
  between frame clouds (j51-j52) and dynamic time warping (DTW, j53-j55). **2 cited works, 2 records verified** today
  at Crossref and OpenAlex (Cutler and Breiman 1994; Mørup and Hansen 2012), both "not yet checked" before today.
  **2 records for uncited method names** also verified (Sakoe and Chiba 1978, for the band; Bonneel et al. 2015, which
  POT cites for the sliced distance). Fixes in commit `1524d282`, none of which changes an axis or a score:
  (a) **a code defect, reported and not fixed.** `j48_archetypes.archetypes` stops after its first sweep: `previous`
  starts at `np.inf`, and `inf - rss <= tol * inf` is true. So every j48-j50 fit is one sweep from the start. Run to
  convergence with the same steps (measured), the whitened fits leave **0.930 / 0.868 / 0.736** of the failing set's
  variance at k = 2 / 3 / 5, not the reported 0.959 / 0.922 / 0.832; the median route's largest weight at k = 5 is
  **0.90, not 0.39**; and the dominant-archetype partitions agree with the scored ones at adjusted Rand 0.56 / 0.38 /
  0.25. j50's stated reason ("the typical route is a mix") rests on the one-sweep number. Docstring, report, recipe and
  `docs/WHAT_BROKE.md` now say so; the tagged rows and scores stand as run.
  (b) j48 called its one-archetype-at-a-time step "Cutler and Breiman's step". The R `archetypes` package, which cites
  Cutler and Breiman, refits all archetypes at once and then fits each with convex weights; that is the step j48's
  report says its first draft used. The attribution is removed; the step's no-increase property is kept and was
  confirmed (0 rises in 484 steps, measured).
  (c) j48 called its start "FurthestSum (Mørup and Hansen 2012)". Their released code starts from a random route and
  then drops it and takes 10 more replacement steps; j48 starts from the route furthest from the mean and drops
  nothing. Now called a deterministic variant.
  (d) j51's docstring called its `--distance mean` control "j52"; j52 is `--centre`. Fixed.
  (e) j53's report said "DTW is not a metric"; true in general, but on j53's and j55's own matrices the triangle
  inequality holds in all 5,177,544 ordered triples, while the matrices are not Euclidean (3.8% and 5.4% of the
  classical-scaling eigenvalue mass is negative). Measured and recorded. j53's "replicate structure" guess was checked
  on the manifest: three of its five small groups are one route on two or three seeds.
- **Task 2: Appendices A-H.** 7 citation commands, 7 uses, 4 keys (`efron1993introduction` ×2,
  `efron1987better` ×2, `davison1997bootstrap` ×2 in Appendix E; `holm1979simple` ×1 in Appendix F). **All 7 were
  covered by earlier rounds** (r17, r18; Holm also r23), and none of the 7 printed sentences changed since r23's base
  (db1e9a6). So no use is uncovered. Rechecked anyway: **4 of 4 records match** `refs.bib` today, and **7 of 7 uses
  are supported** by the code and reports they summarise. **0 unsupported, 0 wording proposals.**
- **Tests:** 11 passed (`tests/test_j48_archetypes.py`, `test_j51_swd.py`, `test_j53_dtw.py`).
  `check_sealed_imports.py` passed.

## Task 1: j48 to j55

**Which block, and why.** r28's "Still open" names j48-j55 as the next contiguous block. It is `VARIANTS.md`
L1642-L1795 at 7923d62f, with `docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py`, `j51_swd.py`,
`j53_dtw.py` and the reports in `results/h21/j48/`, `j51/` and `j53/`. `src/discovery/` holds no j48-j55 module; its
later modules import j51's `m15_frame_clouds` and j53's `linkage_partition` only.

### Records

| Work | Used by | Record (checked today) | Abstract or open text | Verdict |
|---|---|---|---|---|
| Cutler and Breiman 1994 | j48-j50 | Crossref 10.1080/00401706.1994.10485840: "Archetypal Analysis", Adele Cutler, Leo Breiman, Technometrics 36(4):338-347, Nov 1994; OpenAlex W4253763636 agrees | "Archetypes are selected by minimizing the squared error in representing each individual as a mixture of archetypes ... solved using an alternating minimizing algorithm" | **record verified**; the repo's "36:338-347" lacked the issue, now 36(4). The body was not read, so which archetype step they use is not settled from the paper |
| Mørup and Hansen 2012 | j48-j50 (start) | Crossref 10.1016/j.neucom.2011.06.033: "Archetypal analysis for machine learning and data mining", Neurocomputing 80:54-63, March 2012; OpenAlex W2085498944 (no abstract) | none; the released code, ported in `ulfaslak/py_pcha` (README: "originally written in Matlab"), `furthest_sum.py` | **record verified**. The released FurthestSum takes a first route chosen at random (`PCHA.py`: `np.random.choice`), adds the route with the largest summed Euclidean distance, and after k − 1 additions drops the oldest pick on each of k + 10 steps |
| Sakoe and Chiba 1978 (uncited; the band's name) | j53-j55 | Crossref 10.1109/TASSP.1978.1163055: "Dynamic programming algorithm optimization for spoken word recognition", IEEE Trans. ASSP 26(1):43-49; OpenAlex W2128160875 agrees | abstract: symmetric and asymmetric time-normalised distances, a "slope constraint"; no band named | **record verified**. tslearn's `sakoe_chiba_mask` cites this paper and, for unequal lengths, anchors the band at the start and widens it by the length difference; j53's band on time rescaled to [0, 1] is its own form, as its docstring already says |
| Bonneel, Rabin, Peyré and Pfister 2015 (uncited) | j51-j52 | Crossref 10.1007/s10851-014-0506-3: "Sliced and Radon Wasserstein Barycenters of Measures", J. Math. Imaging Vis. 51(1):22-45 | none read | **record verified**; named only because POT's `sliced_wasserstein_distance` cites it as [31] |

### Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| "The fit alternates ... all mixing weights A, then each archetype in turn" until converged (`archetypes`, max_iter 500, tol 1e-7; j48 docstring, report Method, VARIANTS j48 recipe) | j48's code; `inf - rss <= tol * inf` evaluates True; rerun on the real routes (script below) | **wrong as run; documented (a).** The loop always stops after sweep 1. The stored fit (j48-source.json `fits` 0.9585 / 0.9215 / 0.8323) equals the one-sweep rerun to 4 decimals. Converged numbers in the table below |
| "each archetype ... projected onto the failing set's hull (Cutler and Breiman's step, which never raises the error)" (j48 docstring, report Method) | R `archetypes` (CRAN mirror) `archetypes-kit.R`: cites "Cutler and Breiman. Archetypal Analysis. Technometrics, 36(4), 1994"; main loop `alphas <- family$alphasfn(...)`, `zas <- family$zalphasfn(alphas, x)`, `betas <- family$betasfn(betas, x, zas)`; `archetypes-kit-blocks.R`: `qrsolve.zalphasfn` solves all archetypes at once, `make.dummyfn(huge=200)` adds the weighted sum-to-one row | **misattributed; fixed (b).** The no-increase claim holds: with A fixed, the error in archetype j is (a_j · a_j) times the squared distance to its least-squares point plus a constant, so the hull projection is its best point. Measured: 0 of 484 per-archetype steps raised the error in six converged fits. The all-at-once step from j48's start leaves 1.181 of the variance at k = 2 after one step (the report's "118%", reproduced), and at k = 3 it raised the error in 21 of 50 steps. j48's `SUM_WEIGHT = 200` matches the R package's `huge = 200` |
| "from a FurthestSum start (Morup and Hansen 2012), so it has no random seed" (j48 docstring, report, VARIANTS) | py_pcha `furthest_sum.py` and `PCHA.py` (above) | **imprecise; fixed (c).** j48's start is a deterministic variant. Measured with converged fits: the released form from 10 random first routes gives j48's start's fit in 10 of 10 at k = 5, adjusted Rand 0.35 to 1.00 at k = 3, and at k = 2 a different optimum in 3 of 10 (0.936 left against 0.930, adjusted Rand −0.08) |
| "archetypes sit on the corners of the failing set" (j48) | Cutler and Breiman's abstract (archetypes are mixtures of the data); standard result that they lie on the hull | holds as far as checked |
| A first-draft all-at-once step "left 118% of the variance at k 2" (j48 report) | rerun (above) | holds (1.181) |
| j49 and j50 reasons: whitened k = 5 leaves 83%, median largest weight 0.39, 25% of routes at 0.5 or more (j48 report table, VARIANTS j49 and j50 rows) | rerun | **one-sweep numbers.** Converged: 74% left, median largest weight 0.90, 98% at 0.5 or more. j49's direction holds (unwhitened converged leaves 0.654 / 0.461 / 0.338, still lower); j50's premise does not. Noted in the report and recipe; the tagged rows keep their words |
| sliced 2-Wasserstein: root mean over random unit directions of the exact squared 1-d W2, equal frame weights (j51 docstring, report, VARIANTS) | POT `ot/sliced/_sliced_distances.py`: `res = (nx.sum(projected_emd) / n_projections) ** (1.0 / p)`; `_utils.py` `get_random_projections`: Gaussian columns divided by their norms; `ot/lp/solver_1d.py` `wasserstein_1d`: "formally the p-Wasserstein distance raised to the power p" | holds at p = 2 |
| exact 1-d W2 between empirical distributions of unequal size by quantile pieces; test values 0 and 1/2 (j51 `squared_w2_sorted`, report) | arithmetic: {0, 1} against {0, 1, 2} has pieces of width 1/6 and 1/3 with gap 1, so 1/2 | holds |
| `--distance mean` is "j52" (j51 docstring) | `results/h21/j51/commands.sh` L40 (the label-free control) and VARIANTS j52 row (`--centre`) | **wrong; fixed (d)** |
| each cloud's mean is the route's m15 point within 0.002 (j51 report, VARIANTS) | rerun on all 593 routes | holds (largest gap 0.0017) |
| j53 diagnostics: median DTW 13.49, Spearman with the mean distance 0.70; j55: 9.57, −0.38 | rerun of `dtw_matrix` on the real routes | holds (13.4921, 0.6951; 9.5718, −0.3838) |
| test cases 1/3 and 5/2 (j53 report) | by hand: `0, 1, 2` against `0, 2` costs 0 + 1 + 0 over 3 steps; the 5/2 case ties at cost 5 between 2 and 3 steps | holds. The report's "4 toy cases" now reads "4 tests" (the list holds 6 cases) |
| "Ward ... as if the matrix were Euclidean. DTW is not a metric." (j53 report Unverified) | scipy `linkage(method="ward")` on a condensed matrix; triangle inequality and classical scaling on the real matrices | holds in general; **on these matrices** the triangle inequality holds in every ordered triple, and 3.8% (j53) and 5.4% (j55) of the eigenvalue mass is negative (measured), so Ward still treats a non-Euclidean matrix as Euclidean. Recorded (e) |
| "tiny groups ... the same route driven on different seeds ... a guess" (j53 report Unverified) | `results/h21/j18/manifest-pair-fixed.json`, route = (seed-stripped pair, role) | **checked (e):** j53's small groups of 2, 3, 5, 3 and 2 runs hold 1, 1, 3, 2 and 1 distinct routes; j51's small groups read the same |

Converged against one-sweep archetype fits (measured today, label-free, H21b's 174 failing routes, j48's start):

| input | k | share left, one sweep / converged | sweeps to converge | median largest weight, one sweep / converged | adjusted Rand, dominant groups |
|---|---|---|---|---|---|
| whitened (j48, j50) | 2 | 0.959 / 0.930 | 26 | 0.71 / 0.94 | 0.56 |
| whitened | 3 | 0.922 / 0.868 | 34 | 0.59 / 0.89 | 0.38 |
| whitened | 5 | 0.832 / 0.736 | 27 | 0.39 / 0.90 | 0.25 |
| unwhitened (j49) | 2 | 0.702 / 0.654 | 19 | 0.77 / 0.92 | 0.68 |
| unwhitened | 3 | 0.601 / 0.461 | 24 | 0.65 / 0.86 | 0.34 |
| unwhitened | 5 | 0.350 / 0.338 | 17 | 0.76 / 0.82 | 0.92 |

Group sizes at whitened k = 5 move from 105, 41, 13, 10, 5 to 154, 11, 4, 3, 2. Whether converged fits would score
differently was not run: it would be a new try on H21b, and this audit scores nothing.

### Fixes applied (commit `1524d282`)

All are marked 2026-12-20 with a pointer to this audit. No code changed.

1. `j48_archetypes.py` module docstring: the attribution of the per-archetype step removed; an audit note on the
   one-sweep stop (with the converged numbers), on the R package's step and on FurthestSum's released form.
2. `results/h21/j48/report.md`: the record verified (issue added); the Fit bullet corrected and an audit-note bullet
   added; a note above the j49 and j50 reasons that they rest on one-sweep numbers; Unverified "Other starts" and
   "Citations" now give the measured and verified results.
3. `VARIANTS.md` j48 family bullet (record verified) and recipe bullet (FurthestSum variant, one-sweep note).
4. `j51_swd.py` docstring: the control's name; an audit note on POT's definition.
   `results/h21/j51/report.md`: a citation bullet (no work cited; POT and Bonneel et al.) and the plumbing recheck.
5. `results/h21/j53/report.md`: test count; a citation bullet (Sakoe and Chiba record, tslearn's band); the metric and
   replicate measurements.
6. `docs/WHAT_BROKE.md`: a 2026-12-20 entry for the one-sweep stop.

Left as they are (tagged table rows): the j48-j50 rows' fit numbers and the j49 and j50 rows' reasons, which are
true of the fits as run.

## Task 2: Appendices A to H

`awk` over L1007-L2041 (Appendix A starts at L1011, the checklist at L2042) finds 7 printed citation commands:

| Line | Appendix | Key | Earlier coverage | Changed since? |
|---|---|---|---|---|
| 1458 | E | `efron1993introduction` | r17 (L1276), r18 (L1301) | no |
| 1462 | E | `efron1987better` | r17, r18 (fixed "bias-corrected" to BCa) | no |
| 1462 | E | `davison1997bootstrap` | r17, r18 | no |
| 1490 | E | `efron1993introduction` | r17 (L1304), r18 (L1331) | no |
| 1497 | E | `efron1987better` | r17, r18 | no |
| 1498 | E | `davison1997bootstrap` | r17, r18 | no |
| 1749 | F | `holm1979simple` | r17, r18, r23 (L1712) | no (line break only, r28's cdd8b87, as r23 found) |

"Changed since" compares the printed lines at db1e9a6 (r23's base) with 7923d62f: `grep` of both versions gives the
same words. Appendices A, B, C, D, G and H have no citation command. r25 covered Appendices C-H's uncited attributions;
the printed text added since its base (D27's three-seed gap, the 1.93 held-groups figure, D32's merged grid shares)
names no outside method beyond the pair bootstrap, which Section 3 cites (L451).

Rechecked today (records): Crossref 10.1080/01621459.1987.10478410 (Efron, JASA 82(397):171-185, 1987);
10.1007/978-1-4899-4541-9 (Efron and Tibshirani 1993, Springer US digital edition; `refs.bib` gives Chapman & Hall,
the print publisher, as r17 accepted); 10.1017/CBO9780511802843 (Davison and Hinkley, Cambridge University Press,
1997); OpenAlex W2121044470 (Holm, Scand. J. Statist. 6:65-70, 1979; `refs.bib` adds number 2, as r23 accepted).
4 of 4 match.

Rechecked today (support):

- L1458, L1490 (percentile intervals): `results/h21/two-seed-floor/report.md` L34-35 and `bca-floor/report.md` L62:
  no24 [1.02, 2.55], no25 [0.79, 2.06], no26 [0.93, 2.19]; the paper's numbers match. Supported.
- L1462, L1497-L1498 (BCa, basic): `results/h21/bca-floor/run.py` L145-167 computes BCa as
  Φ(z0 + (z0 + z) / (1 − a (z0 + z))) with a jackknife acceleration, and basic as [2θ̂ − q(0.975), 2θ̂ − q(0.025)],
  the forms the cited works name; `bca-floor/report.md` L10-12 and L57, L62: no24 lower ends 1.54 (BCa) and 1.44
  (basic), H27 BCa [1.16, 1.75]. Supported.
- L1749 (Holm): `results/closed-loop/holm.json`: Lane T p 0.0270 against level 0.025, not passed; Lane P p 0.428 at
  the unreached level 0.05. Supported, as r23 and r28 left it (primary body unread; the step levels rest on Giacalone
  et al. 2018).

Uses checked: 7. Uncovered before today: 0. Unsupported: 0. New proposals: 0.

## Paper findings for the owner (no edit made; review r38 owns `docs/mock-paper/`)

- None in Appendices A-H. The 7 uses hold and the 4 records match.
- Task 1's defect does not reach a printed sentence. The mock paper names no archetype, Wasserstein or DTW method;
  j48-j55 appear only in the try count (comment at L343, "258 tries"), which counts tries as run and stays true.
- Carried unchanged from r26 to r28 (Section 2, owner's decision): the optional sentence that Gupta et al. and RoboART
  also retrain on what they find; Swann and Jin page numbers; the absence sentence at Section 2's end rests on a
  keyword scan for three of the six works.

## Still open

- Bodies not read: Cutler and Breiman 1994 (which archetype step they use; the R package's all-at-once step is the
  only evidence read), Mørup and Hansen 2012 (FurthestSum rests on the py_pcha port of their Matlab code), Sakoe and
  Chiba 1978 (the band and its normalisation), Bonneel et al. 2015. No files were downloaded.
- Whether converged archetype fits would score differently on H21b was not run (a new try, outside an audit).
- `tests/test_j48_archetypes.py` cannot catch the one-sweep stop (one sweep finds the toy triangle). No test was added,
  since the brief allows no code change.
- Uncovered method blocks: j16-j44 (apart from j45-j47's subspace-clustering check in r3). The next contiguous block
  is j16-j44 or a part of it.
- Carried unchanged from r28: the Tu, Edelsbrunner, Bubenik, Lazzeroni and Owen, Turner, Dhillon and Holm bodies;
  r27's and r26's carried lists.

## Commands

```bash
# setup (RESUME-RULES.txt; the branch did not exist, so it was created at origin/main)
L=~/autoresearch-local; wt=$L/wt/20261220-035232-2901; B=lw/20261220-035232-2901
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $B:$B 2>/dev/null; git checkout -q $B || git checkout -q -b $B origin/main
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
# records (generic User-Agent, one request each)
curl -s -A "$UA" https://api.crossref.org/works/{10.1080/00401706.1994.10485840,10.1016/j.neucom.2011.06.033,10.1109/TASSP.1978.1163055,10.1007/s10851-014-0506-3}
curl -s -A "$UA" https://api.openalex.org/works/doi:{the four DOIs above}
curl -s -A "$UA" https://api.crossref.org/works/{10.1080/01621459.1987.10478410,10.1007/978-1-4899-4541-9,10.1017/CBO9780511802843}
curl -s -A "$UA" https://api.openalex.org/works/W2121044470
# library code
curl -s -A "$UA" https://raw.githubusercontent.com/cran/archetypes/master/R/{archetypes-kit.R,archetypes-kit-blocks.R}
curl -s -A "$UA" https://raw.githubusercontent.com/ulfaslak/py_pcha/master/py_pcha/{furthest_sum.py,PCHA.py}   # read, not run
curl -s -A "$UA" https://raw.githubusercontent.com/ulfaslak/py_pcha/master/README.md
curl -s -A "$UA" https://raw.githubusercontent.com/PythonOT/POT/master/ot/sliced/{_sliced_distances.py,_utils.py}
curl -s -A "$UA" https://raw.githubusercontent.com/PythonOT/POT/master/ot/lp/solver_1d.py
curl -s -A "$UA" https://raw.githubusercontent.com/tslearn-team/tslearn/main/tslearn/metrics/_masks.py
# checks on real inputs (read-only scripts in the session scratchpad; label-free)
PYTHONPATH=src python r29_archetypes.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/cache-w50.npz
#   one-sweep fits as stored (0.9585 / 0.9215 / 0.8323); all-at-once step 1.181 / 1.160 / 0.985 after one step; 21 of 50 rises at k 3
PYTHONPATH=src python r29_converge.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/cache-w50.npz
#   converged table above; 0 rises in 484 per-archetype steps
PYTHONPATH=src python r29_starts.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/cache-w50.npz
#   released FurthestSum, 10 random first routes, converged: k 5 10/10 ARI 1.0; k 3 ARI 0.35-1.0; k 2 3/10 at 0.936
PYTHONPATH=src python r29_dtw.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/cache-w50.npz results/savio/f2d-h21b/pool/frames.npz
#   plumbing gap 0.00172; j53 13.4921, 0.6951, 0 of 5,177,544 triangle failures, negative mass 0.0381; j55 9.5718, -0.3838, 0, 0.0542
python r29_replicates.py results/h21/j18/manifest-pair-fixed.json results/h21/j53/axes/j53-source.json results/h21/j51/axes/j51-source.json
# Task 2
awk 'NR>=1007 && NR<=2041 && /cite/ {print NR": "$0}' docs/mock-paper/neurips/main.tex
git show db1e9a6:docs/mock-paper/neurips/main.tex | grep -n -B2 -A1 'citep{efron\|citep{davison\|citep{holm'
git diff -U0 db1e9a6 HEAD -- docs/mock-paper/neurips/main.tex
grep -n -i "archetyp\|wasserstein\|time warp\|dtw\|furthest" docs/mock-paper/neurips/main.tex   # none printed
# docstring-only check, tests and guard
python ast_same.py docs/research/experiments/f2d-dev-simlingo/j48_archetypes.py docs/research/experiments/f2d-dev-simlingo/j51_swd.py   # True, True
PYTHONPATH=src python -m pytest -q tests/test_j48_archetypes.py tests/test_j51_swd.py tests/test_j53_dtw.py   # 11 passed
python scripts/check_sealed_imports.py
```
