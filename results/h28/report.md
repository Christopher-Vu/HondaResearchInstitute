# H28: captions on fresh SimLingo seeds

**Locked result: `not_shown`.** On five fresh seeds (27 to 31; 963 routes, 315 failing, 7 units) the caption row minus
B3-behaviour is **+0.021 [-0.027, 0.062]**. Protocol 7c8b2b77, raw result 6bbb8252, both 2026-12-24. All numbers here are measured.

The caption row is the study's main positive finding. Its interval was above zero on the test pools of all three models. On fresh
drives of SimLingo its lead points the same way but is smaller, and it is not told apart from zero. On SimLingo's own test pool the lead
was +0.038 [0.006, 0.077], so the fall is 0.017 and the two ranges overlap widely. H28 does not show that the two leads differ.

## Main read

| Pool | Caption | B3-behaviour | Difference | Times random | Rule's word |
|---|---:|---:|---|---:|---|
| **Seeds 27 to 31 (primary)** | 0.168 | 0.147 | **+0.021 [-0.027, 0.062]** | 2.44 | `not_shown` |
| Seeds 27 to 29 (secondary) | 0.200 | 0.150 | +0.051 [-0.061, 0.121] | 2.38 | `not_shown` |
| Seeds 30 and 31 (secondary) | 0.229 | 0.172 | +0.056 [0.013, 0.111] | 2.27 | `replicates` |

The two secondary pools add up to the primary one, so they are not extra evidence. The protocol gives them no bearing on the result.

On the primary pool, caption minus B3-infraction is 0.000 [-0.038, 0.036], minus m23 -0.048 [-0.108, 0.021], and minus query-mean
-0.027 [-0.083, 0.027]. Without the CustomObstacles unit the lead over behaviour is gone (-0.010 [-0.068, 0.043]).

## A second set of descriptions (post hoc, locked at be847861)

| Pool | Round 1 | Round 2 |
|---|---|---|
| Seeds 27 to 31 | +0.021 [-0.027, 0.062] | +0.023 [-0.014, 0.067] |
| Seeds 27 to 29 | +0.051 [-0.061, 0.121] | +0.045 [-0.067, 0.112] |
| Seeds 30 and 31 | +0.056 [0.013, 0.111] | +0.046 [0.002, 0.101] |

Every word stays the same. The median over all 12 grouping runs on the primary pool gives +0.022 [-0.021, 0.064]. So the reading does not come from
one unlucky set of descriptions.

## Where the score goes (post hoc, no plan was locked for this)

The locked score averages the best match over the first 1, 2, up to 10 groups, and caption groups are ranked by size. A small group that is
right therefore earns little. In grouping run 0, "Hit pedestrian or cyclist" holds 13 of the 17 PedestriansOnRoad failures but is
seventh. "Hit animal in road" holds 14 failures, all of them from Animals (22 in all), but is ninth.

`order_free.py` scores the best match among all ten groups, whatever their order:

| Pool | Caption minus B3-behaviour, order-free | Round 2 |
|---|---|---|
| Seeds 27 to 31 | +0.106 [0.033, 0.174] | +0.093 [0.033, 0.162] |
| Seeds 27 to 29 | +0.053 [-0.102, 0.141] | +0.049 [-0.073, 0.143] |
| Seeds 30 and 31 | +0.118 [0.047, 0.218] | +0.103 [0.031, 0.202] |

On the primary pool captions lead behaviour on this measure, and match m23 (+0.027 [-0.078, 0.126]). This suggests that captions find the groups
and rank them badly. It was looked at after the locked result, on a second measure, so it is a lead to test and not a finding.

## Checks

- **Frames:** 315 of 315 failing routes have 4 frames; the exported ids equal the scored failing ids. The copy matched by checksum.
- **Markers:** one last frame from each of 28 routes (2 per type, 14 types) was looked at. No route line, trigger box or debug text.
- **Blank run:** on grey frames the describer said it could see nothing (`records/blank.json`).
- **Model:** every call reports `claude-opus-5-5`, no tools and no servers. Two answers in round 1 and three in round 2 came without JSON and were sent again.
- **Grouping:** 59, 60 and 56 groups; 1 invented id. In one round 2 run 15 of 315 routes were left out of every group.
- **Group names:** 34 of 59, 36 of 60 and 34 of 56 match the frozen list of type synonyms.
- **Reader:** with B3-behaviour's groups in place of the captions it gives exactly 0, and it repeats H27b's five-seed numbers.
- **Recount:** separate code with other random draws (600, seed 7) gives the same scores and +0.021 [-0.024, 0.060], +0.051 [-0.059, 0.115]
  and +0.056 [0.016, 0.110].

## Files

`axes-*.json` hold each run's group names and members, which is all the scorer reads. The descriptions themselves are kept on
the laptop (`~/autoresearch-local/data/results/h28-captions/`), as the closed-loop work does. Commit 6bbb8252 still contains round 1's.

## What this cannot show

- It does not show that captions are no better than behaviour. The interval still allows a lead of 0.06.
- The calls went through the command line, not the Batch API used for the test pools. The prompts, model and effort are the same.
- The outcomes and the other rows' scores were already read when the plan was locked. No caption or frame was.
- The frames show the inserted object that defines each type, as in every caption result here.
