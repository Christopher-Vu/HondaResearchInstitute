# Citation audit round 20: NeurIPS mock paper, 2026-12-14

Scope: the mock-paper edits since r19's last paper commit (44e442d) to this branch's base (ca0448d): review r25's
5ef55fa, 94fc38b and d6241ef, merged in 24918bf, and the orchestrator's count line 2eec603. Also r19's open items,
the bibliographic facts and method claims of the five outside works that the three new method reports cite (j168
VLAD, j163-j164 recurrence quantification, j173-j174 ordinal patterns), and the build. Worker branch
`lw/20261214-180000-c16`. **Line numbers refer to `main.tex` at ca0448d.**

Status: done.

## Summary

- **No citation use was added or reworded since r19** (Task 1). `refs.bib` is unchanged, and `main.tex` still has 39
  citation commands, 46 uses and 38 keys; every one of the 38 bib entries is cited. r25 and 2eec603 changed 6 printed
  passages. 3 name an outside method (the pair bootstrap, BCa, basic), each through a citation already in the paper,
  and all 3 hold against the reports they summarise. 0 wrong, 0 fixed in print.
- **None of the five new works reaches the paper.** VLAD, recurrence quantification and ordinal patterns appear in
  `main.tex` only inside the count comment at L358, and no bib entry names them. The checks in Task 2 are for the
  method reports and their docstrings, which this audit does not edit.
- **Bibliographic facts: all five verified** against Crossref, with Semantic Scholar, OpenAlex, PubMed, arXiv or the
  publisher's page agreeing (Task 2).
- **Method claims:** Marwan et al. 2007 **verified** from the authors' arXiv full text (all six measures, the natural
  log in ENTR, the line of identity left out of RR, and a fixed recurrence rate by a distance percentile). Jegou et al.
  2010 and Arandjelovic and Zisserman 2013 **partly verified**: their abstracts plus the NetVLAD paper (whose first
  author is Arandjelovic) give the residual sum and the intra-normalisation, but neither primary body was read.
  Webber and Zbilut 1994 **partly verified**: it is one of the sources of RQA, but laminarity and trapping time come
  from Marwan et al. 2002, by Marwan et al. 2007's own account. Bandt and Pompe 2002 **partly verified**: the abstract
  supports comparing neighbouring values and the invariance to monotone maps, and a review supports the tie rule.
  The delay and the worked example series were not checked against the paper.
- **Build:** 24 pages (r19: 23), 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, 4 underfull
  boxes. The body ends on page 9 and References start on page 9. The committed PDF (2eec603) matches a fresh build on
  all 24 pages, so no PDF is committed. Against the PDF at 44e442d, pages 4 and 7-24 changed.

## Task 1: citation uses since r19

`git diff 44e442d HEAD -- docs/mock-paper/neurips/`: `refs.bib` is unchanged, and no added or removed non-comment line
contains `\cite`. So the counts are r19's: 39 citation commands, 46 uses, 38 keys, 38 entries, all cited (counted
with `grep -o '\\cite[pt]\?{[^}]*}'` on non-comment lines). The printed passages that changed:

| Line | Commit | Passage | Outside attribution | Evidence | Verdict |
|---|---|---|---|---|---|
| 359 | 2eec603 | "running count reached at least 319 by 2026-12-14" | none | comment L358: j173-j174 tries 316-317, j163-j164 318-319 (`results/h21/j163/report.md:5-6`: "H21b has now been read by 319 tries") | not an attribution |
| 684 | 5ef55fa | "not with a third seed" | none | wording only (r24 nit) | not an attribution |
| 688-691 | 5ef55fa | "Rescored with other window lengths and axis counts, the two-seed reading turns to 'fell' in one setting and 'held' in another, each within 0.07 of a bar" | none | `results/h21/h27-window-topk/report.md:23-24`: "Both flips are within 0.07 of a bar" | not an attribution; holds |
| 894-895 | 5ef55fa | "For TF++, the caption-targeted version's gain is about that of A1 and A3" | none | comment L893: A0 − A2 +7.65, A0 − A1 +6.17, A0 − A3 +8.64 (`results/closed-loop/score-T.json`) | not an attribution |
| 1255-1268 | 5ef55fa, 94fc38b | window/top-k rescore: "Each flip lies inside that setting's own bootstrap interval ([0.85, 1.22] and [0.99, 1.78])" | the pair bootstrap, cited at L440 (`efron1979bootstrap`, `field2007bootstrapping`) | `h27-window-topk/report.md:24-25`: "each lies inside the ratio's own bootstrap interval (W 50 / k 5: [0.85, 1.22]; W 20 / k 15: [0.99, 1.78])"; :73-74: "the 2.5th to 97.5th percentile over 2,000 pair-bootstrap draws" | **holds**; same interval and citation as the rest of the paper |
| 1412-1420 | 5ef55fa | H27 coverage test: "the full pool's ratio fell below the BCa lower end in 18 sub-pools and below the basic lower end in 15, which that test's rule calls too high for BCa only, and on unrescaled ends in 9 and 8, neither called. Both corrections were too high for m40 on both pools" | BCa (`efron1987better`, L1356, L1388) and basic (`davison1997bootstrap`, L1356, L1389) | `results/h21/h27-interval-calibration/report.md:20-24`: "below the BCa lower end in 18 of 300 sub-pools ... and below the basic lower end in 15 ... BCa is called; basic is not ... On raw ends neither correction overcorrects m23 on H27 (9 and 8 of 300)"; :29-30: "BCa and basic both overcorrect m40 on both pools and on both sets of ends" | **holds**. That BCa is Efron 1987's interval and basic is Davison and Hinkley's still rests on secondary sources, as in r18 and r19 |
| 1733-1737 | 5ef55fa | Appendix G: "a coverage test on the dev pool's 50-pair sub-pools found that correction too high for m23 ...; on the three fresh seeds the percentile end was again never too high" | BCa (named at L1732) | `h27-interval-calibration/report.md:26-27`: "Its m23 lower end was above the truth in 0 of 300 sub-pools, as on H21b" | **holds** |

## Task 2: the five works the new method reports cite

All requests on 2026-12-14, one each, no file downloads. "Body" means the paper's text beyond its abstract.

### Bibliographic facts

| Work | As the reports give it | Crossref (DOI) | Agreeing sources | Verdict |
|---|---|---|---|---|
| Jegou et al. 2010 | "Jegou et al. 2010" (`src/discovery/j168_vlad.py:11`; `VARIANTS.md:2888`) | 10.1109/CVPR.2010.5540039: "Aggregating local descriptors into a compact image representation", Herve Jegou, Matthijs Douze, Cordelia Schmid, Patrick Perez, 2010 IEEE CVPR, pp. 3304-3311, June 2010 | Semantic Scholar (DBLP conf/cvpr/JegouDSP10); OpenAlex pp. 3304-3311 | **verified** |
| Arandjelovic and Zisserman 2013 | "Arandjelovic and Zisserman 2013" (`j168_vlad.py:13`) | 10.1109/CVPR.2013.207: "All About VLAD", Relja Arandjelovic, Andrew Zisserman, 2013 IEEE CVPR, pp. 1578-1585 | Semantic Scholar (DBLP conf/cvpr/ArandjelovicZ13); the VGG publication page (`robots.ox.ac.uk/~vgg/publications/2013/arandjelovic13/`), BibTeX "All about {VLAD}", CVPR 2013 | **verified** |
| Marwan et al. 2007 | "Marwan, Romano, Thiel and Kurths 2007, Physics Reports 438:237-329" (`results/h21/j163/report.md:19`) | 10.1016/j.physrep.2006.11.001: "Recurrence plots for the analysis of complex systems", N. Marwan, M. Carmen Romano, M. Thiel, J. Kurths, Physics Reports 438(5-6), 237-329, 2007 | arXiv 2501.13933 (authors' posting, 2025-01-09), journal_ref "Physics Reports, 438(5-6), 237-329 (2007)"; OpenAlex. Semantic Scholar gives the year as 2025 (the arXiv date) | **verified** |
| Webber and Zbilut 1994 | "J. Appl. Physiol. 76:965-973" (`j163/report.md:20`) | 10.1152/jappl.1994.76.2.965: "Dynamical assessment of physiological systems and states using recurrence plot strategies", C. L. Webber, J. P. Zbilut, J. Appl. Physiol. 76(2), 965-973, February 1994 | PubMed 8175612 ("Webber CL Jr", "Zbilut JP", 76(2):965-73); OpenAlex | **verified** |
| Bandt and Pompe 2002 | "Bandt and Pompe 2002, Physical Review Letters" (`results/h21/j173/report.md:19`) | 10.1103/PhysRevLett.88.174102: "Permutation Entropy: A Natural Complexity Measure for Time Series", Christoph Bandt, Bernd Pompe, PRL 88(17), article 174102, 2002 | APS abstract page: "Phys. Rev. Lett. 88, 174102 – Published 11 April, 2002", "Received 19 June 2001"; PubMed 12005759 | **verified** (the reports omit volume and article number; adding "88, 174102" would complete it) |

### Method claims

| Work | Claim in the report or docstring | Source text | Verdict |
|---|---|---|---|
| Jegou et al. 2010 | VLAD: "for each codeword, the sum of the residuals x - c_k of the route's frames whose nearest codeword is c_k, K blocks of d numbers" (`j168_vlad.py:10-12`), and the whole vector "scaled to unit length" | **Abstract** (OpenAlex): "We first propose a simple yet efficient way of aggregating local image descriptors into a vector of limited dimension, which can be viewed as a simplification of the Fisher kernel representation". **Arandjelovic and Zisserman 2013 abstract**: "We start from VLAD, the state-of-the art compact descriptor introduced by Jegou et al.". **Secondary, NetVLAD** (Arandjelovic, Gronat, Torii, Pajdla, Sivic; arXiv 1511.07247, read as the ar5iv HTML page), Sec. 3.1, eq. (1): V(j,k) = Σ_i a_k(x_i)(x_i(j) − c_k(j)), with a_k(x_i) "1 if cluster c_k is the closest cluster to descriptor x_i and 0 otherwise"; "VLAD stores the sum of residuals (difference vector between the descriptor and its corresponding cluster centre) for each visual word"; "finally L2-normalized in its entirety [29]", where [29] is Jegou et al. 2010 | **partly verified.** The attribution and the recipe hold by two sources by Arandjelovic. The primary body was not read: the HAL record answered with a bot-detection page (not bypassed), and the PDF was not downloaded |
| Arandjelovic and Zisserman 2013 | "Each block is then scaled to unit length on its own (intra-normalisation; Arandjelovic and Zisserman 2013)" (`j168_vlad.py:12-13`) | **Abstract**: "we show that a simple change to the normalization method significantly improves retrieval performance". **Secondary, NetVLAD** Sec. 3.1: "The matrix V is then L2-normalized column-wise (intra-normalization [3])", where [3] is "R. Arandjelović and A. Zisserman. All about VLAD. In Proc. CVPR, 2013" | **partly verified.** Same caveat: the primary body was not read. Not attributed and not checked: j168 applies a signed square root (power normalisation) after the intra-normalisation and before the final unit length. The docstring cites no source for that step, which comes from other work (usually credited to Perronnin et al. 2010 and Jegou et al. 2012; not checked here). Whether "All about VLAD" combines intra-normalisation with the square root in that order is unverified |
| Marwan et al. 2007 | Six measures RR, DET, L, ENTR, LAM, TT (`j163_rqa.py:12-21`; `j163/report.md:19-28`); RR "over the N(N − 1) cells off the line of identity"; ENTR "Shannon entropy (nats)"; one minimum line length for both line types | Read in the arXiv HTML full text (`arxiv.org/html/2501.13933`, a web page). Sec. 3.5.1, eq. (41): RR = (1/N²) Σ R_ij, "except that the LOI is usually not included". Eq. (46): DET = Σ_{l≥lmin} l P(l) / Σ_{l≥1} l P(l), "is introduced as a measure for determinism". Eq. (47): L = Σ_{l≥lmin} l P(l) / Σ_{l≥lmin} P(l). Eq. (49): "ENTR = −Σ_{l=lmin}^N p(l) ln p(l)", "the Shannon entropy of the probability p(l) = P(l)/N_l". Sec. 3.5.3, eq. (62): LAM "is called laminarity", with v_min; eq. (63): TT "is called trapping time" | **verified.** Two small differences, neither a misattribution: Marwan's LAM and TT use their own v_min, where j163 uses one lmin for both line types (a stated choice), and RR's denominator with the line of identity left out is N(N − 1), which the source allows ("usually not included") |
| Marwan et al. 2007 | j164: "a fixed recurrence rate, Marwan et al. 2007" for a per-route eps at the 0.20-quantile of the route's own distances (`VARIANTS.md:2930`; `j163_rqa.py:35-37`) | Sec. 3.2 (threshold choice): "Other approaches use a fixed recurrence point density. In order to find an ε which corresponds to a fixed recurrence point density RR ..., the cumulative distribution of the N² distances between each pair of vectors P_c(D) can be used. The RR-th percentile is then the requested ε" | **verified.** Marwan's percentile is over all N² distances, self-pairs included; j164 takes it over i < j. That shifts eps slightly and does not change the attribution |
| Webber and Zbilut 1994 | Co-cited with Marwan et al. 2007 for "Six standard measures" (`j163_rqa.py:12-14`; `j163/report.md:19-21`) | **Abstract** (OpenAlex; body closed, Semantic Scholar "CLOSED", OpenAlex not open access): "We extend the original description of recurrence plots by computing an array of specific recurrence variables that quantify the deterministic structure and complexity of the plot". **Marwan et al. 2007, Sec. 3.5**: "several measures of complexity ... have been proposed in [50, 101, 14] and are known as recurrence quantification analysis (RQA)", where [101] is Webber and Zbilut 1994 and [14] is "N. Marwan, N. Wessel, U. Meyerfeldt, A. Schirdewan, and J. Kurths. Recurrence Plot Based Measures of Complexity and its Application to Heart Rate Variability Data. Physical Review E, 66(2):026702, 2002"; Sec. 3.5.3 credits the vertical-line measures to [14] ("these measures are able to find chaos-chaos transitions [14]") | **partly verified.** Webber and Zbilut 1994 is a correct source for RQA as such. Laminarity and trapping time are not from it but from Marwan et al. 2002. Which of RR, DET, L and ENTR the 1994 paper itself defines was not checked (body closed). If the report is revised: "Webber and Zbilut 1994 for the diagonal-line measures; Marwan et al. 2002 for LAM and TT; Marwan et al. 2007 for all six" |
| Bandt and Pompe 2002 | "An ordinal pattern ... takes D values of a series at a fixed delay tau and keeps only their rank order. ... A series becomes a histogram over these orders. The entropy of that histogram is the permutation entropy" (`j173/report.md:19-22`) | **Abstract** (APS page, OpenAlex, PubMed): "We introduce complexity parameters for time series based on comparison of neighboring values. ... invariance with respect to nonlinear monotonous transformations." **Secondary, Zanin, Zunino, Rosso and Papo 2012** (Entropy 14:1553, MDPI HTML), Sec. 2: the ordinal-pattern definition with consecutive values, then "Equation 2 can be further extended by considering an embedding delay τ" | **partly verified.** Rank orders of neighbouring values and the entropy of their histogram are supported by the abstract and title. Whether the 2002 paper itself uses a delay tau is **unverified**: the review presents the delay as an extension and does not credit it |
| Bandt and Pompe 2002 | "any increasing map of a coordinate leaves it unchanged" (`j173_ordinal.py:14-15`) | Abstract: "invariance with respect to nonlinear monotonous transformations" | **verified** (abstract) |
| Bandt and Pompe 2002 | Ties "broken by first occurrence: of two equal values, the earlier one ranks lower" (`j173_ordinal.py:11-12`; not attributed to the paper) | **Secondary, Zanin et al. 2012**, Sec. 5: "Bandt and Pompe [11] neglected equal values ... these authors proposed to rank possible equalities according to their order of emergence or to eliminate them by adding small random perturbations"; Sec. 2: "if two values are equal ..., they are ordered according to the time of their appearance" | **partly verified** (secondary); the code's rule matches it |
| Bandt and Pompe 2002 | "Bandt and Pompe's example series" (4, 7, 9, 10, 6, 11, 3) and permutation entropy 1.52 bits (`tests/test_j173_ordinal.py:19-36`; `VARIANTS.md:2905`) | Not found in any readable source; the body is closed (Semantic Scholar "CLOSED", OpenAlex not open access), and a tutorial review that may quote it (Riedl et al. 2013) answered with a bot-detection page (not bypassed). **Arithmetic, recomputed here:** at D = 3, tau = 1 the five windows give the histogram (2/5, 2/5, 1/5), entropy 1.5219 bits; at D = 2 it is (4/6, 2/6), 0.9183 bits | **unverified** that the series is the paper's. The test's numbers are right for the series either way, so the test does not depend on it |

Counts: bibliographic facts 5 of 5 verified. Method claims: 3 verified (Marwan ×2, Bandt and Pompe's invariance),
5 partly verified (Jegou, Arandjelovic and Zisserman, Webber and Zbilut, Bandt and Pompe's definition and its tie
rule), 1 unverified (the example series), and 1 step found uncited (j168's power normalisation). 0 claims found wrong.
One attribution is too broad (Webber and Zbilut for LAM and TT). None of this reaches the paper's printed text.

## Task 3: r19's open items

| Item | Check (2026-12-14) | Result |
|---|---|---|
| Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997, primary texts | not retried | **Unreachable, keep hedged** |
| Tipping and Bishop, journal version | not retried; `results/h21/j143/report.md:162` still reads "The citation (Tipping and Bishop 1999) is not in the citation ledger, so it is unverified" | **Closed against the 1998 report (r19)**; j143's owner can cite r19 |
| j133's "Nickel and Kiela's ranking loss" | `results/h21/j133/report.md:51-52` unchanged (last commit 118f1f3) | **Open, for j133's owner**; suggested words as r19 |
| `docs/paper/refs.bib`, 11 entries | last commit still 4126925 (2026-11-20) | **Still 11, for Chris** |
| Checklist licence sentence | unchanged | **Optional, for the paper's owner** (r19 Task 3 wording) |
| Cochran 1977; `freeze-rule/report.md:20`; replay route list; r13 item 4; concern 161 | no web source closes these | **Carried over** |

## Task 4: build

`tectonic -X compile main.tex --keep-logs` on `main.tex` at ca0448d (this round changed no source).

| | fresh build (ca0448d) | committed PDF (2eec603) | r19 base (44e442d) |
|---|---|---|---|
| pages | 24 | 24 | 23 |
| undefined references (`main.log`) | 0 | | 0 |
| BibTeX warnings (`main.blg`) | 0 | | 0 |
| `[?]` in the text | 0 | 0 | 0 |
| overfull boxes | 0 | | 0 |
| underfull boxes | 4 | | 4 |
| body ends ("Proxy and simulator" item) | page 9 | page 9 | page 9 |
| References start | page 9 | page 9 | page 9 |

The 4 underfull boxes are the paragraphs at L399-402 (one) and L1031-1041 (three), the same two paragraphs as r19
(moved by 2 and 7 lines). The fresh build's `pdftotext -layout` text equals the committed PDF's on all 24 pages, so
the committed PDF matches its source and **no PDF is committed**. Against the PDF at 44e442d, pages 4 and 7-24
changed. The body grew by r25's two lines on page 7 and the appendix by the two new paragraphs, which adds page 24.

## Still open

- Webber and Zbilut 1994 is cited for LAM and TT, which are Marwan et al. 2002's. For the owner of
  `results/h21/j163/report.md` and `src/discovery/j163_rqa.py`. Not in the paper.
- Jegou et al. 2010 and Arandjelovic and Zisserman 2013: primary bodies not read; the HAL copy is behind a
  bot-detection page. A person with the PDFs closes these. j168's power normalisation has no citation.
- Bandt and Pompe 2002: the delay tau and the example series are unverified against the paper (closed access).
- Carried from r19: Holm, Efron 1987 and Davison (unreachable, keep hedged); j133's loss wording; `docs/paper/refs.bib`
  (Chris); the checklist licence wording; Cochran; `freeze-rule/report.md:20`; the replay route list; r13 item 4;
  concern 161.

## Commands

Branch `lw/20261214-180000-c16` (clone of `~/autoresearch-local/land` at ca0448d; `git pull --ff-only` there printed
"Cannot fast-forward to multiple branches", and `git status -sb` shows `main...origin/main` level). Scratch:
`$TMPDIR/c16` (`/tmp/claude-501/c16`); scripts in `$TMPDIR/c16tools`, run with `python -I`.

```bash
UA='cite-check/1.0 (generic)'
# Task 1
git log --oneline -3 -- results/h21/cite-audit-neurips-20261213-r19.md        # f12c275, e11306f, 6774eef
git log --format='%h %ad %s' -12 -- docs/mock-paper/neurips/                     # 44e442d is r19's paper commit
git diff 44e442d HEAD -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
grep -v '^\s*%' main.tex | grep -o '\\cite[pt]\?{[^}]*}' | wc -l               # 46 uses; 38 unique keys; 38 entries
grep -n -i -E "vlad|recurrence|ordinal|bandt|marwan|jegou|webber" main.tex refs.bib  # only the L358 comment
sed -n 1,30p results/h21/h27-window-topk/report.md; sed -n 1,42p results/h21/h27-interval-calibration/report.md
# Task 2 (one request each)
for d in 10.1109/CVPR.2010.5540039 10.1109/CVPR.2013.207 10.1016/j.physrep.2006.11.001 \
         10.1152/jappl.1994.76.2.965 10.1103/PhysRevLett.88.174102; do
  curl -s -A "$UA" "https://api.crossref.org/works/$d"
  curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:$d?fields=title,year,venue,abstract,openAccessPdf,externalIds,citationCount"
  curl -s -A "$UA" "https://api.openalex.org/works/doi:$d?select=title,publication_year,abstract_inverted_index,open_access,primary_location,biblio"
done
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=2501.13933"
curl -s -L -A "$UA" https://arxiv.org/html/2501.13933 > arx-html.html; python -I h2t.py arx-html.html > marwan.txt
grep -n -i -E "laminarity|trapping time|determinism|recurrence rate|fixed recurrence|Webber|Theiler" marwan.txt
curl -s -A "$UA" "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=8175612,12005759&retmode=json"
curl -s -L https://www.robots.ox.ac.uk/~vgg/publications/2013/arandjelovic13/       # abstract, BibTeX
curl -s -L https://ora.ox.ac.uk/objects/uuid:163cd743-4b36-46ab-bd00-7c1079373802  # abstract
curl -s -L https://hal.inria.fr/inria-00548637                                      # bot-detection page; stopped
curl -s -L https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.88.174102     # dates, abstract
curl -s -L https://www.mdpi.com/1099-4300/14/8/1553/htm                            # Zanin et al. 2012 review
curl -s -L https://ar5iv.labs.arxiv.org/html/1511.07247                            # NetVLAD, Sec. 3.1
curl -s -L https://link.springer.com/article/10.1140/epjst/e2013-01862-7           # bot-detection page; stopped
curl -s "https://en.wikipedia.org/w/api.php?action=query&prop=extracts&titles=Permutation%20entropy&format=json"  # no page
curl -s -G https://api.semanticscholar.org/graph/v1/snippet/search ...              # 429 three times; dropped
python -I -c "...permutation entropy of (4,7,9,10,6,11,3) at D 2 and 3..."           # 0.9183, 1.5219 bits
# Task 3
sed -n 51,52p results/h21/j133/report.md; sed -n 162p results/h21/j143/report.md
git log -1 -- docs/paper/refs.bib                                                    # 4126925
# Task 4
(cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $B --keep-logs)
pdfinfo main.pdf; grep -c -i undefined main.log; cat main.blg; grep -c -i overfull main.log; grep -n -i underfull main.log
pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf committed.txt; cmp committed.txt main.txt   # same
git show 44e442d:docs/mock-paper/neurips/mock-paper-neurips.pdf > r19.pdf
for i in 1..24: pdftotext -f $i -l $i -layout <pdf> - | md5      # differ from r19.pdf on 4, 7-24
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
# no Python or test file touched, so pytest was not run
```
