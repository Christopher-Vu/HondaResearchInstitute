# Independent check of the H27b read (post hoc audit)

Every number marked "mine" is post hoc and decides nothing. Code: `check.py`, written from the prose definitions; it imports no
scorer of this repo. Output: `results.json`. About 2.5 minutes on 4 processes. Seed 20261224, 2,000 floor permutations, 2,000
pair draws.

## Answer

- **The decision stands: `high`.** My R is 2.19 against the stored 2.18. The counts, the units and the scores are identical.
- **The report leaves out what carries it.** One unit, PedestriansOnRoad (6 failing routes), scores 0.598; the other four score
  0.100 to 0.149, against floors of 0.094 to 0.114. Without that unit R is **1.21**. One 5-route group of pairs f2d-86 to 89 does this.
- **One conclusion rests on a wrong test.** The report calls the gap between 27 + 28 and 30 + 31 "not shown to be real"
  because two intervals overlap. The paired difference is +0.92 [0.04, 1.25] (mine), so its interval just clears 0.
- One table cell is misrounded (2.70 should be 2.69), and one explanation is too general (interval positions).

## 1. Numbers, mine against stored

| Seed | Scored | Failing | Lost |
|---|---|---|---|
| 27 | 199 | 61 | 1 |
| 28 | 194 | 65 | 6 |
| 29 | 196 | 62 | 4 |
| 30 | 192 | 63 | 8 |
| 31 | 182 | 64 | 18 |

All 15 equal `results/h27b/results.json`.

| Seeds 30 + 31 | Mine | Stored |
|---|---|---|
| Scored / failing | 374 / 127 | 374 / 127 |
| Primary units | Animals, BadParking, CustomObstacles, FullyBlocked, PedestriansOnRoad | same |
| m23 score | 0.21989 | 0.21989 |
| Floor (best size 12) | 0.1006; 20 streams 0.1004 to 0.1012 | 0.1009 |
| R | 2.187; 20 streams 2.17 to 2.19 | 2.180 |
| Interval of R | [1.14, 2.35] | [1.14, 2.30] |
| m23 minus B3-behaviour | +0.048 [-0.024, 0.118] | +0.048 [-0.022, 0.110] |
| B3-infraction minus B3-behaviour | +0.035 [0.002, 0.075] | +0.035 [0.004, 0.072] |

In all six refit pools the counts, the units and all seven row scores are equal, and no ratio differs by more than 0.013. The largest
difference in any median or interval end is 0.09 (ratio units), which is draw noise.

**No plausible floor changes the decision.** R leaves `high` only if the floor reaches 0.1293. Every group size from 1 to 12 gives
0.1007 (R 2.18). Ten overlapping random groups at their best size, 25, give 0.1026 (2.14). m23's own group sizes with the
routes shuffled give 0.1022 (2.15), and none of 2,000 shuffles reaches m23's score. Even the stored floor's 97.5th
percentile, 0.1274, gives 1.73.

## 2. Order of events

| Time (PT, 2026-12-23) | Commit | What |
|---|---|---|
| 15:24:25 | 1027a01a | Protocol |
| 15:47:00 | abd1aac3 | Reader and tests |
| 19:31:05 | 212ba9cd | Reader fixes |
| 22:54 to 22:59 | none | Read outputs copied to the laptop (file times) |
| 23:00:01 | bbda6206 | Result |
| next day 00:22:37 | 3f7d9596 | Intervals, fixed units, fixed groups |

Commit times come from the laptop's clock. The main checkout's fetch log also shows the protocol on `origin/main` by 15:27:26,
the reader by 16:12:52 and the fixes by 19:32:04.

**212ba9cd cannot affect the decision.** It writes `untested` where the old code stopped with an error, when a seed has no
scored route; both seeds have routes. It copies the seven rows of the job's `read-*.json` into the output. It moves the file writing into
a function. The bars, the limits, `decide`, the sentences, the units, the floor and the bootstrap are untouched. R itself
comes from the job's `read.py`, last changed on 2026-12-07. I also ran the 15:47 version on
the same data: its result, R, per-seed counts and every pool summary equal the committed `results.json`.

## 3. The pool

**Units.** 27 + 28 admits seven units and 30 + 31 admits five. The two missing are ConstructionPedestrian (failing 5 of 8 against 7 of 10
twins; it was 7 of 10 against 4 of 10) and ConstructionPermutations (8 of 9 against 6 of 8; it was 7 of 10 against 4 of 10).
Their twins failed more often, so the rate ratio fell below 1.5. The report gives the count of units but not the names. U4 holds the units fixed
and gives the same picture (2.52 against 1.35).

**One unit carries m23's level in every refit pool** (mine):

| Seeds | R | R without PedestriansOnRoad | B3-infraction without it |
|---|---|---|---|
| 30 + 31 | 2.19 | 1.21 | 1.97 |
| 27 + 28 | 1.27 | 1.36 | 1.77 |
| 27 + 31 | 1.51 | 1.03 | 1.41 |
| 28 + 30 | 2.51 | 1.08 | 1.85 |
| 27, 28, 30, 31 | 2.84 | 1.58 | 2.23 |
| 27 to 31 | 3.15 | 1.88 | 2.29 |

On 30 + 31, dropping any other unit leaves R at 2.33 or more. On 27 + 28, no m23 group isolates the pedestrian failures (unit score 0.061).

**Lost routes.** 26 of 400, against 7 of 400 on 27 + 28. By type (slice + twin): CustomObstacles 0 + 3, ConstructionPermutations 1 + 2,
RightOfWay 2 + 1, Animals 0 + 2, BadParking 2 + 0, ConstructionPedestrian 2 + 0, PedestrianCrowd 1 + 1, PedestrianOtherBlocker 0 + 2,
one each for HardBrake, ImageOnObject, ObscuredStop, OppositeConstruction, PassableObstacles, PedestriansOnRoad and
RightConstruction, none for FullyBlocked or Wall. That is no more uneven than chance (p 0.91). It is uneven by seed: 18 against 8.

**Bound on R from the lost routes, with the stored groups held fixed** (mine):

| Lost routes | R | Units |
|---|---|---|
| All passed | 2.19 | same five |
| All failed, in no group | 2.42 | CustomObstacles drops out |
| All failed, each in its unit's best group | 2.93 | CustomObstacles drops out |
| Worst of 67,392 pass/fail patterns | 1.63 (`no_conclusion`) | seven: ConstructionPermutations and RightOfWay enter |
| Each fails at its type's own rate, in no group | median 2.08, 95% range 1.82 to 2.53 | varies |

207 of the 67,392 patterns fall below 1.7, and 0.2% of the draws in the last row do. No pattern reaches `low`. **This is
not a full bound:** lost routes have no activations, and the groups would be refit with them. That
cannot be computed. It matters because R rests on one 5-route group, and one lost route (f2d-86, seed 31) is of that kind.

## 4. Sentences

**What the five-seed groups were fit on.** `cache_methods.py` scales the features and fits the PCA (the step that shrinks them to 32
numbers) on all 963 scored routes, then clusters only the 315 failing routes. So pass or fail does enter the fit: it picks which routes are
grouped. The Fail2Drive type does not. Every stored m23 group holds failing routes only (checked in all six pools).

**"Goes with the groups refit on that pool" is supported for m23 only.** On 27 + 28, five-seed minus refit is +0.84 [0.07, 1.09]
(mine, paired, groups fixed). Groups fit on 27, 28, 30 and 31 give 2.15, so seed 29 is not needed for the rise either. The
cause is one group: the larger fits isolate 5 of the 6 pedestrian failures of 27 + 28, and the 27 + 28 fit does not. m40 moves the other way
(1.38 refit, 0.98 fixed). A larger pool and different seeds change together, so the data do not say which one matters.

**"Points sit near the top" is half right.** The floor does rise in the resamples, from 0.100 to a mean of 0.126, while m23's median
score does not fall (0.220 to 0.229). About 60% of the rise comes from fewer distinct failing routes (80 of 127), and the rest from the repeats' weights. But the 32 printed points
sit between 44% and 103% of the way up their intervals, and 10 of them are below 75%.

### Exact corrections (not applied)

| File:line | Problem | Replacement |
|---|---|---|
| `results/h27b/report.md:14`, add after | The unit that carries R is not named | "One unit carries R: PedestriansOnRoad (6 failing routes) scores 0.598 and the other four 0.100 to 0.149. Without it R is 1.21 (post hoc, `results/h21/h27b-check-20261224/report.md`)." |
| `results/h27b/report.md:21` | query-mean is 2.69498 | "2.69" for "2.70" |
| `results/h27b/report.md:26` | m40 falls from 2.17 on 30 + 31 to 1.75 on four seeds | "Ratios can grow with pool size, so compare two-seed pools with each other only." |
| `results/h27b/report.md:32-33` | Seeds 27 and 28 are missing, although the protocol asks for them; the causes listed cover at most 17 of the 18 losses | "**Lost routes:** seed 30 lost 8 (192 scored, 63 failing), seed 31 lost 18 (182 scored, 64 failing); seeds 27 and 28 lost 1 and 6 (61 and 65 failing). No route was rerun. At 19:33 PT seed 31 had 10 crashes, 8 of them CARLA dying at startup, and three tasks that hung before driving (up to 9 routes). The losses are spread over 15 of the 17 types." |
| `results/h27b/report.md:39-40` | Too general, and the cause is incomplete | "Each resample holds fewer distinct failing routes and repeats some, which raises the random floor, so most points sit in the upper half of their intervals (one is just above its interval)." |
| `results/h27b/report.md:53-55` | True for m23 only; the fit is not described; overlap is not a test | "**m23's low reading on 27 + 28 goes with the groups refit on that pool.** With groups fit on all five seeds, m23 scores 2.11 on seeds 27 + 28 and 2.40 on 30 + 31; refit on each pair alone, 1.27 and 2.18. The larger fit isolates 5 of the 6 PedestriansOnRoad failures of 27 + 28 in one group, and the small fit does not. m40 moves the other way (1.38 refit, 0.98 fixed). The five-seed fit scales features on all 963 routes and groups the 315 failing ones, the scored routes included, so this is not a held-out score." |
| `results/h27b/report.md:56` | Overlap of two intervals does not test their gap | "**The gap between the two pairs just clears 0:** the paired difference is +0.92 [0.04, 1.25] (post hoc, `results/h21/h27b-check-20261224/report.md`). Groups and units are held fixed in each resample, so the noise of refitting is left out." |
| `docs/STATUS.md:38` | m23 only | "so m23's low H27 reading goes with the refit groups (descriptive). One unit, PedestriansOnRoad, carries R: without it R is 1.21 (post hoc)." |
| `docs/STATUS.md:40-41` | The check is done | "**Next:** apply the corrections of `results/h21/h27b-check-20261224/report.md`, then review r48, which prints H27b in the mock paper. Older paragraphs below that call H27b unread or running are out of date." |
| `docs/JOURNAL.md:16` | m23 only | "so m23's low first reading goes with the groups found on that small pool." |
| `research/findings.md:157` | "repeats" hides that two of the four refit two-seed pools without seed 29 are below 1.7 (1.27 and 1.51) | "**m23's level is high again on seeds 30 + 31, but not on every pool without seed 29 (H27b, own rule locked first, protocol 1027a01a, measured).** On" |
| `research/findings.md:161` | Overlap is used as a test; the carrier is missing | "goes with the groups refit on that pool (descriptive; the five-seed fit includes the scored routes; the paired gap between the pairs is +0.92 [0.04, 1.25], post hoc). One unit, PedestriansOnRoad, carries 2.18: without it R is 1.21 (post hoc). Its lead over" |

Worth adding to `results/h27b/report.md:4`: "The reader was edited at 19:31 PT, after the drives began and before any read
(212ba9cd); the edit cannot change the decision."

Every other sentence about H27b in these files, and every other cell of the two tables, agrees with the data. The locked sentence at line 11 is
quoted correctly. It speaks about this one pool; it does not say that every pool without seed 29 is high.

**The paired gap is close to its edge.** Over five draw seeds its lower end is 0.035 to 0.068 on primary units and 0.008 to 0.067 on
U4. I would not call the gap established.

## 5. Not checked

- **The refit itself.** The activations of seeds 30 and 31 are not on the laptop, so the groups were taken as stored. Code audit r32 found that
  m23's PCA is an unconverged approximation, and that a converged one changed 3 of 10 m23 groups on 27 + 28. R rests on one
  group, so this is the most useful check left: refit m23 on 30 + 31 with a converged PCA.
- **When each drive started, and why routes were lost.** Both need Savio's records. Memory use fits the stated GPUs: seeds 27 and 31 peak at 36 GB, and the
  other three stay under 24 GB.
- **That the Savio checkout ran the same `read.py` and `axes.sh`.** My scores match its output exactly, which covers the scoring but not the fit.
