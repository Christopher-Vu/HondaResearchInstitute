# D82: the price of a clean "no lead" for captions against a nested list, above 800 failing pairs (report)

Post hoc, made-up pools only. No drive file of any pool, no file of UniAD and nothing under `gaps/sealed/` was opened, no new number below is a
measurement on a real pool, and no locked word changes. Written 2027-01-02. **D79's two programs, unchanged, counted every cell, so each count has a
second reading. Where two numbers stand side by side, the first is from D79's first program (`run.py`) and the second from its second program
(`second.py`).**

The plan is `docs/research/experiments/d82-price-above-800/protocol.md` (bc82c3c8), with one change before any count of a
new size (a6bedbf5: 2,400 pairs were dropped for the budget; bf43a4dc only corrects its time and adds the stop of the second program). After it came the run script and its test (5cfc7733, two small repairs in 5e35299e and a77ec354), and the
counts (869045b3). Every number below is in `results.json` unless it is called D79's.

## Answer

**`no N up to 1,600`, in both programs, with the mark `at the line`.** At no size from 800 to 1,600 failing pairs do 800 of 1,000 tries give a
clean "no lead" for captions against D79's made-up nested list. In D78's set of words the price against
D79's list stays `dearer than two one-cut trees`.
With D78's own made-up list, which has less signal, the price is about 400, and the counts cannot say which list is nearer to the real one (D79).
So the price against behaviour's printed list stays open.

- **One count decides, as in D79:** the clean "no lead" at the same score if the tree names 60% of the pairs. It is the smallest of the six counts
  at every size, in both designs and both programs. The other five are 847 or more.
- **No count reaches 800, and the best is 794.** With six seeds it is 741 and 783 at 800 pairs, 766 and 767 at 1,000, 794 and 776 at 1,200, and
  781 and 791 at 1,600. From 1,200 to 1,600 the first program falls (787 to 775 and 794 to 781) and the second rises (781 to 787 and 776 to 791).
  Added over both programs it hardly moves: 1,568 to 1,562 of 2,000 with one seed, and 1,570 to 1,572 with six.
- **`at the line`:** at 1,600 pairs all four counts lie from 775 to 824. Read as 800 or more, they would give N = 1,600. This is D78's rule for
  the mark, with N in the place of its word. At 1,200 and 1,600 pairs the exact 95% interval of each of the eight counts holds 80%.
- **The break test did not turn it.** Six seeds and 1,600 pairs, counted again with other random numbers: 790 clean of 1,000 (781 before). It is on
  the same side of 800, so the mark `hangs on the random numbers` does not stand.
- **Against one cut, `N = 800` stays** in both programs, near the bar: 800 to 812, which are D79's own counts given back. The counts rise to 849 to 875 at 1,600 pairs.

**So the gap is not closed at any size that was run.** By the rule no size up to 1,600 was enough, and each single count at 1,200 and 1,600 is within
chance of 800. Added over both programs, the one-seed count at 1,600 pairs (1,562 of 2,000) is not: its interval is 76.2% to 79.9%. The six tests whose number of failing pairs is public have 10 to 40 (section 4), so 1,600 is 40 times the largest of them. Whether any larger size
gives a clean answer is not known.

**Words.** Copied from D79. A *pair* is one route with an unseen object and the same route without it. It *fails* if a drive with the object fails.
A *type* is a kind of failure. A *lead* is the captions' score minus the tree's. The *rule* names the captions if the 95% interval of the lead lies
above 0, and the tree if it lies below. The *strength* is the share of pairs whose drives name their type. *Same score* means that both rows have the
same mean score over many pools, so the true lead is 0. *One cut* is a tree cut into ten separate groups. A *nested list* is the same tree cut into
2, 3, 5, 6 and more groups until ten are listed, as in the paper. **A clean answer needs 800 of 1,000 tries in both of these: the whole interval
within 0.03 of 0 at the same score, and above 0 with a true lead of 0.05. N is the smallest number of failing pairs that gives this there and at
every larger size, at strengths of 0, 30% and 60%.** A *design* is one traffic seed or six, with ten types.

## 1. The price

Clean "no lead" at the same score if the tree names 60% of the pairs, of 1,000 tries. Sizes up to 560 are D79's stored counts. 800 pairs were
counted again and came back exactly. N in bold.

| Pairs | 200 or 240 | 320 | 400 | 560 | 800 | 1,000 | 1,200 | 1,600 |
|---|---|---|---|---|---|---|---|---|
| **Nested list, 1 seed** | 537, 541 | 601, 625 | 627, 639 | 675, 703 | 743, 756 | 768, 772 | 787, 781 | 775, 787 |
| **Nested list, 6 seeds** | 533, 496 | 607, 622 | 667, 691 | 708, 714 | 741, 783 | 766, 767 | 794, 776 | 781, 791 |
| One cut, 1 seed | 513, 502 | 618, 601 | 654, 653 | 721, 733 | **805, 810** | 819, 843 | 844, 837 | 865, 849 |
| One cut, 6 seeds | 457, 472 | 617, 627 | 658, 714 | 735, 754 | **800, 812** | 826, 825 | 860, 850 | 867, 875 |

The first column is 240 pairs with one seed and 200 with six, as in D79.

**The exact 95% interval of each deciding count against the nested list,** in percent:

| Pairs | 1 seed | 6 seeds | Both programs, 1 seed (of 2,000) | Both programs, 6 seeds (of 2,000) |
|---|---|---|---|---|
| 800 | 71.5 to 77.0; 72.8 to 78.2 | 71.3 to 76.8; **75.6 to 80.8** | 1,499: 73.0 to 76.8 | 1,524: 74.3 to 78.1 |
| 1,000 | 74.1 to 79.4; 74.5 to 79.8 | 73.8 to 79.2; 74.0 to 79.3 | 1,540: 75.1 to 78.8 | 1,533: 74.7 to 78.5 |
| 1,200 | **76.0 to 81.2; 75.4 to 80.6** | **76.8 to 81.9; 74.9 to 80.1** | **1,568: 76.5 to 80.2** | **1,570: 76.6 to 80.3** |
| 1,600 | **74.8 to 80.1; 76.0 to 81.2** | **75.4 to 80.6; 76.4 to 81.6** | 1,562: 76.2 to 79.9 | **1,572: 76.7 to 80.4** |

Bold intervals hold 80%, the others lie wholly below it. No interval lies wholly above 80%. Against one cut every interval from 1,000 pairs on lies
above 80% but one (1,000 pairs, one seed, first program: 79.4 to 84.2).

- **Each design alone** has no N against the nested list, in either program. Moving the leads to their wanted mean (D78's "moved") gives the same.
- **The break test** (plan, step 5): the rule of the plan names the cell with six seeds and 1,600 pairs, because without an N it takes the largest
  size and the design whose smallest deciding count is highest there (781 against 775). With the first program's streams starting with 82 in place
  of 79, its six counts are 1,000, 891, **790**, 1,000, 999 and 983 (before: 1,000, 879, 781, 1,000, 998 and 984). The interval of the 790 is 76.3%
  to 81.5%.

## 2. Beside the price, without a word

**The spread of the lead does not fall.** At the same score and 60% the spread of the lead from pool to pool is 0.020 to 0.022 against the nested list at
every size from 800 to 1,600, in both programs. In D79 it was near 0.021 from 200 to 800 too. The half width of the interval falls from 0.0089 to 0.0093 at 800
pairs to 0.0063 to 0.0066 at 1,600. So more pairs make the interval shorter, but the made-up leads lie as far from 0 as before, and a clean answer
needs the whole interval within 0.03 of 0. Against one cut the spread is 0.015 to 0.016. This stands beside the price. D82 does not test whether
it is the reason why the count stays below 800.

**The interval holds the true lead less and less often: `does not keep it at N`.** Lowest of the six counts (same score and a lead of 0.05, three
strengths), of 1,000, where 950 are promised and D78's bar is 930:

| Pairs | 800 | 1,000 | 1,200 | 1,600 |
|---|---|---|---|---|
| Nested list, 1 seed | 415, 396 | 363, 368 | 351, 332 | 303, 300 |
| Nested list, 6 seeds | 391, 384 | 320, 314 | 295, 322 | 300, 284 |
| One cut, 1 seed | 420, 413 | 366, 379 | 336, 348 | 318, 303 |
| One cut, 6 seeds | 394, 439 | 374, 397 | 347, 338 | 299, 310 |

D78's word is read at 1,600 pairs for the nested list, because there is no N (lowest 300 and 284), and at N = 800 for the one cut (394 and 413).
In both it is `does not keep it at N`.

**The rule leans to the tree against the nested list.** At the same score and 60% it names the tree more often than the captions at every size, in
both designs and both programs: 215 to 302 captions against 333 to 403 trees of 1,000 (301 against 396 at 1,600 pairs and one seed, first
program). D78's mark `the interval leans` stands in all 16 of these cells. Against one cut it stands in 2 of 16, both in the second program.

**A true lead of 0.05 is found** in 968 to 989 of 1,000 tries at 60% against the nested list, and in 994 to 1,000 at 0 and 30%, at every new size.
Against one cut it is 973 to 989 at 60%.

## 3. The guesses beside the results

Made before any count, in the plan. The guesses named 2,400 pairs, which was dropped before counting.

| Guess | Chance given | Result |
|---|---:|---|
| `N = 2,400` | 30% | not run |
| `N = 1,600` | 20% | no |
| `N = 1,000` or `1,200` | 10% | no |
| `no N up to 2,400` | 25% | not run. There is no N up to 1,600 |
| `the programs differ` | 15% | no: both have no N up to 1,600 |
| The one cut keeps N = 800 in both programs | 75% | yes |
| Lowest coverage below 391 at 2,400 pairs in both programs | 80% | not run. It is 300 and 284 at 1,600 |
| The rule names the tree more often than the captions at the same score and 60% at every new size | 80% | yes, in both programs |
| A lead of 0.05 found in at least 990 of 1,000 at 60% at every new size | 85% | no: 968 to 989 |

## 4. How far this is from the real pools

The real pools have **40, 27 and 33 failing pairs on H28's three pools, 16 on H29's, 32 on SimLingo's test pool and 10 on UniAD's**, with 2 to 7
types. These are the printed totals that D78's plan lists (`docs/research/experiments/d78-captions-against-a-tree/protocol.md`, the table of the six
tests) and that D79's section 3 uses for its six pools. D79's report does not print them itself. TF++'s test pool is not among them, because its number of failing pairs is not public. No drive file was opened for them.

The price pools of D79 and D82 have ten types. At 1,600 failing pairs, where no clean answer was found, a pool is 40 times the largest of these and
160 times UniAD's. All price pools above 100 pairs are made of copied routes (D77's report: Fail2Drive has 100 pairs), so at these sizes nearly every
pair is a copy.

## 5. Checks, departures and cost

**The check at 800 pairs held in both programs before any new size was counted.** Every count of both 800-pair cells equals D79's stored one, and
every other number lies within 0.000000000001 of it: zero differences in each program (`check_at_800` in `results.json`). This includes the eight
counts that D79's report names: 741, 783 and 743, 756 for the nested list, and 800, 812 and 805, 810 for the one cut. The test
`tests/test_d82_price_above_800.py` checks two tries of each 800-pair cell of both programs against the tries of this run, and that D82's reading
gives D79's own N from D79's stored counts alone.

**Departures and open spots**

1. **2,400 pairs were dropped (change 1 of the plan).** The check at 800 pairs used about 1.6 times the process time of the timing sketch, because
   other work ran on the laptop too. At that rate the full grid would have cost about 3.9 hours. As the task asks, the largest size went before it
   was counted. Both programs were stopped after their check and started again with the shorter list of sizes. Two planting parts of 1,000 pairs
   that the first program had written were kept. No count of a new size had been made or read.
2. **The break cell was named before the second program had finished,** to save time: a short script, not kept, called the run script's own
   `break_cell` on the first program's counts and wrote the cell into `results.json`. The plan's rule uses only these counts, and the final `write`
   named the same cell again from all counts.
3. **The first start of the break test failed** because its folder did not exist. It wrote no part. The folder is now made first (a77ec354), and the
   test was started again.
4. **D79's six checks (a to f) were not run again.** The plan asks only for the check at 800 pairs, which runs the whole path of the price in both
   programs and gives back every number.
5. **The plan's rule for the break cell has one open spot** (two designs with the same N). It did not arise, because there is no N.
6. **The plan says how to read `at the line` only at N or at the next smaller size.** There is no N, and the run script reads the mark at the largest
   size that was run, 1,600 pairs.
7. **Two clock times in the plan are some minutes late.** It says that it was written at 08:15 and that the timing sketch ran from 08:05 to 08:12 PST.
   Git dates its commit (bc82c3c8) at 08:07:53.

**Cost.** All on the laptop, 0 SU, no paid call. Process time, measured: timing sketches about 4 minutes; the first starts of both programs, which
were stopped for change 1, about 33 minutes (read from the system a few minutes before they were stopped, and added to at the same rate); the first program after its restart 51 minutes; the second program after its
restart 75 minutes; the break test 15 minutes with its failed start. **About 3.0 hours in all**, the budget of the plan. Wall time from 08:12 to
09:35 PST, four processes.

## 6. What this does not show

- **Anything about a real pool.** The pools, lists and strengths are made up, the strengths come from H28's trees and are borrowed elsewhere (D79),
  and all price pools are made of copied routes.
- **That the made-up nested list is like the real one.** D79 calls it a second made-up version, not a better one. With D78's version N is 400.
- **Whether a size above 1,600 gives a clean answer.** Added over both programs the count hardly moved from 1,200 to 1,600, but 2,000 tries cannot
  see a rise of one or two points. 2,400 pairs were not run.
- **Why the spread of the lead does not fall.** D82 does not take it apart.
- **A price for an interval that keeps its promise.** At 1,600 pairs the lowest of the six coverage counts is 284 to 318 of 1,000, over both
  forms, both designs and both programs.

## 7. What the mock paper could say

The app session decides. D79's report (section 8) proposes for Section 6 and Appendix E.3 "on another, which has the real signal, no number up to 800
was enough". With D82 this can become: "on another, which has the real signal, no number up to 1,600 failing pairs was enough (post hoc, made-up pools;
40 times the largest of our tests whose number of failing pairs is public)." "So the price is not settled" stays.

## 8. Commands

```
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src; D=results/h21/d82-price-above-800; P=$TMPDIR/d82/parts
python $D/run.py first $P 0     # and 1, side by side: 800 pairs, the check, then 1,000, 1,200 and 1,600
python $D/run.py second $P      # two processes: 800 pairs, the check, then the new sizes
python $D/run.py write $P       # results.json; names the cell of the break test
python $D/run.py again $P 0     # and 1: the break test, streams [82, 11 to 14]
python $D/run.py write $P       # results.json with the break test
python $D/run.py read           # the tables from results.json
python -m pytest -q tests/test_d82_price_above_800.py
```

Run on 2027-01-02 on a laptop. The parts were deleted after `results.json` was written.
