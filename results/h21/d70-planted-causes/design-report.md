# D70, design step: the pilot can be repaired, but no design under 3,000 SU finds a lead of +0.05

**Made-up data only.** A program made every drive, text and group. No number here is a measurement on a real pool, no real cause was chosen, and the program opens no data file. This is step 5 of review r72. The plan is `docs/research/experiments/d70-planted-causes/design-protocol.md`. No drive was made and no SU was spent.

## Answer

| Question | Answer in this made-up world |
|---|---|
| Can the pilot be repaired? | **Yes, at the same price.** If the drives of both models are added up, 12 roads and 4 candidate causes a half (216 drives) pass in 83% of tries at a 60% failure rate. The old rule passes in 46% |
| Do false calls stay at or below 5%? | **Only if both signals make lists of the same kind.** Then they are at most 3.1%. If the log has only six different texts, they reach 5.5% on 120 roads with one seed and 99.9% on 240 roads with two |
| Does the plan's third condition mend that? | **No. It blocks the real winner too.** With a real lead of +0.165 over an ordinary log it stops 88% to 98% of tries. So the plan as written names the captions in only 2.5% to 12% of such tries |
| Is there a design for +0.05? | **No, at no price and no size tried.** The best one finds it in 45% of tries, or in 22% with wide intervals (with 4 causes a half 64% and 35%) |
| Is there a design for +0.09? | **No, by the reading fixed in the plan.** One exists if the pilot keeps 4 causes a half and a drive costs at most 1.9 SU, but its power of 80.6% is near the line, and that choice was made after the numbers |
| Is there a design for +0.165? | **Yes, under two conditions.** It has 956 drives and costs 1,338 SU at 1.4 SU a drive, or 2,868 SU at 3. A drive may cost at most 3.1 SU on average, and the third condition must be replaced first |
| And at 28.5 SU a drive (UniAD's price)? | **Nothing is affordable.** 3,000 SU buy 105 drives, and the smallest pilot needs 216 |

**What this means for the plan.** H29's printed lead of captions over the log was +0.050 [-0.006, 0.094]. With 120 roads a lead of that size would be missed in 62% to 90% of tries. So "no winner" in such a test would not mean that there is no lead.

## Checked by a second program (added 2026-12-29)

A third agent counted the deciding numbers again with `second.py`, written before it read the functions of `design.py`. 126 of 128 rates of the main test agree. **Two results below do not stand as written:**

- **The recommended pilot (216 drives) is on the 80% line and not over it.** It passes in 79.3% of tries in the harder world if a cause is equally strong on both models. This report's 82.2% needs a strength drawn apart for each model.
- **"Beats the deals" is not safe everywhere.** At the wide width it leaves 9.6% false calls on 200 roads with 3 causes a half and a six-text log. On 120 roads with 3 causes it leaves 4.0%, and with 4 causes at most 2.1%.

So the recommended design is now the one with 6 candidate causes a half (1,052 drives). The joined answer is `docs/research/experiments/d70-planted-causes/feasibility.md`.

## Words

- A **planted cause** is something that we put into a drive so that it fails. A **visible** cause can be seen in a camera picture and a **hidden** one cannot. These are the two **halves**. A **clean** drive has no planted cause.
- The **pilot** is a small first test that finds causes that make the models fail. A cause **stays** if it passes the pilot's rule. The pilot **passes** if at least 3 causes a half stay. The **main test** is the real comparison, on other roads.
- The two **signals** are the captions and the **log** (CARLA's rule-break log with the type of the object that was hit). A **lead** is the captions' ranking score minus the log's.
- A **standard error** says how far a lead usually lands from its true value by luck. **The rule** names a side if the lead is more than 2.8 standard errors from 0 and has the same sign on both models. A **false call** names a side though both signals know equally much. **Power** is the share of tries in which a real lead is found.
- **Wide** means intervals 1.35 times as wide as on made-up pools, because real ones were wider.
- To **deal** is to hand the causes out to the roads again at random, while the lists of groups stay as they are.
- A **seed** fixes the other cars. Two seeds are two drives of the same road. An **SU** is Savio's unit of computing cost.

## The pilot

Every cause fails on 60% of roads. "Harder world" means that roads and causes differ, and that a hard road also hurts the clean drive. All 72 pilots stand in `design.json`. 40 of them work in both worlds.

| Roads | Causes a half | Seeds | Rule | Drives | Passes | Harder world | Passes at 50% | Keeps 4 causes a half (both worlds) | A useless cause stays | A cause that works on one model only stays |
|---:|---:|---:|---|---:|---:|---:|---:|---|---:|---:|
| 12 | 4 | 1 | old | 216 | 45.7% | 35.0% | 10.7% | 14.5% and 7.1% | 0.0% | 9.8% |
| 12 | 6 | 1 | old | 312 | 70.2% | 67.9% | 32.2% | 53.4% and 43.6% | 0.0% | 9.8% |
| 20 | 4 | 2 | old | 720 | 59.7% | 37.7% | 9.4% | 30.1% and 7.5% | 0.0% | 0.7% |
| 12 | 8 | 1 | old | 408 | **80.3%** | **82.2%** | 47.7% | 70.3% and 68.7% | 0.0% | 9.8% |
| **12** | **4** | **1** | **added up** | **216** | **83.1%** | **82.2%** | 47.4% | 53.8% and 43.6% | 0.2% | 34.1% |
| 12 | 6 | 1 | smaller margin | 312 | **85.9%** | **85.3%** | 50.5% | 73.0% and 64.5% | 0.0% | 15.3% |
| 12 | 6 | 1 | added up | 312 | **94.0%** | **96.0%** | 74.5% | 87.6% and 88.7% | 0.2% | 34.1% |
| 20 | 8 | 1 | own causes | 680 | **83.6%** | **87.9%** | 52.9% | 75.3% and 77.6% | 3.7% | 94.3% |

- **The review's three numbers hold:** 46% and 11% with 4 candidates, and 70% with 6. In the harder world the old plan passes in 35%.
- **More roads or seeds do not mend the old rule.** With 4 candidates it stays below 60% at every size. The number of candidates and the way of counting matter more.
- **The recommended pilot by the plan's reading** is the cheapest that works in both worlds: 12 roads, 4 candidates, one seed, "added up", 216 drives. A cause stays if the drives of both models together fail in at least 10 of 24, and in at least 6 more than the clean ones. On each model it must fail at least once more than the clean drives.
- **Its price is a weaker demand on each model.** A cause that works on one model only stays in 34% of tries. The old rule with 8 candidates (408 drives) keeps that at 10%.
- **At a 50% failure rate it passes in only 47%.** With 6 candidates that is 75%.

## The main test

1,000 tries for each cell. A power cell gives two numbers: with 3 causes a half, then with 4. The plan reads the lower one.

| Roads | Seeds | Drives | False calls, as made and wide | Six-text log, false calls with 3 and with 4 causes | +0.05 as made | +0.05 wide | +0.09 as made | +0.09 wide | +0.165 as made | +0.165 wide |
|---:|---:|---:|---|---|---|---|---|---|---|---|
| 120 | 1 | 720 | 3.1% and 2.1% | 5.5% and 0.1% | 23%, 38% | 10%, 17% | 66%, 87% | 38%, 60% | 100%, 100% | **94%, 100%** |
| 160 | 1 | 960 | 2.4% and 1.5% | 23.4% and 0.2% | 27%, 38% | 13%, 20% | 79%, 94% | 48%, 70% | 100%, 100% | **98%, 100%** |
| 200 | 1 | 1,200 | 2.0% and 1.0% | 51.5% and 1.7% | 31%, 50% | 15%, 26% | 87%, 98% | 55%, 81% | 100%, 100% | **99%, 100%** |
| 120 | 2 | 1,440 | 2.1% and 1.3% | 40.0% and 0.6% | 23%, 40% | 11%, 20% | 73%, 90% | 43%, 67% | 100%, 100% | **96%, 100%** |
| 240 * | 1 | 1,440 | 1.7% and 1.3% | 76.0% and 9.4% | 38%, 61% | 18%, 33% | 92%, 99% | 65%, 88% | 100%, 100% | **99%, 100%** |
| 160 | 2 | 1,920 | 2.1% and 1.3% | 84.8% and 7.2% | 32%, 51% | 17%, 27% | 84%, 96% | 55%, 75% | 100%, 100% | **99%, 100%** |
| 200 | 2 | 2,400 | 2.1% and 1.4% | 98.1% and 26.1% | 39%, 58% | 17%, 32% | 91%, 99% | 65%, 86% | 100%, 100% | **100%, 100%** |
| 240 * | 2 | 2,880 | 1.6% and 1.5% | 99.9% and 57.4% | 45%, 64% | 22%, 35% | 96%, 100% | 75%, 90% | 100%, 100% | **100%, 100%** |

\* With the pilot this needs more roads than the 220 routes of Bench2Drive. How many of those routes are separate roads is step 4's question. Even the smallest design needs 132.

- **False calls.** All eight tests are fair by the plan's reading. In at least one of the two halves a side is falsely named in up to 4.8% of tries [3.6%, 6.3%]. With ordinary 95% intervals the visible half alone reaches 11.1%, so the stricter rule is needed. If real luck is 1.35 times as large and the standard error does not see it, false calls reach 7.4%.
- **The six-text log breaks this.** On 120 roads with 3 causes it gives 5.5% [4.2%, 7.1%], and more in larger tests. So, as the plan fixed it, no main test may be read without the third condition or something in its place.
- **A second seed buys less than more roads.** 240 roads with one seed find each lead at least as often as 120 roads with two seeds, for the same 1,440 drives.
- **Roads needed for +0.05, by a formula and not by a run:** about 370 with 4 causes and 560 with 3. With wide intervals about 650 and 1,000.
- **If causes fail on only 45% of drives,** power for +0.09 on 120 roads with 4 causes falls from 87% to 78%, and from 60% to 48% with wide intervals.
- **If the log already names 70% of visible causes,** captions that name every one lead by only +0.138. A lead of +0.165 is then out of reach.

## The third condition must be replaced

The plan deals the causes again 1,000 times and reads nothing if the rule fires in more than 5% of deals. I ran it with 100 deals and 200 tries a case. These rows are for a log with ordinary texts. With the six-text log the third condition leaves even fewer, 0.5% to 6% for +0.165. The last two columns count tries in which the captions are named **and** let through.

| Roads | Causes a half | Real lead | Captions named by the rule | Deals in which the rule fires | Left by the third condition | Left if the lead must beat the deals |
|---:|---:|---|---:|---:|---:|---:|
| 120 | 3 | +0.165 | 100% | 47% | **12%** | 100% |
| 120 | 4 | +0.165 | 100% | 37% | **11%** | 100% |
| 200 | 3 | +0.165 | 100% | 73% | **2.5%** | 100% |
| 200 | 4 | +0.165 | 100% | 71% | **3.5%** | 100% |
| 120 | 3 | +0.09 | 64.5% | 9% | **35%** | 64.5% |
| 120 | 4 | +0.09 | 86% | 7% | **52.5%** | 86% |
| 200 | 3 | +0.09 | 81.5% | 18% | **35.5%** | 81.5% |
| 200 | 4 | +0.09 | 96.5% | 18% | **43.5%** | 96.5% |

- **Why it fails.** A list that follows the causes has another shape than a list that does so less. After a deal neither list follows the causes, but the shapes stay. So the captions still lead by +0.025 to +0.035 on average, and the rule fires. The condition punishes the very link that the test looks for. A larger test makes it worse.
- **A way that works here** comes from D63 in this study: count the side only if at most 2 of the 100 deals give it a lead as large as the real one. It loses none of the leads that the rule finds. If neither signal knows anything and the log has six texts, it cuts false calls from 45.5% to 3.5% (200 roads, 3 causes). If both know equally much and the log has six texts for the rest, false calls are at most 3.0%.
- **By the reading fixed before the run,** the third condition stops false names but does not let a real lead through. "Beats the deals" does both for +0.165. For +0.09 it falls short in one of the four cells, 120 roads with 3 causes, where the rule itself is too weak.
- **It is a candidate and not a choice.** It ran at the made-up width only, with 100 deals, and I added it after I saw the other numbers. With 200 tries, 3.5% could be as high as 7%.

## Price of each design

SU at three prices a drive: 1.4 is about what TF++ cost in H29 (estimate), 3 is a guess, and 28.5 is what UniAD cost (the review's division). Setup (20 drives), pilot and main test are all in. Bold is under 3,000 SU. The last column is rounded down. Every design needs the replaced third condition.

| Design | Finds | Drives | 1.4 SU | 3 SU | 28.5 SU | Highest average price under the cap |
|---|---|---:|---:|---:|---:|---:|
| pilot 12 roads with 4 candidates, test 120 roads | +0.165, also wide | 956 | **1,338** | **2,868** | 27,246 | 3.1 SU |
| pilot 12 roads with 4 candidates, test 200 roads | +0.09, only at the made-up width | 1,436 | **2,010** | 4,308 | 40,926 | 2.0 SU |
| pilot 12 roads with 6 candidates, test 120 roads with 4 causes a half (post hoc) | +0.165, also wide. +0.09, only at the made-up width | 1,052 | **1,473** | 3,156 | 29,982 | 2.8 SU |
| pilot 12 roads with 6 candidates, test 200 roads with 4 causes a half (post hoc) | +0.09, also wide, near the line | 1,532 | **2,145** | 4,596 | 43,662 | 1.9 SU |
| none | +0.05 | | | | | |

- **The two models may differ in price.** If TFv6 costs 1.4 SU a drive, HiP-AD may cost at most 4.8 SU in the first design. At UniAD's 28.5 SU for HiP-AD the first design would cost about 14,300 SU.
- **28.5 SU is likely a high mark.** It divides the cost of all UniAD jobs by the drives that finished, and most of those jobs ran into their time limit. So it holds waste that a better setup could avoid.
- **The pilot can fail too.** In the first design the pilot passes in about 82% of tries and the main test then finds +0.165 in 94% (wide). Together that is about 77%.

## What I advise (my judgement)

1. **Do not ask for pilot or main drives yet.** Ask only for the setup drives, because the price decides everything.
2. **Say in the request what the test can see:** a lead of about +0.165 on 120 roads. A lead of H29's size over the log is out of reach.
3. **Replace the third condition, and test the new one first** with wide intervals, 1,000 deals and a second writer's program.
4. **If a drive costs at most 2.8 SU, take 6 candidates a half** (312 pilot drives). It costs 96 drives more, passes in 94%, still passes in 75% if causes fail on only half of the roads, and mostly leaves 4 causes a half. With 4 causes the six-text error is also far smaller.

## Checks

- **Test:** `tests/test_d70_design.py`, 15 cases. It checks the review's pilot numbers, the exact pilot against random draws, the ranking score against the study's own scorer, the failure rates of the made-up world, and the deals.
- **Run again:** two stored blocks of 250 tries gave the same counts.
- **A second program** with its own world, grouping, score and rule, 500 tries a cell. I had read the first program before I wrote it, so it is no blind recount. It was temporary and is deleted.

| Cell | First program, as made and wide | Second program |
|---|---|---|
| Both signals know 60%, 120 roads, 4 causes: false calls | 2.3% and 1.9% | 2.4% and 0.8% |
| +0.05, 120 roads, 4 causes | 37.6% and 17.3% | 36.2% and 18.0% |
| +0.09, 120 roads, 4 causes | 87.1% and 60.1% | 86.0% and 62.4% |
| +0.165, 120 roads, 3 causes | 99.9% and 93.8% | 100.0% and 95.2% |
| +0.09, 200 roads, 4 causes | 97.6% and 80.6% | 98.4% and 84.4% |
| Six-text log, 120 roads, 3 causes | 5.5% and 3.3% | 4.6% and 4.2% |
| Six-text log, 200 roads, 3 causes | 51.5% and 18.0% | 50.2% and 23.8% |

## Where this differs from the plan or the review

- **The width is not exactly as the plan says.** The standard error grows by 1.35, but where the log has ordinary texts the luck grows by only 1.24 to 1.29 (second program), because the added noise is sized from the standard error, and that is smaller than the luck. If both grew by 1.35, false calls would be those of the made-up width, at most 3.1%. The 80.6% for +0.09 on 200 roads would fall just below 80% (by a formula).
- **Power for the middle lead is not the review's.** It found 80.6% and, wide, 50.3% on 120 roads. I find 87% and 60% with 4 causes, and 66% and 38% with 3. The two worlds differ in ways that I cannot check, because its program is deleted.
- **The review calls the plan's design sound.** Its third condition is not (section above).
- **Two agents did this work.** The first wrote the plan, the program and the first part. I checked its stored numbers, ran the rest of the second part, added the third part and wrote this report.
- **The plan's guesses:** right on the old rule, on +0.05 and +0.165, and on the third condition. Wrong that 200 roads are enough for +0.09 with wide intervals, which holds with 4 causes only. Wrong that "beats the deals" would miss the case in which both signals know equally much.

## What this does not show

- That real causes fail on 60% of roads, that real captions or a real log have these links, or that real lists have these shapes. How many different texts the real log gives is not known, and the six-text error depends on it.
- What either new model costs, if they run here, if 132 separate roads exist, and if the hidden faults can be built.
- What the third condition does with two seeds, with 160 or 240 roads, or with wide intervals.
- Anything about causes in general. The standard error covers roads and grouping runs, and not the choice of 3 or 4 causes.

## Runs

All on 2026-12-28, PST: first part 20:41 to 21:04, second part until 21:10 and from 22:54 to 22:57, third part 22:59 to 23:26, second program 23:26 to 23:36.

```bash
OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d70-planted-causes/design.py read
python -m pytest -q tests/test_d70_design.py
```
