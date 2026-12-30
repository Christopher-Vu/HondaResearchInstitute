# D78: what the paper's own comparison costs, and what its tests could have found (report)

**Two programs counted this, and they agree by the plan's rule.** Post hoc, made-up data and stored totals only. A program made every failure and every group here, and it opened no drive of H28, H29, UniAD or the test pools. No number below is a measurement on a real pool, and no locked word changes. First written 2026-12-30 at 13:54 PST, repaired by the second writer on the same day at 15:11 PST.

The plan is `docs/research/experiments/d78-captions-against-a-tree/protocol.md` (aa314dbe, repaired by a critic in f014474e). After it came the program and its tests (6e8d62a1), the counts (6c76a1ba), one false mark (64e7f5dd, section 9), the second program (798396ef), its counts (a66c1452) and the comparison (c0b0a526, section 8). Numbers are those of the first program. Where the second one differs in a way that matters, it stands beside them.

## Answer

**1. What does a clean answer cost if captions meet a tree?** With ten failure types and the **same mean score** for both rows it takes **about 400 failing pairs against the kind of list that the paper prints for behaviour** (nested groups). **Against a tree that is cut once it takes 560 to 800.** The two programs differ there, because 560 pairs lie on the bar: 3,198 (one traffic seed) and 3,184 (six) of 4,000 tries are clean, where 3,200 are asked. For comparison, D77 has 320 for two caption rows and 560 for two one-cut trees.

**2. What could tests of the study's own sizes have found?** On made-up pools with the printed totals of the six tests the rule finds a true lead of 0.05 in 50% to 80% of tries. This looks better than it is. **At the same score, where nobody truly leads, the rule still names the captions in 20% to 42% of tries, and 2.5% are due.** So the word is `not fair` on all six. A true lead of 0.05 is found only 1.9 to 2.6 times as often as a lead that is not there.

**But this hangs on how behaviour's list is made.** Against a tree that is cut once, the rule names the captions at the same score in 1% to 8% of tries, and it finds a lead of 0.05 in 26% to 80%. This changes a headline word on every pool. The made-up nested list is also unlike the real one (below), so `not fair` is a word about these made-up lists and not about the real tests.

**3. Does the rule name the captions if both rows know the same?** Yes, at every strength against the nested list. If both name the types of 60% of the pairs, it names the captions in 979 to 992 of 1,000 tries with 320 and 560 pairs (337 to 367 at the same score). The captions then score 0.055 more, although they know no more. Against one cut it is 502 to 577 (197 to 253 at the same score), with 0.015 more.

| Question | Words fixed in the plan |
|---|---|
| Price against the nested list, the paper's own comparison | **`between the two forms`**, N = 400, mark `nested list unlike H28's` |
| Price against one cut | **`at the line`**: N = 800 and `dearer than two one-cut trees` in the first program, N = 560 and `between the two forms` in the second. So neither word stands alone |
| The interval | `does not keep it at N`, both forms |
| Matched shuffle, a yes for the captions, same score | `fair enough` if behaviour knows nothing, `not fair` at 60%, both forms |
| Same knowledge at 60% (the headline) | `the form alone names the captions`, both forms |
| A true lead of 0.05 | `in between` on H28's five seeds, on seeds 27 to 29 and on SimLingo's test pool; `at the line` on seeds 30 and 31, H29 and UniAD (H29: `in between` in the second program) |
| Same score, six pools | `not fair` on all six |

**Four reasons for care. Each belongs in every sentence that uses the numbers.**

- **The made-up nested list is not like H28's.** In D74's way of counting, the rule names the captions against it 2.8 times as often as against behaviour's real list (602, 439 and 319 of 1,000 tries without knowledge, D74 has 139, 252 and 99; the second program has 561, 395 and 257, which is 2.5 times). The leads and intervals are as wide as the real ones (0.95 and 0.94 times on average), but the made-up list lies only 0.026, 0.018 and 0.032 above its chance level, where the real one lies 0.047, 0.042 and 0.057 above it. The one cut has the real values. Why the nested list falls short was not tested. So every number against the nested list is about this way of making lists.
- **On H28's drives D74's counts stand, and D78 disagrees with them.** D74 found a planted lead of 0.05 in 290, 205 and 192 of 1,000 tries on the real drives if both rows know much. By the limits here that is `misses it at least every second time` on all three pools. The made-up pools find it in 69%, 57% and 50%.
- **"Same score" is not "same knowledge".** Against the nested list, a tree that names 60% of the pairs has the same mean score as captions that name 25% to 27% (320 pairs and more; on the small pools of section 4 it is 25% or less). Against the one cut it is 50% to 52%.
- **The word at 0.05 hangs on what behaviour knows** on four of six pools in both programs, and on H29 in the first one only, where the count lies at the line. The strength for the word is a choice of the plan and not a measurement.

**Words.** A *pair* is one route with an unseen object and the same route without it. It *fails* if a drive with the object fails. A *type* is a kind of failure. A *row* is one compared method with its lists of groups, and a *lead* is the captions' score minus the tree's. The *rule* names the captions if the 95% interval of the lead lies above 0, and the tree if it lies below. The *strength* is the share of pairs whose drives name their type (0, 30% or 60%). *Same score* means that both rows have the same mean score over many pools, so the true lead is 0. In a single pool one of them can score more. *Same knowledge* means that both have the same strength and only the form of their lists differs. *One cut* is a tree cut into ten separate groups, and a *nested list* is the same tree cut into 2, 3, 5, 6 and more groups until ten are listed. A *clean answer* needs 800 of 1,000 tries in both of these: at the same score the whole interval lies within 0.03 of 0, and with a true lead of 0.05 it lies above 0. **N** is the smallest number of failing pairs that gives this there and at every larger size, at all three strengths.

## 1. The price

Only one of the six counts decides: the clean "no lead" at the same score if the tree names 60% of the pairs. At 160 pairs and more all others are 881 or higher. N in bold, 1,000 tries for each number.

| Pairs | 80 | 120 | 160 | 200 | 240 | 320 | 400 | 560 | 800 | 1,200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nested list, 1 seed | 198 | 437 | 592 | 692 | 723 | 786 | **817** | 856 | 875 | 901 |
| Nested list, 6 seeds | 402 | | 618 | 726 | | 783 | **821** | 844 | 889 | 899 |
| One cut, 1 seed | 171 | 354 | 471 | 548 | 611 | 688 | 755 | 778 | **855** | 895 |
| One cut, 6 seeds | 219 | | 459 | 564 | | 684 | 752 | 787 | **848** | 890 |

The second program, in the same order: 231, 447, 604, 697, 723, 793, 797, 850, 881, 903; 431, 674, 723, 782, 820, 855, 883, 913; 172, 375, 453, 577, 618, 694, 730, 786, 861, 899; 193, 462, 548, 706, 752, 810, 843, 876. So it has N = 400 against the nested list as well (from six seeds; 560 with one), and **560 against one cut** (from six seeds; 800 with one).

An empty cell was not planned. N = 400 means "above 320, at most 400", and N = 560 "above 400, at most 560". In each program the moved counts give the same N (the true lead of the tries set to exactly 0 or 0.05).

**With 2,000 more tries** (first program only, all 3,000 together, exact 95% interval, no word):

| | Next smaller size | N |
|---|---|---|
| Nested list, 1 seed | 320 pairs: 78.5% (77.0% to 80.0%) | 400 pairs: 81.8% (80.3% to 83.1%) |
| Nested list, 6 seeds | 320 pairs: 79.9% (78.4% to 81.3%) | 400 pairs: 81.4% (79.9% to 82.7%) |
| One cut, 1 seed | 560 pairs: 80.4% (78.9% to 81.8%) | 800 pairs: 85.6% (84.3% to 86.9%) |
| One cut, 6 seeds | 560 pairs: 79.1% (77.6% to 80.6%) | 800 pairs: 84.8% (83.5% to 86.1%) |

- **Nothing shows that captions against one cut are dearer than two one-cut trees.** At 560 pairs D77 has 80.2% and 81.9% of 3,000 tries, and both programs of D78 together have 79.95% and 79.6% of 4,000. The first program's word came from two counts just below 800 (778 and 787), and the second has 786 and 810.
- **The word against the nested list does not hang on the bar.** With 320 or 560 in place of 400 it would be the same.
- **Each strength alone:** against the nested list 160 pairs if behaviour names nothing or 30%, and 400 at 60%. Against one cut 80, 120 (six seeds 160) and 800.
- **With the same knowledge there is no clean "no lead" at any size** if both name 60%: at most 724 of 1,000 tries against one cut and at most 40 against the nested list (1,200 pairs). The true lead is then 0.015 and 0.055. The second lies outside the 0.03 of a clean answer, so a clean "no lead" would be wrong there. If both name 30%, 800 tries are reached from 160 pairs on against one cut and never against the nested list (at most 635).
- **0.055 is more than the 0.05 that a clean answer has to find.** Against this nested list, a lead of 0.05 needs captions that name 57% of the pairs, fewer than the tree's 60%.
- D76's other readings (first program only): if the interval only has to be short enough, 80 pairs are enough (the smallest size run), and so they are for the matched shuffle to find 0.05. No size up to 1,200 is enough with an interval as wide as the leads really scatter.

## 2. The interval and the matched shuffle

**The interval holds the true lead far too seldom.** Of 1,000 tries 950 are promised, and the plan asks for 930 in each of six counts (two leads, three strengths). At N the lowest counts are 438 (one seed) and 418 (six) against the nested list, and 439 and 394 against one cut. At the same score and 60% they are 438 and 418, and 463 and 470. No size reaches 930. The best lowest count is 676 against the nested list and 823 against one cut, both at 80 pairs, and it falls with more pairs. The second program has 413 and 429 against the nested list at N, and 413 and 398 against one cut at 800.

**Against the nested list the interval leans to the captions.** At the same score the rule names the captions more often than the tree in all 18 cells that were read, and in 17 of 18 in the second program (337 against 198 of 1,000 at 60%, 320 pairs and one seed). The middle of the interval lies above the lead there, by 0.012 at 80 pairs and by 0.0005 at 1,200 (one seed, 60%). Against one cut two of 18 cells lean (three in the second program), and the gap is 0.0022 or less at every size in both. A lean comes from the rule and says nothing about what a row knows.

**The matched shuffle's yes for the captions at the same score,** in 1,000 tries, 50 are due. The three numbers are for a tree that names nothing, 30% and 60%.

| | 320 pairs | N | 560 pairs |
|---|---|---|---|
| Nested list, 1 seed | 22, 114, 340 | 19, 182, 387 | 47\*, 309, 417 |
| Nested list, 6 seeds | 41\*, 217, 401 | 28, 334, 395 | 62\*, 407, 478 |
| One cut, 1 seed | 38, 262, 376 | 63\*, 385, 434 | 42, 339, 411 |
| One cut, 6 seeds | 57, 277, 388 | 63\*, 364, 449 | 58\*, 369, 431 |

The first number of each cell is `fair enough`. All others are `not fair`, but for the 114, which lies at the limit (`in between`; the second program has 127 and `not fair`). **It says yes for the tree as well,** and the words do not cover that. Against the nested list this happens in 39 to 313 tries if the tree names nothing (most with one seed and 320 pairs), in 316 to 433 at 30% and in 394 to 460 at 60%. For the one cut it is 43 to 64, 291 to 362 and 389 to 431.

With the same knowledge at 60% the shuffle says yes for the captions in 991 to 998 tries against the nested list, and in 691 to 758 against one cut. *A star marks a cell with a small fault, explained in section 8.*

## 3. Same knowledge: how often the rule names the captions

Captions / tree named in 1,000 tries. The share at the same score stands beside it, because the rule names somebody there too. Only the difference can come from the form of the lists.

| Tree, strength | 320 pairs, 1 seed | 560 pairs, 1 seed | 320 pairs, 6 seeds | 560 pairs, 6 seeds | True lead | Word |
|---|---|---|---|---|---:|---|
| **Nested, 60%** | **979 / 0** (same score 337 / 198) | **990 / 0** (360 / 270) | **990 / 0** (349 / 217) | **992 / 0** (367 / 251) | 0.055 | `the form alone names the captions` |
| Nested, 30% | 891 / 0 (279 / 33) | 945 / 0 (290 / 90) | 896 / 0 (249 / 55) | 935 / 1 (280 / 133) | 0.022 | the same |
| Nested, 0 | 446 / 0 (228 / 0) | 252 / 0 (216 / 0) | 320 / 0 (195 / 0) | 64 / 0 (70 / 0) | 0.003 to -0.001 | the same |
| **One cut, 60%** | **508 / 37** (198 / 177) | **577 / 43** (248 / 238) | **502 / 20** (197 / 189) | **572 / 40** (253 / 227) | 0.015 | the same |
| One cut, 30% | 190 / 15 (65 / 43) | 276 / 17 (101 / 86) | 219 / 17 (70 / 73) | 288 / 21 (108 / 89) | 0.005 | the same |
| One cut, 0 | 0 / 0 (1 / 0) | 1 / 0 (0 / 1) | 0 / 1 (3 / 0) | 0 / 0 (0 / 0) | 0.000 to -0.001 | `not shown to be named too often` |

- **At strength 0 against the nested list the word says too much in one cell.** With 560 pairs and six seeds the captions are named 64 times with the same knowledge and 70 times at the same score, and their mean score is not above the tree's. So this cell gives no sign that the form names them. The second program has 59 and 79.
- If both rows group the very same names (first program only), the shares are higher in all cells at 30% and 60% (989 to 999 against the nested list and 615 to 701 against one cut at 60%), and the true leads stay the same.
- "The form" is all that makes the lists unlike: six lists or one, how alike they are, the sizes of the groups, and separate or nested groups. D78 does not take these apart.

## 4. Tests of the study's own sizes

Each line is a made-up pool with the printed totals of one test, the made-up nested list (which is unlike H28's, section 5), and 2,000 tries for each number. **None of these shares is the power of the real test.** The strength is the one that the plan fixed for the word.

| Pool (types, pairs), strength | Same score: captions, tree named | True lead 0.03 | **0.05** | 0.08 | 0.12 | Same knowledge: captions named, true lead | Word at 0.05 |
|---|---|---:|---:|---:|---:|---|---|
| H28, five seeds (7, 40), 60% | 26.4%, 1.1% | 54.0% | **68.9%** | 86.0% | 97.0% | 86.8%, 0.083 | `in between` |
| H28, seeds 27 to 29 (5, 27), 60% | 23.9%, 1.6% | 46.1% | **56.6%** | 73.8% | 88.2% | 77.8%, 0.091 | `in between` |
| H28, seeds 30 and 31 (5, 33), 60% | 19.9%, 1.9% | 36.5% | **50.3%** | 65.0% | 83.9% | 69.0%, 0.084 | `at the line` |
| H29 (5, 16), 0 | 30.8%, 2.2% | 60.4% | **79.7%** | 93.0% | 98.8% | 46.8%, 0.020 | `at the line` |
| SimLingo's test pool (7, 32), 60% | 28.3%, 2.0% | 53.5% | **66.7%** | 84.9% | 96.5% | 81.2%, 0.074 | `in between` |
| UniAD (2, 10), 0 | 42.2%, 2.7% | 60.8% | **79.3%** | not reachable | not reachable | 37.6%, 0.008 | `at the line` |

- **Same score: `not fair` on all six pools,** by the line for any row and by the line for the captions alone. The mark `the interval leans` stands on all six. In the second program the captions are named in 28.3%, 22.8%, 20.1%, 31.1%, 27.6% and 41.3%, with the same words and the same mark. The middle of the interval lies 0.005 (UniAD) to 0.018 (seeds 30 and 31) above the lead.
- **Same knowledge: `the form alone names the captions` on all six pools.** On UniAD this word says too much: the share (37.6%) lies below the one at the same score (42.2%), so nothing there can be laid at the form's door.
- **The smallest lead that the rule finds:** 0.08 on H28's five seeds, on H29 and on SimLingo's test pool; 0.12 on seeds 27 to 29 and on 30 and 31; none on UniAD, where captions that name all pairs do not lead by 0.08.
- **How many times as often** the captions are named with a true lead of 0.05 as at the same score: 2.6, 2.4, 2.5, 2.6, 2.4 and 1.9, in the table's order. This compares two made-up worlds and is not the chance that a printed lead is real.
- **The wrong row** is hardly ever the tree: with a true lead of 0.03 the rule names it in at most 16 of 2,000 tries (0.8%, seeds 30 and 31). **The other way round it errs more.** On seeds 30 and 31 with a tree that truly leads by 0.05, the rule names the captions in 9.3% of tries and the tree in 23.6%. On the other five pools the nested tree cannot lead by 0.05, even if it names all pairs and the captions none.
- **At strength 0 "same score" does not mean that behaviour knows nothing.** Captions that name nothing already score more than such a nested list, so the tree had to be raised. On H29's pool it names 73% of the pairs there and on UniAD's 64%.
- On UniAD's pool the matched shuffle can be read in 504 of 2,000 tries (all or nearly all on the other five).

**The same at all three strengths** (0 / 30% / 60%). Bold is the strength of the word.

| Pool | Same score, captions named | True lead of 0.05 found | Words at 0.05 |
|---|---|---|---|
| H28, five seeds | 23% / 24% / **26%** | 93% / 80% / **69%** | `finds it` / `at the line` / **`in between`** |
| H28, seeds 27 to 29 | 17% / 19% / **24%** | 70% / 62% / **57%** | `in between` at all three |
| H28, seeds 30 and 31 | 9% / 9% / **20%** | 58% / 51% / **50%** | `in between` / `at the line` / **`at the line`** |
| H29 | **31%** / 31% / 30% | **80%** / 69% / 64% | **`at the line`** / `in between` / `in between` |
| SimLingo's test pool | 25% / 24% / **28%** | 92% / 79% / **67%** | `finds it` / `at the line` / **`in between`** |
| UniAD | **42%** / 41% / 44% | **79%** / 76% / 75% | **`at the line`** / `in between` / `in between` |

The same-score word is `not fair` in all 18 cells.

**How many times too large a found lead is.** 1.29 means 29% too large. The exaggeration is the mean lead of the tries that name the captions, divided by the true lead (standard error in brackets), then the mean excess in points of score.

| Pool, strength of the word | True lead 0.03 | **0.05** | 0.08 | 0.12 |
|---|---|---|---|---|
| H28, five seeds | 1.67 (0.02), 0.020 | **1.29 (0.01), 0.015** | 1.10, 0.008 | 1.02, 0.002 |
| H28, seeds 27 to 29 | 1.93 (0.02), 0.028 | **1.50 (0.02), 0.025** | 1.23, 0.018 | 1.08, 0.010 |
| H28, seeds 30 and 31 | 2.36 (0.03), 0.041 | **1.67 (0.02), 0.034** | 1.33, 0.027 | 1.13, 0.016 |
| H29 | 1.28 (0.01), 0.008 | **1.11 (0.01), 0.006** | 1.04, 0.003 | 1.01, 0.001 |
| SimLingo's test pool | 1.71 (0.02), 0.021 | **1.34 (0.01), 0.017** | 1.12, 0.009 | 1.02, 0.003 |
| UniAD | 1.25 (0.01), 0.008 | **1.10 (0.01), 0.005** | not reachable | not reachable |

The second program has 1.32, 1.56, 1.65, 1.12, 1.33 and 1.11 at a lead of 0.05. No printed lead may be corrected with these numbers.

**The lines that turn a choice round** (the second program has the same shares within 2.1 points).

| Line | Same score, captions named | 0.05 found | Changes a headline word? |
|---|---|---|---|
| One cut in place of the nested list, in the table's order | 8.0%, 5.7%, 5.5%, 1.2%, 7.7%, 1.6% | 47%, 30%, 26%, 60%, 46%, 80% | **Yes, on all six** |
| H29, pairs dealt evenly | 32.9% | 79.0% | No |
| SimLingo's test pool, pairs dealt evenly | 30.1% | 69.0% | No |
| UniAD, 4 and 4 pairs | 44.5% | 77.6% | Yes, 0.05 reads `in between` |

**The nested list is what changes most.** Against one cut a lead of 0.05 is `misses it at least every second time` on H28's three pools and SimLingo's (47.0% on H28's five seeds, where the second program has 48.0% and `at the line`), and the same-score word is `fair enough` on H29's and UniAD's pools, `in between` on seeds 27 to 29 and on 30 and 31, and `not fair` on H28's five seeds and SimLingo's test pool.

## 5. Is the made-up scatter right?

| Mark | Result |
|---|---|
| `nested list unlike H28's` | **Yes.** Spread and half width fit (made-up over real 0.94, 0.86, 1.05 and 0.90, 0.81, 1.10). The captions are named 2.78 times as often as in D74 (2.48 in the second program), where 0.5 to 2 is allowed |
| `unlike the printed interval` | On seeds 27 to 29: the printed half width is 0.091, the middle 95% here run from 0.040 to 0.081. The other five fit |
| `false winners unlike the real drives'` (strength 0, same knowledge) | On H28's five seeds (49% here, 20 of 200 on the real drives) and on seeds 27 to 29 (30%, 17 of 200). Not on seeds 30 and 31 (17%, 32 of 200) and not on H29 (**47% here, 96 of 200 on its real drives**) |

The lift (score minus the mean of matched deals) at D77's links, on P5, P3 and P2: one cut 0.066, 0.059, 0.078 (stored 0.066, 0.060, 0.076), nested list 0.026, 0.018, 0.032 (stored 0.047, 0.042, 0.057). The mean leads in D74's way are 0.024, 0.025 and 0.022 (stored 0.018, 0.026, 0.015).

## 6. The guesses beside the results

| Guess, made before any count | Chance given | Result |
|---|---:|---|
| Price against one cut `between`; `dearer` | 85%; 14% | open, `at the line`: `dearer` in the first program, `between` in the second |
| That N is 400 | 60% | no, 800 and 560 |
| Price against the nested list `between`; `dearer` | 55%; 43% | yes; no |
| The nested list is at least as dear as the one cut | 80% | **no**, 400 against 800 (400 against 560 in the second program) |
| The interval keeps its promise at N | 4% | no |
| Matched shuffle `not fair` at 60%, 320 pairs, same score | 90% | yes |
| `the form alone names the captions` at 60%: one cut; nested | 85%; 92% | yes; yes |
| `not shown to be named too often` at 0 against one cut | 75% | yes |
| The form alone names the captions on at least three of six pools | 70% | yes, on six |
| 0.05: `misses it` on at least four pools; on H29 | 75%; 60% | **no**, on none; no |
| 0.12: `finds it` on at least three pools | 60% | yes, on five |
| Same score `fair enough` on at least four pools | 60% | **no**, on none |
| Wrong row in more than 2.5% of tries at 0.03, any pool | 25% | no, at most 0.8% |
| Exaggeration at 0.05 of 1.3 or more on at least four pools | 75% | open: on three in the first program (a fourth has 1.29), on four in the second (1.32) |
| A pool `unlike the printed interval`; nested list `unlike H28's` | 50%; 45% | yes, one; yes |
| Critic: `hangs on what behaviour knows` on at least three pools | 75% | yes, on five (four in the second program) |
| Critic: `false winners unlike` on H29; on one of H28's pools | 60%; 35% | no; yes, on two |
| Critic: `the interval leans` (nested, 60%, 320 pairs, one seed) | 35% | yes |
| Critic: same-score word worse for the captions alone on a pool | 40% | no, both lines read `not fair` |

Three of the misses point one way (0.05 on four pools, 0.05 on H29, the same score): the rule names the captions against the nested list more easily than the writer thought.

## 7. Which sentences of the mock paper change

The main session decides. The lines are those of `docs/mock-paper/neurips/main.tex` at fdcea5dd. By the plan every sentence says that the pools are made up, a mark stands in every sentence that uses its pool, and a line that changes a headline word is named in the same sentence. So a sentence with a share against the nested list needs two additions: this list is unlike the real one, and with the tree cut once the share is another. Page 9 is full, so its additions are as short as these rules allow.

**Body**

| Where | Now | Proposed |
|---|---|---|
| Section 6, line 1217 | "[...] and 560 with both like behaviour's tree; captions against a tree was not run." | "[...] and 560 with both like behaviour's tree. Captions against our made-up nested behaviour list take about 400, and against that tree cut once 560 to 800. But this nested list is unlike the real one: without a signal it gives captions 2.5 to 2.8 times as many wins." |
| Section 6, right after it, new | | "If both name 60\% of the pairs' types, the rule still names captions over this list in 98\% to 99\% of tries with 320 or 560 pairs (31\% to 37\% if both score the same on average), and over the tree cut once in 50\% to 59\% (19\% to 25\%)." |
| Section 6, line 1226 | "[...] and 520 at 560 (trees), where 950 are promised." | "[...], 520 at 560 (trees) and 413 to 438 at 400 (captions against our nested list), where 950 are promised." |
| Section 6, line 1218, "At 30\% or none, 160 are enough." | | Stays true: 160 is also the largest price for captions against either tree, in both programs |
| Section 4.1, after the sentence on SimLingo's +0.038 (line 708) | | "On made-up pools with the totals of SimLingo's test pool and of UniAD (post hoc) our rule names captions in 28\% and 42\% of tries though both rows score the same on average, where 2.5\% are due, but in 8\% and 2\% if behaviour's tree is cut once, and our made-up nested list is unlike the real one. So these two leads may be weaker evidence than their intervals say." **If page 9 leaves room for one new sentence in the body, this is the one I would keep** |
| Section 4.1, H29 (lines 747 to 751) | "By Finding~1 that word says little [...]" | Stays. The 96 of 200 on H29's real drives come first, and the made-up pool gives the like share (47\%) |
| Section 4.1, H28 (line 745) | "``not shown'', which is not evidence of no lead" | Stays. D74's real counts support it, and D78 adds only a share |
| Finding 2, Section 4.2 (line 819) | "Even there a part of the lead can come from the list rule, which changes with the signal." | Add, if there is room: "On made-up pools with the totals of our six tests (post hoc) the rule names captions over a nested behaviour list, one unlike the real one, in 38\% to 87\% of tries if both rows know equally much (20\% to 42\% if both score the same on average), and over a tree cut once in 2\% to 32\% (1\% to 8\%). So such a lead alone does not show that descriptions know more." |

The plan's words for `not fair` are "the yes is weak evidence at this size". The proposal for Section 4.1 says "may be weaker evidence", because the word turns to `fair enough` on UniAD's pool with the tree cut once.

**Appendix**

| Where | Now | Proposed |
|---|---|---|
| E.3, D76, line 1950 | "Captions against such a row was not run." | "On made-up pools with ten types, captions against such a row take 560 to 800 pairs, and about 400 against a nested list that is unlike the real one (D78, post hoc)." |
| E.3, D77, line 2023 | "Captions against a tree, this paper's own comparison, was not run, so its price is not known." | "D78 ran captions against a tree (below)." Then the tables of section 1 and section 4 with their marks |
| E.1, H28 | | "On these drives D74 found a planted lead of 0.05 in 290, 205 and 192 of 1{,}000 tries if both rows know much and in 946, 692 and 681 if behaviour knows nothing (all five seeds, 27 to 29, 30 and 31). Made-up pools with the same totals (D78) find it against our nested list, which is unlike the real one, in 69\%, 57\% and 50\% if behaviour names 60\% of the pairs, and in 47\%, 30\% and 26\% with the tree cut once. The first three disagree with D74, and D74's counts stand." |
| E.1, the exaggeration | | "If the rule finds a true lead of 0.05 on such made-up pools (our nested list, which is unlike the real one), the found lead is on average 1.3 times the true one with SimLingo's test totals, 1.3 to 1.7 times with those of H28's three pools, and 1.1 times with H29's and UniAD's. No printed lead is corrected by this." |
| G, "One blind model with small units" | | "On made-up pools with UniAD's totals (post hoc) the rule finds a true lead of 0.05 in 75\% to 79\% of tries, whatever behaviour knows, and names captions in 41\% to 44\% though both rows score the same on average. That holds against our nested list, which is unlike the real one; with behaviour's tree cut once the two shares are 80\% and 2\%. How leads scatter on UniAD's own drives is not known." |
| G, "Untested interval coverage" | "[...] and, on pools with five features of H28's drives, up to 1{,}600 [...]" | Add: "For captions against a tree on made-up pools no size up to 1{,}200 is safe either (at worst 394 to 439 of 1{,}000 tries at 400 pairs with our nested list and at 800 with one cut). With the totals of our six tests and the nested list, which is unlike the real one, the interval holds the true lead in 55\% to 78\% of tries at the same score and in 84\% to 97\% with a lead of 0.05 (D78)." |

The plan wants the exaggeration beside each printed lead. The body has no room for it, so it is proposed for Appendix E.1. The two sentences for Section 6 stand in a paragraph that already says that its pools are made up.

No sentence about "not shown" may become "no lead", and none about a "yes" may become "no". D77's report says that captions against a tree "lies between the two if the rows scatter independently". The run gives 400 for the nested list and 560 to 800 for the one cut that D77 meant.

## 8. The second program, the checks, and one fault that is explained

**The second program was written by another agent from the plan alone and committed (798396ef) before that agent opened `run.py`, `results.json`, this report or the tests.** It has its own nested list, links, counts and words, and takes pools, rows, scorer and matched deals from D77's second program, which was written apart from D77's first one. It has its own random numbers, also for the draws of pairs in the interval. It counted all sizes, pools, strengths and turn-round lines, which is more than the plan asks: 477 cells, 455 of them reachable in both programs and none in one only.

| Compared | Result |
|---|---|
| 4,095 pairs of counts (named, clean, held, a yes of the shuffle) | In 10 the two exact 95% intervals do not overlap. By arithmetic for bell-shaped counts about 1 in 180 pairs does so by luck, which would be about 23 |
| 185 exaggerations | All within 4 common standard errors, the largest gap 3.5 (seeds 27 to 29, lead 0.03) |
| 225 words and marks | 214 are the same. 7 of the other 11 are `at the line` in one program (the price against one cut and six words of a true lead), one is a shuffle word at its limit (section 2), one is the mark `hangs on what behaviour knows` on H29, which follows from one of the seven, and two are leans on a one-cut line (seeds 30 and 31, H29). The six words: H28's five seeds at 0.03, and at 0.05 with one cut; seeds 30 and 31 at 0.08 with strength 0; H29 at 0.05, and at 0.03 with 30%; SimLingo's test pool at 0.03 |
| The mark from D74's way | Both programs: `nested list unlike H28's` |

**The ten counts:** eight are a yes of the matched shuffle, one is a held lead (690 and 752, one seed, 200 pairs, one cut, same knowledge at 60%), and one is a moved win of the tree (39 and 68, six seeds, 320 pairs, nested, 30%, same score). No price and no headline hangs on them. **Four gaps were counted again with new tries of both programs, and all four closed:**

- The shuffle's yes for the tree on H28's five seeds, where nobody knows anything (136 and 75 of 2,000, p = 0.00002): 323 and 305 of 6,000 new tries, where 300 are due.
- The shuffle's yes for the captions on seeds 27 to 29 with a lead of 0.03 (516 and 622 of 2,000, p = 0.0002): 1,169 and 1,126 of 4,000 new tries with the first program's links, and 1,262 and 1,250 with the second one's. The links differ a little (33.0% and 34.6% for the captions), because each program has its own planting pools.
- The exaggeration on seeds 27 to 29 (1.93 and 2.05 at 0.03, 1.50 and 1.56 at 0.05): 2.03 and 2.02, 1.52 and 1.53 in 4,000 new tries.
- D74's way (602, 439, 319 against 561, 395, 257): 602, 436, 313 against 592, 457, 285 on 600 new pools for each of H28's three. One number from 200 pools has a standard error of about 20 to 24, because the five intervals of a pool go together.

So nothing speaks for a difference between the programs that is more than luck. Both share the plan, D77's stored numbers and the idea of the pools, so a fault in these would be in both.

**The checks of the first program**

- **All five lines held before the counts.** (a) D77's cell with one seed and 320 pairs comes back exactly (1,000, 993, 812 and 1,000, 985, 708). (b) This program's own planting and counting gives D77's stored cells within luck: 30 counts, the largest difference is 1.9 standard errors, where 4 are allowed. (c) The joins give H28's three printed lists, and no list has a fault. (d) 160 leads and intervals equal those of H29's reader, largest difference 3e-16. (e) All nine pools have the printed totals. UniAD's and SimLingo's have 2.71 and 4.23 failing drives a pair (printed 2.70 and 4.22).
- **The fault: 12 same-score cells of question 1 have a mean lead more than 4 standard errors from 0,** where the plan asks for an explanation. All 12 are at strength 0, and the leads are 0.0004 to 0.0016 (none is `off goal`). The reason is the plan's grid of links. A score is taken at links 0, 10%, 20% and so on, and joined by straight lines. The curve is bent between 0 and 10%, so a link between them gives a slightly lower score than the line says. This was tested on 1,500 new pools for each cell: the bend foretells every one of the 12 leads (for example -0.00156 where -0.00163 was seen, and 0.00040 where 0.00057 was seen, at most about 2 standard errors apart). **No planned word hangs on these cells.** Their clean counts are 1,000 of 1,000, also if the lead is moved to exactly 0, and the word of the price comes from 60%. **The second program has the same 12 leads with the same signs** (for example -0.00154 for the -0.00163 and 0.00055 for the 0.00057), which fits a cause that lies in the plan's grid and not in a program.
- **All 563 cells that can be reached were counted again from the kept tries** by a short script that does not use the program. Named rows, clean and covered tries and exaggerations are all the same.
- **The program was broken on purpose,** one break at a time. The first writer reports about 200 breaks, after which all but three without an effect were noticed. The second writer then tried 75 others: 15 went unnoticed (13 of the first 50, then 2 of 25). They lay in the limits of the checks a to d, the turn of the captions' sizes in the planting pools, the middle 95% of half widths, the spread, wrong rows in the exaggeration, the leans, the ratio of named rows, the size at which the shuffle is read, a goal just above the captions' lowest score, and the order "captions/tree" in three tables. New tests notice all 15 (ca76128f). In `run.py` as it stands none of these spots was wrong.
- Tests: `tests/test_d78_captions_against_a_tree.py` (88) and `tests/test_d78_second_program.py` (7, both programs on the same made-up input and the stored counts). The whole suite at ca76128f: 2,434 pass, 9 are skipped and 1 fails as expected. It ran in two parallel parts in the sandbox, and `tests/test_savio_runtime.py` ran outside it, because it needs free ports and `/tmp`. The guard of the sealed key is clean.

## 9. Departures from the plan, and spots that it left open

1. **A false mark was repaired after the counts were seen.** For the mark `at the line` a count moves by its own square root. For 979 to 992 of 1,000 tries that gave more than 1,000 tries, and four cells got the mark by mistake (nested list, same knowledge, 60%). The repair keeps moved counts within the tries. The four marks went, and nothing else changed. The counts as first read are in 6c76a1ba.
2. **The run took 53 minutes and not about 34.** The forecast after the checks said 31, so nothing was dropped. But it timed the extra tries at two sizes, and eight were due: two sizes, two designs and two ways to list the tree. The counts of the plan themselves were done after about 34.
3. **The checks ran once before the program was committed,** in a folder that is deleted, to see that they work. They print D77's old cells and test pools and no count of D78. They ran again after the commit.
4. **A provisional report (f77cc595) came before the second program,** where the plan has it after. The second writer opened it only after 798396ef.
5. **Added, without a word:** the test of the bend and the second count from the kept tries. Both scripts are throwaway and not in the repository.
6. **The second program.** (a) Its comparison (c0b0a526) was written after the counts of both programs were known. Two spots in its words were repaired then: the same-score word now also looks at the counts as they are, and a count moved by its root stays within the tries. No count changed. (b) The new tries of section 8 were not planned. They only ask whether a gap is luck, and no word uses them. (c) Its run took 40 minutes on two processes. (d) The second writer changed this report in place. The provisional one took the price against one cut as 800, and its sentences for Section 4.1, Finding 2 and Appendix G named neither the mark of the nested list nor the one-cut line.
7. **Spots that the plan leaves open.** (a) For the price's mark, all counts just below 800 at the next smaller size are read as 800 together, and all just above it at N fall together. (b) If both designs give N, both get extra tries, and the coverage takes the lowest count of the two. (c) A size that one design does not have is not read for it. (d) The mark for a turn-round line compares the plain words at 0.05 and at the same score. (e) The interval of the ratio of named rows is the exact one, and with nobody named nothing leans. (f) The standard error of a mean lead joins that of the tries and that of the planting pools at the two links, both read from the same planting pools.
8. **The commits were written again before they were published** (2026-12-30, after the second program). The first plan held one sentence about a number that this study does not publish (row 2 of the critic's table). That sentence is replaced by a note in the first commit, and the names of the commits in the plan, the programs and this report follow. Nothing else in the plan, the programs or the counts changed. The two fingerprints of `run.py` in `results.json` (4deba160... for the whole file) are those of the program that made the counts, with the old commit names in its first lines and in one list, so they do not fit the file here. The old commits are kept outside the public repository.

## 10. What this does not show

- **How leads scatter on UniAD, H29's drives and SimLingo's test pool is not known.** Their made-up pools borrow lists, type sizes and part of the failures from H28. So the shares hold "for a made-up pool with these totals" and are never the power of the real test. The type sizes come from H28's pools and say nothing about how H29's pairs split.
- **Nothing about a true lead on a real pool,** and nothing about whether a printed lead is real.
- **The made-up nested list lies less far above its chance level than the real one** (section 5). Every number against it could be another one with lists that fit. The one-cut line shows how much hangs on the list. A nested list with the lift of H28's was not made, and it is the first thing to try if the paper needs a firmer number.
- **A true lead here is one between two methods:** new pools, texts and groups in every try. The interval draws pairs again and keeps the lists. That is one reason why it may hold the true lead too seldom, and D78 does not test the reason. Nor does it test why the interval leans.
- **What the rows of a real test knew is not known.** The strength is the largest choice of section 4.
- **Made-up nested lists can be shorter than ten groups,** where the real rule would go on cutting: in 598 of 2,000 tries on seeds 30 and 31, and in at most 59 on the other pools at the strength of the word.
- **"Knows as much" means the link.** A real row can know part of a type, or its roads. A pair is named as a whole or not at all, and two types can fall into one group by chance.
- **The joins come from three trees on drives that overlap.** Another tree would be listed in another way.
- **Copies.** Sizes above Fail2Drive's 65 pairs in its ten largest types are made of copied routes.
- **No cause.** D78 does not say why a price or a share is what it is.

## 11. Commands

```
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d78-captions-against-a-tree
python $D/run.py check FOLDER abcde    # can be split over two processes
python $D/run.py forecast FOLDER
python $D/run.py work FOLDER 0         # and 1, side by side
python $D/run.py write FOLDER          # results.json and all tables
python $D/run.py read                  # the tables from results.json
python $D/second.py check              # then run FOLDER, write FOLDER, read
python $D/second.py compare            # both programs beside each other
```

Run on 2026-12-30 on a laptop, two processes, 0 SU: the checks from 12:43 to 12:45 PST, the counts from 12:46 to 13:39, the second program from 14:00 to 14:41. `results.json` and `second.json` hold every count. The kept tries of both runs lay outside the repository and are deleted.
