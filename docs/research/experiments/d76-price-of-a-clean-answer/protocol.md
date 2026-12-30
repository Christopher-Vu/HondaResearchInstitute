# D76: what does a clean answer cost? On made-up pools only

**Post hoc plan, made-up data.** Written 2026-12-29 at 08:07 PST and committed alone, before any D76 program is committed and before any D76 number. **A critic repaired it on the same day, still before any program** (list at the end). It is step 5 of review r73 (`results/h21/review-20261229-r73.md`, sections 4, 7 and 8), whose decision rule stands here unchanged. No number that comes out of it is a measurement on a real pool. It opens the test pools' route manifest and stored totals of two earlier studies, and no outcome, group or description of a real drive. So it is no look at H28's drives, and H29's drives stay closed. It changes no locked word: H27 stays `no_conclusion`, H28 `not_shown`, H29 `replicates`.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Each is driven once for each **traffic seed**, the number that fixes the other cars. A pair **fails** if a drive with the object fails.
- A **failure type** counts if it has at least 5 failing drives. The **failing pairs** of a study are the failing pairs of its counted types, all types together.
- A **row** is one compared method. It returns ranked **lists** of **groups** of failing drives. The **score** is the study's locked one (`rank_averaged` in `results/h21/rescore-final/score_views.py`). A **lead** is the first row's score minus the second row's.
- The **interval** is the study's: draw the pairs 2,000 times with replacement, score both rows in each draw, take the 2.5th to the 97.5th percentile of the lead. It promises to hold the true lead in 95% of studies. **Coverage** is how often it really does.
- **Other failures** are the failing drives that are no drive with the object of a counted type: the twins' and those of all other types. They stand in the lists too and get in the way.
- A row's **link** is the share of pairs whose failure type its texts name. Drives with the same name land in the same group. A row with link 0 knows nothing about the types.
- The **matched shuffle** is what the paper calls the stricter shuffle. It hands the failing pairs out to the types again, and only pairs with equally many failing drives trade places. So each type keeps its number of failing drives. Its **share** is (shuffles with a lead at least as large, plus 1) / (shuffles plus 1), and it says **yes** at 0.05 or less.
- A **clean answer** is a study that could give either answer: "no lead" if there is none, and "a lead" if there is one of 0.05.
- **Earlier studies.** *D67* made the pools and lists used here and counted the interval's false winners. *D69* asked from what size the matched shuffle can be used. *D70* planned a test with planted causes. *D72* and *D74* gave both rows one kind of list on H28's stored drives.

## Question

Two of three referees of r73 would accept a clean "no lead" if the 95% interval of the lead stays within about 0.03 on both sides of 0. One asks for 80% power for a true lead of about 0.05: such a lead must be found in 80% of studies. **How many failing pairs, failure types and traffic seeds does a study need to reach 80% in both parts, if both rows' lists are built in one way?**

D69 and D70 did not ask this. D69 looked at the matched shuffle only, with lists of different form. D70 counted false winners and found leads for its planted test, and never asked when "no lead" can be said.

**Why coverage has to be counted too.** D74 found that the interval of separate lists is about 1.3 times as wide as the leads scatter if no row knows anything, and only 0.71 to 0.85 times if both rows know the types equally well. By a formula for bell-shaped leads, 0.71 to 0.85 means that it holds the true lead in about 84% to 90% of tries, where it promises 95%. An interval that is too narrow stays within 0.03 easily. So "the interval stays within 0.03" can be reached by an interval that lies, and the size at which this happens would look like a price and be none.

## The two parts and what they mean exactly

| Part | Truth in the made-up world | The study succeeds in a try if |
|---|---|---|
| **1. A clean "no lead"** | Both rows have the same link, so the true lead is 0 | the **whole** interval lies within 0.03 on both sides of 0: lower end at or above -0.03 **and** upper end at or below +0.03 |
| **2. A lead is found** | The first row's true lead is 0.05 | the lower end lies above 0 |

- The ends are compared before rounding, with 0.000000000001 of slack for computer rounding.
- **Why this reading of "within 0.03".** The review says "stays within about 0.03 on both sides of 0", and [-0.018, 0.038] does not. A looser reading asks only that the interval is no longer than 0.03 to each side of its own middle. It is counted too and printed beside. It needs far fewer pairs (see the guesses), so the choice matters. If the looser reading falls on the other side of 80 pairs, the same sentence says so.
- "About" 0.03: for every size the report prints the **margin that is kept in 80% of tries** (for each try the larger distance of the two ends from 0, and of these the 800th smallest). A reader with another bar than 0.03 can read their own price from it.
- **The true lead** is the average lead over all pools and lists that this made-up world can draw. For two equal rows it is exactly 0, because both are made by one function and could change places. In part 2 it is the mean lead of the cell's own 1,000 tries, and 0.05 is the goal that the planting aims at. That mean is known to about 0.001 at 40 pairs (the leads' spread divided by the square root of 1,000), which moves a coverage count by a few tries at most.
- **The interval aims at another lead.** It draws pairs and keeps each row's groups as they are. The true lead is about the two methods, so it also covers how the groups fall. More pairs may not take that luck away, and the count "luck of the groups" below measures it.
- **80% means 800 of 1,000 tries or more, in each part by itself.** A real study has only one truth, so the two parts never happen together.

## Three strengths

| Name | Second row's link | First row in part 1 | First row in part 2 |
|---|---:|---|---|
| **none** | 0 | link 0 | the link that gives a lead of 0.05 |
| **weak** | 30% | link 30% | the same, over a second row with 30% |
| **strong** | 60% | link 60% | the same, over a second row with 60% |

30% is the link of D67 and D69, and 0, 30% and 60% are D70's. The report prints how far each strength lifts a row's score above link 0, beside the rows of H28's drives, which score 0.043 to 0.094 above their own shuffled types (captions and behaviour on three seed groups, `results/h21/d63-dealt-units-null/results.json`). My guess is that weak lies below those rows and strong near them. If strong lies outside 0.043 to 0.094 on the pools of the likeness check, the report says so. **The nearest strength** is the one whose lift, averaged over the three pools of that check, is closest to 0.061, the average of those six numbers. Its own number stands beside the review's.

**A team does not know beforehand how much its signals know.** So a study reaches a part only if it does so at all three strengths. The numbers for each strength alone are printed beside.

## The made-up pools and lists

Everything that exists is imported and not written again: the pools of D67 through D69's `made_up_pool` and `shape`, D67's `caption_row` and `rival_list`, D63's `Table` with its matched shuffle, D66's `unread`, and the score and the pair draws (seed 0) of `score_views.py`.

- **Pools.** As in D69: 17 types with 5 or 10 pairs, copied often enough (the copies of D69's `shape`), and a failing rate for each pair from Beta(0.8, 0.9).
- **How many other failures: as on H28's drives, and not as in D69** (repair 1). The number of failing drives of a pool is `round(pairs x m / 0.4)`. Here m is the mean number of failing drives of a failing pair, `s x (8/17) / (1 - product over i = 0 .. s-1 of (0.9 + i)/(1.7 + i))` with s seeds: 1, 1.994 and 3.458 for one, three and six. So about 40% of the failing drives belong to the counted types. On H28's three pools it is 43%, 35% and 39% (table in "Are the made-up pools kinder than real ones?").
- **Both rows are made by the same function.** Each row draws its texts once and gets six lists from them, and its score is the middle one (median) of the six in every draw, as in the study. A drive that names no type names its pair with chance 0.6 (D67's number for captions), else nothing that another drive shares. The two rows draw apart from each other.
- **Main form: separate lists,** by `caption_row`: 8 to 10 groups, no drive in two groups, largest first. It is the form of the captions, and the form for which D74 found few false winners without a signal.
- **What "to know" means in the main line.** A row knows a pair or it does not. If it knows the pair, all its failing drives with the object name their type. D74 planted its leads so, and the drives of one pair show the same road and object. D69 found that this is the harder case for a test. Drives of types that do not count name their type too, as in D67.
- **Order of the random draws,** so that a second program can repeat it: `rng.random(number of pairs of all 17 types with a failing drive with the object)`, pairs in the order in which their first such drive stands in the pool's list, and a pair is known if its number is below the link. Then, in the order of the drives, one `rng.random()` for each failing drive that names no type. This function takes the place of D67's `shared_names` while `caption_row` runs.

### How a lead of 0.05 is planted

The first row's link is raised until its **mean** score is 0.05 above the second row's. For every cell of the grid, 400 extra pools are drawn. In each, one row is scored at links 0, 10%, ... 100%, all eleven from the same random stream. The mean score between two of these links is read off a straight line, and it is never allowed to fall as the link grows (`numpy.maximum.accumulate`), as D70 did. The link is where this line reaches the second row's mean plus 0.05. Only scores are looked at here, never an interval or a share.

- The second row's mean is read off the same line, at its own link.
- If a link of 100% does not reach the goal, the cell says `not reachable` and counts as not found.
- The mean lead of the 1,000 tries is printed. If it is more than 0.002 away from 0.05, the cell is marked, and a number that hangs on it is printed with that mark. For every cell the finds are also counted with the interval moved by 0.05 minus the mean lead. By a formula for bell-shaped leads, a mean lead that is off by 0.003 moves a count near the line by about 50 tries. If the moved counts give another number, the same sentence says so. No link is changed after a count is read.

## The grid

| What | Values |
|---|---|
| Failing pairs | 20, 40, 60, 80, 100, 120, 160, 200, 240, 320, 400 |
| Types and seeds (seven **designs**) | 2, 5 and 10 types, each with 1 and with 6 seeds; 5 types with 3 seeds |
| Strengths | none, weak, strong, each in part 1 and in part 2: six counts a cell |
| Tries | 1,000 new pools a cell. All six counts share a pool and its 199 matched shuffles |

Two types is UniAD's test pool. Five is what a referee asks for. Six seeds is what the test pools have. Three seeds is run with five types only, to save time.

**Not run (4 of 77 cells):** one seed with fewer than 5 pairs a type (5 types with 20 pairs, 10 types with 20 and 40), because such types do not count. Ten types with 20 pairs and six seeds, which D69 cut for time. The tables say `not run`.

### Five side lines, one change each

The answer may hang on a choice of this plan. So five choices are turned round, each at 5 types and six seeds with 40, 80, 160 and 240 pairs, 1,000 tries. They get no word. The main line's number on the same four sizes stands beside each.

| Side line | What changes |
|---|---|
| **By drive** | Every failing drive draws for itself if it names its type (D67's own way). Six drives of a pair then give six chances |
| **Same pairs** | Both rows know the same pairs. In part 2 the first row knows these and some more. Real rows may both know the easy pairs, and then their leads scatter less |
| **Nested lists** | Both rows get D67's `rival_list` without wasted places, six lists from one set of texts (the same kind of texts as in the main line): large groups and parts of them in one list. It is D74's second form. A drive that names no type names its pair with chance 0.6, as in the main line. One call of the naming function serves all six lists of a row, and each list then draws its own places and cuts |
| **One grouping** | Each row gets one list and not six (the first of the main line's six). A real tree on speeds or activations has one. H28's separate lists of behaviour are six cuts of one tree, so they agree far more than six new draws |
| **More other failures** | D69's own number of failing drives: 714, 1,071, 2,142 and 2,856 at the four sizes, where the main line has 346, 692, 1,383 and 2,075. It shows how much the answer hangs on this choice |

**If a side line's number lies on the other side of 80 pairs than the main line's, the sentence with the answer says so.**

## What is counted in every cell

1. Part 1 and part 2 at each strength, with exact 95% intervals (`scipy.stats.binomtest`, `method="exact"`), and part 1 by the looser reading.
2. **Coverage,** in all six counts: tries in which lower end <= true lead <= upper end. For two equal rows a miss is the same thing as a false winner. Printed too: which side the misses fall on.
3. The mean half width of the interval, and that number divided by 1.96 times the spread (`numpy.std`) of the 1,000 leads. Above 1 the interval is wider than the leads scatter.
4. **The matched shuffle:** tries with a yes, at 0.05 (the study's line) and at 0.025 (the line that matches one side of a 95% interval). A pool that the shuffle cannot read (D66's rule) counts as not found. In part 2 this is its power. In part 1 a yes is wrong if it is read as "the first row is better", and it is counted among the readable tries.
5. **A yardstick:** the same two parts, with the lead plus and minus 1.96 times that spread in place of the interval. It is what an honest interval would do. No real study can compute it, because it does not know the spread. It says whether a missed bar is the interval's fault or the pool's size. Its own coverage is printed as a check of the counter and should be near 95%.
6. **Luck of the groups** (part 1, tries 0 to 249 of each cell). Both rows keep their pool and their texts, and all groups are drawn a second time. Half the mean square of (first lead minus second lead) is the part of the leads' variance that comes from how the groups fall. Printed: its share of the variance of the 1,000 leads. The interval cannot see this part. It is read at 400 pairs, on the design that gives the answer or, if no size does it, on the one with the smallest margin there. If 3.24 times its square root is above 0.03 at one of the strengths, the same sentence as the answer says that more pairs alone cannot give a clean "no lead" with six groupings a row (3.24 = 1.96 + 1.28 is what 80% of tries need if leads are bell-shaped).

## How to read it, fixed now

A design **reaches** a part at a size if 800 of 1,000 tries or more succeed at that size **and at every larger size that was run**. A deciding count from 775 to 824 is marked `at the line`, because its exact interval includes 80%. How often a true rate is read as reached: 78% in 7% of cases, 79% in 23%, 80% in 52%, 81% in 80%, 82% in 95%.

### The review's rule (section 8, step 5, unchanged)

> *Decision rule:* print the smallest number that reaches 80% in both parts. If it is above 80 pairs, the bar of b and c cannot be met by any design that has a price today, and the paper says so.

**The review's number** is the smallest number of failing pairs at which one of the seven designs reaches both parts at all three strengths. It is printed with its types and seeds, and if several designs share it, with all of them. For each strength alone the same number is printed. If no size does it, the number is "more than 400", and the report adds 400 x (margin kept at 400 pairs / 0.03) squared, marked as arithmetic and not a run.

**Two numbers always stand beside it.** (1) The smallest number **with 5 or 10 types**, because the review asks for at least five (its concern 530) and the smallest of all may come from two. (2) **The yardstick's number,** by the same rule. An interval that is too wide also makes the price larger, and D74 saw that without a signal. So if a word with `above 80` comes and the yardstick needs 80 pairs or fewer, the same sentence says that the interval is the price there and not the size.

The review left four things open, and they are fixed here: the whole interval has to lie within 0.03, a study has to succeed at all three strengths, the same must hold at every larger size, and a row knows whole pairs. Each of the four makes the number larger or leaves it. So the looser reading, each strength alone and the line *by drive* stand beside it.

| First word | When |
|---|---|
| `above 80 at every strength` | the review's number is above 80 ("more than 400" is above 80 too), and so is the number of each strength alone |
| `above 80, but not at every strength` | the review's number is above 80, and for at least one strength alone 80 pairs or fewer are enough |
| `80 or fewer` | the review's number is 80 or less |

### The number that also asks for coverage

**What coverage is asked for, said beforehand: at least 930 of 1,000 tries, in each of the six counts.** The interval promises 950. An interval that keeps its promise falls below 930 in 0.2% of counts, and in 1.4% of sizes with six counts. One that holds the truth in only 91% passes a single count in 1.3% of cases. A count from 914 to 945 is marked `at the line`. Coverage above 95% is no fault here, since a wide interval already pays for it in both parts. It is read at the size itself. If a larger size fails, the same sentence says so.

**The number with coverage** is the smallest number at which one design reaches both parts at all three strengths by the rule above and has the coverage at that size. It always stands **beside** the review's number and never alone, and the review's number is never printed without it.

| Second word | When |
|---|---|
| `the interval keeps its promise there` | both numbers are the same (if several designs share the review's number, one of them has the coverage) |
| `an honest answer needs more pairs` | the number with coverage is larger |
| `no size that was run is honest` | there is a review's number, and no size has the coverage as well |
| `no size to read` | the review's number is "more than 400" |

With the third word the report gives the yardstick's number: what a clean answer would cost if the interval were repaired.

### The matched shuffle

Its number is the smallest size at which it says yes in 800 of 1,000 tries or more in part 2, at all three strengths, by the same rule for larger sizes. Also for each strength alone and for each design. It has no word. **It can only take the place of part 2.** A "no" of a shuffle does not say that there is no lead. If its yes in part 1 starts above 5% at weak or strong (exact 95% interval), the sentence with its number says how often it names a better row where there is none.

### What the pairs cost

D69's arithmetic, on D67's guessed failure rate: one failing pair costs about 4.2, 8.5 and 14.7 drives with one, three and six seeds, twins included. So 80 pairs cost about 340, 680 or 1,180 drives. The report prints drives beside each design's number, the design that is cheapest in drives, and the SU (Savio's unit of computing cost) at D70's 1.4 and 28.5 SU a drive. The first is an estimate from H29 and the second a division from UniAD's test. This is arithmetic on guesses and has no word. The review draws its line at 80 pairs, the upper end of what a referee asks for (40 to 80), and this arithmetic can put a number of drives on larger sizes too. **So the review's sentence is about the designs that are planned and priced today. It does not say that a larger one is impossible,** and the paper must not say so either.

**What real pools paid** is printed beside it. The arithmetic counts only the drives of types that end up counting. H28's pools took 11, 22 and 24 drives for each failing pair with two, three and five seeds (374, 589 and 963 drives for 33, 27 and 40 pairs), and SimLingo's test pool took 37 with six (1,185 for 32). That is 1.8 to 2.6 times the arithmetic, so every price in drives is a lower bound.

### Are the made-up pools kinder than real ones?

**If they are, the size is too small.** This is checked with printed numbers of H28 only. The part `like` runs after `check` and before the planting. It makes pools with the sizes of H28's three pools (types, pairs, failing drives, seeds: 7, 40, 315, 5; 5, 27, 188, 3; 5, 33, 127, 2) by D69's function, one copy of the roads, 1,000 tries each, and gives both rows separate lists at the three links of part 1. The two smaller pools are the two parts of the first, so these are not three results.

| Printed for H28 | Seeds 27 to 31 | Seeds 27 to 29 | Seeds 30, 31 | What D67's formula gives |
|---|---:|---:|---:|---|
| Failing pairs | 40 | 27 | 33 | the same, put in |
| Half width of the real lead with separate lists, two sets of captions (D74) | 0.0400, 0.0389 | 0.0576, 0.0515 | 0.0529, 0.0569 | `like` |
| No knowledge, whole pairs kept (D74, first set, own sizes): half width | 0.0349 | 0.0481 | 0.0462 | `like`, link 0 |
| The same: spread of the leads | 0.0129 | 0.0192 | 0.0185 | `like`, link 0 |
| Both know equally, about 0.07 above no knowledge (D74): half width and spread | 0.0555, 0.0339 | 0.0673, 0.0445 | 0.0619, 0.0445 | `like`, printed only |
| Mean lift of captions and behaviour over their shuffled types (D63) | 0.053 | 0.053 | 0.075 | `like` |
| Failing drives with the object of a counted type for each failing pair (totals of `results/h28/read-*.json` over D63's pairs) | 135/40 = 3.4 | 66/27 = 2.4 | 50/33 = 1.5 | 3.0, 2.0, 1.5 |
| Failing pairs that fail with both seeds | | | 17 of 33, 52% | 50% |
| Share of failing drives that belong to counted types | 43% | 35% | 39% | about the same, since the totals are put in |
| Spread of the scores of one row's six lists, captions (D53) | 0.0059 | | | `like`, printed only. If the made-up lists scatter more, the luck of the groups is overstated |

- **Already known, by arithmetic and not by a run.** With two seeds the made-up pairs fail together as often as real ones. With three and five seeds real failing pairs hold 23% and 14% more failing drives than made-up ones, perhaps because a type counts only if it fails often. So a real pair weighs a little more.
- **r, the width ratio.** For each pool: the mean of the two real half widths, divided by the made-up half width at the pool's real lift. That one is read off straight lines through the three points (lift, mean half width) of the three links, and beyond the last point the last one counts. r is the mean of the three ratios.
- **q, the spread ratio.** For each pool: the real spread without knowledge, divided by the made-up spread at link 0. q is the mean of the three.
- **The label `lower bound`** stands beside every number of pairs if r or q is above 1. The sentence then says "at least N", and the report adds N times the square of the larger one, marked as arithmetic and not a run. With the word `80 or fewer` this product stands in the same sentence. If neither is above 1, there is no label, and the report may say "not narrower than on H28's drives" and nothing stronger: each real half width is one draw. Where it lies among the 1,000 made-up ones is printed.
- The label changes no word and no cell. No setting of the pools is changed after `like` is read.

## Checks that must hold first

The part `check` runs before the planting and before any count, and later parts refuse to run without it. "Stop" means that nothing further runs, the cause is searched, and a dated note says what it was.

| Line | What must come back | If not |
|---|---|---|
| a | **A known D67 cell.** D67's pools and lists for 7 types, 40 pairs, six seeds, made with D67's own random numbers, go through D76's own scorer, interval, shuffle and counter. All 600 tries must give D67's stored counts (captions named, rival named, matched yes): A 23, 0, 25; B 372, 0, 26; C 37, 0, 34; D 548, 0, 30; E 572, 0, 587; F 573, 0, 563, with 0 unreadable pools and the stored mean leads to 1e-9 | stop |
| b | **A known D69 cell,** the same way: 5 types, 40 pairs, six seeds. Matched yes in 43, 620, 793 and 799 of 800 tries at links 0, 20%, 30% and 50%, and no unreadable pool | stop |
| c | On two pools of each cell of the grid and each side line, from a test stream, D76's fast scorer gives the lead and both ends of H29's `read.lead` to 1e-12 | stop |
| d | The texts: at link 0 no drive names a type, at 100% every failing drive with the object does, and at 30% the drives of a pair name it together or not at all. A row against itself has a lead of 0 and an interval of 0. Two rows that change places turn the lead and the interval round | stop |

After the counts, and before a word is read:

- The mean lead of two equal rows must lie within 4 standard errors of 0 in every cell. If one does not, a fault is searched first.
- With link 0 on both sides the matched shuffle is fair by design. If the exact 99.9% interval of its yes starts above 5% in a cell with 100 readable tries or more (D67's rule), a fault is searched first.

## Random numbers

`numpy.random.default_rng` with these lists. Line is 0 for the main line, 1 by drive, 2 same pairs, 3 nested, 4 more other failures. *One grouping* has no lists of its own, but its links are planted anew from the planting lists of line 0.

| For | List |
|---|---|
| Pool, then its matched shuffles from the same generator | [76, 1, seeds, types, pairs, try]. The side lines use the main line's pools, except line 4 |
| Lists | [76, 2, line, seeds, types, pairs, try, row]. Rows 0, 1, 2: first row with link 0, 30%, 60%. Rows 3, 4, 5: second row with the same links. Rows 6, 7, 8: first row with a planted lead over rows 3, 4, 5. In the line *same pairs* the numbers that say which pairs are known come from row 9 |
| Pools for planting | [76, 3, seeds, types, pairs, pool] |
| Lists for planting | [76, 4, line, seeds, types, pairs, pool], the same for all eleven links. *Same pairs* takes the main line's links |
| Second groups of the count "luck of the groups" | [76, 5, seeds, types, pairs, try, row], the same texts |
| `like`: pool, then lists | [76, 6, pool 0 to 2, try] and [76, 7, pool, try, row 0 to 5] |
| *More other failures* (line 4): its own pools, and those for planting | [76, 8, seeds, types, pairs, try] and [76, 9, seeds, types, pairs, pool] |
| Tests and the check's lines c and d | lists that start with 7600 |

The program runs once. If it has to run again after a repair, both outputs are reported.

## What each word changes in the paper

The main session changes the mock paper. Every sentence says "post hoc" and "on made-up pools". The places are Section 6, "What a clearer test needs", and Appendix E, after the table of D69. The words about real pools stay: "not measured" for the test pools, all locked words, and the count of looks and of checks, because D67 and D69 are not in it either.

| Result | What the paper says |
|---|---|
| `above 80 at every strength` | "A clean answer (an interval within 0.03 on both sides of 0 when there is no lead, and a lead of 0.05 found, each in 80% of tries) needs N failing pairs. No design that we have planned and priced meets this, and Fail2Drive's ten largest types hold only 65 pairs, so it needs new roads", with the arithmetic price in drives |
| `above 80, but not at every strength` | The same, with the strength named at which fewer are enough and that number. "No design" may not stand without this condition |
| `80 or fewer` | "N failing pairs are enough on made-up pools", with the product for wider real intervals in the same sentence. Then the review's bar can be met, and step 11's large order of drives has a size |
| `the interval keeps its promise there` | One clause with the lowest of the six coverage counts |
| `an honest answer needs more pairs` | Both numbers in one sentence, and the reason: at the smaller size the interval stays within 0.03 partly because it is too narrow |
| `no size that was run is honest` | "The usual interval cannot give a clean 'no lead' at any size up to 400 pairs, because it holds the true lead in only x of 1,000 tries", and the yardstick's number as the price with a repaired interval. The paper may not recommend this interval for a "no lead" at any size |
| `no size to read` | "More than 400", and the margin that 400 pairs keep |
| The matched shuffle's number | One clause beside D69's: the size at which it finds a lead of 0.05, that it cannot show "no lead", and its yes count between two equal rows |
| `lower bound` | "At least N" in every sentence with a number of pairs, with the product beside it |
| The yardstick needs 80 pairs or fewer, or the groups' luck alone breaks the bar | One clause: the interval, or the number of groupings, is the price and not only the pairs |
| `at the line`, a side line on the other side of 80, or the looser reading on the other side | Named in the same sentence |

A result against what the paper would like, for example a small price that we did not pay, is printed in the same place.

## Guesses

Written before any D76 number. They have no bearing on a word.

- *The review's:* at least 70 pairs, and at least 100 if intervals are as wide as on H28's seeds 30 and 31.
- *Arithmetic from H28's half width of 0.040 at 40 pairs,* if widths shrink with the square root of the number of pairs and the interval is honest: about 195 pairs for part 1, 71 for part 1 by the looser reading, and 52 for part 2. So the review's 70 belongs to the looser reading, and part 1 decides the price.
- *The writer's,* made for pools with D69's number of other failures: the review's number is 160 to 240. First word: `above 80 at every strength` 85%, `above 80, but not at every strength` 12%, `80 or fewer` 3%.
- Second word: `no size that was run is honest` 45%, `the interval keeps its promise there` 30%, `an honest answer needs more pairs` 20%, `no size to read` 5%. Coverage is lowest at strong, and without a link it is above 95%.
- The matched shuffle finds the lead with 40 to 80 pairs. Between two equal rows at strong it says yes in more than 5% of tries (75%).
- One seed needs no more failing pairs than six (65%), and it is the cheapest in drives (90%). The number of types matters less than the number of pairs (60%).
- Side lines: fewer pairs by drive (80%) and with the same pairs (80%). No guess for nested lists.
- *The critic's, for the repaired pools:* `above 80 at every strength` 85%. The review's number is "more than 400" (50%), else 200 to 400. Fewer pairs with more other failures (85%), more with one grouping (85%). `lower bound` 60%. *Arithmetic from D74's spreads on real drives,* for an honest interval: 40 x (0.0129 x 3.24 / 0.03) squared = 78 pairs for part 1 if nobody knows anything, and 40 x (0.0339 x 3.24 / 0.03) squared = 536 if both rows know about 0.07.

## What cannot be concluded

- **Nothing about a real pool,** its lead, or its interval. The failure rates, the links and the lists are models. D67 found that two such models with the same totals can disagree widely.
- **Not that two methods are equal.** An interval within 0.03 leaves every lead below 0.03 open.
- **Not what a new run of a method would change.** The interval holds the lists fixed, and here part of the scatter comes from new lists. That is one reason why it can be too narrow.
- **Not the price for rows with one list,** such as a real tree. Here each row has six lists, and their middle scatters less. The line *one grouping* shows how much that is worth on four sizes. **If that line needs more pairs, the main line's number is a lower bound for captions against a tree, with or without the label.**
- **Not the price if types differ** in how easy they are to name, or if a lead comes from one type alone. Here a lead is spread over all types.
- **Not that one seed is as safe as six.** With one seed every failing pair has one failing drive, so the matched shuffle has nothing to match.
- The smallest number is picked from seven designs and eleven sizes, so luck can make it a little too small. The table of all designs stands beside it. The true limit lies between it and the next smaller size.
- All tries of a cell share the same 2,000 draws of pairs, as in the study. The second program uses others.
- The table goes far beyond Fail2Drive, whose ten largest types without Wall hold 65 pairs (D69's report). Larger pools are made of made-up roads.

## Files, order and cost

- **Order:** this plan alone, then a critic's repairs to it (alone, with a dated list), then the program with its tests, the check, `like`, the planting, the main grid, the side lines, the second program, the report. Results are committed apart from docs.
- **Files:** `results/h21/d76-price-of-a-clean-answer/run.py`, `results.json`, `second.py`, `second.json`, `report.md`, and `tests/test_d76_price_of_a_clean_answer.py`.
- **Parts.** One part is 250 tries of one cell. Each writes one file to a temporary folder outside the repository, first under another name and then renamed, with the program's SHA-256. A part whose file is there is skipped, so a stopped run goes on where it was. A part prints that it is done and no count. The counts are first read by `write`, when all parts are there.
- **The tests:** both parts and the looser reading at their edges; coverage and the side of the misses on intervals made by hand; the limits 774, 775, 800, 824, 825, 929 and 930; "every larger size" with a gap in the middle; the review's number and the one with coverage on a made-up table, with every first and second word; planting on a score curve made by hand and one that does not reach 0.05; both kinds of knowing; that no data file is opened but the manifest and the stored totals of D67 and D69; and that later parts refuse to run without the check.
- **The second program** is written by another agent from this plan alone, with its own scorer, lists and random numbers (lists that start with 7676, pair draws with seed 1). It counts the three pools of `like`, the cells on which the two numbers and the matched shuffle's number hang, the next smaller size of each, and the best design at 80 pairs, with 1,000 tries. Fisher's exact test below p = 0.001 starts a search for the cause. The words are the first program's. If the second program's counts would give another word, the same sentence says so. No tries are pooled, and none are added after a look.
- **Cost:** 0 SU, no paid call, no download, no GPU. Two processes with `OMP_NUM_THREADS=1`. **Measured** in a timing sketch, one process, 3 tries a cell: one try of each of the 73 cells takes 5.2 s in all and one planting pool of each 2.6 s, so 1,000 tries and 400 pools take about 44 and 9 minutes on two processes. Side lines: about 14 minutes (one part measured, the planting of nested lists estimated). The check: about 2 minutes (guess). The repaired pools hold 66,477 failing drives over the grid and not 125,839. In a sketch of the critic, which printed seconds only, a try of every cell took 4.0 s with them and 5.8 s before. So the grid and its planting should take about 40 minutes. The two new side lines, `like` and the second groups add about 15 (guess). **Together about 70 minutes,** and about 10 more for the second program (guess).
- **If time runs short:** the program prints a forecast after the check. If all of it would take more than 90 minutes, side lines are left out in this order: nested lists, same pairs, by drive, more other failures, one grouping. A dated note says so. The tries and the main grid are not cut.

**What was seen before this plan was written.** All printed numbers of D63, D67, D69, D70, D72 and D74 that stand above. The timing sketch drew pools and lists with other random numbers and printed seconds and the number of failing drives and pairs. It printed no score, lead, interval, share or count, and it is not kept.

**Changes to this plan** are dated notes below this line. The two parts, the limits 800 and 930, the review's rule, the words, the grid, the tries and the random numbers are not changed after the first count is read.

### Repairs of a critic, 2026-12-29, 08:16 PST, before any program

No D76 number was seen. The critic read printed numbers of D53, D63, D67, D69, D72 and D74 and H28's stored totals, and timed made-up pools (seconds only). The review's rule, the words, the limits 800 and 930, the sizes, the designs and the tries are as they were.

1. **The pools did not hold as many other failures as real ones.** D69's rule fixes the failing drives by the number of roads. So only 8% to 12% of them belonged to the counted types with two types, 19% to 34% with five and 39% to 58% with ten. On H28 it is 35% to 43%. More other failures pull all scores towards 0, and I expect narrower intervals from that (by reasoning, not by a run). So pools with two or five types were probably kinder than real ones, and the smallest number would have gone to the design with the most other failures. Now it is about 40% in every cell, and D69's level is a side line.
2. **Likeness is measured with a rule fixed now,** at 27, 33 and 40 pairs, and gives the label `lower bound`. Before, one real interval at 40 pairs was compared with a pool that had 714 failing drives where the real one had 315.
3. **A word could be earned by an interval that is too wide.** The plan guarded only against one that is too narrow. The yardstick's number now always stands beside the review's.
4. **The interval and the true lead are not about the same thing.** The luck of the groups is now counted, so that a missed coverage or a price of "more than 400" is not blamed on the number of pairs alone.
5. **The true lead of 0.05 is planted with a small error** that can move a count near the line. The mark comes at 0.002 and not at 0.003, and the finds are also counted at exactly 0.05.
6. **The smallest number could come from two types,** and the review asks for at least five. The number with five types or more stands beside it.
7. **The price in drives left out the drives of all other types.** What real pools paid stands beside it.
8. **Rows with one list** are a side line, because a real tree has one.
9. **Open spots closed for a second writer:** which pairs draw a number, the names in nested lists, the margin's percentile, the spread's formula, the second row's mean in the planting, and the streams of the new parts.

### Note of the second writer, 2026-12-30, 03:46 PST, after both programs had run

No limit, word, cell, number of tries or random number is changed.

1. **The second program counted more than this plan asks for:** the whole grid and the five side lines too, 1,000 tries a cell. Its header said so before its run, because the second word is a claim about every size. The comparison that this plan asks for stands apart from the rest in the report.
2. **Fisher's test is too strict for the yardstick's counts.** They hang on the measured spread of the 1,000 leads and are no plain counts of 1,000 tries. They were compared with that error counted in.
3. **An open spot in the line *same pairs*:** the plan does not say if a row still draws its own numbers for the pairs and drops them. The first program does not draw them. The rates do not hang on it.
4. **A limit that the report has to name with the second word:** the true lead of this plan also averages over new texts and new groups, and the interval holds the lists fixed ("The interval aims at another lead"). So a low coverage is a finding about a sentence on two methods. For two given lists it was not measured.
