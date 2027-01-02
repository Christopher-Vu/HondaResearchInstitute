# D80: how many of the paper's numbers can a stranger recompute? (report)

Reading and counting only, 0 SU. No drive was analysed anew, no new interval is reported, and the ledger of looks at H28's drives stays at 35. The plan is `docs/research/experiments/d80-what-a-stranger-can-recompute/protocol.md` (97ed9dfc, repaired in edae62c8, both before any class). It covers commit 106703f9 and the mock paper in it. Written 2026-12-30, and corrected on 2026-12-31 after a second attack on the classes (its own section below).

A *stranger* has the paper's PDF and the public repository and nothing else. The *main part* is the abstract, the text of pages 1 to 9, Tables 1 to 4 and Figure 1; it prints 193 numbers of our own. The *sample* is 80 numbers drawn at random from those that only the appendices print. Four readers shared the numbers, and each number got one class from one of them. A fifth read 40 again without seeing the first class.

## Answer

**A stranger can recompute 32 of the 193 numbers of the main part (17%).** For the 169 that rest on real drives it is 18 (11%), and 12 (7%) if we count strictly (next section). Half of those 18 score a committed list of groups, and nobody outside can make these groups again. Four more read from such a list which drives failed. In the appendix sample it is 43 of 80 (54%).

**Most numbers can only be looked up.** 77 stand in a committed output file, and 61 only in prose. Of these 61, 60 come from one file, `docs/research/comparison-table.md`. 30 of the 77 also start from a score or a total that stands only in that file. One number was not found (E) and one differs from the public files (F).

**One pool blocks the most.** 70 of the 193 need UniAD's test drives, and 53 of them need nothing else that is missing.

**So the referee's reason (a3 in review r73) is not too strong by the plan's bar.** The plan fixed three readings before the count. "At least half of the drive numbers are A" does not hold (11%). "Fewer than half, but nine tenths can be traced" does not hold either (A, A-not-run, B and C hold 130 of 193, 67%). The third holds: 62 of 193 (32%) are D or E, and the plan calls more than a tenth "a gap of our own". It then asks us to commit the stored outputs where they exist, and to mark or drop the sentences that rest on prose alone. The marks are made: since 2026-12-31 the mock paper gives the 61 numbers a sign (†), and its Appendix G.1 lists the lines that state them and the missing files. The score files are still not committed, so the gap is not closed.

**The classes.** A: recomputed from single drives, and the program was run; for made-up data the program makes the data, and for sizes and records the things themselves were counted. A-not-run: all that A needs is public, but the program takes more than about 5 minutes; it is never added to A. B: worked out from committed totals. C: found as stored in an output file. D: only in Markdown, in a source comment, or typed by hand. E: not found. F: differs from the public files.

## The main part

| | entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|
| main part | 193 | 32 | 7 | 14 | 77 | 61 | 1 | 1 |
| of these, resting on drives | 169 | 18 | 0 | 14 | 75 | 60 | 1 | 1 |

Of the 32 in A, 9 have the mark "groups given": the program takes a row's groups from a committed list. Six more (M004, M006, M018, M020, M024, M044) score no given list but read from one which drives failed: on SimLingo's test pool the infraction log's groups are the only committed list of the failing drives that we found, on the dev pool a table of drives names those of seed 24 (`docs/research/data/h21_routes.jsonl`), and for seeds 25 and 26 every list that we found is a list of some row's groups. The other 17 need no groups, or the program makes them. In the sample it is 15, 4 and 24 of 43.

**Counted strictly, 8 of the 32 would be B.** Their list of scored failure types comes from stored totals or from the route plan, because not every drive without a result is named. 6 of these 8 are among the 18 on real drives, which leaves 12 of 169 (7%). Only 3 of the 18 (M003, M056, M057) need neither a stored list of groups nor stored totals by type. M056 and M057 take the scored drives from a side table in another method's group file (`j42-source.json`, `frames_from_split_to_end`) and use none of its groups. In the sample the strict count would move 4 of the 43 to B.

| By finding | entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|
| setup and Figure 1 | 46 | 6 | 0 | 3 | 3 | 33 | 1 | 0 |
| Finding 1 | 42 | 10 | 0 | 2 | 26 | 4 | 0 | 0 |
| made-up pools | 15 | 8 | 7 | 0 | 0 | 0 | 0 | 0 |
| Finding 2 | 19 | 0 | 0 | 0 | 10 | 9 | 0 | 0 |
| Observation 3 | 47 | 4 | 0 | 0 | 28 | 14 | 0 | 1 |
| closed loop | 19 | 0 | 0 | 9 | 10 | 0 | 0 | 0 |
| discussion | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 |

A table weighs as much as it has cells, so here are the same entries by place. Finding 1 (Section 4.1) says that the rule names false winners, Finding 2 (Section 4.2) that captions pass the rule against behaviour without a shown win, and Observation 3 (Section 4.3) compares scores with chance on UniAD.

| By place | entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|
| Table 1 | 11 | 3 | 0 | 2 | 0 | 6 | 0 | 0 |
| Table 2 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| Table 3 | 33 | 10 | 0 | 2 | 17 | 4 | 0 | 0 |
| Table 4 | 30 | 0 | 0 | 0 | 16 | 14 | 0 | 0 |
| Figure 1 | 18 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| Section | 100 | 19 | 7 | 9 | 44 | 19 | 1 | 1 |

**The seven numbers of the abstract.** One is A: 17 of 200 tries without a signal in which the rule names captions, first three fresh seeds (M059, groups given). Two are C: the same count for the last two seeds, 32 (M066), and for the TF++ repeat, 96 (M073). Four are D, all about UniAD: its two units (M013), their 27 failing routes (M015), "at most 10" failing pairs (M047) and the lead of +0.048 [0.010, 0.114] (M048).

## The appendix sample

| | entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|
| appendix sample | 80 | 43 | 2 | 1 | 24 | 10 | 0 | 0 |
| sample, resting on drives | 53 | 21 | 0 | 1 | 24 | 7 | 0 | 0 |

A plus B: 44 of 80, 55.0%, exact 95% interval 43.5% to 66.2%. A alone: 43 of 80, 53.8%, exact 95% interval 42.2% to 65.0%. Of the 43 in A, 15 have the mark "groups given". 27 of the 80 do not rest on drives, and 22 of those are A. Of the 53 that do, 21 are A (40%, against 11% in the main part).

## Every F and the E

**F, M147** (`main.tex` line 940, Section 4.3). Printed: on the dev pool "m23's is about 1.0 on a single seed". Found from the public drives and groups, by the reader and again by the settling agent: 1.0868, 1.0107 and 1.0417 for seeds 24, 25 and 26. `docs/research/experiments/h27-fresh-seeds/in-sample-reference.json` stores the same three values, and the paper's own source comment lists 1.09, 1.01 and 1.04. Only seed 24 lies outside the plan's rounding rule (0.95 to 1.05). The public files agree with each other, so the stored values are right and the words are loose. "1.0 to 1.1" would fit. The other half of the sentence, 2.11 on all three seeds, was recomputed and fits.

**E, M192** (Section 3). Printed: Wall "fails on every generalisation route". It holds in every public count for SimLingo (30 of 30 on the test pool, 14 of 14 on the dev pool, 25 of 25 on the fresh seeds) and for TF++'s test pool (30 of 30, added up from `results/closed-loop/r2/power-early-30.json` and `power-test-failing.json`). No public file gives UniAD's count on the test pool. Its dev screen had 5 failing Wall routes of 5 (`docs/JOURNAL.md` line 7750 and the route plan `configs/rollout/f2d-tfpp-screen.manifest.json`), which does not settle the test pool. **The public files leave a doubt.** `docs/research/comparison-table.md` (line 8) puts Wall among UniAD's *named gaps*. The public script `docs/research/experiments/f2d-unpooled/uniad_read.sh` keeps a type out of that list if at least 95% of its generalisation routes and at most 20% of its base twins fail. The folder's name and the written recipe (`docs/research/experiments/f2d-views-caption/protocol.md` line 163) suggest that the final read used this script. Two earlier audits take that as given and draw the same conclusion (`results/h21/verify-final-20261128-002431-18247/report.md` row a20 and `results/h21/verify-final-20261128-002948/report.md` row b7). No public file is a log of the run. If the script was used, then on UniAD either Wall did not fail on every route, or 7 to 15 of its 30 base twins failed. We ran the script's rule on all these counts: with 30 of 30 failing, Wall is a named gap only in that range. The public files cannot say which. Somebody with the UniAD folder can settle it with one count.

## Which missing files stand in the way

This order goes by the main part. "Named by" counts the entries that lack the set, and "alone" those that lack nothing else. "Opens" is how many more entries would become A if the sets above it were already out. **All of this is a reader's judgement and not a test:** nobody had the files. If a set comes out, its numbers would reach A; a score file alone would lift them from D to C.

| Files | Named by: main, sample | Alone: main | Opens: main | Who holds them, by the public text | Reason given |
|---|---|---|---|---|---|
| UniAD test pool: outcomes by route and the rows' groups | 70, 4 | 53 | 53 | [1], [2] | "not in this copy" |
| SimLingo test pool: names of the drives without a result, the rows' groups | 28, 3 | 12 | 20 | [2] | none but the default |
| TF++ test pool: outcomes by route, the list of kept drives and the rows' groups | 20, 3 | 10 | 19 | [2], [3], [8] | none but the default |
| SimLingo repeat (seeds 27 to 31): names of the drives without a result, the rows' groups that are not public | 25, 17 | 15 | 15 | [4], no person named | none but the default |
| TF++ repeat (H29): outcomes by route and the rows' groups | 15, 7 | 14 | 15 | not said | "not published yet" |
| Closed loop, TF++: result of each test drive | 10, 0 | 10 | 10 | one author, Chris [5] | "stay with one author" |
| SimLingo repeat (seeds 27 to 31): activations and the captions' descriptions | 10, 4 | 1 | 10 | [4]; descriptions on a laptop [6] | none but the default |
| Closed loop, PlanT: result of each test drive | 7, 0 | 7 | 7 | one author, Chris [5] | "stay with one author" |
| Closed loop: discovery drives and their groups | 2, 0 | 2 | 2 | on the cluster [7] | they "quote unpublished captions" |
| TF++ repeat (H29): the captions' descriptions | 0, 2 | 0 | 0 | not said | "not published yet" |

"The default" is the checklist's sentence "Driving outputs are left out by default". Sources: [1] `docs/research/comparison-table.md` line 5, folder `hri-dev/results/savio/f2d-views/uniad-test-final-20261122-1744/`. [2] `docs/STATUS.md` line 103: Chris holds the group files of the three test pools; the outcomes of SimLingo's are named as `results/savio/f2d-test-simlingo/routes.jsonl`. [3] `docs/STATUS.md` line 1084, folder `hri-tfpp/results/savio/f2d-test-tfpp/`. [4] Folder `results/savio/f2d-h27/`. [5] `research/findings.md` line 490 and the checklist. [6] `results/h28/report.md`, "Files". [7] `docs/prereg-closed-loop.md`, section 3. [8] The list of kept drives is `hri-tfpp/results/savio/f2d-views/caption-d/routes.txt`, by `docs/research/experiments/f2d-views-caption/score_tfpp.sh`. The other reasons stand in the checklist ("Open access to data and code") and in Appendix E.4.

- **All ten sets together** would open 151 of the 153 main numbers that lack a file, and all but 5 in both parts. The five lack something else: the outcomes of the TF++ re-drive (M016), a list of the 219 configurations tried (M017), the program behind one made-up table of H29's plan (A027), and two records (A033, A063).
- **TF++'s test pool needs three files at once.** TF++ was driven a second time to get its camera pictures. Its rows were then scored on the drives that had passed and on the pairs whose failure came back. The folder of outcomes holds all 1,200 first drives and not that choice. 11 main numbers and 2 of the sample need the list of kept drives. Without it the set would open 1 number alone and not 10, and all ten sets together 140 and not 151. For 157 of the 200 routes the number of failures in 6 first drives is public already (`results/closed-loop/r2/power-early.md` and the two files beside it), but in the mixed cases not which drives failed.
- **The smallest gap is two lists of names.** Which drives failed is public for SimLingo's test pool and SimLingo's fresh seeds. 15 test drives and 26 drives of seeds 30 and 31 gave no result. Of the 15, 3 are named in `results/h21/rescore-final/report.md`, 4 more follow from committed counts by route, and 8 cannot be named. None of the 26 is named. These 34 names alone would open six numbers (M005, M007, M049, M063, M100, A005).
- **Some groups of the SimLingo repeat are public:** those of the captions on every pool, those of behaviour, the infraction log and the activation rows on seeds 27 to 29, and those of m23, m40 and m15-source on seeds 30 and 31 (`results/h28/`, `results/h27/`, `results/h21/h27b-pca-solver/axes/`). M193 lacks the infraction log's groups on seeds 30 and 31.
- **No set is "public elsewhere".** No number waits for a file that only another site has.
- For at least 45 of the 61 in D the public scripts name a folder with stored score files, which exist by the public text and are not committed. Most of the others are counts of drives.

## What a stranger can do today

From the root of a clone, with the packages of `requirements.txt`:

```
S=results/h21/d80-what-a-stranger-can-recompute
python $S/count.py                       # the tables of this report, from classes.jsonl
bash $S/runs/run_all.sh OUT quick        # 23 programs, 31 minutes on our laptop
bash $S/runs/run_all.sh OUT made-up      # 23 programs, a little over 2.5 hours
```

These are the commands that were run, with `PYTHON` set to this laptop's Python 3.12 and a folder of its own for each part. `run_all.sh` makes its own export of commit 106703f9 without `gaps/sealed`, sets the home folder to an empty one, and writes one log for each step into `OUT/log`. In `classes.jsonl` the field `how` names the step or steps behind each number of class A, and `source` the file behind every other one. The clone and the installation of the packages were not tried. Two things changed on 2026-12-31 and were run alone: `test_pool` now prints M044, and `d77_cells` has one more cell (80 pairs, about 2 minutes).

**Every one of the 75 numbers in A came out as printed a second time:** 70 from these steps, and 5 counted again from committed lists (M180, M188, M189, M194, A008). Every made-up cell of these runs equals the stored one digit for digit. The nine numbers in A-not-run got no second run of their own.

**What the made-up programs start from.** They make their data themselves, but some take a setting from a stored result file and do not work it out again, for example how much a list knows about the pairs. The plan allows that. The pools shaped like UniAD and H29 start from totals typed into the programs, and UniAD's stand only in Markdown (for example in M086 and M089).

With these files a stranger can check SimLingo's dev pool and the first three fresh seeds from the drives and the committed groups on, the chance floors there, the best scores that lists of each form can reach on SimLingo's test pool, and most numbers on made-up data (28 of 38 were recomputed; for 9 more the program is public but was not run in full). A stranger cannot check any lead of captions on a test pool or on the TF++ repeat, or any score on UniAD. For the closed loop the failure rates, their differences and the number of chosen routes can be worked out from stored totals and lists, but no interval and no p value can.

## The plan's guesses beside the result

| Share of entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| Main part, guess (189 entries) | 5% | 6% | 10% | 47% | 28% | 3% | 1% |
| Main part, found (193) | 17% | 4% | 7% | 40% | 32% | 1% | 1% |
| Drives only, guess (165) | 2% | 1% | 9% | 53% | 31% | 3% | 1% |
| Drives only, found (169) | 11% | 0% | 8% | 44% | 36% | 1% | 1% |
| Sample, guess (80) | 6% | 18% | 6% | 46% | 20% | 3% | 1% |
| Sample, found (80) | 54% | 3% | 1% | 30% | 13% | 0% | 0% |

The guess was too low for A everywhere, and far too low for the appendices. In the main part it was somewhat too high for C and too low for D. It said that outcomes and groups of the three test pools would block about 80 numbers; the count is 93. It said that a third of the numbers would need the source comments; it was 2 of 273 (M188, A063). 138 were found by the PDF's own way, 106 in the files named there, 28 by a search and 1 in the source comments. So the paper does lead a reader to the right file, and the file is the weak point.

## How firm the classes are

**35 of 40 classes agree** between the first reader and the blind fifth one, and 32 of 40 name the same kinds and pools of missing files. The plan asks for a new reading only below 32 agreeing classes. The five disagreements have three reasons, and each reason was applied to every number that the settling agent saw it touch. The second attack corrected 18 classes (next section), 17 for the first reason and one for the third:

1. *An output file that only copies or adds up cells of a Markdown table is no stored output, and totals typed from Markdown are no committed totals.* M112 and M128 stay D. M019, M021, M025 and A070 go from B to C, and M047 from A to D. M125 stayed D by this rule too, which was wrong (next section).
2. *All scored drives of seeds 27 to 29 are public after all*, in a file of another study (`results/h21/h27-three-seed-rank-transfer/h27x3-axes/j42-source.json`). M056 goes from B to A.
3. *A smallest size, a smallest share or a best cell needs all sizes or cells.* The readers ran only those next to it. M175 to M178, M181, M182, A002 and A049 go from A to A-not-run. M185 was missed and followed in the second attack.

Before settling the main part had A 39, A-not-run 0, B 18, C 57, D 77, E 1, F 1, and the sample A 45, B 2, C 23, D 10.

## Second attack, 2026-12-31

Three critics tried to break the settled classes, each with one part: A, A-not-run and B; then C and the missing files; then D, E and F. The agent that writes this checked every proposed change against the committed files before taking it. 18 of the 273 classes changed. The counts before are those of commit 8d2f4719.

| | entries | A | A-not-run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|
| before: main part | 193 | 33 | 6 | 14 | 60 | 78 | 1 | 1 |
| main part | 193 | 32 | 7 | 14 | 77 | 61 | 1 | 1 |
| before: resting on drives | 169 | 18 | 0 | 14 | 58 | 77 | 1 | 1 |
| of these, resting on drives | 169 | 18 | 0 | 14 | 75 | 60 | 1 | 1 |
| before: appendix sample | 80 | 43 | 2 | 1 | 24 | 10 | 0 | 0 |
| appendix sample | 80 | 43 | 2 | 1 | 24 | 10 | 0 | 0 |

**What changed**

1. **17 ratios go from D to C** (M110, M113, M117, M121, M125, M129, M133, M137, M139 to M146, M153). They say how many times the random floor a score is, or compare two such ratios. The floor is the score that random groups get, and a program simulates it. A second program divided the scores by it and stored the results in `dashboard/src/data/transfer.json`. The plan's C asks for a committed output file that holds the number itself, and this file does. 13 main numbers with the same kind of source, such as M111, were in C already, so the rule had not been applied evenly.
2. **M185 goes from A to A-not-run.** It is the smallest of 40 cells, and only six of the 40 had been run. The smallest cell, 253 of 1,000 at 80 pairs, was run now and came out as stored.
3. **The list of missing files was wrong in three places.** Nobody had named the list of kept TF++ drives (13 numbers). M193 lacks groups and not names. M192 no longer waits for TF++, whose Wall drives can be counted from two committed files. 7 of the 15 lost test drives can be named, where this report had said none.
4. **Records:** M044 named the wrong step, four numbers of class C named a program and a table where an output file holds the number, and A047 lacked the mark of the strict count. Seven numbers come from an H29 output file whose header says that its shares are rounded, while the program prints five digits; their records now say so.

**Item 1 makes the picture kinder, so here is the other reading.** All 30 main numbers of this kind start from a score or a total that stands only in Markdown. If they were all D, the main part would have C 47 and D 91, and 92 of 193 (48%) would be D or E. The plan's third reading holds both ways. Copies and plain sums of Markdown cells stay D, also where an output file repeats them.

**What did not change.** No other class. One critic ran or counted again 50 of the then 76 numbers in A, among them all 39 that rest on real drives, and all came out as printed. The other 26, all on made-up data, that critic compared with their stored values only. A second critic compared all 84 numbers in C with their output file and found no difference at the paper's rounding. A third searched 4,137 committed files for the numbers in D and found no other output that holds them. M147 stays F and M192 stays E. The appendix sample and the seven numbers of the abstract kept their classes.

**What the attack did not check.** It was not in the plan. The critics are language models of the same family as the readers. None of them had the missing files, so what a release would open is still a judgement. That the list of kept drives gives the printed TF++ numbers is read from the scripts. Nobody ran the programs of the nine numbers in A-not-run in full.

## Departures from the plan

- **The plan's first sentence is wrong.** It says that all three referees of review r73 gave "nobody outside can recompute" as a deciding reason. By the review's own table only referee a did (reason a3). Referees b and c made the point about files that are not released beside their scores, and not in a deciding reason. The plan stays as it was committed. No class or count rests on this sentence.
- The readers' own lines are not committed as `classes-reader-N.jsonl`, because they hold paths of this computer and file names that no public file gives. `classes.jsonl` keeps each first class (`class_first`), the fifth reader's class (`class_recheck`) and the reason of each change (`settled`).
- The second run of each A was done by the agent that settled the classes, partly with scripts that the readers wrote. A mistake inside such a script would show only where the result is also stored.
- One reader's script took all 600 planned dev drives where 593 have a result. The committed version takes the 593. The three steps that use it (dev_pairs, pool_sizes, bca_bar) were run with both versions. The printed numbers are the same, and one side value of bca_bar equals the stored one only with the 593.
- **Eight numbers stay in A by a kinder reading than the plan's words** (found by code audit r58, 2027-01-01). The plan asks for A that the outcomes are committed, and it gives a number made of other entries the class of the weakest of them. The eight that are B "counted strictly" take their scored types from stored totals. By the plan's words the main part has 24 in A, and 12 of 169 on real drives.
- **One reason was spread further than the plan allows** (code audit r58). The plan spreads a reason beyond the 40 rechecked entries only if it explains two or more disagreements. "A smallest size needs all sizes" explains one (M175), and it still moved M176, M177, M178, M181, M182, A002 and A049, and later M185, from A to A-not-run. By the plan's rule these would be in A, and the main part would have 38 there and not 32. We keep 32, because nobody ran those programs in full. Each of the two counts, 24 and 38, undoes one departure. With both undone the main part has 30 in A, and 12 of 169 on real drives.
- **The mark "groups given" was not set on ten entries** (code audit r58). The plan asks for it whenever a program takes a row's groups from a committed list. These ten (M004, M006, M018, M020, M024, M044, A029, A039, A047, A054) take only the failing drives from such a list. They now have a mark of their own, "failing drives read from stored groups". The step of M056 did the same. Since the audit it takes the failing drives of seeds 27 to 29 from `results/h28/mapping.json`, which names them one by one, and it also counts the pairs of M057 that way. Both came out as before. No class changed. Before, this report said that the other 23 need no groups, and that 5 of the 18 need neither.
- The plan wants the second check of an F from an agent who sees only the entry and the file's name. M147 was not in the draw of the fifth reader, and the settling agent had seen the reader's values.
- Second runs took longer than the readers' runs, for example 511 against 147 seconds for one made-up pool; the cause was not checked. 12 of the 46 steps took more than 5 minutes this time, most of them for several cells. The longest for one number took 18 (the second program's half of M087; 5 minutes 14 seconds for the reader). Their numbers stay in A, because they were run.
- To settle M056 a program searched all public files for lists of scored drives. H29's files were left out of this search on purpose.
- The scripts in `runs/` were not planned. They are there so that the commands of this report work.

## What this does not show

- **Not that a number is right.** A means that the public files give the number again. A file and a program can share a mistake, and a recomputed number can still mean less than its sentence says. C to E do not mean that a number is wrong.
- Nobody drove again, so the step from the simulator to an outcome is unchecked for all entries. Where groups are given, so is the step from activations, logs or frames to groups.
- The readers are language models of one family, which also wrote much of this repository. They know where files usually lie, so the counts may be too kind. This was not measured.
- Only commit 106703f9 was read, without its history. The limits of 5 minutes for a program and 15 for a search are choices. The sample speaks for numbers that only the appendices print, about 1,100 by the plan's estimate.

## What Jerry and Chris would have to decide

Facts only. What may be released is not judged here.

1. **The 34 names** of drives without a result (8 and 26, above). Which drives failed in these pools is public already.
2. **UniAD's outcomes and groups**, which 70 main numbers need, among them four of the abstract's seven. The public text says that the data is not in this copy and gives no reason. The table of licences gives Apache-2.0 for UniAD's weights and CC BY-NC-ND for its code.
3. **The stored score files** behind `docs/research/comparison-table.md`. The file names their folders under "Sources", and that of the final UniAD read in line 5. At least 45 main numbers in D have one. They hold scores and no drives, and would lift numbers to C and not to A.
4. **The groups of the three test pools**, which Chris holds. For TF++ its outcomes and the list of kept drives are needed too; without that list 11 main numbers would stay closed. For H28 the same kind of file, with group names and members, is public (`results/h28/axes-*.json`).
5. **H29's outcomes and groups.** The reports keep captions, group names, single-route files and the table by type off git, and the appendix says "not published yet". The route plans are public and name each route's type, so outcomes by route would also make the table by type public.
6. **The closed-loop records**, which stay with Chris. The files of the discovery drives quote captions.
7. **Licences that the public text leaves open:** SimLingo's released weights, the terms of the language model that wrote the captions, and whether the non-commercial terms of SimLingo's dataset fit the study's sponsorship. Fail2Drive is listed as MIT, with the rule that its routes may not be used for training. The public text does not say what any of these mean for files of outcomes, groups or descriptions.

Two things need no release: the words of M147 and the source of M192 (or its limit to SimLingo and TF++). The plan asks for both before the next review. The mock paper has both changes since 2026-12-31 (4f34d3f5).
