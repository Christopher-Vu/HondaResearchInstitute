# Citation audit round 19: NeurIPS mock paper, 2026-12-13

Scope: the mock-paper edits from the r18 report commit (e1fe43c) to origin/main (20d1acd): review r24's 6be722b,
a463da3 and 1346f7e, merged in 20d1acd. Also r18's still-open items, a claims-to-sources sweep of the sections r18
did not sweep, the metadata of bib entries changed since r18, and the build.

Two sessions did this round. The first (`lw/20261213-214312-5697`) committed the skeleton (c6bdad9) and hit the
usage limit. The second (`lw/20261214-020418-27051`) merged it and did the rest. origin/main has moved to 725c6c9
since 20d1acd, but `git log 20d1acd..origin/main -- docs/mock-paper/ docs/paper/` is empty, so the paper is the
same. **Line numbers refer to `main.tex` at origin/main** (identical to 20d1acd) unless marked "new", which means this
round's last commit.

Status: done.

## Summary

- **r24 added or removed no `\citep`/`\citet` and changed no bib entry** (Task 1). It changed 8 printed passages; 4
  name an outside method (the pair bootstrap twice, BCa, BCa and basic), each through a citation already there, and
  all 4 hold against the reports they summarise. The merge 20d1acd kept every line of both r18's and r24's edits, and
  the committed PDF matches a fresh build of the merged source on all 23 pages (Task 5).
- **r18's Tipping and Bishop item is closed** (Task 2). The 1998 technical report NCRG/97/003 was reached through the
  Internet Archive, and j143's M-step matches its eqs. (14), (15) and (22)-(24). Holm, Efron 1987 and Davison stay
  **unreachable, keep hedged** and were not retried.
- **The claims sweep of the sections r18 did not read found 0 overstatements** (Task 3): the abstract, Sections 4 and
  6, Appendices A-H outside the H27 interval paragraphs, and the checklist. 14 lines say something about an outside
  work or name an outside method. All hold. Two were checked against a live source for the first time: "PlanT's
  released training set" (the PlanT 2.0 README) and the checklist's four recorded licences (GitHub and Hugging Face).
  One understatement is noted and not changed: Bench2Drive's README puts "all assets and code", not only its training
  data, under CC BY-NC-ND. The printed text is unchanged; two evidence comments were added (44e442d).
- **Metadata:** no bib entry is new or edited since r18 (Task 4).
- **Build:** 23 pages, 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, 4 underfull boxes (r18:
  5). The body ends on page 9 and References start on page 9, as in r18. No page changed in this round; against r18's
  PDF, r24 changed pages 4, 7 and 12-21.

**Counts.** `main.tex` still has 39 citation commands, 46 uses and 38 keys, and every bib entry is cited.
- Citation uses added or reworded since r18: 0. Uncited attributions checked: 4 in r24's passages (Task 1) and 14 lines
  in the newly swept sections (Task 3). Wrong: 0. Fixed in print: 0. Evidence comments added: 2.
- Open items closed with a quoted primary source: 1 (Tipping and Bishop).
- Unverified: 6 uses still rest on secondary sources (Holm ×2, Efron 1987 ×2, Davison and Hinkley ×2); Tipping and
  Bishop's journal version (the report was read, not the typeset article); UniAD's and CARLA's licences (not looked up).

## Task 1: r24's edits

`git diff e1fe43c origin/main -- docs/mock-paper/neurips/`. The `refs.bib` diff is empty. No printed line with
`\cite` was added or removed (0 of the changed non-comment lines contain `\cite`), so `main.tex` still has 39
citation commands, 46 uses and 38 keys, and every one of the 38 bib entries is cited. r24 changed 8 printed passages.
Each is listed below. Only four name an outside method, and each uses a citation that was already there.

| Line | Commit | Passage | Outside attribution | Evidence | Verdict |
|---|---|---|---|---|---|
| 357 | 6be722b, a463da3 | "running count reached at least 311 by 2026-12-13" | none | `VARIANTS.md:2844` on origin/main: "310 + 1 = 311 methods tried by this worker's count" | not an attribution |
| 680-685 | 6be722b | "A post hoc rescore of every two-seed subset finds m23's rise comes with seed 29 ... by paired intervals that exclude 0" | "paired intervals": the pair bootstrap, cited at L436 (`efron1979bootstrap`, `field2007bootstrapping`) | `results/h21/h27-seed-pairs/report.md:43-44`: "the 2.5th to 97.5th percentile over 2,000 pair-bootstrap draws"; :75: "Draw b gives both pools the same pair counts, so each cell is the per-draw difference"; :12-13: "Both paired differences against 27 + 28 have intervals wholly above 0: +1.52 [+0.31, +2.24] and +1.39 [+0.38, +1.78]"; :19: "shows no seed-29 rise: +0.19 [−0.20, +0.42] and −0.06 [−0.38, +0.30]" | **holds**. Same interval and same citations as the rest of the paper |
| 957 | 6be722b | `\raggedbottom` | none | layout only | not an attribution |
| 1221-1226 | 6be722b, 1346f7e | "puts the larger share of m23's rise on adding seed 29 ... it could not tell the seed from the pool size" | none | `results/h27/fixed-units/report.md` (the tag above it) | not an attribution |
| 1229-1244 | 6be722b, 1346f7e | seed-pairs paragraph: "paired differences have intervals above 0"; "m40, the infraction log and behaviour show no seed-29 rise with an interval above 0"; "seed 28's A5000 GPUs"; "the intervals hold groups fixed and lean low" | the pair bootstrap again (L436); the GPU name is hardware and needs no citation | report :14-15 ("A third seed adds nothing clear once seed 29 is in the pool. Three seeds minus 27 + 29 is −0.01 [−0.62, +0.63], and three seeds minus 28 + 29 is +0.11 [−0.17, +0.48]"); :116 ("no difference against 27 + 28 is wholly above 0"); :118 ("Seed 28 drove on A5000 GPUs"); :111-112 ("The three two-seed floors are 0.098, 0.099 and 0.101"); :122-124 ("m23 ranges from 1.27 to 2.79 ... 2.00, 1.64 and 1.86 ... Those are dev seeds, so the comparison is loose"); :132-133 ("Axes are fixed inside the bootstrap ... every bootstrap median is below its point") | **holds**. Concern 161 (seed 29's GPU type: report :118 says A40, the H27 protocol amendment at `protocol.md:126-134` says A5000) does not reach the printed sentence, which names seed 28 only |
| 1368-1369 | 1346f7e | "every BCa upper end rested on fewer than 10 of the 2,000 draws" | BCa, cited two lines above (L1366, `efron1987better`) | `results/h21/bca-floor/report.md:27-28`: "Every BCa upper end is flagged unstable. Its level is between 0.9990 and 1.0000, so it rests on fewer than 10 of the 2,000 draws" | **holds**. That BCa is Efron 1987's interval rests on its abstract and on Efron and Narasimhan 2020, as in r18 (primary text unreachable) |
| 1378-1379 | 1346f7e | "So at 50 pairs both corrections overcorrect for m23" | BCa and basic, cited at L1366-1367 | `results/h21/interval-calibration/report.md:138-139`: "Whether m23's overcorrection holds at 100 pairs is **not tested**" | **holds** |
| 1484-1486 | 1346f7e | "m23 is near 1 on every single seed, fresh seeds 27 and 28 included (0.93 and 1.32)" | none | `results/h21/per-seed-floor/report.md` (the tag above it) | not an attribution |

**The merge kept both rounds' edits.** 20d1acd's first parent (4943036) carries r18, and its second (de9cb7b) carries
r24; their merge base is f482bef. `git show --remerge-diff 20d1acd` reports no conflict in `main.tex` or `refs.bib`,
only in the binary PDF. Checked line by line: all 36 lines that r18 added to `main.tex` and `refs.bib` (against
f482bef) are in 20d1acd, and none of the 13 lines it removed are; all 43 lines that r24 added are in 20d1acd, and none
of the 14 it removed are. The nearest pair of edits is r18's BCa fix at L1333 and r24's "every BCa upper end" at L1368,
35 lines apart; both are present. The merged PDF (blob 7af6fa5) is neither parent's PDF but a rebuild made at
21:42 PT, and its text has both rounds' phrases: r18's "pruned its decoder", "Gupta et al. [2026]", "bias-corrected
and accelerated (BCa)" (across a line break) and the new slice-discovery sentence; r24's "every BCa", "So at 50
pairs", "fresh seeds 27 and 28" and "at least 311". Task 5 checks that this PDF matches a fresh build of the source.

## Task 2: r18's open items

| Item | Where we tried (2026-12-14) | Source text | Result |
|---|---|---|---|
| **Tipping and Bishop's mixture paper against j143's M-step** | Semantic Scholar `paper/DOI:10.1162/089976699300016728`: `openAccessPdf.status` "CLOSED". OpenAlex: `is_oa` false, `any_repository_has_fulltext` false; it lists an Aston record whose page (`publications.aston.ac.uk/id/eprint/1189/`) did not answer. One web search gave the technical report's number, NCRG/97/003. The Internet Archive's Wayback API had `www.ncrg.aston.ac.uk/Papers/postscript/NCRG_97_003.ps.Z` from 2003-01-27: `http://web.archive.org/web/20030127173715id_/http://www.ncrg.aston.ac.uk:80/Papers/postscript/NCRG_97_003.ps.Z` (917,259 bytes; dvips PostScript). This laptop has no Ghostscript, so the text was taken from the PostScript strings with a 15-line script | Title page: "Technical Report NCRG/97/003 July 11, 1998 To appear in Neural Computation". Section 4: "the axes W_i and the noise variance σ_i² are determined from the local responsibility-weighted covariance matrix: S_i = 1/(π̃_i N) Σ_n R_ni (t_n − μ̃_i)(t_n − μ̃_i)^T; (24) by standard eigen-decomposition in exactly the same manner as for a single PPCA model". Eq. (22): π̃_i = (1/N) Σ_n R_ni. Eq. (23): μ̃_i = Σ_n R_ni t_n / Σ_n R_ni. Eq. (14): "W = U_q(Λ_q − σ²I)^{1/2} R", and the global maximum "occurs when U_q comprises the principal eigenvectors of S". Eq. (15): "σ²_ML = 1/(d − q) Σ_{j=q+1}^d λ_j ... the average variance 'lost' per discarded dimension" | **Closed: j143's M-step matches the paper.** In `src/discovery/j143_mppca.py`, `m_step` (:58-68) sets the weights to `mass / len(x)` (eq. 22) and the means to the responsibility-weighted mean (eq. 23), and divides each scatter by `mass[i]` = Σ_n R_ni = π̃_i N (eq. 24). `ppca_from_scatter` (:46-56) takes σ² as the mean of the d − q smallest eigenvalues (eq. 15). `joint_log` (:71-74) uses U diag(top) Uᵀ + σ²(I − UUᵀ), which equals WWᵀ + σ²I for W = U(top − σ²)^{1/2}: eq. (14) with R = I. Two guards are not in the paper: σ² ≥ 1e-6, and each kept eigenvalue ≥ σ². They act only in degenerate cases. Caveat: this is the July 1998 report, not the typeset journal article (closed access), so equation numbers in print may differ. `main.tex` does not cite the paper. The record is for j143's report (`results/h21/j143/report.md:162` still says "unverified") and its docstring (`j143_mppca.py:9`), which this audit does not edit |
| Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997, primary texts | **not retried**, as the brief says | as r18 Task 2 | **Unreachable, keep hedged** |
| Cochran 1977 | not retried | — | **Open by design** (uncited) |
| `docs/paper/refs.bib`, 11 entries | `git log -1 origin/main -- docs/paper/refs.bib` is still 4126925 (2026-11-20) | — | **Still 11, for Chris.** Not edited |
| j133's "Nickel and Kiela's ranking loss" | `results/h21/j133/report.md:51-52` on origin/main still reads "The loss is Nickel and Kiela's ranking loss" (last commit d0666df) | r17's eq. (5) quote | **Open, for j133's owner.** Suggested words unchanged: "The loss is Nickel and Kiela's softmax over sampled negatives (their eq. 5)" |
| `freeze-rule/report.md:20` wording; the replay route list's provenance; r13 item 4 (Gupta's closed loop) | not web items: one is another report's wording, one needs Savio, one is the owner's decision | — | **Carried over** |
| "places an object in the scene" (r18 wording note) | — | — | **No change**, as in r18 |

Counts: 1 item closed with a quoted primary source (Tipping and Bishop), 3 kept as unreachable without a retry, and 5
carried over because no web source can close them.

## Task 3: claims-to-sources sweep

**Which sections.** r18's sweep took every sentence with a `\citep`/`\citet` (all 46 uses, in every section), plus the
uncited attributions in the Introduction, Related work, Setup, Section 5, the H27 interval paragraphs of Appendix E
(L1285-1336, L1354-1388) and three lines in Appendices F and G. It did not read the uncited prose of the abstract
(L68-110), Section 4 Results (L462-718), Section 6 Discussion (L898-954), Appendices A-D (L955-1196), the rest of
Appendix E (L1197-1284, L1337-1353, L1389-1500), Appendix F (L1501-1619), Appendix G Limitations (L1620-1781),
Appendix H Timeline (L1782-1831) and the checklist (L1832-2052). This round swept those: 1,110 printed lines, searched
for every named benchmark, dataset, model, simulator, licence and statistical method, then read each hit in context.
Most hits name one of our own models or runs (for example "SimLingo's test pool"), which state our measurements, not
what an outside work did. The 14 lines below say something about an outside work or name an outside method.

| Line | Sentence (claim) | Source text | Verdict |
|---|---|---|---|
| 73, 524, 948, 1778 | "Fail2Drive's known failure types"; "Fail2Drive's visible types"; "Known Fail2Drive types stand in for unknown failure groups" | Fail2Drive OA: "17 new scenario classes" (r18) | supported |
| 1201 | "H27 drove all 100 Fail2Drive pairs" | Fail2Drive PDF p. 3: "100 in-distribution/generalization pairs" (r18) | supported |
| 1187 | "Ward cuts of random projections" | `ward1963hierarchical`, cited at L329 (r18) | supported; one citation per method is the paper's rule |
| 1397, 1739 | Spearman correlation; "Jaccard or Dice" | standard statistics; Jaccard is cited at L427 | not an attribution. Spearman and Dice stay uncited, like the other textbook statistics |
| 1572, 1596-1602 | Holm's level over the two lanes | r18 (secondary, Giacalone et al. 2018) | supported, **unreachable primary, keep hedged** |
| 1699 | "(BCa)" | r18 (Efron 1987 abstract, Efron and Narasimhan 2020) | supported, **unreachable primary, keep hedged** |
| 1576-1581 | "The Bench2Drive scenario runner used for TF++ logs a minimum-speed event even when the car is faster than traffic. The factor that Fail2Drive's leaderboard gives that event (Bench2Drive's own scorer gives none) is then above 1" | r15 (quoted in the L1577 comment): Fail2Drive `statistics_manager_local.py:38` "[0.7, 'decreases']"; Bench2Drive 0.0.4 `statistics_manager.py:37` marks the event 'unused'; `adapters/simlingo/sweep_local.py:113-125` | supported (r15, r18) |
| 1612 | "TF++'s own training data, which is public" | r10 (L1611 comment): CARLA Garage README, "We released the dataset we used to train the released model" | supported (r10) |
| 1616-1617 | "Lane P's replay is a sample of PlanT's released training set" | **new, fetched 2026-12-14**: `raw.githubusercontent.com/autonomousvision/plant2/main/README.md`: "The dataset used in the paper is available on Hugging Face: https://huggingface.co/datasets/SimonGer/PlanT2_Dataset"; `docs/prereg-closed-loop.md:53-54`: "Lane P, a seeded sample of the released PlanT 2.0 dataset excluding Town13" | **supported**. Evidence comment added (44e442d) |
| 1714-1716 | "25 scenario-runner classes ... (8 from CARLA's Leaderboard 2.0, 17 from Fail2Drive" | r16 code count (r18) | supported (r16) |
| 2000 | "Every benchmark, simulator and driving model is cited" | Fail2Drive, CARLA, Bench2Drive, SimLingo, TF++, UniAD and PlanT 2.0 each have a bib key that `main.tex` cites (`gerstenecker2026fail2drive`, `carla2017`, `jia2024bench2drive`, `Renz2025cvpr`, `jaeger2023hidden`/`zimmerlin2024hidden`, `hu2023uniad`, `gerstenecker2025plant2`) | supported |
| 2002-2008 | "The project records Fail2Drive as MIT ..., SimLingo's code as Apache-2.0 and its dataset under a Wayve non-commercial licence, and Bench2Drive's training data as CC BY-NC-ND ... It names no licence for CARLA, TF++ ..., UniAD or PlanT 2.0" | The sentence reports the project's files, and those files say this (L1998-1999 comments). **Live check, 2026-12-14** (one request each): `api.github.com/repos/<repo>` license field: autonomousvision/fail2drive "MIT"; RenzKa/simlingo "Apache-2.0"; autonomousvision/plant2 "MIT"; Thinklab-SJTU/Bench2Drive "NOASSERTION", and its README: "All assets and code are under the [CC-BY-NC-ND](./LICENSE) unless specified otherwise". `huggingface.co/datasets/RenzKa/simlingo/raw/main/LICENSE`, first line: "SimLingo Dataset Licence Agreement for Non-Commercial Use (January 2025)", made available "by Wayve Technologies Ltd" | **supported**; every recorded licence matches its live source. Two notes, no printed change: Bench2Drive's licence covers its code and assets, not only its training data, so the recorded scope is narrower than the source; and PlanT 2.0's code is MIT, which the project files do not record. Both are recorded in a comment (44e442d). If the checklist is revised, a fuller sentence is "Bench2Drive's assets and code as CC BY-NC-ND, and PlanT 2.0's code as MIT", with the README and GitHub as sources. UniAD's and CARLA's licences were not looked up (UniAD files are out of bounds for this audit) |
| 2044 | "The caption row uses Claude Opus 5.5" | our own setup | not an attribution |

**Result: 0 overstatements in the swept sections, so `main.tex`'s printed text is unchanged.** Two claims were checked
against a live source for the first time (PlanT's released dataset; the four recorded licences), and both hold. The
only gap found is an understatement in the checklist (Bench2Drive's licence scope), noted above and left to the
owner because the sentence correctly reports what the project files say.

## Task 4: metadata of new or edited bib entries

None to check. `git diff e1fe43c origin/main -- docs/mock-paper/neurips/refs.bib` is empty (r24 changed no entry), and
this round changed no entry. The only entry edited since r17, `gupta2025caption`, was checked against Crossref in
r18. `docs/paper/refs.bib` is unchanged since 4126925, so r18's 11 problems stand (for Chris).

## Task 5: build

`tectonic -X compile main.tex --keep-logs`, run twice: on origin/main's `main.tex` (identical to this branch before
44e442d) and after 44e442d's two comments.

| | this branch (after 44e442d) | origin/main | r18's PDF (4943036) |
|---|---|---|---|
| pages | 23 | 23 | 23 |
| undefined references (`main.log`) | 0 | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 | 0 |
| `[?]` in the text | 0 | 0 | 0 |
| overfull boxes | 0 | 0 | 0 |
| underfull boxes | 4 | 4 | 5 |
| body ends (Section 6, "Proxy and simulator" item) | page 9, non-empty line 38 | same | same |
| References start | page 9, non-empty line 40 | same | same |

The 4 underfull boxes are the paragraph at L1024-1034 (three) and L397-400 (one). r18's fifth, a `\vbox` while the
output routine was active, went away with r24's `\raggedbottom` (L957).

**Pages changed.** The two comments change no text: the fresh build's `pdftotext -layout` output is identical to that
of the committed `mock-paper-neurips.pdf` (the 20d1acd merge's rebuild) on all 23 pages, so the merged PDF matches its
source, which closes the check left open in Task 1. The PDF was therefore not copied again, as in r18 (a byte-level
rebuild would only change the timestamps and add a binary diff to merge). Against r18's own PDF (4943036), r24's edits
changed pages 4, 7 and 12-21.

## Still open

- Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997: **unreachable, keep hedged.** Not retried. A person with
  JSTOR or library access closes these.
- Tipping and Bishop: closed against the 1998 technical report (Task 2). The typeset journal version stays closed
  access, so equation numbers in print were not checked. j143's report (`results/h21/j143/report.md:162`) and
  docstring (`src/discovery/j143_mppca.py:9`) still say the citation is unverified; their owner can now cite this
  report.
- j133's "Nickel and Kiela's ranking loss": for j133's owner (Task 2).
- `docs/paper/refs.bib`: 11 entries, for Chris (r18 Task 4).
- Checklist licence sentence (L2002-2008): optional fuller wording in Task 3, for the paper's owner.
- Cochran 1977: uncited by design.
- Carried over: `freeze-rule/report.md:20` wording; the replay route list's provenance (needs Savio); r13 item 4.
- Concern 161 (seed 29's GPU type, A40 in the seed-pairs report against A5000 in the H27 protocol amendment) does not
  reach the printed text (Task 1), but the two records disagree.

## Commands

First session (`lw/20261213-214312-5697`): skeleton only (c6bdad9). Second session, `S=/tmp/claude-501/r19`:

```bash
UA='cite-check/1.0 (generic)'
git merge origin/lw/20261213-214312-5697
git diff e1fe43c origin/main -- docs/mock-paper/neurips/                           # Task 1
git show --remerge-diff 20d1acd -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
git log 20d1acd..origin/main -- docs/mock-paper/ docs/paper/                       # empty
# Task 2, one request each
curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1162/089976699300016728?fields=title,year,openAccessPdf,externalIds"   # CLOSED
curl -s -A "$UA" "https://api.openalex.org/works/doi:10.1162/089976699300016728?select=title,open_access,best_oa_location,locations"   # not OA
curl -s -A "$UA" "https://archive.org/advancedsearch.php?q=title:(mixtures probabilistic principal component)&..."   # 0 hits
curl -s -L -A "$UA" https://publications.aston.ac.uk/id/eprint/1189/                # no answer (000)
# web search (1 query): NCRG/97/003
curl -s -A "$UA" "https://archive.org/wayback/available?url=www.ncrg.aston.ac.uk/Papers/postscript/NCRG_97_003.ps.Z"
curl -s -L -A "$UA" -o $S/mppca/NCRG_97_003.ps.Z "http://web.archive.org/web/20030127173715id_/http://www.ncrg.aston.ac.uk:80/Papers/postscript/NCRG_97_003.ps.Z"
gzip -dc < NCRG_97_003.ps.Z > mppca.ps; python -I $S/pstext.py mppca.ps > mppca.txt   # strings of the dvips output
grep -o '3.2.2.\{700\}' mppca.txt; grep -n -i 'responsib\|M-step\|Appendix' mppca.txt
grep -n 'def \|mass / len\|values\[q:\]\|/ mass\[i\]' src/discovery/j143_mppca.py
# Task 3
awk 'NR>=… && $0 !~ /^ *%/' main.tex   # printed lines of the unswept sections, then grep for named works and methods
sed -n 50,56p docs/prereg-closed-loop.md
for r in autonomousvision/fail2drive RenzKa/simlingo Thinklab-SJTU/Bench2Drive autonomousvision/plant2; do curl -s -A "$UA" https://api.github.com/repos/$r; done
curl -s -A "$UA" https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/main/README.md    # License section
curl -s -A "$UA" https://raw.githubusercontent.com/autonomousvision/plant2/main/README.md       # Dataset section
curl -s -A "$UA" https://raw.githubusercontent.com/RenzKa/simlingo/main/README.md
curl -s -A "$UA" https://huggingface.co/api/datasets/RenzKa/simlingo; curl -s -A "$UA" https://huggingface.co/datasets/RenzKa/simlingo/raw/main/README.md
curl -s -A "$UA" https://huggingface.co/datasets/RenzKa/simlingo/raw/main/LICENSE
# Task 4
git diff e1fe43c HEAD -- docs/mock-paper/neurips/refs.bib                         # empty
# Task 5
(cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $S/build --keep-logs)     # before 44e442d
(cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $S/build2 --keep-logs)    # after
pdfinfo main.pdf; grep -c -i undefined main.log; grep -c -i warning main.blg; grep -c -i overfull main.log; grep -c -i underfull main.log
pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt; cmp build/main.txt build2/main.txt
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf committed.txt; cmp committed.txt build/main.txt   # same
for i in 1..23: pdftotext -f $i -l $i -layout <pdf> - | md5     # against committed: none differ; against 4943036: 4, 7, 12-21
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py   # ok: 38 files clean
# no Python file touched, so pytest was not run
```
