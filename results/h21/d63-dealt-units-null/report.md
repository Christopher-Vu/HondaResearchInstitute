# D63: what the same two lists score when the failure types are dealt at random (report)

**Post hoc and descriptive.** The failing route pairs were shuffled into random units of the same sizes, 10,000 times a pool, and both lists stayed as they are.
**One planned calibration check failed:** it reads `too many` in 16 of the 26 cells, so no `above dealt units` below is called evidence.

1. **Captions over B3-behaviour, H28's three pools.** Random units still give captions a lead of +0.015 to +0.030 on average. The printed lead is above that average on all three
   pools, but it stands out from the tries only on seeds 30 and 31 (+0.056; 0.3% of tries reach it). On seeds 27 to 29 8% reach it (+0.051), and on H28's primary pool, seeds 27
   to 31, 30% do (+0.021).
2. **All rows.** By the fixed rule 11 of 18 leads over B3-behaviour and 2 of 8 over B3-infraction are `above dealt units`. Without the dev pool it is 9 of 15 and 2 of 7.
3. **How the check failed.** When units keep their real number of failing drives and have no link to types, a
   share of 0.05 or less came in 3% to 20% of tries, not 5%. It is worst on seeds 27 to 31. A stricter deal that keeps the number of drives gives 11 of 18 and 1 of 8.
4. **H29, added after this report.** The stricter deal was run once on H29's TF++ drives at 05:05 PST, under the rule at the end of this report. 4 of 10,000 tries reach its caption lead of +0.093 over B3-behaviour (share
   0.0005). By that rule, lists with no link to failure types rarely give such a lead ("The run on H29's drives", below). The stricter deal was preferred only after the failure in point 3 was seen.
5. **Code audit r56, added after this report** (`results/h21/code-audit-20261228-r56.md`), keeps D63 and the matched deal. With a million deals for each lead every share of this report holds, and one word would change (`m23` over B3-behaviour on top-10, seeds 30 and 31, wide deal). Captions on seeds 30 and 31 read 0.3% in both
   deals. For lists that follow routes and no type the matched share is calibrated (0.05 or less in 4.5% to 5.7% of tries). Its one weak point is failing base twins, which it does not match. On H29 every distinct matched deal has now been scored once: 0.0005 again.

**No locked word changes:** H27 stays `no_conclusion`, H28 `not_shown`, H29 `replicates`. m23 stays frozen and nothing is chosen here. H21b chose m23, so
nothing on it is evidence. No correction is made for the number of cells: with no link anywhere, about 1.3 of the 26 would read `above`.

Protocol `docs/research/experiments/d63-dealt-units-null/protocol.md` (27d75982, 04:32:52 PST on 2026-12-28) was committed alone, before any D63 code or
number. Runner and tests followed (e9517d04), then the first run (e34443a9). All numbers are measured on 2026-12-28, from `results.json`, unless a source is named.
A second reader recounted them with a program of their own (`second_read.py`, `second-read.txt`) and corrected this report. The changes are listed under Departures.

**Words.** A **pair** is one Fail2Drive route with an unseen situation and the same route without it. Its **seeds** are repeat drives. A **unit** is a failure type
that counts. A **row** is one method's ranked list of groups of failing drives, and a **lead** is one row's score minus another's. The **share** is (tries at or above
the printed lead, plus 1) over (tries plus 1), so 0.0001 is the smallest possible. A cell is `above dealt units` if its share is 0.05 or less.

## 1. Leads over B3-behaviour

Locked score. The dealt numbers stand beside the printed lead. They are not a part of it that has a known cause. The interval is the locked pair interval, as printed (D62).

| Pool (seeds) | Row | Printed lead | Dealt mean | 95th | Highest | At or above, of 10,000 | Share | Word | Share, matched deal | Share, wide deal |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| H21b (dev) | m23 | +0.057 [-0.004, 0.135] | +0.023 | +0.054 | +0.112 | 377 | 0.038 | above | 0.046 | 0.046 |
| H21b (dev) | m40 | +0.035 [-0.002, 0.102] | +0.024 | +0.046 | +0.089 | 2,025 | 0.203 | not above | 0.227 | 0.222 |
| H21b (dev) | B3-infraction | +0.081 [0.036, 0.121] | +0.010 | +0.030 | +0.053 | 0 | 0.0001 | above | 0.0001 | 0.0001 |
| 27, 28 | m23 | +0.008 [-0.075, 0.039] | 0.000 | +0.017 | +0.037 | 2,102 | 0.210 | not above | 0.150 | 0.310 |
| 27, 28 | m40 | +0.019 [-0.065, 0.076] | +0.009 | +0.035 | +0.082 | 2,487 | 0.249 | not above | 0.192 | 0.406 |
| 27, 28 | B3-infraction | +0.069 [0.021, 0.105] | +0.010 | +0.028 | +0.064 | 0 | 0.0001 | above | 0.0002 | 0.0001 |
| 27 to 29 | m23 | +0.085 [-0.041, 0.157] | +0.018 | +0.049 | +0.099 | 10 | 0.0011 | above | 0.0025 | 0.0008 |
| 27 to 29 | m40 | +0.019 [-0.090, 0.123] | +0.027 | +0.066 | +0.120 | 6,294 | 0.629 | not above | 0.511 | 0.402 |
| 27 to 29 | B3-infraction | +0.028 [-0.034, 0.077] | -0.002 | +0.014 | +0.031 | 11 | 0.0012 | above | 0.0031 | 0.047 |
| 27 to 29 | **captions** | +0.051 [-0.061, 0.121] | +0.030 | +0.055 | +0.087 | 805 | 0.081 | **not above** | 0.100 | 0.049 * |
| 30, 31 | m23 | +0.048 [-0.022, 0.110] | +0.003 | +0.029 | +0.076 | 43 | 0.0044 | above | 0.0075 | 0.016 |
| 30, 31 | m40 | +0.047 [-0.065, 0.133] | +0.006 | +0.037 | +0.120 | 208 | 0.021 | above | 0.029 | 0.107 * |
| 30, 31 | B3-infraction | +0.035 [0.004, 0.072] | +0.003 | +0.016 | +0.039 | 1 | 0.0002 | above | 0.0001 | 0.016 |
| 30, 31 | **captions** | +0.056 [0.013, 0.111] | +0.019 | +0.040 | +0.072 | 26 | 0.0027 | **above** | 0.0020 | 0.0043 |
| 27 to 31 | m23 | +0.069 [-0.001, 0.125] | +0.021 | +0.048 | +0.091 | 61 | 0.0062 | above | 0.029 | 0.014 |
| 27 to 31 | m40 | -0.008 [-0.062, 0.052] | 0.000 | +0.031 | +0.085 | 6,626 | 0.663 | not above | 0.732 | 0.915 |
| 27 to 31 | B3-infraction | +0.021 [-0.010, 0.050] | 0.000 | +0.011 | +0.025 | 15 | 0.0016 | above | 0.0033 | 0.109 * |
| 27 to 31 | **captions** | +0.021 [-0.027, 0.062] | +0.015 | +0.032 | +0.054 | 2,989 | 0.299 | **not above** | 0.466 | 0.403 |

\* This deal gives the other word (the protocol's note `deal`). **Matched:** pairs change places only with pairs that fail on equally many seeds, so each unit keeps its number of drives. **Wide:** the
17 to 29 failing pairs whose type is no unit are shuffled in too.

- **The share and the interval answer different questions.** Seven of the 11 leads `above dealt units` have an interval that includes 0. The interval asks what
  other pairs would give. The share keeps the pairs fixed. All four leads whose interval is above 0 are also above dealt units.
- **m23** is above on three of the four fresh pools, which share drives, and not on H27's locked pool (27, 28). That pool's word stays `no_conclusion`.

## 2. Leads over B3-infraction

| Pool (seeds) | Row | Printed lead | Dealt mean | 95th | Highest | At or above, of 10,000 | Share | Word | Share, matched deal | Share, wide deal |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| H21b (dev) | m23 | -0.024 [-0.093, 0.060] | +0.013 | +0.046 | +0.106 | 9,753 | 0.975 | not above | 0.987 | 0.974 |
| 27, 28 | m23 | -0.061 [-0.120, -0.019] | -0.010 | +0.010 | +0.034 | 9,999 | 1.000 | not above | 1.000 | 1.000 |
| 27 to 29 | m23 | +0.057 [-0.030, 0.124] | +0.020 | +0.046 | +0.089 | 140 | 0.014 | above | 0.022 | 0.0035 |
| 27 to 29 | **captions** | +0.023 [-0.049, 0.083] | +0.031 | +0.053 | +0.084 | 7,562 | 0.756 | **not above** | 0.723 | 0.243 |
| 30, 31 | m23 | +0.013 [-0.066, 0.076] | 0.000 | +0.028 | +0.079 | 2,069 | 0.207 | not above | 0.260 | 0.225 |
| 30, 31 | **captions** | +0.022 [-0.022, 0.070] | +0.016 | +0.035 | +0.063 | 3,257 | 0.326 | **not above** | 0.341 | 0.123 |
| 27 to 31 | m23 | +0.048 [-0.023, 0.104] | +0.022 | +0.048 | +0.100 | 483 | 0.048 | above, `edge` | 0.165 * | 0.038 |
| 27 to 31 | **captions** | 0.000 [-0.038, 0.036] | +0.015 | +0.030 | +0.052 | 9,709 | 0.971 | **not above** | 0.988 | 0.797 |

`edge`: the exact 95% interval of the count holds 0.05, so another random stream could give the other word.

## 3. Each row alone: almost all of them follow the types

Score, dealt mean, share. Here the share is of tries in which the same list scores at least as high on random units.

| Pool (seeds) | B3-behaviour | B3-infraction | m23 | m40 | Captions | Captions, second set |
|---|---|---|---|---|---|---|
| H21b (dev) | 0.133, 0.105, 0.019 | 0.214, 0.116, 0.0001 | 0.190, 0.128, 0.0043 | 0.168, 0.129, 0.015 | | |
| 27, 28 | 0.117, 0.108, 0.157 | 0.186, 0.118, 0.0001 | 0.125, 0.108, 0.022 | 0.135, 0.117, 0.080 | | |
| 27 to 29 | 0.149, 0.107, 0.0018 | 0.178, 0.105, 0.0001 | 0.234, 0.125, 0.0001 | 0.168, 0.134, 0.069 | 0.200, 0.136, 0.0001 | 0.194, 0.132, 0.0001 |
| 30, 31 | 0.172, 0.115, 0.0001 | 0.207, 0.118, 0.0001 | 0.220, 0.119, 0.0001 | 0.219, 0.121, 0.0005 | 0.228, 0.135, 0.0001 | 0.218, 0.130, 0.0001 |
| 27 to 31 | 0.147, 0.096, 0.0001 | 0.168, 0.096, 0.0001 | 0.216, 0.117, 0.0001 | 0.139, 0.096, 0.021 | 0.167, 0.111, 0.0001 | 0.170, 0.105, 0.0001 |

- **Captions do match failure types, or something that drives of one type share.** No try of 10,000 reaches their score on any pool. But B3-behaviour does it too on the same three pools
  (17 tries at most), and so does B3-infraction. So the small lead on H28's primary pool is not a sign that captions find nothing. The rivals find types as well.
- **Captions score higher than both rivals on random units too.** Their dealt mean lead is above 0 on every pool, over both rivals. B3-infraction's over B3-behaviour is between
  -0.002 and +0.010. A likely reason is that captions keep the seeds of one route together (36% to 49% of the time on H28, `results/h29/rehearsal-check/report.md`, a scratch run). D63 does not test it.
- **These shares come from the main deal, which is too generous here as well.** The second reader ran C2 on each row alone: 0.03 to 0.31, and 0.21 for captions on seeds 27 to 31. In the matched deal
  captions and B3-infraction still have no try at or above, and on H28's three pools B3-behaviour has 55 at most (seeds 27 to 29), so the first point stands. One word changes: m40 on seeds 27 to 31
  goes from 0.021 to 0.072. Another random stream can move a count of 0 by one or two.
- **Because both rows follow types, the share is not a test of which one follows them better.** It asks how often two lists with *no* link would give such a lead.

## 4. Is the share calibrated? Not where it matters most

Rate of shares at or below 0.05 when there is no link, for the locked score. `about right` means 0.04 to 0.06.

| Check | What stands in for the truth | Main deal | Matched deal (added after the first run) |
|---|---|---|---|
| C1, dealing within dealing, 26 cells of 10,000 tries | another deal of the same kind | 0.045 to 0.058, all `about right` | 0.041 to 0.054, all `about right` |
| C2, 26 cells of 10,000 tries | matched deals: real number of drives, no link | **0.029 to 0.196: 16 `too many`**, 8 `about right`, 2 `too few` | not needed: C1 is this check |
| C3, 5,000 pairs of made-up lists on the real units | lists that follow routes and know no type | 0.041 [0.036, 0.047] `about right` | 0.053 [0.047, 0.060] `about right` |

| C2 rate | m23 - behaviour | m40 - behaviour | Infraction - behaviour | Captions - behaviour | m23 - infraction | Captions - infraction |
|---|---:|---:|---:|---:|---:|---:|
| H21b (dev) | 0.061 | 0.058 | 0.058 | | 0.061 | |
| 27, 28 | 0.029 | 0.046 | 0.086 | | 0.030 | |
| 27 to 29 | 0.085 | 0.054 | 0.093 | 0.065 | 0.065 | 0.044 |
| 30, 31 | 0.072 | 0.066 | 0.044 | 0.053 | 0.075 | 0.057 |
| 27 to 31 | **0.196** | 0.120 | 0.082 | **0.131** | **0.170** | 0.104 |

- **What goes wrong.** The main deal keeps each unit's number of pairs, but not of drives. On seeds 27 to 31 a pair fails on one to five seeds, and the real units hold 6 to 44 failing
  drives. When units keep those numbers, random units give higher leads (m23 over B3-behaviour: mean +0.033, against +0.021 in the main deal). Why the lists respond to this is not tested.
- **C3 did not show it.** Made-up lists do not tell pairs that fail often from pairs that fail rarely. The stored lists may. The second reader made lists of another design, 400 list pairs a pool. When
  one list puts pairs that fail often together, the main deal reads 0.07 over the five pools (0.10 on seeds 27 to 31) and the matched deal 0.05. When neither does, both read 0.05.
- **The matched deal is the safer read,** but its own calibration is thin. C1 tests a deal against itself, so it must come out right if the code is right. C3's rate over the five pools
  is `about right`, but C3 treats pairs with equal counts alike, so for the matched deal only the failing base twins could make it fail (corrected after code audit r56). I chose the matched deal as the safer one after seeing C2, not before.
- **It changes one word of 26:** m23 over B3-infraction on seeds 27 to 31 is then not above (0.165). For captions on H28's primary pool it gives 0.47 in place of 0.30.
- **What this means for H29's line 2.** `real_pool.py` uses the main deal (0 of 200 tries reached H29's +0.093, with a dealt mean of +0.038, as given to me by the main session). Whether the main deal is
  too generous on H29 has not been checked. The matched deal should be run there before "0 of 200" is leaned on. The command is at the end. **Settled after this report:** it was run there, and its
  share is 0.0005. So H29's reading no longer rests on the main deal. Still not checked: the rate of either deal on H29's drives when there is no link. Code audit r56 measured it on SimLingo pools of H29's shape: 5.3% to 5.7% for lists that follow routes or also how often they fail, and 7.2% and 7.4%, in two
  counts, when one list follows that strongly. In that last case a share of 0.001 or less came about twice as often as it should.
- **C3 by pool,** which the protocol asked for. Each rate has 1,000 list pairs, so its 95% interval is about 0.013 to each side:

  | C3 rate | H21b (dev) | 27, 28 | 27 to 29 | 30, 31 | 27 to 31 | All five |
  |---|---:|---:|---:|---:|---:|---:|
  | Locked score, main deal | 0.050 | 0.042 | 0.035 | 0.050 | 0.030 | 0.041 |
  | Locked score, matched deal | 0.053 | 0.055 | 0.048 | 0.056 | 0.055 | 0.053 |
  | Top-10, main deal | 0.043 | 0.043 | 0.045 | 0.045 | 0.039 | 0.043 |
  | Top-10, matched deal | 0.045 | 0.039 | 0.052 | 0.053 | **0.073** | 0.052 |

- **Top-10** gives nearly the same picture: C1 0.046 to 0.055, C2 0.029 to 0.153 with 15 `too many`, C3 0.043; matched 0.044 to 0.055 and 0.052. But on seeds 27 to 31 the matched deal reads
  0.073 [0.058, 0.091] in C3, `too many`, so its top-10 shares there may be a little too small. **Code audit r56** counted that cell again: 0.062 and then 0.052 (4,000 list pairs each), so whether there is an excess is not settled.

### The run on H29's drives (added after this report)

The main session ran the last command of this report once, on 2026-12-28 at 05:05 PST, after its rule was public (b3cced71). The output has totals only (`results/h29/rehearsal-check/h29-matched-deal.txt`, cd4dfef6). Its first
line gives the 1194 routes, 340 failing, 5 units and 16 failing pairs that the rule asks for, and the lead is +0.093. The matched deal cannot move 1 of the 16 pairs, which is below a third, so it may be read.

| Lead on H29 | Printed lead | Dealt mean | At or above, of 10,000 | Share | Share, matched deal | Share, wide deal |
|---|---|---:|---:|---:|---:|---:|
| **Captions over B3-behaviour** | +0.093 [0.035, 0.146] | +0.038 | 2 | 0.0003 | **0.0005** | 0.0008 |
| B3-infraction over B3-behaviour | +0.043 | +0.016 | 44 | 0.0045 | 0.0035 | 0.0044 |
| Captions over B3-infraction | +0.050 [-0.006, 0.094] | +0.022 | 85 | 0.0086 | 0.022 | 0.063 * |
| Captions over B3-behaviour, top-10 | +0.100 [-0.029, 0.234] | +0.032 | 381 | 0.038 | 0.022 | 0.088 * |
| B3-infraction over B3-behaviour, top-10 | -0.030 | -0.036 | 5,261 | 0.526 | 0.210 | 0.856 |
| Captions over B3-infraction, top-10 | +0.130 | +0.068 | 29 | 0.0030 | 0.012 | 0.019 |

- **By the rule, for the first row only:** the matched share is 0.0005, so lists with no link to failure types rarely give such a lead. The matched deal's mean is +0.039.
- **Alone, B3-behaviour shows no link to the types there** beyond the deal: 0.072 against 0.069, share 0.37 (main deal). On H28's three pools it shows one (section 3). Captions (0.165 against 0.107, 0.0001)
  and B3-infraction (0.115 against 0.085, 0.0004) do on H29 too. A share of 0.37 does not show that behaviour's list has no link.
- **Captions over B3-infraction is not a win.** The word differs between deals, and the interval includes 0.
- **H29 and H28 read differently here too:** H28's primary pool stays `not above dealt units` (matched share 0.466). No test compares the two.
- It was planned after H29's result, and it corrects for none of the leads looked at. It cannot separate a type from the object that defines it.

**Every distinct matched deal, scored once (added after code audit r56).** The main session ran the audit's command on the same drives once, on 2026-12-28 at 07:26 PST, after its reading rule was public (a62ccd4a; `results/h29/rehearsal-check/h29-exact-deal.txt`, c34713f1, totals only). These shares have no random error.

| Lead on H29 | Printed lead | Mean of the deals | Share |
|---|---|---:|---:|
| **Captions over B3-behaviour** | +0.093 [0.035, 0.146] | +0.039 | **0.0005** |
| Captions over B3-behaviour without its four wasted places | +0.048 [-0.033, 0.126] | -0.003 | 0.014 |
| Captions over B3-infraction | +0.050 [-0.006, 0.094] | +0.025 | 0.020 |
| B3-infraction over B3-behaviour | +0.043 | +0.014 | 0.003 |

The share to quote stays 0.0005, and by the audit's rule it does not rest on the wasted places. That shorter lead is still not shown, because its interval includes 0. When failing base twins are matched too the first row's share is below 0.01, and that deal is too cautious in pools this small. More rows and the reading are in
`results/h29/rehearsal-check/report.md`, "Every matched deal, scored once".

## 5. Side reads

**Top-10,** the best match in any order. 10 of 18 leads over B3-behaviour and 3 of 8 over B3-infraction are above dealt units (matched: 9 and 3, with infraction on 27 to 29 at the edge).

| Pool (seeds) | Row minus rival | Printed lead | Dealt mean | 95th | Highest | At or above | Share | Word | Matched | Wide |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| H21b (dev) | m23 - behaviour | +0.072 [-0.005, 0.183] | +0.024 | +0.064 | +0.127 | 253 | 0.025 | above | 0.033 | 0.066 * |
| H21b (dev) | m40 - behaviour | +0.059 [-0.015, 0.209] | +0.043 | +0.091 | +0.173 | 2,840 | 0.284 | not above | 0.325 | 0.291 |
| H21b (dev) | infraction - behaviour | +0.092 [0.043, 0.134] | +0.005 | +0.029 | +0.060 | 0 | 0.0001 | above | 0.0001 | 0.0001 |
| 27, 28 | m23 - behaviour | -0.036 [-0.144, 0.038] | +0.003 | +0.034 | +0.072 | 9,791 | 0.979 | not above | 0.953 | 0.980 |
| 27, 28 | m40 - behaviour | -0.033 [-0.139, 0.060] | +0.004 | +0.043 | +0.104 | 9,405 | 0.941 | not above | 0.913 | 0.960 |
| 27, 28 | infraction - behaviour | +0.021 [-0.023, 0.051] | -0.005 | +0.014 | +0.037 | 146 | 0.015 | above | 0.034 | 0.0078 |
| 27 to 29 | m23 - behaviour | +0.109 [-0.062, 0.226] | +0.020 | +0.057 | +0.116 | 5 | 0.0006 | above | 0.0011 | 0.0050 |
| 27 to 29 | m40 - behaviour | +0.055 [-0.077, 0.214] | +0.050 | +0.101 | +0.163 | 4,119 | 0.412 | not above | 0.341 | 0.299 |
| 27 to 29 | infraction - behaviour | +0.014 [-0.032, 0.067] | -0.007 | +0.010 | +0.028 | 228 | 0.023 | above | 0.049 | 0.207 * |
| 27 to 29 | captions - behaviour | +0.053 [-0.102, 0.141] | +0.028 | +0.059 | +0.106 | 901 | 0.090 | not above | 0.121 | 0.159 |
| 30, 31 | m23 - behaviour | +0.059 [-0.044, 0.153] | +0.009 | +0.050 | +0.130 | 268 | 0.027 | above | 0.040 | 0.049 |
| 30, 31 | m40 - behaviour | +0.029 [-0.100, 0.144] | +0.003 | +0.044 | +0.129 | 1,469 | 0.147 | not above | 0.160 | 0.454 |
| 30, 31 | infraction - behaviour | +0.014 [-0.025, 0.060] | -0.001 | +0.015 | +0.034 | 560 | 0.056 | not above | 0.055 | 0.228 |
| 30, 31 | captions - behaviour | +0.118 [0.047, 0.218] | +0.032 | +0.068 | +0.154 | 7 | 0.0008 | above | 0.0003 | 0.0002 |
| 27 to 31 | m23 - behaviour | +0.079 [-0.007, 0.160] | +0.033 | +0.068 | +0.132 | 176 | 0.018 | above | 0.070 * | 0.043 |
| 27 to 31 | m40 - behaviour | -0.002 [-0.086, 0.094] | +0.011 | +0.066 | +0.153 | 6,535 | 0.654 | not above | 0.732 | 0.915 |
| 27 to 31 | infraction - behaviour | +0.014 [-0.013, 0.044] | 0.000 | +0.012 | +0.029 | 293 | 0.029 | above | 0.023 | 0.329 * |
| 27 to 31 | captions - behaviour | +0.106 [0.033, 0.174] | +0.038 | +0.069 | +0.117 | 13 | 0.0014 | above | 0.0015 | 0.0002 |
| H21b (dev) | m23 - infraction | -0.020 [-0.104, 0.097] | +0.019 | +0.061 | +0.130 | 9,402 | 0.940 | not above | 0.967 | 0.959 |
| 27, 28 | m23 - infraction | -0.057 [-0.164, 0.024] | +0.007 | +0.040 | +0.078 | 9,994 | 0.999 | not above | 0.999 | 0.999 |
| 27 to 29 | m23 - infraction | +0.095 [-0.071, 0.204] | +0.027 | +0.064 | +0.132 | 34 | 0.0035 | above | 0.0041 | 0.0085 |
| 27 to 29 | captions - infraction | +0.039 [-0.121, 0.123] | +0.034 | +0.063 | +0.117 | 3,867 | 0.387 | not above | 0.367 | 0.282 |
| 30, 31 | m23 - infraction | +0.045 [-0.068, 0.142] | +0.011 | +0.052 | +0.133 | 821 | 0.082 | not above | 0.117 | 0.107 |
| 30, 31 | captions - infraction | +0.104 [0.027, 0.204] | +0.033 | +0.068 | +0.159 | 15 | 0.0016 | above | 0.0017 | 0.0008 |
| 27 to 31 | m23 - infraction | +0.065 [-0.030, 0.149] | +0.033 | +0.069 | +0.131 | 723 | 0.072 | not above | 0.172 | 0.055 |
| 27 to 31 | captions - infraction | +0.092 [0.016, 0.162] | +0.039 | +0.068 | +0.129 | 39 | 0.0040 | above | 0.0063 | 0.0005 |

On H28's primary pool the two scores disagree, as they did before (D48): the caption lead is above dealt units on top-10 and not on the locked score. The locked score decides.

**The second set of descriptions** gives the captions' words of sections 1 and 2 on every pool:

| Pool (seeds) | Rival, score | Printed lead | Dealt mean | At or above | Share | Word | Matched | Wide |
|---|---|---|---:|---:|---:|---|---:|---:|
| 27 to 29 | behaviour, locked | +0.045 [-0.067, 0.112] | +0.026 | 797 | 0.080 | not above | 0.125 | 0.097 |
| 30, 31 | behaviour, locked | +0.046 [0.002, 0.101] | +0.015 | 72 | 0.0073 | above | 0.0080 | 0.036 |
| 27 to 31 | behaviour, locked | +0.023 [-0.014, 0.067] | +0.009 | 826 | 0.083 | not above | 0.261 | 0.284 |
| 27 to 29 | infraction, locked | +0.016 [-0.049, 0.071] | +0.027 | 8,541 | 0.854 | not above | 0.852 | 0.405 |
| 30, 31 | infraction, locked | +0.011 [-0.029, 0.059] | +0.012 | 5,283 | 0.528 | not above | 0.557 | 0.388 |
| 27 to 31 | infraction, locked | +0.002 [-0.024, 0.037] | +0.009 | 8,022 | 0.802 | not above | 0.941 | 0.693 |
| 27 to 29 | behaviour, top-10 | +0.049 [-0.073, 0.143] | +0.024 | 756 | 0.076 | not above | 0.117 | 0.204 |
| 30, 31 | behaviour, top-10 | +0.103 [0.031, 0.202] | +0.027 | 8 | 0.0009 | above | 0.0009 | 0.0055 |
| 27 to 31 | behaviour, top-10 | +0.093 [0.033, 0.162] | +0.028 | 6 | 0.0007 | above | 0.0013 | 0.0011 |
| 27 to 29 | infraction, top-10 | +0.036 [-0.089, 0.120] | +0.031 | 3,857 | 0.386 | not above | 0.405 | 0.349 |
| 30, 31 | infraction, top-10 | +0.089 [0.017, 0.184] | +0.028 | 42 | 0.0043 | above | 0.0039 | 0.011 |
| 27 to 31 | infraction, top-10 | +0.079 [0.016, 0.145] | +0.028 | 28 | 0.0029 | above | 0.0057 | 0.0020 |

## 6. Why no earlier check answers this

- **The own-shape nulls (D54 to D60, chance-floor null 1)** swap the *drives inside the groups*. A list then follows neither types nor routes, so a route-made lead vanishes
  too: D55's null medians for captions and B3-behaviour differ by 0.003. Here the *units* change and the lists keep following routes, and the same two rows differ by 0.015.
- **D22 (`failure-type-null-pairs`)** moves whole pairs, so it is the closest. It covers H21b only and gives means, but no share for a lead. Its chance means there are 0.126
  for m23 and 0.099 for B3-behaviour. The dealt means here are 0.128 and 0.105. It also moves failing base twins and pairs in no unit, so the two need not agree.
- **`real_pool.py`, line 2,** is this null, for captions over B3-behaviour alone.

## Gate and checks

| Check | Result |
|---|---|
| D62's gate: every committed score and lead, point and both ends | 532 values, largest difference 5.6e-17 |
| The real units through D63's dealing code | within 5.6e-17 on all five pools |
| `real_pool.py`'s line 2 for H28's three pools | printed lines equal character for character; its 600 leads equal here (difference 0) |
| Its 56, 16 and 1 of 200 beside the new 0.299, 0.081 and 0.0027 | each new share lies inside the exact 95% interval of the old count |
| One try of each deal recounted from plain sets, all rows, all pools (tests) | within 1e-12 |
| `recount.py`: plain Python, imports nothing from the repository, own stream, 52 shares | every word equal, furthest share 2.5 standard errors apart |
| `second_read.py`, by the second reader: numpy only, own streams, all 192 shares | every lead within 1e-12, furthest share 2.5 standard errors apart; two words differ, both in the wide deal at 0.049 |

## Guesses against results

- **Right:** all six caption cells; both locked-pool m23 cells (27, 28); B3-infraction above on all five pools; m23 over B3-infraction above on 27 to 29 and 27 to 31; C1 and C3 `about right`.
- **Wrong:** C2 was guessed `about right` in most cells (75%), and 8 of 26 are. m23 and m40 on seeds 30 and 31 had 45% each and are above. The dealt means of m23, m40 and captions over B3-behaviour were
  guessed at +0.01 to +0.04 on every pool. Five of 13 are below +0.01, and two of those are about 0.

## Departures from the protocol

- **Added after the first run,** when its numbers had been seen: the matched deal's own calibration (C1 and C3), its count of cells, and `recount.py`. No value of the first run changed.
- **Corrected by the second reader:** C3 by pool was missing, although the protocol asks for it. The rows alone (section 3) had only the main deal's shares. `second_read.py` and the numbers marked as
  the second reader's are new. No table number, word or value in `results.json` changed.
- **The `--pool` command for other pools had a mistake,** found and fixed after the first run (390ede2c). It admitted units after dropping the routes that `--keep` leaves out. The project's own
  scoring admits them on all scored routes first. On TF++ and UniAD that could have given other units. A new test fails on the old order. The command now also skips drives
  without an outcome and counts the pairs that the matched deal cannot move (1ea87738). It never touched `results.json`: a last run of the final code gave the same file apart from the run time.

## What this cannot show

- **That captions know a failure type rather than its object.** Pairs of one type show the same inserted object. A describer that only names the object follows types too.
- **That one row matches types better than another** (section 3). The locked pair interval is the read for that.
- **That a high share means the lead is made by routes.** A dealt mean is not a clean part of the lead: when units are dealt, both rows change.
- **That pairs can stand in for each other.** Pairs of one type may share more than the type, the road for one. Dealing breaks that too, so a small share ties a lead to something that drives of one type share, and cannot say that it is the failure type itself (code audit r56).
- **Four separate results.** The four fresh pools share drives and the same 100 pairs. Two of them (27 to 29 and 30, 31) make up the third.
- Anything about new routes, a locked word, or the three test pools.

## Proposed in this report, since applied

**Added after this report:** the landing put these into `research/findings.md` and Appendix E of the NeurIPS mock paper in shorter words, with H29's run beside them. The paper leads with the matched shares and
the matched deal's mean leads, which `results.json` has and no table here shows (captions over B3-behaviour: +0.020 on seeds 27 to 31, +0.031 on 27 to 29, +0.019 on 30 and 31). The ledger row for look 29 is
aa5a5dba. Later, code audit r56 corrected "0.2% (0.3%)" on seeds 30 and 31 to 0.3% for both deals (1,000,000 deals), and its wording is in the findings and the paper. Its row, look 30, is 3fd5b16f.

**One line for `research/findings.md`** (Finding 1, after D62):

> Post hoc (D63, protocol 27d75982, measured, `results/h21/d63-dealt-units-null/report.md`): with the failing pairs dealt into random units and both lists kept, captions still lead B3-behaviour by +0.015 to
> +0.030 on average on H28's three pools. The printed lead is reached or passed in 30% of 10,000 deals on seeds 27 to 31 (47% if units also keep their number of failing drives), 8% on 27 to 29 and 0.3% on 30 and 31.
> Each of the two rows alone scores above at least 99% of deals of either kind, so both lists follow failure types or something that drives of one type share. The share does not compare the two, and it is not calibrated: with no link, 0.05 or
> less came up to 20% of the time when units kept their real number of drives.

**Two sentences for the mock paper's appendix** (beside H29's group check):

> With the failing route pairs dealt at random into units of the same number of pairs and both lists unchanged (post hoc, 10,000 deals), captions still lead behaviour by $+0.015$ on average on H28's five seeds, and 30\% of
> deals reach the printed $+0.021$ (47\% if each unit also keeps its number of failing drives). On seeds 30 and 31 0.3\% do and on seeds 27 to 29 8\%; this null describes lists with no link to failure types, so it does not compare how well the two rows follow them.

**Ledger of looks at H28's drives:** one more row for D63, with its recount. The rehearsal check calls itself the 28th, so this would be the 29th.

## Commands

From the repository root. `results/savio/f2d-h27` is a link to a local data folder, which was only read. No file under `~/autoresearch-local/data/results/h29` was opened. From `results/h29/` I used the committed code and
reports, and the route counts in `read.json`. H29's dealt numbers of line 2 were given to me by the main session. The table of the later run was copied from its committed output.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D63=results/h21/d63-dealt-units-null
/opt/miniconda3/bin/python $D63/run.py > $D63/run.log            # gate, then results.json; 145 seconds
/opt/miniconda3/bin/python $D63/run.py --tables                  # every table, from results.json
/opt/miniconda3/bin/python $D63/recount.py > $D63/recount.txt    # 16 seconds
/opt/miniconda3/bin/python $D63/second_read.py > $D63/second-read.txt    # 20 seconds
/opt/miniconda3/bin/python -m pytest -q tests/test_d63_dealt_units_null.py    # 36 tests, 10 seconds
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

`results.json` SHA-256 712dd0d2. The input files' hashes are in it (`inputs_sha256`).

## For whoever holds Chris's group files: the same null on the three test pools

It needs a checkout with this commit, and Python with numpy, scipy and scikit-learn (run here on 3.12). It writes no file and prints totals only: no failure type, group name or route id. In a clean
copy of the committed files, without `results/savio`, five rows on H28's primary pool took about 1 second. It has not been run on Savio or on any test pool. Paths are the ones in `f2d-views-caption/score_simlingo.sh`, `score_tfpp.sh` and `f2d-unpooled/uniad_read.sh`. I could not check that the files are still there. The SimLingo and TF++ ones are
under the `hri-tfpp` clone, the UniAD ones under `hri-dev`.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
RUN="python results/h21/d63-dealt-units-null/run.py"; M=configs/rollout/f2d-test-simlingo.manifest.json
T=/global/scratch/users/christophervu/hri-tfpp/results/savio; S=$T/f2d-dev/simlingo/sprint; H=$T/f2d-heldout/tfpp; C=$T/f2d-views
U=/global/scratch/users/christophervu/hri-dev/results/savio/f2d-views/uniad-test-final-20261122-1744

$RUN --pool $M $T/f2d-test-simlingo/routes.jsonl \
  --row caption=$C/caption-c/axes.json --row B3_behaviour=$S/a3/b3_behaviour.json --row B3_infraction=$S/b3_infraction.json \
  --row m23=$S/batch4/m23.json --row m40=$S/batch4/pools/m40.json                                                               # SimLingo
$RUN --pool $M $T/f2d-test-tfpp/routes.jsonl --keep $C/caption-d/routes.txt \
  --row caption=$C/caption-d/axes.json --row B3_behaviour=$H/b3_behaviour.json --row B3_infraction=$H/b3_infraction.json \
  --row m23=$H/m23.json --row m40=$H/m40.json                                                                                   # TF++
$RUN --pool $U/manifest.json $U/merge/routes.jsonl --keep $U/caption/routes-uniad.txt \
  --row caption=$U/caption/axes.json --row B3_behaviour=$U/rows/b3_behaviour.json --row B3_infraction=$U/rows/b3_infraction.json \
  --row m23=$U/rows/m23.json --row m40=$U/rows/m40.json                                                                         # UniAD
```

**The fewest files:** per pool the routes, the `--keep` list, `caption` and `B3_behaviour`. The other rows can be left out.

**Check before reading a share.** The first line and the first lead must equal `docs/research/comparison-table.md`:

| Pool | Routes, failing | Units | Captions minus B3-behaviour |
|---|---|---:|---:|
| SimLingo | 1185, 357 | 7 | +0.038 |
| TF++ | 1071, 230 | 6 | +0.103 |
| UniAD, final read (the table's older +0.038 is the interim read) | 1198, 837 | 2 | +0.048 |

If a lead differs, stop: do not read the share. One cause is known. The project's `view_score.py` drops repeated groups before it cuts the lists to the kept routes, and the scorer used here drops them after. This can
matter only with `--keep` (TF++ and UniAD).

SimLingo's first line was run here with the files that are local, and it matches (32 failing pairs behind the units). The pooled lead over three models is not covered: pairs are shared between models, and this null deals one pool at a time.

**How to read it, fixed now, before any test pool is read:** use the matched share, because of section 4, and print the main one beside it. If the matched share is above 0.05, the report must say that lists with no link to
failure types give such a lead too often to rule that out. The first line also says how many pairs the matched deal cannot move. If that is more than a third of them, read neither as evidence.

**The matched deal on H29,** for the main session only, since its drives are private. The first line must read 1194 routes, 340 failing, 5 units and 16 failing pairs, and the lead +0.093. The rule above holds here too,
written before the run: the matched share of captions over B3-behaviour decides, 0.05 is the line, and more than a third of unmovable pairs means no evidence either way.
**Done** once, at 05:05 PST on 2026-12-28 ("The run on H29's drives", above). The rule and the command stand as they were:

```bash
D=~/autoresearch-local/data/results/h29
$RUN --pool $D/pool/manifest.json $D/pool/routes.jsonl --row caption=$D/a1/axes.json \
  --row B3_behaviour=$D/pool/b3_behaviour.json --row B3_infraction=$D/pool/b3_infraction.json
```
