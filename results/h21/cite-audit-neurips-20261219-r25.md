# Citation audit round 25: method blocks j144-j162 and mock-paper Appendices C-H, 2026-12-19

Scope: (1) the attribution fixes that round 24 (`results/h21/cite-audit-neurips-20261219-r24.md`) proposed outside the
mock paper; (2) the citations and method attributions of one j-method block that no earlier audit covered, j144 to
j162, and every uncited statistical or method attribution in `docs/mock-paper/neurips/main.tex` Appendices C to H.
Worker branch `lw/20261219-193825-15788`, cloned from `~/autoresearch-local/land` at 95773edd. Round 25 ran in two
sessions: the first committed Task 1 (`cae2db35`) and stopped at a usage limit; the second did the rest.
`docs/paper/`, `gaps/sealed/`, UniAD files and `main.tex` were not touched. No algorithm, score or tagged row changed;
every edit is to a docstring, a report or a `VARIANTS.md` sentence.

Status: done.

## Summary

- **Task 1: r24's fixes applied** (`cae2db35`) in j168, j178, j183, j188 and j193 (j194 lives in j193's files). This
  session checked them against the sources again. fpc's `clusterboot` page was fetched again today: its defaults are
  `bootmethod="boot"` and `subtuning=floor(nrow(data)/2)`, so j194's note holds. The VLAD, Fisher-vector, MMD and
  `cluster_dp.m` statements match the verbatim quotes that r24 took from the primary texts and the code. They were not
  fetched a second time.
- **Task 2a: block j144-j162.** It holds 8 scored rows: j144 and j145 (the j143 family), j148-j149, j153-j154 and
  j158-j159. The other 11 ids were never used. **5 outside works, 5 records verified** today at Crossref and OpenAlex:
  Blei and Jordan 2006, Kohonen 1982, Torgerson 1952, Lin, Keogh, Lonardi and Chiu 2003, and Dice 1945 (for the
  paper). **2 wording errors fixed**:
  (a) j158 said PAA "at w = 2^k segments equals the Haar approximation coefficients". This is true only for series of
  2^m frames and only up to a factor √(2^j). On j158's 50-frame routes, only w = 25 gives Haar-sized segments.
  (b) j158's docstring credited "Keogh's generalisation" for lengths that w does not divide. Keogh's SAX page credits
  a generalised code for that case to Li Wei, and that code was not read.
  The citation-status notes of j148, j153/j154 and j158 now say "record verified". 0 claims found wrong against a
  source.
- **Task 2b: Appendices C-H.** 23 uncited statistical or method passages were checked. **0 wrong, 0 new proposals.**
  Three of them (Dice, winner's curse, the finite-population factor) were already settled by r16, r3 and r7/r9, and
  this round agrees. `main.tex` was not edited.
- **Tests:** 54 passed (j148, j153, j158, j168, j178, j183, j188 and j193 test files). `check_sealed_imports.py`
  passed.

## Task 1: r24's fixes (commit `cae2db35`)

| File(s) | Fix | Evidence |
|---|---|---|
| `VARIANTS.md` j188 synthetic-check bullet; `results/h21/j188/report.md`; `src/discovery/j188_dpeaks.py` | Removed the wrong 2026-12-14 sentence ("its authors later ran it with an exponential kernel"). Now: the Gaussian exp(−(d/d_c)²) with `percent=2.0` is the default of the authors' June 2014 `cluster_dp.m`. Centres come from a rectangle on the decision graph, so ranking by gamma is j188's own rule | r24 Task 2 row "Rodriguez and Laio 2014", quoting `cluster_dp.m`: `rho(i)=rho(i)+exp(-(dist(i,j)/dc)*(dist(i,j)/dc))`, "Select a rectangle enclosing cluster centers", `(rho(i)>rhomin) && (delta(i)>deltamin)` |
| j168 report, docstring and VARIANTS | Jégou et al. 2010: residual sum and final L2 (eq. 1). Arandjelović and Zisserman 2013: L2 per block, then L2 over the whole vector (Sec. 4). The signed square root and intra-normalisation are alternatives there, so j168's chained order is its own | r24 rows "Jégou et al. 2010", "Arandjelović and Zisserman 2013" and "j168: does any VLAD paper ..." |
| j178 report, docstring and VARIANTS | Perronnin, Sánchez and Mensink 2010: eqs. 7, 8 and 15, power normalisation before L2 | r24 row "Perronnin et al. 2010" |
| j183 report, docstring and VARIANTS | Gretton et al. 2012: Lemma 4, eq. 5 (V-statistic), Sec. 8 (median heuristic) | r24 row "Gretton et al. 2012" |
| j193 report and docstring (j194), VARIANTS j194 bullet | fpc's `clusterboot` resamples by the bootstrap by default. Its "subset" scheme keeps floor(n/2) by default, so j194's 80% is j194's choice, and the 0.6 guide fits only loosely | rdrr.io `clusterboot` page, **fetched again today**: "bootmethod="boot"", "subtuning=floor(nrow(data)/2)", "All of this refers to bootstrap" |

## Task 2a: j144 to j162

**Which block, and why.** Grepping the earlier audit reports for ids j71 to j169 finds j71, j76-j79, j83, j85-j87,
j91-j92 (r12 to r14), j98-j99 (r23), j113, j114, j118, j123, j128, j133, j138, j143 (r16 to r20), j163, j164, j168
(r20, r21), and j188 onward (r22 to r24). No audit names any id from j144 to j162. That block is the families j143 (rows j144 and j145), j148, j153 and j158 in `VARIANTS.md` L2795-2884, with
`src/discovery/j143_mppca.py`, `j148_dpmm.py`, `j153_som.py`, `j158_sax.py` and the reports
`results/h21/j143/`, `j148/`, `j153/` and `j158/`. j143's own Tipping and Bishop citation was checked by r19 and is not
repeated here.

### Records (Crossref, with OpenAlex agreeing on title, authors, venue, volume and pages)

| Work, as the repo gives it | Crossref | Abstract (OpenAlex) | Verdict |
|---|---|---|---|
| Blei and Jordan 2006 (j148, j149) | 10.1214/06-BA104: "Variational inference for Dirichlet process mixtures", David M. Blei, Michael I. Jordan, Bayesian Analysis 1(1):121-143, 2006 | "In this paper, we present a variational inference algorithm for DP mixtures" | **verified** (record and abstract) |
| Kohonen 1982, Biological Cybernetics (j153, j154) | 10.1007/BF00337288: "Self-organized formation of topologically correct feature maps", Teuvo Kohonen, Biol. Cybern. 43(1):59-69 | none | **record verified** |
| Torgerson scaling (j154) | 10.1007/BF02288916: "Multidimensional Scaling: I. Theory and Method", Warren S. Torgerson, Psychometrika 17(4):401-419, Dec 1952 | "an extension of Young and Householder's Euclidean model to include procedures for obtaining the projections of stimuli on axes from fallible absolute distances" | **verified** (record; the abstract supports coordinates from distances) |
| Lin, Keogh, Lonardi and Chiu 2003, DMKD workshop (j158, j159) | 10.1145/882082.882086: "A symbolic representation of time series, with implications for streaming algorithms", Jessica Lin, Eamonn Keogh, Stefano Lonardi, Bill Chiu; Proc. 8th ACM SIGMOD Workshop on Research Issues in Data Mining and Knowledge Discovery (DMKD '03), pp. 2-11 | "allows distance measures to be defined on the symbolic approach that lower bound corresponding distance measures defined on the original series" | **verified** (record and abstract) |
| Dice (mock paper L1867, not cited there) | 10.2307/1932409: "Measures of the Amount of Ecologic Association Between Species", Lee R. Dice, Ecology 26(3):297-302, July 1945 | none | **record verified** (as r16 found) |

### Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| sklearn's `BayesianGaussianMixture` implements Blei and Jordan's variational DP mixture (j148 report L27, docstring) | sklearn 1.9.0 `_bayesian_mixture.py` docstring, reference [3]: "Blei, David M. and Michael I. Jordan. (2006). Variational inference for Dirichlet process mixtures" | **supported** (the library names its source). Blei and Jordan's own truncation was not read |
| The ELBO correction is T log γ, and nothing else that sklearn drops depends on γ (j148 `elbo`, L77-80) | sklearn 1.9.0 code: `_estimate_weights` gives every one of the T sticks a Beta(1 + N_t, γ + N_{>t}) posterior (the last with γ + 0); `_compute_lower_bound` keeps Σ log B(a_t, b_t) and drops the prior terms. At the q(v) optimum the E log v and E log(1−v) terms cancel. What is left of each Beta(1, γ) prior is log Γ(1+γ) − log Γ(γ) = log γ | **supported** by derivation from the installed code. `tests/test_j148_dpmm.py` checks the same identity numerically (passes). The sklearn version j148 ran under is not recorded in its outputs (not checked) |
| Stick-breaking with Beta(1, γ) shares; a larger γ means more pieces (j148 report L25-26) | standard definition; matches sklearn's prior | holds; no source named, none needed |
| Hellinger embedding: Euclidean distance between √p rows = √2 × Hellinger distance (j148 docstring) | arithmetic, with H(p, q) = ‖√p − √q‖ / √2 | holds |
| A SOM is a codebook on a 2-D lattice trained so that lattice neighbours hold similar inputs (j153 report L22-25) | the 1982 body was not read and no abstract is reachable | **not checked** against the source. The batch map and the topographic error are used without a named source (now said in the j153 report) |
| Torgerson scaling = coordinates on the positive eigenvalues of −½ J D² J (j153 `classical_mds`, report, VARIANTS j154) | the abstract (above) and the code | holds. j154 skips Torgerson's additive-constant step, because its distances are already absolute. That is not an error |
| The earth mover's distance on a lattice is not Euclidean in general (j153, j154) | j154's own output: 0.11 of the eigenvalues' absolute mass is negative | holds (measured) |
| SAX: PAA means, Gaussian equiprobable breakpoints, MINDIST cell 0 for equal or adjacent symbols, MINDIST lower-bounds the Euclidean distance (j158 VARIANTS L2869, report L18-26, docstring) | abstract (lower bound); Keogh's SAX page `https://www.cs.ucr.edu/~eamonn/SAX.htm`, the authors' breakpoint snippet `norminv((1:r-1)/r,0,stdc)` | breakpoints **verified**, lower bound **verified** (abstract). The cell rule and the √(n/w) factor were not read in the body. `tests/test_j158_sax.py` checks the bound on random walks (passes) |
| "Keogh's generalisation for lengths w does not divide" (j158 docstring L12) | Keogh's SAX page: "Li Wei has generalized the SAX code to handle the N/n not equal an integer case" | **misattributed; fixed.** The page credits Li Wei's code. Whether that code splits frames by overlap, as j158 does, is unverified (the zip was not downloaded) |
| "PAA at w = 2^k segments equals the Haar approximation coefficients" (j158 report L36; VARIANTS j158 (c)) | arithmetic, checked on a 64-sample series: the orthonormal Haar approximation at level j equals √(2^j) times the 2^j-sample block means (`np.allclose` True at j = 1, 2, 3) | **wrong as worded; fixed.** It holds for segments of 2^j samples, up to √(2^j). On a 50-frame route, w = 5 and 10 give 10- and 5-frame segments, and only w = 25 gives Haar-sized segments. The comparison with j103 (detail energy against approximation) still stands |
| "Classic SAX" z-normalises per route (j158 report L169) | body not read | **not checked**. The docstring now says pool statistics are j158's own choice and does not repeat the claim |
| j144's route BIC counts each route about 49 times less than the frame BIC | 29,279 / 593 = 49.4 | holds (arithmetic). BIC itself is uncited and standard |
| MINDIST is not a metric (j158 report L172-173) | with a = 3, cell(1, 3) > 0 while cell(1, 2) = cell(2, 3) = 0, so the triangle inequality fails | holds |

### Fixes applied (commit `3c8da315`)

All are marked "2026-12-19" with a pointer to this file. No code changed: the module bodies of `j148_dpmm.py`,
`j153_som.py` and `j158_sax.py` parse to the same syntax tree as before, with only the docstring different
(`ast.dump` compared).

1. `src/discovery/j158_sax.py` docstring. "Keogh's generalisation" is replaced: the overlap split is the script's own
   way of handling lengths that w does not divide; Keogh's SAX page credits a generalised code to Li Wei (not read).
   The SAX record is now verified. Pool z-normalisation is now marked as the script's own choice.
2. `results/h21/j158/report.md` L36 and `VARIANTS.md` j158 (c): the Haar sentence is corrected (above). The SAX citation
   status at L18 and in Limits now reads verified.
3. `results/h21/j153/report.md`, `src/discovery/j153_som.py` and `VARIANTS.md` j153 and j154: the Kohonen 1982 record
   is verified, with volume and pages added. Torgerson 1952 is added with its record. The report's Limits now say that
   the batch map and the topographic error have no named source.
4. `results/h21/j148/report.md` and `src/discovery/j148_dpmm.py`: the Blei and Jordan 2006 record and abstract are
   verified. The report's Limits now say that the T log γ correction was rederived from sklearn 1.9.0's code.

## Task 2b: uncited attributions in Appendices C to H

Line numbers are those of `main.tex` at 95773edd. `origin/main` (247fef84) has since changed three passages in
Appendix E: the Table 5 caption, the GPU clause and a new D27 clause. None of those changes adds an uncited
attribution, and every passage below is unchanged. At `origin/main` the passages sit 0 to 11 lines lower; the quoted
words find them.

| Line | Passage | Outside method or concept | Check | Verdict |
|---|---|---|---|---|
| 1133-1135 | Null 2 draws 10 disjoint axes of s routes | the project's own null | — | not an attribution |
| 1137-1138, tag | "the bar of 16 comparisons" | Bonferroni division, unnamed | 0.05/16 = 0.003125 | holds |
| 1146 | "corrected as two sets of eight, the bar would be 0.63%" | the same, unnamed | 0.05/8 = 0.625% | holds |
| 1152-1155 | per-unit 0.11 and 0.03 "average to at most 0.075" | arithmetic | (0.115 + 0.035)/2 = 0.075 at the rounding limits | holds |
| 1166-1168 | selection inflation = winner's drop minus the median candidate's drop | the project's own protocol | — | not an attribution |
| 1173-1174 | mean inflation −0.003 | arithmetic | (0.042 − 0.058 + 0.008)/3 = −0.0027 | holds |
| 1210-1219 | lead 0.027 = 0.034 + 0.010 − 0.017 | arithmetic | sums to 0.027 | holds |
| 1270-1272 | "Ward cuts of random projections" | Ward (cited at L332); Gaussian random projections (in the tag only) | no claim about a source | holds |
| 1274-1276 | independent null draws, while correlated real tries "bias this reading towards ordinary" | the maximum of correlated draws | positively correlated tries have a lower expected maximum than independent ones, so an independent null overstates chance; the direction is right | holds; uncited and standard |
| 1375 | "j09, a hidden Markov model" | HMM, a named model | used as a label | holds; same policy as Spearman (r11) |
| 1395 | held bar 1.7 = 80% of 2.11 | arithmetic | 1.688 | holds |
| 1407-1408 | "A winner's curse would push the selected rows below their range and spare the others" | winner's curse, a named concept | selection on a noisy dev score inflates the selected rows, which then regress on fresh data, while unselected rows do not | holds; r3 settled it as "general statistical term, not a claim about a paper" |
| 1449 | "stretching their spread by the finite-population factor (1.74)" | finite-population correction | `results/h21/floor-ratio-ci/run.py:38` `FPC_STRETCH = 1 / np.sqrt(1 - MATCHED_PAIRS / 100)` = 1/√0.33 = 1.741. The form with N − 1, √((N − n)/(N − 1)), would give 1/√(33/99) = 1.732 | holds as printed; Cochran 1977 is still unread (r7, r9) |
| 1466-1468 | "A second check corrected them for that bias" (BCa, basic) | cited at L1435 and L1467-1468 | r10: the basic interval is not itself bias-corrected, but here "corrected" describes what moved the lower ends (1.02 to 1.44) | holds |
| 1476-1478 | "about 2.5% for a calibrated end" | one tail of a two-sided 95% interval | 2.5% | holds |
| 1486-1487 | ends "rescaled for the sub-pool's share of the pool" | √(n/N) scaling (tag: √0.5) | the project's own step | not an attribution |
| 1502-1509 | Spearman 0.21 and 0.78 | Spearman | uncited on purpose (r11) | holds |
| 1523-1524 | slope 0.56 [0.32, 0.72] | regression slope | descriptive | not an attribution |
| 1659, 1725-1729 | "non-inferiority needs the one-sided lower bound at −2 or above"; "A lower bound below −2 does not rule out such a drop, but it does not show one either" | non-inferiority testing | the logic is right: a bound below the margin fails to show non-inferiority and does not show inferiority | holds |
| 1706-1708 | "the grouping run that agreed best with the other runs" | adjusted Rand index (in the tag only) | the printed text names no method | holds |
| 1716-1723 | Holm (cited); "misses the first step's 0.025"; "the unreached second step's level" 0.05 | Holm's step-down levels | the smallest p is tested at α/m = 0.025, and the procedure stops on the first failure; Lane P's 0.43 > 0.05 | holds |
| 1867 | "Jaccard or Dice" | Dice coefficient (Jaccard is cited at L438) | record verified today, as above | holds under the r11 policy. r16 left a ready entry: the owner may cite it or leave it. No new proposal |
| 1913-1915 | chance groups drawn "only among failing routes of the same crash type" | permutation within strata (tag) | no source named | not an attribution |

Uncited passages checked: 23. Wrong: 0. New fix proposals for `main.tex`: 0.

## Still open

- Bodies not read: Blei and Jordan 2006 (their truncation, against sklearn's T free sticks), Kohonen 1982 (online or
  batch rule), Lin et al. 2003 (the cell rule, the √(n/w) factor and per-series z-normalisation), Dice 1945. Each is a
  PDF or closed access; this round downloaded no files.
- Li Wei's generalised SAX code (zip on Keogh's page) was not downloaded, so whether it splits frames by overlap as
  j158 does is unverified.
- The sklearn version that j148 and j149 ran under is not in their outputs. The T log γ derivation is against 1.9.0.
- Carried from r24 unchanged: the Hennig 2007 body, the Du, Ding and Jia 2016 abstract, Webber and Zbilut 1994, the
  Bandt and Pompe series, the Rodriguez and Laio 2014 Science text, Cochran 1977.

## Commands

```bash
# setup (RESUME-RULES.txt)
L=~/autoresearch-local; wt=$L/wt/20261219-193825-15788
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land lw/20261219-193825-15788:lw/20261219-193825-15788; git checkout -q lw/20261219-193825-15788
# Task 1 recheck (one request)
curl -s -L -A "$UA" https://rdrr.io/cran/fpc/man/clusterboot.html
# Task 2a records and abstracts (one request each)
curl -s -A "$UA" https://api.crossref.org/works/{10.1214/06-BA104,10.1007/BF00337288,10.1007/BF02288916,10.1145/882082.882086,10.2307/1932409}
curl -s -A "$UA" https://api.openalex.org/works/doi:{same five}
curl -s -L -A "$UA" https://www.cs.ucr.edu/~eamonn/SAX.htm
# sklearn code read: sklearn/mixture/_bayesian_mixture.py (1.9.0), _estimate_weights and _compute_lower_bound
# Haar check: numpy, orthonormal Haar on a 64-sample series vs block means (True at j = 1, 2, 3)
# coverage of earlier rounds
for f in results/h21/cite-audit*.md; do grep -oE '\bj(7[1-9]|[89][0-9]|1[0-6][0-9])\b' $f | sort -u; done
# Task 2b
sed -n 1129,1989p docs/mock-paper/neurips/main.tex; git diff 95773edd origin/main -- docs/mock-paper/neurips/main.tex
# tests and guard
PYTHONPATH=src python -m pytest -q tests/test_j148_dpmm.py tests/test_j153_som.py tests/test_j158_sax.py \
  tests/test_j168*.py tests/test_j178*.py tests/test_j183*.py tests/test_j188*.py tests/test_j193*.py   # 54 passed
python scripts/check_sealed_imports.py
```
