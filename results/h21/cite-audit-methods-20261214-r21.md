# Citation audit round 21: method reports, 2026-12-14

Scope: the attribution problems that round 20 (`results/h21/cite-audit-neurips-20261214-r20.md`) found in the method
reports j163, j168 and j173, and the outside works cited by the two newest families: Perronnin, Sanchez and Mensink
2010 (j178, Fisher vectors) and Gretton et al. 2012 (j183, the maximum mean discrepancy, MMD). Worker branch
`lw/20261214-194500-c17`, cloned from `~/autoresearch-local/land` at `f54aa73`. The paper (`docs/paper/`,
`docs/mock-paper/`) and `upstream-99p/` were not touched; none of these works is cited in the paper (r20).

Status: done.

## Summary

- **Fixed: 3 attribution problems** in the method reports, their `VARIANTS.md` rows, their docstrings and one test
  comment (Task 1). (a) j163 credited Webber and Zbilut 1994 with all six recurrence measures. Laminarity (LAM) and
  trapping time (TT) are defined in Marwan et al. 2002, which this round **verified** (record and full text). (b) j173
  credited the delay tau to Bandt and Pompe 2002. A review says their original used consecutive values (tau = 1) and
  that the delay came later, so the report now says that. The example series stays **unverified** as theirs. "PRL 88,
  174102" was added. (c) j168's signed square root had no citation. It is now marked: its source is Perronnin et al.
  2010 by two secondary sources, and its use on VLAD has no verified source.
- **Perronnin, Sanchez and Mensink 2010: record verified, method claims partly verified** (secondary sources only;
  the body sits behind a bot check). **Gretton et al. 2012: record and abstract verified, method claims partly
  verified** from the authors' 2008 arXiv version. The 2012 body is a PDF and was not read. 0 claims found wrong.
- One new difference found: VLFeat applies VLAD's square root **before** the per-block normalisation, and j168
  applies it **after**. j168 stopped before any score on a test that this order does not affect (pairs sharing no
  codeword), so no number changes. It is recorded in the j168 report.

## Task 1: changes to the method reports

All web requests on 2026-12-14, one each, no file downloads (HTML pages and API JSON only).

### Marwan et al. 2002 (new record, checked first)

| Field | Crossref (DOI 10.1103/PhysRevE.66.026702) | Agreeing sources |
|---|---|---|
| title | "Recurrence-plot-based measures of complexity and their application to heart-rate-variability data" | OpenAlex (same title); arXiv physics/0201064 ("Recurrence Plot Based Measures of Complexity and its Application to Heart Rate Variability Data") |
| authors | Norbert Marwan, Niels Wessel, Udo Meyerfeldt, Alexander Schirdewan, Jürgen Kurths | arXiv: the same five |
| venue | Physical Review E 66(2), article 026702, published 2002-08-06 | arXiv journal_ref "Physical Review E, 66(2), 2002, 026702"; OpenAlex 66(2) 026702 |

Verdict: **verified** (Phys. Rev. E 66:026702, 2002).

Full text read as the ar5iv HTML page of arXiv physics/0201064:

- Sec. III, eq. (2) defines Λ as Σ_{v≥vmin} vP(v) / Σ_{v≥1} vP(v), "and call it laminarity Λ". Eq. (3) defines
  T as Σ_{v≥vmin} vP(v) / Σ_{v≥vmin} P(v), "what we call trapping time T". So LAM and TT are **defined here**.
- Sec. II: "Zbilut and Webber have recently developed the recurrence quantification analysis (RQA) to quantify an RP
  [23–25]. They define measures using the recurrence point density and the diagonal structures in the recurrence plot,
  the recurrence rate, the determinism, the maximal length of diagonal structures, the entropy and the trend." Here
  [24] is "C. L. Webber Jr. and J. P. Zbilut, Journal of Applied Physiology 76, 965 (1994)"; [23] is Trulla et al.
  1996 and [25] is Zbilut and Webber 1992.
- The abstract (arXiv, OpenAlex): "we propose measures of complexity based on vertical structures in recurrence
  plots".

So RR, DET and ENTR go back to Zbilut and Webber's papers as a group, of which the 1994 paper is one. The mean
diagonal length L is in Marwan et al. 2007 (eq. 47, r20). Which of these the 1994 paper itself defines is still
**unverified**, because its body is closed (r20).

### The changes

| File | Before | After | Evidence |
|---|---|---|---|
| `results/h21/j163/report.md:19-25` | "Recurrence quantification analysis (Marwan, Romano, Thiel and Kurths 2007, ...; Webber and Zbilut 1994, ...; neither is in ..., so both are unverified) sums the plot up in six numbers" | Marwan et al. 2007 for all six; the density and diagonal-line measures go back to Zbilut and Webber, among them Webber and Zbilut 1994; LAM and TT from Marwan et al. 2002 (Phys. Rev. E 66:026702); what the 1994 paper itself defines is unverified | Marwan et al. 2002, Sec. II-III (above); Marwan et al. 2007, Sec. 3.5 (r20) |
| `results/h21/j163/report.md:173-175` (Limits) | "The RQA citations (Marwan et al. 2007; Webber and Zbilut 1994) are not in the citation ledger." | adds Marwan et al. 2002 and this audit | as above |
| `VARIANTS.md` j163+ section, "No recurrence-plot measure" item | the same co-citation of 1994 and 2007 for all six measures | the same correction, marked "attribution corrected 2026-12-14" | as above |
| `src/discovery/j163_rqa.py:13-16` (docstring) | the same | the same correction | as above |
| `results/h21/j173/report.md:19-24` | "An ordinal pattern (Bandt and Pompe 2002, Physical Review Letters; ...) takes D values of a series at a fixed delay tau" | the pattern is defined with tau first; Bandt and Pompe 2002 (Phys. Rev. Lett. 88, 174102) introduced the patterns and permutation entropy for consecutive values; the delay is a later extension, credited by the ordpy paper to Cao et al. 2004 and Zunino et al. 2010 (not checked) | see below |
| `results/h21/j173/report.md:164-166` (Limits) | "The Bandt and Pompe 2002 citation is not in the citation ledger, so it is unverified." | record and abstract checked; body not read; credited with tau = 1 only; the series unverified as the paper's | as above |
| `VARIANTS.md` j173+ section, "No ordinal-pattern row" item | "(Bandt and Pompe 2002, Physical Review Letters; ...) replace each window of D values at delay tau" | adds "Phys. Rev. Lett. 88, 174102, for consecutive values, tau = 1"; the delay as a later extension | as above |
| `VARIANTS.md` j173+ section, "Recipe" item | "Bandt and Pompe's 7-value example gives the hand-counted histograms" | "the 7-value series (4, 7, 9, 10, 6, 11, 3) (said here to be Bandt and Pompe's example; unverified ...)" | as above |
| `src/discovery/j173_ordinal.py:10-12` (docstring) | "(Bandt and Pompe 2002, Physical Review Letters; not in the citation ledger, so unverified)" | adds "88, 174102, for tau = 1; the delay is a later extension" | as above |
| `tests/test_j173_ordinal.py:19` (comment only) | "Bandt and Pompe's example series." | "A 7-value series often used as Bandt and Pompe's example (unverified against their paper)." | as above; the test's assertions are unchanged |
| `results/h21/j168/report.md:15-20` | no word on the signed square root | the step is named, sourced to Perronnin et al. 2010 by secondary sources, its use on VLAD and its order marked as unsourced, and VLFeat's different order noted | see Task 2, Perronnin |
| `src/discovery/j168_vlad.py:13-15` (docstring) | "signed square root (power normalisation)" with no source | adds "from Perronnin et al. 2010's improved Fisher vector by secondary sources; its use here, after the intra-normalisation, has no verified source" | as above |

**Bandt and Pompe 2002: the evidence.** The record (Crossref, the APS page, PubMed) was verified in r20: Phys. Rev.
Lett. 88, 174102. The abstract says "comparison of neighboring values". The ordpy paper (Pessa and Ribeiro, arXiv
2102.06786, journal_ref "Chaos 31, 063110 (2021)", read as the ar5iv HTML page), Sec. 2: "Bandt and Pompe's original
proposal was restricted to τx = 1 (that is, data partitions comprised of consecutive time series elements), and the
embedding delay was further introduced by Cao et al. [51] and Zunino et al. [26]". Here [51] is Cao, Tung, Gao,
Protopopescu and Hively, Phys. Rev. E 70, 046217 (2004), and [26] is Zunino, Soriano, Fischer, Rosso and Mirasso,
Phys. Rev. E 82, 046212 (2010). Neither was checked. This matches r20's review source (Zanin et al. 2012), which
presents the delay as an extension. So "the delay is a later extension" rests on two secondary sources, and
**partly verified** is the right word. The ordpy paper also uses the series (4, 7, 9, 10, 6, 11, 3) in its code
examples (for example `complexity_entropy([4,7,9,10,6,11,3], dx=2)` returns 0.918, r20's D = 2 value), but it does not
say the series is Bandt and Pompe's. So that remains **unverified**.

One more difference between secondary sources, recorded and not acted on. ordpy credits the tie rule "maintain the
occurrence order" to Cao et al. [51], and says adding small noise "was initially proposed in Bandt and Pompe's seminal
work". r20's Zanin et al. 2012 says Bandt and Pompe proposed both. j173 does not credit its tie rule to anyone, so no
text changes.

**Protocol note.** The `VARIANTS.md` edits change attribution text only. They change no recipe, rule, grid or
threshold, and they govern no new output.

## Task 2: the two newest families

### Perronnin, Sanchez and Mensink 2010 (j178)

| Field | As j178 gives it (`results/h21/j178/report.md:21`) | Crossref (DOI 10.1007/978-3-642-15561-1_11) | Agreeing sources |
|---|---|---|---|
| title | (not given; called "the improved Fisher kernel") | "Improving the Fisher Kernel for Large-Scale Image Classification" | OpenAlex; Semantic Scholar (DBLP key conf/eccv/PerronninSM10) |
| authors | Perronnin, Sanchez and Mensink | Florent Perronnin, Jorge Sánchez, Thomas Mensink | Semantic Scholar: F. Perronnin, Jorge Sánchez, Thomas Mensink |
| venue | ECCV 2010, LNCS 6314, pp. 143-156 | Lecture Notes in Computer Science, Computer Vision – ECCV 2010, pp. 143-156, 2010, Springer | OpenAlex: volume 6314, pp. 143-156 |

Verdict: **verified**.

Body: the abstract is not in Crossref, OpenAlex or Semantic Scholar ("elided by the publisher"). The Springer page
and the HAL record (`hal.science/inria-00548630`) both answered with a bot check, which was not bypassed. The open copy
is a PDF and was not downloaded. So no claim was checked against the primary text.

| Claim | Where | Source text | Verdict |
|---|---|---|---|
| A route's Fisher vector is the gradient for each component's mean and variance under a diagonal Gaussian mixture, weighted by soft responsibilities: G_mean_k = Σ_t g_tk (x_t − m_k)/s_k / (T sqrt(w_k)), G_var_k = Σ_t g_tk ((x_t − m_k)²/s_k² − 1) / (T sqrt(2 w_k)) | `j178_fisher.py:11-17`; `VARIANTS.md` j178+ recipe; `j178/report.md:12-13` | **VLFeat documentation**, "Fisher vector fundamentals" (`vlfeat.org/api/fisher-fundamentals.html`), which "describes the Fisher Vector (FV) of [23] [24]", where [24] links to `perronnin10improving`: u_jk = 1/(N sqrt(π_k)) Σ_i q_ik (x_ji − μ_jk)/σ_jk, v_jk = 1/(N sqrt(2π_k)) Σ_i q_ik [((x_ji − μ_jk)/σ_jk)² − 1]. **Chatfield, Simonyan, Vedaldi and Zisserman 2014** (arXiv 1405.3531, ar5iv HTML), Sec. 2.1: "First and second order differences between each descriptor x_i and its Gaussian cluster mean μ_k are accumulated ... appropriately weighed by the Gaussian soft-assignments and covariance, leading to a 2KD-dimensional image representation", citing [3] = Perronnin, Sánchez and Mensink, ECCV 2010 | **partly verified** (secondary). VLFeat's two formulas match j178's term for term |
| Signed square root, then scale to unit length ("improved") | `j178_fisher.py:19-20`; `VARIANTS.md` j178+ recipe | **VLFeat**, "Normalization and improved Fisher vectors": "The improved Fisher Vector [24] (IFV) ... signed squared rooting", then "normalized by the l2 norm". **Chatfield et al. 2014**, Sec. 2.1: "The improved version of the Fisher vector involves post-processing φ_FV by computing the signed square-root of its scalar components and normalising the result to a unit ℓ2 norm. The details of this construction can be found in [3]" | **partly verified** (secondary) |
| The name "improved Fisher kernel" | `j178/report.md:13-14`; `j178_fisher.py:11-12` | The title says "Improving the Fisher Kernel". Both secondary sources say "improved Fisher vector" | **holds** as a paraphrase of the title. Whether the paper uses the phrase is unverified |

Change made: `results/h21/j178/report.md:21-28` now gives the verified record, the two secondary sources and the
"partly verified" verdict, in place of "treat the formulas as unverified".

### Gretton, Borgwardt, Rasch, Schölkopf and Smola 2012 (j183)

| Field | As j183 gives it (`results/h21/j183/report.md:20`) | JMLR page (`jmlr.org/papers/v13/gretton12a.html`) | Agreeing sources |
|---|---|---|---|
| title | (not given; "the maximum mean discrepancy") | "A Kernel Two-Sample Test" | OpenAlex |
| authors | Gretton, Borgwardt, Rasch, Schoelkopf and Smola | Arthur Gretton, Karsten M. Borgwardt, Malte J. Rasch, Bernhard Schölkopf, Alexander Smola | OpenAlex: the same five |
| venue | JMLR, 2012 | "13(25):723−773, 2012" | OpenAlex: Journal of Machine Learning Research 13, pp. 723-773, 2012 |

Verdict: **verified**. JMLR issues no DOI, so Crossref has no record of it. A Crossref search returned the 2007 NIPS
paper "A Kernel Method for the Two-Sample-Problem" (same five authors), which is an earlier paper and not the cited
one. The DBLP API answered with a bot check, which was not bypassed. The report now gives "JMLR 13:723-773".

The 2012 body is a PDF and was not read. The authors' arXiv version, 0805.2368v1 (2008-05-15, "A Kernel Method for
the Two-Sample Problem", the same five authors), is an earlier text of the same work. It was read as the ar5iv HTML
page. That makes it a precursor, not the cited text.

| Claim | Where | Source text | Verdict |
|---|---|---|---|
| The MMD is the distance between two distributions' mean embeddings in a kernel's feature space | `j183/report.md:20-22`; `j183_mmd.py:9-10` | **2012 abstract** (JMLR page): "Our test statistic is the largest difference in expectations over functions in the unit ball of a reproducing kernel Hilbert space (RKHS), and is called the maximum mean discrepancy (MMD)". **arXiv 2008**, Lemma 4: MMD[F, p, q] = ‖μ[p] − μ[q]‖_H | **verified** (abstract) for the definition; the mean-embedding form **partly verified** (2008 version) |
| MMD²(i, j) = G_ii + G_jj − 2 G_ij with G the mean kernel value over all frame pairs, "the biased (V-statistic) form, which is exactly the squared distance between the two empirical mean embeddings" | `j183/report.md:24`; `j183_mmd.py:12-15` | **arXiv 2008**, eq. (6): MMD_b = [1/m² Σ k(x_i, x_j) − 2/(mn) Σ k(x_i, y_j) + 1/n² Σ k(y_i, y_j)]^{1/2}, obtained by "substituting the empirical estimates μ[X] ... and μ[Y] ... of the feature space means"; eq. (2) is called "A biased empirical estimate of the MMD" | **partly verified** (2008 version). The phrase "V-statistic" is not in the passages read |
| sigma from the median distance between frames (the "median heuristic") | `j183/report.md:60-61`; `j183_mmd.py:36-37` (not attributed) | **arXiv 2008**, Sec. 8: "We set σ to be the median distance between points in the aggregate sample, as a compromise between these two extremes: this remains a heuristic" | **consistent**. j183 takes the median over all failing-route frames, not over the two samples being compared. That is a stated choice, and the report does not credit it to Gretton |
| The Gaussian kernel is characteristic, so the embedding sees the whole distribution | `j183_mmd.py:23` (not attributed before this round) | **arXiv 2008**, Sec. 9: "Fukumizu et al. establish that Gaussian and Laplace kernels are characteristic on R^d" | **partly verified** (secondary). The docstring now credits Fukumizu et al. 2008, as cited by Gretton et al. Fukumizu et al. was not checked |
| As sigma grows, MMD² × sigma² tends to the squared distance between the cloud means | `j183/report.md:27-28`; `j183_mmd.py:21-22` (not attributed) | Derivation: with k = exp(−d²/(2σ²)) ≈ 1 − d²/(2σ²) and the biased form, MMD² ≈ ‖μ_i − μ_j‖²/σ². **Checked numerically here** on two random clouds (30 and 40 points in 5 dimensions): MMD²σ² = 1.6116, 1.7031 and 1.7041 at σ 10, 100 and 1000, against ‖μ_i − μ_j‖² = 1.7041 | **holds** (not a citation) |
| The unbiased MMD "is not a Euclidean distance" | `j183/report.md:159-161` (not attributed) | arXiv 2008, eq. (5): an unbiased U-statistic estimate of MMD², which can be negative | **holds** (not a citation) |

Changes made: `results/h21/j183/report.md:20-22` and `:169-172` now give the volume and pages, the verdicts and this
audit; `src/discovery/j183_mmd.py:23` credits "characteristic" to Fukumizu et al. 2008 (as cited, unverified), and its
paragraph was rewrapped.

Counts for Task 2: bibliographic facts 2 of 2 verified. Of the 9 method-claim rows: 5 partly verified (the Fisher
vector formulas, the improved normalisation, the MMD's mean-embedding form, its biased form, the characteristic
kernel), 1 verified from the abstract with its formula partly verified (the MMD definition), and 3 that need no
citation or are a paraphrase and hold (the "improved Fisher kernel" name, the large-sigma limit, the unbiased-MMD
remark), plus the median width, consistent with the 2008 text. 0 wrong.

## Still open

- Webber and Zbilut 1994: which of RR, DET, L and ENTR it defines itself (body closed).
- Bandt and Pompe 2002: whether (4, 7, 9, 10, 6, 11, 3) is the paper's example; Cao et al. 2004 and Zunino et al.
  2010 not checked.
- Perronnin et al. 2010 and Gretton et al. 2012: primary bodies not read (bot check; PDF). A person with the PDFs
  closes these.
- j168: whether any VLAD paper applies the signed square root after intra-normalisation. Arandjelovic and Zisserman
  2013 body still unread (r20).
- r20's other open items are unchanged and out of scope here.

## Commands

Clone `~/autoresearch-local/wt/20261214-194500-c17` (from `~/autoresearch-local/land` at `f54aa73`). Scratch:
`$TMPDIR/c17` (`/tmp/claude-501/c17`); scripts in `/tmp/claude-501/c17tools`, run with `python -I`.

```bash
UA='cite-check/1.0 (generic)'
curl -s -A "$UA" https://api.crossref.org/works/10.1007/978-3-642-15561-1_11
curl -s -A "$UA" https://api.crossref.org/works/10.1103/PhysRevE.66.026702
curl -s -A "$UA" "https://api.crossref.org/works?query.bibliographic=A+Kernel+Two-Sample+Test+Gretton+2012&rows=3"
curl -s -L -A "$UA" https://jmlr.org/papers/v13/gretton12a.html                      # record, abstract
curl -s -A "$UA" "https://dblp.org/search/publ/api?q=Kernel%20Two-Sample%20Test%20Gretton&format=json"   # bot check
curl -s -A "$UA" "https://api.openalex.org/works?search=A%20Kernel%20Two-Sample%20Test&filter=publication_year:2012&..."
curl -s -A "$UA" "https://api.openalex.org/works/doi:10.1007/978-3-642-15561-1_11?select=..."
curl -s -A "$UA" "https://api.openalex.org/works/doi:10.1103/PhysRevE.66.026702?select=..."
curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1007/978-3-642-15561-1_11?fields=..."
curl -s -A "$UA" "https://export.arxiv.org/api/query?search_query=ti:%22Recurrence%20plot%20based%20measures%20of%20complexity%22"
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=0805.2368"
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=2102.06786,1405.3531"
curl -s -L https://ar5iv.labs.arxiv.org/html/physics/0201064    # Marwan et al. 2002 full text
curl -s -L https://ar5iv.labs.arxiv.org/html/0805.2368          # Gretton et al. 2008 full text
curl -s -L https://ar5iv.labs.arxiv.org/html/1405.3531          # Chatfield et al. 2014
curl -s -L https://ar5iv.labs.arxiv.org/html/2102.06786         # ordpy (Pessa and Ribeiro 2021)
curl -s -L https://www.vlfeat.org/api/fisher-fundamentals.html https://www.vlfeat.org/api/vlad-fundamentals.html
curl -s -L https://link.springer.com/chapter/10.1007/978-3-642-15561-1_11   # bot check; stopped
curl -s -L https://hal.science/inria-00548630                               # bot check; stopped
python -I h2t.py <page>.html > <page>.txt; grep -n -i -E "laminarity|trapping time|Webber|median distance|..." <page>.txt
python -I -c "...MMD^2 sigma^2 against squared mean distance at sigma 10, 100, 1000..."     # 1.6116 1.7031 1.7041 / 1.7041
python -I edit.py fix.py fix2.py fix3.py fix4.py     # exact-string replacements in the files listed in Task 1 and 2
PYTHONPATH=src python -m pytest -q tests/test_j163_rqa.py tests/test_j168_vlad.py tests/test_j173_ordinal.py \
    tests/test_j178_fisher.py tests/test_j183_mmd.py                                     # 42 passed
PYTHONPATH=src python scripts/check_sealed_imports.py
```
