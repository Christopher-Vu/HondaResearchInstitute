# D79: can made-up nested lists be made like the real ones, and what becomes of D78's answers?

**Post hoc plan, made-up data and stored totals.** Written 2026-12-30 at 15:33 PST and committed alone, before any D79 program and any D79 count. It follows D78 (`results/h21/d78-captions-against-a-tree/report.md`). It opens stored or printed totals and the route manifest that D78 opens, and no outcome, group or description of a real drive. So it is no look at H28's drives (the ledger `results/h21/m1-h28-posthoc-chain/ledger.md` stays at 35), and the raw data of H29, UniAD and the test pools stay closed. It changes no locked word. No number that comes out of it is a measurement on a real pool.

## Words

- **Pair, failure type, link, strength (0, 30%, 60%), same score, same knowledge, true lead, N, clean answer, matched shuffle, exaggeration** and all words in `code type` that are not defined here are those of D78's plan. A lead is the captions' score minus the tree's. The **rule** names a row if the study's 95% interval of the lead (2,000 draws of pairs, seed 0) leaves out 0.
- **One cut:** a tree of failing drives cut once into ten groups. **Nested list:** the same tree cut into 2, 3, 5, 6 and more groups until ten different groups are listed. This is behaviour's list in the paper.
- **Counted type, pair, drive:** a type is counted if its object raises the failure rate enough (the study's rule). A counted pair fails with the object of a counted type, and these failing drives are counted drives. The score asks how well the groups match them.
- **Name:** what a made-up description gives a drive: its type (chance = link, the whole pair at once), else its pair (chance 0.6), else nothing that another drive has. All drives with one name go to one group of the one cut (a **leaf**).
- **Lift:** a list's score minus its mean score after the types are dealt anew among pairs with equally many failing drives. The subtracted mean is the list's **chance level**.
- **No signal, pairs kept:** D74's way of counting. One pool and its lists stay, the pairs trade places as whole pairs, and the types are dealt anew. Nobody knows anything then, so every named row is a false winner.
- **P5, P3, P2:** H28's drives with all five seeds, seeds 27 to 29, and seeds 30 and 31. P3 and P2 are parts of P5.

## What is known, and what it says about the reason

D78's made-up nested lists have too little signal and too many false winners. The same trees cut once have the right signal.

| | P5 | P3 | P2 |
|---|---:|---:|---:|
| Lift of the nested list: real / D78's | 0.0474 / 0.0258 | 0.0415 / 0.0181 | 0.0571 / 0.0321 |
| Lift of the one cut: real / D78's | 0.0665 / 0.0664 | 0.0602 / 0.0595 | 0.0759 / 0.0782 |
| Captions named without a signal, of 1,000: real / D78's | 139 / 602 | 252 / 439 | 99 / 319 |
| Mean lead in these tries: real / D78's | 0.0177 / 0.0238 | 0.0259 / 0.0248 | 0.0154 / 0.0217 |

Two things follow by arithmetic, before any count:

1. **A part of the gap has nothing to do with types.** The false winners are counted after the types are dealt anew. So this count cannot hear which type stood where. It hears only the sizes, the places, and how the drives of the pairs lie over the groups. A feature that does no more than bring alike types together cannot repair it.
2. **Bringing alike types together is not enough on P5.** At link 1 every pair stands with its type at every height of the tree. Even there D78's nested list on P5 stays below about 0.142 (by its stored cells it cannot lead captions that know nothing, 0.092, by 0.05). The real list scores 0.1467, and D77 puts the link of its tree at 0.75, not at 1.

What is left is **where** the counted drives stand. In D78 a name goes to a branch of the tree by the branch's size only. The first cut on P5 splits 288 drives from 27, so a type lands on the small side in about 8% of cases. But the small side holds places 2 and 3 of the list, where a good match counts most.

## The made-up nested list of D79

Pools, names, captions' lists, group sizes and joins are D77's and D78's, by import (`made_up`, `texts`, `row_lists`, `tree_grouping`, `nested_groups`, `JOINS`). Three things are new. With all three off, D78's lists must come back exactly.

**Always on: go on cutting.** If the joins give fewer than ten groups, the leaves that are not listed yet are added, larger ones first and equal ones by their first drive, until there are ten. The real rule goes on cutting in the same way. This has no strength. Its own effect on the lift is printed.

**Feature 1, `apart`: the counted failures stand apart from the rest.** The study's tree (Ward's method) tends to split off first what is least like everything else. A type is counted because drives fail more often with its object, and such failures may look unlike the ordinary ones. This is a reason to try the feature. How counted drives really lie over behaviour's groups is not stored, and it is not looked up. Line 1 below hears this feature only in part, because D74's pairs trade places with all pairs that have equally many failing drives, counted or not.

- *Counted name:* a name with at least one counted drive under it. This holds at every link, also at 0.
- *The tree:* the known groups are those of `JOINS`, without groups of single drives. The parts of a group are the largest known groups inside it, and what they leave over is one more part. A group with no known group inside it has its leaves as parts.
- *Chance of a leaf for a counted name:* start at the top. At each group a part has the weight size^(1 - apart), and its chance is its weight divided by the sum of weights. The chances along the way are multiplied. `apart` = 0 is by size, as in D78. `apart` = 1 gives every part the same chance.
- *All other names* fill what is left, so that the mean sizes stay as stored: the chance of a leaf is in proportion to (N x its share of the size - C x its chance for a counted name), or 0 if that is negative, where N is the number of failing drives and C the number under counted names in this try.
- One random number a name, as in D78, read against the running sum of these chances. With `apart` = 0 the sizes themselves are used.

To check by hand, chances at `apart` = 0.5 of the leaves in the order of their size: P5 0.2866, 0.1346, 0.2342, 0.1126, 0.1499, 0.0821. P3 0.1540, 0.1257, 0.2297, 0.1718, 0.1611, 0.0717, 0.0861. P2 0.1655, 0.0901, 0.2333, 0.0995, 0.0652, 0.0622, 0.1693, 0.0393, 0.0757.

**Feature 2, `close`: what belongs together stands close in the tree.** Used only if feature 1 is not enough. For a counted type that at least one pair names, take the side of the first cut on which the type's leaf lies. Every other counted name of that type gets, with the chance `close`, a new leaf on this side, by the chances above within the side. This changes no mean size. Its two random numbers a name are drawn after all of D78's.

**Tried in thought and left out:** the size of the big group (stored, and already right on average); repeated groups (the real rule leaves them out, and so do the joins); other ways to fill the groups of one drive (no stored total says what they hold).

## Part 1: setting the strengths, then tests that did not set them

**A strength set on the lift is a weaker line than one taken from a stored total directly.** The five features of D77 rest on stored totals of their own (only its links were set on a lift, that of the one cut). `apart` and `close` have none. They take the value that makes one number right, so a matched lift is no evidence for them. Only the six tests below are.

**Targets that set something**

| What | P5, P3, P2 | File and key |
|---|---|---|
| Lift of the one cut, sets the tree's link | 0.0665, 0.0602, 0.0759 | `results/h21/d72-one-grouping-rule/results.json`, `cells` with descriptions `first`, row `B3_behaviour`, metric `rank_averaged`, rule `main`: `rebuilt` - `chance.pairs_kept.rebuilt` |
| Lift of the nested list, sets `apart`, then `close` | 0.0474, 0.0415, 0.0571 | the same cells: `stored` - `chance.pairs_kept.stored` |
| Sizes of the leaves and of the nested list | as in D78's plan | the same file, `pools`: `rebuilt.B3_behaviour["10"]`, `stored.B3_behaviour` |
| Captions' links; m (how alike the six lists are) | 0.4717, 0.5208, 0.6242; 0.074, 0.066, 0.045; `price_leaves` 0.0617 | `results/h21/d77-scatter-of-leads/results.json`, `question_1.settings["all five"]` |

**How they are set,** for each of the three trees on its own, on 1,000 planting pools:

1. For `apart` = 0, 0.1 to 0.8 and links 0, 0.1 to 1, both lifts are taken from the same pools and random numbers (D77's `level`, 100 deals). For each `apart`, the link is the one at which the one cut has its stored lift. Then the nested lift is read at this link. Curves are made non-decreasing with a running maximum and joined by straight lines, as in D78.
2. `apart` is the smallest value at which the nested list has its stored lift. A grid value may be used only if there, and at all smaller ones, the **sizes hold**: at its link, every known group and leaf with a stored size of 10 or more has a mean size within 1/1.15 to 1.15 of it.
3. If no allowed value is enough, `apart` stays at the largest allowed one, and `close` = 0, 0.25, 0.5, 0.75, 1 is read in the same way.
4. **Proof:** on 1,000 new pools both lifts lie within 0.005 of the stored ones, and the sizes hold. (0.005 is the study's usual limit for a goal that was missed. D78 misses the nested lift by 0.022 to 0.025.)

The strengths and the proof go into `dials.json`, which is **committed before any test below is run**. All features are in the program by then. None is added, changed or set again later.

**Tests that set nothing.** 400 pools a tree with 100 tries and 25 intervals each for lines 1 to 4 (D77's `kept_leads`), 50 pools with 20 tries each for lines 5 and 6 (D77's `Planting`, with the nested list as a table of places and seats, as D74 had it). Captions have the links above, and the tree has the link that was set.

| | Test | Stored for P5, P3, P2 | Passes if |
|---|---|---|---|
| 1 | Captions named, no signal, pairs kept, nested list | 139, 252, 99 of 1,000; mean 163 | the mean of the three made-up shares is from half to twice the stored mean (0.082 to 0.327) |
| 2 | Spread of these leads | 0.0131, 0.0194, 0.0166 | made-up / stored is within 1/1.15 to 1.15 on average and within 1/1.3 to 1.3 on each pool |
| 3 | Half width of the interval | 0.0381, 0.0580, 0.0446 | the same |
| 4 | The one cut is not spoiled: its spread and half width | 0.0129, 0.0192, 0.0185; 0.0349, 0.0481, 0.0462 | the same, for both |
| 5 | A planted lead of 0.05 is found, only captions know something | 946, 692, 681 of 1,000; mean 773 | the mean of the three made-up shares lies within 100 of 1,000 of it |
| 6 | The same, both rows know something | 290, 205, 192; mean 229 | the same |

Stored numbers: `results/h21/d74-false-winners-equal-lists/results.json`. Lines 1 to 4: `comparisons` with first `caption`, second `B3_behaviour`, form `as printed` (line 4: `separate`), `counts["no signal, pairs kept"]["own"]`: `first`, `half_width`, and the spread = `half_width` / (1.96 x `width_over_spread`). Lines 5 and 6: `planted` with form `as printed`, sizes `own`, settings `one knows, +0.05` and `both know, +0.05`: `found.first`. The doses are found as in D74, on 200 pools of their own and from mean scores only: behaviour's mean score without a signal, plus 0.05 for the captions in line 5; plus 0.07 for behaviour and 0.12 for the captions in line 6.

**Why these limits are fair.** Lines 1 to 3 are the rule by which D78 called its own list `unlike H28's`, unchanged: D78's lists fail line 1 (2.8 times) and pass lines 2 and 3. Two programs differed by 12% in that count (453 and 404 on average) with 200 pools; here are 400. The real counts differ by 2.5 times from pool to pool, each comes from one pool, and the three pools share drives. So a limit much tighter than a factor of 2 would test luck. 100 of 1,000 is the difference from which on D74 said that finds are lost. A pass is still a modest thing: the lists are then not visibly wrong in six tests.

**Lines 5 and 6 cannot hear the two features much.** D74's planting moves single drives first, so little but sizes and overlaps is left. They test the made-up list as a whole, and part 2 needs them, because it counts found leads. All six tests are also run on D78's lists. A line that both fail is a fault of the shape and not of the features.

**How far luck reaches.** For D78's lists and for the new ones, the lift and the share of line 1 are kept for each pool. The luck range of an average over three real pools is the made-up average plus or minus 1.96 x the root of the summed variances between pools, divided by 3 (for line 1 the variance from only 25 tries a pool is taken off). It treats the three pools as independent, which they are not, so the true range is wider. If the real average lies inside the range of a list that fails, the mark **`luck could do it`** stands beside the word. For D78's lists it would mean that three pools cannot tell them from the real ones by this number.

| Word of part 1 | When |
|---|---|
| `matched, and passes` | the proof holds on all three trees and all six lines pass |
| `matched, but fails` and the names of the lines | the proof holds, and a line fails |
| `cannot be matched` | on at least one tree `apart` and `close` = 1 together do not reach the lift with sizes that hold, or the proof fails |
| Mark `at the line` | a limit of a line lies inside the middle 95% of its value over 2,000 redraws of the made-up pools, or a lift misses its target by 0.004 to 0.006 |

After `cannot be matched` the six lines are still run at the largest strengths that were tried, and printed without a word.

**Printed beside it, without a word:** the share of names whose chance was cut to 0; the chance level of the nested list beside the stored 0.0993, 0.1079, 0.1150 (mark `chance level unlike H28's` if made-up / stored is outside 1/1.15 to 1.15 on average); the order-free lift (metric `top10`) beside the stored 0.0738, 0.0714, 0.0913; lists under ten groups; lines 1 to 6 for each pool.

## Part 2: D78's answers with the new lists

It runs if the lift is matched. **It gets words only after `matched, and passes`.** After `matched, but fails` the same numbers are printed without any word. After `cannot be matched` it is not run. A mark `at the line` of part 1 stands in every sentence.

- **All rules, bars, words and marks are D78's, unchanged.** The program calls D78's own functions with the new lists in place of the old. Every tree keeps the strengths of the pool that it comes from. Where the three trees take turns (the price, H29, SimLingo's test pool, UniAD), so do their strengths.
- **Price,** ten types: one traffic seed with 240, 320, 400, 560 and 800 pairs, six seeds with 200, 320, 400, 560 and 800. 1,000 tries a cell; 1,600 planting pools up to 400 pairs, 800 above. Same score, a lead of 0.05 and the same knowledge at all three strengths, with the nested list and the one cut. All these sizes are among D78's. N at the smallest size means "at most this", and what D78 reads at 1,200 pairs if there is no N is read at 800. D78's further tries at N and its line with the very same names are not run.
- **The six pools:** the table of D78's section 4 with its strengths (60, 60, 60, 0, 60 and 0%) and its turn-round lines: named at the same score; a true lead of 0.03, 0.05, 0.08 and 0.12 found; the exaggeration. 2,000 tries and 4,000 planting pools for each pool.
- **Same score and same knowledge stay apart,** in separate columns and sentences, as in D78.
- **Beside each number stands D78's.** Two shares differ if their exact 95% intervals do not overlap.
- If the link that part 1 sets for a tree of H28 is nearer to 30% than to 60%, that pool gets the mark `behaviour's link moved`, and its words at 30% stand beside the headline.

**What the borrowed strength limits.** The strengths come from H28's three trees. On H29 and UniAD other driving models made the failures, and this plan has no stored total that could set a strength there. At their strength of 0 no pair names a type, so `close` does nothing and only `apart` acts, unless the tree's link has to be raised to reach the captions' score. So their words, and SimLingo's, hold **if** behaviour's tree there is like H28's. Only D78's marks on the printed half width and on the false winners on real drives (20, 17, 32 and 96 of 200) can speak against it.

## Part 3: where the lean comes from

D78 saw that the middle of the interval lies above the lead (the **shift**) against a nested list, by 0.005 to 0.018 at the same score, and hardly against one cut (0 to 0.005). It named no reason. **The question:** does the shift come from choosing the best group anew in every draw?

The score takes, for each type and place, the best group so far. In every draw of pairs this best group is chosen again, and this can only raise the score of the draw. Ten separate groups may offer more chances for this than ten nested ones that share most of their drives.

**The check.** In the same tries and draws, the best group of each type and place is the one that is best in the pool as it stands (equal ones: the earlier place), and it is **held** in all 2,000 draws. The lead itself does not change. It is read at the same score at each pool's own strength, on all six pools, 2,000 tries, against the nested list and the one cut. It is run on D78's own cells (its streams and stored links) and, if part 2 ran, on the new ones. The word comes from the new lists after `matched, and passes`, otherwise from D78's.

S is the mean shift over the six pools as the rule stands, H the same with the choice held.

| Word | When |
|---|---|
| `no shift to explain` | S is not above 0.005 |
| `yes, the new choice makes the shift` | H is at most a third of S |
| `no` | H is at least two thirds of S |
| `partly` | in between |
| Mark `at the line` | a limit lies inside the middle 95% of its value over 2,000 redraws of the tries |

**How much the shift matters** is counted from the same intervals, moved so that their middle lies on the lead: `the shift makes the lean` if D78's mark `the interval leans` (towards captions) is left on at most one pool, `it does not` if on at least five, otherwise `on some pools`. The captions named with the moved interval and with the held choice stand beside the shares as they are, each with D78's word for the same score. What is still `not fair` then does not come from the shift.

Beside it stands the shift of each row alone, and one mark. The six printed intervals show no such shift: their middles lie -0.0035, -0.0210, +0.0060, -0.0025, +0.0035 and +0.0140 from the leads, on average -0.0006 (arithmetic on the printed numbers, in the order of D78's pools). The mark `the printed intervals do not show this shift` comes if, among 10,000 random sets of one try from each pool's cell nearest to the printed lead, fewer than 2.5% have an average as low as this.

**Why not half of the pairs without replacement:** such draws scatter as much as the study's, so the best group would be chosen anew there too, and a shift that stays would not say why. **Neither the held choice nor the moved interval is proposed as a method.** They are probes on made-up pools, and nobody may read a real lead with them.

## What each word changes in the paper

The main session writes the paper. Every sentence says "on made-up pools (post hoc)". The counts on real drives (139, 252 and 99 of 1,000; 20, 17, 32 and 96 of 200) always come first and are never replaced.

D78 proposes for Section 4.1, after the sentence on SimLingo's +0.038: *"On made-up pools with the totals of SimLingo's test pool and of UniAD (post hoc) our rule names captions in 28% and 42% of tries though both rows score the same on average, where 2.5% are due, but in 8% and 2% if behaviour's tree is cut once, and our made-up nested list is unlike the real one. So these two leads may be weaker evidence than their intervals say."*

| Result | That sentence | Section 6 and the appendix |
|---|---|---|
| `matched, and passes`; both pools `not fair` | The new shares replace the four old ones. "and our made-up nested list is unlike the real one" becomes "with nested lists that have the real ones' signal". "may be" becomes "are, if their trees are like H28's," | The new N is the price of the paper's own comparison, and "unlike the real one" goes. E.3 gets both tables side by side |
| `matched, and passes`; both `fair enough` | It is not used. Instead: "[...] names captions in x% and y% of tries [...], close to the 2.5% that are due." D78's 28% and 42% go to the appendix as those of a list with too little signal | The same |
| `matched, and passes`; the pools differ, or `in between` | Both shares, and "weaker evidence" only for a pool that is `not fair` | The same |
| `matched, but fails` | "How often our rule names captions against a list like behaviour's, if both score the same, is not settled: it is 28% and 42% on one made-up version and x% and y% on another that has the real signal but fails [line]." No "so" | Both N, and "the price of our own comparison is open" |
| `cannot be matched` | "[...] is open: no made-up nested list of ours has the real one's signal (28% and 42% on the one we have)." No "so" | "The price of our own comparison is open." D78's 400 stands in the appendix only |
| Mark `luck could do it` on D78's lift | "unlike the real one" becomes "with a lower signal than the real one on three pools, which luck could explain" | The same |
| Part 3, any word | none | One sentence in E.1 with the answer, H beside S, and that no new interval follows from it |

No result turns "not shown" into "no lead" or a "yes" into "no".

## Checks before the counts. If one fails, nothing further runs

- **a. D78 comes back exactly.** With all new things off, the new code gives D78's stored `question_2.cells["H28, all five seeds"]` for the nested list at 60% (same score, same knowledge, lead +0.05; 2,000 tries) and `question_1.sizes["1 seeds, 10 types, 320 pairs"]` for the nested list at 60%, with D78's streams and stored links: every count exactly, every mean to 0.000000000001. In part 3 the counts as they are of all six pools must be D78's stored ones too.
- **b. The tree.** The chances above come out, they sum to 1, and at `apart` = 0 they are the shares of the sizes. On 200 test pools with `apart` = 0.3, the expected size of every leaf (from the chances and C) is N x its share wherever nothing was cut to 0.
- **c. The lists.** On 200 test pools with `apart` = 0.3 and `close` = 0.5: at most ten groups, none empty, none twice, two groups share no drive or one lies inside the other, and with `close` = 1 all counted drives of a named type (but those in groups of one) lie on one side of the first cut.
- **d. The scorer.** Leads and intervals equal those of H29's reader on 20 test pools to 0.000000000001 (D78's line d with the new lists).
- **e. Planting.** With dose 0 a list does not change. With any dose every group keeps its size and every two groups their overlap.
- **f. The held choice.** With every pair drawn once the held score is the score. In every draw it is never above the free one. Both hold against a slow version that is written out by hand for one small list.

These checks print no lift, lead or count of a named row for the new lists. After the counts, a same-score cell whose mean lead is more than 4 standard errors from 0 is a fault to explain.

## Random numbers

`numpy.random.default_rng` with lists that start with 79. [79, 1 to 3, tree, number]: planting pools of part 1, their lists, their deals. [79, 4 to 6, ...]: the proof, in the same way. [79, 7, 0 to 2, ...]: lines 1 to 4. [79, 8, ...]: lines 5 and 6, planting and counts apart. [79, 9, ...]: all redraws. [79, 11 to 14, ...] and [79, 15 to 18, ...]: the price and the six pools, in D78's order (pools, rows, planting pools, their rows). All lists that are compared inside one part share these streams. Part 3 on D78's cells reads D78's own streams. Tests and checks use first numbers 7900 to 7919, the timing sketch used 7999, the second program uses 7979. Each part is run once. If a repair makes a second run needed, both are reported.

## Second program

Another agent writes it from this plan alone, before it opens the first program, its results or the report. It may import the study's scorer and D78's `second.py`. It writes the tree, both features, the longer cutting, the counts and the held choice itself. It takes the strengths from `dials.json`, so that a difference cannot come from another setting. It counts:

- both lifts and the mean sizes at these strengths (1,000 pools a tree), and lines 1 to 6;
- the price with the nested list, both designs: N and the next smaller size (without an N, the two largest), same score and a lead of 0.05 at all strengths;
- the six pools with the nested list at the word's strength: same score, same knowledge, 0.03, 0.05, 0.08, 0.12 and the exaggeration, 2,000 tries;
- part 3 on the lists that give its word, nested list only.

If the lift cannot be matched, it takes the largest strengths that were tried and shows with its own lists that they fall short on the trees that the first program names. It **agrees** if each word is the same, or the numbers on which it hangs are `at the line` in one program, and if the exact 95% intervals of each count overlap (lifts, shifts and exaggerations: within 4 of their common standard errors). A word that the two do not share is not given, and part 2 has words only if both programs say `matched, and passes`.

## Files, order and cost

`results/h21/d79-nested-lists-like-the-real-ones/`: `run.py`, `dials.json`, `results.json`, `second.py`, `second.json`, `report.md`; and `tests/test_d79_nested_lists_like_the_real_ones.py`. Commits: this plan alone, a critic's repairs, program and tests, `dials.json`, counts, second program, report. A part is one file in a folder outside the repository, so a stopped run goes on. At most two processes, `OMP_NUM_THREADS=1`, 0 SU, no paid call.

**Timing sketch** (2026-12-30, 15:28 to 15:32 PST, one process on this laptop, outside the repository). It printed seconds, the chances above, and that at `apart` = 0 the lists of 60 test pools are D78's. It printed no score, lift, lead, size or count of a made-up list. All but the two lines on the six tests were timed with an earlier formula for the chances, which costs the same.

| Part | Measured | Minutes for one process |
|---|---|---:|
| Part 1, strengths and proof | 0.019 to 0.029 s a pool with 88 lists | 3 |
| Part 1, six lines on two kinds of lists | 0.08 to 0.11 s a pool; 0.003 s a planted try | 5 |
| Price | 0.066 to 0.150 s a try; 0.009 to 0.090 s a planting pool | 23 |
| Six pools with turn-round lines | 0.007 to 0.067 s a try; 0.005 to 0.010 s a planting pool | 16 |
| Part 3, two kinds of lists | 0.007 to 0.013 s a try | 4 |
| Checks | not timed, from the numbers above | 4 |

That is about 55 minutes for one process, so **about 28 on two**. If the forecast after the checks says more than 40 minutes on two, 800 pairs with six seeds goes first (then "none up to 560" there), and after it the turn-round lines.

## Guesses, made before any count

- Part 1: `cannot be matched` 40%, `matched, but fails` 45%, `matched, and passes` 15%. Feature 1 alone is enough on all three trees: 35%.
- If the lift is matched, a line fails: line 1 50%, line 2 or 3 25%, line 4 25%, line 5 35%, line 6 45%. The new lists give fewer false winners than D78's on all three trees: 85%.
- D78's lists pass lines 5 and 6: 45%. `luck could do it` stands beside D78's lift: 25%, beside its line 1: 20%.
- Part 2, if it runs: at the same score `not fair` on SimLingo's test pool 85%, on UniAD 85%, on all six 70%. The rule names captions there less often than with D78's lists on at least five of six pools: 65%. N against the nested list: 400 50%, 560 25%, 320 or less 20%.
- Part 3: `yes` 45%, `partly` 35%, `no` 20%. `the shift makes the lean` 45%, `on some pools` 40%. With the moved interval captions are still `not fair` on at least four pools: 70%.

## What D79 cannot show

- **That the features are how a real tree works.** They were chosen after D78's gap was known, and their strengths come from the lift. Another feature could match as well and give other answers in part 2. If two programs agree, they agree about this plan and not about real trees.
- **What `cannot be matched` leaves open.** It is about these two features on these joins. It does not say that no made-up list can be like the real one.
- **How counted drives lie over behaviour's real groups.** This is not stored. Counting it would be a new look at H28's drives, which only the main session may decide.
- **Much about H29, UniAD and SimLingo's test pool.** Their strengths are borrowed (part 2).
- **Three pools are few,** and they share drives. A pass can be luck, and so can a failure.
- **Why a tried shift is there, beyond the one reason that part 3 tests.** With `no` or `partly` the rest stays without a reason. The interval also keeps the lists as they are, while a true lead here is a mean over new pools, texts and groups. Part 3 does not take this apart.
- **Nothing about a true lead on a real pool.** No printed lead is corrected.
