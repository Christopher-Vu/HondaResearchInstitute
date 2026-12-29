# D70, design step: can the plan for new drives be repaired? On made-up data only

**Made-up data.** Written 2026-12-28 at 20:39 PST and committed alone, before any D70 program exists. This is step 5 of review r72 (`results/h21/review-20261228-r72.md`, sections 5 and 6). No number that comes out of it is a measurement on a real pool, and no real cause is chosen here. The program opens no data file. It asks for no drive.

## Words

- **Planted cause:** something that we put into a drive on purpose so that it fails. A **visible** cause can be seen in a camera picture. A **hidden** one cannot. The two kinds are the two **halves** of the plan. A **clean** drive has no planted cause.
- **Pilot:** a small first test that finds out which causes make the models fail. **Main test:** the real comparison, on other roads.
- A cause **stays** if it passes the pilot's rule. The pilot **passes** if at least 3 visible and 3 hidden causes stay.
- **Signal:** what the failures are sorted by. Here there are two, the captions and the **log** (CARLA's rule-break log with the type of the object that was hit).
- **Link:** the chance that a signal's text about a failing drive names the planted cause.
- **Lead:** the captions' ranking score minus the log's. **False call:** the rule names a winner though the two signals are equally good.
- **Standard error:** how far a lead usually lands from its true value by luck alone. **Power:** the share of tries in which the rule finds a lead that is really there.
- **Traffic seed:** the number that fixes the other cars. Two seeds mean two drives of the same road. **SU:** Savio's unit of computing cost.

## Question

Review r72 checked the plan (936 drives: a pilot with 12 roads and 4 candidate causes a half, then a main test with 120 roads) and found two weak places. The pilot passes in only 46% of tries if causes fail on 60% of roads. And a lead of the size of H29's lead over the log (+0.050) would probably be missed. So:

1. Which pilot passes in at least 80% of tries at a 60% failure rate, and still throws out causes that do nothing?
2. Which main test keeps false calls at or below 5% and finds leads of +0.05, +0.09 and +0.165 in at least 80% of tries?
3. What does each design cost, and does any stay under 3,000 SU?

## What is known before this plan

| Number | From |
|---|---|
| The pilot passes in 93% and 47% of tries at failure rates of 60% and 50% if each model is counted alone and the clean drives are left out. With both rules it passes in 46% and 11%, and in 70% (at 60%) with six candidates a half | review r72, section 5 |
| Rule of 2.8 standard errors: 1.3% to 4.5% false calls. Power 98.6% to 100% for +0.165, and 80.6% for +0.091, or 50.3% if intervals are 1.35 times as wide. With 200 roads and wide intervals 74.8% | the same, 120 roads and 4 causes a half |
| Pooled half-width of a 95% interval: about 0.042 at 120 roads and 4 causes, 0.053 at 3 causes | the planner's log, made-up pools |

The programs behind these numbers are deleted, and the planner's final one is not in the log. I read the planner's earlier programs there. Some choices below are taken from them. The program is new.

## The made-up world

"Guess" marks a choice that nobody has measured. "Printed" marks a number from a paper or a report.

1. **Models.** Two, as in the plan. Their clean drives fail at 6.7% and 29.3% (printed: 93.3% and 70.7% success on Fail2Drive's known routes for TFv6 and HiP-AD. I saw the second in the paper that lies in the repository. The first comes from another agent's notes and is not checked by me). That other roads give the same rates is a guess.
2. **Main test.** Each road gets one visible and one hidden cause, dealt at random so that the counts differ by at most one. Each model drives each road three times a traffic seed: clean, visible, hidden.
3. **Failures.** A road has a difficulty with a normal spread of 2.5 on the logit scale, half of it shared by the two models. (The logit scale turns a chance p into log(p / (1 - p)).) The 2.5 is the planner's fit to SimLingo's seen test pool, so here it is a guess. A drive with a planted cause fails if the road alone would make it fail or if the cause does. The cause's own chance differs between causes (spread 0.6) and between roads (spread 1.3), both guesses. Its level is set so that drives with a cause fail in 60% of cases on average on each model.
4. **Texts.** A failing drive with a cause gets a text that names the cause with chance *link*. The draw is made once for a road and a cause, so a second traffic seed does not help the naming (guess, the careful side). Otherwise the text names only the road with chance 0.6, as in D67, and else nothing that another drive shares. A clean failing drive has no cause to name. The two signals draw apart from each other.
5. **One grouping step for both signals,** as the review asks. 20 runs. Each run has 8 to 10 separate groups with sizes from a Dirichlet(5) draw (a way to draw random shares that add up to 1), sends each text to one group, and lists the largest group first.
6. **Score.** The study's ranking score: for one cause, the mean over k = 1 to 10 of the best overlap (Jaccard: shared drives divided by all drives in either set) among the first k groups. Then the mean over the causes of a half and over the 20 runs.
7. **Links.** The log names visible causes with chance 0.5 and hidden ones with chance 0.3 (guesses). The captions name hidden causes with chance 0.3 too. Their link on visible causes is set for each design so that the mean lead is +0.05, +0.09 or +0.165. For this, 200 made-up pools are scored at links 0.5, 0.6, 0.7, 0.8, 0.9 and 1, and the link is read off by straight lines between them. If link 1 does not reach a lead, the report says so.
8. **The standard error** comes from 400 draws. Each draw takes roads with replacement, the same roads for both models, and takes the 20 runs of each list with replacement.
9. **The rule.** A side is named if the lead, averaged over the two models, is more than 2.8 standard errors from 0 and has the same sign on both models. The plan's third condition (deal the causes again 1,000 times, and read nothing if the rule fires in more than 5% of deals) is **not** simulated, because it would take 1,000 times as long. It can only take calls away, so the real power would be equal or lower.
10. **Two widths.** *As made up:* as above. *1.35 times:* real intervals were wider than made-up ones, so both the luck and the standard error grow by 1.35. Each model's lead gets extra normal noise with a spread of its standard error times the root of 1.35 squared minus 1.

**Cases without a lead.** Both signals have the same link on both halves: 0, 0.3, 0.6 or 0.9. **A stress case beside them:** neither signal knows anything about the causes, but the log has only six different texts, with shares 38%, 22%, 15%, 12%, 8% and 5% (guess). Its lists then have another shape, and D67 found that this alone can make a rule name winners.

## Candidates

**Pilots.** Every candidate cause is driven on every pilot road by both models, and one clean drive goes with them.

| What | Values |
|---|---|
| Roads | 12, 16, 20 |
| Candidate causes a half | 4, 6, 8 |
| Traffic seeds | 1, 2 |
| Rule for staying | **old:** on each model the cause fails in at least 5/12 of its drives, and in at least 3/12 of the drives more than the clean ones do. The same 3 causes a half must stay on both models |
| | **smaller margin:** the same with 2/12 in place of 3/12 |
| | **own causes:** the old limits, but each model may keep other causes. Each needs 3 a half |
| | **added up:** the drives of both models are added. The sum must fail in at least 5/12 of drives and in 3/12 more than clean, and on each model the cause must fail at least once more than clean |

Limits are rounded up to whole drives. With 12 roads and one seed the old rule is 5 and 3.

**Main tests.** 120, 160, 200 or 240 roads, one or two traffic seeds. The pilot decides if 3 or 4 causes a half go on (never more than 4), so each main test is run with 3 and with 4.

**Drives:** setup 20 (ten for each model), pilot 2 x roads x (2 x candidates + 1) x seeds, main test 2 x roads x 3 x seeds. The old plan gives 216 + 720 = 936.

## How the numbers are made

- **Pilot, main reading:** worked out exactly, with no random draws. Every drive with a cause fails with chance 60%, every clean drive at its model's rate, and all drives are independent. This is what the review did. Also at 50% and 75%.
- **Pilot, harder reading:** 20,000 random tries in the world of points 1 to 3, where causes and roads differ and a hard road hurts the clean drive too.
- **Causes that do nothing:** the exact chance that a cause that fails only as often as the clean drives stays. Also for a weak cause that adds 10 points.
- **Main test:** 1,000 tries for each of the 16 cells (4 numbers of roads, 1 or 2 seeds, 3 or 4 causes). With 1,000 tries, 80% is known to about 2.5 points and 5% to about 1.4 points. In a try all cases share the same drives.
- **Seeds of the random numbers:** `numpy.random.default_rng` with lists that start with 70.
- **Two extra checks** at 4 causes on the cheapest main test that finds +0.09 at 1.35 times the width (or on 120 roads with one seed if none does): causes fail on 45% of drives, and the log's link on visible causes is 0.7.

## How to read it, fixed now

| Reading | Holds if |
|---|---|
| **Pilot works** | it passes in at least 80% of tries at 60% in the main reading, and a cause that does nothing stays in at most 5% (for "own causes" on either model) |
| **Pilot works in the harder world too** | the harder reading is at least 80% as well |
| **Fair main test** | on the visible half the rule makes at most 5% false calls, both sides together, in each of the four cases without a lead, at both widths, with 3 and with 4 causes |
| **Finds a lead of a size** | power is at least 80% with 3 and with 4 causes. Given apart for the two widths. If the 95% interval of a rate contains 80%, it is marked "near the line" |
| **Affordable** | setup, pilot and main test together cost at most 3,000 SU. Given apart for 1.4, 3 and 28.5 SU a drive |

- **A design does it for a lead** if the pilot works, the main test is fair, it finds that lead at 1.35 times the width, and it is affordable. The report gives the cheapest design for each lead and each price, or says plainly that there is none.
- **The recommended pilot** is the cheapest that works in both worlds. If there is none, the cheapest that works in the main reading, and the report says that it fails the harder one.
- The chance that the rule falsely names a side in at least one of the two halves is printed beside the 5% line. If it is above 5%, the report says so.
- **The stress case has its own line.** If the rule fires there in more than 5% of tries, the report says that a main test must not be read without the third condition of point 9.
- The report also prints the share of false calls with ordinary 95% intervals (1.96 standard errors), and under 2.8 if the extra luck of 1.35 is there but the standard error does not see it.
- If no design finds +0.05, the report says how many roads it would take, from the rule that a standard error shrinks with the root of the number of roads. That is a formula and not a run.
- More than 220 roads in all are marked, because Bench2Drive has 220 routes. How many separate roads they are is step 4's question.

**The three prices:** 1.4 SU is about what TF++ cost in H29 (estimate), 28.5 is what UniAD cost (review's division), and 3 lies between (guess). Nobody has driven the two new models here.

## What I expect (guesses, from the numbers above)

- The old rule fails at every size with 4 candidates. "Added up" or 8 candidates pass.
- False calls stay below 5%, because 2.8 standard errors is a strict rule.
- +0.165 is found by every design. +0.09 needs about 200 roads at 1.35 times the width. +0.05 is out of reach of every design.
- At 28.5 SU a drive nothing is affordable: 3,000 SU buy 105 drives.

## What this step cannot show

- **That real causes fail on 60% of roads,** that real captions have these links, or that real intervals are 1.35 times as wide. All rates here belong to this made-up world. D67 found that two such worlds with the same totals can disagree widely.
- **Which causes to plant,** if 132 or more separate roads exist, and if the hidden faults can be built (step 4).
- **What a drive costs** (step 13).
- **A claim about causes in general.** The standard error covers roads and grouping runs, and not the choice of 3 or 4 causes.

## Files and order

This plan, then `results/h21/d70-planted-causes/design.py` with `tests/test_d70_design.py`, then the runs, then `design.json` and `design-report.md`. The test checks the review's numbers for the pilot (93%, 47%, 46%, 11%, 70%), the drives of the old plan, the exact pilot against random draws, the score against the study's own scorer, and the failure rates of the made-up world. At most two processes, in parts of about two minutes. Time (guess): 40 minutes.

The review asks for two programs by two writers. This is one. A second writer still has to rebuild it before anything is locked.

## Second part, written after the first part's numbers were seen (2026-12-28, 21:05 PST)

Everything above stays as it was. The first part ran once, from 20:41 to 21:04 PST. Three things in its numbers need a check that the plan did not have. All three are **post hoc** and change none of the readings fixed above.

1. **The third condition.** In the stress case (the log has only six texts, and neither signal knows the causes) the rule names the log in 5.5% of tries at 120 roads with 3 causes, and in 76% at 240 roads. So a larger test makes this error worse. The plan's third condition is meant to catch it, and point 9 left it out. Now it is simulated in a small form: 100 deals in place of 1,000, 200 draws for each standard error, 100 tries a case, width as made up. A **deal** hands the visible and the hidden causes out to the roads again at random, the same for both models, while the lists stay. A try is **blocked** if the rule names a side on the visible half in more than 5 of the 100 deals.
   - Cells: 120 roads with 4 causes, 200 roads with 4 causes, 200 roads with 3 causes, one seed each.
   - Cases: the stress case. Both signals with link 0.6 and lists of the same shape. The captions' links for +0.09 and +0.165 from the first part against a log that knows 0.5 and 0.3 of the causes and has the six texts for the rest.
   - Printed: tries blocked, the mean share of deals in which the rule fires, tries in which the captions are named and not blocked, and tries in which the log is. No word is attached. With 100 tries, a rate near 50% is known to about 10 points.
   - **Expected (guess):** the third condition blocks nearly every stress try where the rule fires often. Then it also blocks the test if the log has few texts, though the captions really lead.
2. **A cause that works on one model only.** The rule "added up" adds the drives of both models, so such a cause can stay. Printed for each pilot: the exact chance that a cause stays if it fails 60% of drives on one model and does nothing on the other, the larger of the two ways round.
3. **Four causes a half in place of three.** With 4 causes the main test finds +0.09 far more often than with 3. So the report also gives the cheapest design if the pilot has to keep 4 causes a half (at least 80% of tries, in both worlds) and the main test is read with 4 causes only. This choice was made after the power with 3 and with 4 causes was seen.

The program gets these parts added. The first part's functions and random numbers stay the same, and its counts in `design.json` are not run again, but for the pilot table, which takes five seconds and gets two new columns.

## Third part, written after the second part's numbers were seen (2026-12-28, 22:58 PST)

The first seven cases of the second part ran on 2026-12-28 until 21:10 PST. Then the work stopped, and another agent ran the last five from 22:54 to 22:57 PST with the same program. Everything above stays as it was. This part is **post hoc** too.

**What was seen.** If the log has only six texts for the drives whose cause it does not name, the third condition blocks 96 to 100 of 100 tries with a real lead of +0.165. So the condition that should stop a false winner stops the real one. The second part did not ask what happens with a real lead over a log with ordinary texts. Without that number nobody can say if the plan's full rule ever names a winner.

**What is added.** The same simulation, with 200 tries a case in place of 100 (the first 100 are the same tries), 100 deals, and the width as made up.

1. **Cells:** the three of the second part, and 120 roads with 3 causes. One seed each.
2. **Cases:** the four of the second part, and three more. A real lead of +0.09 and of +0.165 over a log with ordinary texts. And both signals with link 0.6, while the log has the six texts for the rest. There both signals know equally much, so each name is a false call.
3. **A second way to read the same deals,** taken from D63, where the study used it on real lists. It asks if the lead is larger than what the deals give, and not if the rule fires in the deals. A named side **beats the deals** if at most 2 of the 100 deals give that side a lead as large as the real one. This is a candidate to take the place of the third condition. It is not chosen here for a real test.

**How to read it, fixed now.** For each of the two ways:

| Reading | Holds if |
|---|---|
| **Stops false names** | in each cell and each of the three cases without a lead, a side is named and let through in at most 5% of tries |
| **Lets a real lead through** | in each cell, the captions are named and let through in at least 80% of tries. Given apart for +0.09 and +0.165, and for the ordinary log and the log with six texts |

If neither way does both for +0.165, the report says that the plan's rule has to be repaired before any drive is asked for. With 200 tries, 80% is known to about 6 points and 5% to about 3.

**Expected (guess):** the third condition also blocks most real leads of +0.165 over an ordinary log, because a list that follows the causes has another shape than one that does so less, and the deals show that shape. The second way lets them through. It stops the case where neither signal knows anything, but it may miss the one where both know equally much.

## Fourth part: a second program by a second writer (planned 2026-12-28, 23:45 PST)

The review asks for two programs by two writers. A third agent, who did neither the design nor the paper check, writes `results/h21/d70-planted-causes/second.py` from the text of this plan. It has read the plan, the report and the list of constants at the top of `design.py`, and none of that file's functions. So the code is blind and the expected numbers are not. Where the plan leaves a choice open, the second program makes its own and names it.

**What is counted again** (one traffic seed, made-up data only):

1. **Pilot, 12 roads.** The old rule and "added up", with 4 and 6 candidates a half: exact at 60% and 50%, and 20,000 tries in the harder world. Also the chance that a useless cause stays, and one that works on one model only.
2. **Main test, 120 and 200 roads, 3 and 4 causes a half,** 1,000 tries a cell, both widths: the four cases without a lead, the six-text log, and leads of +0.05, +0.09 and +0.165.
3. **The third condition,** 100 tries with 100 deals: a real lead of +0.165 over an ordinary log on 120 roads with 3 and with 4 causes.
4. **"Beats the deals",** in every try of point 2, now with 1,000 deals and at both widths. The report left both open. At the wide width the measured lead carries the extra luck and the deals do not, because on real data nobody could add it to them. The case where both signals know 60% and the log has six texts for the rest is added.

**Two things that nobody has counted yet, both chosen before their numbers are seen:**

5. **The log knows the object.** CARLA's message names the type of the object that was hit. So the log may name a visible cause far more often than the guessed 50%. Two cases: the log at 0.9 against captions at 0.5 and at 0.7. Printed: how often the log is named.
6. **Causes that work less well.** The Fail2Drive paper and TFv6's own page print how often the two models succeed on new scenarios: 56.7% and 70.7%. So on average they fail in 43.3% and 29.3%, and not in 60%. Printed: the exact chance that each pilot of point 1 passes at those two rates, and at 60% on HiP-AD with 45% on TFv6.

**How to read it, fixed now.** A rate **agrees** if the two programs differ by at most 4 points, or if the 95% interval of the difference contains 0. A **decision holds** if both programs put the rate on the same side of the plan's line (80% for passing and finding, 5% for false calls). If a rate does not agree, the report says so and names the open choice that explains it, if one does. The design that is recommended must meet the lines of "How to read it" above in both programs. For "beats the deals" the lines are those of the third part.

**Expected (guess):** the pilot's exact numbers agree to a tenth of a point. The main test agrees within 4 points. With the log at 0.9 the log is named nearly always against captions at 0.5 and often against 0.7. At the published average rates no pilot passes.
