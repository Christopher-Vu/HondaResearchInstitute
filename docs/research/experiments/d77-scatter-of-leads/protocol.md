# D77: why do leads scatter less on made-up pools, and what does a clean answer cost if they do not?

**Post hoc plan, made-up data and stored totals.** Written 2026-12-30 at 06:05 PST and committed alone, before any D77 program is committed and before any D77 number. It follows D76 (`results/h21/d76-price-of-a-clean-answer/report.md`). It opens the test pools' route manifest and stored totals of earlier studies, and no outcome, group or description of a real drive. So it is no look at H28's drives (the ledger `results/h21/m1-h28-posthoc-chain/ledger.md` stays at 35), and H29's and UniAD's raw data stay closed. It changes no locked word. No number that comes out of it is a measurement on a real pool.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Each is driven once for each **traffic seed**, the number that fixes the other cars.
- A **failure type** counts if it has at least 5 failing drives. The **failing pairs** of a study are those of its counted types.
- A **row** is one compared method. It returns ranked **lists** of **groups** of failing drives. The captions row and behaviour's row have six lists each here, and a row's score is the middle one (median) of the six. The **score** is the study's locked one (`rank_averaged`). A **lead** is the first row's score minus the second row's.
- The **spread** of a lead is its standard deviation over many tries. The **half width** is half the length of the study's 95% interval of a lead (2,000 draws of pairs).
- A **pool** is one set of failing drives. A **made-up pool** and its lists are drawn at random by D67's functions. D69 and D76 use them too.
- A made-up drive is **known by a name**. Drives with the same name land in the same group. The name is its type, or its pair, or nothing that another drive shares. A row's **link** is the share of pairs that are known by their type. A row with link 0 knows nothing about the types.
- A **clean answer** (D76): a study that could give either answer, "no lead" if there is none and "a lead" if there is one of 0.05.
- **P5, P3, P2** are H28's three pools: seeds 27 to 31, 27 to 29, and 30 and 31. They share drives, so they are not three independent results.

## Question

D76 found that a clean answer needs at least 200 failing pairs on made-up pools. But leads without any knowledge scatter 2.19 times as widely on H28's real drives. If the needed number grows with the square of the spread, 200 becomes 962 (1,007 by the second program). That is arithmetic and no result, and nobody knows why the spreads differ.

1. **Which features of real pools,** put into the made-up pools one at a time and then together, bring the made-up spread and half width up to the real ones?
2. **What is the price of a clean answer** on pools that have these features, by D76's own definition and bars, as a run?
3. **Do the words of D67 and D69 that the paper uses still hold** on such pools?

## The 2.19 is partly an unlike comparison. This is known now, from reading the two programs

The two spreads were not made in the same way. How much of the 2.19 each difference carries is not known, and D77 measures it.

| | Real side (D74, `no signal, pairs kept`) | Made-up side (D76, part `like`, link 0) |
|---|---|---|
| **The six lists of a row** | Captions: six groupings of the same descriptions, which agree to 0.76, 0.79 and 0.85 (adjusted Rand index, 1 is the same grouping). Behaviour: six cuts of **one** tree, most of them the same cut into ten. And one shuffle serves all six lists | Six groupings that are **drawn independently** of each other. The median of six independent groupings is steadier than one grouping |
| **What changes from try to try** | One pool and its lists stay. The failing pairs trade places within the lists, and the types are dealt to the pairs anew | A new pool and new lists in every try. No deal |
| **What stays common to both rows** | A pair trades places only with a pair that fails equally often, with and without the object. Many have no partner and stay where they are (about a third on P5, D74's plan, section 4) | Nothing but the pool |
| **The two rows** | Two kinds of lists: captions have groups of like size, behaviour's tree has one group with 43% of all drives and four with one drive (P5) | One kind of list for both |

**So the paper may not say that real leads "scatter 2.19 times as widely" without adding that a real row is close to one grouping and a made-up row is the middle of six independent ones.** That holds whatever D77 finds.

**The reason that D76's report calls likely is not exact either.** It says that D74 "keeps all drives of a pair together". In D74's program a pair takes the seats of another pair. So two drives of a pair share a group just as often as in the real list: 36% to 49% of the time for captions. D76's made-up captions were set to match that (41% to 48%, D67's plan, item 4). The report itself says that it did not test the reason.

**The ratio is another one if the rows know something.** D74 also planted equal knowledge in both rows. There the real spreads are 0.0339, 0.0445 and 0.0445. Read between D76's stored strengths, that is about 1.3 times the made-up ones, by division, and it compares unlike lists too. D76's 200 hangs on the case in which both rows know much. So the square of 2.19 may be the wrong factor. D77 therefore has a second target.

## Target numbers, all stored before this plan

| | P5 | P3 | P2 | Where |
|---|---:|---:|---:|---|
| **T1. Spread without knowledge** | 0.0129 | 0.0192 | 0.0185 | `results/h21/d74-false-winners-equal-lists/results.json`, `comparisons`, `caption` against `B3_behaviour`, form `separate`, `no signal, pairs kept`, `own`: `half_width` / (1.96 x `width_over_spread`) |
| **T2. Half width without knowledge** | 0.0349 | 0.0481 | 0.0462 | the same, `half_width` |
| **T3. Both know equally:** spread | 0.0339 | 0.0445 | 0.0445 | the same file, `planted`, form `separate`, `own`, `both know equally` |
| half width | 0.0555 | 0.0673 | 0.0619 | the same |
| **Level.** Mean score without knowledge, captions | 0.1192 | 0.1393 | 0.1344 | `results/h21/d72-one-grouping-rule/results.json`, `cells`, `chance`, `pairs_kept`, first descriptions |
| the same, behaviour | 0.1041 | 0.1142 | 0.1211 | the same, `rebuilt` |
| D76's made-up spread | 0.0059 | 0.0083 | 0.0089 | `results/h21/d76-price-of-a-clean-answer/results.json`, `like` |
| D76's made-up half width | 0.0169 | 0.0222 | 0.0251 | the same |

The program reads the full numbers from these files. T1 is the target of the first question. The other stored spreads stand beside it without a word: the second set of descriptions (0.0118, 0.0182, 0.0187), the form `one Ward tree`, in which each row is exactly one list of ten groups (0.0141, 0.0181, 0.0188), and D74's other two counts in the form `separate` (single drives shuffled: 0.0055, 0.0088, 0.0112; single drives with one shuffle for the six caption lists: 0.0067, 0.0109, 0.0140).

## Counting like with like

**D74's way.** For each shape (P5, P3, P2) 100 made-up pools are drawn, each with one set of lists for the two rows. In each pool there are 100 tries, done as D74 did them:

1. The failing pairs, with those of all types, are sorted into classes with equally many failing drives with the object and equally many without. Within a class the pairs trade places at random. Each row has its own order, and one order serves all its lists.
2. The types are dealt anew to the failing pairs behind them. Each type keeps its number of pairs. Both rows share the deal.
3. The lead is scored. In the first 5 tries of each pool the interval is made too.

The **made-up spread** of a shape is the root of the mean squared spread within a pool, and the **made-up half width** is the mean over the 500 intervals. The first row is made as captions are, the second as behaviour is, as far as the features below say so.

**D76's way** (a new pool and new lists in each of 1,000 tries) is counted beside it for the base and for all features together, because the price is counted so.

## The features, in this order

The **base** is D76's `like` pool with D76's lists. No strength below was or will be set by looking at a spread, a half width or a lead.

| No. | Feature | What replaces the base | What sets the strength |
|---|---|---|---|
| **1** | **The lists of a row agree** | *First row:* one grouping is drawn as D67 draws it. Each of the six lists is a copy in which every name leaves its group with chance m and goes to a group drawn by the group sizes. *Second row:* one grouping, used for all six lists | m is the largest hundredth at which the mean agreement of the six lists over 200 test pools is at or above the stored one: 0.760, 0.791, 0.854 (`results/h21/d64-object-words/results.json`, `lists_alike`, `caption_row_with_itself`). It looks at the agreement alone. It is set once for feature 1 alone and once for all features together |
| **2** | **Group sizes, and places wasted on one drive** | *First row:* the names go to groups with chances 55, 46, 41, 39, 36, 26, 25, 23, 14, 10 or 80, 52, 42, 39, 33, 31, 21, 10, 7 (divided by 315), in turn by list, or in turn by pool if feature 1 is on. *Second row:* P5 137, 60, 46, 42, 20, 6, 1, 1, 1, 1; P3 60, 40, 27, 27, 14, 13, 4, 1, 1, 1; P2 36, 21, 19, 13, 11, 10, 10, 4, 2, 1. A group of one gets one drive drawn at random, and the names of the others go to the larger groups with chances by size | Runs 0 and 5 of the captions on P5 (`d54-h28-size-null/protocol.md`). Behaviour's one cut into ten (D72's `results.json`, `rebuilt`). The base has 8 to 10 groups from a Dirichlet(5) draw for both rows |
| **3** | **Types of unequal size** | The types have 10, 8, 8, 5, 4, 3, 2 failing pairs (P5), 10, 5, 5, 4, 3 (P3), 10, 7, 7, 5, 4 (P2). The types are drawn as D67 draws them until the numbers, largest first, fit the types' numbers of routes, largest first | Printed in `d63-dealt-units-null/protocol.md`. The base deals the pairs evenly by chance, at least 2 for each type |
| **4** | **Failing drives of a pair** | A pair's failing rate comes from Beta(a, 1.7 - a) with a = 1.011, 1.258, 0.836 | The a at which a failing pair has 135/40, 66/27 and 50/33 failing drives on average (`results/h28/read-s*.json` and D63's plan). The base has a = 0.8, which gives 2.97, 1.99 and 1.50 instead of 3.38, 2.44 and 1.52 |
| **5** | **Where the other failures lie** | The failures outside the counted types are set as in the next table, and not dealt by D67's one draw over all other drives | `results/h28/read-s*.json`, `units_rule`, added up without names |

| Failing drives | P5 | P3 | P2 |
|---|---:|---:|---:|
| With the object, counted types | 135 | 66 | 50 |
| The type that always fails, 5 pairs, every drive | 25 | 15 | 10 |
| With the object, other types (on so many pairs) | 57 (19) | 50 (24) | 26 (20) |
| Twins of the counted types | 50 | 20 | 19 |
| Twins of all other types | 48 | 37 | 22 |
| Together | 315 | 188 | 127 |

Within feature 5 every pair of the third line gets one failing drive, and the rest of each line falls on its drives with D67's weights for a route (Gamma(0.5) + 0.01). The first line is the base's own draw. If it is not 135, 66 or 50 in a pool, the difference is taken from lines 3 to 5 in proportion, so that the total stays. A line that is full hands its rest to the next one.

**The report's own reason is tested at its bound.** The printed numbers for captions (two drives of a pair share a group in 36% to 49% of cases, two others in 11% to 13%) give a chance of 0.59 that a drive names its pair: the middle, 0.425, is w² + (1 - w²) x 0.12. The base has 0.6. **So at the printed strength this feature changes nothing.** For behaviour's groups no number is stored. The **bound line** lets every drive that names no type name its pair, in both rows. No list can keep pairs together more than that. It is counted alone and on top of all five features. It is a bound and no feature with a known strength, so it never enters the features "together".

**Settings:** the base, each feature alone (5), all five together, all five without each one (5), the bound alone, the bound on top of all five. That is 14 settings on three shapes. All settings of a shape use the same random numbers for the pools as far as their draws allow.

**Real numbers that are not stored, and that D77 does without:** the caption groups' sizes in other runs than two and on other pools than P5; how often behaviour's groups hold two drives of one pair; how the failing drives spread over the pairs beyond their mean; whether a pair and its twin fail together. Each would need a new look at H28's drives, which only the main session may decide. D77's lists therefore keep ten groups for behaviour on P2, where three of its six stored cuts have 8 or 9.

## The measure of closeness and its error

- **Ratio.** For each shape: real spread / made-up spread, both counted in D74's way. **Q** is the mean of the three ratios, as D76 took it. The same for the half width.
- **Share of the gap that is closed:** 1 - ln(Q of the setting) / ln(Q of the base).
- **Error of the real side.** 1,000 tries fix a spread to about 2.2% (formula for bell-shaped leads). But each real spread comes from one pool, and pools differ. So for each shape the report prints between which values the spreads of the 100 made-up pools lie (the middle 95), and at which place the real one stands. The **luck range** of Q is the middle 95% of 1,000 values of Q in which one made-up pool of each shape stands in for the real one. Real pools share drives, so the true range is wider.
- **Error of the made-up side:** 1,000 redraws of the 100 pools with replacement.
- **A setting matches** if Q lies from 1/1.15 to 1.15, **and** each shape's ratio lies from 1/1.3 to 1.3, **and** the level fits. 1.15 squared is 1.32, about one step on the grid of sizes below. So a gap that small moves the price by about one step.
- **The level fits** if, for each row, its made-up mean score without knowledge divided by the stored one (table above), averaged over the three shapes, lies from 1/1.15 to 1.15. This guards against a feature that moves the scatter only because it moves the scores to a height that real pools do not have. The mean lead of each setting stands beside D74's (+0.0083, +0.0114, +0.0003).
- **At the line:** a setting whose error range for Q, on the made-up side, holds 1/1.15 or 1.15 gets this mark. A word that hangs on it carries the mark.

## The words of question 1, checked in this order

| Word | Rule |
|---|---|
| `the comparison was unlike` | The base matches as soon as it is counted in D74's way |
| `explained by X` | Feature X alone matches. If several do, each is named |
| `explained only together` | No feature alone matches, and all five together do |
| `the scatter fits at a wrong level` | All five together meet both limits for the spread, and the level does not fit |
| `too wide` | All five together: Q is below 1/1.15 |
| `partly explained` | All five together: Q is above 1.15 or one shape misses its limit, and at least half of the gap is closed |
| `not explained` | Anything else. **This is a full answer:** then no feature that we could set from stored totals explains the difference |

- **Beside the word, always:** how much Q changes when D74's way replaces D76's on the base (`the way of counting matters` if by more than 10%); the factor by which each feature alone widens the spread; which feature makes the largest difference when it is left out; and the place of the real spreads among the 100 pools. If Q misses but the real spread lies in the middle 95 pools in all three shapes, the word gets the mark `could be the luck of one pool`.
- **The half width** gets `the interval fits too` or `the interval does not fit` by the same two limits.
- **The bound line** gets `the report's reason is enough at its bound` if the bound alone brings Q to 1.15 or less, else `the report's reason is not enough even at its bound`.
- **"Explained" means: a made-up pool with this feature scatters like the real ones.** It does not mean that the feature is the cause on the real drives. The report must say so in the same paragraph.

## The second target: rows that know something

This is counted for the base and for all five features together, on each shape. D74 planted knowledge on top of a shuffle of single drives. So here a drive that names no type names nothing that another drive shares. Each row gets the link at which its mean score lies 0.07 above the second row's mean score at link 0, read off straight lines between 11 links on 200 planting pools. The types stay. 50 pools are drawn, and both rows' names and lists are drawn 20 times in each, with intervals. The ratio to T3 is called **K**, the mean over the three shapes, for the spread and for the half width.

`fits with knowledge` if K for the spread lies from 1/1.15 to 1.15, else `does not fit with knowledge`. *One difference stays:* D74 put a known pair into the group whose size is nearest to its type's, and here a type's group is drawn by chance.

## The price

**D76's definition, unchanged.** Two rows made in one way, three strengths (links 0, 30%, 60%, whole pairs known). Part 1: the whole interval lies within 0.03 on both sides of 0 if the rows are equal. Part 2: the lower end lies above 0 if the first row's true lead is 0.05. Each in at least 800 of 1,000 tries, at that size and at every larger size run, at all three strengths. Coverage bar: 930 of 1,000 in all six counts. D76's functions `cell_counts`, `sizes` and `honest_sizes` make the counts. Its count "luck of the groups" is not repeated.

**The pools have all five features, whatever the word of question 1 is.** No setting is picked for its price.

- **Two forms, each against itself,** because D76 wants two equal rows, and features 1 and 2 give the rows different forms: *captions' form* (the first row's making, twice) and *tree form* (the second row's making, twice). The two rows of a try draw their names and groups apart.
- **For sizes that no real pool has:** the 17 stored type sizes are divided by their pool's mean, and T types take the values at the T evenly spaced places (i + 0.5)/T of the sorted list. They are scaled to the wanted number of pairs, rounded down, at least 2 for each type (5 with one seed, because a type needs 5 failing drives), and the pairs left over go one by one to the type that is furthest below its share. Groups of one drive stay groups of one, and the other group sizes scale. The tree's sizes are P5's, P3's and P2's in turn by try. The feature strengths m, a (1.035) and the parts of the other failures (0.217 other types with the object, 0.138 twins of counted types, 0.174 other twins, on 0.657 times as many pairs as the counted types have) are the means over the three pools. The type that always fails keeps all its drives. Failing drives in all: pairs x drives a pair / 0.4, as in D76. Copies of the routes: D69's `shape`, raised until the types' pairs fit.
- **Grid.** The two designs that gave a price in D76. *10 types, 1 seed:* 80, 120, 160, 200, 240, 320, 400, 560, 800, 1,000, 1,200 and 1,600 pairs. *10 types, 6 seeds:* 80, 160, 200, 320, 400, 560, 800 and 1,200 pairs. 1,000 tries a cell, 400 planting pools up to 400 pairs and 200 above.
- **Fail2Drive has 100 pairs.** All sizes above that are made up of copies, as in D76.

**What is printed.** For each form N, the smallest size over the two designs, with each strength alone, the looser reading, the honest interval, the matched shuffle, the coverage, and the counts from 775 to 824 on which a number hangs. If there is none: "more than 1,600". The headline is the pair of numbers, captions' form first. A test of captions against a tree lies between two such tests if the rows scatter independently.

| Word of the price, checked in this order | When |
|---|---|
| `D76's price stands` | Question 1 ended in `the comparison was unlike`. The base already scatters like the real drives, so 200 stands, and the run's two numbers stand beside it |
| `price open` | All five features together do not match, or the half width or the second target does not fit. The two numbers are printed as "on pools whose leads still scatter Q (and K) times too little or too much" |
| `the arithmetic holds` | The larger N lies from 800 to 1,200 |
| `the arithmetic was too high` | The larger N is below 800 |
| `the arithmetic was too low` | The larger N is above 1,200, or there is none |

- **If all five together leave Q above 1.15,** two weaker lines stand beside the run, both without a word. (a) *Arithmetic:* the larger N times the square of the larger of Q and K, marked "by arithmetic". (b) *Tuned:* the chance to name the pair goes through 0.7, 0.8, 0.9 and 1.0, and the first value at which Q is 1.15 or less on the three shapes is used for a run of the price at 10 types and 1 seed. This value is **tuned until the scatter matches**, no stored number supports it, and the report says so each time. If 1.0 is not enough, there is no tuned line.
- **If Q is below 1/1.15,** the price is printed as "between D76's 200 and N", without arithmetic.
- **The label `lower bound`** of D76 stays if Q, the half width's ratio or K is above 1.05.

## Which cells of D67 and D69 run again

Only those that the paper quotes. The pools get features 3 and 4, and the captions' lists features 1 and 2. The rival stays D67's `rival_list`, which is one tree already and whose wasted places are part of the question. Feature 5 stays off: these pools stand for other totals than H28's, and where their other failures lie is not stored. Type sizes come from the rule above, so from H28. **They say nothing about how H29's pairs split, which stays unpublished.**

| Study | Cells | What the paper says | `holds` if |
|---|---|---|---|
| **D69** | Six seeds; 2, 3, 5, 7, 10 types; 20, 32, 40, 80, 160 pairs (without 10 types and 20 pairs, as in D69); 800 tries; links 0 and 30%, each drive on its own and whole pairs | 32 to 80 failing pairs find a link of 30% in 80% of tries: 32 to 40 if each drive names its type on its own, 40 to 80 if a pair does so together | for every number of types the size by D69's rule lies in the same range |
| D69 | H29's printed totals (5 types, 16 pairs, 340 drives), SimLingo's test pool (7, 32, 357), UniAD's (2, 10, 837) | 53% and 31%; 92% and 66%; no reading in 88% | each new share is at most 7 points away (two shares from 800 tries differ by up to 5 points by chance) |
| **D67** | Eight times the routes: 7 types and 320 pairs, 5 and 128, 2 and 80; lists that follow nothing or routes; 0, 1, 3, 4 wasted places; 600 tries | "eight times the routes helped some lists only"; a winner in 0% to 90.8% of tries with at most one wasted place, up to 99.5% with four. (The 529 of 600 unread tries at UniAD's totals are covered by the row above) | at least one of the 12 cells with at most one wasted place is `fair enough` and at least one is `not fair` (D67's words). The new range is printed |
| D67 | 7 types, 40 pairs, lists that follow nothing, four wasted places | 62%, beside 10% on H28's real drives | no word. The new share stands beside both |

Otherwise the word is `moves`, with the new numbers.

## What each word changes in the paper

D76 is not yet in `docs/mock-paper/neurips/main.tex` of this branch. So the left column names D76's planned sentence. The main session decides on every change.

| Result | Change |
|---|---|
| Whatever comes out | "Leads scatter 2.19 times as widely on real drives" may stand only with the clause that a real row is nearly one grouping and a made-up row the middle of six independent ones. D76's "likely reason" gets the bound line's answer |
| `the comparison was unlike` | The 2.19 and "about 1,000 by arithmetic" go. 200 stays as D76 gives it, with the second target's K beside it |
| All five features together match, and the price has one of the three words on the arithmetic | "about 1,000 by arithmetic" goes. In its place: "on made-up pools whose leads scatter like those of the real drives, a clean answer needs N1 to N2 failing pairs". The features are named, and no cause is claimed |
| `price open` | The arithmetic stays, marked as such, and the run's two numbers stand beside it with what is left of the gap |
| `partly explained`, `not explained`, `too wide`, `the scatter fits at a wrong level` | The same, and one sentence in the limits: "made-up pools with five features of the real ones still scatter Q times too little (too much), and we do not know why" |
| D67 or D69 `holds` | One clause in the appendix: it also holds on pools with four features of the real ones |
| D67 or D69 `moves` | The body's sentence gets the new numbers or loses the old ones |

## Checks before the counts. If one fails, nothing further runs

- **a. The old numbers, likeness.** With all features off, D77's program gives D76's stored `like` numbers with D76's random numbers: spread, half width and mean lead on the three shapes at three links, to 0.000000000001.
- **b. The old numbers, price.** With all features off, the cell "1 seeds, 10 types, 200 pairs" gives D76's stored counts again: 1,000, 998 and 842 for part 1, 1,000 three times for part 2, and the same mean leads.
- **c. The old numbers, D67 and D69.** With all features off, D67's first pool gives 23, 372, 37 and 548 (columns A to D), and D69's cell "6 seeds, 5 types, 40 pairs" gives 43 and 793 at links 0 and 30%.
- **d. D74's way.** On 20 test pools, leads and intervals after a shuffle equal those of H29's reader on lists and types that are rebuilt drive by drive, to 0.000000000001. No pair leaves its class, all group sizes stay, and one order serves all lists of a row.
- **e. The features do what they say.** On 200 test pools for each shape: the type sizes, the five lines of the other failures and the number of one-drive groups are the stored ones; the failing drives of a pair are within 2% of the stored mean; the agreement lies at the stored value or up to 0.02 above it. How often two drives of a pair and two others share a group is printed for both rows beside 0.36 to 0.49 and 0.11 to 0.13. No spread and no lead is printed.

After the counts: two equal rows may not differ on average by more than four standard errors in any price cell. A cell that does is named a fault, and the program is searched before a word is given.

## Random numbers

`numpy.random.default_rng` with a list whose first number is 77: [77, 1, shape, pool] for the pools of question 1, [77, 2, shape, pool, row] for names and lists, [77, 3, shape, pool] for shuffles and deals; [77, 4 to 7, ...] for the price (pools, lists by form and row, planting pools, planting lists); [77, 8, ...] for the second target; [77, 9 and 10, ...] for D69's cells and [77, 11 and 12, ...] for D67's. Tests and the setting of m use first numbers from 7700 to 7719. The second program uses 7777. The interval keeps the study's seed 0. Each part is run once. If a repair makes a second run needed, both outputs are reported.

## Second program

Another agent writes it from this plan alone, before it opens the first program, its results or the report. It may import what existed before D77. It counts again: the 14 settings of question 1; the second target; the price at both designs and forms at the size that gave N and at the next smaller one; and D69's three named pools with D67's last line. It **agrees** if the word of question 1 and of the price are the same, each Q is within 8%, and each count's 95% interval overlaps the first program's. Every disagreement is printed. The report then gives no word that the second program does not share.

## Files, order and cost

`results/h21/d77-scatter-of-leads/run.py`, its `results.json`, `second.py`, `second.json`, `report.md`, and `tests/test_d77_scatter_of_leads.py`. Order of commits: this plan alone, a critic's repairs, program and tests, counts, second program, report.

Every part is one file in a folder outside the repository, in blocks of 250 tries or 25 pools, so that a stopped run goes on. Before a part starts again, one checks whether its file is still changing. At most two processes, `OMP_NUM_THREADS=1`, 0 SU, no paid call.

**Timing sketch** (2026-12-30, ended 05:53 PST, one process on this laptop, test streams 7799, kept outside the repository). It printed seconds, pool sizes and the numbers a of feature 4, and no score, lead, spread or count. Its first start hung, because a type with one seed and fewer than 5 pairs can never have 5 failing drives. The rule "5 with one seed" above comes from that.

| Part | Measured | Minutes for one process |
|---|---|---:|
| Question 1 | 0.05 s for a pool with 100 tries and 5 intervals; 14 settings x 3 shapes x 100 pools | 4 |
| Second target | not timed; 2 x 3 x 1,000 tries at about 0.05 s | 5 |
| Price, 1 seed, both forms | 0.058, 0.069, 0.088, 0.129 and 0.186 s a try at 80, 200, 400, 800 and 1,600 pairs; a planting pool 0.009 to 0.129 s | 23 |
| Price, 6 seeds, both forms | 0.076, 0.105, 0.142 and 0.247 s a try at 80, 200, 400 and 800 pairs; a planting pool 0.020 to 0.208 s | 26 |
| D69's and D67's cells | not timed; from the times in their reports | 25 |
| Checks | not timed; D76's took 3 minutes | 5 |

That is about 90 minutes for one process, so **about 45 minutes on two**. The tuned line would add up to 10. If the forecast after the checks says more than 75 minutes on two processes, these go first, in this order: the size 1,600 with 1 seed, D67's cells with 5 types.

## Guesses, made before any number

Known to the writer: every stored number above, and D76's side line `one grouping`. There a row has one list instead of six, and without knowledge 160 failing pairs were needed instead of 80 (5 types, 6 seeds). This is why feature 1 comes first. No made-up spread with any feature was seen.

- **Question 1:** `explained only together` 45%, `partly explained` 25%, `too wide` 10%, `explained by X` 10% (then most likely feature 1), `not explained` 6%, the other two words 4%.
- D74's way alone, on the base, changes the spread by more than 10%: 40%.
- Feature 1 alone widens the spread the most of all five: 60%. Feature 3 does: 20%. Feature 4 or 5 alone widens it by more than 10%: 15%.
- `the report's reason is not enough even at its bound`: 65%.
- The half width gets the same verdict as the spread: 65%.
- `fits with knowledge`: 50%.
- **The price:** the larger N is above 200: 90%. It lies below 800: 65%, from 800 to 1,200: 20%, above or none: 15%. The tree form needs more pairs than the captions' form: 85%. The word is `price open`: 45%.
- D69's "32 to 80" `holds`: 45%. If it moves, it moves up: 85%. D67's "some lists only" `holds`: 85%. The 62% falls: 60%.

## What D77 cannot show

- **No cause on real drives.** It shows which features are enough in a made-up world. Another feature that nobody thought of could do the same.
- **Three real spreads from drives that overlap.** They are nearly one observation. A match within 15% is a match with one place and one driving model.
- **It does not use new real numbers.** Where only a mean or two runs are stored, the made-up pools have the mean or those two runs.
- **Matching the scatter does not make the pools right in all else.** The price stays a price on made-up pools, with routes that are copied up to 54 times. Fail2Drive has 100 pairs, and more real roads would differ from each other in ways that copies do not.
- **The five features were chosen after D76's gap was known.** So a match is weaker evidence than a match that was foretold. Their strengths come from stored numbers for that reason.
- H29 and the test pools have no stored spread of this kind in use here, so nothing is said about whether the made-up pools fit them.
