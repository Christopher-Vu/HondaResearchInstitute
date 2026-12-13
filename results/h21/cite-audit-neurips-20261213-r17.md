# Citation audit round 17: NeurIPS mock paper, 2026-12-13

Scope: review r21's edits to `docs/mock-paper/neurips/` (`git diff 8f4d71d origin/main`, commits 93cf669 to 7d60805,
concerns 128-142), r16's open items (`cite-audit-neurips-20261212-r16.md:163`), a metadata sweep of all 38 bib keys
against Crossref or arXiv, and the sources of the method families named only in results reports. A first worker
(branch `lw/20261213-004212-9616`) hit the usage limit after the skeleton (5dee2eb) and one fix (1580480); this report
covers its work and the rest. Line numbers refer to `main.tex` at HEAD of this branch (one line below origin/main
after the r17 header comment).

## Summary

- **r21 added no `\citep`/`\citet`. It reworded the sentences around four citation uses, and all four still hold.**
  The Jaccard sentence (L420) moved its "It is 1 only when ..." clause ahead of the cite. The paragraph that cites the
  percentile, BCa and basic intervals (L1274-1279) changed its first sentence only. Two uncited mentions were also
  checked (the "Jaccard overlap" named before its cite, and the checklist's GPU types). None is wrong.
- **r16 had one wrong evidence record, and it is fixed.** r16 wrote that Hesterberg 2015 in *The American
  Statistician* (TAS) attributes BCa to Efron 1987. The published TAS text (PubMed Central PMC4784504) has no BCa
  sentence and does not cite Efron 1987. The quote is from the longer arXiv version only. The peer-reviewed secondary
  source for BCa is now Efron and Narasimhan 2020 (*J. Comput. Graph. Stat.*), which gives the BCa formula and credits
  Efron (1987). For the basic interval, the TAS text does support both the name and the formula.
- **The primary texts of Holm 1979, Efron 1987 and Davison and Hinkley 1997 are still unread.** No legitimate open
  copy was found (where we tried is in Task 2). New supporting evidence: the R package `boot`, written for Davison and
  Hinkley's book, computes the basic interval and BCa with the same formulas as `results/h21/bca-floor/run.py`.
- **The metadata sweep found 0 mismatches in author list, year, venue or title across all 38 keys.** One entry was
  completed: SimLingo (`Renz2025cvpr`) got its DOI. The swann2026sparse author suffix "III" was checked and stays.
- **`docs/paper/refs.bib` still differs from the mock paper's in 10 entries.** Two are errors that r16 reported
  (Bench2Drive, SAFE) and are still there; Fail2Drive's "To appear" is out of date; the rest are missing fields.
  Exact entries are in Task 3. `docs/paper/` was not edited.
- Build: 23 pages (origin/main: 23), 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, 5
  underfull boxes (origin/main: 5). The body ends on page 9; References start on page 9 at non-empty line 40 of 49.
  Only page 11 changed (the SimLingo DOI in the reference list).

**Counts.** `main.tex` has 46 citation uses of 38 keys, and every bib entry is cited. Text checks this round: 8 uses
(jaccard1912distribution ×1, efron1993introduction ×1, efron1987better ×2, davison1997bootstrap ×2, holm1979simple ×2)
and 2 uncited mentions. Metadata checks: all 38 keys (46 uses). Wrong citation uses: 0. Wrong evidence records: 1
(r16's TAS claim), fixed. Metadata completions: 1 (SimLingo DOI), fixed. Six uses still rest on secondary sources
only (Holm ×2, Efron 1987 ×2, Davison and Hinkley ×2). None of the six is wrong.

## Task 1: review r21's edits

`git diff 8f4d71d origin/main -- docs/mock-paper/neurips/main.tex`. No citation command was added or removed. The
uses below sit in sentences that r21 changed.

| Line | Key | Claim it supports | Evidence (source text) | Verdict |
|---|---|---|---|---|
| 420 | `jaccard1912distribution` | "The Jaccard overlap of two sets is the size of their intersection over the size of their union." r21 (concern 133) moved "It is 1 only when the first axis is exactly those routes" before this sentence, so it now follows the per-unit definition | Jaccard 1912, *New Phytologist* 11(2), p. 39, read from archive.org item `in.ernet.dli.2015.271400` (OCR; its "ue." and "conh juunity" read as below): "The ratio of the number of species common to two districts (T and D for example) to the total number of species collected in the two districts together (T + D), i.e., their coefficient of community, varies in the three cases given in the table between 50 and 60 per cent." | **supported**. Common species is the intersection, and "the total ... collected in the two districts together" is the union |
| 1276 | `efron1993introduction` | m23's percentile interval on the two-seed dev pools contains the fresh 1.27 | Crossref 10.1007/978-1-4899-4541-9_13: chapter 13 of the book is "Confidence intervals based on bootstrap percentiles", pp. 168-177. Hesterberg, TAS 69(4), 2015 (PMC4784504): "the bootstrap percentile interval, is the range of the middle 95% of the bootstrap distribution" | **supported** (chapter title plus a peer-reviewed secondary source; the book's text is unread) |
| 1279 | `efron1987better` | a "bias-corrected" (BCa) interval | Efron and Narasimhan, *J. Comput. Graph. Stat.* 29(3):608-619, 2020, PMC7958418: "The bca level-α endpoints (Efron, 1987), (2.2) θ̂_bca(α) = G⁻¹Φ(ẑ0 + (ẑ0 + z(α))/(1 − â(ẑ0 + z(α))))". `run.py:155-158` computes this (2.2). R package `boot` 1.3-32, `bca.ci`: `adj.alpha <- pnorm(w + (w+zalpha)/(1-a*(w+zalpha)))` | **supported** (secondary source; JASA text unread) |
| 1279 | `davison1997bootstrap` | a "basic" interval | Hesterberg, TAS 2015, Sec. 4.2: "The reverse bootstrap percentile interval (called "basic bootstrap confidence interval" in Davison and Hinkley 1997) is a common interval"; eq. (3) "(2θ̂ − Q_{1−α/2}, 2θ̂ − Q_{α/2})". `boot`'s `basic.ci` ("Basic bootstrap confidence method") returns `2*t0-qq`. `run.py:165-167` computes the same | **supported** (secondary source and the book's companion code; the book is unread) |
| 414 | (uncited) | "Jaccard overlap" named two lines before its cite | the cite follows at L420 in the same paragraph | **no change needed** |
| 1871-1872 | (uncited) | checklist: "Apart from this item, the paper gives GPU types only for H27 (A40 and A5000, Appendix H27)" | `grep A40\|A5000` outside comments: L1171-1172 and L1233, both in `\section{Fresh SimLingo seeds (H27)}` (L1167, `app:h27`), and L1881 in this checklist item | **holds**. Hardware names need no citation |

The other r21 changes (retention as percentages, "not yet confirmed", "at least 300", the pool-size and refit
results, "point estimates", the seed-copy counting key) add no attribution to an outside source.

The first r17 worker's header edit in `main.tex` (L16-19: "21 of its 38 entries match docs/paper/refs.bib, 10 were
corrected or completed ..., and 7 are cited only here") was rechecked with a field-by-field parse of both bib files:
21 the same, 10 different, 7 only in the mock paper. It holds.

## Task 2: r16's open items

| Item | Where we tried (2026-12-13) | Source text | Result |
|---|---|---|---|
| **Hesterberg 2015, published TAS wording** | PubMed Central eutils, PMC4784504 (Taylor & Francis Open Select), first worker | Sec. 4.2 and eq. (3), quoted in Task 1. The paper says "Hesterberg (2014) is a longer version of this article". It has no sentence on BCa and does not cite Efron 1987 | **Closed.** It supports `davison1997bootstrap`. It does not support `efron1987better`, so r16's record was wrong. Corrected in `refs.bib` (1580480) |
| **Efron 1987 (JASA), primary text** | OpenAlex and Semantic Scholar (both closed); web search for a Stanford or DTIC report version (found only Efron and Narasimhan's 2018 Stanford report and unrelated DTIC reports); Project Euclid for DiCiccio and Efron 1996 (bot check, with curl and with a second fetcher) | Peer-reviewed secondary instead: Efron and Narasimhan 2020, quoted in Task 1, and "Lemma 1 of Efron (1987) shows that (2.4)-(2.6) implies that the bca formula (2.2) gives correct confidence interval endpoints" | **Still unread.** The attribution rests on Efron's own later paper |
| **Davison and Hinkley 1997, primary text** | Cambridge Core chapter 5 page (doi 10.1017/CBO9780511802843.006): "A summary is not available for this content", and no readable preview; Google Books API (daily quota 0, HTTP 429); statwww.epfl.ch/davison/BMA (certificate check fails with curl and with a second fetcher; not bypassed); archive.org (no copy); CRAN `boot` 1.3-32 | `boot` DESCRIPTION: "Functions and datasets for bootstrapping from the book "Bootstrap Methods and Their Application" by A. C. Davison and D. V. Hinkley (1997, CUP), originally written by Angelo Canty for S". `boot.ci.Rd`: "The formulae on which the calculations are based can be found in Chapter 5 of Davison and Hinkley (1997)". `basic.ci` returns `2*t0-qq` | **Still unread.** The name and the formula are now supported by TAS and by the book's companion code |
| **Holm 1979, primary text** | Semantic Scholar `paper/search/match` (now answers: DOI 10.2307/4615733, `isOpenAccess` false); Crossref 10.2307/4615733 (404, not registered); archive.org (no 1979 scan); web search (JSTOR, the www.ime.usp.br copy and index pages; no authorised full text) | — | **Still unread.** The www.ime.usp.br copy is not an authorised host and was not used, as in r11 to r16. Giacalone et al. 2018 (r16) stays the secondary source |
| Cochran 1977 | not retried | — | **Open**, by design (r16: the finite-population factor stays uncited) |

All of these are recorded in the entries' comments in `docs/mock-paper/neurips/refs.bib` (1580480, 1393e51).

## Task 3: metadata sweep of the 38 bib keys

Records: one Crossref `works/{doi}` request per DOI key (22) and one arXiv `export.arxiv.org/api/query?id_list=`
request per arXiv ID (27, including CAT 2310.12432, Corso 2005.02979 and AdvSim 2101.06549, which have no `eprint`
field), with a generic User-Agent. The first r17 worker fetched them on 2026-12-13 between 00:45 and 01:21 PT; this
session parsed the same files again against the current `refs.bib` (`sweep.py`, Commands). Fields compared: title,
every author's family and given name, year, venue, volume, issue, pages.

Claims: r21 changed none of these sentences except the ones in Task 1, so every claim is as earlier rounds checked
it (each entry's comment in `refs.bib` names the round and the source text).

| Key (uses) | Claim it supports | Record checked | Verdict |
|---|---|---|---|
| `gerstenecker2026fail2drive` (L132, L240) | Fail2Drive pairs generalisation routes with base routes; 17 scenario types | Crossref 10.1109/IROS61738.2026.11777025 (IROS 2026, pp. 11377-11384, 2026-09); arXiv 2604.08535 | match |
| `Renz2025cvpr` (L256) | SimLingo is a vision-language-action driving model | Crossref 10.1109/CVPR52734.2025.01120 (CVPR 2025, pp. 11993-12003); arXiv 2503.09594 | match; **DOI added** (1580480) |
| `jaeger2023hidden` (L268) | TF++ | Crossref 10.1109/ICCV51070.2023.00757 (ICCV 2023, pp. 8206-8215) | match |
| `zimmerlin2024hidden` (L268) | TF++ (2024 version) | arXiv 2412.09602v2, comment "Technical report for the CVPR 2024 Workshop on Foundation Models for Autonomous Systems" | match |
| `hu2023uniad` (L278) | UniAD joins perception, prediction and planning | Crossref 10.1109/CVPR52729.2023.01712 (16 authors, pp. 17853-17862) | match |
| `carla2017` (L243) | the CARLA simulator | arXiv 1711.03938, comment "Published at the 1st Conference on Robot Learning (CoRL)"; PMLR v78 pages from r10 | match |
| `jia2024bench2drive` (L856) | Bench2Drive subset (H4) | Crossref 10.52202/079017-0025 (NeurIPS 37, pp. 819-844); arXiv 2406.03877 | match |
| `eyuboglu2022domino` (L182, L193) | Domino uses cross-modal embeddings; 1,235 generated settings | arXiv 2203.14960, comment "ICLR 2022 (Oral)", 8 authors | match |
| `deon2022spotlight` (L183) | a general method for deep models | Crossref 10.1145/3531146.3533240 (FAccT '22, pp. 1962-1981) | match |
| `sohoni2020george` (L184) | George targets hidden subclasses | arXiv 2011.12945 ("Published as a conference paper at NeurIPS 2020"); NeurIPS 33 pages from r13 | match |
| `sagadeeva2021sliceline` (L185) | SliceLine uses linear algebra | Crossref 10.1145/3448016.3457323 (SIGMOD '21, pp. 2290-2299) | match |
| `yenamandra2023facts` (L186) | finds slices where a model underperforms | Crossref 10.1109/ICCV51070.2023.00442 (pp. 4771-4781) | match |
| `wang2023infembed` (L186) | same | Crossref 10.52202/075280-1809 (NeurIPS 36, pp. 41765-41777) | match |
| `plumb2023planespot` (L187) | same | arXiv 2207.04104, journal_ref "TMLR 2023" | match |
| `kim2024b2t` (L188) | B2T takes keywords from captions | Crossref 10.1109/CVPR52733.2024.01054 (pp. 11082-11092) | match |
| `gupta2025caption` (L197) | infers failure explanations from logs | arXiv 2506.06570 (latest title matches; updated 2026-07-18) | match |
| `swann2026sparse` (L203, L204, L407) | SAE features in VLA models; Dr. VLA's per-feature statistics | arXiv 2603.19183 (API: "Monroe Kennedy") | match; "Kennedy III" kept from the paper's own author line and the authors' README (first worker) |
| `jin2026eventsae` (L203) | SAEs on VLA policies | arXiv 2605.17204, comment "NeurIPS 2026 camera-ready version" | match |
| `motzkus2026driving` (L207) | interpretability of end-to-end driving models | arXiv 2607.06328 | match |
| `babu2026depthwise` (L209) | probing a driving VLA's planning token | arXiv 2608.07361, comment "Accepted at the 6th DriveX Workshop ..., ECCV 2026" | match |
| `panda2026whatdotheysee` (L210) | road scenes through VLA models | arXiv 2607.16938 | match |
| `tas2025words` (L211) | control vectors from motion transformers | arXiv 2406.11624, comment "ICLR 2025 final version" | match |
| `roboart2025` (L218) | red teaming finds failures | arXiv 2502.06575; PMLR v305 pages from r9 | match |
| `hanselmann2022king` (L218) | generated safety-critical scenarios | Crossref 10.1007/978-3-031-19839-7_20 (ECCV 2022, LNCS, pp. 335-352) | match |
| `wang2021advsim` (L218) | same | Crossref 10.1109/CVPR46437.2021.00978 (8 authors, pp. 9904-9913) | match |
| `zhang2024chatscene` (L218) | same | Crossref 10.1109/CVPR52733.2024.01464 (pp. 15459-15469) | match |
| `corso2021survey` (L218) | survey of black-box safety validation | Crossref 10.1613/jair.1.12716 (JAIR 72; no pages, and given names without middle initials); arXiv 2005.02979 journal_ref "vol. 72, p. 377-428, 2021" with "Robert J. Moss", "Mykel J. Kochenderfer" | match |
| `zhang2023cat` (L219) | CAT trains against adversarial scenarios in closed loop | arXiv 2310.12432, comment "7th Conference on Robot Learning (CoRL 2023)"; PMLR 229:2357-2372 from 2026-12-08 | match |
| `safe2025` (L220) | SAFE predicts that a failure will happen | Crossref 10.52202/085713-1337 (NeurIPS 38, pp. 44801-44836) | match |
| `ward1963hierarchical` (L324) | Ward clustering | Crossref 10.1080/01621459.1963.10500845 (JASA 58(301):236-244) | match |
| `jaccard1912distribution` (L420) | Task 1 | Crossref 10.1111/j.1469-8137.1912.tb05611.x (11(2):37-50; title in capitals in the record) | match |
| `efron1979bootstrap` (L429) | the bootstrap | Crossref 10.1214/aos/1176344552 (Ann. Stat. 7(1):1-26; "B. Efron") | match |
| `field2007bootstrapping` (L429) | resampling clusters | Crossref 10.1111/j.1467-9868.2007.00593.x (69(3):369-390) | match |
| `gerstenecker2025plant2` (L715) | PlanT 2.0 | arXiv 2511.07292 | match |
| `holm1979simple` (L779, L1539) | Holm's step-down levels | no Crossref record; Semantic Scholar b0ebbcf7 (1979); Giacalone et al. 2018 ref. 26 "Scand J Stat 1979 6 2 65 70" | match |
| `efron1987better` (L1279, L1311) | BCa | Crossref 10.1080/01621459.1987.10478410 (82(397):171-185) | match. `boot.ci.Rd` gives 171-200, which includes the published discussion; Crossref's article record is 171-185 |
| `efron1993introduction` (L1276, L1304) | percentile interval | Crossref 10.1007/978-1-4899-4541-9 (Efron and Tibshirani, 1993, Springer US digital edition; print ISBN 9780412042317) | match. The entry has no DOI: that record names Springer US (the digital edition), while the entry gives the print publisher, Chapman & Hall (2026-12-09 comment) |
| `davison1997bootstrap` (L1279, L1312) | basic interval | Crossref 10.1017/CBO9780511802843 (Cambridge University Press, 1997) | match |

**`docs/paper/refs.bib` (origin/main, last changed 2026-11-20; not edited).** Ten entries differ from the mock paper's.
The mock paper's entry is the corrected entry in each case (`docs/mock-paper/neurips/refs.bib`, with its source in
the comment above it):

| Line | Key | Problem |
|---|---|---|
| 57 | `jia2024bench2drive` | no volume, pages or DOI (r16; still there). Correct: NeurIPS 37, pp. 819-844, doi 10.52202/079017-0025 |
| 291, 296 | `safe2025` | `pages = {40041--40076}` matches no record, and no DOI (r16; still there). Correct: NeurIPS 38, pp. 44801-44836, doi 10.52202/085713-1337 |
| 11 | `gerstenecker2026fail2drive` | note "To appear" is out of date. Crossref: published, IROS 2026, pp. 11377-11384, doi 10.1109/IROS61738.2026.11777025 |
| 49 | `zimmerlin2024hidden` | `@inproceedings` in "CVPRW". arXiv calls it a technical report for a CVPR 2024 workshop, and none of the 78 CVPR 2024 workshop proceedings on openaccess.thecvf.com lists it (checked 2026-12-08). The mock paper uses `@article` with `journal = {arXiv preprint arXiv:2412.09602}` and that note |
| 173 | `jin2026eventsae` | `@article`, arXiv preprint. arXiv now says "NeurIPS 2026 camera-ready version": `@inproceedings`, `booktitle = {Advances in Neural Information Processing Systems (NeurIPS)}`, eprint 2605.17204 |
| 23 | `Renz2025cvpr` | no DOI (10.1109/CVPR52734.2025.01120) |
| 268 | `zhang2024chatscene` | no DOI (10.1109/CVPR52733.2024.01464) |
| 232 | `hanselmann2022king` | no pages (335--352) |
| 191 | `babu2026depthwise` | no venue note ("6th DriveX Workshop (archival track), ECCV 2026") |
| 160 | `swann2026sparse` | different note only ("Venue per the authors' repository"); not an error |

Corrected Fail2Drive and event-SAE entries (the other two are in r16's Task 3, unchanged):

```bibtex
@inproceedings{gerstenecker2026fail2drive,
  title     = {{Fail2Drive}: Benchmarking Closed-Loop Driving Generalization},
  author    = {Gerstenecker, Simon and Geiger, Andreas and Renz, Katrin},
  booktitle = {IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)},
  pages     = {11377--11384},
  year      = {2026},
  doi       = {10.1109/IROS61738.2026.11777025},
  eprint    = {2604.08535},
  archivePrefix = {arXiv},
  note      = {Code: https://github.com/autonomousvision/fail2drive}
}
@inproceedings{jin2026eventsae,
  title         = {Event-Grounded Sparse Autoencoders for Vision-Language-Action Policies},
  author        = {Jin, Xinchen and Chatterjee, Aditya and Kumar, Pranav and Paleja, Rohan},
  booktitle     = {Advances in Neural Information Processing Systems (NeurIPS)},
  year          = {2026},
  eprint        = {2605.17204},
  archivePrefix = {arXiv}
}
```

## Task 4: method families named only in results reports

`main.tex` names none of these families, so they have 0 citation uses. The reports mark their citations as
unverified. Metadata below is from Crossref (one request each), the arXiv API, or the NeurIPS proceedings page, fetched
on 2026-12-13 by the first r17 worker and parsed here. No report was edited.

| Family (report) | Source the report names | Verified metadata | Note |
|---|---|---|---|
| aIB (`j123/report.md:18`) | Slonim and Tishby 1999 | Noam Slonim and Naftali Tishby, "Agglomerative Information Bottleneck", *Advances in Neural Information Processing Systems* 12, 1999 (proceedings.neurips.cc `citation_*` metadata; no DOI) | text read in r16; pages not confirmed (dblp is behind a bot check) |
| SNF (`j113/report.md:14`) | Wang et al. 2014 | Bo Wang, Aziz M. Mezlini, Feyyaz Demir, Marc Fiume, Zhuowen Tu, Michael Brudno, Benjamin Haibe-Kains, Anna Goldenberg, "Similarity network fusion for aggregating data types on a genomic scale", *Nature Methods* 11(3):333-337, 2014, doi 10.1038/nmeth.2810 | methods text closed (r16) |
| regularised CCA (`j118/report.md:14`) | Hotelling 1936 | H. Hotelling, "Relations Between Two Sets of Variates", *Biometrika* 28(3-4):321-377, 1936, doi 10.1093/biomet/28.3-4.321 | for the ridge form: H. D. Vinod, "Canonical ridge and econometrics of joint production", *J. Econometrics* 4(2):147-166, 1976, doi 10.1016/0304-4076(76)90010-5 |
| HMM (`j128/report.md:16-20, :44-47`) | none named | standard sources if a paper names the method: L. R. Rabiner, "A tutorial on hidden Markov models and selected applications in speech recognition", *Proc. IEEE* 77(2):257-286, 1989, doi 10.1109/5.18626; for Baum-Welch: Leonard E. Baum, Ted Petrie, George Soules, Norman Weiss, "A Maximization Technique Occurring in the Statistical Analysis of Probabilistic Functions of Markov Chains", *Ann. Math. Stat.* 41(1):164-171, 1970, doi 10.1214/aoms/1177697196; for BIC: Gideon Schwarz, "Estimating the Dimension of a Model", *Ann. Stat.* 6(2):461-464, 1978, doi 10.1214/aos/1176344136 | metadata only |
| consensus clustering (`j138/report.md:16`) | Fred and Jain 2005 (evidence accumulation) | Ana L. N. Fred and Anil K. Jain, "Combining multiple clusterings using evidence accumulation", *IEEE TPAMI* 27(6):835-850, 2005, doi 10.1109/TPAMI.2005.113 | OpenAlex: closed. The term "consensus clustering" is from Stefano Monti, Pablo Tamayo, Jill Mesirov, Todd Golub, "Consensus Clustering: A Resampling-Based Method for Class Discovery and Visualization of Gene Expression Microarray Data", *Machine Learning* 52(1-2):91-118, 2003, doi 10.1023/A:1023949509487. j138 cites only Fred and Jain, which fits its co-association method |
| Poincaré (`j133/report.md:13`, branch `lw/20261213-004116-14359`, not on main) | Nickel and Kiela 2017 | Maximilian Nickel and Douwe Kiela, "Poincaré Embeddings for Learning Hierarchical Representations", *Advances in Neural Information Processing Systems* 30, 2017 (proceedings.neurips.cc metadata); arXiv 1705.08039 | NeurIPS's metadata spells "Maximillian"; the PDF and arXiv read "Maximilian", so use that. Text (NeurIPS PDF) checked against j133's recipe: eq. (4) "θ_{t+1} ← proj(θ_t − η_t (1 − ‖θ_t‖²)²/4 ∇_E)" with "ε = 10⁻⁵", which matches "scales each gradient by (1 − \|x\|²)²/4" and "back to radius 1 − 1e-5". j133 calls eq. (5) a "ranking loss"; the paper writes it as a softmax over sampled negatives that "encourages related objects to be closer to each other than objects for which we didn't observe a relationship" and does not call it a ranking loss. Suggest "their softmax loss over sampled negatives (eq. 5)" |
| mixture of probabilistic PCA (`src/discovery/j143_mppca.py:9`, branch `lw/20261213-004121-12013`, not on main) | Tipping and Bishop 1999 | Michael E. Tipping and Christopher M. Bishop, "Mixtures of Probabilistic Principal Component Analyzers", *Neural Computation* 11(2):443-482, 1999, doi 10.1162/089976699300016728 | OpenAlex: closed. The single-model paper is "Probabilistic Principal Component Analysis", *JRSS B* 61(3):611-622, 1999, doi 10.1111/1467-9868.00196, with an open Aston University copy (publications.aston.ac.uk eprint 38367, NCRG/97/010) for whoever checks j143's closed-form M-step |

## Task 5: build

`tectonic -X compile main.tex --outdir $TMPDIR/np-r17 --keep-logs`, and the same for `git archive origin/main`.

| | this branch | origin/main |
|---|---|---|
| pages | 23 | 23 |
| undefined references (`main.log`) | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 |
| `[?]` in the text | 0 | 0 |
| overfull boxes | 0 | 0 |
| underfull boxes | 5 | 5 |

The body (Section 6, ending with the "Proxy and simulator" item) ends on page 9. References start on page 9 at
non-empty line 40 of 49. Page by page, only page 11 differs: the SimLingo reference now prints "doi:
10.1109/CVPR52734.2025.01120", and the line break moves. Copied to `docs/mock-paper/neurips/mock-paper-neurips.pdf`
(5b03d93). `check_sealed_imports.py` and `check_configs.py` results are in Commands.

## Still open

For round 18:

- The primary texts of Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997 and Cochran 1977 are still unread. All
  open routes from this laptop are now tried (Task 2). The next step needs a person with library or JSTOR access, or a
  browser for Project Euclid (DiCiccio and Efron 1996) and statwww.epfl.ch/davison/BMA.
- `docs/paper/refs.bib`: the ten entries in Task 3, for Chris.
- When j133 and j143 land on main: j133's "Nickel and Kiela's ranking loss" wording (Task 4), and a read of Tipping
  and Bishop's PPCA text (Aston copy) against j143's M-step. The texts of SNF's methods, Hotelling 1936, Vinod 1976,
  Fred and Jain 2005, Monti et al. 2003, Rabiner 1989, Baum et al. 1970 and Schwarz 1978 are unread; this matters only
  if a paper names the method.
- r16's item 2 for review r21 is still there: the comment at `main.tex:1267` ends "details and tags in Appendix E", but
  it sits inside Appendix E (`app:h27`, L1167). Comment only; nothing prints. r16's items 1 and 3 were fixed by r21
  (93cf669; concern 136).
- Optional completions, not errors: an `eprint = {2310.12432}` for `zhang2023cat`; a DOI for efron1993introduction
  (its only record names the digital edition's publisher, Task 3).
- Carried over: the wording of `freeze-rule/report.md:20`; the provenance of the replay route list (needs Savio); r13
  item 4 (Gupta's closed loop in Section 2, the owner's decision).

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH; UA='cite-check/1.0 (generic)'
git merge origin/lw/20261213-004212-9616
git diff -U1 8f4d71d origin/main -- docs/mock-paper/neurips/main.tex | grep -v '^[+-] *%'      # r21 text changes
git diff -U0 8f4d71d origin/main -- docs/mock-paper/neurips/main.tex | grep '^+ *%'            # r21 tags
grep -n '\\cite' docs/mock-paper/neurips/main.tex                                                # 39 commands
grep -o '\\cite[pt]*{[^}]*}' main.tex | sed 's/.*{//;s/}//' | tr ',' '\n' | wc -l                 # 46 uses
python -I $TMPDIR/r17s/sweep.py $TMPDIR/r17dl docs/mock-paper/neurips/refs.bib                   # first worker's script
python -I - <<EOF  <arXiv-only keys, CAT, Corso, AdvSim; given names of every Crossref record> EOF
git show origin/main:docs/paper/refs.bib > $TMPDIR/paper-refs.bib; python -I - <field-by-field diff>  # 21/10/7
grep -n 'coefficient of' $TMPDIR/r17dl/ia/jac.txt; sed -n 3015,3032p $TMPDIR/r17dl/ia/jac.txt      # Jaccard p. 39
python -I - <context of 'percentile interval', 'basic bootstrap', 'longer version' in hesterberg-pmc.txt>
grep -o '.\{60\}Efron, 1987.\{200\}' $TMPDIR/r17dl/en-pmc.txt
# cached by the first r17 worker (2026-12-13 00:45-01:21 PT), parsed here: cr-*.json (22 Crossref), ax-*.xml (27 arXiv),
#   hesterberg-pmc.{xml,txt} (PMC4784504), en-pmc.{xml,txt} (PMC7958418), ia/jac.txt, oa-*.json, s2-*.json,
#   fam/{cr-*.json, ax-1705.08039.xml, poinc-abs.html, poinc.txt, aib-abs.html, oa-*.json}
# new requests this session, one each, curl -A "$UA":
#   https://projecteuclid.org/download/pdf_1/euclid.ss/1032280214                     (bot check, 1157-byte HTML)
#   https://www.googleapis.com/books/v1/volumes?q=...                                 (429, daily quota 0; twice)
#   https://core.ac.uk/api-v2/articles/get/25324852                                   (404)
#   https://statwww.epfl.ch/davison/BMA/                                              (curl exit 60, TLS; not bypassed)
#   https://cran.r-project.org/web/packages/boot/index.html; .../src/contrib/boot_1.3-32.tar.gz
#   https://doi.org/10.1017/CBO9780511802843.006                                      (Cambridge ch. 5 page, no preview)
#   https://api.semanticscholar.org/graph/v1/paper/search/match?query=A Simple Sequentially Rejective ...
# web search (4 queries) and a second fetcher for Project Euclid and statwww.epfl.ch (both failed)
sed -n '/\\details{/,/^}/p;/\\references{/,/^}/p' boot/man/boot.ci.Rd; grep -n 'basic.ci <-' -A 8 boot/R/bootfuns.q
sed -n 140,170p results/h21/bca-floor/run.py
grep -n -i -E 'rabiner|baum|monti|nickel|tipping|hotelling|slonim|fred and jain|...' results/h21/j1{13,18,23,28,38}/report.md
git show origin/lw/20261213-004116-14359:results/h21/j133/report.md; git show origin/lw/20261213-004121-12013:src/discovery/j143_mppca.py
sed -n 213,250p $TMPDIR/r17dl/fam/poinc.txt; sed -n 336,352p $TMPDIR/r17dl/fam/poinc.txt
grep -n 'A40\|A5000' docs/mock-paper/neurips/main.tex
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-r17 --keep-logs
git archive origin/main docs/mock-paper | tar -x -C $TMPDIR/np-base17/src; tectonic -X compile main.tex --outdir $TMPDIR/np-base17 --keep-logs
grep -c -i undefined main.log; grep -c -i warning main.blg; grep -c -i overfull main.log; grep -c -i underfull main.log
pdfinfo main.pdf; pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt
for p in 1..23: md5 of each page's text, base vs r17                                            # page 11 differs
cp $TMPDIR/np-r17/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
PYTHONPATH=src python scripts/check_sealed_imports.py; PYTHONPATH=src python scripts/check_configs.py
PYTHONPATH=src python -m pytest -q
```
