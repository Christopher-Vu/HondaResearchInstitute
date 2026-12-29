# D72: how much of the captions' lead is left when every row's list is built by one rule?

**Post hoc and descriptive.** Written 2026-12-29 at 02:30 PST and committed alone (2f9b5f57), before any D72 program existed. **Repaired 2026-12-29 at 02:42 PST by a second reader, also before any D72 program exists.** Section 13 lists every change, its reason and the direction in which it moves the words. Every outcome and every row's printed score on these drives was read before this plan. So nothing here is a test, nothing is chosen or tuned, and **no locked word changes**: H27 stays `no_conclusion`, H28 stays `not_shown`, H29 stays `replicates`. It answers a part of concern 505 of `results/h21/review-20261228-r72.md` ("signal, picture window, grouping method and list shape change together, so no row says which one matters").

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. A position in the list is a **place**, and only the first ten different groups count.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree of groups that is cut at several heights, so a later group lies inside an earlier one or shares nothing with it.
- A **failure type** is one of the scenario types that the score counts on a pool (its locked "primary units").
- A **pair** is one Fail2Drive route with an unseen object and the same route without it. It is driven again under every seed.
- The **score** is the locked one (`results/h21/rescore-final/score_views.py`): for one type and each k from 1 to 10, take the best overlap of the type's failing drives with any of the first k groups. Average the ten values, then average over types.
- The **order-free score** is the best overlap with any of the ten groups, whatever their order (`top10` in the program).
- A **lead** is the captions' score minus another row's score on the same drives.
- The **pair bootstrap** is the study's interval: 2,000 times, draw the pairs again with replacement, keep groups and types as they are, and score again (`build_pool`, seed 0). The interval runs from the 2.5th to the 97.5th percentile. It **lies above 0** if its lower end, not rounded, is above 0.
- The **caption row** has six **runs**: a language model sorted the same descriptions six times. Its score is the median over the runs in every draw.
- **Stored** means a list as it was scored in the study. **Rebuilt** means the list that this plan makes from the same signal.
- To **deal** is to hand the failing pairs out to the failure types again at random, so that no list has a link to them.

## Question

Each signal in the comparison has its own way of making its list. How much of the captions' lead over each other row is left if the other row's failing drives are also put into separate groups with the captions' shape: as many groups, every failing drive in exactly one, largest first?

**Was this answered before? No.** I looked in the ledger of looks at H28's pool, in D22, in D42 to D71 and in `VARIANTS.md`. These come closest:

| Earlier work | What it did | What it leaves open |
|---|---|---|
| m13 and m17 (`f2d-dev-simlingo/VARIANTS.md:92`, `:111`) | Cut one activation tree once into ten groups on SimLingo's test pool: 0.200 beside 0.180, and 0.310 beside 0.310 | Only the order-free score, no caption row, no behaviour row |
| D54 to D57 | Random groups of each stored list's own sizes. The three H28 rows sit about 0.09, 0.08 and 0.09 above them | The lists keep their different shapes |
| D62 | Took away wasted places (groups of one drive, near copies). The lead over behaviour fell from +0.021 to +0.007 on seeds 27 to 31 | The rest of the list stays nested |
| D63 | Dealt the failure types at random. Captions still lead behaviour by +0.020, +0.031 and +0.019 on average on seeds 27 to 31, 27 to 29, and 30 and 31 (matched deal, first descriptions) | Not why |
| D64 | Sorted the descriptions into ten separate groups by a program without a language model. Minus the caption row: -0.010 [-0.027, 0.020] on seeds 27 to 31. **Minus stored behaviour on seeds 30 and 31: +0.017 [-0.019, 0.069] and +0.020 [-0.020, 0.067]**, where the caption row has +0.056 and +0.046 | Changes the captions and not the rivals |
| D67 | Made-up pools. Two lists with the same link to the types do not tie under the rule: a separate list is named the winner over a nested one in 14% to 83% of tries, even if the nested one wastes no place | No real list, and no separate list on both sides |
| D71 | Perfect signal on made-up pools: 0.40 by the captions' rules, 0.22 by behaviour's | No real list |

## 1. Pools

| Pool | Seeds | Failing drives | Types | Part it plays |
|---|---|---:|---:|---|
| **P5** | 27 to 31 | 315 of 963 | 7 | H28's primary pool. All sizes are read here first |
| P3 | 27 to 29 | 188 of 589 | 5 | Second read. A part of P5 |
| P2 | 30 and 31 | 127 of 374 | 5 | The headline word is read here (section 6). A part of P5 |

- Captions: H28's first descriptions (`results/h28/axes-*.json`) and its second ones (`results/h28/round2/`).
- Features: `results/savio/f2d-h27/pooled3` and `pooled-s30-31`, by the calls of `h27-fresh-seeds/axes.sh`. Means over the last 50 saved frames (12.5 s) come from `cache-w50.npz`. Means over the whole drive, speeds and rule breaks come from `cache.npz`.
- No joint file for P5 is stored. The program joins the two in memory as `h27-fresh-seeds/build_pool.py` does: seeds one after the other, speeds padded on the right with empty values to the widest, then all drives sorted by `order_key` (`cache_pool.py:32`). The order matters, because the study's PCA starts from random numbers. Check 2 says whether the join is right.
- P3 and P2 add up to P5, so the three are not three results.
- **Left out.**
  - The dev pools `f2d-h21b` (seeds 24 to 26) and H27's two seeds have no captions of H28's kind.
  - H25's captions cover the 52 failing drives of seed 24. All features for them are stored in `f2d-h21b/s24` (the first version of this plan said that they were not). But that pool has 200 drives, and H28's own rule reads no pool under 300. Its captions were also made by agents that open files, and H21b chose m23.
  - The three test pools have neither features nor captions here (`f2d-test-simlingo` holds outcomes only). H29's drives are closed and are not opened.
  - `j09` stands in H28's read files. It is no row of the comparison, so it is not rebuilt.
- So **the leads that carry the study's finding are not covered**: SimLingo's test pool +0.038, TF++ +0.103, UniAD +0.048, and H29 +0.093.

**This is one more look at H28's drives:** look 34 of the ledger (`results/h21/review-20261228-r68.md`, section 3), if no other is entered before. D66 to D71 opened no list of H28 (checked in their programs). The new row is committed before a D72 number is printed anywhere. A recount by a second reader belongs to the same look.

## 2. The one rule

For caption run r of a pool, K(r) is the number of its groups. A rebuilt row has six lists, one for each caption run, with K(r) groups each, and its score is the median over the six in every draw, as for the captions. Where K(r) is equal the lists are the same list.

**K(r) is 10 in 32 of the 36 runs** (counted in the public list files). The others are one run of 9 on P5 and runs of 8, 9 and 9 on P2, all with the first descriptions. With the second descriptions it is always 10.

| Row | Stored list | Rebuilt list |
|---|---|---|
| Captions | Separate, at most ten, largest first | **Not touched** |
| B3-behaviour | One tree, cut into 2, 3, 5, 6 ... (`b3_behaviour.py:67`) | The same tree, cut once into K(r) groups |
| `query-mean`, `img-mean-allseq` | The same recipe on activations (`cache_methods.py:56-90`) | The same tree, cut once into K(r) groups |
| m23, m40 | Two trees in turn (`pool_axes.py:33-37`) | The two signals side by side, each divided by the square root of its number of columns (as `cache_methods.py:191` joins two signals), one tree by the same recipe, cut once into K(r) groups |
| B3-infraction (the log) | One group for each kind of rule break, may overlap (`b3_infractions.py:27-33`) | Each drive stays only in the largest stored group that names it (equal sizes: the first by name). Empty groups go, and the rest is sorted by size again |

- **Code that exists.** The cut is `cache_methods.axes_from(..., cuts=(K,), budget=K)`, the function that made the stored lists. m13 and m17 used it with one cut. Scaling, PCA (seed 0) and Ward tree stay the recipe's.
- **Order.** Largest first. Equal sizes keep the order of the program that made them: group name for captions, cluster number for trees, name of the kind for the log.
- **Small groups are kept,** single drives too, and each takes a place at the end of the list.
- **The captions hold no group of one drive, in any of the 36 runs. Behaviour's rebuilt lists will.** This is the one part of the captions' shape that the main rule does not copy. It is known from the sizes of behaviour's stored groups (for the other trees it was not looked at): its tree already has three single drives when it is cut into seven groups on P5, two at seven groups on P3, and one at six groups on P2, and a deeper cut cannot take them away. So the main rule costs behaviour some places. Alternative A3 (section 9) removes them, and **the headline always prints A3's word beside the main one**.
- **The log cannot be matched in number.** It has 9 groups on P5, 8 on P3 and 7 on P2 (one of them for failures without a rule break), never more than K(r), and nothing to cut further. Its stored list is already sorted by size. So a small change of the log says little about the list rule.
- **A caption run that left out a drive stays as it is.** That is one drive in one run on P5 and in one on P3 (first descriptions), and 15 and 2 drives in two runs on P5 (second). On P2 no run left out a drive.
- `img-mean-allseq` is a mean over all tokens. It is **not** the comparison table's `img-mean`, which these pools do not have. It is a side row.

**What this rule does not make equal:**
- **The tool that makes the groups.** A language model still sorts the captions, and a Ward tree sorts the others. So "list rule" here means shape, number of groups and order together, and not the grouping method. Section 5 has one side read on this.
- **The number of runs.** The captions' median runs over six different lists, and a rebuilt row's mostly over one. This is so in the stored comparison too.
- **For m23 and m40 the signal itself.** Two trees in turn become one tree of both signals. So their change is the list rule and a new way to join, and not the list rule alone.

**Is one cut fair to rows that were made for several?** Not fully. m23 and m40 were picked from many tries by the score of their nested lists, so a new list from the same features should tend to score lower. The recipe behind all tree rows was also written for cuts at 2, 3 and 5, and nobody tuned it for one cut. No new tuning is done, because a rebuilt row that is tuned on these drives would be worth nothing. So D72 measures what is left when **these** signals are cut once. A signal with a tree made for one cut might leave less. This leans towards `most of the lead stays`. The two tries that exist, on activations and with the order-free score, did not fall (m13, m17).

## 3. Main quantities

For each row, pool and set of descriptions, all in the same 2,000 draws:

- **L0** = captions minus the stored row. This is the printed lead.
- **L1** = captions minus the rebuilt row. This is what is left.
- **C** = L0 - L1 = the rebuilt row minus the stored row. This is what the list rule moves. It does not depend on the captions, except through K.
- **G** = C - L1 (gone minus left). If G is above 0, more than half of L0 is gone.

Each is printed as a point with its pair bootstrap interval, and with the middle of its draws. D67 found on made-up pools that the draws of such a lead lie 0.001 to 0.011 above the lead itself, in the captions' favour, so a reader must be able to see it. The share C / L0 is printed as a point, and only where L0's interval lies above 0. A share of a lead that is not told apart from 0 means nothing.

**What the interval keeps fixed, and why.** Lists, K(r), types and descriptions stay as they are, and only the pairs are drawn again. That is the locked interval of L0, and L1 and C need the same one to be compared with it. All rows use the same draws. So an interval answers "other pairs, same lists". It leaves out what another fit of a tree or another set of descriptions would change, so it is too narrow for "would this happen again". That makes every word except `cannot tell` a little too easy.

**Printed leads that are known (L0, locked score, first descriptions, then second):**

| Captions minus | P5 | P3 | P2 |
|---|---|---|---|
| B3-behaviour | +0.021 [-0.027, 0.062], +0.023 [-0.014, 0.067] | +0.051 [-0.061, 0.121], +0.045 [-0.067, 0.112] | **+0.056 [0.013, 0.111], +0.046 [0.002, 0.101]** |
| B3-infraction | 0.000 [-0.038, 0.036], +0.002 [-0.024, 0.037] | +0.023 [-0.049, 0.083], +0.016 [-0.049, 0.071] | +0.022 [-0.022, 0.070], +0.011 [-0.029, 0.059] |
| `query-mean` | -0.027 [-0.083, 0.027], -0.025 [-0.078, 0.033] | -0.032 [-0.112, 0.050], -0.038 [-0.116, 0.044] | +0.051 [-0.024, 0.111], +0.041 [-0.031, 0.102] |
| m23 | -0.048 [-0.108, 0.021], -0.046 [-0.102, 0.026] | -0.034 [-0.111, 0.053], -0.040 [-0.113, 0.045] | +0.009 [-0.061, 0.093], -0.002 [-0.067, 0.084] |
| m40, points only | +0.029, +0.031 | +0.032, +0.026 | +0.009, -0.001 |
| `img-mean-allseq`, points only | +0.030, +0.032 | +0.096, +0.090 | +0.105, +0.094 |

For the last two I found no printed interval.

## 4. How much of it could come without any link to the types?

Two kinds of chance stand beside every score. They differ in one thing, and it matters here.

1. **Pairs kept together (main).** D63's matched deal: the lists stay as they are, and the failing pairs are handed out to the types again. Pairs change places only with pairs that have equally many failing drives, so every type keeps its size. All drives of a pair stay together. 10,000 deals with D63's own random stream (`[63, pool number, 1]`), the same deals for every row. The mean over the deals is a list's **chance level**.
2. **Drives shuffled one by one (beside it).** D54's `relabel` hands the groups' places to the failing drives again at random inside each seed, so each group keeps its size on every seed. Lists that overlap go through D55's rule, which keeps the overlaps. 10,000 draws for each list, `default_rng(72)`, median printed. Rebuilt lists that are the same list get the same shuffle.

**Why the first one is the main one.** The drives of a pair share a road and tend to fail together, and a list can gain by keeping them in one group without knowing any type. The second kind breaks pairs up, so it counts that gain as signal. The two give very different answers on the stored lists, and this is known: on P5 the captions' lead over behaviour without a link is +0.003 with drives shuffled (D55) and +0.020 with pairs kept (D63), beside a printed lead of +0.021.

For each kind, C is split into two points: what the chance level moves (the rebuilt list's minus the stored list's), and the rest. Beside L0 and L1 stands the captions' chance level minus the row's. The split has no interval, and no part of it is called a cause, as in D63. It gives no word.

If more than a third of a pool's pairs cannot change places in the matched deal, or if it has too few different deals (D66's `unread`), that pool gets no chance level of the first kind.

## 5. The other direction: two side reads on the captions (sizes only, no word)

The stored data allow both without a model call. D64's own check that the stored descriptions belong to the stored groups passed for all six sets, so nothing here waits for it.

**5a. Captions in a nested list.**
- Each caption run's own groups are joined step by step by what their descriptions say. Every drive gets the mean word weights of its group, from D64's program (`words` and `weigher`, full text). All drives of a group then lie on one point, so the Ward tree first closes each group and then joins whole groups. Drives that the run left out stay out of the tree. No label, type or outcome is read.
- The recipe's own cuts (2, 3, 5, 6 ...) and its first ten different groups make the list.
- Printed for each pool and set: nested captions minus stored captions, and nested captions minus the three stored rows that come from one tree (B3-behaviour, `query-mean`, `img-mean-allseq`), with intervals and both kinds of chance.
- m23, m40 and the log have other shapes (two trees, overlaps). No such list is built from captions.

**5b. Captions sorted by a program too.** D64's full-text groups (its K-means, seeds 0 to 5, ten separate groups, largest first) minus each rebuilt row, with intervals. Here no language model sorts on either side, though K-means and a Ward tree are still two tools. Its stored scores must come back to within 1e-9, or 5b is left out. One half is known: over stored behaviour, D64 printed no lead of these groups that lies above 0 on the locked score, on any pool or set.

## 6. The words and their limits, fixed now

For one row, one pool, one set of descriptions. Read from the top. The first rule that holds gives the word.

| Word | Rule |
|---|---|
| `no lead to read` | L0's interval does not lie above 0. Sizes only, whatever L1 does |
| **`most of the lead goes`** | C is at least half of L0, C's interval lies above 0, and L1's interval does not lie above 0 |
| `most of the lead goes, and a lead is left` | C is at least half of L0, C's interval lies above 0, and L1's interval lies above 0 |
| **`most of the lead stays`** | C is less than half of L0, and L1's interval lies above 0 |
| **`cannot tell`** | None of these |

The words say what happens to the lead when the list is built again. They name no cause.

**Additions that must be printed.** "Most" uses the point of C. If G's interval holds 0, a word with "goes" gets the clause "that it is more than half is not shown for other pairs", and the word with "stays" gets "that at least half of it stays is not shown for other pairs". If `most of the lead stays` is read while C's interval lies above 0, the clause "but a part of it goes" follows. If C's interval lies below 0, the report says that the rebuilt row scores lower than the stored one.

**The headline is one cell: captions over B3-behaviour on P2, locked score.** It needs the same word with both sets of descriptions. If the two differ, the headline is `cannot tell`. The two sets share drives and rival, so agreement is no second result. A3's headline word stands in the same sentence. If it is another word, the sentence says that the answer depends on groups of one drive. A4's word follows in the next sentence (A1 and A2 do not touch behaviour). This is the only printed lead of the caption row over a compared row on H28's pools whose interval lies above 0 on the locked score. It is a weak place for a headline, and the report must say why:
- H28's plan gave P2 no bearing on its result, and P2 is picked here because its lead is above 0. A lead that is picked for its size is likely too large. L1 is then too large by the same amount, so this leans towards `most of the lead stays`.
- With the opposite order of equal groups it is +0.045 [0.005, 0.097] (code audit r37, first descriptions), and the second set's lead no longer lies above 0 when D62 takes behaviour's wasted places away.

**On P5 no word about a lead is possible on the locked score over behaviour, the log, `query-mean` or m23.** L0's interval holds 0 there with both sets, and that is known now. So P5 gives sizes only. The report opens with this and with P5's sizes, and the headline comes after them.

**How many words there are.** 36 main cells (6 rows, 3 pools, 2 sets). For 22 of them the word is known now to be `no lead to read`. Two are the headline. The other 12 (m40, `img-mean-allseq`) are side reads. The alternatives of section 9 give words only in a cell where L0 lies above 0. Nothing corrects for the number of words. If L1's interval lies above 0 where L0's did not, the report says so in one sentence and claims nothing.

**A side read on the order-free score, over B3-behaviour only.** There captions lead behaviour on P5 by +0.106 [0.033, 0.174] and +0.093 [0.033, 0.162], and on P2 by +0.118 [0.047, 0.218] and +0.103 [0.031, 0.202]. On P3 the intervals hold 0. These six cells get the same words. They never replace the headline, because this score was looked at only after H28's result. The other rows' order-free numbers are printed as sizes.

**Close to the line.** If the lower end of L0, L1 or C lies within 0.003 of 0 in the headline, or in P5's order-free read over behaviour, ten other random streams (seeds 1 to 10) run too, and the report says how many give the same word. The word stays seed 0's. **For the headline this is certain now,** because the lower end of L0 with the second descriptions is 0.0022. In D62's ten other streams it runs from 0.0034 to 0.0053, so seed 0 has the lowest of the eleven. That makes `most of the lead stays` a little harder and not easier.

**Lucky single drives.** A group of one drive matches a type perfectly in a draw that holds just that drive of the type. On P3 this alone sets the lower end of the printed lead (D62, section 6: 3.1% of draws). Rebuilt lists hold more such groups. For behaviour's stored list on P2 it never happens (D62), and for the rebuilt one it is not known. So for each stored and rebuilt one-tree list the report prints the share of draws with such a match, over all types together. If it is 2.5% or more in a cell that has a word, the word gets the clause "the interval's end rests on groups of one drive".

## 7. How wide, and how likely is `cannot tell`? (guesses of the first writer)

- L1 should be about as wide as the printed leads: 0.09 on P5, 0.18 on P3 and 0.10 on P2.
- C compares two lists of one signal (m23 and m40 excepted). I guess 0.06 to 0.10 wide on P2, about 0.04 to each side.
- With those widths, the headline reads `most of the lead stays` only if behaviour rises by less than about 0.002 or falls (0.013 for the first set alone). It reads `most of the lead goes` only if behaviour rises by about 0.04 or more. **Everything between is `cannot tell`,** also a rise of 0.01, with which about 80% of the lead would still be there at the point.
- If C is about 0.01, give or take 0.03, that makes **`cannot tell` about 45%, `most of the lead stays` about 40%, `most of the lead goes` about 15%**. Other fair spreads give 35% to 58% for `cannot tell`.
- So the plan can end in another word, but only on P2. **On the primary pool it reports sizes only.**

## 8. Checks before any new number is read

The program prints and stores no new number until the checks are done. **If 1, 4 or 5 fails, everything stops and the report gives the failure only. If 2 or 3 fails for a row on a pool, that row is left out there, and the report says so.** If B3-behaviour is left out on P2, there is no headline, and no other cell takes its place. The checks write one file that names the program's sha256. The parts that make new numbers refuse to run without it.

1. **Printed scores come back.** With the stored lists: every row's score and every printed lead of captions with its interval, on three pools and with both sets, equal `results/h28/read-*.json` and `round2/read-*.json` to within 1e-9. The order-free leads equal `order-free-*.json` in the same way.
2. **The trees are the right trees.** The features built here, sent through the recipe's own cuts, give the stored first ten groups again, all ten and in order, for every source list (window and whole-drive sources of m23 and m40 too). D38 and D44 found this for m23's and m40's sources on P3 and P2. For the other rows and for P5 it is not known.
3. **Every rebuilt list is right:** separate, holds every failing drive once, has exactly K(r) groups (the log excepted), sizes never rise. Each group of a rebuilt one-tree list lies inside, holds, or shares nothing with every stored group of that row.
4. **Nothing moves by itself.** The captions' own groups in the place of a row give a difference of exactly 0. A shuffle or a deal that is switched off gives the list and its score back.
5. **The chance levels come back.** The random medians of the stored lists on P5 lie within 0.001 of D54's and D55's (captions 0.0727, behaviour 0.0693, the log 0.0733). The mean leads under the matched deal of captions (both sets), m23, m40 and the log over behaviour equal D63's `results.json` to within 1e-9 on all three pools.

After the report a second reader recounts the main table with a program of their own.

## 9. Choices that could move the answer

Four alternatives are run. Each is printed beside the main one for all pools, with L0 where it changes, L1 and C.

| Choice | Main | Alternative that is run | Which way the main choice leans |
|---|---|---|---|
| Two trees into one (m23, m40) | Both signals side by side, one tree | **A1:** the first tree only (the last 12.5 s), cut once | Not known |
| A drive with several kinds of rule break (the log) | Its largest kind | **A2:** its rarest kind (the smallest stored group that names it), then sorted by size again | Not known. It takes drives out of the small kinds |
| Groups of one drive | Kept, each takes a place | **A3:** every tree is cut into K(r), K(r) + 1, ... groups until K(r) of them hold at least two drives. Drives left alone stay out and are counted, as the captions' program does with a drive that no group names. The log drops such groups. A tree that never gets there has no A3 list | Costs the rival places, so towards `stays`. A3 takes drives out of the rival's list, which the captions seldom do |
| Order of equal sizes | As each program does it | **A4:** the opposite order in the captions' lists (r37's `flip_ties`) and in every rebuilt list. Stored rivals stay as scored | Towards a larger L0 with the first descriptions. r37 measured captions over behaviour at +0.016, +0.047 and +0.045 in place of +0.021, +0.051 and +0.056 on P5, P3 and P2. For the second descriptions it is not known |
| Number of groups | K(r), run by run | None. It differs from 10 in 4 of 36 runs, and the headline's second set is the same read with 10 everywhere | If at all, for the rival: it gets a number that a language model chose after reading the failures |
| How a tree becomes separate groups | One cut of the row's own Ward tree | None. It matters: with average linkage one try fell from 0.310 to 0.061 (m17). That is another method and no longer the row's | See "Is one cut fair" in section 2 |
| Order | Largest first | None. The order-free side read shows how much hangs on it | For no row by design. A type with few failures comes late in every rebuilt list |
| PCA solver | The recipe's, seed 0 | None. D44 found m40's list on P2 to depend on it, and m23's not | Not known |
| Median over runs | The locked one | None. L0 and L1 share it, so C is not touched | Steadier captions, so a narrower L1 |
| Interval | The locked pair bootstrap | None but the ten streams of section 6 | Section 3 |
| Types | Each pool's locked primary units | None | None |

## 10. What will not be claimed

- Not that one signal is better than another. The tool that groups still differs, and so do the time windows and the number of runs.
- Not that the list rule causes a lead, or a part of it, here or in the study's test pools, on TF++ or on UniAD. Those lists are not here.
- Not that H28, H27 or H29 would read differently. The locked rule compares lists as they are.
- Not that a rebuilt row is a better method, or the best separate list that its signal could give. None joins the comparison table, `VARIANTS.md` or the count of tries.
- `cannot tell` and `no lead to read` are no sign that the list rule does not matter.
- The interval rule itself is shaky: on made-up pools it names false winners too often for lists of unlike shape (D67). Whether equal shapes repair that on real drives is not checked here.
- Both kinds of chance are a ruler and no test.

## 11. Guesses (guesses, not results)

Of the first writer:
1. Checks 1 to 5 pass on P3 and P2 (90%). Check 2 passes for all rows on P5 (75%).
2. B3-behaviour rises a little when rebuilt: C about +0.015 on P5 and +0.01 on P2, both intervals with 0 inside. So on P5 the lead of +0.021 becomes about +0.005.
3. The headline is `cannot tell` (45%).
4. m23 and `query-mean` fall when rebuilt, by about 0.03 on P5, because small groups that match a type move to late places. Captions then trail them less.
5. The log moves by less than 0.01 in the main rule.
6. With drives shuffled one by one, the chance part of C is smaller than 0.01 on P5 in every row.
7. Nested captions score lower than stored captions on P5, by 0.01 to 0.04.
8. The order-free side read on P5 says `most of the lead stays` (70%).

Of the second reader:

9. With pairs kept together, behaviour's chance level rises when it is rebuilt, on P5 and on P2 (70%), and by more than with drives shuffled (65%).
10. A3 gives the headline the same word as the main rule (65%).

## 12. What is written, and what stays private

- `results/h21/d72-one-grouping-rule/`: `run.py`, `results.json`, `report.md`, and `tests/test_d72_one_grouping_rule.py`. They hold scores, differences, intervals, chance levels, shares of draws over all types together, numbers of groups and group sizes.
- Not written: anything by failure type, the members of a rebuilt group, caption texts, words from them, names of caption groups, names of the log's kinds beside a number, features.
- **The scorer returns a number for each type with every score** (`per_unit`, `per_run_point`). The program drops these before it stores or prints anything. A test searches `results.json` for type names, drive ids, group names and any key by type, and fails if it finds one. The same search runs over `report.md` and over any log before it is committed.
- A check that fails prints its name and counts, and never a drive, a group name or a text. Errors of imported programs are caught and cut to that too.
- Features, trees, rebuilt lists and word weights stay in memory or in one temporary folder outside the clone, which is deleted at the end. The linked data folders are only read.
- The test uses made-up lists and features, so it runs without private data.
- Cost: a laptop, at most three processes, no cluster, no model call, no download. The work is split into parts (features and trees, checks, scores, chance, side reads), so that one command stays near two minutes.
- All rows, pools, both sets and all four alternatives are reported, whatever they show.

## 13. What the second reader changed (2026-12-29, before any program)

The second reader did not write the first version. They read the plan, the programs that it names, and the stored results that it quotes. With throwaway scripts they also read these facts from stored files: the printed leads; the number of groups, left-out drives, ties and groups of one drive in each caption run; the sizes of the stored groups of behaviour and the log; the number and order of the drives in the stored feature files; that H25's captions cover the failing drives of seed 24; and the chance levels that D63 and D64 stored. **No tree was built, no list was made and nothing was scored.** Every lead that section 3 prints with an interval equals the stored one.

**Facts that were wrong or missing**

| Point | Repair | Moves the words |
|---|---|---|
| "Before any program of this study reads a pool" cannot be true, because the study has read these pools many times | Now "before any D72 program" | No |
| H25's pool was left out because of "features of one layer only". All layers are stored | The true reasons: 200 drives, other captions, H21b chose m23 | No |
| "The captions' program does the same with a drive that is named twice." It keeps the first group in the model's order, not the largest | Sentence removed. The log's rule now also says that empty groups go and sizes are sorted again | No, but the log had two readings |
| The log "would be joined" if it had more groups than K | Removed. It never has more | No |
| "The captions' small groups are kept as well" did not say that no caption run holds a group of one drive, while behaviour's rebuilt lists must | Now said, and A3's word stands in the headline sentence. A3 also gets a rule for a tree that never has K groups of two drives | The main rule leans towards `stays`. A3 beside it takes the lean off the report |
| m40 and `img-mean-allseq` had no points for the second descriptions | Added | No |
| D64's read on P2 was not told | Added: without a language model as sorter the caption lead there is not above 0 | No. It is a warning beside the headline |
| D22 and `j09` were not named, and D67 was missing from the table of earlier work | Added | No |
| Section 5 waited for a check of D64 that has already passed for all six sets | Condition removed | No |
| "C compares two lists of one signal" is not true for m23 and m40, because two trees become one | Said in section 2 | No |
| "Fair to rows that were tuned with nested cuts?" was not asked | A paragraph in section 2 | None changed. The lean towards `stays` is now told |

**Rules that were changed**

| Point | Repair | Moves the words |
|---|---|---|
| `the list rule explains most of the lead` names a cause, and section 10 says that none is claimed | `most of the lead goes` and `most of the lead stays` | No |
| A lead of which more than half goes and which still lies above 0 read `cannot tell`, although it is told apart on both sides | A fifth word | Fewer `cannot tell`. In the headline almost impossible at the expected widths, in the order-free read possible |
| "The lead stays" could be read while a part of it clearly goes | A clause for that case | Weakens `stays` |
| The only ruler for chance broke pairs up and counted "same road" as signal. The first plan named this as a limit | D63's matched deal is now the main ruler, and D54's stands beside it. It was measured before D72 that the two disagree on the stored lists | No word uses either. It makes the chance part of the captions' stored lead larger and not smaller |
| Ties: the name order adds to the captions' lead with the first descriptions | A4 runs, so four alternatives in place of "at most three" | A4's L0 is smaller, so it leans towards `goes` or `no lead to read` |
| "The same words are given" for the order-free score did not say for which rows | Over behaviour only | Fewer words |
| Words for alternatives had no limit | Only where L0 lies above 0 | Fewer words |
| Groups of one drive can set the end of an interval by luck | Share of draws printed, and a clause at 2.5% | Weakens every word that rests on it, in both directions |
| "If a check fails" had two readings | Checks 1, 4 and 5 stop everything, 2 and 3 drop a row | No headline instead of a replaced one |
| Check 1 allowed 0.0001 | 1e-9. D62 got 5.6e-17 with the same files | No |
| Leaks: the scorer returns numbers by type with every call | Section 12 says what is dropped, and a test searches the outputs | No |
| Which tool sorts the captions stayed unequal without a read | Side read 5b, from D64's groups. Sizes only | No |
| H as a name beside H27 to H29 | G | No |

**Points that were looked at and left as they are**

| Point | Why no change | Direction |
|---|---|---|
| Matching K to the caption run | It is what the question asks, and K is 10 in 32 of 36 runs. The headline is read with K(r) and with 10 everywhere | If at all, for the rival |
| Making A3 the main rule | The question says "every failing drive in exactly one group", and A3 breaks that. Both are printed in one sentence | Main towards `stays` |
| Averaging over all orders of equal sizes | L0 would no longer be the printed lead. A4 shows the size of it | Main towards a larger L0 with the first descriptions |
| Tuning a tree for one cut | It would be fitted to drives whose answers are known | Main towards `stays` |
| The median over six caption runs | Locked, and the same in L0 and L1 | Main towards `stays`, by a narrower L1 |
| Fitting trees again in every draw | The locked interval keeps lists fixed, and L1 must be compared with L0 | All words but `cannot tell` a little too easy |
| P2 as the headline | It is the only cell with a lead to read over behaviour, the log, `query-mean` or m23. The first version already told that it was picked for its lead, and the direction is added | Towards `stays` |
| The same word needed from both sets | It stops a choice between two sets after the fact | Towards `cannot tell` |
| C on H21b, without captions | It would show what one cut does to behaviour on other drives of the same routes, but it says nothing about a caption lead, and it adds cells. It could be a later plan | None |
