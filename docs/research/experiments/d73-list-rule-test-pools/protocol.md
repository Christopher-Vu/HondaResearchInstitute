# D73: does the captions' lead on the three test pools stay when both lists are built by one rule? (one command for Chris)

**Post hoc for the test pools.** Written 2026-12-29 at 03:46 PST and committed alone, before any D73 program. The scores and leads of the three pools are known, and D72 has read the same question on H28's drives. So nothing here is a test, and **no pre-registered word changes**: Finding 1's stay, and so do H27's, H28's and H29's.
None of the numbers that this plan asks for has been read on a test pool. The plan covers a part of concern 505 of `results/h21/review-20261228-r72.md` ("signal, picture window, grouping method and list shape change together").

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **type** is a failure type that counts on a pool (its primary units). **D66** is the package of five checks of Finding 1 on the same pools (`docs/research/experiments/d66-test-pool-checks/protocol.md`), and D73 copies its form.
- A **row** is one method's ranked **list** of **groups** of failing drives. Only the first ten different groups count. The **caption row** has six **runs**: a language model sorted the same descriptions six times. **Behaviour** is B3-behaviour, which groups speeds and rule breaks.
- A list is **separate** if no drive is in two groups. The captions' lists are separate, at most ten groups, largest first. A list is **nested** if it comes from one tree of groups that is cut into 2, 3, 5, 6 and more parts. Behaviour's list is nested.
- The **score** is the locked one: for one type and each k from 1 to 10, take the best overlap of the type's failing drives with any of the first k groups. Average the ten values, then average over types.
- A **lead** is the captions' score minus behaviour's. Its **interval** comes from 2,000 draws of the pairs with the lists kept as they are (the locked one, seed 0). It **lies above 0** if its lower end, not rounded, is above 0 (above 0.000000000001 in the program, so that rounding noise does not count).
- **Way 1:** behaviour gets the captions' kind of list, and the captions stay as they are. **Way 2:** the captions get behaviour's kind of list, and behaviour stays as it is.
- **L0** is the printed lead, **L1** the lead that is left in one way, and **C** = L0 - L1 is what the new list moves.
- To **deal** is to hand the failing pairs out to the types again at random. In the **matched** deal only pairs with equally many failing drives trade places, and all drives of a pair stay together.

## Question

Finding 1 says that captions rank above behaviour on three test pools. The two rows build their lists by different rules. Does each lead still lie above 0 when both rows have one kind of list, whichever of the two is changed?

**Was this answered before? No.** D72 asked it on H28's SimLingo drives (`results/h21/d72-one-grouping-rule/report.md`). On seeds 30 and 31, the only part with a lead to read, the lead of +0.056 became +0.031 [-0.025, 0.081] in way 1 and -0.008 [-0.044, 0.030] in way 2, and with the second descriptions +0.046 became +0.023 [-0.039, 0.075] and +0.006 [-0.033, 0.045].
D71 showed on a made-up pool that one perfect signal scores 0.40 by the captions' rules and 0.22 by behaviour's. The paper says that nobody has measured how much of a real lead comes from this.

**Both ways count the same here.** D72 planned words for way 1 only, and its second reader added them for way 2 after the numbers were known. D72 did not settle which way is fairer. A separate list cannot hold a group and its parts at once. A nested list spends places on unions of groups. So D73 gives one joint word that needs both ways, and no text may name only the way that suits it.

## What the stored files allow (read in committed scripts only, nothing opened)

`TFPP` is Chris's `hri-tfpp` clone, `DEV` his `hri-dev` clone, and `$U` is `results/savio/f2d-views/uniad-test-final-20261122-1744`. Manifest, outcomes, routes to keep, caption groups and behaviour's list are D66's files. D73 needs three more for each pool:

| | SimLingo | TF++ | UniAD, final read |
|---|---|---|---|
| Speeds and rule breaks of every drive (way 1) | `TFPP/results/savio/f2d-dev/simlingo/sprint/a3/cache-fullspeed.npz`, or else `TFPP/results/savio/f2d-dev/round2/simlingo/cache-w50.npz` | `TFPP/results/savio/f2d-heldout/tfpp/cache-w50.npz` | `DEV/$U/cache-w50.npz` |
| Named by | `f2d-dev-simlingo/heldout.sh:14`, `round2.sh:12` | `heldout.sh:27` | `f2d-unpooled/uniad_read.sh:80` |
| Descriptions, with each run's groups (way 2) | `TFPP/results/savio/f2d-views/caption-c/groups.json` | `TFPP/results/savio/f2d-views/caption-d/groups.json` | `DEV/$U/caption/groups.json` |
| Which drive a description belongs to | `TFPP/results/savio/f2d-views/caption-mapping-simlingo.json` | `TFPP/results/savio/f2d-views/caption-mapping-tfpp.json` | `DEV/$U/caption-mapping.json` |
| Named by | `f2d-views-caption/score_simlingo.sh` | `score_tfpp.sh` | `f2d-unpooled/uniad_caption.sh` |

- **Way 1 is possible on all three pools.** `b3_behaviour.py` made each stored list from exactly the first file. The program reads its route ids, speeds, steps and `meta` field, and none of its activations.
- **From behaviour's stored list alone only a part of way 1 is possible.** The first ten groups always hold the whole cut into six parts, because the cuts into 2, 3 and 5 give at most eight groups and the cut into 6 adds two (checked on 400 made-up trees too). The cut into ten parts is not there. What is lost: the captions' number of groups, and with it four small groups at the end of the list. On H28's drives six groups gave nearly the same share as the main rule (41% and 51% beside 44% and 49%).
- **Way 2 is possible on all three pools,** because `groups.json` holds the descriptions beside the runs. The program opens them. It prints nothing of them.
- **Way 2 without descriptions is possible in a weaker form:** the caption groups joined at random. That needs D66's files only.
- **Assumptions, not checked:** D66's own, and that these files still exist and are the ones that were used.

## The lists

**Way 1.** For a caption run with K groups, behaviour's failing drives go into one Ward tree (D72's `cut_once`, with the features and scaling of `b3_behaviour.py`), and the tree is cut once into K groups, largest first. Every scored failing drive is in exactly one group. The rebuilt row has six lists, one for each caption run, and its score is the median over them in every draw. Where K is equal the lists are equal.

**Way 2.** Each caption run's own groups are joined step by step by their words (D72's `nested_captions` with D64's word weights over the full descriptions), and the recipe's cuts of that tree give a nested list. Whole groups are joined and none is split. Drives that a run left out stay out. Behaviour's list is the stored one.

**On TF++ behaviour's tree saw other failures than the captions.** The captions sorted the 230 failing drives whose failure repeated. Behaviour's stored tree holds all failures of the first drive, about 355 by my arithmetic (1,196 outcomes less the 841 passing drives that are kept). So there each way has two versions:

| | a. Same failures | b. As stored |
|---|---|---|
| Way 1 | The tree is grown on the 230 scored failing drives only (the scaling still uses all drives), and cut once into K | The stored tree is cut once into K. Then the drives that are not scored leave, empty groups go, and the rest is sorted by size again |
| Way 2 | Nested captions minus behaviour's own kind of list, made again from the 230 | Nested captions minus the stored list |

A way lies above 0 on TF++ only if both of its versions do. On SimLingo and UniAD the two versions are the same. For TF++ the program also prints the captions as they are minus behaviour's own kind of list made again from the 230. Step 9 of review r72 asked Chris for a number of this kind.

**Beside the main lists, for each pool.** They give no word. If one of them lies on the other side of 0 than its way, the report says so in the same sentence.
- Way 1 without groups of one drive (D72's A3). No caption run on H28's pools holds such a group, and behaviour's trees do.
- Way 1 with equally large groups in the opposite order on both sides (D72's A4).
- Way 1 with the six groups that the stored list holds.
- Way 2 with the caption groups joined at random, 300 times: the middle and the highest L1 at the point (the functions of D72's second reader).
- L0 and L1 of both ways on the order-free score, which is the best overlap with any of the ten groups. On H28's drives it did not say the same as the locked score. These are sizes, and they never reach the abstract.

**The chance ruler.** Beside every score stands its mean over 10,000 matched deals (D63's, with D66's random stream `[63, 5, 1]`, the same deals for every list). It shows what a list reaches by keeping a pair together without knowing any type. If D66 finds that the matched deal cannot be read on a pool, that pool gets none. The ruler gives no word.

## Checks before a number is printed

1. **D66's gate.** Routes, failing routes, types, both scores and the lead with its interval must equal `docs/research/comparison-table.md` to its three decimals. If one differs, nothing else about that pool is printed.
2. **The features give behaviour's stored list again,** all ten groups in order. If no file does, way 1 is read with the six groups. They cost behaviour places, so such an L1 above 0 counts as `not read`, and one that is not above 0 counts.
3. **The descriptions belong to the runs:** the groups in `groups.json`, turned into routes by the rule of `to_axes.py`, are the scored caption groups, and the described drives are the scored failing drives. If not, way 2 is `not read` and only the random joins are printed.
4. **Every new list is right:** separate, with every scored failing drive once and falling sizes, and K groups in version a. A nested caption list joins whole groups only.
5. **Nothing moves by itself:** the captions' own list in behaviour's place gives a difference of exactly 0.

## The words and their limits, fixed now

| Joint word for one pool | Rule |
|---|---|
| **`cannot tell`** | The pool has fewer than 4 types, or a way is `not read` |
| **`above 0 both ways`** | L1's interval lies above 0 in way 1 and in way 2 |
| **`above 0 one way only`** | It does in one of the two. The word always names the way |
| **`above 0 neither way`** | It does in none |

- **UniAD gets `cannot tell`, and this is known now.** It has 2 types and at most 10 failing pairs. At that size lists with no link to the types earn a false winner in 13% to 90% of made-up tries (D67), and the matched deal mostly cannot be read (D69). The study's locked limit is 2 types, so this one is stricter. It holds back a good word and a bad one alike, and **UniAD's numbers are printed and go into the paper all the same.**
- **A size word for each way, from D72's rule and its function:** `most of the lead goes` if C is at least half of L0, C's interval lies above 0 and L1's does not. The other words of that rule, and its clauses for "more than half is not shown for other pairs", stay as they are. The paper may say that a lead hangs on the list rule only where this word says `goes`.
- **What the joint words do not say.** `above 0 both ways` does not say that the lead is as large as before, or that captions are the better signal. `neither way` does not show that no lead is there.
- **Support needs D66 too.** `above 0 both ways` counts as support for Finding 1 only on a pool where D66's first check says `above dealt units`.
- **Close to the line.** If the lower end of an L1 that decides a word lies within 0.003 of 0, ten other random streams (seeds 1 to 10) run too, and the output says how many give the same joint word. The word stays seed 0's.

**How likely is each word? Known before the run.** If the intervals keep their width, a lead stays above 0 only if C is smaller than L0's lower end: about 0.006 on SimLingo, 0.033 on TF++ and 0.010 on UniAD. On H28's pools behaviour's list gained about 0.025 in way 1, and the captions' list lost 0.037 to 0.065 in way 2. So the good word is nearly out of reach on SimLingo, and on TF++ way 2 is the hard one.
**This plan is more likely to take support from Finding 1 than to give any.** It is still worth one command, because the paper says in two places (its appendix and its Limitations) that the size is not measured.

## What each word changes in the paper

The paper is `docs/mock-paper/neurips/main.tex`. "Pools with a word" are SimLingo and TF++.

| Sentence today | `above 0 both ways` | `one way only` or `neither way` |
|---|---|---|
| Abstract: "only the descriptions rank above behaviour on all three" | No change, and no word of support is added | A sentence follows it: "Post hoc, with both lists built by one rule the lead is not above 0 on ...", with "in one of two ways" or "in either way" |
| Introduction, Finding 1: "We do not count this as a win: ..." | No change | One more reason in that sentence, with the pool's name |
| Figure 1's caption: "Only the caption row (top) lies above 0 in all four panels" | No change | "with each row's list built by its own rule" is added |
| Section 4.1, first paragraph, the three leads | "On ... it stays above 0 whichever row's list is built again (post hoc)" | Both numbers of that pool follow its lead, and the text names the way that fails |
| Section 4.1: "So of these five pools only SimLingo's test pool shows a lead over a rival that beats its floor. Even there a part of it can come from the list rules" | If the pool is SimLingo: "but it stays above 0 when both rows have one kind of list" | If the pool is SimLingo: "and it is not above 0 when both rows have one kind of list (in one of two ways, or in either). So on none of the five pools does such a lead stand both ways". D66's word on TF++'s rival is applied first |
| Section 4.1: "captions score higher than behaviour on Fail2Drive's visible types" | No change | "captions with their list rule score higher than behaviour with its own" |
| Section 4.1 and Section 3 on TF++, whose captions "saw only failures that repeat" | No change | If only version a fails: "and it is not above 0 when behaviour's list is made from the same failures" |
| Appendix, "How much of any real lead comes from this is not measured", and Limitations, "how much of it comes from the rules is not measured" | Both become the measured C of each way for the three pools, beside D72's | The same, with any word |
| Discussion, Limits: "63 reported" post hoc checks | One more for D73, beside what D66 adds | The same |

- **UniAD, with `cannot tell`.** Both numbers stand in the appendix. If one of them does not lie above 0, they also stand beside +0.048 in Section 4.1, the Discussion's "On the blind model captions rank above behaviour" says so, and the abstract's "on UniAD by +0.048" gets "with each list built by its own rule".
- **SimLingo or TF++ with `cannot tell`,** because a way was not read: if the other way does not lie above 0, the sentences change as for `one way only`. If it does, nothing changes but the appendix.
- **If a lead fails in one way, the paper says which way fails, and gives the other number in the same sentence.** It does not say that one way is the fairer one.
- The heading "captions pass the rule against behaviour, but no win is shown" stays in every case, and so does the advice to start from the infraction log. No word here lets the paper say that captions carry the better signal, because a language model still sorts them and a tree sorts behaviour.

## How the looks are counted

- For each pool D73 is **one** post hoc look with two ways, after its outcomes, its scores and its lead were read and after D72 was read. D66 is another look. The ledger of looks covers H28's drives only, so the report names every earlier committed read of these three leads.
- **No correction is made.** The good word needs two intervals to pass (four on TF++), so more looks make it harder and not easier. The bad words get easier: a true lead can miss one of them by bad luck. The made-up pools below say how often.
- D66's checks 3 to 5 and D73's two ways cut the same three leads. They are not separate results. The three pools share their 100 pairs, so they are not three independent results either.
- These leads were printed because they lie above 0, and a lead that is picked in that way is likely too large. That leans towards the good word.
- Every pool, both ways and every number beside them go into the report, whatever they say. If the program runs again after a repair, the report gives both outputs.

## What is printed, and what is not

**Printed for each pool:** the line of the table; the smallest and largest number of groups in a caption run; every score with its chance level; L0, L1 and C with intervals; the size words; the numbers beside the main lists; the joint word; and which check failed. **Not printed:** a route, a description or a word of one, a group's name or size, a type, a number for one type, how many drives a run left out. The program writes no file. A crash prints the kind of error and nothing of its message.

**What could a reader work out on UniAD?** It has two types, so a total is the mean of two numbers. One total does not give the two parts. The table already prints such totals for eight rows, and scores by type for four of them, so a new total tells about as much as those do. Two numbers of D72 could tell more, and they are left out on every pool:
- The share of draws in which a group of one drive matches a type by luck. It depends on how many pairs each type fails on.
- Any count of deals at or above a lead. D66 handles that share with its own rule. A mean over deals needs the private lists to be turned back into anything, so it may stand.

**No new look at H28's or H29's pools.** H29's drives stay closed. The program runs on H28's pools only inside its test, which compares with D72's stored numbers and prints none.

## Tried on made-up pools before Chris is asked

The program's own functions run on made-up pools that D67's `made_up_pool` draws from the test manifest: SimLingo's size (7 types, 32 failing pairs behind them, 357 failing drives), TF++'s (6, 24, 230; the 24 is a guess, because the number is not public) and UniAD's (2, 10, 837). There are 400 pools for each size and each line below. Each row gives every failing drive a name: its type with chance p, else its pair with chance 0.6, else a name that no other drive has. Drives with one name lie close together, with noise, in a space of nine numbers.
Both rows grow the recipe's tree on their own points. Behaviour cuts it as `b3_behaviour.py` does. The captions cut it once into 8 to 10 groups, six times with new noise, and their made-up descriptions hold words of the name and common words.

| World | Link p: captions, behaviour | The right answer | A false word |
|---|---|---|---|
| A. Only the list rule differs | 0 and 0; 0.3 and 0.3; 0.6 and 0.6 | No lead when the lists are alike | `above 0 both ways` |
| B. Captions really know more | 0.3 and 0; 0.6 and 0 | A lead when the lists are alike | `above 0 neither way`; `one way only` is counted beside it |

Counted for all pools, and again for the pools whose L0 lies above 0, because the real ones were picked like that. The mean L1 of each way stands beside the counts.

- **World A:** if more than 5% of the picked pools of SimLingo's or TF++'s size get `both ways` in any line, that word always carries the rate ("made-up lists with equal signals earn this in ...% of tries"). If it is more than 20%, a pool of that size gets `cannot tell` in place of this word.
- **World B:** if more than 20% of the picked pools get `neither way`, that word carries its rate in the same way. It is never held back.
- UniAD's size is counted too. No rate there gives UniAD a word.
- Nothing else in this plan changes after these counts. If they show a fault in the program, it is repaired, they run again, and the report says so.

## Checks on the program

1. On H28's three pools and both sets of descriptions it must give D72's stored numbers again to within 0.000000001, on both scores: L0, L1 and C of way 1 with its alternatives, L1 and C of way 2, and the chance levels with pairs kept.
2. On made-up files with marked route names, group names, types and description words: no mark in the output. A missing file, a file of another shape, features that do not give the stored list, descriptions of other runs and a wrong lead each give a message that names the file, the check or the pool only.
3. On a made-up pool with a keep list the two versions of each way differ, and without one they are equal.
4. D66's part of the output is D66's own output, character for character.

A second reader checks this plan and the program before Chris is asked.

## Files, command and cost

`results/h21/d73-list-rule-test-pools/run.py`, `trial.py` with its counts, and `tests/test_d73_list_rule_test_pools.py`. It reuses D66's list of files, its reader and its gate, D72's lists and word rule, the random joins of D72's second program, D64's word weights and D63's deals, all imported. These programs load in a copy of the repository that holds none of the private data (checked today).

**One command runs D66 and D73.** D73's program first calls D66's `main`, unchanged, so D66's text comes first and is the same as from D66's own command. Then it prints D73's part. D66's plan and program are not touched. If Chris has already run D66, he gets the same D66 text again, and that is a check. If D73's part fails, D66's text is already on the screen.
**One difference must be told to Chris:** D66 never opens descriptions, and D73's part does. If he does not want that, D66's own command still stands.

From the root of any clone of this repository that has this file, with Python 3.10 or later, numpy, scipy, scikit-learn and PyYAML, and no graphics card:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d73-list-rule-test-pools/run.py $S/hri-tfpp $S/hri-dev
```

It also runs as D66's job with this program's name in place of D66's, with the same limit of 30 minutes. The output (totals only) becomes public only if Chris agrees.

**Time, an estimate:** D66's part takes about 20 seconds for the three pools on a laptop. For D73 I timed made-up pools of the three sizes: 18 lists take 0.05 seconds for 2,000 draws and 0.2 to 0.3 seconds for 10,000 deals. So D73 should add less than a minute. Neither has run on Savio. The made-up pools cost laptop time only (a guess: 30 minutes, in steps of about two). There is no model call and no download.

## Left out

- **The other rows** (the infraction log, the activation rows). Finding 1 compares captions with behaviour. Step 9 of review r72 also asks for the interval of captions minus the log on UniAD. This reader could give it, but it is another question and needs its own line in a plan.
- **The second kind of chance** of D72 (drives shuffled one by one), because it breaks pairs up.
- **The pooled lead,** as in D66: the pairs are shared between models.
- **More ways to join or to cut.** On H28's drives five ways to join the captions gave one word on the locked score, and other numbers of groups moved the word of one set of descriptions. The six groups and the random joins stand for them here.
- **A retuned tree or a new sorting by a language model.** The first would be fitted to pools whose answers are known, and the second needs a paid model.

## Guesses (mine, none is a result)

1. All files are there and all checks pass on the three pools: 65%.
2. Behaviour scores higher in way 1 on SimLingo and TF++, by 0.01 to 0.03.
3. The captions lose more in way 2 than behaviour gains in way 1, on both pools: 75%.
4. SimLingo: `neither way` 60%, `one way only` 30%, `both ways` 10%.
5. TF++: `one way only` 45%, `neither way` 30%, `both ways` 25%.
6. On UniAD at least one of the two L1 does not lie above 0: 75%.
7. World A gives `both ways` in fewer than 5% of the picked pools at SimLingo's size: 70%.
