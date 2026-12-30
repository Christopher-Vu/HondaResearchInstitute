# D79: can made-up nested lists be made like the real ones, and what becomes of D78's answers?

**Post hoc plan, made-up data and stored totals.** Written 2026-12-30 at 15:33 PST and committed alone, before any D79 program and any D79 count. **A critic repaired it on the same day (15:44 PST), still before any program and any count** (list at the end). It follows D78 (`results/h21/d78-captions-against-a-tree/report.md`). It opens stored or printed totals and the route manifest that D78 opens, and no outcome, group or description of a real drive. So it is no look at H28's drives (the ledger `results/h21/m1-h28-posthoc-chain/ledger.md` stays at 35), and the raw data of H29, UniAD and the test pools stay closed. It changes no locked word. No number that comes out of it is a measurement on a real pool.

## Words

- **Pair, failure type, link, strength (0, 30%, 60%), same score, same knowledge, true lead, N, clean answer, matched shuffle, exaggeration** and all words in `code type` that are not defined here are those of D78's plan. A lead is the captions' score minus the tree's. The **rule** names a row if the study's 95% interval of the lead (2,000 draws of pairs, seed 0) leaves out 0.
- **One cut:** a tree of failing drives cut once into ten groups. **Nested list:** the same tree cut into 2, 3, 5, 6 and more groups until ten different groups are listed. This is behaviour's list in the paper.
- **Counted type, pair, drive:** a type is counted if its object raises the failure rate enough (the study's rule). A counted pair fails with the object of a counted type, and these failing drives are counted drives. The score asks how well the groups match them.
- **Name:** what a made-up description gives a drive: its type (chance = link, the whole pair at once), else its pair (chance 0.6), else nothing that another drive has. All drives with one name go to one group of the one cut (a **leaf**).
- **Lift:** a list's score minus its mean score after the types are dealt anew among pairs with equally many failing drives. The subtracted mean is the list's **chance level**.
- **No signal, pairs kept:** D74's way of counting. One pool and its lists stay, the pairs trade places as whole pairs, and the types are dealt anew. Nobody knows a type then, so every named row is a false winner.
- **P5, P3, P2:** H28's drives with all five seeds, seeds 27 to 29, and seeds 30 and 31. P3 and P2 are parts of P5.

## What is known, and what it says about the reason

D78's made-up nested lists have too little signal and too many false winners. The same trees cut once have the right signal.

| | P5 | P3 | P2 |
|---|---:|---:|---:|
| Lift of the nested list: real / D78's | 0.0474 / 0.0258 | 0.0415 / 0.0181 | 0.0571 / 0.0321 |
| Lift of the one cut: real / D78's | 0.0665 / 0.0664 | 0.0602 / 0.0595 | 0.0759 / 0.0782 |
| Captions named without a signal, of 1,000: real / D78's | 139 / 602 | 252 / 439 | 99 / 319 |
| Mean lead in these tries: real / D78's | 0.0177 / 0.0238 | 0.0259 / 0.0248 | 0.0154 / 0.0217 |
| What joining costs (one cut minus nested, first two rows): real / D78's | 0.0191 / 0.0405 | 0.0187 / 0.0414 | 0.0188 / 0.0461 |

Four things follow by arithmetic, before any count:

1. **A part of the gap has nothing to do with types.** The false winners are counted after the types are dealt anew. So this count cannot hear which type stood where. It hears only the sizes, the places, and how the drives of the pairs lie over the groups. A feature that does no more than bring alike types together cannot repair it.
2. **Bringing alike types together is not enough on P5.** At link 1 every pair stands with its type at every height of the tree. Even there D78's nested list on P5 stays below about 0.142 (by its stored cells it cannot lead captions that know nothing, 0.092, by 0.05). The real list scores 0.1467, and D77 puts the link of its tree at 0.75, not at 1.
3. **The real nested list seems to have a higher chance level too.** D78 stored none for its own list. But on P3 and P2 its strength of 60% lies next to D77's links (0.61 and 0.58), and there its mean score minus its lift is about 0.096 and 0.109, where 0.108 and 0.115 are stored for the real lists. The chance level sets nothing below, so it can be a test.
4. **Luck could make a large part of the gap.** By D78's report a count of named rows from 200 pools has a standard error of 20 to 24 of 1,000, so the share of one pool has a standard deviation of about 0.28 to 0.34. The shares 0.163 (real, average) and 0.453 (D78's) are 0.29 apart, and the three real pools are nearly one. The nested lifts are 0.023 apart, and D78's leads scatter by 0.024 to 0.039 from pool to pool at the same score and 60%. What speaks against luck is that the one cut fits on the same drives, so that only the cost of joining is off. The mark `luck could do it` (part 1) asks this question before anybody calls D78's list wrong.

What is left is **where** the counted drives stand. In D78 a name goes to a branch of the tree by the branch's size only. The first cut on P5 splits 288 drives from 27, so a type lands on the small side in about 8% of cases. But the small side holds places 2 and 3 of the list, where a good match counts most.

## The made-up nested list of D79

Pools, names, captions' lists, group sizes and joins are D77's and D78's, by import (`made_up`, `texts`, `row_lists`, `tree_grouping`, `nested_groups`, `JOINS`). Three things are new. With all three off, D78's lists must come back exactly.

**Always on: go on cutting.** If the joins give fewer than ten groups, the leaves that are not listed yet are added, larger ones first and equal ones by their first drive, until there are ten or no leaf is left. The real rule goes on cutting in the same way. This has no strength. Its own effect on the lift is printed.

**Feature 1, `apart`: the counted failures stand apart from the rest.** The study's tree (Ward's method) joins last what costs most to join, so the two sides of its first cut are far apart in what the tree sees. A type is counted because drives fail more often with its object, and such failures may look unlike the ordinary ones. This is a reason to try the feature. How counted drives really lie over behaviour's groups is not stored, and it is not looked up. Line 1 below hears this feature only in part, because D74's pairs trade places with all pairs that have equally many failing drives, counted or not. Line 7 hears it in full.

- *Counted name:* a name with at least one counted drive under it. This holds at every link, also at 0.
- *The tree:* the known groups are those of `JOINS`, without groups of single drives. The parts of a group are the largest known groups inside it, and what they leave over is one more part. A group with no known group inside it has its leaves as parts.
- *Chance of a leaf for a counted name:* start at the top. At each group a part has the weight size^(1 - apart), and its chance is its weight divided by the sum of weights. The chances along the way are multiplied. `apart` = 0 is by size, as in D78. `apart` = 1 gives every part the same chance.
- *All other names* fill what is left, so that the mean sizes stay as stored: the chance of a leaf is in proportion to (N x its share of the size - C x its chance for a counted name), or 0 if that is negative, where N is the number of failing drives, C the number under counted names in this try, and a share of the size is one among the leaves with more than one drive. The groups of one drive are filled last, as in D77.
- One random number a name, as in D78, read against the running sum of these chances. With `apart` = 0 the sizes themselves are used.

To check by hand, chances at `apart` = 0.5 of the leaves in the order of their size: P5 0.2866, 0.1346, 0.2342, 0.1126, 0.1499, 0.0821. P3 0.1540, 0.1257, 0.2297, 0.1718, 0.1611, 0.0717, 0.0861. P2 0.1655, 0.0901, 0.2333, 0.0995, 0.0652, 0.0622, 0.1693, 0.0393, 0.0757.

**Feature 2, `close`: what belongs together stands close in the tree.** Used only if feature 1 is not enough. For a counted type that at least one pair names, take the side of the first cut on which the type's leaf lies. Every other counted name of that type gets, with the chance `close`, a new leaf on this side, by the chances above within the side. This changes no mean size, because the type's own leaf is drawn by the same chances. Its two random numbers a name (move or not, then which leaf) are drawn after all of D78's.

**Tried in thought and left out:** the size of the big group (stored, and already right on average); repeated groups (the real rule leaves them out, and so do the joins); other ways to fill the groups of one drive (no stored total says what they hold). **The same roads close together** are left out too: the drives of one pair that share no name could stand on the same side. The lift cannot set such a strength, because the matched deal keeps pairs whole, so roads count in the score and in the chance level alike. If line 1 or 7 fails, this is the first reason that nobody has tested, and the report may not name it as the cause.

## Part 1: setting the strengths, then tests that did not set them

**A strength set on the lift is a weaker line than one taken from a stored total directly.** The five features of D77 rest on stored totals of their own (only its links were set on a lift, that of the one cut). `apart` and `close` have none. They take the value that makes one number right, so a matched lift is no evidence for them. Only the seven tests below can be.

**Targets that set something**

| What | P5, P3, P2 | File and key |
|---|---|---|
| Lift of the one cut, sets the tree's link | 0.0665, 0.0602, 0.0759 | `results/h21/d72-one-grouping-rule/results.json`, `cells` with descriptions `first`, row `B3_behaviour`, metric `rank_averaged`, rule `main`: `rebuilt` - `chance.pairs_kept.rebuilt` |
| Lift of the nested list, sets `apart`, then `close` | 0.0474, 0.0415, 0.0571 | the same cells: `stored` - `chance.pairs_kept.stored` |
| Sizes of the leaves and of the nested list | as in D78's plan | the same file, `pools`: `rebuilt.B3_behaviour["10"]`, `stored.B3_behaviour` |
| Captions' links; m (how alike the six lists are) | 0.4717, 0.5208, 0.6242; 0.074, 0.066, 0.045; `price_leaves` 0.0617 | `results/h21/d77-scatter-of-leads/results.json`, `question_1.settings["all five"]` |

**How they are set,** for each of the three trees on its own, on 1,000 planting pools:

1. For `apart` = 0, 0.1 to 0.8 and links 0, 0.1 to 1 (99 lists of each kind), both lifts are taken from the same pools and random numbers (D77's `level`, 100 deals). For each `apart`, the link is the one at which the one cut has its stored lift. Then the nested lift is read at this link. Curves are made non-decreasing with a running maximum and joined by straight lines, as in D78.
2. `apart` is the smallest value at which the nested list has its stored lift. A grid value may be used only if there, and at all smaller ones, the **sizes hold**: at its link, every known group and leaf with a stored size of 10 or more has a mean size within 1/1.15 to 1.15 of N x its share. `apart` = 0 may always be used. Between two grid values the link is read from the straight line between their links.
3. If no allowed value is enough, `apart` stays at the largest allowed one, and `close` = 0, 0.25, 0.5, 0.75, 1 is read in the same way, with the link set again for each value.
4. **Proof:** on 1,000 new pools both lifts lie within 0.005 of the stored ones, and the sizes hold. (0.005 is the study's usual limit for a goal that was missed. D78 misses the nested lift by 0.022 to 0.025.)

The strengths, the two lifts and the sizes of the proof go into `dials.json`, which is **committed before any test below is run**. The chance level is not written there, because line 7 reads it. All features are in the program by then. None is added, changed or set again later.

**Tests that set nothing.** 400 pools a tree with 100 tries and 25 intervals each for lines 1 to 4 (D77's `kept_leads`), 50 pools with 20 tries each for lines 5 and 6 (D77's `Planting`, with the nested list as a table of places and seats, as D74 had it). Line 7 is read from the pools of the proof (D77's `level`). Captions have the links above, and the tree has the link that was set.

| | Test | Stored for P5, P3, P2 | Passes if |
|---|---|---|---|
| 1 | Captions named, no signal, pairs kept, nested list | 139, 252, 99 of 1,000; mean 163 | the mean of the three made-up shares is from half to twice the stored mean (0.082 to 0.327) |
| 2 | Spread of these leads | 0.0131, 0.0194, 0.0166 | made-up / stored is within 1/1.15 to 1.15 on average and within 1/1.3 to 1.3 on each pool |
| 3 | Half width of the interval | 0.0381, 0.0580, 0.0446 | the same |
| 4 | The one cut is not spoiled: its spread and half width | 0.0129, 0.0192, 0.0185; 0.0349, 0.0481, 0.0462 | the same, for both |
| 5 | A planted lead of 0.05 is found, only captions know something | 946, 692, 681 of 1,000; mean 773 | the mean of the three made-up shares lies within 100 of 1,000 of it |
| 6 | The same, both rows know something | 290, 205, 192; mean 229 | the same |
| 7 | Chance level of the nested list, and of the one cut | 0.0993, 0.1079, 0.1150; 0.1041, 0.1142, 0.1211 | as line 2, for both |

Stored numbers: `results/h21/d74-false-winners-equal-lists/results.json`. Lines 1 to 4: `comparisons` with first `caption`, second `B3_behaviour`, form `as printed` (line 4: `separate`), `counts["no signal, pairs kept"]["own"]`: `first`, `half_width`, and the spread = `half_width` / (1.96 x `width_over_spread`). Lines 5 and 6: `planted` with form `as printed`, sizes `own`, settings `one knows, +0.05` and `both know, +0.05`: `found.first`. The doses are found as in D74, on 200 pools of their own and from mean scores only: behaviour's mean score without a signal, plus 0.05 for the captions in line 5; plus 0.07 for behaviour and 0.12 for the captions in line 6; each dose is the smallest hundredth whose mean score reaches the goal. D74's true leads were not quite 0.05 (0.0520, 0.0473, 0.0486 and 0.0524, 0.0448, 0.0463), so the made-up ones stand beside them. Line 7: D72's file, the cells of the lift, `chance.pairs_kept.stored` and `.rebuilt`.

**Why these limits are fair.** Lines 1 to 3 are the rule by which D78 called its own list `unlike H28's`, unchanged: D78's lists fail line 1 (2.8 times) and pass lines 2 and 3. Two programs differed by 12% in that count (453 and 404 on average) with 200 pools; here are 400. The real counts differ by 2.5 times from pool to pool, each comes from one pool, and the three pools share drives. So a limit much tighter than a factor of 2 would test luck. 100 of 1,000 is the difference from which on D74 said that finds are lost. Line 7 has D77's limit for the average of a chance level, and that of line 2 for each pool.

**What the lines can hear.**

- Lines 2 and 3 are passed by D78's lists, and line 4 by D77's one cut (known). They can only find damage that the features do.
- Lines 5 and 6 hardly hear the features. D74's planting moves single drives first, so little but sizes and overlaps is left. They test the made-up list as a whole, and part 2 needs them, because it counts found leads.
- Line 7 hears `apart` in full. The features move the score, only the score minus the chance level was matched, and nothing holds the chance level in place. For the one cut D77's lists are at 1.02, 1.07 and 1.10 times the stored level already (average 1.06), so there is little room upwards.
- So a pass hangs on lines 1 and 7. It says that the lists have the real ones' signal and are not visibly wrong in seven tests on three pools that are nearly one observation. It does not say that they are like real lists.

All seven tests are also run on D78's lists (everything new off, D77's links, the same pools). A line that both fail is no fault that the features brought in.

**How far luck reaches.** There are three real numbers and hundreds of made-up ones. For every line and for the nested lift, s is the standard deviation of the value (lines 2, 3, 4 and 7: made-up / stored) between the made-up pools of a tree. For a share, the luck of the few tries of a pool is taken off (the average of p(1 - p) / (n - 1), n tries). P3 and P2 are parts of P5, so the three count as one here: the **luck range** is the made-up average plus or minus 1.96 x the mean of the three s. The narrower range for three independent pools (1.96 x the root of the summed s squared, divided by 3) is printed beside it. For the lift, s is that of what is left of the nested lift after a straight line on the one-cut lift of the same pools, because the one-cut lift is already matched. The plain s stands beside it. The mark **`luck could do it`** stands beside a failed line, and beside D78's lift and D78's failed lines, if the real average lies inside the range.

**If this mark stands beside D78's lift, the strengths are fitted to a gap that luck could make.** The new lists are then a second made-up version and not a better one, even after a pass. Every sentence then gives D78's number and D79's together.

| Word of part 1 | When |
|---|---|
| `matched, and passes` | the proof holds on all three trees and all seven lines pass |
| `matched, but fails` and the names of the lines | the proof holds, and a line fails |
| `cannot be matched` | on at least one tree `apart` and `close` = 1 together do not reach the lift with sizes that hold, or the proof fails |
| Mark `at the line` | a limit of a line lies inside the middle 95% of its value over 2,000 redraws of the made-up pools, or a lift misses its target by 0.004 to 0.006 |

After `cannot be matched` the report says for each tree what stopped it: the sizes, the largest strengths, or the proof. All nested lifts of the grid are printed, also at values that the sizes forbid. The seven lines are still run at the largest allowed strengths, and printed without a word.

**Printed beside it, without a word:** the share of names whose chance was cut to 0; the mean lead of line 1's tries beside 0.0177, 0.0259 and 0.0154; the order-free lift (metric `top10`) beside the stored 0.0738, 0.0714, 0.0913; lists under ten groups; all lines for each pool.

**A mean size can hide much.** A whole type can fall on a small branch in a few pools and leave it empty in the others, while the small side on P5 has 27 drives. So the standard deviation of the size of each known group (mean of 10 or more) is printed for the new lists and for D78's. If the new one is more than 1.3 times the old one for any group, the mark `sizes vary more than D78's` stands in the sentence of part 1.

## Part 2: D78's answers with the new lists

It runs if the lift is matched. **It gets words only after `matched, and passes`.** After `matched, but fails` the same numbers are printed without any word. After `cannot be matched` it is not run. Every mark of part 1 stands in every sentence, and beside every share at the same score stands how many times as often as on the real drives these lists name the captions without a signal (line 1). Up to twice is a pass, so a share can still be too high by the same reason as in D78.

- **All rules, bars, words and marks are D78's, unchanged.** The program calls D78's own functions with the new lists in place of the old. Every tree keeps the strengths of the pool that it comes from. Where the three trees take turns (the price, H29, SimLingo's test pool, UniAD), so do their strengths.
- **Price,** ten types: one traffic seed with 240, 320, 400, 560 and 800 pairs, six seeds with 200, 320, 400, 560 and 800. 1,000 tries a cell; 1,600 planting pools up to 400 pairs, 800 above. Same score, a lead of 0.05 and the same knowledge at all three strengths, with the nested list and the one cut. All these sizes are among D78's. N at the smallest size means "at most this", and what D78 reads at 1,200 pairs if there is no N is read at 800. D78's further tries at N and its line with the very same names are not run.
- **The six pools:** the table of D78's section 4 with its strengths (60, 60, 60, 0, 60 and 0%) and its turn-round lines: named at the same score; a true lead of 0.03, 0.05, 0.08 and 0.12 found; the exaggeration. 2,000 tries and 4,000 planting pools for each pool.
- **Same score and same knowledge stay apart,** in separate columns and sentences, as in D78.
- **Same knowledge is no longer the same.** In D78 two rows with one link differ in their form only. With `apart` or `close` above 0 the tree also tells counted failures from others, at strength 0 too, and the captions do not. All such cells carry the mark `the tree knows more`. D78's word `the form alone names the captions` keeps its sense, because the captions are then named although the tree knows more. But it is given only if the tree's mean score in the cell is not more than 0.005 below D78's stored one, because otherwise the features have hurt the tree. The three other words would say nothing about the form, so under this mark they are printed as counts and stand in no sentence. At strength 0 a sentence says "behaviour names no type" and not "behaviour knows nothing". The same score is not touched by this: it asks only for equal mean scores.
- **Beside each number stands D78's.** Two shares differ if their exact 95% intervals do not overlap.
- If the link that part 1 sets for a tree of H28 is nearer to 30% than to 60%, that pool gets the mark `behaviour's link moved`, and its words at 30% stand beside the headline.

**What the borrowed strength limits.** The strengths come from H28's three trees. On H29 and UniAD other driving models made the failures, and this plan sets no strength there. At their strength of 0 no pair names a type, so `close` does nothing and only `apart` acts, unless the tree's link has to be raised to reach the captions' score. So their words, and SimLingo's, hold **if** behaviour's tree there is like H28's. D78's marks on the printed half width and on the false winners on real drives (20, 17, 32 and 96 of 200) can speak against it, and so can one more, from printed scores that set nothing: **`behaviour scores unlike the printed score`** stands if behaviour's printed score (0.072 on H29's drives, 0.131 on SimLingo's test pool, 0.029 on UniAD; the paper and `docs/research/comparison-table.md`) lies outside the middle 95% of the nested list's scores in the pool's same-knowledge cell at its strength. `apart` can raise this score also where no type is named, so it can be wrong there while it is right on H28. For H29 the paper also prints behaviour's mean score over matched deals, 0.078. The made-up mean score at link 0 stands beside it (D78's list: 0.059).

## Part 3: where the lean comes from

D78 saw that the middle of the interval lies above the lead (the **shift**) against a nested list, by 0.005 to 0.018 at the same score, and hardly against one cut (0 to 0.005). It named no reason. **The question:** does the shift come from choosing the best group anew in every draw?

The score takes, for each type and place, the best group so far. In every draw of pairs this best group is chosen again, and this can only raise the score of the draw. Ten separate groups may offer more chances for this than ten nested ones that share most of their drives. This is no rival of "it is the drawing of pairs with replacement": the draws make the noise, and the choice would turn it into a gain.

**The check.** In the same tries and draws, the best group of each type and place is the one that is best in the pool as it stands (equal ones: the earlier place), for each of a row's lists on its own, and it is **held** in all 2,000 draws. The captions' middle of six is still taken anew in every draw. The lead itself does not change. All other things that a draw does stay in the held score: pairs that count twice, types that drop out, the division in the score, the middle of six. So if one of these makes the shift, holding the choice leaves it there, and the two answers look different. It is read at the same score at each pool's own strength, on all six pools, 2,000 tries, against the nested list and the one cut. It is run on D78's own cells (its streams and stored links) and, if part 2 ran, on the new ones. The word comes from the new lists after `matched, and passes`, otherwise from D78's.

S is the mean shift over the six pools as the rule stands, H the same with the choice held. For D78's lists S is known: 0.0128 (0.0138, 0.0170, 0.0175, 0.0102, 0.0130 and 0.0052), and 0.0021 against the one cut. So the first word can only come from new lists.

| Word | When |
|---|---|
| `no shift to explain` | S is not above 0.005 |
| `yes, the new choice makes the shift` | H lies from minus a third to a third of S. Below that the word gets "and more than the whole of it", because something else then works against it |
| `no` | H is at least two thirds of S |
| `partly` | in between |
| Mark `at the line` | a limit lies inside the middle 95% of its value over 2,000 redraws of the tries |

**How much the shift matters** is counted from **centred** intervals: in each try both ends are moved by the same amount, so that their middle lies on the lead. (D78's word "moved" means something else: all leads and ends of a cell are moved so that the mean lead is exactly the wanted one. For the words this is done here too, as in D78.) Counted are the pools whose mark `the interval leans` (towards the captions) stands without centring: `the shift makes the lean` if centring leaves it on at most one of them, `it does not` if it leaves it on all or all but one, otherwise `on some pools`. If fewer than four pools have the mark at first, there is no word. The captions named with the centred interval and with the held choice stand beside the shares as they are, each with D78's word for the same score. What is still `not fair` then does not come from the shift.

Beside it stand the shift of each row alone, what each row gains by choosing anew (free minus held, mean over the draws), and one mark. The middles of the six printed intervals lie -0.0035, -0.0210, +0.0060, -0.0025, +0.0035 and +0.0140 from the leads, on average -0.0006 (arithmetic on the printed numbers, in the order of D78's pools). This must not be held against the S above, because the shift falls as a lead grows: in D78's cells nearest to the printed leads it is 0.0096, 0.0091, 0.0084, -0.0008, 0.0090 and 0.0006, on average 0.0060. The mark `the printed intervals do not show this shift` comes if, among 10,000 random sets of one try from each pool's cell nearest to the printed lead, fewer than 2.5% have an average as low as this.

**Why not half of the pairs without replacement:** such draws scatter as much as the study's, so the best group would be chosen anew there too, and a shift that stays would not say why. **Neither the held choice nor the centred interval is proposed as a method.** They are probes on made-up pools, and nobody may read a real lead with them.

## What each word changes in the paper

The main session writes the paper. Every sentence says "on made-up pools (post hoc)". The counts on real drives (139, 252 and 99 of 1,000; 20, 17, 32 and 96 of 200) always come first and are never replaced.

D78 proposes for Section 4.1, after the sentence on SimLingo's +0.038: *"On made-up pools with the totals of SimLingo's test pool and of UniAD (post hoc) our rule names captions in 28% and 42% of tries though both rows score the same on average, where 2.5% are due, but in 8% and 2% if behaviour's tree is cut once, and our made-up nested list is unlike the real one. So these two leads may be weaker evidence than their intervals say."*

| Result | That sentence | Section 6 and the appendix |
|---|---|---|
| `matched, and passes`; both pools `not fair` | The new shares replace the four old ones. "and our made-up nested list is unlike the real one" becomes "with made-up nested lists that have the real ones' signal". "may be" stays, because the strengths are borrowed and a pass allows up to twice the real false winners | The new N is the price against made-up nested lists with the real ones' signal, and "unlike the real one" goes. E.3 gets both tables side by side, with the ratio of line 1 |
| `matched, and passes`; both `fair enough` | It is not used. Instead: "[...] names captions in x% and y% of tries [...], where 2.5% are due." D78's 28% and 42% go to the appendix as those of a list with too little signal | The same |
| `matched, and passes`; the pools differ, or `in between` | Both shares, and "weaker evidence" only for a pool that is `not fair` | The same |
| `matched, but fails` | "How often our rule names captions against a list like behaviour's, if both score the same, is not settled: it is 28% and 42% on one made-up version and x% and y% on another that has the real signal but fails [line]." No "so". If all failed lines have the mark `luck could do it`, add "which luck could explain on three pools" | Both N, and "the price of our own comparison is open" |
| `cannot be matched` | "[...] is open: no made-up nested list of ours has the real one's signal (28% and 42% on the one we have)." No "so" | "The price of our own comparison is open." D78's 400 stands in the appendix only |
| Mark `luck could do it` on D78's lift, with any word | "unlike the real one" becomes "with a lower signal than the real one on three pools, which luck could explain". After a pass both versions stand, not the new one alone: "in x% to 28% and y% to 42% of tries, for two made-up versions of behaviour's list" (in rising order), and the row of the word is the one for the milder of the two | Both N, as a range |
| Mark `behaviour scores unlike the printed score` on SimLingo's test pool or UniAD | That pool's new share is not used in the body. D78's stays with its old words | Both shares, with the mark |
| Part 3, any word | none | One sentence in E.1 with the answer, H beside S, and that no new interval follows from it |

No result turns "not shown" into "no lead" or a "yes" into "no".

## Checks before the counts. If one fails, nothing further runs

- **a. D78 comes back exactly.** With all new things off, the new code gives D78's stored `question_2.cells["H28, all five seeds"]` for the nested list at 60% (same score, same knowledge, lead +0.05; 2,000 tries) and `question_1.sizes["1 seeds, 10 types, 320 pairs"]` for the nested list at 60%, with D78's streams and stored links: every count exactly, every mean to 0.000000000001. In part 3 the counts as they are of all six pools must be D78's stored ones too.
- **b. The tree.** The chances above come out, they sum to 1, and at `apart` = 0 they are the shares of the sizes. On 200 test pools with `apart` = 0.3, the expected size of every leaf (from the chances and C) is N x its share wherever nothing was cut to 0.
- **c. The lists.** On 200 test pools with `apart` = 0.3 and `close` = 0.5: at most ten groups, none empty, none twice, two groups share no drive or one lies inside the other, and with `close` = 1 all counted drives of a named type (but those in groups of one) lie on one side of the first cut.
- **d. The scorer.** Leads and intervals equal those of H29's reader on 20 test pools to 0.000000000001 (D78's line d with the new lists).
- **e. Planting.** With dose 0 a list does not change. With any dose every group keeps its size and every two groups their overlap. With the one cut in the same code, the lists are those of D77's `Planting`.
- **f. The held choice.** With every pair drawn once the held score is the score. In every draw it is never above the free one. Both hold against a slow version that is written out by hand for one small list.

These checks print no lift, lead or count of a named row for the new lists. After the counts, a same-score cell whose mean lead is more than 4 standard errors from 0 is a fault to explain.

## Random numbers

`numpy.random.default_rng` with lists that start with 79. [79, 1 to 3, tree, number]: planting pools of part 1, their lists, their deals. [79, 4 to 6, ...]: the proof, in the same way. [79, 7, 0 to 2, ...]: lines 1 to 4. [79, 8, ...]: lines 5 and 6, planting and counts apart. [79, 9, ...]: all redraws. [79, 11 to 14, ...] and [79, 15 to 18, ...]: the price and the six pools, in D78's order (pools, rows, planting pools, their rows). All lists that are compared inside one part share these streams. Part 3 on D78's cells reads D78's own streams. Tests and checks use first numbers 7900 to 7919, the timing sketch used 7999, the second program uses 7979. Each part is run once. If a repair makes a second run needed, both are reported.

## Second program

Another agent writes it from this plan alone, before it opens the first program, its results or the report. It may import the study's scorer and D78's `second.py`. It writes the tree, both features, the longer cutting, the counts and the held choice itself. It takes the strengths from `dials.json`, so that a difference cannot come from another setting. It counts:

- both lifts, the mean sizes and the chance levels at these strengths (1,000 pools a tree), lines 1 to 7, and the marks `luck could do it`;
- the price with the nested list, both designs: N and the next smaller size (without an N, the two largest), same score and a lead of 0.05 at all strengths;
- the six pools with the nested list at the word's strength: same score, same knowledge with its two new marks, 0.03, 0.05, 0.08, 0.12 and the exaggeration, 2,000 tries;
- part 3 on the lists that give its word, nested list only.

If the lift cannot be matched, it takes the largest allowed strengths and shows with its own lists that they fall short on the trees that the first program names. It **agrees** if each word is the same, or the numbers on which it hangs are `at the line` in one program, and if the exact 95% intervals of each count overlap (lifts, shifts and exaggerations: within 4 of their common standard errors). A word that the two do not share is not given, and part 2 has words only if both programs say `matched, and passes`.

## Files, order and cost

`results/h21/d79-nested-lists-like-the-real-ones/`: `run.py`, `dials.json`, `results.json`, `second.py`, `second.json`, `report.md`; and `tests/test_d79_nested_lists_like_the_real_ones.py`. Commits: this plan alone, a critic's repairs, program and tests, `dials.json`, counts, second program, report. A part is one file in a folder outside the repository, so a stopped run goes on. At most two processes, `OMP_NUM_THREADS=1`, 0 SU, no paid call.

**Timing sketch** (2026-12-30, 15:28 to 15:32 PST, one process on this laptop, outside the repository). It printed seconds, the chances above, and that at `apart` = 0 the lists of 60 test pools are D78's. It printed no score, lift, lead, size or count of a made-up list. All but the two lines on the six tests were timed with an earlier formula for the chances, which costs the same.

| Part | Measured | Minutes for one process |
|---|---|---:|
| Part 1, strengths and proof (99 lists; D78's lists on the pools of the proof) | 0.019 to 0.029 s a pool with 88 lists | 3 |
| Part 1, lines 1 to 6 on two kinds of lists | 0.08 to 0.11 s a pool; 0.003 s a planted try | 5 |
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
- Part 3: `yes` 45%, `partly` 35%, `no` 20%. `the shift makes the lean` 45%, `on some pools` 40%. With the centred interval captions are still `not fair` on at least four pools: 70%.

The critic's guesses, made with the same knowledge: `cannot be matched` 50%, `matched, but fails` 40%, `matched, and passes` 10%. If the lift is matched, line 7 fails: 35%. `luck could do it` beside D78's lift 45%, beside D78's line 1 85%. `sizes vary more than D78's`: 60%. `behaviour scores unlike the printed score` on at least one of the three pools, if part 2 runs: 30%. `the form alone names the captions` on all six pools, if part 2 runs: 65%. Part 3: `yes` 60%, `partly` 28%, `no` 12%.

## What D79 cannot show

- **That the features are how a real tree works.** They were chosen after D78's gap was known, and their strengths come from the lift. Another feature could match as well and give other answers in part 2. If two programs agree, they agree about this plan and not about real trees.
- **What `cannot be matched` leaves open.** It is about these two features on these joins. It does not say that no made-up list can be like the real one.
- **How counted drives lie over behaviour's real groups.** This is not stored. Counting it would be a new look at H28's drives, which only the main session may decide.
- **Much about H29, UniAD and SimLingo's test pool.** Their strengths are borrowed (part 2).
- **Three pools are few,** and they share drives. A pass can be luck, and so can a failure, and so can the gap that set the strengths. A pass on line 1 allows twice the real false winners.
- **If it is roads and not types that stand close together in a real tree.** That feature was left out, and no strength for it was tried.
- **Why a tried shift is there, beyond the one reason that part 3 tests.** With `no` or `partly` the rest stays without a reason. The interval also keeps the lists as they are, while a true lead here is a mean over new pools, texts and groups. Part 3 does not take this apart.
- **Nothing about a true lead on a real pool.** No printed lead is corrected.

## Changes to this plan: the critic's repairs, 2026-12-30, before any program

No D79 number was seen or computed. The critic held every target against its stored file (D72, D74, D77, D78), worked out the chances at `apart` = 0.5 again, and read how both lifts are made. **All of them agree.** The made-up lift and the stored one measure the same thing: the locked score, all failing drives of the pool, and the mean over deals among pairs with equally many failing drives. The stored one comes from one pool and the made-up one is a mean over pools. The grid, the numbers of tries, the way the strengths are set, the limits of lines 1 to 6 and all of D78's words are as they were.

| No. | What was wrong | Repair | Direction |
|---|---|---|---|
| 1 | The one stored total that hears `apart` in full, the chance level, was only printed, while lines 2 to 4 are known to be passed and 5 and 6 hardly hear the features. So a pass hung on line 1 alone | It is line 7 and can fail the lists, for the nested list and for the one cut | Fewer passes |
| 2 | The gap in the lift that sets the strengths can itself be luck. Stored numbers say that this is likely for line 1, and the plan did not say so. The mark had no result after a pass, and the new lists would then have replaced D78's | The arithmetic stands in the plan. With the mark on D78's lift both versions stand side by side, also after a pass | Weaker sentences |
| 3 | The luck range took the three pools as independent, although two are parts of the third. It also asked whether luck makes the nested lift, and not whether it makes it beside a one-cut lift that is already matched | The three count as one, and for the lift the part that goes with the one cut is taken off. The other ranges are printed. Every line has the mark, not only line 1 | More marks for the lines, not known for the lift |
| 4 | `apart` tells the tree which failures are counted, at strength 0 too. So "same knowledge" was no longer the same, and a missing lead of the captions would have been read as a fact about the form | The mark `the tree knows more`. The word for the captions stands under a condition, the three others stand in no sentence, and "knows nothing" becomes "names no type" | Fewer words |
| 5 | After a pass the paper would have said that the two leads "are" weaker evidence. Line 1 lets lists pass that give captions up to twice the real false winners, and the strengths are borrowed | "may be" stays, and the ratio of line 1 stands beside each share at the same score | Weaker sentences |
| 6 | The plan said that no printed total could speak about the borrowed strength. Behaviour's printed scores on H29, SimLingo's test pool and UniAD can, and so can H29's mean over matched deals | A mark, and that pool's new share then stays out of the body | Fewer sentences |
| 7 | "Same roads", a candidate that the question names, was neither tried nor mentioned | It is named with the reason why the lift cannot set it, and as the first untested reason if line 1 or 7 fails. No feature was added | None |
| 8 | The rule for the sizes looks at means only, so a strength could reach the lift with branches that are huge in some pools and empty in others | Their spread is printed beside D78's, with a mark | More marks |
| 9 | "The printed intervals show no such shift" set printed leads against cells at the same score. The shift falls as the lead grows (0.0060 on average in D78's nearest cells, 0.0128 at the same score) | The fair numbers stand beside it. S is given for D78's lists, because it is known | Weaker mark |
| 10 | Part 3 did not say what stays in the held score, so it was open whether "drawing with replacement" is a rival reason and whether the check can tell two reasons apart. An H far below 0 would have read `yes` without a word | Both are said, and such an H gets its own words | None known |
| 11 | "Moved" had two meanings, D78's and part 3's | Part 3 says "centred" and also does D78's move | None |
| 12 | `fair enough` allows 5%, and the paper would have said "close to the 2.5%" | Only the numbers stand | Weaker sentence |
| 13 | "Ward's method splits off first what is least like everything else" is too strong | It says what the method does | None |
| 14 | `cannot be matched` did not say what stopped the strength | The report says it for each tree, and the lifts at forbidden values are printed | None |
| 15 | Open spots: the link between two grid values, the link after `close`, lists that run out of leaves, groups of one drive in the shares, the noise of a few tries, how a dose is found, which pools D78's lists use, the word if fewer than four pools lean | Each is fixed in the text | None known |

**What the critic could not repair.** (a) Three real pools that share drives are too few to say much about a made-up list, whatever the word. (b) Another feature could reach the same lift and give other answers. (c) How far the mean sizes let `apart` rise is not known, so `cannot be matched` can come from this limit and not from the idea. (d) Lines 5 and 6 test the pools and the sizes more than the lists.
