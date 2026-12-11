# Citation verification ledger, 2026-11-20

Scope: the unverified Part 2 of `docs/paper/refs.bib` (12 entries; the task said 13, but the file had 12 at commit b88db53), plus a spot check of 5 audit-verified Part 1 entries. Sources: the Crossref, OpenAlex and arXiv public APIs only, generic User-Agent, no personal details. No source refused: no HTTP 429, 403 or bot check was seen. OpenAlex and Crossref sometimes cut a response short (`IncompleteRead`); those requests were retried after a pause and then succeeded.

"Verified" here means the API record and the bib entry agree on title, authors, year and venue. It says nothing about what the paper claims. Content claims are in the second half of this file.

## Part 2: the formerly unverified entries

| Key | API record (title; authors; year; venue; id) | Bib before | Fix applied | Verdict |
|---|---|---|---|---|
| `hu2023uniad` | Crossref: "Planning-oriented Autonomous Driving"; Hu, Yang, Chen, Li, Sima, Zhu, Chai, Du, Lin, Wang, Lu, Jia, Liu, Dai, Qiao, Li (16); 2023; CVPR 2023, pp. 17853-17862; doi 10.1109/cvpr52729.2023.01712. OpenAlex W4386076400 agrees | Title, authors, venue, year matched | Added pages and DOI; dropped the "from memory" note | verified crossref |
| `gupta2025caption` | arXiv 2506.06570v4: "Unsupervised Discovery of Failure Taxonomies from Deployment Logs"; Aryaman Gupta, Yusuf Umut Ciftci, Somil Bansal; first posted 2025-06-06; no journal_ref. v1 title: "Enhancing Robot Safety via MLLM-Based Semantic Interpretation of Failure Data". Not found by title in Crossref or OpenAlex | Placeholder title, surnames only | Real title, full names, note on the v1 title | verified arxiv |
| `yenamandra2023facts` | Crossref: "FACTS: First Amplify Correlations and Then Slice to Discover Bias"; Yenamandra, Ramesh, Prabhu, Hoffman; 2023; ICCV 2023, pp. 4771-4781; doi 10.1109/iccv51070.2023.00442. OpenAlex W4390872142 and arXiv 2309.17430 ("Accepted to ICCV 2023") agree | Title incomplete, "and others" | Full title, four authors, pages, DOI | verified crossref |
| `kim2024b2t` | Crossref: "Discovering and Mitigating Visual Biases Through Keyword Explanation"; Younghyun Kim, Sangwoo Mo, Minkyu Kim, Kyungmin Lee, Jaeho Lee, Jinwoo Shin; 2024; CVPR 2024, pp. 11082-11092; doi 10.1109/cvpr52733.2024.01054. OpenAlex W4402727755 and arXiv 2301.11104 ("CVPR 2024") agree | Placeholder title, "and others" | Real title, six authors, pages, DOI; B2T name moved to a note | verified crossref |
| `wang2023infembed` | Crossref: "Error Discovery By Clustering Influence Embeddings"; Fulton Wang, Julius Adebayo, Sarah Tan, Diego Garcia-Olano, Narine Kokhlikyan; 2023; Advances in Neural Information Processing Systems 36, pp. 41765-41777; doi 10.52202/075280-1809. arXiv 2312.04712 ("NeurIPS 2023 conference paper") agrees | Placeholder title, "and others" | Real title, five authors, volume, pages, DOI | verified crossref |
| `plumb2023planespot` | arXiv 2207.04104v3: "Towards a More Rigorous Science of Blindspot Discovery in Image Classification Models"; Gregory Plumb, Nari Johnson, Ángel Alexander Cabrera, Ameet Talwalkar; journal_ref "TMLR 2023"; OpenReview MaDvbLaBiF. OpenAlex W4285070034: TMLR, year 2022 (the arXiv year), DOI is the arXiv DOI. Not found in Crossref by title | Placeholder title, "and others" | Real title, four authors, OpenReview URL; year kept at 2023 per journal_ref | verified arxiv |
| `abid2018cpca` | Crossref: "Exploring patterns enriched in a dataset with contrastive principal component analysis"; Abid, Zhang, Bagaria, Zou; 2018; Nature Communications 9(1); doi 10.1038/s41467-018-04608-8. OpenAlex W2805695370 gives article number 2134 | Matched | Added number 1; dropped note | verified crossref |
| `hennig2007stability` | Crossref: "Cluster-wise assessment of cluster stability"; Christian Hennig; issued 2007-09; Computational Statistics & Data Analysis 52(1):258-271; doi 10.1016/j.csda.2006.11.025. OpenAlex gives year 2006 (online date) | Matched | Dropped note | verified crossref |
| `smyth1996hmm` | OpenAlex W2132875213: "Clustering Sequences with Hidden Markov Models"; Padhraic Smyth; 1996; Neural Information Processing Systems, vol. 9, pp. 648-654; no DOI. Crossref title search did not find it | Matched | Title case and note | verified openalex |
| `ward1963hierarchical` | Crossref: "Hierarchical Grouping to Optimize an Objective Function"; Joe H. Ward; 1963; JASA 58(301):236-244; doi 10.1080/01621459.1963.10500845. OpenAlex W2016381774 agrees (it lists only first page) | Matched | Added DOI; dropped note | verified crossref |
| `efron1979bootstrap` | Crossref: "Bootstrap Methods: Another Look at the Jackknife"; B. Efron; 1979; The Annals of Statistics 7(1):1-26; doi 10.1214/aos/1176344552. OpenAlex W2117897510 agrees | Matched | Added DOI; dropped note | verified crossref |
| `oquab2024dinov2` | arXiv 2304.07193v2: "DINOv2: Learning Robust Visual Features without Supervision"; Oquab and 25 others; posted 2023-04-14; no journal_ref. OpenAlex W4366208220: TMLR, year 2023. Not found in Crossref by title | Year 2024, "and others" | All 26 authors, arXiv id, year 2023 per OpenAlex. No API gave the TMLR publication date, so if the TMLR year matters it is still unchecked. The key keeps "2024" so nothing that names it breaks | verified arxiv (venue via openalex; TMLR year unverified) |

## Part 1: spot check of 5 audit-verified entries

| Key | API record | Match |
|---|---|---|
| `kuhn1955hungarian` | Crossref: "The Hungarian method for the assignment problem"; H. W. Kuhn; 1955; Naval Research Logistics Quarterly 2(1-2):83-97; doi 10.1002/nav.3800020109 | Yes |
| `corso2021survey` | Crossref: "A Survey of Algorithms for Black-Box Safety Validation of Cyber-Physical Systems"; Corso, Moss, Koren, Lee, Kochenderfer; 2021; JAIR 72; doi 10.1613/jair.1.12716. Crossref returns no pages, so 377-428 is not checked | Yes |
| `campello2013hdbscan` | Crossref: "Density-Based Clustering Based on Hierarchical Density Estimates"; Campello, Moulavi, Sander; 2013; Lecture Notes in Computer Science, pp. 160-172; doi 10.1007/978-3-642-37456-2_14. Crossref gives no volume, so 7819 is not checked | Yes |
| `sagadeeva2021sliceline` | Crossref: "SliceLine: Fast, Linear-Algebra-based Slice Finding for ML Model Debugging"; Sagadeeva, Boehm; 2021; SIGMOD 2021, pp. 2290-2299; doi 10.1145/3448016.3457323. OpenAlex W3173326111 agrees | Yes |
| `Renz2025cvpr` | arXiv 2503.09594v1: "SimLingo: Vision-Only Closed-Loop Autonomous Driving with Language-Action Alignment"; Renz, Chen, Arani, Sinavski; comment "CVPR 2025". arXiv gives no pages, so 11993-12003 is not checked | Yes |

### Seen in passing and not changed (Part 1 is copied from the audit)

The arXiv batch also returned records for other Part 1 entries. These differences were seen and left alone. The orchestrator can decide on them.

- `jin2026eventsae`: arXiv 2605.17204v2 has the comment "NeurIPS 2026 camera-ready version". The bib still says arXiv preprint.
- `babu2026depthwise`: arXiv 2608.07361 has the comment "Accepted at the 6th DriveX Workshop ... ECCV 2026". The bib says arXiv preprint.
- `jaeger2023hidden`: OpenAlex W4390872706 gives ICCV 2023, pp. 8206-8215, doi 10.1109/iccv51070.2023.00757. The bib has no pages and no DOI.
- `zimmerlin2024hidden`: OpenAlex W4405355500 has only the arXiv preprint 2412.09602, posted December 2024. The bib says CVPRW 2024, and no API confirmed that venue.
- `zhang2023cat`: OpenAlex W4387838419 has only the arXiv preprint 2310.12432. The CoRL/PMLR venue in the bib is not confirmed by these APIs.
- `swann2026sparse`: arXiv lists "Monroe Kennedy", and the bib has "Kennedy III, Monroe". The two names agree in substance.

## Claims in the text about cited papers

Legend: **abstract: yes** means the claim can be checked from title or abstract, and the abstract supports it. **abstract: partly** means part of the claim is supported and the rest needs the paper. **PDF** means the API metadata cannot check it. No claim text was changed.

### `docs/paper/related.tex`

| Claim | Paper | Checkable from metadata? |
|---|---|---|
| Pairs each unseen scenario with an in-distribution twin | Fail2Drive | abstract: yes ("Each shifted route is matched with an in-distribution counterpart") |
| ... "on the same road" | Fail2Drive | PDF (not in abstract) |
| SimLingo's sharpest drop is on PedestriansOnRoad, attributed to following a nonexistent car or cyclist | Fail2Drive | PDF (sourced to trackA A2) |
| Closed-loop driving benchmark on CARLA | Bench2Drive | abstract: yes (closed-loop E2E-AD benchmark; CARLA named in the abstract) |
| CARLA is the simulator the pools were driven in | CARLA | Our fact, not a claim about the paper |
| TransFuser++ is the first held-out model | Jaeger 2023 | abstract: partly (the abstract introduces "TF++"); held-out status is ours |
| Discovers systematic errors with cross-modal embeddings | Domino | abstract: yes |
| General method for discovering systematic errors in deep models | Spotlight | abstract: yes (title) |
| Targets hidden subclasses inside coarse classes | George | abstract: yes ("hidden stratification", unlabeled subclasses) |
| Finds slices for model debugging with linear algebra | SliceLine | abstract: yes |
| SAE features on VLA policies can be inspected and in some cases steered | Swann; Jin | abstract: yes for both (Swann: "causally steerable"; Jin: interventions with causal effects) |
| Dr. VLA's per-feature statistics separate general features from episode-specific ones | Swann | abstract: partly ("a metric to categorize features as general transferable primitives or episode-specific memorizations"); "per-feature statistics" needs the PDF |
| Interpretability work on end-to-end driving models | Motzkus | abstract: yes (title) |
| Probed and pruned the planning token of a driving VLA | Babu | abstract: yes (title) |
| Interpreted road scenes through VLA models | Panda | abstract: yes (title) |
| Extracted control vectors from motion transformers | Tas | abstract: yes (title) |
| Linear probes | Alain | abstract: yes (title) |
| None of these scores the recovery of known failure groups | all of the above | PDF (a claim of absence; an abstract cannot settle it) |
| Edits observations and predicts degradation for manipulation policies | RoboART | abstract: yes (generative image editing; predicts performance; manipulation) |
| Generate safety-critical driving scenarios | KING, AdvSim, ChatScene | abstract: yes (titles) |
| Trains against adversarial scenarios in closed loop | CAT | abstract: yes |
| Survey of black-box safety validation | Corso | abstract: yes (title) |
| Predicts that a failure will happen | SAFE | abstract: yes ("predict a single scalar indicating the likelihood of task failure") |
| Uncited list: "caption-then-cluster failure discovery for robot videos" | Gupta | abstract: partly (v4 abstract: infers failure explanations with vision-language reasoning, then clusters them). v4 covers manipulation, indoor navigation and autonomous driving, so "robot videos" is narrower than the paper |
| Uncited list: FACTS, B2T, InfEmbed and PlaneSpot are "error-aware slice methods" | FACTS, B2T, InfEmbed, PlaneSpot | abstract: yes for B2T (captions of mispredicted images), FACTS (bias-aligned slicing of underperforming slices) and InfEmbed (slices where the model under-performs). PDF for PlaneSpot: the abstract does not say whether errors enter the grouping |
| Uncited list: contrastive PCA, cluster-wise stability, HMM sequence clustering, Ward linkage, the bootstrap, DINOv2 | each | abstract: yes as names (titles). "Ward linkage" as the minimum-variance criterion is not in Ward's abstract, which describes a general objective chosen by the investigator, so that reading needs the PDF |

### `docs/research/literature-review.md`

| Row | Claim | Checkable from metadata? |
|---|---|---|
| Domino | Cross-modal embeddings plus an error-aware mixture model | abstract: yes |
| Domino | 1,235 planted settings; recovers 36%, 12 points above earlier methods | abstract: yes |
| Domino | "images, X-rays, EEG" | abstract: partly (the abstract says natural images, medical images, time series; X-ray and EEG need the PDF) |
| Johnson et al. | User study, 15 people, 40 slices, object detector, "some benefit over a naive baseline" | abstract: yes. Also AAAI HCOMP 11(1):65-76, doi 10.1609/hcomp.v11i1.27548 |
| Johnson et al. | "of Domino and PlaneSpot" | PDF (the abstract says only "two state-of-the-art slice discovery algorithms") |
| Spotlight | Final-hidden-layer regions where the model performs poorly | abstract: yes |
| Spotlight | "Reweights data around a point" | PDF |
| PlaneSpot/SpotCheck | SpotCheck plants blind spots in synthetic images; PlaneSpot uses a 2-D representation; "competitive with and in many cases outperforms" | abstract: yes (exact quote present) |
| FACTS | Amplify the shortcut, then slice; correlation-bias benchmarks; up to 35% better precision@10 | abstract: yes |
| FACTS | "clusters the samples it confidently gets wrong" | PDF (the abstract says mixture modelling in bias-aligned feature space) |
| B2T | Captions misclassified images, pulls keywords, checks them; known biases in CelebA, Waterbirds, ImageNet-R/C | abstract: yes |
| B2T | Checks keywords "with CLIP" | PDF (the abstract says "a vision-language scoring model") |
| DrML | Probes a multi-modal embedding with text alone; image datasets with known error slices | abstract: yes |
| DrML | "Only works on models built on that embedding" | PDF |
| InfEmbed | K-means on influence embeddings; "2 benchmarks"; "outperforms current state-of-the-art methods" | abstract: yes |
| MCSD | Optimises risk and coherence directly; "superiority", no numbers | abstract: yes |
| Caption-then-cluster | A vision-language model explains failures and the explanations are clustered | abstract: yes (v1 and v4) |
| Caption-then-cluster | RoboFail, 100 videos, 8 expert modes, all 8 found, F1 85.5% vs 32.4% | PDF. Neither v1 nor v4 abstract has these numbers |
| Caption-then-cluster | An LLM groups the explanations; driving shown only on human dashcam crashes, judged by eye | PDF. The v4 abstract names an autonomous-driving evaluation, so this may describe an earlier version. Recheck against v4 before use |
| FailSAE | A classifier on SAE latents predicts VLM failure; supervised, not discovery | abstract: yes |
| FailSAE | "failure types are the authors' own corruptions" | PDF |
| Swann (Dr. VLA) | SAE features steer behaviour; quote "general transferable primitives or episode-specific memorizations" | abstract: yes |
| Fail2Drive | 200 paired routes; matched-counterpart quote; ignoring clearly visible objects | abstract: yes ("ignoring objects clearly visible in the LiDAR") |
| Bench2ADVLM | Closed-loop scenario generation that finds new failures of VLM drivers | abstract: yes |
| KING | Gradients through a simple car model; 20% higher success than black-box search | abstract: yes ("kinematic bicycle model"; "20% higher success rate than black-box optimization") |
| Dynasto | Clusters failures by event sequences | abstract: partly ("a graph-based clustering pipeline groups failures into representative modes based on semantic event sequences"). The main contribution is RL and genetic-algorithm scenario search, which the row omits. Authors per arXiv: Humeniuk, Hamdaqa, Ben Braiek, Bennaceur, Khomh; evaluated in HighwayEnv |
| Lyu, Fu, Bayen | Scores unusual traffic by prediction residuals; checked against surrogate safety measures | abstract: yes |
| Lyu, Fu, Bayen | Spearman about -0.24 to 0.31 | PDF (the abstract names Kendall and Jaccard for stability, and correlations with surrogate safety measures without numbers) |
| cPCA | Directions enriched in target data relative to background | abstract: yes |
| cPCA | The `C_X - alpha C_Y` form (figure 1 caption) | PDF |
| Hennig | Per-cluster Jaccard against the most similar resampled cluster; bootstrap, subsetting, jittering, noise; the warning about inflexible methods | PDF here: neither Crossref nor OpenAlex returns an abstract. The review says it read the ScienceDirect abstract, and this pass did not recheck that |
| Smyth | Clusters sequences by fitting HMMs | abstract: yes (a model-based mixture of HMMs; also proposes initialisation and choosing K) |
| Smyth | "grouping by cross-likelihood" | PDF |

Rows of the review that have no `refs.bib` entry were not rechecked in this pass: HSIC, Gondek and Hofmann, COALA, Niu et al., Ben-Hur et al., Lange et al., Alon et al., the two Bicego papers, Jaakkola and Haussler, Celeux and Durand, Wiskott and Sejnowski, Hyvärinen and Morioka, van den Oord et al., Schmid, and De Cock and De Moor.

## Requests made

All requests went through `urllib` or `curl` with `User-Agent: cite-check/1.0 (generic)`.

- arXiv: `https://export.arxiv.org/api/query?id_list=...`, two batch requests: one with the 5 Part 2 ids, one with 27 ids including `2506.06570v1`. Plain `http://` returned a 301 redirect to https.
- Crossref: `https://api.crossref.org/works/<doi>` and `https://api.crossref.org/works?rows=N&query.bibliographic=<title>`.
- OpenAlex: `https://api.openalex.org/works/<doi:...|W...>` and `https://api.openalex.org/works?per_page=N&search=<title>`.

## Abstract checks for sentences added to the paper (writeup pass 2, 2026-11-20)

Each row is one sentence (or clause) added to `docs/paper/related.tex` or `docs/paper/methods.tex`, the abstract that backs it, and where the abstract came from. Abstracts were fetched once each: arXiv by `https://export.arxiv.org/api/query?id_list=2506.06570v4,2309.17430,2301.11104,2312.04712,2207.04104,2304.07193,1709.06716,2212.10156`, OpenAlex by `https://api.openalex.org/works/<W id or doi>` (abstract rebuilt from `abstract_inverted_index`). Generic User-Agent `cite-check/1.0 (generic)`, no personal details. Every request returned HTTP 200; no rate limit or bot check was seen. "Title only" means the sentence names the work and says nothing about its content.

| Key | Source | Sentence in the paper | Abstract support |
|---|---|---|---|
| `hu2023uniad` | arXiv 2212.10156v2 | related.tex: UniAD "joins perception, prediction and planning in one network that is designed around planning" | "incorporates full-stack driving tasks in one network"; tasks named as "perception, prediction, and planning"; "prioritize the tasks such that all these tasks contribute to planning" |
| `yenamandra2023facts` | arXiv 2309.17430v1 | related.tex: FACTS "first amplifies a model's spurious correlations with a strongly regularised model, then fits a mixture model in that bias-aligned feature space to find slices where the model underperforms" | "first amplify correlations to fit a simple bias-aligned hypothesis via strongly regularized empirical risk minimization ... correlation-aware slicing via mixture modeling in bias-aligned feature space to discover underperforming data slices" |
| `kim2024b2t` | arXiv 2301.11104v4 | related.tex: B2T "takes common keywords from captions of the images a model gets wrong and checks each keyword against those images with a vision-language scoring model" | "extract common keywords from the captions of mispredicted images ... validate these keywords by measuring their similarity to the mispredicted images using a vision-language scoring model" |
| `wang2023infembed` | arXiv 2312.04712v1 | related.tex: InfEmbed "runs K-means on influence embeddings, so that the examples in a slice are influenced in a similar way by the training data" | "applying K-Means clustering to a novel representation we deem influence embeddings"; "returning slices whose examples are influenced similarly by the training data" |
| `plumb2023planespot` | arXiv 2207.04104v3 | related.tex: PlaneSpot "finds blind spots of an image classifier in a two-dimensional image representation"; the paper "introduces SpotCheck, which trains models with known blind spots on synthetic images" | BDMs find "subsets of the data where an image classifier performs significantly worse"; "a new BDM, PlaneSpot, that uses a 2D image representation"; "SpotCheck, that uses synthetic image datasets to train models with known blindspots" |
| FACTS, B2T, InfEmbed, PlaneSpot | the four abstracts above | related.tex: "Four further methods look for slices where a model underperforms" | FACTS "underperforming data slices"; B2T "mispredicted images"; InfEmbed slices "on which a model under-performs"; PlaneSpot "performs significantly worse". The paper does not call PlaneSpot error-aware, which its abstract does not settle |
| `gupta2025caption` | arXiv 2506.06570v4 | related.tex: Gupta et al. "infer structured failure explanations from the multimodal logs of failed robot trajectories with vision-language reasoning, then cluster the explanations into recurring failure modes. They evaluate this on manipulation, indoor navigation and autonomous driving." | "infers structured failure explanations from multimodal inputs using vision language reasoning, then clusters them in the resulting semantic reasoning space, discovering recurring failure modes"; failure logs "directly from perceptual trajectories"; "We evaluate our method across robotic manipulation, indoor navigation, and autonomous driving domains". That it is the basis of our caption row (H25) is our fact, not the paper's |
| `abid2018cpca` | arXiv 1709.06716v2 | methods.tex j02 row: "Contrastive PCA: directions where failing routes vary more than passing ones"; related.tex names "contrastive principal component analysis" | The row describes j02. The citation supports the name and the idea: cPCA finds "low-dimensional structure that is ... enriched in one dataset relative to other data" |
| `hennig2007stability` | none: OpenAlex W2170111518 has no abstract (nor did Crossref in the first pass) | methods.tex j08 row: "a cluster-wise stability assessment"; related.tex: "cluster-wise assessment of cluster stability" | Title only ("Cluster-wise assessment of cluster stability"). No sentence describes the paper's method |
| `smyth1996hmm` | OpenAlex W2132875213 | methods.tex j09 row: "Smyth clusters sequences with a mixture of such models; j09 fits one model to all routes"; related.tex: "clustering sequences with hidden Markov models" | "a probabilistic model-based approach to clustering sequences, using hidden Markov models ... a generalization of the standard mixture model approach to clustering". The contrast with j09 is our fact |
| `ward1963hierarchical` | OpenAlex W2016381774 | methods.tex m03 step 4: "Build a Ward linkage tree on them"; related.tex: "Ward's hierarchical grouping" | Name only. The abstract describes merging, at each stage, the pair whose union optimises "the criterion chosen by the investigator"; the paper does not claim the minimum-variance reading (see the earlier row on Ward) |
| `efron1979bootstrap` | OpenAlex W2117897510 | methods.tex pair bootstrap: "so this is the bootstrap with pairs in place of routes"; related.tex: "the bootstrap" | A general method, "called the 'bootstrap'", to "estimate the sampling distribution of some prespecified random variable" from a random sample. Resampling pairs is our design |
| `oquab2024dinov2` | arXiv 2304.07193v2 | methods.tex unpooled paragraph: "As a reference for what a general-purpose image model sees, DINOv2-base was run on the same two image tiles"; related.tex: "DINOv2 image features" | "all-purpose visual features, i.e., features that work across image distributions and tasks without finetuning"; trains a ViT and distills "a series of smaller models". "Base" is the model size used here, not a claim about the paper |

### Part 1 items from "Seen in passing", decided in this pass

| Key | Records checked | Change |
|---|---|---|
| `jaeger2023hidden` | Crossref 10.1109/iccv51070.2023.00757: ICCV 2023, pages 8206-8215, authors Jaeger, Chitta, Geiger. OpenAlex W4390872706 agrees | Pages and DOI added; source noted in the entry's comment |
| `jin2026eventsae` | arXiv 2605.17204v2 comment "NeurIPS 2026 camera-ready version"; OpenAlex W7161737797 (via the arXiv DOI) lists only arXiv | None. An author comment is not a venue record; note added to the entry |
| `babu2026depthwise` | arXiv 2608.07361v1 comment "Accepted at the 6th DriveX Workshop (Foundation Models for Autonomous Driving), ECCV 2026"; OpenAlex W7202128452 lists only arXiv | None; note added |
| `zimmerlin2024hidden` | OpenAlex W4405355500 lists only arXiv 2412.09602; its comment calls it a "Technical report for the CVPR 2024 Workshop on Foundation Models for Autonomous Systems" | None; note added. No API shows it in CVPRW proceedings |
| `zhang2023cat` | OpenAlex W4387838419 lists only arXiv 2310.12432; its comment says "7th Conference on Robot Learning (CoRL 2023)" | None; note added. The PMLR volume 229 and pages 2357-2372 remain unchecked by any API |

Open point for a person: the related-work sentence "We know of no published method tested on recovering known failure groups of a closed-loop driving policy" now sits beside Gupta et al., whose v4 abstract names an autonomous-driving evaluation. The abstract does not say that evaluation scores recovery of known groups or uses a closed-loop policy, so the sentence was left as it was; checking it needs the v4 PDF.

## Round 9 of the NeurIPS mock paper audit (2026-12-10), added only

Full report: `results/h21/cite-audit-neurips-20261209-r9.md`.

| Key | Fetched record | Result |
|---|---|---|
| `efron1987better` | zbMATH Zbl 0622.62039 (https://zbmath.org/?q=ti%3Abetter+bootstrap+confidence+intervals+au%3AEfron+py%3A1987): review says the interval uses the bootstrap distribution's inverse and two constants with normal quantiles, without knowing the normalising transformation; keywords "skewness corrections", "second-order theory" | Third-party description of the BCa construction; JASA text still not read (JSTOR and Taylor & Francis bot checks, OpenAlex closed) |
| `jaccard1912distribution` | e-periodica OCR of Bull. SVSN 37 (https://www.e-periodica.ch/download/bsv-002:1901:37/ocr-fulltext); DataCite 10.5169/seals-266450 and seals-266440 | 1901 "Etude comparative" (pp. 547-580) uses the coefficient and points back to "Distribution de la flore alpine dans le Bassin des Dranses" (pp. 241-272), whose p. 253 computes common species over all distinct species (53 of 155 = 101+107-53). 1912 citation unchanged |
| `hanselmann2022king` | Crossref 10.1007/978-3-031-19839-7_20 (ECCV 2022, LNCS, pp. 335-352); arXiv 2204.13683 abstract | Generates safety-critical scenarios; pages added to the bib |
| `wang2021advsim` | Crossref 10.1109/CVPR46437.2021.00978 (CVPR 2021, pp. 9904-9913); arXiv 2101.06549 abstract | Generates safety-critical scenarios; metadata matches |
| `zhang2024chatscene` | Crossref 10.1109/CVPR52733.2024.01464 (CVPR 2024, pp. 15459-15469); arXiv 2405.14062 abstract | Generates safety-critical scenarios; DOI added to the bib |
| `corso2021survey` | Crossref 10.1613/jair.1.12716; JAIR page (pp. 377-428); arXiv 2005.02979 abstract and journal_ref | Falsification, most-likely failure, failure probability; metadata matches |
| `roboart2025` | https://proceedings.mlr.press/v305/majumdar25a.html (PMLR 305, pp. 1615-1635); arXiv 2502.06575 abstract | Discovers a policy's vulnerabilities and predicts degradation; metadata matches |
| Cochran 1977 (not cited) | archive.org metadata for samplingtechniqu0000coch (Wiley 1977, ISBN 047116240X, LCCN 77000728) | Content not verifiable: every archive.org copy is lending-restricted (search-inside 403); Google Books API quota 0; the finite-population factor stays uncited |

## Round 10 of the NeurIPS mock paper audit (2026-12-10), added only

Full report: `results/h21/cite-audit-neurips-20261210-r10.md`.

| Key | Fetched record | Result |
|---|---|---|
| `jaeger2023hidden` (TF++ training data) | https://raw.githubusercontent.com/autonomousvision/carla_garage/master/README.md ("We released the dataset we used to train the released model", CC BY 4.0); tools/download_data.sh; HEAD https://s3.eu-central-1.amazonaws.com/avg-projects-2/garage_2/dataset/Accident.tar and noScenarios.tar (200); https://huggingface.co/SimonGer/TFv5 README ("re-uploads the pretrained checkpoints originally released by the CARLA Garage project"), API private false, gated false | The TF++ training set is public. main.tex "which is private" corrected to "which is public" |
| `gerstenecker2025plant2` (released dataset) | https://raw.githubusercontent.com/autonomousvision/plant2/main/README.md ("The dataset used in the paper is available on Hugging Face"); https://huggingface.co/api/datasets/SimonGer/PlanT2_Dataset (private false, gated false) | "PlanT's released training set" supported |
| `gerstenecker2026fail2drive` | https://api.crossref.org/works/10.1109/iros61738.2026.11777025 (2026 IEEE/RSJ IROS, pp. 11377-11384, IEEE, 2026-09); arXiv 2604.08535v1 abstract; fail2drive README "Accepted at IROS 2026" | Venue now in a primary record; pages and DOI added, "To appear" dropped |
| `carla2017` | https://proceedings.mlr.press/v78/dosovitskiy17a.html (title, five authors, CoRL, pp. 1-16, 2017-10-18; abstract "open-source simulator for autonomous driving research") | Primary record; bib matches |
| `Renz2025cvpr` | https://openaccess.thecvf.com/content/CVPR2025/html/Renz_SimLingo_Vision-Only_Closed-Loop_Autonomous_Driving_with_Language-Action_Alignment_CVPR_2025_paper.html (four authors, CVPR 2025, pp. 11993-12003; abstract "based on a vision language model", "language-action alignment") | Primary record; bib matches |
| `davison1997bootstrap` | http://catdir.loc.gov/catdir/toc/cam027/96030064.html (publisher TOC: ch. 2 "The basic bootstraps", ch. 5 "Confidence intervals"); https://raw.githubusercontent.com/cran/boot/master/DESCRIPTION ("Functions and datasets for bootstrapping from the book") and man/boot.ci.Rd ("the basic bootstrap interval", references Chapter 5) | Still not the book's text; the name rests on its companion package |
| `holm1979simple` | https://api.openalex.org/works/W2121044470 (abstract only); zbmath.org 403; api.zbmath.org unreachable; crossref 10.2307/4615733 404 | Step levels still unread; not closed |
| Spearman 1904 (not cited) | https://api.crossref.org/works/10.2307/1412159 (C. Spearman, "The Proof and Measurement of Association between Two Things", Am. J. Psychol. 15(1):72-, 1904) | Candidate only; main.tex L1206 stays uncited |

## Round 11 of the NeurIPS mock paper audit (2026-12-10), added only

Full report: `results/h21/cite-audit-neurips-20261210-r11.md`.

| Key | Fetched record | Result |
|---|---|---|
| `gerstenecker2026fail2drive` (r14 twin wording) | https://arxiv.org/abs/2604.08535v1 (`citation_abstract`): "Each shifted route is matched with an in-distribution counterpart, isolating the effect of the shift"; "200 routes and 17 new scenario classes" | "matches each route with an unseen scenario to an in-distribution twin" (main.tex L124-126) supported |
| `davison1997bootstrap` | https://api.crossref.org/works/10.1017/CBO9780511802843.006 (ch. 5 "Confidence Intervals", pp. 191-255); https://api.openalex.org/works/doi:10.1017/CBO9780511802843 (closed, no repository full text); the publisher's first-page preview of p. 191 (static.cambridge.org): "Section 2.4 gave a brief introduction to the ways in which resampling can be applied to the calculation of confidence limits" | Chapter reference strengthened; the word "basic" is not on that page; the book's definition is still unread |
| `holm1979simple` | https://api.openalex.org/works/W2121044470 (`oa_status` closed, `any_repository_has_fulltext` false) | No legitimate open copy; step levels still unread |
| Spearman 1904, PCA (not cited) | none fetched; `docs/paper/refs.bib` and `docs/paper/*.tex` cite neither | Decided: no citation. Both are standard steps, and the sentences make no claim about either source |

## Round 12 of the NeurIPS mock paper audit (2026-12-10), added only

Full report: `results/h21/cite-audit-neurips-20261210-r12.md`.

| Key | Fetched record | Result |
|---|---|---|
| `safe2025` | https://api.crossref.org/works/10.52202/085713-1337 (title, Gu, Ju, Sun, Gilitschenski, Nishimura, Itkina, Shkurti; Advances in Neural Information Processing Systems 38, 2025, pp. 44801-44836); arXiv 2506.09937 comment "NeurIPS 2025 camera ready" | Bib pages 40041-40076 (from the 99p audit's secondary GitHub lists) did not match. The mock paper's bib was corrected and the DOI added. `docs/paper/refs.bib:296` still has the old pages |
| `gerstenecker2026fail2drive` (r15 comment) | local `docs/source/papers/fail2drive_2604.08535.pdf` (pdftotext): p. 1 "Each shifted route is matched with an in-distribution counterpart"; p. 2 "Each generalization route has a corresponding in-distribution route"; p. 3 "100 in-distribution/generalization pairs", "unmodified CARLA scenarios", "serves strictly as a held-out test set" | All four quotes in r15's comment at main.tex L123 are in the PDF |
| `holm1979simple` | https://api.openalex.org/works/W2121044470 (closed; only www.ime.usp.br, not used); Crossref bibliographic search (only citing papers) | Step levels still unread. Issue 2 is in no API record |
| `davison1997bootstrap` | https://api.openalex.org/works/doi:10.1017/CBO9780511802843 (closed); http://infoscience.epfl.ch/record/84830 (catalogue entry, no PDF link; item API returned a human check); http://cds.cern.ch/record/332517 (bot check) | No legitimate open copy. "basic" still rests on the `boot` package |
| `efron1987better` | https://api.openalex.org/works/doi:10.1080/01621459.1987.10478410 (W2126728600, closed; Taylor & Francis and JSTOR locations only) | JASA text still unread |
| Cochran 1977 (not cited) | https://archive.org/advancedsearch.php (title "sampling techniques", creator Cochran): 6 copies, all `access-restricted-item` true | Still lending only. The finite-population factor stays uncited |
| The other 33 bib entries | Crossref by DOI, Crossref bibliographic search (`sagadeeva2021sliceline`), arXiv abstract pages (19), Crossref 10.1201/9780429246593 (`efron1993introduction`, CRC eBook record issued 1994) | Title, authors, year and venue match. No primary record for `sohoni2020george` vol. 33 and pp. 19339-19352 (dblp gave empty 202 responses) |

## Round 13 of the NeurIPS mock paper audit (2026-12-11), added only

Full report: `results/h21/cite-audit-neurips-20261211-r13.md`. This round resumes the partial run on branch
`lw/20261210-221450-9229` (commit 2c7adb8). Its George, Swann and Holm rechecks of 2026-12-10 are in `refs.bib`, and
the George record was re-fetched below.

| Key | Fetched record | Result |
|---|---|---|
| 22 arXiv-listed keys of Sections 1-2 | https://export.arxiv.org/api/query (one batch, 22 ids): titles, authors, comments, journal_ref, abstracts | A script compared titles and author surnames in order: all match. The one difference it reports, `swann2026sparse` "Kennedy III" against arXiv "Kennedy", is a name suffix (known since 2026-11-20). Every Section 2 claim is backed by its abstract or title (report, Task 2). `gupta2025caption` is still v4 (updated 2026-07-18) |
| `sagadeeva2021sliceline` | https://api.crossref.org/works/10.1145/3448016.3457323 (title, Sagadeeva, Boehm, SIGMOD 2021, pp. 2290-2299) | match |
| `eyuboglu2022domino` | https://arxiv.org/pdf/2203.14960v3: p. 4 "a framework for programmatically generating a large number of realistic slice discovery settings"; p. 5 "generating 1,235 slice discovery settings" | "1,235 settings whose ground-truth slices were generated by a program" (main.tex L185-186) is now supported from the PDF itself, not through `cite-check.md` |
| `swann2026sparse` | https://arxiv.org/html/2603.19183v2: section 1 "We offer Dr. VLA, an open-source and user-friendly software package for SAE training, feature evaluation, and policy steering"; section 3.2 defines episode coverage, mean onset count, activation magnitude and relative run length; https://proceedings.mlr.press/ lists CoRL up to v305 (2025) | "the per-feature statistics of Dr. VLA" (L197) supported from the full text. Still no CoRL 2026 volume, so no pages |
| Swann, Jin, Motzkus, Babu, Panda, Tas (absence claim) | https://arxiv.org/html/{2603.19183v2, 2605.17204v2, 2607.06328v1, 2608.07361v1, 2607.16938v1, 2406.11624v5}; keyword scan for ground truth, failure mode/group/cluster/taxonomy, known failure, planted, slice discovery, recover | No evaluation against known failure groups in any of the six. "We found none of these scoring the recovery of known failure groups" (L204-205) is supported by a scan, not a full read |
| `gerstenecker2026fail2drive` (Section 3 "same road", r1 open point) | local `docs/source/papers/fail2drive_2604.08535.pdf`, p. 4: "By pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change"; p. 3: "at the same location without the shift" | "a base twin on the same road, so that only one targeted change differs" (main.tex L220-222) is supported. This closes the point that `results/h21/cite-audit-neurips-20261208.md` left open |
| `sohoni2020george` | https://proceedings.neurips.cc/paper_files/paper/2020/hash/e0688d13958a19e087e123148555e4b4-Abstract.html (`citation_volume` 33, `citation_firstpage` 19339, `citation_lastpage` 19352, five authors) | Reconfirms 2c7adb8. Volume and pages now rest on a primary record |
| `jin2026eventsae` | https://neurips.cc/virtual/2026/poster/151283 (200, title matches); https://proceedings.neurips.cc/paper_files/paper/2026 (404) | NeurIPS 2026 poster confirmed; still no pages |
| `holm1979simple`, `davison1997bootstrap`, `efron1987better` | https://api.openalex.org/works?filter=openalex:W2121044470\|W4298872162\|W2126728600 | All three `oa_status` closed, `any_repository_has_fulltext` false. No open record is newly listed, so there were no further retries. Cochran was not retried |
| `refs.bib` as a whole | field-by-field diff against `docs/paper/refs.bib` (read only) | 23 of 38 entries are identical, 8 were corrected against primary records in rounds 2-12, and 7 are cited only in the mock paper. The header's claim "copied unchanged" was wrong and is restated |

## Round 14 of the NeurIPS mock paper audit (2026-12-11), added only

Full report: `results/h21/cite-audit-neurips-20261211-r14.md`. This round resumes the partial run on branch
`lw/20261211-065917-15771` (commit 15f4414); its metadata checks of 12 keys are in the report and are not repeated
here.

| Key | Fetched record | Result |
|---|---|---|
| `jia2024bench2drive` | https://api.crossref.org/works/10.52202/079017-0025 ("Advances in Neural Information Processing Systems 37", pp. 819-844, five authors, event NeurIPS 2024); https://proceedings.neurips.cc/paper_files/paper/2024/hash/017761f94a1cd66d01c041aff85492c4-Abstract-Datasets_and_Benchmarks_Track.html (`citation_volume` 37, pp. 819-844, `citation_doi` 10.52202/079017-0025, Datasets and Benchmarks Track) | Volume, pages and DOI added to the mock paper's bib (commit 34a70b9). `docs/paper/refs.bib:57` still lacks them |
| `jia2024bench2drive` (H4 "driving score", main.tex L862) | https://arxiv.org/html/2406.03877v3, Sec. 3.3 (Eq. 1 Driving Score; the speed check "is excluded from the driving score calculation") and App. F (Leaderboard v2 penalties, "Too Slow" 0.70) | The benchmark and the metric are supported. H4's `score_composed_lb2` keeps the minimum-speed penalty below traffic speed, so its name differs from Bench2Drive's own definition. Both arms use the same scorer |
| `jaeger2023hidden`, `zimmerlin2024hidden` (TF++ "a camera and LiDAR model", L250) | https://arxiv.org/pdf/2306.07957v2 p. 8 ("TF++ and TransFuser which have the same sensor setup"), p. 7 (TransFuser "fuses perspective cameras with a BEV LiDAR"), p. 3 (360° LiDAR); https://arxiv.org/html/2412.09602v2 (TF++'s "image and LiDAR perception modules") | Supported from the primary text. It was supported before only through Fail2Drive p. 4 |
| `Renz2025cvpr` ("a vision-language-action driving model", L238) | arXiv 2503.09594v1 abstract ("based on a vision language model (VLM)", "language-action alignment"); local Fail2Drive PDF p. 4 (SimLingo among the "vision-language-action (VLA) systems") | Supported. The label VLA comes from Fail2Drive |
| `efron1993introduction` | https://api.crossref.org/works/10.1007/978-1-4899-4541-9_13 (ch. 13 "Confidence intervals based on bootstrap percentiles", pp. 168-177) | Percentile interval (L661, L1226) supported by the chapter record |
| `ward1963hierarchical`, `efron1979bootstrap`, `field2007bootstrapping` | https://api.openalex.org/works?filter=openalex:W2016381774\|W2117897510\|W2084007633 (abstracts) | Ward named only; bootstrap and cluster bootstrap supported |
| `gerstenecker2025plant2` | arXiv 2511.07292v1 abstract ("object-centric planning transformer"; inputs perturbed by "adding or removing certain objects") | "drives from a list of the objects around the car" (L736) supported |
| Babu, Panda, Tas (absence claim, L204-205) | https://arxiv.org/html/{2608.07361v1, 2607.16938v1, 2406.11624v5}, evaluation sections read in full: Babu Sec. 4, 6, 8; Panda Sec. 4, 5.1, 5.2, App. A; Tas Sec. 4, 5.1-5.5 | Supported after a full read. Babu reports open-loop error per Bench2Drive ability category, with the categories taken from scene metadata. That is per-group error, not recovery of the groups. Panda and Tas have no failure groups |
| `holm1979simple`, `davison1997bootstrap`, `efron1987better`, Cochran | not retried (closed access, as instructed) | unchanged |
