# Citation audit round 5: NeurIPS mock paper, 2026-12-09

Scope: the three items round 4 left open, plus a re-scan of every `\citep` and `\citet` in `docs/mock-paper/neurips/main.tex` for changes since round 4 (326f341 to 61a43ff, review round 9). Line numbers refer to this round's fix commit 7166048. Evidence sources are as in round 4: `upstream-99p/docs/CITATION_AUDIT.md` (AUDIT), `docs/step0-trackA-findings.md` (TRACKA), `results/h21/cite-verify/ledger.md` (LEDGER), `results/h21/cite-check.md` (CHECK) and rounds 1-4 (R1-R4). Settled entries were not re-read.

## Summary

- Measured after the fix: 38 key uses, 33 distinct keys. All 33 exist in `docs/mock-paper/neurips/refs.bib`, which has 33 entries, and none is uncited. Round 4 had 35 uses and 32 keys; the difference is the three citations added here.
- Since round 4, review round 9 changed `main.tex` near two citation lines (L221 SimLingo, L243 UniAD). Both hunks change only `%` source comments, not the cited sentences. No `\cite` command was added, moved or removed. The other four cite lines that moved (B7-pool L351, Efron L369, PlanT 2.0 L733, Bench2Drive L817) moved by line number only; their sentences are as round 4 checked them. All of round 4's verdicts still hold.
- Three citations were added and two bib comments updated. No citation was found unsupported or with wrong metadata.

## Open items from round 4

| Item | Verdict | Action |
|---|---|---|
| (a) Holm's correction, uncited (L770 "Holm-corrected", L1226 "Holm's method") | Source found and metadata confirmed (below). The sentences only name the procedure the plan applies (`docs/prereg-closed-loop.md` section 7). They make no claim about what the procedure guarantees, so the source supports them as a name. | **Applied.** New entry `holm1979simple`; `\citep{holm1979simple}` at both uses. |
| (b) Domino sentence, L169-171 | Supported: the arXiv abstract (R4) says the paper builds "a principled evaluation framework ... across 1,235 slice discovery settings", and section 4.1 says the settings are generated "programmatically" (CHECK:123-129). It states two numbers and a method from that paper, and the nearest citation was nine lines and four sentences earlier. A fact this specific should carry its source. | **Applied.** `\citep{eyuboglu2022domino}` after "1{,}235 settings". The wording was not softened, because the claim is accurate. |
| (c) Jin (NeurIPS 2026) and Swann (CoRL 2026) venues | **Venues confirmed again; pages still unavailable.** Details below. | Kept both as `@inproceedings`. Did not change either to an arXiv preprint, because the venue can be confirmed. Updated the source comments with the 2026-12-09 check. |

### (a) Holm 1979

Entry: Sture Holm, "A Simple Sequentially Rejective Multiple Test Procedure", *Scandinavian Journal of Statistics* 6(2):65-70, 1979.

| Field | Source (read 2026-12-09) |
|---|---|
| Title, author, year, volume, pages | OpenAlex W2121044470, https://api.openalex.org/works/W2121044470: "A Simple Sequentially Rejective Multiple Test Procedure", Sture Holm, 1979, Scandinavian Journal of Statistics, vol 6, pp 65-70 (issue empty). |
| Same, independently | zbMATH Zbl 0402.62058, https://zbmath.org/?q=ti%3Asequentially+rejective+au%3AHolm+py%3A1979: "Holm, Sture. A simple sequentially rejective multiple test procedure. Scand. J. Stat., Theory Appl. 6, 65-70 (1979)". The review says it "presents a simple and widely applicable multiple test procedure of the sequentially rejective type". |
| Issue 2, JSTOR 4615733, MR 538597 | Wikipedia "Holm-Bonferroni method", raw wikitext (https://en.wikipedia.org/w/index.php?title=Holm%E2%80%93Bonferroni_method&action=raw), its `cite journal` template. A secondary source. JSTOR (https://www.jstor.org/stable/4615733) returned a bot check, so the issue number was not read from the publisher. |
| DOI | None. A Crossref bibliographic search (`api.crossref.org/works?query.bibliographic=...`) returned no record for this article. The OpenAlex record has no DOI either. |

No ledger has an entry for Holm. Proposed line for `upstream-99p/docs/CITATION_AUDIT.md`, which is read-only here and was not edited:

```
| `holm-1979-sequential` | [confirmed] | Sture Holm, "A Simple Sequentially Rejective Multiple Test Procedure", Scandinavian Journal of Statistics 6(2):65-70, 1979. No DOI. Title, author, volume and pages agree on OpenAlex W2121044470 and zbMATH Zbl 0402.62058; issue 2 and JSTOR 4615733 come from Wikipedia's citation only. Used for the Holm correction over the two lanes' H1 tests. | [1](https://openalex.org/W2121044470) [2](https://zbmath.org/?q=ti%3Asequentially+rejective+au%3AHolm+py%3A1979) [3](https://www.jstor.org/stable/4615733) |
```

### (c) Jin and Swann venues, rechecked 2026-12-09

- **Jin (NeurIPS 2026).** https://neurips.cc/virtual/2026/poster/151283 returned HTTP 200. Its title is "NeurIPS Poster Event-Grounded Sparse Autoencoders for Vision-Language-Action Policies". It lists "Xinchen Jin ⋅ Aditya Chatterjee ⋅ Pranav Kumar ⋅ Rohan Paleja", which matches the bib. The arXiv API (2605.17204v2, updated 2026-11-05) has the comment "NeurIPS 2026 camera-ready version", with no journal reference and no DOI. https://proceedings.neurips.cc/paper_files/paper/2026 still returns 404, so there are no pages.
- **Swann (CoRL 2026).** https://www.corl.org/program/accepted-papers returned HTTP 200 and lists paper 38, "Sparse Autoencoders Reveal Interpretable and Steerable Features in VLA Models", linked to https://openreview.net/forum?id=LfugZN8AN2. The arXiv API (2603.19183v2) has the comment "24 pages, 11 figures", with no journal reference. The OpenReview API (`api2.openreview.net/notes?id=LfugZN8AN2`) returned 403. The PMLR index (https://proceedings.mlr.press/) lists CoRL volumes up to 2025 (v305) and no CoRL 2026 volume, so there are no pages.
- OpenAlex was not re-queried for these two papers. LEDGER:153 already records that OpenAlex lists only the arXiv copy of Jin, and the conference pages are the stronger source.

## Re-scan of citations changed since round 4

| Line (now) | Key | Change since r4 | Verdict |
|---|---|---|---|
| 170 | eyuboglu2022domino | new use (item b) | supported (R4 arXiv abstract; CHECK:123-129) |
| 221 | Renz2025cvpr | source comments at L223-224 only | supported (unchanged; AUDIT:288) |
| 243 | hu2023uniad | source comment at L246 only | supported (unchanged; LEDGER:134) |
| 351 | swann2026sparse | line shift only (was 347) | supported (R4) |
| 369 | efron1979bootstrap | line shift only (was 365) | supported (R4) |
| 733 | gerstenecker2025plant2 | line shift only (was 717) | supported (R4) |
| 770 | holm1979simple | new use (item a) | supported (as a name) |
| 817 | jia2024bench2drive | line shift only (was 801) | supported (R4) |
| 1226 | holm1979simple | new use (item a) | supported (as a name) |

Every other use is on the same line, with the same sentence, as in round 4's table.

## Edits

- `docs/mock-paper/neurips/refs.bib`: new entry `holm1979simple` with a comment that records its sources. The source comments on `swann2026sparse` and `jin2026eventsae` now record the 2026-12-09 recheck.
- `docs/mock-paper/neurips/main.tex`: three `\citep` insertions, each inside an existing sentence (L170, L770, L1226). No wording change.
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt.
- Commit 7166048.

## Build check (measured)

Tectonic exit 0, 19 pages, 0 overfull boxes, 0 "undefined" lines in `main.log`, no BibTeX warnings in `main.blg`. `pdftotext` shows no `[?]`. "[Holm, 1979]" appears at both uses, and the reference list has "Sture Holm. A simple sequentially rejective multiple test procedure. Scandinavian Journal of ...".

## Still unverified

- Issue number 2 for Holm comes only from Wikipedia. JSTOR was not readable from here.
- Pages for Jin and Swann: their proceedings are not published yet.
- Whether CoRL 2026 will appear in PMLR at all. The bib says "To appear" without naming a publisher.
- `docs/paper/refs.bib` still lacks the round 2-5 fixes (Holm, PlanT 2.0, Jin, Swann, Zimmerlin, Babu). Carrying them across is the orchestrator's call.

## Commands

```bash
git log --oneline -8 -- docs/mock-paper/neurips/main.tex
git diff --stat 326f341 HEAD -- docs/mock-paper/neurips/
git diff -U0 326f341 HEAD -- docs/mock-paper/neurips/main.tex   # hunks within 3 lines of a cite line (python filter)
grep -n Holm docs/mock-paper/neurips/main.tex
curl -sL https://neurips.cc/virtual/2026/poster/151283
curl -sL https://www.corl.org/program/accepted-papers
curl -sL https://proceedings.neurips.cc/paper_files/paper/2026            # 404
curl -sL https://proceedings.mlr.press/                                    # no CoRL 2026 volume
curl -sL "https://export.arxiv.org/api/query?id_list=2605.17204,2603.19183"
curl -sL "https://api2.openreview.net/notes?id=LfugZN8AN2"                # 403
curl -sL "https://api.openalex.org/works?filter=title.search:sequentially%20rejective,publication_year:1979&per-page=5"
curl -sL https://api.openalex.org/works/W2121044470
curl -sL "https://api.crossref.org/works?query.bibliographic=Holm+1979+A+simple+sequentially+rejective+multiple+test+procedure+Scandinavian+Journal+of+Statistics&rows=3"
curl -sL "https://zbmath.org/?q=ti%3Asequentially+rejective+au%3AHolm+py%3A1979"
curl -sL "https://en.wikipedia.org/w/index.php?title=Holm%E2%80%93Bonferroni_method&action=raw"
curl -sL https://www.jstor.org/stable/4615733                              # bot check
curl -sL https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf               # 403
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i overfull $TMPDIR/np/main.log; grep -c -i undefined $TMPDIR/np/main.log; pdftotext $TMPDIR/np/main.pdf - | grep -c '\[?\]'
python3 -I -  # cite keys in main.tex against refs.bib keys: 38 uses, 33 keys, 0 missing, 0 uncited
```
