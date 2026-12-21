# Citation audit round 35: NeurIPS mock paper, bibliography pass, 2026-12-20

Scope: every entry of `docs/mock-paper/neurips/refs.bib` (the file named by `\bibliography{refs}` in `main.tex`, L1044),
checked field by field against a primary record, plus the rendered reference list of a fresh build. Round 34
(`cite-audit-neurips-20261220-r34.md`) audited the citing sentences; this round audits the entries. Worker branch
`lw/20261220-154522-21150`, cloned from `~/autoresearch-local/land` at 1a0898c0. **No file under `docs/mock-paper/`
was edited** (review r43 owns it); every fix below is a proposal for review round 44. `docs/paper/`, `gaps/sealed/`
and UniAD files were not read or touched.

Status: done.

## Summary

- **Entries.** 39 distinct keys are cited in `main.tex` and 39 entries are in `refs.bib`; the two sets are equal, so
  every entry is cited and none is missing. The BibTeX log is empty and the built `main.bbl` has 39 `\bibitem`s.
- **Records reached today (measured).** arXiv API: 27 ids in one batch (25 bib eprints or arXiv journals, plus AdvSim
  2101.06549 and CAT 2310.12432), and Corso's 2005.02979. Crossref: all 22 bib DOIs resolve, plus the two Efron and
  Tibshirani book DOIs. Publisher pages with `citation_*` metadata: PMLR v229 (CAT), v305 (RoboART), v78 (CARLA),
  JAIR 72 (Corso), NeurIPS 2020 (Sohoni), ICLR 2025 (Tas). OpenAlex title search for 18 entries without a DOI or
  with arXiv only. Wikidata for Holm 1979.
- **Metadata verdict: 0 errors in the bibliographic fields** (authors with order, title, year, venue,
  volume/pages, DOI or arXiv id) across 39 entries. Two author-name differences from the arXiv API are known and kept
  on better evidence (`swann2026sparse` "Kennedy III"; `do2026sphinx` "Van Do", see item 4).
- **Published versions of arXiv-only entries: none found.** Crossref bibliographic search and OpenAlex give no
  published record for `zimmerlin2024hidden`, `gerstenecker2025plant2`, `do2026sphinx`, `motzkus2026driving`,
  `panda2026whatdotheysee` or `babu2026depthwise`. `swann2026sparse` (CoRL 2026) and `jin2026eventsae` (NeurIPS
  2026) are accepted but have no proceedings pages yet (open item 1).
- **Rendered reference list: 1 fault, 3 optional fixes.** The fault is a sentence-case lowercasing in Panda et al.'s
  title. The 3 optional fixes are below. No "and others", no broken accent, no missing venue, no `??`.
- **Build (measured, scratch copy):** 24 pages, References on pages 9-12, 0 undefined references, 0 overfull boxes,
  4 underfull boxes, empty BibTeX log. Its `pdftotext -layout` text equals that of the committed
  `mock-paper-neurips.pdf`, so that PDF is current.

## Table 1: every cited entry, verdict per field

Record codes: A = arXiv API, C = Crossref DOI record, P = publisher page `citation_*` metadata (PMLR, JAIR, NeurIPS,
ICLR proceedings), O = OpenAlex, W = Wikidata (secondary). ✓ = matches the record; "n/a" = the entry rightly has no
such field. Venue covers booktitle or journal; "vol/pp" covers volume, number and pages.

| Key | Records | Authors | Title | Year | Venue | Vol/pp | DOI / arXiv | Note |
|---|---|---|---|---|---|---|---|---|
| `babu2026depthwise` | A, O | ✓ (6) | ✓ | ✓ | ✓ preprint + DriveX archival-track note | n/a | ✓ 2608.07361 | DriveX page spells "Simon Föll"; arXiv has "Foell" (item 5) |
| `carla2017` | A, P, O | ✓ (5) | ✓ | ✓ | ✓ CoRL 2017, PMLR | ✓ v78, 1–16 | ✓ 1711.03938 | |
| `corso2021survey` | C, P, A | ✓ (5; "Robert J.", "Mykel J." per arXiv) | ✓ | ✓ | ✓ JAIR | ✓ 72, 377–428 (JAIR page and arXiv journal_ref; Crossref has no pages) | ✓ | |
| `davison1997bootstrap` | C | ✓ (2) | ✓ | ✓ | ✓ CUP (monograph) | n/a | ✓ | |
| `deon2022spotlight` | A, C | ✓ (4) | ✓ | ✓ | ✓ FAccT 2022 | ✓ 1962–1981 | ✓ both | renders "The spotlight" (optional fix O1) |
| `do2026sphinx` | A, O | ✓ order (6); see item 4 | ✓ | ✓ | ✓ preprint | n/a | ✓ 2606.17482v2 | Crossref: no record |
| `efron1979bootstrap` | C | ✓ (1) | ✓ | ✓ | ✓ Ann. Statist. | ✓ 7(1), 1–26 | ✓ | |
| `efron1987better` | C | ✓ (1) | ✓ | ✓ | ✓ JASA | ✓ 82(397), 171–185 | ✓ | |
| `efron1993introduction` | C, O | ✓ (2) | ✓ | ✓ 1993 | ✓ Chapman & Hall (print ISBN 9780412042317 in C) | n/a | none in bib | C has 10.1007/978-1-4899-4541-9 (Springer US, 1993); optional |
| `eyuboglu2022domino` | A, O | ✓ (8) | ✓ | ✓ | ✓ ICLR 2022 (arXiv comment, O) | n/a | ✓ 2203.14960 | OpenReview returned a bot check |
| `field2007bootstrapping` | C | ✓ (2) | ✓ | ✓ | ✓ JRSS B (2007 name) | ✓ 69(3), 369–390 | ✓ | |
| `gerstenecker2025plant2` | A, O | ✓ (3) | ✓ | ✓ | ✓ preprint | n/a | ✓ 2511.07292 | no published version found |
| `gerstenecker2026fail2drive` | A, C | ✓ (3) | ✓ | ✓ | ✓ IROS 2026 | ✓ 11377–11384 | ✓ both | |
| `gupta2025caption` | A, C | ✓ (3) | ✓ | ✓ 2026 | ✓ IROS 2026 | ✓ 14577–14584 | ✓ both | key says 2025; not printed |
| `hanselmann2022king` | A, C | ✓ (5) | ✓ | ✓ | ✓ ECCV 2022 (LNCS chapter) | ✓ 335–352 | ✓ both | LNCS volume number not in C; Springer page blocked |
| `holm1979simple` | O, W | ✓ (1) | ✓ | ✓ | ✓ Scand. J. Statist. | 6, 65–70 ✓ (O); issue 2 **secondary only** (W) | none (correct) | item 2 |
| `hu2023uniad` | C | ✓ (16, order checked) | ✓ | ✓ | ✓ CVPR 2023 | ✓ 17853–17862 | ✓ | bib entry read; no UniAD file opened |
| `jaccard1912distribution` | C | ✓ (1) | ✓ (C is upper case) | ✓ | ✓ New Phytol. | ✓ 11(2), 37–50 | ✓ | |
| `jaeger2023hidden` | C | ✓ (3) | ✓ | ✓ | ✓ ICCV 2023 | ✓ 8206–8215 | ✓ | |
| `jia2024bench2drive` | A, C | ✓ (5) | ✓ | ✓ | ✓ NeurIPS 37 D&B | ✓ 819–844 | ✓ both | |
| `jin2026eventsae` | A, O | ✓ (4) | ✓ | ✓ | ✓ NeurIPS 2026 (poster page live) | none yet | ✓ 2605.17204v2 | item 1 |
| `kim2024b2t` | A, C | ✓ (6) | ✓ | ✓ | ✓ CVPR 2024 | ✓ 11082–11092 | ✓ both | |
| `motzkus2026driving` | A, O | ✓ (2) | ✓ | ✓ | ✓ preprint | n/a | ✓ 2607.06328 | renders "end2end" (optional fix O2) |
| `panda2026whatdotheysee` | A, O | ✓ (4) | ✓ in bib | ✓ | ✓ preprint | n/a | ✓ 2607.16938 | **renders "see? interpreting"** (fault F1) |
| `plumb2023planespot` | A, O | ✓ (4) | ✓ | ✓ | ✓ TMLR (arXiv journal_ref "TMLR 2023") | n/a | ✓ 2207.04104 | |
| `Renz2025cvpr` | A, C | ✓ (4) | ✓ | ✓ | ✓ CVPR 2025 | ✓ 11993–12003 | ✓ both | printed licence note (item 6) |
| `roboart2025` | A, P, O | ✓ (6) | ✓ | ✓ | ✓ CoRL 2025, PMLR | ✓ v305, 1615–1635 | ✓ 2502.06575 | |
| `safe2025` | A, C | ✓ (7) | ✓ | ✓ | ✓ NeurIPS 38 | ✓ 44801–44836 | ✓ both | |
| `sagadeeva2021sliceline` | C | ✓ (2) | ✓ | ✓ | ✓ SIGMOD 2021 | ✓ 2290–2299 | ✓ | |
| `sohoni2020george` | A, P, O | ✓ (5) | ✓ | ✓ | ✓ NeurIPS 33 | ✓ 19339–19352 | ✓ 2011.12945 | |
| `swann2026sparse` | A | ✓ (5; "Kennedy III" kept) | ✓ | ✓ | ✓ CoRL 2026, "To appear" | none yet | ✓ 2603.19183v2 | item 1 |
| `tas2025words` | A, P, O | ✓ (2) | ✓ | ✓ | ✓ ICLR 2025 | pages available, not in bib | ✓ 2406.11624 | optional fix O3 |
| `wang2021advsim` | A, C | ✓ (8) | ✓ | ✓ | ✓ CVPR 2021 | ✓ 9904–9913 | ✓ | |
| `wang2023infembed` | A, C | ✓ (5) | ✓ | ✓ | ✓ NeurIPS 36 | ✓ 41765–41777 | ✓ both | |
| `ward1963hierarchical` | C | ✓ (1) | ✓ | ✓ | ✓ JASA | ✓ 58(301), 236–244 | ✓ | |
| `yenamandra2023facts` | A, C | ✓ (4) | ✓ | ✓ | ✓ ICCV 2023 | ✓ 4771–4781 | ✓ both | |
| `zhang2023cat` | A, P, O | ✓ (4) | ✓ | ✓ | ✓ CoRL 2023, PMLR | ✓ v229, 2357–2372 | none in bib (arXiv 2310.12432 exists) | |
| `zhang2024chatscene` | A, C | ✓ (3) | ✓ | ✓ | ✓ CVPR 2024 | ✓ 15459–15469 | ✓ both | |
| `zimmerlin2024hidden` | A, O | ✓ (5) | ✓ | ✓ | ✓ preprint + workshop-report note | n/a | ✓ 2412.09602 | no published version found |

Author check method: family names in order, after stripping accents and LaTeX escapes, compared by script with the
arXiv API list (27 entries), the Crossref list (22) or OpenAlex (Holm, Efron and Tibshirani). Every list matched
except the two noted in items 3 and 4. Titles were compared with punctuation and case removed; all 39 match.

## Fixes for review round 44 (not applied)

| ID | Key | Field | Current value | Correct value | Record |
|---|---|---|---|---|---|
| F1 (fault) | `panda2026whatdotheysee` | `title` | `What Do They See? Interpreting Complex Road ...` (plainnat prints "What do they see? interpreting complex ...") | `What Do They See? {I}nterpreting Complex Road ...` (brace the I so it stays upper case after the question mark) | https://export.arxiv.org/api/query?id_list=2607.16938 |
| O1 (optional) | `deon2022spotlight` | `title` | `The Spotlight: A General Method ...` (prints "The spotlight: A general method ...") | `The {Spotlight}: A General Method ...` (Spotlight is the method's name) | https://api.crossref.org/works/10.1145/3531146.3533240 |
| O2 (optional) | `motzkus2026driving` | `title` | `... Leveraging Interpretability in End2End ...` (prints "end2end") | `... Leveraging Interpretability in {End2End} ...` | https://export.arxiv.org/api/query?id_list=2607.06328 |
| O3 (optional) | `tas2025words` | `pages` | (absent) | `87191--87214` | https://proceedings.iclr.cc/paper_files/paper/2025/hash/d8f1702373bc5f9a085b9f8226c589b2-Abstract-Conference.html |

Each of F1 and O1-O2 changes only letter case in the printed list, so none can move a line break by more than a
few characters. O3 adds about 15 characters to one reference on page 11. The references run from page 9 to page 12,
and Appendix A starts lower on page 12, so rebuild and check where Appendix A starts after applying any of them.

Not proposed: a DOI for `efron1993introduction` (Crossref 10.1007/978-1-4899-4541-9 is Springer US's 1993 record of
the same book; the bib's publisher, Chapman & Hall, is the original imprint, so adding it is a style choice); an
LNCS volume for `hanselmann2022king` (not in Crossref, and the Springer page refused the request).

## Open items

1. **Swann et al. CoRL 2026 pages (retried, still none).** `www.corl.org/program/accepted-papers` ("CoRL 2026 -
   Accepted Papers") still lists the paper as number 38 (OpenReview LfugZN8AN2). The PMLR index
   (`proceedings.mlr.press`, newest volume 356) lists CoRL only up to 2025 (v305), so there is no CoRL 2026 volume
   and no page range. The arXiv record is still v2 with no journal_ref. OpenReview's API returned a challenge.
   "To appear" stays. Same position for `jin2026eventsae`: the NeurIPS 2026 poster page is live,
   `proceedings.neurips.cc/paper_files/paper/2026` returns 404.
2. **Holm 1979 issue number (retried, still secondary only).** OpenAlex W2121044470 gives volume 6, pages 65–70,
   1979, and no issue. Wikidata Q88646612 gives issue 2 (P433) with JSTOR 4615733, but it is a secondary record.
   `www.jstor.org/stable/4615733` returns a bot check ("Client Challenge"), and so does the only Wayback snapshot
   (2026-11-16). The DOI 10.2307/4615733 that Semantic Scholar reports is not registered (Crossref 404; doi.org
   handle API responseCode 100). Issue 2 therefore stays **unverified in a primary record**. It agrees with Wikidata
   and with the reference list of Giacalone et al. 2018 (read in r16). No change proposed.
3. **`swann2026sparse` "Kennedy III".** The arXiv API lists "Monroe Kennedy"; the bib keeps "Kennedy III" from the
   paper's own author line and the authors' BibTeX (r17). Unchanged; no fix.
4. **`do2026sphinx` evidence (retried).** arXiv API: 2606.17482v2, first posted 2026-06-16, six authors, title
   "SPHINX: First Explain, Then Explore", comment "13 pages", no journal_ref and no DOI. OpenAlex: one record, arXiv
   only. Crossref bibliographic search: no match. DBLP returned a bot check. There is still no line in
   `upstream-99p/docs/CITATION_AUDIT.md` (read-only upstream); the project's own reading is
   `docs/step0-trackA-findings.md:227`, which agrees with the abstract. The arXiv API lists the third author as
   "Tien Van Do"; the bib stores family name "Van Do". In plainnat's full-name list this prints "Tien Van Do" either
   way, so nothing visible changes. If the owner wants the stored form to treat "Do" as the family name, the value
   is `Do, Tien Van`; this is **unverified** (no record states which part is the family name) and is not proposed.
5. **`babu2026depthwise` "Foell" against "Föll".** The DriveX ECCV 2026 accepted-papers page lists "Simon Föll";
   arXiv lists "Simon Foell". The bib follows arXiv, the cited record. No fix proposed; the owner may prefer the
   workshop spelling once the archival proceedings exist (none on Crossref today).
6. **Printed notes (owner's call, not faults).** Four entries print a `note`: `Renz2025cvpr` (code and dataset
   licences), `kim2024b2t` (B2T is the method's name), `roboart2025` (RoboART is the pipeline) and
   `plumb2023planespot` (SpotCheck and PlaneSpot). The last three map names the body uses to the cited paper. The
   SimLingo licence note is unusual in a reference list but may be deliberate (crediting asset licences); r38 kept it.
7. **Cosmetic DOI breaks.** Two DOIs break after a full stop ("...00593." / "x." in `field2007bootstrapping`;
   "CVPR52733." / "2024.01464" in `zhang2024chatscene`), which can read like a sentence end. Not a fault; no fix.

## Commands

```bash
# setup (RESUME-RULES.txt)
git clone -q --local ~/autoresearch-local/land ~/autoresearch-local/wt/20261220-154522-21150; git checkout -q lw/20261220-154522-21150
# keys
grep -o '\\cite[pt]*{[^}]*}' main.tex | ... | sort -u   # 39 keys; diff with refs.bib keys: identical
python parsebib.py refs.bib bib.json                     # 39 entries (scratch script)
# records
curl "https://export.arxiv.org/api/query?id_list=<27 ids>&max_results=60"; curl ".../query?id_list=2005.02979"
python: urllib GET https://api.crossref.org/works/<doi>   # 22 DOIs, plus 10.1007/978-1-4899-4541-9, 10.1201/9780429246593, 10.1007/978-3-031-19839-7
python: https://api.crossref.org/works?query.bibliographic=<title>   # 17 titles (one 429, retried)
python: https://api.openalex.org/works?filter=title.search:<title>   # 18 titles
python meta.py <name> <url>   # citation_* meta: PMLR v229/zhang23g, v305/majumdar25a, v78/dosovitskiy17a;
                              # jair.org/.../12716; proceedings.neurips.cc 2020 Sohoni; proceedings.iclr.cc 2025 Tas
curl https://proceedings.mlr.press/ ; https://www.corl.org/program/accepted-papers ; https://neurips.cc/virtual/2026/poster/151283
curl -o /dev/null -w %{http_code} https://proceedings.neurips.cc/paper_files/paper/2026   # 404
curl https://drivex-workshop.github.io/eccv2026/
curl https://www.wikidata.org/wiki/Special:EntityData/Q88646612.json ; https://www.jstor.org/stable/4615733 (bot check)
curl "https://archive.org/wayback/available?url=jstor.org/stable/4615733" (snapshot is a bot check too)
curl https://api.crossref.org/works/10.2307/4615733 (404); https://doi.org/api/handles/10.2307/4615733 (responseCode 100)
curl "https://dblp.org/search/publ/api?..." (bot check); api2.openreview.net (challenge); link.springer.com (blocked)
# build (scratch copy of docs/mock-paper/)
tectonic -X compile main.tex --keep-logs --keep-intermediates
pdftotext -layout main.pdf; cmp with pdftotext -layout mock-paper-neurips.pdf   # identical
python scripts/check_sealed_imports.py
```
