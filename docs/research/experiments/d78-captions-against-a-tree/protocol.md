# D78: what does the paper's own comparison cost, and what could its tests have found?

**Post hoc plan, made-up data and stored totals.** Written 2026-12-30 at 11:56 PST and committed alone, before any D78 program is committed and before any D78 count. **A critic repaired it on the same day (12:16 PST), still before any program and any count** (list at the end). It follows D77 (`results/h21/d77-scatter-of-leads/report.md`). It opens the test pools' route manifest and printed or stored totals, and no outcome, group or description of a real drive. So it is no look at H28's drives (the ledger `results/h21/m1-h28-posthoc-chain/ledger.md` stays at 35), and the raw data of H29, UniAD and the test pools stay closed. It changes no locked word. No number that comes out of it is a measurement on a real pool.

## Words

- **Pair, failure type, failing pairs, traffic seed, row, list, group, score, lead** are those of D77's plan. A lead is the captions' score minus the tree's.
- The **interval** is the study's 95% interval of a lead (2,000 draws of pairs, seed 0). The **rule** names the captions if the interval lies above 0, the tree if it lies below 0, and otherwise nobody.
- **Clean answer (D76):** at the same score the whole interval lies within 0.03 of 0, and with a true lead of 0.05 its lower end lies above 0. Each must happen in at least 800 of 1,000 tries.
- The **link** of a row is the share of its pairs whose failing drives with the object all name the type. It stands for what a row knows. All other drives name their pair with chance 0.6, or else nothing that another drive names.
- The **true lead** is the mean lead over new pools, texts and groups. It belongs to two ways of making rows and not to two given lists.
- The **matched shuffle** deals the types again among pairs with equally many failing drives (199 deals). It says yes if at most 5% of the deals reach the lead.

## The two questions

1. How many failing pairs does a clean answer take if the first row has the captions' form and the second a tree's form? What do the interval and the matched shuffle do there?
2. On pools with the printed totals of the study's own tests, how often does the rule find a true lead of 0.03, 0.05, 0.08 and 0.12, how often does it name a wrong row, and how much too large is a lead that it finds?

## Two traps, settled here

**"No lead" can mean two things**, because two unlike forms get unlike scores from the same knowledge (D71). Both are counted, and no table or sentence of D78 says "no lead" without one of the two names. (For two rows of one form, as in D76 and D77, they are the same thing.)

- **Same score.** The two links are set so that both rows have the same mean score over many pools. The true lead is 0. This is what an interval can test, and all counts of a clean answer, a miss or a false winner use it.
- **Same knowledge.** Both rows have the same link, and only the form differs. The true lead is then whatever the forms make of it. This tells how often the rule says "the captions" although the descriptions know no more. "Form" is all that makes the lists unlike here: six lists or one, how alike they are, the sizes of the groups, and separate or nested groups. D78 does not take these apart.

The price, N, `finds it`, `misses it`, `fair enough` and `not fair` speak of the expected score only, and a true lead of 0 is the same score there. Only the four words of the same knowledge (`the form alone names the captions` and the three beside it) speak of the other reading. Beside every share of them stands the share at the same score, because the rule names somebody there too, and only the difference can come from the form.

**"The tree's form" is two forms.** D77's tree is **one cut**: ten groups that share no drive. The behaviour row that the paper prints is **nested**: the same kind of tree, cut into 2, 3, 5, 6 and more groups, until ten different groups are listed. Every tree row here is therefore listed in both ways, from the same names and the same ten smallest groups. The one cut gives the word that joins D77's two prices. The nested list is the paper's own row, so its price is the price of the paper's own comparison, whichever of the two is larger.

## How the rows are made

The first program imports the functions of D77's `run.py` that are named here, and D76's counting. Stored values come from D77's `results.json`: `price_leaves` (0.0616667) and the m of `all five` on P5, P3 and P2 (0.074, 0.066, 0.045).

- **Captions:** `row_lists` with `Making(False, CAPTION_SIZES, m)`: six lists that nearly agree, group sizes of H28's runs 0 and 5 in turn by try. The row's score is the middle one of six.
- **Tree, one cut:** `tree_grouping`, then `placed`. One list of ten groups.
- **Tree, nested:** the ten groups of the same `tree_grouping`, numbered 0 to 9 from the largest wanted size to the smallest, are joined as below. D72's `results.json` stores the sizes of both lists on H28's pools, and these joins turn the ten sizes of the one cut into the ten printed sizes in every case. Groups stand in the order of the cuts, larger ones first within a cut, which is the study's own order (`axes_from_partitions` in `cache_methods.py`). Equal ones stand by their first drive, as in D77. An empty group, or one that is already listed, is left out. The real rule would then go on cutting until ten groups are listed, which these joins cannot do. So the share of lists with fewer than ten groups is printed for both forms and every pool.

| Tree | Sizes of the one cut | Nested list: groups that are joined, by cut (`/` starts the next cut) | Its sizes |
|---|---|---|---|
| P5 | 137, 60, 46, 42, 20, 6, 1, 1, 1, 1 | 0123678, 459 / 45, 9 / 0136, 2, 78 / 7, 8 / 0 | 288, 27, 26, 1, 240, 46, 2, 1, 1, 137 |
| P3 | 60, 40, 27, 27, 14, 13, 4, 1, 1, 1 | 012357, 4689 / 468, 9 / 0135, 2, 7 / 4, 68 / 015 | 168, 20, 19, 1, 140, 27, 1, 14, 5, 113 |
| P2 | 36, 21, 19, 13, 11, 10, 10, 4, 2, 1 | 01234579, 68 / 0134579, 2 / 013457, 6, 8, 9 / 03, 1457 | 115, 12, 96, 19, 95, 10, 2, 1, 49, 46 |

**Links for a wanted lead g.** On planting pools of their own, each form's mean score is taken at links 0, 0.1 to 1, made non-decreasing with a running maximum, and joined by straight lines. All forms use the same pools, both listings of a tree come from one draw, and all eleven links of a form use one random stream. The tree has link k, one of three **strengths** (0, 30%, 60%). The captions get the link at which their curve reaches the tree's score at k plus g. If the captions at link 0 already lie above that, they stay at 0 and the tree's link is raised until the gap is g (marked `tree raised`). If link 1 is too low, the lead is `not reachable`. In question 1 this counts as not found, as in D76. In question 2 the lead then gets the word `not reachable` and no share, because a lead that cannot exist is not missed. The **right row** is the one that truly leads.

**Check of the lead that was reached.** The true lead of a cell is the mean lead of its own tries. It gets the mark `off goal` if it is further from g than 0.002 (question 1) or 0.005 (question 2). Every cell is also counted **moved**: g minus the mean lead of the cell is added to each lead and to both ends of each interval, so that the true lead of these tries is exactly g. Question 1 takes its words from the counts as they are, as D76 did, with the moved ones beside them. If the moved counts give another N, the sentence with N says so, and if they give another word, the word is `at the line`. Question 2 takes its words from the moved counts, and a word that the counts as they are would change is `at the line`. Cells with the same knowledge are never moved, because their true lead is what the forms make of it.

**Does the interval aim at the true lead?** Not by itself. It keeps the lists and draws the pairs again, so it lies around the middle of those draws. For two rows made alike the two agree on average. For unlike rows they need not. In D77's stored cell with one seed and 320 pairs, where captions lead by 0.05 over captions that know nothing, the middle of the interval lies 0.0067 below the lead on average, and the half width is 0.0115. So for every cell, both forms and both readings, D78 prints the mean of (middle of the interval minus lead) and the misses on each side. A same-score cell gets the mark **`the interval leans`** if the exact 95% interval of a / (a + b) leaves out 50%, where a and b are the tries in which the rule names the captions and the tree, in the counts that give the cell its word. The mark stands beside every word that is read from this cell. A lean comes from the rule. It says nothing about what a row knows.

## Question 1: the price

**Pools:** D77's `price_plan` with ten types and all five features. m is D77's stored `price_leaves` (0.0617). Tree sizes are P5's, P3's and P2's in turn by try.

**Sizes:** with one seed 80, 120, 160, 200, 240, 320, 400, 560, 800 and 1,200 pairs, with six seeds 80, 160, 200, 320, 400, 560, 800 and 1,200. 1,000 tries a cell. 1,600 planting pools up to 400 pairs, 800 above.

**Leads counted in each try,** for each form of the tree and each strength: same score; a lead of 0.05; same knowledge with names drawn apart; and same knowledge with the very same names for both rows (a side line without a word). The rows are numbered, and each has one stream:

| Row | What it is |
|---|---|
| 0 to 2 | The tree with link 0, 30% and 60%, listed both ways from one draw. If a tree has to be raised, the same stream is read again with the higher link |
| 3 to 5 | Captions with the same three links (same knowledge) |
| 6 to 8, 9 to 11 | Captions with the score of the one cut, and with that of the nested list |
| 12 to 14, 15 to 17 | Captions 0.05 above the one cut, and above the nested list |
| 18 to 20 | Captions' groups over the names that rows 0 to 2 drew |

**N** is found as in D76: the smallest size at which "no lead" (same score) is clean and the lead of 0.05 is found in 800 of 1,000 tries, there and at every larger size, at all three strengths. The smaller of the two designs counts. D77's prices are 320 pairs for two caption rows and 560 for two one-cut trees.

| Word of the price, one for each form of the tree | When |
|---|---|
| `cheaper than two caption rows` | N is below 320 |
| `between the two forms` | N is from 320 to 560 |
| `dearer than two one-cut trees` | N is above 560, or there is none up to 1,200 |

**The grid is coarse.** An N means "above the next smaller size, and at most N". So with N = 320 the sentence says "in the same step of the grid as two caption rows", and with N = 560 "in the same step as two one-cut trees". Neither says that it is dearer or cheaper than they are. Two nested rows were never run, so the nested list's word sets it beside D77's two prices and not beside its own kind.

Mark `at the line`: a count from 775 to 824 at N or at the next smaller size, read the other way, would give another word. At those two sizes of the design that gave N, 2,000 more tries are printed beside it. The word uses the first 1,000.

**Printed beside the word:** each strength alone; each design; the looser reading and the honest interval of D76; the mean lead, spread and half width; and, without a word, the clean "no leads" with the same knowledge at every size, with the smallest size at which they reach 800 at all three strengths there and at every larger size.

**Does the interval hold the true lead?** Counted in all six cases (three strengths, at the same score and with a lead of 0.05). `keeps its promise at N` if all six counts are 930 or more, otherwise `does not keep it at N`; `at the line` if the lowest is from 914 to 945. The counts at 320 and 560 pairs are printed too. If there is no N, this and the next paragraph are read at 1,200.

**False winners of the matched shuffle,** same score, at N, 320 and 560 pairs, for each strength: D67's words for the share of readable tries with a yes for the captions. `fair enough` if its exact 95% interval ends below 10%, `not fair` if it starts above 10%, otherwise `in between`. A yes for the tree is counted beside it, and so are both kinds of yes with the same knowledge, without a word.

**Words of the same knowledge,** for each strength and form, from the tries in which the rule names the captions (a) or the tree (b):

| Word, checked in this order | When (exact 95% intervals) |
|---|---|
| `the form alone names the captions` | the interval of a starts above 2.5% of tries, and that of a / (a + b) above 50% |
| `the form alone names the tree` | the same with b |
| `named too often, no side` | the interval of a + b starts above 5% |
| `not shown to be named too often` | otherwise |

It is read at 320 and 560 pairs with both designs. If the four cells differ, the word is `depends on the size or the seeds`, and all four are printed. A cell is `at the line` if moving a or b by its own square root changes its word. The headline is the strength 60%.

## Question 2: tests of the study's own sizes

**This is no power computed from the observed effect.** Such a number puts the printed lead in the place of the true one, and then it only repeats what the interval already says. Here the true leads are 0, 0.03, 0.05, 0.08 and 0.12 for every pool. They were fixed before any count, they do not depend on what a test printed, and the word of a pool is read at 0.05 for all six. The printed lead is used once, to choose the cell for the mark `unlike the printed interval`. It sets no true lead, no strength and no word. The report must not call the share in the cell nearest to a printed lead "the power of that test". What is post hoc all the same: the sizes are those of tests that were already read, and the strength for the word leans on what those tests showed about behaviour. So every pool is counted at all three strengths, and a dependence on them has a mark (below).

| Pool | Types, pairs, failing drives, seeds | Printed lead and interval | The paper's word | Strength at which its word is read |
|---|---|---|---|---|
| H28, all five seeds (P5) | 7, 40, 315, 5 | +0.021 [-0.027, 0.062] | not shown | 60% |
| H28, seeds 27 to 29 (P3) | 5, 27, 188, 3 | +0.051 [-0.061, 0.121] | not shown | 60% |
| H28, seeds 30 and 31 (P2) | 5, 33, 127, 2 | +0.056 [0.013, 0.111] | above 0 | 60% |
| H29 | 5, 16, 340, 6 | +0.093 [0.035, 0.146] | replicates | 0 |
| SimLingo's test pool | 7, 32, 357, 6 | +0.038 [0.006, 0.077] | above 0 | 60% |
| UniAD | 2, 10, 837, 6 | +0.048 [0.010, 0.114] | above 0 | 0 |

TF++'s test pool (+0.103 [0.033, 0.143]) is left out, because its number of failing pairs is not public.

- **H28's pools:** D77's setting `all five` (`plan_of`, `makings_of`, its stored m), with the pool's own tree in every try.
- **The other three:** D77's `paper_plan` (features 3 and 4) with the lists of question 1. Where their other failures lie is not stored, so feature 5 is off. **The pairs of each type** follow D77's rule from H28's 17 stored type sizes. The numbers are 6, 3, 3, 2, 2 for 16 pairs and 8, 6, 5, 4, 4, 3, 2 for 32. They come from H28 and say nothing about how H29's pairs split, which stays unpublished. For UniAD it is 5 and 5, because the paper prints that each of its two types has 5 pairs and that its failing drives come from at most 10 (Appendix G). **The failing drives of a pair** come from public totals where there are any: 135 / 32 for SimLingo's test pool (135 from D71's plan, 32 pairs from the paper's Table 3; a = 1.107 in D77's feature 4) and 27 / 10 for UniAD (paper, Appendix G; a = 0.434). H29 has D77's mean value (1.035).
- **The tree is nested here,** as in the paper.
- **The strength for the word** is the one nearest to what is stored about behaviour. On H28's pools D77's links are 0.75, 0.61 and 0.58. On H29's drives behaviour scores 0.072 on real types and 0.078 on made-up ones, and on UniAD 0.95 times the score of random groups, so 0. For SimLingo's test pool it is 60%, because behaviour scores 2.10 times the random score there and because it has the model and the roads of H28. All three strengths are printed for every pool. **The strength matters much:** on H28's real drives D74 found a planted lead of 0.05 in 946, 692 and 681 of 1,000 tries if behaviour knows nothing and in 290, 205 and 192 if both rows know much. So if the word at 0.05 is not the same at all three strengths, the pool gets the mark `hangs on what behaviour knows`, and the sentence with the word names the other words too.
- **Leads:** same score (0), 0.03, 0.05, 0.08, 0.12; same knowledge; and beside them -0.05, where the tree truly leads. 2,000 tries a pool, 4,000 planting pools.
- **Lines that turn a choice round,** at the word's strength, with same score, same knowledge and 0.05: (a) the one cut in place of the nested list, all six pools; (b) pairs dealt evenly over the types, H29 (4, 3, 3, 3, 3, made up too) and SimLingo's test pool (5, 5, 5, 5, 4, 4, 4); (c) UniAD with 4 and 4 pairs and 27 / 8 failing drives a pair (a = 0.764), because its 10 pairs are "at most 10".

**Counted in each cell:** how often the rule names the captions and how often the tree, always apart, and from them the right row, the wrong row and any row; how often the interval holds the true lead; the middle of the interval minus the lead; the half width; the yes and the unreadable tries of the matched shuffle. Beside them stands how many times as often the captions are named with a true lead of 0.05 as at the same score (`few tries` if they are named in fewer than 10 tries there). This ratio compares two made-up worlds. It is not the chance that a printed lead is real.

**How much too large a found lead is.** For a cell with true lead g: take the tries, counted moved, in which the rule names the right row. The **exaggeration** is the mean of their leads divided by g. 1 means right on average, and 1.4 means 40% too large. Its standard error (the standard deviation of these leads, divided by the square root of their number and by g) and the mean excess in points of score (the mean minus g) stand beside it. With fewer than 50 such tries it says `few tries`. It has no word.

| Word | When (exact 95% interval of the share of 2,000 tries) |
|---|---|
| For each true lead: `finds it` | above 80% |
| `misses it at least every second time` | below 50% |
| `in between` | between 50% and 80% |
| `at the line` | it holds 50% or 80% |
| `not reachable` | link 1 of the captions is too low for the lead |
| Same score, any row named (5% are due) | `fair enough`, `not fair`, `in between`, as above (10%) |
| Same score, captions named (2.5% are due) | the same words with 5% in place of 10% |
| Same knowledge | the four words of question 1 |

Every yes of the paper names the captions, so a rule that errs on their side only must not hide behind the first of the two lines. **The word at the same score is the worse of the two** (`not fair`, then `in between`, then `fair enough`), and both shares are printed.

The headline of a pool is its word at 0.05, its word at the same score, and the smallest of the four leads that it finds (or "none up to 0.12"). A turn-round line that changes a headline word is named in the same sentence.

**Is the made-up scatter right?** D77 matched the scatter of leads on H28's pools, and only for the one cut. Three marks say more:

- `nested list unlike H28's`: in D74's way of counting (`kept_leads`, 200 pools, 100 tries, 5 intervals, D77's links), the spread or half width of captions against the nested list lies outside 1/1.15 to 1.15 times D74's stored number on average over the three pools, or outside 1/1.3 to 1.3 on one; or the intervals of this count (1,000 a pool) name the captions, on average over the three pools, in less than half or more than twice as many tries as D74's did (139, 252 and 99 of 1,000, on average 163). The mark also stands beside the nested list's N. Stored spreads: 0.0131, 0.0194, 0.0166. Stored half widths: 0.0381, 0.0580, 0.0446. The mean lead stands beside 0.0177, 0.0259 and 0.0154.
- `unlike the printed interval`: a pool's printed half width (0.0445, 0.091, 0.049, 0.0555, 0.0355, 0.052 in the table's order) lies outside the middle 95% of the half widths in the cell whose true lead is nearest to the printed lead (0.03, 0.05, 0.05, 0.08, 0.03, 0.05). Each pool has this mark by luck in 5% of cases, so at least one of six has it in about a quarter.
- `false winners unlike the real drives'`: the paper prints, for four of the pools, how often the rule names the captions on their real drives if no list holds a signal: 20, 17 and 32 of 200 tries on P5, P3 and P2, and 96 of 200 on H29's drives. The like count here is the same knowledge at link 0 with the nested list, 2,000 tries. The mark comes if the two exact 95% intervals do not overlap and one share is more than three times the other. (The real count moves single drives, and the made-up lists keep some pairs together. On H28's drives D74's counts with single drives and with pairs kept differ by up to 2.8 times on one pool, so a smaller gap would say little.) A pool with this mark gets no `fair enough`: its word at the same score is then `not known, unlike the real drives`.

For UniAD and SimLingo's test pool only the printed half width speaks about the scatter.

A mark does not stop the count. It stands in every sentence that uses the pool.

## Known before this plan

- By arithmetic on D77's stored means, one seed, 320 pairs, one cut: with the same knowledge the captions score 0.0145 more at 60%, 0.005 more at 30% and the same at 0. D77's spreads of a lead there (0.0116 between two caption rows, 0.0155 between two trees, at 60%) let one expect a price between the two.
- D74 counted captions against the printed behaviour list on H28's drives with all knowledge dealt away, and pairs kept whole: the captions were named in 139, 252 and 99 of 1,000 tries, and in 9, 10 and 1 against the one cut. So the words of the same knowledge at strength 0 are partly known. With both rows knowing much and a planted lead of 0.05 the rule found 290, 205 and 192 of 1,000 (0.10: 740, 538 and 564), and with captions alone knowing something 946, 692 and 681. With both knowing equally much it named the captions in 15, 21 and 36 tries and behaviour in 14, 54 and 8. Its planting gives each type a group of its own, so the numbers will not be the same. But for H28's pools the words at 0.05 are partly known.
- On H29's real drives the rule reads `replicates` in 96 of 200 tries without a signal in either list, with a mean lead of 0.009, and in 160 of 200 if the failing pairs are dealt into random units. H29's plan expected `replicates` with a chance of 0.82 to 0.93 for a true lead near 0.10.

## What each result changes in the paper

The main session writes the paper. Every sentence says "on made-up pools (post hoc)".

| Place | Result | Change |
|---|---|---|
| Section 6, page 9 | any price | "captions against a tree was not run" becomes N for the nested list, or "more than 1,200", as the price of the paper's own comparison, with N for one cut of the tree beside it. A mark of the nested list stands in the same sentence |
| Section 6 | `the form alone names the captions` at 60% | One sentence: if descriptions and behaviour name the types of equally many pairs, the rule still names the captions in x% of tries with 320 pairs and y% with 560, where it names them in u% and v% if both rows score the same. With another word: "the form alone is not shown to do this" |
| Section 4 and Appendix E.1, H28's pools | all | D74's counts on H28's real drives come first (a lead of 0.05 found in 290, 205 and 192 of 1,000 tries if both rows know much). D78 adds the leads that D74 did not plant and the exaggeration. If D74's count would get another word at 0.05 by the limits above, the sentence says that the two disagree, and D74's stands |
| Section 4, H28 ("not shown") | word at 0.05 | `misses it`: the test misses a true lead of 0.05 in x% of tries, so "not shown" says little. `finds it`: a real test that scatters like this would probably have shown a lead of 0.05, if there was one. Otherwise only the share |
| Section 4, H29, and the "yes" on SimLingo's test pool, UniAD and seeds 30 and 31 | word at the same score, ratio to 0.05, exaggeration | `not fair`: the yes is weak evidence at this size. `fair enough`: the paper may say so for made-up pools with these totals. For H29 and for seeds 30 and 31 the counts on their real drives (96 and 32 of 200 without a signal) stand first and are never replaced. In all cases the exaggeration at 0.05 stands beside the printed lead, and the printed lead is not corrected by it |
| Finding 2 (Section 4.2) | same knowledge in question 2 | `the form alone names the captions` on a pool: its lead is by itself no evidence that the descriptions know more |
| Appendix E.3 | all | D76's "Captions against such a row was not run" and D77's "so its price is not known" get the table of question 1; a table of question 2 follows, with marks and turn-round lines |
| Appendix G, "One blind model with small units" | UniAD's row | Its finds, its false winners, and that its scatter is not known |
| Appendix G, "Untested interval coverage" | coverage | The counts for captions against a tree, and for the six sizes |

The four leads, the two readings and the wrong row are printed for all six pools, whatever they say. A low share of finds is printed as plainly as a high one. No result turns a "not shown" into "no lead", or a "yes" into "no".

## Checks before the counts. If one of a to e fails, nothing further runs

- **a. Old numbers, exactly.** D77's cell "1 seeds, 10 types, 320 pairs" is run again with D77's streams, stored links and stored m. Every stored count of both forms must come back exactly (for example 1,000, 993 and 812 clean for captions, 1,000, 985 and 708 for the tree), and every mean lead to 0.000000000001. The draws are the same, so luck is no excuse.
- **b. Old numbers, within luck.** D78's own planting, tries and counting, with captions against captions at 320 pairs and one cut against one cut at 560 (one seed, new streams): counted by D76's `cell_counts`, each clean count, each coverage, each yes of two equal rows and each find moved to exactly 0.05 lies within 4 standard errors (of a difference of two counts, from their common share) of D77's stored one. (30 counts; one would fail by luck in about 1 of 500 such checks.)
- **c. The nested list.** From groups with the stored sizes the joins give the stored sizes in order. Every group is one of the one cut's groups or a union of them, and two groups share no drive or one lies inside the other.
- **d. The scorer.** On 20 test pools the leads and intervals with both forms of the tree equal those of H29's reader (`d67.read`) to 0.000000000001.
- **e. The pools** have the printed types, pairs, failing drives and seeds, and for UniAD and SimLingo's test pool the mean number of failing drives of a pair is within 3% of the printed one on 2,000 test pools.
- **f. Printed, stops nothing:** the lift of both forms (score minus the mean of matched deals) at D77's links beside the stored ones on P5, P3 and P2: 0.0665, 0.0602, 0.0759 for the one cut and 0.0474, 0.0415, 0.0571 for the nested list (D72's score minus its `pairs_kept` chance).

After the counts, a same-score cell whose mean lead is more than 4 standard errors from 0 (tries and planting pools together) is a fault to explain, and not a result. An `off goal` mark alone can be luck at small sizes.

## Random numbers

`numpy.random.default_rng` with lists that start with 78. Question 1: [78, 1, seeds, types, pairs, try] for the pool and its deals, [78, 2, row, seeds, types, pairs, try] for a row's names and groups, [78, 3, ...] and [78, 4, form, ...] for planting pools and lists. Question 2: [78, 5, pool, try], [78, 6, row, pool, try], [78, 7, ...] and [78, 8, form, ...] in the same way, and turn-round lines have pool numbers of their own. A row's number in question 1 is that of the table there. In question 2 rows 0 to 2 are the trees, 3 to 5 the same knowledge, then six blocks of three for the wanted leads 0, 0.03, 0.05, 0.08, 0.12 and -0.05, always in the order of the strengths, then the rows of the turn-round lines. Pools have the numbers 0 to 5 in the order of the table, line b 6 and 7, line c 8. [78, 9, ...] is for D74's way, [78, 10, ...] for check f. The extra tries go on from number 1,000. Tests and checks b and e use first numbers 7800 to 7819, the timing sketch used 7899, the second program uses 7878. The interval keeps seed 0. Each part is run once. If a repair makes a second run needed, both are reported.

## Second program

Another agent writes it from this plan alone, before it opens the first program, its results or the report. It may import the study's scorer and what D77's `second.py` has (that program built pools and lists apart from `run.py`), and it writes the nested list, the links and the counts itself. It counts again:

- question 1, both forms of the tree, one seed and six: N of that design and the next smaller size (if there is no N, the two largest), with same score and 0.05; and same knowledge at 320 and 560 pairs, 1,000 tries each;
- question 2, all six pools with the nested list at the word's strength: same score, same knowledge, 0.03, 0.05, 0.08 and 0.12 with the exaggeration, 2,000 tries each; the same knowledge at link 0 for H28's pools and H29's; and D74's way.

It **agrees** if each word is the same, or the counts on which it hangs are at the line in one of the programs, and if each count's exact 95% interval overlaps the first program's. An exaggeration agrees if the two lie within 4 of their common standard errors. Every disagreement is printed, and the report gives no word that the second program counted and does not share. A word or mark that only the first program counted (other strengths, turn-round lines, other sizes) carries "one program" and stands in no sentence of the paper alone.

## Files, order and cost

`results/h21/d78-captions-against-a-tree/run.py`, `results.json`, `second.py`, `second.json`, `report.md`, and `tests/test_d78_captions_against_a_tree.py`. Commits: this plan alone, a critic's repairs, program and tests, counts, second program, report. A part is one file in a folder outside the repository (250 tries or 200 planting pools), so a stopped run goes on. Before a part starts again, one checks whether its file is still changing. At most two processes, `OMP_NUM_THREADS=1`, 0 SU, no paid call.

**Timing sketch** (2026-12-30, 11:50 to 11:54 PST, one process on this laptop, outside the repository). It printed seconds, the values a, the type sizes of D77's rule, and that the joins above give the stored sizes. It printed no score, lead, spread or count. The critic timed it again at 12:13 PST with all 21 rows of question 1 (the first sketch had left out the three rows with the very same names). The table has these times.

| Part | Measured | Minutes for one process |
|---|---|---:|
| Question 1, 1 seed | 0.057 s a try at 80 pairs to 0.123 s at 1,200; a planting pool 0.005 to 0.034 s | 15 |
| Question 1, 6 seeds | 0.062 to 0.209 s; 0.009 to 0.109 s | 21 |
| Question 2, six pools, with line a | 0.037 to 0.074 s a try; a planting pool 0.004 to 0.009 s | 14 |
| D74's way | three shapes | 0.2 |
| Extra tries at N, lines b and c, checks | not timed, from the numbers above | 17 |

That is about 67 minutes for one process, so **about 34 minutes on two**. If the forecast after the checks says more than 45 minutes on two, these go first, in this order: 1,200 pairs with six seeds (then "none up to 800" there), the extra tries, the side line with the very same names.

## Guesses, made before any count

- Price against the one cut: `between the two forms` 85%, `dearer` 14%. N is 400: 60%. Price against the nested list: `between` 55%, `dearer` 43%. The nested list is at least as dear as the one cut: 80%.
- The interval keeps its promise at N: 4%.
- The matched shuffle is `not fair` at 60% and 320 pairs, same score: 90%.
- Same knowledge at 60%: `the form alone names the captions` against the one cut 85%, against the nested list 92%. At 0 against the one cut `not shown to be named too often`: 75%.
- Same knowledge in question 2, at the word's strength: `the form alone names the captions` on at least three of the six pools: 70%.
- A true lead of 0.05: `misses it at least every second time` on at least four of six pools: 75%. On H29: 60%. A lead of 0.12: `finds it` on at least three pools: 60%.
- At the same score: `fair enough` on at least four pools: 60%. The wrong row is named in more than 2.5% of tries at a true lead of 0.03 on any pool: 25%.
- The exaggeration at a true lead of 0.05 is at least 1.3 on at least four pools: 75%.
- At least one of the six pools is `unlike the printed interval`: 50%. The nested list is `unlike H28's`: 45%.

The critic's guesses for what the repairs added, made with the same knowledge: `hangs on what behaviour knows` on at least three pools 75%; `false winners unlike the real drives'` on H29 60%, on at least one of H28's pools 35%; `the interval leans` against the nested list at 60%, 320 pairs and one seed 35%; the word at the same score is worse for the captions alone than for any row on at least one pool 40%.

## What D78 cannot show

- **How leads scatter on UniAD, H29's drives and SimLingo's test pool is not known.** Their made-up pools borrow the lists, the type sizes and part of the failures from H28. Only the printed half width can speak against them, and one number from one pool is weak. So their shares are "for a made-up pool with these totals", and never the power of the real test.
- **Nothing about a true lead on a real pool.** The mean excess of a found lead is an average over made-up tries, so no printed lead is corrected with it.
- **A true lead here is one between two methods:** new pools, texts and groups in every try. The interval draws pairs again and keeps the lists. That is one reason why it may hold the true lead too seldom, and D78 does not test the reason.
- **What the rows of a real test knew is not known.** The strength is the largest choice of question 2, and the word at one strength is no fact about the test.
- **The made-up nested lists can be shorter than ten groups,** where the real rule would go on cutting.
- **"Knows as much" means the link.** A real row can know part of a type, or its roads. A pair is named as a whole or not at all, and two types can fall into one group by chance.
- **The joins come from three trees on drives that overlap.** Another tree would be listed in another way. The sizes fit these joins, but the stored totals do not prove that they are the only ones that fit.
- **Copies.** Sizes above Fail2Drive's 65 pairs in its ten largest types are made of copied routes, as in D76 and D77.
- **No cause.** The features were chosen after the gap in D76 was known, and D78 does not say why a price or a share is what it is.

## Changes to this plan: the critic's repairs, 2026-12-30, before any program

No D78 number was seen. The critic held every quoted number against its stored file or the paper (D71, D72, D74, D76, D77, the paper's source and H29's rehearsal check), worked out the joins and the values a again, and timed the work (seconds only). **All of them agree, but for one rounding** (0.0665 stood as 0.067). The limits of the three price words and of all other words that were there, the sizes, the strengths, the leads and the numbers of tries are as they were.

| No. | What was wrong | Repair | Direction |
|---|---|---|---|
| 1 | The plan did not say why question 2 is no power computed from the observed effect, which is the first thing that a referee would say | A paragraph says it, names the one place where a printed lead is used, and forbids to call the share at the nearest lead "the power of that test" | None |
| 2 | One sentence could be read as a statement about H29's unpublished split | It now says that the numbers say nothing about it | None |
| 3 | The larger N would have been called the price of the paper's comparison, so the name hung on the result | The nested list is the paper's row, so its N has that name in any case | The number can fall if the one cut is dearer |
| 4 | The true lead and the lead that the interval aims at were taken for one thing. For unlike rows they can differ (0.0067 in a stored cell of D77) | The middle of the interval minus the lead is printed for every cell, with the misses on each side and the mark `the interval leans` | No word moves. More marks |
| 5 | "Too large" was "minus the true lead and divided by it" in one place and "1.3 times" in another, and it was open which true lead and which tries were meant | One definition, on the moved counts, with its standard error | None known |
| 6 | It was open if the words of question 2 come from the counts as they are or from the moved ones | The moved ones. Another word from the others is `at the line` | More `at the line` |
| 7 | A lead that link 1 cannot reach would have counted as missed in question 2 | It has the word `not reachable` | Fewer `misses it` |
| 8 | `fair enough` allows 10% for any row, so a rule that names the captions in 9% of tries, where 2.5% are due, would have passed | A second line for the captions alone (5%), and the worse word stands | Fewer `fair enough` |
| 9 | "Nothing else that is printed" was said to speak about H29. But the paper prints that the rule names the captions in 96 of 200 tries without a signal on H29's real drives, and in 20, 17 and 32 on H28's pools | A mark that compares the made-up count with these four. With it a pool gets no `fair enough`. The real counts always stand first in the paper | Fewer `fair enough`, most of all for H29 |
| 10 | The scatter check of the nested list did not look at what the rule does | D74's 139, 252 and 99 are compared too, and the mark also stands beside the nested N | More marks |
| 11 | The strength was chosen from what the tests showed, and D74's stored counts say that it decides most (946 against 290 finds on P5). The plan did not list them | They are listed. The mark `hangs on what behaviour knows` stands in the sentence with the word | Weaker words |
| 12 | D74 already has this count on H28's real drives, and the plan would have put made-up numbers in its place | D74's count comes first for H28's pools, and a disagreement is printed | None for D78's words |
| 13 | The share with the same knowledge stood alone. The rule names somebody at the same score too, so the whole share would have been laid at the form's door | The share at the same score stands beside it, in the paper's sentence too. "No lead" never stands without the name of its reading | None. The sentence gets weaker |
| 14 | N = 320 would have read `between the two forms` although it lies in the same step of the grid as D77's 320. `dearer than two trees` could be read as two nested rows | The sentence names the step. The word says "one-cut trees" | Weaker sentences at the two edges |
| 15 | The price had only one of the two readings | Clean counts with the same knowledge are printed at every size, without a word | None |
| 16 | The second program did not count 0.03 and 0.08, on which the headline "smallest lead that it finds" hangs | It counts all four leads, the exaggeration, link 0 and D74's way. Words of one program are marked | Fewer words if the programs disagree |
| 17 | Open spots at which two programs could differ: numbers of the rows and pools, equal groups in the nested list, lists shorter than ten, the even splits, the stored values of m, the standard error of check b | Each is fixed in the text | None known |

**What the critic could not repair.** (a) How leads scatter on UniAD and on SimLingo's test pool has one printed number each to speak for it. (b) The strength for the word of a test cannot be measured from what is printed. (c) The joins are one way to turn a one-cut list into a nested list, taken from three trees on drives that overlap. (d) H28's words at 0.05 are partly known from D74, so they are weak evidence for the guesses.
