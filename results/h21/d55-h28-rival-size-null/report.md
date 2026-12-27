# D55: do H28's rival rows score above their own group sizes? (report)

**Post hoc, descriptive, not a significance test.** Protocol `docs/research/experiments/d55-h28-rival-size-null/protocol.md`
(83e6b9a6) was committed alone, before `run.py` and its test (9411f8fd) and before any D55 number existed. Run 2026-12-26 PT:
12.5 seconds on the laptop. Every number below is **measured** and stored in `results.json` (protocol sha256 `916ff305...`).
**H28 stays `not_shown`** (+0.0208 [-0.0270, 0.0618]). Nothing was refit, chosen or added, and `VARIANTS.md` is unchanged.
Nothing read `gaps/sealed/` or any UniAD file. It is a look at H28's pool: look 20 under code audit r47's count, or the 21st if
D54 is entered in r47's ledger too.

It is not a test because it was designed after the rival rows' and the caption row's scores on P5, and nine post hoc checks, had
been read, and it holds the 963 routes fixed. Its tail shares describe this one pool and are not an error rate for any claim.

## Answer

**In the protocol's fixed words: for both rivals, *the row scores above its own group sizes*.** The guesses were this, at 80%
(B3-behaviour) and 85% (B3-infraction).

1. **Each rival row is far above a null of its own shape.** Each null draw keeps the rival's groups, their order, each group's
   route count on every seed and every overlap between groups on every seed, and gives the groups random failing members from
   the same seed. Over 10,000 draws each:
   - B3-behaviour's null scores **0.0693 [0.0632, 0.0821]** (median and 2.5 to 97.5% quantiles; maximum 0.0965). The real row,
     0.1467, is *above every null draw* (0 of 10,000).
   - B3-infraction's null scores **0.0733 [0.0651, 0.0841]** (maximum 0.1010). The real row, 0.1677, is *above every null draw*
     (0 of 10,000).
2. **The three nulls sit at about the same level.** The caption row's null (D54) has median 0.0727, B3-behaviour's 0.0693 and
   B3-infraction's 0.0733. B1 random (0.0687) is *inside* both rival nulls. So no row's group shape gives it more than a few
   thousandths over another's.
3. **The margins.** Each real row minus its own null's median, rank-averaged: caption +0.0948 (D54), B3-behaviour +0.0774,
   B3-infraction +0.0944.
4. **The margins compared (point only, no interval).**
   - Against B3-behaviour, d = +0.0948 - 0.0774 = **+0.0174**: *the caption row's margin is the larger*. The lead of +0.0208
     splits into this +0.0174 and +0.0034 from the gap between the two null medians.
   - Against B3-infraction, d = +0.0948 - 0.0944 = **+0.0004**: *about the same margin*. The tie of -0.0002 splits into +0.0004
     and -0.0006.
   The band for these words is 0.01. The +0.0174 is less than twice that band, and the locked interval for the lead is 0.0888
   wide. d has no interval, so this word says nothing about route sampling.
5. **Top-10 (secondary).** Both rivals are above every draw of their own null as well: B3-behaviour 0.1906 against 0.0745
   [0.0660, 0.0947], B3-infraction 0.2046 against 0.0783 [0.0672, 0.0988]. The caption row's top-10 margin (+0.2115) is the
   larger against both, by d = +0.0953 and +0.0852. This cuts H28's post hoc top-10 score again (one look, printed many times).

## Gate: passed (measured)

With both rows passed through the relabelling code with no shuffle, every rebuilt group equals its stored group, and all 22
values agree with the committed files to within 5.6e-17 (tolerance 1e-4):

- B3-behaviour's rank-averaged point 0.146698, its top-10 point 0.190636 and its seven per-unit points equal H28's
  `results/h28/read-s27-31.json` (`rows.B3_behaviour`);
- B3-infraction's seven per-unit points equal D49's `results/h21/d49-h28-other-rivals/results.json`
  (`q1_shares.P5.B3_infraction.*.rival_on_unit`), and its row point 0.167667 equals their mean. Its top-10 point, 0.204581,
  equals H28's `rows.B3_infraction.top10`, since D49 stores no top-10;
- D54's `results.json` names protocol 2e25a8c4, and its caption points (0.167498, 0.296703) equal H28's `rows.caption`;
- B1 random, recomputed with D54's `b1_random`, equals `floor` (0.068728) and `order-free-s27-31.json`'s top-10 `floor`
  (0.084753).

`tests/test_d55_h28_rival_size_null.py` reruns the gate. For each rival it also checks one shuffled relabelling. It keeps every
group's route count on every seed, and the count of each seed's routes in each set of groups, so every overlap is kept. It puts
only failing routes in groups, keeps the groups distinct, and moves members. On the caption runs it checks that the class rule
gives D54's own relabelling, stream included. All 4 tests pass, and D54's 3 still pass.

## The rule, and why it extends D54's

Both rival rows have overlapping groups: B3-behaviour's 10 groups hold 769 memberships over the 315 failing routes, with every
route in at least two, and B3-infraction's 9 groups hold 403, with 63 routes in more than one. D54's `relabel` stops on a route in
two groups. So D55 gives each route its *pattern*, the set of groups that hold it, and treats routes with one pattern as a
*class*. B3-behaviour has 7 classes and B3-infraction 20. D55 passes the classes to D54's `relabel`, imported, which shuffles
class labels within seed, and rebuilds each group from its classes. For disjoint groups the classes are the groups, so this is
D54's rule. The generator is `default_rng(55)`, not D54's 54.

## Each null (rank-averaged, primary)

| | B3-behaviour's null | B3-infraction's null | Caption's null (D54) |
|---|---:|---:|---:|
| Median [2.5%, 97.5%] | 0.0693 [0.0632, 0.0821] | 0.0733 [0.0651, 0.0841] | 0.0727 [0.0684, 0.0774] |
| Mean, SD | 0.0702, 0.0050 | 0.0736, 0.0048 | 0.0728, 0.0023 |
| Minimum, maximum | 0.0603, 0.0965 | 0.0601, 0.1010 | 0.0651, 0.0820 |
| Real row | 0.1467 | 0.1677 | 0.1675 |
| Draws at or above the real row | 0 of 10,000 | 0 of 10,000 | 0 of 10,000 |
| B1 random (0.0687): draws at or above it | 5,437 (*inside*) | 8,456 (*inside*) | 9,632 (*inside*) |
| Margin (real minus median) | +0.0774 | +0.0944 | +0.0948 |
| Real over median | 2.12 | 2.29 | 2.30 |

Other quantiles. B3-behaviour: 0.5% 0.0620, 5% 0.0639, 25% 0.0665, 75% 0.0729, 95% 0.0797, 99.5% 0.0872. B3-infraction: 0.5%
0.0632, 5% 0.0662, 25% 0.0702, 75% 0.0767, 95% 0.0820, 99.5% 0.0879. The rival nulls are about twice as wide as the caption's.
The caption row is the median of six runs and each rival is one run, so they are not the same kind of spread.

Top-10 (secondary). B3-behaviour's null is 0.0745 [0.0660, 0.0947], SD 0.0074, maximum 0.1263, and B1 random's 0.0848 has 1,230
draws at or above it. B3-infraction's null is 0.0783 [0.0672, 0.0988], SD 0.0080, maximum 0.1209, with 2,272 draws at or above B1.
The margins are +0.1161 and +0.1263, against the caption's +0.2115.

## The margins compared

| | Caption minus rival | d (difference of margins) | Gap between null medians | Word for d |
|---|---:|---:|---:|---|
| B3-behaviour, rank-averaged | +0.0208 | +0.0174 | +0.0034 | *the caption row's margin is the larger* |
| B3-infraction, rank-averaged | -0.0002 | +0.0004 | -0.0006 | *about the same margin* |
| B3-behaviour, top-10 | +0.1061 | +0.0953 | +0.0107 | *the caption row's margin is the larger* |
| B3-infraction, top-10 | +0.0921 | +0.0852 | +0.0069 | *the caption row's margin is the larger* |

Caption minus rival = d + the gap between null medians, in every row (checked to 1e-12). All are points with no interval.

## Per unit (secondary, rank-averaged)

Each unit's real score minus its null's mean there. The caption column is D54's median-run split. Each rival has one run.

| Unit | Caption (D54) | B3-behaviour | B3-infraction |
|---|---:|---:|---:|
| CustomObstacles | +0.2417 | +0.0232 | +0.2122 |
| PedestriansOnRoad | +0.1295 | +0.1221 | +0.1694 |
| Animals | +0.1138 | +0.1154 | +0.1593 |
| FullyBlocked | +0.0864 | -0.0009 | +0.0023 |
| BadParking | +0.0439 | +0.0623 | +0.0280 |
| PedestrianCrowd | +0.0413 | +0.1329 | +0.0556 |
| RightConstruction | +0.0065 | +0.0806 | +0.0314 |

B3-behaviour's members add little over random members on CustomObstacles (+0.023, though only 5 of 10,000 null draws reach its
score there; code audit r49) and nothing on FullyBlocked (-0.001; 3,298 of 10,000 reach it). Those are the two units without which H28's lead goes (H28 report, D46). The caption row's members add +0.242 and +0.086 there.
B3-infraction's members add +0.212 on CustomObstacles, close to the caption's, which is where D49 found the two rows tie.

## Plain reading against D54

D54 found the caption row far above random members in its own groups, and said that behaviour had been placed only in the
caption's null. D55 places each rival in its own null. Both rivals are also far above random members in their own groups, and
their nulls sit near the caption's (0.069 and 0.073 against 0.073). So the three null medians span 0.0040 (0.0693 to 0.0733),
and comparing margins gives about what comparing raw scores gives. The +0.021 lead over behaviour becomes +0.017 in margins. The tie
with B3-infraction stays a tie (+0.0004). The gaps between the null medians, +0.0034 and -0.0006,
are the part of each that the group shapes account for (points). Per unit, the caption row's margin over behaviour sits on
CustomObstacles and FullyBlocked, where behaviour's members add +0.023 and -0.001 over random members and the caption row's add
+0.242 and +0.086. None of this changes
H28's `not_shown`. The question that stays open is route sampling, which these nulls hold fixed.

## What this cannot show

- The nulls hold the 963 routes fixed. d has no interval, and the +0.0174 against B3-behaviour is not shown to exceed route
  sampling noise (the locked interval for the lead is 0.0888 wide).
- The caption null (six disjoint runs, median over runs) and the rival nulls (one overlapping run each) keep different shapes and
  use different streams. Each margin measures a row against its own shape, not against a common yardstick.
- Keeping the overlaps is a choice. A null that draws each group on its own, with random overlaps, was not run.
- Relabelling within seed breaks any link that the real groups keep between a pair's copies on different seeds. So these nulls,
  like D54's, may be narrower than one that kept it.
- 0 of 10,000 is a count, not a p-value; the resolution is 1 in 10,000.
- One pool of one model (SimLingo, P5). The test pools, the secondary pools and m23 are not covered.

## Proposed lines (not applied)

For `research/findings.md`, item 1, after the D54 line (D54's own proposed line, if it lands first):

> Post hoc and descriptive (D55, protocol 83e6b9a6, measured, `results/h21/d55-h28-rival-size-null/report.md`; not a
> significance test): B3-behaviour and B3-infraction also score far above random members in their own groups (sizes and
> overlaps kept on every seed, 10,000 draws: 0.069 [0.063, 0.082] and 0.073 [0.065, 0.084], no draw reaching 0.147 or 0.168),
> and their nulls sit near the caption row's 0.073, so the caption row's margin over its null exceeds B3-behaviour's by +0.017
> of the +0.021 lead and matches B3-infraction's (+0.0004; points, no interval).

For Appendix E of `docs/mock-paper/neurips/main.tex`, after D54's proposed sentence (it would raise the post hoc count by one: 54
to 55 if D54 is printed first, else 53 to 54):

> Post hoc (D55), behaviour and the infraction log also score far above random members in their own groups ($0.069$ and $0.073$
> over 10{,}000 draws each, against $0.147$ and $0.168$), so the caption row's lead over behaviour is $+0.017$ of $+0.021$ in
> margins over these nulls and its tie with the infraction log stays a tie; the routes are held fixed and these are points.

## Commands

```bash
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q tests/test_d55_h28_rival_size_null.py tests/test_d54_h28_size_null.py
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d55-h28-rival-size-null/run.py | tee results/h21/d55-h28-rival-size-null/run.log
```

The sandbox refused `nice`'s priority change ("setpriority: Operation not permitted"), so both ran at normal priority with two
threads; the run took 12.5 seconds. `run.log` holds the run's printed lines.

## Note on later edits

Code audit r49 (`results/h21/code-audit-20261226-r49.md`) proposed three wording fixes to the plain reading above and a new
findings line. Consistency r17 applied them as r49 wrote them, with one change: r49's "the three null medians lie within 0.004 of
each other" now reads "span 0.0040", because the medians are 0.069266 and 0.073286, 0.00402 apart (`results.json`). No number
changed. Review r62 printed this check in the NeurIPS mock paper's Appendix E with its own wording, and consistency r17 put r49's
findings line in `research/findings.md`, with review r62's wording for the tie ("differs ... by 0.0004").
