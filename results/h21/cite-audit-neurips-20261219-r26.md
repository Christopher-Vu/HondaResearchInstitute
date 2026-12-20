# Citation audit round 26: method block j93-j112 and mock-paper Section 2, 2026-12-19

Scope: (1) the citations and method attributions of one j-method block that no earlier audit covered, j93 to j112;
(2) every `\citep` and `\citet` in Section 2 (Related work) of `docs/mock-paper/neurips/main.tex`, checked against
`refs.bib`, the evidence ledger and the cited works' records and abstracts. Worker branch `lw/20261219-215252-2601`,
cloned from `~/autoresearch-local/land` at a5f91a62 (origin/main). Line numbers are those of a5f91a62.
`docs/paper/`, `docs/mock-paper/`, `gaps/sealed/` and UniAD files were not touched. No algorithm, score or table row
changed: every edit is to a docstring, a report or a `VARIANTS.md` recipe bullet, and the four module bodies parse to
the same syntax tree as before (`ast.dump` with docstrings removed, compared).

Status: done.

## Summary

- **Task 1: block j93-j112.** It holds 8 scored rows: j93-j94 (isolation-tree mass dissimilarity), j98-j99 (OPTICS
  xi), j103-j104 (Haar wavelet energy) and j108-j109 (LDA topics over quantised frames). The other 12 ids were never
  used. **5 outside works, 5 records verified** today at Crossref and OpenAlex: Ting et al. 2016, Liu, Ting and Zhou
  2008, Ankerst et al. 1999, Percival and Walden 2000, and Blei, Ng and Jordan 2003. **2 wording errors fixed**
  (commit `812f79d5`):
  (a) j98 said "a route's reachability is at least its core distance". In OPTICS the reachability of a route is at
  least the core distance of the walked route it is reached from, not its own. On j98's own 174 failing routes, **115
  of the 173 finite reachabilities are below the route's own core distance** (measured today).
  (b) j103 called its level energy "the wavelet variance" of Percival and Walden and its transform "the standard
  wavelet-variance estimator". Its coefficients are Percival and Walden's maximal-overlap coefficients times 2^(j/2),
  so its level energy is **2^j times** their wavelet variance (checked numerically today, `np.allclose` True at all
  4 levels). The factor is the same for every route, so it drops out of the standardised log profile and no group or
  score changes. One sentence that reads the raw energy shares ("most movement is slow") now gives the shares in both
  scalings.
  The citation-status notes of j93, j98, j103 and j108 now say "record verified". 0 claims found wrong against a
  source apart from (a) and (b).
- **Task 2: Section 2.** 19 citation commands carry 24 key uses of 22 distinct keys (L187-L226). **22 of 22 records
  match** today (11 at Crossref and 17 through the arXiv API; 6 were checked both ways). **24 of 24 uses are
  supported** by the abstracts read today. **0 unsupported uses, 0 new wording proposals.** Three items stay open from
  earlier rounds (below), one of them an optional addition that only the owner can decide.
- **Tests:** 21 passed (`tests/test_j93_isolation.py`, `test_j98_optics.py`, `test_j103_wavelet.py`,
  `test_j108_topics.py`). `check_sealed_imports.py` passed.

## Task 1: j93 to j112

**Which block, and why.** Grepping every `results/h21/cite-audit*.md` for j-ids finds j09, j15, j45, j46, j58, j68,
j71, j76, j78, j79, j83, j85-j87, j91, j92, j98, j99, j103, j113, j114, j118, j123, j128, j133, j138, j143-j145,
j148, j149, j153, j154, j158, j159, j162-j164, j168, j169, j173, j174, j178, j183, j188, j189, j193 and j194. j98 and
j99 appear only in r23, as a comparison inside j188's item ("cuts valleys of a reachability plot"), and j103 only in
r25, as a comparison inside j158's Haar item. Neither had its own citation checked. So j93 to j112 is the one block
between the audited j91-j92 and j113 that no audit covered. It is `VARIANTS.md` L2615-L2714, with
`src/discovery/j93_isolation.py`, `j98_optics.py`, `j103_wavelet.py`, `j108_topics.py` and the reports in
`results/h21/j93/`, `j98/`, `j103/` and `j108/`. Blocks still uncovered: most of j16-j69 and j74-j75.

### Records (Crossref, with OpenAlex agreeing on title, authors, venue and pages)

| Work, as the repo gives it | Record | Abstract (OpenAlex or publisher page) | Verdict |
|---|---|---|---|
| Ting et al. 2016 (j93, j94) | Crossref 10.1145/2939672.2939779: "Overcoming Key Weaknesses of Distance-based Neighbourhood Methods using a Data Dependent Dissimilarity Measure", Kai Ming Ting, Ye Zhu, Mark Carman, Yue Zhu, Zhi-Hua Zhou, KDD '16, pp. 1205-1214 | "introduces the first generic version of data dependent dissimilarity" | **record verified**. The abstract does not define the mass of the smallest covering region, and OpenAlex lists no open full text |
| Liu, Ting and Zhou 2008 (j93, j94) | Crossref 10.1109/ICDM.2008.17: "Isolation Forest", Fei Tony Liu, Kai Ming Ting, Zhi-Hua Zhou, ICDM 2008, pp. 413-422 | "explicitly isolates anomalies"; "exploit sub-sampling" | **record verified** |
| Ankerst et al. 1999 (j98, j99) | Crossref 10.1145/304182.304187: "OPTICS", Mihael Ankerst, Markus M. Breunig, Hans-Peter Kriegel, Jörg Sander, SIGMOD '99, pp. 49-60 (also SIGMOD Record 28(2):49-60, 10.1145/304181.304187) | "creates an augmented ordering of the database representing its density-based clustering structure" | **record verified** (record and abstract) |
| Percival and Walden 2000 (j103, j104) | Crossref 10.1017/CBO9780511841040: "Wavelet Methods for Time Series Analysis", Donald B. Percival, Andrew T. Walden, Cambridge University Press, 2000 (monograph). Chapters: "The Maximal Overlap Discrete Wavelet Transform", pp. 159-205; "The Wavelet Variance", pp. 295-339 | chapter 8 (OpenAlex): the DWT and MODWT "decompose the sample variance of a time series on a scale-by-scale basis" | **record verified**; the book was not read |
| Blei, Ng and Jordan 2003 (j108, j109) | no DOI (JMLR); OpenAlex W1880262756 and the JMLR page: "Latent Dirichlet Allocation", David M. Blei, Andrew Y. Ng, Michael I. Jordan, JMLR 3(Jan):993-1022, 2003 | "each item of a collection is modeled as a finite mixture over an underlying set of topics" | **verified** (record and abstract) |

### Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| Isolation tree: random coordinate, uniform threshold between the node's minimum and maximum, depth ceil(log2 psi) (j93 docstring, VARIANTS j93 recipe) | sklearn 1.9.0 `IsolationForest`, which cites Liu et al. 2008: "randomly selecting a feature and then randomly selecting a split value between the maximum and minimum values"; `max_depth = int(np.ceil(np.log2(max(max_samples, 2))))` | **supported** by the library that names the paper. Liu's body was not read |
| D_mass = mass of the lowest node holding both routes, the fraction of all failing routes reaching it, averaged over trees (j93) | the Ting et al. 2016 abstract (above) | **not checked**: the abstract names a data-dependent dissimilarity but not this definition, and the body is closed. The zero diagonal is j93's own convention (average linkage never reads the diagonal); j93 does not attribute it |
| "each next route is the one closest to the routes already walked, and a route's reachability is at least its core distance" (j98 docstring, report L13-16, VARIANTS j98) | sklearn 1.9.0 `_set_reach_dist`: `rdists = np.maximum(dists, core_distances_[point_index])` over the processed point; and j98's own fit on its real input | **wrong as worded; fixed.** A route's reachability is the smallest, over walked routes o, of max(core(o), d(o, route)), so it is at least the core distance of o. Measured on j98's 174 failing routes: 115 of 173 finite reachabilities are below the route's own core distance; all 173 are at least their predecessor's core distance; the formula reproduces sklearn's `reachability_` exactly at every position |
| core distance = distance to the 4th nearest neighbour, itself included (j98) | the same fit: core distances equal the 4th column of `NearestNeighbors(4).kneighbors` on the training points, which include the point at distance 0 | holds |
| xi: a steep drop is a fall "by a factor of at least 1 − xi" (j98) | sklearn's `_xi_cluster` tests the ratio of neighbouring reachabilities against 1 − xi | holds (the next value is at most (1 − xi) times the current one). Ankerst's definition was not read |
| maximal-overlap Haar DWT, "the standard wavelet-variance estimator (Percival and Walden 2000)", with coefficients over √2^j so white noise has the same energy at every level (j103 docstring L12-15); "the wavelet variance" (report L33, VARIANTS j103) | waveslim's `modwt` (R; its documentation says it uses Percival and Walden's pseudocode): `ht <- dict$hpf / sqrt(2)` at every pyramid level, so the level-j Haar filter carries 1/2^j. A numpy copy of that pyramid against j103's `level_energy` on a 50 × 3 white-noise series: j103's energy = 2^j × the boundary-free MODWT mean square, `np.allclose` True at j = 1-4. White noise (200,000 samples): j103 gives 1.006, 1.000, 1.001, 0.995; the MODWT gives 0.503, 0.250, 0.125, 0.062 | **misattributed as worded; fixed.** j103's level energy is 2^j times Percival and Walden's wavelet variance. Because the profile is the log energy standardised per feature, the factor j·log 2 cancels; j104's per-route centring removes it too. So axes and scores do not change. Whether the book's unbiased estimator uses exactly the boundary-free set that j103 keeps (t ≥ 2^j − 1) was not read |
| "detail energy split 0.042, 0.086, 0.219, 0.654 ... so most movement is slow" (j103 report L57) | arithmetic on the printed shares | holds in j103's scaling only (white noise would give 0.25 each). In Percival and Walden's scaling, which splits the variance by scale, the shares are about 0.19, 0.19, 0.25 and 0.37. **Clarified** in the report; the table row is unchanged. The failing-minus-passing differences and the between-group shares are log or ratio quantities and do not depend on the scaling |
| "scales of 2, 4, 8 and 16 frames" (j103) | none read | j103 defines scale as the window of 2^j frames, and says so. Percival and Walden index level j by a scale of 2^(j−1) (from memory, not checked). This is a naming convention, not an error, and nothing was changed |
| LDA models each document as a mix of k topics, each a distribution over codewords (j108) | JMLR abstract (above) | holds |
| "sklearn's batch variational version, default priors 1/k" (j108 docstring) | sklearn 1.9.0 `LatentDirichletAllocation`: `doc_topic_prior` and `topic_word_prior` default to `1 / n_components`; `learning_method='batch'` is "Batch variational Bayes"; its references are Hoffman, Blei and Bach 2010 and Hoffman et al. 2013 | holds. The docstring and report now add that sklearn names Hoffman, Blei and Bach 2010 as its source |
| √(codeword frequencies): Euclidean distance = √2 × Hellinger (j109) | arithmetic, H(p, q) = ‖√p − √q‖/√2 | holds |
| codebook size by mean pairwise adjusted Rand index across k-means seeds (j108) | `sklearn.metrics.adjusted_rand_score` | holds; uncited and standard |

### Fixes applied (commit `812f79d5`)

All are marked 2026-12-19 with a pointer to this file. No code changed.

1. `src/discovery/j98_optics.py` docstring, `results/h21/j98/report.md` (family paragraph and Limits) and `VARIANTS.md`
   j98 family bullet: the reachability rule is restated as above, with the measured 115 of 173, and the OPTICS record
   is verified.
2. `src/discovery/j103_wavelet.py` docstring, `results/h21/j103/report.md` (Transform bullet, energy-share sentence,
   Limits) and `VARIANTS.md` j103 recipe bullet: the 2^j relation to Percival and Walden's wavelet variance, why it
   does not change the groups, and the book record.
3. `src/discovery/j93_isolation.py` docstring, `results/h21/j93/report.md` and `VARIANTS.md` j93 family bullet: both
   records verified; the report's Limits say the tree rule matches sklearn's `IsolationForest` and the mass definition
   is not checked against Ting's body.
4. `src/discovery/j108_topics.py` docstring, `results/h21/j108/report.md` and `VARIANTS.md` j108 family bullet: the LDA
   record and abstract verified; sklearn's own source named.

Small inconsistencies seen and not changed (not citations): `VARIANTS.md` gives 5, 6 and 4 passing tests for j98,
j103 and j108, and their reports give 6, 7 and 5; today's run passes 6, 7 and 5.

## Task 2: Section 2 (Related work), L181-L229

Records: Crossref today for the 11 DOIs (Spotlight, SliceLine, FACTS, InfEmbed, B2T, Gupta's IROS paper, KING, AdvSim,
ChatScene, Corso, SAFE), and the arXiv API for the 17 arXiv ids, with comments and journal references. Every title,
author list, venue, volume and page range in `refs.bib` that these sources carry matches. The PMLR pages of CAT
and RoboART and the conference pages of Domino and George come from earlier rounds (r2, r9, r13) and were not
fetched again. Proceedings pages for Swann (CoRL 2026) and Jin
(NeurIPS 2026) are still not published: the PMLR index's newest CoRL volume is 305 (CoRL 2025), and
`proceedings.neurips.cc/paper_files/paper/2026` returns 404 (both checked today). OpenAlex lists both only on arXiv.

| Line | Key(s) | Sentence claims | Abstract read today | Verdict |
|---|---|---|---|---|
| 186-187 | (uncited) + `eyuboglu2022domino` | slice discovery finds groups where a model performs poorly, so a person can name them | Domino: slices "on which a model performs poorly", "coherent (i.e. united by a human-understandable concept)" | supported |
| 187 | `eyuboglu2022domino` | uses cross-modal embeddings | "leverages cross-modal embeddings and a novel error-aware mixture model" | supported |
| 188 | `deon2022spotlight` | a general method for deep models | title; "final hidden layer of a neural network"; computer vision, NLP, recommender systems | supported |
| 189 | `sohoni2020george` | targets hidden subclasses | "hidden stratification"; "estimate subclass labels ... via clustering" | supported |
| 190 | `sagadeeva2021sliceline` | finds slices with linear algebra | title ("Linear-Algebra-based Slice Finding") | supported |
| 191-193 | `yenamandra2023facts`, `wang2023infembed`, `plumb2023planespot` | look for slices where a model underperforms | FACTS "discover underperforming data slices"; InfEmbed "slices -- on which a model under-performs"; PlaneSpot subsets "where an image classifier performs significantly worse" | supported |
| 193-194 | `kim2024b2t` | keywords from captions of the images a model gets wrong | "extract common keywords from the captions of mispredicted images" | supported |
| 197-198 | `eyuboglu2022domino` | 1,235 settings with program-generated ground-truth slices | "1,235 slice discovery settings"; "programmatically generating" read in the PDF by r13 | supported (r13's PDF quote carried) |
| 201-205 | `gupta2025caption` (`\citet`) | infer failure explanations from failed-trajectory logs with vision-language reasoning, then cluster into failure modes | "infers structured failure explanations from multimodal inputs using vision language reasoning, then clusters them ... discovering recurring failure modes"; "raw failure logs" | supported |
| 207-208 | `swann2026sparse`, `jin2026eventsae` | SAE features on VLA policies can be inspected and, in some cases, steered | Swann "causally steerable"; Jin "event-grounded ranking yields the strongest causal effects", "SAE is a sparse but imperfect intervention basis" | supported |
| 209-211 | `swann2026sparse` | Dr. VLA's per-feature statistics are the basis of B7 | r13 read Sec. 3.2 of the HTML (coverage, onset count, magnitude, run length) | supported (carried from r13) |
| 212 | `motzkus2026driving` | interpretability work has examined end-to-end driving models | "unsupervised dictionary learning as a post hoc interpretability module within state-of-the-art driving models" | supported |
| 214-215 | `babu2026depthwise` | probed the planning token of a driving VLA and pruned its decoder | "decode the planning token from every one of the 32 decoder layers"; "removal of 8 of 32 layers" | supported |
| 215-216 | `panda2026whatdotheysee` | interpreted road scenes through such models | counterfactual inpainting on the Alpamayo 1 trajectory predictor; title "Through the Eyes of Vision-Language-Action Models" | supported |
| 216-217 | `tas2025words` | extracted control vectors from motion transformers | "fit control vectors"; "motion forecasting" | supported |
| 217-218 | the six above | none of them scores the recovery of known failure groups | none of the six abstracts does | supported; r14 read Babu, Panda and Tas in full, while Swann, Jin and Motzkus rest on r13's keyword scan |
| 223-224 | `roboart2025`, `hanselmann2022king`, `wang2021advsim`, `zhang2024chatscene`, `corso2021survey` | red-teaming and scenario generation look for new failures, not group known ones | RoboART "discovering vulnerabilities of a policy"; KING, AdvSim, ChatScene generate safety-critical scenarios (titles); Corso surveys black-box safety validation (title) | supported |
| 225 | `zhang2023cat` | trains against adversarial scenarios in closed loop | "Closed-loop Adversarial Training"; "training the agent on safety-critical scenarios that are dynamically generated over time" | supported |
| 226-227 | `safe2025` | predicts that a failure will happen | "predict a single scalar indicating the likelihood of task failure" | supported |

Uses checked: 24. Unsupported: 0. New proposals: 0.

### Still open in Section 2 (owner's decision; not new)

- **Gupta et al. and RoboART also retrain on what they find** (r13 item 4, still open). Gupta's abstract says the
  taxonomies "guide targeted data collection for offline policy refinement", and RoboART's says fine-tuning with data
  from conditions predicted to be adverse "boosts baseline performance by 2-7x". Section~\ref{sec:loop} does the same
  kind of retraining, and Section 2 names only CAT for that. Optional wording, both claims from the abstracts read
  today, to follow L205: "They also use the failure modes to target data collection for policy refinement, as
  RoboART~\citep{roboart2025} does for predicted vulnerabilities and as Section~\ref{sec:loop} does here." This adds
  a claim and a line, so it was not added.
- Pages for `swann2026sparse` and `jin2026eventsae` (proceedings not out, above).
- The absence sentence (L217-218) rests on a keyword scan for Swann, Jin and Motzkus (r13), not a full read.

## Still open

- Bodies not read: Ting et al. 2016 (the mass definition, the tree depth and the subsample used there), Liu et al.
  2008, Ankerst et al. 1999 (the original reachability and xi definitions; sklearn's code was used instead), Percival
  and Walden 2000 (the estimator's exact boundary set and the τ_j = 2^(j−1) scale naming), Blei et al. 2003. All are
  PDFs or a book, and this round downloaded no files.
- The Ting et al. 2016 abstract does not state the mass-based definition that j93 uses, so that attribution rests on
  the repo's description alone.
- Uncovered method blocks: most of j16-j69, and j74-j75.
- Carried unchanged from r25: the Blei and Jordan 2006, Kohonen 1982, Lin et al. 2003 and Dice 1945 bodies; Li Wei's
  SAX code; the sklearn version of j148/j149; the Hennig 2007 body, the Du, Ding and Jia 2016 abstract, Webber and
  Zbilut 1994, the Bandt and Pompe series, the Rodriguez and Laio 2014 Science text, Cochran 1977.

## Commands

```bash
# setup (RESUME-RULES.txt)
L=~/autoresearch-local; wt=$L/wt/20261219-215252-2601
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land lw/20261219-215252-2601:lw/20261219-215252-2601; git checkout -q lw/20261219-215252-2601
# coverage of earlier rounds
for f in results/h21/cite-audit*.md; do grep -oE '\bj[0-9]{2,3}[a-z]?\b' $f; done | sort -u
# Task 1 records and abstracts (one request each)
curl -s -A "$UA" "https://api.crossref.org/works?rows=3&query.bibliographic=..."   # five title searches
curl -s -A "$UA" https://api.crossref.org/works/{10.1145/304182.304187,10.1145/304181.304187,10.1017/CBO9780511841040,10.1017/cbo9780511841040.006,10.1017/cbo9780511841040.009}
curl -s -A "$UA" https://api.openalex.org/works/doi:{10.1145/2939672.2939779,10.1109/icdm.2008.17,10.1145/304182.304187,...}
curl -s -A "$UA" "https://api.openalex.org/works?filter=title.search:latent%20dirichlet%20allocation,publication_year:2003"
curl -s -L -A "$UA" https://www.jmlr.org/papers/v3/blei03a.html
curl -s -L -A "$UA" https://rdrr.io/cran/waveslim/src/R/dwt.R          # modwt: ht <- dict$hpf / sqrt(2)
curl -s -L -A "$UA" https://rdrr.io/cran/{wavelets/man/modwt.html,waveslim/man/modwt.html,waveslim/man/wave.variance.html}
# (mathworks.com modwt pages and the Springer HTML of Ting et al. 2019 refused automated reads)
# code read: sklearn 1.9.0 _optics._set_reach_dist, _iforest (docstring, max_depth), LatentDirichletAllocation docstring
# checks: numpy MODWT pyramid vs j103 level_energy (allclose at j = 1-4; white-noise energies); j98's OPTICS fit on
#   results/savio/f2d-h21b/pool/cache-w50.npz via j91_affinity.m15_points (115 of 173 below own core distance)
# Task 2
sed -n 181,229p docs/mock-paper/neurips/main.tex
curl -s -A "$UA" https://api.crossref.org/works/{11 Section 2 DOIs}
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=2203.14960,2011.12945,...,2506.09937&max_results=20"
curl -s -A "$UA" https://proceedings.mlr.press/ ; curl -s -A "$UA" https://proceedings.neurips.cc/paper_files/paper/2026
# tests and guard
PYTHONPATH=src python -m pytest -q tests/test_j93_isolation.py tests/test_j98_optics.py tests/test_j103_wavelet.py tests/test_j108_topics.py   # 21 passed
python scripts/check_sealed_imports.py
```
