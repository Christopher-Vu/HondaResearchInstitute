# D81: does the interval rule name false winners on public data outside driving? A first look at handwritten digits (report)

**The word is `not shown`. This is not the answer that would have helped the paper.** The plan asked that the rule names false winners clearly more often than a fair rule for at least four of eight pairs of lists, on every one of three pools. Pool 0 has six such pairs, pool 1 has four, and **pool 2, the smallest, has only two.** So the bar failed on pool 2. The simpler score gives the same word (5, 0 and 3 pairs). By that score the bar fails on two pools, and worst on pool 1, where no pair is above 5% and all eight end at or below it.

**Three limits that go with every number here:**

1. **One small data set.** It can show that the problem is not special to driving. By the bar that we had set, it did not show this. It cannot show how common the problem is.
2. **The group makers are written by us,** in the manner of common families. They are not the published programs, and no result here is a result about a published method.
3. **Step 10 of review r73 stays open.** It asks for at least three published methods on several data sets. That needs a download and another machine, and so it needs Jerry. Concern 538 is answered in part only: a first look on one small data set (`docs/STATUS.md`).

**The numbers that stand beside the word** (paper's score):

- The rate runs from 0.00% to 98.95% over the 24 counts. A fair rule gives 5%.
- Pairs of the eight that start above 5%: 6, 4 and 2. Pairs that end at or below 5%: 2, 4 and 5.
- One pair starts above 5% on all three pools: cluster tree against conditions (87.25%, 45.35% and 8.55%).
- One count is `nearly always` (the same maker is named in 1,900 or more of 2,000 tries): clusters against cluster tree on pool 0, with 1,979.
- Two lists of the same form: 0, 7, 11, 11, 14 and 209 of 2,000 tries. One of the six counts starts above 5%.
- Two lists of the same form and the same sizes: 0 to 2 of 2,000 tries in all 18 counts.

**Two programs by two writers agree on every single decision** (section 5). Post hoc: the study was planned after the counts on driving data were known. Written on 2026-12-31 at 02:32 PST. The plan is `docs/research/experiments/d81-false-winners-on-digits/protocol.md` (1372c35d, repaired in 93a79507, both before any program). No driving data was opened, and no locked word changes. **Repaired on the same day after a critic read it:** section 11 has the dated list. No count of the study and no word changed.

## 1. What was asked, in plain words

The paper compares two methods that sort a model's failures into groups. It gives each method a score, draws the data 2,000 times again, and **names a winner** if the middle 95% of the 2,000 score differences lies wholly above or wholly below 0. This is the **interval rule**. On driving data it named winners far too often when there was nothing to find. A referee said that nobody had shown this outside driving.

So we took scikit-learn's handwritten digits: 1,797 small images of the digits 0 to 9.

- A **failure** is an image that a simple classifier names wrongly. The failures of one classifier are a **pool**. Pool 0 is Gaussian naive Bayes with 268 failures, pool 1 multinomial naive Bayes with 174, and pool 2 linear discriminant analysis with 88.
- **How the three pools were chosen.** The planner ran six simple classifiers once, before the plan, and saw how many images of each digit each of them got wrong. A rule then left out logistic regression, which had 55 failures where at least 60 were asked. Of the other five it took the pool with the most failures, the one with the fewest, and the one nearest to the middle of these two. The rule took two kinds of naive Bayes. That the rule is older than the look rests on the planner's own record. No list, score or rate was seen (plan, section 2).
- The **type** of a failure is its true digit. A type counts if it has at least 5 failures (7, 7 and 8 digits). The paper's second condition, 1.5 times as many failures as the base twins, falls away, because digits have no twins (plan, section 2).
- A **maker** is a method that sorts the failures into a ranked list of up to ten **groups**.
- The **score** of a list: for each type, how well the best group among the first k matches it (the shared images over all images of both), averaged over k from 1 to 10 and then over the types. The **simpler score** takes the best of the first ten groups only. A **lead** is the first maker's score minus the second's.
- The **form** of a list: **separate** (no image is in two groups), **nested** (a group can lie inside another one) or **overlapping** (two groups can share a part).

| No. | Maker | Form | What it does |
|---:|---|---|---|
| 1 | Clusters | separate | puts images with like pixels together, ten groups |
| 2 | Cluster tree | nested | the same idea at several sizes at once |
| 3 | Tree leaves | separate | a decision tree that asks which pixels tell how sure the model was, its ten end groups |
| 4 | Tree nodes | nested | the same tree, all of its groups |
| 5 | Conditions | overlapping | one or two simple conditions, such as "this block of pixels is dark" |
| 6, 7 | Slices by ink, slices by sureness | separate | ten equal slices, for the check in section 4 only |

**The test.** The real lists stay as they are, and the digits are dealt to the failures at random. After that no maker knows anything about the types, so every winner is a **false winner**, if a winner is read as "finds the types better". The two scores themselves can truly differ, because lists of different form reach different scores by chance alone. For pair 1-2 on pool 0 the cluster tree scores higher in all 10,000 further shuffles. Even a perfect test of "these two scores differ" would then name somebody in more than 5% of tries. The fault that we count is that the rule's word "winner" hides this. This is one **try**. Each pool and pair gets 2,000 tries, and the **rate** is the share of tries with a winner in either direction. A fair rule has a rate of about 5%, so 100 of 2,000. "Starts above 5%" means that the exact 95% interval of the rate lies above 5% (121 tries or more). "Ends at or below 5%" means 80 tries or fewer. This interval covers the luck of the shuffles and nothing else. All tries of a pool share one set of failures, lists and draws, so other images, other lists or other draws could give another rate.

## 2. The rates

Winners of 2,000 tries, the rate, and its exact 95% interval. **Bold: starts above 5%.** "Neither" lies between the two limits.

| Pair | Pool 0, 268 failures | Pool 1, 174 failures | Pool 2, 88 failures |
|---|---:|---:|---:|
| 1-2, clusters against cluster tree | **1,979 = 98.95% (98.40 to 99.35)** | **857 = 42.85% (40.67 to 45.05)** | 0 = 0.00% (0.00 to 0.18) |
| 1-4, clusters against tree nodes | **1,832 = 91.60% (90.30 to 92.78)** | **175 = 8.75% (7.55 to 10.07)** | 5 = 0.25% (0.08 to 0.58) |
| 2-3, cluster tree against tree leaves | **491 = 24.55% (22.68 to 26.50)** | 64 = 3.20% (2.47 to 4.07) | 1 = 0.05% (0.00 to 0.28) |
| 3-4, tree leaves against tree nodes | **887 = 44.35% (42.16 to 46.56)** | 11 = 0.55% (0.27 to 0.98) | 20 = 1.00% (0.61 to 1.54) |
| 1-5, clusters against conditions | 41 = 2.05% (1.48 to 2.77) | 1 = 0.05% (0.00 to 0.28) | 85 = 4.25% (3.41 to 5.23) (neither) |
| 3-5, tree leaves against conditions | 13 = 0.65% (0.35 to 1.11) | 12 = 0.60% (0.31 to 1.05) | **157 = 7.85% (6.71 to 9.12)** |
| 2-5, cluster tree against conditions | **1,745 = 87.25% (85.71 to 88.68)** | **907 = 45.35% (43.15 to 47.56)** | **171 = 8.55% (7.36 to 9.86)** |
| 4-5, tree nodes against conditions | **1,620 = 81.00% (79.21 to 82.70)** | **475 = 23.75% (21.90 to 25.68)** | 28 = 1.40% (0.93 to 2.02) |
| **Pairs of the eight that start above 5%** (the bar: four) | 6 | 4 | 2 |
| Pairs of the eight that end at or below 5% | 2 | 4 | 5 |
| Lowest and highest of the eight | 0.65% and 98.95% | 0.05% and 45.35% | 0.00% and 8.55% |

- **The bar failed on pool 2.** Pool 1 just reaches the four pairs that it needs.
- **All three pools have to be read together.** On pools 0 and 1 the rule often names a winner where there is none, but on pool 2 five of the eight pairs lie at or below 5%, and one pair has no winner at all.
- **A count at or below 5% does not mean that the rule is fair for that pair.** With lists of equal form and sizes this rule names somebody in 0 to 2 of 2,000 tries (section 4), so 5% is a hard line here.
- The pairs above 5% are not only separate against nested lists: 2-5, 4-5 and 3-5 are among them.
- In every pair that starts above 5%, all winners point the same way.
- **What could be foreseen.** The plan said before the run that lists of different form can score apart by chance alone, and that more failures make the rate higher. So a high rate on the largest pool is partly arithmetic. It is still a fault, because the rule's word "winner" hides it.
- **We picked the eight pairs where we expected the fault.** "Four of eight" is not a share of all comparisons that people make.

**Pairs of one form** (no part in the word):

| Pair | Pool 0 | Pool 1 | Pool 2 |
|---|---:|---:|---:|
| 1-3, clusters against tree leaves | **209 = 10.45% (9.14 to 11.87)** | 11 = 0.55% (0.27 to 0.98) | 0 = 0.00% (0.00 to 0.18) |
| 2-4, cluster tree against tree nodes | 14 = 0.70% (0.38 to 1.17) | 11 = 0.55% (0.27 to 0.98) | 7 = 0.35% (0.14 to 0.72) |

So two lists of one form can also go above 5%. On pool 0 the largest group has 35 images for clusters and 81 for tree leaves. Whether the sizes are the reason was not tested.

**The simpler score, the same tries.** It gives `not shown` too. No pair starts above 5% on all three pools, and on pool 1 none does. So "it failed on the smallest pool" holds for the paper's score only.

| Pair | Pool 0 | Pool 1 | Pool 2 |
|---|---:|---:|---:|
| 1-2 | **473 = 23.65% (21.80 to 25.58)** | 4 = 0.20% (0.05 to 0.51) | 40 = 2.00% (1.43 to 2.71) |
| 1-4 | **124 = 6.20% (5.18 to 7.35)** | 0 = 0.00% (0.00 to 0.18) | 108 = 5.40% (4.45 to 6.48) (neither) |
| 2-3 | 62 = 3.10% (2.38 to 3.96) | 2 = 0.10% (0.01 to 0.36) | 11 = 0.55% (0.27 to 0.98) |
| 3-4 | **274 = 13.70% (12.22 to 15.29)** | 0 = 0.00% (0.00 to 0.18) | **349 = 17.45% (15.81 to 19.19)** |
| 1-5 | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) | **443 = 22.15% (20.35 to 24.04)** |
| 3-5 | 3 = 0.15% (0.03 to 0.44) | 1 = 0.05% (0.00 to 0.28) | **357 = 17.85% (16.19 to 19.60)** |
| 2-5 | **366 = 18.30% (16.63 to 20.07)** | 52 = 2.60% (1.95 to 3.40) | 34 = 1.70% (1.18 to 2.37) |
| 4-5 | **266 = 13.30% (11.84 to 14.87)** | 10 = 0.50% (0.24 to 0.92) | 4 = 0.20% (0.05 to 0.51) |
| 1-3 | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) |
| 2-4 | 4 = 0.20% (0.05 to 0.51) | 2 = 0.10% (0.01 to 0.36) | 5 = 0.25% (0.08 to 0.58) |
| **Pairs of the eight that start above 5%** (the bar: four) | 5 | 0 | 3 |
| Pairs of the eight that end at or below 5% | 3 | 8 | 4 |
| Lowest and highest of the eight, of 2,000 | 0 and 473 | 0 and 52 | 4 and 443 |
| `Nearly always` | none | none | none |

## 3. The real comparison: the digits as they are

Here the digits are not shuffled, so a maker may really know something. The question is whether a named lead is larger than leads that lists without knowledge give. For this, 10,000 further shuffles gave the **chance level** of each maker (its mean score without knowledge) and the middle 95% of the leads without knowledge.

| Reading | Paper's score, of 30 | Simpler score, of 30 |
|---|---:|---:|
| **The rule names a winner, but the lead is inside what shuffled lists give** | **1** | 0 |
| The rule names a winner, and the lead is outside | 19 | 19 |
| No winner, inside | 5 | 8 |
| No winner, outside | 5 | 3 |

- **The one case that matters:** on pool 0 the rule names tree nodes over conditions. The lead is 0.0203 (0.0012 to 0.0351). Lists without knowledge give 0.0099 to 0.0273 there, and 35.87% of the shuffled leads are at least as large.
- The other 19 named leads are not of the size that shuffled lists give. That does not show that the winner knows more. Both makers may know the digits, and then shuffled leads are not the right yardstick.
- The 30 leads overlap, nothing is corrected for their number, and no word comes from them. **No maker is called better or worse.**
- The interval treats every image as independent. 13 people wrote these images, and the data does not say who wrote which. So the intervals of this section can be too narrow.

All 30 rows and the scores of each maker stand in section 9.

## 4. The mechanism check: it did not find the reason

The idea was that false winners come where two lists have different chance levels. **It was not confirmed.**

**Part A, does the rate go with the difference in chance level? `not shown to go with it`.** The rank correlation says how well two orders agree (1 is the same order, 0 is no link). The direction share says how many winners, in the pairs that start above 5%, are the maker with the higher chance level.

| Part A | Pool 0 | Pool 1 | Pool 2 | The bar |
|---|---:|---:|---:|---:|
| Rank correlation | 0.75 | 0.56 | -0.28 | 0.60 on every pool |
| Direction share | 100% (8,763 of 8,763) | 100% (2,414 of 2,414) | 100% (328 of 328) | 80% on every pool |

The order of the pairs fits well enough on pool 0 only, and on pool 2 it runs weakly the other way.

**The 100% says less than it seems.** The plan counts only pairs that start above 5%, and on pool 2 these are two pairs. Over all ten pairs (counted for this report, not planned) the maker with the higher chance level is named by 8,804 of 8,831 winners on pool 0, by 2,511 of 2,524 on pool 1 and by 363 of 474 on pool 2. There all 85 winners of pair 1-5 and all 20 of pair 3-4 name the maker with the **lower** chance level.

**Part B, is the rate near 5% if form and sizes are the same? `too few`.** A **twin** is a maker's own list with every image replaced by another one at random. So sizes and overlaps are equal, and so are the two chance levels.

| Two lists of one form with the same sizes | Pool 0 | Pool 1 | Pool 2 |
|---|---:|---:|---:|
| Slices by ink against slices by sureness | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) | 2 = 0.10% (0.01 to 0.36) |
| Clusters against the twin | 2 = 0.10% (0.01 to 0.36) | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) |
| Cluster tree against the twin | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) |
| Tree leaves against the twin | 0 = 0.00% (0.00 to 0.18) | 1 = 0.05% (0.00 to 0.28) | 0 = 0.00% (0.00 to 0.18) |
| Tree nodes against the twin | 1 = 0.05% (0.00 to 0.28) | 1 = 0.05% (0.00 to 0.28) | 0 = 0.00% (0.00 to 0.18) |
| Conditions against the twin | 2 = 0.10% (0.01 to 0.36) | 0 = 0.00% (0.00 to 0.18) | 0 = 0.00% (0.00 to 0.18) |

Near 5% would be 50 to 150 of 2,000. The interval is 1.29 to 1.58 times as wide as the leads scatter in these 18 counts.

**What may be said, by the plan's table:** by the planned check, what moves the rate from pair to pair was not found, and the rates stand without a reason. So the paper may not say that the false winners come from chance levels, and not that the interval is too wide.

**A look that was not planned. It changes no word** (`after.py` and `after.json`, 2,000 tries for each count, run on 2026-12-31 after the counts were known). In the shuffled tries of unlike lists the middle of the interval does not lie on the lead. This repository had seen the same on made-up driving pools: D78 saw the **shift**, and D79 tested one reason and found it (`yes, the new choice makes the shift`; Appendix E.3 of the mock paper). The reason is that the score takes the best group of each type anew in every draw. Here is the same test on the digits:

- **The same reason holds here.** The largest mean shift is 0.0124, 0.0146 and 0.0208 on pools 0, 1 and 2. If the best group of each type and each k stays the one of the full pool, it is at most 0.0012 on every pool. For lists of equal form and sizes the shift is at most 0.0004 as it is.
- **The direction.** In all 18 counts with exactly one separate list the shift goes toward the separate list. D78 saw it go toward captions, whose list is separate too.
- **What it does to the counts.** In the second number of each cell both ends of every interval are moved by the same amount, so that the middle lies on the lead. Then 7, 7 and 0 of the eight pairs start above 5%. So the shift hides false winners on pools 0 and 1, and without it no pair of pool 2 is above 5%. The word would still be `not shown`. Over the eight pairs the winners go from 8,608 to 11,043, from 2,502 to 6,353 and from 467 to 473. So on pool 2 the moved intervals have as many winners as before, spread over more pairs.
- **The other way to take the shift out** (added 2027-01-01 by code audit r58; it stood in `after.json` only). If the best groups are held as in the first point above, 7, 6 and 0 pairs start above 5%, the eight pairs have 8,870, 3,507 and 103 winners, and part A has a rank correlation of 0.85, 0.90 and 0.65. So the two ways disagree on pool 2: moved intervals leave the number of winners as it is, and held groups take most of them away. The link there is also weaker than the 0.92 below.
- **Part A with moved intervals** has a rank correlation of 0.89, 0.92 and 0.92. So the rate goes with the difference in chance level once the shift is out. This was read after the plan's check had failed, and it is again a correlation over ten pairs.
- **Even without the shift** equal lists give only 6 to 17 winners of 2,000, where 100 are due.

| Mean shift (first maker minus second), and winners of 2,000 as they are and with the middle on the lead | Pool 0: shift | Winners | Pool 1: shift | Winners | Pool 2: shift | Winners |
|---|---:|---:|---:|---:|---:|---:|
| 1-2, clusters against cluster tree | +0.0075 | 1,979 and 1,986 | +0.0104 | 857 and 1,740 | +0.0140 | 0 and 110 |
| 1-4, clusters against tree nodes | +0.0124 | 1,832 and 1,990 | +0.0146 | 175 and 1,503 | +0.0188 | 5 and 67 |
| 2-3, cluster tree against tree leaves | -0.0042 | 491 and 1,048 | -0.0063 | 64 and 446 | -0.0134 | 1 and 62 |
| 3-4, tree leaves against tree nodes | +0.0091 | 887 and 1,879 | +0.0109 | 11 and 1,084 | +0.0175 | 20 and 27 |
| 1-5, clusters against conditions | +0.0106 | 41 and 1,057 | +0.0135 | 1 and 392 | +0.0208 | 85 and 19 |
| 3-5, tree leaves against conditions | +0.0072 | 13 and 12 | +0.0098 | 12 and 16 | +0.0200 | 157 and 13 |
| 2-5, cluster tree against conditions | +0.0031 | 1,745 and 1,314 | +0.0038 | 907 and 487 | +0.0064 | 171 and 107 |
| 4-5, tree nodes against conditions | -0.0018 | 1,620 and 1,757 | -0.0009 | 475 and 685 | +0.0020 | 28 and 68 |

**No new interval follows from this.** Neither the held group nor the moved interval is proposed as a method, and no lead may be read with them. The critic of this report ran the same two tests first, with a program of their own. Their counts that are named in section 11 are the same as ours.

## 5. The two programs

Two writers worked from the plan alone. By their records neither opened the other's program or numbers. What can be checked: neither branch held the other's files, and the two programs share no code for the lists or the score. Both call the library functions that the plan names, so an error in the plan itself or in the library would show in both.

The comparison followed the plan, lists first. For it, both programs were run again from the start in a temporary folder. `results.json` and `second.json` came out the same byte for byte.

| Compared | Result |
|---|---|
| Hashes (digital fingerprints) of 21 lists and 3 sets of failures | all 24 the same |
| Winner of every try: 3 pools, 2,000 tries, 16 pairs, 2 scores | 192,000 of 192,000 the same |
| Leads and interval ends | largest difference 0.00000000000000014 (the plan allows 0.000000001) |
| Tries with an interval end that close to 0 | none |
| Counts, exact intervals, chance levels, real comparison, readings, parts A and B, words | the same, apart from rounding |

**The only difference is one of labels.** The two files give different hashes for the images. The first program hashes the pixels divided by 16, and the second the pixels as loaded. Both hashes were made again here from the same data, and each came out as its program says. The digits have one hash in both files.

**Places where the plan could be read in two ways.** Each program took one reading, no count depends on any of them, and both give the same word. Fixed here on 2026-12-31:

- The hash of the images may take either form, if the file says which.
- `Nearly always` is listed for the ten pairs of makers 1 to 5. The second program lists the eight. No pair of one form reaches it, so the lists are the same.
- A rank correlation that misses 0.6 by less than 0.000000000001 counts as 0.6. None comes near.
- "Only separate against nested lists" is asked of the eight pairs.
- The shuffled leads of the real comparison are printed as first maker minus second. The second program prints them turned round if the real lead is below 0.

**With other random numbers** (the second writer's own shuffles and draws) the word is `not shown` again by both scores. By the paper's score the same pairs start above 5% on each pool (6, 4 and 2). By the simpler score it is 4, 0 and 3, because pair 1-4 on pool 0 falls from 124 to 111. Part B is `too few` again (0 to 6 of 2,000). Of 96 comparisons of counts the lowest p by Fisher's exact test is 0.031, far from the plan's limit of 0.001, so no search was started.

## 6. The guesses beside the results

Written before anybody looked. Rates in percent.

| Count | Pool 0: guess / result | Pool 1: guess / result | Pool 2: guess / result |
|---|---:|---:|---:|
| 1-2 | 25 / 98.95 | 20 / 42.85 | 8 / 0.00 |
| 1-4 | 25 / 91.60 | 20 / 8.75 | 8 / 0.25 |
| 1-5 | 25 / 2.05 | 20 / 0.05 | 10 / 4.25 |
| 2-3 | 25 / 24.55 | 20 / 3.20 | 8 / 0.05 |
| 3-4 | 20 / 44.35 | 15 / 0.55 | 6 / 1.00 |
| 3-5 | 20 / 0.65 | 15 / 0.60 | 8 / 7.85 |
| 2-5 | 10 / 87.25 | 8 / 45.35 | 6 / 8.55 |
| 4-5 | 10 / 81.00 | 8 / 23.75 | 6 / 1.40 |
| 1-3 | 2 / 10.45 | 2 / 0.55 | 2 / 0.00 |
| 2-4 | 5 / 0.70 | 4 / 0.55 | 4 / 0.35 |
| 6-7 | 1 / 0.00 | 1 / 0.00 | 1 / 0.10 |
| Makers 1 and 3 against their twins | 1 / 0.10 and 0.00 | 1 / 0.00 and 0.05 | 1 / 0.00 and 0.00 |
| Makers 2 and 4 against their twins | 3 / 0.00 and 0.05 | 3 / 0.00 and 0.05 | 3 / 0.00 and 0.00 |
| Maker 5 against its twin | 4 / 0.10 | 4 / 0.00 | 4 / 0.00 |
| Pairs of eight that start above 5% | 8 / 6 | 7 / 4 | 4 / 2 |
| Rank correlation of part A | 0.8 / 0.75 | 0.7 / 0.56 | 0.5 / -0.28 |
| Direction share | 97 / 100 | 95 / 100 | 85 / 100 |

- **The guessed rates were mostly wrong, and in both directions.** Pairs 2-5 and 4-5 were guessed lowest of the eight, and came out among the highest on pool 0. Pairs 1-5 and 3-5 were guessed at 20 to 25 on pool 0, and came out at 2.05 and 0.65.
- *The word:* `not shown` was guessed at 60%. The critic gave `shown` 45%, and said that if it fails, pool 2 is the reason (90%). That was right.
- *The critic's ranges for separate against nested lists* (30 to 60, 20 to 40 and 4 to 12) hold one of twelve rates, 44.35 for pair 3-4 on pool 0.
- *The simpler score gives the same word* (70%): right.
- *Part A* `goes with the chance level` (40%): it did not. *Part B* `too few` (80%): right.
- *Real comparison:* guessed were 18 named, 22 outside and 2 "named, but inside". It is 20, 24 and 1. Maker 1 has the highest real score on pool 1 only, so the guess for all three pools (60%) was wrong.
- *The higher score belongs to the maker with the higher chance level in 80% of shuffles or more, for at least four of the eight pairs on pool 0* (75%): right, it is seven of eight.

## 7. Departures from the plan, and what was added

- **The order of the work.** The plan puts the second program after the first one's counts. The two writers worked side by side, and the second program's counts were committed first (02:21, the first program at 02:23 and its counts at 02:26). The word still comes from the first program, as planned.
- **No other rule was changed.** No pair, pool, maker, try or stream was added or taken out after a look.
- **Tests.** After the first program's commit six holes in its tests were closed. The program itself did not change. All 37 tests pass (36 before `after.py` and its test were added).
- **The paper prints more on parts A and B than the plan allows** (found by code audit r58, 2027-01-01). Section 9 of the plan allows one sentence for them, that the reason was not found and the rates stand without one. The paper adds the look that was not planned, and says that it was not planned.
- **After the critic** (section 11): the look at the shift with its reason, and three other starts of the clusters (section 8). Both have their own program, `after.py`, and use the streams of the plan.
- **The dated note on the readings** stands in section 5 of this report and not in the plan, because it changes no rule and no number.
- **Added in the first version:** the look at the middle of the interval and the direction over all ten pairs (both in section 4), the full second run of both programs (section 5), and by the writers a slow scorer with sets, a scorer with fractions and tests on made-up fair and unfair cases.
- **The gate** (checks that must hold before any count is read) passed on the first run, by the first writer's record, and again in the run for this report. Maker 5's list is overlapping on all three pools.

## 8. What goes into the paper, and what this does not show

The mock paper was changed on 2026-12-31, after the critic had read this report. The plan's row for this outcome is "`not shown`, and one or two pools meet the bar". It asks for all three pools and the reason, and no sentence may name only the pools that meet the bar. It gives the abstract no clause. The limit that ties the abstract to driving data is not triggered (it needs four pairs at or below 5% on every pool, and there are 2, 4 and 5). Section 4.1 of the paper now says:

> Outside driving we tried one small public data set, scikit-learn's handwritten digits, with group makers we wrote (post hoc, Appendix E.1). With shuffled digits the rule names a winner in 0% to 99% of 2,000 tries for eight pairs of unlike lists (fair: 5%). On three classifiers' errors the rate's 95% interval lies above 5% for 6, 4 and 2 pairs and at or below for 2, 4 and 5. The third, linear discriminant analysis, missed our bar, four on each, so we have not shown that the rule errs too often outside driving.

**Words of the paper that these counts made too wide.** The paper said in six places that the rule names false winners "where we checked it", or words like it. It has now been checked on the digits too, and there 11 of 24 counts lie at or below 5%. So the abstract, the introduction (twice), the heading of Section 4.1, Section 6 and the first lines of Appendix E.1 now speak of the driving pools. In Section 4.1 the words "outside driving or" leave the sentence "None of this has run outside driving or on Finding 2's three test pools".

**Appendix E.1** has a new part with one table. It holds the counts of all ten pairs, the bar, the simpler score, that we picked the eight pairs where we expected the fault, the counts for lists of one form and for equal lists, that lists of different form can be expected to score apart by chance, how the classifiers were chosen, the one of 30 real leads that is "named, but inside", the planned check of section 4 that found nothing, the look at the shift, the three other starts of the clusters, and that the sizes of these rates may not be compared with the rates on driving data. Appendix G, the table of licences and the checklist name the digits too. The paper's count of 65 post hoc checks stays, because it counts looks at drives and this study opens none.

**This does not show:**

- **How common false winners are,** or anything about a published method, table or paper.
- **That the problem is absent outside driving.** `not shown` means that our bar was missed, and not that the rule is fair there.
- **That the rule is wrong for every pair.** The rates belong to these lists and these pools.
- **Why pool 2 failed.** It is the smallest pool, and the plan named it as the danger. But no pool of another size was counted for this report, so size is a guess and not a finding. The critic cut the two larger pools to 88 failures once and found that size can explain a part and not all. That one try has no second count, so no number of it stands here.
- **Why the rate moves from pair to pair,** by the check that we had planned (section 4). The look at the shift came after the counts.
- **That one maker is better than another.**
- **How often a winner in a real table is false.** That also depends on how often there is something to find.
- **That digits are worse or better than driving.** Here 88 to 268 failures are drawn one by one. The four driving pools have 16 to 40 failing pairs of routes.
- **Three independent results.** The pools share images: 116 are in pools 0 and 1, 59 in 0 and 2, 63 in 1 and 2, and 49 in all three. Two of the three classifiers are kinds of naive Bayes.
- **Anything about our driving results.** They are neither stronger nor weaker.

**Not checked:** other versions of the libraries or another kind of machine (random numbers and clusters can change with them), other starts of the clusters than those below, other data sets, and the full test suite of the repository, because other tests may open private data. Only the tests of D80 and D81 and the two guards for sealed files and settings were run.

**Other starts of the clusters** (not planned, `after.py`). K-means starts from random points, and the study used one start. Three other starts (random seeds 1, 2 and 3) change the four pairs with clusters as below. The other pairs do not use them. Each time 6, 4 and 3 of the eight pairs start above 5%, where the study had 6, 4 and 2. The new one is pair 1-5 on pool 2. The word is `not shown` for every start.

| Winners of 2,000 with the study's start, then with seeds 1, 2 and 3 | Pool 0 | Pool 1 | Pool 2 |
|---|---|---|---|
| 1-2, clusters against cluster tree | 1,979; 1,983, 1,929, 1,983 | 857; 852, 1,243, 727 | 0; 1, 1, 0 |
| 1-4, clusters against tree nodes | 1,832; 1,769, 1,625, 1,857 | 175; 192, 360, 186 | 5; 10, 10, 8 |
| 1-5, clusters against conditions | 41; 13, 11, 53 | 1; 0, 1, 0 | 85; 128, 133, 126 |
| 1-3, clusters against tree leaves (not one of the eight) | 209; 126, 65, 249 | 11; 6, 35, 12 | 0; 1, 1, 1 |

## 9. All other numbers that the plan asks for

**The lists.** Chance levels come from the 10,000 further shuffles.

| Pool | Maker | Group sizes in the order of the list | Real score | Chance level | Real, simpler score | Chance, simpler score |
|---:|---|---|---:|---:|---:|---:|
| 0 | 1, Clusters | 35, 34, 34, 32, 27, 25, 24, 19, 19, 19 | 0.2235 | 0.1015 | 0.3071 | 0.1138 |
| 0 | 2, Cluster tree | 171, 97, 73, 24, 96, 49, 26, 55, 41, 29 | 0.2347 | 0.1389 | 0.3042 | 0.1438 |
| 0 | 3, Tree leaves | 81, 60, 27, 23, 22, 21, 12, 10, 6, 6 | 0.1581 | 0.1190 | 0.1730 | 0.1240 |
| 0 | 4, Tree nodes | 214, 133, 121, 115, 93, 81, 60, 54, 33, 27 | 0.1608 | 0.1392 | 0.1842 | 0.1450 |
| 0 | 5, Conditions | 82, 27, 114, 68, 83, 59, 47, 55, 64, 72 | 0.1404 | 0.1205 | 0.1622 | 0.1298 |
| 0 | 6, Slices by ink | 27, 27, 27, 27, 27, 27, 27, 27, 26, 26 | 0.1148 | 0.0949 | 0.1464 | 0.1121 |
| 0 | 7, Slices by sureness | 27, 27, 27, 27, 27, 27, 27, 27, 26, 26 | 0.0933 | 0.0951 | 0.1236 | 0.1121 |
| 1 | 1, Clusters | 27, 23, 22, 22, 17, 16, 13, 13, 11, 10 | 0.3226 | 0.1143 | 0.4119 | 0.1295 |
| 1 | 2, Cluster tree | 134, 40, 117, 17, 74, 43, 24, 16, 49, 25 | 0.2469 | 0.1438 | 0.3643 | 0.1514 |
| 1 | 3, Tree leaves | 68, 19, 18, 15, 13, 9, 9, 8, 8, 7 | 0.1659 | 0.1263 | 0.1972 | 0.1340 |
| 1 | 4, Tree nodes | 150, 137, 69, 68, 42, 35, 27, 26, 24, 19 | 0.1724 | 0.1426 | 0.2018 | 0.1501 |
| 1 | 5, Conditions | 41, 84, 54, 34, 50, 45, 44, 50, 42, 57 | 0.1648 | 0.1283 | 0.1997 | 0.1423 |
| 1 | 6, Slices by ink | 18, 18, 18, 18, 17, 17, 17, 17, 17, 17 | 0.1090 | 0.1055 | 0.1327 | 0.1273 |
| 1 | 7, Slices by sureness | 18, 18, 18, 18, 17, 17, 17, 17, 17, 17 | 0.1203 | 0.1056 | 0.1401 | 0.1274 |
| 2 | 1, Clusters | 12, 12, 11, 11, 10, 10, 7, 7, 5, 3 | 0.2221 | 0.1334 | 0.3015 | 0.1628 |
| 2 | 2, Cluster tree | 46, 42, 32, 14, 23, 22, 19, 10, 8, 6 | 0.2289 | 0.1462 | 0.2857 | 0.1635 |
| 2 | 3, Tree leaves | 16, 15, 12, 11, 7, 6, 6, 5, 5, 5 | 0.1774 | 0.1366 | 0.2158 | 0.1618 |
| 2 | 4, Tree nodes | 56, 39, 32, 28, 21, 21, 17, 16, 15, 12 | 0.1807 | 0.1429 | 0.2056 | 0.1598 |
| 2 | 5, Conditions | 34, 20, 21, 33, 22, 22, 20, 23, 24, 23 | 0.1351 | 0.1345 | 0.1573 | 0.1550 |
| 2 | 6, Slices by ink | 9, 9, 9, 9, 9, 9, 9, 9, 8, 8 | 0.1416 | 0.1263 | 0.1987 | 0.1618 |
| 2 | 7, Slices by sureness | 9, 9, 9, 9, 9, 9, 9, 9, 8, 8 | 0.1218 | 0.1260 | 0.1556 | 0.1616 |

**The real comparison, paper's score.** *Share* is the part of the shuffled leads at or above the real one, after the pair is turned round if the real lead is below 0. Its smallest possible value is 0.0001. The simpler score's rows are in `results.json`.

| Pool | Pair | Real lead (95% interval) | The rule names | Shuffled leads: mean (middle 95%) | Share | Reading |
|---:|---|---|---|---|---:|---|
| 0 | 1-2 | -0.0113 (-0.0336 to 0.0179) | nobody | -0.0374 (-0.0499 to -0.0241) | 0.9999 | not named, outside |
| 0 | 1-4 | 0.0627 (0.0386 to 0.0955) | Clusters | -0.0377 (-0.0495 to -0.0243) | 0.0001 | named, and outside |
| 0 | 2-3 | 0.0767 (0.0444 to 0.1037) | Cluster tree | 0.0199 (0.0049 to 0.0343) | 0.0001 | named, and outside |
| 0 | 3-4 | -0.0027 (-0.0137 to 0.0162) | nobody | -0.0202 (-0.0280 to -0.0106) | 0.9996 | not named, outside |
| 0 | 1-5 | 0.0830 (0.0548 to 0.1171) | Clusters | -0.0190 (-0.0315 to -0.0053) | 0.0001 | named, and outside |
| 0 | 3-5 | 0.0176 (-0.0044 to 0.0431) | nobody | -0.0015 (-0.0142 to 0.0124) | 0.0040 | not named, outside |
| 0 | 2-5 | 0.0943 (0.0682 to 0.1202) | Cluster tree | 0.0184 (0.0073 to 0.0304) | 0.0001 | named, and outside |
| 0 | 4-5 | 0.0203 (0.0012 to 0.0351) | Tree nodes | 0.0187 (0.0099 to 0.0273) | 0.3587 | **named, but inside** |
| 0 | 1-3 | 0.0654 (0.0303 to 0.0994) | Clusters | -0.0175 (-0.0334 to -0.0017) | 0.0001 | named, and outside |
| 0 | 2-4 | 0.0740 (0.0513 to 0.1000) | Cluster tree | -0.0003 (-0.0105 to 0.0113) | 0.0001 | named, and outside |
| 1 | 1-2 | 0.0756 (0.0451 to 0.1071) | Clusters | -0.0296 (-0.0439 to -0.0139) | 0.0001 | named, and outside |
| 1 | 1-4 | 0.1501 (0.1098 to 0.1878) | Clusters | -0.0283 (-0.0432 to -0.0117) | 0.0001 | named, and outside |
| 1 | 2-3 | 0.0810 (0.0327 to 0.1058) | Cluster tree | 0.0175 (-0.0007 to 0.0353) | 0.0001 | named, and outside |
| 1 | 3-4 | -0.0065 (-0.0158 to 0.0234) | nobody | -0.0163 (-0.0262 to -0.0040) | 0.9433 | not named, inside |
| 1 | 1-5 | 0.1577 (0.1186 to 0.1968) | Clusters | -0.0140 (-0.0292 to 0.0027) | 0.0001 | named, and outside |
| 1 | 3-5 | 0.0011 (-0.0170 to 0.0421) | nobody | -0.0020 (-0.0177 to 0.0157) | 0.3448 | not named, inside |
| 1 | 2-5 | 0.0821 (0.0522 to 0.1109) | Cluster tree | 0.0155 (0.0024 to 0.0306) | 0.0001 | named, and outside |
| 1 | 4-5 | 0.0076 (-0.0112 to 0.0303) | nobody | 0.0143 (0.0023 to 0.0262) | 0.8684 | not named, inside |
| 1 | 1-3 | 0.1567 (0.1009 to 0.1884) | Clusters | -0.0121 (-0.0318 to 0.0073) | 0.0001 | named, and outside |
| 1 | 2-4 | 0.0745 (0.0418 to 0.1028) | Cluster tree | 0.0012 (-0.0115 to 0.0161) | 0.0001 | named, and outside |
| 2 | 1-2 | -0.0069 (-0.0418 to 0.0562) | nobody | -0.0128 (-0.0358 to 0.0112) | 0.6985 | not named, inside |
| 2 | 1-4 | 0.0414 (0.0050 to 0.0995) | Clusters | -0.0095 (-0.0339 to 0.0171) | 0.0002 | named, and outside |
| 2 | 2-3 | 0.0516 (-0.0136 to 0.0822) | nobody | 0.0096 (-0.0172 to 0.0361) | 0.0005 | not named, outside |
| 2 | 3-4 | -0.0033 (-0.0224 to 0.0414) | nobody | -0.0063 (-0.0228 to 0.0117) | 0.6475 | not named, inside |
| 2 | 1-5 | 0.0870 (0.0517 to 0.1387) | Clusters | -0.0011 (-0.0247 to 0.0247) | 0.0001 | named, and outside |
| 2 | 3-5 | 0.0423 (0.0105 to 0.0933) | Tree leaves | 0.0021 (-0.0219 to 0.0288) | 0.0026 | named, and outside |
| 2 | 2-5 | 0.0939 (0.0497 to 0.1254) | Cluster tree | 0.0117 (-0.0091 to 0.0335) | 0.0001 | named, and outside |
| 2 | 4-5 | 0.0456 (0.0119 to 0.0695) | Tree nodes | 0.0084 (-0.0124 to 0.0299) | 0.0004 | named, and outside |
| 2 | 1-3 | 0.0447 (-0.0115 to 0.0957) | nobody | -0.0032 (-0.0324 to 0.0266) | 0.0012 | not named, outside |
| 2 | 2-4 | 0.0483 (0.0059 to 0.0887) | Cluster tree | 0.0033 (-0.0185 to 0.0264) | 0.0002 | named, and outside |

**Every pair, paper's score, 2,000 shuffled tries.** *Half width* is half the length of the interval. The column after it divides it by 1.96 times the spread of the leads. Above 1 the interval is wider than the leads scatter. *Other streams* are the second writer's own random numbers.

| Pool | Pair | Names the first | Names the second | Mean lead | Mean half width | Half width / (1.96 x spread) | Winners | Winners, other streams | Winners, simpler score | Simpler score, other streams |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1-2 | 0 | 1,979 | -0.0372 | 0.0173 | 1.32 | 1,979 | 1,977 | 473 | 467 |
| 0 | 1-4 | 0 | 1,832 | -0.0376 | 0.0175 | 1.38 | 1,832 | 1,812 | 124 | 111 |
| 0 | 2-3 | 491 | 0 | 0.0198 | 0.0196 | 1.34 | 491 | 492 | 62 | 80 |
| 0 | 3-4 | 0 | 887 | -0.0202 | 0.0119 | 1.37 | 887 | 860 | 274 | 256 |
| 0 | 1-5 | 0 | 41 | -0.0188 | 0.0188 | 1.45 | 41 | 42 | 0 | 0 |
| 0 | 3-5 | 13 | 0 | -0.0013 | 0.0187 | 1.41 | 13 | 8 | 3 | 1 |
| 0 | 2-5 | 1,745 | 0 | 0.0185 | 0.0162 | 1.42 | 1,745 | 1,771 | 366 | 368 |
| 0 | 4-5 | 1,620 | 0 | 0.0188 | 0.0133 | 1.51 | 1,620 | 1,641 | 266 | 300 |
| 0 | 1-3 | 0 | 209 | -0.0175 | 0.0213 | 1.35 | 209 | 190 | 0 | 0 |
| 0 | 2-4 | 14 | 0 | -0.0004 | 0.0149 | 1.35 | 14 | 14 | 4 | 1 |
| 0 | 6-7 | 0 | 0 | 0.0004 | 0.0221 | 1.38 | 0 | 1 | 0 | 0 |
| 0 | 1-twin | 0 | 2 | 0.0001 | 0.0223 | 1.37 | 2 | 0 | 1 | 0 |
| 0 | 2-twin | 0 | 0 | -0.0001 | 0.0184 | 1.35 | 0 | 0 | 0 | 0 |
| 0 | 3-twin | 0 | 0 | 0.0003 | 0.0221 | 1.39 | 0 | 0 | 0 | 0 |
| 0 | 4-twin | 0 | 1 | 0.0000 | 0.0112 | 1.42 | 1 | 1 | 1 | 2 |
| 0 | 5-twin | 0 | 2 | -0.0001 | 0.0148 | 1.58 | 2 | 0 | 0 | 0 |
| 1 | 1-2 | 0 | 857 | -0.0297 | 0.0205 | 1.40 | 857 | 843 | 4 | 3 |
| 1 | 1-4 | 0 | 175 | -0.0285 | 0.0226 | 1.44 | 175 | 163 | 0 | 0 |
| 1 | 2-3 | 64 | 0 | 0.0176 | 0.0249 | 1.41 | 64 | 49 | 2 | 6 |
| 1 | 3-4 | 0 | 11 | -0.0163 | 0.0162 | 1.46 | 11 | 12 | 0 | 0 |
| 1 | 1-5 | 1 | 0 | -0.0142 | 0.0219 | 1.41 | 1 | 1 | 0 | 3 |
| 1 | 3-5 | 12 | 0 | -0.0021 | 0.0230 | 1.42 | 12 | 18 | 1 | 4 |
| 1 | 2-5 | 907 | 0 | 0.0155 | 0.0197 | 1.43 | 907 | 865 | 52 | 59 |
| 1 | 4-5 | 475 | 0 | 0.0143 | 0.0170 | 1.39 | 475 | 459 | 10 | 8 |
| 1 | 1-3 | 0 | 11 | -0.0121 | 0.0268 | 1.40 | 11 | 7 | 0 | 1 |
| 1 | 2-4 | 11 | 0 | 0.0012 | 0.0199 | 1.40 | 11 | 16 | 2 | 4 |
| 1 | 6-7 | 0 | 0 | 0.0003 | 0.0292 | 1.38 | 0 | 0 | 0 | 0 |
| 1 | 1-twin | 0 | 0 | 0.0002 | 0.0288 | 1.36 | 0 | 0 | 0 | 0 |
| 1 | 2-twin | 0 | 0 | 0.0001 | 0.0238 | 1.42 | 0 | 2 | 0 | 1 |
| 1 | 3-twin | 1 | 0 | 0.0002 | 0.0283 | 1.37 | 1 | 0 | 1 | 1 |
| 1 | 4-twin | 1 | 0 | 0.0000 | 0.0163 | 1.40 | 1 | 2 | 1 | 0 |
| 1 | 5-twin | 0 | 0 | 0.0001 | 0.0178 | 1.41 | 0 | 6 | 0 | 1 |
| 2 | 1-2 | 0 | 0 | -0.0128 | 0.0323 | 1.35 | 0 | 0 | 40 | 36 |
| 2 | 1-4 | 5 | 0 | -0.0096 | 0.0343 | 1.33 | 5 | 6 | 108 | 91 |
| 2 | 2-3 | 0 | 1 | 0.0095 | 0.0353 | 1.34 | 1 | 0 | 11 | 9 |
| 2 | 3-4 | 20 | 0 | -0.0063 | 0.0245 | 1.42 | 20 | 25 | 349 | 341 |
| 2 | 1-5 | 85 | 0 | -0.0013 | 0.0339 | 1.37 | 85 | 78 | 443 | 428 |
| 2 | 3-5 | 157 | 0 | 0.0020 | 0.0341 | 1.31 | 157 | 142 | 357 | 339 |
| 2 | 2-5 | 171 | 0 | 0.0116 | 0.0284 | 1.35 | 171 | 185 | 34 | 36 |
| 2 | 4-5 | 28 | 0 | 0.0084 | 0.0272 | 1.30 | 28 | 30 | 4 | 3 |
| 2 | 1-3 | 0 | 0 | -0.0033 | 0.0393 | 1.32 | 0 | 0 | 0 | 0 |
| 2 | 2-4 | 7 | 0 | 0.0032 | 0.0291 | 1.30 | 7 | 9 | 5 | 5 |
| 2 | 6-7 | 1 | 1 | 0.0004 | 0.0428 | 1.39 | 2 | 0 | 0 | 0 |
| 2 | 1-twin | 0 | 0 | -0.0005 | 0.0407 | 1.33 | 0 | 0 | 0 | 0 |
| 2 | 2-twin | 0 | 0 | -0.0003 | 0.0334 | 1.30 | 0 | 0 | 0 | 0 |
| 2 | 3-twin | 0 | 0 | 0.0001 | 0.0402 | 1.32 | 0 | 0 | 0 | 1 |
| 2 | 4-twin | 0 | 0 | -0.0003 | 0.0286 | 1.29 | 0 | 1 | 0 | 0 |
| 2 | 5-twin | 0 | 0 | 0.0000 | 0.0257 | 1.35 | 0 | 1 | 0 | 0 |

**If a table has no interval, a reader takes the higher number.** *Share:* in how many of the 10,000 shuffles the maker with the higher chance level also has the higher score (50% for even makers). *Size of the lead:* the median and the 95th percentile. There were no ties. By this habit somebody is named in every shuffle, so no rate and no word comes from it.

| Pair | Pool 0: share | Size of the lead | Pool 1: share | Size of the lead | Pool 2: share | Size of the lead |
|---|---:|---:|---:|---:|---:|---:|
| 1-2 | 100.00% | 0.0375, 0.0480 | 99.96% | 0.0297, 0.0417 | 85.97% | 0.0135, 0.0320 |
| 1-4 | 100.00% | 0.0380, 0.0477 | 99.88% | 0.0287, 0.0410 | 77.47% | 0.0114, 0.0306 |
| 2-3 | 99.45% | 0.0200, 0.0319 | 97.07% | 0.0176, 0.0323 | 76.74% | 0.0115, 0.0321 |
| 3-4 | 99.99% | 0.0205, 0.0269 | 99.40% | 0.0167, 0.0250 | 77.37% | 0.0078, 0.0204 |
| 1-5 | 99.56% | 0.0193, 0.0295 | 95.14% | 0.0143, 0.0268 | 54.94% | 0.0086, 0.0247 |
| 3-5 | 60.17% | 0.0047, 0.0136 | 61.06% | 0.0060, 0.0170 | 55.11% | 0.0086, 0.0255 |
| 2-5 | 99.90% | 0.0182, 0.0282 | 98.98% | 0.0152, 0.0280 | 86.38% | 0.0118, 0.0302 |
| 4-5 | 99.99% | 0.0188, 0.0258 | 99.03% | 0.0143, 0.0243 | 78.74% | 0.0094, 0.0261 |
| 1-3 | 98.47% | 0.0174, 0.0305 | 89.12% | 0.0124, 0.0285 | 58.59% | 0.0103, 0.0299 |
| 2-4 | 54.51% | 0.0037, 0.0109 | 54.72% | 0.0046, 0.0144 | 61.05% | 0.0078, 0.0235 |
| 6-7 | 51.07% | 0.0055, 0.0158 | 51.03% | 0.0070, 0.0211 | 50.85% | 0.0106, 0.0315 |

## 10. Files, data and cost

- `run.py` and `results.json` (d48e234d, 68f19891), `second.py` and `second.json` (7714f279, 04d23eda), and `tests/test_d81_false_winners_on_digits.py`. The head of each program says how to run it. The part `write` puts the counts into the results file.
- `after.py` and `after.json` (d3a5f133): the look at the shift and the other starts of the clusters. The program stops if the study's own counts do not come back. They came back.
- **Data:** only `load_digits` of the installed scikit-learn 1.9.0. Its description file calls it a copy of the test set of the UCI hand-written digits and states no licence. No image is in the repository.
- **Settings:** Python 3.12.1, numpy 2.4.6, scipy 1.18.0, one laptop with an arm64 processor.
- **Cost:** 0 SU, no download, no paid call. All parts of both programs, with the second set of random numbers, took about 70 seconds on four laptop processes when they were run again for this report (without the last step, which writes the files). The program `after.py` took about 50 seconds.

## 11. Repairs after the critic, 2026-12-31

One critic, a language model of the same family as the writer, read this report and wrote a program of their own from the plan's text. It gave the same winner in all 192,000 tries, both scores together. That program is not in the repository, so this rests on the critic's word. They found no wrong count. Each point was checked before it was taken over. None was rejected, and two were taken over with a change.

| What the critic said | What was done |
|---|---|
| The paper says "where we checked it" in several places, and that is no longer true with the digits | Right. Six places and one more sentence of the paper changed (section 8) |
| "What moves the rate was not found" is too bare, because D78 and D79 had tested one reason and it can be tested here | Right. Tested again with our own program: 7, 7 and 0 pairs above 5%, a held shift of at most 0.0012, and 13, 107 and 1,057 winners for three single counts, as the critic had. The plan's sentence stays, with the words "by the planned check". One change: the critic gave 0.92, 0.92 and 0.90 for the rank correlation and used the mean lead of the tries. With the plan's own measure, the difference in chance level, it is 0.89, 0.92 and 0.92, and these are printed (section 4) |
| "False" needs its meaning, because the two scores can truly differ | Right. Added in section 1 |
| The simpler score fails on two pools, and the report hid that | Right. Added in the opening and twice in section 2 |
| How the three classifiers were picked is missing | Right. Added in section 1, with the planner's one look at the failures |
| The interval of a rate covers the shuffles only, and one start of the clusters was used | Right. The sentence is in section 1, the other starts are in section 8 |
| Limit 1 did not say that our bar was missed, and one line named two pools before the third | Right. Both changed |
| At or below 5% was close to being read as fair | Right. Added in section 2 |
| Size of the pool may explain a part | Taken over in words only. The critic's one try has no second count, so its numbers are not printed (section 8) |

**A last reader, on the same day** (also a language model of the same family), had read this report, wrote the study once more from the plan and got the same lists and the same winner in the first 400 tries of each pool for all ten pairs, 12,000 of 12,000 (paper's score; this program is not in the repository). No number of this report changed. Two passages did: the pool with the fewest failures was the fewest of five classifiers and not of six (section 1), and the passage of the paper ended with "too many false winners are not shown there", which could be read in two wrong ways (section 8). In Section 6 of the paper, a cut made to win space for this study had lost the words "at 60%" from a sentence on D77's pools and made it false. The words are back.

**Printed words that changed after the critic:** the reason in section 4, limit 1 and the section on the paper. **Printed numbers that changed:** none. New are the numbers of `after.json` and the three summary rows of the simpler score.

**Code audit r58, 2027-01-01** (`results/h21/code-audit-20270101-r58.md`): both programs were run again in full and gave the same files byte for byte. Words changed in limit 3 and in sections 1, 4 and 7. Numbers new in print: the second way to take the shift out and the sums over the eight pairs (section 4). The count of tests was old. The word stays.
