# Citation audit round 12: NeurIPS mock paper, 2026-12-10

Scope: the lines that review r15 changed (commit 5eeb219, which landed beside round 11's 417b11e and was not audited
by it), the round 11 open items, and a fresh pass over all 38 entries of `docs/mock-paper/neurips/refs.bib`. Line
numbers refer to `main.tex` after this round's commit 728f04c, which added one comment line at L1249.

## Summary

- **One bib error, fixed.** `safe2025` had pages 40041-40076. Its Crossref record (10.52202/085713-1337, Advances in
  Neural Information Processing Systems 38) gives 44801-44836. The old pages came from secondary GitHub lists in the
  99p audit and do not match any primary record. Pages and DOI now come from Crossref, the same way as for
  `wang2023infembed`. The fix also applies to `docs/paper/refs.bib:296`, which this task does not own (open item 4).
- **One overstated internal claim, fixed.** r15 wrote (now L1250) that "the 100-pair dev pool cannot separate any logged
  row from m23". The protocol's output contradicts this. On the floor ratio, j46 [-1.62, -0.06] and j58
  [-1.54, -0.10] have intervals wholly below m23. On the three-unit score, B3-behaviour and img-mean-allseq do too
  (`results/h21/freeze-rule/freeze.json`, read this round). The result shows only that no row is shown *above* m23.
  The sentence now reads "cannot show any logged row above m23". The source report has the same wording at
  `freeze-rule/report.md:20` (open item 5).
- No citation use is unsupported. The four open items (Holm, Davison and Hinkley, Efron 1987, Cochran) were retried
  and stay open, because no legitimate open copy exists.
- PDF rebuilt: 21 pages, 0 undefined references, 0 `[?]`, 0 overfull boxes, no BibTeX warnings. All 38 cited keys
  match the 38 bib entries.

**Verdict counts.** There are 7 citation uses on or next to the changed lines. Fail2Drive (L125) is supported by a
primary source. Ward (L303) and the pair bootstrap (L396, two keys) are supported, with metadata re-verified this
round. Efron 1987 (L646) is supported on round 10's record. Davison and Hinkley (L646) is supported only by
secondary evidence. Holm (L763) is partly supported. None is unsupported. Of the 9 internal factual claims on r15's
lines, 8 match their sources, and 1 was overstated and is now fixed. Bib pass: 38 entries checked, 37 match, and 1
did not match (fixed). Three fields have no primary record (listed below).

## Task 1: citation uses and claims on r15's changed lines

| Line | Claim | Source | Evidence | Verdict |
|---|---|---|---|---|
| 123-127 | Fail2Drive "matches each route with an unseen scenario to an in-distribution twin". r15 added a comment that quotes the local PDF | `gerstenecker2026fail2drive` | Read this round from `docs/source/papers/fail2drive_2604.08535.pdf` (pdftotext). p. 1: "Each shifted route is matched with an in-distribution counterpart". p. 2: "Each generalization route has a cor-responding in-distribution route" (the word is split across a line break). p. 3: "100 in-distribution/generalization pairs. The in-distribution routes use unmodified CARLA scenarios" and "serves strictly as a held-out test set". All four quotes in the r15 comment are there | **Supported** (primary) |
| 301-306 | m03 standardises the 32 components again, builds a Ward tree of the failing routes, cuts at 2, 3 and 5, then 6, 7, ... until 10 distinct clusters, in cut order and largest first within a cut | `ward1963hierarchical` (method name); internal | Crossref 10.1080/01621459.1963.10500845 (re-verified). Code: `cache_methods.py:15-16` (docstring), `:50-77` (`axes_from`, A2 continuation `max(cuts)+1, ...`), `:126` (PCA on standardised input), `:180` (`standardise(embed(...))`); `unpooled_methods.py:78-79`; `docs/prereg-fail2drive.md:170-177` | Ward **supported**. Recipe internal, **matches** |
| 321 | "at least 275" tries by 2026-12-10 | internal | `VARIANTS.md:2214` "273 + 2 = 275 methods tried"; `results/h21/j71/report.md:7` "read by 275 tries" | internal, **matches** |
| 350-351 | On TF++ and UniAD, m23, m40 and B7-pool read the query the controller acts on, at SimLingo's relative depth | internal | `transfer-spec.md:19-22` (site table: TF++ checkpoint query, UniAD planning ego query), `:29-34` (site `driving_queries` on every model; f = L/23), `:56` (B7-pool at fraction 10/23) | internal, **matches** |
| 396-402 | the pair bootstrap; "each row's axes are fit once and held fixed"; the caption row's median over six runs inside each draw | `efron1979bootstrap`, `field2007bootstrapping`; internal | Both bib entries re-verified on Crossref. `view_score.py:89-101` reads axes once; `:137-141` only reweights by pair count per draw; `:19-20`, `:118-125` take the median over runs inside a draw; `docs/prereg-views.md:56-58` (6 runs) | cites **supported** (unchanged claim). Internal **matches** |
| 630-635 | the dev pool's five best lost more "on both the dev reports' top-10 score and the floor ratio" | internal | `results/h21/rank-transfer/report.md:11-17` ("VARIANTS.md score (top-10 best match ...)"; 0.091 [0.018, 0.158] and 0.30 [0.17, 0.45]) | internal, **matches** |
| 916-921 | "Named" on UniAD: the types a separate gap test names (PedestriansOnRoad, Wall). Pooled, it adds SimLingo's three gaps and two TF++ types | internal | `uniad_read.sh:96-103` (`efficacy()` class "gap", ceiling exclusion), `:162-163` (NAMED_S three, NAMED_T PedestriansOnRoad and FullyBlocked), `:202`; `comparison-table.md:8` ("named class is PedestriansOnRoad + Wall") | internal, **matches** |
| 1245-1248 | on none of four scores does any of the 23 rows have an interval against m23 wholly above 0; median width 1.59; largest lead 0.40 | internal | `freeze-rule/report.md:13-20`; recomputed from `freeze.json` over the 23 non-m23 rows: no lower end above 0 on A-D, floor-ratio median width 1.59, largest point j68 0.402 | internal, **matches** |
| 1250 | "the 100-pair dev pool cannot separate any logged row from m23" | internal | `freeze.json` `margins.B.h21b`: j46 [-1.624, -0.060], j58 [-1.539, -0.095], both wholly below 0. `margins.A.h21b`: B3_behaviour and img-mean-allseq wholly below 0 | internal, **overstated → fixed** to "cannot show any logged row above m23" |
| 646, 1195 | BCa [Efron 1987]; basic [Davison and Hinkley] | `efron1987better`, `davison1997bootstrap` | unchanged since round 10; retried in Task 2 | Efron: **supported** (round 10 record). D&H: **supported, secondary** |
| 763, 1348 | Holm-corrected; Holm's first step tests at 0.025 | `holm1979simple` | abstract only; retried in Task 2 | **Partly supported** |

## Task 2: open items retried

| Item | What was tried this round | Result |
|---|---|---|
| Holm's step levels (r11 item 1) | OpenAlex W2121044470; Crossref bibliographic search | OpenAlex: `oa_status` closed, `any_repository_has_fulltext` false. Its only location is still www.ime.usp.br, which is not an authorised host and was not used. Crossref search returns only papers that cite Holm (Holland and Copenhaver 1987, Rom 1990), not Holm itself. **Still open** |
| Davison and Hinkley's "basic" interval (r11 item 2) | OpenAlex W4298872162 locations; EPFL Infoscience record 84830 (Davison's institution); CERN CDS 332517 | OpenAlex: closed, no repository full text. EPFL's page is a catalogue entry with no PDF link (no `citation_pdf_url`), and its item API returned a human-verification page. CERN returned a bot check. **Still open** |
| Efron 1987 JASA text (r11 item 3) | OpenAlex W2126728600 | Closed, `any_repository_has_fulltext` false. The three locations are Taylor & Francis (twice) and JSTOR 10.2307/2289144, none open. **Still open**, supported on rounds 8-10's abstract and zbMATH record |
| Cochran 1977 (r11 item 3) | archive.org advanced search (title "sampling techniques", creator Cochran); OpenAlex search | All 6 archive.org copies, including both 1977 scans (`samplingtechniqu0000coch`, `_t4x6`), are `access-restricted-item: true` (lending only). OpenAlex has no record for the book in its top 5 results. **Still open**. The finite-population factor stays uncited |

Unpaywall was not queried, because its API requires an email address. OpenAlex's `open_access` block is built from
Unpaywall's data, so the OpenAlex records stand in for it.

## Task 3: bibliography pass (all 38 entries)

Each record was fetched once with `curl --max-time 20` and a generic User-Agent. Crossref was used where the entry
has a DOI, and the arXiv abstract page where it is a preprint or has no Crossref record. "Match" means title,
authors (count and order), year and venue agree.

| Key | Record fetched this round | Verdict |
|---|---|---|
| `gerstenecker2026fail2drive` | Crossref 10.1109/IROS61738.2026.11777025 (IROS 2026, pp. 11377-11384, 3 authors); arXiv 2604.08535 | match |
| `Renz2025cvpr` | arXiv 2503.09594 (4 authors; comment "CVPR 2025"); pages from the CVF page (round 10) | match |
| `jaeger2023hidden` | Crossref 10.1109/ICCV51070.2023.00757 (ICCV 2023, pp. 8206-8215, 3 authors) | match |
| `zimmerlin2024hidden` | arXiv 2412.09602 (5 authors; "Technical report for the CVPR 2024 Workshop on Foundation Models for Autonomous Systems") | match |
| `hu2023uniad` | Crossref 10.1109/cvpr52729.2023.01712 (16 authors, CVPR 2023, pp. 17853-17862) | match |
| `carla2017` | arXiv 1711.03938 (5 authors; "Published at the 1st Conference on Robot Learning"); PMLR v78 pp. 1-16 (round 10) | match |
| `jia2024bench2drive` | arXiv 2406.03877 (5 authors; "Accepted by NeurIPS 2024 Datasets and Benchmarks Track") | match |
| `eyuboglu2022domino` | arXiv 2203.14960 (8 authors; "ICLR 2022 (Oral)") | match |
| `deon2022spotlight` | Crossref 10.1145/3531146.3533240 (FAccT 2022, pp. 1962-1981, 4 authors) | match |
| `sohoni2020george` | arXiv 2011.12945 (5 authors; "Published as a conference paper at NeurIPS 2020") | match on title, authors, year and venue. Volume 33 and pp. 19339-19352 have no primary record: Crossref search found none, and dblp returned empty 202 responses |
| `sagadeeva2021sliceline` | Crossref search → 10.1145/3448016.3457323 (SIGMOD 2021, pp. 2290-2299, 2 authors) | match |
| `yenamandra2023facts` | Crossref 10.1109/ICCV51070.2023.00442 (ICCV 2023, pp. 4771-4781, 4 authors) | match |
| `kim2024b2t` | Crossref 10.1109/CVPR52733.2024.01054 (CVPR 2024, pp. 11082-11092, 6 authors) | match |
| `wang2023infembed` | Crossref 10.52202/075280-1809 (NeurIPS 36, pp. 41765-41777, 5 authors) | match |
| `plumb2023planespot` | arXiv 2207.04104 (4 authors; journal_ref "TMLR 2023") | match |
| `gupta2025caption` | arXiv 2506.06570 (v4 2026-07-18; title, 3 authors) | match |
| `swann2026sparse` | arXiv 2603.19183 (5 authors; no journal_ref). CoRL listing from rounds of 2026-12-08/09 | match on title, authors and year. The venue rests on the CoRL accepted-papers page, not rechecked |
| `jin2026eventsae` | arXiv 2605.17204 (4 authors; "NeurIPS 2026 camera-ready version") | match |
| `motzkus2026driving` | arXiv 2607.06328 (2 authors) | match |
| `babu2026depthwise` | arXiv 2608.07361 (6 authors; "Accepted at the 6th DriveX Workshop ..., ECCV 2026") | match |
| `gerstenecker2025plant2` | arXiv 2511.07292 (3 authors; no journal_ref) | match |
| `panda2026whatdotheysee` | arXiv 2607.16938 (4 authors) | match |
| `tas2025words` | arXiv 2406.11624 (2 authors; "ICLR 2025 final version") | match |
| `roboart2025` | arXiv 2502.06575 (6 authors); PMLR 305 (round 9) | match |
| `hanselmann2022king` | Crossref 10.1007/978-3-031-19839-7_20 (LNCS, ECCV 2022, pp. 335-352, 5 authors) | match |
| `wang2021advsim` | Crossref 10.1109/CVPR46437.2021.00978 (CVPR 2021, pp. 9904-9913, 8 authors) | match |
| `zhang2024chatscene` | Crossref 10.1109/CVPR52733.2024.01464 (CVPR 2024, pp. 15459-15469, 3 authors) | match |
| `zhang2023cat` | arXiv 2310.12432 (4 authors; "7th Conference on Robot Learning (CoRL 2023)"); PMLR 229 pages (2026-12-08) | match |
| `corso2021survey` | Crossref 10.1613/jair.1.12716 (JAIR 72, 2021, 5 authors; no pages in Crossref, pp. 377-428 from the JAIR page in round 9) | match |
| `safe2025` | Crossref search, then 10.52202/085713-1337 (NeurIPS 38, 2025, **pp. 44801-44836**, 7 authors); arXiv 2506.09937 ("NeurIPS 2025 camera ready") | **mismatch: pages were 40041-40076; fixed, DOI added** |
| `ward1963hierarchical` | Crossref (JASA 58(301), pp. 236-244, 1963) | match |
| `efron1979bootstrap` | Crossref 10.1214/aos/1176344552 (Ann. Statist. 7(1), pp. 1-26) | match |
| `holm1979simple` | OpenAlex W2121044470 (Scand. J. Statist. 6, pp. 65-70, 1979) | match. Issue 2 is in no API record |
| `efron1987better` | Crossref (JASA 82(397), pp. 171-185) | match |
| `efron1993introduction` | Crossref 10.1201/9780429246593 (Chapman and Hall/CRC, 2 authors, issued 1994) | match. 1994 is the year of the CRC eBook record. The 1993 print year rests on the Springer record verified 2026-12-09 and on OpenAlex W948353761 (1993) |
| `davison1997bootstrap` | Crossref 10.1017/CBO9780511802843 (monograph, CUP, 1997, 2 authors) | match |
| `field2007bootstrapping` | Crossref (JRSS B 69(3), pp. 369-390, 2 authors) | match |
| `jaccard1912distribution` | Crossref (New Phytologist 11(2), pp. 37-50, 1912) | match |

## Edits (commit 728f04c)

- `refs.bib`: `safe2025` pages 44801--44836 and DOI 10.52202/085713-1337, with a source comment. Recheck comments
  were added to `holm1979simple`, `efron1987better` and `davison1997bootstrap`.
- `main.tex` L1250: "cannot separate any logged row from m23" became "cannot show any logged row above m23". A
  source comment at L1249 gives the freeze.json intervals.
- `mock-paper-neurips.pdf`: rebuilt.

## Open items for round 13

1. **Holm's step levels** (L763, L1348). This needs JSTOR 4615733 through an institution. No open copy exists.
2. **Davison and Hinkley's definition of "basic"** (L646, L1195). This needs the book. EPFL and CERN hold only
   catalogue records.
3. **Efron 1987 JASA text and Cochran 1977.** Both are closed. Cochran exists only as lending copies on
   archive.org.
4. **`docs/paper/refs.bib:296` has the same wrong SAFE pages** (40041-40076), and so does the 99p audit row
   (`upstream-99p/docs/CITATION_AUDIT.md:274`, `:346`). This task owns neither file. Someone who owns `docs/paper/`
   should apply the Crossref pages.
5. **`results/h21/freeze-rule/report.md:20`** says "cannot separate any logged row from m23 on the primary
   metric", but its own `freeze.json` has j46 and j58 wholly below m23 on the floor ratio. The report's owner should
   change the wording to "cannot show any row above m23".
6. **No primary record yet** for `sohoni2020george` volume and pages (dblp gave empty 202s; retry dblp or
   proceedings.neurips.cc) or for `holm1979simple` issue 2.
7. Carried: replay route-list provenance (R8 item 1, needs Savio). L111 stays uncited by r14's choice.

## Commands

```bash
cat research/findings.md results/h21/cite-audit-neurips-20261210-r11.md results/h21/cite-verify/ledger.md
grep -n -E "concern (9[2-8])|^#|open item" results/h21/review-20261210-r15.md; sed -n '/Open items/,$p' results/h21/review-20261210-r15.md
git log --oneline -12 -- docs/mock-paper/neurips/; git diff 5eeb219^ 5eeb219 -- docs/mock-paper/neurips/main.tex
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf $TMPDIR/f2d.txt; grep -n -i "in-distribution counterpart|corresponding|100 in-distribution|strictly as a held-out|unmodified CARLA" $TMPDIR/f2d.txt
sed -n '10,20p;45,80p;175,185p' docs/research/experiments/f2d-dev-simlingo/cache_methods.py; grep -n -A8 "^def embed" (same file)
sed -n 74,82p docs/research/experiments/f2d-unpooled/unpooled_methods.py; sed -n 170,180p docs/prereg-fail2drive.md
sed -n 15,60p docs/research/experiments/f2d-dev-simlingo/transfer-spec.md
sed -n '85,101p;135,142p' docs/research/experiments/f2d-unpooled/view_score.py; grep -n median (same file)
sed -n '94,104p;160,164p;200,203p' docs/research/experiments/f2d-unpooled/uniad_read.sh; sed -n 8p docs/research/comparison-table.md
sed -n 2205,2215p docs/research/experiments/f2d-dev-simlingo/VARIANTS.md; sed -n 1,8p results/h21/j71/report.md
sed -n 1,40p results/h21/freeze-rule/report.md; sed -n 11,18p results/h21/rank-transfer/report.md
python -I -c "<per-candidate intervals wholly below/above 0, median width, max point from freeze-rule/freeze.json margins.*.h21b>"
# bib pass, one request each, foreground, curl --max-time 20 -A 'cite-check/1.0 (generic)':
#   https://api.crossref.org/works/<doi> for 17 DOI entries; https://export.arxiv.org/abs/<id> for 19 arXiv ids
#   https://api.crossref.org/works?query.bibliographic=<title> for sliceline, safe, holm, sohoni
#   https://api.crossref.org/works/10.52202/085713-1337; https://api.crossref.org/works/10.1201/9780429246593
#   https://api.openalex.org/works/{W2121044470, doi:10.1080/01621459.1987.10478410, doi:10.1017/CBO9780511802843}
#   https://api.openalex.org/works?search=sampling techniques cochran (1977); ?search=an introduction to the bootstrap
#   http://infoscience.epfl.ch/record/84830; http://cds.cern.ch/record/332517 (bot check);
#   https://infoscience.epfl.ch/server/api/core/items/<uuid>/bundles (human check)
#   https://archive.org/advancedsearch.php?q=title:(sampling techniques) AND creator:(cochran)
#   https://dblp.org/search/publ/api?q=<title> for sohoni, safe, swann (202, empty body)
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg; grep -c -i overfull $TMPDIR/np/main.log
pdfinfo $TMPDIR/np/main.pdf; pdftotext $TMPDIR/np/main.pdf $TMPDIR/np/main.txt; grep -c '\[?\]' $TMPDIR/np/main.txt
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
