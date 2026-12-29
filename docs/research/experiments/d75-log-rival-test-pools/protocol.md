# D75: do captions rank above the infraction log on the three test pools, on equal terms? (added to the one command for Chris)

**Post hoc for the test pools.** Written 2026-12-29 at 06:22 PST and committed before any D75 program. The scores of all three pools are known, and on SimLingo and TF++ it is also known that the captions' lead over the log includes 0. So nothing here is a test, and no pre-registered word changes.
The plan covers concern 532 of `results/h21/review-20261229-r73.md` ("No comparison on equal terms against the infraction log on the test pools, and no interval at all on UniAD"). It copies the form of D66 and D73 (`docs/research/experiments/d66-test-pool-checks/protocol.md`, `docs/research/experiments/d73-list-rule-test-pools/protocol.md`).

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **type** is a failure type that counts on a pool. A **pool** is one model's drives.
- A **row** is one method's ranked **list** of groups of failing drives. Only the first ten different groups count. The **caption row** has six **runs**: a language model sorted the same descriptions six times.
- The **log** is the row B3-infraction. A failing drive's log says which **kinds** of rule were broken (a crash, a red light, and so on). The row has one group for each kind, with all failing drives that broke it, and one group for failures without any. A drive with two kinds stands in two groups. The largest group is first, and equal sizes go by name. It needs no model.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree of groups that is cut into 2, 3, 5 and more parts. The captions' lists are separate. The log's list is neither.
- The **score** is the study's locked one, and a **lead** is the captions' score minus the log's. Its 95% **interval** comes from 2,000 draws of the pairs, with the lists kept as they are.
- **Dealt units** means that the failing pairs are handed out to the types again at random. In the **matched** deal only pairs with equally many failing drives trade places (D63). The **share** is how often a deal gives a lead at least as large.

## Question

Do the captions rank above the log on each test pool: with the printed lists, and with both lists in one form? How often is one of the two rows named the winner there when nothing is to be found?

**What is known.** The scores are 0.169 and 0.147 on SimLingo, 0.169 and 0.106 on TF++, and 0.077 and 0.044 on UniAD (captions, log). `docs/research/comparison-table.md` records a tie on TF++, and on SimLingo the log is not among the rows that captions rank above. No interval of this lead was ever printed, and on UniAD nothing is recorded at all.
D72 gave the log a separate list on H28's drives: the log rose by 0.024 to 0.033, and there the captions were below it at the point (all intervals held 0). Nobody has made a nested list from the log.

## Which files hold the log (read in committed scripts only, nothing opened)

`TFPP` is Chris's `hri-tfpp` clone, `DEV` his `hri-dev` clone, and `$U` is `results/savio/f2d-views/uniad-test-final-20261122-1744`.

| | SimLingo | TF++ | UniAD, final read |
|---|---|---|---|
| The log's list as it was scored. **New: D66 and D73 do not open it** | `TFPP/results/savio/f2d-dev/simlingo/sprint/b3_infraction.json` | `TFPP/results/savio/f2d-heldout/tfpp/b3_infraction.json` | `DEV/$U/rows/b3_infraction.json` |
| Named by | `f2d-views-caption/score_simlingo.sh:25` | `f2d-views-caption/score_tfpp.sh:25` | `f2d-unpooled/uniad_read.sh:137` |
| The same kinds, drive by drive. **D73 opens it already** | the feature files of D73's plan, field `meta` | the same | the same |

- `b3_infractions.py` makes the list from two fields of a feature file: `route_id` and `meta` (`success`, `infractions`). D73's reader opens both fields. So the list can be made again if its own file is missing.
- **The program tries the stored list first, and then each of D73's feature files.** It takes the first list that passes the gate below. The output says which one, and names each file that did not serve.
- **If no list passes, only D75's part of that pool is left out.** D66's and D73's text is on the screen before D75 starts. If D75 fails as a whole, one line says so. So D75 cannot hold up the two others, and it is safe to add it to their command.
- The descriptions are needed for the nested form only. D73 opens them already. Without them way 2 is `not read`.
- **Assumption, not checked:** the files exist and are the ones that were scored.

## Gate, before a number is printed

1. The pool passed D66's gate and D73's check 1.
2. The log's score, and its lead over behaviour with its interval, must equal the record to three decimals: 0.147, +0.016 [-0.011, 0.051] on SimLingo; 0.106, +0.040 [0.013, 0.076] on TF++; 0.044, +0.015 [0.002, 0.042] on UniAD (`docs/research/comparison-table.md`; UniAD's score from `dashboard/src/data/final-read.json`).
3. Every new list of the log is separate or fits one tree, and holds every scored failing drive once in its own groups. The fast scorer that the counts below need gives every lead of the main lists to within 0.000000001.

## The lists

- **As printed.** Both lists as they were scored. The lead is **L0**.
- **From the same failures.** On TF++ the log's file holds failures that are not scored, because the captions saw only failures that repeat. There the drives that are not scored leave first, and the kinds are ranked again by size and name. Its L0 is printed beside the first one and has no word. The files decide whether this version exists, as in D73. Both ways below start from it. A drive's kinds are its own, so only the order of the log's groups can depend on this.
- **Way 1, both lists separate.** The captions' lists stay as they are. In the log each drive stays only in the largest group that names it (D72's rule, `one_kind_each`). The lead is **L1** of way 1.
- **Way 2, both lists nested.** Each row's groups of way 1 are joined step by step into a tree, and the tree is cut by behaviour's recipe. Whole groups are joined and none is split. The captions' groups are joined by the words of their descriptions (D73's lists, unchanged). The log's groups are joined by the kinds of their drives: each group stands at the mean of its drives' kinds, written as zeros and ones. The cuts are 2, 3, 5, 6 and so on, and they stop at the number of groups, because later cuts would only split a group by chance. The lead is **L1** of way 2.
- **What stays unequal.** A language model still sorts the captions and a rule sorts the log. The captions have nine or ten groups. The log has as many as there are kinds, 4 or 5 on H28's drives after way 1. **So way 2 leans towards the log:** ten places show all of its groups, and not all of the captions' groups.
- **Beside the main lists, on pools with a joint word, without a word of their own:** way 1 where a drive stays in the smallest group that names it (D72's second rule for the log); and way 1 where the log's kinds, as zeros and ones, go into one tree that is cut once into as many groups as the caption run has (D73's rule for behaviour). If one of them lies on another side of 0 than way 1, the report says so in the same sentence.

## The words, fixed now

| Word | Rule | Which pools |
|---|---|---|
| **Printed lead:** `above 0`, `includes 0`, `below 0` | Where the interval of L0 lies | All three |
| **Its deal:** `above dealt units` or not | D66's check 1 for L0, with its share. `no reading` by D66's rule | All three |
| **The log alone:** `follows the types` or `not shown to follow the types` | D66's line for one row, on the printed list | All three, or no reading |
| **Joint word:** `captions above both ways`, `captions above one way only (way n)`, `the log above both ways`, `the log above one way only (way n)`, `neither above`, `the ways disagree`, `cannot tell` | A row is above in a way if the interval of L1 lies on its side of 0. The ways disagree if each names another row. `cannot tell` if the pool has fewer than 4 types or a way is not read | SimLingo and TF++ |
| **The deal of each L1:** `above dealt units` or not | 5% or less of the matched deals give the row that is ahead at the point a lead at least as large | SimLingo and TF++ |
| **False winners:** `more often than 2.5%` or `not shown to be more often` | D66's rule: the exact 95% interval of the count lies above 2.5% (36 of 1,000 or more). One word for each row in each of the three forms | All three |

- **False winners without a signal.** 1,000 tries. The captions' groups are filled with random drives, by D66's function and with D66's random stream `[3, try]`, so they are the same random captions as in D66's line. The log's drives are shuffled (stream `[75, 1, try]`), so all sizes and overlaps stay. The nested lists are filled with the same shuffled drives. For each form the program counts in how many tries the interval lies above 0 (captions named) and below 0 (the log named). A fair rule names each in about 2.5%.
- **The same with shuffled types,** beside it and without a word: the real lists and dealt units (D63's main deal, stream `[75, 2, try]`). D66's rule holds: the paper gives both counts or none.
- **Support.** `Above both ways` counts as support for the row that it names only if both deals of L1 say `above dealt units` and that row's counts in both forms say `not shown to be more often than 2.5%`. Without this the word stands in the appendix, with the reason.
- **Close to the line.** If an end of an L1 that decides a word lies within 0.003 of 0, ten more random streams run (D73's rule), and at least 6 of the 11 must name the row.
- **UniAD gets no joint word, and this is known now.** It has 2 types. Its L0, both L1 and the counts are printed and go into the paper.
- **Every joint word stands beside its rates from the made-up pools below,** good and bad words alike.

## What each word changes in the paper

The paper is `docs/mock-paper/neurips/main.tex`. "The log sentences" are three: the abstract's "On our score no single model shows the descriptions above the simulator's infraction log", the same in Finding 1 of the introduction, and the one in the Limitations.

| Word | Change |
|---|---|
| UniAD, L0 `includes 0` | "No interval is recorded" (Section 4.1, Appendix A, Limitations) becomes the interval and "a tie". The log sentences stay, and now an interval stands behind each model |
| UniAD, L0 `below 0` | The same places say that the log ranks above captions there, and so do the log sentences |
| UniAD, L0 `above 0` | The log sentences are then wrong by the paper's own rule. They become "only on UniAD (post hoc, two types)", with the interval and both counts of false winners. "Captions rank above it only pooled" (Discussion) becomes "only on UniAD and pooled". It is not called a win, because the pool has two types |
| SimLingo or TF++, L0 | The intervals go into Appendix A. If one does not include 0, the record in the comparison table was wrong, and the report says so first |
| Joint word `captions above both ways`, with support | Section 4.1, after "No lead over the infraction log is shown on SimLingo or TF++": "With both lists in one form captions rank above it on ... (both numbers, post hoc)". The Discussion's "Start from the simulator's infraction log" names this pool as the exception. The abstract does not change, because its sentence speaks of the printed score |
| `the log above both ways`, with support | The same place: "With both lists in one form the log ranks above captions on ...". The log sentences get "and with lists in one form the log is ahead on ..." |
| `neither above` | The same place: "nor when both lists have one form" |
| One way only, `the ways disagree`, or `both ways` without support | Appendix, both numbers in one sentence, and the way or the reason. Section 4.1 does not change |
| `cannot tell` | Appendix, the numbers and the reason |
| The deal of L0 | Appendix, beside the interval |
| The log alone | Discussion, "This does not say that the log finds the types". `follows the types`: "on ... its list follows them more closely than shuffled types do (post hoc)". `not shown`: the pool is named there. No reading: no change |
| False winners, any word | Limitations, "The same gap covers every other statement ...": for captions against the log both counts are then known, and the sentence says so. A form with `more often than 2.5%` for a row gives that row no support |

## How many looks this makes

- For each pool D75 is **one** more post hoc look, after its scores were read, after D72 was read and beside D66 and D73. It is a look at another question, so it is not one more chance for Finding 1.
- It prints up to 12 words for SimLingo and for TF++ (L0, its deal, the log alone, the joint word, two deals of L1, six counts) and up to 9 for UniAD. **No correction is made.** All of them go into the appendix, whatever they say, and no word is quoted without the joint word of its pool.
- With equal signals in both rows and fair intervals, at least one of the three L0 would still name a row in up to 14% of cases. The counts of false winners say how fair the intervals are.
- The three pools share their 100 pairs, so they are not three independent results.

## What it cannot show

- That one signal is better than the other: the tool that sorts, and the number of groups, still differ.
- That the two rows are equal, if no row is above. On made-up data the pools are too small for that (the rates below say how much).
- Anything firm on UniAD, with two types and at most 10 failing pairs.
- Why a row leads. Every type places an object in the scene, and a description may only name it.
- What a new sorting run would give: the intervals keep the lists as they are.
- How often real captions without a signal would win. The six random runs do not agree with each other as real runs do. The count with shuffled types keeps that agreement, but it also rises with a real signal.

## What is printed, and what is not

**Printed for each pool:** which list of the log was used, its score and its lead over behaviour, how many groups it has in each form, every L0 and L1 with its interval, the mean over matched deals, the words, the counts, and the number of streams if a word is close. **Not printed:** a route, a description, the name or the size of a group, a kind, a type, a number for one type or one kind, how many different deals there are.
On UniAD a share has two decimals, and none is printed if D66's rule gives no reading, as in D66. The program writes no file. A crash prints the kind of error and nothing of its message.
**No look at H28's or H29's drives.** Neither the program nor its test opens them for a number of D75.

## Tried on made-up pools before Chris is asked

Everything here is fixed before the counts. D73's `trial.py` draws the pools (`drawn_pool`: sizes of SimLingo, TF++ with fewer scored failures, and UniAD), from the public route manifest.

- **Names.** For each row every failing drive gets a name: its type with chance p, else its pair with chance q, else a name of its own.
- **Kinds.** Each name gets one of nine kinds. Their chances follow the sizes of the log's groups on H28's drives (163, 101, 53, 45, 32, 6, 1, 1, 1; public in D55's plan). With chance 0.28 a drive breaks a second rule at random (there, 403 entries for 315 drives). The log's list comes from the kinds by the rule of `b3_infractions.py`.
- **Captions.** A drive's point is its kinds as zeros and ones (world A) or a random point for its name in nine numbers (the other worlds), plus normal noise of 0.5, drawn six times. D72's `cut_once` cuts each tree into the captions' number of groups. Way 2 joins them by these points in place of words.

| World | p of captions, of the log | q of captions, of the log | What it shows |
|---|---|---|---|
| A. Both rows know the same (captions see kinds too) | 0 and 0; 0.3 and 0.3; 0.6 and 0.6 | 0.6 and 0.6 | False words |
| B. Captions truly know more | SimLingo 0.3 and 0.3, 0.4 and 0.3; TF++ 0.6 and 0.3, 0.7 and 0.3; UniAD 0.5 and 0.3, 0.6 and 0.3 | 0.6 and 0.6 | How often a true lead near the printed one earns each word |
| C. The log truly knows more | 0 and 0.8 | 0.6 and 0.6 | The same for the log |
| D. No row knows a type, and captions keep pairs together | 0 and 0 | 0.9 and 0.3 | Whether the two deals hold back a lead that comes from pairs alone |

I chose world B's p from one scratch program that printed only the mean L0 of 30 pools a line (SimLingo +0.010 and +0.026, TF++ +0.054 and +0.077, UniAD +0.019 and +0.034; the known leads are +0.022, +0.063 and +0.033). It gave no interval and no word.

- 200 pools a line, stream `[75, size, line, pool]`, 999 deals. The counts are given for all pools, and for SimLingo's and TF++'s sizes also for the pools whose L0 includes 0, because the real ones do.
- **Limit for a false word:** if in world A one of the two words `above both ways` comes out in more than 20% of the pools of SimLingo's or TF++'s size in any line, that size gets `cannot tell` in place of it.
- **Limit for support:** if in world D `captions above both ways` with both deals comes out in more than 20%, no pool of that size counts as support for captions.
- The 1,000 tries for false winners run on 8 pools of world A (p 0.3) at each size.
- Made-up copies of Chris's folders for all three sizes, written with the study's own scripts, go through the whole command: once with equal signals, once with a true lead, once with the log's files missing and one of them broken. Checked are the time (the limit is ten minutes on two threads), that no marked name is printed, and that no file is written.
- If the counts show a fault in the program, it is repaired, they run again, and the report says so. Nothing else changes after them.

## Files, command and cost

`results/h21/d75-log-rival-test-pools/run.py`, `trial.py` with its counts, `report.md`, and `tests/test_d75_log_rival_test_pools.py`. Chris's command keeps its path and its two arguments (`results/h21/d73-list-rule-test-pools/run.py`). D73's program calls D75 as its last step.
**Time, a guess:** D66 with 1,000 tries takes about two and a half minutes on a laptop, D73 five seconds and D75 one to two minutes. No graphics card, no model call, no download.

## Left out

- The other rows of the comparison table. Item a of r73's list asks for all of them, and that is another plan.
- The pooled lead (the pairs are shared between models), as in D66 and D73.
- D66's checks 3 to 5 for the log. Its list has few copies, and the two ways test the order more strongly.

## Guesses (mine, none is a result)

1. The files are there and the gate passes on all three pools: 65%.
2. UniAD's L0 includes 0: 65%. It lies above 0: 34%.
3. SimLingo: `neither above` 75%. TF++: `neither above` 55%, a word for captions 40%.
4. False winners in the printed form: more than 25 of 1,000 for one of the two rows on at least one pool, 70%.
5. The log scores higher in way 1 than as printed on SimLingo and TF++: 75%.

## Note: noise in world A of the trial (2026-12-29, 06:30 PST, before any count of the trial and before any test pool was read)

Found while the trial program was written. No made-up pool of the trial had been counted. One made-up folder had gone through the program, to see that it runs.

- **World A's noise is 0.1 and not 0.5.** In world A the captions see the kinds as zeros and ones. Two kinds then lie 1.4 apart, and noise of 0.5 in nine numbers moves two drives apart by about 2.1. The captions would lose most of what the log knows, and world A asks what happens when both rows know the same. Noise of 0.1 moves them by about 0.4. The other worlds keep 0.5, because names lie about 4.2 apart there.
- Nothing else changes: the lines, the counts and the two limits stay.

## Note by the second reader (2026-12-29, 07:50 PST, before any test pool was read)

I wrote a second program from the plan above before I opened `run.py` (6ce8bd06). No word, limit or score of the plan changes. The checks behind this note stand in `results/h21/d75-log-rival-test-pools/report.md`.

**Two places where the plan could be read in two ways:**

- **The last cut of the log's nested list is always the number of its groups.** The plan says that the cuts are 2, 3, 5, 6 and so on, and that they stop at the number of groups. With four groups one can read that as 2 and 3 only, and then two groups never stand alone. `run.py` cuts into 2, 3 and 4. This follows the plan's sentence that ten places show all of the log's groups, so it is the right one, and it leans towards the log.
- **A stored list of the log must pass gate 3 too, before the program takes it.** The first version checked the three decimals of gate 2 and then stopped both ways if gate 3 failed. Now a list with an empty group, a drive named twice in a group, two groups with one name, a route that the manifest does not have, or a scored failing drive in no group does not serve, and the next source is tried. `b3_infractions.py` writes none of these.

**Two words that are wrong more often than a reader would think.** The plan set no limit for them, so none is broken. Their rates stand beside them, in the report and in the paper.

- **`above 0` or `below 0` for L0.** A fair interval names each row in 2.5% of pools. In the trial's world A, where both rows know the same, it named one of them in 4% to 14% of pools at SimLingo's size, 6% to 8% at TF++'s and 5% to 15% at UniAD's. So the plan's "up to 14% of cases" for at least one of the three L0 holds for fair intervals only. With the trial's rates it is about 16% to 33% (my arithmetic, as if the pools were independent).
  In world D, where captions only keep the two drives of a pair together, L0 lay above 0 in 131 of 200 pools at UniAD's size. **UniAD's `above 0` is the only word here that changes the abstract, so its sentence gets these two rates beside the two counts of false winners.**
- **`above dealt units` for an L1.** The word is asked for the row that is ahead, whichever that is. Each row gets it wrongly in about 5% of pools, so together it is wrong in up to about 10%: in 90 to 95 of 1,000 made-up pools where the rows are alike and no row knows a type. It is used for `support` only, together with two intervals.

**A stop names the files.** If an error comes up that no reader of files expects, the text now lists the pool's files. Before, it gave only the kind of error.
