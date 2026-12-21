Supported 470 / wrong 3 / unsupported 1 (recount.py 446 S and 3 W over 449 claims; quoted from reports 25 claims, 1 U).
# Fact check: the mock paper's appendices (docs/mock-paper/neurips/main.tex, Appendices A to H and the checklist)

Post hoc, descriptive. Branch lw/20261220-154539-7755, cut from origin/main at 1a0898c0. Scope: every printed number,
count, interval, date, hash and label from `\appendix` (main.tex:1046) to the end (main.tex:2337): Appendix A (full
comparison), B (non-blind models), C (chance floor), D (selection inside SimLingo), E (H27), F (closed loop), G
(limitations in full), H (timeline) and the NeurIPS checklist. The appendices have no `\input` files. Line numbers
are main.tex at 1a0898c0. S = supported, W = wrong, U = unsupported. A claim is one printed statement; it can hold
several numbers (for example an estimate with its interval). Numbers are S when the committed json value rounds to
the printed value at the printed precision. Nothing in `docs/mock-paper/` was edited (review r43 owns it); every W and
U below is for review round 44. `gaps/sealed/`, `docs/paper/` and UniAD files were not read.

## W and U for review round 44

| main.tex line | printed | correct value | source |
|---|---|---|---|
| 1409-1410 | "More axes raise every row's ratio" | false for the infraction log on the two-seed pool: its ratio falls from 1.8861 at 10 axes to 1.8803 at 15 (both window lengths; 1.89 -> 1.88 as printed elsewhere). Suggest "More axes raise every row's ratio but the infraction log's, which barely moves". The source report repeats the overstatement ("k raises every row's ratio", h27-window-topk/report.md:33) | results/h21/h27-window-topk/results.json pools.two.cells.W{20,50}_k{10,15}.rows.B3_infraction.ratio |
| 1673 | "behaviour from 1.12 to 1.23" (pair-counted ratio, dev pool to H27) | 1.12 to **1.22** (H27 pair ratio 1.2247; 0.16745 / 0.13673). The 1.23 is a double rounding of 1.225; the source report has the same slip (seed-repeat-inflation/report.md:32 and its table, :100). The tag at main.tex:1667 also prints 1.225 | results/h21/seed-repeat-inflation/seed-repeat.json pools.h27.scoring.pair.rows.B3_behaviour.ratio.point |
| 1476-1477 | j09 "stayed within 0.02 of their lower ends (1.62 against 1.60 to 1.77)" | borderline: unrounded the gap is 1.6152 - 1.5950 = 0.0202, just over 0.02; true only at the printed two decimals. Suggest "about 0.02" (behaviour's 0.012 is fine) | results/h27/read.json ratios.j09; docs/research/experiments/h27-fresh-seeds/in-sample-reference.json pools.no24.ratios.j09 |
| 1688-1698 | single-seed paragraph: "Split by seed, m23 is near 1 on every single seed ... that check finds no fresh seed unusual" | U (label): the per-seed result is a post hoc check (one of the 39) but the paragraph heading and text never say post hoc; every other post hoc result in Appendix E is labelled. Suggest heading "Single seeds, the seeds-25-26 pool and the secondary metric (post hoc)" or "A post hoc split by seed". The numbers themselves are S | results/h21/per-seed-floor/report.md:3 ("Post hoc, descriptive") |

Not printed, for the tag owner (no verdict counted): the tag at main.tex:1894 cites VARIANTS.md:942-943 for "B3-behaviour 0.219,
was 0.189" and "+0.153"; those lines are now :953-954. Every path named in an appendix tag (157 distinct paths) exists in
the clone, and every pattern (`results/h21/review-202612*.md`, `results/h27/axes3/*.json`) matches files.

## Sums and counts that should add up

- Table 6 (tab:final): 7 rows x 6 columns = 42 intervals, as Appendix G and checklist item 7 print; every bold cell is
  an interval that excludes 0 and every non-bold one includes 0 (recount, 42 bold checks S).
- Post hoc count 39: the folder list in Section 6's tag (main.tex:1007) names 38 folders under results/h21/ plus
  results/h27/fixed-units = 39; each exists with a protocol.md; first commits run 2026-12-07 (selection-inflation,
  pool-size) to 2026-12-20 (h27-three-seed-bca, pca-solver-sensitivity, paired-gap-coverage), matching the Timeline row
  "39 post hoc checks ... since 2026-12-07" (main.tex:2089).
- 325 tries: the method-search tally holds 52 rows with try numbers 274 to 325 (273 + 52 = 325); several rows share a
  worker's local try number (38 distinct numbers), but the reconciled total is 325, as VARIANTS.md's stop line and the
  Timeline's "at least 325" say.
- H27 pool: seeds 27 and 28 score 199 + 194 = 393 routes, 61 + 65 = 126 failing, 1 + 6 = 7 of 400 lost; with seed 29
  (196, 62) 589 routes and 188 failing.
- Closed loop: Lane P 34 routes x 15 seeds = 510 drives per arm; Lane T 27 x 15 = 405; Lane P's H4 47 routes at the
  first read + 12 rerun = 59.
- UniAD units 16 + 11 = 27 failing routes; each type 5 pairs x 6 seeds = 30 routes (recounted from the SimLingo test
  manifest, as the tag says; no UniAD file read).

## Claims checked against a report line (not json)

| main.tex line | claim | verdict | source |
|---|---|---|---|
| 1144-1145 | exactly the 14 failing PedestriansOnRoad routes driven by then sat in one cluster | S | docs/research/comparison-table.md:105 |
| 1239 | candidates built after 2026-11-19 had all three seeds in view | S | results/h21/selection-inflation/report.md, review note 2026-12-20 |
| 1281-1282 | 9-route axis, 2nd in m15-source, 3rd in m23 | S | in recount (h27-m15-vs-m23/results.json full_pool) |
| 1659-1660 | j138 top-10 minus m23 +0.037 [-0.001, +0.327] includes 0 | S | results/h21/j138/report.md:116 |
| 1664 | f2d-86's group at half the unit (2 of 4 pair items) | S | results/h21/pair-collapsed-rescore/report.md:30-31; results.json unit_items Ped 4 |
| 1688-1698 | the single-seed result (per-seed-floor) carries no post hoc label: the paragraph heading and its sentences call it only 'that check' | U (label) | results/h21/per-seed-floor/report.md:3 opens 'Post hoc, descriptive'; it is one of the 39 counted checks |
| 1696-1698 | m23 not unusual on either fresh seed under percentile and both corrections; unsearched rows lean low | S | results/h21/bca-floor/report.md:13-18 |
| 1799-1801 | caption targets = groups ranked 1-3 by size in the consensus run; all three marked buildable | S | docs/prereg-closed-loop.md:60-64, :92-93 |
| 1826-1831 | Lane T replay from the generic data's Town12 list, same for every arm; 34,000 + 30,535 frames | S | docs/prereg-closed-loop.md:47-52 |
| 1890-1893 | H25 ran once on 200 SimLingo dev routes (seed 24), first above behaviour, missed its bar | S | docs/research/experiments/h24-error-aware-grouping/protocol.md:17; docs/STATUS.md:606 |
| 1896-1898 | 645 of 1,185 routes, mostly passing, window ended a median of about 10 s early | S | docs/WHAT_BROKE.md:409-410 |
| 1903-1905 | behaviour 0.189 -> 0.219; m23 lead +0.183 -> +0.153; both intervals include 0 | S | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:620, :953-954 |
| 1941-1942 | 25 classes: 8 from CARLA Leaderboard 2.0, 17 from Fail2Drive | S | results/h21/cite-audit-neurips-20261212-r16.md:63-64 |
| 1982-1983 | three-seed lead never clears under the plan's units and weighting | S | results/h21/h27-three-seed-metric-admission/report.md, Answer and Reading 2 |
| 2013-2016 | Lane P audit ran after its fine-tunes and passed; Lane T's before training, passed | S | results/closed-loop/freeze-P.md:18-20; freeze-T.md:26; audit/P.json, audit/T.json passed true |
| 2201-2203 | 2,000-draw pair bootstrap; 10,000-draw route-cluster bootstrap | S | results/closed-loop/score-P.json draws 10000; comparison-table.md:48 |
| 2215 | 42 final intervals; 39 post hoc checks | S | in recount (7 x 6 cells; 39 folders) |
| 2232-2233 | 4,227 SU SimLingo test pool; about 1,590 SU (54.1 GPU-hours) TF++ | S | docs/JOURNAL.md:5181, :5164 |
| 2233-2234 | about 17,800 SU UniAD first arrays by 2026-11-18 | S | docs/JOURNAL.md:4452 |
| 2235 | 1,100 SU for the dev pool's seeds 25 and 26 | S | docs/JOURNAL.md:4355; h27-fresh-seeds/protocol.md:54 |
| 2235-2236 | 7,307 SU on one account by 2026-12-07 | S | docs/research/experiments/h27-fresh-seeds/protocol.md:54-55 |
| 2238 | H27 about 1,650 SU (estimate) | S | docs/STATUS.md:211; docs/JOURNAL.md:3328 |
| 2238-2239 | six Lane T fine-tunes, 6,187 to 6,396 s each, A40 | S | results/closed-loop/freeze-T.md:5, :7 (3 arms x 2 seeds) |
| 2240-2241 | UniAD caption job $1.93 | S | docs/research/comparison-table.md:22 |
| 2254 | item 12 (licences); item 5 (open access) | S | checklist order: Licenses is item 12, Open access item 5 |

## Every claim recounted from json (output of recount.py)

| main.tex line | claim | printed | recomputed | verdict |
|---|---|---|---|---|
| 1073 | tab:final caption col 1 | ['+0.048', '0.010', '0.114'] | [0.048, 0.01, 0.114] | S |
| 1073 | tab:final caption col 1 bold | True | True | S |
| 1073 | tab:final caption col 2 | ['+0.059', '0.026', '0.114'] | [0.059, 0.026, 0.114] | S |
| 1073 | tab:final caption col 2 bold | True | True | S |
| 1073 | tab:final caption col 3 | ['+0.083', '0.031', '0.163'] | [0.083, 0.031, 0.163] | S |
| 1073 | tab:final caption col 3 bold | True | True | S |
| 1074 | tab:final caption col 4 | ['+0.065', '0.030', '0.095'] | [0.065, 0.03, 0.095] | S |
| 1074 | tab:final caption col 4 bold | True | True | S |
| 1074 | tab:final caption col 5 | ['+0.066', '0.033', '0.100'] | [0.066, 0.033, 0.1] | S |
| 1074 | tab:final caption col 5 bold | True | True | S |
| 1074 | tab:final caption col 6 | ['+0.108', '0.040', '0.177'] | [0.108, 0.04, 0.177] | S |
| 1074 | tab:final caption col 6 bold | True | True | S |
| 1076 | tab:final query-mean col 1 | ['+0.049', '-0.006', '0.138'] | [0.049, -0.006, 0.138] | S |
| 1076 | tab:final query-mean col 1 bold | False | False | S |
| 1076 | tab:final query-mean col 2 | ['+0.025', '-0.011', '0.089'] | [0.025, -0.011, 0.089] | S |
| 1076 | tab:final query-mean col 2 bold | False | False | S |
| 1076 | tab:final query-mean col 3 | ['+0.006', '-0.012', '0.049'] | [0.006, -0.012, 0.049] | S |
| 1076 | tab:final query-mean col 3 bold | False | False | S |
| 1077 | tab:final query-mean col 4 | ['+0.010', '-0.019', '0.039'] | [0.01, -0.019, 0.039] | S |
| 1077 | tab:final query-mean col 4 bold | False | False | S |
| 1077 | tab:final query-mean col 5 | ['-0.000', '-0.025', '0.025'] | [-0.0, -0.025, 0.025] | S |
| 1077 | tab:final query-mean col 5 bold | False | False | S |
| 1077 | tab:final query-mean col 6 | ['+0.029', '-0.026', '0.090'] | [0.029, -0.026, 0.09] | S |
| 1077 | tab:final query-mean col 6 bold | False | False | S |
| 1079 | tab:final img-mean col 1 | ['+0.040', '-0.019', '0.160'] | [0.04, -0.019, 0.16] | S |
| 1079 | tab:final img-mean col 1 bold | False | False | S |
| 1079 | tab:final img-mean col 2 | ['+0.020', '-0.020', '0.099'] | [0.02, -0.02, 0.099] | S |
| 1079 | tab:final img-mean col 2 bold | False | False | S |
| 1079 | tab:final img-mean col 3 | ['-0.015', '-0.027', '0.028'] | [-0.015, -0.027, 0.028] | S |
| 1079 | tab:final img-mean col 3 bold | False | False | S |
| 1080 | tab:final img-mean col 4 | ['-0.005', '-0.026', '0.025'] | [-0.005, -0.026, 0.025] | S |
| 1080 | tab:final img-mean col 4 bold | False | False | S |
| 1080 | tab:final img-mean col 5 | ['-0.011', '-0.030', '0.014'] | [-0.011, -0.03, 0.014] | S |
| 1080 | tab:final img-mean col 5 bold | False | False | S |
| 1080 | tab:final img-mean col 6 | ['+0.011', '-0.026', '0.060'] | [0.011, -0.026, 0.06] | S |
| 1080 | tab:final img-mean col 6 bold | False | False | S |
| 1082 | tab:final m23 col 1 | ['-0.009', '-0.025', '-0.002'] | [-0.009, -0.025, -0.002] | S |
| 1082 | tab:final m23 col 1 bold | True | True | S |
| 1082 | tab:final m23 col 2 | ['-0.015', '-0.027', '0.007'] | [-0.015, -0.027, 0.007] | S |
| 1082 | tab:final m23 col 2 bold | False | False | S |
| 1082 | tab:final m23 col 3 | ['-0.019', '-0.033', '0.013'] | [-0.019, -0.033, 0.013] | S |
| 1082 | tab:final m23 col 3 bold | False | False | S |
| 1083 | tab:final m23 col 4 | ['+0.002', '-0.030', '0.036'] | [0.002, -0.03, 0.036] | S |
| 1083 | tab:final m23 col 4 bold | False | False | S |
| 1083 | tab:final m23 col 5 | ['+0.049', '0.017', '0.080'] | [0.049, 0.017, 0.08] | S |
| 1083 | tab:final m23 col 5 bold | True | True | S |
| 1083 | tab:final m23 col 6 | ['+0.038', '-0.027', '0.110'] | [0.038, -0.027, 0.11] | S |
| 1083 | tab:final m23 col 6 bold | False | False | S |
| 1085 | tab:final m40 col 1 | ['-0.002', '-0.012', '0.003'] | [-0.002, -0.012, 0.003] | S |
| 1085 | tab:final m40 col 1 bold | False | False | S |
| 1085 | tab:final m40 col 2 | ['-0.003', '-0.011', '0.006'] | [-0.003, -0.011, 0.006] | S |
| 1085 | tab:final m40 col 2 bold | False | False | S |
| 1085 | tab:final m40 col 3 | ['-0.003', '-0.013', '0.010'] | [-0.003, -0.013, 0.01] | S |
| 1085 | tab:final m40 col 3 bold | False | False | S |
| 1086 | tab:final m40 col 4 | ['-0.000', '-0.038', '0.033'] | [-0.0, -0.038, 0.033] | S |
| 1086 | tab:final m40 col 4 bold | False | False | S |
| 1086 | tab:final m40 col 5 | ['+0.048', '0.009', '0.083'] | [0.048, 0.009, 0.083] | S |
| 1086 | tab:final m40 col 5 bold | True | True | S |
| 1086 | tab:final m40 col 6 | ['+0.051', '-0.024', '0.121'] | [0.051, -0.024, 0.121] | S |
| 1086 | tab:final m40 col 6 bold | False | False | S |
| 1088 | tab:final B3-infraction col 1 | ['+0.015', '0.002', '0.042'] | [0.015, 0.002, 0.042] | S |
| 1088 | tab:final B3-infraction col 1 bold | True | True | S |
| 1088 | tab:final B3-infraction col 2 | ['+0.018', '0.004', '0.041'] | [0.018, 0.004, 0.041] | S |
| 1088 | tab:final B3-infraction col 2 bold | True | True | S |
| 1088 | tab:final B3-infraction col 3 | ['+0.024', '0.004', '0.056'] | [0.024, 0.004, 0.056] | S |
| 1088 | tab:final B3-infraction col 3 bold | True | True | S |
| 1089 | tab:final B3-infraction col 4 | ['+0.023', '0.005', '0.046'] | [0.023, 0.005, 0.046] | S |
| 1089 | tab:final B3-infraction col 4 bold | True | True | S |
| 1089 | tab:final B3-infraction col 5 | ['+0.022', '0.005', '0.044'] | [0.022, 0.005, 0.044] | S |
| 1089 | tab:final B3-infraction col 5 bold | True | True | S |
| 1089 | tab:final B3-infraction col 6 | ['+0.031', '-0.001', '0.078'] | [0.031, -0.001, 0.078] | S |
| 1089 | tab:final B3-infraction col 6 bold | False | False | S |
| 1091 | tab:final B7-pool col 1 | ['-0.016', '-0.045', '0.005'] | [-0.016, -0.045, 0.005] | S |
| 1091 | tab:final B7-pool col 1 bold | False | False | S |
| 1091 | tab:final B7-pool col 2 | ['-0.033', '-0.060', '-0.011'] | [-0.033, -0.06, -0.011] | S |
| 1091 | tab:final B7-pool col 2 bold | True | True | S |
| 1091 | tab:final B7-pool col 3 | ['-0.052', '-0.088', '-0.021'] | [-0.052, -0.088, -0.021] | S |
| 1091 | tab:final B7-pool col 3 bold | True | True | S |
| 1092 | tab:final B7-pool col 4 | ['-0.042', '-0.071', '-0.018'] | [-0.042, -0.071, -0.018] | S |
| 1092 | tab:final B7-pool col 4 bold | True | True | S |
| 1092 | tab:final B7-pool col 5 | ['-0.058', '-0.087', '-0.034'] | [-0.058, -0.087, -0.034] | S |
| 1092 | tab:final B7-pool col 5 bold | True | True | S |
| 1092 | tab:final B7-pool col 6 | ['-0.028', '-0.081', '0.023'] | [-0.028, -0.081, 0.023] | S |
| 1092 | tab:final B7-pool col 6 bold | False | False | S |
| 1094 | tab:final B3-behaviour scores | ['0.029', '0.042', '0.052', '0.092', '0.100', '0.088'] | [0.029, 0.042, 0.052, 0.092, 0.1, 0.088] | S |
| 1194 | bar as score two-unit mean | 0.0764 | 0.0764 | S |
| 1195 | bar PedestriansOnRoad | 0.1053 | 0.1053 | S |
| 1195 | bar RightConstruction | 0.1286 | 0.1286 | S |
| 1194 | comparisons in family | 16 | 16 | S |
| 1197 | null 3 clears bar (count) | 4 | 4 | S |
| 1197 | null 3 clearing cells | caption/2u, query-mean/2u, caption/Ped, img-mean/RC | caption/2u, query-mean/2u, caption/Ped, img-mean/RC | S |
| 1203 | bar 0.05/8 in % | 0.63 | 0.625 | S |
| 1204 | cells passing 0.05/8 (count) | 3 | 3 | S |
| 1209 | caption per-unit scores | ['0.11', '0.03'] | [0.11, 0.03] | S |
| 1210 | caption per-unit mean at most | 0.075 | 0.075 | S |
| 1210 | caption two-unit score | 0.077 | 0.077 | S |
| 1874 | behaviour minus floor | -0.002 | -0.0016 | S |
| 1875 | share of draws reaching behaviour (about half) | 0.5 | 0.5431 | S |
| 1129 | SimLingo units where caption is below behaviour (count of 7) | 3 | 3 | S |
| 1130 | BadParking, Crowd, RightConstruction caption vs behaviour | ['0.11', '0.18', '0.09', '0.13', '0.09', '0.17'] | [0.11, 0.18, 0.09, 0.13, 0.09, 0.17] | S |
| 1131 | caption above behaviour on every TF++ and UniAD primary unit | True | True | S |
| 1134 | B2 on SimLingo primary; caption | ['0.312', '0.169'] | [0.312, 0.169] | S |
| 1141 | interim routes, failing | ['869', '552'] | [869.0, 552.0] | S |
| 1142 | interim query-mean lead | ['+0.169', '0.047', '0.206'] | [0.169, 0.047, 0.206] | S |
| 1143 | interim Ped routes and score; final | ['14', '0.42', '16', '0.07'] | [14, 0.42, 16, 0.07] | S |
| 1167 | tab:dev caption SimLingo score | 0.169 | 0.169 | S |
| 1167 | tab:dev caption TF++ score | 0.169 | 0.169 | S |
| 1167 | tab:dev caption SimLingo minus behaviour | ['+0.038', '0.006', '0.077'] | [0.038, 0.006, 0.077] | S |
| 1167 | tab:dev caption bold | True | True | S |
| 1167 | tab:dev caption TF++ minus behaviour | ['+0.103', '0.033', '0.143'] | [0.103, 0.033, 0.143] | S |
| 1167 | tab:dev caption bold | True | True | S |
| 1168 | tab:dev query-mean SimLingo score | 0.157 | 0.157 | S |
| 1168 | tab:dev query-mean TF++ score | 0.046 | 0.046 | S |
| 1168 | tab:dev query-mean SimLingo minus behaviour | ['+0.026', '-0.023', '0.089'] | [0.026, -0.023, 0.089] | S |
| 1168 | tab:dev query-mean bold | False | False | S |
| 1168 | tab:dev query-mean TF++ minus behaviour | ['-0.019', '-0.052', '-0.004'] | [-0.019, -0.052, -0.004] | S |
| 1168 | tab:dev query-mean bold | True | True | S |
| 1169 | tab:dev img-mean SimLingo score | 0.121 | 0.121 | S |
| 1169 | tab:dev img-mean TF++ score | 0.063 | 0.063 | S |
| 1169 | tab:dev img-mean SimLingo minus behaviour | ['-0.010', '-0.033', '0.030'] | [-0.01, -0.033, 0.03] | S |
| 1169 | tab:dev img-mean bold | False | False | S |
| 1169 | tab:dev img-mean TF++ minus behaviour | ['-0.002', '-0.046', '0.038'] | [-0.002, -0.046, 0.038] | S |
| 1169 | tab:dev img-mean bold | False | False | S |
| 1170 | tab:dev m23 SimLingo score | 0.150 | 0.15 | S |
| 1170 | tab:dev m23 TF++ score | 0.062 | 0.062 | S |
| 1170 | tab:dev m23 SimLingo minus behaviour | ['+0.019', '-0.036', '0.089'] | [0.019, -0.036, 0.089] | S |
| 1170 | tab:dev m23 bold | False | False | S |
| 1170 | tab:dev m23 TF++ minus behaviour | ['-0.003', '-0.042', '0.032'] | [-0.003, -0.042, 0.032] | S |
| 1170 | tab:dev m23 bold | False | False | S |
| 1171 | tab:dev m40 SimLingo score | 0.154 | 0.154 | S |
| 1171 | tab:dev m40 TF++ score | 0.045 | 0.045 | S |
| 1171 | tab:dev m40 SimLingo minus behaviour | ['+0.023', '-0.049', '0.097'] | [0.023, -0.049, 0.097] | S |
| 1171 | tab:dev m40 bold | False | False | S |
| 1171 | tab:dev m40 TF++ minus behaviour | ['-0.020', '-0.055', '-0.005'] | [-0.02, -0.055, -0.005] | S |
| 1171 | tab:dev m40 bold | True | True | S |
| 1172 | tab:dev B3-infraction SimLingo score | 0.147 | 0.147 | S |
| 1172 | tab:dev B3-infraction TF++ score | 0.106 | 0.106 | S |
| 1172 | tab:dev B3-infraction SimLingo minus behaviour | ['+0.016', '-0.011', '0.051'] | [0.016, -0.011, 0.051] | S |
| 1172 | tab:dev B3-infraction bold | False | False | S |
| 1172 | tab:dev B3-infraction TF++ minus behaviour | ['+0.040', '0.013', '0.076'] | [0.04, 0.013, 0.076] | S |
| 1172 | tab:dev B3-infraction bold | True | True | S |
| 1173 | tab:dev B7-pool SimLingo score | 0.076 | 0.076 | S |
| 1173 | tab:dev B7-pool TF++ score | 0.022 | 0.022 | S |
| 1173 | tab:dev B7-pool SimLingo minus behaviour | ['-0.055', '-0.106', '0.001'] | [-0.055, -0.106, 0.001] | S |
| 1173 | tab:dev B7-pool bold | False | False | S |
| 1173 | tab:dev B7-pool TF++ minus behaviour | ['-0.044', '-0.086', '-0.019'] | [-0.044, -0.086, -0.019] | S |
| 1173 | tab:dev B7-pool bold | True | True | S |
| 1175 | tab:dev B3-behaviour | ['0.131', '0.066'] | [0.131, 0.066] | S |
| 1179 | SimLingo test pool routes, failing | ['1185', '357'] | [1185.0, 357.0] | S |
| 1221 | dev candidates | 53 | 53 | S |
| 1222 | dev candidates distinct | 46 | 46 | S |
| 1229 | dev winners | m23, m23, m15-source | m23, m23, m15-source | S |
| 1230 | dev winner held-out ranks | ['9', '1', '3'] | [9, 1, 3] | S |
| 1231 | dev inflation | ['+0.042', '-0.058', '+0.008'] | [0.0419, -0.0578, 0.008] | S |
| 1232 | dev mean inflation | -0.003 | -0.0026 | S |
| 1232 | content-distinct inflation (same reading: mixed signs) | mixed | mixed | S |
| 1233 | reports units: winners and held-out ranks | m23 m23 m23 1 1 1 | m23 m23 m23 1 1 1 | S |
| 1236 | B3-infraction held-out | ['0.200', '0.233', '0.208'] | [0.1999, 0.2335, 0.2078] | S |
| 1237 | winner held-out | ['0.167', '0.256', '0.170'] | [0.1674, 0.2557, 0.1695] | S |
| 1248 | H27 routes, failing | ['589', '188'] | [589, 188] | S |
| 1249 | H27 candidates | 9 | 9 | S |
| 1251 | H27 primary units count | 5 | 5 | S |
| 1251 | H27 inflation | ['+0.012', '-0.025', '+0.006'] | [0.0119, -0.0246, 0.0063] | S |
| 1252 | H27 primary reading | no conclusion | no conclusion | S |
| 1253 | H27 agreement | agrees | agrees | S |
| 1254 | H27 primary winners and ranks | m15-source x3, rank 1 x3, m23 wins 0 | m15-source x3, rank 1 x3, m23 wins 0 | S |
| 1255 | H27 reports units: m23 wins every fold | 3 | 3 | S |
| 1256 | H27 reports units: max /inflation/ within 0.02 | True | True | S |
| 1256 | same 9 on dev pool: mixed signs | mixed | mixed | S |
| 1258 | H27 winner held-out | ['0.257', '0.291', '0.261'] | [0.2566, 0.2906, 0.2615] | S |
| 1259 | H27 B3-infraction held-out | ['0.230', '0.174', '0.164'] | [0.2296, 0.1741, 0.1639] | S |
| 1268 | m15-source, m23 rank-averaged | ['0.2615', '0.2344'] | [0.2615, 0.2344] | S |
| 1268 | lead G | 0.027 | 0.0271 | S |
| 1268 | lead above bar 0.02 | 0.007 | 0.0071 | S |
| 1269 | G fixed-axes interval | ['-0.012', '0.056'] | [-0.0118, 0.0559] | S |
| 1271 | G refit interval | ['-0.103', '0.045'] | [-0.1034, 0.0453] | S |
| 1273 | delay term | 0.034 | 0.0342 | S |
| 1273 | delay fixed interval | ['0.014', '0.059'] | [0.014, 0.0592] | S |
| 1274 | delay refit interval | ['0.001', '0.078'] | [0.0015, 0.0779] | S |
| 1276 | dropped term | 0.010 | 0.01 | S |
| 1276 | route-L8 term | -0.017 | -0.0171 | S |
| 1280 | reading: delay, same on every seed | delay; same on every seed | delay; same on every seed | S |
| 1281 | PedestriansOnRoad share of G (%) | 55 | 55.1413 | S |
| 1281 | PedestriansOnRoad axis size, m15 position | ['9', '2'] | [9, 2] | S |
| 1282 | same axis is 3rd in m23 | 3 | 3 | S |
| 1283 | top-10 lead | 0.022 | 0.0216 | S |
| 1283 | top-10 lead is dropped axes (dropped term > G, delay 0) | True | True | S |
| 1330 | m23 rank-averaged; null A draws reaching it; draws | ['0.288', '0', '20000'] | [0.2884, 0, 20000] | S |
| 1332 | null B share reaching m23 (%) | 4.6 | 4.635 | S |
| 1332 | best of 300 median | 0.346 | 0.3459 | S |
| 1334 | readings at 300 and 53 | ordinary ordinary | ordinary ordinary | S |
| 1337 | N where m23 meets null B's best-of-N median | 15 | 14.6053 | S |
| 1295 | pool-size m23 medians | ['1.51', '1.85', '2.02', '2.11'] | [1.5088, 1.8506, 2.0176, 2.1073] | S |
| 1296 | pool-size m40 34 and 100 | ['1.50', '1.86'] | [1.5046, 1.864] | S |
| 1296 | pool-size query-mean 34 and 100 | ['1.46', '2.32'] | [1.4599, 2.318] | S |
| 1297 | pool-size B3-infraction range | ['2.09', '2.38'] | [2.0912, 2.3761] | S |
| 1301 | pool-size j09 34 and 100 | ['1.69', '1.48'] | [1.6867, 1.4774] | S |
| 1303 | pool-size img-mean-allseq 34 and 100 | ['1.79', '1.81'] | [1.793, 1.8054] | S |
| 1310 | pool-size B3-behaviour 34 and 100 | ['1.57', '1.48'] | [1.5651, 1.4751] | S |
| 1312 | m23 34-pair single-draw range | ['0.83', '2.71'] | [0.8302, 2.7082] | S |
| 1345 | seed 27 scored, failing | ['199', '61'] | [199, 61] | S |
| 1346 | seed 28 scored, failing | ['194', '65'] | [194, 65] | S |
| 1347 | lost routes (1 + 6 = 7 of 400) | 7 | 7 | S |
| 1348 | two-seed floor | 0.0985 | 0.0985 | S |
| 1359 | three-seed routes, failing | ['589', '188'] | [589, 188] | S |
| 1356 | seed 29 scored, failing (tag) | ['196', '62'] | [196, 62] | S |
| 1359 | three-seed floor | 0.0844 | 0.0844 | S |
| 1360 | three-seed ratios m23, m40, B3-infraction | ['2.78', '2.00', '2.11'] | [2.7779, 1.9951, 2.1072] | S |
| 1361 | in-sample three-seed m23, m40, B3-infraction | ['2.11', '1.86', '2.38'] | [2.1073, 1.864, 2.3761] | S |
| 1363 | three-seed m23 minus behaviour | ['+0.085', '-0.041', '0.157'] | [0.085, -0.0405, 0.1567] | S |
| 1363 | three-seed units drop Animals and both Construction, RightConstruction returns | True | True | S |
| 1367 | fixed three-seed groups on 27+28 vs refit | ['1.93', '1.27'] | [1.9307, 1.2706] | S |
| 1371 | U4 m23 two-seed, three-seed | ['1.35', '2.92'] | [1.3532, 2.9155] | S |
| 1372 | units on a fixed pool move m23 by (min, max) | ['0.08', '0.69'] | [0.0825, 0.6877] | S |
| 1373 | B3-infraction range in six cells | ['1.89', '2.23'] | [1.8861, 2.2337] | S |
| 1381 | m23 27+29, 28+29, 27+28 | ['2.79', '2.66', '1.27'] | [2.7916, 2.6649, 1.2706] | S |
| 1382 | m23 s27-29 - s27-28 | ['+1.52', '0.31', '2.24'] | [1.5209, 0.3064, 2.2434] | S |
| 1383 | m23 s28-29 - s27-28 | ['+1.39', '0.38', '1.78'] | [1.3943, 0.3821, 1.7838] | S |
| 1384 | m23 s27-28-29 - s27-29 | ['-0.01', '-0.62', '0.63'] | [-0.0137, -0.6171, 0.6253] | S |
| 1384 | m23 s27-28-29 - s28-29 | ['+0.11', '-0.17', '0.48'] | [0.113, -0.1717, 0.4785] | S |
| 1389 | two-seed floors range | ['0.098', '0.101'] | [0.0985, 0.1015] | S |
| 1390 | B3-infraction 27+29 - 27+28 | ['+0.19', '-0.20', '0.42'] | [0.1903, -0.1969, 0.4196] | S |
| 1391 | B3-infraction 28+29 - 27+28 | ['-0.06', '-0.38', '0.30'] | [-0.065, -0.3766, 0.2978] | S |
| 1390 | controls with a seed-29 rise wholly above 0 | 0 | 0 | S |
| 1393 | dev two-seed m23 range | ['1.64', '2.00'] | [1.6378, 1.995] | S |
| 1402 | W50/k5 ratio and distance under 1.2 | ['1.14', '0.065'] | [1.1355, 0.0645] | S |
| 1403 | W20/k15 ratio and distance over 1.7 | ['1.73', '0.033'] | [1.7334, 0.0334] | S |
| 1403 | Rule A readings (fell, held, 3 no conclusion) | fell 1, held 1, no_conclusion 4 | fell 1, held 1, no_conclusion 4 | S |
| 1405 | flip intervals | ['0.85', '1.22', '0.99', '1.78'] | [0.8532, 1.2224, 0.9883, 1.7787] | S |
| 1409 | Rule B: held in all three W20 cells, no W50 cell | W20 3, W50 0 | W20 3, W50 0 | S |
| 1409 | more axes raise every row's ratio (rows that do not rise) | none | B3_infraction W20 k10->15 1.8861->1.8803; B3_infraction W50 k10->15 1.8861->1.8803 | W |
| 1410 | m23 vs behaviour includes 0 in every cell of both pools | True | True | S |
| 1412 | three-seed: held in five of six | 5 | 5 | S |
| 1424 | tab:h27 m23 score, ratio | ['0.125', '1.27'] | [0.1252, 1.2706] | S |
| 1424 | tab:h27 m23 dev-pool range | ['1.64', '2.00'] | [1.6378, 1.995] | S |
| 1424 | tab:h27 m23 minus behaviour | ['+0.008', '-0.075', '0.039'] | [0.0083, -0.0748, 0.0385] | S |
| 1424 | tab:h27 m23 bold | False | False | S |
| 1425 | tab:h27 m40 score, ratio | ['0.135', '1.38'] | [0.1355, 1.3755] | S |
| 1425 | tab:h27 m40 dev-pool range | ['1.65', '1.95'] | [1.6465, 1.9508] | S |
| 1425 | tab:h27 m40 minus behaviour | ['+0.019', '-0.065', '0.076'] | [0.0186, -0.0654, 0.0763] | S |
| 1425 | tab:h27 m40 bold | False | False | S |
| 1426 | tab:h27 j09 score, ratio | ['0.159', '1.62'] | [0.1591, 1.6152] | S |
| 1426 | tab:h27 j09 dev-pool range | ['1.60', '1.77'] | [1.595, 1.7745] | S |
| 1426 | tab:h27 j09 minus behaviour | ['+0.042', '-0.042', '0.079'] | [0.0423, -0.0419, 0.079] | S |
| 1426 | tab:h27 j09 bold | False | False | S |
| 1427 | tab:h27 query-mean score, ratio | ['0.167', '1.70'] | [0.1672, 1.6975] | S |
| 1427 | tab:h27 query-mean minus behaviour | ['+0.050', '-0.040', '0.102'] | [0.0504, -0.04, 0.1018] | S |
| 1427 | tab:h27 query-mean bold | False | False | S |
| 1428 | tab:h27 img-mean-allseq score, ratio | ['0.163', '1.66'] | [0.1634, 1.6592] | S |
| 1428 | tab:h27 img-mean-allseq minus behaviour | ['+0.047', '-0.038', '0.103'] | [0.0466, -0.0384, 0.1035] | S |
| 1428 | tab:h27 img-mean-allseq bold | False | False | S |
| 1429 | tab:h27 B3-infraction score, ratio | ['0.186', '1.89'] | [0.1858, 1.8861] | S |
| 1429 | tab:h27 B3-infraction dev-pool range | ['2.00', '2.18'] | [2.002, 2.1826] | S |
| 1429 | tab:h27 B3-infraction minus behaviour | ['+0.069', '0.021', '0.105'] | [0.0689, 0.0211, 0.1047] | S |
| 1429 | tab:h27 B3-infraction bold | True | True | S |
| 1431 | tab:h27 B3-behaviour score, ratio | ['0.117', '1.19'] | [0.1168, 1.1861] | S |
| 1431 | tab:h27 B3-behaviour dev-pool range | ['1.17', '1.51'] | [1.1742, 1.5089] | S |
| 1434 | tab:h27 caption routes, failing, units | ['393', '126', '7'] | [393, 126, 7] | S |
| 1439 | two-seed top-10: no interval vs behaviour excludes 0 | 0 | 0 | S |
| 1440 | three seeds: intervals vs behaviour excluding 0 (both metrics) | 0 | 0 | S |
| 1441 | three-seed infraction minus behaviour | ['+0.028', '-0.034', '0.077'] | [0.0284, -0.0345, 0.0765] | S |
| 1453 | units: 7, two Construction, no RightConstruction | 7 True | 7 True | S |
| 1464 | held bar 80% of 2.11 | 1.7 | 1.687 | S |
| 1465 | no25 two-seed m23 and its reading | 1.64 no_conclusion | 1.64 no_conclusion | S |
| 1469 | dev two-seed pools routes, failing | ['393', '398', '108', '122'] | [393, 398, 108, 122] | S |
| 1476 | j09 fresh minus dev lower end, within 0.02 (unrounded 0.0202) | True | False | W |
| 1476 | B3_behaviour fresh minus dev lower end, within 0.02 (unrounded 0.0119) | True | True | S |
| 1317 | three-seed 34-pair m23 median (20 draws) | 1.76 | 1.7619 | S |
| 1318 | three-seed rises m23, m40, query-mean | ['0.35', '0.16', '0.62'] | [0.3454, 0.1598, 0.6215] | S |
| 1320 | two-seed m23 rises no24, no25, no26, H27 | ['0.72', '0.19', '0.48', '0.02'] | [0.7245, 0.1941, 0.4769, 0.0151] | S |
| 1321 | answer: not seen at two seeds per pair | not_seen_at_two_seeds_per_pair | not_seen_at_two_seeds_per_pair | S |
| 1489 | H27 m23 lower at all four sizes | all_sizes | all_sizes | S |
| 1490 | by 0.015 to 0.37 | ['0.015', '0.37'] | [0.0151, 0.3672] | S |
| 1490 | infraction lower at 34 and 100 only | 34 100 | 34 100 | S |
| 1492 | paired below mean 34, 50, 67 | ['8', '12', '14', '20', '16', '20'] | [8, 12, 14, 20, 16, 20] | S |
| 1514 | exact PCA m23 two-seed | 1.25 | 1.2524 | S |
| 1515 | m40 three-seed interval vs 1 moves with PCA seed | True | True | S |
| 1710 | m23 two-seed top-10 under exact PCA | 1.66 | 1.6636 | S |
| 1520 | 67-pair draws | 2000 | 2000 | S |
| 1523 | share at or below: m23, m40, behaviour, infraction (%) | ['1.8', '4.2', '4.6', '7.5'] | [1.85, 4.15, 4.65, 7.5] | S |
| 1525 | m23 fresh minus draws | ['-0.70', '-1.70', '-0.16'] | [-0.6994, -1.7035, -0.1604] | S |
| 1526 | m40, behaviour, infraction include 0 | True | True | S |
| 1535 | finite-population factor | 1.74 | 1.7408 | S |
| 1535 | sensitivity interval | ['-2.21', '0.29'] | [-2.2139, 0.288] | S |
| 1537 | D1 refit interval | ['-1.50', '0.50'] | [-1.4995, 0.4979] | S |
| 1538 | fresh bootstrap median, point, interval | ['1.08', '1.27', '0.80', '1.41'] | [1.0768, 1.2706, 0.7965, 1.4073] | S |
| 1539 | draws admitting 4 to 6 units (most) | 1805 | 1805 | S |
| 1539 | fresh pool units | 7 | 7 | S |
| 1530 | three-seed paired gap | ['+0.67', '-0.21', '1.38'] | [0.6706, -0.2124, 1.3848] | S |
| 1531 | D34 BCa (sign flipped) | ['0.10', '1.68'] | [0.1047, 1.6815] | S |
| 1531 | BCa end misses in 300; expected | ['37', '300', '8'] | [37, 300, 7.5] | S |
| 1531 | no method calibrated on the gap (rescaled, protocol's primary) | True | True | S |
| 1546 | dev two-seed m23 percentile intervals | ['1.02', '2.55', '0.79', '2.06', '0.93', '2.19'] | [1.0189, 2.5462, 0.7918, 2.0639, 0.9302, 2.1933] | S |
| 1548 | no24 - no25 | ['+0.36', '-0.20', '0.99'] | [0.3572, -0.2018, 0.9889] | S |
| 1553 | no24 (seeds 25-26) m23 lower end BCa, basic | ['1.54', '1.44'] | [1.5394, 1.4439] | S |
| 1556 | H27 BCa | ['1.16', '1.75'] | [1.1559, 1.7458] | S |
| 1557 | every BCa upper end unstable | True | True | S |
| 1560 | sub-pools, pairs, draws | ['300', '50', '2000'] | [300, 50, 2000] | S |
| 1562 | m23 lower-end miss BCa, basic (%) | ['12.3', '10.3'] | [12.3333, 10.3333] | S |
| 1564 | m23 percentile lower-end misses | 0 | 0 | S |
| 1566 | no overcorrection for j09, behaviour, infraction | True | True | S |
| 1569 | percentile biased low in every row | True | True | S |
| 1572 | 30 pairs: rescaled BCa and basic misses of 100 | ['6', '6'] | [6, 6] | S |
| 1573 | 70 pairs: rescaled misses, overcorrects; raw not called | 15 15 True False | 15 15 True False | S |
| 1574 | percentile m23 lower-end misses at 30 and 70 | ['0', '0'] | [0, 0] | S |
| 1578 | H27: no method calibrated (rescaled) | True | True | S |
| 1579 | H27 percentile m23 lower misses | 0 | 0 | S |
| 1581 | H27 BCa, basic misses; called BCa only | 18 15 True False | 18 15 True False | S |
| 1582 | H27 raw ends 9 and 8, neither called | 9 8 False False | 9 8 False False | S |
| 1583 | both corrections too high for m40 on both pools | True | True | S |
| 1590 | rows rescored | 24 | 24 | S |
| 1595 | Spearman dev score | ['0.21', '-0.25', '0.59'] | [0.2073, -0.2466, 0.5905] | S |
| 1596 | Spearman floor ratio | ['0.78', '0.47', '0.92'] | [0.7771, 0.4702, 0.9214] | S |
| 1597 | top-5 drop, dev score | ['0.091', '0.018', '0.158'] | [0.0909, 0.0184, 0.1577] | S |
| 1597 | top-5 drop, floor ratio | ['0.30', '0.17', '0.45'] | [0.3048, 0.1734, 0.4506] | S |
| 1598 | floor-ratio top 5 holds infraction log and query-mean | True | True | S |
| 1612 | searched rows pooling whole-route L8 (16 j fits + m23) | 17 | 17 | S |
| 1615 | searched rows fit on H27 | 17 | 17 | S |
| 1607 | PedestriansOnRoad share of spread H21b, H27 (%) | ['100', '98'] | [100.0316, 98.4616] | S |
| 1609 | slope | ['0.56', '0.32', '0.72'] | [0.5648, 0.3219, 0.7223] | S |
| 1620 | no row's interval above m23 on any of four scores | True | True | S |
| 1622 | median width, largest lead | ['1.59', '0.40'] | [1.5898, 0.4019] | S |
| 1622 | rows frozen | 0 | 0 | S |
| 1631 | rows in the seed-copy check | 6 | 6 | S |
| 1635 | PedestriansOnRoad failing routes, pairs | ['9', '4'] | [9, 4] | S |
| 1635 | m23 best group size, f2d-86 routes | ['4', '3'] | [4, 3] | S |
| 1637 | max pair | f2d-86 | f2d-86 | S |
| 1642 | refit without f2d-86 vs full | ['0.073', '0.444'] | [0.0732, 0.4444] | S |
| 1644 | one-copy drop each seed, three-copy drop | ['0.069', '0.069', '0.069', '0.371'] | [0.0694, 0.0694, 0.0694, 0.3713] | S |
| 1646 | later tries in R | 35 | 35 | S |
| 1649 | mean deficit | ['0.086', '-0.037', '0.219'] | [0.0864, -0.0366, 0.2192] | S |
| 1650 | unit deficits Ped, Custom, Wall | ['0.263', '-0.004', '0.000'] | [0.2635, -0.0043, 0.0] | S |
| 1651 | best route-L8 group on Ped | 0.068 | 0.0682 | S |
| 1655 | tally rows | 52 | 52 | S |
| 1656 | points above m23; wholly below | ['0', '21'] | [0, 21] | S |
| 1657 | match the unit worse; median share (%) | ['46', '82'] | [46, 81.6605] | S |
| 1659 | top-10 j138, m23 | ['0.432', '0.395'] | [0.4317, 0.3946] | S |
| 1660 | primary units j74, j139 minus m23 | ['+0.019', '+0.009'] | [0.0188, 0.0086] | S |
| 1660 | j74 and j139 intervals include 0 | True | True | S |
| 1664 | m23 first at pair level | 1 | 1 | S |
| 1665 | rows wholly below m23: pair, route, of | ['2', '11', '33'] | [2, 11, 33] | S |
| 1666 | locked reading clear | False | False | S |
| 1669 | m23 score route, pair | ['0.190', '0.193'] | [0.19, 0.1927] | S |
| 1669 | m23 ratio route, pair | ['2.11', '1.44'] | [2.1073, 1.4421] | S |
| 1670 | failing routes, failing pairs | ['174', '59'] | [174, 59] | S |
| 1670 | floor route, pair | ['0.090', '0.134'] | [0.0901, 0.1336] | S |
| 1671 | pair floors H21b, H27 | ['0.134', '0.137'] | [0.1336, 0.1367] | S |
| 1672 | pair ratio m23 H21b -> H27 | ['1.44', '1.07'] | [1.4421, 1.0665] | S |
| 1673 | pair ratio B3_infraction H21b -> H27 | ['1.56', '1.63'] | [1.5617, 1.63] | S |
| 1673 | pair ratio B3_behaviour H21b -> H27 | ['1.12', '1.23'] | [1.1158, 1.2247] | W |
| 1675 | m23 pair drop | ['0.376', '-0.162', '0.844'] | [0.3756, -0.1619, 0.8443] | S |
| 1678 | m23 scenario drop | ['0.530', '-0.194', '1.038'] | [0.5305, -0.1944, 1.038] | S |
| 1679 | infraction scenario drop | ['0.086', '-0.282', '0.288'] | [0.0863, -0.2817, 0.2884] | S |
| 1680 | bands differ | most part | most part | S |
| 1682 | choices | 120 | 120 | S |
| 1684 | m23 fell more in; interval above 0 in | ['114', '1'] | [114.0, 1.0] | S |
| 1685 | plan's cell | ['+0.036', '-0.041', '0.136'] | [0.0364, -0.0412, 0.1355] | S |
| 1694 | m23 seeds 27, 28 | ['0.93', '1.32'] | [0.9269, 1.3233] | S |
| 1693 | m23 near 1 on every seed (max /ratio-1/) | 0.32 | 0.3233 | S |
| 1695 | infraction and behaviour lower on both fresh seeds than every dev seed | True | True | S |
| 1695 | units per seed (min, max) | ['1', '2'] | [1, 2] | S |
| 1702 | no24 pool m23, m40, reading | 2.00 1.95 held | 2.00 1.95 held | S |
| 1709 | top-10 m23, behaviour, m40 | ['1.29', '1.57', '1.32'] | [1.2894, 1.572, 1.3166] | S |
| 1710 | top-10 separates no pair | 0 | 0 | S |
| 1724 | Lane P drives per arm | 510 | 510 | S |
| 1724 | Lane P failure rates A0-A3 | ['88.0', '83.7', '87.1', '87.6'] | [88.0392, 83.7255, 87.0588, 87.6471] | S |
| 1724 | Lane P routes x seeds | 34 x 15 | 34 x 15 | S |
| 1765 | Lane T drives per arm | 405 | 405 | S |
| 1765 | Lane T failure rates A0-A3 | ['87.4', '81.2', '79.8', '78.8'] | [87.4074, 81.2346, 79.7531, 78.7654] | S |
| 1765 | Lane T routes x seeds | 27 x 15 | 27 x 15 | S |
| 1731 | P H1 | ['+1.0', '-4.1', '+8.0', '0.43'] | [0.9804, -4.1176, 8.0392, 0.4282] | S |
| 1732 | P H2 | ['+0.6', '-5.1', '+4.9'] | [0.5882, -5.098, 4.902] | S |
| 1733 | P A0-A1 | ['+4.3', '-2.2', '+12.7', '0.13'] | [4.3137, -2.1569, 12.7451, 0.1318] | S |
| 1734 | P A0-A3 | ['+0.4', '-6.3', '+8.4', '0.50'] | [0.3922, -6.2745, 8.4314, 0.4968] | S |
| 1737 | P H3 | ['-0.35', '-3.1', '+2.4', '0.64'] | [-0.3472, -3.125, 2.4306, 0.6398] | S |
| 1747 | P H3 pairs, routes, A0, A2 % | ['288', '144', '45.8', '46.2'] | [288, 144, 45.8333, 46.1806] | S |
| 1738 | P H4 | ['-0.19', '-2.80', '+2.40', '-2.35'] | [-0.1876, -2.8028, 2.4026, -2.35] | S |
| 1740 | P H4 rescored | ['-1.39', '-3.81', '+1.01', '-3.42'] | [-1.3907, -3.8136, 1.0127, -3.4152] | S |
| 1749 | P H4 routes first read, rescored; rerun 12 | ['47', '59', '12'] | [47, 59, 12] | S |
| 1772 | T H1 | ['+7.7', '0.0', '+16.3', '0.027', '0.025'] | [7.6543, 0.0, 16.2963, 0.027, 0.025] | S |
| 1773 | T H2 | ['-1.0', '-10.9', '+6.9'] | [-0.9877, -10.8642, 6.9136] | S |
| 1774 | T A0-A1 | ['+6.2', '+1.0', '+12.1', '0.007'] | [6.1728, 0.9877, 12.0988, 0.0072] | S |
| 1775 | T A0-A3 | ['+8.6', '+0.5', '+19.0', '0.021'] | [8.642, 0.4938, 19.0123, 0.0207] | S |
| 1778 | T H3 | ['+2.8', '-4.2', '+9.7', '0.23'] | [2.7778, -4.1667, 9.7222, 0.2336] | S |
| 1787 | T H3 A0, A2 % | ['60.4', '57.6'] | [60.4167, 57.6389] | S |
| 1779 | T H4 corrected | ['+1.88', '-1.83', '+5.30', '-1.18'] | [1.8825, -1.8275, 5.3046, -1.1773] | S |
| 1788 | T H4 routes, dropped | ['59', '0'] | [59, 0] | S |
| 1789 | T H4 first read invalid (estimate) | invalid | invalid | S |
| 1813 | Holm: T p, first-step level, passes | ['0.027', '0.025', 'False'] | [0.027, 0.025, 'False'] | S |
| 1814 | neither H2 tested | False False | False False | S |
| 1815 | P listed level; P p | ['0.05', '0.43'] | [0.05, 0.4282] | S |
| 1805 | flagged hazard targets 1, 4, 7 | hazard01 hazard07 | hazard01 hazard07 | S |
| 1829 | about 64,500 new frames per arm (34,000 + 30,535 replay), to the hundred | 64500 | 64500 | S |
| 1830 | targeted share 6,800 / 64,535 | 0.1 | 0.1054 | S |
| 1841 | UniAD unit failing 16 + 11 = 27 | 27 | 27 | S |
| 1841 | UniAD failing routes | 837 | 837 | S |
| 1846 | SimLingo seven units range | ['7', '6', '46'] | [7, 6, 46] | S |
| 1849 | pairs per UniAD type, seeds | ['5', '5', '6'] | [5, 5, 6] | S |
| 1859 | intervals in the final table | 42 | 42 | S |
| 1987 | rescore: SimLingo coverage, B3-infraction | ['1185', '357', '0.147'] | [1185, 357, 0.1474] | S |
| 1921 | dev m23 percentile pair interval | ['2.11', '1.06', '2.63'] | [2.1073, 1.0642, 2.6264] | S |
| 1924 | dev m23 BCa | ['1.68', '3.27'] | [1.6774, 3.2667] | S |
| 1935 | pair and scenario ratios | ['1.44', '0.72', '1.63', '1.58', '0.68', '1.82'] | [1.4421, 0.7225, 1.6339, 1.5795, 0.681, 1.8241] | S |
| 1943 | lower ends by route key and class key | ['1.16', '1.22'] | [1.155, 1.2195] | S |
| 1964 | m23 minus infraction pair key | ['-0.061', '-0.120', '-0.019'] | [-0.0606, -0.12, -0.0191] | S |
| 1965 | class key | ['-0.133', '0.010'] | [-0.1333, 0.0095] | S |
| 1966 | infraction over behaviour holds under both keys | above above | above above | S |
| 1975 | query-mean over behaviour, dev (%) | ['7', '10'] | [6.9444, 9.6154] | S |
| 1976 | infraction over behaviour, dev (%) | ['94', '91'] | [93.75, 91.3462] | S |
| 1976 | infraction over behaviour, H27 (%) | ['75', '75'] | [75.0, 75.0] | S |
| 1977 | infraction over m23, H27 (%) | ['67', '66'] | [66.6667, 66.0714] | S |
| 1982 | three seeds (%) | ['78', '61'] | [78.4722, 61.25] | S |
| 1970 | choices per pool; no reversal | 144 0 | 144 0 | S |
| 1997 | stand-in failure rates P, T (%) | ['58.5', '78.5'] | [58.5, 78.481] | S |
| 1997 | stand-in routes P, T | ['34', '27'] | [34, 27] | S |
| 1998 | released planners failed (%) | ['88.0', '87.4'] | [88.0392, 87.4074] | S |
| 2003 | P caption vs generic; T caption vs generic (%) | ['87.1', '83.7', '79.8', '81.2'] | [87.0588, 83.7255, 79.7531, 81.2346] | S |
| 2027 | infraction lead raw | ['+0.081', '0.036', '0.121'] | [0.0812, 0.0356, 0.1211] | S |
| 2031 | conditioned | ['-0.008', '-0.033', '0.012'] | [-0.0081, -0.0326, 0.0122] | S |
| 2032 | m23 R and interval, reading | ['0.79', '-0.79', '0.90'] | [0.7883, -0.7882, 0.899] | S |
| 2032 | m23 reading | mixed | mixed | S |
| 2036 | m23 minus behaviour raw | ['+0.057', '-0.004', '0.135'] | [0.057, -0.0043, 0.1349] | S |
| 2038 | pair null m23 excess | ['+0.064', '-0.022', '0.128'] | [0.0635, -0.0217, 0.1275] | S |
| 2040 | pair null infraction lead | ['+0.013', '-0.015', '0.042'] | [0.0134, -0.0154, 0.0416] | S |
| 2058 | f2d-freeze-1 tagger date (PT) | 2026-11-16 23:03 | 2026-11-16 23:03 | S |
| 2060 | views-prereg-v1 date | 2026-11-19 | 2026-11-19 | S |
| 2069 | closed-loop-prereg-v1 date (PT) | 2026-12-04 14:22 | 2026-12-04 14:22 | S |
| 2102 | closed-loop-freeze-P (PT) | 2026-12-04 15:16 | 2026-12-04 15:16 | S |
| 2103 | closed-loop-freeze-T date | 2026-12-06 | 2026-12-06 | S |
| 2098 | tagged commit outside main history | True | True | S |
| 2100 | 9b9bb92 same author time as tagged commit | True | True | S |
| 2101 | byte-identical plan file | True | True | S |
| 2101 | plan unchanged since 9b9bb92 | 9b9bb92 | 9b9bb92 | S |
| 2073 | commit caee3cc date (PT) | 2026-12-06 | 2026-12-06 | S |
| 2075 | commit 92a34d3 date (PT) | 2026-12-08 | 2026-12-08 | S |
| 2075 | commit e73777d date (PT) | 2026-12-08 | 2026-12-08 | S |
| 2077 | commit c7a310c date (PT) | 2026-12-09 | 2026-12-09 | S |
| 2079 | commit 4b3d72e date (PT) | 2026-12-10 | 2026-12-10 | S |
| 2079 | commit 3a15710 date (PT) | 2026-12-10 | 2026-12-10 | S |
| 2081 | commit 5402347 date (PT) | 2026-12-11 | 2026-12-11 | S |
| 2083 | commit 4a09287 date (PT) | 2026-12-14 | 2026-12-14 | S |
| 2066 | chance floor first commit; 100k-draw, one-bar commit | ['2026-11-29', '2026-11-30'] | ['2026-11-29', '2026-11-30'] | S |
| 2062 | interim read journal entry | 2026-11-22 | 2026-11-22 | S |
| 2064 | final read journal entry, 1,198 routes | 2026-11-25 1198 | 2026-11-25 1198 | S |
| 2089 | post hoc checks first committed from, to | ['2026-12-07', '2026-12-20'] | ['2026-12-07', '2026-12-20'] | S |
| 1870 | post hoc folders listed in Section 6's tag | 39 | 39 | S |
| 1870 | listed folders that exist with protocol.md | 39 | 39 | S |
| 2083 | tries: 273 before j71 + 52 tallied rows | 325 | 325 | S |
| 2083 | tally try numbers span | ['274', '325'] | [274, 325] | S |

## Commands

```
L=~/autoresearch-local; wt=$L/wt/20261220-154539-7755
git clone -q --local $L/land $wt && cd $wt && git fetch -q $L/land lw/20261220-154539-7755:lw/20261220-154539-7755; git checkout -q lw/20261220-154539-7755
# results/savio linked and results/h21 copied from $L/data as RESUME-RULES.txt says
sed -n '1046,2337p' docs/mock-paper/neurips/main.tex          # the appendices, read in full
# every tagged path exists:
grep -oE '(results|docs|research|src|scripts|adapters|configs|tests|upstream-99p|dashboard)/[A-Za-z0-9_./*-]+' <appendix> | sort -u | xargs ls
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-appendices-20261220/recount.py > results/h21/factcheck-mock-appendices-20261220/recount.txt
git for-each-ref refs/tags; git log --reverse -- results/h21/<folder>   # dates, inside recount.py
python scripts/check_sealed_imports.py
```

recount.py reads only committed json/csv/npz files, git metadata and the tex; it writes nothing but stdout. It needs
numpy. Line numbers in it are main.tex at 1a0898c0; a later edit to main.tex shifts them but not the values.
