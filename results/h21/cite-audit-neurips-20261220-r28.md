# Citation audit round 28: method block j56-j66 and mock-paper Sections 4 and 5, 2026-12-20

Scope: (1) the citations and method attributions of the contiguous j-method block that r27 named as next, j56 to j66
(DMD, persistent homology, path signatures, biclustering); (2) every `\citep` and `\citet` in Section 4 (Results) and
Section 5 (Closing the loop) of `docs/mock-paper/neurips/main.tex`, checked against `refs.bib`, the evidence ledger
and the cited works' records. Worker branch `lw/20261220-025230-2801`, cloned from `~/autoresearch-local/land` at
e44064dc (origin/main). Line numbers are those of e44064dc. `docs/paper/`, `docs/mock-paper/`, `gaps/sealed/` and
UniAD files were not touched. No algorithm, score or table row changed: every edit is to a docstring, a report or a
`VARIANTS.md` recipe bullet, and the two edited modules parse to the same syntax tree as HEAD (`ast.dump` with
docstrings removed: True for `j56_dmd.py` and `j65_bicluster.py`).

Status: done.

## Summary

- **Task 1: block j56-j66.** 11 rows (j56-j66, all scored), four families: DMD (j56-j58), persistent homology
  (j59-j61), path signatures (j62-j64), biclustering (j65-j66). **8 cited works, 8 records verified** today at
  Crossref, OpenAlex, arXiv's API, the JMLR page or the Statistica Sinica page (Tu et al. 2014, Edelsbrunner,
  Letscher and Zomorodian 2002, Bubenik 2015, Lyons 1998, Chevyrev and Kormilitzin 2016, Dhillon 2001, Lazzeroni and
  Owen 2002, Turner, Bailey and Krzanowski 2005). Before today every one was marked "not yet checked". **3 wording
  errors fixed and 2 imprecisions noted** (commit `ba1341bb`). None changes an axis or a score:
  (a) j56 called its fit "exact DMD", but the lifted operator U Atilde U^T is the **projected**-DMD operator. Exact
  DMD's Y X_r^+ has the same nonzero eigenvalues (max difference in sorted moduli 1.6e-14, measured), so j58's
  moduli are exact DMD's. The operators differ by a median **20%** in Frobenius norm (10th to 90th percentile 16% to
  29%) on the 174 failing H21b routes; the one-step fit error is 0.514 for the lifted operator against 0.505 for
  Y X_r^+ (measured). j56 and j57 cluster the projected operator.
  (b) j65's recipe said co-clustering's scaling makes it read "a route's profile over the columns, not its size",
  and j66 was chosen on that reason. **Measured today, the claim is wrong on H21b:** rescaling every failing route to
  unit mass changes the k = 2 and k = 3 partitions almost completely (adjusted Rand index −0.042 and 0.030; 0.318 at
  k = 5), while other seeds (0.97 to 1.00) and a global rescaling (1.00) leave them as they are. Doubling one route
  at a time leaves the median partition unchanged but moves it for some routes (minimum adjusted Rand 0.01 at
  k = 2). Fixed in the j65 docstring, report and recipe bullet; j66's tagged row keeps its reason.
  (c) j65's report said j66 applies the release rule "at each update, as biclust does". biclust's `R/plaid.r`
  updates membership for `iter.layer` steps and then prunes in a separate phase that adds no member. Fixed. The
  value 0.7, the 3 shuffles, the binary least-squares join rule and the shuffle test all match biclust.
  (d) noted, fixed in the docstring: `cocluster()` called sklearn's scaling "bistochastic"; sklearn 1.9.0's
  `SpectralCoclustering` uses `_scale_normalize`, D_r^-1/2 X D_c^-1/2. Bistochastic scaling is
  `SpectralBiclustering`'s option. (e) noted: biclust divides each release sum by its degrees of freedom, which
  j66 does not; for a constant layer that moves the 30% bar by a factor 1 − 1 / (cells in the block).
- **Task 2: Sections 4 and 5.** Section 4 (L475-L752) has **no citation command** and no uncited outside attribution
  (it reports this project's own rows on models cited in Section 3). Section 5 (L753-L932) has **3 citation
  commands, 3 keys**: `gerstenecker2025plant2`, `holm1979simple`, `jia2024bench2drive`. **3 of 3 records match**
  `refs.bib` today and **3 of 3 uses are supported**. **0 unsupported uses, 0 wording proposals.** None of the three
  sentences changed since r24 read them.
- **Tests:** 27 passed (`tests/test_j56_dmd.py`, `test_j59_topo.py`, `test_j62_sig.py`, `test_j65_bicluster.py`).
  `check_sealed_imports.py` passed.

## Task 1: j56 to j66

**Which block, and why.** r27's "Still open" names j48-j66 as uncovered and "the next contiguous block is j56-j66".
It is `VARIANTS.md` L1800-L2042 at e44064dc, with `docs/research/experiments/f2d-dev-simlingo/j56_dmd.py`,
`j59_topo.py`, `j62_sig.py`, `j65_bicluster.py` and the reports in `results/h21/j56/`, `j59/`, `j62/` and `j65/`.

### Records

| Work | Used by | Record (checked today) | Abstract or open text | Verdict |
|---|---|---|---|---|
| Tu, Rowley, Luchtenburg, Brunton and Kutz 2014 | j56-j58 | Crossref 10.3934/jcd.2014.1.391: "On dynamic mode decomposition: Theory and applications", J. Comput. Dyn. 1(2):391-421; arXiv 1312.0041 journal ref agrees | "we define DMD as the eigendecomposition of an approximating linear operator" | **record verified**; the repo's "1:391-421" lacked the issue, now 1(2). Exact against projected DMD is fixed as (a) from PyDMD's code (exact modes Y V S^-1 W, projected modes U W, "eigenvalues are the same"); the paper's body was not read |
| Edelsbrunner, Letscher and Zomorodian 2002 | j59-j61 (H1 reduction) | Crossref and OpenAlex 10.1007/s00454-002-2885-2: "Topological Persistence and Simplification", Discrete Comput. Geom. 28(4):511-533 | Springer abstract: "We give fast algorithms for computing persistence" | **record verified**; supports naming it for the persistence algorithm. That it works over Z/2 and that the column-reduction form is "the standard algorithm" is from memory, not read |
| Bubenik 2015 | j59-j61 (landscapes) | JMLR page: 16(3):77-102, 2015; arXiv 1207.6437 journal ref "Journal of Machine Learning Research, 16 (2015), 77-102" | "We define a new topological summary for data that we call the persistence landscape" | **record verified**. The tent formula max(0, min(t − b, d − t)) and the k-th largest value that j59's code uses are from memory of the body |
| Lyons 1998 | j62-j64 | Crossref and OpenAlex 10.4171/RMI/240: "Differential equations driven by rough signals", Rev. Mat. Iberoam. 14(2):215-310 | abstract: differential equations "where the driving signal xt is a rough path" | **record verified**; a fair source for the signature in rough-path theory. The primer credits K. T. Chen with studying it first (1950s); Chen is not cited, only his identity named |
| Chevyrev and Kormilitzin 2016 | j62-j64 | arXiv API 1603.03788 v2, "A Primer on the Signature Method in Machine Learning" | **arXiv HTML read**: Chen's identity (Theorem 1.3, S(X * Y) = S(X) ⊗ S(Y)); Lévy area A = ½(S^{1,2} − S^{2,1}) (eq. 12); log-signature as the tensor logarithm (eq. 23); lead-lag: "A_Lévy = ½ [X]" (half the quadratic variation); lead first, then lag (eq. 34) | **record verified**; j62's Chen product, segment exp(h), log series, area reading and lead-lag order all match |
| Dhillon 2001 | j65 | Crossref and OpenAlex 10.1145/502512.502550: "Co-clustering documents and words using bipartite spectral graph partitioning", KDD 2001, pp. 269-274 | "uses the second left and right singular vectors of an appropriately scaled word-document matrix" | **record verified**; sklearn 1.9.0 `SpectralCoclustering` names Dhillon 2001 and uses 1 + ceil(log2 k) singular vectors after discarding the first. The size claim is fixed as (b) |
| Lazzeroni and Owen 2002 | j66 | Statistica Sinica site, j12n1/j12n14: "Plaid models for gene expression data", Statistica Sinica 12 (2002), 61-86; OpenAlex agrees on title and authors | "a form of two-sided cluster analysis that allows clusters to overlap" | **record verified**; supports a route being "in several layers or none" |
| Turner, Bailey and Krzanowski 2005 | j66 | Crossref 10.1016/j.csda.2004.02.003: "Improved biclustering of microarray data demonstrated through systematic performance tests", Comput. Stat. Data Anal. 48(2):235-254 | none (OpenAlex has none; Semantic Scholar: abstract elided, "CLOSED") | **record verified**; the attribution of binary least squares rests on biclust's code (below), whose help page says it adapts Turner's code. The paper was not read |

### Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| "the operator A of exact dynamic mode decomposition ... (Tu et al. 2014's exact DMD) ... A = U Atilde U^T" (j56 docstring, `exact_dmd` docstring, report Method and Unverified, VARIANTS j56 recipe) | PyDMD `dmdoperator.py` (exact against projected modes, shared eigenvalues); j56's code; a rerun on the real routes (script below) | **misnamed; fixed (a).** The rows' "exact DMD" (tagged) keep their words |
| intercept fit by centring the before and after frames on their own means (j56) | least squares with an intercept equals least squares on centred data | holds |
| "median one-step relative fit error 0.51 ... about a quarter of the next frame's centred energy unexplained" (j56 row and report) | 0.514² = 0.26; reproduced today (0.5142) | holds |
| H0 bars are single-linkage merge heights (j59) | the repo's test; standard for Rips with edge-length filtration | holds |
| triangles only up to the enclosing radius, "the smallest over points of the largest distance", where every loop has died (j59) | Ripser `ripser.cpp` L1258-1263: `enclosing_radius = min_i max_j d(i, j)`, used as the threshold | holds |
| landscape = k-th largest tent (j59 `landscape()`) | Bubenik's abstract; definition from memory | holds as far as checked |
| level 2's antisymmetric part is the Lévy area; the symmetric part is fixed by level 1 (shuffle identity), as half the increment's outer product (j62, j63 row and report) | primer eq. 12 and "S(X)^{i,i} is equal to (X_b^i − X_a^i)²/2; this relation is a special case of the shuffle product" | holds |
| "a linear piece with increment h has signature exp(h)"; Chen's identity for concatenation (j62) | primer Theorem 1.3 and its linear-path example | holds |
| log(1 + x) = x − x²/2 + x³/3 at levels 1 to 3 (j62 `log_signature`) | primer eq. 23, log x = −Σ (1 − x)^⊗n / n | holds |
| lead-lag "level-2 areas between a coordinate's lead and lag copies are half its quadratic variation"; lead coordinates move first (j62) | primer: "A_Lévy{(X^Lead, X^Lag)} = ½ [X]"; eq. 34 | holds (lead-lag was implemented but never run as a try) |
| "Co-clustering scales each route by its total mass, so it reads a route's profile over the columns, not its size" (VARIANTS j65 recipe; j65 report; j65 docstring "which co-clustering's scaling drops"; j65 report "Co-clustering's scaling removes route size") | sklearn 1.9.0 `_scale_normalize` and `SpectralCoclustering._fit`; rerun on the real routes (script below) | **wrong on H21b; fixed (b).** The scaling is literally by the square root of each route's mass twice, but the partition still depends on size. j66's tagged row keeps its reason; the report marks that reason as resting on a wrong premise. j66's score is unaffected |
| `cocluster()` docstring: "the bistochastic scaling" | sklearn 1.9.0 source: `SpectralCoclustering` calls `_scale_normalize`; `_bistochastic_normalize` belongs to `SpectralBiclustering(method="bistochastic")`. A zero row gives 1/sqrt(0) = inf, not NaN, so the 1e-9 guard is needed | **misnamed; fixed (d)** |
| release 0.7 is "biclust's default"; 3 shuffles; a layer is kept if it beats every shuffle (j66) | biclust `R/plaid.r` (CRAN mirror): `row.release = 0.7`, `col.release = 0.7`, `shuffle = 3`; `cluster.SS[1] > max(cluster.SS[-1])`; shuffles permute every cell (`x[sample(1:(n * p))]`) | holds |
| a route joins if its mean over the block's columns exceeds mu / 2 (adding the layer lowers its squared residual) (j66) | `plaid.r`: `r <- rowSums((Z - layer)^2) < rowSums(Z^2)`, which for a constant layer is the mean above mu / 2 | holds |
| "Applied at each update, as biclust does" (j65 report) | `plaid.r`: membership updates only for `0 < j <= iter.layer`; release only for `j >= iter.layer + 1`, alternating rows and columns, adding no member | **wrong; fixed (c)** |
| "stays only if the layer fits at least 70% of its block sum of squares" (j66) | `plaid.r`: kept if RSS / resdf < (1 − release) SS / totdf | **imprecise; noted (e)** in the docstring and report. biclust's default model also has row and column effects (`y ~ m + a + b`); j66's report already lists "plaid with route and column effects" as not run |

### Fixes applied (commit `ba1341bb`)

All are marked 2026-12-20 with a pointer to this audit. No code changed.

1. `j56_dmd.py` module and `exact_dmd` docstrings, `results/h21/j56/report.md` (Method "Fit" bullet, Unverified,
   Citation) and the `VARIANTS.md` j56 recipe bullet: projected against exact DMD with the measured gap; record
   verified, issue number added.
2. `results/h21/j59/report.md` (Citations) and the `VARIANTS.md` j59 recipe bullet: both records verified.
3. `results/h21/j62/report.md` (Citations) and the `VARIANTS.md` j62 recipe bullet: both records verified, primer
   statements read.
4. `j65_bicluster.py` module and `cocluster` docstrings, `results/h21/j65/report.md` (Method, citation paragraph,
   design-change paragraph, j66's reason) and the `VARIANTS.md` j65 recipe bullet: the size claim with measured
   adjusted Rand values; sklearn's scaling named; biclust's release timing and degrees of freedom; records verified.

Left as they are (tagged table rows): the j56-j58 rows' "exact DMD", and the j66 row's reason ("co-clustering
scales each route by its mass, so it cannot see size") and its "(not yet checked against the citation ledger)".

## Task 2: Section 4 (Results, L475-L752) and Section 5 (Closing the loop, L753-L932)

`awk` over L475-L932 finds `cite` in 3 printed lines and 5 comment tags; Section 4 has no printed citation. Its
outside names (SimLingo, TF++, UniAD, Fail2Drive) are the models and benchmark cited in Section 3 (r27, all
supported). The mock paper does not mention DMD, persistence, signatures or biclustering anywhere (`grep -i`).

Records today: Crossref 10.52202/079017-0025 (Bench2Drive, NeurIPS 37, pp. 819-844, five authors as in `refs.bib`);
arXiv API 2406.03877v3 ("Accepted by NeurIPS 2024 Datasets and Benchmarks Track") and 2511.07292v1 (PlanT 2.0,
three authors as in `refs.bib`, no journal ref, still v1; no Crossref match for the title); OpenAlex W2121044470
(Holm, Scand. J. Statist. 6, 65-70, 1979; `refs.bib` adds number 2, as r23 accepted).

| Line | Key | Sentence claims | Evidence read today | Verdict |
|---|---|---|---|---|
| 762 | `gerstenecker2025plant2` | Lane P retrains PlanT 2.0 | abstract: "We introduce PlanT 2.0, a lightweight, object-centric planning transformer designed for autonomous driving research in CARLA"; L776's uncited "drives from a list of the objects around the car" follows from "object-centric" and "object-level representation" | supported |
| 826 | `holm1979simple` | the two lanes' H1 tests are Holm-corrected; L860 then applies "Holm's first step ... at 0.025" | abstract: a "sequentially rejective" procedure with "a prescribed level of significance protection against error of the first kind for any combination of true hypotheses"; α / 2 = 0.025 for two tests is the procedure's first step (r23 recorded the step levels from Giacalone et al. 2018, PMC6054729); body closed | supported, as r24 left it (primary body unread) |
| 903 | `jia2024bench2drive` | H4 runs on a Bench2Drive subset; "Our runners keep CARLA Leaderboard 2.0's minimum-speed penalty, which Bench2Drive's own score drops" | Bench2Drive README (tag 0.0.4), 2024/08/19 entry: "we remove the penalty for minimum speed in calculating the Drive Score"; `statistics_manager.py` L36-37 at 0.0.4: the `'decreases'` line commented out, `MIN_SPEED_INFRACTION: [0.7, 'unused']` | supported |

Uses checked: 3. Unsupported: 0. New proposals: 0.

## Paper findings for the owner (no edit made; review r37 owns `docs/mock-paper/`)

- None in Sections 4 and 5. The 3 uses hold and the 3 records match.
- Not a paper finding, for the record: none of j56-j66 is described in the mock paper, so the fixes in Task 1 touch
  no printed sentence.
- Carried unchanged from r26 and r27 (Section 2, owner's decision): the optional sentence that Gupta et al. and
  RoboART also retrain on what they find; Swann and Jin page numbers (proceedings not out); the absence sentence at
  Section 2's end rests on a keyword scan for three of the six works.

## Still open

- Bodies not read: Tu et al. 2014 (arXiv offers a PDF only; the exact against projected distinction rests on PyDMD),
  Edelsbrunner et al. 2002 (Z/2 coefficients and the reduction from memory), Bubenik 2015 (the tent formula from
  memory), Lazzeroni and Owen 2002, Turner et al. 2005 (binary least squares rests on biclust's code), Dhillon 2001,
  Holm 1979. No files were downloaded.
- Whether j66 would have been chosen without the wrong size premise in its reason is not answerable now; the row and
  its score stand.
- Uncovered method blocks: j16-j44 (apart from j45-j47's subspace-clustering check in r3) and j48-j55 (archetypes,
  distribution distances, DTW). The next contiguous block is j48-j55.
- Carried unchanged from r27: the Blondel, Traag, Hyvärinen, Patel, Yeh and Kolda-Bader bodies; PhenoGraph's edge
  weights; r26's and r25's carried lists.

## Commands

```bash
# setup (RESUME-RULES.txt; the branch did not exist, so it was created at origin/main)
L=~/autoresearch-local; wt=$L/wt/20261220-025230-2801; B=lw/20261220-025230-2801
git clone -q --local $L/land $wt && cd $wt && (git fetch -q $L/land $B:$B 2>/dev/null; git checkout -q $B 2>/dev/null || git checkout -q -b $B origin/main)
mkdir -p results/savio results/h21; for d in $L/data/results/savio/*; do [ -e results/savio/$(basename $d) ] || ln -s $d results/savio/$(basename $d); done; cp -Rn $L/data/results/h21/. results/h21/
# records and abstracts (generic User-Agent, one request each)
curl -s -A "$UA" https://api.crossref.org/works/{10.3934/jcd.2014.1.391,10.1007/s00454-002-2885-2,10.4171/RMI/240,10.1145/502512.502550,10.1016/j.csda.2004.02.003,10.52202/079017-0025}
curl -s -A "$UA" https://api.openalex.org/works/doi:{the five DOIs above}; curl -s -A "$UA" https://api.openalex.org/works/W2121044470
curl -s -A "$UA" "https://api.openalex.org/works?search=Plaid%20models%20for%20gene%20expression%20data&per-page=3"
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=1312.0041,1603.03788,1207.6437"
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=2511.07292,2406.03877"
curl -s -A "$UA" "https://api.crossref.org/works?rows=3&query.bibliographic=PlanT+2.0+Exposing+Biases+and+Structural+Flaws+in+Closed-Loop+Driving"
curl -s -A "$UA" https://jmlr.org/papers/v16/bubenik15a.html
curl -s -L -A "$UA" https://www3.stat.sinica.edu.tw/statistica/j12n1/j12n14/j12n14.htm
curl -s -L -A "$UA" https://link.springer.com/article/10.1007/s00454-002-2885-2        # abstract only
curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.csda.2004.02.003?fields=title,abstract,year,venue,openAccessPdf"
curl -s -L -A "$UA" https://arxiv.org/html/1603.03788v2                                   # primer, HTML
# library code
curl -s -A "$UA" https://raw.githubusercontent.com/cran/biclust/master/R/plaid.r
curl -s -A "$UA" https://raw.githubusercontent.com/cran/biclust/master/man/BCPlaid.Rd
curl -s -A "$UA" https://raw.githubusercontent.com/PyDMD/PyDMD/master/pydmd/dmdoperator.py
curl -s -A "$UA" https://raw.githubusercontent.com/Ripser/ripser/master/ripser.cpp
curl -s -A "$UA" https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/0.0.4/README.md
curl -s -A "$UA" https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/0.0.4/leaderboard/leaderboard/utils/statistics_manager.py
python -c "import inspect; from sklearn.cluster import _bicluster as b; print(inspect.getsource(b._scale_normalize), inspect.getsource(b.SpectralCoclustering._fit))"   # sklearn 1.9.0
# checks on real inputs (read-only scripts in the session scratchpad)
PYTHONPATH=src python r28_checks.py results/savio/f2d-h21b/pool/cache-w50.npz results/savio/f2d-h21b/pool/frames.npz
#   DMD |Y X_r^+ - U Atilde U^T| / |Y X_r^+| median 0.203 (p10 0.163, p90 0.287); fit error 0.5142 vs 0.5049; moduli gap 1.56e-14
#   co-clustering, unit-mass rows: ARI -0.042 / 0.030 / 0.318 at k = 2 / 3 / 5
PYTHONPATH=src python r28_cocluster_seed.py results/savio/f2d-h21b/pool/cache-w50.npz results/savio/f2d-h21b/pool/frames.npz
#   seeds 1-5 vs 0: ARI 0.974-1.0; global x3: 1.0; doubling one route: median 1.000 / 1.000 / 0.943, min 0.010 / 0.587 / 0.406
# Task 2
awk 'NR>=475 && NR<=932 && /cite/ {print NR": "$0}' docs/mock-paper/neurips/main.tex
grep -n -i "dmd\|dynamic mode\|persisten\|path signature\|bicluster\|co-cluster\|plaid\|landscape" docs/mock-paper/neurips/main.tex   # none
# docstring-only check, tests and guard
python ast_same.py docs/research/experiments/f2d-dev-simlingo/j56_dmd.py docs/research/experiments/f2d-dev-simlingo/j65_bicluster.py   # True, True
PYTHONPATH=src python -m pytest -q tests/test_j56_dmd.py tests/test_j65_bicluster.py tests/test_j59_topo.py tests/test_j62_sig.py   # 27 passed
python scripts/check_sealed_imports.py   # ok: 45 file(s) clean
```
