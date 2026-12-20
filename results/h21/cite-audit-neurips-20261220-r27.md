# Citation audit round 27: method block j67-j75 and mock-paper Section 3 and Appendix A, 2026-12-20

Scope: (1) the citations and method attributions of the next contiguous j-method block that no earlier audit covered,
j67 to j75; (2) every `\citep` and `\citet` in Section 3 (Setup, the method section) and Appendix A (Full comparison
on the final read) of `docs/mock-paper/neurips/main.tex`, checked against `refs.bib`, the evidence ledger and the cited
works' records and abstracts. Worker branch `lw/20261220-015228-2701`, cloned from `~/autoresearch-local/land` at
1b21b3ae (origin/main). Line numbers are those of 1b21b3ae. `docs/paper/`, `docs/mock-paper/`, `gaps/sealed/` and
UniAD files were not touched. No algorithm, score or table row changed: every edit is to a docstring, a report or a
`VARIANTS.md` recipe bullet, and the four module bodies parse to the same syntax tree as before (`ast.dump` with
docstrings removed, compared against HEAD: True for all four).

Status: done.

## Summary

- **Task 1: block j67-j75.** It holds 8 scored rows and 1 unscored row: j67-j68 (Louvain communities on a mutual
  nearest-neighbour graph), j69-j70 (FastICA tails), j71-j73 (temporal motifs; j72 not scored) and j74-j75 (CP tensor
  decomposition). **3 cited works, 3 records verified** today at Crossref and OpenAlex (Blondel et al. 2008, Traag,
  Waltman and van Eck 2019, Hyvärinen 1999), and 6 more records for uncited method names (Hyvärinen and Oja 2000,
  Patel et al. 2002, Yeh et al. 2016, Kolda and Bader 2009, Carroll and Chang 1970, Mitchell and Burdick 1994).
  **4 wording errors fixed** (commit `be1e0a93`), none of which changes an axis or a score:
  (a) j67 said its split of each community into connected parts handles "the defect Leiden fixes". Traag et al.'s
  defect is badly connected communities, disconnected ones being the worst case; the split removes only that case.
  (b) j67-j68 defined conductance as "edges leaving a part over its edge volume". The code (and networkx) divides by
  the smaller of the part's volume and the rest's. On H21b the largest gamma 1 part has volume 153 of 992, so the two
  agree on every part (**measured** today).
  (c) j71 called its j72 time exclusion "the trivial-match exclusion zone of matrix-profile motif search". The idea
  matches, but j72's zone is a whole window either side and covers only the kept window's own route, while STUMPY's
  default is a quarter window around every match. Clarified, not reversed.
  (d) j74's docstring and `VARIANTS.md` said a Tucker congruence "near 1 in absolute value means two factors cancel".
  Cancelling needs the signed value near −1; near +1 means two near-copies. **Measured today:** the signed values are
  −0.917 (j74) and −0.944 (j75), the pairs' weights exceed the tensor's norm (1,274.5 and 964.9 against 528.3 in j74),
  and each pair's sum has 0.25 and 0.17 of the summed norms. So the H21b reading "two terms close to cancelling" holds.
  The citation-status notes of j67 and j69 now say "record verified". 0 claims found wrong against a source apart
  from (a) to (d).
- **Task 2: Section 3 and Appendix A.** Section 3 (L230-L474) has 9 citation commands carrying 11 key uses of 11
  distinct keys. Appendix A (L1001-L1103) has **no citation command** and no uncited outside attribution. **11 of 11
  records match** today (8 at Crossref, 5 through the arXiv API, the CARLA PMLR page; some both ways). **11 of 11 uses
  are supported** by the abstracts read today or by full-text quotes that earlier rounds recorded in the tags.
  **0 unsupported uses, 0 new wording proposals.** No citation in these sections changed since r24 swept them
  (`git diff 95773edd 1b21b3ae -- docs/mock-paper/neurips/` adds or removes no `\cite`).
- **Tests:** 18 passed (`tests/test_j67_community.py` 5, `test_j69_ica.py` 3, `test_j71_motifs.py` 5,
  `test_j74_cp.py` 5). `check_sealed_imports.py` passed.

## Task 1: j67 to j75

**Which block, and why.** Grepping every `results/h21/cite-audit*.md` for j-ids finds j45 (r3), j46, j58, j68 and j71
only in r12 (scores and a try count, not citations), j74-j75 only in r26's list of uncovered blocks, and j76 onward
(r13 and later). r26 ends: "Uncovered method blocks: most of j16-j69, and j74-j75". So j67 to j75 is the block next
to the audited j76-j92 that no audit covered for citations. It is `VARIANTS.md` L2043-L2283, with
`docs/research/experiments/f2d-dev-simlingo/j67_community.py`, `j69_ica.py`, `j71_motifs.py`,
`src/discovery/j74_cp.py` and the reports in `results/h21/j67/`, `j69/`, `j71/` and `j74/`.

### Records (Crossref, with OpenAlex agreeing on title, authors, venue and pages)

| Work | Used by | Record | Abstract (OpenAlex) | Verdict |
|---|---|---|---|---|
| Blondel, Guillaume, Lambiotte and Lefebvre 2008 | j67, j68 (cited) | Crossref 10.1088/1742-5468/2008/10/P10008: "Fast unfolding of communities in large networks", J. Stat. Mech. 2008(10):P10008 | "a heuristic method that is based on modularity optimization" | **record verified**; supports "Louvain splits the graph into communities that maximise modularity" as a heuristic |
| Traag, Waltman and van Eck 2019 | j67 (cited) | Crossref 10.1038/s41598-019-41695-z: "From Louvain to Leiden: guaranteeing well-connected communities", Sci. Rep. 9:5233 | "the Louvain algorithm may yield arbitrarily badly connected communities. In the worst case, communities may even be disconnected"; Leiden communities are "guaranteed to be connected" | **record verified**; the wording that the split handles Leiden's defect is fixed (a) |
| Hyvärinen 1999 | j69, j70 (cited) | Crossref 10.1109/72.761722: "Fast and robust fixed-point algorithms for independent component analysis", IEEE Trans. Neural Netw. 10(3):626-634 | "we introduce a family of new contrast (objective) functions"; "simple fixed-point algorithms" | **record verified**. That the log cosh contrast is one of that family is from memory of the body, which is closed (no OA copy listed) |
| Hyvärinen and Oja 2000 | sklearn's FastICA reference | Crossref 10.1016/S0893-6080(00)00026-5: "Independent component analysis: algorithms and applications", Neural Netw. 13(4-5):411-430 | none in OpenAlex | record verified; now named in j69's docstring, report and recipe as sklearn's own source |
| Patel, Keogh, Lin and Lonardi 2002 | j71/j72 "trivial-match" idea (uncited until now) | Crossref 10.1109/ICDM.2002.1183925: "Mining motifs in massive time series databases", ICDM 2002, pp. 370-377 | "we carefully motivate, then introduce, a nontrivial definition of time series motifs" | record verified; named in the j71 docstring and report |
| Yeh et al. 2016 | j71/j72 "matrix-profile motif search" (uncited until now) | Crossref and OpenAlex 10.1109/ICDM.2016.0179: "Matrix Profile I: All Pairs Similarity Joins for Time Series ...", ICDM 2016 | "computes the answer to the time series motif and time series discord problem as a side-effect" | record verified; the exclusion-zone width in the paper was not read (PDF) |
| Kolda and Bader 2009 | j74 "CP (PARAFAC, canonical polyadic)" description (uncited) | OpenAlex 10.1137/07070111X: "Tensor Decompositions and Applications", SIAM Review | "CANDECOMP/PARAFAC (CP) decomposes a tensor as a sum of rank-one tensors" | record verified; supports j74's description. j74 cites nothing for CP and nothing was added |
| Carroll and Chang 1970; Mitchell and Burdick 1994 | context for (d) | Crossref 10.1007/BF02310791 (Psychometrika); 10.1002/cem.1180080207 (J. Chemometrics), "Slowly converging PARAFAC sequences: swamps and two-factor degeneracies" | Mitchell and Burdick: ALS "becomes bogged down for many iterations in the vicinity of a poor quality resolution" | records verified; not cited by the repo. The sign rule in (d) rests on arithmetic, not on these |

### Method claims

| Claim (where) | Source checked | Verdict |
|---|---|---|
| Louvain via networkx 3.6.1 `louvain_communities`; resolution above 1 gives finer communities (j67 docstring, report, VARIANTS) | installed networkx 3.6.1 docstring: "Greater than 1 favors smaller communities"; its reference [1] is Blondel et al. 2008 | holds |
| networkx's `leiden_communities` "only dispatches to backends that are absent" (j67) | the same docstring: "This function does not have a default NetworkX implementation. It may only be run with an installable backend" | holds |
| "The defect Leiden fixes, a Louvain community that is internally disconnected, is handled by splitting each community into its connected parts" (j67 docstring, report L28-30, VARIANTS L2059-2062) | Traag et al. 2019 abstract (above) | **understated as worded; fixed (a).** Disconnected communities are the worst case of the defect; badly connected ones stay |
| Modularity: "the share of edges inside groups minus the share expected by chance" (j67 report, VARIANTS) | standard (Newman and Girvan 2004, not cited, not checked today); networkx's modularity gain formula | holds as a plain-words definition |
| Conductance: "edges leaving a part over its edge volume" (j67 docstring, report L33, VARIANTS j68 row) | j67's own `conductance()` and networkx 3.6.1 `conductance`: "the quotient of the cut size and the smaller of the volumes of the two sets" | **imprecise; fixed (b)** in the docstring and report. Measured on j67's real graph today (496 edges, 20 gamma 1 parts, sizes as printed): largest part volume 153, half the total 496, so the definitions agree on every part. The `VARIANTS.md` j68 table row keeps the old words (a tagged row) |
| "PhenoGraph" uses shared-nearest-neighbour (Jaccard) edge weights (j67 report, Not run) | not checked (Levine et al. 2015, not cited) | unchecked, a "Not run" note only |
| FastICA with logcosh contrast and unit-variance whitening (j69) | installed sklearn 1.9.0 `FastICA`: `fun` default `'logcosh'`, "the G function used in the approximation to neg-entropy"; `whiten='unit-variance'` rescales "to ensure that each recovered source has unit variance"; reference [1] Hyvärinen and Oja 2000 | holds; sklearn's own reference added |
| j70: "FastICA first whitens onto the failing routes' 16 largest-variance directions" | sklearn 1.9.0 `_fit_transform`: centres, takes the SVD, `K = (u / d).T[:n_components]` ("Whitening and preprocessing by PCA") | holds |
| robust z = (x − median) / (1.4826 × MAD) (j69, reused by j74) | 1 / Φ⁻¹(0.75) = 1.482602 (computed today) | holds: the MAD scaled to the standard deviation of a normal |
| heavy tail = high excess kurtosis (j69) | `scipy.stats.kurtosis` default `fisher=True` (excess) | holds as used |
| j72: skipping windows that overlap a kept motif window is "the trivial-match exclusion zone of matrix-profile motif search" (j71 docstring; VARIANTS j72 row) | Patel et al. 2002 abstract (non-trivial motifs); STUMPY `config.py` `STUMPY_EXCL_ZONE_DENOM = 4` and `motifs.py`, which applies the zone around every match of a kept motif before picking the next; j71's code skips a window when `abs(from_end_i − from_end_j) < length` on the kept window's own route | **imprecise; clarified (c).** Same idea, different width (a whole window against a quarter window by default) and scope (the kept window's route only, not every match). j72 was not scored and the zone did not change the pool (j72 row), so nothing else moves. The `VARIANTS.md` j72 row keeps its words |
| j71 "z-normalised" windows | j71's own definition (dimension means removed, one RMS for the whole window) | not standard z-normalisation (motif search usually scales each dimension by its own deviation), but j71 defines its own version and says why; not a misattribution, nothing changed |
| CP as a sum of rank-one terms; ALS from an SVD start (j74) | Kolda and Bader abstract (above); j74's code | holds. The SVD start is the leading left singular vectors of each unfolding, padded with Gaussian columns only when the rank exceeds a mode's size (not the case here) |
| "Tucker congruence ... near 1 in absolute value means two factors cancel" (j74 docstring L18-19, VARIANTS L2250) | arithmetic: two unit-norm rank-one terms with weights w1, w2 and product of mode cosines c have ‖w1 t1 + w2 t2‖² = w1² + w2² + 2 w1 w2 c, so they cancel only as c → −1; and a rerun of `cp_als` on the real tensor (script below) | **wrong as a general statement; fixed (d).** On H21b the reading holds: signed −0.917 (j74, terms 2 and 3, mode cosines 0.981, −0.953, 0.981) and −0.944 (j75, terms 5 and 7); the reruns reproduce fit 0.5026 and 0.3253 at the 2,000-iteration cap |
| "Tucker congruence" for the product over modes of the per-mode cosines (j74) | Lorenzo-Seva and ten Berge 2006 record (10.1027/1614-2241.2.2.57): Tucker's coefficient compares two factors | naming holds per mode; the product over modes is the usual CP degeneracy check, defined in j74's own docstring. Not changed |

### Fixes applied (commit `be1e0a93`)

All are marked 2026-12-20 with a pointer to this file. No code changed.

1. `j67_community.py` docstring, `results/h21/j67/report.md` (Method paragraph, j68 bullet, citation status) and the
   `VARIANTS.md` j67 recipe bullet: Leiden's defect restated, conductance's denominator stated with the measured
   153 of 992, both records verified.
2. `j69_ica.py` docstring, `results/h21/j69/report.md` and the `VARIANTS.md` j69 recipe bullet: record verified,
   sklearn's own source (Hyvärinen and Oja 2000) named.
3. `j71_motifs.py` docstring and `results/h21/j71/report.md` (j72 bullet): the exclusion zone's sources, width and
   scope.
4. `src/discovery/j74_cp.py` docstring, `results/h21/j74/report.md` (label-free paragraph) and the `VARIANTS.md` j74
   label-free bullet: the sign rule, with the measured signed values.

Left as they are (tagged table rows): the `VARIANTS.md` j68 row's conductance phrase and the j72 row's "trivial-match
exclusion zone" phrase. Both are imprecise in the ways (b) and (c) describe; neither changes a number.

## Task 2: Section 3 (Setup, L230-L474) and Appendix A (L1001-L1103)

Appendix A prints Table 7 (every row minus B3-behaviour on the final UniAD read and pooled), the all-rule finalist
intervals, the per-type caption note and the interim-lead paragraph. It has no `\cite` and names no outside work, so
it has nothing for this task. Its numbers are internal and were checked by review r33 against the result files.

Records: Crossref today for the 8 DOIs (Fail2Drive IROS 2026 pp. 11377-11384; SimLingo CVPR 2025 pp. 11993-12003;
Jaeger et al. ICCV 2023 pp. 8206-8215; UniAD CVPR 2023 pp. 17853-17862; Ward 1963 JASA 58(301):236-244; Jaccard 1912
New Phytologist 11(2):37-50; Efron 1979 Ann. Statist. 7(1):1-26; Field and Welsh 2007 JRSS B 69(3):369-390), the arXiv
API for 5 ids (1711.03938, 2503.09594, 2412.09602, 2603.19183, 2604.08535) with their comments, and the PMLR page of
CARLA (v78, pp. 1-16, "Conference on Robot Learning"). Every title, author list, venue, volume and page range in
`refs.bib` matches. `zimmerlin2024hidden`'s note matches the arXiv comment ("Technical report for the CVPR 2024
Workshop on Foundation Models for Autonomous Systems"). `swann2026sparse` is still on arXiv only (CoRL 2026 proceedings
not checked again today; r26 found them unpublished on 2026-12-19).

| Line | Key(s) | Sentence claims | Evidence | Verdict |
|---|---|---|---|---|
| 245-247 | `gerstenecker2026fail2drive` | each generalisation route has a base twin on the same road, so only one targeted change differs | abstract today: "Each shifted route is matched with an in-distribution counterpart, isolating the effect of the shift"; r24's PDF quote of Sec. 3.3 ("same location and with identical traffic configuration") in the tag | supported |
| 249-250 | `carla2017` | all driving runs in the CARLA simulator | abstract: "an open-source simulator for autonomous driving research" | supported |
| 265-266 | `Renz2025cvpr` | SimLingo is a vision-language-action driving model | title ("Vision-Only Closed-Loop Autonomous Driving with Language-Action Alignment"); abstract: one model for driving, vision-language understanding and language-action alignment | supported (r24 also cites Fail2Drive's "VLA" label) |
| 278-279 | `jaeger2023hidden`, `zimmerlin2024hidden` | TF++ is a camera and LiDAR model | r24's full-text quotes in the tag (ar5iv 2306.07957 Sec. 4 and App. A.3); Zimmerlin's abstract today concerns TF++'s training data for Leaderboard 2.0, so the pair is the right source for "TransFuser++" | supported |
| 288-289 | `hu2023uniad` | UniAD joins perception, prediction and planning in one network | r24: "incorporates full-stack driving tasks in one network"; title "Planning-oriented Autonomous Driving" (Crossref today) | supported |
| 335-336 | `ward1963hierarchical` | a Ward hierarchical clustering | Ward's abstract today: merges "the union of all possible n(n − 1)/2 pairs" with the best value of an objective function, repeated "until only one group remains" | supported. That the paper's worked criterion is the error sum of squares (scipy's `ward`) is from earlier rounds, not re-read |
| 428-429 | `swann2026sparse` | B7-pool uses statistics of a sparse dictionary's latents, after Dr. VLA | abstract today: SAEs "learn sparse dictionaries over model activations"; r13's reading of Sec. 3.2 (per-feature statistics) | supported |
| 442-443 | `jaccard1912distribution` | Jaccard overlap = intersection over union | record verified today (no abstract in OpenAlex; the open copy is a PDF, not read); earlier rounds (r9-r18) | supported, carried |
| 450-452 | `efron1979bootstrap`, `field2007bootstrapping` | routes in one pair are not independent, so the pair bootstrap resamples pairs, not routes | Efron: "A general method, called the 'bootstrap,' is introduced"; Field and Welsh: "the cluster bootstrap gives consistent estimates under both the transformation and the random-effect model" | supported. Their theory covers variance estimates for functions of means and sums of squares in one-way arrays; the sentence claims only the resampling unit, not calibration for the Jaccard score, and calibration is checked elsewhere in the paper (post hoc) |

Uses checked: 11. Unsupported: 0. New proposals: 0.

## Paper findings for the owner (no edit made; review r36 owns `docs/mock-paper/`)

- None in Section 3 or Appendix A. The 11 uses hold and the 11 records match.
- Carried from r26 (Section 2, owner's decision, not new): the optional sentence that Gupta et al. and RoboART also
  retrain on what they find; Swann and Jin page numbers (proceedings not out); the absence sentence at L217-218 rests
  on a keyword scan for three of the six works.

## Still open

- Bodies not read: Blondel et al. 2008 (an open copy is a PDF), Traag et al. 2019 (PDF), Hyvärinen 1999 (closed; that
  log cosh is one of its contrast functions is from memory), Patel et al. 2002 and Yeh et al. 2016 (the exclusion-zone
  width each paper uses), Kolda and Bader 2009. No files were downloaded.
- PhenoGraph's edge weights (j67 "Not run") were not checked.
- Uncovered method blocks: j16-j44 (apart from j45-j47's SSC check in r3) and j48-j66 (archetypes, distribution
  distances, DTW, DMD, persistent homology, path signatures, biclustering). The next contiguous block is j56-j66.
- Carried unchanged from r26: the Ting et al. 2016, Liu et al. 2008, Ankerst et al. 1999, Percival and Walden 2000 and
  Blei et al. 2003 bodies, and r25's carried list.

## Commands

```bash
# setup (RESUME-RULES.txt)
L=~/autoresearch-local; wt=$L/wt/20261220-015228-2701
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land lw/20261220-015228-2701:lw/20261220-015228-2701; git checkout -q lw/20261220-015228-2701
# coverage of earlier rounds
for f in results/h21/cite-audit*.md; do grep -oE '\bj[0-9]{2,3}[a-z]?\b' $f; done | sort -u
# records and abstracts (one request each, generic User-Agent)
curl -s -A "$UA" https://api.crossref.org/works/{10.1088/1742-5468/2008/10/P10008,10.1038/s41598-019-41695-z,10.1109/72.761722,10.1016/S0893-6080(00)00026-5,10.1109/IROS61738.2026.11777025,10.1109/CVPR52734.2025.01120,10.1109/ICCV51070.2023.00757,10.1109/CVPR52729.2023.01712,10.1080/01621459.1963.10500845,10.1111/j.1469-8137.1912.tb05611.x,10.1214/aos/1176344552,10.1111/j.1467-9868.2007.00593.x}
curl -s -A "$UA" "https://api.crossref.org/works?rows=3&query.bibliographic=Mining+motifs+in+massive+time+series+databases+Patel+Keogh+Lin+Lonardi"
curl -s -A "$UA" https://api.openalex.org/works/doi:{the DOIs above,10.1109/ICDM.2016.0179,10.1109/icdm.2002.1183925,10.1137/07070111X,10.1002/cem.1180080207,10.1027/1614-2241.2.2.57,10.1007/BF02310791}
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=1711.03938,2503.09594,2412.09602,2603.19183,2604.08535&max_results=10"
curl -s -L -A "$UA" https://proceedings.mlr.press/v78/dosovitskiy17a.html
curl -s -A "$UA" https://raw.githubusercontent.com/stumpy-dev/stumpy/main/stumpy/{config.py,motifs.py}
# code read: networkx 3.6.1 louvain_communities, leiden_communities, conductance docstrings; sklearn 1.9.0 FastICA docstring and _fit_transform
# checks on real inputs (read-only scripts in the session scratchpad):
PYTHONPATH=src python j67_vol.py results/savio/f2d-h21b/pool/cache-w50.npz results/savio/f2d-h21b/pool/frames.npz   # 496 edges, max part volume 153, half 496
PYTHONPATH=src python j74_sign.py results/savio/f2d-h21b/pool/frames.npz   # signed -0.917 / -0.944, fits 0.5026 / 0.3253
python -c "from scipy.stats import norm; print(1/norm.ppf(0.75))"   # 1.482602
# docstring-only check: ast.dump with docstrings removed, HEAD vs working tree, True for the four modules
# Task 2
awk 'NR>=230 && NR<=474 || NR>=1001 && NR<=1103 {if ($0 ~ /\\cite/) print NR": "$0}' docs/mock-paper/neurips/main.tex
git diff 95773edd HEAD -- docs/mock-paper/neurips/main.tex
# tests and guard
PYTHONPATH=src python -m pytest -q tests/test_j67_community.py tests/test_j69_ica.py tests/test_j71_motifs.py tests/test_j74_cp.py   # 18 passed
python scripts/check_sealed_imports.py
```
