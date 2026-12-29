# D74: how often does the study's interval rule name a false winner when both lists have one form?

**Post hoc plan.** Written 2026-12-29 at 06:22 PST and committed alone, before any D74 program exists and before any D74 number. **A critic repaired it on the same day, still before any program** (list at the end). It is the plan for section 7 of review r73 (`results/h21/review-20261229-r73.md`), whose decision rule stands here unchanged. All drives, lists and printed leads used here were read long ago, so nothing in D74 is a test of captions. This is **look 35** at H28's drives (section 13). No locked word changes: H27 stays `no_conclusion`, H28 `not_shown`, H29 `replicates`.

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. Only the first ten different groups count.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree that is cut at several heights, so that a later group lies inside an earlier one or shares nothing with it. The **form** of a list is which of these ways built it.
- A **pair** is one Fail2Drive route with an unseen object and the same route without it (its **twin**). It is driven again under every seed.
- A **failure type** is one scenario type that the score counts on a pool (its locked primary units). A pair **stands behind** a type if one of its drives with the object failed and has that type.
- The **score** is the locked one, `rank_averaged` in `results/h21/rescore-final/score_views.py`: for a type and each k from 1 to 10, the best overlap of the type's failing drives with any of the first k groups, averaged over k and then over types.
- A **lead** is one row's score minus another's on the same drives.
- The **interval rule** is the study's: draw the pairs 2,000 times with replacement, score both rows in each draw, and take the 2.5th to the 97.5th percentile of the lead. It **names a winner** if the whole interval lies on one side of 0.
- A **false winner** is a winner that the rule names although neither list was made with any knowledge of the types it is scored on.
- A **Ward tree** joins the two groups that lie closest together, again and again, until one is left. A **cut** into k gives k separate groups.
- An **exact interval** (Clopper-Pearson) says which true rates fit a count.
- A **planted lead** is a true lead that the program makes itself: some pairs are put into the right group on purpose. The rule **finds** it if it names captions. How often it does is the rule's **power**.

## 1. Question

With the lists as printed and no signal in either, the rule names captions over behaviour in 20, 17 and 32 of 200 tries on H28's three pools (`results/h29/rehearsal-check/h28-pools.txt`). Those lists differ in form: captions are separate, behaviour is nested. **Does the count fall to 5% or less if both rows have separate lists, or if both have nested ones?**

**Was this answered before? No.** D72 built such lists and read the leads, and its report says "whether equal shapes repair that was not checked". The rehearsal check counted false winners for the printed lists only, and only for captions against behaviour. D67 used made-up pools.

**What was known when this was written.** D72 printed chance levels. With single drives shuffled, captions minus behaviour is about -0.001, -0.001 and 0.000 with separate lists (seeds 27 to 31, 27 to 29, and 30 and 31), and +0.004, +0.005 and +0.006 with nested lists. With the printed lists the rehearsal check gave +0.002, +0.005 and +0.007. The guesses in section 12 lean on these numbers, so they are not blind. (D72 shuffled within a seed. D74 shuffles over all seeds.)

**More was known, and the first version of this plan did not say so.** With lists of one form and no signal the rule named almost nobody on made-up pools:

| Where | False winners with one form for both rows | A fair rule at 5% |
|---|---:|---:|
| D73's trial, lists that follow roads and know no type, separate, captions named (`trial.json`) | 2 of 684, 1 of 738, 2 of 851 | 17, 18, 21 on that side |
| The same, nested | 1 of 684, 1 of 738, 4 of 851 | 17, 18, 21 on that side |
| Rehearsal check, behaviour in the captions' group sizes (`made-up.txt`, lines D and G; its captions side) | 0 of 100, 0 of 200 | 2.5, 5 on that side |

**So a low count is likely, and it can have a bad reason: an interval that is too wide.** Such a rule names nobody, also when captions truly lead. In D73's trial, captions that truly led by +0.038 with separate lists were named in only 114 of 205 pools. That is why section 4 now plants true leads and section 7 puts the finds beside the word.

## 2. Pools and rows

| Label | Name in the code, pool number | Seeds | Failing drives | Types | Pairs behind types | Part it plays |
|---|---|---|---:|---:|---:|---|
| **P5** | `s27_31`, 4 | 27 to 31 | 315 of 963 | 7 | 40 | gives a word |
| **P3** | `s27_29`, 2 | 27 to 29 | 188 of 589 | 5 | 27 | gives a word |
| **P2** | `s30_31`, 3 | 30, 31 | 127 of 374 | 5 | 33 | gives a word |
| H27 | `s27_28`, 1 | 27, 28 | 126 of 393 | 7 | 37 | printed only |
| Dev | `h21b`, 0 | 24 to 26 | 174 of 593 | 6 | 32 | printed only |

Pool numbers are the order in `d62.POOLS` (`results/h21/d62-wasted-list-places/run.py`). P3 and P2 add up to P5, and H27's pool is a part of P3, so these are not five separate results.

| Row number | Row | Lists | Exists on |
|---:|---|---|---|
| 0 | captions, first set of descriptions (`caption`) | six runs, score = median of the six in every draw | P5, P3, P2 |
| 1 | captions, second set (`caption_round2`) | the same | P5, P3, P2 |
| 2 | B3-behaviour (speeds and counts of rule breaks) | one | all five |
| 3 | B3-infraction, the log of rule breaks | one | all five |
| 4 | `query-mean` (model activations) | one | P5, P3, P2, H27 |
| 5 | `img-mean-allseq` (model activations) | one | P5, P3, P2, H27 |
| 6 | m23 (two activation signals) | one | all five |
| 7 | m40 (two activation signals) | one | all five |

- No list of rows 4 and 5 is stored for the dev pool, so they are left out there. H28's descriptions do not cover the dev pool, and H27's pool has no caption lists of its own.
- **m23 and m40 were chosen on the dev pool.** Counts for them there are printed with that note and judge nothing.
- `j09` is in some files. It is no row of the comparison and is left out.
- **Pairs of rows: every two rows that exist on a pool,** except captions against captions. That is 27 on P5, P3 and P2, 15 on H27 and 6 on the dev pool. The lead is the row with the smaller number minus the other. Every pair with the log and every pair with behaviour is among them.

## 3. The four list forms

The way of building is D72's wherever D72 has one (`results/h21/d72-one-grouping-rule/run.py`, `second.py`). "Recipe" is `cache_methods.axes_from`: Ward tree, cuts 2, 3, 5, then 6, 7 and so on until ten different groups are found, largest first within a cut, equal sizes by the lowest cluster number. Drives go in the order of `order_key`.

| Row | 1. As printed | 2. Separate | 3. Nested | 4. One Ward tree |
|---|---|---|---|---|
| Captions | stored six runs | **the same** six runs | each run by D72's `nested_captions`: every drive gets the mean word weights of its caption group, then the recipe | one list: Ward tree on the descriptions' word weights, one cut into 10 (`described` and `one_cut` in `second.py`) |
| Behaviour, `query-mean`, `img-mean-allseq` | stored | the recipe's tree on the row's own features, one cut into K (`cut_once`) | stored, it is the recipe already | the same as separate with K = 10 |
| m23, m40 | stored: two trees that take turns | both signals side by side (`side_by_side`), one tree, one cut into K | the same single tree, the recipe's cuts. **New here** | the same as separate with K = 10 |
| The log | stored: one group for each kind of rule break | each drive only in its largest kind (`one_kind_each`) | the recipe on a table of 0 and 1. **New here** | the same tree, one cut into 10. **New here** |

- **K.** Against captions, a rebuilt row has six lists, one for each caption run with that run's number of groups, and its score is their median in every draw (`rebuilt_runs`, main rule). K is 10 in 32 of 36 runs, and 8 or 9 in four runs of the first set. In a pair without captions K is 10 and there is one list. The log's list has no K.
- **The table for the log** has one line for each failing drive in the order of `order_key` and one column for each stored kind in the order of its name. An entry is 1.0 if the stored group holds the drive, else 0.0. Nothing is scaled.
- Checked before this plan, without a score or a shuffle: the tree on this table gives at least ten different groups on all five pools, one cut into ten gives ten, and the nested groups stay the same if the drives come in the opposite order. On all five pools the features give each stored tree list back, ten places of ten.
- **m23 and m40, nested,** are not the printed lists, because groups of two trees can cross. Their printed lists are not nested.
- A drive that a caption run left out stays out in forms 1 to 3. This is 1 drive in one run on P5 and on P3 (first set), and 15 and 2 drives in two runs on P5 (second set). In form 4 every drive is in.
- All lists are cut to the first ten different groups by the scorer's own `first_distinct`.

## 4. What is shuffled

### No signal

**The lists lose their knowledge. The types stay.** For one try and one row, all failing drives of the pool change places at random. Each drive in a group is replaced by the drive that took its place. So every group keeps its size, every overlap stays, and a left-out place stays a left-out place. This is the rehearsal check's line 1.

- `failing` is the sorted list of the ids of all failing drives of the pool. `rng = numpy.random.default_rng([74, pool number, 0, try, row number])`.
- A caption row draws `rng.permutation(len(failing))` six times, one after the other, for its runs in stored order. Every other row draws once. Drive `failing[i]` becomes `failing[order[i]]`.
- **A row's shuffles are the same in all four forms and against every rival.** So two forms differ in a try by their lists only. The several lists that a rebuilt row has for several K come from one signal and share the row's one shuffle. The one caption list of form 4 takes the first of the six.
- *One small difference from line 1:* there, a caption run that left out a drive was blown up to cover all drives. Here it keeps its gap. It concerns one run of six on P5 and on P3.

### Shuffled types

**The lists stay. The types lose their link.** The failing pairs that stand behind the types are shuffled and dealt to made-up types by `dealt` in `results/h29/rehearsal-check/real_pool.py`. Pairs that stand behind no type stay behind none. These are lines 2 and 3 of the rehearsal check.

### Two kinds of type sizes

- **Own sizes.** For *no signal*, for *one shuffle for six runs* and for the planted leads: the pool's real types. For *shuffled types* and *no signal, pairs kept*: made-up types with as many pairs as the real ones, in the order of the pool's list of types. `rng = default_rng([74, pool number, 1, try, 0])`.
- **H29's sizes.** 5 made-up types with 16 failing pairs, dealt anew in every try by `dealt(..., [3, 3, 3, 3, 4], rng)` with `rng = default_rng([74, pool number, 2, try, 0])`. The same deal serves every count of that try. Only "5 types, 16 pairs" is H29's printed size. **The split 3, 3, 3, 3, 4 is made up,** as in `real_pool.py`. No H29 drive, list or type is opened.

### What a shuffle does that ignores pairs

The *no signal* shuffle moves single drives. It ignores that two drives of one pair belong together. In real lists they do stay together: on H28 two failures of one pair share a caption group 36% to 49% of the time, two of different pairs 11% to 13% (`results/h29/rehearsal-check/report.md`). The shuffle breaks this up, and that has three effects.

1. **The chance level falls.** A type is made of whole pairs, so a list that keeps pairs together meets types better by luck. On P5 captions score 0.073 with single drives shuffled and 0.119 with pairs kept (D72).
2. **Leads scatter less from try to try, and the intervals change too.** Each random group holds single drives of many pairs, so no single pair decides much. In a real list few pairs decide, and the interval draws whole pairs.
3. **So the count can be too low or too high for real lists that know roads but no types.** On D67's made-up pools without wasted places, lists that follow nothing gave 23 false winners of 600 and lists that follow routes 37 (7 types, 40 pairs). With 5 types and 16 pairs it was the other way round: 200 and 110.

**So the word below speaks only of lists that know nothing at all.** Two more counts stand beside it and give no word:

- **No signal, pairs kept.** Whole pairs change places, **and the types are dealt anew in every try,** by the deals of "two kinds of type sizes" (`own sizes` for *shuffled types*, and H29's sizes). Pairs are sorted into classes with equally many failing drives with the object and equally many without. Classes go in sorted order, pairs within a class in sorted order. For each class in turn, `order = rng.permutation(class size)`, and pair i takes the place of pair `order[i]`. Its failing drives with the object go to that pair's in sorted order, and so do its twin's. `rng = default_rng([74, pool number, 3, try, row number])`. Each row gets **one** shuffle for all its lists, also captions. *Why the types are dealt:* many classes hold one pair or two, so many pairs stay where they are. On average that is about a third of the failing pairs on P5 and between a tenth and a quarter on the other pools. With the real types those pairs would keep their real link, and the count would not be free of signal. With dealt types the link is gone, and only a part of what the two rows have in common stays.
- **No signal, one shuffle for all six caption runs.** The first of the six is used for all. Real runs sort the same descriptions and agree with each other, and six separate shuffles make their median steadier than a real one. Only pairs with captions, forms 1 to 3.

### Planted leads: can the rule still see a true one?

A count of false winners alone cannot tell a fair rule from a blunt one. So for **captions (first set) against behaviour, on P5, P3 and P2, with both kinds of type sizes and in all four forms,** true leads are planted on top of the no-signal shuffle:

| Setting | Behaviour's mean score | Captions' mean score |
|---|---|---|
| **One knows, +0.05 and +0.10** | no signal (its own shuffle) | behaviour's plus 0.05, plus 0.10 |
| **Both know equally** | its no-signal mean plus 0.07 at own sizes, plus 0.02 at H29's sizes | the same as behaviour's, so the true lead is 0 |
| **Both know, +0.05 and +0.10** | the same | behaviour's plus 0.05, plus 0.10 |

- *Why these numbers:* 0.05 found in 80% of tries is the bar of referee a (review r73, section 4). 0.10 is about the size of the printed leads on H29 (+0.093) and TF++ (+0.103). Behaviour's printed list lies 0.076, 0.065 and 0.073 above its own shuffles on the three pools, and 0.024 on H29 (`h28-pools.txt`, `h29-pool.txt`).
- **What "to know" means.** A row knows a failing pair or it does not. If it knows the pair, all its failing drives with the object go to one group, the target of their type. The share of pairs that a row knows is its **dose**. Real rows may know single drives instead. For the matched deal D69 found that a link by whole pairs is harder to see, so this case is used.

**How a list is planted.** Seat *i* of a list is where `failing[i]` stands in the stored list. After the no-signal shuffle it holds drive `failing[order[i]]`. All of the following only swaps drives between seats, so sizes, overlaps and gaps stay.

1. `rng = default_rng([74, pool number, 4, try, row number])` draws, in this order: `u = rng.random(number of failing pairs)` for the failing pairs in the sorted order of `views.pair_key`, `first = rng.permutation(len(failing))` for drives and `then = rng.permutation(len(failing))` for seats. A pair is known if its u is below the dose. All lists of a row use the same three draws. The two rows draw apart.
2. **Targets.** The types go from the most failing drives to the fewest, equal ones in the order of the list of types. Each takes, among the groups that are still free, the one with the largest (11 - place) / 10 x smaller size / larger size, where the two sizes are those of the group and of the type. Equal values: the earlier place.
3. **Filling.** The types go from the smallest target group to the largest, equal ones by place. A drive is at home if its type has had its turn and it sits in its type's target. Known drives of the type that are not in the target, in the order of `first`, change seats with drives in the target that are not at home, in the order of the seats in `then`, one by one until one side runs out.

**How the dose is set.** The part `dose` runs after the gate and before any count. It looks at point scores only, never at an interval. It uses 200 tries with streams `[7480, ...]` in place of `[74, ...]`. For each form, cell and row the goal is made from the mean no-signal score of behaviour in the same form and the same 200 tries, plus the numbers of the table. Then it finds the smallest dose in hundredths whose mean score reaches the goal: if dose 1.00 is too low, the word is `not reachable`; else halve between 0 and 100 (middle rounded down) until the ends are next to each other, and take the upper one. No dose is changed after a count is read. The report prints the dose and the mean lead that the 1,000 tries really had. If that is more than 0.005 away from the goal, the line is marked.

## 5. The interval

- `views.build_pool({name: model}, 2000, 0)` on **all** drives of the pool (100 pairs), so the same 2,000 draws serve every row, form, count and try. Lists and types stay fixed within a try. A caption row's median is taken in every draw.
- `views.contrast`: `numpy.percentile` at 2.5 and 97.5 over the 2,000 draws.
- The rule names the first row if the lower end is above 1e-12, the second if the upper end is below -1e-12.

## 6. What is counted

1,000 tries, numbered 0 to 999, for each of these, each pool, each pair of rows and each form.

| Count | What moves | Type sizes | Word? |
|---|---|---|---|
| **No signal** | drives, for each list | own | **yes: forms 2 and 3, captions (first set) against behaviour, P5, P3, P2** |
| **No signal** | drives, for each list | H29's | **yes, the same** |
| No signal, pairs kept | whole pairs, for each row | own and H29's | no |
| No signal, one shuffle for six runs | drives, once for captions | own and H29's | no |
| Shuffled types | pairs dealt to types | own and H29's | no |
| Planted leads, five settings | drives, with known pairs in the right group | own and H29's | no word, but a **label** beside the word (section 7) |

Planted leads are counted for captions (first set) against behaviour only, on P5, P3 and P2. The other lines are counted for every pair of rows, unless section 4 says otherwise.

Printed for each: tries that name the first row, tries that name the second, their sum with its exact interval, the mean and highest lead, and two numbers about width: the mean half width of the intervals, and that number divided by 1.96 times the spread (standard deviation) of the leads over the tries. Above 1 the interval is wider than the leads scatter. The half width of the real lead's interval stands beside it, because lists that know nothing give narrower intervals than real ones. The real lead with its interval and its matched share stand beside them (section 8).

## 7. The decision rule (review r73, section 7, unchanged)

> *Decision rule, fixed now:* the no-signal count for captions against behaviour. Three pools and two kinds of type sizes make six cells, with 1,000 tries and a 95% exact interval each. The line is the referees' 5%. Separate and nested lists each get a word. **"This form repairs the no-signal count"** if the interval ends at or below 5% in all six cells (36 of 1,000 or fewer). **"It does not"** if the interval starts above 5% in any of them (65 of 1,000 or more). Else **"cannot tell"**. All other counts are printed and give no word. Even a good word does not say that the rule is safe, because following roads is not repaired by it. For that the matched share stays the test.

The words in the files are `repairs the no-signal count`, `does not` and `cannot tell`.

**Checked:** 36 of 1,000 gives 2.53% to 4.95% and 37 gives 2.62% to 5.06%. 64 gives 4.96% to 8.10% and 65 gives 5.05% to 8.21%. So the two limits fit the text. The interval is `scipy.stats.binomtest(count, 1000).proportion_ci(0.95, method="exact")`.

**What the review left open, and how it is read here:**

1. **"Names a winner" counts both sides.** A try counts if the rule names captions **or** behaviour. The review asks how often the rule names a winner, and a 95% interval has 2.5% on each side, so 5% belongs to both sides together. The review also says that a fair rule names *captions* in about 2.5%. So the count for captions alone is printed too. **If captions alone would give another word, the report says so in the same sentence as the word.** Counting both sides makes `repairs` harder to get and `does not` easier. With the printed lists the two readings agreed, because behaviour was never named.
2. **Captions means the first set** of descriptions, the one in H28's locked read. The second set is printed beside it. If it would give another word, the report says so in the same sentence.
3. **A form whose cells cannot all be read gets no word** but `not measured` (section 9).
4. **`repairs` can come only from a rule that is too careful.** A perfectly fair rule names a winner in 5% of tries, and then `repairs` never comes (table below). The rule stays as fixed, but the word alone is no praise.

**What stands beside each word, fixed now.** The word may not be printed in a report or in the paper without this line. Each entry is the lowest and highest count over the six cells:

| Beside the word | What it guards against |
|---|---|
| Captions alone | a rule that still leans to one side |
| No signal, one shuffle for six runs | a count that is low only because six separate shuffles make the captions steady |
| No signal, pairs kept | false winners that come back when lists follow roads |
| **Both know equally** | false winners between two rows that know the types equally well. D67 found many of them with unlike lists |
| **Finds at +0.05, one knows and both know,** with the yardstick below | an interval so wide that a true lead is missed too |

If the word is `repairs` and the count of the second, third or fourth line starts above 5% in any of the six cells (65 or more), the same sentence says so.

**The label.** It is read from the finds at +0.05, in the twelve cells of both settings:

| Label | When |
|---|---|
| `sees a lead of 0.05` | the exact interval lies at or above 80% in all twelve cells (825 or more of 1,000) |
| `misses a lead of 0.05` | it lies below 80% in any of them (774 or fewer), or the lead is not reachable there |
| `at the line` | anything between |

**The yardstick: is the rule blunt, or is the pool too small?** In the same tries, count how often the planted lead itself lies above the 97.5th percentile (`numpy.percentile`) of the 1,000 leads without a true lead, in the same form and cell: *no signal* for "one knows", and *both know equally* for "both know". A real study cannot do this, because it does not know those leads. It shows what a test with the right limit would find. If the rule finds at least 100 of 1,000 tries fewer than the yardstick, the report says that the rule's interval loses them. Else it says that the pool is too small for that lead.

**How often each word comes** (worked out from the binomial distribution, as if the cells were independent, which they are not):

| True rate in all six cells | `repairs` | `does not` |
|---:|---:|---:|
| 2.5% | 92% | 0% |
| 3.0% | 48% | 0% |
| 3.5% | 5% | 0% |
| 4.0% | 0.1% | 0.1% |
| 5.0% | 0% | 12% |
| 5.5% | 0% | 45% |
| 6.0% | 0% | 85% |
| 7.0% | 0% | 100% |

So `cannot tell` is the usual word if the true rate is about 3.5% to 5.5%, and that includes a perfectly fair rule. More tries are not added after a look.

## 8. The matched share beside each lead

For every pair of rows, form and pool: the real lead, its interval, and the share of D63's **matched deals** that reach it (`Table` in `results/h21/d63-dealt-units-null/run.py`). In a matched deal the types are dealt again only between pairs with equally many failing drives, and both lists stay. 10,000 deals, stream `[63, pool number, 1]`, the same deals for all rows and forms, share = (deals at or above the lead + 1) / 10,001. If the lead is below 0, the pair is turned round first. Own sizes only. No word comes from a share.

This prints 408 real leads with intervals and shares (81 pairs of rows on three pools, 21 on two, four forms). None is corrected for the number of leads. The report shows those with captions, behaviour and the log, and the rest stand in the results file.

## 9. The gate, before any new count is read

The program's part `check` runs first. It opens no D74 stream. Every line must hold. Later parts refuse to run without its file, which holds the program's SHA-256.

| Line | What must come back | If not |
|---|---|---|
| a | `real_pool.py`, unchanged, prints the stored text for lines 1, 2 and 3 of `h28-pools.txt` on all three pools, character for character | stop |
| b | **D74's own scorer and counter,** fed with the old streams `[3, try]` and the old order of draws, give **20, 17 and 32** of 200 (line 1), **4, 11 and 18** of 200 (line 2) and 28, 22 and 58 of 200 (line 3), with `reversed` 0 and the printed mean and highest leads | stop |
| c | D72's stored numbers to 1e-9 for all six rivals, both sets and three pools under its main rule: scores, stored and rebuilt leads, intervals. Also its nested captions minus the stored one-tree rows, its chance levels, and the "one Ward tool" leads of `second.json` | stop |
| d | D63's stored matched shares and mean leads of the printed lists, in D63's own direction | stop |
| e | D62's `gate` on the dev pool and on H27's pool | that pool is left out |
| f | The features give each row's stored tree lists back, ten places of ten | on that pool the row is left out of every form that is built from its features: forms 2 and 4, for m23 and m40 also 3. If it is behaviour on P5, P3 or P2: form 2 gets no word |
| g | Every list is right: form 2 and form 4 lists are separate, hold every failing drive (captions in form 2: every drive that the run placed) and, but for the log in form 2, have K groups. Form 3 lists hold no two groups that cross. Sizes fall in forms 2 and 4 | the row is left out of that form on that pool. If it is captions or behaviour on P5, P3 or P2: no word for that form |
| h | **Nothing moves by itself.** With every shuffle and every deal replaced by "no change" (so real types, own sizes), each count gives the real lead and interval to 1e-12. A list against itself, with the same shuffle, names no winner in any of 20 tries | stop |
| i | The fast scorer equals `views.model_row_scores` to 1e-12 in all 2,001 columns, for every row and form, on the real lists and on 5 shuffles from a test stream (`[7400, ...]`) | stop |
| j | **Planting.** With dose 0 the planted lists are the no-signal lists, and with any dose every group keeps its size, every two groups keep their overlap and every drive stands in one seat (20 tries from `[7400, ...]`). With dose 1.00 every known drive is at home, or its target holds no drive that is not at home | stop |

"Stop" means: nothing further is run, the cause is searched, and a dated note says what it was. A gate number is an old number, not a D74 number.

**The known counts have to agree with the new ones too.** For captions (first set) against behaviour, form 1 repeats three lines of the rehearsal check with new random streams: line 1 is *no signal* at own sizes, line 2 *shuffled types* at own sizes, line 3 *shuffled types* at H29's sizes. If Fisher's exact test between one of the nine old counts of 200 and its new count of 1,000 gives p below 0.001, the cause is searched before anything is reported.

## 10. Two writers

- Both get this plan and the stored files. The second does not see the first program or its numbers, and writes lists, shuffles, scorer and counter again. Both may call the stored modules that this plan names. The second writer uses their own scorer and their own list code at least for forms 2 to 4.
- **Lists first.** Before any count is compared, the two programs compare a SHA-256 of every list (groups in list order, drives sorted). Trees come from `scipy.cluster.hierarchy.linkage(..., method="ward")` and cuts from `fcluster(..., criterion="maxclust")`, and "lowest cluster number" means fcluster's own numbers. The caption trees of forms 3 and 4 may take the drives in the order of `order_key` or in that of D72's `second.py`. For form 4 both orders gave the same list on all three pools with both sets (checked by the critic without a score). A different hash is searched and repaired before counts are read.
- **With the same streams every count must be the same, try by try,** planted leads and doses too, and mean leads must agree to 1e-9. Only a try whose interval ends within 1e-9 of 0 may differ, and such tries are counted and printed.
- The second writer also runs the six word cells of forms 2 and 3 with streams of their own, `[7474, ...]` in place of `[74, ...]`, and with other draws of the pairs, `views.build_pool(..., 2000, 1)`. So the word is also tried on a second set of 2,000 draws. Fisher's exact test below p = 0.001 in a cell starts a search for the cause.
- **The word is the first program's.** If the own streams give another word, it is printed in the same sentence. No streams are pooled.
- If the two programs differ, the cause is found from the plan, not from the numbers. The wrong program is repaired under a dated note, and both numbers are printed.

**Tests** (`tests/test_d74_false_winners_equal_lists.py`, made-up pools, no private file): each list form on a small example worked out by hand; a shuffle keeps sizes, overlaps and gaps; the pair shuffle keeps every pair whole and moves it only within its class; the same row gets the same shuffle in all forms; the word at 36, 37, 64 and 65, and with one bad cell of six; both-sides and captions-only counts on made-up intervals; planting on a small list worked out by hand, separate and nested; the label at 774, 775, 824 and 825 and with a lead that is not reachable; the yardstick on made-up leads; parts refuse to run without the gate; no private name in any output.

## 11. What each word changes in the paper

The mock paper is changed by the main session, not by this experiment. Every sentence says "post hoc" and "on H28's drives".

| Result | What the paper may say |
|---|---|
| A form `repairs the no-signal count` | In Section 4.1 or the limit "Lists built by different rules": with that form for both rows and no signal in either, the rule names a winner in *a* to *b* of 1,000 tries, where the printed lists give *c* to *d*. **The same sentence gives the finds at +0.05 (both settings) and the shuffled-types count,** and the next one says that the rule is not made safe by this. With the label `misses a lead of 0.05` the paper may not call the form a repair of the rule. It says: false names go, and a true lead of 0.05 is found in only *e* to *f* of 1,000 tries |
| `does not` | One list form alone does not bring false winners to 5%. The limit's sentence "A fair test would give every row the same number of groups, the same order, and one rule ..." gets the addition that this was tried on H28's drives and is not enough |
| `cannot tell` | One sentence in the appendix with the six counts. No claim |
| The two forms get different words | Both words, side by side. Neither form is called the fairer one |
| `not measured` | Nothing, but the reason stands in the report |

- **The table for concern 542** (r73, section 5) can get one column for H28's three pools: false winners without a signal, for captions against behaviour, as printed, separate and nested. Every other pool of that table says "not measured".
- **These sentences stay as they are:** "how often on the three test pools is not measured for any row"; the counts 96 and 160 of 200 on H29 and 69 and 33 of 600 on H28 for the printed lists; all locked words. The paper's counts of post hoc checks and of looks go up by one if it prints a D74 number.
- D72's report gets a dated note where it says that this was not checked.

## 12. Guesses

These are guesses, written before any D74 number.

- *The review's:* one list form brings the no-signal count to 5% or less. The shuffled-types count stays above that on at least one pool.
- *The writer's, separate lists:* `repairs` 55%, `cannot tell` 25%, `does not` 20%. The chance levels are almost equal there. The danger is H29's size, where few pairs make the interval uneven, and behaviour may be named in some tries.
- *The writer's, nested lists:* `does not` 65%, `cannot tell` 20%, `repairs` 15%. With nested lists shuffled captions lead by about as much as with the printed ones (section 1), so equal cuts do not make the chance levels equal.
- *One Ward tree:* close to the separate form.
- *No signal, pairs kept:* above the plain count at own sizes in most cells (70%).
- *Shuffled types with separate lists:* above 5% on at least one of the three pools (85%), because captions keep pairs together better than behaviour does.
- *With the log in place of behaviour:* the printed form gives many false winners, because the log has fewer groups and they overlap (60%).
- *The critic's, after the made-up bench at the end:* separate lists `repairs` 85%, with the label `misses a lead of 0.05` 95%. Nested lists `does not` 55%, `cannot tell` 20%, `repairs` 25%, and the same label 90%. *Both know equally* starts above 5% in at least one cell for either form (65%). With separate lists and "one knows", the yardstick finds at least 100 tries more than the rule in at least one cell (85%).

## 13. What cannot be concluded

- **Not that the rule is safe or calibrated.** `repairs` covers lists that know nothing. Real lists follow roads, and the shuffled-types count and the matched share are there for that. A count far below 5% is no praise either: it means that the interval is wider than it has to be. Whether it misses real leads is read from the finds.
- **Not how often the rule finds the leads of real captions.** Planted leads are a model: a row knows a pair fully or not at all, and the two rows know pairs independently of each other. Real rows may both know the easy pairs.
- **Nothing about the three test pools,** TransFuser++, UniAD or H29. H29's sizes with a made-up split on SimLingo's drives are not H29. So reasons a1 and b1 of r73 are touched, not answered.
- **Not that captions carry a signal, or that they carry none.** The real leads of forms 2 and 4 against behaviour are known from D72. The others are new, uncorrected and without a word.
- **Not which form is fairer,** and not that list form causes the printed lead.
- **Not that shuffled types measure false winners of lists without knowledge.** That count also goes up when one row follows roads more closely than the other.
- The three pools share drives and all cells of a pool share draws, so six cells are not six results. Nothing is corrected for the number of counts.
- Refitting is not covered: a list is shuffled after it was built, and features, types and the number of groups stay.

**The look.** D74 is look 35 at H28's drives. The first writer commits its row, by itself, before a D74 number is printed anywhere: after look 34 in section 3 of `results/h21/review-20261228-r68.md`, with the same fields, those that depend on the outcome filled in later. `results/h21/m1-h28-posthoc-chain/ledger.md` then says "at least 35 looks". The second writer's recount belongs to the same look. If another look is entered first, the number moves up.

## 14. Files, order and cost

- **Order:** this plan alone, then a critic's repairs to it (alone, with a dated list), the program and its tests, the ledger row, the gate, the counts, the second program, the report. Results are committed apart from docs.
- **Files:** `results/h21/d74-false-winners-equal-lists/run.py`, `results.json`, `second.py`, `second.json`, `report.md`, and the test file.
- **Parts:** `lists`, `check`, `dose`, then one part for each pool and each block of 100 tries (planted leads are parts of their own), then `shares`, then `write`. Each part writes one file to a temporary folder outside the repository, under another name first and then renamed. A part whose file exists and carries the program's SHA-256 is skipped, so a stopped run goes on where it was. Each part keeps every try's lead and interval ends there, in binary files (`.npz`, some tens of MB in all), so that the two programs can be compared try by try once both have run. A part prints that it is done and no count. The counts are first read by `write`, when all parts are there.
- **What is public:** totals only. No type name, drive id, group name, group kind, text of a description or number for a single type, and not how many different matched deals there are. `write` searches its outputs for private names (D72's `forbidden` and `leaks`) and refuses if it finds one. Lists stay in the temporary folder, which is deleted after the comparison.
- **Settings:** `/opt/miniconda3/bin/python`, `PYTHONPATH=src`, `OMP_NUM_THREADS=1`, at most two processes. Versions of numpy and scipy and the SHA-256 of all inputs go into the results file, because random streams can change with the version.
- **Cost:** 0 SU, no paid calls, no download, no GPU. **Measured by the critic on made-up pools, lists and types:** one list takes 0.5 to 0.7 ms to score in 2,001 columns, and 1,000 tries of a pool with all 27 pairs of rows, four forms and six plain counts take 3.4 to 4.4 minutes on one process (scaled up from 40 tries). A cell of planted leads takes 2 to 3 minutes (scaled up from 200 tries and three forms). **Estimated** from this, on one process: 20 minutes for the plain counts of all five pools and 20 minutes for the planted leads. The gate and the shares come on top and were not timed. With two processes I expect less than an hour for everything. If the first part shows that the whole would take more than three hours, the writer stops and adds a dated note. Tries are not cut.

**Changes to this plan** are dated notes below this line. The decision rule, the six cells, the number of tries and the streams are not changed after the first count is read.

### 2026-12-29, 06:35 PST: the critic's repairs, before any D74 program

The decision rule of review r73, the six cells, the limits 36 and 65, the 1,000 tries, the four forms and the no-signal shuffle are untouched. Changed or added:

1. **Power.** Planted true leads of 0.05 and 0.10, the label, and the yardstick (sections 4, 6 and 7). Without them a form could earn `repairs` only because its intervals are wide.
2. **Both know equally.** The word's cells test one case only, two lists that know nothing. A rule must also be right when both know the same.
3. **"No signal, pairs kept" was not free of signal.** At own sizes the real types stayed, and on average about a third of the failing pairs on P5 stayed in place, not only those that cannot move. Now the types are dealt.
4. **What was already known** (section 1): D73's trial and the rehearsal check had found almost no false winners with one form on made-up pools. The first version left this out, so its guesses looked more open than they are.
5. **A fixed line beside each word** in place of single conditions, and the plain statement that a perfectly fair rule cannot earn `repairs`.
6. **Same lists for two writers.** Hashes are compared before counts, and the source of the cluster numbers is named. The second writer's own streams also use other draws of the pairs.
7. **Width** is printed for each count, beside that of the real lead.
8. **Cost** measured on one block with all pairs of rows, and the paper's sentences and guesses changed to match.

**Tried and found in order:** the exact limits and the table of chances; the numbers of groups and of left-out drives in all 36 caption runs; the log's one cut into ten and its nested list with the drives turned round, and with another program's Ward tree for the cut; the captions' one tree in two orders of the drives; that all random streams tried differ; and that the no-signal shuffle for the word knows nothing. It moves single drives over all pairs, seeds and types with equal chance. What stays are the groups' sizes and overlaps. A method's group sizes can hold a trace of what it knew, and that belongs to the form that is tested.

**What the critic saw.** A throwaway program (not kept) with made-up pools of the three sizes, made-up lists and made-up types, 200 tries a cell, one pool for each of six cells and a second one for two of them (there, behaviour knew more at H29's sizes). No stored list or type was scored. *No signal, one form:* a winner in 0 to 3 of 200 tries, where a fair rule gives 10. *A planted lead of 0.05, separate lists:* found in 34% to 84% of tries if only captions know something, and in 26% to 50% if both do. *Nested lists:* 56% to 100% and 32% to 90%, and in some cells a lead was not reachable. *Both know equally:* a winner in 1.5% to 14%. The settings of section 4 were chosen with this in view, their sizes come from the printed numbers named there, and **none of these numbers is a result of D74.**

### 2026-12-29, 06:39 PST: the first writer's readings of open spots, before any program and any D74 number

Nothing above is changed. Where a sentence can be read in two ways, two programs would draw other random numbers, so the reading is fixed here for both writers.

1. **A failing pair** is a pair with at least one failing drive, with the object or without. Section 4 uses this set twice: `u = rng.random(number of failing pairs)`, and the classes of "pairs kept". Pairs without a failing drive are in no class and draw nothing. A class is the two numbers (failing with the object, failing without), and classes go in the order of these two numbers.
2. **While a type is being filled it counts as having had its turn.** So a drive of the type that already sits in the target is at home, also if its pair is not known, and is not pushed out.
3. **Equal values in the choice of targets** are compared as exact fractions, so that rounding decides nothing.
4. **"In the order of `first`"** means: go through `first` as a list of places in `failing`. The same for `then` and seats.
5. **The goals of the doses** are fixed numbers: behaviour's mean no-signal score in the 200 tries plus 0.05, 0.10 and so on. For "both know", the captions' goal is behaviour's goal plus 0, 0.05 or 0.10, and not the mean that behaviour's dose really reached. Dose 0 is never the answer, because the search takes the upper end.
6. **"One shuffle for six runs"** changes the captions only. The rival keeps the shuffle that it has in the plain count.
7. **Spread** is the standard deviation with division by the number of tries (`numpy.std`).
8. **The hash of a list** is the SHA-256 of `json.dumps([sorted(group) for group in list])`, encoded as UTF-8.
9. **The gate is run pool by pool** and writes one file for each pool. Later parts ask for all five.
10. **The nine comparisons with the old counts** use the tries that name captions, because the old counts are of those.
