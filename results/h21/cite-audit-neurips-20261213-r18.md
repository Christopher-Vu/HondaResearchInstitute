# Citation audit round 18: NeurIPS mock paper, 2026-12-13

Scope: the mock-paper edits from the r17 merge to origin/main (`git diff d22fa15 origin/main -- docs/mock-paper/neurips/`):
review r22 (c9a5ab9, f09d935, 44915fb, merged in 873cfa2) and review r23 (40db93c, which landed on main after the first
r18 worker started). Also r17's still-open items, a claims-to-sources sweep of every sentence that says what a cited
work did or found, the metadata of bib entries changed since r17, and the build. origin/main has not changed
`docs/mock-paper/` since 40db93c.

Three sessions did this round. The first (`lw/20261213-111050-25259`) hit the usage limit after the skeleton (2e7f635)
and left an uncommitted `main.tex.patch` with four hunks. The second (`lw/20261213-160251-18555`) reviewed and applied
the hunks, made the fixes (e9fd701, b491a7b) and saved this report mid-write (b138ffc). The third (this file's final
version) checked the saved draft, moved every line number to the current `main.tex`, re-fetched the quoted abstracts,
re-ran the bib diff and the build, and finished the report. **Line numbers refer to `main.tex` at this round's last
commit** (the same lines as e9fd701; this session changed one comment in place).

## Summary

- **r22 and r23 added or removed no `\citep`/`\citet` and changed no bib entry.** They reworded or added 7 sentences
  that carry an attribution to an outside source (Task 1). All 7 hold. One wording note: r23's shortened bullet "every
  admitted type places an object in the scene" (L161-162) also covers pedestrians and animals, which Fail2Drive calls
  "actors". The long form in Section 4.1 (L515, "object placed in the scene") has used the same word since review r3.
  No change.
- **The claims sweep found 3 sentences that say more than, or other than, their sources. All 3 are fixed in `main.tex`**
  (e9fd701; Task 3):
  1. L186: "Slice discovery groups the inputs a model gets wrong" became "finds groups of inputs on which a model
     performs poorly". Domino, Spotlight, SliceLine, InfEmbed and PlaneSpot all define a slice as a subset where the model
     does worse, and correct inputs are included. Only B2T starts from mispredicted images.
  2. L214-215: Babu et al. "probed and pruned the planning token" became "probed the planning token ... and pruned its
     decoder". The old words followed the paper's title ("Depth-Wise Probing and Pruning of the Planning Token ..."), but
     read literally they say the token was pruned. The abstract says 8 of 32 decoder layers were removed.
  3. L1307: "bias-corrected [Efron 1987]" became "bias-corrected and accelerated (BCa)". The bias-corrected (BC) interval
     is an earlier, different interval. `bca-floor/run.py` computes BCa with a jackknife acceleration. This is also where
     the paper first prints the acronym.
- **One metadata update: Gupta et al. is now published.** OpenAlex merges arXiv 2506.06570 into an IROS 2026 paper.
  Crossref confirms it: doi 10.1109/IROS61738.2026.11777128, pp. 14577-14584. `gupta2025caption` is now
  `@inproceedings` with that DOI, and the citation prints "Gupta et al. [2026]". After this change, 20 of the 38 entries
  match `docs/paper/refs.bib` field for field, 11 differ, and 7 are cited only in the mock paper (origin/main: 21/10/7).
  A field-by-field diff, re-run in the third session with a fresh script, gives the same counts.
- **r17's open items.** The comment that pointed to "Appendix E" from inside Appendix E is fixed. Holm 1979, Efron 1987
  (JASA) and Davison and Hinkley 1997 have now failed in three or more rounds, so they are marked **unreachable, keep
  hedged** and were not retried. j133's "Nickel and Kiela's ranking loss" is still on main, and the suggested wording is
  in Task 2. Tipping and Bishop's mixture paper could not be reached, so j143's M-step was not checked.
- **Build:** 23 pages (origin/main: 23). 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, 5
  underfull boxes (origin/main: 5). The body ends on page 9, and References start on page 9, as on origin/main. Pages 2,
  10 and 15 changed.

**Counts.** `main.tex` has 39 citation commands, 46 uses and 38 keys, and every bib entry is cited. Every use has a
verdict in Task 3.
- Uses checked: all 46. 39 were checked against a source text read this round (an abstract or title through OpenAlex,
  or a local PDF). 7 rest on text quoted in earlier rounds: Jaccard (r17), Efron and Tibshirani ×2 (r17), Davison and
  Hinkley ×2 (r17, through Hesterberg 2015 and the R package `boot`), Holm ×2 (r16, through Giacalone et al. 2018).
- Uncited attributions checked: 7 sentences changed by r22 and r23 (Task 1), plus 6 uncited claims about cited works
  (Task 3).
- Wrong or overstated: 3 sentences, carrying 3 uses (`eyuboglu2022domino` at L187 stands for the slice-discovery
  family, plus `babu2026depthwise` and `efron1987better`). All 3 are fixed. The other 43 uses are supported.
- Evidence records corrected: 2. The first worker's patch misquoted Spotlight ("where" for "in which"), fixed before
  commit. The third session added the Babu title to the L213 comment, so the record says why the old words were used.
- Metadata: 1 entry changed (`gupta2025caption`), checked against Crossref.
- Unverified: 6 uses rest on secondary sources only, because the primary text was never read (Holm ×2, Efron 1987 ×2,
  Davison and Hinkley ×2). None is wrong. Each is marked "unreachable, keep hedged".

## Checks of the saved draft (third session)

The draft saved in b138ffc was not relied on as written. What changed:

- **Line numbers.** The draft mixed origin/main lines with e9fd701 lines (for example "L184" for a sentence that is at
  L186 now, and "L789" for a Holm use at L788). Every line number now refers to the current file.
- **Task 1 recount.** The draft said 9 sentences carry an attribution. Listed one by one, there are 7 (table below).
  The recount also lists three changed passages the draft left out: the running count at L355, the rest of the
  best-of-n paragraph (L1177-1189) and the rival-fix limitation (L1643-1652). None of them attributes anything to an
  outside source, except that L1645 names SimLingo, which L262 cites.
- **Quotes.** One OpenAlex request re-fetched the abstracts of Babu, Spotlight, Domino, SliceLine, InfEmbed, George, B2T
  and Efron 1987. Every phrase quoted in the three fixes and their `main.tex` comments is in them word for word. One
  Crossref request re-fetched the Gupta record, and every field matches Task 4.
- **Babu verdict.** The draft said "misdescribed". The paper's own title uses the old words, so the verdict is now
  "ambiguous, fixed": the new wording says what the abstract says the paper did.
- **Bib diff and build.** Both re-run; same results (Tasks 4 and 5).

## Review of the first worker's patch

| Hunk | Change | Check | Applied |
|---|---|---|---|
| 1, header (L16-20) | "Cite audit r18 changed no bib entry's fields" | false after the Gupta update | **replaced**: the header now gives the 20/11/7 counts and names r18's update |
| 2, L185-187 | slice-discovery sentence | sourced (Task 3). But the comment quoted Spotlight as "contiguous regions where the model performs poorly". The FAccT abstract reads "contiguous regions in which the model performs poorly" | **yes**; quote corrected, and SliceLine's and George's abstracts added to the comment |
| 3, comment at L1294 | "details and tags in Appendix E" became "below in this appendix" | the comment sits in `\section{Fresh SimLingo seeds (H27)}` (L1191), the 5th section after `\appendix` (L951), which is E. The details follow at L1311-1358 | **yes** (comment only; nothing prints) |
| 4, L1306-1307 | "bias-corrected" became "bias-corrected and accelerated (BCa)" | `results/h21/bca-floor/run.py:147-161` computes BCa: `acceleration` from the jackknife, then `ndtr(z0 + (z0 + z) / (1 - acceleration * (z0 + z)))`. The printed text uses "BCa" later at L1339, L1347 and L1670, and never before this line | **yes**; comment adds the Efron 1987 abstract (first read in r8) |

## Task 1: r22 and r23's edits

`git diff d22fa15 origin/main -- docs/mock-paper/neurips/`. The `refs.bib` diff is empty, and no printed line with
`\cite` was added or removed. The 7 sentences below were reworded or added and name an outside source.

| Line | Round | Attribution | Evidence | Verdict |
|---|---|---|---|---|
| 72-75 | r22 (concern 143) | "recovers Fail2Drive's known failure types, with one model (UniAD) whose test-pool outcomes stayed unseen" | Fail2Drive cited at L134 and L246, UniAD at L284. The rewording concerns our own blinding (L288-291) | **holds** |
| 153-155 | r22 (143) | "UniAD's test pool stays blind until its pre-registered interim read" | as above | **holds** |
| 161-162 | r23 (149) | "every admitted type places an object in the scene" | Admitted types (`docs/research/comparison-table.md:98-102`): BadParking, CustomObstacles, FullyBlocked, PedestrianCrowd, PedestrianOtherBlocker, PedestriansOnRoad, RightConstruction, Animals, OppositeConstruction, plus Wall. Fail2Drive PDF appendix (`docs/source/papers/fail2drive_2604.08535.pdf`): "A parked vehicle partially occludes the ego lane"; "Fully customizable obstacles block the road"; "An animal crosses the road ... actors with other appearances"; "A construction obstacle is placed outside the road"; "A construction site is placed in the opposite lane"; "A pedestrian emerges from behind an unseen object"; "A large number of pedestrians is standing on the sidewalk"; "Pedestrians are walking on the road"; "An object blocks the entire road"; "A large-scale wall with a printed image is placed on the road" | **holds**. Wording note: pedestrians and animals are "actors" in Fail2Drive's own words. Same usage as Section 4.1 (L515) since r3 |
| 1181-1182 | r23 (153) | "Ward cuts of random projections" | Ward is cited at L330 (`ward1963hierarchical`) for the same method. `results/h21/best-of-n-null/report.md:29` describes null B as "groups from random projections of m15's own space"; protocol.md gives the Ward cut | **holds**; one cite per method, as for m03 |
| 1643-1646 | r23 | "on 645 of SimLingo's 1,185 test-pool routes" | names SimLingo, cited at L262. The sentence is about our cache of SimLingo's runs, not about the SimLingo paper | **holds** as an attribution; the counts are review r23's, not checked here |
| 1880-1886 | r22 (146), r23 | "That type is set by the two planners' own training code, which `closed-loop-s4/train_arm.sbatch` calls and this repository does not hold" | `train_arm.sbatch:11-14`: "LANE=T: Fail2Drive's team_code/train.py from TF++ checkpoint ..."; "LANE=P: plant_finetune.py from PlanT 2.0 checkpoint 1 (weights only, fresh optimiser)". `closed-loop-s0/plant_finetune.py:5-7` builds "LitHFLM from the checkpoint's own saved config". `git ls-files` finds no `team_code/train.py` and no LitHFLM source | **holds** |
| 1960-1962 | r22 (145) | "none of the high-risk kinds this item names" | the item, L1954-1957: "pretrained language models, image generators, or scraped datasets" | **holds** |
| 355, 637, 650, 1177-1189 (rest), 1286-1292, 1643-1652 (rest), 1987-1989 | r22, r23 | running count, pool-size sentences, best-of-n null, paired H27 counts, rival-fix limitation, new-assets item | name no outside source | not attributions |

## Task 2: r17's open items

| Item | Where we tried (2026-12-13) | Source text | Result |
|---|---|---|---|
| Comment at origin/main `main.tex:1273` ("details and tags in Appendix E", inside Appendix E) | — | Hunk 3 above | **Closed** (e9fd701) |
| **Holm 1979, primary text** | not retried. r10-r17 tried OpenAlex, Crossref, JSTOR, zbMATH, archive.org, Semantic Scholar and web search. The www.ime.usp.br copy is not an authorised host | secondary: Giacalone et al. 2018, PMC6054729 (r16) | **Unreachable, keep hedged.** Both uses (L788, L1567) name the procedure only. The step levels they apply (0.025 for the smaller p of 2 at α = 0.05, L822 and L1571) are as Giacalone et al. state them |
| **Efron 1987 (JASA), primary text** | not retried. r8-r17 tried OpenAlex, Semantic Scholar, JSTOR, Taylor & Francis and web search; DiCiccio and Efron 1996 was behind Project Euclid's bot check in r15, r16 and r17 | abstract, re-read this round through OpenAlex (first read in r8): "The new intervals incorporate an improvement over previously suggested methods, which results in second-order correctness". Efron and Narasimhan 2020, PMC7958418 (r17): "The bca level-α endpoints (Efron, 1987)" | **Unreachable, keep hedged.** Both uses (L1307, L1339) name BCa only |
| **Davison and Hinkley 1997, primary text** | not retried. r12-r17 tried OpenAlex, EPFL Infoscience, CERN, Cambridge Core, Google Books and archive.org; statwww.epfl.ch/davison/BMA failed TLS in r15, r16 and r17 | Hesterberg, TAS 2015, PMC4784504 (r17): "(called "basic bootstrap confidence interval" in Davison and Hinkley 1997)". The book's companion R package `boot`: `basic.ci` returns `2*t0-qq` | **Unreachable, keep hedged.** Both uses (L1307, L1340) name the basic interval only |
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

Abstracts came from OpenAlex in two requests in the second session, `works?filter=doi:...` with the arXiv DOIs and 6
publisher DOIs, and the quotes behind the three fixes were re-fetched in one request in the third session. arXiv's API
(export.arxiv.org) and Semantic Scholar's batch API both returned 429 (rate limited) in the second session. Body text
came from the local PDFs: `docs/source/papers/fail2drive_2604.08535.pdf` and `upstream-99p/papers/simlingo_2503.09594.pdf`.
Quotes are verbatim, and "OA" marks an abstract rebuilt from OpenAlex's inverted index.

| Line | Key | Sentence (claim) | Source text | Verdict |
|---|---|---|---|---|
| 134-136 | `gerstenecker2026fail2drive` | "matches each route with an unseen scenario to an in-distribution twin" | OA: "Each shifted route is matched with an in-distribution counterpart"; "17 new scenario classes" | supported |
| 244-248 | same | "pairs each generalisation route with a base twin on the same road, so that only one targeted change differs"; "100 pairs over 17 scenario types" | PDF p. 4: "By pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change while keeping all other factors fixed"; p. 3: "100 in-distribution/generalization pairs ... the generalization route introduces only the targeted shift while preserving road geometry, spawn points, and traffic goals"; OA "200 routes and 17 new scenario classes" | supported |
| 186-187 | `eyuboglu2022domino` (and the family) | origin/main: "Slice discovery groups the inputs a model gets wrong so that a person can name each group" | Domino OA: "mine input data for slices on which a model performs poorly"; "coherent (i.e. united by a human-understandable concept)". Spotlight OA: "contiguous regions in which the model performs poorly". SliceLine OA: "data slices ... where a trained model performs significantly worse than on the entire training/test data". InfEmbed OA: "groups of test examples -- slices -- on which a model under-performs". PlaneSpot OA: "subsets of the data where an image classifier performs significantly worse". George OA: "estimate subclass labels for the training data via clustering". Only B2T, OA: "captions of mispredicted images" | **overstated**: slices are where a model does worse, not the inputs it gets wrong. **Fixed**: "Slice discovery finds groups of inputs on which a model performs poorly, so that a person can name each group." |
| 187 | `eyuboglu2022domino` | Domino "uses cross-modal embeddings" | OA: "an SDM that leverages cross-modal embeddings and a novel error-aware mixture model" | supported |
| 188 | `deon2022spotlight` | "a general method for deep models" | title: "The Spotlight: A General Method for Discovering Systematic Errors in Deep Learning Models" | supported |
| 189 | `sohoni2020george` | "targets hidden subclasses" | OA: "a method to both measure and mitigate hidden stratification even when subclass labels are unknown" | supported |
| 190 | `sagadeeva2021sliceline` | "finds slices with linear algebra" | OA: "we present an elegant linear-algebra-based enumeration algorithm" | supported |
| 191-193 | `yenamandra2023facts`, `wang2023infembed`, `plumb2023planespot` | "look for slices where a model underperforms" | FACTS OA: "discover underperforming data slices"; InfEmbed and PlaneSpot as above | supported |
| 193-194 | `kim2024b2t` | "takes keywords from captions of the images a model gets wrong" | OA: "we extract common keywords from the captions of mispredicted images" | supported |
| 197-198 | `eyuboglu2022domino` | evaluated on "1,235 settings whose ground-truth slices were generated by a program" | OA: "a quantitative comparison of SDMs across 1,235 slice discovery settings"; PDF p. 4 (r13): "a framework for programmatically generating a large number of realistic slice discovery settings" | supported |
| 202-204 | `gupta2025caption` | "infer failure explanations from the logs of failed trajectories with vision-language reasoning and then cluster them into failure modes" | IROS 2026 OA: "unsupervised discovery of failure taxonomies from large volumes of raw failure logs"; "first infers structured failure explanations from multimodal inputs using vision-language reasoning, then clusters them in the resulting semantic reasoning space, discovering recurring failure modes" | supported |
| 207-208 | `swann2026sparse`, `jin2026eventsae` | SAE features "can be inspected and, in some cases, steered" | Swann OA: "features that are general across episodes and causally steerable"; Jin OA: "event-grounded ranking yields the strongest causal effects on OpenVLA"; "SAE is a sparse but imperfect intervention basis" | supported |
| 209, 414 | `swann2026sparse` | Dr. VLA's per-feature statistics | arXiv HTML 2603.19183v2, Sec. 1 and 3.2 (r13) | supported (r13 text; abstract consistent) |
| 212 | `motzkus2026driving` | "examined end-to-end models" | OA: "integrate unsupervised dictionary learning as a post hoc interpretability module within state-of-the-art driving models" | supported |
| 214-215 | `babu2026depthwise` | origin/main: "probed and pruned the planning token of a driving vision-language-action model" | title: "Depth-Wise Probing and Pruning of the Planning Token in a Driving Vision-Language-Action Model". OA: "we decode the planning token from every one of the 32 decoder layers"; "Ranking decoder layers by the angular deviation they induce in the planning token permits removal of 8 of 32 layers" | **ambiguous**: the words follow the title, but read literally they say the token was pruned, and the paper removes decoder layers. **Fixed**: "probed the planning token of a driving vision-language-action model and pruned its decoder". Same line count |
| 215-216 | `panda2026whatdotheysee` | "interpreted road scenes through such models" | title: "Interpreting Complex Road Scenarios Through the Eyes of Vision-Language-Action Models"; OA: "Applied to the Alpamayo 1 trajectory predictor across 210 nuScenes driving scenes" | supported |
| 216-217 | `tas2025words` | "extracted control vectors from motion transformers" | OA: "we use the directions between hidden states with opposing features to fit control vectors"; "with a focus on motion forecasting" | supported |
| 223-224 | `roboart2025`, `hanselmann2022king`, `wang2021advsim`, `zhang2024chatscene`, `corso2021survey` | "look for new failures rather than group known ones" | RoboART OA: "discovering vulnerabilities of a policy with respect to environmental factors"; KING title: "Generating Safety-Critical Driving Scenarios" (OpenAlex has no abstract); AdvSim OA: "can identify thousands of semantically meaningful safety-critical scenarios"; ChatScene OA: "generate safety-critical scenarios for autonomous vehicles"; Corso OA: "finding disturbances in the environment that cause the system to fail (falsification), finding the most-likely failure, and estimating the probability that the system fails" | supported. Corso also covers estimating failure probability, which is still not grouping |
| 225 | `zhang2023cat` | "trains against adversarial scenarios in closed loop" | OA: "Closed-loop Adversarial Training (CAT)"; "training the agent on safety-critical scenarios that are dynamically generated over time" | supported |
| 226-227 | `safe2025` | "predict that a failure will happen" | OA: "predict a single scalar indicating the likelihood of task failure"; "a failure detector that gives a timely alert" | supported |
| 248-249 | `carla2017` | "the CARLA simulator" | OA: "We introduce CARLA, an open-source simulator for autonomous driving research" | supported |
| 262 | `Renz2025cvpr` | "a vision-language-action driving model" | SimLingo PDF, Fig. 1 caption: "SimLingo is a vision-language-action model unifying the tasks of autonomous driving, vision-language understanding" | supported (primary; earlier rounds used the abstract and Fail2Drive) |
| 274-275 | `jaeger2023hidden`, `zimmerlin2024hidden` | TF++ is "a camera and LiDAR model" | Fail2Drive PDF p. 4: "TransFuser++ [20] fuses LiDAR and camera data using a transformer"; Jaeger PDF p. 7-8 (r14) | supported |
| 284-285 | `hu2023uniad` | "joins perception, prediction and planning in one network" | OA: "modular tasks in sequential order, i.e., perception, prediction, and planning"; "incorporates full-stack driving tasks in one network" | supported |
| 329-330 | `ward1963hierarchical` | "Ward hierarchical clustering" | OA: "A procedure for forming hierarchical groups of mutually exclusive subsets"; "permits their reduction to n − 1 mutually exclusive sets by considering the union of all possible n(n − 1)/2 pairs" | supported |
| 427-428 | `jaccard1912distribution` | intersection over union | p. 39, archive.org OCR (r17) | supported (r17) |
| 436 | `efron1979bootstrap`, `field2007bootstrapping` | the pair bootstrap "resamples pairs, not routes" | Efron OA: "A general method, called the "bootstrap," is introduced". Field and Welsh OA: "the cluster bootstrap gives consistent estimates under both the transformation and the random-effect model" | supported |
| 724, 738-739 | `gerstenecker2025plant2` | PlanT 2.0 "drives from a list of the objects around the car" (uncited at L738) | OA: "a lightweight, object-centric planning transformer"; "The object-level representation enables controlled analysis"; Fail2Drive PDF p. 4: "PlanT 2.0 [16] uses privileged simulator information and a sparse object representation" | supported |
| 846-848, 887-888 | (PlanT, uncited) | "PlanT plans from its object list, and an obstacle that the list leaves out may not be learnable"; "PlanT may not see the obstacles it collides with" | as above; L846 marks the reason as one "which we did not check" | supported as hedged |
| 865 | `jia2024bench2drive` | a Bench2Drive subset | OA: "Its evaluation protocol requires E2E-AD models to pass 44 interactive scenarios ... which sums up to 220 routes" | supported |
| 867-868, 1549-1551 | (Bench2Drive, uncited) | "Bench2Drive's own score drops" the minimum-speed penalty; "Bench2Drive's own scorer gives none" | Bench2Drive README and `statistics_manager.py:37` (r15, quoted in the L864 comment) | supported (r15) |
| 1301-1303, 1331-1332 | `efron1993introduction` | percentile interval | Crossref chapter 13 title; Hesterberg TAS (r17) | supported (r17) |
| 1307, 1339 | `efron1987better` | origin/main L1303: "bias-corrected [Efron 1987]" | OA (r8 and today): "In practice, tricks based on transformations, bias corrections, and so forth, are often used ... The new intervals incorporate an improvement over previously suggested methods". Efron and Narasimhan 2020: "The bca level-α endpoints (Efron, 1987)". `run.py:147-161` computes BCa | **misnamed**: the paper's interval is BCa, and "bias-corrected" alone names the earlier BC interval. **Fixed**: "bias-corrected and accelerated (BCa)". L1339 was already right |
| 1307, 1340 | `davison1997bootstrap` | basic interval | Hesterberg TAS and `boot` (r17) | supported (secondary) |
| 788, 1567 | `holm1979simple` | Holm's step-down levels | Giacalone et al. 2018 (r16) | supported (secondary) |
| 1685-1687 | (uncited) | 25 scenario-runner classes, "8 from CARLA's Leaderboard 2.0, 17 from Fail2Drive" | scenario_runner and Fail2Drive code (r16, L1683 comment) | supported (r16) |

Not attributions, no change: L1338 ("A second check corrected them for that bias"), L1352 ("the bias-corrected reversal")
and L1669 ("A bias correction moves it") describe our own checks in plain words. Each sits next to a line that names
the interval and cites it (L1339-1340, L1670).

## Task 4: metadata of new or edited bib entries

Since r17, only this round edited `refs.bib`.

| Key | Change | Record checked | Verdict |
|---|---|---|---|
| `gupta2025caption` | `@misc` (arXiv) became `@inproceedings`, with booktitle "IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)", pages 14577--14584, year 2026 and doi 10.1109/IROS61738.2026.11777128. eprint kept; the note keeps v1's title | Crossref `works/10.1109/iros61738.2026.11777128` (fetched in the second session and again in the third): type proceedings-article; title "Unsupervised Discovery of Failure Taxonomies from Deployment Logs"; authors Aryaman Gupta, Yusuf Umut Ciftci, Somil Bansal; container "2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)"; page 14577-14584; published 2026-09; IEEE | **match**. The booktitle form follows `gerstenecker2026fail2drive` |
| `holm1979simple`, `efron1987better`, `davison1997bootstrap` | comments only (b491a7b) | — | no field changed |

The field-by-field diff against `docs/paper/refs.bib` (origin/main) gives 20 the same, 11 different and 7 only here.
The 11: `Renz2025cvpr`, `babu2026depthwise`, `gerstenecker2026fail2drive`, `gupta2025caption`, `hanselmann2022king`,
`jia2024bench2drive`, `jin2026eventsae`, `safe2025`, `swann2026sparse`, `zhang2024chatscene`, `zimmerlin2024hidden`.
The `main.tex` header (L16-20) and the `refs.bib` header (L8-9) now say so.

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

`tectonic -X compile main.tex --keep-logs` for this branch and for `git archive origin/main`, run again in the third
session after its comment edit.

| | this branch | origin/main |
|---|---|---|
| pages | 23 | 23 |
| undefined references (`main.log`) | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 |
| `[?]` in the text | 0 | 0 |
| overfull boxes | 0 | 0 |
| underfull boxes | 5 | 5 |
| body ends (Section 6, "Proxy and simulator" item) | page 9, non-empty line 38 | page 9, non-empty line 38 |
| References start | page 9, non-empty line 40 | page 9, non-empty line 40 |

The 5 underfull boxes are the same paragraphs on both: three in the paragraph at `main.tex` lines 1018-1028 (origin/main
1015-1025), one at lines 395-398 (origin/main 392-395) and one `\vbox` while the output routine is active.

Page by page (text md5), only pages 2, 10 and 15 differ:
- **Page 2.** The slice-discovery sentence rewraps the paragraph, which keeps its 13 lines; "Gupta et al. [2026]"; the
  Babu clause, whose paragraph keeps its 6 lines.
- **Page 10.** The Gupta reference grows from 2 lines to 3, inside the page.
- **Page 15.** "bias-corrected and accelerated (BCa)"; the paragraph keeps its 7 lines.

A first try at the Babu fix ("at each of its 32 decoder layers and removed 8 of those layers") added a line, which
shifted pages 2-20 and added 2 underfull boxes. It was replaced by "pruned its decoder". The PDF was copied to
`docs/mock-paper/neurips/mock-paper-neurips.pdf` in e9fd701. The third session's rebuild has the same text as that
file on every page (`pdftotext` output identical), because the later changes are comments only, so the PDF was not
copied again.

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

Second session:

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
git archive origin/main docs/mock-paper | tar -x -C $TMPDIR/np-base18/src
tectonic -X compile main.tex --outdir $TMPDIR/np-base18 --keep-logs      # in the archived copy
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-r18 --keep-logs
cp $TMPDIR/np-r18/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
```

Third session (`S` is the session scratchpad):

```bash
UA='cite-check/1.0 (generic)'
git fetch origin; git merge origin/lw/20261213-160251-18555
git log --oneline 40db93c..origin/main -- docs/mock-paper/                                       # empty
git diff -U0 d22fa15 origin/main -- docs/mock-paper/neurips/main.tex | grep -v '^[-+] *%'        # Task 1 recount
grep -n '\\cite' docs/mock-paper/neurips/main.tex | grep -v '^[0-9]*: *%'                         # current lines
grep -o '\\cite[pt]*{[^}]*}' main.tex | sed 's/.*{//;s/}//' | tr ',' '\n' | sort | uniq -c       # 38 keys, 46 uses
curl -s -A "$UA" https://api.crossref.org/works/10.1109/iros61738.2026.11777128 -o $S/dl/gupta.json
curl -s -A "$UA" "https://api.openalex.org/works?filter=doi:10.48550/arxiv.2608.07361|10.1145/3531146.3533240|10.48550/arxiv.2203.14960|10.1145/3448016.3457323|10.52202/075280-1809|10.48550/arxiv.2011.12945|10.1109/cvpr52733.2024.01054|10.1080/01621459.1987.10478410&select=doi,title,abstract_inverted_index&per-page=50" -o $S/dl/oa.json
python -I $S/abs.py $S/dl/gupta.json $S/dl/oa.json "<9 quoted phrases>"                          # 9 of 9 found
git show origin/main:docs/paper/refs.bib > $S/paper-refs.bib
python -I $S/bibdiff.py docs/mock-paper/neurips/refs.bib $S/paper-refs.bib                        # 20 / 11 / 7
python -I $S/bibdiff.py <(git show origin/main:docs/mock-paper/neurips/refs.bib) $S/paper-refs.bib   # 21 / 10 / 7
git archive origin/main docs/mock-paper | tar -x -C $TMPDIR/r18b/base/src
(cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/r18b/head --keep-logs)
(cd $TMPDIR/r18b/base/src/docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/r18b/base --keep-logs)
pdfinfo main.pdf; grep -c -i undefined main.log; grep -c -i warning main.blg; grep -c -i overfull main.log; grep -c -i underfull main.log
pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt
for i in 1..23: pdftotext -f $i -l $i -layout main.pdf - | md5                                   # pages 2, 10, 15 differ
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf committed.txt; cmp committed.txt head/main.txt   # same
PYTHONPATH=src python scripts/check_sealed_imports.py   # ok: 36 files clean
PYTHONPATH=src python -m pytest -q   # 1090 passed, 35 failed, 43 skipped, 1 xfailed
# the 35 failures are in test_export_activations (KeyError 'score_composed'), test_j10_hmmfisher and
# test_slow_watchdog (sandbox refuses writes to /tmp), test_savio_runtime (no free port) and test_submit
# (submit.sh exits 1 here); this branch differs from origin/main only in docs/mock-paper/ and this report
```
