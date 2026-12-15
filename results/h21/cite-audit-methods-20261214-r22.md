# Citation audit round 22: method reports, 2026-12-14

Scope: the outside works cited by the newest method reports and the claims each report attributes to them.
`results/h21/j188/report.md` cites Rodriguez and Laio 2014 (density peaks) and Du, Ding and Jia 2016 (a
k-nearest-neighbour density). `results/h21/j193/report.md` cites Hennig 2007 (cluster-wise stability) and frames
Ward-tree lifetime as a form of persistence. The synthesis `results/h21/method-search-synthesis-20261214/` was
checked too. This round follows `results/h21/cite-audit-methods-20261214-r21.md`. Worker branch
`lw/20261214-000000-c18`, cloned from `~/autoresearch-local/land` at `4a09287`. The paper (`docs/paper/`,
`docs/mock-paper/`) and `upstream-99p/` were not touched. None of these works is cited in the paper.

Status: done.

## Summary

- **Fixed: 3 attribution problems**, in the two reports, their `VARIANTS.md` sections and their script docstrings.
  Every edit is marked "attribution corrected 2026-12-14". No rule, grid, threshold or number changed.
  (a) j188 said its density rho = 1 / d_3 "is from DPC-KNN". DPC-KNN does put a k-nearest-neighbour density into
  density peaks. But its formula, by a secondary source, is exp(−mean squared distance to the k nearest neighbours),
  not 1 / d_k. So the text now says that rho = 1 / d_3 is j188's own choice. (b) j188 called its `--density gaussian`
  option "the original paper's rho". The 2014 paper's main density is a cutoff count. Its authors later ran it with an
  exponential kernel at the same 2% width. (c) j193 called relative lifetime "the dendrogram version of a cluster's
  persistence (as in scale-space and HDBSCAN cluster selection)". It is neither HDBSCAN's stability nor a
  topological persistence. It is a monotone function of the lifetime on a log-height scale, and the text now says so.
- **Records: 3 of 3 verified.** Rodriguez and Laio 2014 (Science 344:1492-1496), Du, Ding and Jia 2016
  (Knowledge-Based Systems 99:135-145) and Hennig 2007 (Computational Statistics and Data Analysis 52(1):258-271).
- **Method claims:** Rodriguez and Laio: core idea **verified** from the abstract, and the rest **partly verified**
  from secondary sources, including a later paper by the same authors. Du et al.: **partly verified** (secondary only;
  no abstract reachable). Hennig: **partly verified** from the author's own `clusterboot` documentation. The
  ScienceDirect page answered with a bot check, which was not bypassed. No primary body was read; each is closed access
  or a PDF.
- **The synthesis cites no outside work.** There was nothing to check.

All web requests were made on 2026-12-14, one per page, with no file downloads (HTML pages and API JSON only).

## Rodriguez and Laio 2014 (j188)

| Field | As j188 gives it (`results/h21/j188/report.md:23`) | Crossref (DOI 10.1126/science.1242072) | Agreeing sources |
|---|---|---|---|
| title | (not given; "density-peak clustering") | "Clustering by fast search and find of density peaks" | OpenAlex; Semantic Scholar (PubMed 24970081) |
| authors | Rodriguez and Laio | Alex Rodriguez, Alessandro Laio | OpenAlex, Semantic Scholar: the same two |
| venue | Science, 2014 | Science 344(6191), pp. 1492-1496, 2014-06-27 | OpenAlex 344(6191) 1492-1496 |

Verdict: **verified**. The report now gives the volume and pages.

Body: the abstract is in OpenAlex, and Crossref holds the editor's summary. The full text is closed. The open copy
that Semantic Scholar lists is a PDF and was not fetched. Two secondary sources were read as HTML:
- **d'Errico, Facco, Laio and Rodriguez**, arXiv 1802.10549 (journal_ref "Information Sciences Volume 560, June 2021,
  Pages 476-492"), read as the ar5iv HTML page. Two of its authors wrote the 2014 paper.
- **Shan et al. 2022**, arXiv 2203.00973 (IEEE Access, DOI 10.1109/ACCESS.2022.3190958 per its page), Sec. II-A,
  read as the arXiv HTML page.

| Claim | Where | Source text | Verdict |
|---|---|---|---|
| Centres are routes denser than their neighbours and far from any denser route | `j188/report.md:23-26`; `j188_dpeaks.py:2-8`; `VARIANTS.md` j188+ | **Abstract** (OpenAlex): "cluster centers are characterized by a higher density than their neighbors and by a relatively large distance from points with higher densities" | **verified** (abstract) |
| delta is the distance to the nearest denser route, and the densest route gets its largest distance to any route | `j188_dpeaks.py:6-7`; `j188/report.md:24` | **Shan et al.**, eq. (2): δ_i = min over j with ρ_j > ρ_i of d_ij; eq. (3): for the point of maximum density, δ = max_j d_ij. Zeng et al. 2022 (below) states the same | **partly verified** (secondary) |
| Each route joins the group of its nearest denser route | `j188/report.md:25-26`; `j188_dpeaks.py:7-9` | **Shan et al.**, Sec. II-A: "The allocation principle is that each non-center point and its nearest point with a higher local density have the same cluster" | **partly verified** (secondary) |
| Centres are the routes with the largest gamma = rho × delta | `j188/report.md:25`; `j188_dpeaks.py:8` | **Shan et al.**: the original picks centres on the "decision graph" of ρ against δ, in its upper-right corner. Automatic choice by the product ρδ is credited to later work (Lv et al.). **d'Errico et al.**, Sec. on comparisons: "In the standard DP method, we compute the NMI as a function of the number of clusters, with the peaks chosen in order of decreasing γ=ρ·δ" | **partly verified**. Ranking by gamma is how the original's authors ran it later. Whether the 2014 paper itself defines gamma is **unverified**. The text now says this |
| `--density gaussian` is "the original paper's rho (a Gaussian kernel of width d_c ..., d_c the 2% quantile of pairwise distances, 2 by its rule of thumb)" | `j188_dpeaks.py:21-22`; `j188/report.md:36`; `VARIANTS.md` j188+ synthetic-check item | **Shan et al.**, eq. (1): ρ_i = Σ_{j≠i} χ(d_ij − d_c), with χ(a) = 1 for a < 0 and 0 otherwise. That is a cutoff count, and d_c is "the cut-off distance". **d'Errico et al.**: "Following the original algorithm [38], ... the density is estimated by the exponential kernel estimator whose width d_c is chosen in such a way that the average number of neighbors is the 2% of the total number of points" | **over-broad, corrected**. The paper's main density is a cutoff count. Its authors later ran the original with an exponential kernel, so "Gaussian" is partly verified at most, and the 2014 paper's own kernel and rule of thumb are **unverified**. The 2% rule matches the 2% quantile (next row) |
| d_c as the 2% quantile of pairwise distances gives an average neighbour count of 2% of the points | `j188_dpeaks.py:22` | Arithmetic: the mean over routes of the count of others within d_c equals 2 × (pairs below d_c) / N = 0.02 (N − 1) | **holds** (not a citation) |

## Du, Ding and Jia 2016 (j188)

| Field | As j188 gives it | Crossref (DOI 10.1016/j.knosys.2016.02.001) | Agreeing sources |
|---|---|---|---|
| title | (not given; "DPC-KNN") | "Study on density peaks clustering based on k-nearest neighbors and principal component analysis" | OpenAlex; Semantic Scholar (DBLP key journals/kbs/DuDJ16) |
| authors | Du, Ding and Jia | Mingjing Du, Shifei Ding, Hongjie Jia | OpenAlex: the same three |
| venue | 2016 | Knowledge-Based Systems 99, pp. 135-145, 2016-05 | OpenAlex 99, 135-145 |

Verdict: **verified**. The `VARIANTS.md` row and the report now give the journal, volume and pages.

Body: no abstract in Crossref, OpenAlex or Semantic Scholar ("elided by the publisher"). The publisher's page was not
tried, because the same site (ScienceDirect) answered the Hennig request with a bot check.

| Claim | Where | Source text | Verdict |
|---|---|---|---|
| DPC-KNN puts a k-nearest-neighbour density into density peaks | `j188/report.md:23`; `VARIANTS.md` j188+ | **Shan et al. 2022**, Sec. I: "Du et al. [18] introduced the idea of k nearest neighbors into DPC and redefined the calculation method of local density. Thus, the so-called DPC-KNN algorithm was successfully established." **arXiv 2610.01050** (GGDPC), Sec. 8: "DPC-KNN-PCA (Du et al., 2016), which estimates density via k-nearest neighbors in a principal component space" | **partly verified** (secondary) |
| "the k-nearest-neighbour density is from DPC-KNN", where j188's density is rho = 1 / d_3 | `j188/report.md:23-24`; `j188_dpeaks.py:12-13`; `VARIANTS.md` j188+ | **Zeng et al. 2022** (TCFormer, arXiv 2204.08680, ar5iv HTML), Sec. 3: "we utilize a variant of ... DPC-KNN [11]", where [11] is Du, Ding and Jia, with ρ_i = exp(−(1/k) Σ_{x_j ∈ KNN(x_i)} ‖x_i − x_j‖²) | **wrong as stated, corrected**. DPC-KNN's density, by this one secondary source (which calls its own a variant), is an exponential of the mean squared k-neighbour distance, not 1 / d_k. The two are not monotone transforms of each other, and gamma uses rho's value, so they can rank centres differently. j188's rule stays as it was; only the credit changed |

## Hennig 2007 (j193-j194)

| Field | As j193 gives it (`j193_order.py:22-23`) | Crossref (DOI 10.1016/j.csda.2006.11.025) | Agreeing sources |
|---|---|---|---|
| title | (not given; "cluster-wise stability") | "Cluster-wise assessment of cluster stability" | OpenAlex; Semantic Scholar (DBLP journals/csda/Hennig07); `results/h21/cite-verify/ledger.md:18` |
| author | Hennig | Christian Hennig | OpenAlex: Christian Martin Hennig |
| venue | Computational Statistics and Data Analysis, 2007 | Computational Statistics & Data Analysis 52(1), pp. 258-271, issued 2007-09 | OpenAlex 52(1) 258-271 (year 2006, the online date) |

Verdict: **verified**. Hennig 2007 is not in `upstream-99p/docs/CITATION_AUDIT.md` (0 matches). But its record was
already verified in `results/h21/cite-verify/ledger.md` and `docs/research/literature-review.md:60`, so
"not in the citation ledger, so unverified" was out of date.

Body: no abstract in Crossref, OpenAlex or Semantic Scholar. The ScienceDirect page answered with a bot check
("Are you a robot?"), which was not bypassed. The author's open copy is a PDF and was not fetched.
`docs/research/literature-review.md:56` says an earlier session read the ScienceDirect abstract, and this round could
not recheck that. The method was checked against the documentation of `clusterboot` in the R package fpc, whose author
is Christian Hennig (read as HTML at `rdrr.io/cran/fpc/man/clusterboot.html`). It says "The methods are described in
Hennig (2007)".

| Claim | Where | Source text | Verdict |
|---|---|---|---|
| An axis's cluster-wise stability is the mean over resamples of its best Jaccard with a refitted axis | `j193_order.py:22-27`; `j193/report.md:46-49`; `VARIANTS.md` j194 item | **clusterboot documentation**: "the Jaccard similarities of the original clusters to the most similar clusters in the resampled data are computed. The mean over these similarities is used as an index of the stability of a cluster" | **partly verified** (the author's documentation, not the paper) |
| Resampling by random 80% subsamples | as above | **clusterboot**: resampling schemes include "\"subset\": selecting random subsets from the dataset. Size determined by subtuning", and "The results in Hennig (2007) indicate that \"boot\" is generally informative and often quite similar to \"subset\"". The default size of `subtuning` was not read | **consistent**. Subsetting is one of Hennig's schemes. The 80% size and the 20 draws are j194's stated choices (fpc: "B=100 is recommended") |
| Both axes restricted to the kept failing routes before the Jaccard | as above | **clusterboot**, `bscompare`: the original clusters "are represented by their 'bootstrap versions', i.e., the points of the original cluster which also occur in the bootstrap sample" | **consistent** (the same idea, written for the bootstrap) |

Two notes from the same page, recorded and not acted on. First, the documentation gives reading guides that it says
refer to the bootstrap: "Below average Jaccard values of 0.6, clusters should not be trusted". j194's least stable
axis, the 12-route route-L8 #4 axis that carries Wall, scored 0.537 under 80% subsets. Second, it warns that
"clusters obtained by very inflexible clustering methods may be stable but not valid". j193's report already reads
stability as reproducibility only, so no text changes.

## "Ward-tree lifetime is a form of persistence" (j193)

The claim (`j193_order.py:18-19`; `VARIANTS.md` j193 recipe item; `j193/report.md:140`) is that relative lifetime,
1 − h_birth / h_death, "is the dendrogram version of a cluster's persistence (as in scale-space and HDBSCAN cluster
selection)". No work was cited by name.

| Compared with | Source | What it defines | Verdict |
|---|---|---|---|
| HDBSCAN cluster selection | **hdbscan documentation**, "How HDBSCAN Works" (`hdbscan.readthedocs.io`, HTML; the library is McInnes, Healy and Astels 2017, and the method is Campello, Moulavi and Sander 2013, both `[confirmed]` in `upstream-99p/docs/CITATION_AUDIT.md:324-325`) | λ = 1 / distance; λ_birth is "the lambda value when the cluster split off and became it's own cluster"; the stability of a cluster is Σ_{p ∈ cluster} (λ_p − λ_birth). The page also uses the words "persist" and "lifetime" | **not the same quantity**. In j193's bottom-up terms, λ_birth = 1 / h_death, and a member stays until 1 / h_birth because no point drops out of a Ward cluster. So HDBSCAN's stability is n (1 / h_birth − 1 / h_death), and j193's score is h_birth (1 / h_birth − 1 / h_death). They differ by the factors n and h_birth and can order axes differently |
| Topological persistence | **Otter et al.**, "A roadmap for the computation of persistent homology", arXiv 1506.08903 (journal_ref "EPJ Data Science 2017 6:17"), ar5iv HTML: an element born at step i that dies at step j has "lifetime ... represented by the half-open interval [i, j)". Edelsbrunner, Letscher and Zomorodian 2002, "Topological Persistence and Simplification", Discrete & Computational Geometry 28(4):511-533 (Crossref record only) | persistence is the length of the interval, a difference of filtration values | **not the same quantity**. j193's score is a ratio |
| Scale-space clustering | **Leung, Zhang and Xu 2000**, "Clustering by scale-space filtering", IEEE TPAMI 22(12):1396-1410 (Crossref; abstract from OpenAlex): blurring merges "smaller light blobs ... into larger ones", which "generates a family of clustering along the hierarchy" | the abstract does not define a lifetime or say on what scale it is measured | **unverified** |
| (identity) | 1 − h_birth / h_death = 1 − exp(−(ln h_death − ln h_birth)) | the score rises with the lifetime measured on a log-height scale | **holds**. On j193's numbers: cut-2 groups born at 31.27 and dying at 31.43 give 1 − 31.27/31.43 = 0.005, as the report says |

Verdict: **over-broad, corrected.** The text now gives the identity and says the score is not HDBSCAN's stability or
a topological persistence. It no longer credits scale-space or HDBSCAN.

## The synthesis

`results/h21/method-search-synthesis-20261214/report.md` and `protocol.md`: `grep` for years 1950-2029 outside dates,
"et al", journal, Science, Proc., arXiv and ledger finds no outside work (the one hit is "citation audit" as a backlog
item, line 217). **Nothing to verify.**

## The changes

| File | Before | After |
|---|---|---|
| `results/h21/j188/report.md:23-31` | "Rodriguez and Laio 2014, Science; the k-nearest-neighbour density is from DPC-KNN, Du, Ding and Jia 2016; neither paper is in the citation ledger, so both are unverified" | the volume and pages; the verdicts; centres by gamma as the authors' later practice; DPC-KNN's own formula, with rho = 1 / d_3 as the report's own choice |
| `results/h21/j188/report.md:40-42` | "The original paper's Gaussian density split it late or never" | "A Gaussian-kernel density ...", and the cutoff count named as the 2014 paper's main density |
| `results/h21/j188/report.md` Limits | "not in the citation ledger and are unverified" | records verified, method claims partly verified, bodies not read; rho = 1 / d_3 not DPC-KNN's |
| `src/discovery/j188_dpeaks.py:12-15`, `:23-28` (docstring) | "the k-nearest-neighbour density of density-peak variants such as DPC-KNN"; "--density gaussian gives the original paper's rho ... 2 by its rule of thumb" | DPC-KNN's formula differs; "a Gaussian-kernel rho ... 2 by default"; the cutoff count and the authors' later 2% kernel width |
| `VARIANTS.md` j188+ section, "No density-peak row" and "Synthetic check" items | the same two attributions | the same corrections |
| `src/discovery/j193_order.py:18-21` (docstring) | "the dendrogram version of a cluster's persistence (as in scale-space and HDBSCAN cluster selection)" | the log-height identity; not HDBSCAN's stability nor a topological persistence |
| `src/discovery/j193_order.py:24-26` (docstring), `results/h21/j193/report.md:46-48`, `VARIANTS.md` j194 item | "Hennig 2007 ...; not in the citation ledger, so unverified" | "52:258-271; record verified, method ... from the author's `clusterboot` documentation" (partly verified) |
| `results/h21/j193/report.md` Limits | "The Hennig 2007 citation and the persistence framing of lifetime are not in the citation ledger, so they are unverified." | the two verdicts |
| `VARIANTS.md` j193 recipe item | "This is the dendrogram form of a cluster's persistence (scale-space and HDBSCAN cluster selection; ...)" | the identity and the two "is not" statements |

The edits are attribution text only, each marked "attribution corrected 2026-12-14". They change no recipe, rule,
grid, threshold or number, and they govern no new output. The j188 and j193 tests still pass (9 passed, measured).

Counts. Bibliographic records: 3 of 3 verified. Of the 15 claim rows above: 1 verified (the abstract), 5 partly
verified, 2 consistent, 2 that hold and need no citation, 1 unverified (scale-space), 1 wrong (the DPC-KNN density)
and 3 over-broad (the original's density, and the HDBSCAN and topological rows of the persistence framing). The three
problems (the DPC-KNN density, the original's density, the persistence framing) are now corrected.

## Still open, carried from r19 to r22 in one place

From this round:
- Rodriguez and Laio 2014: body not read (closed; the open copy is a PDF). Whether the 2014 paper itself defines
  gamma, uses a Gaussian kernel or states a 1-2% rule of thumb is unverified.
- Du, Ding and Jia 2016: no abstract reachable. DPC-KNN's formula rests on one secondary source (Zeng et al. 2022),
  which calls its own version a variant.
- Hennig 2007: body not read (ScienceDirect bot check; PDF). The method rests on the author's software documentation.
  The default subset size of `clusterboot` was not read.
- j194's Wall axis scored 0.537 stability, below fpc's "should not be trusted" guide of 0.6. That guide is written
  for the bootstrap, and nothing was changed. This is for j193's owner, if the family is reopened.
- Leung, Zhang and Xu 2000: whether scale-space clustering defines a lifetime, and on what scale, is unverified. It
  is no longer cited.

From r21:
- Webber and Zbilut 1994: which of RR, DET, L and ENTR it defines itself (body closed).
- Bandt and Pompe 2002: whether (4, 7, 9, 10, 6, 11, 3) is the paper's example. Cao et al. 2004 and Zunino et al.
  2010 were not checked.
- Perronnin et al. 2010 and Gretton et al. 2012: primary bodies not read (bot check; PDF).
- j168: whether any VLAD paper applies the signed square root after intra-normalisation.

From r20:
- Jegou et al. 2010 and Arandjelovic and Zisserman 2013: primary bodies not read (HAL bot check). A person with the
  PDFs closes these and the r21 items above. r20's other two method items (Webber and Zbilut credited with LAM and
  TT; j168's power normalisation uncited) were closed in r21.

From r19 (and earlier, carried):
- Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997: unreachable, keep hedged. A person with JSTOR or library
  access closes these.
- Tipping and Bishop: closed in r19 against the 1998 technical report. But `results/h21/j143/report.md:162` and
  `src/discovery/j143_mppca.py:9` still say the citation is unverified (rechecked today). This is for j143's owner.
- j133's "Nickel and Kiela's ranking loss" wording (`results/h21/j133/report.md:51`), for j133's owner.
- `docs/paper/refs.bib`: 11 entries, including the SAFE pages at `refs.bib:296` (r12 item 4), for Chris (r18 Task 4).
- The checklist licence sentence: an optional fuller wording, for the paper's owner.
- Cochran 1977: uncited by design.
- `results/h21/freeze-rule/report.md:20` still says "cannot separate any logged row from m23 on the primary metric"
  (r12 item 5, rechecked today). Its owner should say "cannot show any row above m23".
- The provenance of the replay route list (needs Savio).
- r13 item 4: Gupta's closed loop in Section 2, the owner's decision.
- Concern 161: seed 29's GPU type is A40 in the seed-pairs report and A5000 in the H27 protocol amendment. It does not
  reach the printed text, but the two records disagree.

## Commands

Clone `~/autoresearch-local/wt/20261214-000000-c18` (from `~/autoresearch-local/land` at `4a09287`). Scratch:
`/tmp/claude-501/c18`; scripts are in `/tmp/claude-501/c18tools` and were run with `python3 -I`.

```bash
UA='cite-check/1.0 (generic)'
curl -s -A "$UA" https://api.crossref.org/works/10.1126/science.1242072
curl -s -A "$UA" https://api.crossref.org/works/10.1016/j.knosys.2016.02.001
curl -s -A "$UA" https://api.crossref.org/works/10.1016/j.csda.2006.11.025
curl -s -A "$UA" https://api.crossref.org/works/10.1007/s00454-002-2885-2
curl -s -A "$UA" "https://api.crossref.org/works?query.bibliographic=Clustering+by+scale-space+filtering+Leung+Zhang+Xu&rows=3"
curl -s -A "$UA" "https://api.openalex.org/works/doi:<each DOI above and 10.1109/34.895974>?select=...,abstract_inverted_index"
curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:<DOI>?fields=title,year,venue,authors,abstract,externalIds"
curl -s -A "$UA" "https://export.arxiv.org/api/query?search_query=<density peak queries>&max_results=10"
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=1802.10549,2203.00973,2204.08680,2507.10283,1506.08903"
curl -s -L https://ar5iv.labs.arxiv.org/html/1802.10549      # d'Errico et al. 2021
curl -s -L https://arxiv.org/html/2203.00973v2               # Shan et al. 2022
curl -s -L https://ar5iv.labs.arxiv.org/html/2204.08680      # Zeng et al. 2022 (TCFormer)
curl -s -L https://arxiv.org/html/2507.10283v1 https://arxiv.org/html/2610.01050v1 https://arxiv.org/html/2505.11359v1
curl -s -L https://ar5iv.labs.arxiv.org/html/1911.10293 https://ar5iv.labs.arxiv.org/html/2011.06043   # no DPC-KNN formula
curl -s -L https://ar5iv.labs.arxiv.org/html/1506.08903      # Otter et al. 2017
curl -s -L https://rdrr.io/cran/fpc/man/clusterboot.html
curl -s -L https://hdbscan.readthedocs.io/en/latest/how_hdbscan_works.html
curl -s -L https://www.sciencedirect.com/science/article/pii/S0167947306004622   # 403, bot check; stopped (PII not confirmed)
python3 -I h2t.py <page>.html > <page>.txt; grep -n -i -E "cut-off|exponential kernel|DPC-KNN|Jaccard|lambda|lifetime" <page>.txt
python3 -I edit.py; python3 -I wrap.py      # exact-string replacements in the files listed above, then rewrap
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_j188_dpeaks.py tests/test_j193_order.py   # 9 passed
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
