Supported 248 / wrong 4 / unsupported 1 (recount.py: 253 claims; 215 recomputed from json, npz, git or the tex, 38 checked against the source line they quote).
# Fact check: the mock paper's main body (docs/mock-paper/neurips/main.tex, title to `\appendix`)

Post hoc, descriptive. Branch lw/20261220-205431-13635, cut from main at 025cee27; main.tex last changed in 012d44bc
(review r44). Scope: every printed number, count, interval, ratio, date, hash and label from the title (main.tex:60)
to the first `\appendix` (main.tex:1055): the abstract, Sections 1 to 6, Tables 1 and 2, the three figure captions
and the body's source tags. Line numbers are main.tex at 012d44bc. Method and format follow the appendix check
(`results/h21/factcheck-mock-appendices-20261220/report.md`): S = supported, W = wrong, U = unsupported; a claim is
one printed statement and can hold several numbers; a number is S when the committed source rounds to it at the
printed precision; an inequality is checked on the unrounded value. `recount.py` first asserts that every printed
number it checks is on the tex line it names, so the line column is checked too. Nothing in `docs/mock-paper/` was
edited (review r45 owns it); every W and U below is for review round 46. `gaps/sealed/`, `docs/paper/` and UniAD
files were not read (paths under them were tested for existence only).

## W and U for review round 46

| main.tex line | printed | correct value | source |
|---|---|---|---|
| 102 (abstract), 177 (Finding 2 bullet), 647 (Section 4.2), 985 (Section 6) | "captions and two activation views ... kept 93% or more" of their score-to-floor ratio | false by a hair: the caption row kept **0.929** (92.9%), below 93%; img-mean 1.162, query-mean 1.013. True only at the printed whole percent, and the inputs are 3-decimal scores, so the unrounded share lies between 0.920 and 0.938. Same kind of slip as the appendix check's j09 "within 0.02". Suggest "kept 93% to 116% of their score-to-floor ratio" (the form the other rows already use, "27% to 45%"), or "about 93% or more". Line 649's "0.93 for the caption row" is S and needs no change | `dashboard/src/data/transfer.json` uniadRatio / simlingoRatio = 2.513 / 2.706; recomputed from `results/h21/chance-floor/chance.json` (null2 best_size_mean 0.06246 and 0.03064) and the scores 0.169 (comparison-table.md:55) and 0.077 (chance.json uniad multiplicity) |
| 758-761 | "Rescored with other window lengths and axis counts, the two-seed reading turns to 'fell' in one setting and 'held' in another" | U (label): this is a post hoc check (one of the 39) but the sentence carries no label, and it sits in the H27 paragraph whose first claim is the locked, pre-registered read, so it can be read as part of that test; its neighbours at 743 ("post hoc paired percentile interval") and 751 ("A post hoc, descriptive refit") are labelled. Suggest "Rescored post hoc with other window lengths ...". The numbers (fell at W50/k5, 0.065 under 1.2; held at W20/k15, 0.033 over 1.7) are S | `results/h21/h27-window-topk/report.md`:3 ("Post hoc, descriptive"); results.json pools.two.cells |

*Note 2026-12-21 (consistency r8):* review r45 (3a5f83e8) ran beside this check and changed main.tex. At r45 the
"93% or more" lines are 102, 177, 648 and 987. The label item is at 760 and now reads "With other window lengths and
axis counts, the two-seed reading turns to ..." (r45 cut "Rescored"); it still carries no post hoc label. r45 printed
D41, so the post hoc count is now 40 at main.tex:642, :1029, :1890, :2110 and :2237. The "Post hoc count. 39 holds"
item below was true at this check's base (025cee27).

## Cross-checks the task named

- **Abstract and introduction against the body and the final table.** Every abstract and Section 1 number equals the
  body's and the final comparison table's (docs/research/comparison-table.md:12-19): caption on UniAD +0.048
  [0.010, 0.114] and pooled +0.065 [0.030, 0.095]; behaviour 0.95 times the floor; retention 27% to 45% and 61%;
  PlanT +1.0 [-4.1, 8.0]; TF++ +7.7 [0.0, 16.3], p 0.027 against 0.025. The only mismatch with the sources is the
  "93% or more" above, printed the same way in all four places.
- **No activation view ranks above B3-behaviour on the blind model**: in the final table's three UniAD columns no
  activation row (query-mean, img-mean, m23, m40, B7-pool) has an interval above 0, and m23 (primary) and B7-pool (all
  rule, named) are below it; Section 6 (main.tex:982-983) says "no activation method is shown to". S.
- **The caption row does**: its interval is above 0 in all three UniAD columns and all three pooled ones. S.
- **The interim lead did not hold**: the body prints no interim UniAD number (no +0.169, 0.208, 0.076, +0.062
  [0.029, ...]); every UniAD number in it is the final read's, and query-mean's final interval includes 0 (+0.049
  [-0.006, 0.138]), as comparison-table.md:35 records. The body does not itself mention the interim lead; Appendix A
  does. S.
- **Rounding.** A scan of 20 key values over the whole printed text (body and appendices) found no value printed with
  different digits in two places (for example 1.27, 2.78, 2.11, 0.95, 2.40, 8.0 and 7.7 each have one form). One style
  point, no verdict: PlanT's H3 "-0.35 [-3.1, 2.4]" (main.tex:940) gives the point to two decimals and the interval
  to one; Appendix F prints the same digits, so it is consistent across places.
- **Source tags.** Recount.py extracted 252 distinct path references from the body's tags: every one exists in the
  clone except `results/closed-loop/lists/garage-town12.txt` (tag at main.tex:859), which the tag itself says is on
  Savio; no reference names a line past its file's end. Line drift, for the tag owner (no verdict counted, as in the
  appendix check): `VARIANTS.md` has grown, so the try-count tags at 372-388 cite ":1415" for "230 methods tried in
  total" (now :1441), ":2531" (now :2595), ":2665" (:2729), ":2729" (:2793), ":2793" (:2857), ":2825" (:2889),
  ":2844" (:2908), ":2861" (:2928), ":2880" and ":2883" (:2947); the tag at 278 cites :718 for "The gain is on Wall"
  (now :729) and the tag at 395 cites :615 and :718 (now :620 and :729; its m40 0.398 is at docs/STATUS.md:565 and
  :581, not in the lines it names). docs/STATUS.md:413 is now :459 (tag at 335, "172 of 257 re-driven pairs
  reproduced") and :442 is now :590 (tag at 409, "before Chris freezes finalists"). The tag at 235 quotes a table
  cell of docs/step0-trackA-findings.md:189 with a colon for the column break; the words are there.
- **Post hoc count.** 39 holds by its tag's rule ("the further checks this paper reports", main.tex:1017): the 38
  listed results/h21 folders plus results/h27/fixed-units all exist with a protocol.md. D41
  (`results/h21/paired-gap-coverage-size/`, protocol 6629ece9, results 65901274, 2026-12-20) is a post hoc check
  with a protocol but the paper does not print it, so it is not counted; if r46 prints it, 39 becomes 40 at
  main.tex:641 and :1026 and in Appendix G, checklist item 7 and the Timeline.
- **Labels, no verdict.** main.tex:710 calls the pool-size subsets "checked protocol-first" with no "post hoc"; the
  subsection heading (main.tex:615, "Finding 2 (post hoc)") and main.tex:641 cover it, unlike line 758, which sits
  beside the locked H27 read.

## Sums and counts that should add up

- Table 1 (tab:methods): 8 rows = 5 that read activations (query-mean, img-mean, m23, m40, B7-pool) + 2 that read
  fleet logs (B3-behaviour, B3-infraction) + 1 that reads frames (caption), as main.tex:344-346 says.
- Table 2 (tab:uniad): every floor ratio is the printed score over the floor 0.03064 (for example 0.077 / 0.03064 =
  2.51); bold cells are exactly the intervals that exclude 0 (caption, m23, B3-infraction); shares are the
  rounding-low null-2 shares in chance.json.
- UniAD units: 16 + 11 = 27 failing routes, from 5 + 5 = 10 Fail2Drive pairs (SimLingo test manifest), among 837.
- The family of chance comparisons: 8 rows on the two-unit mean + 4 rows on each of 2 units = 16; bar 0.05 / 16 =
  0.3125%.
- The final table holds 7 rows x 6 columns = 42 intervals; exactly two exclude 0 by 0.002 (B3-infraction's lower end
  and m23's upper end on UniAD primary); the next closest is 0.004.
- Closed loop: 34 routes x 15 seeds = 510 drives per PlanT arm, 27 x 15 = 405 per TF++ arm, none lost; PlanT A0's
  infractions 581 + 29 + 76 + 45 + 22 + 68 = 821; H4 first read 60 - 47 = 13 routes dropped = 1 setup failure + 12
  without scenario files, and 47 + 12 = 59 after the rerun; a batch is 1:1 replay, so 20% targeted frames make 10%.
- Search tally: 52 tries since j71 (tries 274 to 325), none above m23 at the point on the reports' three units; on
  the plan's primary units exactly two (j74 +0.019 [-0.064, +0.114], j139 +0.009 [-0.026, +0.031]), counted over
  every rankavg-*-vs-m23.json that holds one of the 52.

## Claims checked against a report line (not json)

| main.tex line | claim | printed | source | verdict |
|---|---|---|---|---|
| 210 | Domino evaluated on 1,235 settings | 1,235 | results/h21/cite-check.md:123-129 | S |
| 270 | rule: 1.5 times, at least 5 failing | ['1.5', '5'] | docs/prereg-views.md:190 | S |
| 279 | finalists gained mostly through Wall on dev data | mostly through it | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:729 | S |
| 299 | TF++ round-1 m23 over behaviour | ['+0.038', '-0.116', '0.229'] | docs/STATUS.md:559 | S |
| 310 | UniAD seed-24 dev screen: FullyBlocked and Wall, 5 failing each | ['24', '5'] | docs/JOURNAL.md:4431 | S |
| 352 | 32 principal components (m03) | 32 | docs/prereg-fail2drive.md:213 | S |
| 356 | cuts 2, 3, 5, then on until 10 axes | ['2', '3', '5', '10'] | src/discovery/j108_topics.py:15 | S |
| 361 | 4-5% of dev-pool and H27 routes have fewer than 50 frames (26/593, 18/393, 29/589) | ['4', '5', '50'] | results/h21/code-audit-20261220-r32.md:73 | S |
| 369 | 219 configurations at the tag | 219 | docs/prereg-views.md:87 | S |
| 403 | freeze score m40 0.398 (STATUS) | 0.398 | docs/STATUS.md:565-581 | S |
| 403 | freeze score m23 0.372 | 0.372 | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:620 | S |
| 433 | caption: last 4 frames, 1 s apart | ['4', '1'] | docs/prereg-views.md:113 | S |
| 434 | caption: Claude Opus 5.5, 6 runs, at most 10 modes | ['5.5', '6', '10'] | docs/prereg-views.md:126-127 | S |
| 439 | window: 50 frames = 12.5 s | ['50', '12.5'] | docs/prereg-views.md:103 | S |
| 445 | m23: layer 8 (of 24) | ['8', '24'] | docs/prereg-fail2drive.md:213 | S |
| 445 | SimLingo has 24 layers | 24 | docs/JOURNAL.md:5287 | S |
| 447 | near-copies Jaccard >= 0.8 | 0.8 | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:1008 | S |
| 448 | m40: 64 components, whole-route layer 20 | ['64', '20'] | docs/prereg-fail2drive.md:215 | S |
| 481 | 2,000 pair-bootstrap draws, 95% | ['2,000', '95'] | docs/research/comparison-table.md:48 | S |
| 486 | caption median over its six runs in every draw | six | docs/prereg-views.md:129 | S |
| 552 | caption ties both window-mean views on UniAD | ties | docs/research/comparison-table.md:29-30 | S |
| 554 | pooled, caption above every other row | every other row | docs/research/comparison-table.md:28-29 | S |
| 671 | candidates built after 2026-11-19 saw all three seeds | 2026-11-19 | results/h21/selection-inflation/report.md:40 | S |
| 735 | bars: fell at 1.2 or below, held at 1.7 or above | ['1.2', '1.7'] | docs/research/experiments/h27-fresh-seeds/protocol.md:39-40 | S |
| 809 | Lane P fine-tunes done by 2026-12-03 | 2026-12-03 | docs/STATUS.md:306-313 | S |
| 813 | Lane T scored on 2026-12-09 | 2026-12-09 | docs/JOURNAL.md:3262 | S |
| 826 | discovery pool: 200 routes, seeds 101-103, 518 valid, 162 failing | ['200', '101', '103', '518', '162'] | docs/prereg-closed-loop.md:91-92 | S |
| 827 | three largest authorable groups | three | docs/prereg-closed-loop.md:62-63 | S |
| 832 | guard flagged two of three caption specs (Lane P) | two of the three | docs/prereg-closed-loop.md:93-94 | S |
| 835 | 34,000 frames, 20% targeted | ['34,000', '20'] | docs/prereg-closed-loop.md:41-48 | S |
| 846 | lr 1e-5, 2 epochs, seed 1 | ['2', '1'] | docs/prereg-closed-loop.md:130-132 | S |
| 857 | TF++ targets from 118 failing drives | 118 | docs/prereg-closed-loop.md:143 | S |
| 862 | Lane T replay 30,535 of 34,000; target 3 1,931 of 2,266 | ['30,535', '34,000', '1,931', '2,266'] | docs/prereg-closed-loop.md:51 | S |
| 864 | Lane T learning rate 3e-5 | 3 | docs/prereg-closed-loop.md:130 | S |
| 915 | target kinds overlap (Lane T caption, hazard; Lane P caption) | braking | docs/prereg-closed-loop.md:76-95 | S |
| 1031 | caption method run once on 200 SimLingo dev routes (H25) | 200 | docs/research/experiments/h24-error-aware-grouping/protocol.md:3-17 | S |
| 1040 | secondary metric on dev pool and H27 only | dev pool and H27 | results/h21/top10-secondary/report.md:1 | S |
| 1042 | independent scorer matched one row (B3-infraction, 0.147) | one row | results/h21/rescore-final/report.md:52-61 | S |

## Every claim (output of recount.py)

| main.tex line | claim | printed | recomputed or source | verdict |
|---|---|---|---|---|
| 87 | UniAD failing routes in the two units | 27 | 27 | S |
| 87 | caption minus behaviour, UniAD primary | ['+0.048', '0.010', '0.114'] | [0.048, 0.01, 0.114] | S |
| 87 | lead mostly from one unit (caption minus behaviour per unit, one run) | mostly | Ped +0.07, RC +0.01 | S |
| 89 | caption minus behaviour, pooled primary | ['+0.065', '0.030', '0.095'] | [0.065, 0.03, 0.095] | S |
| 85 | only method above behaviour on SimLingo, TF++, UniAD and pooled | caption | ['caption'] | S |
| 102 | captions and both window-mean views kept 93% or more (min retention, unrounded) | 93 | caption 0.9286 | W |
| 177 | captions and both window-mean views kept 93% or more (min retention, unrounded) | 93 | caption 0.9286 | W |
| 647 | captions and both window-mean views kept 93% or more (min retention, unrounded) | 93 | caption 0.9286 | W |
| 985 | captions and both window-mean views kept 93% or more (min retention, unrounded) | 93 | caption 0.9286 | W |
| 104 | behaviour, B7-pool, m23, m40 kept 27% to 45% (min, max, %) | ['27', '45'] | [27.1745, 45.1179] | S |
| 105 | infraction log kept (%) | 61 | 61.004 | S |
| 105 | behaviour floor ratio on UniAD | 0.95 | 0.9463 | S |
| 106 | no row clearly past chance (no two-unit share interval wholly under the bar) | no row | bar 0.003125; intervals caption 0.00291, query-mean 0.00271 | S |
| 107 | locked H27 read | no conclusion | no_conclusion | S |
| 114 | PlanT A0 - A2 (points) | ['1.0', '-4.1', '8.0'] | [0.9804, -4.1176, 8.0392] | S |
| 114 | TF++ A0 - A2 (points) | ['7.7', '0.0', '16.3'] | [7.6543, 0.0, 16.2963] | S |
| 115 | TF++ p; Holm level | ['0.027', '0.025'] | [0.027, 0.025] | S |
| 116 | TF++ generic and hazard arms improved about as much as A2 | about as much | A1 +6.2, A2 +7.7, A3 +8.6 | S |
| 113 | passed on neither planner | neither | P False, T False | S |
| 154 | four contributions | four | 4 \item in the enumerate | S |
| 179 | kept under half (max of the four) | under half | 0.4512 | S |
| 179 | infraction log about three fifths | three fifths | 0.6100 | S |
| 180 | behaviour scores at the floor on UniAD | at the floor | 0.9463 | S |
| 185 | passed on neither after correction | neither | P False, T False | S |
| 186 | every TF++ fine-tune failed less (A0 - arm > 0) | every | A1 +6.2, A2 +7.7, A3 +8.6 | S |
| 210 | Domino evaluated on 1,235 settings | 1,235 | results/h21/cite-check.md:123-129 | S |
| 266 | Fail2Drive pairs, scenario types (SimLingo test manifest) | ['100', '17'] | [100, 17] | S |
| 270 | rule: 1.5 times, at least 5 failing | ['1.5', '5'] | docs/prereg-views.md:190 | S |
| 277 | Wall fails on every slice (SimLingo test pool) | every slice | 30 of 30 | S |
| 279 | finalists gained mostly through Wall on dev data | mostly through it | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:729 | S |
| 287 | test pool seeds; routes, failing | ['101', '106', '1,185', '357'] | [101, 106, 1185, 357] | S |
| 290 | dev pool seeds; routes, failing | ['24', '26', '593', '174'] | [24, 26, 593, 174] | S |
| 299 | TF++ round-1 m23 over behaviour | ['+0.038', '-0.116', '0.229'] | docs/STATUS.md:559 | S |
| 309 | views-prereg-v1 tag date | 2026-11-19 | 2026-11-19 | S |
| 310 | UniAD seed-24 dev screen: FullyBlocked and Wall, 5 failing each | ['24', '5'] | docs/JOURNAL.md:4431 | S |
| 327 | interim read routes | 869 | 869.0 | S |
| 334 | SimLingo routes, failing, units | ['1,185', '357', '7'] | [1185.0, 357.0, 7] | S |
| 336 | TF++ routes, failing, units | ['1,071', '230', '6'] | [1071.0, 230.0, 6] | S |
| 337 | TF++ pairs kept of | ['172', '257'] | [172.0, 257.0] | S |
| 338 | UniAD final coverage, failing | ['1,198', '1,200', '837'] | [1198.0, 1200.0, 837.0] | S |
| 339 | PedestriansOnRoad slice, twin failing | ['16', '30'] | [16, 30] | S |
| 340 | RightConstruction slice, twin failing | ['11', '30', '6'] | [11, 30, 6] | S |
| 340 | both pass the rule (ratio >= 1.5, >= 5 failing); FullyBlocked does not | admits | Ped 16/0, RC 11/6 = 1.83 | S |
| 341 | two primary units, failing routes | ['27'] | [27] | S |
| 344 | rows in Table 1 | eight | eight | S |
| 352 | 32 principal components (m03) | 32 | docs/prereg-fail2drive.md:213 | S |
| 356 | cuts 2, 3, 5, then on until 10 axes | ['2', '3', '5', '10'] | src/discovery/j108_topics.py:15 | S |
| 361 | 4-5% of dev-pool and H27 routes have fewer than 50 frames (26/593, 18/393, 29/589) | ['4', '5', '50'] | results/h21/code-audit-20261220-r32.md:73 | S |
| 361 | 26/593, 18/393, 29/589 lie in 4-5% | ['4', '5'] | 4.4, 4.6, 4.9 | S |
| 369 | 219 configurations at the tag | 219 | docs/prereg-views.md:87 | S |
| 392 | at least 325 tries (last tallied try number) | 325 | 325 | S |
| 392 | search stopped (commit 4a09287 date, PT) | 2026-12-14 | 2026-12-14 | S |
| 400 | f2d-freeze-1 tagger date in UTC | 2026-11-17 | 2026-11-17 | S |
| 403 | freeze score m40 0.398 (STATUS) | 0.398 | docs/STATUS.md:565-581 | S |
| 403 | freeze score m23 0.372 | 0.372 | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:620 | S |
| 406 | the three freeze types are among the seven SimLingo primary units | seven | 7 units | S |
| 408 | dev reports' three units | CustomObstacles, PedestriansOnRoad and Wall | CustomObstacles, PedestriansOnRoad, Wall | S |
| 413 | seeds 25-26 first cached two days after the tag (job at 090f0fa) | two days | 2.14 days | S |
| 433 | caption: last 4 frames, 1 s apart | ['4', '1'] | docs/prereg-views.md:113 | S |
| 434 | caption: Claude Opus 5.5, 6 runs, at most 10 modes | ['5.5', '6', '10'] | docs/prereg-views.md:126-127 | S |
| 439 | window: 50 frames = 12.5 s | ['50', '12.5'] | docs/prereg-views.md:103 | S |
| 445 | m23: layer 8 (of 24) | ['8', '24'] | docs/prereg-fail2drive.md:213 | S |
| 445 | SimLingo has 24 layers | 24 | docs/JOURNAL.md:5287 | S |
| 447 | near-copies Jaccard >= 0.8 | 0.8 | docs/research/experiments/f2d-dev-simlingo/VARIANTS.md:1008 | S |
| 448 | m40: 64 components, whole-route layer 20 | ['64', '20'] | docs/prereg-fail2drive.md:215 | S |
| 455 | B3-infraction 'none' axis empty on SimLingo's test pool | empty | 0 routes | S |
| 481 | 2,000 pair-bootstrap draws, 95% | ['2,000', '95'] | docs/research/comparison-table.md:48 | S |
| 486 | caption median over its six runs in every draw | six | docs/prereg-views.md:129 | S |
| 493 | floor draws per size: UniAD, SimLingo | ['100,000', '2,000'] | [100000, 2000] | S |
| 496 | SimLingo floor size = largest drawable | 35 | 35 | S |
| 498 | floors SimLingo, UniAD | ['0.062', '0.031'] | [0.0625, 0.0306] | S |
| 503 | UniAD floor inputs: failing, unit sizes | ['837', '16', '11'] | [837, 16, 11] | S |
| 517 | only the caption row above 0 in all four panels | Only the caption row | ['caption'] | S |
| 529 | caption SimLingo test pool | ['+0.038', '0.006', '0.077'] | [0.038, 0.006, 0.077] | S |
| 530 | caption TF++ | ['+0.103', '0.033', '0.143'] | [0.103, 0.033, 0.143] | S |
| 530 | caption UniAD | ['+0.048', '0.010', '0.114'] | [0.048, 0.01, 0.114] | S |
| 531 | caption pooled | ['+0.065', '0.030', '0.095'] | [0.065, 0.03, 0.095] | S |
| 536 | re-selected best view: caption share (%) | 51 | 51.0 | S |
| 538 | re-selected best view, UniAD | ['+0.049', '0.014', '0.165'] | [0.049, 0.014, 0.165] | S |
| 538 | re-selected pooled: caption share (%) | 98 | 98.0 | S |
| 539 | re-selected pooled | ['+0.065', '0.032', '0.095'] | [0.065, 0.032, 0.095] | S |
| 541 | re-selected among activation views, UniAD | ['+0.049', '-0.003', '0.163'] | [0.049, -0.003, 0.163] | S |
| 542 | rows and panels in the pattern | ['seven', 'four'] | ['seven', 'four'] | S |
| 545 | caption above behaviour with Wall and on named units (UniAD and pooled) | stays above | [True, True, True, True] | S |
| 548 | B3-infraction above on TF++, UniAD, pooled; ties on SimLingo | above ... ties | [False, True, True, True] | S |
| 549 | B3-infraction UniAD | ['+0.015', '0.002', '0.042'] | [0.015, 0.002, 0.042] | S |
| 553 | query-mean minus caption, UniAD | ['+0.001', '-0.082', '0.082'] | [0.001, -0.082, 0.082] | S |
| 555 | caption over query-mean, pooled (other way) | ['-0.055', '-0.096', '-0.003'] | [-0.055, -0.096, -0.003] | S |
| 552 | caption ties both window-mean views on UniAD | ties | docs/research/comparison-table.md:29-30 | S |
| 554 | pooled, caption above every other row | every other row | docs/research/comparison-table.md:28-29 | S |
| 569 | UniAD mode names flagged | ['28', '59'] | [28.0, 59.0] | S |
| 576 | PedestriansOnRoad failing routes | 16 | 16 | S |
| 577 | caption on RightConstruction at the level of random groups | level of random groups | share 0.529-0.620 | S |
| 587 | Table 2 caption: floor | 0.031 | 0.0306 | S |
| 601 | tab:uniad caption score | 0.077 | 0.077 | S |
| 601 | tab:uniad caption floor ratio | 2.51 | 2.5127 | S |
| 601 | tab:uniad caption minus behaviour | ['+0.048', '0.010', '0.114'] | [0.048, 0.01, 0.114] | S |
| 601 | tab:uniad caption bold | True | True | S |
| 601 | tab:uniad caption share (rounding-low) | 0.00325 | 0.00325 | S |
| 602 | tab:uniad query-mean score | 0.078 | 0.078 | S |
| 602 | tab:uniad query-mean floor ratio | 2.55 | 2.5453 | S |
| 602 | tab:uniad query-mean minus behaviour | ['+0.049', '-0.006', '0.138'] | [0.049, -0.006, 0.138] | S |
| 602 | tab:uniad query-mean bold | False | False | S |
| 602 | tab:uniad query-mean share (rounding-low) | 0.00304 | 0.00304 | S |
| 603 | tab:uniad img-mean score | 0.069 | 0.069 | S |
| 603 | tab:uniad img-mean floor ratio | 2.25 | 2.2516 | S |
| 603 | tab:uniad img-mean minus behaviour | ['+0.040', '-0.019', '0.160'] | [0.04, -0.019, 0.16] | S |
| 603 | tab:uniad img-mean bold | False | False | S |
| 603 | tab:uniad img-mean share (rounding-low) | 0.00995 | 0.00995 | S |
| 604 | tab:uniad m23 score | 0.020 | 0.02 | S |
| 604 | tab:uniad m23 floor ratio | 0.65 | 0.6526 | S |
| 604 | tab:uniad m23 minus behaviour | ['-0.009', '-0.025', '-0.002'] | [-0.009, -0.025, -0.002] | S |
| 604 | tab:uniad m23 bold | True | True | S |
| 604 | tab:uniad m23 share (rounding-low) | 0.993 | 0.9935 | S |
| 605 | tab:uniad m40 score | 0.027 | 0.027 | S |
| 605 | tab:uniad m40 floor ratio | 0.88 | 0.8811 | S |
| 605 | tab:uniad m40 minus behaviour | ['-0.002', '-0.012', '0.003'] | [-0.002, -0.012, 0.003] | S |
| 605 | tab:uniad m40 bold | False | False | S |
| 605 | tab:uniad m40 share (rounding-low) | 0.682 | 0.6824 | S |
| 606 | tab:uniad B3-infraction score | 0.044 | 0.044 | S |
| 606 | tab:uniad B3-infraction floor ratio | 1.44 | 1.4358 | S |
| 606 | tab:uniad B3-infraction minus behaviour | ['+0.015', '0.002', '0.042'] | [0.015, 0.002, 0.042] | S |
| 606 | tab:uniad B3-infraction bold | True | True | S |
| 606 | tab:uniad B3-infraction share (rounding-low) | 0.138 | 0.1384 | S |
| 607 | tab:uniad B7-pool score | 0.013 | 0.013 | S |
| 607 | tab:uniad B7-pool floor ratio | 0.42 | 0.4242 | S |
| 607 | tab:uniad B7-pool minus behaviour | ['-0.016', '-0.045', '0.005'] | [-0.016, -0.045, 0.005] | S |
| 607 | tab:uniad B7-pool bold | False | False | S |
| 607 | tab:uniad B7-pool share (rounding-low) | 1 | 1.0 | S |
| 609 | tab:uniad B3-behaviour score | 0.029 | 0.029 | S |
| 609 | tab:uniad B3-behaviour floor ratio | 0.95 | 0.9463 | S |
| 609 | tab:uniad B3-behaviour share (rounding-low) | 0.586 | 0.5856 | S |
| 627 | SimLingo test pool seeds | ['101', '106'] | [101, 106] | S |
| 641 | post hoc checks listed in Section 6's tag, each with protocol.md | 39 | 39 | S |
| 648 | retention img-mean, query-mean | ['1.16', '1.01'] | [1.1622, 1.0126] | S |
| 649 | retention caption | 0.93 | 0.9286 | S |
| 652 | retention behaviour, m40, B7-pool, m23; infraction (%) | ['0.45', '0.36', '0.35', '0.27', '61'] | [0.4512, 0.3573, 0.3486, 0.2717, 61.004] | S |
| 654 | finalists SimLingo -> UniAD floor ratios | ['2.40', '2.47', '0.65', '0.88'] | [2.4017, 2.4657, 0.6526, 0.8811] | S |
| 660 | units SimLingo, UniAD | ['7', '2'] | [7, 2] | S |
| 665 | candidates; content-distinct | ['53', '46'] | [53, 46] | S |
| 667 | dev selection inflation | ['+0.042', '-0.058', '+0.008'] | [0.0419, -0.0578, 0.008006] | S |
| 671 | candidates built after 2026-11-19 saw all three seeds | 2026-11-19 | results/h21/selection-inflation/report.md:40 | S |
| 676 | H27 stored groupings | 9 | 9 | S |
| 677 | H27 selection inflation | ['+0.012', '-0.025', '+0.006'] | [0.0119, -0.0246, 0.00633] | S |
| 678 | best-of-300 reading | ['300', 'ordinary'] | [300, 'ordinary'] | S |
| 680 | independent draws at which m23 meets the best-of-N median | 15 | 14.6053 | S |
| 691 | TF++ query-mean minus behaviour | ['-0.019', '-0.052', '-0.004'] | [-0.019, -0.052, -0.004] | S |
| 692 | TF++ m23 minus behaviour | ['-0.003', '-0.042', '0.032'] | [-0.003, -0.042, 0.032] | S |
| 692 | UniAD window-mean views include 0 | include 0 | [[0.049, -0.006, 0.138], [0.04, -0.019, 0.16]] | S |
| 702 | m23 single seeds about 1.0 (mean of three) | 1.0 | 1.0464 | S |
| 702 | m23 two seeds; three seeds | ['1.64', '2.00', '2.11'] | [1.6378, 1.995, 2.1073] | S |
| 703 | infraction log near 2 at every size | near 2 | 2.00-2.42 | S |
| 704 | single seed units; failing | ['52', '66'] | [52, 66] | S |
| 704 | single seed admits one or two units | one or two | [1, 2, 2] | S |
| 705 | test pool m23; units test pool vs full dev pool | ['2.40', '7', '6'] | [2.4017, 7, 6] | S |
| 711 | rise on ten draws, not clearly on twenty; one of three dev pools; not H27 | one of three | refit {'h27': 'does_not_replicate', 'no24': 'replicates', 'no25': 'does_not_replicate', 'no26': 'no_conclusion', 'h21b3': 'no_conclusion'}; h21b3 rise 0.35 | S |
| 716 | UniAD vs SimLingo failing | ['837', '357'] | [837, 357] | S |
| 718 | 34-pair subsets: median units | 2.5 | 2.5 | S |
| 734 | H27 two-seed m23 ratio | 1.27 | 1.2706 | S |
| 735 | bars: fell at 1.2 or below, held at 1.7 or above | ['1.2', '1.7'] | docs/research/experiments/h27-fresh-seeds/protocol.md:39-40 | S |
| 737 | both finalists and the infraction log below their dev-pool range | fell below | m23 1.27 < 1.64; m40 1.38 < 1.65; B3_infraction 1.89 < 2.00 | S |
| 740 | three-seed m23 vs dev three-seed | ['2.78', '2.11'] | [2.7779, 2.1073] | S |
| 741 | three-seed infraction vs dev three-seed | ['2.11', '2.38'] | [2.1072, 2.3761] | S |
| 744 | m23 three-seed minus dev, percentile | ['+0.67', '-0.21', '1.38'] | [0.6706, -0.2124, 1.3848] | S |
| 744 | bias-corrected (BCa) interval excludes 0 | does not | [0.10, 1.68] | S |
| 744 | on half pools BCa's end sits too high; no method calibrated | too high ... no method | BCa upper-end miss 0.123; calls ['under-covers', 'under-covers', 'under-covers'] | S |
| 752 | seed-29 pools m23 | ['2.79', '2.66'] | [2.7916, 2.6649] | S |
| 753 | m23 paired intervals exclude 0; infraction's include 0 | exclude 0 | m23 [True, True], infraction includes [True, True] | S |
| 760 | fell in one setting, held in another | one ... another | fell 1, held 1 | S |
| 760 | each flip within 0.07 of its bar | 0.07 | 0.065 under 1.2, 0.033 over 1.7 | S |
| 758 | label: the window/axis rescore is post hoc (source report line 3) | no label in the sentence | results/h21/h27-window-topk/report.md opens 'Post hoc, descriptive'; the sentence at 758-761 carries no label while its neighbours at 743 and 751 do | U |
| 768 | behaviour floor ratio SimLingo, UniAD | ['2.10', '0.95'] | [2.0975, 0.9463] | S |
| 769 | draws reaching behaviour (%) | ['54', '59'] | [54.312, 58.559] | S |
| 770 | behaviour UniAD score | 0.029 | 0.029 | S |
| 772 | draws reaching B3-infraction (%) | ['12', '14'] | [12.425, 13.845] | S |
| 779 | comparisons in the family | 16 | 16 | S |
| 779 | rows on the two-unit mean; rows per unit | ['eight', 'four'] | ['eight', 'four'] | S |
| 781 | bar 0.05/16 (%) | 0.31 | 0.3125 | S |
| 784 | query-mean share and sampling interval (%) | ['0.30', '0.27', '0.34'] | [0.304, 0.2708, 0.3401] | S |
| 784 | query-mean sampling interval contains the bar | contain the bar | [0.002708, 0.003401] | S |
| 785 | caption share and sampling interval (%) | ['0.33', '0.29', '0.36'] | [0.325, 0.2907, 0.3623] | S |
| 785 | caption sampling interval contains the bar | contain the bar | [0.002907, 0.003623] | S |
| 789 | caption PedestriansOnRoad score | 0.11 | 0.11 | S |
| 791 | caption RightConstruction score; draws reaching (%) | ['0.03', '53', '62'] | [0.03, 52.941, 61.961] | S |
| 792 | window-mean views score through RightConstruction | through RightConstruction | {'query-mean': (0.07, 0.09), 'img-mean': (0.03, 0.11)} | S |
| 794 | null 3 passes (count) | four | four | S |
| 805 | closed-loop-prereg-v1 date | 2026-12-04 | 2026-12-04 | S |
| 809 | Lane P fine-tunes done by 2026-12-03 | 2026-12-03 | docs/STATUS.md:306-313 | S |
| 813 | closed-loop-freeze-T date | 2026-12-06 | 2026-12-06 | S |
| 813 | Lane T scored on 2026-12-09 | 2026-12-09 | docs/JOURNAL.md:3262 | S |
| 826 | discovery pool: 200 routes, seeds 101-103, 518 valid, 162 failing | ['200', '101', '103', '518', '162'] | docs/prereg-closed-loop.md:91-92 | S |
| 827 | three largest authorable groups | three | docs/prereg-closed-loop.md:62-63 | S |
| 832 | guard flagged two of three caption specs (Lane P) | two of the three | docs/prereg-closed-loop.md:93-94 | S |
| 834 | hazard specs flagged among targets 1, 4, 7 | two | two | S |
| 835 | 34,000 frames, 20% targeted | ['34,000', '20'] | docs/prereg-closed-loop.md:41-48 | S |
| 842 | targeted share of a batch (1:1 replay x 20%, %) | 10 | 10.0 | S |
| 846 | lr 1e-5, 2 epochs, seed 1 | ['2', '1'] | docs/prereg-closed-loop.md:130-132 | S |
| 854 | fresh traffic seeds | 15 | 15.0 | S |
| 857 | targeted routes P, T | ['34', '27'] | [34, 27] | S |
| 857 | TF++ targets from 118 failing drives | 118 | docs/prereg-closed-loop.md:143 | S |
| 862 | Lane T replay 30,535 of 34,000; target 3 1,931 of 2,266 | ['30,535', '34,000', '1,931', '2,266'] | docs/prereg-closed-loop.md:51 | S |
| 864 | Lane T learning rate 3e-5 | 3 | docs/prereg-closed-loop.md:130 | S |
| 869 | bootstrap draws; alpha | ['10,000', '0.05'] | [10000, 0.05] | S |
| 893 | PlanT A2, drives, A0 (%) | ['87.1', '510', '88.0'] | [87.0588, 510, 88.0392] | S |
| 894 | PlanT H1; p | ['+1.0', '-4.1', '8.0', '0.43'] | [0.9804, -4.1176, 8.0392, 0.4282] | S |
| 898 | no PlanT drive lost | No drive was lost | dropped 0, lost [0, 0, 0, 0] | S |
| 900 | TF++ A2, drives, A0 (%) | ['79.8', '405', '87.4'] | [79.7531, 405, 87.4074] | S |
| 901 | TF++ H1; p | ['+7.7', '0.0', '16.3', '0.027'] | [7.6543, 0.0, 16.2963, 0.027] | S |
| 904 | Holm first step level | 0.025 | 0.025 | S |
| 904 | Lane T's p is the smaller | the smaller | T 0.027, P 0.428 | S |
| 906 | no TF++ drive lost | No TF++ drive was lost | dropped 0 | S |
| 908 | TF++ A1, A3 (%) | ['81.2', '78.8'] | [81.2346, 78.7654] | S |
| 909 | TF++ A0-A1; A0-A3 | ['+6.2', '1.0', '12.1', '+8.6', '0.5', '19.0'] | [6.1728, 0.9877, 12.0988, 8.642, 0.4938, 19.0123] | S |
| 910 | TF++ A3 - A2 | ['-1.0', '-10.9', '6.9'] | [-0.9877, -10.8642, 6.9136] | S |
| 911 | A2 failed slightly more often than A3 | slightly more | A2 79.8, A3 78.8 | S |
| 915 | target kinds overlap (Lane T caption, hazard; Lane P caption) | braking | docs/prereg-closed-loop.md:76-95 | S |
| 923 | PlanT A1 (%) | 83.7 | 83.7255 | S |
| 923 | A1 is PlanT's largest drop | largest | A1 +4.3, A2 +1.0, A3 +0.4 | S |
| 925 | PlanT A0-A1 | ['+4.3', '-2.2', '12.7'] | [4.3137, -2.1569, 12.7451] | S |
| 929 | A0 layout collisions of all infractions | ['581', '821'] | [581, 821] | S |
| 933 | layout collisions A0, A1, A2, A3 | ['581', '579', '627', '664'] | [581, 579, 627, 664] | S |
| 939 | H3 paired drives, routes (both lanes) | ['288', '144'] | [288, 144] | S |
| 940 | PlanT H3 A0 - A2 | ['-0.35', '-3.1', '2.4'] | [-0.3472, -3.125, 2.4306] | S |
| 941 | TF++ H3 A0 - A2 | ['+2.8', '-4.2', '9.7'] | [2.7778, -4.1667, 9.7222] | S |
| 949 | H4 margin | -2 | -2.0 | S |
| 951 | PlanT H4 first read | ['-0.19', '-2.80', '2.40', '-2.35'] | [-0.1876, -2.8028, 2.4026, -2.35] | S |
| 952 | PlanT H4 routes; one setup failure + 12 without files | ['47', '60', '12'] | [47, 60, 12] | S |
| 953 | PlanT H4 rerun routes | 59 | 59 | S |
| 954 | PlanT H4 rerun | ['-1.39', '-3.81', '1.01', '-3.42'] | [-1.3907, -3.8136, 1.0127, -3.4152] | S |
| 959 | TF++ H4 corrected | ['+1.88', '-1.83', '5.30', '-1.18'] | [1.8825, -1.8275, 5.3046, -1.1773] | S |
| 959 | TF++ non-inferiority holds; PlanT's does not | holds | T True, P False | S |
| 965 | PlanT upper end | 8.0 | 8.0392 | S |
| 967 | upper end as a share of A0's failure rate (%) | 9 | 9.1314 | S |
| 997 | tries tallied since j71; points above m23 on the reports' units | ['52', 'none'] | [52, 'none'] | S |
| 999 | primary-unit points above m23 among the 52 | two | two | S |
| 999 | both intervals include 0 | both intervals including 0 | {'j74': [-0.0642, 0.1142], 'j139': [-0.0258, 0.031]} | S |
| 1012 | UniAD unit failing routes; failures | ['27', '837'] | [27, 837] | S |
| 1013 | at most 10 route pairs | 10 | 10 | S |
| 1015 | activation upper ends on UniAD | ['0.138', '0.160'] | [0.138, 0.16] | S |
| 1025 | intervals in the final table | 42 | 42 | S |
| 1026 | intervals excluding 0 by only 0.002 (count) | two | two | S |
| 1031 | caption method run once on 200 SimLingo dev routes (H25) | 200 | docs/research/experiments/h24-error-aware-grouping/protocol.md:3-17 | S |
| 1033 | family of comparisons | 16 | 16 | S |
| 1037 | m23 dev three-seed route-counted lower end minus 1 | 0.06 | 0.0642 | S |
| 1037 | pair and scenario counts include 1 | only if routes are counted | [[0.7225, 1.6339], [0.681, 1.8241]] | S |
| 1040 | secondary metric on dev pool and H27 only | dev pool and H27 | results/h21/top10-secondary/report.md:1 | S |
| 1042 | independent scorer matched one row (B3-infraction, 0.147) | one row | results/h21/rescore-final/report.md:52-61 | S |
| 982 | no activation row ranks above behaviour on UniAD (final table, three UniAD columns) | no activation method | rows with an interval above 0: none | S |
| 982 | the caption row does (all three UniAD columns) | ranks above | [True, True, True] | S |
| 982 | interim lead did not hold: body prints no interim UniAD number; query-mean's final interval includes 0 | no activation method | interim numbers in body: none; final [0.049, -0.006, 0.138] | S |
| 344 | Table 1 rows by input: activations, logs, frames | ['Five', 'two', 'one'] | ['Five', 'two', 'one'] | S |
| 893 | PlanT drives per arm = 34 routes x 15 seeds | 510 | 510 | S |
| 900 | TF++ drives per arm = 27 routes x 15 seeds | 405 | 405 | S |

## Not checked

- The three figures' plotted points (fig-forest, fig-transfer, fig-closed-loop): only their captions were checked;
  `docs/mock-paper/figures/make_figures.py` was not rerun.
- Claims with no number (for example "every admitted type places an object in the scene", main.tex:562-565) and the
  citations in Section 2, which the cite audits own; only Domino's 1,235 was checked here.
- The 4-5% of short windows rests on the code audit's count (results/h21/code-audit-20261220-r32.md:73); the frame
  files were not reopened.

## Commands

```
cd ~/autoresearch-local/wt/20261220-205431-13635        # branch lw/20261220-205431-13635, main at 025cee27
awk 'NR<=1055' docs/mock-paper/neurips/main.tex          # the body, read in full (printed lines and tags)
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-mock-body-20261220/recount.py > results/h21/factcheck-mock-body-20261220/recount.txt
git for-each-ref refs/tags; git log -1 --format=%aI 090f0fa 4a09287   # dates, inside recount.py
python scripts/check_sealed_imports.py
```

recount.py reads only committed json, npz and md files, the SimLingo test manifest, git metadata and the tex; it
writes nothing but stdout. It needs numpy. Line numbers in it are main.tex at 012d44bc; it stops with an error if a
later edit moves a printed number off its line.
