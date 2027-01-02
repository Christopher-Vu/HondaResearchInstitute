# D82: the price of a clean "no lead" for captions against a nested list, above 800 failing pairs

**Post hoc plan, made-up pools only.** Written 2027-01-02 at 08:15 PST and committed alone, before any D82 count. It follows D79
(`results/h21/d79-nested-lists-like-the-real-ones/report.md`, section 4; plan `docs/research/experiments/d79-nested-lists-like-the-real-ones/protocol.md`).
It opens D79's two programs, D79's `dials.json`, `results.json` and `second.json`, and the stored totals that those programs already open (D72, D74,
D77, D78). It opens **no drive file of any pool**, no file of UniAD, nothing under `gaps/sealed/`, and no route manifest beyond what D79's programs
read. So it is no look at H28's drives, and no number that comes out of it is a measurement on a real pool. It changes no locked word.

## The question

D79 found no size up to 800 failing pairs at which the rule gives a clean "no lead" for captions against a nested list. The best counts at 800
pairs were 741 and 783 of 1,000 with six traffic seeds, and 743 and 756 with one (first program, second program), where 800 are asked. **Is there a
size above 800 where it does, and if so, which?** If there is none up to the largest size run, D82 says so plainly.

## Words, copied from D79 and not changed

- A *pair* is one route with an unseen object and the same route without it. It *fails* if a drive with the object fails. A *type* is a kind of
  failure. A *lead* is the captions' score minus the tree's. The *rule* names the captions if the 95% interval of the lead lies above 0, and the tree
  if it lies below. The *strength* is the share of pairs whose drives name their type (0, 30% or 60%). *Same score* means that both rows have the same
  mean score over many pools, so the true lead is 0. *One cut* is a tree cut into ten separate groups. A *nested list* is the same tree cut into 2,
  3, 5, 6 and more groups until ten are listed, as in the paper.
- **A clean answer needs 800 of 1,000 tries in both of these: the whole interval within 0.03 of 0 at the same score, and above 0 with a true lead
  of 0.05. N is the smallest number of failing pairs that gives this there and at every larger size, at strengths of 0, 30% and 60%.** So six counts
  decide a size of one design: clean at 0, 30% and 60%, and found at 0, 30% and 60%. N of a form is the smaller of the two designs' own N.
- A *design* is one traffic seed or six, with ten types, as in D79.

## What is known before any count

From D79's stored counts (its `results.json`, section 4 of its report), at the same score and 60%:

| Pairs | 200 or 240 | 320 | 400 | 560 | 800 |
|---|---|---|---|---|---|
| Nested list, clean of 1,000 (1 seed; 6 seeds), first program | 537; 533 | 601; 607 | 627; 667 | 675; 708 | 743; 741 |
| Spread of the lead, nested list (1 seed) | 0.0221 | 0.0207 | 0.0211 | 0.0227 | 0.0208 |
| Half width of the interval, nested list (1 seed) | 0.0169 | 0.0146 | 0.0132 | 0.0110 | 0.0092 |
| Spread of the lead, one cut (1 seed) | 0.0184 | 0.0168 | 0.0171 | 0.0176 | 0.0160 |

The half width falls as the pool grows, but **the spread of the lead from pool to pool does not**: it stays near 0.021 against the nested list and
near 0.016 to 0.018 against one cut from 200 to 800 pairs. A clean answer needs the whole interval within 0.03 of 0. So the clean count can only
rise as far as the share of pools whose lead lies well inside 0.03, and it may stop below 800 at any size. This is arithmetic on stored numbers and
no new count. It is why D82 can end with "no N".

Every price pool above 100 pairs is made of copied routes (D77's and D78's reports: Fail2Drive has 100 pairs). At 1,000 pairs and more, nearly all
pairs are copies.

## The programs and the cells

**D79's two programs count every cell, unchanged.** The new run script under `results/h21/d82-price-above-800/` imports `run.py` and `second.py` of
D79, gives them the sizes below, runs their own parts and reads their own counts. It copies none of their logic. The strengths are those of D79's
`dials.json` (`apart`, `close` and link of each of H28's three trees), read by D79's programs themselves. **Nothing is fitted again.** The captions'
links and the tree's links for a wanted lead come from D79's planting, as in D79.

| | |
|---|---|
| Sizes | **800 (again, to check), 1,000, 1,200, 1,600 and 2,400 failing pairs** |
| Designs | one traffic seed and six seeds, ten types |
| Tries | 1,000 a cell, and 800 planting pools a size, as D79 has above 400 pairs |
| Strengths | 0, 30% and 60%, with the same score, a true lead of 0.05, and the same knowledge (which D79's programs count anyway) |
| Forms | the nested list and the one cut. Both are in every try, so the one cut costs nothing more |
| Random numbers | D79's streams, extended by the size: first program `[79, 11 to 14]` with (seeds, 10, pairs), second program 7979 with (1, seeds, pairs) |

**Sizes below 800 are not counted again.** Their counts are D79's stored ones in both programs. They are needed only to read N for the one cut, and
the check at 800 below shows that the programs and their random numbers are the same as in D79.

## Order of the work, and what is read

1. **The check at 800 pairs.** Both programs count 800 pairs with both designs and D79's random numbers. **Every count of every cell at 800 pairs
   must equal D79's stored one exactly, and every other number must lie within 0.000000000001** (first program: `part_2.price.sizes` of D79's
   `results.json`; second program: `cells["1|800"]` and `cells["6|800"]` of `second.json`). These include the eight that D79's report names: 741,
   783 and 743, 756 for the nested list, 800, 812 and 805, 810 for the one cut. **If one count differs, nothing further runs,** and the report says
   which count and why.
2. **The new sizes,** smallest first, in both programs.
3. **The reading, in this order.** (a) The nested list: the six deciding counts at each new size and design in both programs, then each design's N,
   then N and the word. (b) The same for the one cut. (c) Beside them, without a word: the coverage line, the lean, the detection rate and the rest
   below. (d) The break test (step 5 below).

## The words the report may give

For each form, from each program's N over D79's sizes and D82's together:

| Word | When |
|---|---|
| `N = <size>` | both programs have the same N |
| `no N up to 2,400` | neither program has an N up to the largest size run |
| `the programs differ: N = <a> and <b>` | one program has an N and the other another one or none. As in D79, a word that the two do not share is not given |
| `not reached in budget` | stands beside a size whose counts are not all there when the budget below is spent. N and the word are then read over the sizes that are there, and the largest of them replaces 2,400 in the words |

D78's words for the price (`cheaper than two caption rows`, `between the two forms`, `dearer than two one-cut trees`) stand beside the headline and
do not change: every N above 560 and every missing N is `dearer than two one-cut trees`.

**Marks.**

- `at the line`, as in D78: a deciding count from 775 to 824 at N or at the next smaller size would, read the other way, give another N; or N with
  the leads moved to their wanted mean (D78's "moved") differs from N as the counts are.
- `hangs on the random numbers`: the break test puts the deciding count of its cell on the other side of 800 than the count that it repeats.

**Printed beside, at each new size, with no word of its own:**

- **The interval coverage line** of D79: the six counts of tries whose interval holds the true lead (same score and lead 0.05, three strengths),
  their lowest, and D78's word at N, or at the largest size without N (`keeps its promise at N` if the lowest is 930 or more, else `does not keep it
  at N`). 950 are promised.
- **The lean at the same score and 60%,** against both forms: how often the rule names the captions and how often the tree, of 1,000, and D78's
  mark `the interval leans` (the exact 95% interval of the captions' share of the two counts leaves out one half).
- **The detection rate of a true lead of 0.05**: found in how many of 1,000 tries, at each strength.
- The spread of the lead and the half width of the interval at the same score and 60%.
- **The exact 95% interval of every deciding count,** and which of them lie wholly above or below 800.
- Both programs' counts added together (2,000 tries), as D79 printed them. They give no word.

## The real pools

The report says how many failing pairs the real pools have, from the printed totals that D78's plan lists and that D79's section 3 uses (no drive
file): **40, 27 and 33 on H28's three pools, 16 on H29's, 32 on SimLingo's test pool and 10 on UniAD's,** with 2 to 7 types. So the price is read
against a largest real pool of 40 failing pairs, and the report gives N, or the largest size run, as a multiple of it.

## The break test (step 5)

After the counts are read, **one cell is counted again with other random numbers**: the first program, streams `[82, 11 to 14]` in place of
`[79, 11 to 14]`, 1,000 tries and 800 planting pools. The cell is the one on which the nested list's word turns: the design and size that give N, or
without an N the largest size with the design whose smallest deciding count is highest. Its six counts stand beside the first ones and give no word.
If its deciding count lies on the other side of 800, the mark `hangs on the random numbers` stands beside the word. Then every sentence of the
report is read again against `results.json`.

## Time and budget

**From D79's timings.** D79's sketch measured 0.066 to 0.150 s a try and 0.009 to 0.090 s a planting pool for sizes up to 800 (first program, one
process). At 800 pairs that is about 0.150 x 1,000 + 0.090 x 800 = 222 s a cell. If the cost grows in proportion to the pairs, the four new sizes
cost (1,000 + 1,200 + 1,600 + 2,400) / 800 = 7.75 times that for each design: about 57 minutes for both designs, and 65 with the check at 800. D79
has no sketch of its second program. Its whole run, all parts, took 34 minutes on two processes.

**Timing sketch** (2027-01-02, 08:05 to 08:12 PST, one process, outside the repository, test random numbers that start with 8298 and 8299; it
printed seconds and no count). After one warm-up try:

| Size | First program: s a try, s a planting pool | Second program: s a try, s a planting pool |
|---|---|---|
| 1 seed, 1,000 pairs | 0.164, 0.048 | 0.357, 0.024 |
| 6 seeds, 1,000 pairs | 0.213, 0.142 | 0.391, 0.043 |
| 1 seed, 2,400 pairs | 0.276, 0.126 | 0.783, 0.046 |
| 6 seeds, 2,400 pairs | 0.441, 0.337 | 0.758, 0.082 |

With straight lines between 1,000 and 2,400 and the 800-pair cells from a first sketch, the grid costs about **58 minutes of one process in the first
program and 88 in the second, about 2.4 hours together**, and the break test at most 12 more. That is under the **budget of 3 hours of laptop
CPU**, so the full grid stays and no size is dropped. Two processes run each program, side by side (four in all), with `OMP_NUM_THREADS=1`, 0 SU and
no paid call. If the summed process time reaches 3 hours before the counts are there, the parts that are missing are stopped and their sizes get
`not reached in budget`. The parts are small files in a folder outside the repository, and they are deleted after `results.json` is written.

## Guesses, made before any count

- The word for the nested list: `N = 2,400` 30%, `N = 1,600` 20%, `N = 1,000` or `1,200` 10%, `no N up to 2,400` 25%, `the programs differ` 15%.
- The one cut keeps N = 800 in both programs: 75%.
- The lowest coverage count falls below 391 (D79's lowest at 800) at 2,400 pairs in both programs: 80%.
- Against the nested list, the rule names the tree more often than the captions at the same score and 60% at every new size: 80%.
- A true lead of 0.05 is found in at least 990 of 1,000 tries at 60% at every new size: 85%.

## What D82 cannot show

- **Anything about a real pool.** The pools, lists and strengths are made up, the strengths are fitted to H28 and borrowed elsewhere (D79), and all
  price pools are made of copied routes.
- **That the made-up nested list is like the real one.** D79 calls it a second made-up version, not a better one. D78's version gave N = 400.
- **Why the spread of the lead does not fall.** D82 does not take it apart.
- **A price for an interval that keeps its promise.** The clean answer asks for short intervals near 0 and not for intervals that hold the true
  lead, and at 800 pairs they hold it in 391 to 415 of 1,000 tries against the nested list.
- **Sizes above 2,400.**

## Files and commits

`results/h21/d82-price-above-800/`: `run.py` (the thin run script), `results.json`, `report.md`; and
`tests/test_d82_price_above_800.py`. D79 kept no single tries, so the test checks the 800-pair cells on two tries in this way: with D79's stored
links (first program) and curves (second program), both programs give the first two tries of the run whose 1,000 tries equal D79's counts, which
`results.json` keeps for this. It also checks that D82's reading gives D79's own N from D79's stored counts alone. Commits: this plan alone, then the
script and its test, then the counts, then the report with the lines of `research/research-state.yaml`, `docs/STATUS.md` and `docs/JOURNAL.md`.

## Change 1, 2027-01-02 at 08:24 PST: 2,400 pairs are dropped, before any of their counts

The plan's forecast came from a timing sketch on a laptop that other work also used. The check at 800 pairs then ran in both programs with two
processes each. Its process time, read from the system at 08:24 PST, was about 1.6 times the sketch's: 13.2 minutes for the first program's two
800-pair cells, where the sketch gave 8.3. At that rate the full grid would take about 3.9 hours, over the budget of 3. **So 2,400 pairs are dropped,
as the task asks for this case: the largest size goes, before counting.** Without it the grid costs about 101 minutes by the sketch, and about 2.7
hours at the measured rate, with the break test at most about 13 minutes more.

What had happened by then: the first program's check at 800 pairs had held (every count and every number equal to D79's), and the second program's
was still running. The first program had begun the plantings of 1,000 pairs (two of eight parts written). These parts are kept, since 1,000 stays.
No count of any new size had been made or read. The first program was stopped and started again with the new list of sizes. The second program's check held at 08:29 PST (every count and every number equal to D79's). It was then stopped before it had written any part of a new size, and started again in the same way.

Everything else stays. In the words, "2,400" becomes "1,600" (`no N up to 1,600`). The guesses above are kept as they were made, with 2,400 in them,
and the report reads them so.
