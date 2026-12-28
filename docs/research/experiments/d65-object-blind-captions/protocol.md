# D65: do captions still win when the describer may not name the object?

**DRAFT. Not approved, and not run.** Written 2026-12-28 at 10:25 PST and corrected by a second reader at 10:57 PST ("Corrections by the second reader", at the end). No description was made, no drive was started and no money was spent for it.
The only new numbers are the power estimates (`power.txt` and `second-count.txt`) and a few counts of words in H28's stored texts.
Those on H28's drives (seeds 27 to 31) are look 33 in the ledger of looks at that pool (`results/h21/review-20261228-r68.md`, section 3), although the plan was not run. They were committed before that row.

**Recommendation: do not run it.** The best design is two new sets of descriptions of H29's stored frames, one of them without any object names (design a). It costs about 820 model calls, about 560 short ones without images, and no Savio time. That is cheap, but it would probably not change the paper:

- Only one of its three words, `lead holds`, could change a sentence in the body of the paper ("What each word would change"). The other two leave the question as open as it is.
- If half of the caption lead were left without names, one set of descriptions would show it in only 16% to 75% of tries, depending on how the other half is lost (estimate, two programs). The plan's own later steps bring that to about 2% to 51% (partly guesses, "Power"). Which end is right is not known.
- The limit is the 16 failing pairs, which every design on H29 shares, the cheaper ones too.

The rest of this file is the plan as it would be run, so that a yes needs no new decisions.

## Words

- A **description** is a language model's text for one failing drive, written from its last one to four camera frames: what is ahead (`scene`), why the car failed (`reason`) and a short name (`mode`). The **describer** is the model that writes it.
- The **caption row** is six runs in which a model sorts those descriptions into at most ten groups by cause. **B3-behaviour** is its rival. It groups the drives by speed and logged infractions, with no language model.
- The **object** is what Fail2Drive adds to a route to make an unseen situation. It defines the failure type. A **base twin** is the same route and seed without it. A **unit** is a failure type that counts, and a **failing pair** is a route in a unit whose drives with the object fail.
- The **lead** is the caption row's score minus B3-behaviour's, with a 95% interval over 2,000 draws of whole pairs.
- The **matched deal** (D63) deals the failing pairs again to the units, and only pairs with equally many failing drives trade places. The **matched share** is (deals with at least the real lead, plus 1) over (deals plus 1). A small share says that the lead hangs on the true types.
- **SU** is a service unit, Savio's currency for computing time. H29's drives cost about 3.67 SU per core-hour (estimate, `results/h29/report.md`).

## Question

Do captions still beat B3-behaviour on H29's drives when the describer may not name any object, animal, person or vehicle?

D64 could not answer it (`results/h21/d64-object-words/report.md`). It cut words from texts whose writer had named the object. On H29 the groups made from the cut words alone, which name any thing or vehicle and not only the object, did about as well as the full text (lead +0.083 [0.031, 0.139] against +0.075 [0.030, 0.123]).
The groups made from the rest had a lead of +0.026 [0.001, 0.059] with a matched share of 0.119, and another set of clustering seeds gave another answer. All of these are measured.

## What exists (looked up 2026-12-28)

| | H28 (SimLingo, seeds 27 to 31) | H29 (TransFuser++, seeds 113 to 118) |
|---|---|---|
| Failing drives with frames | 315 | 340: 217 with the object, 123 base twins |
| Frames on the laptop | 1,260 images of 640 by 320, `~/autoresearch-local/captions28/frames/f` | 1,336 images of 640 by 240, `~/autoresearch-local/data/results/h29/frames/h29` |
| `~/autoresearch-local/data/results/h28-captions` | Texts and groups, no frames | |
| Frames on our Savio scratch | `results/savio/h28/` | `h29/frames` and `h29/frames2` |
| Raw drives on our Savio scratch | Five job folders, a camera image each second, for 977 drives, failing or not | Thirteen job folders, model inputs with the camera image every tenth step, failing or not |
| Failing drives with the object that have a scored base twin on the same seed | 210 of 217 | 217 of 217 |
| Object masks or boxes | None seen in the folder listings | None seen |

**How the captions were made.** Both studies sent the locked prompts of `f2d-views-caption/api.py` through `h28-fresh-captions/caption.py`: `claude -p`, model `claude-opus-5-5`, effort medium, no tools, the system line "You are a helpful assistant.", 8 calls at a time and at most 3 tries for an answer. One call describes one drive, and six calls make the groups.

| Round (measured, from the records) | Describing calls | Images | Output tokens | Grouping calls | Output tokens | Time from first to last description |
|---|---:|---:|---:|---:|---:|---:|
| H28, first and second | 317 and 318 | 1,260 each | 123,234 and 125,335 | 6 each | 47,610 and 48,204 | 5 minutes each |
| H29, first and second | 344 and 343 | 1,336 each | 118,540 and 119,680 | 6 each | 52,176 and 50,671 | 11 and 10 minutes |

**Base twins need no new drive.** The frames of failing twins are exported. Those of passing twins are only in the raw drives, so they need one export job.

## The designs compared

| Design | Model calls | Images | Savio | Time (estimate) | What it can say | Main weakness |
|---|---|---|---|---|---|---|
| **(a)** The same frames, described under a ban on names. One arm on H29 | About 345 and 6 | 1,336 | None | 30 minutes | Whether captions can win without names in the text | The describer still sees the object, so its text can hint at it. The car's reaction stays in, on purpose |
| (a) with a second arm that may name things, a rehearsal and a leak reader **(the best of these)** | About 820, and 560 short ones without images | About 3,150 | None | Two hours | The same, and that the new prompt works at all | The same |
| **(b)** The base twin's description in place of the failing drive's | Up to 217 and 6 | Up to 868 | One export job: about 2.7 core-hours, 10 SU (estimate from H29's exports) | Two hours | Whether the road alone carries the types. The object was never in the picture, so nothing can leak | It takes away the car's reaction too, so a no does not blame the names. A passing twin has no failure, so the prompt's first lines would be untrue, and a rule must pick its frames |
| (b) for free: the stored descriptions of the twins that failed too (added by the second reader) | None | None | None | An hour of agent work | The same, on the pairs whose twin failed | Under 10 of the 16 failing pairs have a failing twin (D64's twin read asks for 10 and was not made, `results/h21/d64-object-words/h29.txt`). That is too few to decide |
| **(c)** The object's name and nothing else | About 345 and 6, or 6 on D64's stored object words | 1,336, or none | None | 30 minutes, or 15 | Whether names are enough | Not whether they are needed. D64 all but answered it, for the names of all things in view |
| **(d)** Frames with the object masked | About 345 and 6 | 1,336 masked | None, if masks are made on the laptop | Not known | Whether captions can win when the describer cannot see the object | No mask is stored. It needs a detector and a check of up to 868 images by eye. The hole shows where the object is and how large, and only drives with an object have one |
| (e) The caption row's own grouping prompt on D64's cut texts and on the full ones (added here) | 12 | None | None | 15 minutes | Whether D64's answer changes with the caption row's grouping. It would remove the random starts that made D64's word on H29 loose | Its writer named the object, which is D64's weakness again. The same 16 pairs, so no better power than (a) |

- **New drives do not help cheaply, and none may start without Jerry's yes.** Another six seeds of the same 100 pairs would cost about what H29 did: 446.5 core-hours (measured) and 1,640 SU (estimate). They hardly narrow the interval, because the same pairs are drawn (D52). H29 already drives all 100 pairs, so more pairs means building routes.
- **Money, which needs Jerry's yes too.** Through `claude -p` the calls use the weekly limit of a plan and no dollars. That plan is at its limit until 2027-01-01 at 21:00 PT (`docs/STATUS.md`). Through the API one arm on H29 would cost about 6 dollars, or 3 as a batch, and the whole design about 15, or 8. A second blind set (needed after `lead holds`) adds about 7, or 4
  (estimates from the token counts above at the rates written in `f2d-views-caption/api.py`, 4 dollars per million tokens in and 20 out; look them up again before any spending). A batch call may answer a little differently from `claude -p`, so both arms must go the same way.

**Why (a), if any.** It is the only one that takes away the name and keeps the road and the car's behaviour, for the describer that the caption row uses. (b) is the better second step after a yes, because it tells the road from the car's reaction.

## Which pool decides

**H29.** Of our two caption pools it is the only one in which captions are shown to win: +0.093 [0.035, 0.146], matched share 0.001 or less (measured). A question about why they win needs a win.

- **H28 cannot decide.** Its caption lead is not shown (+0.021 [-0.027, 0.062], and 47% of matched deals reach it, measured). In the power estimate its lead is found in none of 400 tries at any strength. Seeds 30 and 31 alone show a lead, but picking them would be a choice made after seeing it. H28 is used to rehearse the prompt.
- **Both pools as one would be a choice made after seeing both results.** Its stored lead is +0.051 and would pass both conditions below (measured by `power.py`). But with 88% of the link kept, the lead is found in only 20% or 8% of tries.
- **The three test pools** hold more failures and a caption lead of +0.065 [0.030, 0.095] pooled (measured, `docs/research/comparison-table.md`). Their frames, descriptions and groups are with Chris, and raw UniAD data stays unread.

## The two arms, with the exact prompts

Both arms use H29's 340 stored frame folders, the model, effort and system line above, and the unchanged grouping prompt `GROUP`, six runs each. The two describing prompts differ only in the middle paragraph. `{n}` is the number of frames.
The first paragraph is the locked prompt's, except that "Look at what is in the scene and how it changes" became "Look at how the view changes", because the old words ask for things.

**First paragraph, both arms**

```
You are looking at {n} frame(s) from the forward camera of a car driven by an AI in a driving simulator.
The frames are one second apart, oldest first.
The episode ended in a failure, such as a collision, getting stuck, leaving the lane or a traffic violation, at or
shortly after the last frame. Look at how the view changes across the frames, think step by step about what the AI most
likely did wrong, then answer. Describe only what you can see; if the frames do not show the cause, say so in the reason.
```

**Middle paragraph, blind arm**

```
Write only about the road and about what the car did. The road means its lanes, markings, bends, junctions, edges,
surface, light and weather. What the car did means that it kept its speed, slowed down, stopped, turned, drifted or left
its lane. Do not name, describe or hint at any object, animal, person, vehicle, sign or building, on the road or beside
it. Do not use a stand-in for one either, such as "something", "obstacle", "hazard" or "blocked". You may use the word
"collision", but do not say or hint with what. If one of them matters to the failure, leave it out and describe the road
and the car's movement around that moment.
```

**Middle paragraph, naming arm**

```
Write about the road, about what the car did, and about what is on the road or beside it. Name every object, animal,
person, vehicle, sign or building that matters to the failure, in plain words.
```

**Last paragraph, both arms**

```
Answer with only a JSON object with the keys "scene" (what is in front of the car, in one or two sentences), "reason"
(the most likely reason the driving AI failed, in one or two sentences) and "mode" (a short phrase naming the kind of
failure, 3 to 8 words). The rule above holds for all three.
```

The naming arm is the control. Without it, a blind arm with no lead could mean that the new prompt is a bad one.

**Why "collision" is allowed.** The first paragraph names it, and the rival knows more: B3-behaviour counts each kind of logged infraction, and collisions with a person, a vehicle and the scenery are three kinds (`f2d-dev-simlingo/b3_behaviour.py`). So the ban leaves the blind arm with less than its rival has.
With names allowed, 78% of H28's stored descriptions of drives with the object use a collision word (measured, first descriptions).

## The leak check

It runs on every blind description before any group is made.

1. **Word list.** D64's strict list without `car`, `vehicle`, `arrow`, `painted`, `parking`, `real` and `step`, matched as whole words with their plurals, and with `cars` and `vehicles` put back. The words left out are ordinary words for the AI's own car and for the road.
   On H28's stored descriptions, where names are allowed, this list finds a word in 94% of the drives with the object and in 87% to 90% of the failing base twins (measured, both sets). So it sees names, and base twins hold ordinary things too.
2. **Stand-ins.** something, thing, obstacle, obstruction, hazard, blocked, blocking, in the way. With names allowed they stand in 40% to 42% of H28's drives with the object and in 15% to 16% of its base twins (measured).
3. **A reader.** A second model call sees one text and no image:

```
This text was written about a car driven by an AI. Answer two questions.
1. Leave aside the AI's own car and the road itself (lanes, markings, arrows, kerbs, bends, junctions). Does the text name
or hint at any object, animal, person, vehicle, sign or building? The word "collision" alone is no hint. Answer yes or
no, and copy the words.
2. What was most likely ahead of the car: an animal, a person, a vehicle, another object, or nothing unusual? Pick one,
even if you must guess.
```

It reads all 340 blind texts, 60 naming texts drawn with a fixed seed, and 40 clean texts about roads and driving, in mixed order. The clean texts are made up, name nothing, and are committed before the first call.

**Limits, fixed now,** each among the drives with the object: at most 5% for the word list, and at most 10% for texts with a stand-in or a reader's yes. If one is passed, the names were not removed, and `lead holds` becomes `cannot tell`. `lead falls` stands, because a leak can only help the blind arm.
The reader must say yes to at least 90% of the naming texts and no to at least 90% of the clean ones, or it is no check. A leak of this size should not make a lead by itself: with the link kept in 10% of the drives or of the pairs, `lead holds` comes no more often than with no link (`second-count.txt`). No text is repaired, dropped or sent again because of a leak.

The counts on H28 in this section were made once from the stored texts of seeds 27 to 31 (`groups-f.json` and `round2/groups-f.json` under `~/autoresearch-local/data/results/h28-captions`: 217 drives with the object, 98 base twins). Their small program is not kept, so they must be counted again before a run.

**What no part of it catches.** The car's own movement can give the object away: a stop in mid-lane, a late swerve, a slow pass around a spot. That is allowed on purpose, and word counts cannot judge it: swerving, avoiding, crossing, yielding and the like stand in 69% of H28's drives with the object and in 68% of its failing base twins (measured, first descriptions).
The reader's second question measures it. The report gives the share of right guesses for the drives with the object, beside the share when the true kinds are dealt again among the failing pairs, as totals only. It changes no word, but if the guesses are right more often than in 95% of these deals, `lead holds` must add: "although a reader can often still guess the kind of object from the text." Such a guess may also come from the road.

## Score, deal, interval

- **Score:** the locked one, rank-averaged, median of the six runs, as in H29. Units, rival list and pairs are H29's.
- **Interval:** 95%, 2,000 draws of whole pairs, seed 0, for each arm's lead and for naming minus blind.
- **Matched deal:** D63's own deals for H29 (stream `[63, 5, 1]`).
- **A lead is shown** if its interval is above 0 **and** its matched share is 0.05 or less. Both are needed. With no link left, the lead over this weak rival still has an interval above 0 in up to 80% of tries (`power.txt`), and in 99% if each pair's drives stay in one group (`second-count.txt`).
- Top-10 and the score against random groups are not printed. One word is read, once.

## The words, fixed now

| Word | When | It may say | It may not say |
|---|---|---|---|
| `lead holds` | All checks pass and the lead is shown in two blind sets | On H29, captions still lead B3-behaviour when the describer may not name things and few texts do (the share is given). So naming the object is not needed for **a** lead | That the whole lead stays: naming minus blind says how much goes. That the describer understood the failure: the road and the car's movement can carry the type, and the describer still saw the object. That captions beat a strong rival: without the four places that B3-behaviour wastes, the stored lead is +0.048 [-0.033, 0.126] (measured, `results/h29/report.md`) |
| `lead falls` | The blind arm's lead is not shown, and naming minus blind has an interval above 0 | On H29, the ban on naming things costs score, and no lead is shown under it | That captions win **only** because of the names: with half of the link left this word still comes in 3% to 94% of tries, by the way it is lost (both programs). That the inserted object's name is what costs: the ban also takes traffic, signs and buildings, and the rival keeps its logged collision kinds |
| `cannot tell` | Anything else, or a failed check | The test cannot say, and the reason is named | That the names do not matter, or that they do |

No word changes a locked one: H27 stays `no_conclusion`, H28 `not_shown`, H29 `replicates`. m23 stays frozen. The result is post hoc for H29, whose drives have been scored before, and the text must say so. It speaks for this describer, this driving model and these 16 failing pairs.
If the first blind set shows the lead, a second one is made before any word is given (345 and 6 calls and 340 short ones more). If that set does not show it, or breaks a leak limit, the word is `cannot tell`.

## What each word would change

The mock paper's Section 4.1 says of the captions' win on the three test pools: "It does not show that they win by understanding a failure rather than by naming its object", and ends with "so the question is open" (`docs/mock-paper/neurips/main.tex`, since review r70; when this plan was written it said that "a post hoc check on fresh drives of two models leaves that open").

- **`lead holds`** would change the second clause, for one model, 16 failing pairs and a post hoc read: there a lead is also shown when the describer may not name things. The first clause would stay, because H29 is not a test pool and the word says nothing about understanding.
- **`lead falls`** would change nothing in the body. Appendix E would get a row. It says little that D64 does not: there too the lead is not shown without the words.
- **`cannot tell`** would change nothing.

By the second reader's guess at the end, about seven in eight runs would end in one of the last two.

## Power

`power.py` takes the stored first descriptions as the blind arm, takes part of their link to the types away, and counts the words. The stored second descriptions stand in for the naming arm. The real loss is not known, so it is made in three ways:

- **Pairs:** some failing pairs lose their link whole and take another pair's groups. The planner would expect this if only the road is left, because all drives of a pair share it. That is a judgement.
- **Types** (second reader): all pairs of some failure types lose it, chosen at random in each try, and the other types keep it. This fits if the name matters for some types only.
- **Drives:** every pair loses the same share of its drives. The planner would expect this if the describer gives enough away in some drives and not in others.

| H29 as stored, 1,000 tries a line (estimate from stored lists) | Mean lead | `lead holds` | `lead falls` | `cannot tell` |
|---|---:|---:|---:|---:|
| Nothing lost (the stored list) | +0.093 | yes | | |
| **Half the lead, lost by pairs** (50% kept) | +0.047 | **21%** | 12% | 67% |
| **Half the lead, lost by drives** (69% kept) | +0.048 | **75%** | 24% | 0% |
| Half the link, lost by drives (50% kept) | +0.027 | 7% | 93% | 0% |
| No link, lost by pairs | +0.036 | 6% | 16% | 79% |
| No link, lost by drives | +0.007 | 0% | 100% | 0% |

**A second program gives the same** (`second_count.py`, `second-count.txt`: nothing imported from the repository, own scorer, draws, deals and donors, 1,000 tries a line). Half the lead is found in 23% (pairs) and 76% (drives) of tries, and `lead holds` comes in 7% and 0% with no link left. `power.py` run again gives every line of `power.txt` to the last digit.
Two more ways lie near the worse end: 16% when whole types lose the link (+0.045), and 24% when each pair's drives stay in one group (+0.057).

**The plan's own rules make `lead holds` rarer than the table.** The table counts one blind set.

| Half the lead left (estimate) | Lost by types | Lost by pairs | Lost by drives |
|---|---:|---:|---:|
| One blind set shows the lead (first column `second-count.txt`, the others `power.txt`) | 16% | 21% | 75% |
| Both sets show it: the same drives lose the link in both, or others do | 16% or 3% | 21% or 4% | 75% or 56% |
| And the naming arm passes (guess 85%) and the leak limits hold (guess 80%) | 11% or 2% | 14% or 3% | 51% or 38% |

- **D64's cut texts are the nearest thing to a blind arm that exists.** Their lead was +0.026 and +0.034 with the two sets of random starts (measured). If the blind arm kept no more than that, one set would show it in about one of ten tries at +0.026 and in about a quarter at most at +0.034 (read between the lines of both outputs, drives).
- **Which way is right is not known.** D64's cut texts do not settle it. With one set of clustering seeds their lead had an interval above 0 and a matched share over 0.05, which the estimate gives almost only when pairs lose the link. With the other set it was the other way round, which it gives almost only when drives do.
- **So a yes would mean something, and a no mostly would not.** `lead holds` comes in at most 7% of tries with no link left (both programs). But in the worse cases the test ends with `cannot tell` in two of three tries or more.
- **More failing pairs would help, slowly.** In made-up pools drawn from the stored pairs, a lead of about half the size (+0.040 to +0.044) is found in 55% (pairs) and 79% (drives) of tries with twice as many pairs, and in 69% and 92% with three times as many (200 tries a line). With no more pairs than now, but drawn again, it is found in 30% (+0.053) and 62% (+0.054), so the table above may be too kind.
- **What this leaves out:** two describing rounds may differ by more than H29's two did, the ban may change the sizes of the groups, and the made-up pools repeat 16 real pairs. In the planner's judgement, and the second reader's, the true power is more likely lower than higher.

## Checks that can fail

In this order. A stop means that no later step is run.

| Check | If it fails |
|---|---|
| **Rehearsal on H28:** both prompts on 60 of its failing drives, drawn with a fixed seed (40 with the object, 20 base twins). Leak limits as above. No group and no score is made | The blind prompt may be changed once, and is tried on 60 other drives. If it fails again, stop: the ban does not work. With 40 drives a true leak of 10% still passes the 5% limit in about one of five tries, so H29's own check decides |
| **Grey frames:** four flat grey images give no road, no object and no reason | The describer invents. Stop |
| **Answers:** 340 in each arm, and at most 5% of the blind texts equal word for word to another one | Missing answers: ask again as in H29. Too many equal texts: the ban left nothing to sort. The word is `cannot tell` |
| **Check line:** 1194 routes, 340 failing, 5 units, 16 failing pairs, captions 0.165, lead +0.093 [0.035, 0.146], matched share 0.001 or less | The loader, scorer or deal is wrong. Stop |
| **Naming arm:** its lead is shown. It is scored first | The new prompt loses the lead even with names. Stop, do not score the blind arm, and the word is `cannot tell` |
| **Leak limits** and the reader's own limit | `lead holds` becomes `cannot tell` |
| **A second reader's own program** gives the same scores, shares and word | The difference is explained before anything is published |

## Privacy

- H29's drives are described and scored in private only. All texts, groups and logs go to `~/autoresearch-local/data/results/h29/d65/`.
- **Published:** totals only. These are each arm's score, lead, interval and matched share, naming minus blind, the leak shares by role, the share of right guesses, the checks and the word. Matched shares below 0.001 are printed as "0.001 or less", as in D64.
- **Never published:** a description, a group name, a route id, anything by failure type, how the failing pairs split over the units, or how many distinct deals there are.
- The command first runs on a made-up pool with marked names, once to the end and once into a crash, and fails if a marked name is in its output.

## Approvals needed before any call

1. **Jerry: a yes to describe and score H29's drives again.** Jerry's recorded yes answered a question whose message said that the failures are described, grouped and scored once by the fixed rules (`h29-fresh-tfpp-captions/protocol.md`, gate 1). This plan goes beyond that.
2. **Jerry: a yes to any spending,** with the figure, if the calls go through the API, and to the use of the weekly limit if they go through the plan.
3. **Jerry: a yes to any Savio job.** This plan has none. Design (b)'s export and any new drive would each need their own.
4. **Chris:** nothing for this plan. Whether a table by failure type may be published is still an open question to him.

## Cost of the plan as written

| Step | Model calls | Images | Savio | Time (estimate) |
|---|---:|---:|---|---|
| Rehearsal on H28, both prompts, and two grey-frame calls | 122, or 182 if the blind prompt is changed | About 490, or 730 | None | 5 to 10 minutes |
| Two arms on H29, with about 1% repeats | About 690 | 2,672 | None | 25 minutes |
| Leak reader (short, no image) | 440 on H29 with the clean texts, and 120 or 180 in the rehearsal | None | None | 15 minutes |
| Grouping, six runs an arm | 12 | None | None | 5 to 30 minutes |
| Only if the first blind set shows the lead: a second one | About 350, and 340 short ones | 1,336 | None | 30 minutes |
| Runner, test on the made-up pool, second count | None sent by the runner | None | None | About an hour of agent work |

## Guesses, if it were run

| | Planner, for one blind set | Second reader, with the two-set rule |
|---|---:|---:|
| `cannot tell` | 50% | 60% |
| `lead falls` | 30% | 28% |
| `lead holds` | 20% | 12% |

The naming arm passes: 85%. The first blind prompt keeps the leak limits in the rehearsal: 60%, and after one change 80%. The blind arm's mean lead lies between 0 and the naming arm's: 85%. These are opinions, not measurements.

## What would change the recommendation

- **The test pools.** If Chris shares the frames and group files of the three test pools, or runs both prompts on them himself, the same plan can be read there. UniAD's raw data stays unread by us, so that pool is Chris's to run. `power.py` must be run on their stored lists first. At least 80% for half the lead, in both ways of losing it, would make the test worth its calls.
- **More failing pairs from new routes,** if they are driven for another reason. Three times as many still miss 80% in the worse case.
- **A smaller claim.** If Jerry wants the one clause that `lead holds` could add, and accepts that it will most likely not come, the plan can run as it stands, after the yeses above.

Until then the paper keeps its present sentence: whether captions win only because the describer names the object is open.

## Corrections by the second reader

Made on 2026-12-28 before any call. The planner's frame counts, twin counts, call records, times and power lines were checked against the files and hold. So do its costs, apart from the repeat of the rehearsal, which was counted too high.

1. **The first leak check could never pass.** It counted D64's row `vehicles`, which holds the words "car" and "vehicle", with a limit of 5%. The describer calls the AI's own car "the car": 98% to 100% of H28's stored descriptions trip that row, base twins too (measured). So `lead holds`, the only word that could change the paper, could not have come out. The list is repaired above.
2. **The reader had the same fault,** because the AI's own car is a vehicle, and nothing tested it for false alarms. Its question now leaves out the car and the road, and clean texts test it.
3. **"Collision" was neither allowed nor forbidden.** It is allowed now, and the reason is given.
4. **Hints by movement were not measured.** The reader's second question does that now, and `lead holds` must report it.
5. **`lead holds` said too much:** "without naming any object" where up to 10% of the texts may, and "the lead" where only a lead is shown. `lead falls` did not say that the ban also takes traffic and signs.
6. **The power left out the plan's own second set, naming arm and leak limits.**
7. **The matched share was printed finer** than the plan's own privacy rule allows.
8. **The advice changed** from "do not run it now" to "do not run it".

At the landing, on the same day, the quote from the paper was brought up to date after review r70, and the plan now says what D64's cut words name (code audit r57). The ledger's look 33 was named at the top after that. No rule of the plan changed.
