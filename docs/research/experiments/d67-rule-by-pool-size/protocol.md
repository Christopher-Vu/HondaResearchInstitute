# D67: does a bigger pool, or a cleaner list, make the lead rule fair? On made-up pools only

**Made-up data, planned after every result it may stand beside.** Written 2026-12-28 at 14:32 PST and committed alone, before any D67 code is committed. No number that comes out of this study is a measurement on a real pool. It opens the test pools' route manifest and
no outcome, group or description file of any pool, so it is no look at H28's pool. It changes no pre-registered word and tunes no method.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Each is driven with several traffic seeds. A **unit** is a failure type that counts. The pairs **behind** the units are their pairs with at least one failing drive with the object.
- A **row** is one method's ranked list of groups of failing drives, and its first ten distinct groups count. The **caption row** has six runs of 8 to 10 separate groups. The **rival** stands for B3-behaviour: one list, cut from a tree, so its groups are large and overlap.
- A place is **wasted** if its group holds one drive or nearly repeats an earlier group (overlap above 0.95, D62's rule).
- **The rule** names a winner if the 95% interval of the caption row's score minus the rival's (2,000 draws of pairs) lies on one side of 0. A **false winner** is one that is named when neither list has any link to the failure types. A fair rule names one in 5% of tries, 2.5% on each side.
- To **deal** is to hand the failing pairs out to the units again at random. The **main** deal keeps each unit's number of failing pairs. In the **matched** deal only pairs with equally many failing drives trade places. The **share** is (deals with a lead at least as large, plus 1) over (deals plus 1).

## Question

The rule gives false leads in 69 of 600 tries on H28's drives and in 96 of 200 on H29's (Appendix E of the mock paper). **Would more routes mend it, would a rival's list without wasted places mend it, or neither?** And from what size can the matched deal be read in its place?

## Is it worth it? Yes for this question, no for the wide grid

| Asked | Already in the repository | Kept |
|---|---|---|
| How often does the rule fire at the test pools' sizes? | Yes, on made-up pools: 0 to 1, 0, and 43 to 88 of 200 (D66's plan). Only D66 can give the real rate | no |
| Does the shape of the lists cause it? | Yes: with equal group sizes it fires 0 of 200 times (`results/h29/rehearsal-check/report.md`) | no |
| Does a larger pool mend it when nothing is to be found? | **Only in part.** D65 redrew H29's pairs one to three times over, always against behaviour's real list, and counted leads of the captions only. They fell from 62% to 14%, or from 14% to 1% if the captions follow nothing, while the mean lead fell to about 0 | **yes** |
| Do wasted places cause it? | **No.** Why H28 and H29 differ (12% against 48%) "was not looked for". The paper asks for "a check for wasted groups", and nobody has shown that this mends the rule | **yes** |
| From what size does the matched deal give a reading and find a link? | Only at the three test sizes, in programs that are not committed | yes, in the same pools |

A referee who reads "a rule needs a measured false-alarm rate, and ours has none on the test pools" will ask whether a larger benchmark would do. The answer is one clause in Section 6, whatever it is.

**What I expect, from a formula and not from a run.** A random group that holds a share p of the failures scores about ps / (p + s - ps) on a unit that holds a share s. With s = 0.04 this is 0.030 for a group of 11% and 0.038 for one of 50%. So in a very large pool large groups win, and the lean should
go to the rival. In a small pool lucky matches favour many small groups, and the lean goes to the captions. D65's falling mean leads fit this. If it is so, more routes move the false winners from one side to the other, and a pool near the turning point only looks fair. That is why both sides count, and why the sizes go up to eight times.

## The made-up pools

One program makes every pool. All numbers below are published (the paper, the comparison table, `results/h29/rehearsal-check/report.md`) or are choices, and the choices are marked.

1. **Routes.** The test manifest's 17 types with 5 or 10 pairs, two routes a pair, six seeds (fewer in three pools of the gate). Every drive is scored, though the real pools lack a few. A pool of size c has c new pairs in the place of each one. Every new pair has its own luck, so it is a new route of the same type and not a copy of drives.
2. **Units.** Drawn at random among the types other than Wall. The types drawn must have enough pairs. They are given and not found by the admission rule, so that their number is fixed. The pairs behind them are dealt at random, at least two for each unit (three if there are only two seeds).
3. **Failures.** A pair behind a unit fails at a rate drawn from Beta(0.8, 0.9), as in H29's rehearsal, and is drawn again until one drive fails. A unit has at least 5 failing drives. All other failures, up to the published total, fall on the other drives, and each route has a
   weight Gamma(0.5) + 0.01, as in `made_up.py`. So failures come in clumps by route, as real ones do.
4. **The caption row.** A failing drive's text names its type with chance *link*, else its pair with chance 0.6, else nothing shared. Each run has 8, 9 or 10 groups with sizes from a Dirichlet(5) draw (choice), and sends each name to one group. Then two failures of one pair share a group in
   0.41 to 0.48 of cases and two others in 0.12 to 0.16. On H28 these are 0.36 to 0.49 and 0.11 to 0.13.
5. **The rival.** A failing drive gets a place on a line: its type's with chance *link*, else its pair's with chance 0.7, else its own. With 0.7, two failures of one pair have the same first group in 0.70 to 0.80 of cases and two others in 0.50 to 0.59. The nearest printed number is another one, how often they share a logged infraction: 0.66 to 0.77 and 0.34 to 0.39. The largest group is split again and again, at a
   random point between a quarter and three quarters (choice). The study's own list rule (`cache_methods.axes_from_partitions`, cuts 2, 3 and 5) turns the splits into ten places. **Wasted places** come from the first splits: a split that peels off a single drive gives a one-drive group and a
   near copy. Ward's method does this with odd drives. 0, 1, 2 or 3 peels give 0, 1, 3 or 4 wasted places. The six stored lists have 1, 1, 2, 2, 4 and 4.

**Scoring** uses the study's code, imported: `read.weighted` and `read.lead` of H29's `read.py`; `Table`, `shares` and `interval` of D63; and `unread` of D66. D63 imports `made_up.py`, which opens H28's stored caption file when it is loaded. So D67 puts two empty modules named `made_up` and `real_pool` in its place, the second with
H29's `read`. Tried: the import then opens no data file.

## First the gate: are these pools like the real ones?

Read before the grid, with only printed numbers on the real side.

| Pool | Units, pairs behind them, failing drives, seeds | Mean lead with no signal | Line 1: no signal, of 200 | Line 2: units dealt, of 200 |
|---|---|---:|---:|---:|
| H28, seeds 27 to 31 | 7, 40, 315, 5 | +0.0020 | 20 | 4 |
| H28, seeds 27 to 29 | 5, 27, 188, 3 | +0.0048 | 17 | 11 |
| H28, seeds 30 and 31 | 5, 33, 127, 2 | +0.0073 | 32 | 18 |
| H29 | 5, 16, 340, 6 | +0.0089 | 96 | 160 |

- **Setting one dial.** For each pool the number of peels (0 to 3) is the one whose mean lead over 300 made-up pools with no signal is nearest to the printed mean lead. The counts are not used for this. The chosen number is printed beside the pool's known wasted places.
- **Line 1.** 60 made-up pools of each shape, 200 tries each, done as on the real drives: the pool and the shape of both lists stay, and the drives in them are shuffled. Counted: tries with a lead of the captions.
- **Line 2.** The same, with lists that follow routes and no type, both kept, and the units dealt (main deal).
- **The word, for each line:** `alike` if at least three of the four real counts lie inside the middle 90% of the 60 made-up counts, **and** H29's shape has the highest median of the four. Otherwise `not alike`. If the pools were right, chance would still fail the first half in about 5% of cases. The second half asks
  whether the published totals and the peels explain why H29 is worse. All ranges are printed, because a very wide range passes easily.

Line 1 speaks for the grid's columns with no signal, and line 2 for those with routes only. **If a line reads `not alike`, no number from its columns goes into the paper's body.** The earlier tries make this likely enough to plan for: made-up pools came out too low in both earlier tries (`results/h29/rehearsal-check/report.md`, D66's plan).

## The grid

Nine pools, six seeds, 600 tries for each cell. Every try has a new pool, and the six columns share it.

| Units | Pairs behind them | Failing drives | Sizes | Stands for |
|---:|---|---|---|---|
| 7 | 40, 80, 160, 320 | 357, 714, 1428, 2856 | 1, 2, 4, 8 | SimLingo's test pool, with the pairs behind the units of H28's first pool |
| 2 | 10, 20, 40, 80 | the same | 1, 2, 4, 8 | the same with two types |
| 2 | 10 | 837 | 1 | UniAD's test pool, where most routes fail |

| Column | Link of captions, rival | Follows routes | Wasted places | What it is for |
|---|---|---|---:|---|
| A | 0, 0 | neither | 0 | false winners |
| B | 0, 0 | neither | 4 | false winners |
| C | 0, 0 | both | 0 | false winners |
| D | 0, 0 | both | 4 | false winners |
| E | 0.3, 0 | both | 4 | finding a real link (30%, as in D66's plan) |
| F | 0.3, 0.3 | both | 4 | both rows follow the types equally well: does the rule still name one? |

The number of types and the failure level each change once with the rest held. Size 1 with 7 units and size 4 with 2 units have the same 40 pairs. Left out: other levels of link and closeness, B3-infraction, the top-10 score, unequal types, and the rule on lists cut to their useful places.

**Counted in each cell, each with an exact 95% interval:**

1. tries in which the rule names the captions, tries in which it names the rival, and both together (`false winners` in A to D);
2. tries in which D66's test gives the matched deal `no reading`;
3. among the readable tries, those with a matched share of 0.05 or less, and among all tries those with a main share of 0.05 or less (199 deals of each kind, so the line is exact). In A to D this is the wrong yes, in E the found link;
4. the mean lead.

**Precision.** With 600 tries, 5% is known to [3.4%, 7.1%] and 50% to [45.9%, 54.1%].

**Seeds.** `numpy.random.default_rng` with [67, 0, pool, peels, try] for the dial, [67, line, pool, made-up pool] for the two lines, [67, 3, row, try] for the grid's pools and deals, and [67, 4, row, column, try] for its lists. The bootstrap keeps the study's seed 0. The program runs once. If it must run again after a repair, both outputs are reported.

## How to read it, fixed now

**A cell of A to D,** by the two sides together: `fair enough` if the interval lies below 10% (45 tries or fewer), `not fair` if it lies above 10% (76 or more), else `in between`. 10% is twice what is due (choice). A true 5% reads `fair enough` nearly always, and a true 15% reads `not fair` in 95% of cases.

| Question | Word | When |
|---|---|---|
| **1. More routes** (columns A to D, 7 units; the 2 units get their own word) | `size mends it` | all four columns are `fair enough` at sizes 4 and 8, and one or more is `not fair` at size 1 |
| | `size does not mend it` | one or more is `not fair` at size 8 |
| | `nothing to mend` | none is `not fair` at any size |
| | `cannot tell` | anything else |
| **2. A clean list** (all nine pools) | `a clean list mends it` | A and C are `fair enough` in every pool, and B or D is `not fair` in one or more |
| | `a clean list does not mend it` | A or C is `not fair` in one or more |
| | `nothing to mend`, `cannot tell` | as above |
| **3. The matched deal** (A to D, 36 cells) | `leaks` | the 99.9% interval of its wrong yes lies above 5% in one or more cells with 100 readable tries (99.9% because 36 cells are read) |
| | `holds` | otherwise |

- **The rule of thumb** is given only with `size mends it`: the smallest number of failing pairs from which every column is `fair enough` at that size and all larger ones. Without that word the sentence is "no size up to 320 failing pairs made it fair".
- **The matched deal's own size** is the smallest number of pairs at which E's found links, out of all tries, have an interval above 80% (500 tries or more), at that size and all larger ones. A try with `no reading` counts as not found. If there is none, the report says so.
- `holds` is weak news. In these pools pairs that fail equally often are alike by design, so the deal is right by construction. A `leaks` would point to a fault in the program first.
- E and F have no word. F's count is printed as "names a winner between two rows with the same link".
- If only one of the gate's lines is `alike`, questions 1 and 2 are read on its two columns alone, and the report says that the other two were left out.

## What each result changes in the paper

The words "not measured" in the abstract, the Finding 1 bullet, Figure 1's caption and Sections 3 and 4.1 **stay, whatever comes out**, because a made-up rate is no measurement on the test pools. Every clause below says "on made-up pools". The body is full, so each needs a cut that the main session chooses.

| Result | Sentence | Change |
|---|---|---|
| `size does not mend it` | Section 6, "A rule needs a measured false-alarm rate, and ours has none on the test pools" | One clause: "and more routes alone would not mend it: with eight times the routes, made-up pools without any link still give a winner in ...% of tries, where 5% are due". If the side changes, it says so |
| `size mends it` | The same | One clause: "on made-up pools it is fair from about ... failing pairs behind the types; H29 has 16 and UniAD at most 10" |
| `a clean list mends it` | Section 6, "a check for wasted groups, because beating it can be a weak bar" | One clause: "and on made-up pools the false winners go when no group is wasted" |
| `a clean list does not mend it` | The same | "but that check does not make the rule fair" |
| The deal's own size, and `no reading` at 2 units | Section 6, "One blind model with small units" | One clause on how many failing pairs a stricter shuffle needs with two types |
| `leaks`, after the program was checked | Appendix E, the matched deal's calibration | The rate, and a new look at how H29's share of 0.0005 is worded |
| `nothing to mend`, `cannot tell` | None in the body | One sentence in Appendix E |
| `not alike` in both lines | None in the body | One sentence in Appendix E: made-up pools with the published totals do not give the real drives' rates, so they cannot stand in for the test pools. The grid stays in the report, marked so |

A result that goes against what the paper would like, such as a deal that rarely finds a link, is printed in the same place.

## What this study cannot show

- **The rate on any real pool.** Only D66 can, on the test pools' own files.
- **That real pools change with size in this way.** The gate checks only the four stored sizes. Sizes 2 to 8 go beyond every real pool.
- **That wasted places cause H29's 96 of 200.** One dial is set by the mean lead, so a match shows that the explanation is enough and not that it is right.
- **Anything about another score, interval or kind of list.** A language model may make other groups in a larger pool. Here it still makes 8 to 10.
- **That captions do or do not follow failure types.** The link is put in by hand.
- **A new method.** Measuring a rule's false alarms at one's own sizes is old advice in econometrics, and this study only applies it. The papers were read in part or through a page tool, so none may be cited from this plan before it is read.

## Files, cost and order

`results/h21/d67-rule-by-pool-size/run.py`, its output, `report.md`, and `tests/test_d67_rule_by_pool_size.py`. The test checks four things: a made-up pool has the published totals, 0 and 3 peels give 0 and 4 wasted places, the manifest is the only data file that is opened, and the rule names the first or second row equally rarely if both have the
caption row's shape.

**Time (estimate).** One try was timed in a scratch sketch on this laptop (M5 Pro, one process): 0.036, 0.065, 0.123 and 0.255 s for 7 units at sizes 1, 2, 4 and 8, 0.021 and 0.175 s for 2 units at sizes 1 and 8, 0.040 s with 837 failing drives, and 2.5 s for one pool of the gate. On four processes that is about 6 minutes for the
gate and 13 for the grid, so about 19 minutes, and under 4 minutes for the longest row. The program takes the part to run (the gate's dial and lines, or one row of the grid) as its one argument, so that no step passes 5 minutes. It uses `OMP_NUM_THREADS=1`, and it is not started on battery below 40%.

**What was seen before this plan was written.** The sketch printed only seconds, group sizes, the number of wasted places, and how often two failures share a group. It scored leads to time them, and showed none. The numbers of D65 and D66 named above were known. So the choices of closeness and peels were made
to match published facts, and not to reach a rate.

**Order:** this plan, then the program and its test, then the gate, then the grid whatever the gate says, then the report. A second reader checks the report before a sentence of the paper changes.

## Added before the first run (2026-12-28, 14:36 PST, before any D67 code is committed and before any D67 number is known)

The plan left these points open, so the program could have been built in more than one way. They are fixed here. No word, threshold, grid cell or seed above changes.

| Open point | Fixed as | Why |
|---|---|---|
| Which failing drives have a type to name (columns E and F) | Only drives with the object. A failing twin names its pair with the usual chance, or nothing shared | A twin has no object, and the scorer counts no twin in a unit |
| The "other drives" on which the remaining failures fall | Every twin, and the drives with the object of types that are not units | A failing drive with the object of a unit's type would put its pair behind the unit, and the number of pairs would no longer be the published one |
| How the pairs behind the units are dealt | A random set of the drawn types' pairs, drawn again until every unit has its two (or three) | "At random, at least two for each unit" allows several ways |
| Where a split of the rival's largest group falls | At a random rank on the line. Drives at the same place stand side by side in random order, so a split can go through them. A peel takes a random drive | "At a random point" can mean a rank or a place |
| The order of a caption run's groups | Largest first, and an empty group is left out | As in the study's caption lists |
| What one lead of the dial is | One pool, one pair of lists, no shuffles: 300 leads for each number of peels | "300 made-up pools" |
| "Inside the middle 90%" and "the highest median" | Between the 5th and the 95th percentile of the 60 counts, ends included. H29's median must be above each of the other three, and a tie is not enough | A tie would say that the pools do not explain why H29 is worse |
| How the grid is read if neither line is `alike` | Both questions are read on all four columns, and the report says beside each word that no number goes into the body | The plan only says that the grid stays in the report, marked so |

## Second part, added after the result (2026-12-28, 15:22 PST, post hoc even for D67)

A recount with its own program agreed with the first run. A critic then tried to break the reading, and two of the objections need new numbers. This part was written after both, committed alone and before its code.

**What was wrong.** The gate chose 0 or 1 peel, and the grid has only 0 and 3. So the first word was read at a number of wasted places that the gate did not choose. And the report said that the cause "was not looked for", although `results/h29/rehearsal-check/report.md` (Cause 2) had measured it.

**What is already known, so this part is not blind.** The critic's scratch tries (other seeds, 100 to 600 a cell, not committed) had lists that follow routes with 1 peel. With 7 types a winner came in 351 of 600 tries at size 1, about 39% at size 2, 35 of 600 at size 4 and 0 of 600 at size 8. With 2 types it came in 141 of 600, about 16%, 18 of 600 and 1 of 600.
With both parts of the cause taken off, the rule named a winner in 0% to 1% of tries. I expect the same here.

**The run.** The nine pools of the grid, with the same made-up pools, and four more: 5 types with 16, 32, 64 and 128 pairs behind them and 340, 680, 1360 and 2720 failing drives (sizes 1, 2, 4 and 8), which is H29's published shape. 600 tries for each cell.

| Columns | Lists |
|---|---|
| Eight without a link | Both lists follow nothing, or both follow routes, each with 0, 1, 2 and 3 peels (0, 1, 3 and 4 wasted places). A, B, C and D are four of them. They keep their lists, so on the nine old pools their counts must come out as before, or the run stops |
| Three with a link | E as before. F with 0 and with 1 peel, because the first part had F with 3 peels only |

**Three counts for each cell,** each the tries in which the rule names the captions and in which it names the rival:

1. the rule as it is;
2. **without the shift:** the interval is moved so that the mean of its 2,000 draws lies on the lead itself. The **shift** is the mean of the draws minus the lead. It is not 0, because a best match gains from noise;
3. **without the shift and the chance level:** the interval is moved down by the **chance level** too. That is the mean lead that the same two lists get from 199 main deals of the same pool. The main deal is used because the matched one can move hardly any pair in the small pools.

The third count is not a new rule for the study. It says whether these two parts explain the false winners. Column E says whether a real link would still be found.

**Reading, fixed now.** A cell is `fair enough`, `not fair` or `in between` as in the plan.

| Question | Word | When |
|---|---|---|
| More routes, at each number of peels, for 7, 5 and 2 types | the plan's words for question 1 | read on the two columns with that number of peels, and also on each of the two alone |
| More routes, in all | `it depends on the lists` | the words differ between the numbers of peels or between the two kinds of lists |
| | the first part's word, without a condition | they are all the same |
| The cause | `the two parts explain it` | with both taken off, no cell without a link is `not fair` |
| | `the two parts do not explain it` | one or more is |

The words of the first part stay printed as they were read. If the answer is `it depends on the lists`, the title, the answer and every clause for the paper must name the condition, and no single rate may stand alone.

**Streams.** The pools keep [67, 3, row, try], with the new shapes as rows 9 to 12. A to E keep [67, 4, row, column, try]. New lists take [67, 5, row, column, try], and the deals [67, 6, row, try].

**Cost.** `second.py` in the same folder writes `second.json`, one row of pools a step. Timed on single tries, showing seconds only: about 17 minutes on four processes, the longest step under 4 minutes. The first run took 18.
