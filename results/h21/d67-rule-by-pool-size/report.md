# D67: on made-up pools, more routes or a cleaner list mend the lead rule for some lists and not for others (report)

**Made-up data only.** Every failure and every group here was made by a program. No number below is a measurement on a real pool, and the words "not measured" stay in the paper. The plan is `docs/research/experiments/d67-rule-by-pool-size/protocol.md` (32361094). The only data
file opened is the test pools' route manifest, so this is no look at H28's pool.

**Two runs, both on 2026-12-28.** The first (14:38 to 14:56 PST) followed the plan. Then a second reader recounted it with a program of its own, and a third tried to break the reading. The second run (15:22 to 15:50 PST) was planned after both, so it is **post hoc**. The text on it is marked "second run". The section "What the recount and the attack
changed" lists every repair. A second recount and a second reader came after both runs, and the section "The second recount and the second reader" says what they found.

## Answer

| Question | Word fixed in the plan | In numbers |
|---|---|---|
| 1. Do more routes mend the rule? | First run: `size does not mend it`, with 7 failure types and with 2. **Second run: `it depends on the lists`** | With eight times the routes and no link in either list, the rule names a winner in 0% to 99.5% of tries. A fair rule does so in 5%. Where it lands depends on the number of wasted places, on whether the lists follow routes, and on the number of types |
| 2. Does a rival's list without wasted places mend it? | `a clean list does not mend it` | It helps in most cells. Without wasted places 18 of 26 are `fair enough`, with four 2 of 26. But at the real size a clean list still gives 18% and 33% at H29's shape, and 13% and 24% at UniAD's failure level. With eight times the routes as well, five of its six cells are below 5% and the sixth is 89%, for the rival |
| 3. Does the matched deal give wrong yeses? | `holds` | 4.8% of 16,384 readable tries, where 5% are due. This is weak news, because the deal is right by construction in these pools, and they cannot show the weak point that code audit r56 found (lists that follow failing base twins) |
| From what size does the matched deal find a 30% link? | 40 failing pairs behind the types, with 7 types and with 2 | With 2 types: 4% of tries at 10 pairs, 67% at 20, 99% at 40. With 7 types, 40 is the smallest size tried |
| Why does the rule name a winner at all? (second run) | `the two parts explain it` | List shape gives the score a chance level that is not 0, and it moves the interval above the lead. With both taken off, at most 5 of 600 tries name a winner in any cell |

**In one sentence:** a larger pool mends the rule for some lists and makes it worse for others, so its false-alarm rate has to be measured for the lists and the pool at hand.

**What not to quote.** No single rate from this report stands for "the rule". The rate is a property of the made-up lists.

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **unit** is a failure type that counts. The pairs **behind** the units have at least one failing drive with the object.
- The **caption row** has six runs of 8 to 10 separate groups. The **rival** is one list cut from a tree, so its groups are large and overlap. A place in it is **wasted** if its group holds one drive or nearly repeats an earlier group.
- **The rule** names a winner if the 95% interval of the captions' score minus the rival's lies on one side of 0. A **false winner** is named when neither list has a link to the failure types. A fair rule names one in 5% of tries.
- To **deal** is to hand the failing pairs out to the units again at random. In the **matched** deal only pairs with equally many failing drives trade places.
- A cell is `fair enough` if the 95% interval of its false winners lies below 10%, `not fair` if it lies above 10%, else `in between`.
- A **peel** is a first split of the rival's tree that takes off a single drive. 0, 1, 2 and 3 peels make 0, 1, 3 and 4 wasted places. The six stored lists have 1, 1, 2, 2, 4 and 4.
- The **chance level** is the mean lead that two lists get when the failing pairs are dealt to the units again. The **shift** is how far the middle of the 2,000 draws lies above the lead itself.

## Question 1: false winners by size

Tries of 600 in which the rule names a winner, all without a link. "r" marks cells in which the winner is the rival, and in all others it is the captions. No cell has both. Bold cells are `not fair` (76 or more), and * marks `in between`. A fair rule gives 30. Columns with 0 and 4 wasted places for 7 and 2 types are the first run's (A, C, B, D). All others
are the second run's.

| Types | Pairs behind them | Failing drives | Follow nothing, wasted places: 0 | 1 | 3 | 4 | Follow routes, wasted places: 0 | 1 | 3 | 4 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 40 | 357 | 23 | **192** | **359** | **372** | 37 | **345** | **515** | **548** |
| 7 | 80 | 714 | 0 | 32 | **223** | **366** | 3 | **258** | **556** | **590** |
| 7 | 160 | 1,428 | 21 r | 4 r | 0 | 18 | 0 | 37 | **422** | **587** |
| 7 | 320 | 2,856 | **535 r** | **545 r** | **411 r** | **327 r** | 28 r | 0 | 4 | **78** |
| 5 | 16 | 340 | **200** | **428** | **436** | **423** | **110** | **406** | **480** | **511** |
| 5 | 32 | 680 | **138** | **420** | **446** | **472** | **83** | **435** | **531** | **543** |
| 5 | 64 | 1,360 | 45 | **341** | **512** | **505** | 47 * | **444** | **574** | **581** |
| 5 | 128 | 2,720 | 0 | **115** | **438** | **547** | 9 | **341** | **586** | **597** |
| 2 | 10 | 357 | 25 | **111** | **242** | **295** | 20 | **142** | **358** | **433** |
| 2 | 20 | 714 | 0 | 28 | **154** | **222** | 5 | **96** | **312** | **464** |
| 2 | 40 | 1,428 | 0 | 0 | 18 | 63 * | 0 | 14 | **187** | **391** |
| 2 | 80 | 2,856 | 8 r | 5 r | 0 | 0 | 1 r | 2 | 16 | **107** |
| 2 | 10 | 837 | **142** | **421** | **540** | **531** | **77** | **340** | **518** | **518** |

The plan's words for question 1, read at each number of peels (second run):

| Types | Wasted places | Both kinds of lists | Lists that follow nothing | Lists that follow routes |
|---:|---:|---|---|---|
| 7 | 0 | `size does not mend it` | `size does not mend it` | `nothing to mend` |
| 7 | 1 | `size does not mend it` | `size does not mend it` | `size mends it` |
| 7 | 3 | `size does not mend it` | `size does not mend it` | `cannot tell` |
| 7 | 4 | `size does not mend it` | `size does not mend it` | `size does not mend it` |
| 5 | 0 | `cannot tell` | `size mends it` | `cannot tell` |
| 5 | 1, 3 and 4 | `size does not mend it` | `size does not mend it` | `size does not mend it` |
| 2 | 0 | `nothing to mend` | `nothing to mend` | `nothing to mend` |
| 2 | 1 | `size mends it` | `size mends it` | `size mends it` |
| 2 | 3 | `cannot tell` | `size mends it` | `cannot tell` |
| 2 | 4 | `size does not mend it` | `cannot tell` | `size does not mend it` |

- **The first run's word needs only one bad cell.** With 2 types it came from column D alone (4 wasted places). At the one wasted place that the gate chose, the same rule says `size mends it`. With 7 types it came from lists that follow nothing, and real lists follow routes. There, at one wasted place, the word is `size mends it` too.
- **With one wasted place and lists that follow routes, H29's shape is the worst at every size.** It has 5 types and few pairs behind them. The false winners stay at 68%, 73%, 74% and 57% at one, two, four and eight times the routes. H29 is the pool on which the paper shows a caption lead.
- **More routes can make a fair cell unfair.** With 7 types, no wasted place and lists that follow nothing, the rule goes from 4% to 89%, all for the rival.
- **The side depends on the shape.** At eight times the routes nearly all false winners are the rival's with 7 types, all are the captions' with 5, and most are the captions' with 2.
- **`fair enough` is often not fair.** Many cells have 0 of 600, where 30 are due. A pool near the point where the lead changes sides only looks fair.
- **There is no rule of thumb for a fair size.** The plan allows one only with `size mends it`, and at no size are all lists `fair enough`.

## Question 2: a clean list

Of the 26 cells at each number of wasted places, 18 are `fair enough` with none, 9 with one, 5 with three and 2 with four. In large pools it can fail to help. With lists that follow nothing, a clean list gives about as many false winners as one with wasted places, or more, for 7 types at sizes 4 and 8 and for 2 types at size 8.

At SimLingo's failure level and real size, a clean list gives 4% and 6% (7 types) or 4% and 3% (2 types). At H29's shape it gives 33% and 18%, and at UniAD's failure level 24% and 13%. The last number (77 of 600) is `not fair` by two tries, and the recount gives 12.5%. So a check for wasted places is worth having, and it does not replace a measured rate.

## Why size does not settle it

`results/h29/rehearsal-check/report.md` ("Cause 2: the rule") had measured two effects of list shape, each about +0.003 at H29's size. The first version of this report said that the cause was not looked for, which was wrong. The second run measures both in all 104 cells without a link.

| Taken off the interval | Cells that are `not fair`, of 104 | False winners, of 62,400 tries |
|---|---:|---:|
| Nothing (the rule) | 68 | see the table above |
| The shift | 56 | |
| The shift and the chance level | 0 | 90 (at most 5 of 600 in a cell) |

1. **The chance level is not 0.** The mean lead without a link lies between -0.0063 and +0.0261, and in every cell it equals the mean lead of dealt units to within 0.0007. Many small groups gain from lucky matches in a small pool, and few large groups gain in a large one. That is why the sign changes with size.
2. **The interval lies too high.** The middle of the draws is +0.001 to +0.011 above the lead in every cell, because a best match gains from noise. With 7 types, 4 wasted places, lists that follow routes and size 8, the mean lead is -0.0023, and yet the rule names the captions 78 times and the rival never.

**So part of question 1 is arithmetic.** An interval that narrows around a gap that is not 0 names a winner in the end. More routes help only where they also bring that gap near 0. This is not the known problem of too few groups to draw from, which more groups cure. Here the chance level differs between the two list shapes, and more pairs make the difference easier to see.

**This is no new rule for the study.** With both parts taken off, the rule names a winner in 0.1% of tries where 5% are due, so it is far too careful. It then misses real links in small pools (table below). The matched deal finds 587 of 600 in the first row, where this rule finds 427.

## Real links

**Added 2026-12-28 23:53 PST, from D69's check.** In these pools each failing drive has its own 30% chance to name its type, also among the six drives of one pair. If all drives of a pair name it together or not at all, the matched deal finds a 30% link less often: 66% of tries instead of about 90% at SimLingo's test-pool size, and 31% instead of 53% at H29's. Which case is nearer to real captions was not measured. See `results/h21/d69-smallest-usable-test/report.md`. No number below changes.

600 tries each. In column E only the captions have a link (30% of the failing drives with the object name their type), and the rival has 4 wasted places. In column F both lists have the same link. A cell of F gives tries that name the captions, then the rival.

| Types | Pairs | Failing drives | E: the rule | E: both parts taken off | F: 0 wasted | F: 1 wasted |
|---:|---:|---:|---:|---:|---:|---:|
| 7 | 40 | 357 | 572 | 427 | 238, 0 | 508, 0 |
| 7 | 80 | 714 | 600 | 600 | 305, 0 | 561, 0 |
| 7 | 160 | 1,428 | 600 | 600 | 406, 0 | 596, 0 |
| 7 | 320 | 2,856 | 600 | 600 | 500, 0 | 600, 0 |
| 5 | 16 | 340 | 515 | 37 | 263, 0 | 483, 0 |
| 5 | 32 | 680 | 565 | 328 | 294, 0 | 520, 0 |
| 5 | 64 | 1,360 | 593 | 574 | 373, 0 | 579, 0 |
| 5 | 128 | 2,720 | 600 | 600 | 462, 0 | 597, 0 |
| 2 | 10 | 357 | 472 | 21 | 82, 0 | 273, 0 |
| 2 | 20 | 714 | 573 | 118 | 113, 0 | 333, 0 |
| 2 | 40 | 1,428 | 599 | 437 | 181, 2 | 396, 0 |
| 2 | 80 | 2,856 | 600 | 572 | 230, 1 | 521, 0 |
| 2 | 10 | 837 | 531 | 0 | 185, 0 | 426, 0 |

**Two rows that follow the types equally well do not tie under this rule.** With a clean list it names the captions in 14% to 83% of tries, with one wasted place in 46% to 100%, and with four (first run, 7 and 2 types) in 83% to 100%. It names the rival in at most 2 of 600. Here more routes raise the rate. So a lead under this rule can come from the shape of the lists also when both hold the same signal.

**At H29's size column E does not show that the rule finds links.** Its 515 of 600 stands beside 511 for the same kind of lists without a link (5 types, 16 pairs, 4 wasted places, lists that follow routes).

## The matched deal (first run)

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
- The main deal gives 4.8% wrong yeses too (1,038 of 21,600). On the real SimLingo pools D63 found 3% to 20% for it. So these pools lack whatever made the main deal too generous there, and they cannot show that the matched deal is safe on real pools.
- A made-up twin fails without regard to its pair's failures or its type. So these pools cannot show what happens when lists follow failing base twins, which is where code audit r56 found small shares too often.

## The gate: made-up pools beside the printed numbers

For each shape, 60 made-up pools with 200 tries each. The number of peels was set by the printed mean lead alone.

| Pool | Wasted places: made-up, real | Mean lead: made-up, printed | Line 1, no signal, of 200: middle 90%, median | Real | Line 2, units dealt, of 200: middle 90%, median | Real |
|---|---|---|---|---:|---|---:|
| H28, seeds 27 to 31 | 0, 4 | +0.0021, +0.0020 | 3 to 47, 15 | 20 | 0 to 96, 2 | 4 |
| H28, seeds 27 to 29 | 0, 2 | +0.0045, +0.0048 | 5 to 56, 18 | 17 | 0 to 103, 6 | 11 |
| H28, seeds 30 and 31 | 1, 2 | +0.0054, +0.0073 | 25 to 99, 56 | 32 | 1 to 166, 52 | 18 |
| H29 | 1, 4 | +0.0082, +0.0089 | 112 to 169, 149 | **96, outside** | 10 to 200, 177 | 160 |

Both lines read `alike` by the fixed rule. That is weaker than it sounds:

- **Line 1 is one pool passed and one failed.** The three counts inside the range are H28's, and those pools share drives (seeds 27 to 31 hold the other two). H29 is the only separate pool, and its count is outside.
- **"Outside" is close to a coin flip.** The recount's 60 pools gave 85 to 168 for H29, with 96 inside, and in 360 of its pools 6.9% have 96 or fewer. When its 60 pools are drawn again, line 1 reads `alike` in 94% of cases. Both counts agree that the made-up pools are worse than H29's real drives at the median (144 to 149 against 96).
- **Line 2 is a weak test.** Its ranges run from 0 to 200 over the 60 pools, so nearly any count would pass.
- **The gate contradicts the lists with four wasted places.** With the real number of them, H28's seeds 27 to 31 would lean +0.0091 and not the printed +0.0020, and the rule would name a winner in 62% of tries (7 types, 40 pairs, lists that follow nothing), against 10% on the real drives. The gate chose 0 or 1 wasted place, and the real lists have 2 to 4. So read
  the columns with 3 and 4 as a worst case. The columns with 0 and 1 are the ones that the gate speaks for.

## Beside earlier work

| Study | What it found | Beside D67 |
|---|---|---|
| D65 (`power.txt`), H29's real lists, the pairs drawn one, two and three times over, captions without a link | False leads of captions that follow routes fall from 62% to 29% to 14%. For captions that follow nothing they fall from 14% to 1% | D67's lists at H29's shape do not fall like this with one wasted place or more. With none they fall from 18% to 1.5% at size 8. D65 kept the rival's real list, with its link, and D67's rival has no link. D65 is the only evidence here on real lists, and it is kinder to more routes than D67 |
| D66's made-up pools (its plan), 200 tries | No link: 0 to 1 at SimLingo's size, 43 to 88 at UniAD's | D67 gives 4% to 91% and 13% to 90% for the same totals |
| The rehearsal check | The rival in the captions' group sizes: 0 of 200 | The same cause: with equal shapes there is no chance level and no gap |

So two made-up models of the same published totals disagree widely. The rate depends on how the lists are made.

## What this changes in the paper

One sentence in Section 6, after "ours has none on the test pools", with its reason and its condition and no rate, and one paragraph with a small table in Appendix E. "Not measured" stays in the abstract, Finding 1, Figure 1's caption and Sections 3 and 4.1. No pre-registered word, headline or number changes.

**The paper's count of 63 post hoc checks stays.** It counts checks "of the dev pool and fresh seeds" that this paper reports. D67 opens no outcome, group or description of any pool, so it is not one of them, and it is no look at H28's pool.

Not used in the paper: a rule of thumb for a fair size (there is none), and the 89% alone (it is one cell).

## What the recount and the attack changed

| Found | Repair |
|---|---|
| The first word hung on four wasted places (2 types) or on lists that follow nothing (7 types). The gate had chosen none or one wasted place, and the grid had no column with one | Second run at 0, 1, 3 and 4 wasted places. The answer is now `it depends on the lists`. The title, the answer and the paper's clause say so |
| "No size up to 320 failing pairs made the rule fair" sounded general | Taken out. At no size are all lists `fair enough` |
| "The cause was not looked for" | Wrong. The section "Why size does not settle it" names the earlier measurement and extends it |
| The gate's three passes are one pool family, and H29's "outside" is chance-prone | Said in the gate section |
| The real lists' four wasted places contradict columns B and D | Said in the gate section, and those columns are called a worst case |
| D65, D66 and H29's own shape were missing | A section beside earlier work, and four pools of H29's shape in the second run |
| Column F had four wasted places only | F with 0 and 1 wasted place |
| "More routes move the false winners to the rival" held for 7 types only | Said by number of types |
| The clause planned for "a check for wasted groups" would have misled | Dropped. The report gives the numbers for and against |
| "Before any code or run" could not be proved for the plan's first amendment | The plan and its amendment were committed before any D67 code was **committed** and before any run. A scratch sketch came before the plan, and the program was on disk 83 seconds after the amendment |
| The word `holds` left out the matched deal's known weak point | Said in the answer and in the deal's section |

**What stood.** The recount used its own pools, lists, score, bootstrap, deals and seeds, with 3,000 tries a cell. Of 225 counts it compared, 6 differ at p < 0.05 and 1 at p < 0.01, where chance gives about 11 and 2. Every word of the first run came out the same. No threshold, cell or seed was found to have been chosen after a number.

## The second recount and the second reader

After both runs, a program written from the plan's text alone, with its own pools, lists, score, interval, deals and seeds, counted the second run again with 2,400 tries a cell. It covers 36 of the 143 cells: sizes 1 and 8 with 7, 5 and 2 types, none and one wasted place, four with lists that follow routes, and column E. At H29's shape it also has 1,200 tries a cell at sizes 2 and 4. Of 216 counts 4 differ at p < 0.05, where chance gives at most
about 11, and none at p < 0.01. No two 95% intervals lie apart. Its writer had seen a few totals of the second run before, so it was not fully blind, and it shares every choice of the plan. Cells with 3 wasted places have no second count. Nor do H29's lists that follow nothing with 4, and the second run's new cells at UniAD's failure level and at sizes 2 and 4 with 7 and 2 types.

- **One word is a close call.** With 5 types, no wasted place, lists that follow routes and size 4, the count is 47 of 600, and 45 would be `fair enough`. The recount gives 95 of 1,200 (7.9%, [6.5, 9.6]), which is `fair enough`. Then the two words `cannot tell` in the 5-type row without wasted places become `size mends it`. `it depends on the lists` stays.
- **Two cells are lucky draws.** At size 2 with 5 types, no wasted place and lists that follow routes, the 83 of 600 (13.8%) is low: this study's own program gives 17.9% on 1,800 new tries. In column F at H29's real size without wasted places, the 263 of 600 (43.8%) is high: 1,800 new tries give 35.2%. No word changes. The tables keep the counts of the run.

The second reader found no wrong number, and faults in the wording. The paper's sentence quoted 0% to 99.5%, whose top is a worst case that the gate contradicts. It now gives the reason and the condition. The paper now also says that all of D67 is post hoc, that the second run changed the first answer, and that it was planned with the critic's trial counts known. The numbers for a clean list were true
at the real size only, and the text here and in the paper now says so. "Pairs" in the first table is H28's 40. SimLingo's test pool has 32 failing pairs behind its types (`results/h21/d63-dealt-units-null/report.md`), and no 7-type cell uses 32.

## Limits

- **It says nothing about the rate on any real pool.** Only D66, on the test pools' own files, can.
- **Sizes 2 to 8 go beyond every real pool,** and the gate cannot check them. A real method may make other lists in a larger pool. Here the captions still make 8 to 10 groups and the rival ten places.
- **The second run was not blind.** Its plan prints the scratch counts that the critic had seen. They agree with it (345 against 351 of 600, and 37 against 35, for lists that follow routes with one wasted place and 7 types). The four pools of H29's shape had no such preview. The second recount covers most of their columns.
- **The rival's closeness matches no measured number.** Two failures of different pairs share its first group in 0.50 to 0.59 of cases. The nearest printed number, a shared logged infraction, is 0.34 to 0.39.
- **The columns of a row share their pools and deals,** so their counts are not independent.
- **Choices:** a rate per pair from Beta(0.8, 0.9), clumps by route, Dirichlet sizes, splits between a quarter and three quarters, links of 30%, and 10% as the line for `fair enough`. The recount took them over as written, so it shares any fault in them. The critic tried other group sizes, split ranges and group numbers on lists that follow nothing with 7 types at size 8, and the rival
  still won 50% to 98% of 100 tries each.
- Left out, as planned: the top-10 score, B3-infraction, other links, unequal types, and the rule on lists cut to their useful places.

## Checks

`tests/test_d67_rule_by_pool_size.py`, 22 tests on made-up data: the pools have the published totals, 0 to 3 peels give 0, 1, 3 and 4 wasted places, lists that follow routes are as close as the plan says, the manifest is the only data file that the first program opens (watched in a separate process), the rule has no favourite between two rows of the caption row's shape, the words
change at the plan's own limits, and the second program keeps the first one's pools and lists. `second.py` also stops if columns A to E do not give the first run's counts again. They did, in all nine pools.

The second run's lead, shift, interval ends and chance level were computed again in plain Python on six tries, with 2,000 draws and 199 deals each. All agree to the twelve printed decimals. That check shares the pools, the lists and the draws with the program, so it covers the scoring and not the pools.

## Commands and time

On four processes of a laptop (M5 Pro, measured, on mains power) the first run took about 18 minutes and the second 27. The second was planned at 17. Together that is 5 minutes over the 40 that were set for D67, and its longest step took 5.5 minutes where about 5 were allowed.

```bash
export OMP_NUM_THREADS=1 PYTHONPATH=src; D=results/h21/d67-rule-by-pool-size
for part in dial line1 line2 0 1 2 3 4 5 6 7 8; do python $D/run.py $part; done
for row in 0 1 2 3 4 5 6 7 8 9 10 11 12; do python $D/second.py $row; done
python $D/run.py read; python $D/second.py read     # the tables and the words
python -m pytest -q tests/test_d67_rule_by_pool_size.py
```

## Every cell of the first run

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
