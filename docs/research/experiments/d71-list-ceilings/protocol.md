# D71: how high can each kind of list score?

**Arithmetic on printed sizes, post hoc.** Written 2026-12-29 at 00:19 PST and committed alone, before any D71 program exists. It answers concern 522 of `results/h21/review-20261228-r72.md` ("print the highest score that each list shape can reach"). No list of a real method is opened or scored, H29's drives stay closed, and **no locked word changes**.

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. A group's position is its **place**, and only the first ten different groups count.
- A **failure type** is one of the scenario types that the score counts on a pool (its "primary units"). The **other drives** are the failing drives that belong to none of them.
- The **score** (`results/h21/rescore-final/score_views.py`, `rank_averaged_best_match` and `first_distinct`): for one type and each k from 1 to 10, take the best overlap between the type's failing drives and any of the first k groups. Average the ten values, then average over types. The **overlap** (Jaccard) is the drives in both, over the drives in either.
- A **perfect signal** knows the type of every drive.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree that is cut several times, so a later group lies inside an earlier one or shares nothing with it.

## Question

The rows of the paper's Table 2 return lists of different shape, and each has its own rule for the order. How high could each row score on each test pool if its signal were perfect? Are these highest scores so different that the comparison was unequal in one more way?

**The ceiling** of a row on a pool is the highest score of any list that obeys the row's shape and order rule.

**The softer number** is less generous. The pool holds ten causes: its types, and for the other drives as many equal parts as it takes to make ten. The signal is perfect for all ten. Then each row's own steps make the list:
- Captions and the infraction log: one group for each cause, largest first.
- Tree rows: each drive's only feature is its cause. The recipe's own scaling, tree and cuts run on that (`embed`, `standardise` and `axes_from`, imported). All drives of one cause sit at one point, so many splits tie. Tiny noise breaks the ties, 1,000 times, and the mean is the softer number. The lowest and highest score of any tree with these ten causes are printed beside it. B3-behaviour's steps leave out one scaling step, so it is run apart.
- m23 and m40: two such trees with their own noise, merged by their own rule.
- B7-pool: its order does not look at size, so the mean over all orders of the ten causes.

## What each list must obey (read on 2026-12-29)

| Row | Shape | May drives stay out? | Order | Small groups |
|---|---|---|---|---|
| Captions | Separate, at most 10 groups. The prompt asks for "at most 10 failure modes" and "every id to exactly one mode" (`f2d-views-caption/api.py:67-70`, `docs/prereg-views.md:127`) | By the plan no. The code only counts drives without a group and goes on (`agents.py:78-79`), and one H28 run left out 15 of 315 (`h29-fresh-tfpp-captions/protocol.md:121-123`) | The program fixes it: largest first, equal sizes by name (`h25-caption-cluster/to_axes.py:37`, `docs/prereg-views.md:128`) | Kept. Only empty ones are dropped (`to_axes.py:39`) |
| `query-mean`, `img-mean` (recipe m03) | Nested, one tree of the failing drives cut into 2, 3, 5, 6, 7 ... clusters. A group listed before is not listed again (`f2d-dev-simlingo/cache_methods.py:47`, `:71-90`, `f2d-unpooled/uniad_read.sh:128-129`) | No: every cut holds all failing drives (`cache_methods.py:64-67`) | Cut order, largest first inside a cut (`:84-85`), first ten (`:194`) | Kept |
| B3-behaviour | The same function on logged signals (`b3_behaviour.py:67`) | No | The same | Kept |
| m23, m40 | Two such trees in turn: first group of each, then second of each (`pool_axes.py:34-37`, `uniad_read.sh:130-135`) | No within a tree | The two trees' own orders. A group with an overlap of 0.8 or more with a kept one is skipped (`pool_axes.py:36`) | Kept |
| B3-infraction | Overlapping: one group for each kind of rule break, and one for failures without any. A drive with two kinds is in two groups (`b3_infractions.py:27-31`) | No | Largest first, equal sizes by name (`:32`), first ten | Kept |
| B7-pool | Overlapping: failing drives in which a learned direction switches on, similar ones merged (`src/baselines/activation_stats.py:195-212`, `:225`) | Yes | By a score for rare, strong, short signals (`:153-167`), not by size | A direction needs 3 drives, passing ones included (`:65`, `:155`) |

m03 is not a row of its own in the paper. It is the recipe behind the tree rows, so its ceiling is theirs.

## Sizes

| Pool | Failing drives | Types and their failing drives | Printed in |
|---|---:|---|---|
| SimLingo | 357 of 1,185 | 7: 46, 24, 22, 17, 13, 7, 6 (135 in all) | `results/h21/rescore-final/simlingo/score.json`, `units_rule` |
| UniAD, final read | 837 of 1,198 | 2: 16 and 11 | `docs/research/comparison-table.md:5-8` |
| TF++ | 230 of 1,071 | 6 types. **Their sizes on these 230 drives are not public** | `docs/research/comparison-table.md:64-65` |

For TF++ three sizes are printed for the full pool, before it was cut to failures that repeat: 23, 15 and 10 (`docs/JOURNAL.md`, 2026-11-10). They are upper limits after the cut. The route manifest gives 60, 30 and 30 drives for the other three types. So every TF++ cell is a **range over all sizes that these limits allow** (1 to the limit), and no size is guessed. **H29 is left out:** its sizes by type are not printed.

One more limit on TF++: all rows but the captions built their groups from more failing drives than the 230 that are scored, and that number is not printed. Drives that are cut away later can change the order. So for those rows the TF++ range is worked out as if the 230 were all.

## Exact or by search

- **Exact, if types stay whole:** separate lists (every way to put whole types and any number of other drives into at most ten groups in size order), and B7-pool. For the tree, every way to split whole types, with the other drives in one part or shared so that two groups tie in size. For fixed splits the score is a convex function of how the other drives are shared, so its highest value is at such a corner.
- **Splitting a type is not covered by that.** So a full search over all lists of each shape, splits of types included, runs on many small pools and must give the same number.
- **By search:** m23 and m40 (two trees at once) and the infraction log's overlaps. The report prints the best list found and a limit that no list can pass. Reason for the limit: the overlaps of one group with all types add up to at most 1, and the first group of a tree holds at least half of the failing drives.
- **Every reported ceiling is scored again** as real sets with `score_views.py`'s own two functions.

## Decision words, fixed now

- **`far apart`**: on SimLingo or on UniAD, the highest and lowest ceiling of the eight rows differ by more than 0.10. Else **`close`**. The same two words are given without B7-pool, which has no size order and need not cover all drives.
- The same two words for the softer number.
- **D67.** D67's made-up lists without a link had chance levels that differed by shape. For its nine pool shapes I compute the ceiling of a separate list minus that of a nested one (mean over D67's own first five made-up pools of each shape) and put it beside D67's printed mean lead without a link or wasted places (column A). The word is `explains` only if the signs agree in all nine and the rank correlation is at least 0.8. Else `does not explain`.

## What each outcome would mean

- **Ceilings `far apart`:** the comparison was unequal in one more way, next to window, runs and failures seen. Nobody may turn this into a win for any row. A score may not be divided by its ceiling, and a row with a low ceiling is not shown to have a better signal.
- **Ceilings `close`:** the shape does not stop any row from a high score. This part of concern 522 is answered, and nothing else is. Lists of different shape still have different chance levels (D67), and `close` is no support for Finding 1.
- **Softer numbers `far apart`:** with the same signal, the way a list is built decides much of the score. A lead between rows of different shape then cannot be read as a better signal. That holds in both directions, also against the captions.
- **Softer numbers `close`:** in this one made-up world shape matters little. Other worlds are not covered.
- In every case the locked words stay: Finding 1's, H27's, H28's and H29's.

## Predictions (guesses)

I worked out the first two lines by hand while writing this plan. The rest is not computed.

1. **The main session's 0.15 is not a ceiling.** Nothing asks for ten groups. The list "810 other drives, then 16, then 11" is separate, covers all and is in size order, and it scores (0.9 + 0.8) / 2 = 0.85. The 0.15 is the softer number: eight other groups of about 101 come first.
2. Nested list on UniAD: about 0.82. So the order of the two shapes turns round, and the main session compared a softer number with a ceiling.
3. SimLingo: separate 0.60, nested 0.45 to 0.55, m23 and m40 about 0.60, B7-pool 0.70.
4. The ceilings are `far apart`, and without B7-pool `close` on UniAD but not on SimLingo.
5. Softer number for one tree: below 0.30 on UniAD. The recipe's scaling should make almost all splits tie, so where a small type appears is luck.
6. The softer numbers are `far apart`.
7. D67: `does not explain`. Ceilings hardly change with pool size, and D67's chance level changes its sign with size.

## Checks

- The program's numbers against a full search on small pools (`tests/test_d71_list_ceilings.py`, under 20 seconds).
- The paper's own two examples: a list that opens with exactly the types scores 0.95 on two types and 0.70 on seven.
- A random search on the real sizes that also splits types and moves single drives. If it beats a ceiling, that ceiling is wrong and the report says so.

Files: `results/h21/d71-list-ceilings/run.py`, `results.json`, `report.md`. Cost: a laptop, minutes, 0 SU, no paid call.

## Second check by a second writer (added 2026-12-29 at 00:51 PST, after the report, before its program exists)

I did not write D71. I have read `run.py`, its numbers and the report. `results/h21/d71-list-ceilings/second.py` does not import `run.py`. The decision words above stay as they were locked. If another fair reading of a row's rule gives another word, the report prints that word too.

**What I found by reading, before any count:**

1. **The caption program forces three things and not the fourth.** An id that is named twice stays in its first group (`agents.py:69-76`), so the groups are separate. Only the first ten groups are read (`agents.py:67`). `to_axes.py:37` sorts by size, and the prompt says nothing about order. That every drive has a group is asked by the prompt only.
2. **Public files print how many drives the real caption lists left out on the test pools, and the report does not use them.** `f2d-views-caption/protocol.md`: SimLingo 1 of 357 in one of six runs (line 103), TF++ none of 230 in six runs (line 154), UniAD's interim read none of 552 in the four runs that are listed (line 125). For UniAD's final read no number is printed. The 15 of 315 in the report is H28's second round (`results/h28/report.md:75-76`).
3. **The infraction log can hold 13 groups**, one for each of the simulator's 12 kinds of rule break and one for failures without any. The limit in the report was argued for ten groups that cover everything.
4. **The tree's ceiling assumes that no two merges cost the same.** With equal costs the recipe's cut (`fcluster`, "at most k clusters") skips a cut, and a later cut can show many new groups at once.

**What the second program counts:**

- **Small pools:** real sets of drives instead of counts. Every way to put 7 or 8 drives into groups, with and without drives that stay out. Every order of merging 6 or 7 drives, cut by the recipe's own `axes_from_partitions`. Every pair of such trees on 6 drives, merged by m23's rule. Every overlapping list that covers 5 or 6 drives.
- **Real sizes, separate lists:** a limit that holds for every list, split types included. Each group is paid for the drives that it holds, and each other drive that is covered earns a price. The best price gives the lowest limit (a Lagrange bound).
- **Real sizes, one tree:** if types stay whole, the best overlap of a type is always the one with the newest group that holds it. So the score depends only on how the blocks lie after each cut, and all partitions of the blocks can be walked through. The same is done with equal merge costs allowed.
- **Captions with drives left out:** the ceiling for each number of drives that stay out, and the smallest number at which it starts to rise.
- **Infraction log on UniAD:** a new limit for 13 groups.
- **Softer numbers:** an own Ward tree on ten points with weights, and trees whose merges are drawn at random. Also the recipe with exactly equal costs. TF++ gets 200 new mixes of sizes.
- **D67:** the nine gaps again with my two ceiling functions.

**Reading rule:** exact ceilings must agree to 1e-9, softer means to 0.02. A larger difference is explained in the report or the number is corrected. A limit that does not hold is replaced.

**Guesses:** the exact ceilings agree. The caption ceiling does not move until most of the other drives stay out, so the real lists' 0 or 1 left-out drives change nothing. With equal merge costs one tree gets about 0.5 on SimLingo. The new limit for the infraction log on UniAD lies between 0.853 and 0.860.
