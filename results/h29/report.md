# H29: captions on fresh TransFuser++ drives

**Locked result: `replicates`.** With fresh traffic seeds on 100 of the test pool's Fail2Drive pairs, and captions sent through
`claude -p` instead of the test pool's Batch API, TF++'s caption row leads B3-behaviour again. The caption row minus B3-behaviour is
**+0.093 [0.035, 0.146]** (seeds 113 to 118; 1,194 routes, 340 failing; 5 units with 16 failing pairs behind them). Protocol lock
fddd4684, input hashes 0ee1655c, raw result 92e779d8, read once on 2026-12-28 at 01:58 PST. All numbers here are measured unless marked.

**H28 beside it:** on five fresh SimLingo seeds the same row's word is `not_shown`, +0.021 [-0.027, 0.062] (`results/h28/report.md`). So
the interval lies above 0 on fresh drives of one model, on the same routes, and includes 0 on the other. The two words do not show that the models differ.

**The word alone says little, and the size of the lead carries the result (post hoc, added on 2026-12-28 at 04:32 PST).** On H29's own drives the
same rule gives `replicates` in 96 of 200 tries when neither row holds a signal. It gives it in 160 of 200 when both real lists are kept and the failing pairs
are dealt into random units, so that no link to a failure type is left beyond chance. None of these 200 reaches +0.093: the mean lead is +0.038 and the
highest +0.075. As a one-sided permutation test that is a share of at most 1 in 201. So the lead goes with something that the drives of one failure type share, but it should be read beside +0.038 and not
beside 0. The describer can still have earned it by naming the inserted object (`rehearsal-check/report.md`, where the rule for reading this run was public before it ran).

**A stricter deal gives the same reading (post hoc, added on 2026-12-28 after a run at 05:05 PST).** The deal behind those 200 tries keeps each unit's number of failing pairs but not of failing
drives, and D63 found it too generous on the SimLingo pools (`results/h21/d63-dealt-units-null/report.md`, section 4). The matched deal keeps both, so it is the safer read, but it was preferred only after that was seen. 4 of its 10,000 tries reach +0.093, a
share of **0.0005**, and their mean lead is +0.039. By the rule that was public before the run, lists with no link to failure types rarely give such a lead. Quote this share in place of "0 of 200". The same run
shows that B3-behaviour's own score, 0.072, is no better than its mean on units of the first deal, 0.069 (share 0.37), while the captions' 0.165 is far above theirs, 0.107 (0.0001). In the matched deal the two means are 0.078 and 0.117. So on these drives the rival's list
shows no link to failure types beyond the deal, which does not show that it has none.

**Every matched deal scored once: still 0.0005 (post hoc, added on 2026-12-28 after a run at 07:26 PST).** Code audit r56 (`results/h21/code-audit-20261228-r56.md`) kept D63 and its matched deal and left one command for these drives. Its reading rule was public before the run
(a62ccd4a, output `rehearsal-check/h29-exact-deal.txt`). The share has no random error now, and the mean of the deals is +0.039. It is 0.0002 with the second set of descriptions, and below 0.01 when the deal also matches failing base twins, which was the audit's one weak point. A small share ties the lead to
something that the drives of one failure type have in common. That may be the road or the inserted object, and the share cannot say which.

TF++'s test pool gave +0.103 [0.033, 0.143] (`docs/research/comparison-table.md`), so the fresh lead is 0.010 smaller.

**The caption row is not shown to beat the infraction log.** Against B3-infraction, which groups failures by the logged infraction type,
the lead is +0.050 [-0.006, 0.094]. On TF++'s test pool the two were also tied. Dealing the pairs does not change this: the matched share is 0.020 (about the same with base twins matched), but the wide deal gives 0.063,
the interval still includes 0, and the reading rule names only the lead over B3-behaviour (added after, `rehearsal-check/report.md`). The infraction log leads B3-behaviour too, by +0.043, with a matched share of 0.003 (0.06 with base twins matched).

**The size of the lead depends on how B3-behaviour's list is laid out (post hoc).** Four of its ten places add almost nothing. Without those four
the lead is +0.048 [-0.033, 0.126], which includes 0 ("Places the rival wastes", below). The locked word stands, because the rules for the list and
the score were fixed before any of these drives. **Added after the 07:26 run:** the small share does not rest on those places. Without them the deals give -0.003 on average, and 0.014 of them reach +0.048
(0.008 with the second descriptions, 0.067 when the failing pairs of no unit are shuffled in too). The lead is 0.054 above the deals' mean with the four places and 0.051 above it without. Both facts count: the share holds the 16 pairs fixed, and the interval, which draws them again, includes 0.
Without those places B3-behaviour itself still scores no better than on dealt units (0.117 against 0.120, share 0.56).

## Main read and planned secondaries

Only the first row decides the word.

| Read | Caption | Rival | Difference | Units, failing pairs |
|---|---:|---:|---|---|
| **Primary: minus B3-behaviour** | 0.165 | 0.072 | **+0.093 [0.035, 0.146]** | 5, 16 |
| 1. The test pool's six units, held fixed | 0.145 | 0.063 | +0.082 [0.034, 0.125] | 6, 17 |
| 2. Equal-size groups averaged over their orders | 0.161 | 0.072 | +0.089 [0.034, 0.143] | 5, 16 |
| 3. Best match among ten groups, in any order | 0.264 | 0.164 | +0.100 [-0.029, 0.234] | 5, 16 |
| 4. Each unit left out, lowest of 5 | 0.154 | 0.076 | +0.078 [0.023, 0.127] | 4, 14 |
| 5. The 73 pairs of closed-loop round 2 alone | 0.222 | 0.112 | +0.110 [-0.015, 0.200] | 4, 9 |
| 6. Minus B3-infraction | 0.165 | 0.115 | +0.050 [-0.006, 0.094] | 5, 16 |
| 7. Second set of descriptions | 0.165 | 0.072 | +0.093 [0.034, 0.143] | 5, 16 |

- **No single unit carries the lead.** None of the five leave-one-out intervals includes 0. In H28 the lead was gone without either of two units.
- **The second set of descriptions gives the same word**, so the reading does not come from one lucky set.
- **Three secondaries include 0:** the order-free score, the 73 pairs alone, and the lead over B3-infraction. The first two have leads as
  large as the primary one but wider intervals. The 73 pairs leave out the 27 where TF++'s test-pool failures fell in the caption row's own
  three selected groups. Those 27 hold 217 of the 340 failures, so only 9 failing pairs stand behind that read.

## Coverage

| Item | Count |
|---|---:|
| Planned routes | 1,200 |
| Scored | 1,194 |
| Lost, because the scenario never started | 6 |
| Drives that crashed at first | 14 |
| Driven once more, all valid | 8 |
| Failing routes | 340 (217 with the unseen situation, 123 base twins; by chance the 27 and the 73 pairs also split 217 to 123) |
| Failing routes without frames | 0 |
| Failing routes with fewer than 4 frames | 8 (1 frame each) |

The 14 crashed drives are the 6 lost routes and the 8 driven again. The 8 had simulator faults (a CARLA crash, or an evaluator that froze or
went silent). None of the 1,186 outcomes from the first export changed in the final one.

## Checks

- **Second count** (`recount.py`, `recount.json`): a program written from the plan's text by an agent that had not opened the scorer, with
  its own 20,000 draws. It gives the same scores and +0.093 [0.034, 0.147], so the same word. It also gives the same word on the second
  descriptions, and the same differences for secondaries 1, 3, 5, 6 and 7. Its intervals for 3, 5 and 6 include 0 too.
- **Random groups** (`random_groups.py`): groups of the real sizes filled with random failing routes were called `replicates` 0 times out of 40
  for each set of descriptions. Their mean lead is -0.015. **Corrected after the read:** this line used to conclude that the group sizes alone do not
  produce the result. The count does not test that, because its rival is the real B3-behaviour list, which holds signal (it beats all 200 shuffles of its own routes; that signal follows routes, and no link to failure types is shown, see the top), so random captions
  trail it. It is not the rule's rate of false alarms either. With that list's routes shuffled too, random captions get the word in 96 of 200 tries. Their highest lead is +0.021,
  so the group sizes alone do give the word, but not a lead of this size (`rehearsal-check/report.md`).
- **Places the rival wastes** (`rival_places.py`, `rival-places.txt`; post hoc, written after the read, no bearing on the word): a row counts its
  first ten distinct groups. Two of B3-behaviour's ten nearly repeat an earlier group (overlap above 0.95) and two hold one route each.
  Dropping them from every row gives the table below. It uses the second count's code and its 20,000 draws, so its first interval is that
  count's and not the locked one. The caption row's score is 0.165 in every line: its groups do not overlap, and the only one with 5 routes or
  fewer, in the second set, does not change the score. The last line shows that the change rests mostly on one group of 5 routes that moves
  up the list. The cut-off for a near copy was chosen after the read: 0.80 drops the same groups, and 0.96 drops one copy fewer. The freed
  places stay empty. Refilling them by the list rule could only raise B3-behaviour's score.

  | Dropped from the list | Groups left | B3-behaviour | Lead | Lead, second descriptions |
  |---|---:|---:|---|---|
  | Nothing (as locked) | 10 | 0.072 | +0.093 [0.034, 0.147] | +0.093 [0.032, 0.144] |
  | The two near copies | 8 | 0.094 | +0.070 [0.003, 0.135] | +0.071 [0.001, 0.131] |
  | The two one-route groups | 8 | 0.094 | +0.070 [0.002, 0.135] | +0.071 [0.001, 0.131] |
  | Both | 6 | 0.117 | +0.048 [-0.033, 0.126] | +0.048 [-0.034, 0.121] |
  | Both, with a cut-off of 0.96 | 7 | 0.106 | +0.058 [-0.016, 0.129] | +0.059 [-0.017, 0.125] |
  | Both, and the group of 5 | 5 | 0.063 | +0.101 [0.039, 0.143] | +0.102 [0.037, 0.141] |

- **Emptied groups:** if a group that loses all its routes gives up its place, the primary number is still +0.093.
- **Markers:** an agent looked at the last frame of 29 failing routes. None shows a route line, trigger box or debug text.
- **Grey frames:** on flat grey frames the describer said that nothing could be identified.
- **Calls:** round 1 took 344 describing calls for 340 answers and 6 grouping calls. Round 2 took 343 and 6. The extra 7 calls repeat
  questions whose first answer did not have the asked-for form. No call ended in an error, no answer lacks a logged call, no pass was
  stopped and no grouping was void. Every call reports `claude-opus-5-5` and no tools.
- **Grouping:** 9 or 10 groups per run, 56 in round 1 and 57 in round 2. One route was left out of every group in one run of round 1.
  No route was left out by all runs.
- **Group names:** 38 of 56 and 39 of 57 match the frozen list of type synonyms.

## Not run

- **The power check** (gate 3) and **the control** need files that only Chris's account holds. So nobody has measured what the change from the
  Batch API to `claude -p` does to the score.
- **Secondary 5's other half**, the test pool cut to the same 73 pairs, needs the same files.
- **A table by failure type** exists but is not published. Jerry allowed private scoring by type on 2026-12-27. Chris has not answered.

## Cost

The drives used 446.5 core-hours (measured), about 1,640 SU at 3.67 SU per core-hour (estimate). The two exports add 5.4 core-hours. The cap
was 2,300 SU.

## What this cannot show

- The word `replicates` does not show a link to failure types, because the rule gives it in 96 and in 160 of 200 tries without one (top of this report). The lead's size shows a link to something that drives of one type share, for
  these 16 pairs and these two lists (matched deal, share 0.0005). That may be the road or the inserted object. The same check has not been run on the three test pools. For the list without its four wasted places the share is 0.014, but
  that lead's interval includes 0.
- The routes are the test pool's. Only the traffic is new, so this says nothing about new routes or other models.
- The frames show the inserted object that defines each failure type, and about two thirds of the group names match a type word. The win can
  mean that the describer named the object. It says nothing about the driving model's insides. Post hoc (D64, `results/h21/d64-object-words/report.md`), simple word groups made from these descriptions lead B3-behaviour by +0.075 [0.030, 0.123],
  and that lead is not shown once the words for things and vehicles are cut (+0.026 [0.001, 0.059], matched share 0.119), so this win may not be read as understanding the failure.
- The lead rests on 16 failing pairs. The interval holds the groups, units and descriptions fixed, and the study's own check found no interval
  method that is calibrated at 100 pairs when the rows are fit again (`results/h21/paired-gap-double-bootstrap/`).
- The seeds, the shared fit, the installed packages and the route to the model all changed from the test pool. H29 cannot say what each did.
- The totals of failing routes and the marker frames were seen before the captions were made. Nothing by type was.

## Files

`read.json` is the locked read, `recount.json` the second count, `inputs.txt` the hashes of every input, pushed before the read, and
`tfpp-install.txt` the installed packages. Captions, group names, single-route files and the table by type stay off git.
