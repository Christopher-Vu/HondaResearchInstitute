# D66: five checks of Finding 1 on the three test pools, in one command for Chris

**Post hoc for the test pools.** Written 2026-12-28 at 13:02 PST and committed alone, before any D66 code. The main scores of the three pools are known. The checks were made up later, on other pools, after the
scores there were read. They choose and tune nothing, and no pre-registered word changes. The scores by failure type are known too (`docs/research/comparison-table.md`). None of these checks has been read on a test pool, and this plan does not guess what they will say.
**Changed by a second reader later that day, before any run on a test pool.** The changes and why they were made are listed at the end.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. Every test pool has the same 100 pairs, each driven with six traffic seeds (101 to 106), so 1,200 routes. A pair has one type, and a type has 5 or 10 pairs. A **unit** is a failure type that counts: at least 5 failing drives with the object, and a failure rate at least 1.5 times the twins'.
- A **row** is one method's ranked list of groups of failing drives. The **caption row** sorts a language model's descriptions, in six runs. The **rival** is B3-behaviour, which groups speeds and infractions.
- A **lead** is the caption row's score minus the rival's. **The rule** calls a lead shown if its 95% interval (2,000 draws of pairs) lies above 0.
- To **deal** is to hand the failing pairs out to the units again at random. In the **matched** deal only pairs with equally many failing drives trade places. The **share** is (deals with a lead at least as large, plus 1) over (deals plus 1).
- A **total** is a number about a whole pool. A number for one route, one group or one failure type is not a total.

## Question

Finding 1 says that captions rank above behaviour on three test pools. Does that stand when the pools get the checks that H28's and H29's pools got, and how often does the rule show a lead there when nothing is to be found?

## Is it worth it? Yes for five checks, no for the sixth

| Check | Needs | Can it change the paper's body? | Kept |
|---|---|---|---|
| D63, dealt units | groups, outcomes | Yes: "No such check ran on the test pools" and "TF++'s test pool has no floor" (Section 4.1) | yes, read first |
| How often the rule fires with no signal (`results/h29/rehearsal-check`) | groups, outcomes | Yes, whatever comes out: the abstract, the introduction, the setup, Figure 1's caption and the discussion all say that this rate is not measured | yes |
| D62, wasted places | groups, outcomes | Yes: the same "No such check" sentence, and the first sentence of Section 4.1 if a lead goes | yes |
| Ties in group size, the other way (code audit r37) | groups, outcomes | Only if a lead goes. SimLingo's lower end is 0.006 and UniAD's 0.010, and on H28's pools the reverse order moved the lead by 0.004 to 0.011. If none goes, one appendix sentence changes | yes, it costs a second |
| D48, top-10 score | groups, outcomes | One bullet: "The secondary metric was not computed on UniAD" | yes, it is free |
| D64, words for objects | groups, outcomes **and descriptions** | No | **no** |

**Why D64 is left out.** The body says that the question whether captions win by naming the object "is open". No word of D64 closes it: a link after the cut leaves it open, and no link after the cut can mean that the cut took the traffic
as well. It is the only check that needs the descriptions, it needs new code for four fixes, and UniAD has at most 10 failing pairs behind its units, while the last of those fixes needs at least 10 that can move. If Jerry or Chris want it, it needs a plan of its own.

**Also left out:** lines 3 to 5 of `real_pool.py` (about H29's rehearsal), the wide deal, m23 and m40 (not in Finding 1), B3-infraction, the pooled lead (the pairs are shared between models, and dealing works on one pool at a time), and a matched share for
the lead without wasted places (none is stored for H28, so the program could not be checked on it).

## The pools and their files

Found in the committed scripts, not in anybody's folder. `TFPP` is Chris's `hri-tfpp` clone and `DEV` his `hri-dev` clone.

| | SimLingo | TF++ | UniAD, final read |
|---|---|---|---|
| Manifest | `configs/rollout/f2d-test-simlingo.manifest.json`, in this repository | the same | `DEV/$U/manifest.json` |
| Outcomes | `TFPP/results/savio/f2d-test-simlingo/routes.jsonl` | `TFPP/results/savio/f2d-test-tfpp/routes.jsonl` | `DEV/$U/merge/routes.jsonl` |
| Routes to keep | none | `TFPP/results/savio/f2d-views/caption-d/routes.txt` | `DEV/$U/caption/routes-uniad.txt` |
| Caption groups | `TFPP/results/savio/f2d-views/caption-c/axes.json` | `TFPP/results/savio/f2d-views/caption-d/axes.json` | `DEV/$U/caption/axes.json` |
| B3-behaviour | `TFPP/results/savio/f2d-dev/simlingo/sprint/a3/b3_behaviour.json` | `TFPP/results/savio/f2d-heldout/tfpp/b3_behaviour.json` | `DEV/$U/rows/b3_behaviour.json` |
| Named by | `f2d-views-caption/score_simlingo.sh` | `f2d-views-caption/score_tfpp.sh`, `export_tfpp.sh` | `f2d-unpooled/uniad_read.sh`, `uniad_caption.sh` |

`$U` is `results/savio/f2d-views/uniad-test-final-20261122-1744`. **Shapes:** the manifest is a list of routes with `id`, `pair`, `role`, `practice_gaps` and `neighbourhood_of`. Outcomes are one JSON object a line with `id` and `success`. The keep list is ids with
spaces or line ends between them. Caption groups are `{"H25_caption_cluster": [{"names": [...], "axes": [[ids], ...]}, ...]}` with six runs. The rival is `{"axes": [{"rollouts": [ids]}, ...]}`.

**Assumptions, not checked:** the folders still exist under these names; the files are the ones that were scored; `TFPP` and `DEV` are `/global/scratch/users/christophervu/hri-tfpp` and `.../hri-dev`; and Chris's Python has the packages named under "The command".

**One difference between the scorers.** `view_score.py`, which wrote the comparison table, takes a list's first ten distinct groups and then cuts them to the kept routes. The later programs cut first. D66 does as the table did, so that a group which
becomes a copy after the cut keeps its place. This can matter on TF++ only.

## Gate, before a check is printed

For each pool the routes, the failing routes, the units, both scores and the lead with its interval must equal `docs/research/comparison-table.md`, to its three decimals. If one differs, the pool stops there and nothing else about it is printed.

| Pool | Routes, failing, units | Captions, rival | Lead |
|---|---|---|---|
| SimLingo | 1185, 357, 7 | 0.169, 0.131 | +0.038 [0.006, 0.077] |
| TF++ | 1071, 230, 6 | 0.169, 0.066 | +0.103 [0.033, 0.143] |
| UniAD | 1198, 837, 2 | 0.077, 0.029 | +0.048 [0.010, 0.114] |

## The checks, in the order in which they are read

**1. Dealt units, read first.** D63's code, 10,000 deals of each kind, its random stream for a pool that is not stored (`[63, 5, kind]`). D63 fixed the rule before any test pool was read: the matched share decides, and the main deal's share stands beside it.
- `no reading` if the matched deal cannot move more than a third of the pairs behind the units (D63's rule).
- `no reading` too if the smallest share that the matched deal can give is 0.05 or more. That share is the chance that a deal hands every pair back to its own unit. In such a pool the word could only be `not above dealt units`, whatever the lists hold.
- Otherwise `above dealt units` if the matched share of the lead is 0.05 or less, and `not above dealt units` if it is more.
- Each row alone, with the same lines: `no reading`, `follows the types` or `not shown to follow the types`. D63 printed these with the main deal. D66 uses the matched deal, because the main one was too generous for single rows too (D63's second reader).

**On UniAD there may be no reading, because the pool is small.** Its two types have 5 pairs each, and 16 and 11 failing drives (public, comparison table). There are 800 ways in which these drives can lie on the pairs, if only the number of drives per pair counts. 582 of them break the one-third
rule, 172 more leave 20 different deals or fewer, and 46 can be read. Which of them is real was not looked up, and this count is not a chance. `no reading` is no evidence for a lead or against one. The main share is printed beside it, and no word rests on it.

**If a pool's word is not `above dealt units`, checks 3 to 5 are printed, and none of their words counts as support for a lead there.** Without that word nobody has shown that lists with no link to types rarely give such a lead, so a lead that survives another cut shows nothing.

**2. How often the rule fires.** Lines 1 and 2 of `real_pool.py`, 200 tries, stream `[3, try]`.
- **Line 1, no signal in either row:** random caption groups against the rival's list with its routes shuffled. A fair rule fires in about 2.5% of tries, which is 5. The word is `more often than 2.5%` if the exact 95% interval of the count lies above 2.5% (11 tries or more), otherwise `not shown to be more often`.
  With 200 tries a true rate of 5% gets the first word in only 42% of runs and a rate of 10% in 99%, so the second word is not "the rule is fair".
- **Line 2, shuffled types:** both real lists and dealt units (the main deal), as in the abstract's "160 of 200". It has a count and no word, because it is not a rate without a signal: a real link to the types raises it as well ("Tried on made-up pools", below).
- **Wherever the paper gives one of the two counts for a pool, it gives the other beside it,** each named for what was made random.

**3. Without wasted places.** H29's rule, unchanged: groups of one route, and groups that overlap an earlier kept one by more than 0.95, leave both lists. The lead with its interval (seed 0), and how many places the rival loses. Words: `above 0`, `includes 0`, `below 0`.

**4. Ties the other way.** Caption groups of equal size in reverse name order. The same words.

**5. Top-10 score.** The lead with its interval on the plan's second score. The same words. `view_score.py` wrote this into Chris's score files already; it was never reported.

## What each word changes in the paper

| Word | Sentence | Change |
|---|---|---|
| 1, `above dealt units` on two or three pools | Section 4.1, "No such check ran on the test pools" | "On ... a lead of that size is rare with shuffled types (share ...)." The first paragraph stays |
| 1, `above dealt units` on one pool | The same | The same sentence, and "one of ... pools that could be read, which chance alone gives in ...% of cases" (5% for one pool, 10% for two, 14% for three) |
| 1, `not above dealt units` | Section 4.1, first paragraph, and the abstract's "First" | After that pool's lead: "post hoc, lists with no link to the types reach it in ...% of tries, so it is no evidence of a link". Finding 1 then rests on the pools with `above dealt units`, and the text names them. If the pool is SimLingo, the sentence that only its test pool shows a lead over a rival known to work says this too. If there is none, the abstract and the first paragraph say that on no test pool the lead is shown to go with the types |
| 1, `no reading` | "No such check ran" | It stays for that pool, with the reason: "too few failing pairs there for this check" |
| 1, rival alone on TF++ | Section 4.1, "TF++'s test pool has no floor. So of these five pools only SimLingo's test pool shows a lead over a rival known to work" | `follows the types`, and TF++'s lead is `above dealt units`: "SimLingo's and TF++'s test pools do". `follows the types`, and the lead is not: "on TF++ the rival's list follows the types, but lists with no link reach that lead too". `not shown to follow the types`: "on TF++ too the rival is not shown to work". `no reading`: no change |
| 1, rival alone on the other two pools | The same place: behaviour "works on SimLingo" and is "at chance on UniAD", both by the random-group floor | SimLingo, `not shown to follow the types`: "by the floor, though its list is not shown to follow the types". UniAD, `follows the types`: "at chance by the floor, though its list follows the types". Else no change |
| 1, caption row alone, `not shown to follow the types` | Section 4.1, "captions recover Fail2Drive's visible types better than behaviour" | That pool leaves the sentence |
| 2, any word | The abstract, the introduction, the setup, Figure 1's caption, the discussion's "ours has none on the test pools" | "Not measured" becomes both counts of each pool. The discussion says on which pools line 1 is above 2.5%, or that it is not shown to be |
| 3, `includes 0` or `below 0` | "No such check ran", and the first paragraph | "Without ... of behaviour's places, which add almost nothing, the lead on ... includes 0", in the abstract as well, as for TF++'s fresh seeds |
| 3, `above 0` | "No such check ran" | One clause that the lead stays |
| 4, `includes 0` or `below 0` | The first paragraph | "On ... this depends on the order of equally large groups" |
| 4, `above 0` | None in the body | Appendix: "were not rescored" becomes the result |
| 5, any word | Discussion, "Partial checks" | "Was not computed on UniAD" becomes the three leads. Only the first score ranks rows, so no other sentence moves |

A check can take support away or put a number where the text says "not measured". One sentence can gain, the one that counts the pools whose rival is known to work. None can make Finding 1 stronger than the pre-registered comparison, and no word here is a new finding.

## How several looks are counted

- For each test pool this is **one** post hoc look with five checks, after its outcomes and main scores were read. The paper prints every word of all three pools, in one table in the appendix, also where the body names one.
- **No correction is made.** If no list had a link to the types, one of the three shares would still be 0.05 or less in 14% of runs (if the pools were independent, which they are not: they share their 100 pairs), and in 10% if only two can be read. So one pool alone with `above dealt units` is not called support for Finding 1.
- Checks 3 to 5 cut the same lead three ways. They are not three results. A lead that goes in one of them is reported as such, however the other two come out.
- The program runs once per pool. If it is run again after a repair, the report says so and gives both outputs.

## What is printed, and what is not

**Printed:** routes, failing routes, units, scores, leads, intervals, shares, counts of tries, the number of places the rival loses, and the words. **Not printed:** a route, a description, a group's name or size, a failure
type, a number for one unit, how many failing pairs stand behind the units or how they split, how many different deals there are. On a pool with two units those numbers, or a share with four decimals, could tell on how many of its pairs each type fails, and we know of no place where that is published. So UniAD's shares have two decimals, and a
matched share that gives no reading is left out. The program writes no file. A crash prints the kind of error and nothing of its message. Descriptions are never opened.

**No new look at H28's or H29's pools.** H29's drives are not opened. The program runs on H28's pools only inside its test, which compares with numbers that are stored (D62, D63, D48, code audit r37, `h28-pools.txt`) and prints none. What it computes there and nothing stores is not shown, kept or read.

## Checks on the program

1. On H28's three pools (seeds 27 to 29, 30 and 31, 27 to 31) it must give every stored number again: within 1e-12 where the full number is stored, character for character for lines 1 and 2.
2. On made-up data with marked route names, group names and types: no mark in the output; a missing file, a file of another shape, a group that names a route the manifest does not have, and a wrong lead each stop with a message that names the file or the pool.
3. A group that becomes a copy after the cut keeps its place, and both scorers then give one score on a made-up pool with a keep list.

## Tried on made-up pools

By the second reader, on 2026-12-28, in scratch programs that are not committed. The pools have the test manifest, the published routes, failing routes and units, and made-up outcomes and groups. No real outcome or group was read.

| Size of | Check 1, 400 pools: `above dealt units` with lists that follow routes and no type | The same, 30% and 60% of the failures of a type share a group | Check 2, 8 pools, no link: lines 1 and 2, of 200 | Check 2, 8 pools, 70% share a group: lines 1 and 2 |
|---|---:|---:|---|---|
| SimLingo | 26 (6.5%) | 352, 398 | 0 to 1, 0 | 0 to 1, 2 to 188 |
| TF++ | 24 (6.0%) | 307, 399 | 0, 0 | 0, 23 to 66 |
| UniAD | no reading in most pools | the same | 43 to 88, 0 | 43 to 96, 0 to 200 |

- **Check 1** gives a wrong yes in about the 5% of cases that its line allows, and it finds a link of this kind at the sizes of SimLingo and TF++. On ten made-up pools of UniAD's size with a strong link and a lead of +0.08 to +0.16, the matched share was 0.08 to 1.0, so without `no reading` the check would have said no each time.
- **Line 2** also rises without any link, when the captions follow routes more closely than the rival (165 to 200 of 200 on 24 other pools). So a high count can come from routes, from types or from both.

## Files and cost

`results/h21/d66-test-pool-checks/run.py` and `tests/test_d66_test_pool_checks.py`. One command for the three pools, on a processor with no graphics card. The time is measured on H28's pool and given for the test pools as an estimate. The report on H28's reproduction is the
test's result. The outputs of the test pools go to a report only after Chris has run the command and agreed to share them.

## Added after the program was written

- **One number of H28's was shown against this plan** (2026-12-28, about 13:05 PST). A first version of the test compared the matched share of a single row with the second reader's stored count, which comes from another random stream. It failed on seeds 27 to 29, and the failure message showed
  one count of deals for the caption row that is stored nowhere. It is not repeated here, no word of D63 depends on it, and nothing uses it. That comparison was taken out, and a failing test now shows names only. It is not a look at H28's pool by the ledger's rule, which counts committed analyses (`results/h21/m1-h28-posthoc-chain/ledger.md`). So the matched share of one row alone is
  checked on H28 for its scores and its deals (they are the lead's own) and not for its count.
- **Each stop also covers** a failing pair in two units, which D63's code refuses.

## Changed by the second reader (2026-12-28, 13:11 to 14:00 PST, before any run on a test pool)

| Change | Why | Whom it helps |
|---|---|---|
| Check 1 gives `no reading` if no deal can give a share below 0.05 | The first version could read 218 of the 800 ways in which UniAD's published failures can lie on its pairs. On 172 of them the word could only be a no, also with a perfect link | It takes away a no that would have meant nothing, so it spares Finding 1 one. It gives no support either |
| A row alone gets `no reading` in the same pools | The same reason | The same |
| Line 2 of check 2 has a count and no word, and both counts are always given together | A real link raises line 2, so it is not a rate without a signal | It can help Finding 1, because line 1 was the lower count on many made-up pools. Line 2 stands beside it, so nothing is hidden |
| One pool alone with `above dealt units`, no such pool, and every word for the rival alone have a sentence | These cases had none, or two that did not agree | Neither side |
| A group that names a route the manifest does not have stops the pool | Such routes were dropped without a word | Neither side |
| The number of failing pairs behind the units, and the number that cannot move, are no longer printed. UniAD's shares have two decimals | With two types they could tell on how many pairs each type fails | Neither side |

Two checks of the first version were taken out, because the comparison with the table covers them: that a caption file has six runs, and that it has as many names as groups. The second one could have stopped a good file, since `to_axes.py` keeps the name of an empty group and leaves the group out.
D63's own rule for the test pools has only the one-third rule. The first change goes beyond it.

## The command

From the root of any clone of this repository that has this file (`git pull` on main). It needs Python 3.10 or later with numpy, scipy, scikit-learn and PyYAML, and no graphics card.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d66-test-pool-checks/run.py $S/hri-tfpp $S/hri-dev
```

As a job, with the same Python as `uniad_read.sh` (this form was not tried for D66):

```bash
CMD='python results/h21/d66-test-pool-checks/run.py /global/scratch/users/christophervu/hri-tfpp /global/scratch/users/christophervu/hri-dev' \
  POLICY_VENV_LOCAL_TAR=/global/scratch/users/imhaohao/policy-venv.tar \
  bash scripts/submit.sh cpu_node --export=ALL --time=0-00:30:00 docs/research/experiments/f2d-dev-simlingo/cpu.sbatch
```

A pool that lacks a file or differs from the table is named and left out, and the others go on. Read each pool from the top: the first line, then check 1, then the rest.

**Time, measured on a laptop (M5 Pro) with the first version:** 6.6 seconds for H28's pool of seeds 27 to 31 (963 routes, 315 failing, 7 units). Made-up pools with the routes, failing routes and units of SimLingo, TF++ and UniAD took 7.3, 5.5 and 6.1 seconds. So the three test pools should take about
20 seconds on such a machine. This is an estimate, and it has not been run on Savio. The final version took 11.3 seconds on the same H28 pool, with the test's comparisons and with other work on the laptop.

## Note: 1,000 tries in place of 200 for check 2 (2026-12-29, 06:22 PST, before any run on a test pool)

Review r73 asked for this (`results/h21/review-20261229-r73.md`, section 7). Nobody has run or been asked for the command yet. Every word, limit and score of the plan above stays.

- **Why.** With 200 tries a true rate of 5%, twice the fair one, gets the word `more often than 2.5%` in 42% of runs. With 1,000 tries it gets it in 99%. So the other word says more now.
- **The same exact interval, for 1,000.** The word is `more often than 2.5%` if the exact 95% interval of the count lies above 2.5%. For 1,000 tries that is 36 or more (its interval starts at 2.53%, and that of 35 at 2.45%). For 200 it was 11 or more. A fair rule gives about 25 of 1,000.

| True rate | The first word with 200 tries | With 1,000 tries |
|---:|---:|---:|
| 2.5% | 1% | 2% |
| 3% | 4% | 15% |
| 4% | 18% | 76% |
| 5% | 42% | 99% |
| 10% | 99% | more than 99.9% |

- **The first 200 tries are the ones of the plan.** Each try has its own random stream `[3, try]`, so tries 0 to 199 do not change. Their count is printed in the same line, "... of 1,000 tries (... of the first 200)". The word belongs to the 1,000 only. The mean lead and the highest lead are those of all 1,000.
- Lines 1 and 2 both run 1,000 tries, because the paper gives the two counts side by side.
- **H28's pools stay at 200 tries.** The test compares with the stored lines of 200, and 1,000 tries there would be a new look at H28's drives.
- **Time.** On this laptop 200 tries took 8 to 10 seconds a pool on made-up folders of the three sizes, so 1,000 should take about 40 to 50 seconds a pool. The job's limit of 30 minutes stays.

## Note: a stop names the pool's files (2026-12-29, 07:50 PST, before any run on a test pool)

The second reader of D75 broke each file of made-up pools in 10 to 40 ways. No run crashed, but some stops named no file: a table line that differs, a pool without a type that counts, and errors that no reader of files expects (for them only the kind of error was printed). Such a stop now ends with the paths of the pool's files. A stop also names the pool's other files that are not there, so that one run finds them all. The text of a pool that passes the gate does not change, and nothing of a file's content is printed.
