# H28: does the caption row beat behaviour on fresh SimLingo seeds?

Locked by the commit that adds this file, before any frame of seeds 27 to 31 is exported or shown to a model.

## Why

The caption row is the study's main positive finding: a language model describes the last frames before each failure, and
the descriptions are grouped. It beat B3-behaviour on the test pools of SimLingo, TF++ and UniAD. H27 and H27b drove five fresh SimLingo seeds (27 to 31) to test the search finalist m23. The caption row was never
scored on them. H28 does that. It needs no new driving.

## What is known already

The outcomes of seeds 27 to 31 and the scores of every other row on them were read on 2026-12-08 and 2026-12-23. No caption, frame or
caption score was. The caption method is taken as it is, with no choice made here from those scores. H28 is one more
test of a fixed row on the model and route types it was already read on, so it tests new drives, not a new model.

## What runs

| Item | Value |
|---|---|
| Frames | `h25-caption-cluster/export_frames.py`, unchanged: the last 4 saved frames, 1 s apart, at or before the failure step, 640 px wide |
| Ids | A new salt. The mapping stays outside the frames folder and is never sent |
| Prompts | `DESCRIBE` and `GROUP` of `f2d-views-caption/api.py`, unchanged |
| Model | `claude-opus-5-5`, effort medium, as in the caption row |
| Route to the model | `claude -p` with no tools, no settings, no plugins from the user, and no project notes (`caption.py`), not the Batch API. The system prompt is one neutral line. The command line itself adds the account's email and the machine details of an empty folder. This is the one change from the caption row |
| Descriptions | One per failing route, made once |
| Grouping | 6 runs per pool, in `agents.py`'s fixed orders |
| Scorer | H27's units rule, scorer, 2,000 pair draws and random floor. The caption score is the median over the 6 runs in every draw |

**Contamination run:** `caption.py blank` runs on four grey frames before any real frame is sent, and its answer is kept.
A probe already run on one grey frame, asking for all other text in view, showed no study text.

**Marker check:** the frames of the first 2 routes per type by salted id are looked at for drawn route lines or trigger boxes.

## The reading, fixed now

**Primary pool:** all five seeds (27 to 31), with H27's primary units on that pool. **Primary number:** caption minus B3-behaviour,
with its 95% pair-bootstrap interval.

- `replicates`: the interval's lower end is above 0.
- `reversed`: its upper end is below 0.
- `not_shown`: anything else.
- `untested`: under 300 routes, under 2 units, or more than 20% of any unit's failing routes without frames.

Failing routes without frames are dropped for every row.

**Secondary, no bearing on the result:** seeds 27 to 29 and seeds 30 and 31, each grouped on its own; caption minus B3-infraction, m23 and
query-mean; the ratio to the random floor; and caption minus B3-behaviour with each unit left out in turn. If leaving
out one unit takes the primary interval to include 0, the report says so next to the result.

## What this cannot show

- The frames show the inserted object that defines each Fail2Drive type, so a win can mean that the describer named the
  object. That holds for every caption result in this study. The synonym check counts how many group names do so.
- The interval does not cover a second round of descriptions, or a different describing model.
- The five seeds ran on two GPU types, and 26 routes of seeds 30 and 31 were lost.

## Predictions (guesses)

`replicates` 75%, `not_shown` 24%, `reversed` 1%.

## Cost

Estimate: one CPU job of under an hour on Savio for the export, about 315 describing calls and 18 grouping calls on the
Claude plan.
