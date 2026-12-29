# D74: how often does the interval rule name a false winner when both lists have one form? (report)

**Post hoc and descriptive. Look 35 at H28's drives after its locked result. Nothing here is a test, and no locked word changes:** H27 stays `no_conclusion`, H28 stays `not_shown`, H29 stays `replicates`. Written 2026-12-29 at 07:03 PST from one program, checked and repaired by a second writer at 07:47 PST. The plan (`docs/research/experiments/d74-false-winners-equal-lists/protocol.md`, c4305b41, repaired in c8d03d7c, open spots read in 0b49dc48) was committed before the program (d0030750), and the ledger row (622c1537) before the first D74 number. **The second program that the plan asks for gives every count, lead, dose, share, word and label again** (section "The second program", which also lists what changed in this text).

## The words

The question: two lists know nothing about the failure types. How often does the study's rule (the 95% interval lies fully above or below 0) still name a winner? A fair rule does it in about 50 of 1,000 tries. The six counts are three pools with two kinds of type sizes.

- **Separate groups for both rows: `repairs the no-signal count`** (1, 29, 0, 4, 1 and 0 of 1,000 tries), **but when both rows know the types equally well, the rule names a winner in 30 to 103 tries, and that count starts above 5% in four of the six cells** (three of six with the second writer's own random numbers). The label is **`misses a lead of 0.05`**. So by the plan this form may not be called a repair of the rule. Few false names are left without a signal (at most 29 of 1,000), but a true lead of 0.05 is found in only 395 to 896 of 1,000 tries if one row knows something, and in 201 to 437 if both do.
- **Nested groups for both rows: `does not`** (118, 130, 46, 75, 26 and 62). Three of the six cells start above 5%. The label is also **`misses a lead of 0.05`**.

Captions alone and the second set of descriptions give the same two words. For comparison, the lists as printed give 105, 460, 89, 381, 154 and 378. They get no word, and neither does the form "one Ward tree" (7, 21, 2, 9, 1 and 0). That is the plan's rule.

**What stands beside each word** (lowest and highest of the six cells, of 1,000 tries):

| Beside the word (lowest and highest of six cells) | separate | nested | as printed | one Ward tree |
|---|---:|---:|---:|---:|
| captions alone | 0 to 29 | 26 to 130 | 89 to 460 | 0 to 21 |
| no signal, one shuffle for six runs | 1 to 23 | 13 to 113 | 67 to 394 | not read |
| no signal, pairs kept | 0 to 20 | 9 to 99 | 99 to 304 | 0 to 39 |
| both know equally | 30 to 103 | 26 to 98 | 29 to 134 | 18 to 84 |
| shuffled types | 2 to 48 | 0 to 46 | 48 to 301 | 0 to 62 |
| finds, one knows, +0.05 | 395 to 896 | 506 to 956 | 677 to 946 | 256 to 804 |
| finds, both know, +0.05 | 201 to 437 | 151 to 416 | 192 to 437 | 183 to 391 |
| yardstick, one knows, +0.05 | 868 to 993 | 886 to 994 | 702 to 989 | 659 to 966 |
| yardstick, both know, +0.05 | 197 to 592 | 263 to 747 | 229 to 684 | 207 to 527 |

"Not read": in the one-tree form the captions have one list and not six, so there is nothing to shuffle six times.

## What the words mean, in plain terms

- **`repairs` here comes from a rule that is too careful when nobody knows anything.** With separate lists and no signal the interval is about 1.3 times as wide as the leads scatter (1.28 to 1.36). The plan said before the run that a perfectly fair rule cannot earn this word.
- **When both rows know something, the interval of separate lists becomes too narrow.** If they know the types equally well, it is 0.71 to 0.85 times as wide as the scatter, and false winners come back. For nested lists it is 0.85 to 1.32 times. A likely reason, not tested here: each try draws the known pairs again, and the interval holds the lists fixed. Another part is not the interval's fault: in two of the four high cells (91 and 103 tries) the two rows did not come out quite equal, and behaviour led by 0.009 and 0.007 on average. In the other two (83 and 77) the mean lead is within 0.001 of 0.
- **No list form lets the rule see a lead of 0.05 in every cell.** The best cell is P5 with its own sizes if only the captions know something (804 to 956 tries in the four forms). The printed lists find it in 677 to 946 tries if only the captions know something and in 192 to 437 if both rows do. Separate lists find fewer in the first case (395 to 896) and as many in the second (201 to 437). A lead of 0.10 is found with separate lists in 849 to 997 and in 551 to 786 tries.
- **The finds of two list forms may not be compared as if one saw better.** The rule names the captions of the printed lists in 89 to 460 tries and those of the nested lists in 26 to 130 even when nobody knows anything. So a part of their finds is this lean and not the planted lead. The yardstick allows for it, the finds do not.

## Words used

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives, and only the first ten groups count.
- **Separate:** no drive is in two groups. **Nested:** a later group lies inside an earlier one or shares nothing with it. **One Ward tree:** every row's list is one cut, into ten groups, of a tree that a standard joining method (Ward) builds. **As printed:** the lists of the paper, where the captions have separate groups and behaviour has nested ones.
- A **lead** is the first row's score minus the second row's. An **interval** in square brackets comes from 2,000 draws of the pairs. A **pair** is a route with an unseen object and the same route without it.
- **P5** is seeds 27 to 31, **P3** is seeds 27 to 29, **P2** is seeds 30 and 31 (315, 188 and 127 failing drives). P3 and P2 are the two parts of P5, so they are not three results. **H27** is seeds 27 and 28, a part of P3. **Dev** is the development pool, seeds 24 to 26. m23 and m40, two rivals built from the driving model's activations, **were chosen on Dev, so they cannot be judged there.**
- **No signal:** the drives in each list are shuffled, so group sizes and overlaps stay and all knowledge goes. **Pairs kept:** whole pairs are shuffled and the types are dealt. **Shuffled types:** the lists stay and the types are dealt to other pairs.
- **Own** sizes are the pool's own numbers of failing pairs for each type. **H29's** sizes are five types with 3, 3, 3, 3 and 4 pairs, a made-up split of H29's 16 pairs on SimLingo's drives.
- **One knows, +0.05:** the captions' list is given enough right pairs to lead by 0.05 on average. **Both know:** the same lead, but behaviour knows something too.
- **Yardstick:** how often the planted lead is above the 97.5th percentile of the leads without a true lead. It is what a test with the right limit would find, and no real study can compute it.

## Finds of a true lead of 0.05, beside the yardstick

If the yardstick finds at least 100 more, the plan says that the rule's interval loses these leads. Else it says that the pool is too small for that lead.

Separate groups (word `repairs the no-signal count`, label `misses a lead of 0.05`):

| Pool | Sizes | One knows: rule finds | Yardstick | Reading | Both know: rule finds | Yardstick | Reading |
|---|---|---:|---:|---|---:|---:|---|
| P5 | own | 896 | 993 | the pool is too small | 309 | 316 | the pool is too small |
| P5 | H29's | 782 | 981 | the interval loses them | 437 | 541 | the interval loses them |
| P3 | own | 490 | 890 | the interval loses them | 201 | 244 | the pool is too small |
| P3 | H29's | 597 | 920 | the interval loses them | 375 | 592 | the interval loses them |
| P2 | own | 395 | 868 | the interval loses them | 209 | 197 | the pool is too small |
| P2 | H29's | 407 | 870 | the interval loses them | 287 | 499 | the interval loses them |

Nested groups (word `does not`, label `misses a lead of 0.05`):

| Pool | Sizes | One knows: rule finds | Yardstick | Reading | Both know: rule finds | Yardstick | Reading |
|---|---|---:|---:|---|---:|---:|---|
| P5 | own | 956 | 994 | the pool is too small | 315 | 747 | the interval loses them |
| P5 | H29's | 820 | 987 | the interval loses them | 416 | 643 | the interval loses them |
| P3 | own | 695 | 940 | the interval loses them | 224 | 263 | the pool is too small |
| P3 | H29's | 663 | 955 | the interval loses them | 413 | 645 | the interval loses them |
| P2 | own | 506 | 886 | the interval loses them | 151 | 330 | the interval loses them |
| P2 | H29's | 569 | 959 | the interval loses them | 268 | 669 | the interval loses them |

- With one knowing row, the first line of each table reads "too small" by the plan's wording, although the rule finds most leads there (896 and 956). The wording did not foresee a cell where both numbers are high.
- In four of the twelve separate cells the planted lead came out 0.006 to 0.009 short of 0.05. The label does not hang on them: six of the other eight cells also lie at 774 or below.
- With nested lists a lead of 0.10 cannot be planted in five of the twelve cells, because no dose reaches it.

## Counts for captions against behaviour, first set

Each cell: tries that name captions + tries that name behaviour, the exact 95% interval of their sum, and the mean lead.

| Pool | Sizes | as printed | separate | nested | one Ward tree |
|---|---|---|---|---|---|
| P5 | own | 105 + 0 [8.7%, 12.6%], lead +0.0026 | 1 + 0 [0.0%, 0.6%], lead -0.0014 | 118 + 0 [9.9%, 14.0%], lead +0.0035 | 7 + 0 [0.3%, 1.4%], lead +0.0005 |
| P5 | H29's | 460 + 0 [42.9%, 49.1%], lead +0.0097 | 29 + 0 [2.0%, 4.1%], lead +0.0020 | 130 + 0 [11.0%, 15.2%], lead +0.0025 | 21 + 0 [1.3%, 3.2%], lead +0.0028 |
| P3 | own | 89 + 0 [7.2%, 10.8%], lead +0.0038 | 0 + 0 [0.0%, 0.4%], lead -0.0016 | 46 + 0 [3.4%, 6.1%], lead +0.0033 | 2 + 0 [0.0%, 0.7%], lead +0.0007 |
| P3 | H29's | 381 + 0 [35.1%, 41.2%], lead +0.0122 | 4 + 0 [0.1%, 1.0%], lead +0.0014 | 75 + 0 [5.9%, 9.3%], lead +0.0015 | 9 + 0 [0.4%, 1.7%], lead +0.0018 |
| P2 | own | 154 + 0 [13.2%, 17.8%], lead +0.0076 | 0 + 1 [0.0%, 0.6%], lead -0.0015 | 26 + 0 [1.7%, 3.8%], lead +0.0049 | 0 + 1 [0.0%, 0.6%], lead -0.0006 |
| P2 | H29's | 378 + 0 [34.8%, 40.9%], lead +0.0145 | 0 + 0 [0.0%, 0.4%], lead -0.0012 | 58 + 4 [4.8%, 7.9%], lead -0.0005 | 0 + 0 [0.0%, 0.4%], lead +0.0003 |

The other counts for this pair of rows (pairs kept, one shuffle for six runs, shuffled types, the second set) and all planted cells with their doses stand in `results.json`, and `run.py --temp TEMP tables` prints them. `second.json` holds the second program's.

With the types shuffled, separate lists give 2 to 48 winners. No cell starts above 5%, against both guesses. With the second set it is 0 to 43.

## The other pairs of rows, no signal

Each entry: lowest and highest count of the cells, then how many cells start above 5% (65 or more). None of these gets a word.

| Rows | Cells | as printed: lowest to highest, starts above 5% | separate: lowest to highest, starts above 5% | nested: lowest to highest, starts above 5% | one Ward tree: lowest to highest, starts above 5% |
|---|---:|---|---|---|---|
| captions, set 1 against behaviour | 6 | 89 to 460, 6 | 0 to 29, 0 | 26 to 130, 3 | 0 to 21, 0 |
| captions, set 1 against log | 6 | 3 to 283, 3 | 3 to 374, 4 | 0 to 7, 0 | 1 to 5, 0 |
| captions, set 1 against query-mean | 6 | 5 to 203, 4 | 0 to 5, 0 | 4 to 18, 0 | 1 to 3, 0 |
| captions, set 1 against img-mean | 6 | 2 to 510, 3 | 0 to 6, 0 | 2 to 14, 0 | 0 to 5, 0 |
| captions, set 1 against m23 | 6 | 3 to 185, 2 | 0 to 8, 0 | 8 to 33, 0 | 0 to 5, 0 |
| captions, set 1 against m40 | 6 | 10 to 110, 3 | 1 to 12, 0 | 11 to 207, 4 | 1 to 13, 0 |
| captions, set 2 against behaviour | 6 | 96 to 467, 6 | 0 to 30, 0 | 41 to 124, 4 | 0 to 20, 0 |
| captions, set 2 against log | 6 | 8 to 306, 3 | 6 to 409, 4 | 0 to 7, 0 | 1 to 4, 0 |
| captions, set 2 against query-mean | 6 | 8 to 211, 4 | 0 to 3, 0 | 6 to 30, 0 | 0 to 6, 0 |
| captions, set 2 against img-mean | 6 | 6 to 537, 4 | 1 to 6, 0 | 2 to 26, 0 | 0 to 6, 0 |
| captions, set 2 against m23 | 6 | 3 to 179, 2 | 0 to 5, 0 | 5 to 42, 0 | 2 to 10, 0 |
| captions, set 2 against m40 | 6 | 12 to 108, 3 | 0 to 13, 0 | 5 to 223, 4 | 1 to 8, 0 |
| behaviour against log | 10 | 14 to 101, 3 | 2 to 306, 2 | 8 to 87, 3 | 0 to 15, 0 |
| behaviour against query-mean | 8 | 2 to 116, 1 | 0 to 18, 0 | 2 to 116, 1 | 0 to 18, 0 |
| behaviour against img-mean | 8 | 9 to 122, 4 | 0 to 17, 0 | 9 to 122, 4 | 0 to 17, 0 |
| behaviour against m23 | 10 | 5 to 165, 2 | 0 to 20, 0 | 2 to 77, 1 | 0 to 20, 0 |
| behaviour against m40 | 10 | 5 to 73, 1 | 0 to 21, 0 | 3 to 72, 1 | 0 to 21, 0 |
| log against query-mean | 8 | 2 to 27, 0 | 9 to 261, 3 | 2 to 20, 0 | 0 to 9, 0 |
| log against img-mean | 8 | 4 to 13, 0 | 5 to 329, 4 | 1 to 11, 0 | 0 to 8, 0 |
| log against m23 | 10 | 2 to 39, 0 | 14 to 297, 4 | 3 to 98, 2 | 0 to 5, 0 |
| log against m40 | 10 | 5 to 44, 0 | 7 to 113, 1 | 2 to 173, 2 | 0 to 8, 0 |
| query-mean against img-mean | 8 | 5 to 25, 0 | 1 to 5, 0 | 5 to 25, 0 | 1 to 5, 0 |
| query-mean against m23 | 8 | 5 to 30, 0 | 0 to 8, 0 | 2 to 36, 0 | 0 to 8, 0 |
| query-mean against m40 | 8 | 2 to 36, 0 | 0 to 11, 0 | 5 to 110, 1 | 0 to 11, 0 |
| img-mean against m23 | 8 | 1 to 45, 0 | 1 to 8, 0 | 2 to 115, 2 | 1 to 8, 0 |
| img-mean against m40 | 8 | 2 to 38, 0 | 0 to 12, 0 | 9 to 153, 1 | 0 to 12, 0 |
| m23 against m40 | 10 | 6 to 42, 0 | 0 to 10, 0 | 2 to 103, 1 | 0 to 10, 0 |

- **Separate lists with the log are not lists of one form.** The log keeps its own 4 or 5 kinds of rule breaks, and every other row has 8 to 10 groups. All 22 cells of the separate form that start above 5% are pairs with the log, up to 409 of 1,000. So the word for "separate" does not carry over to pairs with the log. The unequal number of groups is a likely reason, but it was not tested by itself.
- **With one Ward tree for all rows, ten groups each, no cell of 204 starts above 5%.** The highest count is 21. This is a pattern seen after the run, and its label is `misses a lead of 0.05` as well.
- **Nested lists do not treat all rows alike.** Against m40 the captions are named in up to 223 of 1,000 tries.
- The cells of m23 and m40 on Dev are inside these ranges, and they say nothing about these two rows (see "Words used").

## Did the known counts come back?

Yes. The gate gave every stored number that the plan names again before a new one was read: 20, 17 and 32 of 200 tries (no signal), 4, 11 and 18 (shuffled types), and 28, 22 and 58 (shuffled types at H29's sizes), with behaviour never named. All lines a to j of the plan held on every pool where they apply, and no list or row was left out. The new counts with new random numbers agree with the old ones (Fisher's exact test, smallest p = 0.086, limit 0.001):

| Pool | Count | Sizes | Known, of 200 | New, of 1,000 | p |
|---|---|---|---:|---:|---:|
| P5 | no signal | own | 20 | 105 | 0.900 |
| P5 | shuffled types | own | 4 | 48 | 0.086 |
| P5 | shuffled types | H29's | 28 | 143 | 1.000 |
| P3 | no signal | own | 17 | 89 | 1.000 |
| P3 | shuffled types | own | 11 | 73 | 0.448 |
| P3 | shuffled types | H29's | 22 | 117 | 0.904 |
| P2 | no signal | own | 32 | 154 | 0.831 |
| P2 | shuffled types | own | 18 | 100 | 0.795 |
| P2 | shuffled types | H29's | 58 | 301 | 0.800 |

In no try of any count did an interval end within 0.000000001 of 0. So a second program with the same streams should repeat every count exactly, and it did.

## The second program

**Note of the second writer, 2026-12-29 at 07:47 PST.** `second.py` was written from the plan alone, with its own scorer, lists, shuffles, planting and counter. Its first streams are the plan's, and its second streams are other random numbers with another set of 2,000 draws of the pairs. The numbers are in `second.json`.

| Compared | Result |
|---|---|
| Lists, before any count was compared | all 520 have the same hash |
| Doses of the planted leads | all 144 are the same |
| Same streams, try by try | 8,337,000 leads and interval ends differ by less than 1e-15 (rounding), and no try names another row |
| Totals in `results.json` | all 2,664 counts without a planted lead and all 120 planted cells are the same |
| Real leads with intervals and matched shares | all 408 are the same |
| Words and labels, same streams and own streams | all the same, also for captions alone and for the second set of descriptions |

With the second writer's own streams (lowest and highest of the six cells, of 1,000 tries):

| Own streams | separate | nested | as printed | one Ward tree |
|---|---:|---:|---:|---:|
| the six word counts | 2, 20, 0, 2, 0, 0 | 87, 124, 55, 79, 27, 47 | 102, 433, 117, 390, 158, 352 | 1, 15, 2, 8, 1, 1 |
| both know equally | 31 to 90 | 26 to 100 | 34 to 126 | 21 to 82 |
| shuffled types | 0 to 51 | 0 to 49 | 38 to 319 | 0 to 52 |
| finds, one knows, +0.05 | 408 to 877 | 529 to 950 | 647 to 932 | 264 to 774 |
| finds, both know, +0.05 | 208 to 418 | 159 to 417 | 177 to 427 | 200 to 379 |

- **The twelve counts behind the words agree within chance.** The smallest p of Fisher's exact test is 0.027 (118 beside 87), and the plan's limit is 0.001. No streams are pooled, and the words are the first program's.
- **Three of all 2,664 counts without a planted lead differ with p below 0.001,** the smallest at 0.0003 (50 beside 20). Two of the three are one number printed for two forms. Chance alone gives at most 2.7 on average in so many. A fault in one program is ruled out as the cause, because both programs give the same tries when they use the same streams. The planted counts have none below 0.001 (smallest 0.042, 115 counts).
- **One sentence depends on the random numbers.** When both rows know the types equally well, separate lists start above 5% in four of six cells here and in three of six in the own streams (82, 64, 83, 31, 90 and 36). In both, the rule still names a winner too often in several cells.
- **The own streams use the plan's doses.** They do not test how the doses were set. Both programs also follow one plan and take the rows' features from D72's programs, so a mistake there would not show in this comparison.
- **What was wrong on the second side:** its first version gave a word to the printed lists and to one Ward tree. The plan gives them none, and this is repaired. No number changed.
- **`run.py` was broken on purpose in 29 ways, one at a time.** Its own tests let three through: behaviour's planted knowledge swapped between the two kinds of sizes, the yardstick taken from the wrong leads, and one of the two random orders of planting left out. They caught two more only by luck, through a made-up drive number that looked like a count: whole pairs moved the wrong way round, and two random draws swapped. The numbers above were not touched by any of this, because the real program had none of these faults. `tests/test_d74_second_program.py` now runs both programs on a made-up pool, and the two test files together catch all 29.
- **What changed in this text:** the head and departures 1 and 3; the reason for the narrow interval, which is now marked as not tested, and its size for nested lists; the warning that finds of two list forms may not be compared; how to read a matched share; and two limits (independent knowledge and one set of draws). No number of the first program changed.

## The guesses beside the results

| Guess, written before any D74 number | Result |
|---|---|
| Review r73: one list form brings the no-signal count to 5% or less | Separate yes, nested no |
| Review r73: the shuffled-types count stays above 5% on at least one pool | No for captions against behaviour: at most 48 with separate and 46 with nested lists. Against the log yes (143) |
| Separate: `repairs` 55% (writer), 85% (critic) | Came |
| Nested: `does not` 65% (writer), 55% (critic) | Came |
| One Ward tree is close to separate | Yes (0 to 21 beside 0 to 29) |
| Pairs kept lies above the plain count at own sizes in most cells (70%) | No, in 5 of 12 |
| Shuffled types with separate lists start above 5% somewhere (85%) | No |
| Printed lists with the log give many false winners (60%) | Only at H29's sizes (134 to 283). At own sizes 3 to 37 |
| Label `misses a lead of 0.05`: separate 95%, nested 90% (critic) | Came twice |
| Both know equally starts above 5% in a cell for either form (65%) | Yes, for both |
| Separate, one knows: the yardstick finds 100 more somewhere (85%) | Yes, in five of six cells |

## What this does not show

- **Not that the rule is safe or calibrated with separate lists.** The word covers lists that know nothing. Real lists follow roads, and for that the matched share stays the test.
- **Not how often the rule finds the leads of real captions.** Planted leads are a model: a row knows a pair fully or not at all, and the two rows know pairs independently of each other. Real rows may both know the same easy pairs, and then their leads could scatter differently. Leads were planted only for the first set of descriptions against behaviour, with doses in steps of 0.01 that were set on 200 tries.
- **Not what other draws of the pairs would give, beyond one more set.** All 1,000 tries of a cell share the same 2,000 draws. So the exact intervals of the counts hold for these draws only. The second writer's other set gives the same words, with counts that differ by up to 31 in the twelve word cells.
- **Nothing about the three test pools,** TransFuser++, UniAD or H29. H29's sizes on SimLingo's drives are not H29.
- **Not that captions carry a signal, or that they carry none,** not which list form is fairer, and not that the list form causes the printed lead.
- Six cells are not six results: the pools share drives, and all cells of a pool share draws. Nothing is corrected for the number of counts or for the 34 earlier looks.
- A list is shuffled after it was built. What happens when a method is fitted again is not covered.

## What each word changes in the paper, by the plan

The main session changes the mock paper. Every sentence there says "post hoc" and "on H28's drives". The two words stand side by side, and neither form is called the fairer one.

- **Separate, `repairs` with the label `misses a lead of 0.05`:** the paper may not call it a repair of the rule. A sentence that keeps to the plan: "Post hoc, on H28's drives: with separate groups for both rows and no signal in either, the rule names a winner in 0 to 29 of 1,000 tries, where the printed lists give 89 to 460, but it finds a planted lead of 0.05 in only 395 to 896 tries if one row knows something and in 201 to 437 if both do, and with shuffled types it names a winner in 2 to 48. This does not make the rule safe: when both rows know the types equally well, it still names a winner in 30 to 103 tries."
- **Nested, `does not`:** the limit "A fair test would give every row the same number of groups, the same order, and one rule ..." gets the addition that this was tried on H28's drives with nested lists and is not enough (26 to 130 of 1,000).
- **The table for concern 542** can get one column for H28's three pools, captions against behaviour without a signal: as printed 89 to 460, separate 0 to 29, nested 26 to 130. Every other pool says "not measured".
- **Unchanged:** all locked words, the printed counts for H28 and H29, and "how often on the three test pools is not measured for any row". If the paper prints a D74 number, its counts of post hoc checks and of looks go up by one.

## Departures from the plan

1. **This report was first written before the second program.** The plan puts it after. The task for the first writer asked for the report. The recount, the comparison of list hashes and the second streams have been done since, and they agree.
2. **The plan and the ledger row called too much new.** Section 13 of the plan says that the real leads over behaviour are known from D72 for the separate and the one-tree form, and the ledger row called the nested ones new. They were known too: all 24 real leads of captions over behaviour below were already in D72's files. So D74 puts no new interval on the locked comparison. The ledger row is corrected.
3. **The second writer was not fully blind.** The plan says that the second writer does not see the first program or its numbers. The text of the task held the six word counts, the words and the label of both forms. The second program was committed (e0f56a84) before its writer opened the first program, its tests, its numbers or this report, and no other D74 result was in the task.

No rule, limit, cell, stream or number of tries was changed.

## Real leads with their matched shares

First row minus second row. The share is the part of 10,000 matched deals (types dealt again between pairs with equally many failing drives) that reach the lead in its own direction, and small means rare by chance. For a lead below 0 the count goes downwards, so a small share there speaks for the second row. The deals do not scatter around 0, so even a lead near 0 can have a small share: with P5's separate lists the captions' lead over behaviour is -0.003, the deals give +0.015 on average, and the share is 0.0389. No share can be below 0.0001. **None is corrected for the number of leads,** and 96 of all 408 were known from D72. Pairs without captions, behaviour or the log are in `results.json`.

| Pool | Rows | as printed: lead, share | separate: lead, share | nested: lead, share | one Ward tree: lead, share |
|---|---|---|---|---|---|
| P5 | captions, set 1 minus behaviour | +0.021 [-0.027, 0.062], 0.4657 | -0.003 [-0.042, 0.038], 0.0389 | -0.016 [-0.060, 0.024], 0.0303 | +0.007 [-0.035, 0.059], 0.7681 |
| P5 | captions, set 1 minus log | -0.000 [-0.038, 0.036], 0.0120 | -0.034 [-0.079, 0.009], 0.0041 | -0.035 [-0.062, -0.009], 0.0001 | -0.023 [-0.069, 0.027], 0.0159 |
| P5 | captions, set 1 minus query-mean | -0.027 [-0.083, 0.027], 0.0697 | +0.005 [-0.060, 0.037], 0.2602 | -0.064 [-0.115, -0.010], 0.0071 | +0.015 [-0.052, 0.055], 0.1233 |
| P5 | captions, set 1 minus img-mean | +0.030 [-0.015, 0.075], 0.1965 | +0.032 [-0.029, 0.057], 0.0072 | -0.007 [-0.042, 0.029], 0.1455 | +0.041 [-0.025, 0.078], 0.0038 |
| P5 | captions, set 1 minus m23 | -0.048 [-0.108, 0.021], 0.0260 | -0.000 [-0.062, 0.043], 0.4826 | -0.044 [-0.112, 0.022], 0.1637 | +0.009 [-0.050, 0.056], 0.2673 |
| P5 | captions, set 1 minus m40 | +0.029 [-0.046, 0.101], 0.2935 | -0.025 [-0.094, 0.041], 0.1644 | +0.001 [-0.040, 0.038], 0.3947 | -0.016 [-0.084, 0.053], 0.3102 |
| P5 | captions, set 2 minus behaviour | +0.023 [-0.014, 0.067], 0.2615 | -0.001 [-0.034, 0.044], 0.1176 | -0.018 [-0.056, 0.026], 0.0513 | +0.013 [-0.022, 0.059], 0.2247 |
| P5 | captions, set 2 minus log | +0.002 [-0.024, 0.037], 0.9405 | -0.031 [-0.067, 0.013], 0.0141 | -0.037 [-0.061, -0.006], 0.0001 | -0.016 [-0.055, 0.029], 0.1854 |
| P5 | captions, set 2 minus query-mean | -0.025 [-0.078, 0.033], 0.1380 | +0.007 [-0.058, 0.047], 0.1362 | -0.067 [-0.113, -0.011], 0.0109 | +0.022 [-0.044, 0.061], 0.0085 |
| P5 | captions, set 2 minus img-mean | +0.032 [-0.008, 0.082], 0.0605 | +0.034 [-0.019, 0.065], 0.0014 | -0.009 [-0.040, 0.031], 0.1972 | +0.048 [-0.009, 0.078], 0.0001 |
| P5 | captions, set 2 minus m23 | -0.046 [-0.102, 0.026], 0.0428 | +0.002 [-0.057, 0.052], 0.3390 | -0.046 [-0.111, 0.023], 0.1875 | +0.016 [-0.036, 0.058], 0.0300 |
| P5 | captions, set 2 minus m40 | +0.031 [-0.039, 0.104], 0.1675 | -0.023 [-0.089, 0.045], 0.2512 | -0.002 [-0.040, 0.040], 0.6626 | -0.009 [-0.074, 0.057], 0.6695 |
| P5 | behaviour minus log | -0.021 [-0.050, 0.010], 0.0033 | -0.030 [-0.059, -0.010], 0.0342 | -0.019 [-0.051, 0.021], 0.0784 | -0.029 [-0.051, -0.015], 0.0010 |
| P5 | behaviour minus query-mean | -0.048 [-0.100, 0.009], 0.0746 | +0.008 [-0.062, 0.046], 0.0274 | -0.048 [-0.100, 0.009], 0.0746 | +0.008 [-0.062, 0.046], 0.0274 |
| P5 | behaviour minus img-mean | +0.009 [-0.035, 0.054], 0.2359 | +0.035 [-0.020, 0.056], 0.0004 | +0.009 [-0.035, 0.054], 0.2359 | +0.035 [-0.020, 0.056], 0.0004 |
| P5 | behaviour minus m23 | -0.069 [-0.125, 0.001], 0.0291 | +0.003 [-0.057, 0.043], 0.0650 | -0.028 [-0.099, 0.040], 0.4708 | +0.003 [-0.057, 0.043], 0.0650 |
| P5 | behaviour minus m40 | +0.008 [-0.052, 0.062], 0.2677 | -0.022 [-0.090, 0.040], 0.4922 | +0.017 [-0.036, 0.068], 0.0647 | -0.022 [-0.090, 0.040], 0.4922 |
| P5 | log minus query-mean | -0.027 [-0.081, 0.031], 0.4019 | +0.039 [-0.034, 0.082], 0.0045 | -0.029 [-0.085, 0.026], 0.2192 | +0.038 [-0.034, 0.080], 0.0007 |
| P5 | log minus img-mean | +0.030 [-0.009, 0.067], 0.0023 | +0.065 [0.006, 0.095], 0.0002 | +0.028 [-0.010, 0.064], 0.0131 | +0.064 [0.006, 0.094], 0.0001 |
| P5 | log minus m23 | -0.048 [-0.104, 0.023], 0.1654 | +0.033 [-0.034, 0.081], 0.0142 | -0.009 [-0.082, 0.056], 0.7354 | +0.032 [-0.030, 0.077], 0.0041 |
| P5 | log minus m40 | +0.029 [-0.038, 0.088], 0.0183 | +0.008 [-0.061, 0.079], 0.2073 | +0.036 [-0.010, 0.077], 0.0015 | +0.007 [-0.060, 0.073], 0.1552 |
| P3 | captions, set 1 minus behaviour | +0.051 [-0.061, 0.121], 0.0999 | +0.026 [-0.034, 0.082], 0.4724 | -0.011 [-0.126, 0.040], 0.0937 | +0.025 [-0.037, 0.091], 0.3770 |
| P3 | captions, set 1 minus log | +0.023 [-0.049, 0.083], 0.7231 | -0.003 [-0.073, 0.062], 0.1210 | -0.030 [-0.071, 0.005], 0.0054 | -0.002 [-0.080, 0.060], 0.1712 |
| P3 | captions, set 1 minus query-mean | -0.032 [-0.112, 0.050], 0.0852 | -0.004 [-0.090, 0.059], 0.3489 | -0.094 [-0.167, -0.023], 0.0008 | -0.005 [-0.088, 0.046], 0.4301 |
| P3 | captions, set 1 minus img-mean | +0.096 [0.040, 0.155], 0.0007 | +0.066 [-0.017, 0.109], 0.0032 | +0.034 [-0.004, 0.069], 0.0131 | +0.065 [-0.016, 0.105], 0.0013 |
| P3 | captions, set 1 minus m23 | -0.034 [-0.111, 0.053], 0.0127 | +0.013 [-0.074, 0.084], 0.5425 | -0.098 [-0.199, 0.009], 0.0211 | +0.013 [-0.066, 0.069], 0.4547 |
| P3 | captions, set 1 minus m40 | +0.032 [-0.081, 0.113], 0.1884 | +0.018 [-0.088, 0.084], 0.1028 | +0.048 [0.000, 0.086], 0.0222 | +0.017 [-0.079, 0.068], 0.0649 |
| P3 | captions, set 2 minus behaviour | +0.045 [-0.067, 0.112], 0.1252 | +0.020 [-0.029, 0.074], 0.5771 | -0.002 [-0.115, 0.056], 0.2625 | +0.048 [-0.011, 0.115], 0.1309 |
| P3 | captions, set 2 minus log | +0.016 [-0.049, 0.071], 0.8518 | -0.009 [-0.069, 0.051], 0.0677 | -0.020 [-0.055, 0.015], 0.0179 | +0.020 [-0.048, 0.088], 0.5743 |
| P3 | captions, set 2 minus query-mean | -0.038 [-0.116, 0.044], 0.0463 | -0.010 [-0.093, 0.050], 0.2583 | -0.085 [-0.157, -0.008], 0.0014 | +0.018 [-0.072, 0.081], 0.3052 |
| P3 | captions, set 2 minus img-mean | +0.090 [0.041, 0.146], 0.0005 | +0.060 [-0.017, 0.102], 0.0033 | +0.043 [0.006, 0.086], 0.0028 | +0.087 [0.004, 0.131], 0.0001 |
| P3 | captions, set 2 minus m23 | -0.040 [-0.113, 0.045], 0.0055 | +0.007 [-0.077, 0.073], 0.6349 | -0.089 [-0.194, 0.020], 0.0325 | +0.035 [-0.045, 0.097], 0.1982 |
| P3 | captions, set 2 minus m40 | +0.026 [-0.088, 0.108], 0.2303 | +0.012 [-0.090, 0.074], 0.1292 | +0.058 [0.011, 0.105], 0.0045 | +0.039 [-0.063, 0.100], 0.0168 |
| P3 | behaviour minus log | -0.028 [-0.077, 0.034], 0.0031 | -0.029 [-0.069, 0.003], 0.0411 | -0.018 [-0.069, 0.094], 0.1635 | -0.028 [-0.066, -0.008], 0.0240 |
| P3 | behaviour minus query-mean | -0.083 [-0.148, 0.022], 0.0046 | -0.030 [-0.108, 0.024], 0.2921 | -0.083 [-0.148, 0.022], 0.0046 | -0.030 [-0.108, 0.024], 0.2921 |
| P3 | behaviour minus img-mean | +0.045 [-0.010, 0.156], 0.0083 | +0.040 [-0.039, 0.080], 0.0014 | +0.045 [-0.010, 0.156], 0.0083 | +0.040 [-0.039, 0.080], 0.0014 |
| P3 | behaviour minus m23 | -0.085 [-0.157, 0.041], 0.0025 | -0.013 [-0.092, 0.046], 0.4092 | -0.087 [-0.188, 0.044], 0.0517 | -0.013 [-0.092, 0.046], 0.4092 |
| P3 | behaviour minus m40 | -0.019 [-0.123, 0.090], 0.5113 | -0.008 [-0.111, 0.050], 0.9013 | +0.060 [-0.005, 0.150], 0.0105 | -0.008 [-0.111, 0.050], 0.9013 |
| P3 | log minus query-mean | -0.054 [-0.130, 0.030], 0.1555 | -0.001 [-0.087, 0.061], 0.7610 | -0.064 [-0.137, 0.014], 0.0247 | -0.002 [-0.078, 0.058], 0.7585 |
| P3 | log minus img-mean | +0.073 [0.026, 0.133], 0.0001 | +0.068 [-0.016, 0.117], 0.0005 | +0.063 [0.021, 0.107], 0.0001 | +0.067 [-0.007, 0.120], 0.0002 |
| P3 | log minus m23 | -0.057 [-0.124, 0.030], 0.0223 | +0.016 [-0.064, 0.080], 0.1665 | -0.068 [-0.176, 0.036], 0.1000 | +0.015 [-0.058, 0.081], 0.1587 |
| P3 | log minus m40 | +0.009 [-0.100, 0.092], 0.0716 | +0.020 [-0.091, 0.092], 0.0251 | +0.078 [0.030, 0.129], 0.0001 | +0.019 [-0.080, 0.088], 0.0178 |
| P2 | captions, set 1 minus behaviour | +0.056 [0.013, 0.111], 0.0020 | +0.031 [-0.025, 0.081], 0.0959 | -0.008 [-0.044, 0.030], 0.0697 | +0.018 [-0.042, 0.070], 0.2139 |
| P2 | captions, set 1 minus log | +0.022 [-0.022, 0.070], 0.3414 | -0.002 [-0.052, 0.050], 0.1679 | -0.042 [-0.074, -0.010], 0.0001 | -0.019 [-0.073, 0.042], 0.0650 |
| P2 | captions, set 1 minus query-mean | +0.051 [-0.024, 0.111], 0.0060 | +0.087 [0.002, 0.119], 0.0001 | -0.013 [-0.082, 0.044], 0.2323 | +0.074 [-0.007, 0.117], 0.0001 |
| P2 | captions, set 1 minus img-mean | +0.104 [0.047, 0.157], 0.0001 | +0.073 [-0.000, 0.116], 0.0001 | +0.040 [-0.007, 0.076], 0.0032 | +0.056 [-0.025, 0.101], 0.0001 |
| P2 | captions, set 1 minus m23 | +0.009 [-0.061, 0.093], 0.6306 | +0.048 [-0.034, 0.106], 0.0079 | -0.047 [-0.130, 0.059], 0.0213 | +0.032 [-0.047, 0.090], 0.0280 |
| P2 | captions, set 1 minus m40 | +0.009 [-0.089, 0.131], 0.5832 | +0.041 [-0.032, 0.122], 0.0598 | +0.075 [0.041, 0.112], 0.0001 | +0.024 [-0.046, 0.108], 0.1486 |
| P2 | captions, set 2 minus behaviour | +0.046 [0.002, 0.101], 0.0080 | +0.023 [-0.039, 0.075], 0.1578 | +0.006 [-0.033, 0.045], 0.2722 | +0.011 [-0.041, 0.066], 0.0858 |
| P2 | captions, set 2 minus log | +0.011 [-0.029, 0.059], 0.5570 | -0.013 [-0.059, 0.041], 0.0720 | -0.027 [-0.062, 0.004], 0.0046 | -0.026 [-0.082, 0.036], 0.1341 |
| P2 | captions, set 2 minus query-mean | +0.041 [-0.031, 0.102], 0.0131 | +0.079 [0.003, 0.112], 0.0001 | +0.001 [-0.071, 0.053], 0.2629 | +0.067 [-0.020, 0.113], 0.0001 |
| P2 | captions, set 2 minus img-mean | +0.094 [0.037, 0.151], 0.0001 | +0.061 [-0.019, 0.105], 0.0001 | +0.055 [0.004, 0.091], 0.0001 | +0.049 [-0.025, 0.095], 0.0002 |
| P2 | captions, set 2 minus m23 | -0.002 [-0.067, 0.084], 0.2339 | +0.038 [-0.042, 0.095], 0.0152 | -0.032 [-0.118, 0.069], 0.0938 | +0.026 [-0.053, 0.089], 0.0076 |
| P2 | captions, set 2 minus m40 | -0.001 [-0.100, 0.121], 0.3032 | +0.029 [-0.042, 0.106], 0.1145 | +0.090 [0.053, 0.129], 0.0001 | +0.017 [-0.054, 0.104], 0.0673 |
| P2 | behaviour minus log | -0.035 [-0.072, -0.004], 0.0001 | -0.036 [-0.073, 0.017], 0.0025 | -0.034 [-0.066, -0.003], 0.0003 | -0.037 [-0.075, 0.008], 0.0010 |
| P2 | behaviour minus query-mean | -0.005 [-0.073, 0.043], 0.5886 | +0.056 [-0.023, 0.095], 0.0002 | -0.005 [-0.073, 0.043], 0.5886 | +0.056 [-0.023, 0.095], 0.0002 |
| P2 | behaviour minus img-mean | +0.048 [-0.005, 0.089], 0.0001 | +0.037 [-0.028, 0.075], 0.0002 | +0.048 [-0.005, 0.089], 0.0001 | +0.037 [-0.028, 0.075], 0.0002 |
| P2 | behaviour minus m23 | -0.048 [-0.110, 0.022], 0.0075 | +0.014 [-0.051, 0.069], 0.0806 | -0.039 [-0.120, 0.062], 0.0592 | +0.014 [-0.051, 0.069], 0.0806 |
| P2 | behaviour minus m40 | -0.047 [-0.133, 0.065], 0.0290 | +0.006 [-0.049, 0.078], 0.3540 | +0.083 [0.049, 0.120], 0.0001 | +0.006 [-0.049, 0.078], 0.3540 |
| P2 | log minus query-mean | +0.030 [-0.043, 0.085], 0.0044 | +0.092 [0.001, 0.123], 0.0001 | +0.029 [-0.042, 0.082], 0.0064 | +0.094 [0.001, 0.128], 0.0001 |
| P2 | log minus img-mean | +0.083 [0.031, 0.127], 0.0001 | +0.073 [-0.009, 0.110], 0.0001 | +0.082 [0.030, 0.119], 0.0001 | +0.075 [-0.004, 0.115], 0.0001 |
| P2 | log minus m23 | -0.013 [-0.076, 0.066], 0.2602 | +0.050 [-0.033, 0.102], 0.0012 | -0.005 [-0.091, 0.098], 0.3806 | +0.052 [-0.028, 0.106], 0.0004 |
| P2 | log minus m40 | -0.012 [-0.103, 0.100], 0.3234 | +0.042 [-0.027, 0.116], 0.0139 | +0.117 [0.078, 0.156], 0.0001 | +0.043 [-0.024, 0.122], 0.0120 |
| H27 | behaviour minus log | -0.069 [-0.105, -0.021], 0.0002 | +0.008 [-0.029, 0.044], 0.2668 | -0.055 [-0.092, 0.026], 0.0002 | -0.016 [-0.055, 0.019], 0.1560 |
| H27 | behaviour minus query-mean | -0.050 [-0.102, 0.040], 0.0100 | +0.004 [-0.063, 0.063], 0.0976 | -0.050 [-0.102, 0.040], 0.0100 | +0.004 [-0.063, 0.063], 0.0976 |
| H27 | behaviour minus img-mean | -0.047 [-0.103, 0.038], 0.0051 | +0.030 [-0.029, 0.066], 0.0050 | -0.047 [-0.103, 0.038], 0.0051 | +0.030 [-0.029, 0.066], 0.0050 |
| H27 | behaviour minus m23 | -0.008 [-0.039, 0.075], 0.1505 | +0.035 [-0.028, 0.087], 0.0018 | -0.026 [-0.078, 0.061], 0.1190 | +0.035 [-0.028, 0.087], 0.0018 |
| H27 | behaviour minus m40 | -0.019 [-0.076, 0.065], 0.1920 | -0.019 [-0.092, 0.048], 0.4922 | -0.046 [-0.083, 0.033], 0.0050 | -0.019 [-0.092, 0.048], 0.4922 |
| H27 | log minus query-mean | +0.019 [-0.040, 0.093], 0.0580 | -0.004 [-0.076, 0.063], 0.7671 | +0.005 [-0.052, 0.069], 0.2949 | +0.020 [-0.050, 0.086], 0.0216 |
| H27 | log minus img-mean | +0.022 [-0.028, 0.083], 0.0852 | +0.023 [-0.041, 0.061], 0.0218 | +0.008 [-0.041, 0.053], 0.4027 | +0.046 [-0.016, 0.086], 0.0008 |
| H27 | log minus m23 | +0.061 [0.019, 0.120], 0.0005 | +0.027 [-0.040, 0.078], 0.0114 | +0.029 [-0.038, 0.080], 0.0409 | +0.051 [-0.013, 0.102], 0.0007 |
| H27 | log minus m40 | +0.050 [-0.010, 0.121], 0.0011 | -0.027 [-0.098, 0.046], 0.3325 | +0.009 [-0.034, 0.069], 0.4136 | -0.003 [-0.074, 0.069], 0.7587 |
| Dev | behaviour minus log | -0.081 [-0.121, -0.036], 0.0001 | -0.010 [-0.041, 0.030], 0.0784 | -0.087 [-0.130, -0.039], 0.0001 | -0.022 [-0.055, 0.016], 0.0151 |
| Dev | behaviour minus m23 | -0.057 [-0.135, 0.004], 0.0463 | +0.044 [-0.025, 0.099], 0.0121 | -0.032 [-0.095, 0.017], 0.2753 | +0.044 [-0.025, 0.099], 0.0121 |
| Dev | behaviour minus m40 | -0.035 [-0.102, 0.002], 0.2275 | +0.023 [-0.051, 0.078], 0.0559 | -0.001 [-0.057, 0.045], 0.8439 | +0.023 [-0.051, 0.078], 0.0559 |
| Dev | log minus m23 | +0.024 [-0.060, 0.093], 0.0127 | +0.054 [-0.013, 0.102], 0.0012 | +0.054 [-0.025, 0.111], 0.0005 | +0.065 [-0.001, 0.120], 0.0004 |
| Dev | log minus m40 | +0.046 [-0.043, 0.103], 0.0005 | +0.033 [-0.037, 0.079], 0.0081 | +0.086 [0.018, 0.137], 0.0001 | +0.045 [-0.026, 0.095], 0.0035 |
