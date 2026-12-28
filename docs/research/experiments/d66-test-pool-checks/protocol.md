# D66: five checks of Finding 1 on the three test pools, in one command for Chris

**Post hoc for the test pools.** Written 2026-12-28 at 13:02 PST and committed alone, before any D66 code. The main scores of the three pools are known. The checks were made up later, on other pools, after the
scores there were read. They choose and tune nothing, and no pre-registered word changes. None of these checks has been read on a test pool, and this plan does not guess what they will say.

## Words

- A **pair** is one Fail2Drive route with an unseen object and its **twin**, the same route without it. A **unit** is a failure type that counts: at least 5 failing drives with the object, and a failure rate at least 1.5 times the twins'.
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

**Assumptions, not checked:** the folders still exist under these names; the files are the ones that were scored; `TFPP` and `DEV` are `/global/scratch/users/christophervu/hri-tfpp` and `.../hri-dev`; and Chris's Python has numpy, scipy and scikit-learn.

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
- `no reading` if the matched deal cannot move more than a third of the pairs behind the units.
- `above dealt units` if the matched share of the lead is 0.05 or less. Otherwise `not above dealt units`.
- Each row alone, with the same line: `follows the types` or `not shown to follow the types`. D63 printed these with the main deal. D66 uses the matched deal, because the main one was too generous for single rows too (D63's second reader).

**If a pool's word is not `above dealt units`, checks 3 to 5 are printed, and none of their words counts as support for a lead there.** Lists with no link to types can give such a lead, so a lead that survives another cut shows nothing.

**2. How often the rule fires.** Lines 1 and 2 of `real_pool.py`, 200 tries, stream `[3, try]`. Line 1: random caption groups against the rival's list with its routes shuffled. Line 2: both real lists and dealt units (the main deal), as in the
abstract's "160 of 200". A fair rule fires in about 2.5% of tries, which is 5. The word is `more often than 2.5%` if the exact 95% interval of the count lies above 2.5% (11 tries or more), otherwise `not shown to be more often`. With 200 tries a true rate of 5% gets the first
word in only 42% of runs and a rate of 10% in 99%, so the second word is not "the rule is fair". Line 2's word goes to the paper, with both counts.

**3. Without wasted places.** H29's rule, unchanged: groups of one route, and groups that overlap an earlier kept one by more than 0.95, leave both lists. The lead with its interval (seed 0), and how many places the rival loses. Words: `above 0`, `includes 0`, `below 0`.

**4. Ties the other way.** Caption groups of equal size in reverse name order. The same words.

**5. Top-10 score.** The lead with its interval on the plan's second score. The same words. `view_score.py` wrote this into Chris's score files already; it was never reported.

## What each word changes in the paper

| Word | Sentence | Change |
|---|---|---|
| 1, `above dealt units` on a pool | Section 4.1, "No such check ran on the test pools" | "On ... a lead of that size is rare with shuffled types (share ...)." The first paragraph stays |
| 1, `not above dealt units` | Section 4.1, first paragraph, and the abstract's "First" | After that pool's lead: "post hoc, lists with no link to the types reach it in ...% of tries, so it is no evidence of a link". Finding 1 then rests on the other pools, and the text names them |
| 1, `no reading` | "No such check ran" | It stays for that pool, with the reason |
| 1, rival alone on TF++ | Section 4.1, "TF++'s test pool has no floor. So of these five pools only SimLingo's test pool shows a lead over a rival known to work" | `follows the types`: "SimLingo's and TF++'s test pools do", if TF++'s lead is also `above dealt units`. Otherwise "on TF++ too the rival is not shown to work" |
| 1, caption row alone, `not shown to follow the types` | Section 4.1, "captions recover Fail2Drive's visible types better than behaviour" | That pool leaves the sentence |
| 2, any word | The abstract, the introduction, the setup, Figure 1's caption, the discussion's "ours has none on the test pools" | "Not measured" becomes the three counts of line 2. The discussion says on how many pools the rate is above 2.5%, or that it is not shown to be |
| 3, `includes 0` or `below 0` | "No such check ran", and the first paragraph | "Without ... of behaviour's places, which add almost nothing, the lead on ... includes 0", in the abstract as well, as for TF++'s fresh seeds |
| 3, `above 0` | "No such check ran" | One clause that the lead stays |
| 4, `includes 0` or `below 0` | The first paragraph | "On ... this depends on the order of equally large groups" |
| 4, `above 0` | None in the body | Appendix: "were not rescored" becomes the result |
| 5, any word | Discussion, "Partial checks" | "Was not computed on UniAD" becomes the three leads. Only the first score ranks rows, so no other sentence moves |

A check can take support away or put a number where the text says "not measured". One sentence can gain, the one that counts the pools whose rival is known to work. None can make Finding 1 stronger than the pre-registered comparison, and no word here is a new finding.

## How several looks are counted

- For each test pool this is **one** post hoc look with five checks, after its outcomes and main scores were read. The paper prints every word of all three pools, in one table in the appendix, also where the body names one.
- **No correction is made.** If no list had a link to the types, one of the three shares would still be 0.05 or less in 14% of runs (if the pools were independent, which they are not: they share their 100 pairs). So one pool of three with `above dealt units` is not called support for Finding 1.
- Checks 3 to 5 cut the same lead three ways. They are not three results. A lead that goes in one of them is reported as such, however the other two come out.
- The program runs once per pool. If it is run again after a repair, the report says so and gives both outputs.

## What is printed, and what is not

**Printed:** routes, failing routes, units and failing pairs behind them, scores, leads, intervals, shares, counts of tries, the number of places the rival loses, the number of pairs the matched deal cannot move, and the words. **Not printed:** a route, a description, a group's name or size, a failure
type, a number for one unit, how the pairs split over the units, how many distinct deals there are. The program writes no file. A crash prints the kind of error and nothing of its message. Descriptions are never opened.

**No new look at H28's or H29's pools.** H29's drives are not opened. The program runs on H28's pools only inside its test, which compares with numbers that are stored (D62, D63, D48, code audit r37, `h28-pools.txt`) and prints none. What it computes there and nothing stores is not shown, kept or read.

## Checks on the program

1. On H28's three pools (seeds 27 to 29, 30 and 31, 27 to 31) it must give every stored number again: within 1e-12 where the full number is stored, character for character for lines 1 and 2.
2. On made-up data with marked route names, group names and types: no mark in the output; a missing file, a file of another shape and a wrong lead each stop with a message that names the file or the pool.
3. A group that becomes a copy after the cut keeps its place, and both scorers then give one score on a made-up pool with a keep list.

## Files and cost

`results/h21/d66-test-pool-checks/run.py` and `tests/test_d66_test_pool_checks.py`. One command for the three pools, on a processor with no graphics card. The time is measured on H28's pool and given for the test pools as an estimate. The report on H28's reproduction is the
test's result. The outputs of the test pools go to a report only after Chris has run the command and agreed to share them.

## Added after the program was written

- **One number of H28's was shown against this plan** (2026-12-28, about 13:05 PST). A first version of the test compared the matched share of a single row with the second reader's stored count, which comes from another random stream. It failed on seeds 27 to 29, and the failure message showed
  one count of deals for the caption row that is stored nowhere. It is not repeated here, no word of D63 depends on it, and nothing uses it. That comparison was taken out, and a failing test now shows names only. So the matched share of one row alone is
  checked on H28 for its scores and its deals (they are the lead's own) and not for its count.
- **Each stop also covers** a failing pair in two units, which D63's code refuses.

## The command

From the root of a checkout that has this commit. It needs no job if a login node allows a short run, and one job on one processor otherwise.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d66-test-pool-checks/run.py $S/hri-tfpp $S/hri-dev
```

A pool that lacks a file or differs from the table is named and left out, and the others go on. Read each pool from the top: the first line, then check 1, then the rest.

**Time, measured on a laptop (M5 Pro):** 6.6 seconds for H28's pool of seeds 27 to 31 (963 routes, 315 failing, 7 units). Made-up pools with the routes, failing routes and units of SimLingo, TF++ and UniAD took 7.3, 5.5 and 6.1 seconds. So the three test pools should take about
20 seconds on such a machine. This is an estimate, and it has not been run on Savio.
