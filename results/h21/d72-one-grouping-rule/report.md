# D72: how much of the captions' lead is left when every row's list is built by one rule? (report)

**Post hoc and descriptive. Look 34 at H28's drives after its locked result. Nothing here is a test, and no locked word changes:** H27 stays `no_conclusion`, H28 stays `not_shown`, H29 stays `replicates`. Written 2026-12-29 at 03:08 PST. The plan (`docs/research/experiments/d72-one-grouping-rule/protocol.md`, 2f9b5f57, repaired in bde311b6) was committed before any program, and the ledger row (d86fe912) before the first D72 number.

**Short answer.** On the primary pool (seeds 27 to 31) no word about the captions' lead over B3-behaviour is possible, because that lead never lay above 0: it was +0.021 [-0.027, 0.062], and it is -0.003 [-0.042, 0.038] when behaviour's list is built by one rule with the captions' shape. On seeds 30 and 31, the only cell with a lead over behaviour to read, the word is **`cannot tell`** with both sets of descriptions, and it is also `cannot tell` when groups of one drive are taken out. With the opposite order of equally large groups it is `cannot tell` as well, there because the two sets give different words.

On seeds 30 and 31 behaviour scores higher with the rebuilt list, by +0.025 [0.005, 0.065] with the first descriptions and by +0.023 [0.000, 0.067] with the second. That is 44% and 49% of the printed lead, and a word with "goes" needs 50%. What is left is +0.031 [-0.025, 0.081] and +0.023 [-0.039, 0.075], and neither lies above 0. So it is not shown that most of the lead goes, and it is not shown that most of it stays.

**Why this is a weak place for a headline.** H28's plan gave seeds 30 and 31 no bearing on its result. They are read here because their lead lies above 0, and a lead that is picked for its size is likely too large. With the opposite order of equally large caption groups it is +0.045 [0.005, 0.097] in place of +0.056 (known since code audit r37). With the second descriptions it stops lying above 0 when D62 takes behaviour's wasted places away.

**Note of the second reader, 2026-12-29 at 03:28 PST.** Every number and word of D72 above came out the same in a second program that was written from the plan alone (section "The second reader's check"). Four things belong beside the short answer:

1. **Of the three versions, the two sets agree in the main rule only.** Without groups of one drive (A3), set 1 reads `cannot tell` and set 2 reads `most of the lead goes`. So that version is `cannot tell` for the same reason as the one with the opposite order.
2. **"The only cell with a lead to read" holds for the locked score.** On the order-free score the captions' lead over behaviour lies above 0 on seeds 27 to 31 as well, and there and on seeds 30 and 31 the word is `most of the lead stays`.
3. **The shapes can also be made equal the other way, and then the locked word is another one.** If the captions' groups are put into behaviour's kind of nested list, nothing of the lead on seeds 30 and 31 is left at the point with set 1 (-0.008 [-0.044, 0.030]) and almost nothing with set 2 (+0.006 [-0.033, 0.045]). By the plan's word rule that is `most of the lead goes` with both sets. The plan asked for these sizes and for no word, and this word was given after the numbers were known, so it does not replace the headline.
4. **`most of the lead stays` was nearly out of reach for the headline.** The plan says so in its section 7, and this report did not repeat it. What is left has an interval that reaches 0.056 (set 1) and 0.062 (set 2) below its point, and the whole printed lead is 0.056 and 0.046. So with these widths the word is possible only if the rebuilding does not raise behaviour's score.

## Words

- A **row** is one compared method. It returns a ranked **list** of **groups** of failing drives. A position in the list is a **place**, and only the first ten different groups count.
- A list is **separate** if no drive is in two groups. It is **nested** if it comes from one tree of groups that is cut at several heights, so a later group lies inside an earlier one or shares nothing with it.
- The **score** is the locked one: for one failure type and each k from 1 to 10, take the best overlap of the type's failing drives with any of the first k groups. Average the ten values, then average over types. The **order-free score** is the best overlap with any of the ten groups, whatever their order.
- A **lead** is the captions' score minus another row's score on the same drives.
- **L0** is the lead over the original list, **L1** the lead over the rebuilt list, **C** = L0 - L1 is what the rebuilding moves, and **G** = C - L1 is above 0 if more than half of the lead is gone.
- An **interval** in square brackets comes from 2,000 draws of the **pairs** (a route with an unseen object and the same route without it) with the lists kept as they are. The number in round brackets after it is the middle one of the draws.
- **P5** is seeds 27 to 31 (315 failing drives of 963, 7 types), **P3** is seeds 27 to 29 (188 of 589, 5 types), and **P2** is seeds 30 and 31 (127 of 374, 5 types). P3 and P2 are the two parts of P5, so they are not three results.
- **Set 1 and set 2** are H28's first and second descriptions of the same drives. They are not two results either.

**The one rule.** For each caption run, a rebuilt row gets as many groups as that run has (10 in 32 of 36 runs, else 8 or 9). Every failing drive is in exactly one group, and the largest group comes first. Rows from one tree get the same tree with one cut. m23 and m40 had two trees, and they get one tree of both signals. The log (B3-infraction, the simulator's record of rule breaks) keeps each drive in its largest group only, so it has 4 or 5 groups. The captions' lists are not touched.

## The scores: original list, rebuilt list and random groups

Locked score. The rebuilt lists for the second descriptions differ from these by at most 0.003, and only on P2.

| Pool | Row | Original list | Rebuilt list | Change | Random groups, original sizes | Random groups, rebuilt sizes | Types dealt to pairs, original list | Types dealt to pairs, rebuilt list |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| P5 | captions, set 1 | 0.167 | not touched |  | 0.073 |  | 0.119 |  |
| P5 | captions, set 2 | 0.170 | not touched |  | 0.073 |  | 0.115 |  |
| P5 | B3-behaviour | 0.147 | 0.171 | +0.024 | 0.069 | 0.074 | 0.099 | 0.104 |
| P5 | `query-mean` | 0.195 | 0.162 | -0.033 | 0.073 | 0.075 | 0.124 | 0.123 |
| P5 | `img-mean-allseq` | 0.138 | 0.136 | -0.002 | 0.074 | 0.073 | 0.099 | 0.117 |
| P5 | m23 | 0.216 | 0.168 | -0.048 | 0.074 | 0.075 | 0.132 | 0.119 |
| P5 | m40 | 0.139 | 0.193 | +0.054 | 0.072 | 0.075 | 0.104 | 0.127 |
| P5 | the log | 0.168 | 0.201 | +0.033 | 0.073 | 0.073 | 0.100 | 0.119 |
| P3 | captions, set 1 | 0.200 | not touched |  | 0.089 |  | 0.139 |  |
| P3 | captions, set 2 | 0.194 | not touched |  | 0.089 |  | 0.137 |  |
| P3 | B3-behaviour | 0.149 | 0.174 | +0.025 | 0.084 | 0.090 | 0.108 | 0.114 |
| P3 | `query-mean` | 0.232 | 0.204 | -0.028 | 0.087 | 0.091 | 0.151 | 0.137 |
| P3 | `img-mean-allseq` | 0.104 | 0.135 | +0.030 | 0.088 | 0.090 | 0.102 | 0.135 |
| P3 | m23 | 0.234 | 0.187 | -0.047 | 0.087 | 0.091 | 0.130 | 0.124 |
| P3 | m40 | 0.168 | 0.183 | +0.014 | 0.085 | 0.091 | 0.130 | 0.146 |
| P3 | the log | 0.178 | 0.203 | +0.025 | 0.088 | 0.087 | 0.109 | 0.123 |
| P2 | captions, set 1 | 0.228 | not touched |  | 0.107 |  | 0.134 |  |
| P2 | captions, set 2 | 0.218 | not touched |  | 0.107 |  | 0.130 |  |
| P2 | B3-behaviour | 0.172 | 0.197 | +0.025 | 0.098 | 0.107 | 0.115 | 0.121 |
| P2 | `query-mean` | 0.177 | 0.141 | -0.036 | 0.100 | 0.107 | 0.124 | 0.129 |
| P2 | `img-mean-allseq` | 0.124 | 0.155 | +0.031 | 0.102 | 0.108 | 0.118 | 0.143 |
| P2 | m23 | 0.220 | 0.180 | -0.040 | 0.100 | 0.107 | 0.120 | 0.128 |
| P2 | m40 | 0.219 | 0.188 | -0.031 | 0.099 | 0.104 | 0.121 | 0.121 |
| P2 | the log | 0.207 | 0.231 | +0.024 | 0.103 | 0.100 | 0.118 | 0.125 |

- **Random groups** give each group's places to random failing drives of the same seed, so every group keeps its size. The number is the median of 10,000 shuffles.
- **Types dealt to pairs** leaves the lists as they are and hands the failing pairs out to the types again, so the drives of one pair stay together. The number is the mean of 10,000 deals. The plan calls this the main ruler, because a list can gain by keeping a pair together without knowing any type.

**The rebuilding does not move all rows in one direction.** Behaviour and the log go up on all three pools. `query-mean` and m23 go down on all three. m40 goes up on P5 and P3 and down on P2, and `img-mean-allseq` goes up on P3 and P2 and hardly moves on P5. The interval of the change lies above 0 for the log on P5 and P2, for behaviour on P2 and for `img-mean-allseq` on P3 and P2. It lies below 0 for no row on any pool, so no rebuilt row is shown to score lower than its original.

## The changes of the lead

Locked score. An end that is printed as -0.000 lies below 0, and one that is printed as 0.000 lies above it.

| Pool | Captions minus | Set | L0, before | L1, what is left | C, what moves | G, gone minus left | C / L0 | Word |
|---|---|---|---:|---:|---:|---:|---:|---|
| P5 | B3-behaviour | 1 | +0.021 [-0.027, 0.062] (+0.021) | -0.003 [-0.042, 0.038] (-0.001) | +0.024 [-0.017, 0.049] (+0.023) | +0.027 [-0.029, 0.084] (+0.022) |  | `no lead to read` |
| P5 | B3-behaviour | 2 | +0.023 [-0.014, 0.067] (+0.027) | -0.001 [-0.034, 0.044] (+0.005) | +0.024 [-0.017, 0.049] (+0.023) | +0.025 [-0.038, 0.074] (+0.016) |  | `no lead to read` |
| P5 | `query-mean` | 1 | -0.027 [-0.083, 0.027] (-0.030) | +0.005 [-0.060, 0.037] (-0.008) | -0.033 [-0.058, 0.016] (-0.021) | -0.038 [-0.075, 0.053] (-0.014) |  | `no lead to read` |
| P5 | `query-mean` | 2 | -0.025 [-0.078, 0.033] (-0.023) | +0.007 [-0.058, 0.047] (0.000) | -0.033 [-0.058, 0.016] (-0.021) | -0.040 [-0.087, 0.054] (-0.020) |  | `no lead to read` |
| P5 | `img-mean-allseq` | 1 | +0.030 [-0.015, 0.075] (+0.026) | +0.032 [-0.029, 0.057] (+0.019) | -0.002 [-0.025, 0.049] (+0.009) | -0.034 [-0.065, 0.064] (-0.009) |  | `no lead to read` |
| P5 | `img-mean-allseq` | 2 | +0.032 [-0.008, 0.082] (+0.032) | +0.034 [-0.019, 0.065] (+0.024) | -0.002 [-0.025, 0.049] (+0.009) | -0.036 [-0.075, 0.055] (-0.015) |  | `no lead to read` |
| P5 | m23 | 1 | -0.048 [-0.108, 0.021] (-0.048) | 0.000 [-0.062, 0.043] (-0.009) | -0.048 [-0.084, 0.013] (-0.039) | -0.048 [-0.110, 0.045] (-0.028) |  | `no lead to read` |
| P5 | m23 | 2 | -0.046 [-0.102, 0.026] (-0.041) | +0.002 [-0.057, 0.052] (-0.002) | -0.048 [-0.084, 0.013] (-0.039) | -0.050 [-0.117, 0.041] (-0.035) |  | `no lead to read` |
| P5 | m40 | 1 | +0.029 [-0.046, 0.101] (+0.033) | -0.025 [-0.094, 0.041] (-0.026) | +0.054 [-0.013, 0.132] (+0.058) | +0.080 [-0.034, 0.207] (+0.085) |  | `no lead to read` |
| P5 | m40 | 2 | +0.031 [-0.039, 0.104] (+0.040) | -0.023 [-0.089, 0.045] (-0.020) | +0.054 [-0.013, 0.132] (+0.058) | +0.077 [-0.043, 0.203] (+0.078) |  | `no lead to read` |
| P5 | the log | 1 | 0.000 [-0.038, 0.036] (0.000) | -0.034 [-0.079, 0.009] (-0.033) | +0.033 [0.007, 0.065] (+0.032) | +0.067 [0.007, 0.130] (+0.066) |  | `no lead to read` |
| P5 | the log | 2 | +0.002 [-0.024, 0.037] (+0.006) | -0.031 [-0.067, 0.013] (-0.027) | +0.033 [0.007, 0.065] (+0.032) | +0.065 [-0.002, 0.124] (+0.060) |  | `no lead to read` |
| P3 | B3-behaviour | 1 | +0.051 [-0.061, 0.121] (+0.053) | +0.026 [-0.034, 0.082] (+0.028) | +0.025 [-0.094, 0.068] (+0.027) | -0.001 [-0.101, 0.082] (-0.003) |  | `no lead to read` |
| P3 | B3-behaviour | 2 | +0.045 [-0.067, 0.112] (+0.049) | +0.020 [-0.029, 0.074] (+0.024) | +0.025 [-0.094, 0.068] (+0.027) | +0.005 [-0.098, 0.078] (+0.001) |  | `no lead to read` |
| P3 | `query-mean` | 1 | -0.032 [-0.112, 0.050] (-0.026) | -0.004 [-0.090, 0.059] (-0.013) | -0.028 [-0.052, 0.021] (-0.013) | -0.024 [-0.078, 0.084] (-0.003) |  | `no lead to read` |
| P3 | `query-mean` | 2 | -0.038 [-0.116, 0.044] (-0.030) | -0.010 [-0.093, 0.050] (-0.016) | -0.028 [-0.052, 0.021] (-0.013) | -0.018 [-0.071, 0.089] (+0.001) |  | `no lead to read` |
| P3 | `img-mean-allseq` | 1 | +0.096 [0.040, 0.155] (+0.094) | +0.066 [-0.017, 0.109] (+0.048) | +0.030 [0.013, 0.092] (+0.047) | -0.035 [-0.082, 0.096] (-0.002) | 32% | `cannot tell` |
| P3 | `img-mean-allseq` | 2 | +0.090 [0.041, 0.146] (+0.091) | +0.060 [-0.017, 0.102] (+0.044) | +0.030 [0.013, 0.092] (+0.047) | -0.029 [-0.079, 0.100] (+0.002) | 34% | `cannot tell` |
| P3 | m23 | 1 | -0.034 [-0.111, 0.053] (-0.031) | +0.013 [-0.074, 0.084] (+0.006) | -0.047 [-0.107, 0.048] (-0.037) | -0.061 [-0.164, 0.097] (-0.044) |  | `no lead to read` |
| P3 | m23 | 2 | -0.040 [-0.113, 0.045] (-0.032) | +0.007 [-0.077, 0.073] (+0.002) | -0.047 [-0.107, 0.048] (-0.037) | -0.055 [-0.155, 0.097] (-0.040) |  | `no lead to read` |
| P3 | m40 | 1 | +0.032 [-0.081, 0.113] (+0.033) | +0.018 [-0.088, 0.084] (+0.003) | +0.014 [-0.078, 0.116] (+0.029) | -0.003 [-0.116, 0.184] (+0.024) |  | `no lead to read` |
| P3 | m40 | 2 | +0.026 [-0.088, 0.108] (+0.029) | +0.012 [-0.090, 0.074] (-0.001) | +0.014 [-0.078, 0.116] (+0.029) | +0.003 [-0.112, 0.187] (+0.027) |  | `no lead to read` |
| P3 | the log | 1 | +0.023 [-0.049, 0.083] (+0.021) | -0.003 [-0.073, 0.062] (-0.004) | +0.025 [-0.022, 0.069] (+0.024) | +0.028 [-0.058, 0.124] (+0.026) |  | `no lead to read` |
| P3 | the log | 2 | +0.016 [-0.049, 0.071] (+0.018) | -0.009 [-0.069, 0.051] (-0.008) | +0.025 [-0.022, 0.069] (+0.024) | +0.034 [-0.049, 0.123] (+0.030) |  | `no lead to read` |
| P2 | B3-behaviour | 1 | +0.056 [0.013, 0.111] (+0.060) | +0.031 [-0.025, 0.081] (+0.029) | +0.025 [0.005, 0.065] (+0.030) | -0.006 [-0.060, 0.080] (+0.001) | 44% | `cannot tell` |
| P2 | B3-behaviour | 2 | +0.046 [0.002, 0.101] (+0.050) | +0.023 [-0.039, 0.075] (+0.020) | +0.023 [0.000, 0.067] (+0.030) | -0.001 [-0.057, 0.095] (+0.009) | 49% | `cannot tell` |
| P2 | `query-mean` | 1 | +0.051 [-0.024, 0.111] (+0.051) | +0.087 [0.002, 0.119] (+0.064) | -0.036 [-0.070, 0.041] (-0.017) | -0.123 [-0.163, 0.012] (-0.082) |  | `no lead to read` |
| P2 | `query-mean` | 2 | +0.041 [-0.031, 0.102] (+0.041) | +0.079 [0.003, 0.112] (+0.059) | -0.039 [-0.077, 0.044] (-0.021) | -0.118 [-0.164, 0.023] (-0.081) |  | `no lead to read` |
| P2 | `img-mean-allseq` | 1 | +0.104 [0.047, 0.157] (+0.099) | +0.073 [-0.000, 0.116] (+0.057) | +0.031 [0.014, 0.076] (+0.042) | -0.042 [-0.087, 0.065] (-0.016) | 30% | `cannot tell` |
| P2 | `img-mean-allseq` | 2 | +0.094 [0.037, 0.151] (+0.089) | +0.061 [-0.019, 0.105] (+0.043) | +0.033 [0.011, 0.088] (+0.046) | -0.027 [-0.076, 0.093] (+0.003) | 35% | `cannot tell` |
| P2 | m23 | 1 | +0.009 [-0.061, 0.093] (+0.011) | +0.048 [-0.034, 0.106] (+0.037) | -0.040 [-0.091, 0.047] (-0.024) | -0.088 [-0.174, 0.054] (-0.059) |  | `no lead to read` |
| P2 | m23 | 2 | -0.002 [-0.067, 0.084] (+0.001) | +0.038 [-0.042, 0.095] (+0.026) | -0.040 [-0.095, 0.048] (-0.024) | -0.077 [-0.167, 0.062] (-0.051) |  | `no lead to read` |
| P2 | m40 | 1 | +0.009 [-0.089, 0.131] (+0.015) | +0.041 [-0.032, 0.122] (+0.042) | -0.031 [-0.096, 0.045] (-0.026) | -0.072 [-0.167, 0.030] (-0.068) |  | `no lead to read` |
| P2 | m40 | 2 | -0.001 [-0.100, 0.121] (+0.005) | +0.029 [-0.042, 0.106] (+0.031) | -0.030 [-0.095, 0.046] (-0.024) | -0.060 [-0.149, 0.038] (-0.055) |  | `no lead to read` |
| P2 | the log | 1 | +0.022 [-0.022, 0.070] (+0.023) | -0.002 [-0.052, 0.050] (+0.001) | +0.024 [0.004, 0.048] (+0.021) | +0.026 [-0.036, 0.087] (+0.019) |  | `no lead to read` |
| P2 | the log | 2 | +0.011 [-0.029, 0.059] (+0.013) | -0.013 [-0.059, 0.041] (-0.009) | +0.024 [0.004, 0.048] (+0.021) | +0.036 [-0.029, 0.099] (+0.030) |  | `no lead to read` |

- **P5 gives sizes only.** Over behaviour the lead goes from +0.021 to -0.003 (set 1) and from +0.023 to -0.001 (set 2). The change of +0.024 [-0.017, 0.049] is not told apart from 0.
- **Of the 36 words, 30 are `no lead to read` and 6 are `cannot tell`.** In all six cells where a lead lay above 0, what is left does not lie above 0. For `img-mean-allseq` on P2 with set 1 this hangs on 0.0003. In none of the six is it shown that most of the lead goes.
- On P2 the lead over the rebuilt `query-mean` lies above 0 with both sets, where the lead over the original did not. Nothing is claimed from this.
- **Ten other random streams** (seeds 1 to 10) ran for the headline, because the lower end of L0 with set 2 is only 0.002 above 0. All ten give `cannot tell` with both sets. The change itself is less steady with set 2: its lower end is 0.0004 with seed 0, and it lies below 0 in 3 of the 10 other streams. With set 1 it lies above 0 in all ten.
- **Groups of one drive.** A group of one drive can match a type perfectly in a draw that holds only that drive of the type. For behaviour's original and rebuilt lists this happens in 3.1% of the draws on P3, where there is no lead to read, and never on P5 or P2. For the other lists that come from one tree it never happens in the main rule. So no `cannot tell` rests on it. The plan does not ask for this share for the log or for the original lists of m23 and m40.

## The four alternatives

The full table is at the end. Each alternative changes one choice of the main rule, on the locked score.

- **A1, only the first tree of m23 and m40:** `no lead to read` everywhere. On P2 the rebuilt m40 falls to 0.119, and the captions' lead over it lies above 0 where it did not before. Nothing is claimed from this.
- **A2, each drive of the log in its rarest group:** `no lead to read` everywhere.
- **A3, no groups of one drive:** the headline is `cannot tell` with set 1. With set 2 alone it reads `most of the lead goes`, with the clause that more than half is not shown for other pairs, because C is 54% of the lead there and 49% in the main rule. The two sets differ, so the word is `cannot tell`. The plan guessed that groups of one drive cost behaviour places, so that A3 would help it. On P5 the opposite holds at the point: behaviour's rebuilt list scores 0.157 without them and 0.171 with them. A3 leaves out 4, 3 and 1 of behaviour's drives on P5, P3 and P2, 1 of m40's on each pool, and none of the other rows'.
- **A4, the opposite order of equally large groups:** the headline reads `most of the lead goes` with set 1 (56%, not shown for other pairs) and `no lead to read` with set 2, whose lead is then +0.040 [-0.002, 0.094]. The two sets differ, so the word is `cannot tell`.

So the share of the headline lead that goes lies between 44% and 56% in every version that has a lead to read. That is why a small choice can change the word of one set, and why no version settles it. The middle draw of the change is also higher than its point (+0.030 with both sets, beside +0.025 and +0.023).

## The order-free score, over B3-behaviour only

This score was looked at only after H28's result, so its words never replace the headline.

| Pool | Set | L0, before | L1, what is left | C, what moves | G, gone minus left | C / L0 | Word |
|---|---|---:|---:|---:|---:|---:|---|
| P5 | 1 | +0.106 [0.033, 0.174] (+0.107) | +0.081 [0.010, 0.154] (+0.083) | +0.025 [0.003, 0.054] (+0.022) | -0.055 [-0.138, 0.028] (-0.061) | 24% | `most of the lead stays`; that at least half of it stays is not shown for other pairs; but a part of it goes |
| P5 | 2 | +0.093 [0.033, 0.162] (+0.096) | +0.067 [0.004, 0.141] (+0.072) | +0.025 [0.003, 0.054] (+0.022) | -0.042 [-0.125, 0.030] (-0.049) | 27% | `most of the lead stays`; that at least half of it stays is not shown for other pairs; but a part of it goes |
| P3 | 1 | +0.053 [-0.102, 0.141] (+0.056) | +0.043 [-0.102, 0.122] (+0.040) | +0.010 [-0.011, 0.051] (+0.014) | -0.034 [-0.111, 0.122] (-0.025) |  | `no lead to read` |
| P3 | 2 | +0.049 [-0.073, 0.143] (+0.062) | +0.040 [-0.074, 0.119] (+0.046) | +0.010 [-0.011, 0.051] (+0.014) | -0.030 [-0.110, 0.098] (-0.032) |  | `no lead to read` |
| P2 | 1 | +0.118 [0.047, 0.218] (+0.125) | +0.116 [0.024, 0.207] (+0.112) | +0.002 [-0.005, 0.049] (+0.013) | -0.113 [-0.198, 0.010] (-0.098) | 2% | `most of the lead stays`; that at least half of it stays is not shown for other pairs |
| P2 | 2 | +0.103 [0.031, 0.202] (+0.112) | +0.103 [0.008, 0.190] (+0.097) | 0.000 [-0.010, 0.054] (+0.015) | -0.103 [-0.184, 0.029] (-0.082) | 0% | `most of the lead stays`; that at least half of it stays is not shown for other pairs |

- On P5 and P2 the word is `most of the lead stays` with both sets, but it is never shown for other pairs that at least half of it stays.
- On P5 a part of the lead goes, about a quarter at the point. The lower end of that change is 0.00303. The plan's line for ten other streams is 0.003, so by its letter they did not run, and the clause "but a part of it goes" rests on one random stream.
- So the two scores do not say the same. The rebuilding moves behaviour's locked score more than its order-free score on P2 (+0.025 beside +0.002, set 1), and by about the same on P5 (+0.024 beside +0.025). Why was not checked.

The other rows' order-free numbers have no words. They stand at the end.

## What chance does to the change

The full table is at the end. For each kind of chance, C is split into the part that the row's chance level moves and the rest. The split has no interval, and no part of it is a cause.

- **Behaviour on P2, set 1:** of the change of +0.025, the chance level moves +0.006 with pairs kept together and +0.009 with drives shuffled. The rest is +0.019 and +0.016. On P5 the chance level moves +0.005 of +0.024 in both ways.
- **The captions keep a head start with pairs kept together.** Their chance level lies above behaviour's rebuilt one by +0.015 and +0.011 on P5 and by +0.013 and +0.009 on P2 (set 1, set 2). Over the original list it was +0.020 and +0.016, and +0.019 and +0.015. With drives shuffled one by one the head start over the rebuilt list is gone (-0.001 to 0.000).
- So equal shape does not make the two lists equal in what they can reach by keeping pairs together. Where this head start comes from was not checked.

## Two side reads on the captions

**The captions' own groups in a nested list.** A program joins each run's groups step by step by the words of their descriptions, and the original recipe cuts that tree at several heights. On the locked score this nested list lies below the captions' own list on all three pools with both sets (P5: -0.037 [-0.056, -0.015] and -0.041 [-0.063, -0.021]), and every interval lies below 0. Its difference from behaviour's original list is between -0.018 and +0.006, and every interval holds 0. This is one way to join groups. Another one could score higher or lower.

**Descriptions sorted by a program.** D64's ten groups come from the full texts by K-means, without a language model as sorter. Minus behaviour's rebuilt list they give -0.013 [-0.037, 0.027] and -0.019 [-0.040, 0.027] on P5, and -0.008 [-0.054, 0.036] and -0.003 [-0.055, 0.035] on P2, on the locked score. No interval of these groups over any rebuilt row lies above 0 on that score, and one lies below 0 (`query-mean` on P3, set 2). On the order-free score they lead rebuilt behaviour on P5 (+0.074 [0.011, 0.140] and +0.077 [0.017, 0.140]) and on P2 with set 2 (+0.079 [0.004, 0.165]).

## The guesses of the plan

| Guess, written before the run | What came out |
|---|---|
| 1. All checks pass | Yes |
| 2. Behaviour rises by about +0.015 on P5 and +0.010 on P2, both intervals with 0 inside | It rises by more, +0.024 and +0.025. On P2 the interval lies above 0 |
| 3. The headline is `cannot tell` (45%) | Yes |
| 4. m23 and `query-mean` fall by about 0.03 on P5 | They fall by 0.048 and 0.033, but both intervals hold 0 |
| 5. The log moves by less than 0.01 | No: +0.033, +0.025 and +0.024 on P5, P3 and P2 |
| 6. With drives shuffled, chance moves less than 0.01 of C on P5 in every row | Yes, 0.005 at most |
| 7. Nested captions score 0.01 to 0.04 lower on P5 | Yes with set 1 (0.037), a little more with set 2 (0.041) |
| 8. The order-free read on P5 is `most of the lead stays` (70%) | Yes |
| 9. With pairs kept, behaviour's chance level rises, and by more than with drives shuffled | It rises. On P5 by the same (0.005 beside 0.005), on P2 by less (0.006 beside 0.009) |
| 10. A3 gives the headline the same word (65%) | Yes, though set 2 alone changes its word |

## What this does not show

- **`cannot tell` is no sign that the list rule does not matter,** and it is no sign that the captions' lead is only a matter of the list rule. The same holds for `no lead to read`.
- It does not say that one signal is better than another. A language model still sorts the captions and a tree sorts the other rows, the time windows differ, and the captions' score is a median over six lists while a rebuilt row's is mostly one list.
- It does not say that the list rule causes a lead or a part of it. The words tell what happens to the lead when the list is built again, and no more.
- It says nothing about the leads that carry the study's finding (SimLingo's test pool, TransFuser++, UniAD and H29). Their lists are not here.
- A rebuilt row is not the best separate list that its signal could give. These signals were tuned with several cuts or written for them, and nobody tuned them for one. This leans towards `most of the lead stays`.
- The intervals keep the lists fixed, so they are too narrow for the question "would this happen again". The same interval names false winners too often for lists of unlike shape (D67), and whether equal shapes repair that was not checked.
  - *Note, 2026-12-29 at 07:03 PST:* D74 has checked it since, post hoc and with one program so far (`results/h21/d74-false-winners-equal-lists/report.md`). If neither list knows anything, separate groups for both rows bring the false winners to 0 to 29 of 1,000 tries, and nested groups for both do not repair it (26 to 130). In both forms the rule misses many true leads of 0.05, and with separate groups it still names a winner in 30 to 103 tries when both rows know the types equally well. No number or word of D72 changes. *Later, at 07:47 PST:* a second program gives D74's counts and words again.
- Nothing corrects for the number of cells, or for the 33 earlier looks at these drives.
- No rebuilt row joins the comparison table, `VARIANTS.md` or the count of tries.

## Checks before the first new number

All five passed on all three pools, and no row was left out.

1. All 104 stored scores and lead numbers on each pool come back, with a largest difference of 0.00000000000000006.
2. The features built here give all ten stored groups again, in order, for all seven source lists on each pool.
3. Every rebuilt list is separate, holds every failing drive once, has the right number of groups and is sorted by size.
4. The captions' own groups in the place of a row give a difference of exactly 0, and a shuffle or a deal that is switched off changes nothing.
5. The random medians on P5 lie within 0.0001 of D54's and D55's, and D63's mean leads come back exactly.

## Departures from the plan

1. **Three parts ran twice.** The part for the chance levels stopped at its first call, because this laptop's sandbox does not allow the worker processes that the program used. By then the parts for the scores, the side reads and the ten streams had run once. They had written their numbers to the temporary folder, and those files were not opened. One line was printed: that the ten streams ran for the headline cell and not for the order-free read on P5. I took the worker processes out (4cd28cbd), deleted all files and ran everything again from the lists and the checks. The rules, the random streams and the lists were not changed. The first files were deleted without a comparison.
2. **One command took longer than planned.** The chance levels took about four minutes for the three pools side by side, and the plan said two.

**Points that the plan left open, and how the program settles them** (fixed in the program before any number, a7fee11b):

- A2: if two groups of the log are equally small, the first by name counts.
- Drives shuffled one by one: each list starts from the same random stream (72). Different lists of one row are shuffled one after the other, and equal lists share a shuffle.
- Groups of one drive: a draw counts if any of the row's lists has such a match.
- An interval "lies above 0" if its lower end is above 0.000000000001, so that rounding noise around an exact 0 does not count.
- A3 cuts a tree until exactly the wanted number of groups holds two drives or more.
- A cell with the word `no lead to read` gets no clause.

**Two small corrections of the plan's text.** The plan says that means over the last 50 saved frames come from `cache-w50.npz`. For `img-mean-allseq` that file holds the shorter window of 6 saved frames, because `build_pool.py` changes only the planner's part (`driving_queries`). The original list was made from the same means, so both lists of this row use the same features. The plan also gives that row's lead on P2 as +0.105, and it is +0.104.

**Not done yet:** the plan asks a second reader to recount the main table with a program of their own.

**Done, 2026-12-29 at 03:28 PST:** see the next section.

## The second reader's check

Added 2026-12-29 at 03:28 PST by a second reader who wrote neither `run.py` nor the report above. `second.py` was written from the plan alone and committed with its numbers (e20adff8, 4820269a) before `run.py`, `results.json` and this report were opened. It has its own reading of the pools, features, trees, score, bootstrap and random groups. Its parts `compare` and `open` came after the reading.

**The recount.** All printed leads and all seven stored source lists come back.

| What | Numbers compared | Largest difference |
|---|---:|---:|
| L0, L1, C and G of all 162 cells, with the study's random stream | 2,592 | 0.0000000000000002 |
| Words | 132 | none differs |
| The two side reads on the captions | 360 | 0.0000000000000001 |
| Chance, types dealt to pairs, with other random numbers | 216 | 0.0008 |
| Chance, drives shuffled, with other random numbers | 216 | 0.0005 |

`run.py` was also run again from its first part to its last, and it wrote the same `results.json`, byte for byte. Every row of this report's tables was compared with that file, and none differs. No fault was found in `run.py`, and no number of the report was changed.

**Twenty random streams of the second program's own** give `cannot tell` for the headline with both sets, 20 of 20 times. On the order-free score over behaviour they give `most of the lead stays` on P5 and P2, 20 of 20 times with both sets. They also close the point above about the clause "but a part of it goes" on P5: the lower end of the change lies between 0.0028 and 0.0040 in the 20 streams, so the clause does not rest on one stream.

**The other way to equal shapes.** Here behaviour's list stays as it is and the captions' groups go into a nested list (side read 5a). L1 is now nested captions minus stored behaviour, and C is what the captions lose. The words are the plan's rule, used outside the plan.

| Score | Pool | Set | L0, before | L1, what is left | C, what moves | Word by the plan's rule |
|---|---|---|---:|---:|---:|---|
| locked | P5 | 1 | +0.021 [-0.027, 0.062] | -0.016 [-0.060, 0.024] | +0.037 [0.015, 0.056] | `no lead to read` |
| locked | P5 | 2 | +0.023 [-0.014, 0.067] | -0.018 [-0.056, 0.026] | +0.041 [0.021, 0.063] | `no lead to read` |
| locked | P3 | 1 | +0.051 [-0.061, 0.121] | -0.011 [-0.126, 0.040] | +0.062 [0.033, 0.099] | `no lead to read` |
| locked | P3 | 2 | +0.045 [-0.067, 0.112] | -0.002 [-0.115, 0.056] | +0.047 [0.023, 0.073] | `no lead to read` |
| locked | P2 | 1 | +0.056 [0.013, 0.111] | -0.008 [-0.044, 0.030] | +0.065 [0.043, 0.099] | `most of the lead goes` |
| locked | P2 | 2 | +0.046 [0.002, 0.101] | +0.006 [-0.033, 0.045] | +0.039 [0.017, 0.077] | `most of the lead goes` |
| order-free | P5 | 1 | +0.106 [0.033, 0.174] | +0.020 [-0.050, 0.058] | +0.086 [0.046, 0.150] | `most of the lead goes` |
| order-free | P5 | 2 | +0.093 [0.033, 0.162] | +0.013 [-0.044, 0.057] | +0.080 [0.033, 0.143] | `most of the lead goes` |
| order-free | P3 | 1 | +0.053 [-0.102, 0.141] | +0.015 [-0.147, 0.096] | +0.038 [0.016, 0.073] | `no lead to read` |
| order-free | P3 | 2 | +0.049 [-0.073, 0.143] | +0.011 [-0.141, 0.096] | +0.038 [0.014, 0.082] | `no lead to read` |
| order-free | P2 | 1 | +0.118 [0.047, 0.218] | +0.020 [-0.024, 0.072] | +0.098 [0.046, 0.172] | `most of the lead goes` |
| order-free | P2 | 2 | +0.103 [0.031, 0.202] | +0.072 [-0.003, 0.135] | +0.032 [-0.010, 0.123] | `cannot tell` |

- On the locked score on P2 the word does not hang on how the groups are joined. Five ways give `most of the lead goes` with both sets: the plan's way, three ways that join the middle points of whole groups (Ward, average and complete linkage), and one Ward tree of the descriptions without the language model's groups. What is left lies between -0.017 and +0.006, and every interval holds 0. In 300 lists whose groups were joined at random, what is left is +0.001 (set 1) and -0.004 (set 2) in the middle, and +0.041 at most.
- On the order-free score the word does hang on it. Over the four cells with a lead (P5 and P2, both sets) and the five ways, 11 words are `most of the lead goes`, 4 are `most of the lead stays` and 5 are `cannot tell`.
- This does not say which way is the right one. A separate list cannot hold a group and its parts at once, and a nested list spends places on unions of the captions' groups. **Taken together: with one shape on both sides by the plan's rules, the captions' locked lead over behaviour on seeds 30 and 31 is between -0.008 and +0.031, in place of +0.056 and +0.046. In neither way does it lie above 0, on any pool.**

**One tree method on both sides** (added 2026-12-29 at 04:29 PST, because the mock paper now prints it; the numbers were in `second.json` since b2c060cb, under "one Ward tool on both sides, one cut each"). Here no language model sorts the captions: their descriptions go into a Ward tree as behaviour's features do, and both trees are cut once into ten separate groups. This was tried after the numbers above were known. On the locked score the captions' lead over behaviour's rebuilt list is then:

| Pool | Set 1 | Set 2 |
|---|---:|---:|
| P5 | +0.007 [-0.035, 0.059] | +0.013 [-0.022, 0.059] |
| P3 | +0.025 [-0.037, 0.091] | +0.048 [-0.011, 0.115] |
| P2 | +0.018 [-0.042, 0.070] | +0.011 [-0.041, 0.066] |

No interval lies above 0.

**Choices that the plan left open or decided one way,** tried on the headline cell. The captions' groups stay as they are, and behaviour's rebuilt list changes. The share is C / L0.

| Behaviour's rebuilt list | Share, set 1 | Share, set 2 | Word, set 1 | Word, set 2 |
|---|---:|---:|---|---|
| the main rule: each run's own number of groups | 44% | 49% | `cannot tell` | `cannot tell` |
| one cut into 6 groups | 41% | 51% | `cannot tell` | `most of the lead goes` |
| one cut into 7 groups | 43% | 53% | `cannot tell` | `most of the lead goes` |
| one cut into 8 groups | 48% | 60% | `cannot tell` | `most of the lead goes` |
| one cut into 9 groups | 53% | 65% | `most of the lead goes` | `most of the lead goes` |
| one cut into 10 groups | 40% | 49% | `cannot tell` | `cannot tell` |
| one cut into 11 groups | 44% | 54% | `cannot tell` | `most of the lead goes` |
| one cut into 12 groups | 46% | 56% | `cannot tell` | `most of the lead goes` |
| one cut into 15 groups | 46% | 56% | `cannot tell` | `most of the lead goes` |
| one cut into 20 groups | 34% | 42% | `cannot tell` | `cannot tell` |
| groups under 2 drives join the nearest group | 44% | 54% | `cannot tell` | `most of the lead goes` |
| groups under 3 drives join the nearest group | 43% | 53% | `cannot tell` | `most of the lead goes` |
| groups under 4 drives join the nearest group | 43% | 53% | `cannot tell` | `most of the lead goes` |
| average linkage | -144% | -175% | `most of the lead stays` | `most of the lead stays` |
| complete linkage | 19% | 39% | `cannot tell` | `cannot tell` |
| scaled on the failing drives only | -10% | -13% | `most of the lead stays` | `cannot tell` |
| K-means with six random starts | 33% | 30% | `cannot tell` | `cannot tell` |

- **One of these turns the headline to `most of the lead goes`:** nine groups for every run in place of the run's own number.
- **One turns it to `most of the lead stays`:** average linkage. It puts 109 (set 1) and 103 (set 2) of the 127 failing drives into one group, and behaviour's score then falls by 0.08. So the lead grows there because behaviour's list gets worse. Every `most of the lead stays` in this table comes from a list that scores lower than behaviour's original one.
- All the others leave it at `cannot tell`, because the sets differ or because both read that. With set 2 alone 10 of the 16 other lists read `most of the lead goes`, with set 1 alone one does. **So the headline word holds, but it hangs on set 1, whose share is 44% where the line is 50%.**
- Averaged over 40 random orders of equally large groups, set 1 reads `most of the lead goes` (51%) and set 2 `no lead to read`. If all twelve caption runs are one row, the word is `cannot tell` (44%). If the interval's ends are mirrored at the point, which is another common bootstrap interval, set 1 stays `cannot tell` and set 2 becomes `no lead to read`.
- On the order-free score 15 of the 16 lists give `most of the lead stays` with set 1 and 13 of the 16 with set 2. The others read `cannot tell`.

**On seeds 27 to 31 no choice gives a locked word,** because the lead before is not above 0. What is left lies above 0 in two of the 16 lists, with both sets: twenty groups in place of ten (+0.046 [0.003, 0.078] and +0.048 [0.007, 0.088]), where 49 of the 315 failing drives fall outside the ten groups that count, and average linkage (+0.059 [0.013, 0.103] and +0.061 [0.021, 0.110]), where 275 of the 315 are in one group. Both make behaviour's list score lower than its original. Nothing is claimed from them, and the ledger names them.

**One more thing that the tables show and the text did not say.** With one rule for all rows, the captions score below the log at the point on all three pools and with both sets (from -0.034 to -0.002, every interval holds 0). Before the rebuilding they were level with it or above it (from 0.000 to +0.023, every interval holds 0). The log then has the highest score of all rows on P5 and P2, and stands just under `query-mean` on P3 (0.203 beside 0.204). The log has only 4 or 5 groups, and no order of the rows is shown by this.

## Files

`run.py` makes the lists, runs the checks, and only then makes numbers. Its header gives the commands, and `run.py tables` prints every cell again. `results.json` holds all numbers, the sizes of all groups, the word of every cell and the sha256 of every input. `tests/test_d72_one_grouping_rule.py` checks the rules on made-up pools with answers worked out by hand, and searches the two committed files for type names, drive ids and group names.

Added 2026-12-29 at 03:28 PST: `second.py` and `second.json` are the second reader's program and its numbers. `tests/test_d72_second.py` holds the two programs against each other on made-up drives, and searches `second.json` for the same names.

## Full tables

### The four alternatives, locked score

| Rule | Pool | Captions minus | Set | Rebuilt | L0 | L1 | C | G | C / L0 | Word |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| A1 | P5 | m23 | 1 | 0.160 | -0.048 [-0.108, 0.021] (-0.048) | +0.008 [-0.051, 0.045] (0.000) | -0.056 [-0.092, 0.009] (-0.048) | -0.064 [-0.118, 0.031] (-0.047) |  | `no lead to read` |
| A1 | P5 | m23 | 2 | 0.160 | -0.046 [-0.102, 0.026] (-0.041) | +0.010 [-0.048, 0.055] (+0.007) | -0.056 [-0.092, 0.009] (-0.048) | -0.066 [-0.132, 0.028] (-0.054) |  | `no lead to read` |
| A1 | P5 | m40 | 1 | 0.132 | +0.029 [-0.046, 0.101] (+0.033) | +0.035 [-0.041, 0.067] (+0.019) | -0.006 [-0.049, 0.072] (+0.016) | -0.042 [-0.087, 0.089] (-0.004) |  | `no lead to read` |
| A1 | P5 | m40 | 2 | 0.132 | +0.031 [-0.039, 0.104] (+0.040) | +0.037 [-0.037, 0.076] (+0.025) | -0.006 [-0.049, 0.072] (+0.016) | -0.044 [-0.096, 0.090] (-0.012) |  | `no lead to read` |
| A1 | P3 | m23 | 1 | 0.176 | -0.034 [-0.111, 0.053] (-0.031) | +0.024 [-0.062, 0.080] (+0.014) | -0.058 [-0.104, 0.031] (-0.044) | -0.082 [-0.158, 0.059] (-0.056) |  | `no lead to read` |
| A1 | P3 | m23 | 2 | 0.176 | -0.040 [-0.113, 0.045] (-0.032) | +0.018 [-0.066, 0.077] (+0.011) | -0.058 [-0.104, 0.031] (-0.044) | -0.076 [-0.159, 0.066] (-0.053) |  | `no lead to read` |
| A1 | P3 | m40 | 1 | 0.187 | +0.032 [-0.081, 0.113] (+0.033) | +0.013 [-0.099, 0.096] (+0.005) | +0.019 [-0.073, 0.118] (+0.025) | +0.006 [-0.132, 0.194] (+0.018) |  | `no lead to read` |
| A1 | P3 | m40 | 2 | 0.187 | +0.026 [-0.088, 0.108] (+0.029) | +0.007 [-0.107, 0.090] (+0.001) | +0.019 [-0.073, 0.118] (+0.025) | +0.012 [-0.129, 0.200] (+0.022) |  | `no lead to read` |
| A1 | P2 | m23 | 1 | 0.150 | +0.009 [-0.061, 0.093] (+0.011) | +0.078 [-0.010, 0.130] (+0.064) | -0.070 [-0.117, 0.018] (-0.052) | -0.148 [-0.225, 0.005] (-0.118) |  | `no lead to read` |
| A1 | P2 | m23 | 2 | 0.149 | -0.002 [-0.067, 0.084] (+0.001) | +0.069 [-0.014, 0.121] (+0.057) | -0.071 [-0.121, 0.020] (-0.054) | -0.139 [-0.219, 0.012] (-0.111) |  | `no lead to read` |
| A1 | P2 | m40 | 1 | 0.119 | +0.009 [-0.089, 0.131] (+0.015) | +0.109 [0.015, 0.164] (+0.096) | -0.100 [-0.136, 0.002] (-0.081) | -0.210 [-0.259, -0.078] (-0.173) |  | `no lead to read` |
| A1 | P2 | m40 | 2 | 0.119 | -0.001 [-0.100, 0.121] (+0.005) | +0.099 [0.012, 0.153] (+0.088) | -0.100 [-0.139, 0.000] (-0.082) | -0.199 [-0.250, -0.070] (-0.166) |  | `no lead to read` |
| A2 | P5 | the log | 1 | 0.187 | 0.000 [-0.038, 0.036] (0.000) | -0.019 [-0.058, 0.018] (-0.020) | +0.019 [0.002, 0.038] (+0.019) | +0.039 [-0.008, 0.085] (+0.038) |  | `no lead to read` |
| A2 | P5 | the log | 2 | 0.187 | +0.002 [-0.024, 0.037] (+0.006) | -0.017 [-0.047, 0.020] (-0.013) | +0.019 [0.002, 0.038] (+0.019) | +0.036 [-0.011, 0.077] (+0.032) |  | `no lead to read` |
| A2 | P3 | the log | 1 | 0.205 | +0.023 [-0.049, 0.083] (+0.021) | -0.004 [-0.072, 0.055] (-0.007) | +0.027 [0.003, 0.057] (+0.028) | +0.031 [-0.034, 0.110] (+0.035) |  | `no lead to read` |
| A2 | P3 | the log | 2 | 0.205 | +0.016 [-0.049, 0.071] (+0.018) | -0.011 [-0.070, 0.043] (-0.010) | +0.027 [0.003, 0.057] (+0.028) | +0.038 [-0.023, 0.108] (+0.038) |  | `no lead to read` |
| A2 | P2 | the log | 1 | 0.221 | +0.022 [-0.022, 0.070] (+0.023) | +0.008 [-0.035, 0.059] (+0.010) | +0.014 [-0.011, 0.038] (+0.013) | +0.006 [-0.058, 0.062] (+0.002) |  | `no lead to read` |
| A2 | P2 | the log | 2 | 0.221 | +0.011 [-0.029, 0.059] (+0.013) | -0.003 [-0.049, 0.050] (+0.001) | +0.014 [-0.011, 0.038] (+0.013) | +0.016 [-0.049, 0.078] (+0.012) |  | `no lead to read` |
| A3 | P5 | B3-behaviour | 1 | 0.157 | +0.021 [-0.027, 0.062] (+0.021) | +0.011 [-0.028, 0.038] (+0.007) | +0.010 [-0.033, 0.050] (+0.015) | -0.001 [-0.053, 0.063] (+0.007) |  | `no lead to read` |
| A3 | P5 | B3-behaviour | 2 | 0.157 | +0.023 [-0.014, 0.067] (+0.027) | +0.013 [-0.021, 0.045] (+0.013) | +0.010 [-0.033, 0.050] (+0.015) | -0.003 [-0.063, 0.059] (+0.001) |  | `no lead to read` |
| A3 | P5 | `query-mean` | 1 | 0.162 | -0.027 [-0.083, 0.027] (-0.030) | +0.005 [-0.060, 0.037] (-0.008) | -0.033 [-0.058, 0.016] (-0.021) | -0.038 [-0.075, 0.053] (-0.014) |  | `no lead to read` |
| A3 | P5 | `query-mean` | 2 | 0.162 | -0.025 [-0.078, 0.033] (-0.023) | +0.007 [-0.058, 0.047] (0.000) | -0.033 [-0.058, 0.016] (-0.021) | -0.040 [-0.087, 0.054] (-0.020) |  | `no lead to read` |
| A3 | P5 | `img-mean-allseq` | 1 | 0.136 | +0.030 [-0.015, 0.075] (+0.026) | +0.032 [-0.029, 0.057] (+0.019) | -0.002 [-0.025, 0.049] (+0.009) | -0.034 [-0.065, 0.064] (-0.009) |  | `no lead to read` |
| A3 | P5 | `img-mean-allseq` | 2 | 0.136 | +0.032 [-0.008, 0.082] (+0.032) | +0.034 [-0.019, 0.065] (+0.024) | -0.002 [-0.025, 0.049] (+0.009) | -0.036 [-0.075, 0.055] (-0.015) |  | `no lead to read` |
| A3 | P5 | m23 | 1 | 0.168 | -0.048 [-0.108, 0.021] (-0.048) | 0.000 [-0.062, 0.043] (-0.009) | -0.048 [-0.084, 0.013] (-0.039) | -0.048 [-0.110, 0.045] (-0.028) |  | `no lead to read` |
| A3 | P5 | m23 | 2 | 0.168 | -0.046 [-0.102, 0.026] (-0.041) | +0.002 [-0.057, 0.052] (-0.002) | -0.048 [-0.084, 0.013] (-0.039) | -0.050 [-0.117, 0.041] (-0.035) |  | `no lead to read` |
| A3 | P5 | m40 | 1 | 0.198 | +0.029 [-0.046, 0.101] (+0.033) | -0.031 [-0.108, 0.037] (-0.034) | +0.059 [-0.005, 0.134] (+0.066) | +0.090 [-0.023, 0.226] (+0.101) |  | `no lead to read` |
| A3 | P5 | m40 | 2 | 0.198 | +0.031 [-0.039, 0.104] (+0.040) | -0.029 [-0.100, 0.040] (-0.027) | +0.059 [-0.005, 0.134] (+0.066) | +0.088 [-0.027, 0.218] (+0.092) |  | `no lead to read` |
| A3 | P5 | the log | 1 | 0.201 | 0.000 [-0.038, 0.036] (0.000) | -0.034 [-0.079, 0.009] (-0.033) | +0.033 [0.007, 0.065] (+0.032) | +0.067 [0.007, 0.130] (+0.066) |  | `no lead to read` |
| A3 | P5 | the log | 2 | 0.201 | +0.002 [-0.024, 0.037] (+0.006) | -0.031 [-0.067, 0.013] (-0.027) | +0.033 [0.007, 0.065] (+0.032) | +0.065 [-0.002, 0.124] (+0.060) |  | `no lead to read` |
| A3 | P3 | B3-behaviour | 1 | 0.171 | +0.051 [-0.061, 0.121] (+0.053) | +0.029 [-0.030, 0.081] (+0.030) | +0.022 [-0.112, 0.068] (+0.028) | -0.008 [-0.139, 0.073] (-0.004) |  | `no lead to read` |
| A3 | P3 | B3-behaviour | 2 | 0.171 | +0.045 [-0.067, 0.112] (+0.049) | +0.023 [-0.028, 0.073] (+0.025) | +0.022 [-0.112, 0.068] (+0.028) | -0.002 [-0.140, 0.074] (0.000) |  | `no lead to read` |
| A3 | P3 | `query-mean` | 1 | 0.204 | -0.032 [-0.112, 0.050] (-0.026) | -0.004 [-0.090, 0.059] (-0.013) | -0.028 [-0.052, 0.021] (-0.013) | -0.024 [-0.078, 0.084] (-0.003) |  | `no lead to read` |
| A3 | P3 | `query-mean` | 2 | 0.204 | -0.038 [-0.116, 0.044] (-0.030) | -0.010 [-0.093, 0.050] (-0.016) | -0.028 [-0.052, 0.021] (-0.013) | -0.018 [-0.071, 0.089] (+0.001) |  | `no lead to read` |
| A3 | P3 | `img-mean-allseq` | 1 | 0.135 | +0.096 [0.040, 0.155] (+0.094) | +0.066 [-0.017, 0.109] (+0.048) | +0.030 [0.013, 0.092] (+0.047) | -0.035 [-0.082, 0.096] (-0.002) | 32% | `cannot tell` |
| A3 | P3 | `img-mean-allseq` | 2 | 0.135 | +0.090 [0.041, 0.146] (+0.091) | +0.060 [-0.017, 0.102] (+0.044) | +0.030 [0.013, 0.092] (+0.047) | -0.029 [-0.079, 0.100] (+0.002) | 34% | `cannot tell` |
| A3 | P3 | m23 | 1 | 0.187 | -0.034 [-0.111, 0.053] (-0.031) | +0.013 [-0.074, 0.084] (+0.006) | -0.047 [-0.107, 0.048] (-0.037) | -0.061 [-0.164, 0.097] (-0.044) |  | `no lead to read` |
| A3 | P3 | m23 | 2 | 0.187 | -0.040 [-0.113, 0.045] (-0.032) | +0.007 [-0.077, 0.073] (+0.002) | -0.047 [-0.107, 0.048] (-0.037) | -0.055 [-0.155, 0.097] (-0.040) |  | `no lead to read` |
| A3 | P3 | m40 | 1 | 0.201 | +0.032 [-0.081, 0.113] (+0.033) | -0.001 [-0.110, 0.072] (-0.011) | +0.033 [-0.055, 0.129] (+0.043) | +0.033 [-0.093, 0.221] (+0.050) |  | `no lead to read` |
| A3 | P3 | m40 | 2 | 0.201 | +0.026 [-0.088, 0.108] (+0.029) | -0.007 [-0.111, 0.063] (-0.015) | +0.033 [-0.055, 0.129] (+0.043) | +0.040 [-0.088, 0.219] (+0.054) |  | `no lead to read` |
| A3 | P3 | the log | 1 | 0.203 | +0.023 [-0.049, 0.083] (+0.021) | -0.003 [-0.073, 0.062] (-0.004) | +0.025 [-0.022, 0.069] (+0.024) | +0.028 [-0.058, 0.124] (+0.026) |  | `no lead to read` |
| A3 | P3 | the log | 2 | 0.203 | +0.016 [-0.049, 0.071] (+0.018) | -0.009 [-0.069, 0.051] (-0.008) | +0.025 [-0.022, 0.069] (+0.024) | +0.034 [-0.049, 0.123] (+0.030) |  | `no lead to read` |
| A3 | P2 | B3-behaviour | 1 | 0.197 | +0.056 [0.013, 0.111] (+0.060) | +0.031 [-0.026, 0.080] (+0.029) | +0.025 [0.004, 0.067] (+0.031) | -0.007 [-0.059, 0.086] (+0.002) | 44% | `cannot tell` |
| A3 | P2 | B3-behaviour | 2 | 0.197 | +0.046 [0.002, 0.101] (+0.050) | +0.021 [-0.040, 0.073] (+0.018) | +0.025 [0.004, 0.067] (+0.031) | +0.004 [-0.051, 0.098] (+0.012) | 54% | `most of the lead goes`; that it is more than half is not shown for other pairs |
| A3 | P2 | `query-mean` | 1 | 0.141 | +0.051 [-0.024, 0.111] (+0.051) | +0.087 [0.002, 0.119] (+0.064) | -0.036 [-0.070, 0.041] (-0.017) | -0.123 [-0.163, 0.012] (-0.082) |  | `no lead to read` |
| A3 | P2 | `query-mean` | 2 | 0.139 | +0.041 [-0.031, 0.102] (+0.041) | +0.079 [0.003, 0.112] (+0.059) | -0.039 [-0.077, 0.044] (-0.021) | -0.118 [-0.164, 0.023] (-0.081) |  | `no lead to read` |
| A3 | P2 | `img-mean-allseq` | 1 | 0.155 | +0.104 [0.047, 0.157] (+0.099) | +0.073 [-0.000, 0.116] (+0.057) | +0.031 [0.014, 0.076] (+0.042) | -0.042 [-0.087, 0.065] (-0.016) | 30% | `cannot tell` |
| A3 | P2 | `img-mean-allseq` | 2 | 0.157 | +0.094 [0.037, 0.151] (+0.089) | +0.061 [-0.019, 0.105] (+0.043) | +0.033 [0.011, 0.088] (+0.046) | -0.027 [-0.076, 0.093] (+0.003) | 35% | `cannot tell` |
| A3 | P2 | m23 | 1 | 0.180 | +0.009 [-0.061, 0.093] (+0.011) | +0.048 [-0.034, 0.106] (+0.037) | -0.040 [-0.091, 0.047] (-0.024) | -0.088 [-0.174, 0.054] (-0.059) |  | `no lead to read` |
| A3 | P2 | m23 | 2 | 0.180 | -0.002 [-0.067, 0.084] (+0.001) | +0.038 [-0.042, 0.095] (+0.026) | -0.040 [-0.095, 0.048] (-0.024) | -0.077 [-0.167, 0.062] (-0.051) |  | `no lead to read` |
| A3 | P2 | m40 | 1 | 0.182 | +0.009 [-0.089, 0.131] (+0.015) | +0.046 [-0.028, 0.124] (+0.047) | -0.037 [-0.105, 0.046] (-0.031) | -0.083 [-0.179, 0.021] (-0.077) |  | `no lead to read` |
| A3 | P2 | m40 | 2 | 0.177 | -0.001 [-0.100, 0.121] (+0.005) | +0.040 [-0.036, 0.115] (+0.041) | -0.042 [-0.110, 0.050] (-0.035) | -0.082 [-0.178, 0.040] (-0.076) |  | `no lead to read` |
| A3 | P2 | the log | 1 | 0.231 | +0.022 [-0.022, 0.070] (+0.023) | -0.002 [-0.052, 0.050] (+0.001) | +0.024 [0.004, 0.048] (+0.021) | +0.026 [-0.036, 0.087] (+0.019) |  | `no lead to read` |
| A3 | P2 | the log | 2 | 0.231 | +0.011 [-0.029, 0.059] (+0.013) | -0.013 [-0.059, 0.041] (-0.009) | +0.024 [0.004, 0.048] (+0.021) | +0.036 [-0.029, 0.099] (+0.030) |  | `no lead to read` |
| A4 | P5 | B3-behaviour | 1 | 0.171 | +0.016 [-0.029, 0.059] (+0.018) | -0.008 [-0.047, 0.036] (-0.005) | +0.024 [-0.004, 0.049] (+0.023) | +0.032 [-0.020, 0.086] (+0.027) |  | `no lead to read` |
| A4 | P5 | B3-behaviour | 2 | 0.171 | +0.022 [-0.015, 0.066] (+0.026) | -0.002 [-0.037, 0.041] (+0.002) | +0.024 [-0.004, 0.049] (+0.023) | +0.026 [-0.027, 0.077] (+0.020) |  | `no lead to read` |
| A4 | P5 | `query-mean` | 1 | 0.162 | -0.033 [-0.085, 0.024] (-0.032) | 0.000 [-0.062, 0.034] (-0.010) | -0.033 [-0.058, 0.016] (-0.021) | -0.033 [-0.071, 0.055] (-0.011) |  | `no lead to read` |
| A4 | P5 | `query-mean` | 2 | 0.162 | -0.026 [-0.080, 0.031] (-0.025) | +0.007 [-0.059, 0.045] (-0.002) | -0.033 [-0.058, 0.016] (-0.021) | -0.039 [-0.085, 0.054] (-0.018) |  | `no lead to read` |
| A4 | P5 | `img-mean-allseq` | 1 | 0.138 | +0.024 [-0.018, 0.074] (+0.024) | +0.024 [-0.034, 0.052] (+0.014) | 0.000 [-0.023, 0.052] (+0.011) | -0.025 [-0.058, 0.073] (-0.002) |  | `no lead to read` |
| A4 | P5 | `img-mean-allseq` | 2 | 0.138 | +0.031 [-0.009, 0.079] (+0.031) | +0.031 [-0.023, 0.060] (+0.020) | 0.000 [-0.023, 0.052] (+0.011) | -0.031 [-0.069, 0.064] (-0.009) |  | `no lead to read` |
| A4 | P5 | m23 | 1 | 0.162 | -0.054 [-0.110, 0.019] (-0.050) | +0.001 [-0.056, 0.045] (-0.005) | -0.054 [-0.089, 0.006] (-0.045) | -0.055 [-0.115, 0.031] (-0.038) |  | `no lead to read` |
| A4 | P5 | m23 | 2 | 0.162 | -0.047 [-0.104, 0.026] (-0.043) | +0.007 [-0.049, 0.053] (+0.003) | -0.054 [-0.089, 0.006] (-0.045) | -0.061 [-0.124, 0.026] (-0.046) |  | `no lead to read` |
| A4 | P5 | m40 | 1 | 0.186 | +0.023 [-0.049, 0.097] (+0.030) | -0.024 [-0.086, 0.043] (-0.023) | +0.047 [-0.017, 0.121] (+0.052) | +0.071 [-0.040, 0.186] (+0.074) |  | `no lead to read` |
| A4 | P5 | m40 | 2 | 0.186 | +0.030 [-0.039, 0.102] (+0.038) | -0.017 [-0.080, 0.048] (-0.015) | +0.047 [-0.017, 0.121] (+0.052) | +0.065 [-0.049, 0.181] (+0.066) |  | `no lead to read` |
| A4 | P5 | the log | 1 | 0.201 | -0.005 [-0.041, 0.034] (-0.003) | -0.039 [-0.081, 0.007] (-0.036) | +0.033 [0.007, 0.065] (+0.032) | +0.072 [0.009, 0.133] (+0.069) |  | `no lead to read` |
| A4 | P5 | the log | 2 | 0.201 | +0.001 [-0.025, 0.035] (+0.004) | -0.032 [-0.068, 0.011] (-0.029) | +0.033 [0.007, 0.065] (+0.032) | +0.066 [0.000, 0.124] (+0.061) |  | `no lead to read` |
| A4 | P3 | B3-behaviour | 1 | 0.168 | +0.047 [-0.065, 0.117] (+0.050) | +0.029 [-0.036, 0.084] (+0.028) | +0.018 [-0.063, 0.061] (+0.022) | -0.011 [-0.074, 0.070] (-0.010) |  | `no lead to read` |
| A4 | P3 | B3-behaviour | 2 | 0.168 | +0.041 [-0.071, 0.110] (+0.046) | +0.023 [-0.035, 0.075] (+0.025) | +0.018 [-0.063, 0.061] (+0.022) | -0.005 [-0.066, 0.068] (-0.006) |  | `no lead to read` |
| A4 | P3 | `query-mean` | 1 | 0.209 | -0.035 [-0.115, 0.047] (-0.029) | -0.012 [-0.096, 0.051] (-0.020) | -0.023 [-0.047, 0.025] (-0.009) | -0.011 [-0.066, 0.095] (+0.009) |  | `no lead to read` |
| A4 | P3 | `query-mean` | 2 | 0.209 | -0.041 [-0.117, 0.041] (-0.033) | -0.018 [-0.099, 0.044] (-0.023) | -0.023 [-0.047, 0.025] (-0.009) | -0.005 [-0.060, 0.099] (+0.013) |  | `no lead to read` |
| A4 | P3 | `img-mean-allseq` | 1 | 0.135 | +0.092 [0.039, 0.150] (+0.091) | +0.062 [-0.019, 0.104] (+0.046) | +0.030 [0.013, 0.092] (+0.047) | -0.032 [-0.078, 0.098] (+0.001) | 33% | `cannot tell` |
| A4 | P3 | `img-mean-allseq` | 2 | 0.135 | +0.086 [0.039, 0.141] (+0.088) | +0.056 [-0.018, 0.099] (+0.042) | +0.030 [0.013, 0.092] (+0.047) | -0.026 [-0.074, 0.103] (+0.004) | 35% | `cannot tell` |
| A4 | P3 | m23 | 1 | 0.198 | -0.038 [-0.111, 0.050] (-0.033) | -0.001 [-0.088, 0.068] (-0.006) | -0.037 [-0.093, 0.048] (-0.026) | -0.036 [-0.140, 0.107] (-0.019) |  | `no lead to read` |
| A4 | P3 | m23 | 2 | 0.198 | -0.044 [-0.116, 0.044] (-0.035) | -0.007 [-0.089, 0.058] (-0.010) | -0.037 [-0.093, 0.048] (-0.026) | -0.030 [-0.130, 0.109] (-0.017) |  | `no lead to read` |
| A4 | P3 | m40 | 1 | 0.183 | +0.028 [-0.083, 0.108] (+0.031) | +0.014 [-0.090, 0.080] (0.000) | +0.014 [-0.078, 0.116] (+0.029) | 0.000 [-0.115, 0.184] (+0.027) |  | `no lead to read` |
| A4 | P3 | m40 | 2 | 0.183 | +0.023 [-0.093, 0.104] (+0.026) | +0.008 [-0.092, 0.071] (-0.004) | +0.014 [-0.078, 0.116] (+0.029) | +0.006 [-0.111, 0.190] (+0.030) |  | `no lead to read` |
| A4 | P3 | the log | 1 | 0.203 | +0.019 [-0.050, 0.081] (+0.019) | -0.006 [-0.075, 0.058] (-0.006) | +0.025 [-0.022, 0.069] (+0.024) | +0.031 [-0.055, 0.126] (+0.029) |  | `no lead to read` |
| A4 | P3 | the log | 2 | 0.203 | +0.013 [-0.053, 0.068] (+0.015) | -0.012 [-0.071, 0.048] (-0.011) | +0.025 [-0.022, 0.069] (+0.024) | +0.037 [-0.046, 0.124] (+0.033) |  | `no lead to read` |
| A4 | P2 | B3-behaviour | 1 | 0.197 | +0.045 [0.005, 0.097] (+0.049) | +0.020 [-0.035, 0.066] (+0.018) | +0.025 [0.003, 0.067] (+0.031) | +0.005 [-0.047, 0.092] (+0.012) | 56% | `most of the lead goes`; that it is more than half is not shown for other pairs |
| A4 | P2 | B3-behaviour | 2 | 0.195 | +0.040 [-0.002, 0.094] (+0.044) | +0.018 [-0.043, 0.067] (+0.014) | +0.023 [-0.002, 0.067] (+0.030) | +0.005 [-0.051, 0.102] (+0.015) |  | `no lead to read` |
| A4 | P2 | `query-mean` | 1 | 0.139 | +0.040 [-0.032, 0.099] (+0.038) | +0.078 [-0.002, 0.106] (+0.056) | -0.038 [-0.076, 0.039] (-0.019) | -0.116 [-0.160, 0.021] (-0.077) |  | `no lead to read` |
| A4 | P2 | `query-mean` | 2 | 0.140 | +0.035 [-0.035, 0.094] (+0.034) | +0.072 [-0.002, 0.103] (+0.053) | -0.037 [-0.081, 0.046] (-0.021) | -0.110 [-0.162, 0.033] (-0.076) |  | `no lead to read` |
| A4 | P2 | `img-mean-allseq` | 1 | 0.156 | +0.093 [0.038, 0.145] (+0.087) | +0.061 [-0.010, 0.100] (+0.044) | +0.032 [0.016, 0.077] (+0.044) | -0.029 [-0.068, 0.073] (0.000) | 34% | `cannot tell` |
| A4 | P2 | `img-mean-allseq` | 2 | 0.157 | +0.088 [0.031, 0.143] (+0.083) | +0.055 [-0.021, 0.097] (+0.036) | +0.033 [0.015, 0.084] (+0.048) | -0.021 [-0.066, 0.093] (+0.011) | 38% | `cannot tell` |
| A4 | P2 | m23 | 1 | 0.170 | -0.003 [-0.069, 0.080] (-0.001) | +0.047 [-0.030, 0.097] (+0.036) | -0.049 [-0.104, 0.041] (-0.036) | -0.096 [-0.178, 0.042] (-0.071) |  | `no lead to read` |
| A4 | P2 | m23 | 2 | 0.170 | -0.008 [-0.073, 0.078] (-0.005) | +0.042 [-0.035, 0.093] (+0.031) | -0.049 [-0.105, 0.043] (-0.035) | -0.091 [-0.175, 0.049] (-0.065) |  | `no lead to read` |
| A4 | P2 | m40 | 1 | 0.208 | -0.002 [-0.098, 0.117] (+0.003) | +0.010 [-0.072, 0.100] (+0.010) | -0.012 [-0.067, 0.040] (-0.003) | -0.021 [-0.115, 0.070] (-0.018) |  | `no lead to read` |
| A4 | P2 | m40 | 2 | 0.208 | -0.007 [-0.104, 0.115] (-0.001) | +0.005 [-0.077, 0.093] (+0.004) | -0.012 [-0.065, 0.045] (-0.001) | -0.016 [-0.106, 0.081] (-0.009) |  | `no lead to read` |
| A4 | P2 | the log | 1 | 0.231 | +0.010 [-0.032, 0.056] (+0.012) | -0.014 [-0.058, 0.035] (-0.010) | +0.024 [0.004, 0.048] (+0.021) | +0.037 [-0.021, 0.095] (+0.031) |  | `no lead to read` |
| A4 | P2 | the log | 2 | 0.231 | +0.005 [-0.035, 0.053] (+0.008) | -0.018 [-0.063, 0.034] (-0.015) | +0.024 [0.004, 0.048] (+0.021) | +0.042 [-0.023, 0.104] (+0.037) |  | `no lead to read` |

### The order-free score, all rows

| Pool | Captions minus | Set | L0, before | L1, what is left | C, what moves | G, gone minus left | C / L0 |
|---|---|---|---:|---:|---:|---:|---:|
| P5 | B3-behaviour | 1 | +0.106 [0.033, 0.174] (+0.107) | +0.081 [0.010, 0.154] (+0.083) | +0.025 [0.003, 0.054] (+0.022) | -0.055 [-0.138, 0.028] (-0.061) | 24% |
| P5 | B3-behaviour | 2 | +0.093 [0.033, 0.162] (+0.096) | +0.067 [0.004, 0.141] (+0.072) | +0.025 [0.003, 0.054] (+0.022) | -0.042 [-0.125, 0.030] (-0.049) | 27% |
| P5 | `query-mean` | 1 | +0.037 [-0.068, 0.127] (+0.030) | +0.054 [-0.088, 0.134] (+0.036) | -0.017 [-0.055, 0.067] (+0.001) | -0.071 [-0.160, 0.138] (-0.039) |  |
| P5 | `query-mean` | 2 | +0.024 [-0.072, 0.111] (+0.022) | +0.041 [-0.098, 0.125] (+0.025) | -0.017 [-0.055, 0.067] (+0.001) | -0.058 [-0.156, 0.152] (-0.028) |  |
| P5 | `img-mean-allseq` | 1 | +0.092 [0.012, 0.173] (+0.089) | +0.060 [-0.061, 0.136] (+0.041) | +0.033 [0.003, 0.124] (+0.046) | -0.027 [-0.115, 0.172] (+0.004) | 36% |
| P5 | `img-mean-allseq` | 2 | +0.079 [0.007, 0.160] (+0.078) | +0.046 [-0.070, 0.123] (+0.033) | +0.033 [0.003, 0.124] (+0.046) | -0.013 [-0.104, 0.183] (+0.013) | 42% |
| P5 | m23 | 1 | +0.027 [-0.078, 0.126] (+0.026) | +0.031 [-0.099, 0.130] (+0.016) | -0.004 [-0.057, 0.071] (+0.013) | -0.035 [-0.171, 0.150] (-0.006) |  |
| P5 | m23 | 2 | +0.014 [-0.082, 0.114] (+0.016) | +0.018 [-0.104, 0.117] (+0.006) | -0.004 [-0.057, 0.071] (+0.013) | -0.022 [-0.156, 0.160] (+0.004) |  |
| P5 | m40 | 1 | +0.108 [-0.020, 0.220] (+0.111) | +0.032 [-0.104, 0.153] (+0.032) | +0.076 [-0.027, 0.201] (+0.075) | +0.045 [-0.151, 0.272] (+0.042) |  |
| P5 | m40 | 2 | +0.095 [-0.023, 0.204] (+0.101) | +0.019 [-0.114, 0.142] (+0.022) | +0.076 [-0.027, 0.201] (+0.075) | +0.058 [-0.143, 0.281] (+0.052) |  |
| P5 | the log | 1 | +0.092 [0.016, 0.162] (+0.091) | +0.051 [-0.023, 0.130] (+0.054) | +0.041 [-0.017, 0.088] (+0.037) | -0.010 [-0.112, 0.087] (-0.016) | 44% |
| P5 | the log | 2 | +0.079 [0.016, 0.145] (+0.080) | +0.038 [-0.023, 0.114] (+0.043) | +0.041 [-0.017, 0.088] (+0.037) | +0.003 [-0.099, 0.093] (-0.006) | 52% |
| P3 | B3-behaviour | 1 | +0.053 [-0.102, 0.141] (+0.056) | +0.043 [-0.102, 0.122] (+0.040) | +0.010 [-0.011, 0.051] (+0.014) | -0.034 [-0.111, 0.122] (-0.025) |  |
| P3 | B3-behaviour | 2 | +0.049 [-0.073, 0.143] (+0.062) | +0.040 [-0.074, 0.119] (+0.046) | +0.010 [-0.011, 0.051] (+0.014) | -0.030 [-0.110, 0.098] (-0.032) |  |
| P3 | `query-mean` | 1 | -0.081 [-0.199, 0.036] (-0.077) | -0.093 [-0.231, 0.020] (-0.099) | +0.012 [-0.033, 0.099] (+0.013) | +0.105 [-0.022, 0.299] (+0.114) |  |
| P3 | `query-mean` | 2 | -0.084 [-0.197, 0.043] (-0.068) | -0.096 [-0.228, 0.029] (-0.089) | +0.012 [-0.033, 0.099] (+0.013) | +0.109 [-0.030, 0.296] (+0.106) |  |
| P3 | `img-mean-allseq` | 1 | +0.125 [0.029, 0.205] (+0.112) | +0.042 [-0.147, 0.145] (+0.014) | +0.083 [0.015, 0.226] (+0.096) | +0.041 [-0.113, 0.366] (+0.081) | 66% |
| P3 | `img-mean-allseq` | 2 | +0.121 [0.041, 0.210] (+0.120) | +0.039 [-0.129, 0.149] (+0.021) | +0.083 [0.015, 0.226] (+0.096) | +0.044 [-0.118, 0.349] (+0.074) | 68% |
| P3 | m23 | 1 | -0.056 [-0.178, 0.063] (-0.053) | -0.091 [-0.257, 0.039] (-0.099) | +0.035 [-0.090, 0.182] (+0.048) | +0.125 [-0.098, 0.421] (+0.147) |  |
| P3 | m23 | 2 | -0.059 [-0.168, 0.065] (-0.042) | -0.094 [-0.253, 0.044] (-0.092) | +0.035 [-0.090, 0.182] (+0.048) | +0.129 [-0.107, 0.409] (+0.140) |  |
| P3 | m40 | 1 | -0.002 [-0.154, 0.107] (-0.014) | +0.014 [-0.145, 0.117] (-0.005) | -0.016 [-0.166, 0.137] (-0.009) | -0.030 [-0.236, 0.263] (-0.006) |  |
| P3 | m40 | 2 | -0.006 [-0.151, 0.114] (-0.007) | +0.010 [-0.141, 0.118] (+0.004) | -0.016 [-0.166, 0.137] (-0.009) | -0.026 [-0.240, 0.251] (-0.014) |  |
| P3 | the log | 1 | +0.039 [-0.121, 0.123] (+0.039) | +0.014 [-0.087, 0.102] (+0.015) | +0.025 [-0.141, 0.092] (+0.025) | +0.012 [-0.154, 0.160] (+0.004) |  |
| P3 | the log | 2 | +0.036 [-0.089, 0.120] (+0.046) | +0.010 [-0.063, 0.105] (+0.021) | +0.025 [-0.141, 0.092] (+0.025) | +0.015 [-0.171, 0.140] (0.000) |  |
| P2 | B3-behaviour | 1 | +0.118 [0.047, 0.218] (+0.125) | +0.116 [0.024, 0.207] (+0.112) | +0.002 [-0.005, 0.049] (+0.013) | -0.113 [-0.198, 0.010] (-0.098) | 2% |
| P2 | B3-behaviour | 2 | +0.103 [0.031, 0.202] (+0.112) | +0.103 [0.008, 0.190] (+0.097) | 0.000 [-0.010, 0.054] (+0.015) | -0.103 [-0.184, 0.029] (-0.082) | 0% |
| P2 | `query-mean` | 1 | +0.120 [-0.016, 0.222] (+0.114) | +0.137 [-0.032, 0.198] (+0.092) | -0.017 [-0.062, 0.106] (+0.023) | -0.154 [-0.219, 0.108] (-0.074) |  |
| P2 | `query-mean` | 2 | +0.105 [-0.030, 0.206] (+0.101) | +0.106 [-0.059, 0.175] (+0.064) | 0.000 [-0.062, 0.163] (+0.030) | -0.106 [-0.198, 0.203] (-0.037) |  |
| P2 | `img-mean-allseq` | 1 | +0.162 [0.010, 0.300] (+0.161) | +0.142 [-0.022, 0.244] (+0.114) | +0.020 [0.009, 0.106] (+0.042) | -0.122 [-0.205, 0.079] (-0.069) | 13% |
| P2 | `img-mean-allseq` | 2 | +0.147 [-0.004, 0.283] (+0.148) | +0.121 [-0.050, 0.218] (+0.089) | +0.026 [0.010, 0.131] (+0.054) | -0.095 [-0.174, 0.134] (-0.034) |  |
| P2 | m23 | 1 | +0.060 [-0.057, 0.199] (+0.066) | +0.056 [-0.114, 0.185] (+0.033) | +0.003 [-0.067, 0.119] (+0.038) | -0.053 [-0.228, 0.212] (+0.005) |  |
| P2 | m23 | 2 | +0.045 [-0.070, 0.185] (+0.052) | +0.028 [-0.165, 0.162] (+0.005) | +0.016 [-0.059, 0.148] (+0.052) | -0.012 [-0.201, 0.284] (+0.044) |  |
| P2 | m40 | 1 | +0.089 [-0.056, 0.256] (+0.103) | +0.068 [-0.092, 0.231] (+0.072) | +0.021 [-0.070, 0.161] (+0.025) | -0.047 [-0.247, 0.209] (-0.051) |  |
| P2 | m40 | 2 | +0.074 [-0.069, 0.244] (+0.089) | +0.052 [-0.111, 0.207] (+0.051) | +0.022 [-0.067, 0.170] (+0.030) | -0.030 [-0.219, 0.247] (-0.025) |  |
| P2 | the log | 1 | +0.104 [0.027, 0.204] (+0.109) | +0.074 [-0.001, 0.177] (+0.083) | +0.030 [0.005, 0.060] (+0.026) | -0.044 [-0.158, 0.039] (-0.057) | 29% |
| P2 | the log | 2 | +0.089 [0.017, 0.184] (+0.096) | +0.059 [-0.015, 0.160] (+0.069) | +0.030 [0.005, 0.060] (+0.026) | -0.029 [-0.138, 0.060] (-0.041) | 34% |

### What chance does to the change

"Part of C" is what the chance level moves, and "rest" is C minus that part.

| Score | Pool | Row | Set | C | Pairs kept: captions minus original | captions minus rebuilt | part of C | rest | Drives shuffled: captions minus original | captions minus rebuilt | part of C | rest |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| locked | P5 | B3-behaviour | 1 | +0.024 | +0.020 | +0.015 | +0.005 | +0.019 | +0.003 | -0.001 | +0.005 | +0.019 |
| locked | P5 | B3-behaviour | 2 | +0.024 | +0.016 | +0.011 | +0.005 | +0.019 | +0.004 | -0.001 | +0.005 | +0.019 |
| locked | P5 | `query-mean` | 1 | -0.033 | -0.005 | -0.003 | -0.002 | -0.031 | -0.001 | -0.002 | +0.002 | -0.034 |
| locked | P5 | `query-mean` | 2 | -0.033 | -0.009 | -0.008 | -0.002 | -0.031 | 0.000 | -0.002 | +0.002 | -0.034 |
| locked | P5 | `img-mean-allseq` | 1 | -0.002 | +0.020 | +0.003 | +0.017 | -0.020 | -0.001 | 0.000 | 0.000 | -0.002 |
| locked | P5 | `img-mean-allseq` | 2 | -0.002 | +0.016 | -0.001 | +0.017 | -0.020 | -0.001 | 0.000 | 0.000 | -0.002 |
| locked | P5 | m23 | 1 | -0.048 | -0.013 | 0.000 | -0.013 | -0.035 | -0.001 | -0.002 | +0.001 | -0.049 |
| locked | P5 | m23 | 2 | -0.048 | -0.017 | -0.004 | -0.013 | -0.035 | -0.001 | -0.002 | +0.001 | -0.049 |
| locked | P5 | m40 | 1 | +0.054 | +0.016 | -0.008 | +0.023 | +0.031 | 0.000 | -0.002 | +0.003 | +0.052 |
| locked | P5 | m40 | 2 | +0.054 | +0.012 | -0.012 | +0.023 | +0.031 | 0.000 | -0.002 | +0.003 | +0.052 |
| locked | P5 | the log | 1 | +0.033 | +0.019 | 0.000 | +0.019 | +0.015 | -0.001 | 0.000 | -0.001 | +0.034 |
| locked | P5 | the log | 2 | +0.033 | +0.015 | -0.004 | +0.019 | +0.015 | 0.000 | 0.000 | -0.001 | +0.034 |
| locked | P3 | B3-behaviour | 1 | +0.025 | +0.031 | +0.025 | +0.006 | +0.019 | +0.005 | -0.001 | +0.007 | +0.018 |
| locked | P3 | B3-behaviour | 2 | +0.025 | +0.029 | +0.022 | +0.006 | +0.019 | +0.005 | -0.001 | +0.007 | +0.018 |
| locked | P3 | `query-mean` | 1 | -0.028 | -0.012 | +0.002 | -0.014 | -0.014 | +0.002 | -0.002 | +0.004 | -0.032 |
| locked | P3 | `query-mean` | 2 | -0.028 | -0.014 | -0.001 | -0.014 | -0.014 | +0.002 | -0.002 | +0.004 | -0.032 |
| locked | P3 | `img-mean-allseq` | 1 | +0.030 | +0.037 | +0.004 | +0.033 | -0.003 | +0.001 | -0.001 | +0.002 | +0.029 |
| locked | P3 | `img-mean-allseq` | 2 | +0.030 | +0.034 | +0.001 | +0.033 | -0.003 | +0.001 | -0.001 | +0.002 | +0.029 |
| locked | P3 | m23 | 1 | -0.047 | +0.009 | +0.015 | -0.006 | -0.041 | +0.002 | -0.002 | +0.004 | -0.051 |
| locked | P3 | m23 | 2 | -0.047 | +0.006 | +0.013 | -0.006 | -0.041 | +0.002 | -0.002 | +0.004 | -0.051 |
| locked | P3 | m40 | 1 | +0.014 | +0.009 | -0.006 | +0.015 | -0.001 | +0.004 | -0.002 | +0.005 | +0.009 |
| locked | P3 | m40 | 2 | +0.014 | +0.006 | -0.009 | +0.015 | -0.001 | +0.004 | -0.002 | +0.005 | +0.009 |
| locked | P3 | the log | 1 | +0.025 | +0.030 | +0.016 | +0.014 | +0.011 | +0.001 | +0.002 | -0.001 | +0.026 |
| locked | P3 | the log | 2 | +0.025 | +0.028 | +0.013 | +0.014 | +0.011 | +0.001 | +0.002 | -0.001 | +0.026 |
| locked | P2 | B3-behaviour | 1 | +0.025 | +0.019 | +0.013 | +0.006 | +0.019 | +0.009 | 0.000 | +0.009 | +0.016 |
| locked | P2 | B3-behaviour | 2 | +0.023 | +0.015 | +0.009 | +0.006 | +0.017 | +0.009 | -0.001 | +0.010 | +0.013 |
| locked | P2 | `query-mean` | 1 | -0.036 | +0.010 | +0.005 | +0.005 | -0.041 | +0.007 | 0.000 | +0.007 | -0.043 |
| locked | P2 | `query-mean` | 2 | -0.039 | +0.006 | +0.004 | +0.002 | -0.040 | +0.008 | 0.000 | +0.007 | -0.046 |
| locked | P2 | `img-mean-allseq` | 1 | +0.031 | +0.017 | -0.008 | +0.025 | +0.006 | +0.005 | -0.001 | +0.005 | +0.026 |
| locked | P2 | `img-mean-allseq` | 2 | +0.033 | +0.013 | -0.013 | +0.026 | +0.007 | +0.005 | -0.001 | +0.005 | +0.028 |
| locked | P2 | m23 | 1 | -0.040 | +0.015 | +0.006 | +0.008 | -0.048 | +0.007 | 0.000 | +0.007 | -0.047 |
| locked | P2 | m23 | 2 | -0.040 | +0.010 | +0.002 | +0.008 | -0.047 | +0.007 | 0.000 | +0.007 | -0.047 |
| locked | P2 | m40 | 1 | -0.031 | +0.014 | +0.013 | 0.000 | -0.031 | +0.008 | +0.003 | +0.005 | -0.036 |
| locked | P2 | m40 | 2 | -0.030 | +0.009 | +0.009 | 0.000 | -0.031 | +0.008 | +0.003 | +0.005 | -0.035 |
| locked | P2 | the log | 1 | +0.024 | +0.017 | +0.009 | +0.007 | +0.016 | +0.004 | +0.007 | -0.004 | +0.027 |
| locked | P2 | the log | 2 | +0.024 | +0.013 | +0.005 | +0.007 | +0.016 | +0.004 | +0.007 | -0.004 | +0.027 |
| order-free | P5 | B3-behaviour | 1 | +0.025 | +0.046 | +0.038 | +0.008 | +0.017 | +0.011 | +0.005 | +0.006 | +0.019 |
| order-free | P5 | B3-behaviour | 2 | +0.025 | +0.038 | +0.029 | +0.008 | +0.017 | +0.011 | +0.005 | +0.006 | +0.020 |
| order-free | P5 | `query-mean` | 1 | -0.017 | +0.002 | -0.014 | +0.016 | -0.034 | +0.004 | +0.001 | +0.003 | -0.020 |
| order-free | P5 | `query-mean` | 2 | -0.017 | -0.006 | -0.023 | +0.016 | -0.034 | +0.004 | +0.001 | +0.003 | -0.020 |
| order-free | P5 | `img-mean-allseq` | 1 | +0.033 | +0.029 | +0.008 | +0.021 | +0.012 | +0.004 | 0.000 | +0.004 | +0.029 |
| order-free | P5 | `img-mean-allseq` | 2 | +0.033 | +0.021 | 0.000 | +0.021 | +0.012 | +0.004 | 0.000 | +0.004 | +0.029 |
| order-free | P5 | m23 | 1 | -0.004 | +0.002 | -0.016 | +0.017 | -0.021 | +0.002 | 0.000 | +0.002 | -0.006 |
| order-free | P5 | m23 | 2 | -0.004 | -0.007 | -0.024 | +0.017 | -0.021 | +0.002 | 0.000 | +0.002 | -0.006 |
| order-free | P5 | m40 | 1 | +0.076 | +0.024 | +0.003 | +0.021 | +0.056 | +0.004 | +0.001 | +0.002 | +0.074 |
| order-free | P5 | m40 | 2 | +0.076 | +0.015 | -0.006 | +0.021 | +0.056 | +0.004 | +0.001 | +0.002 | +0.074 |
| order-free | P5 | the log | 1 | +0.041 | +0.045 | +0.023 | +0.022 | +0.019 | +0.007 | +0.009 | -0.002 | +0.043 |
| order-free | P5 | the log | 2 | +0.041 | +0.036 | +0.014 | +0.022 | +0.019 | +0.007 | +0.009 | -0.002 | +0.043 |
| order-free | P3 | B3-behaviour | 1 | +0.010 | +0.029 | +0.027 | +0.002 | +0.007 | +0.014 | +0.006 | +0.008 | +0.001 |
| order-free | P3 | B3-behaviour | 2 | +0.010 | +0.027 | +0.025 | +0.002 | +0.007 | +0.013 | +0.005 | +0.008 | +0.001 |
| order-free | P3 | `query-mean` | 1 | +0.012 | -0.037 | -0.037 | 0.000 | +0.012 | +0.009 | +0.002 | +0.006 | +0.006 |
| order-free | P3 | `query-mean` | 2 | +0.012 | -0.038 | -0.038 | 0.000 | +0.012 | +0.008 | +0.002 | +0.006 | +0.006 |
| order-free | P3 | `img-mean-allseq` | 1 | +0.083 | +0.030 | -0.012 | +0.042 | +0.041 | +0.006 | +0.001 | +0.005 | +0.077 |
| order-free | P3 | `img-mean-allseq` | 2 | +0.083 | +0.028 | -0.014 | +0.042 | +0.041 | +0.006 | +0.001 | +0.005 | +0.077 |
| order-free | P3 | m23 | 1 | +0.035 | +0.006 | -0.036 | +0.041 | -0.007 | +0.007 | +0.002 | +0.005 | +0.030 |
| order-free | P3 | m23 | 2 | +0.035 | +0.004 | -0.037 | +0.041 | -0.007 | +0.007 | +0.001 | +0.005 | +0.030 |
| order-free | P3 | m40 | 1 | -0.016 | -0.016 | -0.018 | +0.002 | -0.019 | +0.007 | +0.005 | +0.002 | -0.019 |
| order-free | P3 | m40 | 2 | -0.016 | -0.017 | -0.020 | +0.002 | -0.019 | +0.007 | +0.004 | +0.002 | -0.019 |
| order-free | P3 | the log | 1 | +0.025 | +0.033 | +0.018 | +0.015 | +0.010 | +0.012 | +0.015 | -0.003 | +0.028 |
| order-free | P3 | the log | 2 | +0.025 | +0.032 | +0.016 | +0.015 | +0.010 | +0.012 | +0.015 | -0.003 | +0.028 |
| order-free | P2 | B3-behaviour | 1 | +0.002 | +0.032 | +0.027 | +0.006 | -0.003 | +0.015 | +0.003 | +0.012 | -0.010 |
| order-free | P2 | B3-behaviour | 2 | 0.000 | +0.028 | +0.021 | +0.007 | -0.007 | +0.016 | +0.002 | +0.014 | -0.014 |
| order-free | P2 | `query-mean` | 1 | -0.017 | +0.016 | -0.003 | +0.018 | -0.035 | +0.012 | +0.005 | +0.007 | -0.024 |
| order-free | P2 | `query-mean` | 2 | 0.000 | +0.011 | -0.009 | +0.021 | -0.021 | +0.013 | +0.006 | +0.007 | -0.008 |
| order-free | P2 | `img-mean-allseq` | 1 | +0.020 | +0.017 | -0.004 | +0.021 | -0.001 | +0.011 | 0.000 | +0.011 | +0.010 |
| order-free | P2 | `img-mean-allseq` | 2 | +0.026 | +0.012 | -0.013 | +0.025 | +0.001 | +0.013 | 0.000 | +0.012 | +0.014 |
| order-free | P2 | m23 | 1 | +0.003 | +0.020 | -0.005 | +0.025 | -0.022 | +0.014 | +0.003 | +0.012 | -0.009 |
| order-free | P2 | m23 | 2 | +0.016 | +0.015 | -0.015 | +0.030 | -0.014 | +0.016 | +0.003 | +0.013 | +0.003 |
| order-free | P2 | m40 | 1 | +0.021 | +0.030 | +0.016 | +0.014 | +0.007 | +0.015 | +0.010 | +0.005 | +0.016 |
| order-free | P2 | m40 | 2 | +0.022 | +0.025 | +0.010 | +0.015 | +0.007 | +0.017 | +0.011 | +0.006 | +0.016 |
| order-free | P2 | the log | 1 | +0.030 | +0.034 | +0.026 | +0.008 | +0.022 | +0.015 | +0.023 | -0.007 | +0.037 |
| order-free | P2 | the log | 2 | +0.030 | +0.029 | +0.022 | +0.008 | +0.022 | +0.017 | +0.024 | -0.007 | +0.037 |

### The captions in a nested list

| Score | Pool | Set | Nested captions | Minus the captions | Minus B3-behaviour, original | Minus `query-mean`, original | Minus `img-mean-allseq`, original | Chance level, pairs kept | Chance level, drives shuffled |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| locked | P5 | 1 | 0.131 | -0.037 [-0.056, -0.015] (-0.037) | -0.016 [-0.060, 0.024] (-0.015) | -0.064 [-0.115, -0.010] (-0.066) | -0.007 [-0.042, 0.029] (-0.010) | 0.102 | 0.073 |
| locked | P5 | 2 | 0.128 | -0.041 [-0.063, -0.021] (-0.041) | -0.018 [-0.056, 0.026] (-0.014) | -0.067 [-0.113, -0.011] (-0.065) | -0.009 [-0.040, 0.031] (-0.009) | 0.098 | 0.073 |
| locked | P3 | 1 | 0.138 | -0.062 [-0.099, -0.033] (-0.063) | -0.011 [-0.126, 0.040] (-0.011) | -0.094 [-0.167, -0.023] (-0.091) | +0.034 [-0.004, 0.069] (+0.031) | 0.113 | 0.088 |
| locked | P3 | 2 | 0.148 | -0.047 [-0.073, -0.023] (-0.047) | -0.002 [-0.115, 0.056] (+0.002) | -0.085 [-0.157, -0.008] (-0.078) | +0.043 [0.006, 0.086] (+0.043) | 0.113 | 0.089 |
| locked | P2 | 1 | 0.164 | -0.065 [-0.099, -0.043] (-0.067) | -0.008 [-0.044, 0.030] (-0.008) | -0.013 [-0.082, 0.044] (-0.020) | +0.040 [-0.007, 0.076] (+0.031) | 0.121 | 0.104 |
| locked | P2 | 2 | 0.179 | -0.039 [-0.077, -0.017] (-0.043) | +0.006 [-0.033, 0.045] (+0.007) | +0.001 [-0.071, 0.053] (-0.005) | +0.055 [0.004, 0.091] (+0.045) | 0.116 | 0.104 |
| order-free | P5 | 1 | 0.210 | -0.086 [-0.150, -0.046] (-0.090) | +0.020 [-0.050, 0.058] (+0.016) | -0.049 [-0.138, 0.018] (-0.061) | +0.006 [-0.062, 0.062] (-0.003) | 0.137 | 0.082 |
| order-free | P5 | 2 | 0.203 | -0.080 [-0.143, -0.033] (-0.081) | +0.013 [-0.044, 0.057] (+0.015) | -0.057 [-0.139, 0.016] (-0.060) | -0.001 [-0.060, 0.057] (-0.004) | 0.129 | 0.082 |
| order-free | P3 | 1 | 0.217 | -0.038 [-0.073, -0.016] (-0.039) | +0.015 [-0.147, 0.096] (+0.018) | -0.119 [-0.236, -0.005] (-0.117) | +0.086 [-0.009, 0.161] (+0.072) | 0.144 | 0.101 |
| order-free | P3 | 2 | 0.214 | -0.038 [-0.082, -0.014] (-0.039) | +0.011 [-0.141, 0.096] (+0.023) | -0.122 [-0.231, -0.000] (-0.111) | +0.083 [0.009, 0.163] (+0.079) | 0.143 | 0.101 |
| order-free | P2 | 1 | 0.245 | -0.098 [-0.172, -0.046] (-0.103) | +0.020 [-0.024, 0.072] (+0.023) | +0.022 [-0.097, 0.099] (+0.010) | +0.064 [-0.072, 0.164] (+0.059) | 0.150 | 0.120 |
| order-free | P2 | 2 | 0.296 | -0.032 [-0.123, 0.010] (-0.044) | +0.072 [-0.003, 0.135] (+0.067) | +0.074 [-0.065, 0.147] (+0.054) | +0.116 [-0.035, 0.208] (+0.102) | 0.142 | 0.120 |

### Descriptions sorted by a program, minus the rebuilt rows

| Score | Pool | Set | Word groups | Minus B3-behaviour, rebuilt | Minus `query-mean`, rebuilt | Minus `img-mean-allseq`, rebuilt | Minus m23, rebuilt | Minus m40, rebuilt | Minus the log, rebuilt |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| locked | P5 | 1 | 0.158 | -0.013 [-0.037, 0.027] (-0.005) | -0.004 [-0.064, 0.033] (-0.011) | +0.022 [-0.028, 0.050] (+0.015) | -0.010 [-0.057, 0.033] (-0.012) | -0.035 [-0.093, 0.029] (-0.029) | -0.043 [-0.077, 0.004] (-0.037) |
| locked | P5 | 2 | 0.151 | -0.019 [-0.040, 0.027] (-0.007) | -0.011 [-0.068, 0.031] (-0.012) | +0.016 [-0.031, 0.047] (+0.013) | -0.016 [-0.058, 0.028] (-0.015) | -0.042 [-0.097, 0.028] (-0.031) | -0.050 [-0.076, 0.002] (-0.040) |
| locked | P3 | 1 | 0.171 | -0.003 [-0.049, 0.054] (+0.005) | -0.033 [-0.102, 0.024] (-0.035) | +0.036 [-0.027, 0.073] (+0.026) | -0.016 [-0.081, 0.044] (-0.015) | -0.012 [-0.099, 0.045] (-0.019) | -0.032 [-0.089, 0.036] (-0.025) |
| locked | P3 | 2 | 0.149 | -0.025 [-0.069, 0.029] (-0.017) | -0.055 [-0.118, -0.002] (-0.059) | +0.015 [-0.047, 0.047] (+0.004) | -0.038 [-0.104, 0.017] (-0.038) | -0.033 [-0.115, 0.026] (-0.042) | -0.054 [-0.110, 0.010] (-0.048) |
| locked | P2 | 1 | 0.189 | -0.008 [-0.054, 0.036] (-0.006) | +0.048 [-0.029, 0.079] (+0.030) | +0.034 [-0.025, 0.068] (+0.022) | +0.009 [-0.057, 0.058] (+0.001) | +0.001 [-0.061, 0.077] (+0.007) | -0.041 [-0.090, 0.019] (-0.034) |
| locked | P2 | 2 | 0.192 | -0.003 [-0.055, 0.035] (-0.009) | +0.053 [-0.023, 0.078] (+0.031) | +0.035 [-0.038, 0.063] (+0.016) | +0.012 [-0.065, 0.056] (0.000) | +0.003 [-0.066, 0.069] (+0.002) | -0.039 [-0.087, 0.011] (-0.037) |
| order-free | P5 | 1 | 0.290 | +0.074 [0.011, 0.140] (+0.078) | +0.047 [-0.079, 0.116] (+0.029) | +0.053 [-0.051, 0.114] (+0.036) | +0.025 [-0.096, 0.113] (+0.011) | +0.025 [-0.087, 0.131] (+0.027) | +0.045 [-0.020, 0.112] (+0.048) |
| order-free | P5 | 2 | 0.293 | +0.077 [0.017, 0.140] (+0.084) | +0.050 [-0.070, 0.120] (+0.035) | +0.056 [-0.045, 0.117] (+0.042) | +0.028 [-0.087, 0.110] (+0.017) | +0.028 [-0.086, 0.138] (+0.033) | +0.048 [-0.010, 0.115] (+0.054) |
| order-free | P3 | 1 | 0.317 | +0.105 [-0.045, 0.195] (+0.096) | -0.031 [-0.184, 0.085] (-0.040) | +0.104 [-0.079, 0.197] (+0.073) | -0.029 [-0.200, 0.095] (-0.042) | +0.075 [-0.079, 0.163] (+0.054) | +0.075 [-0.040, 0.181] (+0.072) |
| order-free | P3 | 2 | 0.325 | +0.113 [-0.052, 0.230] (+0.113) | -0.024 [-0.166, 0.101] (-0.020) | +0.111 [-0.063, 0.230] (+0.089) | -0.021 [-0.162, 0.096] (-0.026) | +0.083 [-0.061, 0.194] (+0.069) | +0.083 [-0.017, 0.200] (+0.089) |
| order-free | P2 | 1 | 0.294 | +0.067 [-0.003, 0.138] (+0.067) | +0.088 [-0.070, 0.138] (+0.047) | +0.093 [-0.058, 0.173] (+0.072) | +0.007 [-0.142, 0.120] (-0.012) | +0.019 [-0.115, 0.164] (+0.025) | +0.025 [-0.034, 0.115] (+0.039) |
| order-free | P2 | 2 | 0.304 | +0.079 [0.004, 0.165] (+0.083) | +0.082 [-0.076, 0.158] (+0.052) | +0.097 [-0.055, 0.190] (+0.074) | +0.004 [-0.164, 0.144] (-0.007) | +0.028 [-0.108, 0.182] (+0.037) | +0.035 [-0.024, 0.138] (+0.055) |
