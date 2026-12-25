# Citation audit round 40: the citations review r53 changed, and r53's unverified items, 2026-12-25

Scope: every `\citep`/`\citet`/`\cite` in `docs/mock-paper/neurips/` whose sentence changed since 16ef150a
(`git diff 16ef150a..HEAD -- docs/mock-paper/neurips`; the changes are review r53's commits 42100d3e to a29cee8d), plus
the three items that review r53 left unverified (REFLECT's PMLR pages, the published versions of Attaoui et al. and
HUDD, and SEDE). Base is 19351e90. Line numbers are at this round's commit. Branch `lw/20261225-011339-10625`.
`gaps/sealed/` and UniAD files were not opened.

Status: done.

## Counts

- **5 citation uses are in scope** (the `\cite` commands in a changed sentence, found by a script over the diff's hunks).
  They split into 7 claim rows: **6 supported, 1 unverified, 0 wrong, 0 unsupported.** The unverified row (1c) has
  support in the authors' text after acceptance. It is unverified only because the publisher's full text is behind a
  bot check.
- **5 bib entries were checked** against Crossref, OpenAlex, arXiv or PMLR. 4 match. 1 (`liu2023reflect`) had no volume or
  pages, and it now has them from PMLR. That is **the only change to printed text**: one reference-list entry.
- **SEDE: one sentence and one bib entry are proposed (P1 below), not applied.** The sentence costs one printed body line
  (measured). With it, the body runs onto page 10.
- Build: 29 pages, 0 undefined references, 0 overfull boxes. The body still ends on page 9 (measured).

## Findings to read first

1. **REFLECT's PMLR record exists, and refs.bib now has it.** The paper is PMLR 229:3468-3484, "Proceedings of The 7th
   Conference on Robot Learning". This comes from the PMLR page `proceedings.mlr.press/v229/liu23g.html`, which gives
   `citation_firstpage` 3468 and `citation_lastpage` 3484 and its own BibTeX. OpenAlex W4382603221 gives the same pages and links the
   same page. The entry now has the same form as `zhang2023cat` (CAT, also CoRL 2023). The published PDF also supports the
   sentence. Its Fig. 5 reads "Given a failed robot task execution, REFLECT is able to generate informative failure
   explanations", and the word "cluster" does not occur in it.
2. **The Attaoui et al. sentence says more than the published abstract.** ACM's abstract (deposited at Crossref, the
   same text at OpenAlex) supports "99 variants of two clustering methods, among them HUDD", and it supports purity and
   coverage in substance. It does not say "nine", "injected" or "automotive". These three words rest on arXiv 2301.13506v3,
   which I read again today as arXiv HTML. Crossref gives the article's accepted date as 2024-01-15, and v3 was posted on
   2024-01-17, so v3 is the text after acceptance. ACM's full text is behind a Cloudflare check, so I did not read it.
   I kept the sentence: no source contradicts it, and the authors' accepted text supports it. If a reader requires the
   published text, the row stays unverified.
3. **HUDD's published abstract supports its use.** OpenAlex W3164255502 has "HUDD identifies root causes by applying a
   clustering algorithm to heatmaps" and "We evaluated HUDD with DNNs from the automotive domain". This abstract differs in
   wording from arXiv v4's abstract (for example, "heatmap-based unsupervised debugging of DNNs (HUDD)"), so it is not
   a copy of the arXiv record. IEEE Xplore answered with an empty 202 page.

## Citation uses in scope

| # | file:line | key | claim | evidence | verdict |
|---|---|---|---|---|---|
| 1a | `main.tex:241` | `attaoui2024clustering` | "scored 99 variants of two clustering methods, among them HUDD" | Published abstract (Crossref 10.1145/3643671, deposited by ACM; OpenAlex W4391614448): "we proposed a white-box approach (HUDD) and a black-box approach (SAFE) to automatically characterize DNN failures. They both identify clusters of similar images"; "we report on an empirical evaluation of 99 different pipelines for root cause analysis of DNN failures". arXiv v3 §1 (HTML, read today): "99 alternative configurations for SAFE and HUDD (pipelines)" | supported |
| 1b | `main.tex:242` | `attaoui2024clustering` | "by cluster purity and coverage" | Published abstract, in substance: "clusters almost exclusively capturing images of the same failure scenario" (purity); "it generates distinct clusters for each root cause of failure, thus enabling engineers to detect all the unsafe scenarios" (coverage). The two words are from arXiv v3: "RQ1 Which pipeline generates root cause clusters with the highest purity?"; "RQ2: Which pipelines generate root cause clusters covering more failure scenarios?" | supported |
| 1c | `main.tex:242-243` | `attaoui2024clustering` | "on nine failure causes injected into automotive images" | **Not in the published abstract or the metadata.** arXiv v3 (HTML, read today): "In total, we considered nine different root causes to be injected in our test set images"; "four different DNNs that process synthetic images in the automotive domain" and "two DNNs that process real-world images to support autonomous driving". v3 was posted 2024-01-17. Crossref's `assertion` gives received 2023-01-27, accepted 2024-01-15, published 2024-06-03. ACM's PDF and abstract page answered 403 "Just a moment..." (Cloudflare). The University of Luxembourg's accepted version (ORBilu, listed by OpenAlex) failed TLS certificate verification, and I did not retry it without verification | unverified (published text); supported by the post-acceptance arXiv v3 |
| 1d | `main.tex:243-244` | (no `\cite`; about 1 and 2) | "Unlike all of these, our unit is a closed-loop route, not a single input" | Attaoui published abstract: "clusters of similar images from a potentially large set of images leading to DNN failures"; arXiv v3: "Consistent with HUDD and SAFE, our pipelines support the characterization of DNNs tested at the level of models, not systems". HUDD published abstract: "in the context of DNNs analyzing images" | supported |
| 2 | `main.tex:242` | `fahmy2021hudd` | HUDD is one of the two clustering methods that Attaoui et al. varied | Attaoui published abstract (row 1a). HUDD published abstract (OpenAlex W3164255502): "we propose heatmap-based unsupervised debugging of DNNs (HUDD)"; "HUDD identifies root causes by applying a clustering algorithm to heatmaps capturing the relevance of every DNN neuron on the DNN outcome". IEEE Xplore (doi.org redirects to `ieeexplore.ieee.org/document/9439863/`) answered 202 with an empty body | supported |
| 3 | `main.tex:281-282` | `safe2025` | "Failure detectors such as SAFE predict failure, not its cause" | The sentence changed in r53 (REFLECT was appended), so I checked it again. Published abstract (OpenAlex W4417308971, with NeurIPS proceedings locations; the same as arXiv 2506.09937v2, comment "NeurIPS 2025 camera ready"): "propose SAFE, a failure detector for generalist robot policies"; "predict a single scalar indicating the likelihood of task failure". `upstream-99p/docs/CITATION_AUDIT.md:274`: `safe2025` [corrected] (its pages were corrected in cite audit r12) | supported |
| 4 | `main.tex:282-283` | `liu2023reflect` | "REFLECT explains one robot failure at a time in language" | PMLR page (published, read today): "a framework which queries LLM for failure reasoning based on a hierarchical summary of robot past experiences generated from multisensory observations". The published PDF `liu23g.pdf` has Fig. 5, "Given a failed robot task execution, REFLECT is able to generate informative failure explanations". "cluster" occurs 0 times in it. Not in CITATION_AUDIT.md | supported; bib completed (see below) |
| 5 | `main.tex:1771` | `efron1987better` | D48's interval "includes 0 under BCa" (the citation names the bias-corrected and accelerated interval) | The JASA text is still closed (OpenAlex W2126728600 today: `oa_status` closed). The OpenAlex abstract describes the intervals but does not name them BCa: "The new intervals incorporate an improvement over previously suggested methods, which results in second-order correctness". Secondary, recorded in the bib comment by cite audit r17: Efron and Narasimhan 2020, "The bca level-alpha endpoints (Efron, 1987), (2.2)". D48 imports `bca` from `results/h21/bca-floor/run.py:147-163` unchanged (protocol.md:74), and that function computes this (2.2) with z0 from the mid-rank share and a jackknife acceleration. Not in CITATION_AUDIT.md | supported (secondary source, as since r8) |

**Next to the scope, not counted.** `gupta2025caption` at `main.tex:248` ("The closest unit is that of Gupta et al.")
is an unchanged sentence. Its comparison set now includes Attaoui et al. and HUDD, and it still holds. Their unit is a
single image, while Gupta et al. work on robot failure logs and dashcam crash videos (r34 and r47 tags, not read
again). The sentence at `main.tex:275-281` (CAT, SPHINX, Gupta et al.) is also unchanged. It only shares a source line
with the changed SAFE sentence, so I did not check it again.

## Bib entries (all keys in scope)

| key | refs.bib | primary record (fetched 2026-12-25) | match |
|---|---|---|---|
| `attaoui2024clustering` | Attaoui, Mohammed Oualid; Fahmy; Pastore; Briand. TOSEM 33(5):1--48, 2024, doi 10.1145/3643671 | Crossref: same title, same four authors (with ORCIDs), *ACM Transactions on Software Engineering and Methodology* 33(5) 1-48, published online 2024-06-03 and in print 2024-06-30. OpenAlex: same | yes |
| `fahmy2021hudd` | Fahmy; Pastore; Bagherzadeh; Briand. *IEEE Transactions on Reliability* 70(4):1641--1657, 2021, doi 10.1109/TR.2021.3074750 | Crossref: same title ("Deep Neural Network"; the arXiv title says "DNN"), same authors, 70(4) 1641-1657, print 2021-12. OpenAlex: online 2021-05-24. The arXiv API record 2002.00863v4 carries the same DOI | yes |
| `liu2023reflect` | before: booktitle "Conference on Robot Learning (CoRL)", 2023, no volume or pages | PMLR: "Proceedings of The 7th Conference on Robot Learning", volume 229, series "Proceedings of Machine Learning Research", pages 3468--3484, publisher PMLR, 2023; same title and authors. OpenAlex W4382603221: pages 3468-3484. No Crossref record (r39) | **fixed**: volume, series, pages and publisher added, with a source comment (`refs.bib:287-302`) |
| `safe2025` | Gu, Ju, Sun, Gilitschenski, Nishimura, Itkina, Shkurti. NeurIPS 38, 44801--44836, 2025, doi 10.52202/085713-1337 | Crossref: same title, seven authors, *Advances in Neural Information Processing Systems 38*, 44801-44836, 2025. OpenAlex lists the second author as "Yunpeng Ju", but Crossref and arXiv give "Yuanliang Ju", as refs.bib does | yes |
| `efron1987better` | Efron. JASA 82(397):171--185, 1987, doi 10.1080/01621459.1987.10478410 | Crossref: same title and author, *Journal of the American Statistical Association* 82(397) 171-185, 1987-03. OpenAlex: same | yes |

The fix changes one printed reference entry. It grows from two lines to three, and the reference list still ends on
page 12.

## SEDE (r53 open item 305): fetched again, proposed, not applied

Metadata, fetched today. Crossref 10.1145/3569935: "Simulator-based Explanation and Debugging of Hazard-triggering Events
in DNN-based Safety-critical Systems", by Hazem Fahmy, Fabrizio Pastore, Lionel Briand and Thomas Stifter. *ACM
Transactions on Software Engineering and Methodology* 32(4):1-47, published online 2023-05-27 and in print 2023-10-31.
OpenAlex W4307811455 gives the same. The arXiv API record 2204.00480v4 carries the same DOI.

The sentence says only what ACM's published abstract (Crossref) supports. That abstract says "we propose
Simulator-based Explanations for DNN failurEs (SEDE), a technique that generates readable descriptions for commonalities
in failure-inducing, real-world images". It also says SEDE "employs rule learning algorithms to derive expressions that
capture commonalities in terms of simulator parameter values". The abstract does not mention HUDD or clusters. So the
sentence does not say that SEDE builds on HUDD; that link is in the arXiv text only (r39, C5).

**P1, `main.tex:243` (proposal for a review round; not applied).**

```latex
% old
causes injected into automotive images. Unlike all of these, our unit is a
% new
causes injected into automotive images. SEDE~\citep{fahmy2023sede} describes what
failure-inducing images share as rules over a simulator's parameters.
Unlike all of these, our unit is a
```

`refs.bib`, before `liu2023reflect`. Its comment gives the Crossref record and the two quotes above. With it, refs.bib
has 49 entries, and 18 of them are cited only here (`fahmy2023sede` is not in `docs/paper/refs.bib`).

```bibtex
@article{fahmy2023sede,
  title         = {Simulator-based Explanation and Debugging of Hazard-triggering Events in {DNN}-based Safety-critical Systems},
  author        = {Fahmy, Hazem and Pastore, Fabrizio and Briand, Lionel and Stifter, Thomas},
  journal       = {ACM Transactions on Software Engineering and Methodology},
  volume        = {32},
  number        = {4},
  pages         = {1--47},
  year          = {2023},
  doi           = {10.1145/3569935}
}
```

**Line cost (measured, scratch copy of this round's tree with P1 applied):** the paragraph grows by one printed line, and
the last bullet of Section 6 ("Proxy and simulator") moves to page 10. The paper becomes 30 pages, with 0 undefined
references and 0 overfull boxes. So P1 needs one body line freed somewhere else first. "Unlike all of these" stays true
with SEDE, because SEDE also works on single images.

## Build gate (measured, tectonic)

| Check | Base (19351e90) | Final (this round) |
|---|---|---|
| Pages | 29 | 29 |
| "undefined" in `main.log` | 0 | 0 |
| Overfull / underfull boxes | 0 / 9 | 0 / 9 |
| Body ends / references start | page 9 / page 10 | page 9 / page 10 |
| Last body line on page 9 | 707.1 pt | 707.1 pt |
| Appendix A starts | page 13 | page 13 |

Text positions are from `pdftotext -bbox-layout`. The rebuilt PDF was copied to
`docs/mock-paper/neurips/mock-paper-neurips.pdf`.

## Unverified

1. **The published full texts of Attaoui et al. and HUDD were not read.** ACM's PDF and abstract page gave 403 with a
   Cloudflare "Just a moment..." page. IEEE Xplore gave 202 with an empty body. ORBilu's accepted versions failed TLS
   certificate verification (curl error 60). None was retried. So row 1c rests on arXiv v3, which was posted two days after
   the accepted date.
2. **Where OpenAlex's HUDD abstract comes from** was not confirmed. It is not the arXiv wording. It may be IEEE's.
3. **Efron 1987's JASA text** is still unread, as in every round since r8. Row 5 rests on its abstract and on Efron and
   Narasimhan 2020.
4. **SEDE's full text was not read again.** P1 rests on the published abstract only.
5. **Only `safe2025` is in `upstream-99p/docs/CITATION_AUDIT.md`.** The other four keys are not in the ledger (grep), so
   their claims were checked against the source texts named above.
6. The rows next to the scope (`gupta2025caption`, CAT, SPHINX) were not re-read.

## Commands

```bash
git diff 16ef150a..HEAD -- docs/mock-paper/neurips
git diff -U0 16ef150a..HEAD -- docs/mock-paper/neurips/main.tex | grep '^@@'   # hunks -> scope.py lists \cite keys in changed sentences
curl -sS https://api.crossref.org/works/{10.1145/3643671,10.1109/TR.2021.3074750,10.1145/3569935,10.52202/085713-1337,10.1080/01621459.1987.10478410}
curl -sS https://api.openalex.org/works/doi:{same five DOIs}
curl -sS -G https://api.openalex.org/works --data-urlencode "search=REFLECT Summarizing Robot Experiences for Failure Explanation and Correction"
curl -sS -G https://export.arxiv.org/api/query --data-urlencode "id_list=2306.15724,2506.09937,2301.13506,2002.00863,2204.00480"
curl -sS https://proceedings.mlr.press/v229/liu23g.html          # citation_* meta, BibTeX, abstract
curl -sS -o liu23g.pdf https://proceedings.mlr.press/v229/liu23g/liu23g.pdf; pdftotext -layout liu23g.pdf   # "cluster": 0; Fig. 5
curl -sS https://dl.acm.org/doi/pdf/10.1145/3643671; curl -sS https://dl.acm.org/doi/10.1145/3643671   # 403, Cloudflare check
curl -sS -L https://doi.org/10.1109/TR.2021.3074750                     # ieeexplore 202, empty body
curl -sS https://orbilu.uni.lu/bitstream/10993/{58139,46838,52366}/1/...pdf   # curl 60, TLS verification failed
curl -sS -L https://arxiv.org/html/2301.13506v3                         # quotes for rows 1a-1d
python3 -I parse scripts in $TMPDIR (Crossref fields and assertion dates, OpenAlex abstracts, arXiv Atom)
git archive HEAD docs/mock-paper/neurips docs/mock-paper/figures | tar -x -C $TMPDIR/r40base/src   # base build
tectonic -X compile main.tex --keep-logs --outdir $TMPDIR/r40final     # final build (and a scratch copy with P1)
pdfinfo; grep -ci undefined main.log; grep -c Overfull main.log; grep -c Underfull main.log; pdftotext -bbox-layout -f 9 -l 10
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
```
