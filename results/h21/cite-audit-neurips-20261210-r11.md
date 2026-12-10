# Citation audit round 11: NeurIPS mock paper, 2026-12-10

Scope: every change to `docs/mock-paper/neurips/main.tex` and `refs.bib` since 1c6d771, the parent of round 10's
commit 81f4362. That covers round 10's own edits and two review r14 commits that landed beside it: ffa12da
(twin wording, rank-transfer-why sentence) and 8c8e011 (m23 named in the pool-size parenthetical). Line numbers refer
to main.tex after this round's commit 417b11e.

## Summary

- No citation use was unsupported, so no body text changed. Three source comments were added to main.tex and two
  to refs.bib. The PDF was rebuilt: 21 pages, References on page 9, 0 undefined references, 0 `[?]`, 0 overfull
  boxes, no BibTeX warnings, and all 38 cited keys match the 38 bib entries.
- r14 rewrote the Fail2Drive clause (L124-126) to "matches each route with an unseen scenario to an in-distribution
  twin". Its comment said the paper's word "in-distribution" had not been re-read from the source. I re-read it from
  the arXiv abstract, and the clause is supported.
- Round 10 item 4 is closed with no citation added (reasoning below). Items 2 and 3 stay open, because no legitimate
  open copy of Holm (1979) or of Davison and Hinkley (1997) exists. For Davison and Hinkley I read the publisher's
  first-page preview of chapter 5. It strengthens the chapter reference but does not show the word "basic".

Verdict counts: 3 citation uses sit on changed lines (L124 and L636 twice). Fail2Drive is supported by a primary
source, BCa is supported on round 10's record, and the basic interval is supported only by secondary evidence. Two
uses outside the diff were re-checked because they share keys with open items: L1180 (Davison and Hinkley,
secondary) and L1328 (Holm, partly supported). None is unsupported. The 5 uncited claims checked against result
files (4 internal r14 claims and the Lane T replay sentence) all match their sources.

## Task 1: citation uses and claims on changed lines

| Line | Claim | Source | Evidence | Verdict |
|---|---|---|---|---|
| 124-126 | Fail2Drive "matches each route with an unseen scenario to an in-distribution twin" (r14 fix (a)) | `gerstenecker2026fail2drive` | arXiv 2604.08535v1 abstract, fetched this round (https://arxiv.org/abs/2604.08535v1, `citation_abstract`): "200 routes and 17 new scenario classes"; "Each shifted route is matched with an in-distribution counterpart, isolating the effect of the shift". The comment's no-training quote ("strictly as a held-out test set") is from `docs/step0-trackA-findings.md:74`, which was read from the PDF §3.2 | **Supported** (primary) |
| 636 | "bias-corrected [Efron 1987]" | `efron1987better` | abstract, Hall 1988 and zbMATH (rounds 8-9); JASA text unread | **Supported** on round 10's record; not retried |
| 636 | "basic intervals [Davison and Hinkley 1997]" | `davison1997bootstrap` | round 10: LoC table of contents and the book's companion R package `boot` ("the basic bootstrap interval", ch. 5). This round: Crossref 10.1017/CBO9780511802843.006 is ch. 5 "Confidence Intervals", pp. 191-255. The publisher's first-page preview of p. 191 says "Section 2.4 gave a brief introduction to the ways in which resampling can be applied to the calculation of confidence limits". The word "basic" is not on that page | **Supported, secondary.** The name rests on the companion package, not on the book's text |
| 1180 | "1.44 (basic bootstrap [Davison and Hinkley])" | `davison1997bootstrap` | as above | **Supported, secondary** (unchanged since r10) |
| 1328-1335 | Holm's first step tests the smaller p at 0.025, and 0.05 is the second step's level | `holm1979simple` | abstract only (OpenAlex): "rejected one at a time until no further rejections can be done". The step levels α/k and α/(k−1) are unread in the primary text. The numbers agree with `holm.json` | **Partly supported** (open item 1) |
| 1338 | Lane T's replay "is not TF++'s own training data, which is public" | none (source in the L1337 comment) | round 10 fetches; the orchestrator also checked carla_garage README L149-152 | **Supported**; r10 item 1 is closed per the orchestrator. The pre-registration was not edited |
| 575-576 | "m23's 2.40 in Figure ... is on the test pool" (r14, 8c8e011) | internal | `results/h21/chance-floor/report.md` L69 (floor 0.0625) and L76 (m23 0.150): 0.150 / 0.0625 = 2.40 | internal, **matches** |
| 579 | subsets of 34, 50 and 67 pairs "show the same rise" | internal | `results/h21/pool-size/report.md:13-16`: m23 median 1.51, 1.85, 2.02, then 2.11 at 100 pairs | internal, **matches** |
| 1218-1224 | one unit sets the order; PedestriansOnRoad 9 and 6 failing routes, 100% and 98% of the spread, computed outside the protocol; slope 0.56 [0.32, 0.72] (r14 fix (c)) | internal | `results/h21/rank-transfer-why/report.md` L25 (slope 0.56 [0.32, 0.72], "about half"), L92-93 (1.00 and 0.98 among the 20 searched rows), L130 (added after the first run, not in the protocol), L143 (PedestriansOnRoad 9 and 6) | internal, **matches**. The text uses no causal word, as the protocol requires |
| 1225-1229 | selection "pulls the correlation toward 0 and the slope below 1" | internal | same report L141: selection on H21b "produces part of the slope below 1 by itself" | internal, **matches** |

## Task 2: round 10 open items

| Item | Decision | Reasoning or evidence |
|---|---|---|
| 1. TF++ data public | **Closed** (orchestrator) | The orchestrator verified carla_garage leaderboard_2 README L149-152 and told Chris. The pre-registration was not edited |
| 2. Holm's step levels | **Still open** | OpenAlex W2121044470 reports `oa_status: closed` and `any_repository_has_fulltext: false`. Its only listed copy (www.ime.usp.br) is not an authorised host. No legitimate open copy was found |
| 3. Davison and Hinkley's basic interval | **Still open, strengthened** | OpenAlex W4298872162 reports closed with no repository full text. The publisher's preview of p. 191 confirms that ch. 5 covers confidence intervals and points to §2.4, but it does not show the definition |
| 4. Spearman (L1211) and principal components (L299) | **Closed: no citation** | Both are standard named methods used as a computational step. The sentences make no claim about what Spearman (1904) or any PCA paper says, so a citation would add no support for a claim. The header rule (L15-16) allows only sources that docs/paper cites for the same claim, and docs/paper cites neither (`grep` of `docs/paper/refs.bib` and `*.tex`; its only PCA citation is contrastive PCA, `abid2018cpca`, which is a different method). A source comment records the decision at each line, so later rounds need not list them again |

## Edits

Commit 417b11e, comments only, so the body text is unchanged:

- `main.tex`: a comment above L124 records the re-read Fail2Drive abstract, and comments above the PCA tag (L298)
  and the Spearman tag (L1207) record round 10 item 4's decision.
- `refs.bib`: recheck comments above `holm1979simple` (OpenAlex closed) and `davison1997bootstrap` (Crossref
  ch. 5 record, the p. 191 preview).
- `mock-paper-neurips.pdf`: rebuilt.

## Open items for round 12

1. **Holm's step levels** (L1328-1335) need JSTOR 4615733 through an institution.
2. **Davison and Hinkley's own definition** of the basic interval, probably §2.4 or §5.2, is unverified. It needs
   the book or Cambridge Core access.
3. Carried over: the Efron 1987 JASA text and Cochran 1977 (finite-population factor, L1159 area), neither retried;
   replay route-list provenance (R8 item 1, needs Savio).
4. The L111 sentence "One way to get such groups" stays uncited by r14's choice. `roboart2025` remains the candidate
   if a source is ever wanted.

## Commands

```bash
git log --oneline -15 -- docs/mock-paper/neurips/
git log --graph --oneline -12; git log -1 --format=%P 81f4362          # parent 1c6d771
git log --oneline 1c6d771..HEAD -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
git diff -U1 1c6d771 HEAD -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
cat research/findings.md results/h21/cite-audit-neurips-20261210-r10.md results/h21/cite-verify/ledger.md
grep -n -i -E 'spearman|pearson|hotelling|jolliffe|principal|pca' docs/paper/refs.bib docs/paper/*.tex
grep -n ... results/h21/rank-transfer-why/report.md; sed -n 11,17p results/h21/pool-size/report.md
grep -n -E '0\.150|0\.0625' results/h21/chance-floor/report.md
curl -s -A 'cite-check/1.0 (generic)' "https://export.arxiv.org/api/query?id_list=2604.08535"   # first try empty, retry timed out
curl -s -A 'cite-check/1.0 (generic)' https://arxiv.org/abs/2604.08535v1                         # 200, citation_abstract
curl -s "https://api.openalex.org/works/doi:10.1017/CBO9780511802843?select=id,title,open_access,locations"
curl -s "https://api.openalex.org/works/W2121044470?select=id,title,open_access,locations"
curl -s https://api.crossref.org/works/10.1017/CBO9780511802843.006   # and .007
curl -sL -A 'Mozilla/5.0' https://doi.org/10.1017/CBO9780511802843.006
curl -s -A 'Mozilla/5.0' "https://static.cambridge.org/content/id/urn%3Acambridge.org%3Aid%3Abook%3A9780511802843/resource/name/firstPage-9780511802843c5_p191-255_CBO.jpg"
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir "$TMPDIR/np" --keep-logs
grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg; grep -c -i overfull $TMPDIR/np/main.log
pdfinfo $TMPDIR/np/main.pdf; pdftotext $TMPDIR/np/main.pdf $TMPDIR/np/main.txt; grep -c '\[?\]' $TMPDIR/np/main.txt
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
