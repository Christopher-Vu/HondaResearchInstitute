# Citation audit round 18: NeurIPS mock paper, 2026-12-13

Scope: the mock-paper edits from the r17 merge to origin/main (`git diff d22fa15 origin/main -- docs/mock-paper/neurips/`):
review r22 (c9a5ab9, f09d935, 44915fb, merged in 873cfa2) and review r23 (40db93c, which landed on main after the first
r18 worker started). Also r17's still-open items, a claims-to-sources sweep of every sentence that says what a cited
work did or found, the metadata of bib entries changed since r17, and the build. A first worker
(`lw/20261213-111050-25259`) hit the usage limit after the skeleton (2e7f635) and left an uncommitted `main.tex.patch`
with four hunks. This session reviewed each hunk, applied all four (two with corrected evidence comments) and did the
rest. Line numbers refer to `main.tex` at e9fd701 unless marked as origin/main.

## Summary

- **r22 and r23 added or removed no `\citep`/`\citet` and changed no bib entry.** They reworded 9 sentences that carry an
  attribution to an outside source (Task 1). All 9 hold. One wording note: r23's shortened bullet "every admitted type
  places an object in the scene" (L160-161) also covers pedestrians and animals, which Fail2Drive calls "actors". The
  long form in Section 4.1 has used the same word since review r3. No change.
- **The claims sweep found 3 sentences that say more than, or other than, their sources. All 3 are fixed in `main.tex`**
  (e9fd701; Task 3):
  1. L184: "Slice discovery groups the inputs a model gets wrong" became "finds groups of inputs on which a model
     performs poorly". Domino, Spotlight, SliceLine, InfEmbed and PlaneSpot all define a slice as a subset where the model
     does worse, and correct inputs are included. Only B2T starts from mispredicted images.
  2. L213-214: Babu et al. "probed and pruned the planning token" became "probed the planning token ... and pruned its
     decoder". The paper removes 8 of 32 decoder layers. It does not prune the token.
  3. L1308: "bias-corrected [Efron 1987]" became "bias-corrected and accelerated (BCa)". The bias-corrected (BC) interval
     is an earlier, different interval. `bca-floor/run.py` computes BCa with a jackknife acceleration. This is also where
     the paper first prints the acronym.
- **One metadata update: Gupta et al. is now published.** OpenAlex merges arXiv 2506.06570 into an IROS 2026 paper.
  Crossref confirms it: doi 10.1109/IROS61738.2026.11777128, pp. 14577-14584. `gupta2025caption` is now
  `@inproceedings` with that DOI, and the citation prints "Gupta et al. [2026]". After this change, 20 of the 38 entries
  match `docs/paper/refs.bib` field for field, 11 differ, and 7 are cited only in the mock paper. A field-by-field diff
  confirmed this; origin/main had 21/10/7.
- **r17's open items.** The comment that pointed to "Appendix E" from inside Appendix E is fixed. Holm 1979, Efron 1987
  (JASA) and Davison and Hinkley 1997 have now failed in three or more rounds, so they are marked **unreachable, keep
  hedged** and were not retried. j133's "Nickel and Kiela's ranking loss" is still on main, and the suggested wording is
  in Task 2. Tipping and Bishop's mixture paper could not be reached, so j143's M-step was not checked.
- **Build:** 23 pages (origin/main: 23). 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, 5
  underfull boxes (origin/main: 5). The body ends on page 9, and References start on page 9 at non-empty line 40, as on
  origin/main. Pages 2, 10 and 15 changed.

**Counts.** `main.tex` has 39 citation commands, 46 uses and 38 keys, and every bib entry is cited.
- Uses checked: all 46. Task 3 checked 44 uses against a source text fetched or read this round. The 2 Holm uses rest
  on r16's secondary source.
- Uncited attributions checked: 9 sentences changed by r22 and r23 (Task 1), plus 6 uncited claims about cited works
  (Task 3).
- Wrong or overstated: 3 sentences, carrying 3 uses (`eyuboglu2022domino` at L184-185 stands for the slice-discovery
  family, plus `babu2026depthwise` and `efron1987better`). All 3 are fixed.
- Evidence records corrected: 1. The first worker's patch misquoted Spotlight ("where" for "in which"); fixed before
  commit.
- Metadata: 1 entry changed (`gupta2025caption`), checked against Crossref.
- Unverified: 6 uses still rest on secondary sources only (Holm ×2, Efron 1987 ×2, Davison and Hinkley ×2). None is
  wrong.

## Review of the first worker's patch

| Hunk | Change | Check | Applied |
|---|---|---|---|
| 1, header (L16-19) | "Cite audit r18 changed no bib entry's fields" | false after the Gupta update | **replaced**: the header now gives the 20/11/7 counts and names r18's update |
| 2, L183-185 | slice-discovery sentence | sourced (Task 3, row 1). But the comment quoted Spotlight as "contiguous regions where the model performs poorly". The FAccT abstract reads "contiguous regions in which the model performs poorly" | **yes**; quote corrected, and SliceLine's and George's abstracts added to the comment |
| 3, comment at L1295 | "details and tags in Appendix E" became "below in this appendix" | the comment sits in `\section{Fresh SimLingo seeds (H27)}` (L1188), the 5th appendix section after `\appendix` (L948), which is E. The details follow at L1307-1323 | **yes** (comment only; nothing prints) |
| 4, L1306-1308 | "bias-corrected" became "bias-corrected and accelerated (BCa)" | `results/h21/bca-floor/run.py:147-161` computes BCa: `acceleration` from the jackknife, then `ndtr(z0 + (z0 + z) / (1 - acceleration * (z0 + z)))`. The printed text uses "BCa" later at L1340, L1348 and L1671, and never before this line | **yes**; comment adds the Efron 1987 abstract (first read in r8) |

## Task 1: r22 and r23's edits

`git diff d22fa15 origin/main -- docs/mock-paper/neurips/`. The `refs.bib` diff is empty, and no printed line with
`\cite` was added or removed. The sentences below were reworded or added and name an outside source.

| Line (e9fd701) | Round | Attribution | Evidence | Verdict |
|---|---|---|---|---|
| 71-74 | r22 (concern 143) | "recovers Fail2Drive's known failure types, with one model (UniAD) whose test-pool outcomes stayed unseen" | Fail2Drive cited at L133 and L243, UniAD at L281. The rewording concerns our own blinding (Section 3, L286-288) | **holds** |
| 152-153 | r22 (143) | "UniAD's test pool stays blind" | as above | **holds** |
| 159-161 | r23 (149) | "every admitted type places an object in the scene" | Admitted types (`docs/research/comparison-table.md:98-102`): BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestrianOtherBlocker, PedestriansOnRoad, RightConstruction, Animals, OppositeConstruction, plus Wall. Fail2Drive PDF appendix (`docs/source/papers/fail2drive_2604.08535.pdf`): "A parked vehicle partially occludes the ego lane"; "Fully customizable obstacles block the road"; "An animal crosses the road ... actors with other appearances"; "A construction obstacle is placed outside the road"; "A construction site is placed in the opposite lane"; "A pedestrian emerges from behind an unseen object"; "A large number of pedestrians is standing on the sidewalk"; "Pedestrians are walking on the road"; "An object blocks the entire road"; "A large-scale wall with a printed image is placed on the road" | **holds**. Wording note: pedestrians and animals are "actors" in Fail2Drive's own words. Same usage as Section 4.1 since r3 |
| 1178-1179 | r23 (153) | "Ward cuts of random projections" | Ward is cited at L327 (`ward1963hierarchical`) for the same method. `results/h21/best-of-n-null/report.md:29` describes null B as "groups from random projections of m15's own space"; protocol.md gives the Ward cut | **holds**; one cite per method, as for m03 |
| 1876-1883 | r22 (146), r23 | "That type is set by the two planners' own training code, which `closed-loop-s4/train_arm.sbatch` calls and this repository does not hold" | `train_arm.sbatch:11-14`: "LANE=T: Fail2Drive's team_code/train.py from TF++ checkpoint ..."; "LANE=P: plant_finetune.py from PlanT 2.0 checkpoint 1 (weights only, fresh optimiser)". `closed-loop-s0/plant_finetune.py:5-7` builds "LitHFLM from the checkpoint's own saved config". `git ls-files` finds no `team_code/train.py` and no LitHFLM source | **holds** |
| 1956-1958 | r22 (145) | "none of the high-risk kinds this item names" | the item, L1950-1953: "pretrained language models, image generators, or scraped datasets" | **holds** |
| 1978-1980, 633, 647, 1287-1292 | r22, r23 | (new-assets item, pool-size sentences, paired H27 counts) | name no outside source | not attributions |

## Task 2: r17's open items

| Item | Where we tried (2026-12-13) | Source text | Result |
|---|---|---|---|
| Comment at origin/main `main.tex:1273` ("details and tags in Appendix E", inside Appendix E) | — | Hunk 3 above | **Closed** (e9fd701) |
| **Holm 1979, primary text** | not retried. r10-r17 tried OpenAlex, Crossref, JSTOR, zbMATH, archive.org, Semantic Scholar and web search. The www.ime.usp.br copy is not an authorised host | secondary: Giacalone et al. 2018, PMC6054729 (r16) | **Unreachable, keep hedged.** Both uses (L789, L1568) name the procedure only. The step levels they apply (0.025 for the smaller p of 2 at α = 0.05) are as Giacalone et al. state them |
| **Efron 1987 (JASA), primary text** | not retried. r8-r17 tried OpenAlex, Semantic Scholar, JSTOR, Taylor & Francis and web search; DiCiccio and Efron 1996 was behind Project Euclid's bot check in r15, r16 and r17 | abstract, re-read this round through OpenAlex (first read in r8): "The new intervals incorporate an improvement over previously suggested methods, which results in second-order correctness". Efron and Narasimhan 2020, PMC7958418 (r17): "The bca level-α endpoints (Efron, 1987)" | **Unreachable, keep hedged.** Both uses (L1308, L1340) name BCa only |
| **Davison and Hinkley 1997, primary text** | not retried. r12-r17 tried OpenAlex, EPFL Infoscience, CERN, Cambridge Core, Google Books and archive.org; statwww.epfl.ch/davison/BMA failed TLS in r15, r16 and r17 | Hesterberg, TAS 2015, PMC4784504 (r17): "(called "basic bootstrap confidence interval" in Davison and Hinkley 1997)". The book's companion R package `boot`: `basic.ci` returns `2*t0-qq` | **Unreachable, keep hedged.** Both uses (L1308, L1341) name the basic interval only |
| Cochran 1977 | not retried | — | **Open by design** (r16: the finite-population factor stays uncited) |
| `docs/paper/refs.bib` | `git show origin/main:docs/paper/refs.bib`, last changed 4126925 (2026-11-20) | — | **Still 10 problems, now 11** (Task 4). Not edited |
| j133's "Nickel and Kiela's ranking loss" | j133 landed on main (d0666df). `results/h21/j133/report.md:51-52` still reads "The loss is Nickel and Kiela's ranking loss" | Nickel and Kiela 2017, eq. (5), read in r17: a softmax over sampled negatives that "encourages related objects to be closer to each other than objects for which we didn't observe a relationship" | **Open, for j133's owner**: "The loss is Nickel and Kiela's softmax over sampled negatives (their eq. 5)". Not edited (outside this audit's files) |
| Tipping and Bishop's mixture paper against j143's M-step | Microsoft Research publication page lists `.../2016/02/2522bishop-mppca-ncomp-99.pdf`, which returned an HTML page (12 KB), not the PDF. research.aston.ac.uk and www.research.ed.ac.uk returned 403. The single-model PPCA PDF on the same Microsoft Research path has no usable text layer (Type 3 fonts; `pdftotext` gives symbols) | — | **Open, first round tried.** `src/discovery/j143_mppca.py:44-70` computes, per component, W from the top q eigenvectors of the responsibility-weighted scatter and σ² as the mean of the other d − q eigenvalues. This is the form usually given for MPPCA, but it was not checked against the paper's text. A course-site copy (cse.iitk.ac.in) was found and not used, because it is not an authorised host |

**Proposed hedged wording, if a reader asks for one in print.** The current text needs no change, because each of the
six uses names a standard method and states nothing about the source that the secondary sources do not support. If a
printed hedge is wanted, use "Holm's step-down correction, with the levels as given by \citet{giacalone2018}" and "BCa
and basic intervals as computed by the R package boot \citep{canty2024boot}". Each needs a new bib entry whose metadata
is already in `refs.bib` comments (Giacalone et al., *BMC Med. Res. Methodol.* 18:81, 2018, doi 10.1186/s12874-018-0540-8;
`boot` 1.3-32 on CRAN). This round recorded "unreachable, keep hedged" in each entry's comment (b491a7b) and did not
change the printed text.

Optional completions from r17 were not made. `zhang2023cat` would gain an `eprint` that prints nothing in this style,
and the change would split it from `docs/paper/refs.bib` for no reader benefit. `efron1993introduction` would gain a DOI
from a record that names the digital edition's publisher.

Carried over and not reachable from here: the wording of `freeze-rule/report.md:20`; the provenance of the replay route
list (needs Savio); r13 item 4 (Gupta's closed loop in Section 2, the owner's decision).

## Task 3: claims-to-sources sweep

Abstracts came from OpenAlex in two requests, `works?filter=doi:...` with the arXiv DOIs and 6 publisher DOIs. arXiv's
API (export.arxiv.org) and Semantic Scholar's batch API both returned 429 (rate limited). Body text came from the local
PDFs: `docs/source/papers/fail2drive_2604.08535.pdf` and `upstream-99p/papers/simlingo_2503.09594.pdf`. Quotes are
verbatim, and "OA" marks an abstract rebuilt from OpenAlex's inverted index.

| Line | Key | Sentence (claim) | Source text | Verdict |
|---|---|---|---|---|
| 133-135 | `gerstenecker2026fail2drive` | "matches each route with an unseen scenario to an in-distribution twin" | OA: "Each shifted route is matched with an in-distribution counterpart"; "17 new scenario classes" | supported |
| 241-245 | same | "pairs each generalisation route with a base twin on the same road, so that only one targeted change differs"; "100 pairs over 17 scenario types" | PDF p. 4: "By pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change while keeping all other factors fixed"; p. 3: "100 in-distribution/generalization pairs ... the generalization route introduces only the targeted shift while preserving road geometry, spawn points, and traffic goals"; OA "200 routes and 17 new scenario classes" | supported |
| 184-185 | `eyuboglu2022domino` (and the family) | origin/main: "Slice discovery groups the inputs a model gets wrong so that a person can name each group" | Domino OA: "mine input data for slices on which a model performs poorly"; "coherent (i.e. united by a human-understandable concept)". Spotlight OA: "contiguous regions in which the model performs poorly". SliceLine OA: "data slices ... where a trained model performs significantly worse than on the entire training/test data". InfEmbed OA: "groups of test examples -- slices -- on which a model under-performs". PlaneSpot OA: "subsets of the data where an image classifier performs significantly worse". George OA: "estimate subclass labels for the training data via clustering". Only B2T, OA: "captions of mispredicted images" | **overstated**: slices are where a model does worse, not the inputs it gets wrong. **Fixed**: "Slice discovery finds groups of inputs on which a model performs poorly, so that a person can name each group." |
| 185 | `eyuboglu2022domino` | Domino "uses cross-modal embeddings" | OA: "an SDM that leverages cross-modal embeddings and a novel error-aware mixture model" | supported |
| 186 | `deon2022spotlight` | "a general method for deep models" | title: "The Spotlight: A General Method for Discovering Systematic Errors in Deep Learning Models" | supported |
| 187 | `sohoni2020george` | "targets hidden subclasses" | OA: "a method to both measure and mitigate hidden stratification even when subclass labels are unknown" | supported |
| 188 | `sagadeeva2021sliceline` | "finds slices with linear algebra" | OA: "we present an elegant linear-algebra-based enumeration algorithm" | supported |
| 189-191 | `yenamandra2023facts`, `wang2023infembed`, `plumb2023planespot` | "look for slices where a model underperforms" | FACTS OA: "discover underperforming data slices"; InfEmbed and PlaneSpot as above | supported |
| 191-192 | `kim2024b2t` | "takes keywords from captions of the images a model gets wrong" | OA: "we extract common keywords from the captions of mispredicted images" | supported |
| 195-197 | `eyuboglu2022domino` | evaluated on "1,235 settings whose ground-truth slices were generated by a program" | OA: "a quantitative comparison of SDMs across 1,235 slice discovery settings"; PDF p. 4 (r13): "a framework for programmatically generating a large number of realistic slice discovery settings" | supported |
| 200-202 | `gupta2025caption` | "infer failure explanations from the logs of failed trajectories with vision-language reasoning and then cluster them into failure modes" | IROS 2026 OA: "unsupervised discovery of failure taxonomies from large volumes of raw failure logs"; "first infers structured failure explanations from multimodal inputs using vision-language reasoning, then clusters them in the resulting semantic reasoning space, discovering recurring failure modes" | supported |
| 205-206 | `swann2026sparse`, `jin2026eventsae` | SAE features "can be inspected and, in some cases, steered" | Swann OA: "features that are general across episodes and causally steerable"; Jin OA: "event-grounded ranking yields the strongest causal effects on OpenVLA"; "SAE is a sparse but imperfect intervention basis" | supported |
| 207, 411 | `swann2026sparse` | Dr. VLA's per-feature statistics | arXiv HTML 2603.19183v2, Sec. 1 and 3.2 (r13) | supported (r13 text; abstract consistent) |
| 210 | `motzkus2026driving` | "examined end-to-end models" | OA: "integrate unsupervised dictionary learning as a post hoc interpretability module within state-of-the-art driving models" | supported |
| 211-212 | `babu2026depthwise` | origin/main: "probed and pruned the planning token of a driving vision-language-action model" | OA: "we decode the planning token from every one of the 32 decoder layers"; "Ranking decoder layers by the angular deviation they induce in the planning token permits removal of 8 of 32 layers" | **misdescribed**: layers were pruned, not the token. **Fixed**: "probed the planning token of a driving vision-language-action model and pruned its decoder". Same line count |
| 212-213 | `panda2026whatdotheysee` | "interpreted road scenes through such models" | title: "Interpreting Complex Road Scenarios Through the Eyes of Vision-Language-Action Models"; OA: "Applied to the Alpamayo 1 trajectory predictor across 210 nuScenes driving scenes" | supported |
| 213-214 | `tas2025words` | "extracted control vectors from motion transformers" | OA: "we use the directions between hidden states with opposing features to fit control vectors"; "with a focus on motion forecasting" | supported |
| 220-221 | `roboart2025`, `hanselmann2022king`, `wang2021advsim`, `zhang2024chatscene`, `corso2021survey` | "look for new failures rather than group known ones" | RoboART OA: "discovering vulnerabilities of a policy with respect to environmental factors"; KING title: "Generating Safety-Critical Driving Scenarios" (OpenAlex has no abstract); AdvSim OA: "can identify thousands of semantically meaningful safety-critical scenarios"; ChatScene OA: "generate safety-critical scenarios for autonomous vehicles"; Corso OA: "finding disturbances in the environment that cause the system to fail (falsification), finding the most-likely failure, and estimating the probability that the system fails" | supported. Corso also covers estimating failure probability, which is still not grouping |
| 222 | `zhang2023cat` | "trains against adversarial scenarios in closed loop" | OA: "Closed-loop Adversarial Training (CAT)"; "training the agent on safety-critical scenarios that are dynamically generated over time" | supported |
| 223-224 | `safe2025` | "predict that a failure will happen" | OA: "predict a single scalar indicating the likelihood of task failure"; "a failure detector that gives a timely alert" | supported |
| 246 | `carla2017` | "the CARLA simulator" | OA: "We introduce CARLA, an open-source simulator for autonomous driving research" | supported |
| 259 | `Renz2025cvpr` | "a vision-language-action driving model" | SimLingo PDF, Fig. 1 caption: "SimLingo is a vision-language-action model unifying the tasks of autonomous driving, vision-language understanding" | supported (primary; earlier rounds used the abstract and Fail2Drive) |
| 271-272 | `jaeger2023hidden`, `zimmerlin2024hidden` | TF++ is "a camera and LiDAR model" | Fail2Drive PDF p. 4: "TransFuser++ [20] fuses LiDAR and camera data using a transformer"; Jaeger PDF p. 7-8 (r14) | supported |
| 281-282 | `hu2023uniad` | "joins perception, prediction and planning in one network" | OA: "modular tasks in sequential order, i.e., perception, prediction, and planning"; "incorporates full-stack driving tasks in one network" | supported |
| 326-327 | `ward1963hierarchical` | "Ward hierarchical clustering" | OA: "A procedure for forming hierarchical groups of mutually exclusive subsets"; "permits their reduction to n − 1 mutually exclusive sets by considering the union of all possible n(n − 1)/2 pairs" | supported |
| 424-425 | `jaccard1912distribution` | intersection over union | p. 39, archive.org OCR (r17) | supported (r17) |
| 433 | `efron1979bootstrap`, `field2007bootstrapping` | the pair bootstrap "resamples pairs, not routes" | Efron OA: "A general method, called the "bootstrap," is introduced". Field and Welsh OA: "the cluster bootstrap gives consistent estimates under both the transformation and the random-effect model" | supported |
| 721, 735-736 | `gerstenecker2025plant2` | PlanT 2.0 "drives from a list of the objects around the car" (uncited at L735) | OA: "a lightweight, object-centric planning transformer"; "The object-level representation enables controlled analysis"; Fail2Drive PDF p. 4: "PlanT 2.0 [16] uses privileged simulator information and a sparse object representation" | supported |
| 843-845, 884-885 | (PlanT, uncited) | "PlanT plans from its object list, and an obstacle that the list leaves out may not be learnable" | as above; the sentence is marked as an unchecked possible reason | supported as hedged |
| 862 | `jia2024bench2drive` | a Bench2Drive subset | OA: "Its evaluation protocol requires E2E-AD models to pass 44 interactive scenarios ... which sums up to 220 routes" | supported |
| 864-865, 1546-1547 | (Bench2Drive, uncited) | "Bench2Drive's own score drops" the minimum-speed penalty | Bench2Drive README and `statistics_manager.py:37` (r15, quoted in the L861 comment) | supported (r15) |
| 1300-1301, 1333 | `efron1993introduction` | percentile interval | Crossref chapter 13 title; Hesterberg TAS (r17) | supported (r17) |
| 1308, 1340 | `efron1987better` | origin/main L1303: "bias-corrected [Efron 1987]" | OA (r8 and today): "In practice, tricks based on transformations, bias corrections, and so forth, are often used ... The new intervals incorporate an improvement over previously suggested methods". Efron and Narasimhan 2020: "The bca level-α endpoints (Efron, 1987)". `run.py:147-161` computes BCa | **misnamed**: the paper's interval is BCa, and "bias-corrected" alone names the earlier BC interval. **Fixed**: "bias-corrected and accelerated (BCa)". L1340 was already right |
| 1308, 1341 | `davison1997bootstrap` | basic interval | Hesterberg TAS and `boot` (r17) | supported (secondary) |
| 789, 1568 | `holm1979simple` | Holm's step-down levels | Giacalone et al. 2018 (r16) | supported (secondary) |
| 1682-1683 | (uncited) | 25 scenario-runner classes, "8 from CARLA's Leaderboard 2.0, 17 from Fail2Drive" | scenario_runner and Fail2Drive code (r16, L1679 comment) | supported (r16) |

## Task 4: metadata of new or edited bib entries

Since r17, only this round edited `refs.bib`.

| Key | Change | Record checked | Verdict |
|---|---|---|---|
| `gupta2025caption` | `@misc` (arXiv) became `@inproceedings`, with booktitle "IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)", pages 14577--14584, year 2026 and doi 10.1109/IROS61738.2026.11777128. eprint kept; the note keeps v1's title | Crossref `works/10.1109/iros61738.2026.11777128`: type proceedings-article; title "Unsupervised Discovery of Failure Taxonomies from Deployment Logs"; authors Aryaman Gupta, Yusuf Umut Ciftci, Somil Bansal; container "2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)"; page 14577-14584; published 2026-09; IEEE | **match**. The booktitle form follows `gerstenecker2026fail2drive` |
| `holm1979simple`, `efron1987better`, `davison1997bootstrap` | comments only (b491a7b) | — | no field changed |

The field-by-field diff against `docs/paper/refs.bib` (origin/main) gives 20 the same, 11 different and 7 only here.
The `main.tex` header (L15-19) and the `refs.bib` header (L8-9) now say so.

**`docs/paper/refs.bib` (not edited; for Chris).** r17's 10 entries are unchanged. `docs/paper/refs.bib:356` adds an
11th: `gupta2025caption` is still `@misc` (arXiv, 2025). The corrected entry:

```bibtex
@inproceedings{gupta2025caption,
  title         = {Unsupervised Discovery of Failure Taxonomies from Deployment Logs},
  author        = {Gupta, Aryaman and Ciftci, Yusuf Umut and Bansal, Somil},
  booktitle     = {IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)},
  pages         = {14577--14584},
  year          = {2026},
  doi           = {10.1109/IROS61738.2026.11777128},
  eprint        = {2506.06570},
  archivePrefix = {arXiv}
}
```

The other 10 are listed in r17's Task 3, with their lines rechecked on origin/main: L11 Fail2Drive "To appear"; L23
SimLingo without a DOI; L49 TF++ 2024 `@inproceedings` "CVPRW"; L57 Bench2Drive without volume, pages or DOI; L160
swann note; L173 event-SAE `@article`; L191 babu without a venue note; L232 KING without pages; L268 ChatScene without
a DOI; L291/L296 SAFE `pages = {40041--40076}`.

## Task 5: build

`tectonic -X compile main.tex --keep-logs` for this branch (e9fd701 plus b491a7b, which changes bib comments only)
and for `git archive origin/main`.

| | this branch | origin/main |
|---|---|---|
| pages | 23 | 23 |
| undefined references (`main.log`) | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 |
| `[?]` in the text | 0 | 0 |
| overfull boxes | 0 | 0 |
| underfull boxes | 5 | 5 |
| body ends (Section 6, "Proxy and simulator" item) | page 9 | page 9 |
| References start | page 9, non-empty line 40 | page 9, non-empty line 40 |

Page by page (text md5), only pages 2, 10 and 15 differ:
- **Page 2.** The slice-discovery sentence rewraps the paragraph, which keeps its 13 lines; "Gupta et al. [2026]"; the
  Babu clause, whose paragraph keeps its 6 lines.
- **Page 10.** The Gupta reference grows from 2 lines to 3, inside the page.
- **Page 15.** "bias-corrected and accelerated (BCa)"; the paragraph keeps its 7 lines.

A first try at the Babu fix ("at each of its 32 decoder layers and removed 8 of those layers") added a line, which
shifted pages 2-20 and added 2 underfull boxes. It was replaced by "pruned its decoder". The PDF was copied to
`docs/mock-paper/neurips/mock-paper-neurips.pdf` (e9fd701).

## Still open

- Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997: **unreachable, keep hedged.** Do not retry from a laptop. A
  person with JSTOR or library access closes these. The hedged printed wording is in Task 2, if wanted.
- Cochran 1977: uncited by design.
- `docs/paper/refs.bib`: 11 entries (Task 4), for Chris.
- j133's loss wording, for j133's owner (Task 2). Tipping and Bishop's mixture paper against j143's M-step: not reached
  (Task 2). It needs a browser, or a person who can reach Aston's or Edinburgh's portal.
- Wording note, no change made: "places an object in the scene" covers pedestrians and animals, which Fail2Drive calls
  actors (Task 1).
- Carried over: the wording of `freeze-rule/report.md:20`; the provenance of the replay route list (needs Savio); r13
  item 4 (Gupta's closed loop in Section 2, the owner's decision).

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH; UA='cite-check/1.0 (generic)'
git merge origin/lw/20261213-111050-25259
git apply --check -v /Users/yanzihao/autoresearch-local/wip/20261213-111050-25259/main.tex.patch   # 4 hunks apply
git apply /Users/yanzihao/autoresearch-local/wip/20261213-111050-25259/main.tex.patch
git log --graph --oneline d22fa15^..origin/main; git diff -U2 d22fa15 origin/main -- docs/mock-paper/neurips/main.tex
git diff d22fa15 origin/main -- docs/mock-paper/neurips/main.tex | grep '^[-+]' | grep -v '^[-+] *%' | grep -c '\\cite'   # 0
grep -o '\\cite[pt]*{[^}]*}' main.tex | wc -l                                                     # 39 commands
grep -o '\\cite[pt]*{[^}]*}' main.tex | sed 's/.*{//;s/}//' | tr ',' '\n' | wc -l                 # 46 uses (38 keys)
curl -A "$UA" "https://export.arxiv.org/api/query?id_list=<29 ids>"                               # 429, rate limited
curl -A "$UA" -X POST https://api.semanticscholar.org/graph/v1/paper/batch                        # 429
curl -A "$UA" "https://api.openalex.org/works?filter=doi:10.48550/arxiv.<29 ids>&select=doi,title,abstract_inverted_index"
curl -A "$UA" "https://api.openalex.org/works?filter=doi:<SliceLine|Ward|Efron 1979|Field|Efron 1987|KING>&select=..."
curl -A "$UA" "https://api.openalex.org/works/doi:10.1109/iros61738.2026.11777128?select=..."
curl -A "$UA" https://api.crossref.org/works/10.1109/iros61738.2026.11777128                      # Gupta IROS 2026
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf f2d.txt; sed -n 60,75p;140,150p;240,248p;640,850p f2d.txt
pdftotext -layout upstream-99p/papers/simlingo_2503.09594.pdf simlingo.txt; grep -n -i 'vision-language-action' simlingo.txt
sed -n 140,170p results/h21/bca-floor/run.py; sed -n 44,70p src/discovery/j143_mppca.py
sed -n 11,14p docs/research/experiments/closed-loop-s4/train_arm.sbatch; git ls-files | grep -c -E 'team_code/train.py|lit_?hflm'
# web search (1 query) for Tipping and Bishop; curl -A "$UA" (one each): microsoft.com/en-us/research/?p=149974,
#   .../wp-content/uploads/2016/02/2522bishop-mppca-ncomp-99.pdf (HTML, not PDF), research.aston.ac.uk (403),
#   www.research.ed.ac.uk (403); a second fetcher for .../bishop-ppca-jrss.pdf (no text layer)
python -I $TMPDIR/r18s/bibdiff.py docs/mock-paper/neurips/refs.bib <(git show origin/main:docs/paper/refs.bib)  # 20/11/7
git archive origin/main docs/mock-paper | tar -x -C $TMPDIR/np-base18/src
tectonic -X compile main.tex --outdir $TMPDIR/np-base18 --keep-logs      # in the archived copy
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-r18 --keep-logs
grep -c -i undefined main.log; grep -c -i warning main.blg; grep -c -i overfull main.log; grep -c -i underfull main.log
pdfinfo main.pdf; pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt
for p in 1..23: md5 of each page's pdftotext, base vs r18                                         # pages 2, 10, 15
cp $TMPDIR/np-r18/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
PYTHONPATH=src python scripts/check_sealed_imports.py; PYTHONPATH=src python -m pytest -q
```
