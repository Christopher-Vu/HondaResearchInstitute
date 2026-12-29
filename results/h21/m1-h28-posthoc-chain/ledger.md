# M1 ledger: every post hoc look at H28's fresh-seed pool (2026-12-25, D53 added 2026-12-26)

No number here is new. Each one is copied from a committed report, cited as `file:line`. Line numbers are those of the
files at 7daa19a7. None of the cited files changed between 7daa19a7 and c758ef60, and every citation was rechecked at
c758ef60. D53's lines are those at c758ef60.

**The locked read.** H28's plan (7c8b2b77, `docs/research/experiments/h28-fresh-captions/protocol.md:37-42`) fixes one
number: caption minus B3-behaviour on the five-seed pool P5 (seeds 27 to 31), with its 95% pair-bootstrap interval. The
result is **`not_shown`, +0.021 [-0.027, 0.062]** (`results/h28/report.md:3-4`, `:15`; raw result 6bbb8252). The two
secondary pools P3 (27 to 29) and P2 (30 + 31) have "no bearing on the result" (`protocol.md:47`). P2 reads `replicates`,
+0.056 [0.013, 0.111] (`report.md:17`). That is a locked secondary, not a post hoc look, so it is not a row below.

**What counts as a look.** A look is a committed analysis, made after the locked read, that computed at least one number on
H28's fresh pool that the locked read did not. A code audit counts when it computed such a number (another reading, another
random stream or a new search). It does not count when it only recounted stored numbers. "Protocol first" means a plan was
committed alone before the code.

**Columns.** *Chosen after* is what was already known when the look was planned, from its own text. *Locked cell* is the
look's own value for the locked contrast (P5, caption minus B3-behaviour, rank-averaged score, pair bootstrap), or "none"
when the look has no interval on it. *Above 0 for captions* is any interval in the look, on any pool, metric, contrast or
unit share, whose lower end is above 0 in the caption row's favour. *Word* is the label that the look gave its own reading.

## The ledger

| # | Look | Commits | Plan | Chosen after | Metric or variant | Locked cell | Above 0 for captions | Word |
|---|---|---|---|---|---|---|---|---|
| 1 | H28 second descriptions | be847861 lock, 1f275c3a result | protocol first (`docs/research/experiments/h28-fresh-captions/second-round.md:3-4`) | the locked `not_shown` (`second-round.md:3`) | a new set of descriptions, same scorer | +0.023 [-0.014, 0.067] (`results/h28/report.md:30`); 12-run median +0.022 [-0.021, 0.064] (`:34`) | P2 +0.046 [0.002, 0.101] (`:32`) | post hoc; "Every word stays the same" (`:34`) |
| 2 | H28 order-free score | 1f275c3a | **no plan** (`results/h28/report.md:37`) | the locked read, and that good caption groups sit late in the order (`:39-42`) | top-10 best match (`order_free.py`) | none (other metric) | **P5 +0.106 [0.033, 0.174]**; round 2 +0.093 [0.033, 0.162] (`:48`); P2 +0.118 [0.047, 0.218] (`:50`) | "a lead to test and not a finding" (`:66`) |
| 3 | H28 check of order | 92ed9667, 3e91046b | **no plan** (`results/h28/check.md:3-4`) | look 2 and its proposed cause, ranking by size (`check.md:23`) | random, best and size order; order-free without Animals | none | none. Size minus random on P3 is +0.040 [0.013, 0.071] (`report.md:61`), which favours the locked order and not captions | "Size order is not shown to be the cause" (`report.md:55`); P5 order-free without Animals +0.069 [-0.009, 0.131] (`report.md:53`, `check.md:26`) |
| 4 | Code audit r37, reverse tie order | bd088ec0 | no plan | the locked read and looks 1 to 3 | equal-size caption groups in reverse name order | +0.016 [-0.029, 0.059] (`results/h21/code-audit-20261224-r37.md:36`) | none | "no pool's word changes" (`results/h28/report.md:84`) |
| 5 | D46, seeds and units | 5d733478 plan, 23845874 result | protocol first | the locked read, its check and round 2 (`docs/research/experiments/d46-h28-seeds-units/protocol.md:3-4`) | leave one seed out, single seeds, unit shares | every leave-one-seed-out interval includes 0 (`results/h21/d46-h28-seeds-units/report.md:16-17`, `:32-36`) | CustomObstacles share +0.027 [0.008, 0.053] (`:89`); P2 seed 31 alone +0.070 [0.030, 0.138] (`:40`); round 2 seed 29 alone +0.046 [0.009, 0.113] (`:52`) | "Post hoc, descriptive", H28 stays `not_shown` (`:3-5`) |
| 6 | Code audit r38, keep reading of D46 | c5f841a6 | no plan | look 5 | the pool's first 10 groups kept on a seed subset; ten more random streams | P5 leave-one-seed-out -0.009 to +0.006, all include 0 (`results/h21/code-audit-20261224-r38.md:138`) | P3 groups, seed 29 alone +0.074 [0.011, 0.166]; P2 ladder step (b) +0.055 [0.010, 0.105] (`:30-32`) | "No statement ... changes" (`:32`) |
| 7 | D47, inside CustomObstacles | 0e5bb005 plan, 7fa8b8f7 report | protocol first; its gate G3 failed and it was reported anyway (`results/h21/d47-customobstacles-share/report.md:32-34`) | look 5, which named the unit (`docs/research/experiments/d47-customobstacles-share/protocol.md:10-13`) | groups, pairs and tie order inside one unit | every single-pair removal keeps the lead's interval across 0 (`report.md:160-170`) | share +0.027 [0.008, 0.053] (`:140`) | "Post hoc, descriptive", H28 stays `not_shown` (`:3-6`) |
| 8 | Code audit r41 of D47 | fa77bf71 | no plan | look 7 | the rebuilt reading in the subset search | none new | rebuilt P2 share +0.042 [0.009, 0.074] (`results/h21/code-audit-20261224-r41.md:129-130`) | "keep, with a narrowed claim" (`:38`) |
| 9 | D48, metric, interval and tie order | ff9cc553 plan, 358e022a run, eaf5f2ba report | protocol first | the locked read, its check, round 2, r37 and D46 (`docs/research/experiments/d48-h28-metric-interval/protocol.md:3-4`) | top-1, top-5, top-10; BCa, two cluster bootstraps; both tie orders; six streams | the locked metric gives `not_shown` under every method, tie order and stream (`results/h21/d48-h28-metric-interval/report.md:48`) | **P5 top-10 +0.106 [0.033, 0.174]**, the number of look 2 (`:31-32`, `:79`); top-10 minus B3-infraction +0.092 [0.016, 0.162] (`:79`); top-1 above B3-infraction on all three pools, but for 3b on P5 (`:221-222`); P3 under copy-as-cluster, which prereg A1 rules out (`:37-38`) | "None of these is a reading" (`:50`); 288 method intervals plus 360 at other seeds (`:184`) |
| 10 | Code audit r40 of D48 | 8f04397e, 19351e90 | no plan | look 9 | the variant methods on five more streams | BCa, 3a and 3b rerun on five more streams; "No locked word ... changes on any stream" (`results/h21/code-audit-20261224-r40.md:41-45`) | P3 reversed ties, copy-as-cluster, above 0 on three of six streams (`:42-43`); P5 top-1 minus B3-infraction under 3b, lower end +0.0002 to +0.0017 on the five other streams (`:44-45`) | the locked P5 cell stays `not_shown` (`:31`) |
| 11 | D49, the other rivals | fb468311 plan, e14aca26 code, 2ffed6ba results, caa608ee report | protocol first | the locked read, D45 to D48 and r38 (`docs/research/experiments/d49-h28-other-rivals/protocol.md:3-5`) | caption minus B3-infraction and minus m23, by unit and seed | P5 leave-one-seed-out as look 5 (`results/h21/d49-h28-other-rivals/report.md:134-138`) | **P2 caption minus m23 without PedestriansOnRoad +0.112 [0.040, 0.186]** (`:213`); unit shares against m23, such as P2 CustomObstacles +0.048 [0.019, 0.081] (`:200`) | "nothing here tests captions against them" (`:7`) |
| 12 | Code audit r42 of D49 | 9f9c37a9, 3bca662e | no plan | look 11 | a second random stream (seed 42) and ten more | every D49 interval on 12 streams: "No end outside the 0.008 band changes sign in any of the 11 streams" (`results/h21/code-audit-20261224-r42.md:146`). D49's P5 leave-one-seed-out intervals of caption minus B3-behaviour have every end 0.020 or more from 0 (`d49.../report.md:134-138`), so all include 0 on every stream | P2 lead without FullyBlocked: lower end -0.0018 to +0.0007 on seed 42 (`results/h21/code-audit-20261224-r42.md:142`) | three words change, all on ends D49 had named (`:27-30`) |
| 13 | D50, single pairs | e1da2892 plan, 4ff45df7 code, cf6e3525 report | protocol first | the locked read, D46, D47, D48, r37 and r38 (`results/h21/d50-h28-pair-influence/report.md:234`) | leave one pair out, greedy removal | none: "every value here is a point estimate without an interval" (`:25-26`) | none (no interval) | "rests on a few pairs" (`:3`) |
| 14 | Code audit r43 of D50 | 24e80802 to 139b29b7 | no plan | look 13 | an exhaustive search of every set of up to three pairs | none | none (points only) | greedy's set is "the only set of three or fewer pairs" (`results/h21/code-audit-20261225-r43.md:172`) |
| 15 | D51, each pair's seed copies counted once | 63a1934e plan, 77ead20f code, aa63d33e results | protocol first | the locked read, D26 and D46 to D50; D50 pointed at FullyBlocked (`results/h21/d51-h28-pair-collapsed/report.md:221`) | any-copy, majority and role-merged rules; rank-averaged and top-10 | +0.0215 [-0.0490, +0.0717] (`:76`) | top-10 any-copy +0.1286 [+0.0235, +0.2010] (`:85`); majority +0.0976 [+0.0030, +0.2703] (`:88`) | "sign flips", only against B3-infraction (`:3`) |
| 16 | Code audit r44 of D51 | d7110a21 | no plan | look 15 | the route level's middle caption runs kept at pair level | none | none (terms only) | "keep, narrowed in wording" (`results/h21/code-audit-20261225-r44.md:242`); the pair-level lead is +0.021, not +0.022 (`:36-37`) |
| 17 | D52, every subset of the seeds | 273598c3 plan, ac88ed2a code, 4930e044 results | protocol first | the locked read and D46 to D51 (`docs/research/experiments/d52-h28-seed-count/protocol.md:3-4`) | all 31 seed subsets; rank-averaged and top-10 | all 31 subset intervals include 0 (`results/h21/d52-h28-seed-count/report.md:10`) | top-10 above 0 on 27 of 31 subsets (`:21-23`); top-10 minus B3-infraction on 21 of 31 (`:23`) | "H28 stays `not_shown`" (`:5`) |
| 18 | D53, each grouping run | 4e1aa9bb plan, 001d3851 code, f1b39a3c and 2cc220d7 results | protocol first (`results/h21/d53-h28-run-count/report.md:3-4`); per-unit points added after the first run, to explain the top-10 split (`:298-301`) | the locked read and D46 to D52 (`docs/research/experiments/d53-h28-run-count/protocol.md:3-4`) | each of the six caption runs alone and all 63 run subsets; rank-averaged and top-10 | each run alone +0.0116 to +0.0289, all six include 0 (`report.md:11-12`); all 63 subsets include 0 (`:15-16`); six runs +0.0208 [-0.0270, +0.0618] (`:263`) | top-10 runs 0 to 3 alone +0.104 to +0.119, each above 0 (`:23-24`, `:96-99`); top-10 above 0 on 56 of 63 subsets (`:183-188`, 7 include 0 at `:28`); top-10 minus B3-infraction above 0 on 42 of 63 (`:190`) | "not carried by one run" (`:13`); "H28 stays `not_shown`" (`:5`) |

**Not a look at H28.** D45 (`results/h21/unit-reliance/report.md`, d79dfbad, 2026-12-24 00:59 PT) scored m23 on the fresh
pools before H28's plan existed (7c8b2b77, 01:34 PT). It is the reason D46 and D49 ask about PedestriansOnRoad, so it feeds the
chain, but it is not counted here.

**Not a look: code audit r45 of D52** (`results/h21/code-audit-20261225-r45.md`, db80bb5f). It recounted D52's stored
numbers with separate code (3,060 numbers to 1.3e-15, `:32-35`). The facts it adds are about group handling and differences
between stored cells (`:157-170`), not a new score of the caption lead, so by the rule above it is not counted.

## Counts

**These counts stop at D53 (look 18). In all there are at least 35 looks (2026-12-29, with D74).** Look 35 (D74) is entered before its
first number, and its outcome is filled in later. Of the first 34, all 16 that put an interval on the
locked cell or on a direct variant of it include 0, and 20 put some interval above 0 for captions. Code audit r47 lists the first
19 again (`results/h21/code-audit-20261226-r47/ledger.tsv`, with H28's own recount as a look of its own). Reviews r61 to r68 add the later rows, and
looks 26 to 35 stand in `results/h21/review-20261228-r68.md`, section 3. D74 (`docs/research/experiments/d74-false-winners-equal-lists/protocol.md`) is the
newest one.

**Note, 2026-12-29 at 03:28 PST.** For look 34 the sentence "all 16 include 0" holds for the variants that D72 planned. Its second reader tried 16 other ways to build
behaviour's separate list after the numbers were known, and two of them leave a lead above 0 on the locked cell with both sets of descriptions, because
they make behaviour's list worse. The numbers stand in the same section 3, under look 34.

- **Looks in this file: 18.** 9 have a plan committed first (looks 1, 5, 7, 9, 11, 13, 15, 17 and 18). 9 have no plan: H28's order-free
  score and its order check, and seven code audits that computed a new reading, stream or search. All 18 came after the
  locked read. 15 of them (looks 3 and 5 to 18) were planned after an earlier look in this ledger and name it as their
  reason, as the *Chosen after* column shows.
- **On the locked cell, 0 of 12 exclude 0.** Twelve looks give an interval on the locked cell or on a direct variant of it
  (looks 1, 4, 5, 6, 7, 9, 10, 11, 12, 15, 17 and 18). Every one includes 0.
- **Above 0 for captions somewhere: 13 of 18** (looks 1, 2, 5 to 12, 15, 17 and 18). The other five (looks 3, 4, 13, 14 and
  16) report no such interval. Look 12's case is one interval end that crosses 0 on one random stream of twelve.
- **Those above-0 intervals sort into four families.**
  - **Top-10 on P5 is one look, printed five times.** +0.106 [0.033, 0.174] is look 2's number. Look 9 says it was
    "already known from H28's order-free check" (`d48.../report.md:31-32`). Look 15's route-level top-10 is the same
    +0.1061 [+0.0335, +0.1736] (`d51.../report.md:85`). Look 17's five-seed top-10 is the same +0.106 [+0.033, +0.174]
    (`d52.../report.md:216`). Look 18's six-run top-10 is the same +0.1061 [+0.0335, +0.1736] (`d53.../report.md:102`). So
    looks 9, 15, 17 and 18 do not add evidence that top-10 is above 0. They re-score the same metric on the same pool,
    subsets of it or a recount of it. Look 18 adds one new fact against it: the top-10 lead depends on the grouping run.
    The two runs that put people and animals in one group lead by +0.039 and +0.031, both including 0
    (`d53.../report.md:24`, `:100-101`), and the run spread is about one bootstrap SD (`:27`).
  - **Unit shares** (looks 5, 7, 8 and 11). A share that is above 0 says where the arithmetic falls inside a lead that
    itself includes 0.
  - **The secondary pool P2** (looks 1, 5, 6, 11 and 12), which the plan gave no bearing on the result.
  - **A variant that the plan or prereg A1 rules out**, or a rival that was never H28's (looks 9 and 10 on copy-as-cluster
    intervals; look 11 against m23).
- **Intervals.** No look corrects for the others, or for its own many intervals. D48 alone computed 648
  (`d48.../report.md:184`).

## Unverified

- The commits and times come from `git log`. That no number existed before a plan's commit rests on each worker's word.
- The count of looks is a floor. An analysis kept outside `results/h21/`, `results/h28/` and
  `docs/research/experiments/` was not searched for.
