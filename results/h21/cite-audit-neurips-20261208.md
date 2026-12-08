# Citation audit: NeurIPS mock paper, 2026-12-08

Scope: every `\citep` and `\citet` in `docs/mock-paper/neurips/main.tex` (at base commit 658a926: 26 `\citep` commands, 31 distinct keys, 32 key uses; no `\citet`, `\cite` or `\citeauthor`). No web access. Evidence comes only from four local sources: `upstream-99p/docs/CITATION_AUDIT.md` (written AUDIT below), `docs/step0-trackA-findings.md` (TRACKA), `results/h21/cite-verify/ledger.md` (LEDGER) and `results/h21/cite-check.md` (CHECK). "No local evidence" means none of those four sources covers the claim.

## Bib entries

- All 31 cited keys exist in `docs/mock-paper/neurips/refs.bib`. It has no uncited entries.
- All 31 entries match `docs/paper/refs.bib` exactly in type and fields. The check parsed both files and compared every field.
- Every entry's title, authors, venue, year, pages and identifiers agree with its AUDIT row, and also with its LEDGER row where one exists. **No wrong field was found, so no bib field was changed.**
- Some venues are still unconfirmed. The bib comments already say so, and the paper's claims do not depend on them:
  - `zimmerlin2024hidden`: the bib gives CVPRW 2024. The arXiv comment calls the paper a workshop technical report, and no proceedings record was found (LEDGER:155).
  - `jin2026eventsae`: the bib gives an arXiv preprint. The arXiv comment says "NeurIPS 2026 camera-ready" (LEDGER:153).
  - `babu2026depthwise`: the bib gives an arXiv preprint. The arXiv comment names the DriveX workshop at ECCV 2026 (LEDGER:154).
  - `swann2026sparse`: the bib gives CoRL 2026 as the venue. Only the authors' repository states this (AUDIT:339).
  - `zhang2023cat`: no API checked the PMLR volume and pages (LEDGER:156). AUDIT:133 confirms them.

## Claims

Line numbers are those of `main.tex` after the fixes. The fixes did not change the line count.

| Key | Line | Sentence excerpt | Verdict | Evidence | Proposed fix |
|---|---|---|---|---|---|
| gerstenecker2026fail2drive | 108 | "Fail2Drive suits this, because each of its unseen scenarios comes with a twin route in the training distribution ~~on the same road~~" | partly supported (before the fix) | LEDGER:53 "Each shifted route is matched with an in-distribution counterpart" (abstract); LEDGER:54 "on the same road": "PDF (not in abstract)"; AUDIT:235 "100 route pairs, 17 unseen scenarios" | **Applied:** dropped "on the same road" from the cited sentence |
| eyuboglu2022domino | 150 | "Domino uses cross-modal embeddings" | supported | CHECK:117 abstract: "Domino ... leverages cross-modal embeddings and a novel error-aware mixture model"; LEDGER:59 | none |
| deon2022spotlight | 151 | "Spotlight is a general method for deep models" | supported | CHECK:133-139 (title and abstract, VERIFIED); LEDGER:60 | none |
| sohoni2020george | 152 | "George targets hidden subclasses" | supported | LEDGER:61 'abstract: yes ("hidden stratification", unlabeled subclasses)'; AUDIT:306 | none |
| sagadeeva2021sliceline | 153 | "SliceLine finds slices with linear algebra" | supported | LEDGER:62 "Finds slices for model debugging with linear algebra / abstract: yes"; AUDIT:307 | none |
| yenamandra2023facts | 154 | "FACTS ... look for slices where a model underperforms" | supported | LEDGER:135 abstract: "discover underperforming data slices"; LEDGER:139 | none |
| wang2023infembed | 154 | "InfEmbed ... look for slices where a model underperforms" | supported | LEDGER:137 abstract: slices "on which a model under-performs" (LEDGER:139) | none |
| plumb2023planespot | 155 | "PlaneSpot look[s] for slices where a model underperforms" | supported | LEDGER:138 abstract: subsets "where an image classifier performs significantly worse" | none |
| kim2024b2t | 156 | "B2T takes keywords from captions of the images a model gets wrong" | supported | LEDGER:136 abstract: "extract common keywords from the captions of mispredicted images" | none |
| gupta2025caption | 160 | "who infer failure explanations from the logs of failed ~~robot~~ trajectories with vision-language reasoning and then cluster them into failure modes. Their approach is the basis of our caption row." | partly supported (before the fix) | LEDGER:140 abstract: "infers structured failure explanations ... then clusters them"; it evaluates on "robotic manipulation, indoor navigation, and autonomous driving"; the link to the caption row "is our fact". TRACKA:229: the driving data is "1,500 Nexar dashcam crash videos (human drivers)", so "robot trajectories" is narrower than the paper | **Applied:** dropped "robot". **Applied:** changed "Gupta et al.~\citep{}" to `\citet{}`, which had printed the author name twice |
| swann2026sparse | 166 | "Sparse autoencoders on vision-language-action policies give features that can be inspected and, in some cases, steered" | supported | LEDGER:63 'abstract: yes for both (Swann: "causally steerable" ...)'; TRACKA:55 (ablation 0/40); TRACKA:58 the paper's own limit on steerability | none |
| jin2026eventsae | 166 | same sentence | supported | LEDGER:63 "(Jin: interventions with causal effects)"; TRACKA:187-188 | none |
| motzkus2026driving | 169 | "interpretability work has examined end-to-end models" | supported | LEDGER:65 (title); TRACKA:228 (read from the arXiv HTML) | none |
| babu2026depthwise | 171 | "probed and pruned the planning token of a driving vision-language-action model" | supported | LEDGER:66 (title); TRACKA:233 (abstract) | none |
| panda2026whatdotheysee | 172 | "interpreted road scenes through such models" | supported | LEDGER:67 (title); AUDIT:352 | none |
| tas2025words | 173 | "extracted control vectors from motion transformers" | supported | LEDGER:68 (title); AUDIT:349 | none |
| (same paragraph, no key) | 173-174 | "We found none of these scoring the recovery of known failure groups." | partly supported | LEDGER:70 "PDF (a claim of absence; an abstract cannot settle it)". TRACKA:228 and TRACKA:189 support it for Motzkus and Jin ("no planted or known ground truth"). TRACKA:61 supports it for Swann. Babu, Panda and Tas were read from abstracts or titles only | none applied. The sentence is worded as our own search result, which is accurate. To strengthen it, read the Babu, Panda and Tas PDFs |
| roboart2025 | 178 | "Red-teaming and scenario generation look for new failures rather than group known ones" | supported | LEDGER:71 "Edits observations and predicts degradation for manipulation policies"; TRACKA:157-162 (a fixed list of 5 factors) | none |
| hanselmann2022king | 178 | same | supported | LEDGER:72 "Generate safety-critical driving scenarios / abstract: yes (titles)"; AUDIT:131 | none |
| wang2021advsim | 178 | same | supported | LEDGER:72; AUDIT:132 | none |
| zhang2024chatscene | 178 | same | supported | LEDGER:72; AUDIT:134 | none |
| corso2021survey | 178 | same | supported | LEDGER:74 "Survey of black-box safety validation / abstract: yes (title)"; AUDIT:136 | none |
| zhang2023cat | 179 | "CAT trains against adversarial scenarios in closed loop" | supported | LEDGER:73 "abstract: yes"; AUDIT:133 | none |
| safe2025 | 180 | "failure detectors such as SAFE predict that a failure will happen" | supported | LEDGER:75 abstract: "predict a single scalar indicating the likelihood of task failure"; TRACKA:164-167 | none |
| carla2017 | 192 | "All driving runs in the CARLA simulator" | supported | LEDGER:57 "Our fact, not a claim about the paper"; AUDIT:295; TRACKA:118-121 (Fail2Drive ships a custom CARLA build) | none |
| Renz2025cvpr | 205 | "SimLingo, a vision-language-action driving model" | supported | AUDIT:288; TRACKA:142-143 (InternVL2-1B backbone, waypoint query tokens); AUDIT:42 ("the only open-weight driving VLA with a CARLA closed-loop agent") | none |
| jaeger2023hidden | 208 | "TransFuser++ (TF++), a camera and LiDAR model" | partly supported | AUDIT:227 "TransFuser++: Jaeger, Chitta, Geiger ... ICCV 2023"; LEDGER:58 "abstract: partly (the abstract introduces TF++)". "Camera and LiDAR" has no local citation evidence. The project's own adapter states it (`adapters/tfpp/tfpp_agent.py:12-13`, camera "and LiDAR meet before the decoder") | none applied. The fact comes from the project's own code. To back it with the citation, read the ICCV PDF |
| zimmerlin2024hidden | 208 | same | partly supported | AUDIT:227 (the "Leaderboard-2.0 version"); the venue is unconfirmed (LEDGER:155) | none |
| hu2023uniad | 218 | "UniAD, which joins perception, prediction and planning in one network" | supported | LEDGER:134 abstract: "incorporates full-stack driving tasks in one network"; "perception, prediction, and planning" | none |
| ward1963hierarchical | 250 | "builds a Ward hierarchical clustering of the failing routes" | supported (cited as a name) | LEDGER:144 "Name only ... the paper does not claim the minimum-variance reading". The sentence claims no criterion | none |
| swann2026sparse | 288 | Table 2, B7-pool: "Statistics of a sparse dictionary's latents on the queries, after Dr. VLA" | supported | TRACKA:51 "Four per-feature stats: episode coverage c, mean onset count ō ..., mean peak activation ā, relative run length"; TRACKA:61 "B7 needs our own definition" (the text at L167-168 says this is our construction) | none |
| efron1979bootstrap | 306 | "The pair bootstrap resamples pairs, not routes, 2,000 times" | supported | LEDGER:145 "a general method ... Resampling pairs is our design". The sentence presents the pair version as ours | none |
| jia2024bench2drive | 649 | "On a Bench2Drive subset (H4), the driving score of A2 minus A0 ..." | supported | LEDGER:56 "Closed-loop driving benchmark on CARLA / abstract: yes"; AUDIT:289 | none |

Totals: 27 key uses are supported and 5 are partly supported. Two of the partly supported uses were fixed (Fail2Drive at line 108, Gupta at line 160). Three were left as they are, with reasons in the table (Jaeger and Zimmerlin at line 208, and the absence claim at lines 173-174, which has no key). No use is unsupported. No use lacks local evidence for the claim it is cited for.

## Related problems the audit scope does not cover (no changes made)

- Line 189 ("Fail2Drive pairs each generalisation route with a base twin on the same road") and line 304 ("Routes in one Fail2Drive pair share a road") repeat the same-road detail without a citation. The only local support is the project's own description in `docs/research/dev-report.md:302` ("Each pair is one road driven twice"). None of the four citation sources covers it. Check it against the Fail2Drive PDF or the route XML files before submission.
- Line 192 ("100 pairs over 17 scenario types") has no `\citep`, although AUDIT:235 backs it. One option is to add `\citep{gerstenecker2026fail2drive}` there. This was not applied because it adds a citation rather than fixing one.
- Line 581: PlanT 2.0 is not cited on purpose ("No citation for it has been checked yet"). None of the four sources has a PlanT entry.

## Changes applied

| Commit | Kind | Change |
|---|---|---|
| 620dedf | soften claims beyond local evidence | L110: "a twin route in the training distribution on the same road" became "... in the training distribution". L161: "failed robot trajectories" became "failed trajectories" |
| 0e424d0 | citation form | L159-160: "Gupta et al.~\citep{gupta2025caption}" became "\citet{gupta2025caption}". With natbib in author-year mode it had printed "Gupta et al. [Gupta et al., 2025]"; it now prints "Gupta et al. [2025]" |
| 6ba970e | PDF rebuild | `mock-paper-neurips.pdf` rebuilt with tectonic 0 errors; `pdftotext` shows the new wording and no `?` citation marks |

No file outside `docs/mock-paper/neurips/` and `results/h21/` was changed. `docs/paper/` was only read.

## Commands

```bash
grep -n -o '\\cite[pt]\?\*\?\(\[[^]]*\]\)*{[^}]*}' docs/mock-paper/neurips/main.tex
# python: parse both refs.bib files, compare every cited key's type and fields (inline script)
grep -n ... upstream-99p/docs/CITATION_AUDIT.md docs/step0-trackA-findings.md results/h21/cite-verify/ledger.md results/h21/cite-check.md
mkdir -p "$TMPDIR/np" && (cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir "$TMPDIR/np")
pdftotext "$TMPDIR/np/main.pdf" - | grep ...
```
