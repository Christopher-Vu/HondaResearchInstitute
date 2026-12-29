# D73: does the captions' lead on the three test pools stay when both lists are built by one rule? (the program and its trial; no test pool is read yet)

**No real test pool was read for this report.** The files of the three pools lie in Chris's folders on Savio, and nobody has run the program there. Every count below comes from made-up pools. No sentence of the paper changes because of this report.
Written 2026-12-29 at 05:03 PST. The plan is `docs/research/experiments/d73-list-rule-test-pools/protocol.md` (6893eb3c), committed before any D73 program. It is post hoc for the test pools.

## In brief

- **The program is ready for one command** (section "Command for Chris"). It runs D66 first and then asks D73's question: is the captions' lead over behaviour still above 0 when both lists are built by one rule, in way 1 and in way 2?
- **On H28's drives it gives D72's stored numbers again** to within 0.000000001, for three pools and both sets of descriptions.
- **On made-up pools neither of the plan's two limits was passed, so all its words stay in use.** Lists with equal signals earned `above 0 both ways` in at most 20 of 200 pools at SimLingo's size and 4 of 200 at TF++'s. The limit is 40 of 200.
- **The words say more on TF++ than on SimLingo.** Captions that truly lead by about the printed size still got `above 0 neither way` in 138 and 53 of 200 pools at SimLingo's size, and in 17 and 2 of 200 at TF++'s. So `neither way` on SimLingo would say little.

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **type** is a failure type that counts on a pool. A **pool** is one model's drives. **H28's drives** are the study's own SimLingo drives with new traffic seeds, and D72 asked this question there.
- **Captions** are six runs in which a language model sorted the same descriptions of failing drives into groups. **Behaviour** (B3-behaviour) groups speeds and rule breaks with a tree. The captions' list is **separate** (no drive is in two groups), and behaviour's is **nested** (its groups come from one tree that is cut several times).
- The **score** is the locked one: the best overlap of a type's failing drives with any of the first k groups, averaged over k from 1 to 10 and over types.
- **Way 1** gives behaviour a separate list, and **way 2** gives the captions a nested one. **L0** is the lead before, **L1** the lead that is left, and **C** = L0 - L1.
- L1 **lies above 0** if the lower end of its interval does. The interval comes from 2,000 draws of the pairs with the lists kept as they are.
- A lead is **above dealt units** if 5% or less of tries reach it in which the failing pairs were handed out to the types at random. The word is about D63's matched deal, in which only pairs with equally many failing drives trade places. The **first dealt word** is D66's, about L0. The **three dealt words** are that one and those of both L1.
- A **picked** pool is a made-up pool whose L0 lies above 0. The real pools were picked in the same way, so their rates are the ones to use.

## The trial on made-up pools

`trial.py` draws the pools, and `trial.json` holds the counts. The lists, the scores, the deals and the words come from the functions of `run.py`. The only data file that it opens is the test pools' public route manifest. 12,039 pools were drawn: 3,832 at SimLingo's size, 4,117 at TF++'s and 4,090 at UniAD's. Every line reached 200 picked pools.

**p** is the chance that a drive is named by its type, for captions and for behaviour. Else it is named by its pair with chance **q**, or by a name of its own. **Noise** is how far drives of one name lie apart. World A gives both rows equal signals. In world B the captions really know more. In world C no row knows a type, and the captions keep pairs together better. World D is the same, and both rows know the types equally well.
On TF++ each way has two versions (behaviour's list from the same failures, or as stored), and a way lies above 0 only if both do. The means there are given for both versions.

**False words** are `both ways` in worlds A, C and D, because no row knows the types better than the other there. In world B the false words are `one way only` and `neither way`.

### SimLingo's size

| World | L0 above 0 | Of these: both ways, one way only, neither way | All pools: the same three | Both ways with the first dealt word, with all three | Mean L1 of these: way 1; way 2 | Mean L1 of all: way 1; way 2 | L1 above 0 in all pools: way 1, way 2, joined at random |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, p 0 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 684 | 0, 3, 197 | 0, 3, 681 | 0, 0 | +0.005; +0.005 | -0.001; -0.000 | 0%, 0%, 0% |
| A, p 0.3 and 0.3, q 0.6 and 0.6, noise 0.5 | 200 of 486 | 2, 19, 179 | 2, 20, 464 | 2, 2 | +0.007; +0.008 | +0.001; -0.000 | 2%, 3%, 3% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.5 | 200 of 419 | 6, 51, 143 | 6, 62, 351 | 6, 6 | +0.007; +0.012 | +0.000; +0.000 | 5%, 12%, 5% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.3 | 200 of 463 | 4, 46, 150 | 4, 61, 398 | 4, 4 | +0.006; +0.013 | +0.000; -0.002 | 4%, 11%, 5% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.9 | 200 of 525 | 20, 46, 134 | 20, 52, 453 | 20, 19 | +0.012; +0.013 | -0.000; -0.000 | 7%, 10%, 5% |
| B, p 0.3 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 386 | 1, 15, 184 | 1, 17, 368 | 1, 1 | +0.015; +0.012 | +0.010; +0.007 | 2%, 3%, 1% |
| B, p 0.4 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 233 | 24, 38, 138 | 24, 40, 169 | 24, 24 | +0.024; +0.018 | +0.022; +0.016 | 17%, 21%, 16% |
| B, p 0.5 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 205 | 90, 57, 53 | 90, 57, 58 | 90, 90 | +0.038; +0.031 | +0.038; +0.030 | 56%, 60%, 49% |
| C, p 0 and 0, q 0.9 and 0.3, noise 0.5 | 200 of 200 | 184, 14, 2 | 184, 14, 2 | 12, 5 | +0.028; +0.018 | +0.028; +0.018 | 98%, 93%, 92% |
| D, p 0.3 and 0.3, q 0.9 and 0.3, noise 0.5 | 200 of 231 | 39, 63, 98 | 39, 67, 125 | 21, 7 | +0.012; +0.007 | +0.011; +0.005 | 40%, 23%, 25% |

### TF++'s size

| World | L0 above 0 | Of these: both ways, one way only, neither way | All pools: the same three | Both ways with the first dealt word, with all three | Mean L1 of these: way 1; way 2 | Mean L1 of all: way 1; way 2 | L1 above 0 in all pools: way 1, way 2, joined at random |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, p 0 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 738 | 1, 0, 199 | 1, 0, 737 | 1, 0 | +0.005 and +0.007; +0.004 and +0.007 | -0.001 and -0.001; -0.001 and -0.000 | 0%, 0%, 0% |
| A, p 0.3 and 0.3, q 0.6 and 0.6, noise 0.5 | 200 of 579 | 0, 2, 198 | 0, 2, 577 | 0, 0 | +0.007 and +0.009; +0.005 and +0.009 | -0.001 and -0.000; -0.000 and -0.001 | 0%, 0%, 1% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.5 | 200 of 498 | 2, 32, 166 | 2, 37, 459 | 2, 2 | +0.010 and +0.013; +0.013 and +0.017 | -0.000 and +0.001; -0.002 and -0.002 | 1%, 7%, 3% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.3 | 200 of 531 | 4, 21, 175 | 4, 29, 498 | 4, 4 | +0.014 and +0.015; +0.012 and +0.016 | +0.001 and +0.001; -0.003 and -0.003 | 2%, 5%, 2% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.9 | 200 of 502 | 3, 12, 185 | 3, 12, 487 | 3, 3 | +0.012 and +0.014; +0.011 and +0.015 | +0.001 and +0.001; +0.000 and +0.000 | 1%, 3%, 0% |
| B, p 0.3 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 403 | 1, 4, 195 | 1, 4, 398 | 1, 1 | +0.017 and +0.017; +0.012 and +0.014 | +0.011 and +0.010; +0.007 and +0.008 | 0%, 1%, 1% |
| B, p 0.7 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 200 | 155, 28, 17 | 155, 28, 17 | 155, 155 | +0.074 and +0.075; +0.057 and +0.058 | +0.074 and +0.075; +0.057 and +0.058 | 88%, 82%, 72% |
| B, p 0.8 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 200 | 190, 8, 2 | 190, 8, 2 | 190, 190 | +0.098 and +0.098; +0.075 and +0.076 | +0.098 and +0.098; +0.075 and +0.076 | 98%, 96%, 93% |
| C, p 0 and 0, q 0.9 and 0.3, noise 0.5 | 200 of 200 | 90, 61, 49 | 90, 61, 49 | 6, 2 | +0.026 and +0.027; +0.017 and +0.017 | +0.026 and +0.027; +0.017 and +0.017 | 68%, 52%, 47% |
| D, p 0.3 and 0.3, q 0.9 and 0.3, noise 0.5 | 200 of 266 | 7, 28, 165 | 7, 30, 229 | 6, 5 | +0.013 and +0.014; +0.008 and +0.009 | +0.010 and +0.011; +0.005 and +0.005 | 11%, 5%, 4% |

### UniAD's size

| World | L0 above 0 | Of these: both ways, one way only, neither way | All pools: the same three | Both ways with the first dealt word, with all three | Mean L1 of these: way 1; way 2 | Mean L1 of all: way 1; way 2 | L1 above 0 in all pools: way 1, way 2, joined at random |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, p 0 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 851 | 0, 5, 195 | 0, 6, 845 | 0, 0 | +0.005; +0.005 | -0.000; -0.000 | 0%, 0%, 0% |
| A, p 0.3 and 0.3, q 0.6 and 0.6, noise 0.5 | 200 of 550 | 0, 8, 192 | 0, 9, 541 | 0, 0 | +0.006; +0.006 | -0.000; -0.000 | 1%, 1%, 1% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.5 | 200 of 383 | 7, 34, 159 | 7, 40, 336 | 1, 0 | +0.007; +0.009 | +0.000; +0.001 | 4%, 10%, 9% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.3 | 200 of 372 | 1, 35, 164 | 1, 41, 330 | 0, 0 | +0.004; +0.008 | -0.001; -0.000 | 2%, 10%, 7% |
| A, p 0.6 and 0.6, q 0.6 and 0.6, noise 0.9 | 200 of 503 | 12, 31, 157 | 12, 35, 456 | 0, 0 | +0.009; +0.008 | -0.001; -0.001 | 5%, 7%, 5% |
| B, p 0.3 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 525 | 2, 13, 185 | 2, 13, 510 | 0, 0 | +0.011; +0.008 | +0.006; +0.003 | 2%, 2%, 2% |
| B, p 0.7 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 208 | 80, 65, 55 | 80, 66, 62 | 13, 10 | +0.038; +0.023 | +0.038; +0.022 | 62%, 46%, 39% |
| B, p 0.8 and 0, q 0.6 and 0.6, noise 0.5 | 200 of 201 | 113, 58, 29 | 113, 58, 30 | 11, 9 | +0.046; +0.029 | +0.046; +0.029 | 79%, 63%, 52% |
| C, p 0 and 0, q 0.9 and 0.3, noise 0.5 | 200 of 209 | 56, 73, 71 | 56, 73, 80 | 0, 0 | +0.013; +0.008 | +0.013; +0.007 | 53%, 36%, 29% |
| D, p 0.3 and 0.3, q 0.9 and 0.3, noise 0.5 | 200 of 288 | 11, 51, 138 | 11, 53, 224 | 0, 0 | +0.008; +0.006 | +0.005; +0.002 | 16%, 10%, 11% |

The words of UniAD's size are the ones that its pools would get without the limit of four types. The program gives UniAD `cannot tell` in every case.

### The two limits of the plan

| Limit | Highest count | Passed? |
|---|---|---|
| World A: `both ways` in more than 20% of the picked pools at SimLingo's or TF++'s size takes the word away there | 20 of 200 at SimLingo's size (noise 0.9; 95% interval of this rate 6% to 15%), 4 of 200 at TF++'s | No |
| Worlds C and D: `both ways` with the three dealt words in more than 20% of the picked pools takes away support | 7 of 200 at SimLingo's size (world D), 5 of 200 at TF++'s (world D), 0 of 200 at UniAD's | No |

So the program holds no word back, and a test fails if the stored counts ever pass a limit. The limits were not blind: the plan's second reader had tried about 13,000 such pools before.

### The two rates beside each word

The plan asks that every word of a real pool stands beside these two rates: how often made-up lists with equal signals earn it (the highest of the five lines of world A), and how often captions that truly lead by about the printed size earn it (the last two lines of world B). Both are over the picked pools.
The printed leads lie between the mean L0 of those two lines: +0.038 between +0.031 and +0.048 on SimLingo, and +0.103 between +0.087 and +0.110 on TF++.

| Word | SimLingo: equal signals, highest of five lines | SimLingo: a true lead, two lines | TF++: equal signals, highest of five lines | TF++: a true lead, two lines |
|---|---:|---:|---:|---:|
| `above 0 both ways` | 10% | 12% and 45% | 2% | 78% and 95% |
| `above 0 neither way` | 98% | 69% and 26% | 100% | 8% and 1% |
| `above 0 one way only`, way 1 | 8% | 7% and 12% | 2% | 10% and 2% |
| `above 0 one way only`, way 2 | 20% | 12% and 16% | 14% | 4% and 2% |
| Size word of way 1: `most of the lead goes` | 78% | 14% and 2% | 41% | 0% and 0% |
| Size word of way 1: `most of the lead goes, and a lead is left` | 0% | 0% and 0% | 0% | 0% and 0% |
| Size word of way 1: `most of the lead stays` | 18% | 19% and 57% | 4% | 88% and 98% |
| Size word of way 1: `cannot tell` | 41% | 68% and 40% | 82% | 12% and 2% |
| Size word of way 2: `most of the lead goes` | 83% | 52% and 24% | 48% | 6% and 1% |
| Size word of way 2: `most of the lead goes, and a lead is left` | 6% | 1% and 4% | 1% | 6% and 12% |
| Size word of way 2: `most of the lead stays` | 22% | 23% and 58% | 13% | 70% and 82% |
| Size word of way 2: `cannot tell` | 18% | 24% and 15% | 61% | 17% and 4% |

### What the counts say

- **A lead that only the list rules make is common.** With equal signals L0 lay above 0 in 27% to 48% of the pools at the sizes of SimLingo and TF++. Over all pools of world A the mean L1 lay within 0.0035 of 0 in both ways, as it should.
- **`above 0 both ways` alone is no sign that captions know the types.** In world C no row knows a type, and captions that keep pairs together better still earned it in 184 of 200 pools at SimLingo's size and in 90 of 200 at TF++'s. With the three dealt words 5 and 2 were left. In world B the dealt words took no pool away at these two sizes.
- **Way 2 is a bit too generous with equal signals.** At SimLingo's size its L1 lay above 0 in 10% to 12% of all pools with p = 0.6, and way 1's in 4% to 7%. A fair interval gives about 2.5%. Why was not checked.
- **Way 2 does not show that the captions' words join the right groups.** Groups joined at random gave an L1 above 0 nearly as often: in 92% beside 93% of the pools of world C and in 49% beside 60% of the last line of world B, at SimLingo's size.
- **`most of the lead goes` comes easily.** At SimLingo's size it came in up to 83% of the picked pools with equal signals, and in way 2 also in 52% and 24% with a true lead.
- **If behaviour's features are missing,** the program reads way 1 with six groups and believes only a "no". Where the six groups said no, the main rule said yes in 0% to 6% of the picked pools of worlds A and B with 40 such pools or more, and in 16 of 61 in world D, all at SimLingo's size. The plan's highest count was 24 of 167 (14%), so this can go wrong more often than the plan says.

**Guess 7 of the plan** was that world A gives `both ways` in fewer than 5% of the picked pools at SimLingo's size. It held in four of the five lines (0%, 1%, 3% and 2%), and not in the one with the most noise (10%). The other six guesses need the real pools.

## Checks on the program

| Check | Result |
|---|---|
| D72's stored numbers on H28's pools of seeds 27 to 31, 27 to 29 and 30 and 31, with both sets of descriptions | All come out again to within 0.000000001: L0, L1 and C of both ways on both scores, way 1 without groups of one drive, with the opposite order of equally large groups and with six groups, the random joins, and the four chance levels with pairs kept. The test prints names only, and this is no new look at H28's drives |
| Answers worked out by hand | Sixteen made-up drives with eight types. One signal in both rows scores 0.65 in a separate and 0.4625 in a nested list, so L0 is 0.1875 and L1 is 0 in both ways. A second pool has captions that know more, and a third has failures that the captions did not see |
| D66's part of the output | The same as D66's own output, character for character, on five made-up pools |
| The deals | The random stream of the plan, and the same mean dealt lead, the same dealt word and the same "can it be read" as D66's own reader on one made-up pool |
| Private names | Marked routes, pairs, types, group names and description words never appear in the output |
| A missing, broken or wrong file | It is named with the number of the check. The other way of that pool and the other pools are read all the same. Thirteen kinds were tried |
| Broken on purpose | Twelve changes to the program, one at a time. The first version of the test missed three of them. It was repaired and now fails on all twelve |
| A copy of the repository without private data | The program loads there and names the first missing file of each pool. The test passes there, and the six comparisons with D72 are skipped |

The study's own scripts (`b3_behaviour.py`, `to_axes.py`, `view_score.py`) write the lists and the table line of the made-up pools in the test, so the test also shows that the program reads their formats.
`python -m pytest -q tests/test_d73_list_rule_test_pools.py tests/test_d66_test_pool_checks.py tests/test_d72_one_grouping_rule.py tests/test_d72_second.py` passes, and so do `scripts/check_sealed_imports.py` and `scripts/check_configs.py`.

## Where the program reads the plan in its own way

1. **Six lines of the trial were counted twice at first.** Two calls ran at the same time and wrote into the same files, so some pools stood there twice. I saw it because a line held more than 200 picked pools, and I had read no word count by then. The files of those lines, and of two unfinished ones beside them, were thrown away and counted again. Each pool now carries its number, and the program stops if the numbers do not run without a gap. In the files that stayed, 95 pools were computed again and all came out the same.
2. **UniAD gets no size word either.** The plan says that UniAD "gets no word", so its size words read `cannot tell`, and its clauses are left out.
3. **Check 1 has a second half.** D73 opens each pool again, and its L0 must be D66's lead with the same interval. If not, the pool stops.
4. **If the features do not give behaviour's list and the pool has two versions,** version a cannot be made. So way 1 is not read, unless version b with six groups is not above 0, and way 2 is not read, unless its version b is not above 0.
5. **The joined groups need about seven caption groups or more.** With fewer, the recipe's later cuts would split a caption group. Check 4 then says that the list is not right, and nothing is repaired. The real runs have nine or ten.
6. **Near the line only L1's answer comes from the 11 streams.** C's interval in the size word stays seed 0's.
7. **In the trial each caption run is joined at random once,** and that list is counted by its interval. In the program there are 300 random joins and only their middle and highest point, as in the plan.
8. **The stream of a made-up pool** is `[73, size, line, pool]` with sizes 0 (SimLingo), 1 (TF++) and 2 (UniAD) and lines 0 to 9 in the order of the tables.

## Earlier reads of the three leads

D73 comes after these committed reads. I found them by searching the repository's history for the three printed intervals and for work on the test pools, so the list can miss one.

| Read | Commit |
|---|---|
| SimLingo's lead, first printed | 452adb9c (2026-11-19) |
| TF++'s lead, first printed | 94c78fc7 (2026-11-22) |
| UniAD's final lead, first printed, and two later checks of that table | 5786614c (2026-11-25), a4360192 and d7239658 (2026-11-28) |
| What scores groups of random drives reach on these pools (post hoc) | 2436a7c1 and 3fee5f8f (2026-11-29), f4685f02 (2026-11-30), in `results/h21/chance-floor/` |

D66 has a plan and a program for the same leads. I found no committed output of it.

## Command for Chris

**Updated 2026-12-29, 07:10 PST, before anybody was asked to run it.** The command below stays the same. It now also runs D75 (captions against the infraction log), and D66's check 2 has 1,000 tries. It takes about 3 to 5 minutes on a laptop, not the 24 to 39 seconds measured below. What Chris must be told stands in `results/h21/d75-log-rival-test-pools/report.md`.

From the root of any clone of this repository that has `results/h21/d73-list-rule-test-pools/run.py`, with Python 3.10 or later, numpy, scipy, scikit-learn and PyYAML, and no graphics card:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d73-list-rule-test-pools/run.py $S/hri-tfpp $S/hri-dev
```

As a job, in D66's form (not tried for D66 or for D73):

```bash
CMD='python results/h21/d73-list-rule-test-pools/run.py /global/scratch/users/christophervu/hri-tfpp /global/scratch/users/christophervu/hri-dev' \
  POLICY_VENV_LOCAL_TAR=/global/scratch/users/imhaohao/policy-venv.tar \
  bash scripts/submit.sh cpu_node --export=ALL --time=0-00:30:00 docs/research/experiments/f2d-dev-simlingo/cpu.sbatch
```

- **It replaces D66's command.** D66's text comes first, the same as from D66's own command. If D73's part fails, D66's text is already on the screen.
- **One difference to know before running it:** D66 never opens the descriptions, and D73's part does. It prints nothing of them. If that is not wanted, D66's own command still stands.
- **It writes no file** and prints totals only: no route, no description, no group name, no type and no number for one type. The output becomes public only if Chris agrees.
- **Time:** D66's part takes about 20 seconds for the three pools on a laptop (D66's estimate). D73's part took 2.2, 1.6 and 0.1 seconds on made-up pools of the sizes of SimLingo, TF++ and UniAD, without the reading of files. Neither has run on Savio.

## What is not known

- Whether the files of the plan still lie in Chris's folders, and whether they pass the checks. The program has never opened them.
- How well made-up points stand for real descriptions and real speeds. The rates hold for these made-up worlds only.
- Whether the program runs with Python 3.10 on Savio. It compiles with 3.10 here, and it ran with a later version.
- Nobody but the author had read the program and this report when it was written. The next section is the second reader's.

## The second reader's check (2026-12-29, 05:46 PST)

I checked the program without trusting it. **I found no fault in `run.py`, and I changed nothing in it.** I found one fault in the trial and repaired it. No test pool was read, and nothing has run on Savio.

**One fault in the trial: UniAD's size had no dealt words.** `trial.py` gave each L1 a dealt word only if a pool has at least four types. So "0 of 200 at UniAD's" in the table of the two limits was 0 by construction, whatever the lists held. The ten lines of UniAD's size were counted again with the same pools, now with dealt words and with the 11 streams (0a53821e, f3e5010c). The limit is still not passed: worlds C and D give 0 of 200 each. In the last two lines of world B the count is now 10 and 9 and not 0 and 0. The other counts of that size moved by at most 6 pools, because of the streams. The tables above hold the new counts. The real program gives UniAD `cannot tell`, before and after. I also counted one whole line again at each of the other two sizes (SimLingo's world C, and TF++'s world B with p of 0.7), and every number came out the same.

| Check | Result |
|---|---|
| A second program, `second.py`, written from the plan before I opened `run.py` (be4767f8) | It shares no code with `run.py`. On H28's three pools with both sets of descriptions it gives D72's stored L0, L1 and C on both scores to within 0.0000000000000001, and the same size words |
| Both programs on three made-up copies of Chris's folders | The same scores, L0, L1, C and words, apart from ties in way 2 (below). Chance levels from two independent sets of deals lie within 0.0003 |
| Both programs on 503 pools from the trial's worlds (160, 183 and 160 at the sizes of SimLingo, TF++ and UniAD) | Every joint word and size word is equal, and so is every number apart from ties. 92 answers lay within 0.003 of 0, and the counts of the 11 streams are equal too, ties again left out |
| Ties in way 2 | My nested lists put equally large groups in another order in some pools, and in three runs another one of two equally large groups took the tenth place. This moved the numbers of 28 readings of way 2 in the 503 pools (one reading is one version in one pool). The plan names D72's function, and `run.py` uses it. On the made-up folders this moved a number by at most 0.0007, and no word changed |
| The one command in a fresh clone without the private folders | With no files, and with made-up files, every pool stops at D66's gate, as it should. With only the three table lines put to the made-up folders' own, all is printed, and no file is written |
| 544 broken files, one at a time: missing, empty, cut, other text, a folder in its place, not readable, fields taken away, doubled, swapped or replaced, drives in another order or with other names | No crash, and no warning or error text from Python. No route, description word, group name or type in any output. I searched for marks in every private field, for the shapes of the ids and for the names of all types. These runs used 99 deals to save time |
| A changed file that no check can see | A description whose own text is another one still belongs to its drive, so it moves way 2 without a message. Group names are read only to order equally large groups |
| Time | 24 to 39 seconds for the whole command on a busy laptop with two threads. D66's part took 31 and 33 seconds in two of these runs, and D73's 5. The command used 0.65 GB of memory. Opening a feature file of 0.75 GB took less than a second, because the activations in it are not read |
| Python 3.10 | All 29 files that the command loads compile with it. It needs numpy, scipy, scikit-learn and PyYAML only. It ran here with 3.12 and not with 3.10 |
| The tables of this report | Every row comes out of `trial.json` again |

**Not checked by a second program:** way 1 without single drives, the opposite order, the six groups and the random joins. For these there is the author's comparison with D72's stored numbers. None of them gives a word, except that the six groups can give a "no" if behaviour's features are missing.

**One thing to look at if D66's gate stops a pool.** D66 admits a type by whole numbers, and `units_rule.py`, the older script for this rule, uses decimals. If a type fails exactly 1.5 times as often as its twins, the older script can leave it out and D66 takes it in. One type of a made-up pool did this (9 of 30 against 6 of 30), and the gate then stopped that pool because it had one type more. On SimLingo no type lies on that line (`results/h21/rescore-final/report.md`). For TF++ and UniAD I found no public count that tells. The gate's message would show it as one type too many.
