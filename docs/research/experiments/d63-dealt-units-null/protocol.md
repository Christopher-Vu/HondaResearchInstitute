# D63: how large a lead do the same two lists get when the failure types are dealt at random?

**Post hoc and descriptive.** Written 2026-12-28, after every score of these lists was read, and committed alone before any D63 code or number
exists. It chooses and tunes nothing, m23 stays frozen, and no locked word changes: H27 stays `no_conclusion`, H28 stays `not_shown`, H29 stays
`replicates`.

## Words

- A **pair** is one Fail2Drive route with an unseen situation and the same route without it. Its **seeds** are repeat drives with other traffic.
- A **unit** is a failure type that counts. It holds the failing drives with that type's situation. Each pair has one type.
- A **row** is one method's ranked list of groups of failing drives. A **lead** is one row's score minus another's.
- To **deal** is to shuffle the failing pairs like cards and hand them out again to units of the same sizes. Both lists stay as they are.

## Question

How large a lead does each stored comparison get when the failing pairs are dealt again, and is the printed lead larger than that? A lead can have two
sources that this separates: groups that match failure types, and groups that only keep the drives of one route together in a luckier shape.
Dealing removes the first and keeps the second.

## Has an earlier check answered it? No

| Check | What is made random | What is left | Why it is another question |
|---|---|---|---|
| D54 to D60, chance-floor null 1 | the drives inside the groups | group sizes and overlaps | the lists stop following routes too, so no row keeps a route-made lead |
| D20 (`failure-type-null`) | the same, inside one crash type | crash type | the same |
| D22 (`failure-type-null-pairs`) | whole pairs swap places in the groups, if they have equally many failing drives | routes, sizes | closest. H21b only (dev), means and spread per row, and no share for a lead. No fresh pool, no captions |
| `results/h29/rehearsal-check/real_pool.py`, line 2 | the units, as here | both lists | captions over B3-behaviour only, on H28's pools and H29, 200 tries |

## Known before this was written

- **Line 2 of `real_pool.py`, 200 tries a pool.** H28's pools, captions over B3-behaviour (`results/h29/rehearsal-check/h28-pools.txt`):

  | Seeds | Printed lead | Dealt mean | Dealt highest | At or above the printed lead |
  |---|---:|---:|---:|---:|
  | 27 to 31 | +0.0208 | +0.0153 | +0.0391 | 56 of 200 |
  | 27 to 29 | +0.0510 | +0.0296 | +0.0857 | 16 of 200 |
  | 30, 31 | +0.0563 | +0.0179 | +0.0700 | 1 of 200 |

  So the main read of these three cells is roughly known.
- **H29, the same line** (run once by the main session at 04:27 PST on 2026-12-28, totals only, given to me with this job): lead +0.0927; dealt mean
  +0.0380, highest +0.0751, 0 of 200 reach it, and the rule still said `replicates` in 160 of 200. H29 is not a pool of D63 and none of its files is opened.
- **Every printed lead and interval** (D62's tables), and D22's H21b means under its pair null: m23 0.126 and B3-behaviour 0.099, so about +0.027 apart.
- **A tally made today, with no score in it.** On all five pools every pair has exactly one type:

  | Pool | Units | Failing pairs behind the units | Per unit | Failing pairs with a type that is no unit |
  |---|---:|---:|---|---:|
  | H21b | 6 | 32 | 3, 4, 4, 5, 6, 10 | 23 |
  | Seeds 27, 28 | 7 | 37 | 4, 4, 5, 5, 5, 5, 9 | 17 |
  | Seeds 27 to 29 | 5 | 27 | 3, 4, 5, 5, 10 | 29 |
  | Seeds 30, 31 | 5 | 33 | 4, 5, 7, 7, 10 | 25 |
  | Seeds 27 to 31 | 7 | 40 | 2, 3, 4, 5, 8, 8, 10 | 24 |

## Pools, rows, cells

- **Pools:** D62's five, with its files and its loader: H21b (seeds 24 to 26), H27 two-seed (27, 28), H27 three-seed (27 to 29, also H28's), H27b
  (30, 31, also H28's) and H28's primary (27 to 31). **H21b chose m23, so nothing on it is evidence.** The four fresh pools share drives and the same
  100 pairs. They are not four results.
- **Main cells, 26:** m23, m40 and B3-infraction over B3-behaviour on five pools, and captions on three (18). m23 over B3-infraction on five and
  captions on three (8).
- **Score:** the locked rank-averaged one, by import (`score_views.py`), on each pool's locked primary units. Second: top-10.
- **Side read:** the second set of descriptions (`results/h28/round2`), the same six cells.

## The deal

1. **Cards.** The cards are the pairs with at least one failing drive in a primary unit. Shuffle them and give each unit as many pairs as it really has.
2. **A dealt unit** holds every failing drive of its pairs that has the unseen situation, as a real unit does. Its number of pairs is the real one.
   Its number of drives is not, because pairs fail on one to five seeds.
3. **A pair in no unit** (its type was not admitted, or it is Wall) stays in no unit. Its drives stay in the lists.
4. **A pair in two units** does not occur here. The code stops if it meets one.
5. Lists are not touched, so a caption row stays the median of its six runs. The base twins' failures stay in no unit.

10,000 tries a pool, random stream `[63, pool number, deal number]`. All cells of a pool share the same tries.

**Two side deals, 10,000 tries each,** to see whether the word depends on how one deals:

- **Matched:** pairs change places only with pairs that have equally many failing drives. Every unit keeps its number of pairs and of drives.
- **Wide:** the pairs with no unit are shuffled in too. Units keep their number of pairs.

## What is reported

- The printed lead, and **beside** it the mean, 95th percentile and highest of the dealt leads. The dealt mean is not "the part caused by" routes, and it is
  not subtracted: when the units are dealt, both rows change, and each may match types in truth.
- **The share:** (tries with a lead at or above the printed one, plus 1) over (tries plus 1). Ties within 1e-12 count as at or above. The smallest
  possible share is 1 in 10,001.
- Each row alone: its score, its dealt mean and its own share. This shows which of the two lists follows the types.
- **A cell's word:** `above dealt units` if the share is 0.05 or less, else `not above dealt units`.
- **Notes:** `edge` if the exact 95% binomial interval of the tries at or above holds 0.05. `deal` if the matched or the wide deal gives another word.
- **Answer:** "x of 18 leads over B3-behaviour and y of 8 over B3-infraction are above dealt units", with the cells named, and the same without H21b.

**No correction is made for the number of cells.** If no list had any link to types, about 1.3 of the 26 would read `above dealt units`. The cells share
lists, drives and pairs.

## Is the share calibrated?

With no link, a share of 0.05 or less should come in about 5% of tries. Three checks, for both scores:

- **C1, dealing within dealing.** 10,000 fresh main deals each stand in for the truth and get a share from the stored 10,000. This tests the code and the ties.
- **C2, the matched deals stand in for the truth.** They keep each unit's real number of drives and have no link to types. This tests whether the
  main deal errs because its units have other numbers of drives.
- **C3, made-up lists on the real drives and real units.** Both lists follow routes and know no type. Captions: `made_up.py`'s `route_captions`. Rival:
  its `behaviour_groups`, with one random speed per pair (plus noise of 0.5 m/s per drive), and an infraction kind that a drive takes from its pair
  with chance 0.74 and at random otherwise. That gives about 0.70 the same kind within a pair, as on H28. 1,000 list pairs a pool, each with
  999 deals of its own.

**Words:** `about right` if the rate is from 0.04 to 0.06, `too many` above, `too few` below: per cell for C1 and C2, and over the five pools' 5,000 tries for C3,
with each pool shown. If C2 or C3 reads `too many`, the report says so in its first paragraph and no `above dealt units` is called evidence.

## Gate, before any new number is written

1. D62's gate: every committed score and lead of each pool, point and both ends, within 1e-12.
2. The real units, passed through D63's dealing code, give the same scores within 1e-12.
3. `real_pool.py`'s line 2 is run again with its own functions and random stream for H28's three pools. Its printed lines must equal `h28-pools.txt`
   character for character (56, 16 and 1), and D63's scorer must give each of its 600 leads within 1e-12.

If any check fails, the run stops and the report gives the failure only. After the gate, the three known counts are set beside the new shares.

## Guesses

| Cell | `above dealt units`, chance I give it |
|---|---|
| Captions over B3-behaviour: seeds 27 to 31; 27 to 29; 30 and 31 | 2%; 5%; 97% (known at 200 tries) |
| m23 over B3-behaviour: H21b; 27, 28; 27 to 29; 30, 31; 27 to 31 | 50%; 10%; 75%; 45%; 80% |
| m40 over B3-behaviour, same order | 25%; 15%; 10%; 45%; 3% |
| B3-infraction over B3-behaviour, same order | 95%; 95%; 60%; 70%; 60% |
| m23 over B3-infraction, same order | 3%; 2%; 60%; 15%; 70% |
| Captions over B3-infraction: 27 to 31; 27 to 29; 30 and 31 | 3%; 15%; 20% |

Dealt means of m23, m40 and captions over B3-behaviour: above 0 on every pool, +0.01 to +0.04. C1 `about right` in every cell; C2 in most, 75%; C3 65%.

## What this cannot show

- **That captions know a failure type rather than its object.** Pairs of one type show the same inserted object. A describer that only names the object
  follows types too, and dealing breaks both.
- **That one row matches types better than the other.** The share asks how often lists with *no* link to types give such a lead. If both rows match types,
  it is not a test of their difference. The locked pair interval is the read for that, and it stays as printed.
- **That pairs are exchangeable.** Pairs of one type may share more than the type, for example a town. Dealing breaks that too.
- **That a locked word is wrong,** or anything about new routes. The routes are fixed.
- **The three test pools.** Their group files are with Chris. The report will end with the command and files for them.

## Files and cost

`results/h21/d63-dealt-units-null/run.py`, `results.json`, `report.md`, `journal-entry.md`, `tests/test_d63_dealt_units_null.py`. Laptop only, at most two
processes, minutes. No caption text, group name or H29 result by failure type is printed. `results/savio/f2d-h27` is a link to a local folder and is only read.
D63 is one more look at H28's drives after its result.
