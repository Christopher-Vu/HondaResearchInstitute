# Citation audit round 9: NeurIPS mock paper, review-12 text and round-8 open items, 2026-12-10

Scope: every change to `docs/mock-paper/neurips/main.tex` since round 8 (84ee02a), up to the merge 20a3a5b. This
covers review round 12 (1e813ad, 6dc5dc7) and the orchestrator's merge, which moved round 8's three interval
citations onto review 12's shorter paragraph. Rounds 1-8 settled entries were not re-read, except the five
related-work entries chosen for Task 3. Line numbers refer to main.tex at 20a3a5b. **This round did not edit
main.tex**, so the parallel review round (r13) can merge without conflict.

## Summary

- **The merged interval placement is correct.** L616 cites Efron and Tibshirani (1993) for the percentile interval. L617
  cites Efron (1987) and Davison and Hinkley (1997) together for "a bias-corrected reading". That reading used the BCa
  and the basic interval, and those two works are their sources. The main text no longer names the two intervals, so
  the joint citation does not say which source goes with which interval. Appendix E names them and cites each one
  separately (L1161 BCa, L1162 basic). This is correct, so I did not edit it.
- **Round 8 item 1 (replay routes) no longer affects a citation.** Review 12 rewrote L723-724 as "the Town12 route list
  that its generic data come from". The text no longer says "Bench2Drive training routes", so no citation is needed
  there. Where the list comes from is still unknown and needs Savio. It stays open, as the task asked.
- **Efron 1987:** the JASA text could not be fetched (JSTOR and Taylor & Francis bot checks, OpenAlex "closed"). A new
  third-party record now supports the BCa attribution: the zbMATH review, Zbl 0622.62039. The citation stays as it is.
- **Jaccard 1901: read.** I read e-periodica's OCR text of the whole volume. The 1901 paper on pp. 547-580 uses the
  "coefficient de communauté" and points back to a second 1901 paper. That paper (pp. 241-272) works the coefficient
  out on p. 253 as intersection over union. The cited 1912 translation stays the source.
- **Cochran 1977: could not be verified.** No fetched record shows the book's content. The finite-population factor
  (L1143) stays without a citation.
- **Task 3: the five related-work citations with the weakest evidence now have fetched primary records.** These are
  KING, AdvSim, ChatScene, the Corso survey and RoboART. Earlier rounds had checked them only from titles or web-search
  snippets. Each claim now matches the arXiv abstract, and each venue and page range matches Crossref, PMLR or JAIR.
  Two bib fields were added: KING's pages and ChatScene's DOI.
- Build, measured: tectonic exit 0, 20 pages, References starts on page 9, 0 "undefined" lines in `main.log`, no
  warnings in `main.blg`, 0 overfull boxes, 0 `[?]` in the `pdftotext` output. Citations: 46 key uses, 38 distinct
  keys, 38 bib entries, 0 missing, 0 uncited.

## Task 1: changes since round 8, and every citation and outside-work claim in them

`git log --oneline 84ee02a..20a3a5b -- docs/mock-paper/neurips/main.tex`: 1e813ad (try count 269, Lane T replay
from code, Holm wording), 6dc5dc7 (body cut to nine pages, full limitations and the interim read moved to the
appendix), 20a3a5b (merge). The only `\cite` lines that changed are L616-617.

| Line | Text | Outside work | Citation | Verdict |
|---|---|---|---|---|
| 304 | "running count reached at least 269" | none | none | internal |
| 614-619 | "the fresh 1.27 lies inside m23's percentile interval~[Efron and Tibshirani] ... a coverage test withdrew a bias-corrected reading~[Efron 1987; Davison and Hinkley 1997]" | percentile, BCa and basic intervals | `efron1993introduction` L616; `efron1987better,davison1997bootstrap` L617 | **Supported.** The percentile interval goes to Efron and Tibshirani (ch. 13, R6). The bias-corrected reading was BCa plus basic (L1161-1162, tags at L612), and these are the sources for those two intervals (R6, R8). The main text does not show which source goes with which interval, but Appendix E does at its first detailed use. If r13 wants the main text to show it as well, it can write "bias-corrected (BCa~\citep{efron1987better} and basic~\citep{davison1997bootstrap}) reading". That is optional, so I did not edit it. |
| 723-724 | "replay is more expert driving from the Town12 route list that its generic data come from" | none now (Bench2Drive is no longer named) | none | **No citation needed.** Review 12 fix (a) took out the unverified "Bench2Drive training routes". The sentence now describes our code (`assemble.py`, per the tag at L722). Where the list comes from (round 8 item 1) stays open but no longer affects a citation. |
| 765 | "Holm's method tests Lane T's at 0.025" | Holm | `holm1979simple` at L733 (first body use) | supported (R5) |
| 801, 807 | Bench2Drive subset, five Bench2Drive scenario files | Bench2Drive | `jia2024bench2drive` L801 | supported (R1, R8) |
| 840-875 (Discussion) | short limitations list, "One outside language model", "Two closed-loop lanes" | none | none | internal; no claim about another work |
| 1281-1385 (App. limits, moved) | "A bias correction moves it to [1.68, 3.27] (BCa)" (L1338); "best Jaccard" (L1348); Bench2Drive (L1374) | BCa, Jaccard, Bench2Drive | first uses cited at L1161, L370, L801 | supported. Appendix E (L1161) comes before this appendix, so BCa is cited before L1338 |
| interim-read paragraph (moved to the appendix) | interim UniAD read, PedestriansOnRoad | Fail2Drive scenario type | Fail2Drive cited at L119, L212 | internal numbers |
| 1143 | "the finite-population factor (1.74)" | finite-population correction | none | still uncited; see Task 2c |

## Task 2: round 8 open items 2 and 3

### 2a. Efron 1987, JASA full text: not fetched; a new third-party record found

| Source tried | URL | Result |
|---|---|---|
| OpenAlex OA status | https://api.openalex.org/works/doi:10.1080/01621459.1987.10478410?select=open_access,locations,best_oa_location | `is_oa: false`, `oa_status: closed`, no repository copy. Lists JSTOR DOI 10.2307/2289144 |
| Semantic Scholar | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/01621459.1987.10478410?fields=title,openAccessPdf,externalIds,abstract | `openAccessPdf.status: CLOSED`; the publisher withholds the abstract |
| JSTOR | https://www.jstor.org/stable/2289144 | "Client Challenge" bot page |
| Taylor & Francis | https://www.tandfonline.com/doi/abs/10.1080/01621459.1987.10478410 | 403, "Just a moment..." bot page |
| OSTI | https://www.osti.gov/api/v1/records?title=better%20bootstrap%20confidence%20intervals | no record (no technical-report version found) |
| **zbMATH** | https://zbmath.org/?q=ti%3Abetter+bootstrap+confidence+intervals+au%3AEfron+py%3A1987 | **Zbl 0622.62039**, reviewer W. Vogel. Lists "J. Am. Stat. Assoc. 82, 171-200 (1987)", that is, the article plus "7 Diskussionsbeiträge und eine Antwort des Verfassers". The review (in German) says the interval is computed from the bootstrap estimate of the estimator's distribution, assuming a monotone transformation to normality exists, "ohne daß man g zu kennen braucht". It uses Ĝ⁻¹ "und zwei Konstanten" together with normal quantiles. Keywords: "skewness corrections", "second-order theory", "transformations". |

Verdict: the attribution stands. Efron 1987's own abstract says "second-order correctness" (R8). Hall 1988's abstract
calls it "Efron's ... accelerated bias-correction" (R8). The zbMATH review now describes the construction:
bootstrap quantiles adjusted by two constants, which are the bias correction and the acceleration, and no need to know
the transformation. The JASA text was still not read. The bib's pages 171-185 are the article alone (Crossref); 171-200
includes the discussion. I did not change the field.

### 2b. Jaccard 1901: read

- DataCite https://api.datacite.org/dois/10.5169/seals-266450: "Étude comparative de la distribution florale dans une
  portion des Alpes et du Jura", Jaccard, Paul, 1901, Imprimerie Corbaz & Comp., landing page
  https://www.e-periodica.ch/digbib/view?pid=bsv-002:1901:37::790.
- e-periodica landing page https://www.e-periodica.ch/view/bsv-002/1901/37/790: Bulletin de la Société Vaudoise des
  Sciences Naturelles, Band 37 (1901), Heft 142, **pp. 547-580**. Round 7 had 547-579. The article PDF
  (`/download/bsv-002:1901:37::790/pdf`) still returns a "Verification required" page.
- **Text read** from the volume's OCR text, https://www.e-periodica.ch/download/bsv-002:1901:37/ocr-fulltext (1,053,111
  bytes, plain text, one line per page).
  - p. 547 (opening): Jaccard says he showed "par une statistique minutieuse" that two comparable alpine meadows share
    only a third of their species. His footnote points to "Distribution de la flore alpine dans le bassin des Dranses"
    in the same volume.
  - pp. 564-566, 577-578: he uses "coefficient de communauté" as "la proportion des espèces communes à deux localités".
    The result list says "La valeur du coefficient de communauté peut servir à évaluer le degré de similitude ou de
    dissemblance des stations". **This paper does not restate the formula.**
  - The formula is in the paper it points to: "Distribution de la flore alpine dans le Bassin des Dranses et dans
    quelques régions voisines", Bull. SVSN 37, Heft 140, pp. 241-272, DOI 10.5169/seals-266440 (from the landing
    page https://www.e-periodica.ch/view/bsv-002/1901/37/251). On p. 253: "Plan la Chaud (101 espèces) et la Peulaz
    (107 esp.), ont ensemble 155 espèces différentes dont 53 leur sont communes (101 + 107 = 208 − 53 = 155) ...
    Exprimé en centièmes, leur coefficient de communauté florale est donc 35." That is common species over the union.
    The OCR prints "35". 53/155 is 34.2, so either the OCR misread a digit or Jaccard rounded loosely. His other worked
    cases on the same page (66/175 → 37, 89/208 → 42) are cut off at the whole percent, not rounded.
- Verdict: the 1912 citation stays. Round 7 read its p. 39, which gives the same definition in English. If a later round
  wants to cite the origin, the right 1901 source for the definition is the Dranses paper (seals-266440). The
  often-cited pp. 547-579 paper does not restate the formula. I did not add either one, so refs.bib keeps no uncited
  entries.

### 2c. Cochran 1977, finite-population factor (L1143): not verifiable; left uncited

- archive.org metadata (https://archive.org/metadata/samplingtechniqu0000coch and `..._t4x6`): "Sampling techniques",
  Cochran, New York: Wiley, 1977, ISBN 047116240X, LCCN 77000728. This confirms only the bibliographic record.
- Content: every archive.org copy (1953, 1963, 1967, 1977) is `access-restricted-item: true` (lending library). The
  public search-inside endpoint for the 1977 copy returned 403 "Item not available". Two user uploads titled "Cochran
  1977 Sampling Techniques" exist. They look like unauthorized copies, so I did not use them. The Google Books API
  returned 429 (daily quota 0). lccn.loc.gov redirects to search.catalog.loc.gov, which this session's network rules
  block.
- Verdict: no fetched record shows the book's content. Following the task rule, L1143 stays uncited. One wording point
  for a later round: Cochran's factor (1 − f) shrinks the variance of a sample drawn without replacement. L1143 divides
  the draws' spread by √(1 − f) = √0.33 to undo that shrinkage. So a citation would have to say "the inverse of" the
  correction.

## Task 3: the five related-work citations with the weakest evidence

Chosen because rounds 1-8 rested them on titles ("abstract: yes (titles)", `cite-verify/ledger.md:72-74`) or on
web-search snippets (`upstream-99p/docs/CITATION_AUDIT.md:138`, the Group B note). All five back one sentence,
L200: "Red-teaming and scenario generation look for new failures rather than group known ones". The other
related-work entries were already checked from full text (Babu, Panda, Tas, Motzkus, Jin, Swann: R1-R2) or have an
abstract quote that matches their claim word for word.

arXiv records: https://export.arxiv.org/api/query?id_list=2204.13683,2101.06549,2405.14062,2005.02979,2502.06575

| Key | Status | Evidence (fetched) | URLs |
|---|---|---|---|
| `hanselmann2022king` | **verified (primary)** | Crossref: KING ..., Hanselmann, Renz, Chitta, Bhattacharyya, Geiger, *Computer Vision – ECCV 2022*, LNCS, **pp. 335-352**, Springer. arXiv abstract: "we propose KING, which generates safety-critical driving scenarios", made in CARLA by perturbing background traffic. The claim matches. The bib had no pages, so I added them. | https://api.crossref.org/works/10.1007/978-3-031-19839-7_20 ; https://arxiv.org/abs/2204.13683 |
| `wang2021advsim` | **verified (primary)** | Crossref: AdvSim ..., eight authors, *2021 IEEE/CVF CVPR*, pp. 9904-9913, IEEE. arXiv abstract: "an adversarial framework to generate safety-critical scenarios"; it "can identify thousands of semantically meaningful safety-critical scenarios". The claim and the metadata match. | https://api.crossref.org/works/10.1109/CVPR46437.2021.00978 ; https://arxiv.org/abs/2101.06549 |
| `zhang2024chatscene` | **verified (primary)** | Crossref: ChatScene ..., Zhang, Xu, Li, *2024 IEEE/CVF CVPR*, pp. 15459-15469, IEEE, **DOI 10.1109/CVPR52733.2024.01464**. arXiv abstract: "a Large Language Model (LLM)-based agent ... to generate safety-critical scenarios" in CARLA, "a 15% increase in collision rates" over baselines. The claim matches. The bib had no DOI, so I added it. Before this round the only evidence was a third-party digest on GitHub. | https://api.crossref.org/works/10.1109/CVPR52733.2024.01464 ; https://arxiv.org/abs/2405.14062 |
| `corso2021survey` | **verified (primary)** | Crossref: title, five authors, JAIR vol. 72, 2021-10-13 (no pages). The JAIR page gives pages 377-428, and so does the arXiv journal_ref. arXiv abstract: the tasks are "finding disturbances in the environment that cause the system to fail (falsification), finding the most-likely failure, and estimating the probability that the system fails". The claim matches the first two tasks. Estimating the failure probability is neither looking for failures nor grouping them, so it does not contradict the sentence. | https://api.crossref.org/works/10.1613/jair.1.12716 ; https://jair.org/index.php/jair/article/view/12716 ; https://arxiv.org/abs/2005.02979 |
| `roboart2025` | **verified (primary)** | PMLR page: "Predictive Red Teaming: Breaking Policies Without Breaking Robots", six authors, *Proceedings of The 9th Conference on Robot Learning*, PMLR 305, **pp. 1615-1635**, 2025-10-07. Before this round these came from a GitHub mirror. arXiv abstract: "discovering vulnerabilities of a policy with respect to environmental factors, and predicting the corresponding performance degradation" for manipulation policies. The claim matches. | https://proceedings.mlr.press/v305/majumdar25a.html ; https://arxiv.org/abs/2502.06575 |

No word of L200 needs to change.

## Ledger lines (proposed for `upstream-99p/docs/CITATION_AUDIT.md`, which is read-only here)

A round-9 section was **appended** to `results/h21/cite-verify/ledger.md`, with nothing deleted. These lines are for
the vendored audit:

```
| `efron-1987-bca` (r9 addition) | [confirmed] | zbMATH Zbl 0622.62039 (reviewer W. Vogel): JASA 82, 171-200 incl. 7 discussions and reply; the interval uses the bootstrap distribution's inverse and two constants with normal quantiles, without knowing the normalising transformation. JASA text not read (JSTOR/T&F bot checks; OpenAlex closed). | [1](https://zbmath.org/?q=ti%3Abetter+bootstrap+confidence+intervals+au%3AEfron+py%3A1987) |
| `jaccard-1901-coefficient` | [confirmed] | Jaccard 1901, Bull. SVSN 37:241-272 (DOI 10.5169/seals-266440), p. 253: coefficient de communauté = common species over all distinct species of two places (53 of 155 = 101+107-53). The pp. 547-580 paper (DOI 10.5169/seals-266450) uses the coefficient and refers back. Read from e-periodica's OCR text. | [1](https://www.e-periodica.ch/download/bsv-002:1901:37/ocr-fulltext) [2](https://www.e-periodica.ch/view/bsv-002/1901/37/251) [3](https://api.datacite.org/dois/10.5169/seals-266450) |
| `king` (r9 addition) | [confirmed] | Crossref: ECCV 2022, LNCS, pp. 335-352. arXiv abstract: generates safety-critical driving scenarios in CARLA. | [1](https://api.crossref.org/works/10.1007/978-3-031-19839-7_20) [2](https://arxiv.org/abs/2204.13683) |
| `advsim` (r9 addition) | [confirmed] | Crossref: CVPR 2021, pp. 9904-9913. arXiv abstract: adversarial framework to generate safety-critical scenarios. | [1](https://api.crossref.org/works/10.1109/CVPR46437.2021.00978) [2](https://arxiv.org/abs/2101.06549) |
| `chatscene` (r9 addition) | [confirmed] | Crossref: CVPR 2024, pp. 15459-15469, DOI 10.1109/CVPR52733.2024.01464. arXiv abstract: LLM agent generating safety-critical scenarios in CARLA. | [1](https://api.crossref.org/works/10.1109/CVPR52733.2024.01464) [2](https://arxiv.org/abs/2405.14062) |
| `corso-bbsv-survey` (r9 addition) | [confirmed] | Crossref JAIR 72 (2021-10-13); pp. 377-428 from the JAIR page and arXiv journal_ref. Abstract: falsification, most-likely failure, failure probability estimation. | [1](https://api.crossref.org/works/10.1613/jair.1.12716) [2](https://jair.org/index.php/jair/article/view/12716) |
| `roboart2025` (r9 addition) | [confirmed] | PMLR 305:1615-1635 from the PMLR page itself (previously a GitHub mirror). arXiv abstract: predictive red teaming of manipulation policies. | [1](https://proceedings.mlr.press/v305/majumdar25a.html) [2](https://arxiv.org/abs/2502.06575) |
```

## Edits

- `docs/mock-paper/neurips/main.tex`: **none.** No line was edited.
- `docs/mock-paper/neurips/refs.bib` (commit 9696ac8; 32 lines added, none deleted):
  - New source comments above `efron1987better`, `jaccard1912distribution`, `hanselmann2022king`, `wang2021advsim`,
    `zhang2024chatscene`, `corso2021survey`, `roboart2025`.
  - `hanselmann2022king`: added `pages = {335--352}`.
  - `zhang2024chatscene`: added `doi = {10.1109/CVPR52733.2024.01464}`.
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt. KING now shows "pages 335–352", and ChatScene shows its
  DOI.
- `results/h21/cite-verify/ledger.md`: round-9 section appended.

## Open items

1. **Replay route list (round 8 item 1).** It needs Savio: `head results/closed-loop/lists/garage-town12.txt` in Chris's
   checkout. It no longer affects a citation, because L723 no longer names Bench2Drive. It matters only if a later
   edit puts "Bench2Drive" back.
2. **Efron 1987 JASA text** is still not read. The attribution now rests on three fetched records: Efron's own
   abstract, Hall 1988's abstract and the zbMATH review. Reading it would need institutional access to JSTOR 2289144.
3. **Cochran 1977** cannot be verified from here. If someone with the book finds the page that defines the finite-population correction, the citation at
   L1143 should say that the factor is the inverse of the correction.
4. Optional for r13: give each interval its own source in the main text at L617 (wording in Task 1). The text is
   correct as it stands.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
cat research/findings.md results/h21/cite-audit-neurips-20261209-r8.md
git log --oneline -15 -- docs/mock-paper/neurips/main.tex
git diff 84ee02a HEAD -- docs/mock-paper/neurips/main.tex | grep -E '^[+-].*\\cite'
git diff -U0 84ee02a HEAD -- docs/mock-paper/neurips/main.tex | grep -v '^[-+]%' | grep '^+'
grep -n -i 'bca\|basic\|bias-correct\|percentile\|finite-pop\|replay\|holm\|bench2drive\|jaccard' docs/mock-paper/neurips/main.tex
grep -n -o '\\cite[pt]\?{[^}]*}' docs/mock-paper/neurips/main.tex
grep -n -i 'partial\|abstract.only\|not read\|unverified' results/h21/cite-audit-neurips-2026120*.md
curl -s "https://api.openalex.org/works/doi:10.1080/01621459.1987.10478410?select=open_access,locations,best_oa_location"
curl -s "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/01621459.1987.10478410?fields=title,openAccessPdf,externalIds,abstract"
curl -s "https://www.osti.gov/api/v1/records?title=better%20bootstrap%20confidence%20intervals"
curl -s "https://api.openalex.org/works?search=better%20bootstrap%20confidence%20intervals%20efron&per_page=10"
curl -s "https://zbmath.org/?q=ti%3Abetter+bootstrap+confidence+intervals+au%3AEfron+py%3A1987"
curl -s -A 'Mozilla/5.0' https://www.jstor.org/stable/2289144          # bot check
curl -s -A 'Mozilla/5.0' https://www.tandfonline.com/doi/abs/10.1080/01621459.1987.10478410   # 403
curl -s https://api.datacite.org/dois/10.5169/seals-266450
curl -sL -A 'Mozilla/5.0' "https://www.e-periodica.ch/digbib/view?pid=bsv-002:1901:37::790"
curl -sL -A 'Mozilla/5.0' "https://www.e-periodica.ch/download/bsv-002:1901:37::790/pdf"     # bot check
curl -s -A 'Mozilla/5.0' "https://www.e-periodica.ch/download/bsv-002:1901:37/ocr-fulltext"  # read pp. 241-272, 547-580
curl -sL -A 'Mozilla/5.0' https://www.e-periodica.ch/view/bsv-002/1901/37/251
curl -s "https://archive.org/advancedsearch.php?q=title%3A%28sampling+techniques%29+AND+creator%3A%28cochran%29&fl[]=identifier&rows=30&output=json"
curl -s https://archive.org/metadata/samplingtechniqu0000coch
curl -s "https://ia601403.us.archive.org/fulltext/inside.php?item_id=samplingtechniqu0000coch&doc=samplingtechniqu0000coch&path=/9/items/samplingtechniqu0000coch&q=finite+population+correction"   # 403
curl -s "https://www.googleapis.com/books/v1/volumes?q=isbn:047116240X"   # 429
curl -s "https://export.arxiv.org/api/query?id_list=2204.13683,2101.06549,2405.14062,2005.02979,2502.06575&max_results=5"
for d in 10.1007/978-3-031-19839-7_20 10.1109/CVPR46437.2021.00978 10.1613/jair.1.12716 10.1109/CVPR52733.2024.01464; do curl -s https://api.crossref.org/works/$d; done
curl -s -A 'Mozilla/5.0' https://proceedings.mlr.press/v305/majumdar25a.html
curl -sL -A 'Mozilla/5.0' https://jair.org/index.php/jair/article/view/12716
cd docs/mock-paper/neurips && mkdir -p $TMPDIR/np && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg; grep -c -i overfull $TMPDIR/np/main.log
pdfinfo $TMPDIR/np/main.pdf; pdftotext $TMPDIR/np/main.pdf $TMPDIR/np/main.txt; grep -c '\[?\]' $TMPDIR/np/main.txt
/opt/miniconda3/bin/python -I -   # cite keys vs bib keys: 46 uses, 38 keys, 38 entries, 0 missing, 0 uncited
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
python -m pytest -q
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

Measured: pytest 983 passed, 18 failed, 43 skipped, 1 xfailed. The failures are the sandbox: for example,
`tests/test_slow_watchdog.py` stops on `PermissionError: [Errno 1] Operation not permitted` at
`adapters/simlingo/route_run.py:310`, where the code signals a process. This round changed no Python file. Sealed-import
check: "ok: 18 file(s) clean", exit 0.
