# Citation audit round 39: web facts and related work, 2026-12-24

Scope: `docs/mock-paper/neurips/main.tex` at 79ba55a2 (after review r51; the repo is at 1b5607cf). Two carried items:
the web facts that cite audit r38 could not check again (its items 6, 8 and 26, and the date on Anthropic's page), and
open item 305 from review r47: "Related work has one paper on grouping failures of a deployed driver or robot". Line
numbers are at 79ba55a2. Branch `lw/20261224-150555-5230`. This is a restart: the first attempt (10:02-10:22 PST) left
no output, so everything below was fetched and read again in this session.

**Nothing under `docs/mock-paper/`, `docs/paper/` or `research/findings.md` was edited.** Review r52 owns the paper this
round, so every change below is a proposal for review round 53. `gaps/sealed/` and UniAD files were not opened.

Status: done.

## Counts

- **Task 1: 10 items, 9 S and 1 P, 0 U, 0 W.** All 9 S items were read in the source itself today, at a pinned commit
  or revision. The P item (6b) is r38's, about Bench2Drive's paper text, and r38's R2 still fixes it.
- S = the source says this. P = stronger, broader or more specific than the source. U = no evidence found. W = the
  source says otherwise.
- **Task 2: 8 candidate works.** For each, I read the abstract (arXiv API) and the method and evaluation sections (arXiv
  PDF). **3 are proposed** (Attaoui et al. 2024, Fahmy et al. 2021, Liu et al. 2023), and 5 are not.
- **4 proposals for review round 53 (P1 to P4).** Each `old` text occurs exactly once at 79ba55a2. They need r38's R1,
  which r52 may apply this round, to fit the page limit. I measured this in scratch copies (see "Line budget").
- No printed number changes.

## Findings to read first

1. **Every web fact that r38 left unverified is true.** I read Fail2Drive's parser, Bench2Drive's merge script, the
   licence files and model cards of the eight assets that the paper lists, and Anthropic's page at pinned commits or revisions, and each matches the paper's sentence. So r38's
   R2 can be applied as written. It asked for both GitHub files to be read again first.
2. **The closest prior work for item 305 scores known failure causes, as this study does.** Attaoui et al. (ACM TOSEM 2024)
   injected nine known causes of failure into automotive images. They scored 99 variants of two clustering methods, HUDD
   and SAFE, by the purity and coverage of their clusters. They name system-level ("online") testing, such as a driving system in a simulator, as future work.
   The paper does not cite this line of work. P1 adds it in one clause, with HUDD, which clusters heatmaps of internal
   layers.
3. **The body has one free line.** With P1 and P2 alone, the last bullet of Section 6 moves to page 10. With r38's R1 also
   applied, the paper is again 28 pages, the body ends on page 9 and no citation is undefined (measured). If r52 does
   not apply R1, r53 must apply R1 with P1 and P2.

## Task 1: the web facts, read again

Every file was fetched with plain `curl` (its default user agent) from raw.githubusercontent.com at a pinned commit, or
from the Hugging Face API at a pinned revision. Commit hashes come from `git ls-remote`. No request was refused.

| # | Line | Claim in the paper | File, commit and line | What it says | V |
|---|---|---|---|---|---|
| 6a | L346 | "A route passes when it finishes with no infraction other than low speed, as in Bench2Drive" | Thinklab-SJTU/Bench2Drive @ 55831bf (default branch `0.0.4`), `tools/merge_route_json.py:20-24` | `if rd['status']=='Completed' or rd['status']=='Perfect':` then success unless some infraction list is non-empty `and k != 'min_speed_infractions'` | S |
| 6b | L346 | the same, as a claim about Bench2Drive's paper | arXiv 2406.03877v3 §3.3 (r38 record, not read again) | "without any rule infractions"; the exemption is not in the text | P (r38 R2 stands) |
| 8 | L2185 | "Fail2Drive's own results parser ignores it" (leaving the lane) | autonomousvision/fail2drive @ bceb18a, `tools/f2d_result_parser.py:15` and `:139-146` | `IGNORED_INFRACTIONS_FOR_SUCCESS = {"min_speed_infractions", "outside_route_lanes"}`; `is_success` skips those names and fails on any other non-empty list | S |
| 26a | L2638 | Bench2Drive: CC BY-NC-ND for code and assets | Bench2Drive @ 55831bf, `README.md:253`; `LICENSE:1` | "All assets and code are under the [CC-BY-NC-ND](./LICENSE) unless specified otherwise."; "Attribution-NonCommercial-NoDerivatives 4.0 International" | S |
| 26b | L2639 | CARLA: MIT for code, CC BY for assets | carla-simulator/carla @ 114e1f2 (`master`, the 0.9 line), `README.md:122`, `:124`, `LICENSE:1`; also @ 8bc8bde (default `ue58-dev`), `README.md:198`, `:200` | "CARLA specific code is distributed under MIT License."; "CARLA specific assets are distributed under CC-BY License." | S |
| 26c | L2640 | TF++: CC BY for its released weights | HF API `models/SimonGer/TFv5`, sha 3fd4f08; carla_garage @ 48e6a6d, `README.md:63` | `cardData.license` = `cc-by-4.0`. This is the checkpoint the study drives (`adapters/simlingo/route_run.py:44`, `all_towns`). carla_garage: "The models are licensed under CC BY 4.0" | S |
| 26d | L2640 | PlanT 2.0: MIT for code, Apache-2.0 for weights | autonomousvision/plant2 @ 6269e5a, `LICENSE:1`; HF API `models/SimonGer/PlanT2`, sha e81b261 | "MIT License"; `cardData.license` = `apache-2.0` | S |
| 26e | L2641-2642 | UniAD: Apache-2.0 for the weights we drive, CC BY-NC-ND for the code repository | HF API `models/rethinklab/Bench2DriveZoo`, sha 140aea5; Thinklab-SJTU/Bench2DriveZoo @ 498c1f7 (default `uniad/vad`), `LICENSE:1` | `cardData.license` = `apache-2.0`, and its files include `uniad_base_b2d.pth`; "Attribution-NonCommercial-NoDerivatives 4.0 International" | S |
| 26f | L2635-2637 | Project records: Fail2Drive MIT, SimLingo code Apache-2.0, dataset under a Wayve non-commercial licence | fail2drive @ bceb18a `LICENSE:1`; RenzKa/simlingo @ 743b243 `LICENSE:1-2`; HF dataset `RenzKa/simlingo` @ 796abab, `LICENSE:1`, `:3` | "MIT License"; "Apache License Version 2.0"; `cardData.license` = `other`, "SimLingo Dataset Licence Agreement for Non-Commercial Use (January 2025)", "made available by Wayve Technologies Ltd" | S |
| A | L470, L2197, L2633 | `anthropic2026opus55`, "Introducing Claude Opus 5.5"; the model's release about five months after 2026-04-09 | www.anthropic.com/news/claude-opus-5-5 (307 to `/claude-opus-5-5`, then 200) | `<title>Introducing Claude Opus 5.5 \ Anthropic</title>`; `"publishedOn":"2026-09-22"`; `<time dateTime="2026-09-22">Sep 22, 2026</time>`. The page does not contain the word "cutoff" | S |

**Three notes, no printed change.**

- The Hugging Face licence is the tag on the model card, not a licence file. The paper says "the assets' own pages",
  which fits.
- Fail2Drive's `is_success` does not test the route's status. Bench2Drive's script and ours
  (`adapters/simlingo/sweep_local.py:145`, with the 11 kinds at `:29-31`) require "Completed" or "Perfect". The paper's
  sentence is about the lane only, and its "nothing was rescored under the parser's rule" covers the rest.
- The bib URL `anthropic.com/news/claude-opus-5-5` now answers with a redirect to `anthropic.com/claude-opus-5-5`. It still
  resolves, so I propose no change.

## Task 2: item 305, candidate works

I searched only the OpenAlex `works?search=` API, the arXiv API (`search_query`, `id_list`) and Crossref (`works/{doi}`,
`query.bibliographic`). Thirteen OpenAlex queries and eight arXiv searches found these eight works (commands below). For each one, I read the abstract from
the arXiv API and the method and evaluation sections in the arXiv PDF (export.arxiv.org). All metadata below is from
Crossref where a DOI exists, and otherwise from the arXiv API.

The paper already cites eight slice-discovery methods (Domino, Spotlight, George, SliceLine, FACTS, InfEmbed, PlaneSpot,
B2T), Gupta et al., and search and detection work (`main.tex:222-273`). So the candidates were chosen for what the paper
lacks: methods that group failures of driving or robot systems, and evaluations against known causes.

| # | Work (verified metadata) | What it does (read) | Relation to this study | Proposed |
|---|---|---|---|---|
| C1 | Attaoui, Mohammed Oualid; Fahmy, Hazem; Pastore, Fabrizio; Briand, Lionel. "Supporting Safety Analysis of Image-processing DNNs through Clustering-based Approaches." *ACM TOSEM* 33(5):1-48, 2024. doi 10.1145/3643671 (Crossref). arXiv 2301.13506v3 | "we propose an empirical evaluation of 99 alternative configurations for SAFE and HUDD (pipelines)" (§1). The known causes are injected: "we modify a subset of the provided test set images so that they will fail because of known root causes of failures. In total, we considered nine different root causes" (§4.2). Scored by purity (RQ1) and coverage (RQ2), plus rare causes (RQ3) and pre-existing failures (RQ4). Six subjects: four in-car networks and "steering angle prediction and car position detection" (§4.1). "Supporting system-level testing is part of future work" (§1) | This is the closest prior design: known failure groups, recovered by unsupervised clustering and scored for purity and coverage. It differs in unit (single images, model-level testing) and in what the groups are (image corruptions, not a benchmark's scenario types) | **yes, P1** |
| C2 | Fahmy, Hazem; Pastore, Fabrizio; Bagherzadeh, Mojtaba; Briand, Lionel. "Supporting Deep Neural Network Safety Analysis and Retraining Through Heatmap-Based Unsupervised Learning." *IEEE Transactions on Reliability* 70(4):1641-1657, 2021. doi 10.1109/TR.2021.3074750 (Crossref; the arXiv record 2002.00863v4 carries the same DOI) | "HUDD identifies root causes by applying a clustering algorithm to heatmaps capturing the relevance of every DNN neuron on the DNN outcome" (abstract). It uses LRP heatmaps of internal layers and hierarchical agglomerative clustering (§IV). It is evaluated on in-car gaze, eye-openness, head-pose and face-landmark networks, traffic-sign recognition and eyeglasses detection (Table I). The evidence for its clusters is that simulator parameters have lower variance inside a cluster (RQ1.2). It retrains on images near each cluster (RQ2) | It reads a network's internals to group failures, as our activation views do, and it retrains on what it finds, as Finding 3's lanes do. It works on images, not closed-loop routes | **yes, P1** (named as one of C1's two methods) |
| C3 | Liu, Zeyi; Bahety, Arpit; Song, Shuran. "REFLECT: Summarizing Robot Experiences for Failure Explanation and Correction." Conference on Robot Learning (CoRL), 2023. arXiv 2306.15724v4 (arXiv comment "Conference on Robot Learning (CoRL) 2023"). No Crossref record | It "queries LLM for failure reasoning based on a hierarchical summary of robot past experiences generated from multisensory observations" (abstract). Its RoboFail dataset has 100 simulated failures (AI2THOR, "manually inject failures") and 30 real ones, with a hand-made taxonomy (§4, Fig. 4). The method explains one execution at a time. The full text has no clustering step (the word "cluster" does not occur) | Our caption row's first step describes each failing route with a language model. REFLECT does this for robots and stops there. Gupta et al.'s expert-defined modes are RoboFail's | **yes, P2** |
| C4 | Attaoui, Mohammed; Fahmy, Hazem; Pastore, Fabrizio; Briand, Lionel. "Black-box Safety Analysis and Retraining of DNNs based on Feature Extraction and Clustering." *ACM TOSEM* 32(3):1-40, 2023. doi 10.1145/3550271 (Crossref). arXiv 2201.05077v4 | SAFE: features from an ImageNet-pretrained network (VGG16), then DBSCAN on error-inducing images, then retraining. Case studies in the automotive domain | The black-box counterpart of C2 | no: C1 scores its pipeline among the 99, and its name, SAFE, would clash with `safe2025` (a different SAFE) printed in the same section |
| C5 | Fahmy, Hazem; Pastore, Fabrizio; Briand, Lionel; Stifter, Thomas. "Simulator-based Explanation and Debugging of Hazard-triggering Events in DNN-based Safety-critical Systems." *ACM TOSEM* 32(4):1-47, 2023. doi 10.1145/3569935 (Crossref). arXiv 2204.00480v4 | SEDE "relies on HUDD to generate RCCs". It then uses genetic algorithms to drive a simulator towards images like each cluster, and rule learning to describe the cluster in simulator parameters. It is tested on in-car sensing networks | It describes a failure group in simulator parameters. This is the nearest thing in this list to naming a group by its scenario type | no: it builds on C2, and the body has no line to spare. It is the next one to add if a line is freed |
| C6 | Jain, Saachi; Lawrence, Hannah; Moitra, Ankur; Madry, Aleksander. "Distilling Model Failures as Directions in Latent Space." arXiv 2206.14754v2, 2022. No Crossref record. The arXiv metadata gives no venue | A linear SVM per class on CLIP features predicts the model's mistakes. "the direction of the failure mode will be orthogonal to this decision boundary (i.e., the normal vector to the hyperplane)" (§2). It is evaluated on image datasets with constructed hard subpopulations (CelebA) | It is a slice-discovery method for image classifiers, like the eight that the paper cites | no: it adds nothing about drivers or robots, and its venue cannot be verified from Crossref or arXiv |
| C7 | Duan, Jiafei; Pumacay, Wilbert; Kumar, Nishanth; Wang, Yi Ru; Tian, Shulin; Yuan, Wentao; Krishna, Ranjay; Fox, Dieter; Mandlekar, Ajay; Guo, Yijie. "AHA: A Vision-Language-Model for Detecting and Reasoning Over Failures in Robotic Manipulation." arXiv 2410.00371v1, 2024. No Crossref record | It is a VLM fine-tuned on FailGen data, which "procedurally perturb[s] successful demonstrations". It uses a fixed taxonomy of seven manipulation failure modes, "Building upon prior works, such as REFLECT" (§3.1). It detects and explains single failures | It explains single robot failures, as C3 does | no: for this paper's point it repeats C3, and OpenAlex lists ICLR 2025, but neither Crossref nor arXiv gives a venue |
| C8 | Ward, Tyler. "Areas of Improvement for Autonomous Vehicles: A Machine Learning Analysis of Disengagement Reports." arXiv 2408.00051v1, 2024. No Crossref record, no venue | It applies LDA topics and k-means (k by silhouette) to the free-text descriptions in California DMV 2023 disengagement reports. "each cluster is manually categorized" | It groups failures of deployed vehicles, which is the closest to item 305's own wording | no: it groups what people wrote about failures, not the driving system's data, and it scores no cluster against known causes. It is a single-author preprint with no venue |

Not a candidate after reading its abstract: DVCA (Wan et al., arXiv 2401.10443) attributes one driving violation to one
component, by counterfactual analysis with "idealized component substitutes". It does not group failures. The searches
also returned titles of search-based testing papers for driving systems (for example BehAVExplor, doi
10.1145/3597926.3598072). I did not read their abstracts, so they are not candidates.

## Proposals for review round 53

Each `old` text occurs exactly once in `main.tex` or `refs.bib` at 79ba55a2, checked with a script that refuses
otherwise. I applied all of them, with r38's R1, in a scratch copy and compiled it (see "Line budget").

**P1, L235-236 (item 305; works C1 and C2).** This adds the closest prior design. It cuts "Fail2Drive's known types play
that role here", and no fact is lost: the next sentence says that "the groups to recover are scenario types of a driving
benchmark", and Section 3 defines units from Fail2Drive's types.

```latex
% old
1{,}235 settings whose ground-truth slices were generated by a program, and
Fail2Drive's known types play that role here. Unlike all of these, our unit is a
% new
1{,}235 settings whose ground-truth slices were generated by a program, and
\citet{attaoui2024clustering} scored 99 variants of two clustering methods, among
them HUDD~\citep{fahmy2021hudd}, by cluster purity and coverage on nine failure
causes injected into automotive images. Unlike all of these, our unit is a
```

Tag: arXiv 2301.13506v3 §1, "an empirical evaluation of 99 alternative configurations for SAFE and HUDD (pipelines)";
§4.2, "In total, we considered nine different root causes to be injected in our test set images"; RQ1 purity, RQ2
coverage; §4.1, the six automotive subjects. "nine" is the total over the study: not every subject gets all nine
(Table 1). The existing "Unlike all of these, our unit is a closed-loop route, not a single input" is true of both
works: "Consistent with HUDD and SAFE, our pipelines support the characterization of DNNs tested at the level of models,
not systems" (§1).

**P2, L271-272 (item 305; work C3).**

```latex
% old
indoor navigation. Failure detectors such as SAFE~\citep{safe2025} predict
failure, not its cause.
% new
indoor navigation. Failure detectors such as SAFE~\citep{safe2025} predict
failure, not its cause, and REFLECT~\citep{liu2023reflect} explains one robot
failure at a time in language.
```

Tag: arXiv 2306.15724v4 abstract, "queries LLM for failure reasoning based on a hierarchical summary of robot past
experiences"; the full text has no clustering step. "One at a time" is deliberate. RoboFail's taxonomy (Fig. 4) was
made by hand, so "does not group" could be misread.

**P3, refs.bib L246 (the three entries).** They go after `gupta2025caption`. The fields are from Crossref (C1, C2) and
the arXiv API (C3). Crossref's author list for C1 reads "Mohammed Oualid Attaoui".

```bibtex
% old
% review r38 (2026-12-20): printed note moved here to free a reference-list line for do2026sphinx: arXiv v1 was titled
% new
% cite audit r39 (2026-12-24): Crossref 10.1145/3643671 (title, four authors, ACM TOSEM 33(5):1-48, 2024); arXiv
% 2301.13506v3: "we propose an empirical evaluation of 99 alternative configurations for SAFE and HUDD (pipelines)";
% "In total, we considered nine different root causes to be injected in our test set images"; purity (RQ1) and coverage (RQ2)
@article{attaoui2024clustering,
  title   = {Supporting Safety Analysis of Image-processing {DNNs} through Clustering-based Approaches},
  author  = {Attaoui, Mohammed Oualid and Fahmy, Hazem and Pastore, Fabrizio and Briand, Lionel},
  journal = {ACM Transactions on Software Engineering and Methodology},
  volume  = {33},
  number  = {5},
  pages   = {1--48},
  year    = {2024},
  doi     = {10.1145/3643671}
}

% cite audit r39 (2026-12-24): Crossref 10.1109/TR.2021.3074750 (title, four authors, IEEE Transactions on Reliability
% 70(4):1641-1657, 2021); arXiv 2002.00863v4 abstract: "HUDD identifies root causes by applying a clustering algorithm to
% heatmaps capturing the relevance of every DNN neuron on the DNN outcome"
@article{fahmy2021hudd,
  title   = {Supporting Deep Neural Network Safety Analysis and Retraining Through Heatmap-Based Unsupervised Learning},
  author  = {Fahmy, Hazem and Pastore, Fabrizio and Bagherzadeh, Mojtaba and Briand, Lionel},
  journal = {IEEE Transactions on Reliability},
  volume  = {70},
  number  = {4},
  pages   = {1641--1657},
  year    = {2021},
  doi     = {10.1109/TR.2021.3074750}
}

% cite audit r39 (2026-12-24): arXiv API 2306.15724v4 (title, three authors, comment "Conference on Robot Learning
% (CoRL) 2023"); no Crossref record; PMLR volume and pages not checked, so none are given
@inproceedings{liu2023reflect,
  title     = {{REFLECT}: Summarizing Robot Experiences for Failure Explanation and Correction},
  author    = {Liu, Zeyi and Bahety, Arpit and Song, Shuran},
  booktitle = {Conference on Robot Learning (CoRL)},
  year      = {2023},
  eprint    = {2306.15724},
  archivePrefix = {arXiv}
}

% review r38 (2026-12-20): printed note moved here to free a reference-list line for do2026sphinx: arXiv v1 was titled
```

**P4, refs.bib L14 (the header count).** The new entries are not in `docs/paper/refs.bib` (checked with grep), so 14 of
45 entries cited only here becomes 17 of 48.

```bibtex
% old
% dunn1961multiple, rabiner1989tutorial, hall1988bootstrap, anthropic2026opus55), all cited only here (now 14 of 45).
% new
% dunn1961multiple, rabiner1989tutorial, hall1988bootstrap, anthropic2026opus55), all cited only here (now 14 of 45).
% Review r53 added three entries that cite audit r39 proposed (attaoui2024clustering, fahmy2021hudd, liu2023reflect),
% all cited only here (now 17 of 48).
```

### Line budget (measured, scratch copies of 79ba55a2 built with `tectonic -X compile --only-cached`)

| Applied | Pages | Body ends | Undefined citations |
|---|---|---|---|
| nothing (79ba55a2) | 28 | page 9 (last line at y = 674 pt; a full page ends at 722) | 0 |
| P2, P3 | 28 | page 9 | 0 |
| P1, P3 | 29 | the last bullet of Section 6 ("Proxy and simulator") moves to page 10 | 0 |
| P1, P2, P3 | 29 | the same | 0 |
| P1 to P4 and r38's R1 | **28** | **page 9** (last line at y = 707 pt); References start on page 10 | **0** |

R1 deletes "for robots, " from L242. The extra line that P1 adds is the five characters "only." at the end of that
paragraph, so with R1 the paragraph keeps its length. R1 was verified in r38 (Gupta et al. §V) and was not read again
here. **If r52 changes any body text, measure again before applying.** A longer P1 that also says that HUDD "clusters relevance
heatmaps of a network's internal layers" spills to page 10 both with P3 alone and with P2, P3 and R1 (measured).

## Unverified

1. **Bench2Drive's paper text (item 6b)** was not read again. It rests on r38's read of arXiv 2406.03877v3 §3.3.
2. **r38's R1 quote** (Gupta et al. §V, no expert comparison for navigation) was not read again. P1 depends on R1 for the
   line budget, but not for its truth.
3. **C3's PMLR volume and pages, and C6's and C7's venues** (ICLR 2023 and ICLR 2025 according to OpenAlex) were not
   checked, because PMLR and OpenReview are not allowed sources. So P3 gives REFLECT no pages.
4. **The search is not exhaustive.** Thirteen OpenAlex queries, eight arXiv searches and three Crossref title queries are a sample. P1 claims nothing about absence, and
   the paper's "We found none of these scoring the recovery of known failure groups" (L262) is about the six
   interpretability works only. P1 puts C1 and C2 in another paragraph so that this sentence stays true.
5. **Full texts came from export.arxiv.org PDFs**, as in r38. I take that host to be part of the arXiv API. I did not read
   the published versions of C1 and C2. The arXiv v3 of C1 is dated January 2024, and Crossref gives its TOSEM issue as
   June 2024.

## Commands

```bash
git ls-remote https://github.com/{autonomousvision/fail2drive,Thinklab-SJTU/Bench2Drive,carla-simulator/carla,autonomousvision/carla_garage,autonomousvision/plant2,Thinklab-SJTU/Bench2DriveZoo,RenzKa/simlingo}.git
git ls-remote --symref https://github.com/Thinklab-SJTU/Bench2Drive.git HEAD    # default branch 0.0.4
curl -sS https://raw.githubusercontent.com/<repo>/<commit>/{tools/f2d_result_parser.py,tools/merge_route_json.py,README.md,LICENSE}
curl -sS https://huggingface.co/api/models/{SimonGer/PlanT2,SimonGer/TFv5,rethinklab/Bench2DriveZoo,RenzKa/simlingo}
curl -sS https://huggingface.co/api/datasets/RenzKa/simlingo
curl -sSL https://huggingface.co/datasets/RenzKa/simlingo/resolve/796abab62acaddb6183d0d01c9b43a622c5c58c8/LICENSE
curl -sSL https://www.anthropic.com/news/claude-opus-5-5     # 307 -> /claude-opus-5-5; grep publishedOn, dateTime, cutoff
curl -sS -G https://api.openalex.org/works --data-urlencode "search=<query>" --data-urlencode "per-page=8"   # 13 queries
curl -sS -G https://export.arxiv.org/api/query --data-urlencode "search_query=<query>"                       # 8 searches, 8 title lookups
curl -sS -G https://export.arxiv.org/api/query --data-urlencode "id_list=2002.00863,2201.05077,2301.13506,2204.00480,2206.14754,2306.15724,2410.00371,2408.00051,2401.10443"
curl -sSL https://export.arxiv.org/pdf/{2002.00863v4,2301.13506v3,2201.05077v4,2306.15724v4,2410.00371v1,2408.00051v1,2206.14754v2,2204.00480v4}; pdftotext -layout
curl -sS https://api.crossref.org/works/{10.1109/TR.2021.3074750,10.1145/3550271,10.1145/3643671,10.1145/3569935}
curl -sS -G https://api.crossref.org/works --data-urlencode "query.bibliographic=<title of C3, C6, C7>"     # no matching record
python -I proposals.py docs/mock-paper/neurips --check    # each old text occurs once (script in $TMPDIR, not committed)
tectonic -X compile --only-cached main.tex                # scratch copies: base and the five rows of the line-budget table
pdftotext -bbox-layout -f 9 -l 9 main.pdf                 # last body line on page 9
python scripts/check_sealed_imports.py
```
