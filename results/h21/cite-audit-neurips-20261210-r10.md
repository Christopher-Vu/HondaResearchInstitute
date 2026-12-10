# Citation audit round 10: NeurIPS mock paper, review-13/14 text, 2026-12-10

Scope: every change to `docs/mock-paper/neurips/main.tex` since round 9 (81d473d), up to e256914 (review r14 on
main): ad945fc, 6c3312a, ba9eaa4 (review r13), 04d305b, e256914 (review r14). Rounds 1-9 settled entries were not
re-read except where Task 2 chose them. This round restarts a worker that stopped before committing. Its diff
(`briefs/C6-partial.patch`) was used only as a lead. Every URL it cited was fetched again before use.
Line numbers refer to main.tex after this round's commit 81f4362.

## Summary

- **One factual error corrected.** At L1325, r13 wrote that TF++'s training data "is private". The data is public.
  The carla_garage README says "We released the dataset we used to train the released model" under CC BY 4.0.
  Its `tools/download_data.sh` downloads one tar per scenario from S3, and two of those tars answered HTTP 200
  (5.9 GB and 11.5 GB). The checkpoint this project drives (`huggingface.co/SimonGer/TFv5`, `all_towns`) "re-uploads
  the pretrained checkpoints originally released by the CARLA Garage project". The sentence now reads "the replay
  is not TF++'s own training data, which is public". The design is unchanged: the replay is still newly
  collected driving (`assemble.py:13-14`). The pre-registration (`docs/prereg-closed-loop.md:53-54`) has the same
  wrong word, so the reason the replay was chosen rested on a false belief. This is for Chris and Jerry; see Open items.
- **Round 9 item 4 is done, and it adds no body line.** At L632 each interval now has its own source: "bias-corrected
  [Efron 1987] and basic intervals [Davison and Hinkley 1997]". This also fixes a small wording error. r13 called both
  intervals "bias-corrected", but only BCa is. The paragraph still has 3 lines, and References still starts on page 9.
- **Fail2Drive is now in the IROS proceedings.** Crossref gives 10.1109/IROS61738.2026.11777025, pp. 11377-11384. I added the
  pages and the DOI to the bib and removed "To appear".
- **Task 2:** of the 16 keys cited in Sections 3-4 and the appendices, 7 had only third-party, abstract-only or partial
  evidence. I closed three with a fetched primary record: Fail2Drive's venue, CARLA and SimLingo. I strengthened one
  without closing it: the basic interval in Davison and Hinkley. One stays open: Holm's step levels.
- **Task 3 (completeness):** three claims are newly listed as uncited: Spearman (L1206, new in r14), principal
  components (L296) and the r14 sentence "One way to get such groups" (L111). None was edited.
- Build, measured: tectonic exit 0, 21 pages, References on page 9, 0 "undefined" in `main.log`, no warnings in
  `main.blg`, 0 overfull boxes, 0 `[?]` in `pdftotext`. The 24 underfull warnings are the same as the baseline build,
  one line later. Citations: 38 distinct keys, 38 bib entries, 0 missing, 0 uncited.

## Task 1: text changed since round 9

| Line | Text | Outside work | Citation | Verdict |
|---|---|---|---|---|
| 109-111 | "One way to get such groups is to write a list of candidate factors and measure how much the policy degrades along each" | a practice (factor lists) | none (r14 fix (b) removed "The usual way" on purpose) | **Uncited by design** (header rule L15-16). The hedge "One way" makes no claim about the field. If a source is wanted, `roboart2025` fits: its abstract (verified R9) describes "discovering vulnerabilities of a policy with respect to environmental factors, and predicting the corresponding performance degradation". It is already in refs.bib. I did not edit the line. |
| 121-123 | "Fail2Drive suits this, because each of its unseen scenarios comes with a twin route in the training distribution" | Fail2Drive | `gerstenecker2026fail2drive` | **Supported.** arXiv 2604.08535v1 abstract (fetched): "200 routes and 17 new scenario classes"; "Each shifted route is matched with an in-distribution counterpart". The tag at L121 ("100 route pairs and 17 unseen scenarios") matches. |
| 133 | "We report such a test, though its chance reference came after the read" | none | none | internal |
| 311 | try count 273 | none | none | internal |
| 573-575 | random subsets of 34, 50, 67 pairs | none | none | internal |
| 617-620 | rank-transfer summary | none | none | internal (Spearman is in the appendix; see Task 3) |
| 627-633 | "percentile interval [Efron and Tibshirani] ... a reading from bias-corrected [Efron 1987] and basic intervals [Davison and Hinkley 1997]" | percentile, BCa, basic | `efron1993introduction` L629; **`efron1987better` L632; `davison1997bootstrap` L632** | **Edited (round 9 item 4).** r13 (ad945fc) moved the joint citation from "a bias-corrected reading" to "bias-corrected intervals". That was right: the cited works define intervals, not this project's reading. But it called the basic interval bias-corrected, and only BCa is. Now each source sits on its own interval. Tested before the edit: the PDF text of the paragraph stays at 3 lines, the line count per page for pages 1-10 is unchanged, and References stays on page 9. |
| 701 | "Lane P uses PlanT 2.0" | PlanT 2.0 | `gerstenecker2025plant2` | supported (R3; arXiv abstract refetched: "object-centric planning transformer") |
| 1191-1196 | 30- and 70-pair coverage follow-up | none | none | internal |
| 1198-1216 | rank transfer (appendix) | Spearman correlation | none | **uncited**, see Task 3 |
| 1315-1321 | "Holm's first step tests it at 0.025 ... the 0.05 ... is the level of the second step" | Holm's step levels | `holm1979simple` L1315 | **Partly supported.** The abstract (OpenAlex, fetched) says "rejected one at a time until no further rejections can be done". The step levels α/k and α/(k-1) are not in the abstract, and the paper was not read (Task 2). The numbers agree with `holm.json`. |
| 1325 | "In Lane T the replay ~~cannot be TF++'s own training data, which is private~~ **is not TF++'s own training data, which is public**" | TF++ training data | none (TF++ cited L245) | **Was wrong. Corrected.** Evidence: carla_garage README L149-153 (fetched): "We released the dataset we used to train the released model. ... licensed under CC BY 4.0", together with `tools/download_data.sh` (fetched), S3 HEAD 200 for `garage_2/dataset/Accident.tar` (5,947,402,240 bytes) and `noScenarios.tar` (11,520,819,200 bytes), and the TFv5 model card (fetched; public, not gated; `all_towns/` and `town13_withheld/`). Caveat from the same README: the data was "generated with a slightly older version of PDM-Lite than we have in the repository". |
| 1326-1330 | "Lane P's replay is a sample of PlanT's released training set" | PlanT 2.0 dataset | none (PlanT 2.0 cited L701) | **Supported.** plant2 README (fetched): "The dataset used in the paper is available on Hugging Face"; the HF API reports `SimonGer/PlanT2_Dataset` private false, gated false. |
| 1360-1363 | caption-row intervals leave out rerun variance | none | none | internal |
| 1396-1398 | percentile lower end at 30 to 70 pairs | none | none | internal |

## Task 2: citations in Sections 3-4 and the appendices

Status before this round, and what changed. "Primary" means a fetched record from the publisher, the proceedings,
Crossref, the arXiv full text, or an arXiv abstract that states the claim.

| Key (lines) | Claim | Status after R1-R9 | This round | Status now |
|---|---|---|---|---|
| `gerstenecker2026fail2drive` (217) | twin on the same road, one change; 100 pairs, 17 types | claim primary (R2, PDF pp. 3-4); **venue third-party** (upstream audit, README) | Crossref record for IROS 2026; bib pages and DOI added | **primary** |
| `carla2017` (220) | CARLA simulator | **third-party** (upstream audit; "our fact") | PMLR page: title, five authors, pp. 1-16, abstract | **primary** |
| `Renz2025cvpr` (233) | SimLingo, a VLA driving model | **third-party + arXiv spot check** (audit, TRACKA) | CVF open-access page: CVPR 2025, pp. 11993-12003, abstract "based on a vision language model" with "language-action alignment" | **primary** |
| `jaeger2023hidden` (245) | TF++, camera and LiDAR | primary (R3, ICCV PDF) | training-data claim checked (Task 1) | primary |
| `zimmerlin2024hidden` (245) | LB2 version of TF++ | primary for content (R2, arXiv p. 2); cited as preprint (R6) | none | unchanged |
| `hu2023uniad` (255) | perception, prediction and planning in one network | primary (Crossref + arXiv abstract, ledger) | none | unchanged |
| `ward1963hierarchical` (297) | "a Ward hierarchical clustering" | **name only** (abstract; Crossref) | full text not reachable: OpenAlex `oa_status: closed` | unchanged; the claim is only the name, which the title and abstract support |
| `swann2026sparse` (368) | B7-pool after Dr. VLA | primary (TRACKA, PDF) | none | unchanged |
| `jaccard1912distribution` (377) | intersection over union | primary (R7 p. 39; R9 1901 origin) | none | unchanged |
| `efron1979bootstrap` (386) | the bootstrap | abstract (OpenAlex) | Project Euclid PDF (OpenAlex `bronze` OA) returned an Incapsula bot page | unchanged; the abstract supports the name |
| `field2007bootstrapping` (386) | cluster bootstrap | primary (Crossref + abstract, R6) | none | unchanged |
| `efron1993introduction` (629, 1170) | percentile interval | Crossref chapter record "Confidence intervals based on bootstrap percentiles" (R6); text not read | not retried | unchanged |
| `efron1987better` (632, 1177) | BCa | abstract + Hall 1988 + zbMATH (R8-R9) | not retried (task rule) | unchanged |
| `davison1997bootstrap` (632, 1178) | basic interval | **third-party** (R `boot.ci` help, R6) | Library of Congress TOC (publisher data): ch. 2 "The basic bootstraps", ch. 5 "Confidence intervals". CRAN `boot` DESCRIPTION: "Functions and datasets for bootstrapping from the book". `boot.ci.Rd` names "the basic bootstrap interval" and cites "Chapter 5". Google Books API 429 again | **strengthened, not closed.** The name now rests on the book's own companion package and its table of contents, not on the book's text |
| `holm1979simple` (749, 1315) | Holm's step-down, step levels | **abstract only**; issue number from Wikipedia | zbmath.org 403; api.zbmath.org unreachable; JSTOR DOI 10.2307/4615733 not in Crossref (404). OpenAlex lists a copy at `www.ime.usp.br/~abe/lista/...pdf`. I did not use it, because it is not an authorised host (same rule as R9 for Cochran) | **open** |
| `jia2024bench2drive` (817) | Bench2Drive subset | Section 5, out of scope (R1, R8) | none | unchanged |

The five weakest were Fail2Drive's venue, CARLA, SimLingo, Davison and Hinkley, and Holm. Three are now closed, one is
strengthened, and one is open.

## Task 3: completeness pass (claims about other work with no citation)

I searched the body and appendices (L103-1440, comment lines excluded) for named methods, datasets, simulators and
statistics. Items that rounds 1-9 already settled are not repeated here: winner's curse (general term), Claude Opus 5.5
(named, and the checklist says it is not cited), the one-sided paired test, power checks, and Town12 (a CARLA map;
CARLA is cited at L220).

| Line | Claim | Status | Candidate source (verified metadata) |
|---|---|---|---|
| 1206 | "Spearman 0.21, [-0.25, 0.59]" (r14, rank transfer) | **uncited** | Spearman (1904), "The Proof and Measurement of Association between Two Things", Am. J. Psychol. 15(1), from p. 72, DOI 10.2307/1412159 (https://api.crossref.org/works/10.2307/1412159). Not added: the paragraph is r14's newest text, and the header rule (L15-16) limits citations to those in docs/paper. A named standard statistic needs no citation for the paper to be correct. |
| 296 | "keeps 32 principal components" | **uncited** (no earlier round listed it) | none fetched. This is a standard method used as a step, like the bootstrap's percentile. It is listed, not cited. |
| 109-111 | "write a list of candidate factors and measure how much the policy degrades along each" | **uncited** (r14's choice) | `roboart2025` (already in refs.bib, verified R9) if r14 wants a source |
| 1159 | finite-population factor | uncited (R9; Cochran not retried) | none |
| 1325 | TF++ training data is public | uncited in the text; source in the L1324 comment | carla_garage README (not a bib entry) |

## Edits

`docs/mock-paper/neurips/main.tex` (commit 81f4362). There are two body lines and two new comment lines:

- **L631 (new comment line)**: `% cite audit r10 (round 9 item 4): each interval gets its own source; ...`
- **L632**: `bias-corrected intervals~\citep{efron1987better,davison1997bootstrap}, which had put it below` became
  `bias-corrected~\citep{efron1987better} and basic intervals~\citep{davison1997bootstrap}, which had put it below`
- **L1324 (new comment line)**: `% cite audit r10: "private" withdrawn; ...` (with the source URLs)
- **L1325**: `In Lane T the replay cannot be TF++'s own training data, which is private. It` became
  `In Lane T the replay is not TF++'s own training data, which is public. It`

`docs/mock-paper/neurips/refs.bib` (same commit): `gerstenecker2026fail2drive` gained `pages = {11377--11384}` and
`doi = {10.1109/IROS61738.2026.11777025}`, and its note lost "To appear". Source comments were added above
`gerstenecker2026fail2drive`, `Renz2025cvpr`, `jaeger2023hidden`, `carla2017`, `gerstenecker2025plant2`,
`holm1979simple` and `davison1997bootstrap`. No comment was deleted.

`docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt.

`results/h21/cite-verify/ledger.md` (commit d85f577): a round-10 section was appended, and nothing was deleted.

The partial patch's comment for `efron1993introduction` (Springer bot check) was not carried over, because I did not
fetch that page this round.

## Open items

1. **The pre-registration says the TF++ training set is private (`docs/prereg-closed-loop.md:53-54`), and it is
   public.** The paper's text is now correct. The plan's stated reason for Lane T's replay rests on a false belief.
   That belongs in `docs/WHAT_BROKE.md` and possibly in `CONFLICTS.md`, but both are outside this round's scope
   (`docs/mock-paper/neurips/` only), so the orchestrator should decide. Whether replaying the released data would
   have changed Lane T's result is not known.
2. **Holm's step levels** (L1315-1321) are still unread in the primary text. This needs JSTOR 4615733 through an
   institution.
3. **Davison and Hinkley's own wording** for the basic interval is still unread. It is probably Section 5.2, but
   that guess is unverified. This needs the book or Cambridge Core access.
4. Spearman (L1206) and principal components (L296) are uncited. The candidate for Spearman is above. Whether to add it
   is r14's choice under the header rule.
5. Carried over: Efron 1987 JASA text and Cochran 1977 (not retried, per the task); replay route-list provenance (R8
   item 1, needs Savio).

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
cat research/findings.md results/h21/cite-audit-neurips-20261209-r9.md results/h21/cite-verify/ledger.md
cat /Users/yanzihao/autoresearch-local/briefs/C6-partial.patch
git log --oneline 81d473d..HEAD -- docs/mock-paper/neurips/
git diff -U0 81d473d HEAD -- docs/mock-paper/neurips/main.tex | grep -v '^[-+]%' | grep '^[-+@]'
grep -n -o '\\cite[pt]\?{[^}]*}' docs/mock-paper/neurips/main.tex
curl -s https://raw.githubusercontent.com/autonomousvision/carla_garage/master/README.md
curl -s https://raw.githubusercontent.com/autonomousvision/carla_garage/master/tools/download_data.sh
curl -s -I https://s3.eu-central-1.amazonaws.com/avg-projects-2/garage_2/dataset/{Accident,noScenarios}.tar
curl -s -I https://s3.eu-central-1.amazonaws.com/avg-projects-2/garage_2/models/pretrained_models.zip
curl -s https://huggingface.co/SimonGer/TFv5/raw/main/README.md; curl -s https://huggingface.co/api/models/SimonGer/TFv5
curl -s https://raw.githubusercontent.com/autonomousvision/plant2/main/README.md
curl -s https://huggingface.co/api/datasets/SimonGer/PlanT2_Dataset
curl -s https://raw.githubusercontent.com/autonomousvision/fail2drive/main/README.md
curl -s "https://export.arxiv.org/api/query?id_list=2604.08535,2503.09594,2511.07292&max_results=3"
curl -s "https://api.crossref.org/works?query.bibliographic=Fail2Drive+Benchmarking+Closed-Loop+Driving+Generalization&rows=3"
curl -s https://api.crossref.org/works/10.1109/iros61738.2026.11777025
curl -s -A 'Mozilla/5.0' https://proceedings.mlr.press/v78/dosovitskiy17a.html
curl -s -A 'Mozilla/5.0' https://openaccess.thecvf.com/content/CVPR2025/html/Renz_SimLingo_Vision-Only_Closed-Loop_Autonomous_Driving_with_Language-Action_Alignment_CVPR_2025_paper.html
for w in W2121044470 W2016381774 W2117897510 W4298872162; do curl -s "https://api.openalex.org/works/$w?select=id,title,open_access,locations"; done
curl -s "https://api.openalex.org/works/W2121044470?select=biblio,primary_location,ids,abstract_inverted_index"
curl -s https://api.crossref.org/works/10.2307/4615733                 # 404
curl -s "https://api.zbmath.org/v1/document/_search?search_string=an%3A0402.62058"   # no response
curl -s -A 'Mozilla/5.0' "https://zbmath.org/?q=an%3A0402.62058"       # 403
curl -sL http://catdir.loc.gov/catdir/toc/cam027/96030064.html; curl -sL http://catdir.loc.gov/catdir/description/cam027/96030064.html
curl -s https://raw.githubusercontent.com/cran/boot/master/DESCRIPTION; curl -s https://raw.githubusercontent.com/cran/boot/master/man/boot.ci.Rd
curl -s "https://www.googleapis.com/books/v1/volumes?q=isbn:0521573912"   # 429
curl -sL -A 'Mozilla/5.0' "https://projecteuclid.org/.../10.1214/aos/1176344552.pdf"   # Incapsula bot page
curl -s https://api.crossref.org/works/10.2307/1412159
# baseline and trial builds (trial file deleted after the check)
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np0 --keep-logs
tectonic -X compile main-try.tex --outdir $TMPDIR/np1; pdftotext -layout ...   # lines per page 1-10 equal; References p. 9
# final build
tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg; grep -c -i overfull $TMPDIR/np/main.log
pdfinfo $TMPDIR/np/main.pdf; pdftotext $TMPDIR/np/main.pdf $TMPDIR/np/main.txt; grep -c '\[?\]' $TMPDIR/np/main.txt
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
python -m pytest -q
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
