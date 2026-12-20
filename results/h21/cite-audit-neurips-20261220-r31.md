# Citation audit round 31: method block j16-j29, 2026-12-20

Scope: the citations, method attributions and implementation claims of methods j16 to j29 (frame-to-frame change
j16-j17, an all-route Gaussian mixture j18-j19, a contrastive route encoder j20-j21, a per-frame sparse dictionary
j22-j23, autoregressive surprise j24-j25, cross-fitted probe attributions j26-j27, co-association fusion j28-j29).
Worker branch `lw/20261220-055336-3101`, cloned from `~/autoresearch-local/land` at 9a66bec2 (origin/main). Line
numbers are those of 9a66bec2. `docs/paper/`, `docs/mock-paper/`, `research/findings.md`, `gaps/sealed/` and UniAD
files were not touched. No algorithm, score or tagged row changed: every edit is to a module docstring, a report, an
untagged note in `VARIANTS.md` or `docs/WHAT_BROKE.md`, and the four edited modules parse to the same syntax tree as
9a66bec2 (`ast.dump` with docstrings removed: True for `j18_gmm.py`, `j20_ssl.py`, `j22_dict.py`, `j26_attr.py`).

Status: done.

## Summary

- **Sources.** `VARIANTS.md` L1141-L1219 (j18-j19, j16-j17), L1302-L1416 (j24-j25, j22-j23, j20-j21), L1427-L1496
  (j26-j27) and L1498-L1532 (j28-j29); the modules `j16_change.py`, `j18_gmm.py`, `j20_ssl.py`, `j22_dict.py`,
  `j24_ar.py`, `j26_attr.py` and `j28_scene.py` in `docs/research/experiments/f2d-dev-simlingo/`; the reports in
  `results/h21/j16/`, `j18/`, `j20/`, `j22/`, `j24/`, `j26/` and `j28/`. `src/discovery/` holds no j16-j29 module.
  **One passage cites work**: j26's Idea bullet names InfEmbed (Wang et al., NeurIPS 2023) and Domino. As r29 and r30
  did for uncited method names, the records behind the named methods were also checked: **12 records verified** at
  Crossref (8) or the arXiv API (4), 7 of them also at OpenAlex. One name (gradient times input, usually credited to
  Shrikumar et al.) was not settled: the arXiv abstract of 1605.01713 does not describe it.
- **Two code defects, reported and not fixed** (commit 57bbc260, `docs/WHAT_BROKE.md`):
  (a) **j22 and j23's dictionaries trained 0.88 of one pass, not 20 epochs.** `--epochs` is sklearn's `max_iter`, a
  cap. The default early stop (`tol` 1e-3 on the per-atom dictionary change) ended every fit, seeds 0 to 3, after
  **101 minibatch steps of 256 frames** (29,279 frames, 115 steps per pass; `n_iter_` 1). With both stops off, 20
  passes (2,300 steps) lower the objective per frame from **6.68 to 6.62**, and the source axes match the scored ones
  at **best-match Jaccard 0.34 to 1.0** (median 0.80).
  (b) **j18's BIC choice rests on singular components.** The chosen full-covariance K 12 fit has **4 components of
  15, 19, 20 and 32 routes** in 32 dimensions, fewer than the 33 a full covariance needs. Their smallest covariance
  eigenvalue is exactly sklearn's `reg_covar` (1e-6). Those 86 routes add **+4,967 to a total log-likelihood of
  +763**. With `reg_covar` 1e-4 or 1e-3 BIC picks full K 8 (**adjusted Rand 0.258** with the scored partition), with
  1e-2 diagonal K 12 (0.312), with 1e-1 diagonal K 12 (0.423). The same collapse sets the "most atypical first" order:
  the three smallest components have the highest mean log density (67.1, 80.8, 97.0) and rank last, the 15-route,
  14-failing one at the end, which is j19's stated reason.
- **Wording errors and imprecisions, fixed or noted** (none changes an axis or a score):
  (c) j26's docstring said "four targets"; measured, steps to the route's end has range 0 on the 419 passing routes, so
  **3 targets** are fitted, as the row says. Fixed.
  (d) j26's Idea ("InfEmbed ... and Domino cluster per-example explanations") fits InfEmbed, whose abstract describes
  K-means on influence embeddings, but not Domino, whose abstract describes cross-modal embeddings and an error-aware
  mixture model. Fixed in the report; noted in `VARIANTS.md` (protocol bullet kept).
  (e) j24's report said "about 27,000 frame pairs"; measured **28,093**. Fixed. Its one-step R² 0.896 is the
  variance-weighted R² over the 16 outputs; the unweighted mean is 0.809. Noted.
  (f) j29's reason gives within co-association 0.61, 0.66, 0.81, 0.98 for whole-route L8's 8-, 12-, 5- and 3-route
  groups; those are square-block means with the diagonal (1.0) included. Off the diagonal, as j29's cohesion counts
  it: **0.549, 0.625, 0.768, 0.977**. The reason still holds. Noted.
  (g) j18's "mixture seeds 1 to 5" also seed the randomized PCA in `embed()` (sklearn picks `randomized` for 593 × 896);
  the effect is small (smallest principal-angle cosine 0.99967 and 0.99987 for seeds 1 and 2). Noted.
- **Reproduced (measured):** the stored source axes of j16, j17, j18, j22, j23, j24, j25, j26, j28 and j29 (all equal);
  j20's embedding by a full retrain (sha256 equal, loss 2.709 → 0.145); j22's 3.48 atoms per frame and 0 unused atoms;
  j24's 0.896, the residual-norm profiles and j25's 0.459 / 0.010 split shares; j26's 13 directions and AUROC 0.9295.
- **Tests:** 30 passed (`tests/test_j16_change.py`, `test_j18_gmm.py`, `test_j20_ssl.py`, `test_j22_dict.py`,
  `test_j24_ar.py`, `test_j26_attr.py`, `test_j28_scene.py`). `check_sealed_imports.py` passed.

## Records

| Work | Method in the block | Record (checked today) | Abstract or open text read | Verdict |
|---|---|---|---|---|
| Wang, Adebayo, Tan, Garcia-Olano and Kokhlikyan 2023 | InfEmbed, cited in j26's Idea | Crossref 10.52202/075280-1809: "Error Discovery By Clustering Influence Embeddings", NeurIPS 36:41765-41777; OpenAlex W7133226997 | "applying K-Means clustering to a novel representation we deem influence embeddings" | **record verified** (as r12, r17); supports j26's use |
| Eyuboglu et al. 2022 | Domino, cited in j26's Idea | arXiv 2203.14960v3, 8 authors, comment "ICLR 2022 (Oral)" | "leverages cross-modal embeddings and a novel error-aware mixture model" | **record verified**; **does not support** "clusters per-example explanations" (d) |
| Chen, Kornblith, Norouzi and Hinton 2020 | SimCLR / NT-Xent, j20-j21 | arXiv 2002.05709v3, comment "ICML'2020" | a "learnable nonlinear transformation between the representation and the contrastive loss substantially improves" the representation | **record verified**; the loss matches `nt_xent` (2N rows, self masked, other view as target). j20 clusters the head output, not a pre-head layer; noted |
| Wang and Liu 2021 | temperature and uniformity, j21's reason (uncited) | Crossref 10.1109/CVPR46437.2021.00252: "Understanding the Behaviour of Contrastive Loss", CVPR 2021:2495-2504; OpenAlex W3175593095 | "We build relations between the uniformity and the temperature τ"; the direction is in the body, not read | **record verified**; direction checked by measurement instead (below) |
| Wang and Isola 2020 | uniformity measure used by this audit | arXiv 2005.10242v10, journal comment "ICML 2020" | "uniformity of the induced distribution of the (normalized) features on the hypersphere" | **record verified** |
| Schwarz 1978 | BIC, j18-j19 | Crossref 10.1214/aos/1176344136: "Estimating the Dimension of a Model", Ann. Statist. 6(2):461-464; OpenAlex W2146855196 | "a valid large-sample criterion" | **record verified**; first checked here (r17 listed it unread). Large-sample is not what j18's singular components give (b) |
| Dempster, Laird and Rubin 1977 | EM behind `GaussianMixture`, j18 | Crossref 10.1111/j.2517-6161.1977.tb01600.x: JRSS B 39(1):1-22 | none | **record verified** |
| Mairal, Bach, Ponce and Sapiro 2009 | online dictionary learning (`MiniBatchDictionaryLearning`), j22-j23 | Crossref 10.1145/1553374.1553463: ICML 2009:689-696; OpenAlex W2005876975 | "a new online optimization algorithm for dictionary learning, based on stochastic approximations" | **record verified** |
| Efron, Hastie, Johnstone and Tibshirani 2004 | LARS (`lasso_lars`), j22-j23 | Crossref 10.1214/009053604000000067: "Least angle regression", Ann. Statist. 32(2):407-499 | none | **record verified** |
| Ravfogel, Elazar, Gonen, Twiton and Goldberg 2020 | "iterative nullspace projection", j26-j27 | Crossref 10.18653/v1/2020.acl-main.647: ACL 2020:7237-7256; OpenAlex W3016682301 | "repeated training of linear classifiers that predict a certain property ..., followed by projection of the representations on their null-space" | **record verified**; j26 removes ridge-regression weight directions for continuous targets, one per round. Name loose, not wrong |
| Ward 1963 | Ward linkage, every row in the block | Crossref 10.1080/01621459.1963.10500845: JASA 58(301):236-244 | none | **record verified** |
| Fred and Jain 2005 | evidence accumulation, j28-j29 | verified by r30 (Crossref 10.1109/TPAMI.2005.113) | r30 | not re-fetched; j28 uses Ward on the co-association embedding where the abstract says "a hierarchical agglomerative clustering algorithm" |
| Shrikumar et al. 2016 | gradient times input, j26 (uncited) | arXiv 1605.01713v3 (older DeepLIFT version) | the abstract describes DeepLIFT only | **not settled**; no attribution is made in the repo, so nothing to fix |

## Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| j16: one RMS scale and unwhitened PCA 16 on all frames as j09; six step statistics; standardised; Ward 2/3/5 (docstring, row) | code; `j09_hmm.scale_and_project` (`svd_solver="full"`) | holds; axes reproduce (j16, j17) |
| j17: net displacement block, each block standardised and divided by sqrt(width) (m06) | code | holds |
| j18: m15's features (standardise, PCA 32, standardised scores); lowest BIC over K {4, 6, 8, 12} × {diag, full}; picked full, K 12 (docstring, row, report) | rerun with BIC table: full-12 41,452, full-8 42,326, full-6 45,857, diag-12 46,764 ... diag-4 51,368; all 8 fits converged in 5 to 24 iterations | choice reproduces; **rests on singular components (b)** |
| j18: components ranked by mean log density, most atypical first (docstring, row) | rerun: order by density with sizes; covariance eigenvalues | holds as code; the order is driven by (b) |
| j18: "Mixture seeds 1 to 5" (row, report) | `cache_methods.embed` seeds the PCA too; principal angles | **imprecise (g)**, small effect |
| j19's reason: the compact 14-of-15 component "ranks last and falls outside the top 10" (row) | rerun | holds as stated (density 97.0, last of 12; 11 components have failing routes); the cause is (b) |
| j20: NT-Xent (SimCLR) with temperature, Conv1d encoder, padding masked (docstring, report) | code; SimCLR abstract; retrain at defaults; the 26 short routes rerun alone in a tensor of their own length and right-aligned in 50 | holds: embedding sha256 equal; short routes' embedding cosine to stored 0.9993 or more alone (median 0.9998), 0.9986 or more right-aligned, against a median nearest-neighbour cosine of 0.673 |
| j21's reason: "A low temperature pushes routes to spread evenly over the sphere" (row, report) | Wang and Liu record; stored embeddings, uniformity log mean exp(−2‖x − y‖²) | consistent: temperature 0.1 gives −3.700 (seeds 1-3: −3.696, −3.676, −3.709), 0.5 gives −3.533 (lower is more even). j20 cut 2 is 64 / 110, j21 37 / 137 (reproduced) |
| j22: "20 epochs" (row, report); docstring `--epochs` | sklearn 1.9.0 `_dict_learning.py` `_check_convergence` (tol 1e-3, `max_no_improvement` 10; first 100 steps exempt); `n_steps_` at seeds 0-3 | **wrong (a)**: stopped at step 101 by the tol rule (tol 0 alone: 193 steps by `max_no_improvement`) |
| j22: codes by lasso_lars at the same alpha, "the training objective" (docstring) | sklearn `_minibatch_step` (cost 0.5‖X − UD‖² + alpha‖U‖₁, codes by `_sparse_encode(algorithm="lasso_lars")`); `_sparse_encode` divides alpha by n_features for LassoLars in both paths | holds |
| j22: 3.48 atoms per frame over 29,279 frames, none empty, every atom used (row, report) | rerun | holds (3.4767; full 20-pass fit: 3.37) |
| j23's reason: late-speed correlations of the share and change blocks (row) | not rerun (reads `ego_speed`, a behaviour field; the value is not a label but was outside this audit's checks) | carried, unverified here |
| j24: ridge VAR(2), unpenalised intercept, residual from the third frame; blocks weighted as m06 (docstring, row) | code; sklearn `Ridge(fit_intercept=True)` | holds; axes reproduce (j24, j25) |
| j24 report: "about 27,000 frame pairs against 33 inputs" | rerun: 29,279 frames − 2 × 593 | **28,093 (e)**; fixed. Alpha 1 is 1.05e-3 of the smallest eigenvalue (956.5) of the centred input cross-product, so the alpha checks moving nothing is expected |
| j25: one-step R² 0.896; residual norm over failing routes' last 12 frames 2.39 to 3.29, passing 2.24 to 2.45; first split 89 / 85 with block shares 0.459 / 0.010 (row, report) | rerun | holds; R² is variance-weighted (unweighted 0.809) |
| j24: "mean of the last 10 norms minus mean of the first 10" | rerun | holds; for the 2 routes with fewer than 20 residuals the two sets overlap |
| j26: window, position targets, iterative removal with ridge, cross-fitted R² below 0.05, cap 16 (docstring, row) | code; rerun | holds: 3 targets (c), first-round R² 0.338 / 0.778 / −0.102, last 0.001 / 0.046 / −0.006, 13 directions |
| j26: MLP probe, balanced BCE, 5 contiguous folds, gradient × input divided by the fold RMS; out-of-fold AUROC 0.929 (row, report) | code; rerun | holds (0.9295); source axes reproduce |
| j26 report: "tests/test_j26_attr.py has 5 tests" with 7 bullets | file: 5 test functions | holds; the bullets list what the 5 tests check |
| j28: co-association over 200 k-means runs, k uniform in 2..20, one-hot memberships scaled by 1/sqrt(runs) so squared distance = 2 (1 − co-association) (docstring, row) | code; rerun: 2,236 columns, diagonal 1.0, max deviation 1.5e-15 | holds; every k-means run converged (at most 22 of 300 iterations, median 5) |
| j29's reason: within co-association 0.61, 0.66, 0.81, 0.98 against about 0.12 to the rest (row) | rerun of `diag/j29_reason.py`'s quantity with and without the diagonal | **imprecise (f)**: diagonal included; off-diagonal 0.549, 0.625, 0.768, 0.977 |

## Fixes applied (commit 57bbc260)

All are marked 2026-12-20 with a pointer to this audit. No code changed.

1. `j18_gmm.py` docstring: an audit note on (b), the convergence of the grid and (g).
2. `j20_ssl.py` docstring: an audit note on the SimCLR loss and head, the retrain, the short-route check and the
   uniformity measurement.
3. `j22_dict.py` docstring: an audit note on (a) and the lasso_lars objective.
4. `j26_attr.py` docstring: "(four targets)" now reads four pairs, three targets (c); an audit note on INLP and the
   rerun.
5. `results/h21/j18/report.md`: an audit bullet under "The fit" (b, g).
6. `results/h21/j20/report.md`: an audit paragraph before "Compute".
7. `results/h21/j22/report.md`: "20 epochs" now "at most 20 epochs (`max_iter` 20)"; an audit bullet (a).
8. `results/h21/j24/report.md`: 28,093 frame pairs (e); the R² definition.
9. `results/h21/j26/report.md`: the Idea bullet corrected (d).
10. `results/h21/j28/report.md`: an audit note on j29's reason (f) before the recipe table.
11. `VARIANTS.md`: one dated note after the closing paragraph of the j18-j19, j22-j23, j20-j21, j26-j27 and j28-j39
    sections (after L1179, L1381, L1412, L1496, L1531 at 9a66bec2). Tagged rows and protocol bullets unchanged.
12. `docs/WHAT_BROKE.md`: two entries, (a) and (b).

Left as they are (tagged rows or committed protocol): j18's "Picked full covariance, K 12", j19's reason, j22's
"20 epochs", j26's Idea bullet, j29's reason. Each records the run as made; the notes above say what they miss.

## Paper findings for the owner (no edit made)

- None. `grep -i` of `docs/mock-paper/neurips/main.tex` for the block's method names and j16-j29 finds only InfEmbed
  at L191, a use r13 and r17 already checked (slices where a model underperforms), and running-count comments. No
  `refs.bib` entry exists for any record above apart from `wang2023infembed`.

## Still open

- Bodies not read: all 12 records (abstracts only where quoted). Wang and Liu's direction (small temperature, more
  uniform) is taken from this audit's measurement, not their text.
- Whether j22 with a full 20-pass dictionary, or j18 with a covariance floor chosen on purpose, would score
  differently was not run: each would be a new try on H21b, and this audit scores nothing.
- j23's late-speed correlations (r 0.53, 0.17) were not rerun.
- No test catches (a) or (b); none was added, since the brief allows no code change.
- Uncovered method blocks: none between j16 and j75 after this round, by the r26-r31 coverage lists. Outside blocks:
  the "not yet checked" Hotelling note at j118 and the "unverified" Fred and Jain note at j138 (from r30).
- Carried unchanged from r30, r29, r28 and r27: their lists of unread bodies.

## Commands

```bash
# setup (RESUME-RULES.txt; the branch did not exist yet, so it was made at origin/main 9a66bec2; no wip folder)
L=~/autoresearch-local; STAMP=20261220-055336-3101; B=lw/$STAMP; wt=$L/wt/$STAMP
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land $B:$B 2>/dev/null; git checkout -q $B || git checkout -q -b $B origin/main
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
# records (generic User-Agent, one request each)
curl -s -A "$UA" https://api.crossref.org/works/{10.52202/075280-1809,10.1109/CVPR46437.2021.00252,10.1145/1553374.1553463,10.1214/009053604000000067,10.1214/aos/1176344136,10.18653/v1/2020.acl-main.647,10.1080/01621459.1963.10500845,10.1111/j.2517-6161.1977.tb01600.x}
curl -s -L -A "$UA" "https://export.arxiv.org/api/query?id_list=2002.05709,2203.14960,2005.10242,1605.01713&max_results=5"
curl -s -A "$UA" https://api.openalex.org/works/doi:{10.52202/075280-1809,10.1109/CVPR46437.2021.00252,10.18653/v1/2020.acl-main.647,10.1145/1553374.1553463,10.1214/aos/1176344136}
# library code (installed sklearn 1.9.0, read only)
grep -n "regularization) / n_features\|max_no_improvement\|n_steps_" $(python -c "import sklearn.decomposition._dict_learning as m; print(m.__file__)")
# checks on real inputs (read-only scripts in the session scratchpad; label-free: activations, step arrays, the
# pass/fail flag and failure step, stored axis files and embeddings; no manifest, routes.jsonl or key)
P=results/savio/f2d-h21b/pool; D=docs/research/experiments/f2d-dev-simlingo
PYTHONPATH=src python r31_j18.py $D $P/cache-w50.npz results/h21/j18/axes      # BIC table, sizes, eigenvalues, PCA seed
PYTHONPATH=src python r31_j18b.py $D $P/cache-w50.npz                          # reg_covar 1e-6 to 1e-1
PYTHONPATH=src python r31_j22.py $D $P/frames.npz results/h21/j22/axes         # n_steps_, seeds 0-3, full 20 passes
PYTHONPATH=src python r31_j22b.py $D $P/frames.npz                             # which stop fires; objective
PYTHONPATH=src python r31_j24.py $D $P/frames.npz results/h21/j24/axes results/h21/j16/axes   # j24/j25 and j16/j17
PYTHONPATH=src python r31_j26.py $D $P/frames.npz $P/cache.npz results/h21/j26/axes
PYTHONPATH=src python r31_j20.py $P/frames.npz results/h21/j20/axes results/h21/j20/seeds    # uniformity, cut 2
PYTHONPATH=src python r31_j20b.py $D $P/frames.npz results/h21/j20/axes      # retrain (96 s), short-route check
PYTHONPATH=src python r31_j28.py $D $P results/h21/j28/axes; PYTHONPATH=src python r31_j28b.py $D $P
# docstring-only check, tests and guard
python ast_same.py $D/{j18_gmm,j20_ssl,j22_dict,j26_attr}.py   # True x4 against 9a66bec2
PYTHONPATH=src python -m pytest -q tests/test_j18_gmm.py tests/test_j20_ssl.py tests/test_j22_dict.py tests/test_j26_attr.py tests/test_j16_change.py tests/test_j24_ar.py tests/test_j28_scene.py   # 30 passed
python scripts/check_sealed_imports.py
```
