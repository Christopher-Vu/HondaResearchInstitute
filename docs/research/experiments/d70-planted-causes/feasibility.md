# D70: can the planted causes be built, and what would an honest test cost?

Written 2026-12-29 PST. It joins steps 4 and 5 of review r72 (`results/h21/review-20261228-r72.md`). A third agent wrote it, who did neither part. It opened the sources again and counted the deciding numbers with a second program. **Nothing is locked, nothing is built, no drive was made and no SU was spent.** All rates of the design come from made-up data.

## Verdict

**Yes, it is worth asking Jerry for setup drives, and for nothing more yet.** Ask for at most 300 SU, with a stop after the first three HiP-AD drives if they are too dear.

- **It can be built, as far as code shows.** The review's rule wants four times yes. The message is a full yes. Roads, objects and faults are a yes in code, and each has one thing that only a drive or the map can show.
- **The price decides the rest.** The cheapest design that holds in both programs, with a safe pilot, has 1,052 drives. It fits under 3,000 SU only if the two models cost at most 2.85 SU a drive on average. HiP-AD's price is **not known**.
- **The test cannot see a lead of H29's size.** H29's printed lead of captions over the log was +0.050 [-0.006, 0.094]. This test would miss such a lead in about 63% to 91% of tries. It finds +0.165.
- **It may well show that the log wins.** CARLA's message names the object that was hit, so the log may know most visible causes. That would still be an answer to the title question. If only a win for captions is of use, do not start.

## Words

- A **planted cause** is something that we put into a drive so that it fails. A **visible** cause is an object that a camera can see. A **hidden** cause is a fault that no single picture shows. A **clean** drive has no planted cause.
- The **log** is CARLA's list of rule breaks, here with the type of the object that was hit. **Captions** are a language model's descriptions of camera pictures. A **lead** is the captions' ranking score minus the log's.
- A **scenario** is the traffic event that Bench2Drive writes into a road. A **blueprint** is CARLA's name for one kind of object. An **adapter** is our small class around a model's driving code.
- The **pilot** is a small first test that picks causes that work. The **main test** is the real comparison, on other roads. **Setup drives** come before both and show only if things run and what they cost.
- **Power** is the share of tries in which a real lead is found. A **false call** names a winner when there is none. **Wide** means intervals 1.35 times as wide as on made-up data, because real ones were wider.
- An **SU** is Savio's unit of computing cost.

## The four questions, with sources

"Read" means that I opened the source myself. Web pages were read through a tool that quotes them, so line numbers of web files are the first agent's and are not repeated here.

| Question | Answer | What I read or counted | What stays open |
|---|---|---|---|
| Are there enough separate roads? | **Yes by count** | 220 routes with one scenario each, in `bench2drive220.xml`. Counted again: 209 different paths, 195 if roads that share half of their length count as one, 157 if roads within 50 m do, 136 within 100 m | see "short roads" below |
| Do they run without their own scenario? | **Yes in our runner** | `route_run.py:96` accepts such a road. It has happened: 31 of Fail2Drive's 100 base roads carry no scenario (counted in `f2d-all.xml`), and such roads run here (`docs/JOURNAL.md:8675`). 13 Bench2Drive roads ran empty by accident (`docs/WHAT_BROKE.md:763` and `:2132`) | not tried with the two new models |
| Can any object be put on them? | **Yes in code** | Fail2Drive's `CustomObstacle` and `RoadBlocked` read a blueprint and six offsets from the route file. Our `pilot_routes.py:116` already writes a scenario into a Bench2Drive road, and such animals did appear in drives (`docs/WHAT_BROKE.md:1427`) | a good spot on each road |
| Where do four hidden faults go? | **Yes in code** | Both models read their inputs in one dictionary and return one command: HiP-AD `hipad_b2d_agent.py`, TFv6 `base_agent.py` and `sensor_agent.py`. So an adapter can change both | if the faults make them fail |
| Does the type of the hit object survive? | **Yes** | Fail2Drive's runner writes "Agent collided against object with type=...". Counted again on the development pool: 22 of 22 collision messages have a type | nothing |

### What the first check did not show, or had wrong

1. **Short roads.** Both object scenarios put the object 100 m ahead unless told otherwise. Bench2Drive's roads are short: half are under 104 m (straight lines between listed points, so a lower bound). Without the 5 roads about leaving a parking space, these are left:

   | Least length | Roads that do not share half of their length | Roads more than 50 m apart |
   |---:|---:|---:|
   | 60 m | 178 | 144 |
   | 80 m | 116 | 96 |
   | 100 m | 103 | 87 |

   So the object must stand about 40 m ahead and not 100 m. Then the count is enough. The need is 142 roads and not 132, if ten setup roads stay out of the test too.
2. **A wrong spot is only half caught.** If the object cannot be placed, CARLA prints "Skipping scenario" and our runner throws the drive out. If it lands in a junction or off the route, nothing complains. Someone has to check each road on the map.
3. **HiP-AD's network does not get the speed. This holds,** although the code writes the speed into a status list. The call to the model leaves that list out, and so does the config. A wrong speed reaches only its speed controller. In TFv6 it reaches the network too. So the same fault may be weak on one model and strong on the other.
4. **TFv6 also sees with LiDAR (laser distance) and radar.** A late camera alone may do little to it. Either all three are made late, or its camera-only version is used, which scores lower on the authors' page (91.60 against 94.72).
5. **The true speed is already stored** at every step on which a model runs, in `capture/steps.pt`. The first check says only for some steps. The command before the fault is not stored yet.
6. **The fallback of "95 Fail2Drive roads" has no source.** I count 99, 97, 90 or 79, by the same four definitions.
7. **TFv6's clean success rate of 93.3%** was unchecked in the design. It stands on the authors' page, beside HiP-AD's 70.7%.
8. **TFv6's authors list the graphics cards that they tried.** The A100 fails for driving. Our A40, A5000 and V100 are not in the list.

### Two facts that limit what the test can claim

- **The roads are not new to the models.** TFv6's paper says that Bench2Drive's test towns are seen during training. HiP-AD trained on Bench2Drive clips, and that list covers all 12 towns (counted again). So only the causes are new. TFv6 has a version trained without Town13. I know of none for HiP-AD.
- **60% failures is a hope.** On Fail2Drive's new scenarios the two models fail in 29.3% and 43.3% of drives on average (printed). Single scenarios are far worse: with unknown obstacles HiP-AD reaches only 11.44 of 100 on the paper's combined score. So the visible causes must come from that strong kind. A hidden fault has a dial: a longer delay is a stronger fault. A camera delay of 1 s made SimLingo fail 58 of 58 routes, but that is another model.

## What would have to be written

Sizes are my guesses from the code that exists. None of it is written.

| Piece | Close to | Size |
|---|---|---|
| Road list: empties the scenario, sets one object about 40 m ahead, keeps the length rule | `pilot_routes.py` | one small file |
| Map check: is each spot outside junctions, on the route, with a lane beside it? | nothing | one small script that needs CARLA's maps |
| Adapter for TFv6, adapter for HiP-AD | `tfpp_agent.py` (226 lines), `uniad_agent.py` (267 lines) | two files, plus an install on Savio for each |
| Four faults in one shared place: late image on all cameras, wrong speed, weak brakes, late steering | `camera_fault.py`, which knows the late image for one camera | one file. It must change copies, so that the saved picture and TFv6's own memory stay true |
| Permission for faults on other models | `run_savio.py:210` refuses them today | a few lines |
| Log with the type of the hit object | `sweep_local.py:141` keeps only the count | one field |
| The main test's grouping, score and rule | `second.py`, `design.py` | a locked program, after the pilot |

The faults and the planted test are new concepts for Jerry. By his rule they need his questions and answers before anyone builds them.

## The design, counted twice

The second program is `results/h21/d70-planted-causes/second.py`. It was written from the plan's text before its author opened the first program's functions. **126 of 128 rates of the main test agree within 4 points or within luck.** The two that differ are for the lead of +0.05 with 3 causes. There my captions were set a little too weak or too strong (mean leads +0.045 and +0.052).

| Number (one traffic seed) | First program | Second program | Line | Holds? |
|---|---:|---:|---:|---|
| Old pilot, 12 roads, 4 causes a half, at 60% | 45.7% | 45.7% | 80% | yes: too weak |
| Added up, 4 causes (216 drives), at 60% | 83.1% | 83.1% | 80% | yes |
| **The same in the harder world** | **82.2%** | **79.3%** | 80% | **no** |
| Added up, 6 causes (312 drives), at 60% and in the harder world | 94.0%, 96.0% | 94.0%, 96.0% | 80% | yes |
| False calls, lists of the same kind, highest cell | 3.1% | 2.6% | 5% | yes |
| Finds +0.05 on 120 roads, wide, 3 and 4 causes | 10%, 17% | 9%, 17% | 80% | yes: does not find it |
| Finds +0.09 on 120 roads, wide | 38%, 60% | 34%, 59% | 80% | yes: does not find it |
| Finds +0.165 on 120 roads, wide | 94%, 100% | 92%, 100% | 80% | yes |
| Finds +0.09 on 200 roads, wide, 4 causes | 80.6% | 80.8% | 80% | near the line in both |
| Plan's third condition lets +0.165 through, 120 roads | 12%, 11% | 15%, 11% | 80% | yes: it blocks the real winner |
| "Beats the deals" on a six-text log, 120 roads, 3 causes, false calls as made and wide | 3.0%, not run | 1.3%, **4.0%** | 5% | near the line |
| **The same on 200 roads, 3 causes** | 3.5%, not run | 2.0%, **9.6%** | 5% | **no, if wide** |

"Added up" adds the drives of both models before it judges a cause. "The third condition" deals the causes to the roads again and reads nothing if the rule fires too often. "Beats the deals" is its replacement: at most 2% of the deals may give a lead as large. "Six-text log" is a log that knows no cause and has only six different texts.

**Two results of the design report do not stand as written:**
- **The pilot with 216 drives is on the line and not over it.** The first program lets a cause be strong on one model and weak on the other by chance. If a cause is equally strong on both, the pilot passes in 79.3%. With the first program's choice mine gives 82.2% as well. Nobody knows which is true.
- **"Beats the deals" is not safe everywhere.** With wide intervals and 3 causes on 200 roads it leaves 9.6% false calls. With 4 causes a half it leaves at most 2.1%.

**Two new counts:**
- **If the log knows 90% of visible causes,** captions cannot lead by much. The test then names the log in 100% of tries if captions know 50%. If they know 70%, it names the log in 85% (3 causes) or 91% (4 causes), and with wide intervals in 53% or 63%. So the test can show a loss of captions as well as a win.
- **If causes fail only as often as the published averages** (29.3% and 43.3%), the pilots pass in at most 7.5% of tries. At 45% on TFv6 and 60% on HiP-AD the pilot with 6 causes passes in 86%.

Nobody has counted the power on hidden causes. The design holds false calls there, and no more is known.

## The cheapest honest design

**1,052 drives: 20 for setup, 312 for the pilot, 720 for the main test.**
- Pilot: 12 roads, 6 candidate causes a half, one seed, both models added up.
- Main test: 120 other roads, 3 drives each (clean, visible, hidden), two models, 4 causes a half if the pilot leaves 4, else 3.
- Rule: more than 2.8 standard errors, the same sign on both models, and the lead beats 1,000 deals.
- If causes fail on 60% of drives, the pilot passes and the test then finds +0.165 in about 93% of tries (wide).
- Its weak point: a cause that works on one model only still passes the pilot in 34% of tries (both programs). A fault that TFv6 shrugs off could slip in this way.

A smaller pilot (16 roads, 4 causes, 288 drives, so 1,028 in all) also passes both programs' lines at 60%. It saves 24 drives, but if causes fail on only 50% of drives it passes in 48% and not in 75%. So I advise against it. The old choice (216 pilot drives, 956 in all) does not hold in both programs.

**Price, with HiP-AD's price unknown.** TFv6 is taken at 1.4 SU a drive, which is about what TF++ cost. That is a guess too, because TFv6 loads three networks. Each model makes 526 drives.

| If a HiP-AD drive costs | Why this number | Whole test |
|---:|---|---:|
| 1.4 SU | as TF++ (hope) | about 1,470 SU |
| 3 SU | guess | about 2,310 SU |
| **4.3 SU** | **the most that fits under 3,000 SU** | about 3,000 SU |
| 8.3 SU | a middle UniAD drive that finished: 34 minutes, two on one card, 29.3 SU a card hour (my arithmetic from `docs/WHAT_BROKE.md:990`) | about 5,100 SU |
| 28.5 SU | all of UniAD's cost divided by its finished drives | about 15,700 SU |

One hint says that HiP-AD is not slow: its paper prints 138.9 ms a step on an RTX 3090 card. No page prints its memory, and nobody here has run it.

## What to ask Jerry for

1. **First his questions** on planted causes and faults, and which answer he wants from the test.
2. **Up to 300 SU for setup drives, in this order.** Two adapters come first, without faults.
   - Three HiP-AD drives on emptied roads (at most about 86 SU, even at UniAD's price). **Stop if they cost more than 4.3 SU each.**
   - Then the other seven, and ten with TFv6. Some have an object 40 m ahead and some have a fault, once those are built.
   - Read only: does it run, what does it cost, how much memory, does the object stand on the lane, does the fault arrive. Do not choose causes from these drives, and keep their roads out of the pilot and the test.
3. **Downloads:** TFv6's small version (828 MB) and HiP-AD (1.09 GB by the first check. The page did not show me the size).
4. **Not yet:** pilot and main test. Before them "beats the deals" must be tested again at the wide width, and somebody must count how many different texts a real log gives.

**Time.** The allowance on Savio ends on 2027-01-30, and about 31,900 SU were left by the review's estimate. A new adapter took four days last time (UniAD, 14 to 18 November). So setup can be done in January. The whole test before that date is doubtful (my judgement).

**Licences.** TFv6's weights are marked MIT, and HiP-AD's code Apache-2.0, with no word on its weights. Bench2Drive and HiP-AD's folder of that name are CC-BY-NC-ND: no commercial use, and no sharing of changed versions. So publish the program that makes the roads and not the changed road files, until a person has cleared this. Fail2Drive forbids training on its scenarios. We would only test with them.

## Sources that I opened

- Local: `adapters/simlingo/` (`route_run.py`, `sweep_local.py`, `pilot_routes.py`, `camera_fault.py`, `world_state.py`, `run_savio.py`), `adapters/tfpp/tfpp_agent.py`, `adapters/uniad/uniad_agent.py`, Bench2Drive's route file, route parser, clip list and licence, `docs/source/papers/fail2drive_2604.08535.pdf`, `docs/WHAT_BROKE.md`.
- Fail2Drive: https://github.com/autonomousvision/fail2drive (`construction_crash_vehicle.py`, `roadblocked.py`, `atomic_criteria.py`, toolbox page, rules)
- HiP-AD: https://github.com/nullmax-vision/HiP-AD (agent, stage 2 config, licence notes) and https://arxiv.org/html/2503.08612
- TFv6: https://github.com/kesai-labs/lead/tree/cvpr2026 (readme, agent files), https://arxiv.org/html/2512.20563, https://huggingface.co/ln2697/tfv6

## Not verified

- That emptied roads run with the new models, that objects land well, and that any fault makes TFv6 or HiP-AD fail.
- What a drive of either model costs, and if they fit on our cards beside CARLA.
- Everything in the design that is a guess: 60% failures, how often a log or a caption names a cause, how many different texts a log has.
- BevAD (the one replacement model), Bench2Drive 0.0.4's new roads and HiP-AD's file size. I did not open those.
- The agents that read web pages see quotes and not whole files. Line numbers and small details can be wrong.
