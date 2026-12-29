# D71: how high can each kind of list score? (report)

**Arithmetic on printed sizes, post hoc. No list of a real method was opened or scored, and no locked word changes.** Written 2026-12-29 at 00:45 PST. The plan (`docs/research/experiments/d71-list-ceilings/protocol.md`, 1a681c23) was committed before any program. It answers concern 522 of `results/h21/review-20261228-r72.md`.

**Short answer.** The rows of Table 2 can reach different highest scores, so the comparison was unequal in one more way. On SimLingo a perfect caption list can reach 0.60, and a perfect list from one tree only 0.45. On UniAD the two are close, 0.85 and 0.82. The largest differences come from something else: how a row orders its groups when the pool holds many other causes. With the same perfect signal, a caption list would score 0.15 on UniAD, and the rows range from 0.03 to 0.55. **None of this is a win for any row, and none of it says which row has the better signal.**

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. Only the first ten different groups count. A **place** is a position in that list.
- A **type** is a scenario type that the score counts. The **other drives** are failing drives of no such type.
- The **score** of a type is the best overlap with any of the first k groups, averaged over k from 1 to 10. A row's score is the mean over types. A type that is matched exactly at place 1 scores 1.0, at place 2 it scores 0.9, and at place 10 it scores 0.1.
- A **perfect signal** knows the type of every drive. The **ceiling** is the highest score of any list that obeys the row's shape and order rule.
- The **softer number** is the score in one made-up world. That world has ten causes: the types, and the other drives cut into equal parts. The signal is perfect for all ten, and then each row's own steps make the list.
- A list is **separate** if no drive is in two groups, and **nested** if it comes from one tree that is cut several times.

## The table

Each cell gives ceiling / softer number / the score that is already printed.

| Row | Shape | Order rule | SimLingo (7 types, 357 failing drives) | TF++ (6 types, 230; range over the sizes that are possible) | UniAD (2 types, 837) |
|---|---|---|---|---|---|
| Captions | Separate, at most 10 groups, all drives placed | Largest first | 0.600 / 0.400 / 0.169 | 0.65 to 0.67 / 0.35 to 0.65 / 0.169 | 0.850 / 0.150 / 0.077 |
| `query-mean` | Nested, one tree cut into 2, 3, 5, 6 ... | Cut order, largest first in a cut | 0.448 / 0.299 / 0.157 | 0.49 to 0.58 / 0.25 to 0.40 / 0.046 | 0.820 / 0.210 / 0.078 |
| `img-mean` | The same | The same | 0.448 / 0.299 / 0.121 | the same / 0.063 | 0.820 / 0.210 / 0.069 |
| m23 | Two trees in turn, near copies skipped | Both trees' orders | at least 0.626, at most 0.675 / 0.255 / 0.150 | 0.65 to 0.68 (found) / 0.24 to 0.34 / 0.062 | at least 0.852, at most 0.856 / 0.142 / 0.020 |
| m40 | The same | The same | the same / 0.154 | the same / 0.045 | the same / 0.027 |
| B3-behaviour | One tree, without one of the scaling steps | As `query-mean` | 0.448 / 0.218 / 0.131 | 0.49 to 0.58 / 0.12 to 0.50 / 0.066 | 0.820 / 0.031 / 0.029 |
| B3-infraction | One group for each kind of rule break, may overlap | Largest first | at least 0.616, at most 0.700 / 0.400 / 0.147 | 0.65 to 0.70 (found) / 0.35 to 0.65 / 0.106 | at least 0.852, at most 0.882 / 0.150 / 0.044 |
| B7-pool | May overlap, drives may stay out | A score for rare and strong signals, not size | 0.700 / 0.550 / 0.076 | 0.750 / 0.550 / 0.022 | 0.950 / 0.550 / 0.013 |

m03 is the recipe behind the tree rows and no row of its own. The plan names the file and line of every rule in this table. Sources of the printed scores: `docs/mock-paper/neurips/main.tex` (Tables `tab:uniad` and `tab:dev`) and `docs/research/comparison-table.md`.

**Decision words, as fixed in the plan (`far apart` means a difference of more than 0.10):**

| | SimLingo, all eight rows | without B7-pool | UniAD, all eight rows | without B7-pool |
|---|---|---|---|---|
| Ceilings | far apart (0.25) | far apart (0.18) | far apart (0.13) | close (0.03) |
| Softer numbers | far apart (0.33) | far apart (0.18) | far apart (0.52) | far apart (0.18) |

Where a ceiling is only known between two numbers, the word is the same at both ends.

## What the numbers show

1. **Captions can put a small type early, by the letter of the rule.** The prompt asks for *at most* ten groups. A list of three groups, "810 other drives, then 16, then 11", is separate, covers every drive and goes by size. It scores (0.9 + 0.8) / 2 = 0.85.
2. **But only by throwing the other drives together.** Each other cause that is larger than the types pushes them one place back. On UniAD the caption score falls by 0.10 for each one: 0.85, 0.75, 0.65 and so on, down to 0.15 with eight. The real caption runs used 9 or 10 groups (`f2d-views-caption/protocol.md:101-104` and `:154`; on UniAD 59 groups in six runs), so the softer number is nearer to what they did than the ceiling. How large their groups were on UniAD is not printed, so this is no estimate of a real list.
3. **One tree has the lowest ceiling where there are many types.** Its first group holds at least half of all failing drives, and each cut adds only two to four new groups. With seven types the ten places run out. With two types they do not.
4. **For a tree, where a small type appears is luck.** The recipe stretches every feature direction to the same width. If the ten causes are perfectly known, every merge of two causes then costs exactly the same, so noise decides which one comes first. On UniAD the 1,000 trees gave 0.05 to 0.53 (middle 95%), with mean 0.21. The lowest and highest score that a search found for any tree of these ten causes are 0.03 and 0.82.
5. **B3-behaviour's 0.031 on UniAD follows from a small detail.** Without the extra scaling step, merges of small causes are slightly cheaper (49.2 for the first merge of two causes, 51.2 for the last). So the two small types are merged first and split last. In a slightly different world the order could turn round.

## Read against the study

- **SimLingo and TF++:** in the made-up world a caption list gains from its shape. The softer number is 0.40 against 0.30 for one tree on SimLingo. On TF++ it is 0.04 to 0.25 higher at each of the 24 mixes of sizes tried. The printed caption lead over the tree rows points the same way. So a part of such a lead can come from shape, and it cannot be read as a better signal by itself. How large that part is in the real lists cannot be told from these numbers.
- **UniAD:** the softer number is 0.15 for captions and 0.21 for one tree, so there the shape would favour `query-mean` and `img-mean`. It would work against B3-behaviour (0.03). These numbers do not measure what it did in the real lists.
- **No row may be divided by its ceiling to make it look better or worse.** The real signals are far from perfect, and a row with a weak signal may never come near the limit that its shape sets. Every printed score is far below its ceiling.
- The words of Finding 1, H27, H28 and H29 stay. The locked rule compares lists as they are, and it says nothing about signals alone.

## Do the ceilings explain D67's chance levels? No

D67 dealt made-up lists without any link to the types and found that a separate and a nested list have different chance levels. The plan said `explains` only if the difference in ceilings has the same sign as D67's mean lead in all nine pool shapes, with a rank correlation of at least 0.8. The signs agree in 3 of 9, and the rank correlation is -0.3: **`does not explain`**.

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
3. **For lists that already exist:** print each row's score beside the score of random groups of the same sizes, as D54 to D57 do for H28, the dev rows and H27, and beside the two numbers of this table. That shows the difference, but it does not remove it.

None of this was run here.

## What was guessed and what came out

| Guess | Outcome |
|---|---|
| Main session: a separate list can reach about 0.15 on UniAD "even with a perfect signal" | Wrong as a ceiling, which is 0.85. The 0.15 is the softer number |
| Main session: a nested list about 0.80 | 0.82 as a ceiling, by keeping the two types together first (810, 27, 16, 11). The softer number is 0.21 |
| So nested lists have the better limit on UniAD | The other way round, by 0.03. The guess set one shape's softer number against the other's ceiling |
| Plan: SimLingo nested 0.45 to 0.55 | 0.448, just outside |
| Plan: SimLingo separate 0.60, two trees about 0.60, B7-pool 0.70 | 0.600, 0.626 or more, 0.700 |
| Plan: ceilings `far apart`, and without B7-pool `close` on UniAD only | Right |
| Plan: softer number of one tree on UniAD below 0.30, softer numbers `far apart`, D67 `does not explain` | Right |

## How sure is this?

- **Exact:** the ceilings of separate lists and of one tree. They equal a full search over all lists of that shape, splits of types included, on 15 small pools of 6 to 14 drives. On the real sizes this rests on that agreement and on the convexity argument in the plan. A random search that also cuts types into pieces and moves single drives never beat them (SimLingo 0.439 and 0.600, UniAD 0.820 and 0.850).
- **Between two numbers:** m23, m40 and B3-infraction. The lower one is a list that was found. No list can pass the upper one.
- **B7-pool's ceiling** assumes that some learned direction switches on for exactly one type. Whether its dictionary holds such directions was not looked at.
- **If a model breaks the prompt** and leaves all other drives out, a caption list can reach 0.70 and 0.95. The code would let it pass and only count those drives. The largest number left out in H28 was 15 of 315.
- **TF++ is a range.** The sizes of its types on the 230 scored drives are not public. The range covers 200 mixes of sizes between 1 and the printed limits (24 mixes for m23, m40 and the tree rows' softer numbers), so its ends are what was found. All rows but the captions built their groups from more failing drives than the 230, and that number is not printed, so for them this is an approximation.
- **H29 is left out,** because its sizes by type are not public.
- **The softer number is one made-up world.** Ten equal causes are a choice, and no real pool looks like that. Drives that did not fail got no cause, which the plan did not spell out. The recipe's 32 directions were cut to ten, one for each cause, so noisy directions are not covered. With noise ten times larger (200 runs) the means move by at most 0.014.
- **After the plan** the program changed once: the first run (the ceilings alone) used a slightly worse list for the infraction log (0.6152 and 0.8523, now 0.6158 and 0.8525) and a shorter search for m23 and m40 (0.620 on SimLingo, now 0.626). The search with split types did not try overlapping lists yet. All parts were then run again. No word depends on it.

## Run it again

```bash
for part in ceilings split softer d67 tfpp read; do
  OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d71-list-ceilings/run.py $part
done
python -m pytest -q tests/test_d71_list_ceilings.py
```

About five minutes on a laptop, 0 SU, no paid call. Numbers: `results.json`.
