# Citation audit round 36: NeurIPS mock paper, claims against the sources' own words, 2026-12-20

Scope: every `\citep` and `\citet` in `docs/mock-paper/neurips/main.tex`. For each use, the exact claim the sentence
makes about the cited work was set against that work's own words: the evidence ledger
`upstream-99p/docs/CITATION_AUDIT.md`, `docs/step0-trackA-findings.md`, and, where neither covers the specific claim,
the paper itself (arXiv API abstract, arXiv HTML full text, or a publisher record). Round 34 checked the citing
sentences against the ledger and round 35 checked `refs.bib` field by field; this round goes one level deeper. Worker
branch `lw/20261220-205439-24061` at 025cee27. **Line numbers are those of `main.tex` at 012d44bc** (its last change,
review r44). **No file under `docs/mock-paper/` was edited** (review r45 owns it). `docs/paper/`, `gaps/sealed/` and
UniAD files were not read or touched; for UniAD only the public arXiv abstract of the cited paper (2212.10156) was read.

Status: done.

## Counts

- **40 citation commands, 47 key uses, 39 distinct keys** (same as round 34).
- **Verdicts: 47 S, 0 P, 0 U, 0 W.** S = the source says this; P = the claim is stronger, broader or more specific
  than the source; U = no evidence found; W = the source says otherwise.
- **Evidence level of the 47 S verdicts.** 39 rest on the source's own words read today (sources reached: 30 arXiv
  abstracts from the API, 8 arXiv HTML full texts, 5 OpenAlex abstracts, 1 Crossref chapter record). 4 rest on the
  project's earlier direct reads of the source: Swann et al. §3.2 twice (`docs/step0-trackA-findings.md:43`, with the
  abstract today), Jaccard p. 39 (round 7) and SliceLine's title (ledger and round 35's Crossref record). 4 rest
  partly on a secondary record for a method's *name* (BCa twice, the "basic" interval twice; see Unverified). None of
  the 4 is a P: each names a method the source is known for, and no record contradicts it.
- **7 attributed claims in sentences without a citation command** (a number or a description of a cited work in the
  next sentence) were also checked: all S, one of them on secondary evidence (Holm's step levels).
- **Words given extra care.** No citing sentence uses "first", "shows" or "standard" about a cited work. "only" appears
  once ("only one targeted change", L263): S. Numbers attributed to others that are printed: 1,235 (Domino), 100
  pairs and 17 types (Fail2Drive): all S. Gupta et al.'s 46%, 18% and 34% are not printed; "beat as much uniform
  data" is S.
- **Proposals for review round 46: none required.** One optional note (N1) on an uncited sentence.

## Table: every citation use

Source codes: A = arXiv API abstract (today), H = arXiv HTML full text (today), O = OpenAlex abstract (today), C =
Crossref record (today), L = ledger `upstream-99p/docs/CITATION_AUDIT.md`, F = `docs/step0-trackA-findings.md`,
R*n* = audit round *n*'s direct read of the source, 2 = secondary record.

| # | Line | Key | Claim made about the work (exact words) | The source's own words | Src | V |
|---|---|---|---|---|---|---|
| 1 | L141 | `gerstenecker2026fail2drive` | "it matches each route with an unseen scenario to an in-distribution twin" | "Each shifted route is matched with an in-distribution counterpart"; "17 new scenario classes" | A, L:235 | S |
| 2 | L199 | `eyuboglu2022domino` | "Domino uses cross-modal embeddings" | "we present Domino, an SDM that leverages cross-modal embeddings" | A | S |
| 3 | L200 | `deon2022spotlight` | "Spotlight is a general method for deep models" | title "A General Method for Discovering Systematic Errors in Deep Learning Models"; "models spanning computer vision, NLP, and recommender systems" | A | S |
| 4 | L201 | `sohoni2020george` | "George targets hidden subclasses" | "We propose GEORGE, a method to both measure and mitigate hidden stratification even when subclass labels are unknown" | A | S |
| 5 | L202 | `sagadeeva2021sliceline` | "SliceLine finds slices with linear algebra" | title "SliceLine: Fast, Linear-Algebra-based Slice Finding for ML Model Debugging" | L:307, C (r35) | S |
| 6 | L203 | `yenamandra2023facts` | "look for slices where a model underperforms" | "to discover underperforming data slices" | A | S |
| 7 | L203 | `wang2023infembed` | as above | "groups of test examples -- slices -- on which a model under-performs" | A | S |
| 8 | L204 | `plumb2023planespot` | as above | "subsets of the data where an image classifier performs significantly worse" | A | S |
| 9 | L205 | `kim2024b2t` | "takes keywords from captions of the images a model gets wrong" | "we extract common keywords from the captions of mispredicted images" | A | S |
| 10 | L216 | `gupta2025caption` | "who infer failure explanations from failure logs with vision-language reasoning, cluster them into failure modes and compare these with expert-defined ones" | "raw failure logs"; "first infers structured failure explanations from multimodal inputs using vision language reasoning, then clusters them ... discovering recurring failure modes"; Fig. 4 "Heatmaps showing semantic similarity between the RoboFail expert-defined failure modes (columns) and the discovered clusters (rows)" (manipulation only, which the sentence does not deny) | A, H | S |
| 11 | L222 | `swann2026sparse` | SAE features "can be inspected and, in some cases, steered" | "features that are general across episodes and causally steerable"; "amplifying general and semantic features induces behaviors consistent with their meanings" | A | S |
| 12 | L222 | `jin2026eventsae` | as above | §4.4 "Real-Robot Demonstration and Steering Safety"; App. "feature amplification can adjust robot motion"; abstract "SAE is a sparse but imperfect intervention basis: usability varies with architecture and intervention site" (fits "in some cases") | A, H | S |
| 13 | L223 | `swann2026sparse` | "The per-feature statistics of Dr. VLA are the basis of our B7 rival; using them as a signal for failure groups is our construction" | "Four per-feature stats: episode coverage c, mean onset count ō ..., mean peak activation ā, relative run length ℓ̄_r" (§3.2-3.3); "Dr. VLA never uses memorized-feature concentration as a gap signal. That is the PRD's construction"; abstract "We propose a metric to categorize features as general transferable primitives or episode-specific memorizations" | F:43, F:56, A | S |
| 14 | L226 | `motzkus2026driving` | "interpretability work has examined end-to-end models" | "we integrate unsupervised dictionary learning as a post hoc interpretability module within state-of-the-art driving models"; title "... End2End Autonomous Driving Models" | A | S |
| 15 | L229 | `babu2026depthwise` | "probed the planning token of a driving vision-language-action model and pruned its decoder" | "We study a representative driving VLA whose entire plan is carried by a single planning token"; "command-probe accuracy reaches 97.7%"; "permits removal of 8 of 32 layers"; §1 "prune the decoder" | A, H | S |
| 16 | L230 | `panda2026whatdotheysee` | "interpreted road scenes through such models" | title "Interpreting Complex Road Scenarios Through the Eyes of Vision-Language-Action Models" | A | S |
| 17 | L231 | `tas2025words` | "extracted control vectors from motion transformers" | "we use the directions between hidden states with opposing features to fit control vectors"; "with a focus on motion forecasting" | A | S |
| 18 | L239 | `roboart2025` | "look for new failures rather than group known ones"; "All but the survey also train on what they find" | "discovering vulnerabilities of a policy with respect to environmental factors"; "fine-tuning with data collected under conditions predicted to be adverse boosts baseline performance by 2-7x" | A, F:155 | S (note N2) |
| 19 | L239 | `hanselmann2022king` | as above | "KING, which generates safety-critical driving scenarios"; "After fine-tuning on this new data, we show that the policy becomes better at avoiding collisions" | A | S |
| 20 | L239 | `wang2021advsim` | as above | "can identify thousands of semantically meaningful safety-critical scenarios"; "can be further improved by training them with scenarios generated by AdvSim" | A | S |
| 21 | L239 | `zhang2024chatscene` | as above | "to generate safety-critical scenarios for autonomous vehicles"; "by using our generated safety-critical scenarios to fine-tune different RL-based autonomous driving models" | A | S |
| 22 | L239 | `corso2021survey` | looks for new failures; is "the survey" that trains nothing | "finding disturbances in the environment that cause the system to fail (falsification)"; "this work provides a survey of state-of-the-art safety validation techniques" | A | S |
| 23 | L241 | `zhang2023cat` | trains on what it finds "in closed loop" | "CAT aims to continuously improve the safety of driving agents by training the agent on safety-critical scenarios that are dynamically generated over time" | A | S |
| 24 | L241 | `do2026sphinx` | trains on what it finds "from a vision-language model's account of a driving policy's failures" | "we use a vision language model to rationalize and criticize failure modes of the current policy. These critics are then used to generate targeted adversarial scenarios for policy retraining" | A, F:227 | S |
| 25 | L243 | `gupta2025caption` | "whose targeted data beat as much uniform data in indoor navigation" | §VI-B "For the indoor navigation system ... The policy is then fine-tuned on the dataset containing 40K additional samples. Consequently, failure rates in sampled trajectories reduce from 46% to 18% ... fine-tuning with an equal number of uniformly collected samples reduces the failure rate only to 34%" | H, F:229 | S |
| 26 | L244 | `safe2025` | SAFE predicts "failure, not its cause" | "predict a single scalar indicating the likelihood of task failure" | A | S |
| 27 | L264 | `gerstenecker2026fail2drive` | "pairs each generalisation route ... with a base twin on the same road, so that only one targeted change differs between them" | §3 "the generalization route introduces only the targeted shift while preserving road geometry, spawn points, and traffic goals"; §1 "location and traffic conditions are held constant, and only the targeted shift is varied" | H | S |
| 28 | L267 | `carla2017` | "All driving runs in the CARLA simulator" | "We introduce CARLA, an open-source simulator for autonomous driving research"; Fail2Drive H: "Fail2Drive includes a modified build of CARLA 0.9.15" | A, L:295 | S |
| 29 | L282 | `Renz2025cvpr` | SimLingo is "a vision-language-action driving model" | Fig. 1 "SimLingo is a vision-language-action model unifying the tasks of autonomous driving, vision-language understanding and language-action alignment" | H | S |
| 30 | L295 | `jaeger2023hidden` | TF++ is "a camera and LiDAR model" | "we develop TF++" (A); "we reproduce TransFuser ... a 360° field of view (FOV) LiDAR" (H) | A, H, L:227 | S |
| 31 | L295 | `zimmerlin2024hidden` | as above | "the default regnety_032 architecture of TF++ for the image and LiDAR perception modules" | H | S |
| 32 | L305 | `hu2023uniad` | UniAD "joins perception, prediction and planning in one network" | "modular tasks in sequential order, i.e., perception, prediction, and planning"; "UniAD, a comprehensive framework up-to-date that incorporates full-stack driving tasks in one network" | A (2212.10156) | S |
| 33 | L355 | `ward1963hierarchical` | "builds a Ward hierarchical clustering" (method name) | "A procedure for forming hierarchical groups of mutually exclusive subsets ... selecting a union having a maximal value for the functional relation, or objective function" | O | S |
| 34 | L458 | `swann2026sparse` | B7 uses latent statistics "after Dr. VLA" | as row 13 | F:43, A | S |
| 35 | L471 | `jaccard1912distribution` | overlap "of two sets is the size of their intersection over the size of their union" | p. 39: "The ratio of the number of species common to two districts ... to the total number of species collected in the two districts together ..., i.e., their coefficient of community" | R7 (archive.org scan) | S |
| 36 | L480 | `efron1979bootstrap` | "The pair bootstrap ... resamples pairs, not routes" (the bootstrap) | "A general method, called the 'bootstrap,' is introduced" | O | S |
| 37 | L480 | `field2007bootstrapping` | as above (resampling clusters) | "the cluster bootstrap gives consistent estimates under both the transformation and the random-effect model" | O | S |
| 38 | L806 | `gerstenecker2025plant2` | "Lane P retrains PlanT 2.0" | "We introduce PlanT 2.0, a lightweight, object-centric planning transformer"; "We open-source our code and model" | A | S |
| 39 | L870 | `holm1979simple` | "the two lanes' H1 tests are Holm-corrected" | "a simple and widely applicable multiple test procedure of the sequentially rejective type, i.e. hypotheses are rejected one at a tine until no further rejections can be done" | O | S |
| 40 | L948 | `jia2024bench2drive` | "On a Bench2Drive subset (H4)" | "Its evaluation protocol requires E2E-AD models to pass 44 interactive scenarios ... which sums up to 220 routes" | A | S |
| 41 | L1516 | `efron1993introduction` | "m23's percentile interval" | chapter 13 "Confidence intervals based on bootstrap percentiles", pp. 168-177 (Crossref 10.1007/978-1-4899-4541-9_13) | C | S |
| 42 | L1520 | `efron1987better` | "bias-corrected and accelerated (BCa)" intervals | "tricks based on transformations, bias corrections, and so forth ... The bootstrap confidence intervals discussed in this article automatically incorporate such tricks"; name: R `boot.ci` "the adjusted bootstrap percentile (BCa) interval" | O, 2 | S |
| 43 | L1520 | `davison1997bootstrap` | "basic intervals" | R `boot.ci` (the book's companion package): "the basic bootstrap interval ... The formulae on which the calculations are based can be found in Chapter 5 of Davison and Hinkley (1997)" | 2 | S |
| 44 | L1558 | `efron1993introduction` | "m23 percentile intervals" | as row 41 | C | S |
| 45 | L1565 | `efron1987better` | "1.54 (BCa)" | as row 42 | O, 2 | S |
| 46 | L1566 | `davison1997bootstrap` | "1.44 (basic bootstrap)" | as row 43 | 2 | S |
| 47 | L1824 | `holm1979simple` | "corrects the two lanes' H1 tests with Holm's method" | as row 39 | O | S |

## Attributed claims in sentences without a citation command

| Line | Work | Claim | The source's own words | V |
|---|---|---|---|---|
| L209-L210 | Domino (cited L199) | "Domino was evaluated on 1,235 settings whose ground-truth slices were generated by a program" | A: "a quantitative comparison of SDMs across 1,235 slice discovery settings"; "Domino accurately identifies 36% of the 1,235 slices"; R13 (PDF p. 4): "a framework for programmatically generating a large number of realistic slice discovery settings" | S |
| L211-L212 | the nine slice works | "Unlike all of these, our unit is a closed-loop route, not a single input" | Their abstracts name per-input data only: images, medical images and time series (Domino); vision, NLP and recommender systems (Spotlight); image classification (George, FACTS, PlaneSpot, B2T); test examples (InfEmbed) | S |
| L231-L232 | Swann, Jin, Motzkus, Babu, Panda, Tas | "We found none of these scoring the recovery of known failure groups." | A report of a search, not a claim about the literature. R13 keyword scan of all six; R14 full reads of Babu, Panda, Tas; F:184 Jin "Not failure-conditioned, no planted or known ground truth, no repair"; F:228 Motzkus "No failure-conditioned discovery, no planted truth". Babu's per-family errors (H: "no family-specific degradation is statistically resolved") score categories, not group recovery | S |
| L266 | Fail2Drive | "It has 100 pairs over 17 scenario types." | H: "we introduce 100 in-distribution/generalization pairs"; "We introduce 17 novel scenario classes" | S |
| L820 | PlanT 2.0 | "drives from a list of the objects around the car" | A: "object-centric planning transformer"; "the input can be easily perturbed (e.g., by changing the location or adding or removing certain objects), in contrast to sensor-based models" | S |
| L949-L951 | Bench2Drive | "Our runners keep CARLA Leaderboard 2.0's minimum-speed penalty, which Bench2Drive's own score drops." | H §3.3: "Speed check is now performed every 5% of the total route length, and it is excluded from the driving score calculation"; App. F, Table 7, "the penalty score of each infraction designed by Leaderboard v2": "Too Slow 0.70 Fail to maintain a suitable speed with surrounding vehicle" | S |
| L904, L1828 | Holm 1979 | "Holm's first step tests it at 0.025"; "misses the first step's 0.025 ... the unreached second step's level" | Abstract (O) gives only the sequential rejection. Step levels from a secondary record: Wikipedia, "test whether P_k ≤ α/(m+1−k)" (with m = 2: 0.025, then 0.05) | S, secondary |

## Proposals for review round 46

**None required**: no use is P, U or W.

Optional notes for the owner (not faults; no replacement required):

- **N1 (uncited sentence, L197-L198).** "Slice discovery finds groups of inputs on which a model performs poorly, so that
  a person can name each group." The naming aim is the sources' own for Domino ("united by a human-understandable
  concept"), PlaneSpot (same words) and B2T ("a clear group naming for bias discovery"). George's stated aim is
  robustness ("measure and mitigate hidden stratification"), and FACTS's is mitigation ("to inform downstream bias
  mitigation strategies"). If the owner wants the sentence to cover those two, one option is "Slice discovery finds
  groups of inputs on which a model performs poorly, often so that a person can name each group." It is 6
  characters longer, so check the line break before using it.
- **N2 (carried from round 34, L239-L240).** RoboART fits "train on what they find" most loosely: it fine-tunes on new
  hardware data "collected under conditions predicted to be adverse", not on its edited images. That is still
  training on what it finds, the adverse conditions. No change.

## Unverified

1. **Holm 1979, body text.** The step levels α/k and α/(k−1) (L904, L1828) rest on a secondary record (Wikipedia,
   read today). The primary text is behind a JSTOR bot check (round 35), and no authorised open copy is known. This
   item has been open since round 10.
2. **Davison and Hinkley 1997, the name "basic".** It rests on the book's companion R package (`boot.ci` help,
   read today at rdrr.io) and on Hesterberg 2015 (`refs.bib` comment). The book's own wording is unread.
3. **Efron 1987, the words "accelerated" and "BCa".** The abstract (OpenAlex, today) gives "bias corrections" and an
   "improvement over previously suggested methods", but not the name. The name rests on `boot.ci` (today) and on
   Hall 1988 and zbMATH (rounds 8-9).
4. **Efron and Tibshirani 1993.** The chapter title only (Crossref, today); the text is unread.
5. **Re-used direct reads, not repeated today.** Domino's "programmatically generating" (round 13, PDF p. 4; PDFs are
   out of scope for this round). Jaccard's p. 39 (round 7, archive.org scan). Swann et al. §3.2 statistics
   (`docs/step0-trackA-findings.md`, PDF read 2026-10-01; round 13, arXiv HTML). The absence claim at L231 (round 13
   scan, round 14 full reads).
6. **Abstract-only today:** KING, AdvSim, ChatScene, CAT, Corso, SAFE, SPHINX, George, Spotlight, FACTS, InfEmbed,
   PlaneSpot, B2T, Motzkus, Panda, Tas, PlanT 2.0, CARLA, UniAD. Each claim is one the abstract itself makes, so a
   full read could not turn an S into a W. It could only add context.

## Commands

```bash
git log --oneline -1 -- docs/mock-paper/neurips/main.tex          # 012d44bc
grep -no '\\cite[pt]*{[^}]*}' docs/mock-paper/neurips/main.tex     # 40 commands, 47 uses, 39 keys
sed -n '<ranges>p' docs/mock-paper/neurips/main.tex               # each citing sentence and its neighbours
grep -n -i -E '<keys>' upstream-99p/docs/CITATION_AUDIT.md; cat docs/step0-trackA-findings.md
curl "https://export.arxiv.org/api/query?id_list=<29 ids>&max_results=60"   # 29 of 29 returned
curl "https://export.arxiv.org/api/query?id_list=2306.07957"
curl -L https://arxiv.org/html/{2604.08535v1,2503.09594v1,2406.03877v3,2506.06570v4,2608.07361v1,2306.07957,2412.09602v2,2605.17204v2}
curl "https://api.openalex.org/works/{W2121044470,doi:10.1080/01621459.1963.10500845,doi:10.1214/aos/1176344552,doi:10.1111/j.1469-8137.1912.tb05611.x}?select=title,publication_year,abstract_inverted_index"
python: urllib https://api.openalex.org/works/doi:{10.1080/01621459.1987.10478410,10.1111/j.1467-9868.2007.00593.x}
curl https://api.crossref.org/works/10.1007/978-1-4899-4541-9_13
curl -L https://rdrr.io/cran/boot/man/boot.ci.html
curl -L "https://en.wikipedia.org/w/index.php?title=Holm%E2%80%93Bonferroni_method&action=raw"
python scripts/check_sealed_imports.py
```
