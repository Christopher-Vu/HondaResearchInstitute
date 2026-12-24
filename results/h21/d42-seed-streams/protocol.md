# D43: does D42's shared random stream move its miss counts or its case-3 call? (protocol)

**Post hoc, descriptive.** Written 2026-12-23 16:15 PT, after D42's result was known and before any D43 code or number
exists. Standing backlog item 4. This is a robustness check of D42 (`results/h21/paired-gap-double-bootstrap/`,
protocol 201f1bad). It is a rescore of logged routes, not a try: no method is chosen, tuned or ranked and the
`VARIANTS.md` count does not change. **It cannot change any tagged row, the UniAD read, a frozen method or H27's locked
`no_conclusion`.** Dev data only; nothing reads `gaps/sealed/` or any UniAD file. D42's files are not edited.

Before this file, D42's protocol, code, report and stored counts were read. No code was written or run for D43.

## Why

numpy ignores trailing zeros in a seed tuple, so in D42 outer pool j's inner pair counts, `default_rng((20261220, j))`,
and its outer-point floor, `default_rng((20261220, j, 0))`, read the same random numbers. For j = 0 the outer slots,
`default_rng(20261220)`, read them too (`docs/WHAT_BROKE.md`, 2026-12-21). Nobody measured whether this moves a count.

What it can reach, from the code: the outer-point floor enters the outer point only. The basic interval and BCa's z0
use that point; the percentile interval does not. So outside pool j = 0, sharing cannot touch a percentile count.

## The fixed change: every purpose gets its own stream

Fresh base seed, named now: **B = 20261243** (not used anywhere in the repository before; `git grep`). Every stream is
`numpy.random.default_rng` of a tuple with a non-zero tag second and a non-zero last entry, so no tuple is another one
plus trailing zeros:

| Purpose | D42 | D43 |
|---|---|---|
| Outer pools' pair slots, all 200 | `20261220` | `(B, 1)` |
| Inner pair counts of pool j | `(20261220, j)` | `(B, 2, j + 1)` |
| Outer-point floor of pool j | `(20261220, j, 0)` | `(B, 3, j + 1)` |
| Floor of inner draw b = 1..500 of pool j | `(20261220, j, b)` | `(B, 4, j + 1, b)` |
| Jackknife floor keys of pool j | `(20261221, j)` | `(B, 5, j + 1)` |

As in D42, both driving pools (H21b and three-seed H27) use the same streams, because the gap is paired.

**Everything else is D42's**, imported from its `run.py` and D39's: 200 outer pools of 100 pairs drawn with replacement,
500 inner draws, 2,000 floor draws, rows m23, m40 and B3-behaviour, methods percentile, basic and BCa, both ends, raw
ends, the refit arm (primary) and the fixed-axes arm (descriptive), the truth (D42's stored full-pool gaps: m23 −0.6706,
m40 −0.1311, B3-behaviour −0.2961), units, end calls and case rule.

## The fixed rule: "D42's call holds"

Read on the **refit arm**, D42's primary arm. D42's call holds if **both** parts are true:

- **(a) Case:** D43's case number, by D39's unchanged case rule, is 3. In practice: BCa's m23 upper end misses at most
  12 of 200, since 13 gives case 1 and case 2 cannot occur at 200 outer pools.
- **(b) Counts:** each of the 18 D43 miss counts (3 rows, 3 methods, 2 ends), as a share of 200, lies inside D42's
  stored Bonferroni interval (99.44%) for that cell. In whole counts:

| Row | Method | D42 lower | Allowed | D42 upper | Allowed |
|---|---|---:|---|---:|---|
| m23 | percentile | 30 | 18 to 46 | 4 | 1 to 13 |
| m23 | basic | 43 | 29 to 61 | 9 | 3 to 20 |
| m23 | BCa | 36 | 23 to 53 | 12 | 5 to 24 |
| m40 | percentile | 4 | 1 to 13 | 18 | 9 to 32 |
| m40 | basic | 16 | 8 to 29 | 28 | 17 to 44 |
| m40 | BCa | 18 | 9 to 32 | 29 | 17 to 45 |
| B3-behaviour | percentile | 37 | 24 to 54 | 0 | 0 to 5 |
| B3-behaviour | basic | 70 | 52 to 89 | 6 | 2 to 16 |
| B3-behaviour | BCa | 59 | 42 to 78 | 6 | 2 to 16 |

If either part fails, D42's call does not hold, and the report names the part and the cells. The fixed-axes arm gets the
same count check as a description; no rule reads it. The rule will not be changed after the run.

**What the rule can and cannot say, fixed now.** A fresh base seed redraws everything, so D43 differs from D42 by
ordinary Monte Carlo noise as well as by the stream change.

- Part (a) is fragile by itself. D42's 12 is one short of 13. If the true miss rate is 0.06, a clean rerun reaches 13
  or more with probability of about 0.4 (normal approximation by hand: mean 12, SD 3.4). So a failure of (a) alone means
  the case number is not stable under a new seed. It is not evidence that the shared stream caused anything.
- If both parts hold, the call repeats under independent streams. That does not show that the shared stream had no effect.

## Secondary, descriptive: the shared stream isolated

To separate the stream from the noise, each arm also gets a **shared twin** in the same run: same outer pool, refit
axes, inner draws and jackknife, but the outer-point floor is drawn from a fresh copy of the pair-count stream,
`(B, 2, j + 1)`, which is D42's pattern. Only the outer point differs between an arm and its twin. The report gives, per
row, method and end, both counts and the number of outer pools whose miss status differs, and the twin's case number.
The twin does not copy D42's extra overlap at j = 0, which can move any count by at most one. A difference holds both
the effect of sharing and the noise of drawing one floor again, so it is an upper guide to the effect, not an estimate
of it. Percentile counts must be equal in an arm and its twin (a check). No rule reads the twins.

## Gates, checked before any shard

The run stops if one fails.

1. D42's own gate (its gates 1 to 5) passes unchanged on this clone, with its output written to D43's folder.
2. **Same code path.** D43's per-pool function, given D42's seeds and D42's outer pool 7, reproduces D42's stored record
   for that pool in every field within 1e-9.
3. **Streams.** The first four 64-bit draws of every D43 stream (1 + 200 × 503) are pairwise distinct as tuples, and
   D42's old pair is identical.
4. D43's outer slots are 200 sorted rows of 100 integers in 0..99.

Tests (`tests/test_d42_seed_streams.py`): the new streams are pairwise distinct and the old pair identical; D43's
constants match this file; the rule's verdict on both sides of each limit; the twin changes only the outer point.

## Compute and disk

D42's shards took 9,626 process-seconds, about 37 minutes with five processes. **Estimate: about 9,900 process-seconds,
2.8 CPU-hours; 40 to 90 minutes of wall time**, because two other jobs share this laptop. Five processes under `nice`,
one thread each, outer pool j in shard j mod 5. Shards save after every outer pool and can be resumed. Only the full
200 is read; a partial count is not.

Each refit writes a cut cache pair of about 290 MB for a few seconds. To keep disk use under 200 MB, `TMPDIR` for the
run is a 3 GB memory disk, ejected afterwards. Kept files: about 6 MB.

    PYTHONPATH=src nice -n 15 /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src nice -n 15 /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py shard $i 5 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py merge 5

## Outputs

`run.py`, `results.json`, `shards/`, `run.log`, `gate.log`, `report.md`, the test file, one line beside D42's in
`research/findings.md` labelled post hoc and descriptive, a `docs/JOURNAL.md` entry, and a pointer added to the
2026-12-21 `docs/WHAT_BROKE.md` entry. Neither paper folder is edited; the report lists sentences for review round 47.

## Limits, known now

D42's limits carry over: the bootstrap world and not the real sampling process, repeated routes in the refit, 200 outer
pools and 500 inner draws, fixed units, in-sample rows. D43 is one new base seed, so it does not measure how the case
number spreads over seeds.
