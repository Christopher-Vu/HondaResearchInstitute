# D71: how high can each kind of list score? (report)

**Arithmetic on printed sizes, post hoc. No list of a real method was opened or scored, and no locked word changes.** First written 2026-12-29 at 00:43 PST, corrected at 01:41 PST after a second check by another writer with a second program (last section). The plan (`docs/research/experiments/d71-list-ceilings/protocol.md`, 1a681c23) was committed before any program, and the plan of the second check (5af381a1) before the second one. This answers concern 522 of `results/h21/review-20261228-r72.md`.

**Short answer.** The rows of Table 2 can reach different highest scores, so the comparison was unequal in one more way. On SimLingo a perfect caption list can reach 0.60, and a perfect list from one tree only 0.45. On UniAD the two are close, 0.85 and 0.82. The way a row orders its groups matters more: in a made-up world with ten causes and a perfect signal, a caption list scores 0.40 on SimLingo and 0.15 on UniAD. **None of this is a win for any row, none of it says which row has the better signal, and no score may be divided by one of these numbers.**

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. Only the first ten different groups count. A **place** is a position in that list.
- A **type** is a scenario type that the score counts. The **other drives** are failing drives of no such type.
- The **score** of a type is the best overlap with any of the first k groups, averaged over k from 1 to 10. A row's score is the mean over types. A type that is matched exactly at place 1 scores 1.0, at place 2 it scores 0.9, and at place 10 it scores 0.1.
- A **perfect signal** knows the type of every drive. The **ceiling** is the highest score of any list that obeys the row's shape and order rule.
- The **made-up world** has ten causes: the types, and the other drives cut into equal parts. The signal is perfect for all ten, and then each row's own steps make the list. Its score is the plan's "softer number".
- A list is **separate** if no drive is in two groups, and **nested** if it comes from one tree that is cut several times.

## The ceilings, by kind of list

| Kind of list (rows of Table 2) | Order rule | SimLingo, 7 types, 357 failing drives | TF++, 6 types, 230 failing drives | UniAD, 2 types, 837 failing drives |
|---|---|---|---|---|
| Separate, at most 10 groups, all drives placed (captions) | Largest first | 0.600 | 0.65 to 0.72 | 0.850 |
| Nested, one tree cut into 2, 3, 5, 6 ... (`query-mean`, `img-mean`, B3-behaviour) | Cut order, largest first in a cut | 0.448 | 0.49 to 0.58 | 0.820 |
| Two trees in turn, near copies skipped (m23, m40) | Both trees' orders | 0.626 to 0.675 | 0.65 to 0.68 (found) | 0.852 to 0.856 |
| One group for each kind of rule break, may overlap (B3-infraction) | Largest first | 0.616 to 0.700 | 0.65 to 0.72 (found) | 0.852 to 0.854 |
| May overlap, drives may stay out (B7-pool) | A score for rare and strong signals, not size | 0.700 | 0.750 | 0.950 |

On SimLingo and UniAD a range means that the ceiling lies between the two numbers: the lower one is a list that was found, and no list can pass the upper one. On TF++ a range covers the sizes that the types can have, because their real sizes are not public.

## The made-up world with ten causes

| Rows | SimLingo | TF++, range over sizes | UniAD |
|---|---|---|---|
| Captions, B3-infraction | 0.400 | 0.35 to 0.65 | 0.150 |
| `query-mean`, `img-mean` | 0.299 | 0.25 to 0.40 | 0.210 |
| m23, m40 | 0.255 | 0.22 to 0.34 | 0.142 |
| B3-behaviour | 0.218 | 0.12 to 0.50 | 0.031 |
| B7-pool | 0.550 | 0.55 | 0.550 |

m03 is the recipe behind the tree rows and no row of its own. The plan names the file and line of every rule.

## Do not divide a score by these numbers

The printed scores are left out of both tables on purpose. **The captions' printed 0.077 on UniAD is about half of 0.150, and this does not mean that captions reached half of what they could.** The reasons:

1. **0.150 is no limit.** It is one made-up world. Another caption list that obeys every rule scores 0.850 on the same pool.
2. **A ceiling is no goal for a method.** A list reaches it only if it keeps the counted types apart and throws all other failures together. No row is told which types are counted. Even groups made from the benchmark's own labels (B2) score only 0.312 on SimLingo (`docs/research/comparison-table.md`), where the ceilings run from 0.45 to 0.70.
3. **Zero is not the bottom.** Random groups score 0.031 on UniAD and 0.063 on SimLingo (`results/h21/chance-floor/report.md`), and that level depends on the shape of a list too (D67).
4. **The numbers depend on the pool.** They change with the number and the sizes of its types. So a share on UniAD cannot be set beside a share on SimLingo.

`results/h21/chance-floor/report.md` (section A) prints each SimLingo score as a share of the way from the random floor to B2's 0.312. That uses a score that a real row got. The ceilings here must not be put in its place.

**How to print it in the paper.** One note under Table 2, by kind of list, and no column beside the scores. For example: "With a perfect signal, at most ten separate groups shown largest first can reach 0.60 on SimLingo and 0.85 on UniAD, and groups from one tree 0.45 and 0.82. These are limits of the list shapes. They say nothing about a signal, and a score must not be read as a share of them."

## The decision words, as fixed in the plan

`far apart` means a difference of more than 0.10.

| | SimLingo, all eight rows | without B7-pool | UniAD, all eight rows | without B7-pool |
|---|---|---|---|---|
| Ceilings | far apart (0.25) | far apart (0.18) | far apart (0.13) | close (0.03) |
| Made-up world | far apart (0.33) | far apart (0.18) | far apart (0.52) | far apart (0.18) |

Where a ceiling is only known between two numbers, the word is the same at both ends. **Two words without B7-pool rest on how a rule is read.** If captions may leave drives out, UniAD's `close` becomes `far apart` (0.95 against 0.82). If merges of a tree may cost exactly the same, SimLingo's difference is only known to be about 0.08 to 0.15. The next two sections say why the plan's reading fits the real lists better. The words for all eight rows do not depend on it.

## Must a caption list place every drive?

| Rule | Who makes sure |
|---|---|
| A drive is in one group at most | The program. A second mention is dropped (`f2d-views-caption/agents.py:69-76`) |
| At most ten groups | The program reads only the first ten (`agents.py:67`) |
| Largest group first | The program sorts (`h25-caption-cluster/to_axes.py:37`). The prompt says nothing about order |
| Every drive is in a group | **Only the prompt** ("Use every id exactly once"). The program counts the missing drives and goes on (`agents.py:78-79`) |

**The real lists did place almost every drive.** `f2d-views-caption/protocol.md` prints it: on SimLingo one of six runs left out 1 of 357 drives (line 103), on TF++ none of six runs left out any of 230 (line 154), and in UniAD's interim read none of the four runs that are listed left out any of 552 (line 125). For UniAD's final read the number is not printed. The largest number found is 15 of 315, in one run of H28's second round (`results/h28/report.md:76`).

**A few missing drives do not move the ceiling.** With up to 19 drives left out on SimLingo and up to 668 on UniAD, no separate list in size order passes 0.600 and 0.850, even if it splits types. If types stay whole, the first gain comes with 97 of 357 and 695 of 837 drives left out. Only a list that leaves out all other drives reaches 0.70 and 0.95. So 0.600 and 0.850 are the right ceilings for the lists that captions gave.

## What the numbers show

1. **Captions can put a small type early, by the letter of the rule.** The prompt asks for *at most* ten groups. A list of three groups, "810 other drives, then 16, then 11", is separate, covers every drive and goes by size. It scores (0.9 + 0.8) / 2 = 0.85.
2. **But only by throwing the other drives together.** Each other cause that is larger than the types pushes them one place back. On UniAD the caption score falls by 0.10 for each one: 0.85, 0.75, 0.65 and so on, down to 0.15 with eight. The real caption runs used 9 or 10 groups (`f2d-views-caption/protocol.md:101-104` and `:154`; on UniAD 59 groups in six runs, `comparison-table.md:21-22`). How large their groups were on UniAD is not printed, so 0.15 is no estimate of a real list.
3. **One tree has the lowest ceiling where there are many types.** Its first group holds at least half of all failing drives, and each cut adds only two to four new groups. With seven types the ten places run out. With two types they do not.
4. **For a tree, where a small type appears is luck.** The recipe stretches every feature direction to the same width. If the ten causes are perfectly known, every merge of two causes then costs exactly the same, so something small decides which one comes first. On UniAD 1,000 trees with tiny noise gave 0.05 to 0.53 (middle 95%), with mean 0.21. The lowest and highest scores that a search found for any tree of these ten causes are 0.03 and 0.82 there, and 0.18 and 0.44 on SimLingo. If the merges are drawn at random, UniAD's mean is 0.18. If the equal costs stay equal, the recipe shows one group with all drives until it cuts into ten groups, and UniAD's score is 0.065.
5. **B3-behaviour's 0.031 on UniAD follows from a small detail.** Without the extra scaling step, merges of small causes are slightly cheaper (49.2 for the first merge of two causes, 51.2 for the last). So the two small types are merged first and split last. In a slightly different world the order could turn round.

## Read against the study

- **SimLingo and TF++:** in the made-up world a caption list gains from its shape. It scores 0.40 against 0.30 for one tree on SimLingo (0.29 to 0.33 by the other ways to break ties). On TF++ it is ahead on all 224 mixes of sizes that the two programs tried, by 0.01 to 0.25. The printed caption lead over the tree rows points the same way. So a part of such a lead can come from shape, and it cannot be read as a better signal by itself. How large that part is in the real lists cannot be told from these numbers.
- **UniAD:** the direction is open. Captions score 0.15, and one tree 0.21, 0.18 or 0.065, depending on how equal merges are ordered. B3-behaviour scores 0.03. None of these numbers measures what shape did in the real lists.
- The words of Finding 1, H27, H28 and H29 stay. The locked rule compares lists as they are, and it says nothing about signals alone.

## Do the ceilings explain D67's chance levels? No

D67 dealt made-up lists without any link to the types and found that a separate and a nested list have different chance levels. The plan said `explains` only if the difference in ceilings has the same sign as D67's mean lead in all nine pool shapes, with a rank correlation of at least 0.8. The signs agree in 3 of 9 (both programs), and the rank correlation is -0.3: **`does not explain`**.

| Types, failing pairs, failing drives | Ceiling, separate minus nested | D67's mean lead without a link (column A) |
|---|---:|---:|
| 7, 40, 357 | +0.156 | +0.0007 |
| 7, 80, 714 | +0.152 | -0.0022 |
| 7, 160, 1,428 | +0.153 | -0.0044 |
| 7, 320, 2,856 | +0.154 | -0.0059 |
| 2, 10, 357 | +0.031 | +0.0026 |
| 2, 20, 714 | +0.030 | -0.0007 |
| 2, 40, 1,428 | +0.029 | -0.0023 |
| 2, 80, 2,856 | +0.030 | -0.0040 |
| 2, 10, 837 | +0.029 | +0.0035 |

The ceilings hardly move while a pool grows eightfold, and D67's chance lead changes its sign. So ceiling and chance level are two separate ways in which shapes differ. D67's own reason, lucky matches of many small groups in a small pool, is neither confirmed nor refuted here.

## What a fair comparison would need

1. **The same list rules for every row:** the same number of groups, the same order rule, and the same rule on whether a drive may stay out or be in two groups. The simplest way is one common last step. For example, every signal could be turned into distances between drives, and one program could make ten separate groups from them.
2. **An order rule that does not punish small types,** or a score without places. "Largest first" puts a rare failure last by design.
3. **For lists that already exist:** print each row's score beside the score of random groups of the same sizes, as D54 to D57 do for H28, the dev rows and H27. That shows the difference, but it does not remove it.

None of this was run here.

## What was guessed and what came out

| Guess | Outcome |
|---|---|
| Main session: a separate list can reach about 0.15 on UniAD "even with a perfect signal" | Wrong as a ceiling, which is 0.85. The 0.15 is the made-up world's score |
| Main session: a nested list about 0.80 | 0.82 as a ceiling, by keeping the two types together first (810, 27, 16, 11) |
| So nested lists have the better limit on UniAD | The other way round, by 0.03. The guess set one shape's made-up world against the other's ceiling |
| Plan: SimLingo nested 0.45 to 0.55 | 0.448, just outside |
| Plan: SimLingo separate 0.60, two trees about 0.60, B7-pool 0.70 | 0.600, 0.626 or more, 0.700 |
| Plan: ceilings `far apart`, and without B7-pool `close` on UniAD only | Right |
| Plan: made-up world for one tree on UniAD below 0.30, words `far apart`, D67 `does not explain` | Right |
| Second check: exact ceilings agree | Right on SimLingo and UniAD. TF++'s caption range was wrong |
| Second check: captions gain only when most other drives stay out | Right on UniAD (695 of 810). On SimLingo 97 of 222 are enough |
| Second check: one tree with equal costs about 0.5 on SimLingo, the log's limit on UniAD 0.853 to 0.860 | 0.547 and 0.854 |

## Which sizes were used, and are they public?

| Size | Public file |
|---|---|
| SimLingo: 357 of 1,185 drives fail, types 46, 24, 22, 17, 13, 7, 6 | `results/h21/rescore-final/simlingo/score.json` |
| UniAD: 837 of 1,198, types 16 and 11 | `docs/research/comparison-table.md:5-8` |
| TF++: 230 of 1,071 | `docs/research/comparison-table.md:64-65` |
| TF++, upper limits 23, 15 and 10 for three types | `docs/JOURNAL.md`, 2026-11-10 |
| TF++, upper limits 60, 30 and 30 for the other three | the number of drives of each type in `configs/rollout/f2d-test-simlingo.manifest.json` |

TF++'s own sizes on the 230 drives are in no public file (`results/h21/review-20261228-r70.md:83` says the same), so they are not guessed. H29 is left out, because its sizes by type are not public.

## How sure is this?

- **Captions on SimLingo and UniAD: proven for every list,** split types included. The second program gives a limit that no separate list can pass, and a list reaches it.
- **One tree on SimLingo and UniAD:** two programs agree to 1e-9. On 15 small pools the first equals a full search over counts, and on 5 more it equals every order of merging 6 or 7 drives, cut by the recipe's own code. On the real sizes a tree that splits a type was searched for and never did better, but this is no proof.
- **The tree ceilings assume that no two merges cost exactly the same.** In recordings this hardly happens near the top of a tree. If it may happen, a cut can skip a step, and one tree can reach 0.547 on SimLingo. UniAD stays at 0.820. The lead of captions' ceiling on SimLingo is then 0.05 and not 0.15.
- **m23, m40 and B3-infraction** are known only between two numbers, except for the narrow UniAD ranges. The search for two trees finds the best pair on 3 pools of 5 drives, where every pair was tried.
- **B7-pool's ceiling** assumes that some learned direction switches on for exactly one type. Whether its dictionary holds such directions was not looked at.
- **TF++ is a range.** It covers 200 mixes of sizes between 1 and the limits (24 mixes for m23 and m40), so its ends are what was found. The caption numbers there assume that types stay whole. All rows but the captions built their groups from more failing drives than the 230, and that number is not printed, so for them this is an approximation.
- **The made-up world is one world.** Ten equal causes are a choice, and no real pool looks like that. Drives that did not fail got no cause, which the plan did not spell out. The recipe's 32 directions were cut to ten, one for each cause, so noisy directions are not covered. With noise ten times larger (200 runs) the means move by at most 0.014.
- **After the plan** the first program changed once: its first run (the ceilings alone) used a slightly worse list for the infraction log and a shorter search for m23 and m40 (0.620 on SimLingo, now 0.626). No word depends on it.

## What the second check changed

1. **TF++'s caption ceiling was wrong:** 0.65 to 0.67, now 0.65 to 0.72. The first program kept all other drives in one part there. That fails when they are few. With types of 60, 30, 30, 23, 15 and 10, the list 60, 30, 30, 23, 15, then the 10 with 5 other drives, then four groups of other drives scores 0.722. B3-infraction's range on TF++ rises with it. SimLingo, UniAD and D67's pools have many more other drives, and their numbers stay.
2. **The log's limit on UniAD (0.882) was argued for ten groups.** The simulator logs 12 kinds of rule break, so there can be 13 groups. The new limit holds for 13 and is lower, 0.854 (`second.json`). `results.json` keeps the first program's simpler argument, which gives 0.892 for 13 groups.
3. **The caption rule** now says who makes sure of what, and how many drives the real lists left out.
4. **The printed scores left the tables,** where each cell read like a fraction, and the warning now stands right below them.
5. **"On UniAD the shape would favour `query-mean` and `img-mean`"** was too strong. It depends on how equal merges are ordered.

## Run it again

```bash
export OMP_NUM_THREADS=1 PYTHONPATH=src
for part in ceilings tfpp-separate split softer d67 tfpp read; do python results/h21/d71-list-ceilings/run.py $part; done
for part in small small-trees separate tree equal infraction softer tfpp tfpp-softer d67; do python results/h21/d71-list-ceilings/second.py $part; done
python -m pytest -q tests/test_d71_list_ceilings.py tests/test_d71_second.py
```

A laptop, 0 SU, no paid call. On a busy laptop `tfpp-separate` took three minutes with two processes, and most other parts one or two with one. Numbers: `results.json` and `second.json`.
