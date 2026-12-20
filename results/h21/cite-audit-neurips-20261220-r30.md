# Citation audit round 30: method block j30-j44, 2026-12-20

Scope: the citations, method attributions and implementation claims of methods j30 to j44 (behaviour-matched image
residuals j30-j31, ridge CCA j32-j33, consensus clustering j34, a mixture of pass/fail experts j36, group-then-verify
j38-j39, NMF j40-j41, change-point windows j42-j44; j35 and j37 were never run). Worker branch
`lw/20261220-045230-3001`, cloned from `~/autoresearch-local/land` at b5c31585 (origin/main). Line numbers are those of
b5c31585. `docs/paper/`, `docs/mock-paper/`, `gaps/sealed/` and UniAD files were not touched. No algorithm, score or
tagged row changed: every edit is to a module docstring, a report, an untagged note in `VARIANTS.md` or
`docs/WHAT_BROKE.md`, and the five edited modules parse to the same syntax tree as HEAD (`ast.dump` with docstrings
removed: True for `j34_consensus.py`, `j36_experts.py`, `j38_verify.py`, `j40_nmf.py`, `j42_changepoint.py`).

Status: done.

## Summary

- **Sources.** `VARIANTS.md` L1498-L1590 (sections j28-j39, j40+, j42+), the modules `j28_scene.py` (j30-j33),
  `j34_consensus.py`, `j36_experts.py`, `j38_verify.py` (j38, j39), `j40_nmf.py` (j40, j41), `j42_changepoint.py`
  (j42-j44) in `docs/research/experiments/f2d-dev-simlingo/`, and the reports `results/h21/j28/report.md`,
  `results/h21/20261201-004543-22863/report.md`, `results/h21/j40/report.md`, `results/h21/j42/report.md`.
  `src/discovery/` holds no j30-j44 module. **No work is cited** in any of these rows, docstrings or reports. So, as
  r29 did for uncited method names, the records behind the named methods were checked: **12 records verified** at
  Crossref (all 12) and OpenAlex (8 of them), none "checked" before today. Two further names (Rao 1969 for partial
  CCA, Vostrikova 1981 for binary segmentation) were searched in OpenAlex and **not found**; neither is named in the
  repo.
- **Two code defects, reported and not fixed** (commit `c6409a45`, `docs/WHAT_BROKE.md`):
  (a) **j38 and j39's candidates are not m03's groups.** The docstring and row call them "m03 clusterings", and the
  row lists j38 standalone because "the candidates already include whole-route L8's groups". m03 standardises the PCA
  scores before Ward; `j38_verify.py` does not. Measured: only **1 of whole-route L8's 9 axes** of 5 or more routes
  is a candidate (best-match Jaccard of the other 8: 0.56 to 0.86; the 12-route axis 0.857). With standardised scores
  all 9 would be candidates (Jaccard 1.0), and there would be 107 candidates, not 123. The route-L8 partitions agree
  at adjusted Rand 0.03 to 0.46 over cuts 2 to 10.
  (b) **j36's kept fits are two-state cycles cut by the cap.** The report said every fit hit the 30-round cap.
  Measured: 5 of 11 starts converged at K 2, 1 of 11 at K 3, 0 of 11 at K 5, and the selection rule kept a
  non-converged start at every K. Each kept start alternates between two states (34, 12 and 21 routes swap every
  round). With a 31-round cap the kept partitions agree with the scored ones at **adjusted Rand 0.37 / 0.81 / 0.24**
  (K 2 / 3 / 5), and K 5 keeps a different start (10, not 8). The mean held-out best score fell in 13 to 17 of the 30
  rounds, so the rounds are not an EM.
- **Wording errors and imprecisions, noted** (none changes an axis or a score):
  (c) j31's reason reverses a direction: `diag/j31_reason.py` regresses behaviour **on** j30's residuals (R² 0.567
  against 0.376 for the raw view), not residuals on kinematics.
  (d) j44's reason says the weight t (T − t) / T "favours splits near the middle". Under no change the statistic has
  the same expected value at every split and its maximum lands in the outer 20% of each side 45.5% of the time,
  against 29.3% for a uniform split (simulated). The rest of the reason holds in a toy.
  (e) j40's report said "a seed rerun would give the same axes". The seed drives PCA's randomized solver and the
  randomized SVD inside `nndsvda`: `--seed 1` and `--seed 2` give different axis files, nearly the same at K 2, 3, 5
  and different at K 10 (adjusted Rand 0.45 to 0.71). Fixed in the report.
  (f) j38's top-10 AUROC is 0.991 to 1.000 (`axes/j38.json`); the row, j39's reason and the report's reading said
  0.993. Reading fixed; rows kept.
  (g) j41's "relative reconstruction error" (0.65, 0.52, 0.46) is the share of the squared norm left; noted.
- **Reproduced (measured):** j34's 4 axes (29, 37, 19, 5) at seed 0; j40 and j41 source files; j42, j43 and j44
  source files and split maps; the 50-frame plumbing check (m15-source exactly); j32's canonical correlations (0.951
  to 0.681); j31's and j33's reason numbers apart from (c); j38's 123 candidates.
- **Tests:** 17 passed (`tests/test_j28_scene.py`, `test_j34_consensus.py`, `test_j36_experts.py`,
  `test_j38_verify.py`, `test_j40_nmf.py`, `test_j42_changepoint.py`). `check_sealed_imports.py` passed.

## Records (uncited method names)

| Work | Method in the block | Record (checked today) | Open text or library read | Verdict |
|---|---|---|---|---|
| Hotelling 1936 | CCA, j32-j33 | Crossref 10.1093/biomet/28.3-4.321: "Relations between two sets of variates", Biometrika 28(3-4):321-377; OpenAlex W2025341678 (no abstract) | none | **record verified**. `VARIANTS.md` L2745 (j118, outside this block) still says "not yet checked"; left for the round that covers j118 |
| Vinod 1976 | ridge on each covariance, j32-j33 | Crossref 10.1016/0304-4076(76)90010-5: "Canonical ridge and econometrics of joint production", J. Econometrics 4(2):147-166 | none | **record verified**; supports the name only (body not read) |
| Monti, Tamayo, Mesirov and Golub 2003 | consensus clustering, j34 | Crossref 10.1023/A:1023949509487: Machine Learning 52(1-2):91-118; OpenAlex W1548779692 (no abstract) | ConsensusClusterPlus (Bioconductor) `R/ConsensusClusterPlus.R`: `pItem=0.8`, `finalLinkage="average"`, `hclust(as.dist(1 - fm))`, consensus = `tmp / tmpCount` with 0 where never sampled together, one matrix per k | **record verified**. j34 matches the defaults (80% draw, together / drawn together, average linkage on 1 − C) except that it pools runs with different k and algorithms into one matrix |
| Fred and Jain 2005 | evidence accumulation (j28's docstring; j34 pools k as they do) | Crossref 10.1109/TPAMI.2005.113: IEEE TPAMI 27(6):835-850; OpenAlex W2139280638 | abstract: partitions from "different values of parameters or initializations" vote into an n × n matrix, then "a hierarchical agglomerative clustering algorithm" | **record verified**. `VARIANTS.md` L2777 (j138, outside this block) calls it unverified; left for that round |
| Jacobs, Jordan, Nowlan and Hinton 1991 | "mixture of experts", j36 | Crossref 10.1162/neco.1991.3.1.79: Neural Computation 3(1):79-87; OpenAlex W2150884987 | abstract: separate networks, "each of which learns to handle a subset of the complete set of training cases" | **record verified**. j36 has no gate; a route is assigned by held-out score. The name is loose, not wrong |
| Celeux and Govaert 1992 | "hard-assignment EM", j36 | Crossref 10.1016/0167-9473(92)90042-E: "A classification EM algorithm for clustering and two stochastic versions", CSDA 14(3):315-332 | none | **record verified**. j36's rounds share CEM's assign-then-refit form, but measured they do not increase a fixed objective (b); docstring now says "EM-style", "not an EM" |
| Hanley and McNeil 1982 | AUROC standard error, j38-j39 | Crossref 10.1148/radiology.143.1.7063747: Radiology 143(1):29-36; OpenAlex W2157825442 | abstract: "closed-form expressions for the approximate magnitude of the sampling variability" | **record verified**. Formula checked by simulation (below) |
| Lee and Seung 1999 | NMF, j40-j41 | Crossref 10.1038/44565: Nature 401(6755):788-791 | none | **record verified** |
| Paatero and Tapper 1994 | NMF (positive matrix factorisation), j40-j41 | Crossref 10.1002/env.3170050203: Environmetrics 5(2):111-126 | none | **record verified** |
| Boutsidis and Gallopoulos 2008 | `nndsvda` start, j40-j41 | Crossref 10.1016/j.patcog.2007.09.010: Pattern Recognition 41(4):1350-1362 (OpenAlex dates it 2007, online first) | sklearn 1.9.0 `_nmf.py` `_initialize_nmf`: `_randomized_svd(X, n_components, random_state=random_state)`; `nndsvda` fills zeros with the mean of X | **record verified**; the randomized SVD is why the seed matters (e) |
| Cichocki and Phan 2009 | sklearn's `cd` solver, j40-j41 | Crossref 10.1587/transfun.E92.A.708: IEICE Trans. Fundamentals E92-A(3):708-721 | sklearn `_update_coordinate_descent`, `shuffle=False` by default | **record verified** |
| Scott and Knott 1974 | binary splitting of means, j42-j44 | Crossref 10.2307/2529204: Biometrics 30(3):507; OpenAlex W2330210193 | abstract: groups treatment means by cluster analysis with a likelihood ratio test | **record verified**; the abstract does not name binary segmentation, so it supports the family only. The statistic itself was checked against ruptures (below) |

## Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| j30: each failing route's `win-vb` score minus the mean of its 10 nearest passing routes in behaviour space (`j28_scene.matched_residual`, row) | code; `b3_behaviour.kinematics` returns the nine named features | holds |
| j31's reason: "Kinematics predict j30's failing residuals better than the raw image view (cross-fitted R² 0.57 against 0.38)" (row, `VARIANTS.md` L1512, report table) | `diag/j31_reason.py`: `r2(f, beh[fail][:, c])`, ridge from the features to each behaviour column, averaged; rerun 0.567 / 0.376 | **direction reversed (c)**: the residuals predict behaviour. The thrust (residuals carry behaviour) holds. Distances 2.12, 0.902, 1.598 reproduce. Noted in the report and a `VARIANTS.md` note; row kept |
| j32: ridge CCA, each covariance plus 0.1 × its mean variance, whitened, SVD of the whitened cross-covariance; canonical correlations 0.95 to 0.68 (row, report) | code; Hotelling and Vinod records; rerun | holds (0.951, 0.913, 0.894, 0.811, 0.775, 0.732, 0.707, 0.681). Without the ridge they are 0.983 to 0.832 |
| j33: "partial CCA", each view loses its ridge (alpha 1) prediction from behaviour; j32's pair 1 has behaviour R² 0.72, pairs 2-8 0.05 to 0.19 | `diag/j33_reason.py` (behaviour → each canonical dimension); rerun; OLS residual for comparison | holds (0.723; 0.049 to 0.188). The ridge residual differs from the OLS residual (classical partial CCA) by 3.0% in Frobenius norm |
| j34: co-association = runs together / runs that drew both; average linkage on 1 − C; 80% of routes; half of the 896 units; 6-frame window slot (docstring, row) | code; ConsensusClusterPlus; cache shapes (896 units); `build_pool.py` checks the W = 6 rebuild against the cache window slot | holds; noted that per-k matrices are pooled |
| j34: only 4 candidates pass, sizes 29, 37, 19, 5 (row) and "whether a second seed gives the same 4 groups was not run" (report) | rerun seeds 0, 1, 2 | seed 0 reproduces. **Measured:** seed 1 keeps 5 axes (29, 48, 37, 19, 62), seed 2 keeps 2 (34, 37); seed 0's 29-, 37- and 19-route axes recur exactly under seed 1 (Jaccard 1.0), and under seed 2 at 0.85, 1.0, 0.56; the 5-route axis under neither (0.0). Report updated |
| j36: "hard-assignment EM"; "no fit converged (all hit the 30-round cap, so assignments oscillate)" (docstring, row, report) | rerun of all 33 starts with the round history | **imprecise; documented (b).** Kept fits are period-2 cycles; other starts converged; cap parity changes the answer. Docstring, report reading and Unverified updated; row kept |
| j36: input is j26's, 13 position directions removed, 19 dimensions | `axes/j36-source.json` `position_directions_removed` 13 | holds |
| j38: candidates are "m03 clusterings (standardise, PCA 32 on all routes, Ward on the failing routes)"; standalone "the candidates already include whole-route L8's groups" (docstring, row) | `cache_methods.py` main: `features = standardise(embed(...))` before `axes_from`; rerun against `axes/route-L8.json` | **wrong; documented (a).** Docstring now says "m03-like ... unlike m03, the PCA scores are not standardised" |
| j38: Hanley-McNeil standard error, AUROC minus SE | code: Q1 = A/(2 − A) with n_pos − 1, Q2 = 2A²/(1 + A) with n_neg − 1; Monte Carlo under exponential scores (20,000 draws each) | holds: 0.0699 vs 0.0702 (A 0.8, 15 vs 159), 0.0686 vs 0.0683 (0.95, 5 vs 169), 0.0343 vs 0.0345 (0.9, 38 vs 136); swapping the counts gives 0.047, 0.025, 0.023 |
| j38: 123 candidates; AUROC quantiles 0.822 / 0.921 / 0.989; top 10 "AUROC 0.993 to 1.000" (row, report) | rerun of the candidate step; `j38-diagnostic.json`; `axes/j38.json` | 123 and the quantiles hold; **the top 10's lowest AUROC is 0.9906 (f)**. j39's "0.977 to 0.998" holds |
| j39: the early summary (`cache.npz` slot 2) shares no frames with the 50-frame window (docstring) | not checked against frame indices; `cache_methods.py` names slot 2 "early" | unverified here; carried |
| j40: m15's input, signed parts, NMF `nndsvda`, unit-length atoms, dominant atom (docstring, row) | code; sklearn 1.9.0 `_nmf.py` | holds |
| j40 report: "The fit is deterministic ... A seed rerun would give the same axes" | sklearn PCA `_fit_svd_solver` = randomized here (593 × 896, 32 components); `_initialize_nmf`; reruns with seeds 1-4 | **wrong; fixed (e).** NMF seed only: adjusted Rand 1.0 at K 2, 3, 5 and 0.45 to 0.71 at K 10; PCA and NMF seed: 0.98 to 1.0 at K 2, 3, 5 |
| j41: NMF hit its 5000-iteration cap at K 10; relative reconstruction error 0.65 / 0.52 / 0.46 at K 2 / 8 / 12 (row) | rerun with `n_iter_`; `diag/j40_diag.py` | cap holds (K 10 only; K 2, 3, 5, 8, 12 stop at 246, 684, 311, 556, 660). **The error is the squared share (g)**: ‖X − WH‖² / ‖X‖² |
| j42: the statistic t (T − t) / T · |mean before − mean after|², "one step of binary segmentation" (docstring, row, report) | ruptures `costs/costl2.py` (`var(axis=0).sum() * (end - start)`) and `detection/binseg.py` (`gain = error(start, end) - error(start, bkp) - error(bkp, end)`); numeric check on a real route | holds: equal to the l2 gain to 1.7e-13 |
| j42: with a 50-frame window the script gives m15-source's axes exactly (report) | rerun | holds (95.6% of routes have all 50 frames; the shortest has 21) |
| j42-j44 split statistics: median 23 frames from the end (quartiles 11, 33); local jump median 24 (10th to 90th 5 to 44), same frame on 34%, within 5 on 65% | rerun; stored `frames_from_split_to_end` | holds (equal maps) |
| j44's reason: t (T − t) / T "favours splits near the middle ..., so a short event near the end can lose to a slow drift" (row) | algebra (under no change, E|Δ|² ∝ T / (t (T − t)), so the statistic's mean is constant in t); simulation | **imprecise (d)**: no-change maxima sit in the outer 20% of each side 45.5% of the time (uniform 29.3%), middle 20% 14.6% (uniform 22.0%). A late short event's gain grows with its length: with a shift of 2 in the last 5 frames, noise SD 0.5 and a drift of 2, the split finds it in 77.8% of draws, the local jump in 97.5% (98.1% and 97.7% at 8 frames). Real j42 splits: median at 0.54 of the valid frames, 38.8% in the outer 20% of each side |

## Fixes applied (commit `c6409a45`)

All are marked 2026-12-20 with a pointer to this audit. No code changed.

1. `j36_experts.py` docstring: "EM-style ... not an EM"; an audit note on convergence counts, the two-state cycles,
   the cap-parity rerun and the two records.
2. `j38_verify.py` docstring: "m03-like ... unlike m03, the PCA scores are not standardised"; an audit note with the
   candidate measurements and the Hanley-McNeil simulation.
3. `j40_nmf.py` docstring: an audit note on the seed, the iteration cap and the NMF records.
4. `j42_changepoint.py` docstring: an audit note on the ruptures equivalence and the no-change argmax.
5. `j34_consensus.py` docstring: an audit note on ConsensusClusterPlus and Fred and Jain, and the seed reruns.
6. `results/h21/20261201-004543-22863/report.md`: the AUROC range in the j38 reading (0.991); the j36 reading's
   convergence sentence; the Unverified bullets for j36 and j34 now carry the measurements; a new bullet for (a).
7. `results/h21/j28/report.md`: an audit note below the recipe table (c), with the CCA records and the j33 residual
   comparison.
8. `results/h21/j40/report.md`: the "Random starts" bullet corrected (e); a bullet defining the error (g).
9. `results/h21/j42/report.md`: a bullet on j44's reason (d) and a plumbing recheck bullet.
10. `VARIANTS.md`: one dated audit note after each of the three sections' closing paragraphs (L1523, L1550, L1589 at
    b5c31585). The tagged rows are unchanged.
11. `docs/WHAT_BROKE.md`: two entries, (a) and (b).

Left as they are (tagged rows): j31's reason, j36's "no fit converged", j38's "AUROC 0.993 to 1.000" and its
standalone reason, j39's "0.993 or more", j41's error figures and j44's reason. Each is true of the run as recorded
apart from the wording noted above.

## Paper findings for the owner (no edit made)

- None. `grep -i` of `docs/mock-paper/neurips/main.tex` for CCA, consensus, co-association, NMF, experts, change
  point, Hanley and the record names finds only comment lines (L363-L364 about j118 and j138, L817 and L1743 about
  Lane T's consensus modes), and no `refs.bib` entry for any of the 12 records. j30-j44 enter only through the try
  count, which counts tries as run and stays true.

## Still open

- Bodies not read: Hotelling 1936, Vinod 1976, Monti et al. 2003 (ConsensusClusterPlus is the only evidence read for
  the defaults), Fred and Jain 2005 (abstract only), Jacobs et al. 1991 (abstract), Celeux and Govaert 1992,
  Hanley and McNeil 1982 (the formula is from memory, confirmed by simulation), Lee and Seung 1999, Paatero and
  Tapper 1994, Boutsidis and Gallopoulos 2008, Cichocki and Phan 2009, Scott and Knott 1974. No files were downloaded.
- Whether j38 with m03's own groups as candidates, or j36 with a cycle check, would score differently was not run:
  each would be a new try on H21b, and this audit scores nothing.
- j39's "shares no frames with the 50-frame window" was not checked against frame indices.
- No test catches (a) or (b); none was added, since the brief allows no code change.
- Uncovered method blocks: j16-j29 (apart from what r3 and earlier rounds covered). The next contiguous block is
  j16-j29. Outside blocks: the "not yet checked" Hotelling note at j118 and the "unverified" Fred and Jain note at j138
  can now point to this audit's records.
- Carried unchanged from r29: the Cutler and Breiman, Mørup and Hansen, Sakoe and Chiba and Bonneel bodies; r28's and
  r27's carried lists.

## Commands

```bash
# setup (RESUME-RULES.txt; the branch existed at origin/main with no earlier commits, no wip folder)
L=~/autoresearch-local; STAMP=20261220-045230-3001; B=lw/$STAMP; wt=$L/wt/$STAMP
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $B:$B 2>/dev/null; git checkout -q $B
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
# records (generic User-Agent, one request each)
curl -s -A "$UA" https://api.crossref.org/works/{10.1093/biomet/28.3-4.321,10.1016/0304-4076(76)90010-5,10.1109/TPAMI.2005.113,10.1023/A:1023949509487,10.1162/neco.1991.3.1.79,10.1016/0167-9473(92)90042-E,10.1148/radiology.143.1.7063747,10.1038/44565,10.1002/env.3170050203,10.1016/j.patcog.2007.09.010,10.1587/transfun.E92.A.708,10.2307/2529204}
curl -s -A "$UA" https://api.openalex.org/works/doi:{8 of the DOIs above}
curl -s -A "$UA" "https://api.openalex.org/works?search=partial%20canonical%20correlations%20Rao&filter=publication_year:1969"   # not found
curl -s -A "$UA" "https://api.openalex.org/works?search=Vostrikova%20detecting%20disorder%20multidimensional%20random%20processes"   # not found
# library code
curl -s -A "$UA" https://raw.githubusercontent.com/deepcharles/ruptures/master/src/ruptures/costs/costl2.py
curl -s -A "$UA" https://raw.githubusercontent.com/deepcharles/ruptures/master/src/ruptures/detection/binseg.py
curl -s -A "$UA" https://raw.githubusercontent.com/bioc/ConsensusClusterPlus/devel/R/ConsensusClusterPlus.R   # read, not run
grep -n "randomized_svd\|nndsvda\|shuffle" $(python -c "import sklearn.decomposition._nmf as m; print(m.__file__)")   # sklearn 1.9.0
# checks on real inputs (read-only scripts in the session scratchpad; label-free: activations, pass/fail flag,
# failure step, axis files of label-free methods; no manifest, routes.jsonl or key)
PYTHONPATH=src python r30_j38.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool results/h21/20261201-004543-22863/axes
PYTHONPATH=src python r30_j40.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/cache-w50.npz results/h21/j40/axes
PYTHONPATH=src python r30_j42.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool/frames.npz results/h21/j42/axes
PYTHONPATH=src python r30_j36.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool results/h21/20261201-004543-22863/axes/j36-source.json
PYTHONPATH=src python r30_j36b.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool results/h21/20261201-004543-22863/axes/j36-source.json   # 31-round cap
PYTHONPATH=src python r30_j34.py docs/research/experiments/f2d-dev-simlingo results/savio/f2d-h21b/pool results/h21/20261201-004543-22863/axes   # also j32/j33 CCA
python r30_hm.py docs/research/experiments/f2d-dev-simlingo   # Hanley-McNeil vs Monte Carlo
PYTHONPATH=src python results/h21/j28/diag/j31_reason.py; PYTHONPATH=src python results/h21/j28/diag/j33_reason.py   # print only; no file changed
# docstring-only check, tests and guard
python ast_same.py docs/research/experiments/f2d-dev-simlingo/{j34_consensus,j36_experts,j38_verify,j40_nmf,j42_changepoint}.py   # True x5
PYTHONPATH=src python -m pytest -q tests/test_j28_scene.py tests/test_j34_consensus.py tests/test_j36_experts.py tests/test_j38_verify.py tests/test_j40_nmf.py tests/test_j42_changepoint.py   # 17 passed
python scripts/check_sealed_imports.py
```
