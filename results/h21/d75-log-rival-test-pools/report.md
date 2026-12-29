# D75: captions against the infraction log on the three test pools (ready, not run on a test pool)

**TL;DR.** The one command for Chris now answers three questions: D66's checks with 1,000 tries, D73's question, and whether the captions rank above the simulator's infraction log. Its path and its two arguments are the same as before. **No test pool has been read, so there is no result about the three models here.** On made-up pools the program gives few false words, but on SimLingo's size it also misses most true leads of the size that was printed.

**Post hoc.** The scores of all three pools were known before the plan (`docs/research/experiments/d75-log-rival-test-pools/protocol.md`, e8930023, with one dated note 7bbc28b0). Both were committed before any count. A second reader added a second dated note on December 29, before any test pool was read; see "Second reader" below.

## Command for Chris

From the root of a clone of this repository that has `results/h21/d75-log-rival-test-pools/run.py`, with Python 3.10 or later, numpy, scipy, scikit-learn and PyYAML, and no graphics card:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d73-list-rule-test-pools/run.py $S/hri-tfpp $S/hri-dev
```

The job form in `results/h21/d73-list-rule-test-pools/report.md` stays the same too, with its limit of 30 minutes. It has not been tried.

**What Chris must be told before he runs it:**

1. **It opens the descriptions of the test drives, and it prints nothing of them.** It prints totals only: no route, no description, no group name, no kind of rule break, no failure type and no number for one type.
2. **It writes no file.** All text goes to the screen or to the job's log.
3. **It opens one new file for each pool, the log's list of groups** (`b3_infraction.json`). If that file is missing or does not give the printed numbers, the program makes the list again from the feature files. If this fails too, only the log's part of that pool is left out, and the text names the file. One run names every file that is not there.
4. **It takes longer than D73's report says:** about 3 minutes on a laptop, and up to 5 if the laptop is busy. Its time on Savio is not known.
5. **Every number is post hoc.** It cannot turn a tie into a win.
6. **The output becomes public only if he agrees.** The program prints full paths of his folders if a file is missing. These paths are already in this repository.

## What changed

- **D66's check 2 runs 1,000 tries in place of 200.** The word "more often than 2.5%" now needs 36 of 1,000, by the same exact 95% interval (before, 11 of 200). The first 200 tries are the old ones, and their count stands beside the new one.
- **D73's program calls D75 after its last line.** If D75 fails, the text of D66 and D73 is already on the screen, and one line says that D75 stopped.
- **Checked:** on two sets of made-up folders I ran the old command (71306cf9) and the new one. The text of D66 and D73 is the same character for character, apart from the 6 lines of each set that count tries. In those lines the count of the first 200 equals the old count.

## Words

- The **log** groups failing drives by the kind of rule that was broken. It needs no model. **Captions** are six runs in which a language model sorted descriptions of the same drives.
- A **pair** is one route with an unseen object and the same route without it. A **type** is a failure type that counts on a pool.
- A **lead** is the captions' score minus the log's. **L0** is the lead with the printed lists. **L1** is the lead when both lists have one form: in **way 1** no drive is in two groups, and in **way 2** the groups of each row are joined into a tree and the tree is cut several times.
- A row is **above both ways** if the 95% interval of L1 lies on its side of 0 in both ways. The word counts as **support** only if two more checks hold: a lead that large is rare when the failing pairs are dealt out to the types at random (**both deals**), and random groups do not win too often.

## The trial on made-up pools

`trial.py` draws the pools and `trial.json` holds the counts: 200 pools in each line. **p** is the chance that a row knows a drive by its type (captions, then the log). The six numbers in the third column are, in this order: captions above both ways, captions above one way only, neither above, the ways disagree, the log above one way only, the log above both ways.

- **World A:** both rows know the same, so each word that names a row is false.
- **World B:** the captions truly know more.
- **World C:** the log truly knows more.
- **World D:** no row knows a type, but the captions keep the two drives of a pair together.

**Neither of the plan's two limits was passed, so all words stay in use.** In world A a row came out above both ways in at most 8 of 200 pools at SimLingo's size and 2 of 200 at TF++'s (the limit is 40). In world D the captions came out above both ways with both deals in 9 and 3 of 200 (the limit is 40).

### SimLingo's size

| World | L0 above 0, below 0 | Joint words, all 200 pools | Where L0 includes 0 | `Both ways` with both deals: captions, the log | Mean L0; L1 of way 1, way 2 |
|---|---:|---:|---:|---:|---:|
| A, p 0 and 0 | 10, 0 | 2, 4, 194, 0, 0, 0 | 0, 2, 188, 0, 0, 0 (of 190) | 2, 0 | +0.003; +0.003, +0.001 |
| A, p 0.3 and 0.3 | 8, 0 | 3, 3, 191, 0, 3, 0 | 1, 1, 187, 0, 3, 0 (of 192) | 2, 0 | +0.003; +0.002, +0.000 |
| A, p 0.6 and 0.6 | 26, 2 | 8, 16, 171, 0, 4, 1 | 2, 4, 162, 0, 4, 0 (of 172) | 6, 1 | +0.004; +0.003, -0.000 |
| B, p 0.3 and 0.3 | 54, 1 | 8, 35, 156, 0, 1, 0 | 0, 9, 136, 0, 0, 0 (of 145) | 6, 0 | +0.012; +0.012, +0.004 |
| B, p 0.4 and 0.3 | 117, 0 | 46, 59, 95, 0, 0, 0 | 2, 9, 72, 0, 0, 0 (of 83) | 43, 0 | +0.025; +0.024, +0.013 |
| C, p 0 and 0.8 | 0, 106 | 0, 0, 41, 0, 51, 108 | 0, 0, 41, 0, 42, 11 (of 94) | 0, 108 | -0.043; -0.046, -0.045 |
| D, p 0 and 0 | 195, 0 | 166, 30, 4, 0, 0, 0 | 1, 3, 1, 0, 0, 0 (of 5) | 9, 0 | +0.032; +0.032, +0.018 |

### TF++'s size

| World | L0 above 0, below 0 | Joint words, all 200 pools | Where L0 includes 0 | `Both ways` with both deals: captions, the log | Mean L0; L1 of way 1, way 2 |
|---|---:|---:|---:|---:|---:|
| A, p 0 and 0 | 13, 0 | 1, 11, 188, 0, 0, 0 | 0, 6, 181, 0, 0, 0 (of 187) | 0, 0 | +0.004; +0.004, +0.001 |
| A, p 0.3 and 0.3 | 12, 0 | 2, 12, 185, 0, 1, 0 | 1, 8, 178, 0, 1, 0 (of 188) | 1, 0 | +0.005; +0.004, -0.000 |
| A, p 0.6 and 0.6 | 16, 0 | 1, 8, 188, 0, 3, 0 | 0, 5, 176, 0, 3, 0 (of 184) | 1, 0 | +0.005; +0.003, -0.001 |
| B, p 0.6 and 0.3 | 166, 0 | 117, 47, 36, 0, 0, 0 | 3, 9, 22, 0, 0, 0 (of 34) | 113, 0 | +0.056; +0.055, +0.038 |
| B, p 0.7 and 0.3 | 191, 0 | 151, 34, 15, 0, 0, 0 | 1, 1, 7, 0, 0, 0 (of 9) | 151, 0 | +0.076; +0.075, +0.053 |
| C, p 0 and 0.8 | 1, 65 | 0, 1, 68, 0, 59, 72 | 0, 1, 65, 0, 46, 22 (of 134) | 0, 72 | -0.038; -0.040, -0.042 |
| D, p 0 and 0 | 180, 0 | 100, 77, 23, 0, 0, 0 | 3, 7, 10, 0, 0, 0 (of 20) | 3, 0 | +0.032; +0.031, +0.017 |

### UniAD's size

| World | L0 above 0, below 0 | Joint words, all 200 pools | Where L0 includes 0 | `Both ways` with both deals: captions, the log | Mean L0; L1 of way 1, way 2 |
|---|---:|---:|---:|---:|---:|
| A, p 0 and 0 | 10, 0 | 0, 3, 194, 0, 3, 0 | 0, 1, 186, 0, 3, 0 (of 190) | 0, 0 | +0.001; +0.000, -0.001 |
| A, p 0.3 and 0.3 | 17, 0 | 1, 11, 182, 0, 5, 1 | 1, 6, 170, 0, 5, 1 (of 183) | 0, 0 | +0.002; +0.000, -0.001 |
| A, p 0.6 and 0.6 | 30, 0 | 12, 14, 170, 0, 3, 1 | 5, 8, 153, 0, 3, 1 (of 170) | 2, 0 | +0.005; +0.002, -0.000 |
| B, p 0.5 and 0.3 | 91, 0 | 29, 42, 125, 0, 4, 0 | 2, 5, 98, 0, 4, 0 (of 109) | 2, 0 | +0.020; +0.018, +0.008 |
| B, p 0.6 and 0.3 | 112, 0 | 47, 52, 99, 0, 2, 0 | 5, 8, 73, 0, 2, 0 (of 88) | 3, 0 | +0.027; +0.026, +0.012 |
| C, p 0 and 0.8 | 5, 33 | 1, 7, 108, 0, 43, 41 | 0, 4, 107, 0, 39, 12 (of 162) | 0, 4 | -0.020; -0.023, -0.024 |
| D, p 0 and 0 | 131, 0 | 32, 75, 93, 0, 0, 0 | 3, 15, 51, 0, 0, 0 (of 69) | 0, 0 | +0.016; +0.014, +0.007 |

UniAD's size has two types, so the real pool gets `cannot tell` in place of a joint word. Its counts are here only for completeness.

**What the counts say about the words:**

- **"Neither above" says little on SimLingo.** With a true lead of about the printed size (+0.025 in the mean, printed +0.022) the word still came out in 95 of 200 pools. On TF++, with +0.056 (printed +0.063), it came out in 36 of 200.
- **"Captions above both ways" means nothing without the two deals.** In world D it came out in 166 of 200 pools at SimLingo's size, although no row knew a type there. The deals held back all but 9.
- **The interval of L0 includes 0 on the real SimLingo and TF++.** Among made-up pools of this kind a true lead of the captions earned "above both ways" in at most 3 of 34 (TF++) and 2 of 83 (SimLingo). So the likely word for these two pools is "neither above". This is a guess.

## Random groups that win

This is how often a row's interval named it the winner in 1,000 tries. A fair rule gives about 25. Each cell is the lowest and the highest count of 8 made-up pools.

| Size, 8 pools | Tries | Printed lists: captions; the log | Way 1 | Way 2 |
|---|---|---:|---:|---:|
| SimLingo | without a signal | 14 to 142; 0 to 0 | 8 to 47; 0 to 0 | 1 to 5; 0 to 5 |
| SimLingo | shuffled types | 0 to 381; 0 to 0 | 0 to 530; 0 to 0 | 0 to 92; 0 to 0 |
| TF++ | without a signal | 41 to 116; 0 to 0 | 14 to 42; 0 to 0 | 1 to 5; 0 to 15 |
| TF++ | shuffled types | 0 to 120; 0 to 1 | 0 to 151; 0 to 5 | 0 to 2; 0 to 31 |
| UniAD | without a signal | 33 to 146; 0 to 1 | 18 to 79; 0 to 1 | 0 to 8; 3 to 13 |
| UniAD | shuffled types | 0 to 245; 0 to 0 | 0 to 293; 0 to 29 | 0 to 53; 0 to 547 |

- **With the printed lists, random captions win too often against the log.** The word "more often than 2.5%" (36 or more) came out for captions in 5 of 8 pools at SimLingo's size, 8 of 8 at TF++'s and 7 of 8 at UniAD's. The log never got it.
- **One form for both lists repairs most of this.** In way 1 the word came out in 1, 2 and 4 of 8 pools, and in way 2 in none. In way 2 fewer than 2.5% of the tries name a row in every made-up pool, so its interval is, if anything, too wide there.
- These are made-up signals. The command prints the same counts for the real pools.

## Tried on made-up copies of Chris's folders

All three sizes, written with the study's own scripts, two threads, on a laptop:

| Case | Time of the whole command | What came out |
|---|---:|---|
| Both rows know the same | 204 and 275 seconds, both with other work beside it | "Neither above" on the first two pools |
| Captions truly know more | 173 seconds, and 223 with other work beside it | "Captions above both ways" with support on TF++'s size, one way only on SimLingo's |
| The same, with the log's file missing, broken or changed (one case for each pool) | 157 seconds, and 196 with other work beside it | The same leads. Each list was made again from a feature file, and the text named the file that did not serve |

- **No marked name was printed.** Every made-up description, group of captions and kind of rule break had a mark. The output was searched for the marks and for all 1,200 route names.
- **No file in the folders was written or changed.**
- With `view_score.py`, the script behind the comparison table, the printed lead against the log and its interval come out the same on made-up files of TF++'s and UniAD's sizes (`tests/test_d75_log_rival_test_pools.py`).

## Second reader (2026-12-29)

A second reader wrote a program from the plan alone (`second.py`, 6ce8bd06), before opening `run.py`, and then tried to break the command.

**The numbers agree.**

- **Made-up folders of all three sizes, three worlds:** the printed leads, both ways, the support numbers and the counts with shuffled types are equal. Counts without a signal differ only because the two programs shuffle in another order (316 to 383 of 1,000 over several orders in one pool). One side number, `kinds in one tree, cut once`, differs by up to 0.007, because equal points can be joined in any order. No word rests on it.
- **The three stored development pools for which D72 has numbers:** the printed lead, way 1 and the smallest-group rule equal D72's to 15 decimals, and the log's list made again from the feature file equals the stored list. This is a check of the arithmetic. No new number of those pools is reported.
- **Old text:** D66's and D73's parts print the same as the old command, apart from the 6 lines of each set that count tries.
- **The author's trial:** three lines of the table and all counts of random winners at TF++'s size came out again.

**What was repaired** (no word, limit or score changed, and the text of pools without a fault is the same character for character):

- 655 damaged files were tried on the three sizes: missing, empty, cut off, locked, swapped columns, wrong shapes, empty groups. A pair with two types and a gate off by 0.001 were tried too, and both stop the pool. The command never crashed, never printed a marked name, and never wrote a file. But **before the repair 114 of 416 stops at two of the sizes did not name the damaged file, and 95 of these named no file at all.** Now every stop names its files. If routes are missing from the list of drives (the manifest), the text names the file that asks for them and says that the manifest does not have them.
- **A stored list of the log with an empty group, a missing drive or two groups of one name could pass the three decimals of the gate.** Now such a list does not serve, and the program tries the next source.
- A faulty feature file or descriptions without words stopped D73's whole pool, although D73's plan wants to lose one check only. Now it does.

**The words, in 14 more made-up lines of 200 pools, 7 at each size.** In 5 of the 7 one row keeps the two drives of a pair together. Both rows know the types equally well or not at all, so each word that names a row as better at types is false. **These counts were not in the plan.** I made them after the plan's own counts were known and before a note named them, so they are a check and not a planned test. `more_worlds.py` makes them; it was written down after the first count, and 6 of the 14 lines and one of the two counts of 1,000 came out the same again:

| What came out falsely | SimLingo's size | TF++'s size | The plan's limit |
|---|---:|---:|---|
| One row above both ways, and no row keeps pairs | 1 to 7 of 200 | 0 to 6 | 40 |
| One row above both ways, and one row keeps pairs | 6 to 51 | 2 to 9 | none |
| The same with both deals, so the word could count as support | 1 to 9 | 0 to 5 | 40 |

So no word that has a limit breaks it. **But two words without a limit are wrong more often than they sound:**

- **`above 0` for L0.** With equal knowledge it came out falsely in 4% to 15% of pools. If the captions also keep pairs together, it came out in 15% to 37%. **UniAD's `above 0` is the only word that changes the abstract, so its sentence needs these rates beside it:** with equal knowledge 5% to 15% at UniAD's size, and 131 of 200 in world D, where no row knows a type.
- **`above dealt units` for an L1** is wrong in 90 to 95 of 1,000 pools without knowledge of types, and not in 50, because it is asked for whichever row is ahead.

**Fresh clone:** the command ran in a new clone without private links. It read the three made-up folders in 181 to 225 seconds with one thread, with a second run beside it most of the time. On empty folders it stops at once and names every missing file of the three pools.

## Departures from the plan

- **Noise in world A is 0.1 and not 0.5** (dated note 7bbc28b0, written before any count). With 0.5 the captions would have lost most of what the log knows.
- **The made-up folders were drawn again until the pool had as many types as the real one** (7, 6 and 2). The plan did not say so. The 200 pools of each line were not drawn again in this way: there the number of types is the drawn one.
- `trial.py` changed once after the counts, so that the marked folders of world A name the captions' own signal. Six pools at each size were counted again and gave the same numbers.

## What is not known

- Whether the files still lie in Chris's folders, and whether they give the printed numbers. Nobody has opened them for this.
- The time on Savio, and whether the program runs there with its version of Python. Here it ran with 3.12, and it only compiles with 3.10 and 3.11.
- How well made-up points stand for real descriptions. The rates hold for these made-up worlds only.
- The second reader works for the same project and uses the same kind of model as the author. Nobody from outside has read this program.
