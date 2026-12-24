# Citation audit round 37: uncited claims, method facts and model facts, 2026-12-23

Scope: `docs/mock-paper/neurips/main.tex` at a7aa9855 (after review r46 and the D42/D43 edit), the whole file with its
appendices. Rounds 34 to 36 checked the sentences that cite. This round checks what they did not: sentences that name
another method, benchmark, dataset, simulator or model without a citation, how the statistics are described, and facts
about the models and benchmarks. Branch `desk/cite37`.

**Nothing under `docs/mock-paper/` was edited**, `refs.bib` included. Every change is a proposal for review round 47.
`docs/paper/`, `gaps/sealed/` and UniAD result files were not opened.

Status: done.

## Counts

- **30 items: 16 S, 5 P, 0 U, 0 W, 9 N.** An item is one claim, or one group of claims with one source.
- S = the source says this. P = stronger, broader or more specific than the source. U = no evidence found. W = the
  source says otherwise. N = needs a citation (or a name) that it lacks.
- **No printed result changes.** 14 replacements and 6 new bib entries are proposed. Three are optional: P9, P11, P12.
- **The proposals fit.** With all of them applied in a scratch copy, the paper compiles with no undefined citation, the
  body still ends on page 9, and the PDF grows from 24 to 25 pages (measured). There is no spare line: citing Halko in
  the body (L357) as well pushes the body onto page 10, so P4 puts it in the appendix.

## Findings to read first

1. **The paper never says when a route fails (L320, N).** The rule used is Bench2Drive's. Fail2Drive says it follows
   Bench2Drive's protocol, but its own parser is more lenient: `IGNORED_INFRACTIONS_FOR_SUCCESS` also holds
   `outside_route_lanes` (https://raw.githubusercontent.com/autonomousvision/fail2drive/main/tools/f2d_result_parser.py).
   Measured on SimLingo, routes that fail only for leaving the lane: dev pool 3 of 174 failures, test pool 3 of 357,
   H27 4 of 126 (two seeds) and 6 of 188 (three seeds). No score was recomputed under the lenient rule, and TF++, UniAD
   and the closed loop were not counted.
2. **The UniAD that is driven is not the one that is cited (L310, N).** It is Bench2Drive's version, trained on
   Bench2Drive data.
3. **PlanT sees more than an object list (L837, P)**, and its authors say which static objects the list holds (L946).

## Table

| # | Line | Claim in the paper | What the source says | Source | V | Fix |
|---|---|---|---|---|---|---|
| 1 | L126 | Example failure group: "stalls in front of a fully blocked road" | App. A, type FullyBlocked: the car must stop and wait 60 s until the obstacle is removed, so standing still is the right behaviour. In our own SimLingo dev pool (measured) all 11 failing FullyBlocked routes of 15 are collisions, none a stall. The sentence names no benchmark, so P and not W | https://arxiv.org/html/2604.08535v1 | P | P1 |
| 2 | L222 | "Our caption row follows their approach" (Gupta et al.) | They caption frames before and after the failure, chosen by change points, then merge candidate taxonomies. Ours takes the last 4 frames before the failure and reports the median of 6 separate groupings | https://arxiv.org/html/2506.06570v4 | P | P14 |
| 3 | L758 | The interval that excludes 0 is "a bias-corrected one" | It is BCa (bias-corrected and accelerated). "Bias-corrected" alone names Efron's earlier BC interval. L1562 calls the same interval BCa | doi:10.1080/01621459.1987.10478410 (abstract; name from boot.ci, r36) | P | P7 |
| 4 | L837 | PlanT 2.0 "drives from a list of the objects around the car" | §3: it also gets "a simple BEV rendering of the surrounding 64m of road network", and a route token. The repo's model config sets `input_bev: True` | https://arxiv.org/html/2511.07292v1 ; https://raw.githubusercontent.com/autonomousvision/plant2/main/PlanT/config/model/PlanT.yaml | P | P8 |
| 5 | L2329-2334 | Licences: "Bench2Drive's training data as CC BY-NC-ND"; no licence is named for CARLA, TF++, UniAD or PlanT 2.0 | True of the project's records, but the assets' pages do name them. Bench2Drive's README covers assets and code, not only data. CARLA: MIT code, CC-BY assets. TF++ weights CC BY 4.0. PlanT code MIT, weights Apache-2.0. Bench2DriveZoo code CC BY-NC-ND, weights tagged Apache-2.0 | github.com/Thinklab-SJTU/Bench2Drive, /Bench2DriveZoo (uniad/vad), /carla-simulator/carla, /autonomousvision/carla_garage, /plant2; huggingface.co/SimonGer/PlanT2, SimonGer/TFv5, rethinklab/Bench2DriveZoo | P | P13 |
| 6 | L310 | "UniAD ... is the blind model", cited to hu2023uniad only | The cited paper's model is trained on nuScenes. We drive Bench2DriveZoo's UniAD-Base (`uniad_base_b2d.pth`). Fail2Drive §4 says that its UniAD is that reimplementation and that it was trained on Bench2Drive's data | https://arxiv.org/html/2604.08535v1 ; https://arxiv.org/html/2406.03877v3 | N | P3 |
| 7 | L320 (and L274) | "pass or fail outcome": the paper never says when a route fails | Our rule (`sweep_local.py:29, :145`) is Bench2Drive's: finished, no infraction except minimum speed. §3.3: "without any rule infractions"; its merge script skips only `min_speed_infractions`. Fail2Drive's own parser also skips `outside_route_lanes` (see Findings 1) | https://arxiv.org/html/2406.03877v3 ; https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/main/tools/merge_route_json.py | N | P2 |
| 8 | L357, L1544 | PCA by "sklearn's seeded randomized solver" | sklearn's page says the solver follows "the method of Halko et al." The paper reports that the solver changes numbers, so the method matters. r11 left PCA uncited, but before the solver was named (r40) | https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html ; https://arxiv.org/abs/0909.4061 | N | P4 |
| 9 | L439 | Claude Opus 5.5 is named with no citation | It is a released model that takes image input, so "vision-language model" is right. L2326 already admits the missing citation | https://www.anthropic.com/news/claude-opus-5-5 ; https://platform.claude.com/docs/en/about-claude/models/overview | N | P5 |
| 10 | L486 | "a 95% interval" for the main comparison, type not named | `view_score.py:53-55` takes the 2.5 and 97.5 percentiles of the bootstrap: a percentile interval. It is named and cited only in Appendix E | doi:10.1007/978-1-4899-4541-9_13 (already in refs.bib) | N | P6 |
| 11 | L797, L1222 | The bar 0.05/16 | It is a Bonferroni bar (`chance-floor/report.md:239` says so), not named or cited | doi:10.1080/01621459.1961.10482090 (abstract) | N | P10 |
| 12 | L800-802 | "sampling intervals" on the shares 0.30% and 0.33% | They are exact binomial, Clopper-Pearson (`chance-floor/chance.py:234-238`, 100,000 draws), not named or cited. "Neither is clearly past it" rests on them. scipy's page names the same method | doi:10.1093/biomet/26.4.404 ; https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats._result_classes.BinomTestResult.proportion_ci.html | N | P10 |
| 13 | L1472 | j09 "is a hidden Markov model" | Described correctly (`j09_hmm.py`: diagonal Gaussian states over 50 frames), no reference. Optional: r3 left it uncited | doi:10.1109/5.18626 (abstract) | N | P11 |
| 14 | L1562 | "double bootstraps" | Used correctly: resample, bootstrap again inside, count coverage. No reference. Optional | doi:10.1093/biomet/75.4.661 (abstract: iteration aimed at "coverage error") | N | P12 |
| 15 | L142, L268-270 | Fail2Drive: 17 types, 100 pairs, twin routes with one change | §3 and App. A say the same; 200 routes | https://arxiv.org/html/2604.08535v1 | S | - |
| 16 | L846 | New scenarios use towns that Fail2Drive does not use | All 200 released routes are in Town13; ours use Town01-07, 10HD, 12 and 15 | github.com/autonomousvision/fail2drive | S | - |
| 17 | L172 | Each admitted scenario type puts an object in the scene | App. A, read for all 9 admitted types | https://arxiv.org/html/2604.08535v1 | S | - |
| 18 | L286 | SimLingo is a vision-language-action model that uses a camera only | Abstract and §3 | https://arxiv.org/html/2503.09594v1 | S | - |
| 19 | L450 | SimLingo "layer 8 of 24" | Its language model, from InternVL2-1B, has `num_hidden_layers` 24 | https://huggingface.co/OpenGVLab/InternVL2-1B | S | - |
| 20 | L299-300 | TF++ is a camera and LiDAR model with a transformer decoder | §3 and the Leaderboard 2.0 report | https://arxiv.org/html/2306.07957v2 ; https://arxiv.org/html/2412.09602v2 | S | - |
| 21 | L309-310 | UniAD joins perception, prediction and planning in one network | Abstract and §1 | https://arxiv.org/html/2212.10156v2 | S | - |
| 22 | L1861 | TF++'s own training data is public | README: the dataset used to train the released model is released (CC BY 4.0) | github.com/autonomousvision/carla_garage | S | - |
| 23 | L858, L1866 | PlanT 2.0's model and training set are released | README links all three | github.com/autonomousvision/plant2 | S | - |
| 24 | L946-948 | PlanT "plans from its object list", and a left-out obstacle may not be learnable | App. B: static objects are listed only from construction scenarios. The code keeps only cones and warning signs. The paper can now cite this instead of guessing; whether it explains our collisions is still unchecked | https://arxiv.org/html/2511.07292v1 ; https://raw.githubusercontent.com/autonomousvision/plant2/main/PlanT/PlanT_agent.py | S | P9 (optional) |
| 25 | L966-968 | Leaderboard 2.0 has a minimum-speed penalty; Bench2Drive's score drops it | Leaderboard `statistics_manager.py`: `[0.7, 'decreases']`. Bench2Drive §3.3 leaves the speed check out of the driving score | https://arxiv.org/html/2406.03877v3 | S | - |
| 26 | L1824-1829 | Bench2Drive's runner logs the speed event even when the car is faster than traffic; Fail2Drive's leaderboard then gives a factor above 1 | Its `atomic_criteria.py` has no branch for success, while scenario_runner 2.0 has one; Fail2Drive's `statistics_manager.py` keeps the factor | github.com/Thinklab-SJTU/Bench2Drive ; github.com/autonomousvision/fail2drive | S | - |
| 27 | L484-486 | Pair bootstrap: resamples pairs, not routes | The code draws pair indices; matches the cluster bootstrap that is cited | in refs.bib (field2007bootstrapping) | S | - |
| 28 | L887, L921, L1844 | Holm steps for the two H1 tests | Step levels alpha/2 then alpha match (secondary source, r36) | in refs.bib (holm1979simple) | S | - |
| 29 | L1568 | Finite-population factor 1.74 | 1/sqrt(1 - 67/100) = 1.741, recomputed. Uncited on purpose (r22) | arithmetic | S | - |
| 30 | L476, L359 | Jaccard overlap and Ward clustering | As r36; the code matches the text | in refs.bib | S | - |

## Proposals for review round 47

Each `old` text occurs exactly once in main.tex at a7aa9855.

**P1, L126**

```latex
% old
stalls in front of a fully blocked road, and so on.
% new
crashes into an object that blocks the whole road, and so on.
```

**P2, L320**

```latex
% old
each route's pass or fail outcome. They never
% new
each route's pass or fail outcome (pass: it finishes with no infraction
other than low speed, as in Bench2Drive~\citep{jia2024bench2drive}). They never
```

**P3, L310**

```latex
% old
network, is the blind model.
% new
network, is the blind model; we drive Bench2Drive's
version, trained on its data~\citep{jia2024bench2drive}.
```

**P4, L1544**

```latex
% old
Post hoc, exact PCA gives m23 1.25
% new
Post hoc, exact PCA in place of the randomized solver~\citep{halko2011finding} gives m23 1.25
```

**P5, L439**

```latex
% old
  apart, described by an outside vision-language model (Claude Opus 5.5) &
% new
  apart, described by an outside vision-language model (Claude
  Opus~5.5~\citep{anthropic2026opus55}) &
```

**P6, L486**

```latex
% old
minus B3-behaviour with a 95\% interval. A row
% new
minus B3-behaviour with a 95\% percentile
interval~\citep{efron1993introduction}. A row
```

**P7, L758**

```latex
% old
a bias-corrected one does not, but
% new
a bias-corrected and accelerated one~\citep{efron1987better} does not, but
```

**P8, L837**

```latex
% old
PlanT~2.0, Lane P's planner, drives from a list of the objects around the
car.
% new
PlanT~2.0, Lane P's planner, sees no camera image: it drives from a list of the objects around
the car, a coarse road map and the route.
```

**P9 (optional), L946**

```latex
% old
One possible reason, which we did not check: PlanT
plans from its object list, and an obstacle that the list leaves out may not be
learnable from new data.
% new
One possible reason, unchecked on these drives: of static
objects, PlanT's list holds only those from construction
scenarios~\citep{gerstenecker2025plant2}, and an obstacle that the list leaves out may not be
learnable from new data.
```

**P10, L1222**

```latex
% old
Read as a score, the bar of 16 comparisons is
% new
The bar of $0.05/16$ is a Bonferroni correction~\citep{dunn1961multiple}. The intervals on the
shares are exact binomial (Clopper--Pearson) ones~\citep{clopper1934use}; they cover sampling noise,
not the choice of size.
Read as a score, the bar of 16 comparisons is
```

**P11 (optional), L1472**

```latex
% old
j09 is a hidden Markov model over the last 50 frames
% new
j09 is a hidden Markov model~\citep{rabiner1989tutorial} over the last 50 frames
```

**P12 (optional), L1562**

```latex
% old
Two post hoc, descriptive double bootstraps at 100 pairs disagree
% new
Two post hoc, descriptive double bootstraps~\citep{hall1988bootstrap} at 100 pairs disagree
```

**P13a, L2326**

```latex
% old
  the language model is named but not cited, and the paper states no licence.
% new
  the language model is cited by its announcement page, and the paper states no licence
  outside this item.
```

**P13b, L2329**

```latex
% old
  dataset under a Wayve non-commercial licence, and Bench2Drive's training data
  as CC~BY-NC-ND (\code{upstream-99p/docs/MASTER\_HANDOFF.md}). It names no
  licence for CARLA, TF++ (called only ``permissive''), UniAD or PlanT~2.0, and
  none for the language model's terms of use, and whether the
  non-commercial terms fit the study's sponsorship is marked for confirmation
  in the same file.
% new
  dataset under a Wayve non-commercial licence
  (\code{upstream-99p/docs/MASTER\_HANDOFF.md}). The assets' own pages (read 2026-12-23) give
  CC~BY-NC-ND for Bench2Drive's code and assets, MIT for CARLA's code and CC~BY for its assets,
  CC~BY for TF++'s released weights, and MIT for PlanT~2.0's code and Apache-2.0 for its weights.
  The UniAD weights that we drive are marked Apache-2.0 on their download page, while their
  code repository is CC~BY-NC-ND. The language model's terms of use are not recorded, and whether the
  non-commercial terms fit the study's sponsorship is marked for confirmation
  in \code{MASTER\_HANDOFF.md}.
```

**P14, L222**

```latex
% old
Our caption row follows their approach.
% new
Our caption row follows their approach, with frames from before the failure only.
```

If P5 is refused, drop the first half of P13 (P13a) too. If space allows, an appendix sentence for finding 1:
"Fail2Drive's own results parser also ignores leaving the lane; 3 of SimLingo's 357 test-pool failures are of that kind
alone."

### New bib entries

Fields were checked against Crossref on 2026-12-23; Rabiner's first name is not in Crossref (it gives "L.R."). The Anthropic
entry was checked against the page itself (published 2026-09-22).

```bibtex
@article{halko2011finding,
  title   = {Finding Structure with Randomness: Probabilistic Algorithms for Constructing Approximate Matrix Decompositions},
  author  = {Halko, N. and Martinsson, P. G. and Tropp, J. A.},
  journal = {SIAM Review},
  volume  = {53},
  number  = {2},
  pages   = {217--288},
  year    = {2011},
  doi     = {10.1137/090771806}
}

@article{clopper1934use,
  title   = {The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial},
  author  = {Clopper, C. J. and Pearson, E. S.},
  journal = {Biometrika},
  volume  = {26},
  number  = {4},
  pages   = {404--413},
  year    = {1934},
  doi     = {10.1093/biomet/26.4.404}
}

@article{dunn1961multiple,
  title   = {Multiple Comparisons among Means},
  author  = {Dunn, Olive Jean},
  journal = {Journal of the American Statistical Association},
  volume  = {56},
  number  = {293},
  pages   = {52--64},
  year    = {1961},
  doi     = {10.1080/01621459.1961.10482090}
}

@article{rabiner1989tutorial,
  title   = {A Tutorial on Hidden {Markov} Models and Selected Applications in Speech Recognition},
  author  = {Rabiner, Lawrence R.},
  journal = {Proceedings of the IEEE},
  volume  = {77},
  number  = {2},
  pages   = {257--286},
  year    = {1989},
  doi     = {10.1109/5.18626}
}

@article{hall1988bootstrap,
  title   = {On Bootstrap Resampling and Iteration},
  author  = {Hall, Peter and Martin, Michael A.},
  journal = {Biometrika},
  volume  = {75},
  number  = {4},
  pages   = {661--671},
  year    = {1988},
  doi     = {10.1093/biomet/75.4.661}
}

@misc{anthropic2026opus55,
  title        = {Introducing {Claude Opus 5.5}},
  author       = {{Anthropic}},
  year         = {2026},
  howpublished = {\url{https://www.anthropic.com/news/claude-opus-5-5}}
}
```

## Method notes (no change required)

- **Closed-loop p-values.** `closed-loop-s6/score.py` takes the share of bootstrap means at or below 0, as
  (k+1)/(draws+1). The paper does not say how p is computed; a clause in the closed-loop appendix would help.
- **Holm covers the two H1 tests only.** Testing each H2 at its H1's level would not control error over all four. It has
  no effect here, as neither H2 was tested.
- **CARLA's version** (0.9.15, Fail2Drive's modified build) is not printed. Optional.

## Owner items: evidence only, no decision

- **Finding 3 against Gupta et al.** (https://arxiv.org/html/2506.06570v4, §VI-B). In indoor navigation, 40K samples aimed
  at the found failure modes cut failures from 46% to 18%; as many uniform samples reached 34%. Our closed loop
  found no benefit of caption-targeted data over generic data in either lane. The task, the model and the share of
  new data (about 20% of an arm's frames) differ, so the two results do not test the same thing.
- **Fail2Drive's training-use rule** (https://arxiv.org/html/2604.08535v1, §3.2, rule 1). Models must not use its routes, scenario definitions or
  assets for training or fine-tuning: "The benchmark serves strictly as a held-out test set." What we did: the caption
  arm's failure groups came from drives on Fail2Drive routes; a language model then wrote new scenarios from those
  groups, in other towns, with stock CARLA objects only. The audit of the training data against Fail2Drive's routes and
  assets passed, but the contamination guard flagged 2 of 3 caption specs and 2 of 3 hazard specs. The rule does not
  mention using the routes to choose what to train on.

## Unverified

1. **Texts not opened:** Clopper and Pearson 1934 (Crossref record only, no abstract); Dunn 1961, Rabiner 1989, Hall and
   Martin 1988 (abstracts only); Efron 1987, Efron and Tibshirani 1993, Holm 1979, Davison and Hinkley 1997 (as in
   r36). The marks on these items rest on what our code does and on the method's name, not on a passage in the text.
2. **PlanT's checkpoint.** `input_bev: True` is the repo's config. The setting stored inside the released checkpoint
   was not read.
3. **Whether PlanT's object list explains its static collisions** (L946). Which objects were hit was not checked.
4. **Finding 1 on TF++, UniAD and the closed loop:** not counted. No score was recomputed.
5. **Fail2Drive's published numbers:** whether they used the lenient parser is not stated in its paper.

## Commands

```bash
curl -L https://arxiv.org/html/{2604.08535v1,2503.09594v1,2306.07957v2,2412.09602v2,2212.10156v2,2406.03877v3,2511.07292v1,2506.06570v4,2603.19183v2}
curl -L https://arxiv.org/pdf/0909.4061v2
curl https://raw.githubusercontent.com/{autonomousvision/fail2drive,Thinklab-SJTU/Bench2Drive,autonomousvision/plant2,autonomousvision/carla_garage,carla-simulator/leaderboard,carla-simulator/scenario_runner}/...   # READMEs, LICENSE, statistics_manager.py, atomic_criteria.py, parsers
curl https://huggingface.co/api/models/{SimonGer/PlanT2,SimonGer/TFv5,RenzKa/simlingo,rethinklab/Bench2DriveZoo}
curl https://api.crossref.org/works/<5 DOIs>; curl "https://api.openalex.org/works/doi:<5 DOIs>"
curl https://scikit-learn.org/... https://docs.scipy.org/... https://www.anthropic.com/news/claude-opus-5-5
python: count routes with set(infractions) == {'outside_route_lanes'} in the four SimLingo routes.jsonl files
tectonic -X compile main.tex    # scratch copy only, before and after the proposals
python scripts/check_sealed_imports.py
```
