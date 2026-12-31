# D80: how many of the paper's numbers can a stranger recompute?

Plan, written 2026-12-30 from 18:59 to 19:10 PST, before anybody has looked up a number. It is committed together with the list of numbers and before any number is classed. A critic repaired it the same evening, still before any class; section 11 lists each repair.

## 1. The question

In review r73 all three referees gave as a deciding reason that nobody outside can recompute the paper's results (concerns 535 and 536 in `results/h21/review-20261229-r73.md`). Nobody has counted how bad this is. D80 counts it. Of the numbers that the mock paper prints as our own measurements, how many can a stranger recompute from the public repository alone, how many can they only find in a stored output, and how many not even that? And which missing files stand in the way of the most numbers, so that Jerry and Chris can decide what to release?

A *stranger* is a reader who has the paper's PDF and the public repository, and nothing else. *Public* means the files of commit 106703f9, which is `main` on 2026-12-30 (GitHub gives this commit to a reader who is not logged in). The paper is `docs/mock-paper/neurips/main.tex` of that commit (SHA-256 `7727745c…`) and its PDF (`06550c66…`).

This is no new analysis of drives. It computes only what the paper already prints, reports no new interval, and leaves the ledger of looks at H28's drives at 35. Cost: 0 SU, on a laptop, one process at a time.

**What the planner had seen:** `main.tex` without its source comments, the PDF, `.gitignore`, the opening of the review r73 and its lines on concerns 535 and 536, and the plan of D78 for its form. No number was looked up in `results/`. **What the critic had seen as well:** some source comments of `main.tex` (lines 379 to 1296 in parts), which name source files and a few values with more digits, and the lines of committed programs that hold a folder name. No stored result was opened.

## 2. What counts as one number

- An estimate with its interval is one entry with three values. A count with its base ("11 of 30") and a range ("89 to 460") are one entry each. A table cell is one entry. A p value is an entry of its own.
- Several prints of one quantity are **one entry**, at the place that prints it most fully. The field `also` holds the other lines of the main part. For Figure 1, which prints no digits, a mark with its interval is one entry, and `also` holds the appendix line that prints its digits.
- **Left out:** numbers of cited papers and of the benchmark's own description, dates, names of sections, seeds, units and rows, settings (numbers that somebody chose, such as 2,000 draws), the size of a table or of a family of tests, bars and thresholds that a plan fixed, what chance alone would give ("about 5 of 200"), worked examples, and what follows from the definition of the score alone.
- **Kept:** whatever came out of running or counting something, also on made-up data and in our own records. In doubt a number is kept.
- **Counts in words.** In the main part "none", "never", "every", "one", "four" or "a quarter" is an entry where it stands for a count of drives, tries, groups or checks. It is none where it sums up a reading of intervals ("no other row does so"). In the appendices words are not listed, and a base in digits whose count is a word ("ten of the 16") is a setting.
- `rests_on` says what a number needs at the bottom: `drives` (outcomes of real drives), `made-up` (a program makes the data), `sizes` (arithmetic on set sizes) or `record` (a count in our own records). It is no class.

## 3. The list

`numbers.jsonl` has 273 entries, without any class.

**Main part, 193 entries (M001 to M194 without M186):** every such number of the abstract, of the main text on pages 1 to 9, of Tables 1 to 4 and of Figure 1. That is below 260, so nothing was cut. They stand at 65 further places too, and all numbers of the abstract are among them (M013, M015, M047, M048, M059, M066 and M073). Table 2 holds settings and one measurement in words (M193). Figure 1 has 18 entries: ten of its 28 marks show a number that Table 3, Table 4 or the text prints, and its two triangles are differences of printed numbers. 169 entries rest on drives, 15 on made-up data, 5 on sizes and 4 on records. A program compared the hand-made list with every numeric expression of the main part, and I read each of the 116 expressions that the list does not cover. Figures 2 and 3 stand in the appendices; their marks print no digits and are not listed.

**Appendix sample, 80 entries (A001 to A080):**
1. `appendix_list.py` lists every numeric expression of the lettered appendices A to I in the order of the source: 2,101 expressions. The checklist after them is out, because it is not an appendix and repeats the paper's numbers. Numbers written as words are not listed.
2. `default_rng([80, 1])` puts the 2,101 in a random order.
3. I went through them in this order and judged each by section 2, until 80 were in. This took 147. The other 67 were settings (24), repeats (24), bars (13), what chance gives (3) and names (3). `appendix-draw.jsonl` holds every judgement.

An expression is a repeat if the main part has the quantity, if an earlier line of the appendices prints it, or if it only names the lowest and highest cell of a table there. So each quantity has one chance, and the 80 are a random sample of the numbers that only the appendices print. About 1,100 of the 2,101 should be such numbers (80 of 147, an estimate). Where the program split "between a and b" (A006, A059), the entry holds both values.

## 4. The classes

Each entry gets the first class in this order that is shown to hold. The examples are made up.

| Class | It means | Made-up example |
|---|---|---|
| **A** recomputed from single drives | Outcomes by drive or by route, and the lists of groups where a score needs them, are committed. A committed program, or a short script of one's own on committed files, was **run** and gave the printed number after rounding. For made-up data: the committed program makes the data itself, and stored totals that only set it up may be used. For a record: the listed things themselves are committed and were counted. For sizes: the sizes were counted from committed lists of drives or routes | A csv with one line for each drive has 57 of 80 failing, and the paper prints 71% |
| **A, not run** | All that A needs is committed, but the program would take more than about 5 minutes, or needs a public package that this computer lacks. The reader has checked that every file the program opens is in the export. The entry says "program exists, not run", with the reason and the place where the stored number stands | A program with a fixed seed makes 4,000 pools in an hour |
| **B** recomputed from stored totals | The number follows by at least one step of arithmetic, or by a committed program that was run, from committed **totals**, but the single drives behind them are not public. A total is a count of drives, routes, pairs or tries (by type or by group), or a stored list with the result of each single try or draw | A json has 57 failures and 80 drives, the paper prints 71%, and no file lists the drives |
| **C** found as stored | A committed output file (json, csv, tsv, npz, a txt that a program printed, and the like) holds the number itself, or holds the scores, floors, shares or rates whose difference or ratio it is. The inputs or the program that made it are not public | `scores.json` has 0.7125, the groups are not there, and the paper prints 0.71 |
| **D** only in prose | The number stands only in a report or a table in Markdown (also if a program wrote it), in a source comment, in a picture, or typed by hand into a program or a data file (if the file or its report says so) | A `report.md` says "71%", and no output file has it |
| **E** not found | None of the steps of section 5 finds it | The paper prints 71%, and no public file has 71% or its parts |
| **F** differs | What is recomputed or stored does not round to the printed number | The json has 0.7249, and the paper prints 0.71 |

In a record the class is written `A`, `A-not-run`, `B`, `C`, `D`, `E` or `F`. Rules for the edges:
- **A begins at the outcomes.** It does not ask that the groups can be made again. If a program takes a row's groups from a committed list, the entry gets the mark "groups given", and the report counts these apart from entries that need no groups or whose program makes them from public inputs.
- **New data is not our data.** A program that drives, trains or asks an outside model again would not give our outcomes back. It never makes an entry "A, not run".
- **What the reader could confirm.** An entry in "A, not run" also records the class that it would have without the program.
- **A stored count is C, a sum of stored counts is B.** If a file says "57 failures" and the paper prints 57, that is C. If the file has the failures of each type and they add up to 57, that is B. A difference or ratio of two stored scores is C, because each score is itself a result that nobody outside can check.
- **A number made of other entries** (810 is 837 less 27) has the class of the weakest of them, if nothing better is shown.
- **Rounding.** A value fits if it lies within half a unit of the last printed digit. For "about" and a whole number, 2% of the number also fits. A share in words is read in whole percent ("a quarter" is 25%). "At least" and "at most" need the inequality, and the record gives the value. "Every", "none" and "never" need all or 0 in every pool that the sentence covers. A file that holds fewer digits than the paper prints does not show the number.
- **Several values.** The entry has the class of its weakest value. `class_point` records the class of the first value alone. If one value differs, the entry is F.
- **Random draws.** Only a committed program with its own seed, or a script that uses the seed and the order of draws that the committed code states, can give A for an interval or a share of draws. Nobody makes a bootstrap with other random numbers.
- **A program that fails.** If the inputs are public but the committed program stops with an error and a short script of one's own does not get there, the entry is C or D by where the number stands, with the missing input "program" and the error. A missing public package is no such error; it gives "A, not run".
- **Public somewhere else.** A file that only another site has (the benchmark's route files, a model's weights) is not in the public repository. The entry gets the class that the repository alone gives, with the missing input "public elsewhere" and the place that the public text names. The report counts these entries apart, because we need not release anything for them.
- **Copies of the paper** (its source, its PDF, reviews and audits that quote it) are no source for any class but the source comments, which count as D. An audit that computed a number again from its inputs is a source; one that only quotes it is not.
- **F comes before a lower class.** If the best public source gives another value, the entry is F, even if a report prints the number as the paper does. A source must be the same quantity: pool, seeds, units, row, score and read. An earlier read or another definition is no source and makes no F.
- **F needs two checks.** The reader does the step again from the start. Then an agent who gets only the entry and the file's name does it once more. An F carries the file, the key or line, both values, and the mark "last digit, random draws" where that is all.
- **A needs a second run.** An agent who did not class the entry runs the recorded command again in a new export. If that does not give the printed number, the entry is settled as in section 6.

## 5. How a reader looks

Each reader works in an export of the commit (`git archive 106703f9`, without `gaps/sealed/`) in a temp folder of their own, so no committed output is overwritten. Nobody opens other folders of this computer, the cluster, or issue comments.

**The export alone does not keep private files out.** This computer holds them too, and at least eight committed programs look for data in a folder below the home folder. Here they could run on files that no stranger has. So before a run the reader searches the program and what it imports for `home`, `expanduser`, `/Users` and links, and every program runs from inside the export with `HOME` set to an empty folder of the reader's own. A result that needed a file outside the export is no A, and the record names that file as the missing input. The export has no git history; a program that asks for it gets the class without it, with a note.

For each entry the steps are taken in this order, and the record says which step found it:
1. **The PDF's own way:** the text around the number, the appendix it points to, Table 18, the checklist, and every file that these name.
2. **The files that those files name,** with the README and the reports of the same study.
3. **A search** in the export for the study's name and for the printed value.
4. **The source comments of `main.tex`,** only after steps 1 to 3. A reader of the PDF does not have them, so the entry gets the mark "needed the source comment". If a comment names a better source than steps 1 to 3 gave, the better class counts, with this mark.

A search ends after about 15 minutes for an entry; the best class shown so far counts, with the mark "time ran out". Step 4 is always taken, also when time has run out. Entries of one table may share one search. A committed program runs only if its report is committed, and a script of one's own prints only the comparison with the printed number. Other numbers that a program prints are not copied.

For B, C, D and E the record names every **missing input** as the public code or report names it (path or kind of file), the pool, and one kind from this list: outcomes by route, groups of a row, descriptions, activations, raw logs of drives, program, results of single tries, record, stored output, public elsewhere. It also says whether the public text gives a **reason** why the file is missing, and where. No record may hold caption text, group names, or anything about how H29's failing pairs or results split over the failure types, or a title or link from the paper lists of D68.

One line for each entry goes to `classes-reader-N.jsonl` in `results/h21/d80-what-a-stranger-can-recompute/`: id, class, class_point, the class without the program (for "A, not run"), step, file and key, how (command or arithmetic), value found, missing inputs, reason given, marks.

## 6. Who reads what, and the blind recheck

| Reader | Sections | Entries |
|---|---|---|
| 1 | Section 3 with Tables 1 and 2, Figure 1; Appendices A, B, C, F, G, I | 46 + 18 = 64 |
| 2 | Sections 4.1 and 4.2, Table 3; Appendices E.1 and E.2 | 66 + 7 = 73 |
| 3 | Section 4.3, Table 4; Appendices E.4 to E.6 | 47 + 20 = 67 |
| 4 | Sections 5 and 6; Appendices E.3 and E.8 | 34 + 35 = 69 |

No drawn entry lies in Appendices D, E.7 or H.

**Recheck.** 40 entries are drawn with `default_rng([80, 2]).choice(273, 40, replace=False)`, counting from 0 in the order of `numbers.jsonl`. A fifth reader classes them again with this plan and the list, and does not see a first class, a source file that a first reader named, or the readers' notes. The first readers are not told which entries these are, and do not work it out. The report gives how many of the 40 agree and a table of first against second class. The fifth reader also names the missing inputs, and the report gives how many of the 40 have the same kinds and pools, because the order of release rests on them.

**Settling.** For each disagreement an agent who made neither class opens both records and the files and decides by the words of this plan. If the words do not decide, the lower class counts. If the same reason explains two or more disagreements, it is applied to every entry that it touches, also outside the 40. If fewer than 32 of 40 agree, every entry in the pairs of classes that were mixed up is read again by another reader before any count is reported. The report prints the counts before and after.

## 7. What is reported

1. **The headline:** of the 193 numbers of the main part, how many are A, "A, not run", B, C, D, E and F. "A stranger can recompute" means A alone. "A, not run" is never added to A. The A entries are split into "groups given" and the rest, and the report says that nobody outside can make the given groups again.
2. The same for the 169 that rest on drives, and for the seven numbers of the abstract, one by one.
3. The same for the 80 of the appendices. A share from 80 draws is good to about 11 points either way at worst (the usual formula for a share), so the text calls it a sample.
4. **The missing files:** for each kind and pool, the entries that lack it, and those that lack it alone. Then an order of release: first the file set that would open the most entries, then the next one given the first. A file set "opens" an entry if the entry would then be A. That is a reader's judgement and not a test, and the report says so.
5. How many entries needed the source comment, how many were found by step 1, every F with both values, and every E.

Many entries share one source, and a table weighs as much as it has cells, so the report also gives the counts by table and section.

## 8. My guess, before anybody has looked

These are guesses and not results. They were made for the list of 189 and before the class words were sharpened, and stay as they were.

| | A | A, not run | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| Main part (189) | 5% | 6% | 10% | 47% | 28% | 3% | 1% |
| of these, resting on drives (165) | 2% | 1% | 9% | 53% | 31% | 3% | 1% |
| Appendix sample (80) | 6% | 18% | 6% | 46% | 20% | 3% | 1% |

I guess that the rows' groups together with the outcomes by route of the three test pools stand in the way of the most numbers, about 80 of the 189, and that about a third of the entries need the source comment.

## 9. What each outcome would mean for the paper

- **At least half of the entries that rest on drives are A:** the referees' reason is too strong as they put it. The paper should say which numbers can be recomputed and with which command.
- **Fewer than half are A, but "A", "A, not run", B and C together hold at least nine tenths of the main part:** the numbers can be traced but not checked. The paper should say so with the counts, and the list of missing files goes to Jerry and Chris.
- **More than a tenth of the main part are D or E:** we have a gap of our own that needs no decision by anybody. The stored outputs are committed where they exist, and the sentences that rest on prose alone are marked or dropped.
- **Any E or F in the main part:** it is sourced, corrected or removed before the next review. An F that changes a word (such as "ranks above") is reported first.
- **More than a quarter need the source comment:** the PDF lacks a table that names the file behind each number, whatever the classes are.

D80 does not decide what is released. Some files may have good reasons to stay private, and D80 only says what the public text says about them.

## 10. What D80 cannot show

- **Not that a number is right.** A means that the public files give it again. Files and programs can share a mistake, and C to E do not mean that a number is wrong.
- Nobody drives anything again, so the step from the simulator to an outcome by route stays unchecked for every entry. Where groups are given, the step from activations, logs or frames to the groups is unchecked too.
- The readers are language models of one family, which also wrote much of the repository. They know the usual places of files better than a stranger does, so the counts lean to the kind side, and so may the agreement of the recheck.
- Only the tree of one commit is read, and not the older history, issues or other sites. A file found only there is noted and changes no class.
- A limit of 5 minutes for a program and 15 for a search is a choice.
- What stands in or out of the list was judged by one agent and gone through once by a critic. The left-out numbers are settings by section 2, and nobody counts whether those are documented.

## 11. Repairs by the critic, 2026-12-30, before any class

**Checked and left as it was.** The appendix program gives the same 2,101 expressions and the same order again, and all 147 judgements stand on the same lines and values. I judged the 147 a second time and would change none. All cells of Tables 1, 3 and 4, the 28 marks of Figure 1 and all of pages 1 to 9 were compared with the list. The line, page and values of each entry outside Figure 1 were checked by program; the digits of Figure 1 were compared with Tables 5 and 6 by eye.

**The list**
1. M186 (the 42 intervals of the final table) is out. It is the layout of a table, seven rows times six columns, and nothing that was measured. The 16 comparisons with chance (line 1040) were already out, so both counts now follow one rule.
2. M190 to M194 are new. The program had compared digits only, and these counts stand in words: no failing base twin of PedestriansOnRoad, the rule never names behaviour, Wall fails on every generalisation route, every SimLingo failure has an entry in the infraction log, one row matched by an independent scorer. Section 2 now has a rule for words.
3. The list has 273 entries, so the recheck is drawn from 273. Nobody had used the first draw.

**The class words.** I tried them in my head on five entries, without looking them up: a printed count (M012), a ratio of two scores (M110), tries of 200 (M073), a cap from set sizes (M018) and a number of checks (M188). The first three could be read in two ways, the fourth had no rule, and only the last was clear.
4. A stored count could be B or C, and any difference of two printed scores was B. That was kind to us: the paper's own Table 4 would have "recomputed" its leads. B now needs counts or results of single tries, and "or printed" is gone, because the plan also says that the paper is no source.
5. Sizes had no rule for A. They have one now.
6. "A, not run" was open to every number, since anybody may drive again with public code. It is now closed to programs that drive, train or ask an outside model, the reader must check each input file, and the record gives the class without the program.
7. A did not say that groups may be given. The task sets A that way, but a stranger cannot make those groups again, so these entries are marked and counted apart.
8. D named commit messages, which an export does not have. That is out.
9. New rules say what "about", "a quarter" and "every" need, what a file on another site counts as, and that an earlier read or another definition makes no F.

**The work of the readers**
10. The export did not keep private files out, because committed programs look in the home folder of this computer. Programs now run with an empty home folder.
11. A is the headline, but only F was checked twice. Each A now gets a second run by another agent.
12. The recheck compared classes only, although the decision about release rests on the missing inputs. It now compares both.
13. Records may not hold a title or link from the lists of D68. The rule for this study was missing.
