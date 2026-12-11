# Citation audit round 14: NeurIPS mock paper, 2026-12-11

Scope: every citation use in Section 3 onward and the appendices (`main.tex` L216-L1408), the changes that reviews r17
and r18 made to `main.tex` (`git diff 4e259e1..1e4fede`, commits 848b0f9, acc59a1, a7f89bc and a9f185e; r13's own
commits cf31ace and 84fe9db were audited by r13), a full read of the evaluation sections of Babu, Panda and Tas for
the absence claim, and the Bench2Drive metadata. This round resumes the partial run on branch
`lw/20261211-065917-15771` (commit 15f4414, cherry-picked here as e21d60d), whose coverage and metadata results are
kept below. Line numbers refer to `main.tex` at 1e4fede, which this round did not change.

## Summary

- **No citation use is unsupported.** Of the 21 uses from L216 on, 17 are supported by the cited work's own text or
  record, 2 (Davison and Hinkley, L664 and L1234) rest on secondary evidence, and 2 (Holm, L786 and L1408) are partly
  supported. The last four are closed-access items that were not retried, as instructed.
- **TF++ as "a camera and LiDAR model" (L250) now rests on primary text.** Jaeger et al. say on p. 8 that TF++ and
  TransFuser "have the same sensor setup", and on p. 7 that TransFuser "fuses perspective cameras with a BEV LiDAR".
- **The absence claim (L204-205) holds after a full read.** Babu et al. report error per Bench2Drive ability category
  (Sec. 4, 6 and 8), but the categories come from scene metadata. No method recovers them, nothing is scored as a
  failure, and the evaluation is open loop. So the paper reports per-group error and does not score the recovery of
  known groups. Panda et al. (Sec. 4, 5.1, 5.2) and Tas and Wagner (Sec. 4, 5.1-5.5) have no failure groups at all.
- **One bib completion was applied.** `jia2024bench2drive` now has volume 37, pages 819-844 and DOI
  10.52202/079017-0025. Two primary records give these fields: Crossref and the NeurIPS 2024 proceedings page, which
  also names the Datasets and Benchmarks Track. The bib header now counts 22 entries identical to `docs/paper/refs.bib`
  and 9 completed.
- **Of the 23 internal claims on r17's and r18's lines, all 23 match their sources.** Two follow-ups for review r20
  remain. The try count (L326) is true for its date, but it had reached 287 by 2026-12-11. The Timeline rows L1568
  and L1572 still say "scored once" without the Fail2Drive scope that r18 gave L729.
- **There is one definitional point for the paper owner.** Bench2Drive's own paper (Sec. 3.3) excludes the speed
  check from its driving score. H4's score keeps the Leaderboard 2.0 minimum-speed penalty below traffic speed. The
  comparison between arms is still like for like (see Task 1).
- Build: 21 pages, 0 undefined references, 0 BibTeX warnings, 0 `[?]` and 0 overfull boxes. References start on
  page 9. The PDF was not committed.

**Verdict counts.** Citation uses at L216-L1408: 21. Of these, 17 are supported (primary text, abstract or record), 2
are supported only by secondary evidence, 2 are partly supported, and 0 are unsupported. r17/r18 internal claims: 23
checked, 23 match. There are 2 follow-ups (a stale count and a Timeline wording) and 1 comment nit. Bib: 15 keys checked
against primary records in this run (12 by the partial run, 3 more here). 15 match, and 1 was completed with 3 fields.
Absence claim: supported by a full read of the evaluation sections of Babu, Panda and Tas.

## Coverage and metadata (from the partial run, kept)

`refs.bib` has 38 entries, and all 38 are cited in `main.tex`. There are 46 key uses, 25 of them in Sections 1-2 (r13).
The 21 uses from L216 on cover the 15 keys that r13 did not check (19 uses) plus two keys from r13's set that are
used again: Fail2Drive at L222 and Swann at L388. The partial run's phrase "their 21 uses" counted those two as well.

| Key | Record (fetched 2026-12-11) | Result |
|---|---|---|
| `Renz2025cvpr` | arXiv 2503.09594v1 (comment "CVPR 2025") | title and 4 authors match |
| `zimmerlin2024hidden` | arXiv 2412.09602v2 (comment "Technical report for the CVPR 2024 Workshop ...") | match; it stays a preprint |
| `hu2023uniad` | arXiv 2212.10156v2; Crossref 10.1109/cvpr52729.2023.01712 (pp. 17853-17862, 16 authors) | match |
| `carla2017` | arXiv 1711.03938v1 (comment "1st Conference on Robot Learning") | match (PMLR v78 pp. 1-16 from r10) |
| `gerstenecker2025plant2` | arXiv 2511.07292v1: no comment, no journal_ref | match; still a preprint |
| `jaeger2023hidden` | Crossref 10.1109/iccv51070.2023.00757 (ICCV 2023, pp. 8206-8215); arXiv 2306.07957v2 (this run) | match |
| `ward1963hierarchical` | Crossref (JASA 58(301):236-244) | match |
| `efron1979bootstrap` | Crossref (Ann. Statist. 7(1):1-26) | match |
| `field2007bootstrapping` | Crossref (JRSS B 69(3):369-390) | match |
| `jaccard1912distribution` | Crossref (New Phytologist 11(2):37-50, 1912) | match |
| `efron1993introduction` | Crossref 10.1007/978-1-4899-4541-9 (1993); ch. 13 10.1007/978-1-4899-4541-9_13 (this run) | match |
| `jia2024bench2drive` | arXiv 2406.03877v3; Crossref 10.52202/079017-0025; proceedings page (this run) | match; **completed** (Task 4) |
| `holm1979simple`, `efron1987better`, `davison1997bootstrap` | not refetched (closed access, as instructed) | unchanged since r13 |

## Task 1: the 21 citation uses from Section 3 on

| Line | Key | Claim | Primary evidence | Verdict |
|---|---|---|---|---|
| 220-222 | `gerstenecker2026fail2drive` | each generalisation route has a base twin on the same road, so only one targeted change differs | local PDF p. 4: "pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change" | **supported** (primary; r13) |
| 224 | (same, no key) | 100 pairs over 17 scenario types | local PDF p. 3: "100 in-distribution/generalization pairs", "We introduce 17 novel scenario classes" | **supported** (primary) |
| 225 | `carla2017` | driving runs in the CARLA simulator | arXiv abstract: "We introduce CARLA, an open-source simulator for autonomous driving research" | **supported** |
| 238 | `Renz2025cvpr` | SimLingo is "a vision-language-action driving model" | abstract: "based on a vision language model (VLM)" and handles "closed-loop driving" and "language-action alignment"; Fail2Drive PDF p. 4 lists SimLingo among models spanning "vision-language-action (VLA) systems" | **supported**. The term VLA comes from Fail2Drive's classification. SimLingo's abstract says VLM plus actions |
| 250 | `jaeger2023hidden`, `zimmerlin2024hidden` | TF++, "a camera and LiDAR model" | Jaeger PDF (arXiv 2306.07957v2) p. 8: "TF++ and TransFuser which have the same sensor setup"; p. 7: TransFuser "fuses perspective cameras with a BEV LiDAR"; p. 3: the reproduction uses "a 360° field of view (FOV) LiDAR". Zimmerlin HTML (2412.09602v2): TF++'s "image and LiDAR perception modules". Fail2Drive p. 4: "TransFuser++ [20] fuses LiDAR and camera data", where [20] is Jaeger et al. | **supported** (primary, this round; 2 uses) |
| 260 | `hu2023uniad` | "joins perception, prediction and planning in one network" | abstract: tasks "perception, prediction, and planning"; "incorporates full-stack driving tasks in one network" | **supported** |
| 305 | `ward1963hierarchical` | Ward hierarchical clustering | OpenAlex W2016381774 abstract: a hierarchical grouping that merges, at each stage, the pair whose union optimises "the criterion chosen by the investigator" | **supported** (name of the method; L305 claims nothing about the criterion) |
| 388 | `swann2026sparse` | B7-pool "after Dr. VLA" | r13: HTML 2603.19183v2 section 3.2 (per-feature statistics) | **supported** (primary, r13; not refetched) |
| 398 | `jaccard1912distribution` | overlap = intersection over union | 1912 translation p. 39 (archive.org, round 9): species common to two districts over all species in both | **supported** (primary, round 9) |
| 407 | `efron1979bootstrap` | the pair bootstrap | OpenAlex W2117897510 abstract: "A general method, called the 'bootstrap,' is introduced" to estimate a sampling distribution | **supported** |
| 407 | `field2007bootstrapping` | resampling pairs (clusters), not routes | OpenAlex W2084007633 abstract: "bootstraps ... for bootstrapping clustered data from one-way arrays"; round 12 Crossref abstract: "the cluster bootstrap gives consistent estimates" | **supported** |
| 661 | `efron1993introduction` | percentile interval | Crossref 10.1007/978-1-4899-4541-9_13: chapter 13 "Confidence intervals based on bootstrap percentiles", pp. 168-177 | **supported** (chapter record; the book is closed) |
| 664 | `efron1987better` | bias-corrected (BCa) interval | rounds 8-10: OpenAlex abstract ("second-order correctness"); Hall 1988 ("accelerated bias-correction"); zbMATH review | **supported** (round 10 record; not retried) |
| 664 | `davison1997bootstrap` | basic interval | rounds 10-12: the book's companion R package `boot` (`boot.ci`, "basic bootstrap interval", Chapter 5) | **supported, secondary** (not retried) |
| 736 | `gerstenecker2025plant2` | "a planner that drives from a list of the objects around the car" | abstract: "a lightweight, object-centric planning transformer"; "the input can be easily perturbed (e.g., by changing the location or adding or removing certain objects)" | **supported** |
| 786 | `holm1979simple` | the two lanes' H1 tests are Holm-corrected | OpenAlex abstract only (sequentially rejective test) | **partly supported** (step levels unread; not retried) |
| 862 | `jia2024bench2drive` | a Bench2Drive subset; driving score | arXiv abstract (closed-loop benchmark, 220 routes); HTML Sec. 3.3, Eq. 1 defines Driving Score | **supported**, with a definitional note (below) |
| 1226 | `efron1993introduction` | percentile intervals | as L661 | **supported** |
| 1233 | `efron1987better` | BCa | as L664 | **supported** |
| 1234 | `davison1997bootstrap` | basic bootstrap | as L664 | **supported, secondary** |
| 1408 | `holm1979simple` | Holm's method; first step at 0.025 | as L786 | **partly supported** |

**Definitional note on H4 (L862-868).** Bench2Drive's Sec. 3.3 says that its version raises the speed checkpoints to
20 and that the speed check "is excluded from the driving score calculation". It reports the speed percentage
separately, as Driving Efficiency. Its Appendix F still lists the Leaderboard 2.0 "Too Slow" penalty of 0.70. H4's
score is `score_composed_lb2` (`closed-loop-s6/score.py:86-87`). That score divides out only the minimum-speed factors
at or above traffic speed (`sweep_local.py:113-125`, `:146`), so the Leaderboard 2.0 penalty below traffic speed
stays in, as it does in PlanT's runner. Both arms use the same scorer, so A2 - A0 compares like with like. But
"driving score" here is the runner's Leaderboard 2.0 composed score, not the score Bench2Drive's paper defines. This
round did not check whether Bench2Drive's released evaluation tool recomputes the score without the speed factors.
See proposed fix 3.

## Task 2: r17 and r18 changes against local sources

| Line | Claim (commit) | Source | Verdict |
|---|---|---|---|
| 326 | "at least 283 by 2026-12-10" (acc59a1) | `VARIANTS.md:2400` (281), `:2463` ("281 + 2 = 283"); `results/h21/j83/report.md:3-7` | **matches** for its date. `VARIANTS.md:2531` ("283 + 2 = 285", j86-j87) and `:2596` ("285 + 2 = 287", j91-j92), all dated 2026-12-11, make it stale (fix 1) |
| 591-595 | three-seed 2.11; B3-infraction 2.00-2.42 (a7f89bc tag) | `results/h27/read.json` `in_sample_ratio_m23` 2.1088; `pool-size/draws.json` n100-full m23 2.107, B3-infraction 2.376; `in-sample-reference.json` holds only single-seed and two-seed pools (B3-infraction 2.002-2.415) | **matches** |
| 608-609 | the subsets do not say which way size moves "the finalists' or the window-mean views' ratios" (a7f89bc) | `pool-size/report.md:13-16` (query-mean 1.46 to 2.32, m23 1.51 to 2.11); `pool-size-img/report.md:19` (+0.86 against +0.60), `:39-42` (tagged img-mean untested) | **matches** |
| 634-636 | two-seed pools "are close to the fresh pool in size (393 to 398 routes, 108 to 122 failing)" (848b0f9) | `in-sample-reference.json` no24/no25/no26: 393/122, 395/118, 398/108; `results/h27/read.json`: 393 routes, 126 failing | **matches** |
| 658-659 | against 67-pair sets m23's drop has an interval below 0, "but two sensitivity variants include 0" (848b0f9) | `floor-ratio-ci/report.md:10-16`: -0.70 [-1.70, -0.16]; sensitivity [-2.21, +0.29]; D1 refit [-1.50, +0.50] | **matches**. The report calls only the first one "the sensitivity interval", and D1 is a refit check. Appendix E (L1214-1217) names both correctly (nit) |
| 665 | "unit set and GPU type changed" (848b0f9) | `results/h27/report.md` Pool (7 units incl. ConstructionPedestrian; seed 28 on A5000) | **matches** |
| 681-682 | on UniAD both window-mean views' intervals against behaviour include 0 (a9f185e) | `comparison-table.md:13-14`: query-mean +0.049 [-0.006, 0.138], img-mean +0.040 [-0.019, 0.160] | **matches** |
| 713-714 | a less generous null with mixed sizes passes four comparisons, not claimed (a9f185e) | `chance-floor/report.md:34-36` (caption 0.00142, query-mean 0.00124, caption PedestriansOnRoad 0.00097, img-mean RightConstruction 0.00204, bar 0.003125); Appendix C L1080-1084 | **matches** |
| 729 | Lane T frozen 2026-12-06, its Fail2Drive test scored 2026-12-09 (a9f185e) | tag `closed-loop-freeze-T` 2026-12-06 16:01 PT; `score-T.json` commit c7a310c 2026-12-09; H3/H4 in 3a15710 on 2026-12-10 | **matches** |
| 749-750 | the guard also flagged two of the three hazard specs (848b0f9) | `results/closed-loop/hazard/summary.json`: authorable hazard01, 04, 07; flags `["walker"]`, `[]`, `["blocked", "roadwork"]` | **matches** |
| 789 | each lane's Fail2Drive drives scored once, after its freeze (848b0f9) | `docs/prereg-closed-loop.md:167` ("Fail2Drive is read once per lane"); freeze-P 2026-12-04 before `score-P.json` caee3cc 2026-12-06; freeze-T before c7a310c; each score file has one commit | **matches** |
| 820-821 | Lane T's p is the smaller, so Holm's first step tests it at 0.025, which 0.027 misses (848b0f9) | `holm.json`: T.H1_p 0.0270, level 0.025, passes false; P.H1_p 0.428 | **matches** |
| 830 | in both lanes the two arms' targets overlap in kind (848b0f9) | `prereg-closed-loop.md:78` (Lane T caption kinds lead_brake, in_lane_obstacle x2), `:86` (hazards crossing, lead_brake, in_lane_obstacle), `:93` (Lane P kinds), `:102` (hazards shared) | **matches** |
| 853-856 | H3: 288 paired drives on 144 routes; PlanT -0.35 [-3.1, 2.4]; TF++ +2.8 [-4.2, 9.7] (848b0f9) | `checks-P.json` H3 -0.347 [-3.125, 2.431]; `checks-T-fixed.json` H3 +2.778 [-4.167, 9.722]; 288 pairs, 144 routes each | **matches** |
| 862-866 | H4 margin -2; PlanT first read -0.19 [-2.80, 2.40], bound -2.35, 47 of 60 routes (1 setup failure, 12 without scenario files); rerun -1.39 [-3.81, 1.01], bound -3.42, 59 routes (848b0f9) | `checks-P.json` H4 (47 routes, 26 dropped pairs); `checks-P-fixed.json` H4 (59 routes, only b2d_23918 lost); `WHAT_BROKE.md` 2026-12-09 | **matches** |
| 866-868 | TF++ first read invalid (scores above 100); corrected +1.88 [-1.83, 5.30], bound -1.18; both fixes after H4 was read (848b0f9) | `checks-T.json` H4 -195.1; `checks-T-fixed.json` H4 +1.882 [-1.828, 5.305], bound -1.177, non_inferior true; `WHAT_BROKE.md:22-32` (the -195 was seen before the fix) | **matches** |
| 1339-1342, 1350-1353 | Lane P table: H3 p 0.64; H4 rescored row; caption 47 then 59 routes (848b0f9) | `checks-P.json` H3 p 0.640; `checks-P-fixed.json` | **matches** |
| 1379-1380 | Lane T table: H3 +2.8 [-4.2, +9.7], p 0.23; H4 corrected +1.88 [-1.83, +5.30] (848b0f9) | `checks-T-fixed.json` (p 0.234) | **matches** |
| 1386-1393 | Lane T caption: A0 60.4%, A2 57.6%; 59 of 60 routes, two seeds, none lost; the runner logs a minimum-speed event even above traffic speed, its factor is then above 1, up to 33,296; the correction divides those factors out (848b0f9, a7f89bc) | `checks-T-fixed.json` (174/288, 166/288; 118 drives per arm, lost []); `sweep_local.py:113-125`, `:146`; `score.py:86-87`; `WHAT_BROKE.md:22-32`; `tests/test_local_sweep.py:104-111` recomputed: factors 7.4706 and 7.0882, product 52.953, penalty 0.6 x 0.9150 x 52.953 = 29.07, 2906.98 / 52.953 = 54.90 = 100 x 0.6 x 0.9150 | **matches** |
| 1417-1421 | the plan's fixed H4 sentence "dropped by more than the 2-point margin"; both reads estimate a smaller drop, both intervals include 0 (a7f89bc) | `prereg-closed-loop.md:192`; -0.19 [-2.80, 2.40] and -1.39 [-3.81, 1.01] | **matches** |
| 1529-1535 | limits: PlanT's non-inferiority not shown on either read; TF++'s shown only after the correction (848b0f9) | as L862-868 | **matches** |
| 1574 | Timeline: 2026-12-10, Lane P H4 rescored and Lane T H3 and H4 scored (848b0f9) | commits 4b3d72e (2026-12-10 01:24 PT) and 3a15710 (18:11 PT) | **matches** |
| 926 (comment) | old tag "12 being rerun ... Lane T H3/H4 pending" | superseded by r17's tag on L927 | history, kept as the repo does for old tags; no fix |

## Task 3: full read of Babu, Panda and Tas (absence claim, L204-205)

The arXiv HTML was fetched again today and converted to text. The method, setup, results, discussion and limits
sections were read in full.

| Work | Evaluation sections | What it evaluates | Known failure groups? |
|---|---|---|---|
| Babu et al., 2608.07361v1 | Sec. 4 (protocol; "Ability category taxonomy and set assignments", Table 1), Sec. 5, Sec. 6 "Planner Compatibility Across Scenarios" (Fig. 4, Table 2), Sec. 7, Sec. 8 "Pruning Cost by Scenario" (Fig. 7), Sec. 9; limits Sec. 11 | ORION's planning token, decoded layer by layer through the frozen planner: open-loop Avg-L2 and command-probe accuracy; layer pruning | **No.** Sec. 4 maps each Bench2Drive scenario to one of five ability categories "from the scene metadata" by a fixed rule. Sec. 6 and 8 report error per category ("No family-specific degradation is statistically resolved at this sample size", Sec. 8). That is per-group error on given groups. No method groups anything, there is no pass/fail failure (all open loop, Sec. 11), and nothing scores the recovery of the categories |
| Panda et al., 2607.16938v1 | Sec. 4 (setup), Sec. 5.1 "Black-Box Evaluation", Sec. 5.2 "White-Box Evaluation", App. A.1-A.4; limits Sec. 7 | per-object counterfactual inpainting on 210 nuScenes front-camera frames; trajectory shift (AD/FD) of Alpamayo 1 | **No.** No failures and no ground-truth groups. The "four propagation regimes" of Sec. 5.2 are median splits of the authors' own measures |
| Tas and Wagner, 2406.11624v5 | Sec. 4.1-4.4 (setup), Sec. 5.1-5.5, App. A | linear probes and CDNV for motion classes defined by thresholds (speed, acceleration, direction, agent type); control vectors; zero-shot speed shift on Waymo | **No.** The classes are labelled motion features fitted with supervised probes, not failure groups. There are no failure outcomes |

**Decision.** Babu's per-category error does not affect the absence claim. The claim is about scoring how well a
method *recovers* known failure groups. Babu fixes the groups from metadata and measures error inside them. The
sentence "We found none of these scoring the recovery of known failure groups" is supported by a full read. The
source comment at L206 still says "a scan, not a full read" (fix 4).

## Task 4: Bench2Drive metadata

| Field | Crossref 10.52202/079017-0025 | Proceedings page (hash 017761f9...) | Applied |
|---|---|---|---|
| Title, 5 authors, 2024 | match | match | unchanged |
| Venue | "Advances in Neural Information Processing Systems 37"; event NeurIPS 2024 | `citation_journal_title` Advances in Neural Information Processing Systems; "Datasets and Benchmarks Track" | booktitle unchanged |
| Volume | 37 (container title, event number) | `citation_volume` 37 | `volume = {37}` |
| Pages | 819-844 | `citation_firstpage` 819, `citation_lastpage` 844 | `pages = {819--844}` |
| DOI | 10.52202/079017-0025 | `citation_doi` 10.52202/079017-0025 | `doi = {10.52202/079017-0025}` |

Applied in commit 34a70b9, with an evidence comment, the same way as `wang2023infembed` and `safe2025`. The `refs.bib`
header now gives 22 identical, 9 completed and 7 cited only here (`bibdiff` against `docs/paper/refs.bib`, read only).
`docs/paper/refs.bib:57` lacks the same three fields, and this task does not own that file. Test build in
`$TMPDIR/np-cite`: 21 pages, 0 undefined, `main.blg` without warnings, 0 `[?]`, 0 overfull boxes. References start
on page 9, and the Bench2Drive entry renders as "volume 37, pages 819-844, 2024. doi: 10.52202/079017-0025".

## Proposed main.tex fixes for review r20

| # | Line | Now | Proposed | Why |
|---|---|---|---|---|
| 1 | 326 (+ tag) | "running count reached at least 283 by 2026-12-10" | "at least 287 by 2026-12-11", tagged `VARIANTS.md:2531` ("283 + 2 = 285", j86-j87), `:2596` ("285 + 2 = 287", j91-j92, "reconciled after parallel j86-j87"), `results/h21/j86/report.md:6` | true but stale; tries continued on 2026-12-11 |
| 2 | 1568, 1572 | "Lane P scored once: ..."; "Lane T scored once: ..." | "Lane P's Fail2Drive test scored once: ..."; "Lane T's Fail2Drive test scored once: ..." | r18 concern 110 scoped L729 to Fail2Drive, but the Timeline still says "scored once", and its 2026-12-10 row (L1574) records H4 rescored in both lanes |
| 3 | 862-863 | "non-inferiority needs the one-sided lower bound of A2 - A0 in driving score at -2 or above" | owner's choice: name the score, e.g. "in the runner's Leaderboard 2.0 driving score", or add a tag only | Bench2Drive Sec. 3.3 excludes the speed check from its driving score, while `score_composed_lb2` keeps the penalty below traffic speed (Task 1 note). Both arms use the same scorer, so the result stands. Only the name differs from the cited definition |
| 4 | 206 (comment) | "... a scan, not a full read" | add "full read (cite audit r14): Babu Sec. 4, 6, 8 report open-loop error per Bench2Drive ability category assigned from scene metadata, not recovery of the categories; Panda Sec. 4, 5.1, 5.2 and Tas Sec. 4, 5.1-5.5 have no failure groups (results/h21/cite-audit-neurips-20261211-r14.md, Task 3)" | the comment understates the evidence now on file |
| 5 | 658-659 | "two sensitivity variants include 0" | optional: "a sensitivity variant and a refit check both include 0" | `floor-ratio-ci/report.md:13-14` calls only the first one a sensitivity interval (nit) |

## Still open

- Holm step levels and issue 2; Davison and Hinkley's "basic" interval; Efron 1987's JASA text; Cochran. All are
  closed access and were not retried in this round.
- `docs/paper/refs.bib`: SAFE pages (`:296`) and the Bench2Drive volume, pages and DOI (`:57`). This task does not own
  that file.
- `freeze-rule/report.md:20` wording; replay route-list provenance (needs Savio).
- Whether Bench2Drive's released evaluation tool keeps the minimum-speed factor in its driving score (fix 3).
- r13 open items 2-5 (the L370 pointer, the L1006 wording, the Gupta closed-loop sentence, the L15-16 preamble) were not
  in this round's scope and are unchanged.

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH
git cherry-pick origin/lw/20261211-065917-15771
python -I keymap.py docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib     # 38 entries, 46 uses, 21 from L216
git diff 4e259e1..1e4fede -- docs/mock-paper/neurips/main.tex; git show {848b0f9,acc59a1,a7f89bc,a9f185e} -- docs/mock-paper/neurips/main.tex
python -I -c "<pools in docs/research/experiments/h27-fresh-seeds/in-sample-reference.json; results/h27/read.json; results/h21/pool-size/draws.json n100-full>"
python -I -c "<results/closed-loop/{holm,checks-P,checks-P-fixed,checks-T,checks-T-fixed}.json; hazard/summary.json>"
sed -n 105,150p adapters/simlingo/sweep_local.py; sed -n 80,92p docs/research/experiments/closed-loop-s6/score.py; sed -n 100,112p tests/test_local_sweep.py
grep -n "methods tried" docs/research/experiments/f2d-dev-simlingo/VARIANTS.md; sed -n 3,8p results/h21/{j78,j83,j86}/report.md
grep -n "" docs/research/comparison-table.md | sed -n 1,19p; grep -n "" results/h21/chance-floor/report.md | sed -n 26,40p
grep -n "read once\|Hazard arm\|Lane P targets\|dropped by more" docs/prereg-closed-loop.md; git tag -l 'closed-loop*'; git log -- results/closed-loop/
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf $TMPDIR/r14s/f2d.txt
# fetches, one each, curl -A 'cite-check/1.0 (generic)', into $TMPDIR/r14dl:
#   https://export.arxiv.org/api/query?id_list=2503.09594,2306.07957,2412.09602,2212.10156,1711.03938,2406.03877,2511.07292,2608.07361,2607.16938,2406.11624
#   https://arxiv.org/html/{2608.07361v1,2607.16938v1,2406.11624v5,2406.03877v3,2412.09602v2}; https://arxiv.org/pdf/2306.07957v2
#   https://api.crossref.org/works/{10.52202/079017-0025,10.1007/978-1-4899-4541-9_13}
#   https://api.openalex.org/works?filter=openalex:W2084007633|W2117897510|W2016381774
#   https://proceedings.neurips.cc/paper_files/paper/2024 and .../hash/017761f94a1cd66d01c041aff85492c4-Abstract-Datasets_and_Benchmarks_Track.html
python -I parse_arxiv.py arxiv.xml; python -I html2txt.py <html> <txt>; pdftotext -layout jaeger.pdf jaeger.txt
python -I bibdiff.py docs/mock-paper/neurips/refs.bib docs/paper/refs.bib
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-cite --keep-logs
grep -c -i undefined $TMPDIR/np-cite/main.log; cat $TMPDIR/np-cite/main.blg; grep -c -i overfull $TMPDIR/np-cite/main.log
pdfinfo $TMPDIR/np-cite/main.pdf; pdftotext $TMPDIR/np-cite/main.pdf; grep -c '\[?\]'
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
