# D72: how much of the captions' lead is left when every row's list is built by one rule?

**Post hoc and descriptive.** Written 2026-12-29 at 02:30 PST and committed alone, before any D72 program exists and before any program of this study reads a pool. Every outcome and every row's printed score on these drives was read before this plan. So nothing here is a test, nothing is chosen or tuned, and **no locked word changes**: H27 stays `no_conclusion`, H28 stays `not_shown`, H29 stays `replicates`. It answers a part of concern 505 of `results/h21/review-20261228-r72.md` ("signal, picture window, grouping method and list shape change together, so no row says which one matters").

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. A position in the list is a **place**, and only the first ten different groups count.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree of groups that is cut at several heights, so a later group lies inside an earlier one or shares nothing with it.
- A **failure type** is one of the scenario types that the score counts on a pool (its locked "primary units").
- The **score** is the locked one (`results/h21/rescore-final/score_views.py`): for one type and each k from 1 to 10, take the best overlap of the type's failing drives with any of the first k groups. Average the ten values, then average over types.
- A **lead** is the captions' score minus another row's score on the same drives.
- The **pair bootstrap** is the study's interval: 2,000 times, draw the Fail2Drive route pairs again with replacement, keep groups and types as they are, and score again (`build_pool`, seed 0). The interval runs from the 2.5th to the 97.5th percentile.
- The **caption row** has six **runs**: a language model sorted the same descriptions six times. Its score is the median over the runs in every draw.
- **Stored** means a list as it was scored in the study. **Rebuilt** means the list that this plan makes from the same signal.

## Question

Each signal in the comparison has its own way of making its list. How much of the captions' lead over each other row is left if the other row's failing drives are also put into separate groups with the captions' shape: as many groups, every failing drive in exactly one, largest first?

**Was this answered before? No.** I looked in the ledger of looks at H28's pool, in D42 to D71 and in `VARIANTS.md`. These come closest:

| Earlier work | What it did | What it leaves open |
|---|---|---|
| m13 and m17 (`f2d-dev-simlingo/VARIANTS.md:92`, `:111`) | Cut one activation tree once into ten groups on SimLingo's test pool: 0.200 beside 0.180, and 0.310 beside 0.310 | Only the order-free score, no caption row, no behaviour row |
| D54 to D57 | Random groups of each stored list's own sizes. The three H28 rows sit about 0.09, 0.08 and 0.09 above them | The lists keep their different shapes |
| D62 | Took away wasted places (groups of one drive, near copies). The lead over behaviour fell from +0.021 to +0.007 on seeds 27 to 31 | The rest of the list stays nested |
| D63 | Dealt the failure types at random. Captions still lead behaviour by +0.020 on average on seeds 27 to 31 (matched deal) | Not why |
| D64 | Sorted the descriptions into ten separate groups by a program without a language model: -0.010 [-0.027, 0.020] against the caption row on seeds 27 to 31 | Changes the captions and not the rivals |
| D71 | Perfect signal on made-up pools: 0.40 by the captions' rules, 0.22 by behaviour's | No real list |

## 1. Pools

| Pool | Seeds | Failing drives | Types | Part it plays |
|---|---|---:|---:|---|
| **P5** | 27 to 31 | 315 of 963 | 7 | H28's primary pool. All sizes are read here first |
| P3 | 27 to 29 | 188 of 589 | 5 | Second read. A part of P5 |
| P2 | 30 and 31 | 127 of 374 | 5 | The headline word is read here (section 6). A part of P5 |

- Captions: H28's first descriptions (`results/h28/axes-*.json`) and its second ones (`results/h28/round2/`). Features: `results/savio/f2d-h27/pooled3` and `pooled-s30-31`. No joint file for P5 is stored. The program joins the two in memory, in the pool builder's order (`cache_pool.py`, `order_key`), and check 2 below says whether that is right.
- P3 and P2 add up to P5, so the three are not three results.
- **Left out.** The dev pools `f2d-h21b` and `f2d-all` have no captions. H25's pool (seed 24, 52 failing drives) has captions by another procedure and features of one layer only. The three test pools have neither features nor captions here (`f2d-test-simlingo` holds outcomes only). H29's drives are closed and are not opened.
- So **the leads that carry the study's finding are not covered**: SimLingo's test pool +0.038, TF++ +0.103, UniAD +0.048, and H29 +0.093.

**This is one more look at H28's drives:** look 34 of the ledger (`results/h21/review-20261228-r68.md`, section 3), if no other is entered before. Its row is committed before a D72 number is printed anywhere.

## 2. The one rule

For caption run r of a pool, K(r) is the number of its groups (8 to 10, as printed in D62). A rebuilt row has six lists, one for each caption run, with K(r) groups each, and its score is the median over the six in every draw, as for the captions. Where K(r) is equal the lists are the same list.

| Row | Stored list | Rebuilt list |
|---|---|---|
| Captions | Separate, at most ten, largest first | **Not touched** |
| B3-behaviour | One tree, cut into 2, 3, 5, 6 ... (`b3_behaviour.py:67`) | The same tree, cut once into K(r) groups |
| `query-mean`, `img-mean-allseq` | The same recipe on activations (`cache_methods.py:56-90`) | The same tree, cut once into K(r) groups |
| m23, m40 | Two trees in turn (`pool_axes.py:33-37`) | The two signals side by side, each divided by the square root of its number of columns (as `cache_methods.py:191` joins two signals), one tree by the same recipe, cut once into K(r) groups |
| B3-infraction (the log) | One group for each kind of rule break, may overlap (`b3_infractions.py:27-33`) | Each drive stays only in the first group that names it, so in its largest kind. The captions' program does the same with a drive that is named twice (`f2d-views-caption/agents.py:69-76`) |

- **Code that exists.** The cut is `cache_methods.axes_from(..., cuts=(K,), budget=K)`, the function that made the stored lists. m13 and m17 used it with one cut. Scaling, PCA (seed 0) and Ward tree stay the recipe's.
- **Order.** Largest first. Equal sizes keep the order of the program that made them: group name for captions, cluster number for trees, name of the kind for the log.
- **Small groups are kept,** single drives too, and each takes a place. The captions' small groups are kept as well. They come last, because the order is by size.
- **The log cannot be matched in number.** It has 9 groups on P5 and 7 on P2 (one of them for failures without a rule break), and nothing to cut further. It gets as many groups as are left after each drive has one kind. If that were more than K, the smallest would be joined into one.
- **A caption run that left out a drive stays as it is.**
- `img-mean-allseq` is a mean over all tokens. It is **not** the comparison table's `img-mean`, which these pools do not have. It is a side row.

**What this rule does not make equal:** the tool that makes the groups. A language model still sorts the captions, and a Ward tree sorts the others. So "list rule" here means shape, number of groups and order together, and not the grouping method.

## 3. Main quantities

For each row, pool and set of descriptions, all in the same 2,000 draws:

- **L0** = captions minus the stored row. This is the printed lead.
- **L1** = captions minus the rebuilt row. This is what is left.
- **C** = L0 - L1 = the rebuilt row minus the stored row. This is what the list rule moves. It does not depend on the captions, except through K.
- **H** = C - L1. If H is above 0, more than half of L0 is gone.

Each is printed as a point with its pair bootstrap interval. The share C / L0 is printed as a point, and only where L0's interval lies above 0. A share of a lead that is not told apart from 0 means nothing.

**Printed leads that I know (L0, locked score, first descriptions, then second):**

| Captions minus | P5 | P3 | P2 |
|---|---|---|---|
| B3-behaviour | +0.021 [-0.027, 0.062], +0.023 [-0.014, 0.067] | +0.051 [-0.061, 0.121], +0.045 [-0.067, 0.112] | **+0.056 [0.013, 0.111], +0.046 [0.002, 0.101]** |
| B3-infraction | 0.000 [-0.038, 0.036], +0.002 [-0.024, 0.037] | +0.023 [-0.049, 0.083], +0.016 [-0.049, 0.071] | +0.022 [-0.022, 0.070], +0.011 [-0.029, 0.059] |
| `query-mean` | -0.027 [-0.083, 0.027], -0.025 [-0.078, 0.033] | -0.032 [-0.112, 0.050], -0.038 [-0.116, 0.044] | +0.051 [-0.024, 0.111], +0.041 [-0.031, 0.102] |
| m23 | -0.048 [-0.108, 0.021], -0.046 [-0.102, 0.026] | -0.034 [-0.111, 0.053], -0.040 [-0.113, 0.045] | +0.009 [-0.061, 0.093], -0.002 [-0.067, 0.084] |
| m40, points only | +0.029 | +0.032 | +0.009 |
| `img-mean-allseq`, points only | +0.030 | +0.096 | +0.105 |

For the last two I found no printed interval.

## 4. Size and signal apart

Beside every score (captions, stored row, rebuilt row) stands the score of **random groups with the same shape**. D54's `relabel` hands the groups' places to the failing drives again at random inside each seed, so each group keeps its size on every seed. Stored lists that overlap go through D55's rule, which keeps the overlaps. 10,000 draws for each list, `default_rng(72)`, median printed. Rebuilt lists that are the same list get the same shuffle.

Then C splits exactly into two points: **size part** = the rebuilt list's random median minus the stored list's, and **signal part** = the rest. The two have no interval.

A limit that D55 names: this shuffle breaks the tie between the repeats of one route. What a list gains by keeping the repeats of a route together counts as signal here.

## 5. The other direction: captions in a nested list (sizes only, no word)

The stored data allow it without a model call and without a new tool.

- Each caption run's own groups are joined step by step by what their descriptions say. Every drive gets the mean word weights of its group, from D64's program (`words` and `weigher`, full text). All drives of a group then lie on one point, so the Ward tree first closes each group and then joins whole groups. No label, type or outcome is read.
- The recipe's own cuts (2, 3, 5, 6 ...) and its first ten different groups make the list.
- Printed for each pool and set: nested captions minus stored captions, and nested captions minus the three stored rows that come from one tree (B3-behaviour, `query-mean`, `img-mean-allseq`), with intervals and random groups as above.
- m23, m40 and the log have other shapes (two trees, overlaps). No such list is built from captions.
- If D64's own check fails that the stored descriptions belong to the stored groups, this part is left out and the report says so.

## 6. The words and their limits, fixed now

For one row, one pool, one set of descriptions:

| Word | Rule |
|---|---|
| `no lead to explain` | L0's interval does not lie above 0. Sizes only, whatever L1 does |
| **`the list rule explains most of the lead`** | L0's interval lies above 0, C is at least half of L0, C's interval lies above 0, and L1's interval does not lie above 0 |
| **`the lead stays`** | L0's interval lies above 0, L1's interval lies above 0, and C is less than half of L0 |
| **`cannot tell`** | L0's interval lies above 0, and neither rule above holds |

**An addition that must be printed.** "Most" and "stays" use the point of C. If H's interval holds 0, the first word gets the clause "that it is more than half is not shown for other routes", and the second "that at least half of it stays is not shown for other routes".

**The headline is one cell: captions over B3-behaviour on P2, locked score.** It needs the same word with both sets of descriptions. If the two differ, the headline is `cannot tell`. This is the only printed lead on H28's pools whose interval lies above 0 on the locked score. It is a weak place for a headline, and the report must say why:
- H28's plan gave P2 no bearing on its result, and I pick it because its lead is above 0. A lead that is picked for its size is likely too large.
- With another order of equal groups it is +0.045 [0.005, 0.097] (code audit r37), and the second set's lead no longer lies above 0 when D62 takes behaviour's wasted places away.

**On P5 no word about a lead is possible on the locked score over behaviour, the log, `query-mean` or m23.** L0's interval holds 0 there with both sets, and that is known now. So P5 gives sizes only. The report opens with this and with P5's sizes, and the headline comes after them.

Words in all other cells (P3, m40, `img-mean-allseq`) are side reads. Nothing corrects for their number. If L1's interval lies above 0 where L0's did not, the report says so in one sentence and claims nothing.

**A side read on the order-free score** (the best match among all ten groups, H28's `top10`). There captions lead behaviour on P5 by +0.106 [0.033, 0.174] and +0.093 [0.033, 0.162], and on P2 by +0.118 and +0.103, both above 0. The same words are given. They never replace the headline, because this score was looked at only after H28's result.

**Close to the line.** If an interval end that decides a word in the headline, or in P5's order-free read over behaviour, lies within 0.003 of 0, ten other random streams (seeds 1 to 10) run too, and the report says how many give the same word. The word stays seed 0's.

## 7. How wide, and how likely is `cannot tell`? (guesses)

- L1 should be about as wide as the printed leads: 0.09 on P5, 0.18 on P3 and 0.10 on P2.
- C compares two lists of one signal. I guess 0.06 to 0.10 wide on P2, about 0.04 to each side.
- With those widths, the headline reads `the lead stays` only if behaviour rises by less than about 0.002 or falls (0.013 for the first set alone). It reads `explains most` only if behaviour rises by about 0.04 or more. **Everything between is `cannot tell`.**
- If C is about 0.01, give or take 0.03, that makes **`cannot tell` about 45%, `the lead stays` about 40%, `the list rule explains most of the lead` about 15%**. Other fair spreads give 35% to 58% for `cannot tell`.
- So the plan can end in another word, but only on P2. **On the primary pool it reports sizes only.**

## 8. Checks before any new number is read

The program prints and stores no new number until 1 to 5 pass.

1. **Printed scores come back.** With the stored lists: every row's score and every printed lead of captions with its interval, on three pools and with both sets, equal `results/h28/read-*.json` and `round2/read-*.json` to within 0.0001. That is three decimals and more. The order-free leads equal `order-free-*.json` in the same way.
2. **The trees are the right trees.** The features built here, sent through the recipe's own cuts, give the stored first ten groups again, all ten and in order, for every source list (window and whole-drive sources of m23 and m40 too). D38 and D44 found this for m23's and m40's sources on P3 and P2. For P5 it is not known. **A row that fails on a pool is left out there, and the report says so.** If B3-behaviour fails on P2, there is no headline.
3. **Every rebuilt list is right:** separate, holds every failing drive once, has exactly K(r) groups (the log excepted), sizes never rise. A row that fails here is left out on that pool, too. Each group of a rebuilt one-tree list lies inside, holds, or shares nothing with every stored group of that row.
4. **Nothing moves by itself.** The captions' own groups in the place of a row give a difference of exactly 0. A shuffle that is switched off gives the list back.
5. **The random medians** of the stored lists on P5 lie within 0.001 of D54's and D55's (0.0727, 0.0693, 0.0733).

After the report a second reader recounts the main table with a program of their own.

## 9. Choices that could move the answer

At most three alternatives are run. Each is printed beside the main one for all pools, with L1 and C, and gets the same words as a side read.

| Choice | Main | Alternative that is run |
|---|---|---|
| Two trees into one (m23, m40) | Both signals side by side, one tree | **A1:** the first tree only (the last 12.5 s), cut once |
| A drive with several kinds of rule break (the log) | Its largest kind | **A2:** its rarest kind |
| Groups of one drive | Kept, each takes a place | **A3:** every tree is cut deeper until K(r) groups hold at least two drives. Drives left alone stay out and are counted, as the captions' program does with a drive that no group names. The log drops such groups |
| Number of groups | K(r), run by run | None. K(r) is 8 to 10 |
| How a tree becomes separate groups | One cut of the row's own Ward tree | None. It matters: with average linkage one try fell from 0.310 to 0.061 (m17). That is another method and no longer the row's |
| Order | Largest first | None. The order-free side read shows how much hangs on it |
| Order of equal sizes | As each program does it | None. For captions r37 measured it: +0.016 for +0.021 on P5, +0.045 for +0.056 on P2 |
| PCA solver | The recipe's, seed 0 | None. D44 found m40's list on P2 to depend on it, and m23's not |
| Interval | The locked pair bootstrap | None but the ten streams of section 6 |
| Random groups | Shuffled inside each seed | None |
| Types | Each pool's locked primary units | None |

**A3 will matter for behaviour, and I know that now.** D62's plan prints the sizes of its stored groups on P5: 288, 27, 26, 1, 240, 46, 2, 1, 1, 137. So its tree, cut into seven groups, already holds three single drives, and the rebuilt list of ten has at most seven larger groups.

## 10. What will not be claimed

- Not that one signal is better than another. The tool that groups still differs, and so do the time windows and the number of runs.
- Not that the list rule causes a lead, or a part of it, in the study's test pools, on TF++ or on UniAD. Those lists are not here.
- Not that H28, H27 or H29 would read differently. The locked rule compares lists as they are.
- Not that a rebuilt row is a better method. None joins the comparison table, `VARIANTS.md` or the count of tries.
- `cannot tell` and `no lead to explain` are no sign that the list rule does not matter.
- The interval rule itself is shaky: on made-up pools it names false winners too often for lists of unlike shape (D67). Whether equal shapes repair that on real drives is not checked here.
- The random groups are a ruler and no test, as in D54 to D57.

## 11. Guesses (guesses, not results)

1. Checks 1 to 5 pass on P3 and P2 (90%). Check 2 passes for all rows on P5 (75%).
2. B3-behaviour rises a little when rebuilt: C about +0.015 on P5 and +0.01 on P2, both intervals with 0 inside. So on P5 the lead of +0.021 becomes about +0.005.
3. The headline is `cannot tell` (45%).
4. m23 and `query-mean` fall when rebuilt, by about 0.03 on P5, because small groups that match a type move to late places. Captions then trail them less.
5. The log moves by less than 0.01 in the main rule.
6. The size part of C is smaller than 0.01 on P5 in every row.
7. Nested captions score lower than stored captions on P5, by 0.01 to 0.04.
8. The order-free side read on P5 says `the lead stays` (70%).

## 12. What is written, and what stays private

- `results/h21/d72-one-grouping-rule/`: `run.py`, `results.json`, `report.md`, and `tests/test_d72_one_grouping_rule.py`. They hold scores, differences, intervals, numbers of groups and group sizes.
- Not written: anything by failure type, the members of a rebuilt group, caption texts, words from them, names of caption groups, features. Features stay in memory or in a temporary file that is deleted.
- Cost: a laptop, at most three processes, no cluster, no model call, no download. The work is split into parts (features and trees, checks, scores, random groups, nested captions), so that one command stays near two minutes.
- All rows, pools, both sets and all three alternatives are reported, whatever they show.
