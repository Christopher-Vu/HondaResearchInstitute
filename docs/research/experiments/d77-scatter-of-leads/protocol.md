# D77: why do leads scatter less on made-up pools, and what does a clean answer cost if they do not?

**Post hoc plan, made-up data and stored totals.** Written 2026-12-30 at 06:05 PST and committed alone, before any D77 program is committed and before any D77 number. **A critic repaired it on the same day, still before any program** (list at the end). It follows D76 (`results/h21/d76-price-of-a-clean-answer/report.md`). It opens the test pools' route manifest and stored totals of earlier studies, and no outcome, group or description of a real drive. So it is no look at H28's drives (the ledger `results/h21/m1-h28-posthoc-chain/ledger.md` stays at 35), and H29's and UniAD's raw data stay closed. It changes no locked word. No number that comes out of it is a measurement on a real pool.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Each is driven once for each **traffic seed**, the number that fixes the other cars.
- A **failure type** counts if it has at least 5 failing drives. The **failing pairs** of a study are those of its counted types.
- A **row** is one compared method. It returns ranked **lists** of **groups** of failing drives. The captions row and behaviour's row have six lists each here, and a row's score is the middle one (median) of the six. The **score** is the study's locked one (`rank_averaged`). A **lead** is the first row's score minus the second row's.
- The **spread** of a lead is its standard deviation over many tries. The **half width** is half the length of the study's 95% interval of a lead (2,000 draws of pairs).
- A **pool** is one set of failing drives. A **made-up pool** and its lists are drawn at random by D67's functions. D69 and D76 use them too.
- A made-up drive is **known by a name**. Drives with the same name land in the same group. The name is its type, or its pair, or nothing that another drive shares. A row's **link** is the share of pairs that are known by their type, or, where each drive names its type for itself, the share of the drives with the object that do so. A row with link 0 knows nothing about the types.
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
| **What the lists know** | They are H28's own lists, and these know something about the types: captions lie 0.048, 0.061 and 0.094 above their own dealt types on P5, P3 and P2, behaviour 0.067, 0.060 and 0.076 (D72's `results.json`). The deal takes the link to the types away, but the groups keep the make-up that this knowledge gave them | Lists that never knew a type (link 0) |
| **The six lists of a row** | Captions: six groupings of the same descriptions, which agree to 0.76, 0.79 and 0.85 (adjusted Rand index, 1 is the same grouping). Behaviour: six cuts of **one** tree, most of them the same cut into ten. And one shuffle serves all six lists | Six groupings that are **drawn independently** of each other. The median of six independent groupings is steadier than one grouping |
| **What changes from try to try** | One pool and its lists stay. The failing pairs trade places within the lists, and the types are dealt to the pairs anew | A new pool and new lists in every try. No deal |
| **What stays common to both rows** | A pair trades places only with a pair that fails equally often, with and without the object. Many classes hold one pair or two, so on average about a third of the failing pairs on P5 stay where they are, and a tenth to a quarter on the others (D74's plan, section 4) | Nothing but the pool |
| **The two rows** | Two kinds of lists: captions have groups of like size, behaviour's tree has one group with 43% of all drives and four with one drive (P5) | One kind of list for both |

**So the paper may not say that real leads "scatter 2.19 times as widely" without adding that a real row is close to one grouping, made by a list that knows the types, and a made-up row is the middle of six independent ones that know nothing.** That holds whatever D77 finds.

**The reason that D76's report calls likely is not exact either.** It says that D74 "keeps all drives of a pair together". In D74's program a pair takes the seats of another pair. So two drives of a pair share a group just as often as in the real list: 36% to 49% of the time for captions. D76's made-up captions were set to match that (41% to 48%, D67's plan, item 4). The report itself says that it did not test the reason.

**The ratio is another one if the rows know something.** D74 also planted equal knowledge in both rows. There the real spreads are 0.0339, 0.0445 and 0.0445. Read between D76's stored strengths, that is about 1.3 times the made-up ones, by division. It compares unlike lists too: in that count D74 shuffled each of the six caption lists **apart**, so there the six are independent, and it gave every type a group of its own, so two types never met in one group. D76's 200 hangs on the case in which both rows know much. So the square of 2.19 may be the wrong factor. D77 therefore has a second target.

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

The program reads the full numbers from these files. T1 is the target of the first question. The other stored spreads stand beside it without a word: the second set of descriptions (0.0118, 0.0182, 0.0187), the form `one Ward tree`, in which each row is exactly one list of ten groups (0.0141, 0.0181, 0.0188), and D74's other two counts in the form `separate`, which are the held-out counts below (single drives shuffled: 0.0055, 0.0088, 0.0112; single drives with one shuffle for the six caption lists: 0.0067, 0.0109, 0.0140).

## Counting like with like

**D74's way.** For each shape (P5, P3, P2) 200 made-up pools are drawn, each with one set of lists for the two rows. **The lists know the types as much as H28's do:** a share of the pairs, the *link*, is known by the type with all its failing drives with the object (D76's `whole_pairs`, as in D74's planting and in the price), and the link is the one that gives the row the stored **lift**: its mean score on the pool's own types minus its mean score when the types are dealt among pairs with equally many failing drives, the lists as they are (D63's matched deal, 100 deals a pool). That is how D72 got the six numbers of the table above, and they are read in full from its file. The link is read off straight lines between 11 links on 200 planting pools, once for each setting, shape and row; a curve that falls is held at its highest value so far, as in D76's `planted_links`. If link 1 does not reach the lift, link 1 is used and the report says so. In each pool there are 100 tries, done as D74 did them:

1. The failing pairs, with those of all types, are sorted into classes with equally many failing drives with the object and equally many without. Within a class the pairs trade places at random. Each row has its own order, and one order serves all its lists.
2. The types are dealt anew to the failing pairs behind them. Each type keeps its number of pairs. Both rows share the deal.
3. The lead is scored. In the first 5 tries of each pool the interval is made too.

The **made-up spread** of a shape is the root of the mean squared spread within a pool (variance divided by the number of tries minus 1), and the **made-up half width** is the mean over the 1,000 intervals. The first row is made as captions are, the second as behaviour is, as far as the features below say so.

**Beside it, for the base and for all features together:**

- **D74's way with two other kinds of lists:** link 0, so that one sees what the lists' knowledge does, and lists in which each drive with the object names its type for itself (D67's `shared_names`, with links of its own by the same rule). Which of the two ways of knowing is nearer to real rows was never measured. By a rough formula both keep two failing drives of a pair together about as often as the stored 36% to 49%. If the base, or all five together, matches with one of the three kinds of lists and not with another, the word of question 1 gets the mark `hangs on the lists' knowledge`. With link 0 the level is not asked for, because D72's level belongs to lists that know.
- **D76's way** (a new pool and new lists in each of 1,000 tries, link 0), because the price is counted so.
- **Two held-out counts,** which no strength and no choice below uses. D74 stored two more spreads of the same two rows with the real types: `no signal` (all failing drives change places at random, one order for each caption list and one for behaviour: 0.0055, 0.0088, 0.0112) and `no signal, one shuffle for six runs` (0.0067, 0.0109, 0.0140). Both are made on the same made-up pools and lists, 100 tries each. They see the sizes of groups and types and the failing drives of a pair, and not how names cluster. All five features together get `holds on the held-out counts` if both mean ratios lie from 1/1.15 to 1.15, else `misses the held-out counts`. This stands beside the word of question 1 and changes no word.

## The features, in this order

The **base** is D76's `like` pool with D76's lists. No strength below was or will be set by looking at a spread, a half width or a lead.

| No. | Feature | What replaces the base | What sets the strength |
|---|---|---|---|
| **1** | **The lists of a row agree** | *First row:* one grouping is drawn as D67 draws it. Each of the six lists is a copy in which every name leaves its group with chance m and goes to a group drawn by the group sizes. *Second row:* one grouping, used for all six lists | m is the largest thousandth at which the mean agreement of the six lists (mean over the 15 couples, then over 200 test pools) is at or above the stored one: 0.760, 0.791, 0.854 (`results/h21/d64-object-words/results.json`, `lists_alike`, `caption_row_with_itself`). It looks at the agreement alone. It is set once for feature 1 alone and once for all features together (the settings without one feature take the second value), with the links of the same setting without feature 1. So the order is: links, then m, then the links of the setting with feature 1. The names that leave draw their new group with the same chances as the first grouping |
| **2** | **Group sizes, and places wasted on one drive** | *First row:* the names go to groups with chances 55, 46, 41, 39, 36, 26, 25, 23, 14, 10 or 80, 52, 42, 39, 33, 31, 21, 10, 7 (divided by 315), in turn by list, or in turn by pool if feature 1 is on. *Second row:* P5 137, 60, 46, 42, 20, 6, 1, 1, 1, 1; P3 60, 40, 27, 27, 14, 13, 4, 1, 1, 1; P2 36, 21, 19, 13, 11, 10, 10, 4, 2, 1. A group of one gets one drive drawn at random, and the names of the others go to the larger groups with chances by size | Runs 0 and 5 of the captions on P5 (`d54-h28-size-null/protocol.md`). Behaviour's one cut into ten (D72's `results.json`, `rebuilt`). The base has 8 to 10 groups from a Dirichlet(5) draw for both rows. In all settings a group that gets no drive is no group, as in D67, and the groups stand by their size, largest first |
| **3** | **Types of unequal size** | The types have 10, 8, 8, 5, 4, 3, 2 failing pairs (P5), 10, 5, 5, 4, 3 (P3), 10, 7, 7, 5, 4 (P2). The types are drawn as D67 draws them until the numbers, largest first, fit the types' numbers of routes, largest first | Printed in `d63-dealt-units-null/protocol.md`. The base deals the pairs evenly by chance, at least 2 for each type |
| **4** | **Failing drives of a pair** | A pair's failing rate comes from Beta(a, 1.7 - a) with a = 1.011, 1.258, 0.836 | The a at which a failing pair has 135/40, 66/27 and 50/33 failing drives on average (`results/h28/read-s*.json` and D63's plan). The base has a = 0.8, which gives 2.97, 1.99 and 1.50 instead of 3.38, 2.44 and 1.52 |
| **5** | **Where the other failures lie** | The failures outside the counted types are set as in the next table, and not dealt by D67's one draw over all other drives | `results/h28/read-s*.json`, `units_rule`, added up without names. The numbers of pairs: D63's plan, its table of pools, less the 5 pairs of the type that always fails |

| Failing drives | P5 | P3 | P2 |
|---|---:|---:|---:|
| With the object, counted types | 135 | 66 | 50 |
| The type that always fails, 5 pairs, every drive | 25 | 15 | 10 |
| With the object, other types (on so many pairs) | 57 (19) | 50 (24) | 26 (20) |
| Twins of the counted types | 50 | 20 | 19 |
| Twins of all other types | 48 | 37 | 22 |
| Together | 315 | 188 | 127 |

Within feature 5 the pairs of the third line are drawn with D67's weights for a route (Gamma(0.5) + 0.01), each gets one failing drive, and the rest of each line falls on its drives with the same weights. The first line is the base's own draw. If it is not 135, 66 or 50 in a pool, the difference is taken from lines 3 to 5 in proportion, so that the total stays. A line that is full hands its rest to the next one.

**The report's own reason is tested at its bound.** The printed numbers for captions (two drives of a pair share a group in 36% to 49% of cases, two others in 11% to 13%) give a chance of 0.59 that a drive names its pair: the middle, 0.425, is w² + (1 - w²) x 0.12. The base has 0.6. **So at the printed strength this feature changes nothing.** For behaviour's groups no number is stored. The **bound line** lets every drive that names no type name its pair, in both rows. No list can keep pairs together more than that. It is counted alone and on top of all five features. It is a bound and no feature with a known strength, so it never enters the features "together".

**Settings:** the base, each feature alone (5), all five together, all five without each one (5), the bound alone, the bound on top of all five. That is 14 settings on three shapes. All settings of a shape use the same random numbers for the pools as far as their draws allow.

**Real numbers that are not stored, and that D77 does without:** the caption groups' sizes in other runs than two and on other pools than P5; how often behaviour's groups hold two drives of one pair; how the failing drives spread over the pairs beyond their mean; whether a pair and its twin fail together. Each would need a new look at H28's drives, which only the main session may decide. D77's lists therefore keep ten groups for behaviour on P2, where three of its six stored cuts have 8 or 9.

## The measure of closeness and its error

- **Ratio.** For each shape: real spread / made-up spread, both counted in D74's way. **Q** is the mean of the three ratios, as D76 took it. The same for the half width.
- **Share of the gap that is closed:** 1 - ln(Q of the setting) / ln(Q of the base).
- **Error of the real side.** 1,000 tries fix a spread to about 2.2% (formula for bell-shaped leads). But each real spread comes from one pool, and pools differ. So for each shape the report prints between which values the spreads of the 200 made-up pools lie (the middle 95), and at which place the real one stands. The **luck range** of Q is the middle 95% of 1,000 values of Q in which one made-up pool of each shape stands in for the real one. Real pools share drives, so the true range is wider.
- **Error of the made-up side:** 1,000 redraws of the 200 pools with replacement.
- **A setting matches** if Q lies from 1/1.15 to 1.15, **and** each shape's ratio lies from 1/1.3 to 1.3, **and** the level fits. 1.15 squared is 1.32, about one step on the grid of sizes below. So a gap that small moves the price by about one step.
- **The level fits** if, for each row, its made-up mean score divided by the stored one (table above), averaged over the three shapes, lies from 1/1.15 to 1.15. It is counted as D72 counted it, and not in D74's way: the lists stay as they are, and the types are dealt 100 times among pairs with equally many failing drives (D63's matched deal). This guards against a feature that moves the scatter only because it moves the scores to a height that real pools do not have. The mean lead of each setting stands beside D74's (+0.0083, +0.0114, +0.0003).
- **At the line:** a setting whose error range for Q, on the made-up side, holds 1/1.15 or 1.15 gets this mark. A word that hangs on it carries the mark.

## The words of question 1, checked in this order

| Word | Rule |
|---|---|
| `the comparison was unlike` | The base matches as soon as it is counted in D74's way |
| `explained by X` | Feature X alone matches. If several do, each is named |
| `explained only together` | No feature alone matches, and all five together do |
| `the scatter fits at a wrong level` | All five together meet both limits for the spread, and the level does not fit |
| `too wide` | All five together: Q is below 1/1.15 |
| `partly explained` | All five together: Q lies within its limits and one shape misses its own, or Q is above 1.15 and at least half of the gap is closed |
| `not explained` | Anything else. **This is a full answer:** then no feature that we could set from stored totals explains the difference |

- **Two marks for the first two words.** `but not with all five`: the base or feature X alone matches, and all five together do not. Real pools have all five features, so such a match may be two errors that cancel, and the paper may not say "explained". `enough, but not needed`: all five without X match too.
- **The mark `the real side cannot tell`:** the base does not match, but its Q in D74's way lies inside its own luck range. Then the real pools could be a wide draw from D67's own family, and one real pool of each shape is too little to say that a feature is needed at all.
- **Beside the word, always:** how much Q changes when D74's way replaces D76's on the base (`the way of counting matters` if by more than 10%); the factor by which each feature alone widens the spread; which feature makes the largest difference when it is left out; and the place of the real spreads among the 200 pools. If Q of all five misses but the real spread lies in the middle 95 pools in all three shapes, the word gets the mark `could be the luck of one pool`.
- **The half width** gets `the interval fits too` or `the interval does not fit` by the same two limits.
- **The bound line** gets `the report's reason is enough at its bound` if the bound alone brings Q to 1.15 or less, else `the report's reason is not enough even at its bound`.
- **"Explained" means: a made-up pool with this feature scatters like the real ones.** It does not mean that the feature is the cause on the real drives. The report must say so in the same paragraph.

## The second target: rows that know something

This is counted for the base and for all five features together, on each shape, **as D74 counted it**, because its number is not one of D76's way:

1. The pool, its types and its lists stay. In each try all failing drives of a list change places at random. The first row has one order for **each** of its six lists, the second row one for all.
2. Then each row knows each failing pair with a chance, its **dose**. In each list every type gets one group for itself (the largest type chooses first, by D74's rule on place and size), and the known drives with the object change seats with others until they are in it. This is D74's `targets` and `plant`. D77 may not import D74's program, because that opens H28's stored lists. So it holds a copy of the two functions, and a test compares the copy with D74's file, letter by letter.
3. The dose of each row is the one at which its mean score lies 0.07 above the second row's mean score at dose 0, read off straight lines between 11 doses on 200 planting pools with one try each. It is set once for each setting, shape and row.

50 pools are drawn, with 20 tries in each, all with intervals. If a list has fewer groups than there are types, the pool's lists are drawn again. The spread is again the one within a pool. The ratio to T3 is called **K**, the mean over the three shapes, for the spread and for the half width.

`fits with knowledge` if K for the spread lies from 1/1.15 to 1.15, else `does not fit with knowledge`.

*What K cannot see.* After this shuffle nothing is left of how names cluster, and the six lists of the first row are independent. So feature 1 acts on K through the second row only, which is one grouping with it, as D74's tree is, and six without it. And since every type has its own group, the luck that two types fall into one group is on neither side. D76 found that this luck is 24% of the variance of leads at its answer. No stored number says how large it is in real groupings, so the price rests on D67's rule there, whatever K is.

## The price

**D76's definition, unchanged.** Two rows made in one way, three strengths (links 0, 30%, 60%, whole pairs known). Part 1: the whole interval lies within 0.03 on both sides of 0 if the rows are equal. Part 2: the lower end lies above 0 if the first row's true lead is 0.05. Each in at least 800 of 1,000 tries, at that size and at every larger size run, at all three strengths. Coverage bar: 930 of 1,000 in all six counts. D76's functions `cell_counts`, `sizes` and `honest_sizes` make the counts. Its count "luck of the groups" is not repeated.

**The pools have all five features, whatever the word of question 1 is.** No setting is picked for its price.

- **Two forms, each against itself,** because D76 wants two equal rows, and features 1 and 2 give the rows different forms: *captions' form* (the first row's making, twice) and *tree form* (the second row's making, twice). The two rows of a try draw their names and groups apart.
- **For sizes that no real pool has:** the 17 stored type sizes are divided by their pool's mean, and T types take the values number floor(17 (i + 0.5) / T) of the sorted list, for i from 0 to T - 1 and counted from 0, largest first. They are scaled to the wanted number of pairs, rounded down, at least 2 for each type (5 with one seed, because a type needs 5 failing drives), and the pairs left over go one by one to the type that is furthest below its share. If the least numbers make the sum too large, pairs are taken one by one from the type that is furthest above its share. Groups of one drive stay groups of one, and the other group sizes scale. The tree's sizes are P5's, P3's and P2's in turn by try. The feature strengths m, a (1.035) and the parts of the other failures (0.217 other types with the object, 0.138 twins of counted types, 0.174 other twins) are the means over the three pools. The type that always fails keeps all its drives. What is left after it and the counted types goes to the three other parts in the proportion 0.217 : 0.138 : 0.174. The pairs of the other types are 0.657 times as many as those of the counted types with six seeds. **With one seed a failing pair is one failing drive, so there are as many of these pairs as drives.** Failing drives in all: pairs x drives a pair / 0.4, as in D76, with D76's formula for the drives a pair at the new a. Copies of the routes: D69's `shape`, raised by one until the types' pairs fit into the roomiest types (three have 10 routes, the others 5) and the pairs of the other types fit into 30 routes, each times the copies.
- **Grid.** The two designs that gave a price in D76. *10 types, 1 seed:* 80, 120, 160, 200, 240, 320, 400, 560, 800, 1,000, 1,200 and 1,600 pairs. *10 types, 6 seeds:* 80, 160, 200, 320, 400, 560, 800 and 1,200 pairs. 1,000 tries a cell, 400 planting pools up to 400 pairs and 200 above.
- **Fail2Drive has 100 pairs.** All sizes above that are made up of copies, as in D76.

**What is printed.** For each form N, the smallest size over the two designs, with each strength alone, the looser reading, the honest interval, the matched shuffle, the coverage, and the counts from 775 to 824 on which a number hangs. *N is the smallest of two designs and not of D76's seven,* so it can be larger than D76's rule would give over all seven. If there is none: "more than 1,600". The headline is the pair of numbers, captions' form first. A test of captions against a tree lies between two such tests if the rows scatter independently.

| Word of the price, checked in this order | When |
|---|---|
| `D76's price stands` | Question 1 ended in `the comparison was unlike` without the mark `but not with all five`, and the half width and K of the **base** lie from 1/1.15 to 1.15 too. Then the base already scatters like the real drives, with and without knowledge, so 200 stands, and the run's two numbers stand beside it |
| `price open` | All five features together do not match, or the half width or the second target does not fit. The two numbers are printed as "on pools whose leads still scatter Q (and K) times too little or too much" |
| `the arithmetic holds` | The larger N lies from 800 to 1,200. (D76's 200 means "above 160, at most 200", so its arithmetic means "above 769, at most 962 or 1,007". And an N of 800 means "above 560, at most 800") |
| `the arithmetic was too high` | The larger N is below 800 |
| `the arithmetic was too low` | The larger N is above 1,200, or there is none |

- **If all five together leave Q above 1.15,** two weaker lines stand beside the run, both without a word. (a) *Arithmetic:* the larger N times the square of the larger of Q and K, marked "by arithmetic". The word "about 1,000" is not used for it. (b) *Tuned:* the chance to name the pair goes through 0.7, 0.8, 0.9 and 1.0, and the first value at which Q is 1.15 or less on the three shapes is used for a run of the price at 10 types and 1 seed. This value is **tuned until the scatter matches**, no stored number supports it, and the report says so each time. If 1.0 is not enough, there is no tuned line.
- **If Q is below 1/1.15,** the price is printed as "between D76's 200 and N", without arithmetic.
- **The label `lower bound`** of D76 stays if Q, the half width's ratio or K is above 1.05.

## Which cells of D67 and D69 run again

Only those that the paper quotes. The pools get features 3 and 4, and the captions' lists features 1 and 2. The rival stays D67's `rival_list`, which is one tree already and whose wasted places are part of the question. Feature 5 stays off: these pools stand for other totals than H28's, and where their other failures lie is not stored. Type sizes come from the rule above, so from H28. **They say nothing about how H29's pairs split, which stays unpublished.**

| Study | Cells | What the paper says | `holds` if |
|---|---|---|---|
| **D69** | Six seeds; 2, 3, 5, 7, 10 types; 20, 32, 40, 80, 160 pairs (without 10 types and 20 pairs, as in D69); links 0 and 30% with each drive on its own, 800 tries as in D69's first program; link 30% with whole pairs, 1,600 tries as in its second, from which the paper's "40 to 80" comes | 32 to 80 failing pairs find a link of 30% in 80% of tries: 32 to 40 if each drive names its type on its own, 40 to 80 if a pair does so together | for every number of types the cell at the upper end of the range (40, or 80 with whole pairs) is `enough` by D69's rule and the cell just below the range (20, which is not run for 10 types, or 32) is not. It `moves` if for one number of types the upper cell is `too few` or `cannot be read`, or the lower one is `enough`. Else it is `at the line` |
| D69 | H29's printed totals (5 types, 16 pairs, 340 drives), SimLingo's test pool (7, 32, 357), UniAD's (2, 10, 837) | 53% and 31%; 92% and 66%; no reading in 88% | each new share is at most 7 points away (two shares from 800 tries differ by up to 5 points by chance) |
| **D67** | Eight times the routes: 7 types and 320 pairs, 5 and 128, 2 and 80; lists that follow nothing or routes; 0, 1, 3, 4 wasted places; 600 tries | "eight times the routes helped some lists only"; a winner in 0% to 90.8% of tries with at most one wasted place, up to 99.5% with four. (The 529 of 600 unread tries at UniAD's totals are covered by the row above) | at least one of the 12 cells with at most one wasted place is `fair enough` and at least one is `not fair` (D67's words). The new range is printed |
| D67 | 7 types, 40 pairs, lists that follow nothing, four wasted places | 62%, beside 10% on H28's real drives | no word. The new share stands beside both |

Otherwise the word is `moves`, with the new numbers. The sizes of the types follow the rule for the price, and the routes are not copied more often than in D67 and D69 unless the types do not fit.

## What each word changes in the paper

D76 is not yet in `docs/mock-paper/neurips/main.tex` of this branch. So the left column names D76's planned sentence. The main session decides on every change.

| Result | Change |
|---|---|
| Whatever comes out | "Leads scatter 2.19 times as widely on real drives" may stand only with the clause that a real row is nearly one grouping of a list that knows the types and a made-up row the middle of six independent ones that know nothing. D76's "likely reason" gets the bound line's answer |
| `D76's price stands` | The 2.19 and "about 1,000 by arithmetic" go. 200 stays as D76 gives it, with the second target's K beside it |
| The base's Q in D74's way differs from D76's 2.19 by more than 10% | "About 1,000 by arithmetic" may not stand alone, whatever the word of the price is: 200 times the square of the new ratio stands in its place, marked as arithmetic, and the 962 is named as D76's, from an unlike comparison |
| All five features together match, and the price has one of the three words on the arithmetic | "about 1,000 by arithmetic" goes. In its place: "on made-up pools whose leads scatter like those of the real drives, a clean answer needs N1 to N2 failing pairs". The features are named, and no cause is claimed |
| The mark `the real side cannot tell` | One clause: the wider scatter comes from one real pool of each shape, and made-up pools without any new feature can scatter as widely |
| `price open` | The arithmetic stays, marked as such and by the line above, and the run's two numbers stand beside it with what is left of the gap |
| `partly explained`, `not explained`, `too wide`, `the scatter fits at a wrong level` | The same, and one sentence in the limits: "made-up pools with five features of the real ones still scatter Q times too little (too much), and we do not know why" |
| D67 or D69 `holds` | One clause in the appendix: it also holds on pools with four features of the real ones |
| D67 or D69 `moves` | The body's sentence gets the new numbers or loses the old ones |

## Checks before the counts. If one fails, nothing further runs

- **a. The old numbers, likeness.** With all features off, D77's program gives D76's stored `like` numbers with D76's random numbers: spread, half width and mean lead on the three shapes at three links, to 0.000000000001.
- **b. The old numbers, price.** With all features off, the cell "1 seeds, 10 types, 200 pairs" gives D76's stored counts again: 1,000, 998 and 842 for part 1, 1,000 three times for part 2, and the same mean leads.
- **c. The old numbers, D67 and D69.** With all features off, D67's first pool gives 23, 372, 37 and 548 (columns A to D), and D69's cell "6 seeds, 5 types, 40 pairs" gives 43 and 793 at links 0 and 30%.
- **d. D74's way.** On 20 test pools, leads and intervals after a shuffle equal those of H29's reader on lists and types that are rebuilt drive by drive, to 0.000000000001. No pair leaves its class, all group sizes stay, and one order serves all lists of a row.
- **e. The features do what they say.** On 200 test pools for each shape: the type sizes, the five lines of the other failures and the number of one-drive groups are the stored ones; the failing drives of a pair are within 2% of the stored mean; the agreement, on test pools other than those that set m, is within 0.02 of the stored one; the lift of each row, on the same other pools, is within 0.01 of the stored one (or link 1 is in use). How often two drives of a pair and two others share a group is printed for both rows beside 0.36 to 0.49 and 0.11 to 0.13. If the first row's share for two drives of a pair lies outside 0.36 to 0.49 in a shape, the report says so beside the word. No spread and no lead is printed.
- **f. Planting.** `targets` and `plant` are D74's text. On 20 test pools all group sizes stay, no two types share a target, and with dose 1 each target holds as many drives of its type as fit.
- **g. Price pools can be made.** One pool of every price cell and form is drawn before the run: its counted pairs, its failing drives in all and the five lines are the wanted ones.

After the counts: two equal rows may not differ on average by more than four standard errors in any price cell. A cell that does is named a fault, and the program is searched before a word is given.

## Random numbers

`numpy.random.default_rng` with a list whose first number is 77: [77, 1, shape, pool] for the pools of question 1, [77, 2, shape, pool, row] for names and lists, [77, 3, shape, pool] for shuffles and deals; [77, 4 to 7, ...] for the price (pools, lists by form and row, planting pools, planting lists); [77, 8, ...] for the second target; [77, 9 and 10, ...] for D69's cells and [77, 11 and 12, ...] for D67's; [77, 13, ...] for the planting pools that set the links of question 1, [77, 14, ...] for the held-out counts and [77, 15, ...] for the matched deals of the level. Tests and the setting of m use first numbers from 7700 to 7719. The second program uses 7777. The interval keeps the study's seed 0. Each part is run once. If a repair makes a second run needed, both outputs are reported.

## Second program

Another agent writes it from this plan alone, before it opens the first program, its results or the report. It may import what existed before D77. It counts again: the 14 settings of question 1; the second target; the price at both designs and forms at the size that gave N and at the next smaller one (if there is no N, at the two largest sizes); and D69's three named pools with D67's last line. It **agrees** if the word of question 1 is the same, if N by its own counts at those two sizes is the same or the counts that differ are `at the line` (775 to 824) in one of the programs, each Q is within 8%, and each count's 95% interval overlaps the first program's. Every disagreement is printed. The report then gives no word that the second program does not share.

## Files, order and cost

`results/h21/d77-scatter-of-leads/run.py`, its `results.json`, `second.py`, `second.json`, `report.md`, and `tests/test_d77_scatter_of_leads.py`. Order of commits: this plan alone, a critic's repairs, program and tests, counts, second program, report.

Every part is one file in a folder outside the repository, in blocks of 250 tries or 50 pools, so that a stopped run goes on. Before a part starts again, one checks whether its file is still changing. At most two processes, `OMP_NUM_THREADS=1`, 0 SU, no paid call.

**Timing sketch** (2026-12-30, ended 05:53 PST, one process on this laptop, test streams 7799, kept outside the repository). It printed seconds, pool sizes and the numbers a of feature 4, and no score, lead, spread or count. Its first start hung, because a type with one seed and fewer than 5 pairs can never have 5 failing drives. The rule "5 with one seed" above comes from that.

| Part | Measured | Minutes for one process |
|---|---|---:|
| Question 1 | 0.05 s for a pool with 100 tries and 5 intervals; 14 settings x 3 shapes x 200 pools, and 2 settings twice more with the other kinds of lists | 9 |
| Its links, the level, the held-out counts | 0.0094 s for 11 links of two rows on one pool, 0.0011 s for 199 deals of twelve lists (critic's sketch, 06:43 PST, seconds only); held-out counts not timed | 4 |
| Second target | 0.0054 s for a try with its interval (critic's sketch on D67's lists) | 1 |
| Price, 1 seed, both forms | 0.058, 0.069, 0.088, 0.129 and 0.186 s a try at 80, 200, 400, 800 and 1,600 pairs; a planting pool 0.009 to 0.129 s | 23 |
| Price, 6 seeds, both forms | 0.076, 0.105, 0.142 and 0.247 s a try at 80, 200, 400 and 800 pairs; a planting pool 0.020 to 0.208 s | 26 |
| D69's and D67's cells | not timed; from the times in their reports, and twice the tries for whole pairs | 30 |
| Checks | not timed; D76's took 3 minutes | 5 |

That is about 98 minutes for one process, so **about 50 minutes on two**. The tuned line would add up to 10. If the forecast after the checks says more than 75 minutes on two processes, these go first, in this order: the size 1,600 with 1 seed, D67's cells with 5 types.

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

The critic's guesses, made with the same knowledge and after the repairs: `explained only together` 30%, `too wide` 20%, `partly explained` 17%, `explained by X` 15%, `the comparison was unlike` 10%, the other two 8%. One of the first two words carries `but not with all five`: 40% of the cases in which it comes. The lists' knowledge alone changes the base's spread by more than 10%: 55%. `holds on the held-out counts`: 45%. `price open`: 55%.

## What D77 cannot show

- **No cause on real drives.** It shows which features are enough in a made-up world. Another feature that nobody thought of could do the same.
- **Three real spreads from drives that overlap.** They are nearly one observation. A match within 15% is a match with one place and one driving model.
- **The luck of the groups stays a rule of D67's.** Names that mean the same fall into one group by chance, and two types can meet there. Neither target has a real number for this (see "What K cannot see").
- **It does not use new real numbers.** Where only a mean or two runs are stored, the made-up pools have the mean or those two runs.
- **Matching the scatter does not make the pools right in all else.** The price stays a price on made-up pools, with routes that are copied up to 54 times. Fail2Drive has 100 pairs, and more real roads would differ from each other in ways that copies do not.
- **The five features were chosen after D76's gap was known.** So a match is weaker evidence than a match that was foretold. Their strengths come from stored numbers for that reason.
- H29 and the test pools have no stored spread of this kind in use here, so nothing is said about whether the made-up pools fit them.

## Changes to this plan: the critic's repairs, 2026-12-30, before any program

No D77 number was seen. The critic read D74's, D76's, D72's, D69's and D67's programs and stored files, worked out feature 4's strength again by formula, and timed made-up lists (seconds only). **Every target number of the plan agrees with its stored file** (T1, T2, T3, the level, D76's `like` numbers, the agreement of the caption lists, all group sizes, the sizes of the types, the five lines of the other failures, D67's and D69's counts and the paper's sentences). The limits 1.15 and 1.3, the five features, D76's definition and bars, the two designs and the sizes are as they were.

| No. | What was wrong | Repair | Direction |
|---|---|---|---|
| 1 | **One unlike part was missing.** (How much of the 2.19 it carries is not known.) D74's "no signal" shuffles H28's own lists, and these know the types (0.048 to 0.094 above their dealt types). The deal takes the link away and leaves the groups' make-up. The plan's lists had never known a type | In D74's way the lists get the stored lift first, with whole pairs known as in D76. Link 0 and lists in which each drive knows for itself stand beside it, with a mark if the kind of list decides | Not known. If knowing lists scatter more after the deal, Q falls: towards `the comparison was unlike` and `too wide`, away from `not explained` |
| 2 | **The second target was unlike.** The plan drew new names and lists in each try and compared that with D74's count, in which the lists stay, the six caption lists are shuffled apart and each type has its own group | It is counted by D74's own two functions on the made-up pools | Made-up spreads probably fall, because two types no longer meet by chance. Then K rises: towards `does not fit` and `price open` |
| 3 | **The level compared two things.** The stored level is a matched deal with the lists as they are. The plan would have held it against a mean in D74's way | The made-up level is counted as D72 did | Not known, small. The guard is now a real one |
| 4 | **A word could come from two errors that cancel.** The base or one feature could match while all five together do not, and the word would have been "explained", and the price "D76's price stands" | The marks `but not with all five` and `enough, but not needed`. `D76's price stands` also asks for the half width and K of the base | Fewer `explained` and `D76's price stands`, more `price open` |
| 5 | **Luck of the real side had no word for the base** | The mark `the real side cannot tell` | Weaker words |
| 6 | **All evidence was the number that started the study** | Two stored spreads that set nothing are counted too, as a held-out check beside the word | None for the words. A match can now be shown to be narrow |
| 7 | **Feature 5 could not be built at one seed.** The plan wanted 0.657 pairs for each counted pair and at least one failing drive in each, but only 0.54 drives were left for them. With six seeds and 160 pairs or more, the other types could have too few routes | With one seed as many pairs as drives. The copies also have to hold these pairs. Check g draws every cell once | None known. The run would have stopped or been changed on the way |
| 8 | **Feature 1's step was too coarse.** By a rough formula, one hundredth of m moves the agreement by about 0.03, more than check e allows, so the check could have stopped the run | Thousandths, and test pools that did not set m | None |
| 9 | `partly explained` could turn into `not explained` when Q fits and one shape misses, by dividing by a small gap | The rule names this case | From `not explained` to `partly explained` in that case |
| 10 | **D69's `holds` hung on luck.** With whole pairs D69's range came from 1,600 tries, and with 800 a size close to the line moves by chance | 1,600 tries there, and a third word `at the line` | Fewer `moves` by luck |
| 11 | "About 1,000 by arithmetic" would have stayed in the paper even if the like comparison gives another ratio | The arithmetic is made again with the base's Q in D74's way | The number by arithmetic changes with Q, up or down |
| 12 | Open spots at which two programs could differ: the variance with 20 tries (minus 1, else 2.5% too small), which of the 17 type sizes a new pool takes, sums that are too large, groups without a drive, whether the proportions of the other failures are kept, the couples of the agreement, how the second program can agree on a price from two sizes, what N is the smallest of | Each is fixed in the text | None known |
| 13 | 200 pools instead of 100 for question 1, because its run is short and the middle 95 of 100 pools hang on two or three pools at each end | See the table of minutes | None. Narrower errors |

**Corrected in passing:** "about a third have no partner" on P5. D74's plan says that a third stay in place on average, and some of them could have moved.

**What the critic could not repair.** (a) The luck that two types fall into one group has no real number, in D76 and here, and K cannot see it. (b) The three real spreads are one set of drives. (c) How a pair fails with its twin, and how names cluster in behaviour's tree, is not stored. A `match` therefore stays "enough in a made-up world".

**Does the order of the features decide the answer?** No. Each is counted alone on the base and left out of all five, and no step adds one on top of another. **Can the price be steered?** The pools have all five features whatever question 1 says, both forms and both designs are printed, and the word hangs on the larger N. The tuned line is the only number that is chosen by looking at the scatter, and it has no word.
