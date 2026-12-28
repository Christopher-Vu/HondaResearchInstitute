# D67: a bigger pool or a cleaner list does not make the lead rule fair, on made-up pools (report)

**Made-up data only.** Every failure and every group here was made by a program. No number below is a measurement on a real pool, and the words "not measured" stay in the paper. Run once on 2026-12-28, 14:38 to 14:56 PST, by the plan
`docs/research/experiments/d67-rule-by-pool-size/protocol.md` (32361094). Its open building choices were fixed in ab194cba, before any code or run. The only data file opened is the test pools' route manifest, so this is no look at H28's pool.

## Answer

| Question | Word fixed in the plan | In numbers |
|---|---|---|
| Does the gate let the numbers be used? | `alike` in both lines | Line 1: 3 of the 4 real counts lie in the made-up range, and H29's shape is the worst. Line 2: 4 of 4, but its ranges are very wide |
| 1. Do more routes mend the rule? | `size does not mend it`, with 7 failure types and with 2 | With eight times the routes and no link in either list, the rule names a winner in 5% to 89% of tries (7 types) and in 0% to 18% (2 types). A fair rule does so in 5% |
| 2. Does a rival's list without wasted places mend it? | `a clean list does not mend it` | It is fair enough in 7 of 9 pools. It is not in the largest pool with 7 types (89% in one column) and at UniAD's failure level (24% and 13%) |
| 3. Does the matched deal give wrong yeses? | `holds` | 4.8% of 16,384 readable tries, where 5% are due. This is weak news, because the deal is right by construction in these pools |
| From what size does the matched deal find a 30% link? | 40 failing pairs behind the types, with 7 types and with 2 | With 2 types: 4% of tries at 10 pairs, 67% at 20, 99% at 40. With 7 types, 40 is the smallest size tried |

So no size up to 320 failing pairs made the rule fair. More routes move the false winners from the captions' side to the rival's side, as the plan expected.

**The weakest point of this study.** The gate was passed with pools that have 0 or 1 wasted place, and the four real lists have 2 to 4. Columns B and D have 4 wasted places, and there the rule fails far more often than it does on a real list with 4: 62% of tries in column B at size 1,
against 20 of 200 on H28's seeds 27 to 31, which also has 7 types and 40 pairs. So B and D show what wasted places can do in the worst case, and not what the stored lists' places do.

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **unit** is a failure type that counts. The pairs **behind** the units have at least one failing drive with the object.
- The **caption row** has six runs of 8 to 10 separate groups. The **rival** is one list cut from a tree, so its groups are large and overlap. A place in it is **wasted** if its group holds one drive or nearly repeats an earlier group.
- **The rule** names a winner if the 95% interval of the captions' score minus the rival's lies on one side of 0. A **false winner** is named when neither list has a link to the failure types. A fair rule names one in 5% of tries.
- To **deal** is to hand the failing pairs out to the units again at random. In the **matched** deal only pairs with equally many failing drives trade places.
- A cell is `fair enough` if the 95% interval of its false winners lies below 10%, `not fair` if it lies above 10%, else `in between`.

## False winners

Tries of 600 in which the rule names the captions, then the rival. No list here has a link to the types. Bold cells are `not fair`, and the one marked * is `in between`. All others are `fair enough`.

| Units | Pairs behind them | Failing drives | A: no routes, 0 wasted | B: no routes, 4 wasted | C: routes, 0 wasted | D: routes, 4 wasted |
|---:|---:|---:|---:|---:|---:|---:|
| 7 | 40 | 357 | 23, 0 | **372, 0** | 37, 0 | **548, 0** |
| 7 | 80 | 714 | 0, 0 | **366, 0** | 3, 0 | **590, 0** |
| 7 | 160 | 1,428 | 0, 21 | 18, 0 | 0, 0 | **587, 0** |
| 7 | 320 | 2,856 | **0, 535** | **0, 327** | 0, 28 | **78, 0** |
| 2 | 10 | 357 | 25, 0 | **295, 0** | 20, 0 | **433, 0** |
| 2 | 20 | 714 | 0, 0 | **222, 0** | 5, 0 | **464, 0** |
| 2 | 40 | 1,428 | 0, 0 | 63, 0 * | 0, 0 | **391, 0** |
| 2 | 80 | 2,856 | 0, 8 | 0, 0 | 0, 1 | **107, 0** |
| 2 | 10 | 837 | **142, 0** | **531, 0** | **77, 0** | **518, 0** |

- **Both sides change places with size.** In columns A and B with 7 types the winner is the captions at size 1 and the rival at size 8. The mean lead falls with size in each of these four columns, and with 7 types it is below 0 in all four at size 8.
- **`fair enough` is often not fair.** In six cells the rule names a winner in 0 of 600 tries, where 30 are due, so it is too careful there. In column A with 7 types it goes from 0 of 600 at size 2 to 535 for the rival at size 8. A pool near this turning point only looks fair.
- **The word for 2 types rests on column D alone at size 8** (18%). With clean lists (A and C) no pool with 2 types and 357 to 2,856 failing drives is `not fair`.
- **The word for 7 types does not need the wasted places:** column A alone gives it (89%, for the rival).
- **A clean list helps in most pools.** In all nine pools column C has fewer false winners than D. Column A has fewer than B in six pools, slightly more in two (21 and 18, 8 and 0), and many more in the largest pool with 7 types (535 and 327). The word says only that a clean list is not enough.
- **Two rows with the same link (column F, 4 wasted places):** the rule names the captions in 83% to 100% of tries and never the rival. A lead under this rule can therefore come from the shape of the lists when both follow the types equally well.

## The matched deal

| Units | Pairs | No reading, of 600 | Wrong yes in A, B, C, D, of the readable | Link found in E, of 600 |
|---:|---:|---:|---|---:|
| 7 | 40 | 0 | 25, 26, 34, 30 of 600 | 587 |
| 7 | 80 | 0 | 37, 25, 28, 29 of 600 | 600 |
| 7 | 160 | 0 | 25, 24, 35, 22 of 600 | 600 |
| 7 | 320 | 0 | 31, 28, 22, 29 of 600 | 600 |
| 2 | 10 | 515 | 5, 3, 4, 3 of 85 | 24 |
| 2 | 20 | 104 | 22, 18, 28, 31 of 496 | 400 |
| 2 | 40 | 0 | 36, 29, 32, 23 of 600 | 596 |
| 2 | 80 | 0 | 31, 29, 38, 23 of 600 | 600 |
| 2 | 10, with 837 failing drives | 529 | 1, 1, 3, 4 of 71 | 21 |

- `leaks` is read in the 28 cells with at least 100 readable tries. In none does the 99.9% interval lie above 5%. The highest rate is 6.3%.
- With 2 types and 10 pairs, the most that UniAD's test pool can have, the deal gives no reading in 86% to 88% of tries.
- **The main deal gives 4.8% wrong yeses too** (1,038 of 21,600). On the real SimLingo pools D63 found 3% to 20% for it. So these pools lack whatever made the main deal too generous there, and they cannot show that the matched deal is safe on real pools.

## The gate: made-up pools beside the printed numbers

For each shape, 60 made-up pools with 200 tries each. The number of peels, which makes the wasted places, was set by the printed mean lead alone.

| Pool | Wasted places: made-up, real | Mean lead: made-up, printed | Line 1, no signal, of 200: middle 90%, median | Real | Line 2, units dealt, of 200: middle 90%, median | Real |
|---|---|---|---|---:|---|---:|
| H28, seeds 27 to 31 | 0, 4 | +0.0021, +0.0020 | 3 to 47, 15 | 20 | 0 to 96, 2 | 4 |
| H28, seeds 27 to 29 | 0, 2 | +0.0045, +0.0048 | 5 to 56, 18 | 17 | 0 to 103, 6 | 11 |
| H28, seeds 30 and 31 | 1, 2 | +0.0054, +0.0073 | 25 to 99, 56 | 32 | 1 to 166, 52 | 18 |
| H29 | 1, 4 | +0.0082, +0.0089 | 112 to 169, 149 | **96, outside** | 10 to 200, 177 | 160 |

- **Both lines read `alike`** by the fixed rule: three of four real counts inside, and H29's shape with the highest median.
- **H29's real count is outside on line 1.** The made-up pools with H29's totals are worse than H29's real drives. The totals and one wasted place are enough to make H29's shape the worst of the four. That does not show that they are the reason.
- **Line 2 is a weak test.** Its ranges run from 0 to 200 over the 60 pools, so nearly any count would pass. The plan said so before the run.
- **The dial did not find the real number of wasted places.** With about the real number, the made-up pools would lean more than the real ones on three of the four shapes. On the first shape 4 wasted places give a mean lead of +0.0091, where the printed one is +0.0020.
- The plan lets line 1 speak for columns A and B, and line 2 for C and D. The gate never tried 3 peels against a real count, so for B and D it says less than the plan assumed. This was seen after the run and changes no word.

## What the plan says this changes in the paper

Every clause must say "on made-up pools". The main session chooses the wording and the cuts, and a second reader checks this report first. None has yet.

| Plan's place | Clause, with its numbers | Caution |
|---|---|---|
| Section 6, "A rule needs a measured false-alarm rate" | More routes alone would not mend it: with eight times the routes, made-up pools without any link still give a winner in up to 89% of tries, where 5% are due, and then mostly for the rival | "Up to" is needed. Of the eight cells at that size, three give 0% to 1% and one gives 5%. The 89% is column A with 7 types, which has no wasted place |
| Section 6, "a check for wasted groups" | But on made-up pools that check does not make the rule fair | It did bring the false winners to `fair enough` in 7 of 9 pools, so the clause must not say that the check is useless |
| Section 6, "One blind model with small units" | On made-up pools with two types, a stricter shuffle finds a 30% link in 4% of tries with 10 failing pairs, 67% with 20 and 99% with 40 | It holds for a 30% link of the captions and none of the rival |
| The abstract, Finding 1, Figure 1's caption, Sections 3 and 4.1 | No change. "Not measured" stays | |

There is no rule of thumb for a fair size, because the word is not `size mends it`.

## Limits

- **It says nothing about the rate on any real pool.** Only D66 on the test pools' own files can.
- **Sizes 2 to 8 go beyond every real pool,** and the gate cannot check them. A real method may make other lists in a larger pool. Here the captions still make 8 to 10 groups and the rival still ten places.
- **The cause was not looked for.** That large groups win in large pools follows from the plan's formula and fits columns A and B. Why D stays on the captions' side longest was not tested.
- **The columns share their pools and deals,** so the six counts of a row are not independent. Neither are the 28 cells of the matched deal.
- **Choices:** a rate per pair from Beta(0.8, 0.9), clumps by route, Dirichlet sizes, splits between a quarter and three quarters, links of 30%, and 10% as the line for `fair enough`. Other choices were not tried.
- Left out, as planned: the top-10 score, B3-infraction, other links, unequal types, and the rule on lists cut to their useful places.

## Checks

`tests/test_d67_rule_by_pool_size.py`, 18 tests, on made-up data: the pools have the published totals, 0 to 3 peels give 0, 1, 3 and 4 wasted places, lists that follow routes are as close as the plan says, the manifest is the only data file that is opened (watched in a separate process), the rule has no
favourite between two rows of the caption row's shape, and the words change at the plan's own limits. The same tries come out identical under two different hash seeds. Before the run, the test and a timing check computed a few single tries and showed only a hash, seconds and pass or fail.

## Commands

Each part adds its counts to `results.json`. On four processes of a laptop (M5 Pro, measured) the dial took 13 seconds, the two lines 3.3 and 3.2 minutes, and the nine rows 11 minutes together. The longest row took 3.5 minutes.

```bash
export OMP_NUM_THREADS=1 PYTHONPATH=src; P=results/h21/d67-rule-by-pool-size/run.py
for part in dial line1 line2 0 1 2 3 4 5 6 7 8; do python $P $part; done
python $P read     # the tables and the words
python -m pytest -q tests/test_d67_rule_by_pool_size.py
```

## Every cell

Counts of 600 tries with exact 95% intervals in percent. "Matched yes" and "main yes" are shares of 0.05 or less from 199 deals. In A to D they are wrong. In E they are found links.

| Units, pairs, failing | Column | Captions | Rival | Both | Word | Matched yes, of the readable | Main yes | Mean lead |
|---|---|---|---|---|---|---|---|---|
| 7, 40, 357 | A | 23/600 [2.4, 5.7] | 0/600 [0.0, 0.6] | 23/600 [2.4, 5.7] | fair enough | 25/600 [2.7, 6.1] | 24/600 [2.6, 5.9] | +0.0007 |
| 7, 40, 357 | B | 372/600 [58.0, 65.9] | 0/600 [0.0, 0.6] | 372/600 [58.0, 65.9] | not fair | 26/600 [2.8, 6.3] | 24/600 [2.6, 5.9] | +0.0075 |
| 7, 40, 357 | C | 37/600 [4.4, 8.4] | 0/600 [0.0, 0.6] | 37/600 [4.4, 8.4] | fair enough | 34/600 [4.0, 7.8] | 37/600 [4.4, 8.4] | +0.0048 |
| 7, 40, 357 | D | 548/600 [88.8, 93.5] | 0/600 [0.0, 0.6] | 548/600 [88.8, 93.5] | not fair | 30/600 [3.4, 7.1] | 26/600 [2.8, 6.3] | +0.0212 |
| 7, 40, 357 | E | 572/600 [93.3, 96.9] | 0/600 [0.0, 0.6] | 572/600 [93.3, 96.9] |  | 587/600 [96.3, 98.8] | 591/600 [97.2, 99.3] | +0.0410 |
| 7, 40, 357 | F | 573/600 [93.5, 97.0] | 0/600 [0.0, 0.6] | 573/600 [93.5, 97.0] |  | 563/600 [91.6, 95.6] | 560/600 [91.0, 95.2] | +0.0381 |
| 7, 80, 714 | A | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 37/600 [4.4, 8.4] | 35/600 [4.1, 8.0] | -0.0022 |
| 7, 80, 714 | B | 366/600 [57.0, 64.9] | 0/600 [0.0, 0.6] | 366/600 [57.0, 64.9] | not fair | 25/600 [2.7, 6.1] | 27/600 [3.0, 6.5] | +0.0019 |
| 7, 80, 714 | C | 3/600 [0.1, 1.5] | 0/600 [0.0, 0.6] | 3/600 [0.1, 1.5] | fair enough | 28/600 [3.1, 6.7] | 25/600 [2.7, 6.1] | -0.0003 |
| 7, 80, 714 | D | 590/600 [97.0, 99.2] | 0/600 [0.0, 0.6] | 590/600 [97.0, 99.2] | not fair | 29/600 [3.3, 6.9] | 32/600 [3.7, 7.4] | +0.0102 |
| 7, 80, 714 | E | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0398 |
| 7, 80, 714 | F | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0348 |
| 7, 160, 1428 | A | 0/600 [0.0, 0.6] | 21/600 [2.2, 5.3] | 21/600 [2.2, 5.3] | fair enough | 25/600 [2.7, 6.1] | 29/600 [3.3, 6.9] | -0.0044 |
| 7, 160, 1428 | B | 18/600 [1.8, 4.7] | 0/600 [0.0, 0.6] | 18/600 [1.8, 4.7] | fair enough | 24/600 [2.6, 5.9] | 21/600 [2.2, 5.3] | -0.0027 |
| 7, 160, 1428 | C | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 35/600 [4.1, 8.0] | 39/600 [4.7, 8.8] | -0.0026 |
| 7, 160, 1428 | D | 587/600 [96.3, 98.8] | 0/600 [0.0, 0.6] | 587/600 [96.3, 98.8] | not fair | 22/600 [2.3, 5.5] | 28/600 [3.1, 6.7] | +0.0027 |
| 7, 160, 1428 | E | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0405 |
| 7, 160, 1428 | F | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0341 |
| 7, 320, 2856 | A | 0/600 [0.0, 0.6] | 535/600 [86.4, 91.5] | 535/600 [86.4, 91.5] | not fair | 31/600 [3.5, 7.3] | 38/600 [4.5, 8.6] | -0.0059 |
| 7, 320, 2856 | B | 0/600 [0.0, 0.6] | 327/600 [50.4, 58.5] | 327/600 [50.4, 58.5] | not fair | 28/600 [3.1, 6.7] | 25/600 [2.7, 6.1] | -0.0058 |
| 7, 320, 2856 | C | 0/600 [0.0, 0.6] | 28/600 [3.1, 6.7] | 28/600 [3.1, 6.7] | fair enough | 22/600 [2.3, 5.5] | 22/600 [2.3, 5.5] | -0.0050 |
| 7, 320, 2856 | D | 78/600 [10.4, 16.0] | 0/600 [0.0, 0.6] | 78/600 [10.4, 16.0] | not fair | 29/600 [3.3, 6.9] | 27/600 [3.0, 6.5] | -0.0023 |
| 7, 320, 2856 | E | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0417 |
| 7, 320, 2856 | F | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0337 |
| 2, 10, 357 | A | 25/600 [2.7, 6.1] | 0/600 [0.0, 0.6] | 25/600 [2.7, 6.1] | fair enough | 5/85 [1.9, 13.2] | 33/600 [3.8, 7.6] | +0.0026 |
| 2, 10, 357 | B | 295/600 [45.1, 53.2] | 0/600 [0.0, 0.6] | 295/600 [45.1, 53.2] | not fair | 3/85 [0.7, 10.0] | 30/600 [3.4, 7.1] | +0.0097 |
| 2, 10, 357 | C | 20/600 [2.0, 5.1] | 0/600 [0.0, 0.6] | 20/600 [2.0, 5.1] | fair enough | 4/85 [1.3, 11.6] | 26/600 [2.8, 6.3] | +0.0056 |
| 2, 10, 357 | D | 433/600 [68.4, 75.7] | 0/600 [0.0, 0.6] | 433/600 [68.4, 75.7] | not fair | 3/85 [0.7, 10.0] | 26/600 [2.8, 6.3] | +0.0232 |
| 2, 10, 357 | E | 472/600 [75.2, 81.9] | 0/600 [0.0, 0.6] | 472/600 [75.2, 81.9] |  | 24/85 [19.0, 39.0] | 249/600 [37.5, 45.6] | +0.0370 |
| 2, 10, 357 | F | 499/600 [79.9, 86.1] | 0/600 [0.0, 0.6] | 499/600 [79.9, 86.1] |  | 18/85 [13.1, 31.4] | 273/600 [41.5, 49.6] | +0.0367 |
| 2, 20, 714 | A | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 22/496 [2.8, 6.6] | 28/600 [3.1, 6.7] | -0.0007 |
| 2, 20, 714 | B | 222/600 [33.1, 41.0] | 0/600 [0.0, 0.6] | 222/600 [33.1, 41.0] | not fair | 18/496 [2.2, 5.7] | 27/600 [3.0, 6.5] | +0.0044 |
| 2, 20, 714 | C | 5/600 [0.3, 1.9] | 0/600 [0.0, 0.6] | 5/600 [0.3, 1.9] | fair enough | 28/496 [3.8, 8.1] | 32/600 [3.7, 7.4] | +0.0012 |
| 2, 20, 714 | D | 464/600 [73.8, 80.6] | 0/600 [0.0, 0.6] | 464/600 [73.8, 80.6] | not fair | 31/496 [4.3, 8.8] | 37/600 [4.4, 8.4] | +0.0125 |
| 2, 20, 714 | E | 573/600 [93.5, 97.0] | 0/600 [0.0, 0.6] | 573/600 [93.5, 97.0] |  | 400/496 [76.9, 84.0] | 509/600 [81.7, 87.6] | +0.0364 |
| 2, 20, 714 | F | 564/600 [91.8, 95.8] | 0/600 [0.0, 0.6] | 564/600 [91.8, 95.8] |  | 345/496 [65.3, 73.6] | 450/600 [71.3, 78.4] | +0.0334 |
| 2, 40, 1428 | A | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 36/600 [4.2, 8.2] | 30/600 [3.4, 7.1] | -0.0023 |
| 2, 40, 1428 | B | 63/600 [8.2, 13.2] | 0/600 [0.0, 0.6] | 63/600 [8.2, 13.2] | in between | 29/600 [3.3, 6.9] | 29/600 [3.3, 6.9] | +0.0000 |
| 2, 40, 1428 | C | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 32/600 [3.7, 7.4] | 35/600 [4.1, 8.0] | -0.0014 |
| 2, 40, 1428 | D | 391/600 [61.2, 69.0] | 0/600 [0.0, 0.6] | 391/600 [61.2, 69.0] | not fair | 23/600 [2.4, 5.7] | 25/600 [2.7, 6.1] | +0.0051 |
| 2, 40, 1428 | E | 599/600 [99.1, 100.0] | 0/600 [0.0, 0.6] | 599/600 [99.1, 100.0] |  | 596/600 [98.3, 99.8] | 595/600 [98.1, 99.7] | +0.0381 |
| 2, 40, 1428 | F | 596/600 [98.3, 99.8] | 0/600 [0.0, 0.6] | 596/600 [98.3, 99.8] |  | 552/600 [89.5, 94.0] | 560/600 [91.0, 95.2] | +0.0328 |
| 2, 80, 2856 | A | 0/600 [0.0, 0.6] | 8/600 [0.6, 2.6] | 8/600 [0.6, 2.6] | fair enough | 31/600 [3.5, 7.3] | 26/600 [2.8, 6.3] | -0.0040 |
| 2, 80, 2856 | B | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | 0/600 [0.0, 0.6] | fair enough | 29/600 [3.3, 6.9] | 18/600 [1.8, 4.7] | -0.0031 |
| 2, 80, 2856 | C | 0/600 [0.0, 0.6] | 1/600 [0.0, 0.9] | 1/600 [0.0, 0.9] | fair enough | 38/600 [4.5, 8.6] | 40/600 [4.8, 9.0] | -0.0030 |
| 2, 80, 2856 | D | 107/600 [14.9, 21.1] | 0/600 [0.0, 0.6] | 107/600 [14.9, 21.1] | not fair | 23/600 [2.4, 5.7] | 30/600 [3.4, 7.1] | +0.0003 |
| 2, 80, 2856 | E | 600/600 [99.4, 100.0] | 0/600 [0.0, 0.6] | 600/600 [99.4, 100.0] |  | 600/600 [99.4, 100.0] | 600/600 [99.4, 100.0] | +0.0392 |
| 2, 80, 2856 | F | 599/600 [99.1, 100.0] | 0/600 [0.0, 0.6] | 599/600 [99.1, 100.0] |  | 588/600 [96.5, 99.0] | 590/600 [97.0, 99.2] | +0.0319 |
| 2, 10, 837 | A | 142/600 [20.3, 27.3] | 0/600 [0.0, 0.6] | 142/600 [20.3, 27.3] | not fair | 1/71 [0.0, 7.6] | 29/600 [3.3, 6.9] | +0.0035 |
| 2, 10, 837 | B | 531/600 [85.7, 90.9] | 0/600 [0.0, 0.6] | 531/600 [85.7, 90.9] | not fair | 1/71 [0.0, 7.6] | 24/600 [2.6, 5.9] | +0.0075 |
| 2, 10, 837 | C | 77/600 [10.3, 15.8] | 0/600 [0.0, 0.6] | 77/600 [10.3, 15.8] | not fair | 3/71 [0.9, 11.9] | 25/600 [2.7, 6.1] | +0.0060 |
| 2, 10, 837 | D | 518/600 [83.3, 89.0] | 0/600 [0.0, 0.6] | 518/600 [83.3, 89.0] | not fair | 4/71 [1.6, 13.8] | 29/600 [3.3, 6.9] | +0.0140 |
| 2, 10, 837 | E | 531/600 [85.7, 90.9] | 0/600 [0.0, 0.6] | 531/600 [85.7, 90.9] |  | 21/71 [19.3, 41.6] | 283/600 [43.1, 51.2] | +0.0206 |
| 2, 10, 837 | F | 528/600 [85.1, 90.5] | 0/600 [0.0, 0.6] | 528/600 [85.1, 90.5] |  | 14/71 [11.2, 30.9] | 216/600 [32.2, 40.0] | +0.0196 |
