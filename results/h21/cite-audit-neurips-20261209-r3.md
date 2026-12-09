# Citation audit round 3: NeurIPS mock paper, 2026-12-09

Scope: every `\citep` and `\citet` in `docs/mock-paper/neurips/main.tex` as it is on main at ab16892, after review rounds 3 and 4. Line numbers below refer to that version; the fix commit moves later lines by at most one. Evidence sources: `upstream-99p/docs/CITATION_AUDIT.md` (AUDIT), `docs/step0-trackA-findings.md` (TRACKA), `results/h21/cite-verify/ledger.md` (LEDGER), and the primary sources read in round 2 (`results/h21/cite-audit-neurips-20261208-r2.md`, R2) and in this round. None of the three ledgers has changed since round 1, so round 1's line references still hold.

## Summary

- 33 key uses, 31 distinct keys. All 31 keys exist in the paper's own bib, `docs/mock-paper/neurips/refs.bib` (`\bibliography{refs}` at L844), and in `docs/paper/refs.bib`. The paper's bib has no uncited entries.
- 33 of 33 uses are supported for the specific claim their sentence makes. None is overstated, unsupported or missing its key.
- Sentences added since round 2 (rounds 3 and 4 of review) are about this study's own data, pools and rules. They state no related-work fact that needs a citation. The one related-work fact the paper states without a citation is older: PlanT 2.0 at L647-649, uncited on purpose in review round 2 because no checked entry existed. This round verified the paper, so the fix adds a bib entry and cites it.
- Elhamifar and Vidal 2013 (`results/h21/j45/report.md`, `VARIANTS.md`): the citation is **verified** (Crossref, and the arXiv full text). The claim that a ratio of 20 is "Elhamifar and Vidal's value" is **overstated**; see the last section.

## Round 2's open items

| Round 2 open item | Status now | How checked |
|---|---|---|
| ICCV version of Jaeger et al. not opened | **Fixed (verified).** The ICCV 2023 open-access PDF shows Figure 7 "TransFuser++ architecture" with inputs "RGB Image" and "LiDAR BEV", and the text "fuses perspective cameras with a BEV LiDAR" and "the same sensor setup". "A camera and LiDAR model" (L226-227) stands. The bib pages 8206-8215 and DOI 10.1109/ICCV51070.2023.00757 match Crossref. The CVF page gives 8240-8249, which is the CVF open-access numbering, not the IEEE one; no change. | `openaccess.thecvf.com/.../Jaeger_Hidden_Biases_..._ICCV_2023_paper.pdf`; `api.crossref.org/works/10.1109/ICCV51070.2023.00757` |
| Pages for Jin (NeurIPS 2026) and Swann (CoRL 2026) | **Still open.** `proceedings.neurips.cc/paper_files/paper/2026` returns 404. The PMLR index lists CoRL up to 2025 only. The entries stay without pages. | curl, 2026-12-09 |
| Whether DriveX at ECCV 2026 is archival | **Answered.** The workshop page has an archival track ("Included in Proceedings: Yes") and a non-archival track. Babu et al.'s title is listed under "Archival Track". No proceedings volume exists yet, so the entry stays a preprint; the note now says "archival track". | `drivex-workshop.github.io/eccv2026/`, title at the page's archival list |
| `docs/paper/refs.bib` still has the old Zimmerlin (CVPRW), Jin (preprint) and Swann ("venue per the authors' repository") entries | **Still open.** `docs/paper/refs.bib` is unchanged since 4126925. It was only read here, as instructed. The orchestrator should carry the round 2 fixes, the Babu note and the new PlanT 2.0 entry across. | `git log -- docs/paper/refs.bib`; field diff |
| (round 1) L200 "100 pairs over 17 scenario types" has no `\citep` | **Supported, no change.** The sentence follows the cited L196-198 sentence about the same benchmark. AUDIT:235 says "100 route pairs, 17 unseen scenarios"; the Fail2Drive PDF (local copy) says "200 routes and 17 new scenario classes" (p. 1) and "We introduce 17 novel sce[narios]" (p. 3). | `docs/source/papers/fail2drive_2604.08535.pdf` |
| (round 1) PlanT 2.0 has no citation | **Fixed.** See below. | |

## Each use

| Line | Key | Claim in the sentence | Verdict | Evidence |
|---|---|---|---|---|
| 112 | gerstenecker2026fail2drive | each unseen scenario has a twin route in the training distribution | supported | LEDGER:53 (abstract); R2 item 1 (PDF pp. 3-4) |
| 158 | eyuboglu2022domino | Domino uses cross-modal embeddings | supported | LEDGER:59; abstract quoted in round 1 |
| 159 | deon2022spotlight | Spotlight is a general method for deep models | supported | LEDGER:60 |
| 160 | sohoni2020george | George targets hidden subclasses | supported | LEDGER:61; AUDIT:306 |
| 161 | sagadeeva2021sliceline | SliceLine finds slices with linear algebra | supported | LEDGER:62; AUDIT:307 |
| 162 | yenamandra2023facts | looks for slices where a model underperforms | supported | LEDGER:135 |
| 162 | wang2023infembed | same | supported | LEDGER:137 |
| 163 | plumb2023planespot | same | supported | LEDGER:138 |
| 164 | kim2024b2t | keywords from captions of images the model gets wrong | supported | LEDGER:136 |
| 168 | gupta2025caption | infer failure explanations from logs of failed trajectories with vision-language reasoning, then cluster them; basis of our caption row | supported | LEDGER:140; TRACKA:229 ("robot" was dropped in round 1). "Basis of our caption row" is our fact |
| 174 | swann2026sparse | SAE features on VLA policies can be inspected and in some cases steered | supported | LEDGER:63; TRACKA:55, :58 |
| 174 | jin2026eventsae | same | supported | LEDGER:63; TRACKA:182-187 (OpenVLA and pi0.5, causal edits) |
| 177 | motzkus2026driving | interpretability work on end-to-end models | supported | LEDGER:65; TRACKA:228 |
| 179 | babu2026depthwise | probed and pruned the planning token of a driving VLA | supported | LEDGER:66; TRACKA:233; R2 item 3 |
| 180 | panda2026whatdotheysee | interpreted road scenes through such models | supported | LEDGER:67; AUDIT:352; R2 item 3 |
| 181 | tas2025words | extracted control vectors from motion transformers | supported | LEDGER:68; AUDIT:349; R2 item 3 |
| 181-182 | (no key) | "We found none of these scoring the recovery of known failure groups" | supported | R2 item 3 (Babu, Panda, Tas full texts); TRACKA:189, :228, :61 (Jin, Motzkus, Swann) |
| 186 | roboart2025 | looks for new failures rather than grouping known ones | supported | LEDGER:71; TRACKA:157 |
| 186 | hanselmann2022king | same | supported | LEDGER:72; AUDIT:131 |
| 186 | wang2021advsim | same | supported | LEDGER:72; AUDIT:132 |
| 186 | zhang2024chatscene | same | supported | LEDGER:72; AUDIT:134 |
| 186 | corso2021survey | same | supported | LEDGER:74; AUDIT:136 |
| 187 | zhang2023cat | CAT trains against adversarial scenarios in closed loop | supported | LEDGER:73; AUDIT:133; R2 (PMLR 229:2357-2372) |
| 188 | safe2025 | SAFE predicts that a failure will happen | supported | LEDGER:75; TRACKA:164 |
| 198 | gerstenecker2026fail2drive | twin on the same road, only one targeted change differs | supported | R2 item 1 (PDF pp. 3-4; 100 of 100 pairs have identical waypoints) |
| 201 | carla2017 | all driving runs in CARLA | supported | LEDGER:57 (our fact); AUDIT:295 |
| 214 | Renz2025cvpr | SimLingo is a vision-language-action driving model | supported | AUDIT:288, :42; TRACKA:142-143 |
| 226 | jaeger2023hidden | TF++ is a camera and LiDAR model | supported | AUDIT:227; R2 item 2 (arXiv); this round (ICCV PDF) |
| 226 | zimmerlin2024hidden | same (Leaderboard 2.0 version) | supported | AUDIT:227; R2 item 2 (arXiv 2412.09602 p. 2) |
| 236 | hu2023uniad | joins perception, prediction and planning in one network | supported | LEDGER:134 |
| 278 | ward1963hierarchical | a Ward hierarchical clustering | supported (as a name) | LEDGER:144 |
| 316 | swann2026sparse | B7-pool uses latent statistics "after Dr. VLA" | supported | TRACKA:3, :42, :51 (Dr. VLA is arXiv 2603.19183, Swann et al.); TRACKA:61 (B7 is our definition) |
| 334 | efron1979bootstrap | the pair bootstrap resamples pairs, 2,000 times | supported | LEDGER:145 (resampling pairs is our design; the sentence says so) |
| 732 | jia2024bench2drive | H4 runs on a Bench2Drive subset | supported | LEDGER:56; AUDIT:289 |

## Related-work facts without a citation

| Line | Sentence | Verdict | Fix |
|---|---|---|---|
| 175-176 | "Dr.~VLA's per-feature statistics are the basis of our B7 rival" | supported, but the name is introduced right after a two-key citation, so a reader cannot tell which paper Dr. VLA is until Table 1 | **Applied:** cite `swann2026sparse` directly after "Dr.~VLA" |
| 647-649 | "The lane uses PlanT~2.0, a planner that drives from a list of the objects around the car. Neither the project's bibliography nor its citation audit holds a checked entry for it, so we describe it and cite none." | uncited related-work fact; now verifiable | **Applied:** new entry `gerstenecker2025plant2` and `\citep` after "PlanT~2.0"; the "cite none" sentence dropped |
| 719-721 | "One possible reason, which we did not check: PlanT plans from its object list, and an obstacle that the list leaves out may not be learnable from new data." | supported as our hypothesis; "plans from its object list" is backed by the PlanT 2.0 abstract cited at L647 | none |
| 558 | "A winner's curse would push the selected rows below their range" | general statistical term, not a claim about a paper | none |
| 1058 | "j09, a hidden Markov model over the last 50 frames" | describes our own row | none |
| 300, 403 | "Claude Opus 5.5" | names the outside model used; not a literature claim | none |

**PlanT 2.0 evidence.** arXiv API for 2511.07292: "PlanT 2.0: Exposing Biases and Structural Flaws in Closed-Loop Driving", Simon Gerstenecker, Andreas Geiger, Katrin Renz, submitted 2025-11-10, no journal reference. The abstract says: "We introduce PlanT 2.0, a lightweight, object-centric planning transformer designed for autonomous driving research in CARLA. The object-level representation enables controlled analysis, as the input can be easily perturbed (e.g., by changing the location or adding or removing certain objects)". The authors' README (`github.com/autonomousvision/plant2`) gives the same title, authors, year and eprint as a `@misc`. OpenAlex lists only the arXiv location. The project's adapter agrees: "PlanT drives on object boxes" (`adapters/plant/plant_capture_agent.py:4`). So the entry is an arXiv preprint with no venue. It is not in AUDIT, TRACKA or LEDGER, and it is not in `docs/paper/refs.bib`; this audit is its evidence record.

## Elhamifar and Vidal 2013 (j45)

Used in `results/h21/j45/report.md:16, :37` and `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:1608, :1627`. Not used in the mock paper.

- **Citation: verified.** Crossref for DOI 10.1109/TPAMI.2013.57: "Sparse Subspace Clustering: Algorithm, Theory, and Applications", Elhamifar and Vidal, IEEE Transactions on Pattern Analysis and Machine Intelligence, vol. 35, no. 11, pp. 2765-2781, November 2013. "IEEE TPAMI 35:2765-2781" is correct. The full text was read from arXiv 1203.1005v3 (same title and authors).
- **"The ratio is 20 ... (Elhamifar and Vidal's value)": overstated.** The paper (Section 3.1, Eq. 14) sets lambda_z = alpha_z / mu_z for the squared-error noise term and lambda_e = alpha_e / mu_e for the l1 outlier term. Its experiments use lambda_z = 800 / mu_z for motion segmentation (noise variant, with the affine constraint) and lambda_e = 20 / mu_e for face clustering (outlier variant, no noise term). j45 fits a Lasso, which is the squared-error noise variant with no affine constraint, with its penalty set to (largest |y_j^T y_i|) / 20 per route (`j45_ssc.py:42`). So 20 is the paper's value for a different term; the paper's value for the term j45 uses is 800. Also, the paper's mu_z is one global number (a minimum over routes of the per-route maximum), while j45 scales each route by its own maximum. Figure 11 of the paper shows low error over a wide range of alpha_z on Hopkins 155, which suggests but does not show that the choice matters little here.
- **Proposed fix (not applied; outside `docs/mock-paper/neurips/`):** in `report.md:16` and `VARIANTS.md:1608` replace "the citation has not been checked against the ledger" with "verified against Crossref, DOI 10.1109/TPAMI.2013.57". In `report.md:37` and `VARIANTS.md:1627` replace "Elhamifar and Vidal's value" with "the paper's alpha_e for its l1 outlier term; its noise-term experiments use alpha_z = 800, and its mu_z is global, not per route".

## Fixes applied (separate commit)

- `main.tex` L175: "Dr.~VLA's per-feature statistics" became "The per-feature statistics of Dr.~VLA~\citep{swann2026sparse}".
- `main.tex` L646-649: `\citep{gerstenecker2025plant2}` after "PlanT~2.0"; the sentence "Neither the project's bibliography ... cite none" was removed; the source comment updated.
- `refs.bib`: new `gerstenecker2025plant2` (arXiv preprint 2511.07292); Babu note now "6th DriveX Workshop (archival track), ECCV 2026".
- `mock-paper-neurips.pdf` rebuilt.

## Still unverified

- Page numbers for Jin (NeurIPS 2026) and Swann (CoRL 2026): no proceedings yet.
- Whether PlanT 2.0 has a venue beyond arXiv: none found in arXiv, OpenAlex or the README on 2026-12-09.
- Babu et al. stays a preprint until the ECCV 2026 workshop proceedings appear.
