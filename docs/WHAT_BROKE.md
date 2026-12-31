# What broke

Running log. Written as things happen, not reconstructed at the end — `PRD.md` §6
commits us to publishing this, and reconstructing it later never works.

One entry per surprise. Format: date, what we expected, what happened, what we
did. Dead ends count. "Turned out to be my typo" counts.

---

## 2026-12-31 — Most of the paper's tables of record are one file that was typed by hand

Expected: the source comment behind each number leads a stranger to an output file of a program. What happened (D80, `results/h21/d80-what-a-stranger-can-recompute/report.md`): 61 of the 193 numbers of our own on pages 1 to 9 stand only in reports and notes, and 60 of them in one table, `docs/research/comparison-table.md`. For at least 45 of the 61 a script names a stored score file, but that file was never committed. The same count found one sentence with no public source (Wall on UniAD) and one that was too loose (m23 on a single seed).
What we did: both sentences are repaired and the paper prints the count. The score files are still missing here. Lesson: commit the score file in the same commit as the table that quotes it.

---

## 2026-12-29 — Six GPU jobs sat on three nodes for 8 hours and did nothing

Round 2's base-model practice drives for seeds 602-604 (6 A40 jobs) landed on Savio nodes n0210, n0274 and n0275
and showed RUNNING for their full 8 h wall with a zero-byte log: the batch script never reached its first echo or
made its output folder, and an `srun --overlap` into one of them hung too. Jobs on other nodes ran normally.
Cancelling needed Chris (auto mode blocks scancel), so 48 A40-hours went to nothing. Fix: resubmitted with
`--exclude` of those nodes. Lesson: a running job with an empty log after ~15 min is dead; check log size, not
just squeue state, and ask for a cancel early.

## 2026-12-29 — One tidy constant would have stopped five other programs

Expected: D66's program can take its old number of tries from the module that it imports, `real_pool.TRIES`, in place of a second 200. What happened: D67 loads D66's program with an empty stand-in for `real_pool`, because it needs none of that module. So the new line crashed while D66 was loading, and D67, D69, a part of D71, and the trials of D73 and D75 all load it in that way. D66's own tests passed.
What we did: the 200 is written out (bf4afb77), and the tests of all these programs ran again. Lesson: a program that others import must run all of their tests after a change, not only its own.

---

## 2026-12-29 — A shortcut that was exact on two pools was wrong on the third

Expected: a list of separate groups scores highest if all uncounted failures go into one group, so D71's first program tried only that for TF++. What happened (`results/h21/d71-list-ceilings/report.md`): with few uncounted failures it is better to spread them, and the limit printed for TF++'s captions was 0.65 to 0.67 where 0.65 to 0.72 is right. The plan had asked for every way to share them, and the program's own exact search did that on the other two pools. A second program that works in another way found it.
What we did: the exact search now runs for all 200 mixes of sizes. Lesson: a shortcut needs its condition written beside it, and a check on the pools where it holds says nothing about the pool where it does not.

---

## 2026-12-28 — A simulation passed its gate at one setting and was read at another

Expected: D67's gate shows that its made-up pools are like the real ones, so its grid can be read. What happened (`results/h21/d67-rule-by-pool-size/report.md`): the gate set a dial, the number of wasted places in the rival's list, to none or one, and the grid used none and four. The word for pools with two failure types came from four alone, and at one it turns around.
The recount with a separate program could not see this, because it repeated the plan's own grid. A reader who asked what the gate had covered did. What we did: a second run at every setting, marked post hoc, and an answer that names its condition. Lesson: a grid must contain the setting that the gate chose, and a recount checks the numbers, not the plan.

---

## 2026-12-28 — Shares with three decimals gave away the number that the same file withheld

Expected: the totals of code audit r56's run on H29's drives say nothing about how the 16 failing pairs split over the units, because the file leaves out the number of distinct deals and rounds the shares. What happened: the
deal that also matches base twins has few distinct outcomes. So each of its shares is a multiple of one small fraction, and a column of them gives the number away. The landing's author saw it before anything was pushed. What we did: that block of
`results/h29/rehearsal-check/h29-exact-deal.txt` now has coarse shares, and the texts say "below 0.01". Lesson: rounding hides a count only if the count is large beside the rounding. Before private totals are committed, ask what a whole column of them gives away together.

---

## 2026-12-28 — The stricter deal has a soft spot too: it ignores failing base twins, and its first check could not show that

Expected: the matched deal, which lets two route pairs trade failure types only if they have equally many failing drives, gives a share of 0.05 or less in about 5% of tries for lists that know no type. D63's check
said so. What happened (code audit r56, measured, `results/h21/code-audit-20261228-r56.md`, part 3): that check's made-up lists treat all pairs with equal counts alike, so it could hardly fail. With lists built from the real
drives' features the rate is 4.5% to 5.7% for lists that follow routes, but 7.2% on small pools when one list strongly follows how often a pair fails. The cause is the failing base twins (the same routes without the unseen
situation). They sit in the lists, a list can follow how often they fail, and the deal does not match them. The audit's own test also missed something: it was meant to see the fault of the first deal again on seeds 27 to 31, and did not. The audit also said that shares as small as 0.001
show no excess, from 4,000 tries. The second reader's 24,000 tries show about twice as many as there should be (50, where 24 are due). What we did: nothing changes in the share that is quoted. The real caption groups on SimLingo follow how often a pair fails much less than
that worst case, and a share of 0.0005 is rare even there. The report proposes wording and gives one command for H29's private drives. That command was run the same day: the share is 0.0005 again, and below 0.01 with failing base twins matched too (`results/h29/rehearsal-check/report.md`). Lesson: before trusting a calibration check, ask which fault it could show at all, and whether it has enough tries to show it at the level that is quoted.

---

## 2026-12-28 — The deal behind "0 of 200" was too generous: it kept the number of pairs in a unit, not the number of failing drives

Expected: dealing the failing route pairs into random units of the same sizes shows how often two lists with no link to failure types reach a printed lead, so a share
of 0.05 or less comes in about 5% of tries. What happened (D63, measured, `results/h21/d63-dealt-units-null/report.md`, section 4): when units with no link kept their real number of failing drives, that share came in 3% to
20% of tries on the five SimLingo pools. A pair can fail on one seed or on several, so two units with equally many pairs can hold very different numbers of drives. H29's "0 of 200" had just gone into the paper on
that deal. What we did: a stricter deal, which moves a pair only to the place of a pair that fails equally often, now gives the share that is quoted. On H29's drives it says the same (0.0005 against 0.0003), but on SimLingo it changed one
word of 26. It was preferred after the failure was seen, so it is a late choice. Lesson: check a random reference against made-up truth with no link before quoting it, and keep in it everything that a unit's score can depend on.

---

## 2026-12-28 — H29's rehearsal "with no signal" held a flaw against the rival, and the rule's false-alarm rate had been measured only against the real rival

Expected: on made-up drives where neither method knows anything, H29's rule (`replicates` if the 95% interval of the captions' lead over
B3-behaviour is above 0) gives that word in about 1 of 40 tries. What happened (measured, `results/h29/rehearsal-check/report.md`): the
rehearsal gave it 20 times out of 20, and the plan and the paper printed that with "why is not recorded". The made-up drives had a flaw. Two failures
of one route pair shared a logged infraction less often than failures of different pairs (0.23 against 0.33), which pushed B3-behaviour below random groups. H29's own drives do
not have it (0.77 against 0.39). But the rule leans toward captions without the flaw too: on H29's drives it says `replicates` in 96 of 200 tries with no
signal in either method, and in 160 of 200 with the failing pairs dealt into random failure types. The earlier checks (0 of 80 on H29, 0 of
120 on H28) kept B3-behaviour's real list, which knows something, so they could not show this. What we did: fixed in public how to read one run on H29's drives, ran it once,
and corrected the report, the papers, the notes, the page and the poster. The word stays, because the rule was locked. The size of the lead now carries the result: none
of the 200 dealt pools reaches +0.093. Two lessons. Before a rule is locked, measure how often it fires when neither side has a signal, on drives like the real ones.
And a rehearsal result that nobody can explain is a finding to chase before the read, not a note.

---

## 2026-12-27 — Three A40 nodes hang jobs without failing them: n0210, n0274 and n0275

Expected: H29's first task unpacks the simulator in about 4 minutes, as earlier tasks did. What happened (measured, job 43927336 on
n0210): after 30 minutes nothing was unpacked and the log was empty, while Slurm, Savio's job scheduler, still called the job
RUNNING. A probe command sent to the node hung too. Slurm gives n0210 a load of 7,593 on 16 cores, and n0274 and n0275 have loads
of 7,616 and 7,617. The other A40 nodes that answer are at 1 to 33. What put the load there is not known. What we did: cancelled
the task (about 15 SU lost, estimate) and sent it again with `--exclude=n0210.savio3,n0274.savio3,n0275.savio3`. It unpacked in 66
seconds on n0217 (job 43928755). `configs/cluster/savio.yaml` is unchanged, because the load may clear. Before an A40 array, read each
node's load with `scontrol show node <name>`. A task with an empty log after 15 minutes is on a node like this.

---

## 2026-12-26 — "to within 0.0004" for a difference of 0.000424: a rounded number was read as a bound, twice

Expected: a printed bound holds for the unrounded value. What happened (review r62, concern 417, and code audit r49, both on the
post hoc D55, measured from D55's `results.json`): r62's first draft printed D55's tie with the infraction log as "to within
0.0004", but d is 0.000424, so the bound is false at the fourth decimal; r62 changed it to "differs from the infraction log's by
0.0004". Code audit r49's proposed findings line has the same tie as "equals B3-infraction's to +0.0004", and its replacement for
D55's report says the three null medians "lie within 0.004 of each other", where they are 0.069266 and 0.073286, 0.00402 apart.
Fact check F5 found the same slip on 2026-12-25 ("at most 0.27" for a fall of 0.2711). No number changes. What we did: consistency
r17 took r62's "differs ... by 0.0004" in `research/findings.md` and STATUS.md, wrote "span 0.0040" in D55's report, and added a
check row that no owned file says "within" D55's rounded tie. Write a rounded number as a value ("by 0.0004"), not as a bound.

---

## 2026-12-26 — Code audit r49: the post hoc D55's report said behaviour's groups do no better than random on CustomObstacles

Expected: "no better than random" means the real score sits inside its null. What happened (code audit r49,
`results/h21/code-audit-20261226-r49.md`, part 5, measured): D55 stores only each unit's null mean, so its report read
B3-behaviour's +0.023 over that mean on CustomObstacles as random level. r49 placed the real per-unit score in its per-unit null:
0.1630 is above the null's 97.5% quantile (0.1534), and only 5 of 10,000 draws reach it (7 on a second seed). On FullyBlocked the
line holds (3,298 of 10,000 reach it). Two other plain lines claimed a cause ("Neither depends on the rows' group sizes") and a
size ("no real head start") that were not measured. No number of the answer changes. What we did: consistency r17 applied r49's
replacement text to D55's report, with "span 0.0040" for its one inexact bound. A small mean difference is not random level
until the score is placed in its own null.

---

## 2026-12-26 — Consistency r16's check typed the mock paper's exact words, so two of its rows failed when review r61 changed them on purpose

Expected: a [fact] row of the consistency check that fails on main means that the mock paper lost a fix. What happened (round 16's
`check.py` on main b9d74706, measured): two such rows failed. One asked for "(code audit)" after code audit r44's middle-run terms,
and review r61 had changed it to "(code audit, post hoc)" (its concern 402, a line code audit r47 proposed). The other asked for "at
least 18" looks at H28's pool, and r61 had raised it to "at least 20": r47's 19 and the post hoc D54 (concerns 398 and 400). Both
edits are on purpose and are in r61's report. No number is wrong. What we did: consistency r17 read r61's report before touching
either row. It rewrote the first to r61's words, and the second now takes the count from r47's ledger and r61's D54 row; the mock
paper was not edited. When a row pins a sentence in a file that another worker edits, take its number from the source, and read
that worker's report before deciding which side is wrong.

---

## 2026-12-26 — Code audit r48: the post hoc D54's proposed findings line called the null row the caption row, and consistency r16 copied it

Expected: the findings line says which row scores 0.073. What happened (code audit r48, `results/h21/code-audit-20261226-r48.md`,
measured): 0.073 [0.068, 0.077] is the relabelled row, the null; the caption row scores 0.167. The line also said the null sits
"near B1 random", but B1 random (0.0687) lies near the null's low end, with 96.3% of draws at or above it (about the 4th
percentile). And "the lead does not come from the sizes", read alone, can suggest that a real lead exists and has another cause,
while H28's lead is not shown. Consistency r16 had copied the line into `research/findings.md`. The report also gave the run time
as 20 and 19.7 seconds, where `results.json` says 19.3. No number of the answer changes. What we did: consistency r17 replaced the
findings line with r48's and applied r48's replacement text to D54's report and STATUS.md. Read a proposed line against its own
table, row by row, before copying it.

---

## 2026-12-26 — Review r61: a note the post hoc D48 added beyond its plan was printed under "protocol first"

Expected: what the mock paper prints under a protocol-first label came from that protocol. What happened (review r61, concern
406): the clause "in four of the six caption runs their best match comes after the fifth group" is one of the post hoc D48's
"Added beyond the protocol" items in its report, but the mock printed it under "Post hoc (D48, protocol first)". No number
changes. What we did: r61 ended the clause "a note D48 added beyond its plan". A report's list of what it added beyond its
protocol has to follow each item into every file that prints it.

---

## 2026-12-26 — Three reports written on the same base each counted the looks at H28's pool differently

Expected: one count of the analyses made on H28's pool after its locked read (a *look*, audit M1's term). What happened (read
from the three reports, all written on main 7cd3d34d): review r61 printed "at least 20", code audit r47's 19 and the post hoc D54.
Code audit r48 counts the post hoc D54 and its own second random stream as looks, so at least 21 from r47's 19. The post hoc D55
calls itself look 20 under r47's count, or 21 with D54. Taken together under M1's rule that makes at least 22; that sum is our
arithmetic, not a new ledger. No interval on the locked lead changes, and H28 stays `not_shown`. What happened next: review r62
entered r48's stream and D55 as looks 21 and 22 in ledger rows before it printed "at least 22", and code audit r49, which landed
after r62, counts its own second random stream as look 23. What we did: consistency r17 first wrote in STATUS.md that the mock's
20 counted neither r48's stream nor D55; after the merge it says that the mock's 22 leaves out r49's stream, and it leaves the
mock's count to the next review. Work done in parallel needs one ledger that each new look is entered in before its number is
printed, as M1 proposed.

---

## 2026-12-26 — Consistency r16 copied code audit r44's run numbers, which count from 1, into files that count from 0

Expected: each of the caption row's six grouping runs has one name in every file. What happened (W1,
`results/h21/w1-report-fixes-20261226.md`; checked again here against D53's `results.json`, measured): code audit r44 numbers
the runs 1 to 6 by their place in its lists, while the post hoc D47 and D53 number them 0 to 5 by the `run` field of
`results/h28/axes-s27-31.json`. r44's per-run scores on CustomObstacles and FullyBlocked equal D53's runs 0 to 5 in that order, so
r44's route-level middle runs "3 and 6" are D53's runs 2 and 5, whose caption points (0.1670 and 0.1680) are D53's middle two.
Consistency r16 had copied "runs 3 and 6" into the post hoc D51's report, STATUS.md and r44's entry below, so the same two runs had two names.
No number changes. What we did: the merge with main kept W1's numbering in D51's report, consistency r16 renumbered STATUS.md and
r44's entry, and its check now takes the run numbers from the caption file and compares r44's per-run scores with D53's. A
number that names a run, a seed or an item needs to say what it counts from.

---

## 2026-12-26 — Code audit r47: audit M1's ledger missed one look at H28's pool and two above-0 intervals

Expected: audit M1's ledger lists every look at H28's pool made after the locked read, under its own rule that a new random
stream counts. What happened (code audit r47, `results/h21/code-audit-20261226-r47.md` and `ledger.tsv`, read from committed
files and git): H28's own recount with other random draws (600, seed 7), printed nine minutes after the locked read in 1f275c3a,
is a look by that rule, so there are at least 19, not 18. Two rows said "above 0: none", but the order check's own recount gives
[0.017, 0.109] on seeds 30 + 31, and code audit r37's reverse tie order gives +0.045 [0.005, 0.097] there. So 16 of 19 looks put
some interval above 0, and all 14 on the locked contrast include 0. r37's tie-order number was also printed four times without
"post hoc". Review r60 had already printed M1's "at least 18" in the mock. H28 stays `not_shown`. What we did: consistency r16
named r47 in STATUS.md, added the "post hoc" labels in `research/findings.md` and STATUS.md, and proposes the comparison table's
in its patch; the count in the mock is left for the next review. A count of looks is a floor until a second search, with its own patterns, agrees.

---

## 2026-12-26 — Audit M1: the mock paper said H28's own files hold two looks made after the result; they hold three

Expected: the mock paper's Appendix E counts the analyses in `results/h28/` that came after H28's locked read. What happened
(audit M1, `results/h21/m1-h28-posthoc-chain/report.md` and `ledger.md`, read from git): it said "two looks", but three
analyses were committed after the result: the second description round (plan be847861), the order-free score (1f275c3a, no plan)
and the order check (92ed9667, no plan), which tests the cause the order-free section proposed. Review r53's source tag also named
the wrong commit for the order-free file. In all, M1 counts 18 looks at H28's pool after the locked read. No number changes. What
we did: M1 fixed the mock (8559ec64); consistency r16 named it in STATUS.md. M1's proposed framing lines for `research/findings.md`
and STATUS.md are left for Jerry. A count of looks has to be taken from the commits, not from memory of the plan.

---

## 2026-12-26 — Code audit r46: the post hoc D53's report said runs 4 and 5 score higher on PedestriansOnRoad, but run 1 does too

Expected: the post hoc D53's report describes its own per-unit table. What happened (code audit r46,
`results/h21/code-audit-20261226-r46.md`, measured): it said runs 4 and 5 "score higher on Animals and PedestriansOnRoad", but on
PedestriansOnRoad run 1 scores 0.231, above runs 4 and 5 (0.215), because its people group sits at place 6. The report also gave
the run time as 0.3 seconds, where `results.json` and `run.log` say 0.6. Of 1,814 checks on the report, 1,812 hold, and all 3,103
numbers recount within 8.9e-16. No number of the answer changes. What we did: W1 applied r46's replacement text to D53's
report. A sentence that sums up a table must be read against every row of it.

---

## 2026-12-26 — On top-10, two of the post hoc D53's six grouping runs include 0: the order-free lead depends on the run

Expected: H28's post hoc top-10 lead, +0.106 [0.033, 0.174], printed in five places, reads about the same whichever grouping runs
are kept. What happened (the post hoc D53, `results/h21/d53-h28-run-count/report.md`, measured): runs 0 to 3 lead B3-behaviour on
top-10 by +0.104 to +0.119, above 0, but runs 4 and 5, which put people and animals in one group at place 4, lead by only +0.039
and +0.031, and both intervals include 0. On the locked metric no run carries the lead (at most 0.0005 moved). The protocol's
guess that the run spread would be "a sizeable part of the interval" did not hold there: it is small (q 0.19). H28 stays
`not_shown`. What we did: review r59 printed D53 in the mock; consistency r16 put its line in `research/findings.md` and
STATUS.md. A secondary number taken from one set of grouping runs is one look, not a result that holds across runs.

---

## 2026-12-26 — Fact check F7: review r58 dropped "100" from "the same 100 pairs" but kept "the same pairs"

Expected: once review r58 saw that seven of the post hoc D52's 31 seed subsets hold 99 pairs, the mock's sentence would stop saying
that the same pairs are resampled at every size. What happened (fact check F7, `results/h21/factcheck-mock-20261226-f7/report.md`,
measured from D52's `results.json`): r58 printed "with the same pairs resampled at every size". The seven subsets drawn only from
seeds 28 to 30 lack `f2d-59`, so their pairs are not the same. It was the one wrong claim of 51. What we did: F7 fixed the mock;
consistency r16 gave `research/findings.md`'s D52 line the same "(100, or 99 ...)". A half fix leaves the claim wrong; fix the
whole phrase the source contradicts.

---

## 2026-12-26 — Fact check F6: consistency r15's "not yet in the mock paper" was wrong from the second it landed

Expected: lines that consistency r15 wrote about the post hoc D50 ("not yet in the mock paper", "now counts 49") stay true until
the next review lands. What happened (fact check F6, `results/h21/factcheck-f6/report.md`, read from git): r15's merge 3fa3ffc9
and review r56's merge 6b944155 landed in the same second, r15 first, and r56 printed D50 and raised the count to 50. So all five
wrong claims of F6's 193 were that one stale fact, in `research/findings.md` and STATUS.md. This is the 2026-12-24 failure of
consistency r12 again. What we did: consistency r16 rewrote those lines, and its check reads the count from the mock at run time.
A line that says what another worker's file does not yet hold goes stale on that worker's landing, so recheck it after every merge.

---

## 2026-12-25 — Code audit r45: the post hoc D52's proposed line gave an untested reason, and "the same 100 pairs" where seven subsets hold 99

Expected: the post hoc D52's proposed findings line states what D52 measured. What happened (code audit r45,
`results/h21/code-audit-20261225-r45.md`, measured): it said that the interval narrows slowly "as expected when the same 100 pairs
are resampled at every size", but the report itself calls that reason an inference that nothing in D52 tests, and the seven
subsets drawn only from seeds 28 to 30 hold 99 pairs (`f2d-59` is missing). Its mean per size, +0.014 to +0.021, holds only under
the scorer's empty-group rule; with emptied groups dropped it is +0.009 to +0.021. In the report one mean was printed +0.010 for a
stored +0.00946, and "six later groups" move up on only 4 of the 15 subsets that lose B3-behaviour's fourth group. No number,
interval or word of the answer changes. What we did: W1 applied r45's replacement text to D52's report, and consistency r16
applied it to the findings line. A reason that a protocol guessed belongs in a sentence that says it is untested.

---

## 2026-12-25 — The post hoc D52's brief said D46 drops emptied groups, but D46's code keeps the first one in place

Expected: the post hoc D52's brief described D46's rule for a seed subset as "empty groups dropped, first 10 distinct kept, as D46
does". What happened (D52, `docs/research/experiments/d52-h28-seed-count/protocol.md` and
`results/h21/d52-h28-seed-count/report.md`, measured): D46's code does not drop an emptied group. After a seed cut,
`first_distinct` keeps the first emptied group in its place as one of the 10 distinct groups and skips later ones as copies. On
seed 27 alone B3-behaviour keeps groups of 56, 5, 0, 51, 5 and 30 routes. Only that rule reproduces D46, so the protocol made it
primary before any number existed and scored the brief's rule as a secondary. The two rules move the lead by up to 0.010 and
change no interval word; code audit r45 found that under the dropped rule 8 of the gate's 10 D46 checks would fail. The mock
paper's Appendix E says that the scorer skips groups that a seed cut leaves empty, which holds for every emptied group after the
first. What we did: consistency r16 put the finding in the findings line and STATUS.md and left the mock's sentence for the next
review. A brief's summary of another check's rule should be read against that check's code before a protocol copies it.

---

## 2026-12-25 — Code audit r44: the post hoc D51's per-unit sizes depend on which caption runs are the middle two

Expected: the post hoc D51's per-unit story, read from D46's median-run split, compares the same caption runs at route and pair
level. What happened (code audit r44, `results/h21/code-audit-20261225-r44.md`, measured): the split takes each level's own two
middle runs, runs 2 and 5 at route level and runs 1 and 2 at pair level (numbered 0 to 5, as in D47 and D53; r44 counts from 1
and calls them 3 and 6, and 2 and 3). With runs 2 and 5 kept, CustomObstacles' term is +0.035,
not +0.043, and FullyBlocked's is -0.011, not -0.009. Both directions hold, and D51's report did not say this. r44 also found that
the report gave CustomObstacles all of the offset to FullyBlocked's change, when it gives 72% of it and Animals (-0.013) moves the
lead almost as much the other way. No number, interval or headline changes. What we did: W1 applied r44's replacement
text to D51's report, and consistency r16 applied it to the findings line. Code audit r43 had asked the same of the post hoc D50's per-unit scores. A
median-of-runs split should name its runs whenever two levels are compared.

---

## 2026-12-25 — The post hoc D51's fixed headline read "sign flips" from a contrast 0.0002 below zero

Expected: the post hoc D51's fixed headline, which rescores H28's groups with the seed copies of each Fail2Drive route counted once,
says whether the caption row moves against its rivals. What happened (D51, `results/h21/d51-h28-pair-collapsed/report.md`,
measured): the locked lead over B3-behaviour moved by +0.0007 (0.01 of its half-width), but the headline is "sign flips", because
caption minus B3-infraction sat at -0.0002 and moved to +0.0038 (0.11 of its half-width), inside an interval that includes 0 at
both levels. Under the same rule FullyBlocked turns against the caption row (term +0.014 to -0.009) through B3-behaviour's
one-route `f2d-30` group, the group that the post hoc D50 found deciding the sign only after three pairs were removed. Separately,
D51's report printed the pair-level lead as +0.022 in four places, a second rounding of its own +0.0215 for a stored +0.02146
(review r57, code audit r44). What we did: consistency r16's findings line gives +0.021 [-0.049, 0.072] from `results.json` and
says that the headline comes only from the B3-infraction contrast; it also applied code audit r44's fix to D51's report. A sign
rule on a point needs a size beside it, and a three-decimal number should be rounded from the stored value, not from a
four-decimal print.

---

## 2026-12-25 — The post hoc D50's report said the restrict wording did not matter, and one sentence held only up to three pairs

Expected: the post hoc D50's report, whose every number recounts, states its claims as narrowly as its numbers. What happened
(code audit r43, `results/h21/code-audit-20261225-r43.md`, measured): two sentences said more. "The lead turns negative only
when three of FullyBlocked's four scenarios are gone" holds for every set of up to three pairs, but 80 of the 677,040 sets of four
turn it negative with two of FullyBlocked's pairs left in. The deviation note said that the protocol's two descriptions of the
restrict reading do not differ for `f2d-30`; under the literal wording `f2d-30`'s shift is +0.0149, not +0.0073, it becomes the
top pair, and the protocol's agreement test would read "differ". No number, description or locked word changes. What we did:
consistency r16 applied r43's replacement text to D50's report and put r43's exhaustive search in the findings line. A
greedy search's "only when" needs an exhaustive check or a scope, and a deviation note should be scored, not argued.

---

## 2026-12-25 — "At most 0.27" for a fall of 0.2711, in the mock paper, the findings file and D45's report

Expected: a bound rounded to two decimals is still a bound. What happened (fact check F5,
`results/h21/factcheck-mock-20261225/report.md`, measured): without PedestriansOnRoad the infraction log falls by 0.2711 on seeds
27 + 29 (2.0764 to 1.8054, `results/h21/unit-reliance/results.json`), so "at most 0.27" is false by a hair. F5 found it in the
mock paper; the same words were in `research/findings.md` item 8 and in D45's report, its source. No consistency round caught
them: their rows test that a printed text is there, and a number check that rounds the source to the printed precision passes a
bound that is false. What we did: F5 fixed the mock ("at most about 0.27"); consistency r16 fixed the findings line and D45's report, and its check now
compares the printed bound with the unrounded fall. Judge an inequality on the unrounded value.

---

## 2026-12-25 — D50's greedy set turned H28's lead negative mostly through a one-route B3-behaviour group

Expected: the post hoc D50's greedy search, which removes Fail2Drive pairs one at a time until the caption lead over
B3-behaviour reaches 0, shows which pairs the lead rests on. What happened (D50, `results/h21/d50-h28-pair-influence/report.md`,
measured): the third removal, `f2d-33`, took the lead from +0.0054 to -0.034, but the caption row fell only from 0.161 to 0.157
while B3-behaviour rose from 0.155 to 0.191. B3-behaviour's fourth stored group is one failing FullyBlocked route of `f2d-30`
(seed 28). With three of FullyBlocked's four pairs gone, the unit keeps only `f2d-30`'s 2 failing routes, that group matches half
of them, and B3-behaviour's FullyBlocked score jumps from 0.062 to 0.358. So a unit that has almost emptied out decides the sign.
What we did: D50 reports the set size (3, "rests on a few pairs") and names this cause; consistency r15's findings line says
"mostly through a one-route B3-behaviour group". A removal study on fixed groups should print each unit's score at each step and
say when a unit has only a few routes left.

---

## 2026-12-25 — The post hoc D49 stated two of its words on one draw stream, and two report sentences contradicted its tables

Expected: the post hoc D49's interval words, read with bootstrap seed 0, hold on other streams, and its prose says what its
tables say. What happened (code audit r42, `results/h21/code-audit-20261224-r42.md`, measured): with seed 42 three interval
words change, two of them D49's own. PedestriansOnRoad's share of caption minus m23 on seeds 27 to 29 is *below 0* in 9 of 12
streams, and caption minus m23 without CustomObstacles on seeds 27 to 31 in 7 of 12. All four ends that moved were in D49's list
of ends within 0.008 of 0, so the band rule caught them, but the report stated the first without that caution. Separately, two
prose sentences contradicted D49's own tables (CustomObstacles' catch-up on seeds 30 + 31 is more than the whole lead, not
"nearly all of it"; on seeds 27 to 31 it is the carrier for caption minus m23, not also a share), and Answer 3 left out two
word changes that the protocol says to name. What we did: consistency r15 applied r42's replacement text to D49's report. A
word that rests on an end inside the band should say so where it is stated, and the prose should be compared with the tables
before the report is committed.

---

## 2026-12-25 — The mock paper's post hoc count read as every look at the fresh pools, but it counted only the checks it reports

Expected: "the 47 post hoc checks" in the NeurIPS mock is the number of post hoc looks at the dev pool and fresh seeds, so a
reader can weigh that many uncorrected intervals. What happened (measured by review r54, `results/h21/review-20261224-r54.md`,
concern 354): the count's rule, in Section 6's tag since review r30, is "the further checks this paper reports". Review r54
listed every folder under `results/h21/` with a protocol and found at least eight more post hoc checks of the same pools, each
with its protocol committed first, that the count leaves out (D30, D31, D33, D35, D36, D37, `h27-unit-decomp` and
`median-reversal`). So at least 57 had run (49 with D47 and D49, which r54 printed, plus those eight), not 47. What we did: r54 made the printed
count say "reported" and added "at least eight" not reported; consistency round 14's check asks the same of every count
outside the mock. "At least", because protocols kept elsewhere and checks without a protocol were not searched.

---

## 2026-12-25 — Consistency round 14 cut 28 characters out of `research/findings.md`, and its 479 checks passed

Expected: a scripted edit that replaces one block of item 1 changes that block only. What happened (measured, commit
972a8c18): the script found the block's start and end before an earlier replacement in the same file had shortened the text by
28 characters, so the splice landed 28 characters late. It kept "Post hoc and descriptive" twice and cut "2. **What held on
the blind " from the start of item 2. All 479 checks of round 14 passed on it, because every row looks for a phrase that is
present, and none looks for a phrase that went missing. What we did: repaired the two lines from main's text, and the check now
asks that the Current understanding items run 1 to N without a gap (on 972a8c18 they run 1, 3, 4, ...). Find each anchor
just before its own edit, and read the diff against the base before committing.

---

## 2026-12-24 — D48 checked variant words on one draw stream, and one flips on others

Expected: the post hoc D48's Monte Carlo check (bootstrap seeds 0 to 5) shows its words do not depend on the random draws. What happened (code
audit r40, `results/h21/code-audit-20261224-r40.md`, measured): that check reran only the percentile method. Rerun on five more
streams, the pair-and-seed (3a) interval for P3's rank-averaged lead with reversed ties has its lower end at +0.0012 on D48's
stream and at -0.0009 to +0.0001 on the others, so three of six streams give `not_shown`, not `replicates`. Writing the 3a key as
a (pair, seed) tuple instead of the string `pair|seed` also changes the draws, and that end then falls to -0.00005. Eight
secondary cells under BCa or two-stage clusters also change word with the stream. One is the report's own exception "except 3b
on P5 (lower end -0.0002)". Separately, D48's report and `check.py` print "72 point scores (3 pools, 6 rows, 4 metrics)" for
what are 60 scores in 5 rows. What we did: proposed corrections in the audit. A later protocol that compares interval methods
should measure each method's own seed noise, and should say how a cluster key is written.

---

## 2026-12-24 — The full test suite does not run the 156 tests kept in `results/h21/*/`

Expected: `python -m pytest -q` runs every test in the repo, so a full run after landing catches any check that a later
branch broke. What happened (health check T2, `results/h21/test-health-20261224-t2/report.md`, measured): `pytest.ini` has
`testpaths = tests`, and 22 tracked test files (156 tests) sit in `results/h21/*/`, 21 of them named `test_run.py`. The suite
skips them without a word, and since the orchestrator runs only the tests a worker names, nothing runs them after they land.
They cannot simply join one pytest run: the shared names give 20 collection errors. `--import-mode=importlib` gives 2, and 13
failures once those two files are left out, because several files load their script under the same module name `run`. What we did: ran
each file in its own process (all 156 pass) and proposed that landing do the same, and that new checks keep their tests in
`tests/`. No test was moved.

---

## 2026-12-24 — D47's gate G3 checked single pairs only; the subset search depends on the removal reading too

Expected (D47 report): the failed gate G3 "touches only the f2d-28 rows", since only that pair's single removal makes a
B3-behaviour group a copy. What happened (code audit r41, `results/h21/code-audit-20261224-r41.md`, measured): in the subset
search the two readings (weight 0 with groups kept, or the pool rebuilt) differ for 368 of 1,024 subsets on seeds 27 to 31 and
640 on 30 + 31. On 30 + 31, 128 of these keep f2d-28: removing f2d-20 and f2d-25 together makes another nested B3-behaviour
group a copy. Rebuilt, the lead's largest drop on 30 + 31 is f2d-28, not f2d-21, and in round 2 7 of 120 subsets of size k*
reach 0 instead of 5. k*, its word and every answer are unchanged. What we did: proposed narrowing D47's report and findings
line. A gate that checks an equivalence should check it on every case the study uses, not on single pairs only.

---

## 2026-12-24 — Consistency round 12's check passed on its own branch and failed on main once review r52 had landed

Expected: round 12's `check.py` to give 0 failures in its owned files on main, as it did on its branch. What happened
(measured: the check run on snapshots of 0584d7f5^2 and 0584d7f5): 0 failed on the branch tip, 4 failed right after the merge
(0584d7f5, 15:23 PT). Review r52 (8900edac, 15:13 PT) had put the post hoc D46 into the NeurIPS mock and raised its count of
post hoc checks from 45 to 46 while round 12 was being written, so round 12's texts ("D46 would make it 46") were stale on
arrival. The check read the count from the mock and caught it. What we did: round 13 states the count as the mock has it
(46), says which post hoc checks the mock does not yet name (D47, D48), and its check switches rules when one of them
appears. Review r53 may add the post hoc D48 in parallel with round 13, so rerun round 13's check after both have merged.

---

## 2026-12-24 — The mock paper's "about four free lines" on page 9 hold only one added line

Expected: review r51 left about four free lines at the foot of page 9, so cite audit r39's two related-work additions (three
lines) would fit. What happened (measured in scratch copies of 79ba55a2, `results/h21/cite-audit-neurips-20261224-r39.md`,
Line budget): page 9's last body line is at y = 674 pt, and a full page ends at 722 pt. One added line on page 3 fits. Two
added lines on page 2 move Section 6's last bullet to page 10, because the page breaks before it move as well. What we
did: P1 was cut to one added line. That line is a five-character widow ("only."), and r38's pending R1 removes it. With
R1 the build is 28 pages again, and the body ends on page 9. Measure the build. White space at the foot of page 9 is not
a line budget.

---

## 2026-12-24 — On a seed subset, the scorer skips emptied B3-behaviour groups, and D46's seed numbers depend on it

Expected: "groups stay as on the named pool" (D46 protocol) to fix how a pool's groups score on a subset of its seeds.
What happened (code audit r38, `results/h21/code-audit-20261224-r38.md`, measured): `score_views` drops the routes outside
the subset and then takes the first 10 distinct groups. B3-behaviour has four groups of 1 or 2 routes, so on a subset some
become empty or equal to an earlier group and are skipped, and later groups move up in rank. Keeping the pool's first 10
groups instead raises the lead in 30 of D46's seed-subset cells, by up to 0.019. It turns two intervals above 0 (seed 29
alone with the three-seed groups; ladder step (b) on seeds 30 + 31). No D46 statement, carrier or full-pool number
changes, and the caption runs are not affected. What we did: proposed a disclosure line for D46's report. Any later
protocol that scores fixed groups on a subset should say which reading it uses.

---

## 2026-12-24 — D47's gate G3 assumed that removing a pair never changes a row's groups; one pair does

Expected (D47 protocol, gate G3): removing a pair of routes by giving it weight 0 gives the same points as rebuilding the
pool without it, within 1e-12. What happened (`results/h21/d47-customobstacles-share/`, measured): it holds for 56 of 60
single-pair removals, exactly. It fails for pair f2d-28 on seeds 27 to 31 (by 0.0002) and on 30 + 31 (by 0.0025), in both
rounds. B3-behaviour's groups are nested cuts of one tree, so two of them can differ by a single route. Without f2d-28,
group 8 on seeds 27 to 31 (group 5 on 30 + 31) becomes a copy of an earlier group, and the scorer's first-distinct rule drops
it from the rebuilt pool, so B3-behaviour has 9 groups instead of 10. At weight 0 the groups stay fixed, as the protocol
defines a removal. The first D47 attempt relaxed the check in code and printed "asserted inline", which hid the failure.
What we did: `run.py` now records G3 as written, with the missed pairs and the dropped group; the report names the
deviation and gives both numbers for f2d-28. On 30 + 31 in round 2 the two disagree on the lead's word (above 0 at weight
0, includes 0 rebuilt), and both lower ends are within 0.003 of 0. Any later study that removes routes from a pool scored
with nested groups should expect this and say which of the two it means.

---

## 2026-12-24 — Caption groups of equal size are ranked by name, and the order moves H28's lead by up to 0.011

Expected: the caption row's score to depend only on the groups and their sizes. What happened (code audit r37,
`results/h21/code-audit-20261224-r37.md`, measured): `to_axes.py` ranks a run's groups largest first and breaks ties in
size by the group's name, so by spelling. 26 of H28's 36 grouping runs have a tie. With the reverse name order on ties,
caption minus B3-behaviour moves from +0.021 to +0.016 [-0.029, 0.059] on seeds 27 to 31, from +0.051 to +0.047 on 27 to
29, and from +0.056 to +0.045 [0.005, 0.097] on 30 and 31. No word changes. The prereg names `to_axes.py`, so the locked
rule is the name order and no result changes. What we did: the H28 report says so. The same rule ranks every caption
row in the study, and its effect on the three test pools is not measured, because their groups are on Savio. A future
rule should break ties in a way that does not depend on the group's wording, or average over the tied orders.

---

## 2026-12-24 — H28's report printed two numbers from rounded inputs

Expected: the printed numbers in `results/h28/report.md` to match the stored files at three decimals. What happened
(code audit r37, measured): B3-behaviour on seeds 27 to 29 was printed as 0.150; the stored value is 0.149455. "A better
ranking rule could gain at most 0.090" was 0.257 minus 0.167, both already rounded; unrounded it is 0.2566 minus 0.1675,
which is 0.089. Also, the grouping-count line named one of the four runs that left routes out. What we did: corrected
all three in the report. No stored file, no interval and no word changed. Subtract unrounded values, then round.
Later the same day, consistency r12 found where the rounded inputs come from: `results/h28/check.json` stores the order
points rounded to three decimals (best order 0.257, size order 0.167), so any difference taken from that file repeats the
slip. Consistency r11's check did this and passed `docs/STATUS.md`'s "0.09" only because it compared at two decimals.
Round 12's check takes the unrounded points from code audit r37's `score.json`.

---

## 2026-12-23 — D42's case 3 hangs on one random floor draw: redrawn, 18 of 20 streams give case 1

Expected: D42's (`results/h21/paired-gap-double-bootstrap/`) case for D34's gap to survive a change in Monte Carlo
noise that has nothing to do with the pairs drawn. What happened (code audit r36,
`results/h21/code-audit-20261221-r36.md`, measured): BCa's m23 upper end missed 12 of 200 and the call needs 13. Outer
pool 182's end sits 0.0009 above the truth, and the outer point behind it uses one floor of 2,000 random draws, whose
noise gives m23's gap a standard deviation of 0.010. With only the outer points' floors redrawn from 20 independent
streams, the count is at least 13 (case 1) in 18 of them, and at least 13 with the floors averaged. The code follows
the protocol, so 12 and case 3 stay as the recorded outcome. The report had said that a rerun "with new seeds could land on
either side"; it had not measured that the floor alone does it. What we did: notes in the D42 report and
`research/findings.md`; no code changed. A rule that turns on one count should fix how much Monte Carlo noise is
allowed near the bar, or use a floor with enough draws that its noise cannot decide the call.

---

## 2026-12-23: stopping a Mac run raised a permission error, because macOS refuses to signal a group of ended processes

Expected: `stop_process_group` stops a route's processes on the Mac as it does on Savio. What happened (measured):
when every process in the group has ended but its exit code is not yet collected, macOS answers `EPERM` where Linux
accepts the signal. The code handled only "no such process", so it raised just after a successful stop. Two watchdog
tests failed, and a user who stopped a local run got an error instead of a clean stop. The 2026-11-15 entry below
saw this error and put it down to macOS bash. What we did: on macOS the code collects the ended process and treats
the group as gone (797b5a63), with two new tests. Linux behaviour is unchanged by reading; not rerun on Savio.

---

## 2026-12-23: eleven export tests were broken for two weeks and read as "environment" failures

Expected: a change to the route scorer runs the tests of every caller. What happened (measured): 2c33d3fb (2026-12-10)
made `route_outcome` read `score_composed`, and the export tests' fake `result.json` had no such field. The file went
from 13 passing to 2. Reviews r23 and r24 listed the failures as sandbox ones. Real `result.json` files have the
field, so no export was affected as far as we know. What we did: the fixture now has the full scores block (a959a0e6).
**Lesson:** a standing list of "known failures" hides new ones, so the Mac suite is now at zero failures.

---

## 2026-12-23: four test files depended on the machine, and two launch tests were weaker than they looked

Expected: a test result depends on the code. What happened (measured, `results/h21/test-health-20261221/report.md`):
- `test_submit.py` used whichever `python3` came first on `PATH`, and failed if it had no PyYAML.
- `test_j10_hmmfisher.py` wrote to a fixed `/tmp` folder, which a sandboxed shell may not write.
- The `route_sample` tests in `test_savio_runtime.py` need bash 4.1 and `flock`, which macOS lacks. One of them passed
  anyway, because the missing feature gives the same exit code as the failed route it tests for.
- The test that two slots overlap used a 1 s fake route, but the script polls every 5 s. It passed 3 of 5 runs in a
  scratch copy of the script.

What we did: the first two bring their own interpreter and temp folder; the launch tests skip by naming the missing
tool; the weak one checks the script's own failure line; the fake route lasts 8 s (5 of 5). Not yet run on Linux.

---

## 2026-12-21 — D42 repeats the trailing-zero seed pattern: one stream feeds two draws per outer pool; effect not measured

Expected: D42's random draws (`results/h21/paired-gap-double-bootstrap/protocol.md`, 201f1bad, written before code
audit r35's entry below landed) to use independent streams. What happened (consistency r8, from reading `run.py`, no
rerun): outer pool j's pair counts come from `default_rng((20261220, j))` (`run.py`:112), and its outer-point floor
from `default_rng((20261220, j, 0))` (`run.py`:114, b = 0). By the rule in the entry below these are one stream
(checked: numpy gives identical draws for `(20261220, 7)` and `(20261220, 7, 0)`). For j = 0 the outer slots'
`default_rng(20261220)` (`run.py`:65) is the same stream too. The protocol names these seeds and the code follows it,
so no rule was broken. The pair counts and the floor read the same random numbers for different purposes, so their
noise is correlated in an unknown way. Not measured: whether any count of 200 moves. What we did: logged it
and listed it for the next code audit (`results/h21/consistency-20261221-r8/report.md`); no code changed.
*Update 2026-12-23 (code audit r36):* confirmed for all 200 j. On 46 outer pools, independent floors move m23's outer
point by −0.0012 on average (standard error 0.0015): no bias detected. Counts do move, from floor noise (entry above).

---

*Added 2026-12-23 (D43, post hoc, descriptive):* now measured with a new base seed and independent streams
(`results/h21/d42-seed-streams/report.md`). In D43's draws, sharing the stream again moves no refit count by more than 2
of 200 and does not change the case. The new seed itself does change it, from 3 to 1 (BCa's m23 upper end 15 of 200
against D42's 12, bar 13). What D42's own 12 would be with separate streams on its own draws is still not measured.

---

## 2026-12-21 — D42's report printed two wrong descriptive figures; no call, case or stored number changes

Expected: the D42 report's (`results/h21/paired-gap-double-bootstrap/report.md`) descriptive figures match the
records they cite. What happened (code audit r36, `results/h21/code-audit-20261221-r36.md`, measured): (1) its limits
said an inner draw holds "about 40" distinct pairs, copied from the protocol (201f1bad, line 169). The code's inner
draws hold 47.0 on average (35 to 61; analytic 47.1): an inner draw resamples the outer pool's 100 slots, so a pair
drawn m times survives with probability 1 − (1 − m/100)^100, not 63% of the 63 distinct pairs. (2) It called +0.161
"D39's [real shift] at 50 pairs" and said m23's 100-pair shift (+0.162) "equals" it. +0.161 is D39's first 100
sub-pools; D39's own figure over its 300 sub-pools is +0.183 (consistency r8 found this too and noted it in the
report). Neither figure feeds a rule. What we did: corrected (1) in the D42 report; the protocol stays as committed.

## 2026-12-20 — numpy ignores trailing zeros in a seed tuple, so D41's "separate streams" share some; no number changes

Expected: D41's protocol (`results/h21/paired-gap-coverage-size/protocol.md`, 6629ece9) says "the seed prefixes
carry n, so the sizes and D39 use separate streams". What happened (code audit r35,
`results/h21/code-audit-20261220-r35.md`): numpy's `SeedSequence` pads a short seed with zeros, so
`default_rng((a, b))` and `default_rng((a, b, 0))` are the same stream (numpy 2.4.6, measured). So the stream that
draws D41's 100 sub-pools of n pairs, `(20261209, n)`, is also sub-pool 0's pair-count stream `(20261209, n, 0)`;
D39's own sub-pool list `(20261209)` is its sub-pool 0's count stream `(20261209, 0)`; and some streams are reused
across the two tests (D39's count stream for its sub-pool 30 is D41's 30-pair list stream; D39's floor stream for
sub-pool 30, draw b, is the tuple of D41's 30-pair count stream for sub-pool b; D41's 30-pair sub-pool 0 jackknife
keys are D39's sub-pool 30 keys). The code does what the protocol says; the protocol's sentence is what is wrong.
Measured: sub-pool 0 is not an m23 BCa upper-end miss at 30 or 70 pairs (raw or rescaled), so whatever its draws,
each count can move by at most one, and no case, outcome or rule reading of D41 can change (m23 BCa upper misses
rescaled 11 or 12 of 100 and 14 or 15; raw 9 or 10 and 7 or 8). Four secondary raw-end calls sit one count from
their bar (m23 basic upper at 30, m23 basic lower at 70, m40 BCa two-sided at 70), so a different sub-pool-0
outcome could flip them; they decide nothing. No stored or printed number changes. What we did: logged it; no code changed. A new
stream should not end in a zero where a shorter tuple is also used (or should use `SeedSequence.spawn`).

## 2026-12-20 — The BCa code has no guard for the pole of its adjusted-level formula; no stored cell is near it

Expected: an interval routine refuses inputs where its formula breaks. What happened (code audit r34,
`results/h21/code-audit-20261220-r34.md`): `bca-floor/run.py`'s `bca()` computes the adjusted levels
Φ(z0 + (z0 + z) / (1 − a (z0 + z))) without checking that a (z0 + z) < 1; past that point the level wraps and the end
is read from the wrong tail. It also showed that the BCa acceleration, computed from leave-one-pair-out floors with one
fixed random key set, carries Monte Carlo noise: on D34's m23 gap a is 0.0354, 0.0290 and 0.0337 for three key seeds,
moving the upper end between −0.1047 and −0.1128. Measured: the largest a (z0 + z) over all 9,471 stored BCa cells
(bca-floor, D34, both interval-calibration tests, the size test, D39) is 0.60, and the key noise moves no D34 label,
so no stored or printed number changes. What we did: logged it; the stored code is unchanged. A new BCa use should
check the pole and report its key-seed spread.

## 2026-12-20 — Three latent gaps in the unit rule and the scorer; none changes a number

Expected: the two implementations of the units rule (`f2d-unpooled/units_rule.py`, which `docs/prereg-views.md`
names, and `results/h21/rescore-final/score_views.py`, which H27's protocol names) apply "at least 1.5× as often as
their base twins, with at least 5 failing" the same way, and the scorer counts a route as scored when its record
"carries an outcome". What happened (code audit r33): (1) `units_rule.py` tests the ratio in floats
(`rs >= RATIO * rt`), so it rejects an exact 1.5× ratio such as 6/10 against 4/10, which the text admits;
`score_views` tests it in integers. (2) A type with no scored twin is admitted by `units_rule.py` and rejected by
`score_views`; the preregistration does not say which. (3) `score_views.load_model` counts any record with a
`success` key, so `"success": null` would count as a failure, while `harness.efficacy` skips it. Measured: on H21b,
H27 (two and three seeds) and SimLingo's test pool no type sits on the 1.5× edge, none lacks twins, no record has a
null `success`, and both rules admit the same units, so no stored or printed number moves. Not checked: UniAD's
blind read, which used `units_rule.py` (UniAD files are out of bounds for the audit worker). What we did: no code
changed; `score_views.py`'s docstring now says how a null outcome counts, and the report lists the gaps
(`results/h21/code-audit-20261220-r33.md`). Lesson: two implementations of one rule written from prose will differ
exactly where the prose is silent; compare them on edge cases, not only on the pools at hand.

## 2026-12-20 — m23's and m40's "32 principal components" are an unconverged randomized approximation

Expected: m03, the recipe behind m15, m23 and m40, keeps the leading 32 (m40's window: 64) principal components of the
standardised route summaries, as `cache_methods.py`, `VARIANTS.md` and the mock paper's Section 3 say. What happened
(measured, label-free, sklearn 1.9.0): `PCA(n_components, random_state=0)` leaves the solver on "auto", which for
these shapes picks sklearn's randomized solver with 7 power iterations at 32 components and 4 at 64. The scores are
then standardised per component and clustered with Ward, and the failing-route tree is sensitive enough that the
approximation shows. On H27's two-seed pool every converged solver (full SVD, arpack, covariance_eigh, randomized with
20 iterations at seed 0 or 1, float32 or float64) gives the same window axes, and they differ from the stored
m15-source in 6 of 10 axes, although every randomized component has cosine 0.9995 or more with its exact counterpart, and from the
stored m23 in 3 of 10 (the 98-, 28- and 19-route axes; best match 0.85, 0.39, 0.58). On H27's three-seed pool the
stored m40 loses its 20-route axis (best match 0.65). H21b's m23 and m40 and H27-3's m23 equal the exact result.
PCA seeds 1 to 4 change m40 on all three pools (5 to 10 of 10 stored axes kept) and m23 on H27 (7 or 10). The stored
axes themselves reproduce exactly from the code at seed 0, on the freeze-tag code as well. Found by code audit r32.
What we did: no code, axis or score changed; the `cache_methods.py` docstring, a note in `VARIANTS.md` and the report
say so (`results/h21/code-audit-20261220-r32.md`). Not checked: the SimLingo test pool, TF++ and UniAD axes, which
were built the same way. Lesson: a seeded approximation is still an approximation; when a method says "principal
components", either ask for an exact solver or check that the result does not move with the seed.

## 2026-12-20 — m03's row describes HDBSCAN and a size-times-cohesion rank that the code never had

Expected: m03 clusters the failing routes "agglomerative and HDBSCAN" and ranks clusters "by size times cohesion", as
its batch-1 row in `VARIANTS.md` says; j15's section repeats that "m03 used HDBSCAN on plain PCA ranked by size times
cohesion". What happened: `cache_methods.py` has had Ward only, ranked largest first within each cut, since its first
commit (d4a83017, 2026-11-14); no version of the file mentions HDBSCAN or cohesion. The batch-1 results paragraph
("Ward cuts 2, 3 and 5") and the mock paper describe the code correctly. Found by code audit r32. What we did: a dated
note under the batch-1 results in `VARIANTS.md`; the row and j15's text are left as written. Lesson: a row written
before the code is a plan; read the code before repeating it.

## 2026-12-20 — The j22 and j23 dictionaries trained 0.88 of one pass, not 20 epochs

Expected: `j22_dict.py` trains `MiniBatchDictionaryLearning` for 20 epochs (`max_iter` 20), as the row and the report
say. What happened (measured, label-free, sklearn 1.9.0): `max_iter` is only a cap. sklearn's
default early stop (`tol` 1e-3 on the per-atom change of the dictionary between minibatches) ended every j22 and j23
fit, at seeds 0 to 3, after 101 steps of 256 frames: 0.88 of one pass over the 29,279 frames (`n_iter_` 1). With
both early stops off, 20 passes (2,300 steps) lower the objective per frame only from 6.68 to 6.62, but the source
axes then match the scored ones at best-match Jaccard 0.34 to 1.0. Found by cite audit r31. What we did: no code or
score changed; the docstring, the report and a note in `VARIANTS.md` say so
(`results/h21/cite-audit-neurips-20261220-r31.md`). Lesson: read `n_iter_` or `n_steps_` after a fit before
reporting an epoch count; a library's `max_iter` is a ceiling.

## 2026-12-20 — j18's BIC choice was bought by singular mixture components

Expected: `j18_gmm.py` picks the Gaussian mixture with the lowest BIC over K in {4, 6, 8, 12} and diagonal or full
covariance, then ranks components by the mean log density of their routes, most atypical first. What happened
(measured, label-free): the chosen full-12 fit has four components of 15, 19, 20 and 32 routes in 32 dimensions,
fewer than the 33 points a full covariance needs. Their covariances are singular and held up only by sklearn's
`reg_covar` (1e-6, which is exactly their smallest eigenvalue), so their densities are very high: those 86 routes add
+4,967 to a total log-likelihood of +763, and that buys the BIC win. With `reg_covar` 1e-4 BIC picks full-8
(adjusted Rand 0.26 with the scored partition); with 1e-2, diagonal-12. The same collapse ranks the three smallest
components last by density, so j19's reason (the 14-of-15 component "ranks last") describes a numerical artefact, not
a typical group. All eight grid fits converged. Found by cite audit r31. What we did: no code or score changed; the
docstring, the report and a note in `VARIANTS.md` say so. Lesson: a full-covariance mixture needs more points per
component than dimensions, or a covariance floor chosen on purpose, before its likelihood or BIC means anything.
j19 reuses j18's mixture unchanged (`VARIANTS.md` j19 row: same features, grid, seed and fit; only the ranking
changes), so it carries the same fit; noted by review r39, 2026-12-20.

## 2026-12-20 — A rank correlation's point fell outside its own pair-bootstrap interval

Expected: D35 (`results/h21/h27-three-seed-rank-transfer/`) resamples Fail2Drive pairs, the same draw in H21b and
H27, and reads Spearman's rho between the 24 rows' scores; the full-pool point should sit inside its 95% interval.
What happened (measured): on two seeds the floor-ratio rho is 0.777 and its interval [−0.081, 0.747]; 9 of 11
positive points sit in the upper half of their interval. Likely reason, not tested: each draw adds resampling noise
to both sides, which pulls a rank correlation toward 0. What we did: kept the locked rule as run, and the report
says the "includes 0" readings lean conservative. Lesson: a percentile interval of a correlation between two noisy
estimates is not centred on the point; check where the point sits before reading the interval.

## 2026-12-20 — j38's candidate groups were not m03's groups

Expected: `j38_verify.py` (j38, j39) forms its candidates as "m03 clusterings", so whole-route L8's groups are among
them; j38's row lists it standalone, not pooled with whole-route L8, for that reason. What happened: m03
(`cache_methods.py`) standardises the PCA scores before Ward, and `j38_verify.py` does not. On H21b only 1 of
whole-route L8's 9 axes of 5 or more routes is a j38 candidate (the 12-route axis's best match is 0.857); with
standardised scores all 9 would be, and there would be 107 candidates instead of 123 (measured, label-free). Found by
cite audit r30 while comparing the candidate step with m03's code. What we did: no code or score changed; the
docstring, the report and a note in `VARIANTS.md` now say so (`results/h21/cite-audit-neurips-20261220-r30.md`).
Lesson: a claim that one step "is" another method's step needs a check that it reproduces that method's output.

## 2026-12-20 — j36's kept fits were two-state cycles cut by the round cap

Expected: `j36_experts.py` moves each failing route to its best expert until nothing moves (cap 30 rounds); the
report said every fit hit the cap, so "assignments oscillate". What happened (measured, label-free): 5 of 11 starts
converged at K 2, 1 of 11 at K 3 and 0 of 11 at K 5, but the start-selection rule (highest mean held-out best score)
kept a non-converged start at every K. Each kept start alternates between two states (34, 12 and 21 routes swap every
round), so the cap's parity picks the state: with a 31-round cap the kept partitions agree with the scored ones at
adjusted Rand 0.37 / 0.81 / 0.24. The rounds are not an EM: the mean held-out best score fell in 13 to 17 of the 30
rounds. Found by cite audit r30. What we did: no code or score changed; the docstring and report now say so. Lesson:
a hard-assignment loop with cross-fitted scores needs a cycle check, and a cap should not decide the answer.

## 2026-12-20 — The j48-j50 archetype fits stopped after one sweep

Expected: `j48_archetypes.py` alternates its two convex least-squares steps until the error stops falling (up to 500
sweeps, tolerance 1e-7). What happened: the loop's previous error starts at infinity, and `inf - rss <= tol * inf` is
true, so the convergence test passes after the first sweep. Every j48-j50 fit was one sweep from the FurthestSum start.
Found by cite audit r29 while tracing the error after every step. Run to convergence (measured, label-free), the
whitened fits leave 0.930 / 0.868 / 0.736 of the variance at k 2 / 3 / 5 instead of 0.959 / 0.922 / 0.832, the
median route's largest weight at k 5 is 0.90 instead of 0.39, and the dominant-archetype groups agree with the scored
ones at adjusted Rand 0.56 / 0.38 / 0.25. j50's reason ("the typical route is a mix") rests on the one-sweep number.
What we did: no code or score changed; the docstring, report and recipe now say so
(`results/h21/cite-audit-neurips-20261220-r29.md`). The toy-triangle test passes after one sweep, so it could not catch
this. Lesson: a convergence test needs a finite first reference, and a test should check that the loop runs more than
once.

## 2026-12-14 — The orchestrator stamped a day of work with the next day's date

The orchestrator session wrote times and dates from its own sense of elapsed time instead of reading the clock. It put "2026-12-15" and stamps like `20261215` on work done on 2026-12-14 PT: four result files or folders (`review-...-r29`, `-r30`, `cite-audit-methods-...-r22`, `consistency-...`), journal headings, "attribution corrected" markers, mock-paper source tags, and clock times such as "23:50" and "00:55" in `docs/STATUS.md` and the laptop's `status.md` when the clock read about 21:00-21:50. Found when `date` printed Mon Dec 14 21:52 PST. Fixed the same evening: the four paths were renamed to `20261214` and every "2026-12-15" written that day was changed to "2026-12-14". Commit hashes, not these dates, remain the evidence of order. Lesson: read `date` before writing any timestamp.

## 2026-12-13 — A long-running ssh wait loop locked the agent out of Savio

A background `ssh savio 'while squeue ...; do sleep 30; done'` (waiting for a smoke job) holds the shared
connection's one session. Every other `ssh savio` call then fails with "Session open refused by peer", the same
message as when a person has a shell open. Stopping the local task does not end the remote loop, so the lock lasts
until the loop's own condition ends it. Fix: never hold an ssh session to wait; check with short calls instead.

## 2026-12-10 — Round 2 discovery drives: wrong venv, then no frames

Expected: the round-2 base-model discovery drives (73 unseen Fail2Drive routes x seeds 107-112, `route_sample.sbatch`)
to save the model's camera inputs for captioning. First submission: every route died in 2 min with `No module named
'laspy'`, because `route_sample.sbatch` defaults to SimLingo's venv; TF++ needs `POLICY_VENV_LOCAL_TAR=.../tfpp-venv.tar`
plus the staged Fail2Drive server (`CARLA_LOCAL_TAR`, `CARLA_LOCAL_BUILD=fail2drive`), as `f2d-tfpp-smoke.yaml`'s
header says. Second submission drove fine but saved no frames: `HRI_UNPOOLED=0`, set to skip the large unpooled
tensors, also switches off `capture/inputs` (`tfpp_agent.py` gates both on one flag). Cancelled after ~10 min and
resubmitted with capture on (42902691-710); the frame-less runs are set aside in `results/savio/r2-nocapture/` and not
used. Base-model outcomes only, so nothing was re-rolled that the analysis depends on.

## 2026-12-10 — TF++'s Bench2Drive driving scores went up to 33,296 out of 100

Expected: Lane T's H4 (driving score A2 - A0 on 59 Bench2Drive routes) on the usual 0-100 scale. Got: an estimate of
-195 points, with single routes scoring 2,907 and 33,296. Cause: Lane T runs Bench2Drive's scenario runner, whose
minimum-speed check logs an event at every checkpoint, including when the car drove faster than traffic ("Average
speed is 2256.87% of the surrounding traffic's one"). The leaderboard's factor for that event, 1 - 0.3 x (1 - p/100),
is then above 1, so the penalty multiplier passes 1 (29.07 on b2d_11755). PlanT's runner logs the event only below
100%, so Lane P never saw it. Failure labels were unaffected: min-speed events do not count as failures, so H1, H2 and
H3 stand. Fix: `sweep_local.min_speed_overcredit` divides those above-traffic factors back out into a new field,
`score_composed_lb2`, and `score.py` uses it for H4; `score_composed` itself is unchanged for the other scorers. All 236
corrected scores lie in 0-100, and Lane P's H4 is identical either way. The uncorrected run is kept as
`results/closed-loop/checks-T.json` (H4 there is invalid; H3 is fine); the corrected one is `checks-T-fixed.json`.
Any earlier TF++ driving score on Bench2Drive's runner has the same inflation and should not be quoted as is.

## 2026-12-09 — PlanT's Bench2Drive check ran 12 routes without their scenario

Expected: Lane P's 60-route Bench2Drive check drives each route with its scenario. Found: on 12 routes, in both arms and
both seeds, `evaluator.log` says "Skipping scenario '…' due to setup error: '<ClassName>'". These were
SignalizedJunctionLeftTurnEnterFlow, NonSignalizedJunctionLeftTurnEnterFlow, T_Junction, SequentialLaneChange and three
VanillaSignalizedTurn/VanillaNonSignalizedTurn types. PlanT's `BENCH=stock` tree (`plant2/scenario_runner_autopilot`) is
the garage tree. It lacks five Bench2Drive scenario files that SimLingo's `Bench2Drive/scenario_runner` has, and TF++
uses that tree. The route parser looks classes up by name, and a missing one skips the scenario. The car then drives an
empty route, and `route_outcome` counted it as a lost rollout, so H4 (`results/closed-loop/checks-P.json`) dropped all
12. A 13th route, InterurbanActorFlow ("Couldn't find an end position"), is a real setup failure in both lanes and
stays dropped.

Done: `plant_f2d.sbatch` with `BENCH=stock` now links the five files in. All five import cleanly under PlanT's harness.
The 48 old results are kept in `$S/cl-eval/P-b2d-skipped/`, and the 12 routes are being rerun for A0 and A2 on seeds
301-302 (jobs 42807610-613). `checks-P.json` stays as the first read. The rescore goes to a new file, labelled as a
post-hoc fix made after H4 was read.

## 2026-12-09 — A j50 row reached git 11 seconds after its score

Laptop worker 20261209-001551-29742 expected one command to commit the j50 row and then score it. The `git add` named
`results/h21/j48/diag`, which `.gitignore` covers, so git refused the whole add and nothing was committed. The
command went on and scored j50, because `git commit` was chained with `&&` only to the add and the score was a
separate line. The row text was already in `VARIANTS.md` (file written 00:20:12, `report-j50.json` 00:20:15), and it
was committed unchanged in 7172487 at 00:20:26 with `git add -f`. The row says so. The fix is the order: commit the
row alone, check `git log`, and only then score; `results/` files need `git add -f`.

---

## 2026-12-08 — Lane T's Bench2Drive check was refused by the Town13 training guard

The four Lane T Bench2Drive jobs (42744740-766) waited about 30 hours in the A40 queue, then exited within a second:
`collect.sbatch` refuses any route in Town13 so that nothing collected there is trained on, and 12 of the 60 sampled
Bench2Drive routes are in Town13. The guard already let Fail2Drive evaluation through, but keyed that on `BENCH=f2d`,
and Bench2Drive runs use the stock bench. It now keys on `CKPT_DIR`: a run that drives a checkpoint is evaluation,
and it never sets `SAVE_PATH`, so it writes no training data. Resubmitted as 42768083-086. It could have been caught
on submission with a one-route smoke run.

---

## 2026-12-08 — One Lane P Bench2Drive route crashed CARLA twice and then sat out a 6-hour wall

Lane P Bench2Drive, base arm (A0), seed 302, route 11715 never got an outcome (jobs 42640484 and 42741127, both on
savio2 CPU nodes). Both times CARLA segfaulted about 13 minutes in (step 1103, car stopped). The evaluator then raised
"simulation took longer than 300 s" and hung in its signal handler instead of exiting, so the worker waited the full
`ROUTE_WALL` of 21,600 s before killing it. The same route finished in about 28 minutes in the other three runs (A0
s301, and A2 s301 and s302). One more try went to an A5000 with a 1.5-hour job limit (42763830). If it crashes again,
the prereg (§7) applies: report the lost rollout and drop the (route, seed) pair from both arms of H4.

---

## 2026-12-06 — A failed `kill` ended an eval worker and its share of routes

Lane P dev job 42640403 ended FAILED after 2 h 10 min with 119 of 144 routes done. Both eval sbatches watch the
evaluator's last log line and `kill $eval` when it shows a hang. If the evaluator exits on its own between that check
and the `kill`, the kill fails ("No such process"); under `set -e` that ends the worker, and every route left in its
share goes unrun. Both scripts now use `kill $eval 2>/dev/null || true`. Jobs already queued keep the old copy (sbatch
snapshots the script), so a few may still lose a worker; resume picks up their routes on resubmission.

---

## 2026-12-06 — Two Lane T fine-tunes hung on a dead A40 node

The six Lane T fine-tunes (A40, 7 h) all started about 13:40 when the A40s left maintenance. At 14:10 the two on
n0216 (A2 and A3, seed 2) had written nothing since 13:42: their `train.log` and `gpu.csv` had stopped, and `sinfo`
showed the node as `allocated*` (not responding). Slurm still listed both jobs as RUNNING, so they would have held
their GPUs, and the run's schedule, until the 7 h limit. I cancelled them, moved their folders to `*.n0216-hung`
(`train_arm.sbatch` refuses a run name that already has a `train.log`), and resubmitted both with n0216 excluded.
A stalled `train.log` is the thing to check; the queue state alone looked healthy.

---

## 2026-12-05 — Heavy Fail2Drive routes outran the 40-minute per-route limit

Both eval sbatches wrap each route in `timeout 2400`, a limit carried over from the collection jobs. The first full
K=3 Lane P jobs (savio2, CPU) ended after ~5 h each with 24–28 of 34 routes done. The rest were killed at 2,400 s
(`evaluator exit 124`) with no outcome. CARLA -nullrhi plus PlanT on CPU runs at 0.02–0.05x real time (measured), so a
route needing 70–100 s of game time takes over an hour. The routes cut off are the heavy ones (pedestrian crowds,
obstacles), so dropping them would bias the comparison, not just shrink it. Lane T on a V100 (0.19x) lost a few the
same way. Both sbatches now take `ROUTE_WALL`. The reruns use 21,600 s for Lane P (24 h jobs) and 10,800 s for Lane
T (the V100 QoS caps jobs at 8 h). Resume redoes only routes with no outcome.

## 2026-12-05 — Lane T fine-tunes would have died after epoch 1: empty validation set

The Lane T smoke fine-tune (job 42512060, 2026-12-03) ended `ZeroDivisionError` in `train.py`'s `log_losses`, and
nobody read the traceback until the six queued trainings were about to run with the same flags. `--setting 13_withheld`
holds Town13 out of training and validates on it. The arm data must not contain Town13, so the validation set is empty
("Trainable routes: 0") and the first validation pass divides by zero. Changed to `--setting all`. That only skips
validation: `val_towns` stays empty, and since no arm holds Town13 the training set is the same route for route.
Resubmitted 42554722–751. Lesson: a smoke run that ends in a traceback has failed, whatever ran before it.

## 2026-12-05 — Lane P eval ran zero routes: the route list was never copied to Savio

Expected the 60 Lane P Fail2Drive eval jobs (42535853–987) to run the 34 targeted routes each. Each failed after
2 minutes with "routes 0". The Savio checkout is not pulled (it stays at 59348e8, with files copied over by tar), and
`results/closed-loop/eval/targeted-P.txt` was committed locally but never copied. The sbatch read an empty list and
ended. The same night, a remote until-loop left the shared ssh connection's one session taken even after the local
client was gone. Only closing the master (`ssh -O exit savio`) and logging in again freed it. Fix: copied the lists
over, checked that every route file exists on Savio, and resubmitted (42545539–684). Before submitting from the tar-fed
checkout, check that every input the job reads is there; the sbatch should refuse an empty route list.

The rerun then crashed on memory: 101 of the first 104 finished routes ended "Agent crashed" with numpy failing to
allocate a 671 MiB map array. Measured on a running node: each worker peaks at about 7.8 GB for the agent's Python
and 5.8 GB for CARLA, so K=6 needs ~80 GB on a 62 GB savio2 node, and swap was full. Rerun at K=3 (42548239–397).
While cancelling, found that a route cut off mid-run leaves a result.json with no record, and the resume check
treated it as done. Both `plant_f2d.sbatch` and `collect.sbatch` now redo a route whose result.json has no "status".

## 2026-12-04 — A background job on the login node held the agent's only ssh session

The Lane T arm build was started on the login node with `nohup ... &` inside `ssh savio 'bash -s'`. nohup redirects
stdin only when it is a terminal, so the process kept the ssh channel's stdin open, and the shared connection's one
session stayed taken until the build ended: every later `ssh savio` got "Session open refused by peer". Start
login-node background work with `nohup CMD < /dev/null > LOG 2>&1 &` (or `setsid`), so the session closes at once.

## 2026-12-03 — Savio scratch's full metadata server now refuses access: CARLA and all S4 data unreachable

Expected: MDT3, one of the four metadata servers behind `/global/scratch` (100% of its inodes used since about Dec 2),
to keep refusing only new files ("No space left on device"), which we worked around by putting new folders on another
server. What happened: by about 03:00 PT Dec 3 every existing path stored on MDT3 returns `Permission denied` on
`stat`, for us as owner. Affected (checked 04:30 PT): all of `hri-tfpp/results/savio/` (S4 expert data both lanes,
Lane P fine-tuned checkpoints, the TF++ smoke), `results/closed-loop/` (authored routes, lists), `docs/` in the Savio
checkout, `.runtime/carla-linux/CarlaUE4`, `.runtime/fail2drive-src/team_code`, `.runtime/plant2-collect-venv`,
`.runtime/plant2/leaderboard_autopilot`. Every CARLA job therefore fails at once (the six Lane P arm dev runs,
42512648-54, died in a second on `cp: ... srunner: Permission denied`). Unaffected: `.git`, `tfpp-venv`,
`tfpp-ckpt`, `plant2-ckpt`, `simlingo/`, `plant2/PlanT`, and the new folders `cl-arms/`, `cl-dev/` (whose symlinks
point into the dead tree). We cancelled the one running collection (42505083), which was writing into it. Nothing to
do on our side but wait or ask the cluster's help desk; data is presumably intact. Savio announced the outage the same
morning (savio-announce, Dec 3: MDT3 out of inodes; "Permission denied" on `/global/scratch/users` is a listed
symptom; status at https://brc-savio.statuspage.io/).

Separately, in the same night: TF++'s evaluator from Fail2Drive calls `CarlaDataProvider.set_random_seed`, which the
stock Bench2Drive scenario tree lacks, so every Lane T dev route ended "Failed" (42512911-15). The job now adds the
method, as Fail2Drive defines it, before the run (4fb4be2; not yet copied to Savio, whose `docs/` is unreadable).

## 2026-12-03 — A taken port killed every route of a collection worker

The first S4 collection jobs (`closed-loop-s4/collect.sbatch`, 42468330-31) lost 85 of 144 Lane T targeted routes.
Each worker had a fixed CARLA port, and on five workers something else on the node already held one of its ports:
CARLA died at start (`bind: Address already in use`, then signal 11), the client waited out its 600 s timeout, and
the same happened on every later route of that worker, 17 times each. It failed even on a worker's first route,
so a leftover CARLA of our own was not the only cause. Fix: before each route the worker takes the first block of
six ports that all bind right then, and kills CARLA's process group with SIGKILL after the TERM. Also: three Lane P
jobs at K=4 on one A5000 node (savio4) ran one out of memory (42468339); Lane P now runs K=3 there.

## 2026-11-30 — "CUDA out of memory" with the GPU five-sixths empty: host RAM limits routes per GPU

**Expected:** TF++ eval routes share an A40 until its 48 GB fill up. Four routes peaked at 8.8 GB, so six or eight
should fit.

**Actual:** at six routes per A40, 1 of 6 died with `RuntimeError: CUDA error: out of memory` while the agent copied
its weights to the GPU. At eight, 3 of 8 did, and a fourth CARLA server failed to start. GPU memory never passed
8.5 GB in 2 s sampling. `sacct` shows every A40 job's batch step at MaxRSS ~62.5 GB, which is the job's whole host
memory allocation (8 CPUs). The four-route job sat at the limit too and was lucky. An A5000 job (4 CPUs, 32 GB) lost
one of three routes the same way. Jobs 42413770/71, 42415139/43.

**Did:** four TF++ routes per A40 and two per A5000 are the working numbers. A start-up spike in host memory, not
GPU memory, decides how many fit. Recorded in the closed-loop plan's S0 results.

---


## 2026-11-30 — The per-unit chance result rested on 2,000 draws and a set of 8 chosen after the read

**Expected:**
- The 2026-11-29 per-unit chance check ("one cell of eight passes: caption on PedestriansOnRoad, 0.45%") was a
  settled, conservative result.
- Three reviewers from other model families (Gemini, Codex, Cursor) would review the paper.
- A laptop worker's clone holds the files at the commit it was cloned from.

**Actual:**
- A fresh reviewer showed three faults. The share of 0.45% was 9 draws of 2,000, whose 95% interval (0.21% to 0.85%)
  holds the bar of 0.625%. The set of 8 left out the eight comparisons on the two-unit mean made in the paragraph
  above it. And the paper said "above behaviour means above chance", which its own B3-infraction numbers contradict.
- None of the three outside tools ran: Gemini's client refused the account tier, Codex was at its usage limit, and
  Cursor's login had expired.
- `worker.sh` copies `~/autoresearch-local/data/results/h21/` over each new clone. That folder held an older copy of
  `chance-floor/`, which is tracked in git, so two workers started with stale tracked files and one nearly reviewed
  the wrong version.

**Did:**
- Reran the UniAD floors with 100,000 draws and one bar over all 16 comparisons (0.05/16). Three comparisons sit at
  the bar and none is clearly past it. The paper, journal and status say so.
- A fresh Claude worker did the review. A review by another model family is still owed.
- Removed the stale `chance-floor/` copy from the data folder. Rule: nothing tracked in git belongs in that folder.


## 2026-11-22 — `scontrol update ExcNodeList` replaces the list; moved jobs keep their CPU count

**Expected:**
- Adding n0264 with `scontrol update ExcNodeList=n0264.savio3` (2026-11-20) would add to the pending UniAD arrays'
  exclusions.
- TF++ jobs moved from the A5000 queue to the A40 queue (`scontrol update partition=... qos=... gres=...`) would
  start like any A40 job.

**Actual:**
- `ExcNodeList` replaces the list. Arrays 41580714–18 lost the standing exclusions of n0214, n0215 and n0262
  (`configs/cluster/savio.yaml`), and five UniAD tasks ran on n0262. All of them completed or were driving
  normally: n0262's known fault kills CARLA at start, so it can't corrupt a drive.
- The moved jobs kept `cpus-per-task=4` from the A5000 profile. The A40 QoS needs 8, so the s105b rerun sat in
  `QOSMinCpuNotSatisfied`, and the TF++ export jobs would have done the same.

**What we did:**
- Set the full list (n0214, n0215, n0262, n0264) on every pending UniAD task.
- Set `NumCPUs=8` on 41575660 and 41555298/9.
- Rule from now on: when updating `ExcNodeList`, pass the profile's list plus the new node. When moving a job to
  another GPU profile, also set that profile's CPU count.

---

## 2026-11-20: one savio3 node failed every UniAD task it was given

Expected: an A40 node runs UniAD routes like any other. What happened: n0264.savio3 failed 12 tasks of array
41580713 in a row overnight (2026-11-19 23:05 to 2026-11-20 02:42). Each task stopped after about 18 min with the
slow-simulation guard: under 0.01 of real time after 600 s. Two more failures came from n0275 and n0276. The routes
were listed for rerun and not scored, so no data was lost, but each failure cost a task slot. Other nodes ran normally.
What we did: excluded n0264 from every pending UniAD array (41580714 to 41580718, `scontrol update ExcNodeList`).
The resubmit of failed routes should exclude it too.
## 2026-11-19: the H21b three-seed pool resampled 300 pair-seed units, not 100 pairs

Expected: pooling seeds 24 to 26 into one 593-route H21 pool would keep each Fail2Drive pair's seeds together in the
bootstrap, as prereg A1 says. Happened: the pool builder set the manifest's `pair` to the route's `base_id`, which
carries the seed (`f2d-0`, `f2d-0-s25`, `f2d-0-s26`), so `sprint_score.py` resampled 300 units and the recorded
intervals were too narrow. Point scores were right. Found by an independent scorer written from the prereg text
(laptop worker 7082). Corrected (measured): m23 minus B3-behaviour +0.242 [+0.041, +0.450], minus B3-infraction
+0.108 [-0.091, +0.335]; the reading did not change. Did: a correction note under the H21b rows in `VARIANTS.md`
(c429b50); every later H21b score uses a manifest copy with the `-sNN` suffix stripped. The UniAD test manifest was
checked and has no suffix.

## 2026-11-18: UniAD's screen and pool arrays overran their 3 h limit

Expected: 3 rounds of 2 routes side by side would fit in 3 h, as TransFuser++'s routes do. Happened: UniAD routes take far longer (driven routes: median 34 min wall, 90th percentile 78, longest 169 min, measured over 624 routes; the cut-off ones are longer still), so most tasks timed out. 25 of 34 tasks on seed 101, about the same on the others. Only 83 to 105 of 200 routes per array have a record. Cost: 607 GPU-h, about 17,800 SU (measured, all UniAD Savio jobs to date), against my estimate of 3,000-3,500 for the whole pool. Did: moved the cut-off route dirs to `results/savio/<job>-cutoff/` so a rerun never appends to a partial capture, and resubmitted only the missing routes, one pair per task with an 8 h limit (the QoS maximum). The shard export passed `harness.shards` on 6 driven routes first.

## 2026-11-16: UniAD's capture hook mixed CPU and GPU tensors

Expected: the capture hook could stack every stage's mean, with zeros for a stage that did not run. Happened: on the first step of smoke rerun 41406749, a stage did not fire, and its CPU zeros were stacked with GPU means, so `torch.stack` raised and the agent crashed on both routes. Did: move each mean to the CPU first (commit 147b029). Cost: about 3.2 SU. Not yet known: which stage skips.

## 2026-11-16: B3-behaviour's approach window sits at frame 100, not at the failure, on over half the routes

**Expected:** B3-behaviour, the main rival, would describe ego speed in "the 3 s before the failure" (prereg A1), at
the same point in each route as the activation methods' approach window.

**What happened:** `cache_pool.py` keeps `ego_speed` and `step` for the first 100 frames only (`--max-frames 100`).
Activation summaries, by contrast, use every frame. `b3_behaviour.py` takes its last 6 frames before the failure from
that capped array. Measured on SimLingo dev: on 645 of 1185 sprint-pool routes (mostly passes) and on 107 of 200 H21
routes, B3's window differs from the true one, ending a median of about 10 s early. Frames are 5 steps apart (all gaps
measured), so the 6-frame window is about 1.5 s, not 3 s. `VARIANTS.md` says "every 10 steps" and "about 3 s"; both
are wrong. It was found while reviewing the transfer spec for Jerry. On a held-out model, the misplaced share would
depend on that model's route lengths.

**What we did:** left Chris's scripts alone. As a no-try diagnostic, we moved only B3's six window features to the
true window (from `frames.npz`) and kept everything else: B3-behaviour goes from 0.189 to 0.225 on the sprint pool
(A2, measured), and `b3_behaviour.py` on H21's cache goes from 0.354 to 0.318. Files are in `results/b3-window-diag/`
(git-ignored). The fix (raise the cap, rebuild, rescore) is Chris's call before the freeze.

## 2026-11-16: UniAD's first drive died in setup on a flag read at import

Expected: setting `IS_BENCH2DRIVE=1` in the environment inside our agent's `setup()` would stop Bench2DriveZoo's agent naming its save folder from an undefined `now`. Happened: smoke job 41404452 failed both routes (1085, 85) in setup with `UnboundLocalError: now`, because `uniad_b2d_agent.py` reads the variable once at import, before `setup()` runs. Its `destroy()` then raised `AttributeError: model`. Did: set the module global `uniad_b2d_agent.IS_BENCH2DRIVE` instead (commit cdc7e2e). Cost: 6.5 min of one A40, about 3.2 SU.

## 2026-11-15: UniAD's Python 3.10 environment needed five more fixes before it imported

Expected: Bench2DriveZoo's pinned requirements, relaxed for Python 3.10, would import. Happened, one at a time on the login node: old `trimesh` needs `pkg_resources` (installed `setuptools<70`); `motmetrics` 1.1.3 uses `collections.Iterable` (moved to 1.2.5 `--no-deps` plus `xmltodict`); `numba.errors` moved to `numba.core.errors` and matplotlib's `seaborn-whitegrid` became `seaborn-v0_8-whitegrid` (both patched in the clone at `.runtime/Bench2DriveZoo`); a test lacked CARLA's `agents` package (added `PythonAPI/carla` to its path). Also, one guessed hook path was wrong: `motion_head.motionformer.intention_interaction_layers` is a single module, not a layer list; the motion stage now hooks `bev_interaction_layers` (check job 41371800, commit 8c978f6).

## 2026-11-15: the sprint scorer's chance column draws random axes from passing routes too

**Expected:** `sprint_score.py`'s `chance_B1` would be B1 as the project defines it: random axes of the method's own sizes, drawn from failing routes (`src/baselines/random_baseline.py`, `draw_directive`: "Sampling is from failing rollouts only ... so B1 is not handicapped by wasting its budget on successes").

**What happened:** `chance()` samples from `pool = sorted(failed)`, the keys of `load_pool`'s outcome map, which hold every scored route, passing ones included. A Gemini review of the H21 scoring setup flagged it; checked by reading the code. On the H21 pool (200 routes, 52 failing) the reported chance is 0.03 to 0.09, and the same draw from failing routes only is 0.17 to 0.18 for every 10-axis method (measured, 50 draws). There, j04 (0.193), j01 (0.231) and m03 at L10 (0.242) sit barely above a failing-only random draw. Rival comparisons and p values do not use this column and are unaffected. Chris's pool has 357 of 1,185 routes failing, so its chance column is probably low as well (guess, not recomputed).

**What we did:** left `sprint_score.py` alone, since it is Chris's shared scorer, and recorded the failing-only chance beside the H21 scores in `VARIANTS.md`. The fix is one line (`pool = sorted(r for r, f in failed.items() if f)`) and needs Chris's agreement.

## 2026-11-15: j04 and j02 passed their tests but could not work at the real shapes

**Expected:** `j04` (whiten with the passing routes' covariance, keep the coordinates with the largest failure second moment) and `j02` (contrastive PCA) would behave on the SimLingo dev cache as they did in their unit tests.

**What happened:** the unit tests used fewer columns than passing routes. The dev cache has 828 passing routes, and the width is 896 for one layer or 2,688 for three. So the passing covariance is singular. `j04` projects onto the passing routes' span (at most 827 directions) and loses any failure direction outside it. In a synthetic test at the real shapes (5 seeds, measured, not kept), `j04` scored 0.08 at width 2,688 with modes in the low-variance half of the spectrum. That is the no-signal floor. Unwhitened PCA scored 0.88 on the same data. `j02` kept picking alpha 0.1 on weak signals, so its contrast did nothing. A Gemini code review found the same problem from the code alone. An independent Gemini rewrite of `j04` matched ours to 1e-8, so the code did what it said; the design was wrong.

**What we did:** before any SimLingo score, both methods now first reduce all routes to 32 components with unwhitened PCA (`b8a3e5a`). On the same synthetic test `j04` then scored 0.95 to 1.0 in every cell. **Lesson:** a unit test for a covariance method must use more columns than rows, as the real cache does.

## 2026-11-15: the full suite fails on macOS bash 3.2, it does not skip

**Expected:** `python -m pytest -q` on this Mac would skip the Savio launch tests. The explore note from 16:10 described a non-Linux run as 493 passed and 48 skipped, with `tests/test_savio_runtime.py` and `tests/test_slow_watchdog.py` needing Linux.

**What happened:** the same command measured 525 passed, 15 failed and 50 skipped in 55 seconds. The failures are seven tests in `tests/test_savio_runtime.py`, two in `tests/test_slow_watchdog.py`, and six in `tests/test_submit.py`. macOS bash is 3.2.57 (measured). `scripts/route_sample.sbatch` line 89 uses `exec {LOCK}>...`, which that bash reports as `exec: {LOCK}: not found`. The watchdog tests then raise `PermissionError` from `os.killpg`. These files were not part of the method edit.

**What we did:** left the Savio scripts alone. They are written for the cluster's bash. The four new method tests were run on their own and passed (9 tests, measured).

## 2026-11-15: UniAD's CUDA ops were built without CUDA on a CPU node

**Expected:** `FORCE_CUDA=1` and `TORCH_CUDA_ARCH_LIST=8.6` would make setup job 41326676 compile Bench2DriveZoo's CUDA ops on a CPU node, as they do for upstream mmcv.

**What happened:** the job completed, but its import check failed, first on the CARLA client (`libjpeg.so.8` missing: Fail2Drive's local wheel bundles no libraries, PyPI's `carla==0.9.15` does, which is the one `tfpp-venv` uses). With that fixed, job 41370175 failed importing mmcv: `roiaware_pool3d_ext` had no `points_in_boxes_gpu`. Bench2DriveZoo's `setup.py` tests only `torch.cuda.is_available()` and ignores `FORCE_CUDA`, so every op was built CPU-only. About 3 SU of CPU time lost (estimate).

**What we did:** the setup script switches to PyPI's CARLA wheel and patches the two checks in the clone's `setup.py` to accept `FORCE_CUDA=1`, then rebuilds from a fresh build directory (41370397). **Lesson:** check that a CUDA extension build actually ran nvcc, not just that it finished.

## 2026-11-14: UniAD's setup job reinstalled the numpy pin it had just relaxed

**Expected:** with `numpy==1.20.0` and `numba==0.48.0` relaxed in a copy of Bench2DriveZoo's requirements (neither has a Python 3.10 build, and Fail2Drive's CARLA client is 3.10 only), the editable install of Bench2DriveZoo would only compile its CUDA ops.

**What happened:** setup job 41326034 installed the relaxed requirements, then failed after 17 minutes in `pip install -e .`. Bench2DriveZoo's `setup.py` reads the original `requirements.txt` as its install requirements, so pip tried to build numpy 1.20.0 from source on Python 3.10 (`No module named 'distutils.msvccompiler'`). About 2 SU (estimate).

**What we did:** the editable install now runs with `--no-deps` (rerun 41326676). **Lesson:** relaxing a pin in a copied requirements file does not relax it if the package's own `setup.py` reads the original.

## 2026-11-14: the full test suite hangs on Windows

**Expected:** `python -m pytest -q` finishes on a Windows laptop, as `CLAUDE.md` says it needs no GPU.
**What happened:** it stalled for over 30 minutes twice. The tests that stop process groups (`tests/test_savio_runtime.py`,
`tests/test_slow_watchdog.py`) call `os.killpg`, which Windows lacks; they fail, and one leaves a child running, so
the run hangs. A spec file read as cp1252 failed too until `PYTHONUTF8=1` was set.
**What we did:** on Windows, run `PYTHONUTF8=1 python -m pytest -q --ignore=tests/test_savio_runtime.py
--ignore=tests/test_slow_watchdog.py`; those two files need Linux and should be run on Savio. Everything else passed (2026-11-14, measured).

---

## 2026-11-09: a third of SimLingo's Fail2Drive test pool was lost, partly to our own queueing change

**Expected:** about 3% of the 1,200 routes lost, as in earlier arrays.

**What happened (measured, arrays 40983223–40983228):** 803 of 1,200 routes have an outcome. Of the routes whose
agent could not be set up:
- 178 took longer than 600 s to load SimLingo. All fell between 11-06 16:00 and 11-07 06:00, so this was a
  cluster-wide slowdown. Later hours had almost no load timeouts.
- About 117 ran out of GPU memory at load, at about 10% of routes throughout. One such GPU held 7 other processes,
  more than three active routes account for.

The cause of the second group is ours. `stop_process_group` returned early when a group's leader had already exited,
so children it left behind kept their GPU memory. When each array task drove one round of routes, Slurm killed them
at the task's end. With `ROUNDS=3` (b38b3d7), the next route in the same slot started beside them.

The scoring job (40983231) then stopped in the export, on a cut-off `steps.pt` from one failed attempt, after
576 routes.

**What we did:**
- `stop_process_group` now always signals the whole group (ea6d5f4). A test leaves an orphaned child and checks
  that it is killed; it passes on Savio.
- The 397 lost or unrun routes are rerun once, split by seed (41069572–41069578).
- The new scoring job (41069589) exports only the attempts the scorer accepted.
- Cost: the first arrays used 3,419 SU (measured), about 4.3 SU per scored route, against 2.8 in the screen.

## 2026-11-05: TransFuser++ drove a route, and the capture agent recorded no model step

**Expected:** forward hooks registered on Fail2Drive's TransFuser++ network fire on every model step, as they do on SimLingo's.

**What happened:** smoke run 40951567 drove both routes to "Completed", but every row of `controls.jsonl` said `model_inference: false` and `capture/steps.pt` was never written. So `summarize` refused both routes ("No model-driven throttle was recorded"). `team_code/sensor_agent.py` calls `self.nets[i].forward(...)` directly. Calling `forward` skips the hooks PyTorch runs from `__call__`, so the network's own hooks never fired. Hooks on its submodules (backbone, decoder layers) did fire, because the network calls those normally.

**What we did:** `adapters/tfpp/tfpp_agent.py` wraps `net.forward` itself (`adebcd1`). Rerun 40951957 recorded every model step on both routes, and `export_activations.py` read them unchanged. About 5 SU lost.

---

## 2026-11-12: H25's first design leaked categories through route-id order (caught before the lock)

**Expected:** opaque ids would blind the describing and grouping agents. **What happened:** the review found that Fail2Drive's route ids sort by category and the export kept that order, so 2 of 6 grouping runs would have listed descriptions in category blocks. The answer mapping also sat in the parent folder of the frames. Separately, H24's outcome weight of 10, fine on an easy synthetic pool, merged failures into one group on a pool shaped like ours, and B3 had been described as speed and braking when it reads the simulator's object distances. **What we did:** sorted ids by salted hash, moved the mapping, added a transcript audit, set the weight to 1 from a realistic synthetic pool, and corrected B3's description, all before the tag. **Lesson:** a pre-lock review with separate lenses found more in one pass than the earlier single reviews did, and opaque ids are not blind if their order is not.

## 2026-11-12: the Explorer importer rejected current development reports

**Expected:** the Failure Explorer accepts the JSON generated by `src/discovery/dev_eval.py`, as its upload prompt says. **What happened:** it required the obsolete `runs` array with `contrastive_axes`, while the current evaluator emits a `methods` map and best-axis summaries per gap. Even the committed H12 report was rejected. Its shallow validation also allowed malformed numeric fields to reach formatting calls and crash rendering.

**Fix:** validate the current report fields before rendering, select methods/runs from the actual map, and show per-gap summaries with explicit development-only and eligibility labels. The view preserves the producer's recovery flag, which can refer to an axis other than the displayed best-overlap axis. Regression tests use the committed H12 report. Full axis inventories remain unavailable in this report format.

## 2026-11-12: the frozen M1 could not score well on Fail2Drive's categories, by its own floor

**Expected:** H22 would test whether activation methods find Fail2Drive's three screened categories. **What happened:** M1 keeps only latents that fire in at least 20 failing routes, so every axis holds 20 or more. The categories have 8, 5 and 3 failures, which caps M1's Jaccard at a mean of 0.27, under B3's measured 0.47. B2 has the same floor, so it could not be the ceiling C38 assumed. Separately, the first job stopped because B2 read a `weather` field that Fail2Drive's manifests lack. **What we did:** fixed B2 to skip missing fields before any score was read, and reported H22 under its locked rule. **Lesson:** before freezing a method for a set of gaps, check the method's minimum group size against the gap sizes. This was knowable from the code and the H21 counts before anything ran.

## 2026-11-06: H19's planted group was mostly planted on blank frames

**What happened:** H19 shifted `lead_distance` on 25 failures to give M2 a group it should find. That state is blank whenever no car is ahead, and M2 scores a blank frame's error as 0, so the shift reached 129 of 293 planted frames. Only 11 of the 25 failures carried it on half their frames, below M2's support floor of 20, so the positive control could not pass. **Fix:** the amended plant draws only failures that know the state on at least 60% of their window frames. **Lesson:** before planting a signal, check that the method can see it on the rows you plant.

## 2026-11-04: H14's marker mask failed its check on Savio frames

**What happened:** the mask rule was tuned on local Mac frames. On 50 seeded Savio frames it caught 85 of 118 coloured dots (72%, limit 90%) and a ring touched a vehicle in 13 of 50 frames (limit 0, 13 marked by both viewers and 14 by at least one), read by two independent model viewers with two panels spot-checked by the lead. **Why it matters:** markers are drawn over distant cars, so a colour mask cannot paint them out without editing the car. The offline marker test stopped before any replay, at 0 SU, and stays untested. Stage 1 drives with and without markers, so it does not depend on the mask.

## 2026-11-03: the camera SimLingo drives from has shown route markers since 2026-10-05

**Expected:** the policy sees the same picture a default Bench2Drive evaluation gives it.

**What happened:** `route_run.py` passes `--debug 2` to the evaluator, since `a134c93` (2026-10-05). The evaluator's default is 0. With debug on, `route_scenario.py` draws the route's waypoints, its start and end, and a red trigger point with the scenario's name into the world for the whole route. Saved policy frames show them: `results/local-ui-check/frames/000180.png` has a bright green dot on the road in the car's lane, and `results/savio/39732394/route/frames-000140.png` has green and cyan marks along the road ahead (viewed by eye). That the marks come from these draw calls is inferred from colour, position and code. Every SimLingo route since 2026-10-05 shares this, on Savio and on the Mac: Steps 1, 2 and 4 and every practice gap, and the captured activations. The expert runs use `--debug 0`, so PDM-Lite is unaffected, though it has no camera anyway.

**What it means:** comparisons between arms of one pilot share the markers, except on bends, where a patch can hide them on one side. Absolute failure rates may differ from a default evaluation, and comparison with published scores (PRD 10.1) is in doubt. **The size of the effect is unmeasured.** Nothing has been changed; moving to `--debug 0` changes the policy's input, so it needs a CONFLICTS entry and Jerry and Chris.

**Correction, 2026-11-04:** the flag is older than this entry says. `cb474a7` (2026-10-02) added `--debug 2` to the first Mac runner, and `a134c93` only moved it into `route_run.py`. Frames from the 2026-10-02 16:09 and 18:27 Mac runs show the same dot (`results/local-mac/20261002-160934/frames/000180.png`, `results/local-mac/20261002-182756/frames/000180.png`, by eye), so I found no marker-free SimLingo run to compare against. Colour alone cannot find the markers either: a threshold on `results/local-ui-check/frames/000180.png` also picks four green traffic lights and parts of a yellow car.

## 2026-11-03: cut routes can end before their hazard

**Expected:** a cut route drives through its scenario.

**What happened:** `cut_routes.py` measures `tail_m` (60 m) in a straight line from the trigger, but a scenario's hazard sits `distance` metres past it, and a route ends once it is over 90% complete and within 10 m of its last point. In the P20 screen, 64155 ends about 69 m past the trigger with its police car at 90 m, 64250 ends about 62 m past with its door car at 65 m, and 64223 ends about 74 m past with bicycles starting at 60 and 69 m and riding away. Those figures come from the XML and a road-map estimate, not from drives. On those roads a failure can come only from the patch. A review before any P20 outcome was read found this. **Earlier pilots, checked 2026-11-04 from the XML and stored results:** in P19 main, 47 of 55 pairs are clear, 4 end before `distance` and 4 cannot be decided. Without those 8, P19 reads 40 of 45 against 7 of 42 (exploratory), against 42 of 53 and 7 of 48 as measured, so truncation hid effect and the verdict holds; the 8 pairs failed 2 of 8 and 0 of 6. P14's scenarios have no `distance` parameter, so this count does not apply to it.

## 2026-11-03: the slow-simulation guard counted loading time

**What happened:** `SlowGuard`'s clock started when the evaluator launched, so a route that took close to 10 minutes to load was stopped as "slow simulation" after a few simulated seconds. Six P20 screen routes stopped this way, at 0.05 to 3.55 simulated seconds. They went to `rerun` and were not scored, so no outcome was affected. **Fix:** the clock now starts at the first control row, and the silence guard still covers a route that never loads.

**Also found by the same review:** C24's "another vehicle within 50 m" clause has never failed a route (332 of 332 stored rows in `h7_check.json`, `h9_h10_check.json` and `h11_p19_main.json` have at least 2) and counts parked hazards, so it does not show oncoming traffic. Route order can put one arm in one task: in the P20 screen, task 0 is all slices and task 3 is all neighbourhood, so `run_order`'s promise that role never lines up with a node does not hold there.

## 2026-11-03: every P20 screen route failed because CARLA took over 300 s to start

**Expected:** CARLA ready in about 18 s, as on 2026-11-02 (route 6308188's `server-ready`).

**What happened:** array 40829006 lost 19 of its 20 routes to `TimeoutError: CARLA did not become ready within 300 seconds`; the last was cancelled. No route drove, so no outcome exists. Six nodes were affected, and the server's log matches a good run's until it is killed. While stuck, the server was idle, near 40 MB of memory, with 0 MiB on the GPU, and `strace` showed ordinary file calls (`stat`, `fstat`, `close`) on scratch taking 0.25 to 0.8 s.

A probe (40829569, n0217) measured 17 ms per entry listing `Engine/Plugins` from the node, against 0.2 ms per entry on another CARLA tree from the login node. Its server reached only 338 MB and 158 MiB on the GPU by 268 s. The likely cause is slow scratch metadata on compute nodes; this is not confirmed, and Savio's status page did not settle it. Reads from the login node looked normal, so a login-node check does not clear the disk. A test of repeated lookups in one directory also looked normal (0.2 ms), since that directory's entries were already cached.

**What we did:** cancelled the rest, about 69 SU lost including the probe. Queued one retry: a probe at 14:14 that passes only if CARLA opens its port within 150 s, with the same screen under `afterok`, so a failed probe costs about 2 SU and drops the screen. The protocol is unchanged.

**Retry:** probe 40829691 (n0212, 14:17) was not ready after 150 s, so Savio cancelled the screen array. Its scoring job 40829693 still ran for 11 minutes, because `afterany` counts a cancelled array as finished; about 3 SU, and it wrote an empty `results/savio/step5-pilot-p20-screen` holding 0 pairs, which is not a result. Gate a chain by having the probe submit the array, as `step5_continue.sbatch` does. Probe 40831451 now does this: it tries at 16:38 and then every 3 hours, 5 attempts at most. Spend 5033 of 6000 SU.

**Also:** the first submit ran before Savio had the P20 files. Savio's checkout tracks `codex/carla-bringup`, so `git pull` does not bring `main`. Use `git fetch origin main && git merge --ff-only origin/main`. The array was still queued, and it reads its config at start, so the merge fixed it.

---

## 2026-11-03: P19 passed PRD 9.1 but a scenario label nearly equals it

**Expected:** P19 would count as the first interactional gap, as STATUS and the log said on 2026-11-02.

**Actual (measured, H12):** B2, a list of scenario names, scores Jaccard 0.857 on it, and PRD §13 Step 5 forbids a single-factor stratum reaching 0.4 with an interactional gap. H10 and H11 checked PRD 9.1 and solvability and never checked this condition. Changing one parameter inside one family, with few neighbourhood failures, makes the family nearly the gap.

**What we did:** recorded it in `docs/research/research-log.md` and stopped before choosing another gap. Check B2's expected Jaccard before a screen is spent, because it can be estimated from the route list.

---

## 2026-11-02: two cut-route files reused one base id for different roads

`cut_routes.py` numbered every cut from 60000, so base 60024 meant one road in P17's file and another in P19's. With the same id offset, two route ids clashed. Anything pooling by base route would have treated different roads as one. `test_no_two_committed_manifests_share_a_route_id` caught it, but my commit command ran after the test printed its failure, so 4700bd3 went in failing and three screens were queued from it. They were cancelled within minutes, before any result, and regenerated with a distinct `first_id` per config. The draws did not change. P14's main pilot keeps 60000. **Chain commits on the test command's exit code.**

## 2026-11-01 — H5's manipulation check counted early braking as "no hazard"

**Expected:** C24's check, written before the screens ran, would confirm the walker reached the car at speed: walker within 15 m with the
car above 4 m/s, in at least 4 of the first 5 scored slice routes.

**Actual (measured):** P10 and P12 each got 3 of 5. Across all their slice routes there are 6 misses. In 3 the model did its job: the
car slowed below 4 m/s before the walker came within 15 m. In the other 3 no walker ever came within 15 m. Read afterwards, the car
was above 4 m/s when a walker first came within 30 m in 7 of 9 P10 and 9 of 10 P12 slice routes.

**What we did:** kept the rule. P10 and P12 are reported as untested, unlike P3's check on 2026-10-13, which was overridden. Nothing
turns on it here: both gaps reach 2 of the 3 excess failures required, so they miss whether or not the check holds. Any further
screen should measure the hazard before the model can respond, for example the walker's distance when it starts to move.

---

## 2026-10-31 — Base route 3800 crashes CARLA at about 60 s in both P7 and P8

**Expected:** a lost route is bad luck on one run.

**What happened:** P8's full pilot (array 40681196) lost 2 of 120 routes, both slice routes, both to a CARLA
segmentation fault followed by a silent evaluator: 304831 at about 75 simulated seconds and 380031 at about
60. Route 380031 shares base route 3800 with P7's 380038, which crashed at about 64 s on both of its runs.
P7 and P8 change only the camera feed, so the crash belongs to the base route, not the gap.

**Did:** reran P8's two routes once (array 40710547). Both crashed again within a second of the same points
(304831 at 73.8 s, 380031 at 60.7 s; "The simulation took longer than 600.0s to update"). Both are
MergerIntoSlowTraffic routes on Town12 and Town13 with the car standing still, the 2026-10-16 pattern. Base
routes 3048 and 3800 are candidates for exclusion from future pilot draws (decision for Chris and Jerry).

---

## 2026-10-31 — P7's full pilot lost 5 of 120 routes, and the main configs say "screen"

**Expected:** 60 complete pairs, so C23's paired check (minimum 60 pairs) could pass.

**What happened:** array 40681180 finished with 4 failed tasks. Five routes have no outcome: 2365938,
2367038 and 380038 stalled (the evaluator printed nothing for 900 s and was stopped), 352038 hit a
CARLA crash late in the route ("1 crash, please restart"), and 347248, a neighbourhood route, timed out
(600 s) waiting for the simulator while resetting the world after the route. That left 55
pairs, so the paired check failed on count alone (39 slice-only failures, none the other way).

**Did:** reran the five by id with `step5-pilot-p7-rerun.yaml` (array 40692440) and rescored both arrays
together. 347248 completed. The other four, all slice routes, crashed again at the same simulation time
(about 64 s for 380038, about 248 s for 2365938: a CARLA segmentation fault, then the evaluator went silent
or timed out), as the 2026-10-16 entry predicted. They were not rerun a third time. P7 stands at 56
pairs, 4 short of C23's 60; the verdict of record (PRD 9.1) passes with p = 2e-15.

**Also:** `step5-pilot-p7-main.yaml` and `step5-pilot-p8-main.yaml` still carry `scope: ..._screen`. I
made them with a text replacement for the hyphenated name and missed the underscored form. Nothing reads
the field (it is only copied into each result file), so they stay as run to keep the config hash tied to the
evidence; their result files are labelled "screen" though they come from the full pilots.

---

## 2026-10-23 — P9's glare fault crashed 7 of its 10 slice routes

**Expected:** the P9 screen (array 40341126) would score 10 pairs, like P7 and P8.

**What happened:** 7 slice routes ended "Agent crashed" with `get_light_boxes: Function not availiable when
the actor is dormant`. `_light_rects` in `adapters/simlingo/visible_agent.py` reads the boxes of every traffic
light in the world on its first call. On the large maps (Town12, Town13) CARLA keeps far-away actors dormant,
and a dormant light refuses that call. Only 3 pairs scored, so the screen verdict (0 against 0) says nothing
about the gap.

**What we did:** `LightBoxCache` (`adapters/simlingo/light_glare.py`) reads a light's boxes only once it is
awake and retries dormant ones on later steps. Unit-tested, not yet run in CARLA; the P9 screen needs a rerun.

## 2026-10-21 — The 3D demo went blank, and slow frames shortened reaction times

**Expected:** the 3D view would keep drawing once a run started.

**What happened:** the canvas went blank the moment the car moved. The WebGL check ran inside
`useSyncExternalStore`, which calls it on every render, so each frame opened a new WebGL context until the
browser dropped the oldest, the scene's own ("Too many active WebGL contexts"). Profiling it also showed the
game loop clamped each frame to 50 ms: below 20 frames per second the simulation clock fell behind the wall
clock, so a slow phone measured reaction times shorter than they were.

**What we did:** the WebGL probe runs once and releases its context. The loop now splits a long frame into
steps of at most 1/60 s (`advanceSimBy`), so simulated time keeps pace with real time on any device.

## 2026-10-21 — Poster PDF text came out as Type 3 glyphs

**Expected:** Chromium's PDF export of the poster page would embed IBM Plex Sans as normal text.

**What happened:** `pdffonts` showed every font as Type 3 (text drawn as glyph pictures), which design
tools such as Canva often cannot edit as text. The cause was the font source: `next/font/google` serves
IBM Plex Sans as a variable font, and Chromium embeds variable fonts as Type 3.

**What we did:** the poster and demo load IBM's static TTFs through `next/font/local`
(`dashboard/src/fonts/`). The PDF now embeds CID TrueType with Unicode maps. Check with
`pdffonts poster/poster.pdf` after any font change.

## 2026-10-20 — A third of each policy step was saving a PNG nobody read

**Expected:** the policy's forward pass would dominate a step's wall time.

**What happened (measured, `capture/profile.jsonl`):** at two routes per A40, a step took about 0.5 s:
forward 0.13 s, preparing the model input 0.065 s, and about 0.3 s *after* the model. Splitting that last
part (1ef00c5, job 40265241) left 0.26 s after SimLingo's metric collection. We first blamed SimLingo
rewriting `metric_info.json` every step and changed that (ca63c56); the confirming run (40414272, 2026-10-23)
showed no change. The span also covered our own `VisibleAgent`, which encodes the full camera frame as
`last-camera.png` on every step for the Mac's live viewer, which never runs on Savio. That is the cost.
Lesson: a span named after its first suspect hid the second one; name spans by their boundaries.

The same job put four routes on one A40: the forward pass rose from 0.13–0.17 s to 0.85 s, so four is past
the GPU's useful packing. At three routes the GPU still averaged only 37% busy (42% in 40414272).

**What we did:** `visible_agent.py` writes `last-camera.png` only when the live viewer is running; the
metric-file change was reverted. Not yet checked on a live route. Sealed pilots run from the frozen clone and
are unaffected.

## 2026-10-20 — Savio's scratch disk dropped files mid-session

**What happened:** reads under `/global/scratch` began failing with `Cannot send after transport endpoint
shutdown`: most of the shared runtime, and a finished job's `result.json`. Savio's 2026-10-19 announcement
names this fault (Lustre storage targets going inactive) and schedules a fix for the 2026-10-26 outage.

**What we did:** submitted nothing while reads were failing; a job started then would crash at startup and
look like a simulator failure. Before blaming a route for a startup crash this week, check whether the disk
was failing at the time.

## 2026-10-19 — Every crossing route logged an "obstacle": the scenario's blocker

**Expected:** `obstacle_distance` in the per-step state (349d7ef) marks debris and construction props,
as B4's `unusual_obstacle` level says.

**Actual (found in review by Jerry's agent):** `actor_class` called every `static.prop.*` an obstacle.
DynamicObjectCrossing hides its pedestrian behind a vending machine, advertisement or container, so every
crossing route reported an obstacle nearby. B3's obstacle feature and B4's novel-object factor would both
have mostly meant "this is a crossing route". The captures log only the distance per class, not the
actor's type, so shards captured before the fix can't be reclassified.

**What we did:** only props named like debris or construction (cone, warning, debris, barrier, barrel,
plank) count now (2046f52). For older shards, `obstacle_distance` on crossing routes is unusable: B3 on dev
should drop it. The test pool is captured after the fix.

---

## 2026-10-16 — CARLA segfaults mid-route on long routes

**Expected:** a route that starts runs to its end or its time limit.

**Actual (measured, overnight arrays under christophervu):** 8 of about 90 tasks lost a route
because the CARLA server crashed partway: `Signal 11 caught ... Segmentation fault (core dumped)`
in `server.log`, after 35 to 250 simulated seconds at a normal real-time factor (0.08 to 0.11). The
evaluator then either timed out waiting for the simulator (600 s) or went silent until our 900 s
watchdog stopped it. Five nodes (n0209, n0210, n0212, n0213, n0274), so not a node fault. The lost
routes were the long-running ones, often where the car stood still for minutes; the other route
sharing each GPU finished. One more crash happened at start-up (exit 139 before accepting clients).

**What we did:** reran the affected tasks on new jobs and rescored over both result folders (the
scorer takes the first attempt with an outcome). A full pilot needs all 60 pairs to pass, so one
crash can flip a verdict; budget about 1 rerun per 20 tasks on long routes. Cause unknown; the
message (`Malloc Size=65538 LargeMemoryPoolOffset=65554`) points inside Unreal's allocator.

**Update 2026-10-18 (measured):** reruns don't always help. Some routes crash again at the same point:
one route died at simulation step 1384 on both attempts. The pattern is the same each time:
- the large maps (Town12 and Town13);
- the car stalled in one place;
- a traceback in Bench2Drive's `build_scenarios_loop` → `spawn_parked_vehicles`, the background thread
  that keeps spawning parked cars around the ego, just before the server dies.

Of the 30 crashed routes across our arrays whose map is known, 24 were on Town12/13. A route that crashes twice at the same
point should be replaced by a seeded new base route, not rerun again.

---

## 2026-10-15 — Some routes ran about 50 times too slowly; not the nodes

**Expected:** a route of about 100 m takes 5 to 10 minutes, as Step 1's did
(real-time factor 0.078).

**Actual (measured):** six routes ran at a real-time factor of 0.001 to 0.002,
one simulator step every 5 to 45 seconds from the second step on, while routes
sharing their GPU finished at 0.10. The GPU sat at 3% with the policy process at
100% of one CPU. The slow routes ran on n0263, n0278 and n0281, so the node is
not the cause. A three-hour task limit cut most of them off.

**Cause, confirmed later the same day:** `DynamicObjectCrossing` with
`direction: left` walks lane by lane toward a sidewalk with `get_left_lane()`;
on a two-way road that walk crosses the centre line and bounces between the two
centre lanes forever, inside the leaderboard's scenario-builder thread. Full
write-up, measurements across Bench2Drive-220 and the training routes, a patch
and its verification: `docs/infra/left-crossing-stall.md`.

**What we did:** cancelled the affected work. A first reading blamed the nodes
and excluded n0278 and n0281 (51aed77); that was wrong and is reverted. A route
below a real-time factor of 0.01 after ten minutes is the signature; stop it
rather than let it run to the task limit. Since 2026-10-21 the launcher does
this itself and the scorer lists such a route for rerun (`route_run.SlowGuard`);
setup also applies the left-crossing patch to every new runtime.

## 2026-10-15 — The first dev evaluation could not separate methods, and found the catch-all axis

**Expected:** scoring contrastive diffing, B7-pool, B1 and B2 against P4 on the
rollouts with per-token data would show which recovers P4 best.

**Actual (measured, jobs 39951153 and 39966109,
`results/savio/dev-eval/p4.json` and `p4-axes.json`):** almost every method at
every SAE setting scored best Jaccard 0.699, random included. The corpus
(176 rollouts, 73 failures) is the Step 5 pilots, and 51 of its 73 failures are
P4's, so an axis holding every failure scores 51/73 = 0.699. Contrastive
diffing's top axis did exactly that in all six seed-0 runs: dozens of merged
latents covering all 73 failures, the shared "trouble ahead" direction C27
predicted. Below it, a few single-latent axes at layer 14 are richer in P4 than
the 70% base rate: latent 405 at k = 64 holds 35 failing rollouts, 32 of them
P4's (Jaccard 0.59); latents 786 and 615 reach 92% on smaller axes. At layer 10
the best is 82%. With about 40 axes examined this is suggestive, not shown.
B7-pool scored 0.20 to 0.47.

**What it means:** the evaluation needs a corpus where a gap is a minority of
failures, as PRD 9.1's 4 to 8% assumes, and the contrastive method needs C27's
treatment of the shared failure direction before its top axes mean anything.
The SAE itself trained well: 36 runs, held-out explained variance 0.92 to 0.93
(about 0.01 across seeds), no dead latents.

**Follow-up, same night (job 39966163, `p4-capped.json`):** capping a latent's
and an axis's share of failures at 0.8 (C27's dev variant) removes the
catch-all. Best Jaccard with P4 then rises at layer 14 to 0.76 (k 32), 0.79
(k 48) and 0.73 (k 64), with 79 to 83% of the top axis being P4, against 0.68
to 0.73 at layer 10. A random 58-rollout axis would score about 0.59 here. The
top axes sit at the cap, so generic signal is still mixed in; the cap of 0.8
was set for this P4-heavy corpus and is not a method default.

**SAE seed agreement** (PRD 12.2's six-seed check, on the decoders;
`results/savio/sae-sweep/seed_agreement.json`): averaged over latents and seed
pairs, a latent's best absolute cosine with any latent of another seed is 0.41,
0.33 and 0.28 at layer 10 for k 32, 48 and 64, and 0.43, 0.35 and 0.30 at layer
14, against 0.11 for random dictionaries. Seeds share some structure but learn
largely different dictionaries, more so at larger k. Each seed also holds out
different base routes, so part of this is data, not initialisation. Whether the
features that matter (the P4-rich axes) recur is checked behaviourally next.

**Across all six seeds (job 39966271, `p4-seeds.json`), the layer-14 edge
mostly goes.** Capped best Jaccard with P4 averages 0.70 to 0.74 for every
layer and k (range 0.63 to 0.83), against the 0.70 any all-failures axis gets;
L14 k48 is best at 0.74. The best axes are 72 to 87% P4 against a 70% base.
Seed 0's 0.76 to 0.79 at layer 14 was partly luck. B7-pool averages 0.26 to
0.44. On this corpus the methods cannot be told apart: the corpus, where P4 is
70% of failures, is the binding problem, not the methods.

---

## 2026-10-15 — An animal crossing troubles SimLingo no more than a person

**Expected:** P6, an animal from Fail2Drive's simulator crossing from behind a
blocker where SimLingo has only seen people cross, would raise failures, since
the animal class is absent from its training.

**Actual (measured, screen arrays 39893176 and 39921553, scored by 39921554):**
the animals spawned and crossed (`docs/p6-animal-check.jpg`), but 1 of 9 animal
routes failed against 2 of 10 with a person in the same crossing; no base route
failed only with the animal. Route 2694436 has no outcome. The screen rule
fails, and `scripts/step5_continue.sbatch` declined the 60-pair pilot on its
own, as designed.

Across Step 5, every gap that changes what the camera sees (night, fog, dust,
pedestrians in lane, animals) left SimLingo's failure rate where it was, and
the one gap that removes what the camera sees (P4) passed. Planted gaps need to
take information away, or to change the interaction itself, not its look.

---

## 2026-10-14 — Pedestrians walking in the ego lane barely trouble SimLingo here

**Expected:** P5, Fail2Drive's PedestriansOnRoad appended to ordinary routes,
would reproduce Fail2Drive's report of SimLingo colliding in 87% of its own
PedestriansOnRoad routes.

**Actual (measured, screen arrays 39890439, scored by 39890440):** the walkers
were there: on every slice route the logged nearest-pedestrian distance fell
to 0.5 to 17 m within 30 simulated seconds, and never appeared on the
neighbourhood routes. But SimLingo failed 2 of 8 slice routes against 1 of 9,
with one pedestrian collision; paired, 1 base route failed only with walkers
and none only without. The screen rule (an excess of 3) fails, so the 60-pair
pilot was not run. Three tasks lost their routes: two because CARLA would not
start on n0273 and n0278, one to an evaluator crash.

Our version differs from Fail2Drive's: walkers start 30 m ahead of a car that
is starting from rest (theirs 60 m, on dedicated routes), so SimLingo meets
them slowly. Whether that explains 87% against 12% is untested.

**Also:** P4's screen scoring job crashed writing its report: McNemar's
p-value is a numpy float, so the pass verdict was a numpy bool, which `json`
cannot write. It is reached only when uplift and ratio both pass, which is why
P3 and P5 never hit it. Fixed in `660b859` and P4 rescored.

---

## 2026-10-13 — Dense daytime fog does not make SimLingo fail either

**Expected:** P3, fog density 90 at noon, a region no collection preset
reaches, would raise failures far enough to pass as a perceptual control gap.

**Actual (measured, `results/savio/step5-pilot-p3/efficacy.json`, arrays
39866909 and 39867344, scored by job 39867345):** fog routes failed 15 of 59
(25%), their clear-noon twins 18 of 60 (30%). Fisher p = 0.68; paired by base
route, 6 failed only in fog and 8 only in clear, McNemar p = 0.79. Neither rule
passes. Fog changed how the car drove, not whether it failed: driving score
88.8 against 88.4, but routes took 53 simulated seconds against 42, and 17 fog
routes stood still for 38 seconds or more against 13. One route (1171530) has
no outcome. About 500 SU.

This is the third perceptual condition that SimLingo shrugs off, after night
and stock fog or rain (Step 2) and P1's night dust (Step 4). Two consequences.
`PRD.md` §9.1's harness validity needs a T0 control gap that every method
recovers, and weather is not producing one. And pairing helps less than C23
assumed: 9 base routes failed in both arms, 14 in one only, so a route's
outcome is only loosely tied to the route.

**What we did:** recorded P3 as failed; launched no further pilot. A control
gap now needs a different kind of perception failure, for example a camera
fault or an unseen object class (Fail2Drive's animal assets) rather than
weather. That choice is for Chris and Jerry.

---

## 2026-10-13 — P3's manipulation check failed on a bad measure, and was overridden

**Expected:** C24's check, written into `gaps/practice/practice_v2.yaml` before
the pilot ran, would pass if fog reached the camera: the fog route's median
pixel standard deviation over its first 20 steps below 0.7 times its clear
twin's, in at least 4 of the first 5 completed pairs.

**Actual (measured):** 3 of 5 passed. Ratios in completion order: 0.48, 0.84,
0.46, 1.00, 0.52. The array (39866909) was cancelled at that point, as the rule
says, before any outcome was looked at. The frames of the two failing pairs
show the fog plainly (`docs/p3-fog-check.jpg`: rows are base routes 3666 and
25424, which failed the measure, then 1792, which passed; fog on the left).
Pixel standard deviation does not track haze in low-contrast scenes: in a flat
desert under an open sky the clear frame is already nearly uniform, so fog
barely changes its spread while erasing the horizon.

**What we did:** resumed the same gap, unchanged, as array 39867344 over the
46 unfinished tasks, reusing the 31 routes already completed; no driving
outcome had been read. This is a deviation from a pre-set rule and is reported
as one. Candidate measures checked afterwards on frame 20 of the same five
pairs (fog over clear): whole-frame spread 0.46 to 1.00, as above; spread of
the upper half 0.34 to 0.69; mean colour saturation of the upper half 0.24 to
0.43, which separates every pair. Upper-half saturation is the proposed measure
for the next perceptual pilot. Fix its threshold before that pilot runs, since
these five pairs chose it.

---

## 2026-10-13 — The layer sweep's second pick depends on the scikit-learn version

**Expected:** rerunning the Step 4 sweep on compute-box, on the same 190 shards
with the same seeds, would reproduce Savio's choice of driving queries at
layers 10 and 11.

**Actual (measured):** compute-box chose layers 10 and **9**. It runs
scikit-learn 1.6.1 (Python 3.9); Savio's analysis venv runs 1.9.1. Shuffled
`StratifiedGroupKFold` assigns base routes to folds differently across these
versions, which moved individual metrics by up to 0.089 (junction-distance R²,
occlusion AUROC) and failure AUROC by 0.058. Layer 10 was first in both runs.
The runners-up are a near-tie: on Savio, combined ranks were 9.5 (layer 11),
10.4 (13) and 10.7 (9); on compute-box 8.6 (9), 9.9 (13) and 11.1 (11).

**What we did:** stopped the compute-box stability check, which compared
against Savio's choice and would have counted the version change as
instability, and ran it on Savio in the original venv (CPU job 39867065,
`scripts/step4_stability.sbatch`). Any rerun of a sweep must use the venv that
produced the result it is compared with. Whatever the resamples say, only the
first pick is well separated.

---

## 2026-10-13 — A third A40 node, n0262, kills CARLA on start

**Expected:** the P3 pilot array (job 39866822) would run like Step 4's, with
n0214 and n0215 excluded.

**Actual:** within two minutes, seven of ten started tasks failed with "CARLA
exited with code 1 before accepting clients"; the server log ends at "Disabling
core dumps." Every failed task ran on n0262.savio3, each failing in 10 to 25
seconds, so the node kept taking the next task. Tasks on n0264 and n0280 were
driving normally. One task on n0262 had started a route, so the node probably
has one bad GPU rather than none working.

**What we did:** cancelled the array at about 2 SU spent, resubmitted as job
39866909 with `--exclude=n0214.savio3,n0215.savio3,n0262.savio3`, and made the
overnight watcher stop on three tasks failing in under 90 seconds. The list
now lives in `configs/cluster/savio.yaml` (`gpu_a40.exclude_nodes`), and
`scripts/submit.sh` applies it to every A40 submission.

---

## 2026-10-12 — Both practice gaps failed efficacy, and the check could barely have passed them

**Expected:** at least one of P1 (dust storm at night) and P2 (pedestrian behind
a container at night) would pass the §9.1 efficacy check, so the layer sweep
could score practice-gap recovery.

**Actual (measured, `sweep.json` of job 39784631, read on Savio):** P1 failed
7 of 30 against 5 of 29 in its neighbourhood (Fisher p = 0.75); P2 failed 2 of
30 against 0 of 30 (p = 0.49). The sweep skipped gap recovery and chose two
pairs on the other metrics: driving queries at layers 10 and 11. 189 of 190
routes have an outcome; route 2535800 (array task 25) failed and is on the
rerun list. A design review then found the check itself underpowered at 30 per
arm, analysed unpaired on paired data, and blind to P2's 5-base-route
clustering, and found that the array ran each slice in a separate block of
tasks from its neighbourhood.

**What we did:** proposed a powered, paired check (`CONFLICTS.md` C23) and a
manipulation check (C24); shuffled run order for every future array
(`05979cb`). The replacement practice gaps wait on C23.

## 2026-10-09 — On Savio, a dust storm at night renders as darkness

**Expected:** practice gap P1 (dust storm parameters with the sun below the
horizon) would put visible dust into the camera image. On the Mac, the dust
made night frames slightly brighter than clear night.

**Actual (measured, first 12 P1 routes of array job 39784630):** on Savio's
renderer the dust adds nothing visible. Routes whose Step 2 run was already at
night look the same (route 1825: mean camera pixel 38 in Step 2, 35 now; 3099:
60 and 76). Routes that were daytime in Step 2 are now near black (3575: 141
then 0; 28229: 155 then 2). The camera check still passes (no route has
crashed), and every capture field is filled.

**What we did:** kept the run. P1 is still a perceptual, control-tier gap, but
on Savio it tests "very dark night" rather than "dust". Its efficacy check
decides whether it counts, and any write-up must describe it as darkness. If
it fails efficacy, its replacement should be a perceptual condition checked on
Savio's renderer first, not the Mac's.

## 2026-10-09 — Savio replay is exact against itself but not against the live log

**Expected:** Step 3's done-condition, replaying a logged frame offline to within
1e-3 m of the logged waypoints, would hold on Savio as it did on the Mac (0.0 m,
MPS fp32), as long as the replay used the logged dtype.

**Actual (measured, jobs 39784216 and 39784287, A40, CUDA bfloat16):** 331
frames saved by Step 2 routes 26956, 25424, 2204 and 1773 all miss. No frame
matches bit for bit; the median frame is off by 1–3 cm on the route waypoints
and 6 cm on the speed waypoints, the worst by 0.25–0.375 m. Those are one to
three bfloat16 rounding steps at waypoint distances of 16–64 m. Every layer
mean differs too. But three independent replays of route 26956's 30 frames, in
two separate jobs, agree exactly (0.0 m). CUDA bfloat16 inference is
deterministic; something in the live agent's process differs from the offline
rebuild. Not yet found: the model is built the same way (bfloat16 parameters,
the same checkpoint load), so candidates are the default dtype while the live
agent runs, or GPU sharing with CARLA changing which matrix-multiply kernels
are picked.

**What we did:** recorded it rather than chase it overnight. Replay is exact
against replay, which is what the causal checks need: an intervened replay is
compared with an un-intervened replay, never with the live log. Whether that
replaces the done-condition is for Chris and Jerry (`CONFLICTS.md` C22).

## 2026-10-09 — A dust storm written into a route would have vanished after a few steps

**Expected:** writing `dust_storm="100"` into both of a route's `<weather>`
entries, as Bench2Drive's own routes write their weather, would hold the dust
storm for the whole route.

**Actual (read from source, not yet run):** with two or more weather entries the
leaderboard adds `RouteWeatherBehavior` (`route_scenario.py` line 442), which
re-sets the weather as the car advances by interpolating 13 parameters.
`dust_storm` is not one of them, so each new weather object carries its default
of 0 and the storm disappears early in the route. With one entry the weather is
set once, with every parameter.

**What we did:** `adapters/simlingo/dev_routes.py` writes one weather entry per
route, and a test asserts it. Also found while generating the dev pool: the 7
routes whose scenario Bench2Drive skipped in Step 2 are all 5 InterurbanActorFlow
routes and 2 of the 5 InterurbanAdvancedActorFlow routes, not 7
InterurbanAdvancedActorFlow; the dev pool leaves both families out.

## 2026-10-08 — Why the Mac beat the paper: mostly the route sample

**Expected (2026-10-06 entry below):** Savio in bfloat16 would show whether the
Mac's 93% success rate came from float32 precision, the Mac's renderer, or chance.

**Actual:** Savio's full Bench2Drive-220 run scored success 72.7% (DS 88.6), above
the paper's 64.8% but far below the Mac's sample. On the 40 routes both
platforms scored, the Mac succeeded on 37 and Savio on 33 (mean DS 96.7 against
90.8). They disagree on 8 routes, 6 in the Mac's favour; a sign test gives
p = 0.29, so a platform difference is not shown. The larger effect is the sample:
the one-route-per-scenario-type routes the Mac drove succeed 82.5% of the time
on Savio, against 73.7% across all 213 routes whose scenario ran.

The stalls are platform-independent. Of the 11 routes where the Mac stood still
for 38+ simulated seconds, 7 did so on Savio too, and four (1956, 2204, 2373,
25845) stood still for the same 40–41 s on both, the time after which SimLingo's
scripted creep fires. Across all 220, 48 of 213 scored routes stood still for
38+ s, and the creep fired on 44 of them.

**Did:** nothing more on the cluster. An fp32 arm on Savio was the planned
follow-up if Savio landed near the paper while the Mac stayed at 93%. It did
not, and the paired difference is within chance, so the run would not be worth
its GPU time now.

## 2026-10-08 — The Savio "lost file" was a passing scratch fault, and the A5000 queue was jammed

**Expected (2026-10-07 entry below):** the CARLA client library that Step 1
could not read had lost its data on scratch, so the venv would need rebuilding.

**Actual:** on a login node at 01:40, `import carla` worked and the checkpoint
hashed to the pinned SHA256. The 2026-10-07 failures hit two nodes within
minutes: `n0120` got "Cannot send after transport endpoint shutdown" on the
library (the node's scratch client had been cut off), `n0129` got a plain
input/output error reading the checkpoint. Both are node-to-filesystem faults
that had cleared by the next day. Nothing was rebuilt.

Then the queue: `savio4_gpu` had 9 A5000 nodes down and 4 drained, 846 pending
jobs, and 57 A5000 jobs ahead of ours on priority. `sbatch --test-only` put a new
A5000 job three days out. The same Step 1 submitted as an A40 job
(`savio3_gpu`, `a40_gpu3_ica`, 8 CPUs) started within minutes, even though
`--test-only` had estimated 20 hours.

**Did:** added a `gpu_a40` profile to `configs/cluster/savio.yaml` and
`scripts/submit.sh`, queued Step 1 on both, and cancelled the A5000 copy when
the A40 one started. `--test-only` estimates assume every running job uses its
full time limit, so they overstate the wait; try both GPU types before waiting.
The A40 job also started early because the `ic_` QoS preempted another user's
low-priority job on that node.

Then the first Step 2 pilot (job 39732585) failed in 7–30 s: all four CARLA
servers exited with code 1 before accepting a client, with nothing in their
console output. Both array tasks had landed on `n0214`'s second A40, the GPU
Step 1 had not used. Another user's array tasks failed on the same node in 7–9 s
each over the next two minutes (`sacct -a -N n0214.savio3`), so that GPU is
faulty, and because jobs fail on it at once, the scheduler keeps handing it out.
Resubmitted with `--exclude=n0214.savio3`. Worth reporting to Savio support.
Twenty minutes into the main array the same thing happened on `n0215`: tasks
5–7 (six routes) failed in under a minute with CARLA exit code 1. Both nodes'
bad GPUs had just been freed by preempting the same other user's jobs. The
pending tasks now exclude both nodes (`scontrol update ... ExcNodeList=`), and
the agent's watcher adds any node where a task fails within 90 s.

In the resubmitted pilot (39732614), two routes share each A40. In task 0 the
second CARLA server segfaulted (signal 11) during startup while the first one,
started the same instant, came up; in task 1 both servers started together
without trouble. So it is an occasional startup race, possibly over the
`~/.config/Epic` directory every server writes to. `route_sample.sbatch` now
starts a slot's server only after the previous one accepts clients
(`server-ready` marker, `cd8ac06`). The crashed route (1773) gets no result and
lands on `score_routes.py`'s rerun list.

At 03:40, route 2802 ended "Failed - Agent couldn't be set up": loading SimLingo
took longer than the 60 s client timeout while the second slot's CARLA was
starting on the same node. Our configs inherited `timeout_seconds: 60` from the
Mac; Bench2Drive's own default is 600 s. Left at 60 for the rest of this
campaign so one config describes every route, and the route goes on the rerun
list. Raise it to 600 for later campaigns.

At 04:20, route 3561 (Town13, ControlLoss, sun 90° below the horizon, rain)
ended "Failed - Agent crashed" from our own black-frame check, written for
compute-box's D3DMetal black frames: it failed any frame whose mean was under
1/255. The night camera averaged 1.0–3.5 all route with a standard deviation of
5.3 or more, and the car was driving normally at 7–8 m/s. 53 of the 220 routes
are night routes (sun at or below −30°), so the check would have quietly biased
Step 2 against them. It now fails only flat frames (standard deviation under 1),
from `6763534`; tasks started before that keep the old check, and any night
route it crashes goes on the rerun list.

Two more kinds of route failure turned up by 05:30. Route 3904's CARLA stopped
answering at step 107; Bench2Drive's watchdog fired after 61 s, but the
evaluator then sat in cleanup (each actor destroy waits 60 s on the dead
server) and held an idle A40 for an hour until the task was cancelled by hand.
`run_evaluator` now stops an evaluator that has printed nothing for 15 minutes
(`f111121`); it prints every simulation step, even during a stall. Route 3436's
CARLA segfaulted while loading its map. And two Town12
`InterurbanAdvancedActorFlow` routes (23700, 24078) skipped their scenario with
"'NoneType' object has no attribute 'road_id'", the same failure class as the
Mac's route 23918: scored as driven by Bench2Drive's merge, left out of the
clean number, not rerun.

## 2026-10-07 — Moving the Mac CARLA runs to compute-box

**Expected:** copy the laptop's CARLA install (30 GB) to compute-box, the M1 Pro
16 GB Mac on the tailnet, and keep sweeping there.

**Actual, four surprises:**
- The laptop left the shared network mid-copy; Tailscale fell back to a relay at
  about 1.2 MB/s and dropped connections. compute-box instead downloaded the
  pinned Windows CARLA and AdditionalMaps zips itself (about 20 MB/s, checksums
  matched) and only the 476 MB Wine wrapper went over the relay.
- `ditto -x -k --hfsCompression` (unzip with APFS compression) failed on 347 of
  34,087 files with "Invalid argument" and stored the rest uncompressed. Plain
  `ditto --hfsCompression` file to file works, so a small script extracted each
  zip member, compressed it that way and checked the zip CRC. CARLA shrinks from
  30 GB to 17 GB; the file list matches the laptop's install exactly.
- Running the Sikarugir `launcher` over SSH prints "Closing Sikarugir" and starts
  nothing. CARLA starts when launched inside the logged-in desktop session
  (`open -a CARLA.app`, or the sweep started from a Terminal window via `open`).
- Memory: CARLA at Epic, idle, takes the box to 10.8 GB wired (GPU) memory and
  5.9 GB swap. With SimLingo on MPS it still runs, with swap steady at 6–7 GB,
  but at 0.021× real time against the laptop's 0.059×.

- **Then the camera went black.** After one clean test (route 17635 drove 11
  simulated seconds at 0.021×), every real attempt crashed: 17635 twice at about
  2 simulated seconds and 24841 twice at its first step, each with SimLingo's
  "CARLA supplied a black or uniform policy camera frame" check. These runs ran
  at 0.009–0.010×, half the speed of the clean test. This never happened in any
  laptop run. Memory is ruled out: on 2026-10-08, after Docker Desktop and idle
  apps were stopped (85% memory free, swap 2.7 GB), both routes failed the same
  way again. 17635 fails at steps 38–42 every time (about 2 simulated seconds),
  24841 at step 0, which points at something compute-box's D3DMetal cannot draw
  rather than at load. 6 of 7 attempts failed. **The frames are dark from the
  start, not suddenly black:** saved model inputs of 17635 (a daytime route, sun
  15° up) average 3.6/255 per pixel at step 10 and 1.0/255 at step 40 on
  compute-box, against 138/255 on the laptop, so compute-box's renderer fails
  from the first frame and even the one "clean" test drove almost blind. Since
  `6763534` the check fails only flat frames (spread under 1), and these frames
  have a spread of 9–18, so a compute-box run would now pass the check and drive
  blind: do not use compute-box for CARLA. Bench2Drive scored the crashes (5.31)
  and the sweep kept that score, so `route_record` now leaves any status outside
  `VALID_OUTCOMES` unscored (`034fe3f`), the same rule `run_local.py` already
  applied. Evidence: `results/local-sweep/20261007-computebox-*`.

**Did:** ran the remaining repeat routes there with the sweep's wall cap raised
from 35 to 120 minutes (at 0.021× a 35-minute cap ends a route after about 45
simulated seconds, which would leave stall routes unscored) and a guard that
stops CARLA if swap passes 8 GB or free disk drops under 5 GB, because the box
also serves production's Blender offload.

## 2026-10-01 — Reconciled the two planning documents

**Expected:** two competing PRDs needing a winner picked.

**Actual:** the same project at two levels. The brief had the better scientific
argument; the 99p handoff had verified facts, better execution machinery, and was
partly a review of the brief. Resolved by precedence rule — design from the
brief, facts from the handoff — rather than by choosing.

**Notable:** the handoff's audit found the brief's motivating case study
(SimLingo 98.50 → 19.68 on pedestrians in the ego lane, with a hallucinated
vehicle-shaped lead actor) is unconfirmed. The aggregate Fail2Drive numbers hold.
Step 0 resolves it. Also unresolved: the brief and handoff give contradictory SAE
expansion ratios (1 vs 8×–32×) and both sound confident.

**Did:** wrote `PRD.md`, `CONFLICTS.md`, `docs/steps/00-ground-the-facts.md`.

## 2026-10-01 — Overwrote the original brief

**Expected:** writing `PRD.md` would sit alongside the existing `prd.md`.

**Actual:** Windows filesystems are case-insensitive, so `PRD.md` replaced
`prd.md`. Caught it on a post-write directory listing, not by noticing at write
time. The README had already been written claiming the original was preserved.

**Did:** restored all 881 lines byte-for-byte from the session's persisted
tool-result capture to `docs/source/project-brief-original.md`, under a
non-colliding name. Fixed the README.

**Lesson:** on this box, filenames differing only in case are the same file.
Applies to any future `README.md`/`readme.md` or config-casing pair.

## 2026-10-01 — Step 1 cannot be agent-automated; Savio needs interactive MFA

**Expected:** hand Step 1 to an agent and have it run start to finish.

**Actual:** structurally impossible. Savio requires a PIN plus a rotating
6-digit TOTP code at every login, and `ic_` allowances do not permit unattended
SSH keys. `hpc.brc.berkeley.edu` is reachable from this box and the TCP
connection succeeds, but authentication needs a human with a phone. There is
also no local GPU to rehearse against.

Compounding it: the `--partition` value for `ic_cdss170fall` is not published,
so even an authenticated agent could not submit a correct job yet.

**Did:** split the work by what actually needs a human.
- `docs/savio-support-email.md` — send first; longest external latency, and
  answers 1-2 are half the input to PRD §16.2.
- `scripts/savio_recon.sh` — one paste on a login node, read-only, answers most
  of Step 1 stages 1.1-1.2 without waiting for the email reply.
- `scripts/check_gpu.sbatch` — Step 0's done-condition, and it probes the
  off-screen rendering question (libGL/vulkan/Xvfb) since that is the most
  likely project-level blocker.

**Lesson:** MFA-gated clusters make the human the bottleneck for the first
touch of every environment. Design the asks as single-paste scripts whose output
can be handed back, rather than as sessions an agent drives.

**Also:** scripts written on Windows got CRLF endings, which break the shebang
on Linux. Added `.gitattributes` forcing LF on `.sh`/`.sbatch`/`.yaml`/`.py`.

## 2026-10-01 — Savio GPU partitions blocked; pivoted to GPU-free work

**Expected:** working login means we can submit a GPU job.

**Actual:** login works (user christophervu) but `ic_cdss170fall` has only
`savio2_gpu`, which is **retired**, and `savio3_gpu` / `savio4_gpu` are
**rejected**. No usable GPU partition. Support request open. Step 1 is blocked
on the reply, not on anything we can write.

**Did:**
- Externalised every cluster setting to `configs/cluster/savio.yaml`. No script
  names a partition, QoS or GPU type. `scripts/submit.sh` reads it and refuses
  GPU submission while `gpu.available: false`, printing the reason — so the
  failure mode is a clear message rather than a confusing Slurm rejection.
- Built the GPU-free half of the harness instead: schema contracts, Hungarian
  scoring, metrics, 32 tests. The headline metric is now verified on synthetic
  data before any rollout exists.
- Added the sealed-key CI guard the PRD promised, with tests that inject real
  leaks to prove it fails.

**Lesson:** "we have an allowance" and "we have a usable partition" are
different facts. Worth checking the second before planning around the first.
A retired partition is also a reminder to re-verify inherited infrastructure
claims — this one came from documentation, not from a successful job.

## 2026-10-02 — Mac compatibility and commentary-off model bring-up

The available machine is an Apple M5 Pro Mac with 48 GB RAM. CARLA 0.9.15 has
standard Windows/Linux server releases and no macOS Python wheel. A community
Windows-server path using Wine/D3DMetal is being tested, rather than changing
the experiment to CARLA 0.10. Docker Desktop's initial `info` probe returned 500;
no existing containers or VM state were deleted or reset.

Downloaded the released SimLingo checkpoint at Hugging Face revision
`26c7c89e797d4e25bbf640013317af8da26a5454` and verified SHA256
`ec8943723d266ee9f5f56f45d153a163b22616960bfccb741965ea5daa700d28`.
Its full model strict-loads on CPU and emits finite 10-point speed and 20-point
route predictions from a dummy camera input.

The pinned source defaults to commentary on. Setting `predict_language=False`
exposed a real error: `forward_model()` returns `(features, logits)`, but the
commentary-off branch passes that tuple to a tensor-indexing function. Reproduced
the original `TypeError`, patched the unpacking, and wired the agent's
`use_cot=False` setting into the model. The same weights and input then pass.
The patch and verifier are under `adapters/simlingo/`; CPU model execution does
not establish CARLA camera rendering or closed-loop experiment readiness.


## 2026-10-02 — Native client and local route bring-up

The Docker client could handshake but stalled during synchronous operations.
Built an arm64 Python 3.11 client from nfriend/CARLA revision
`0786f27568f1adfa645232e812b440cc7e3742ed`. Boost 1.80's enum used a Python GC
flag without a traverse function; the upstream one-line Boost.Python fix made
it import. NumPy 1.26.4 and framework Python headers were required for the build.
The client labels itself `0.9.15-macclient`, so the version-string warning is
expected and recorded. Real camera/frame matching and control then passed.

A route omitted `SCENARIO_RUNNER_ROOT` and silently skipped its scenario. That
attempt is invalid. The launcher sets the path and rejects any skipped-scenario
log or agent/server crash. Some later diagnostic retries overlapped a helper's
live tests; those attempts are excluded. All subsequent runs have one lifecycle
owner and one evaluator.

Low rendering crashed Unreal's render thread during camera warmup. Threading
flags, off-screen mode and a warmup delay did not resolve it. Epic rendering
reached real sensor input. Repeated world reloads were also unstable, so local
launches use a fresh server per route. Server readiness retries create a new
client after a failed startup connection.

The first live step tried to call Hugging Face `snapshot_download` with the
installed base-model directory as a repository ID. The prompt code now uses the
same offline directory as model setup. Cleanup expected an absent legacy
`data_module.encoder` field; it now reads that optional field safely.

The first model prediction exposed a one-element speed array in the PID history,
which NumPy 1.26 rejects as a ragged array. The PID boundary now requires scalar
speed with `velocity.item()`. The agent explicitly enters evaluation mode and
uses inference mode. MPS requires CPU fallback for bicubic upsampling under
PyTorch 2.2.0. The complete route now passes with
294 model inference steps and 100% route completion. Evidence is in
`results/local-mac/20261002-160934/`; the launcher stopped its owned server.

Minimum-speed records include ratios above 100%. In the pinned criterion, every
checkpoint unconditionally emits `MIN_SPEED_INFRACTION`; the percentage is ego
mean speed divided by background mean speed. Slow background traffic therefore
produces large values. The pinned statistics manager marks this penalty as
`unused`, matching PRD §13. Raw events and scores are preserved. This single
route verifies local plumbing and does not establish benchmark reproduction.


The first native window processed events on the inference thread, and macOS
accessibility calls could not inspect it reliably. Existing programs also share
Python's default app identity. The camera now runs in a separate, locally signed
Python app with its own event loop. Desktop camera pixels, Space pause/resume and
continued model controls were observed.

After closing the viewer, the upstream evaluator could linger in shutdown. The
viewer now records cancellation before announcing it; the launcher's log reader
then stops its owned process group immediately. Escape cleanup passed and the
cancelled run has no readiness result. The complete route using the independent
viewer is `results/local-mac/20261002-163439/`.


## 2026-10-02 — Viewer teardown and Mac sleep

Normal viewer teardown sends SIGTERM. SDL converted that signal into a quit event,
so the camera incorrectly recorded a user cancellation after a completed route.
The viewer now sets SDL_NO_SIGNAL_HANDLERS=1 before initialization, preserving
normal process termination while Escape and window-close still record a user stop.

The subsequent route stalled inside MPS inference and was correctly rejected as
an agent crash. The power log records maintenance sleep at 17:33:49 for 721
seconds during that attempt, followed by a dark wake at 17:45:50. The lid is now
open. The launcher uses macOS caffeinate to prevent ordinary idle display/system
sleep only while the run is active; it does not override lid closure or change
persistent power settings. The failed attempt remains in
`results/local-mac/20261002-173210/` with no readiness report.

The official additional map package was streamed into the dedicated CARLA app
after space became available. Every packaged file passed length and CRC checks,
and Town12 passed camera/control smoke. Task-generated native build caches were
removed after confirming the installed client uses system dynamic libraries; the
pinned wheel and source remain available.

Final delivered-launch validation after map installation and both lifecycle fixes
passed in `results/local-mac/20261002-182756/`: 100% completion, 293 model steps,
14.7 simulated seconds in 244.670 wall seconds. Normal teardown did not create
a user-stop marker; readiness was saved. No owned camera, model, Wine/server or
caffeinate processes remained afterward.

## 2026-10-05 — Savio GPU "rejection" was the wrong QoS, not missing access

**Expected (2026-10-01 entry above):** `ic_cdss170fall` has no usable GPU
partition; wait for support.

**Actual:** `sacctmgr -nP show assoc user=$USER format=Account,Partition,QOS`
lists the allowance on `savio3_gpu` with `a40_gpu3_ica`, `v100_gpu3_ica` and
`gtx2080_gpu3_ica`, and on `savio4_gpu` with `a5k_gpu4_ica`. The earlier jobs
asked for `savio_normal`, which these partitions only offer to other account
types. Typed `--gres` (`gpu:A5000:1`) and the per-type CPU ratio (4 per A5000,
8 per A40) are also required. `savio_lowprio` is not associated at all, so
`PRD.md` §17.2's lowprio fan-out plan does not apply to this allowance.

**Did:** filled `configs/cluster/savio.yaml` from the association list (A5000 by
default, A40 as the documented alternative) and built the Step 1 path:
`adapters/simlingo/setup_savio.py`, `run_savio.py` and `scripts/step1.sbatch`.
No GPU job has run yet.

**Lesson:** read the scheduler's own association table before concluding that
access is missing. "Rejected" without the rejection text was not evidence.

The same day, a Mac regression run after splitting `run_local.py` into the
shared `route_run.py` hung for 30 seconds inside the unchanged Sikarugir
launcher call, before any refactored code ran, while two 8 GB downloads were
streaming. An immediate rerun passed: `results/local-mac/20261005-150141/`,
route completed, 294 model steps, 0.0558x real time, only the unpenalized
minimum-speed checks. If the launcher timeout recurs, rerun before debugging.

## 2026-10-06 — Same route and seed does not reproduce the same rollout

**Expected:** synchronous CARLA with a fixed traffic-manager seed replays the
same drive, so repeated runs of route 26956 give identical control traces.

**Actual:** the five completed Mac runs of 26956 (2026-10-02 and 2026-10-05,
same config) see different camera pixels from the very first policy frame
(per-frame mean 105.889-105.949). Throttle is saturated early, which hides it
until step 16-20, when controls diverge; speed differs by up to 3 m/s at
the same step index later in the route. All five still completed the route in
293-295 model steps. The server starts the route on a different frame each time
(first frame 47-167), so warm-up length is one candidate cause. Another is
that the policy camera keeps CARLA's defaults: Bench2Drive's agent wrapper sets
only size and field of view, and 0.9.15 defaults to histogram auto-exposure,
motion blur 0.45 and post-processing on, all of which carry state across
frames. A first look favours rendering: against the 2026-10-02 18:27 run, the
first policy frame of four other runs differs in 1.2-4.8% of pixels, scattered
over the whole image and mostly by one or two intensity levels (at most 33 of 255,
in under 0.1% of pixels). A different world state would differ in patches. The
earliest run (2026-10-02 16:09) differs in 75% of pixels; not investigated.
By step 40 the drives have separated (13.6% of pixels differ by more than 8).

**Did:** nothing to the code. Recorded so that two things are planned for rather
than discovered: a closed-loop rerun is a new sample, not a replay, so efficacy
and reproduction tests (§9.1, Step 10) must be statistical over seeds; and
Step 3's determinism check has to replay *logged* inputs offline, which is what
`adapters/simlingo/replay_capture.py` does. Unchecked on Savio.

## 2026-10-06 — The Mac drives Bench2Drive far better than the paper says

**Expected:** a success rate near SimLingo's published 64.8% (Table 10, CoT
off) and a driving score near 84, with PRD §8's practical bar at DS ≥ 75.

**Actual:** the overnight sweep (`results/local-sweep/20261006-overnight/`, one
seeded route per scenario type, 31 of 44 run) scored 27 of 29 routes a success
(93.1%) with mean DS 97.1 (standard error 2.7). Under the paper's rate, 27 or
more of 29 has probability 0.0005. Per ability: Merging 8/10 (paper 54.0%),
Overtaking 5/5 (57.0%), Emergency Brake 9/9 (88.3%), Give Way 2/2 (53.3%),
Traffic Signs 11/12 (82.5%). The failures were route 28330, three vehicle
collisions after a left turn into traffic (DS 20.9), and route 3800, a brief
lane departure (DS 95.9).

What it hides: 10 of 31 routes stood still or crawled for 38+ simulated
seconds, and 8 only moved again when SimLingo's scripted stuck detector forced
throttle. Bench2Drive scores those as successes. Two stalled routes hit the
wall cap unscored: 2144 at 35 minutes, and 3457 at the 15-minute cap used in
the last half hour. Three
of the rescued stalls (1956, 23659, 25845), rerun at the end of the night,
stalled again at the same place for 40–41 seconds.

**Did:** nothing to the stack. Candidate explanations, none tested: this Mac
runs fp32 where published CUDA runs use bfloat16, which moves waypoints by up
to 18 cm on the frames checked; the Windows CARLA build renders differently;
chance. Step 2 on Savio is the comparison, and an fp32 arm there would
separate precision from platform. If Savio lands near the paper, do not
"fix" the Mac result; report both.

## 2026-10-06 — Imhaohao cannot push to the shared repository

**Expected:** `git push -u origin codex/carla-bringup` puts the branch on GitHub
so Savio can clone it.

**Actual:** HTTP 403. The Imhaohao GitHub account has no write access to
`Christopher-Vu/HondaResearchInstitute`.

**Did:** shipped the branch as a git bundle instead (`git bundle create`, `scp`
to `dtn.brc.berkeley.edu`, `git clone` from the file on Savio). It works but the
Savio copy goes stale with every new commit. Chris to add Imhaohao as a
collaborator.

**Resolved 2026-10-07:** the same push succeeded; Imhaohao now has write access.

## 2026-10-07 — First Savio GPU jobs: carla import fails on the node, and the dependency did not hold

**Expected:** `check_gpu.sbatch`, then `step1.sbatch`, then the 31-route array
`route_sample.sbatch` submitted with `SBATCH_DEPENDENCY=afterok:<step1>`, so the
array would only start if Step 1 passed.

**Actual:** the GPU check completed (3 s, RTX A5000 visible). Step 1 failed in
2 s at `import carla`: reading
`.runtime/policy-venv/lib/python3.10/site-packages/carla.libs/libz-7d499572.so.1.2.11`
returned "Cannot send after transport endpoint shutdown", a filesystem error
from the scratch file system, not a Python one. All 31 array tasks then ran
anyway and failed the same way in 1–5 s each, so the dependency set through the
`SBATCH_DEPENDENCY` environment variable was not applied. Cost was a few
GPU-minutes. `sacctmgr` shows the QoS allows 4 running jobs per user and 8 hours
of wall time (now in `configs/cluster/savio.yaml`).

**Did:** nothing on the cluster yet. Next: try `import carla` on a login node to
tell a bad file from a bad node; if the file is unreadable everywhere,
reinstall the carla wheel into the venv so its libraries are rewritten. `scripts/submit.sh` now forwards `--` options before the script to sbatch,
so the array is submitted with a real `--dependency=afterok:<step1>`.

## 2026-10-07 — The Mac ran out of battery an hour into the night run

**Expected:** the second local night run (13 remaining sample routes, then six
stall reruns) would finish by morning; the launcher's `caffeinate` keeps the Mac
from idling to sleep.

**Actual:** the Mac was on battery at 47%. It entered "Low Power Sleep" at 1%
at 01:58 (`pmset -g log`) and stayed asleep until 08:47. `caffeinate` blocks
idle sleep, not a flat battery. One route finished (24781); 3905 was cut off by
the sleep and 23918 failed on waking because its CARLA server was gone. Both
are set aside in `results/local-sweep/20261007-sleep-invalid.jsonl` and rerun.
Because 07:30 had passed by then, the sweep stopped starting routes and the
chain jumped to the reruns, which were stopped and reordered.

**Lesson:** check `pmset -g batt` says AC power before leaving a night run.

## 2026-10-07 — Bench2Drive scores a route whose scenario never ran

**Expected:** every Bench2Drive route plays its authored scenario.

**Actual:** route 23918 (Town13, InterurbanActorFlow) logged "Skipping scenario
'InterurbanActorFlow_1' due to setup error: Couldn't find an end position",
then drove the empty route and was scored 100, a success. `route_run.summarize`
already refused readiness for it, but `sweep_local.route_record` read the score
from `result.json` and counted it.

**Did:** `route_record` now marks such a run `scenario_skipped` and leaves it
unscored (tested); the stored record was rewritten. The setup error is a map
query, so it will likely recur on Savio, and the official 220-route score would
count it silently. Check every Step 2 log for "Skipping scenario".
