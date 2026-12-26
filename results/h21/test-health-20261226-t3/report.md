# Repository health T3: main still passes, and D49 to D53 reproduce

At `main` (7cd3d34d) the full suite has 3 failures in the laptop sandbox and none outside it. They are the same three
sandbox failures that T2 (`results/h21/test-health-20261224-t2/report.md`) named: two tests cannot open a port and one cannot
write the script's `/tmp` stage. No test fails because of a code change. The 29 test files in `results/h21/*/` (198 tests),
which `pytest.ini` does not collect, all pass when run one file per process.

Interpreter: `/opt/miniconda3/bin/python`, Python 3.12.1, pytest 9.1.1, numpy 2.4.6, scipy 1.18.0, scikit-learn 1.9.0,
torch 2.13.0. Machine: macOS (Darwin 25.5.0, arm64), `/bin/bash` 3.2.57. Since T2's commit (16ef150a, 2026-12-24 15:48 PT)
main has 191 commits, 37 of them merges. None of them changes `src/`, `adapters/` or `scripts/`; they add six test files
to `tests/`, change one (the H29 test), and add six H29 rollout configs. Other workers shared the laptop, so the times are
rough. `nice` was refused by the sandbox (`nice: setpriority: Operation not permitted`), so every run here went at normal
priority.

## 1. Full suite (measured)

| Run | Commit | Passed | Failed | Errors | Skipped | Expected failures | Seconds |
|---|---|---|---|---|---|---|---|
| T2, in the sandbox | 16ef150a | 1463 | 3 | 0 | 51 | 1 | 196.97 |
| T3, in the sandbox | 7cd3d34d | 1488 | 3 | 0 | 51 | 1 | 208.90 |
| The 3 failures alone, outside the sandbox | 7cd3d34d | 3 | 0 | 0 | 0 | 0 | 0.06 |

Passed rose by 25. The six new files give 24: `tests/test_code_audit_r40.py` (10), `test_d50_h28_pair_influence.py` (4),
`test_d51_h28_pair_collapsed.py` (2), `test_d52_h28_seed_count.py` (2), `test_d53_h28_run_count.py` (3) and
`test_d54_h28_size_null.py` (3). The 25th is most likely in `tests/test_h29_fresh_tfpp_captions.py`, which fddd4684 changed
and which now collects 39 tests. This is inferred, not measured: the old version of that file does not collect against
today's code, so its old count was not taken. 1543 tests are collected (1488 + 3 + 51 + 1).

The 51 skips are the same 51 as in T2. 43 need the pinned routes file (35), the Bench2Drive source (3) or checkout (1),
the evaluator (2), the long routes (1) or the `carla` package (1). The other 8 are start-lock tests that need bash 4.1 and
`flock`. The expected failure is still `tests/test_final_read_rules.py::test_units_rule_admits_exactly_one_and_a_half_times`,
a recorded rounding fault in a read rule.

### Failures

No commit since T2 touches `tests/test_savio_runtime.py`, `adapters/simlingo/run_savio.py` or `scripts/route_sample.sbatch`
(`git log 16ef150a..HEAD` on the three files is empty).

| Test id | Cause | Proof | Known or real |
|---|---|---|---|
| `tests/test_savio_runtime.py::test_occupied_port_moves_the_whole_carla_block` | The sandbox refuses every `bind`. `hold_port_below` (`tests/test_savio_runtime.py:13-23`) tries ports 30001 to 58999 and raises `no free port to hold`. | Passes outside the sandbox. | Known (sandbox) |
| `tests/test_savio_runtime.py::test_two_slots_of_one_job_get_disjoint_ports` | Same: `job_ports` calls `free_port_block` (`adapters/simlingo/run_savio.py:53-58`), which finds no port it may bind and raises `No free port block for CARLA on this node`. | Passes outside the sandbox. | Known (sandbox) |
| `tests/test_savio_runtime.py::test_route_sample_refuses_a_tar_without_the_server_at_its_top_level` | `scripts/route_sample.sbatch:36` runs `mktemp -d "/tmp/route-local-$SLURM_JOB_ID.XXXXXX"`. The stderr is `mktemp: mkdtemp failed on /tmp/route-local-pytest-97139.1mu6wJ: Operation not permitted`, so the script exits 1 before it checks the tar. The test (`tests/test_savio_runtime.py:351-354`) expects 2. | Passes outside the sandbox. No `/tmp/route-local-*` was there before or left after. | Known (sandbox) |

`tests/test_slow_watchdog.py` passed in full. No real regression was found, so no code was changed.

### Tests the suite never runs

`pytest.ini` still says `testpaths = tests`, so these 29 tracked files are outside the full suite. Seven are new since T2:
the recount tests of code audits r41 to r46 and D49's `test_run.py`. Each file was run in its own process (measured):

| File | Passed |
|---|---|
| `results/h21/best-of-n-null/test_run.py` | 12 |
| `results/h21/code-audit-20261224-r38/test_score_r38.py` | 2 |
| `results/h21/code-audit-20261224-r41/test_recount_r41.py` (new) | 6 |
| `results/h21/code-audit-20261224-r42/test_recount_r42.py` (new) | 7 |
| `results/h21/code-audit-20261225-r43/test_recount_r43.py` (new) | 5 |
| `results/h21/code-audit-20261225-r44/test_recount_r44.py` (new) | 5 |
| `results/h21/code-audit-20261225-r45/test_recount_r45.py` (new) | 6 |
| `results/h21/code-audit-20261226-r46/test_recount_r46.py` (new) | 6 |
| `results/h21/d46-h28-seeds-units/test_run.py` | 5 |
| `results/h21/d47-customobstacles-share/test_run.py` | 7 |
| `results/h21/d49-h28-other-rivals/test_run.py` (new) | 7 |
| `results/h21/failure-type-null-pairs/test_run.py` | 7 |
| `results/h21/failure-type-null/test_run.py` | 4 |
| `results/h21/h27-m15-vs-m23-ci/test_run.py` | 3 |
| `results/h21/h27-m15-vs-m23-refit/test_run.py` | 3 |
| `results/h21/h27-m15-vs-m23/test_run.py` | 2 |
| `results/h21/h27-pool-size/test_run.py` | 8 |
| `results/h21/h27-seed-pairs/test_run.py` | 13 |
| `results/h21/h27-selection-inflation/test_run.py` | 4 |
| `results/h21/h27-window-topk/test_run.py` | 6 |
| `results/h21/metric-admission-sensitivity/test_run.py` | 10 |
| `results/h21/pair-collapsed-rescore/test_run.py` | 7 |
| `results/h21/pair-influence-refit/test_run.py` | 18 |
| `results/h21/pair-influence/test_run.py` | 11 |
| `results/h21/pool-size-img/test_run.py` | 3 |
| `results/h21/resample-key/test_run.py` | 12 |
| `results/h21/seed-repeat-inflation/test_run.py` | 9 |
| `results/h21/small-axis-displacement/test_run.py` | 7 |
| `results/h21/unit-reliance/test_run.py` | 3 |

All 198 pass, in about 14 s together. No other tracked file outside `tests/` and `results/` has a test name.

## 2. Guards (measured)

Both exit 0. The sealed guard gives the same count as T2. The config check now counts 95 configs, 6 more than T2's 89: the
six H29 rollout configs `configs/rollout/f2d-h29-tfpp-s113.yaml` to `s118.yaml`, added since T2 (read by the check only, not
opened here).

```
$ python scripts/check_sealed_imports.py
ok: 45 file(s) clean in src/discovery, src/baselines, src/gate
$ python scripts/check_configs.py
95 config(s), 0 unresolved placeholder(s).
```

The sealed guard reads only those three source folders. Outside them, `git grep "gaps/sealed"` over the tracked `.py`, `.sh`
and `.sbatch` files now finds 17 files, 8 more than T2. The 8 new ones are fact-check scripts: `factcheck-f6/recount.py:17`,
`factcheck-mock-20261225/recount.py:17`, its five `parts/recount-{A,B,M,N,R}.py` (lines 8 to 12) and
`factcheck-mock-20261226-f7/recount.py:11`. Each names the folder only in its docstring, to say that it opens nothing under
it. As in T2, this was a name search, not a read of what each file opens.

## 3. D49 to D53 rerun (measured)

Each `run.py` was rerun at 7cd3d34d into a scratch folder with T2's `results/h21/test-health-20261224-t2/rerun.py`, which
imports the script and points its output folder (`HERE`) at the scratch folder. All five scripts write only to `HERE`
(`results.json`; D50 also `lopo.csv`) and read nothing from it, and the helper scripts they load (the `run.py` of D46, D48,
D26 `pair-collapsed-rescore` and `pair-influence`) are imported without running their `main`. So the committed files were not touched: `git status` was clean before
and after the runs. Every run used `OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10`, as the task asked. Only D49's report names
`nice`, and none of the five names `OMP_NUM_THREADS`; the numbers below show that neither changes a result. Then T2's
`diff_numbers.py` compared every number in the two `results.json` files and checked each decimal printed in `report.md`
against the rerun's numbers.

| Check | Run time, committed → rerun (s) | `run.log` | `results.json` numbers compared | Moved by more than 0.0005 | Report decimals | Not found in the rerun's JSON |
|---|---|---|---|---|---|---|
| D49 `d49-h28-other-rivals` | 2.4 → 2.5 | run time only | 1,329 | 0 | 860 | 2 |
| D50 `d50-h28-pair-influence` | 1.3 → 1.2 | run time only | 1,571 | 0 | 159 | 6 |
| D51 `d51-h28-pair-collapsed` | not stored | identical | 1,622 | 0 | 473 | 9 |
| D52 `d52-h28-seed-count` | 5.9 → 1.7 | run time only | 3,075 | 0 | 1,038 | 0 |
| D53 `d53-h28-run-count` | 0.6 → 0.1 | run time only | 3,109 | 0 | 1,342 | 3 |

**No number moved.** Every `results.json` is byte for byte the same once its `seconds` line is removed. D51's stores no run
time and is byte for byte the same in full (SHA-256 `30890ff50c11d330...` for both, as its `report.md:66` says). D50's
`lopo.csv` is byte for byte the same. D49's committed `run.log` starts with the `nice: setpriority` line because its command
sent stderr into the log; this rerun sent stderr to a separate file, where the same line appears. So D49's seven gate records
(G1 to G4) pass again, and so does every D50 to D53 gate, since each gate's record is part of the unchanged `results.json`.

The 20 report decimals with no equal in the rerun's JSON were each traced:

| Report line | Printed | Source | Reproduced |
|---|---|---|---|
| D49 `report.md:300` | 3.14, 1.87 | D45's m23 ratio on seeds 27 to 31 and its level without PedestriansOnRoad, cited from `results/h21/unit-reliance/report.md:25`. `unit-reliance/results.json` stores 3.1397 and 1.8708 (`pools/27+28+29+30+31/rows/m23`); T2 reran D45 with no change. | yes |
| D50 `report.md:59` | 2.8 | The mantissa of `2.8e-17`, the gate's largest difference (`gate.largest_difference` 2.78e-17) | yes |
| D50 `report.md:124` | -0.0236 | Lead minus h: 0.020800 - 0.044409 = -0.023609 | yes |
| D50 `report.md:125` | 0.055 | Lead minus the greedy set's Q_b: 0.020800 - (-0.034206) = 0.055006 | yes |
| D50 `report.md:174` | 0.0076 | B3-behaviour without `f2d-30`, restrict minus keep (`lopo.csv`): 0.154090 - 0.146483 = 0.007607 | yes |
| D50 `report.md:207` | 4.2 | "Section 4.2" of the mock paper, not a number | not a number |
| D50 `report.md:220` | -0.019805 | The greedy set's Q_i, which the report calls "ad hoc, not stored". It is caption minus B3-infraction in the last greedy step's stored row scores: 0.157231 - 0.177036 = -0.019805. | yes |
| D51 `report.md:26`, `:139` | -0.0132 | Animals' term, pair minus route (`cells.*.rank_averaged.contrasts.B3_behaviour.unit_terms`): -0.013166 | yes |
| D51 `report.md:27`, `:145` | +0.0072 | The same for RightConstruction: +0.007235 | yes |
| D51 `report.md:28`, `:140` | +0.0046 | The same for BadParking: +0.004579 | yes |
| D51 `report.md:108` | 0.0745 | Width of caption minus B3-infraction's route-level interval: 0.074508 (the pair-level 0.0717 is 0.071657) | yes |
| D51 `report.md:109` | 0.1207 | Width of the locked contrast's pair-level interval: 0.120664 (route level 0.0888 is 0.088817) | yes |
| D51 `report.md:132` | +0.0354 | CustomObstacles' term with runs 2 and 5 kept at pair level. D51's `run.py` does not compute it; it is cited from code audit r44 (`results/h21/code-audit-20261225-r44/score.json:1883`, 0.035428). | cited, not rerun here |
| D53 `report.md:186`, `:187`, `:193` | 0.0111 | Stored as text, `"centre": "below by 0.0111"`, at sizes 3 and 4 of `readings.top10:B3_behaviour.per_size.by_size`; the six-run point minus the mean point is 0.011093. The text fields are compared exactly and did not change. | yes |

As T2 said, the report check is weak on its own: a decimal counts as found when any number in the JSON rounds to it. It
finds numbers with no source. It does not prove that each number is the one its sentence names. One hit shows this: D51's
`report.md:132` also prints FullyBlocked's -0.0107 from code audit r44, and the check counted it as found because an unrelated
D51 number (`cells.majority.top10.contrasts.B3_infraction.unit_terms.F2D_CustomObstacles`, -0.010714) rounds to it.

The protocol files were not edited after their first commit (one commit each, section 4). Where the result stores the
protocol's SHA-256, it equals today's file: D50 `a0a960ad...`, D51 `506759ea...` (and D54 `0507912f...`). D49 prints its hash
in the report (`7e7d21ee...`), which also equals the file. D52 and D53 store none.

## 4. Protocol commits come before their results (measured)

Six `docs/research/experiments/*/protocol.md` files were added since T2, and each has a `results/h21/` folder of the same name
with a `report.md`: D49 to D54. No other report added since T2 has its own protocol. The other eight are three
consistency rounds, three fact checks, the m1 ledger and T2 itself. `protocol_pairs.py` checks each pair from git alone. The protocol
commit must be named in the report, must be the commit that added the protocol file, must be on `main`, and must come
before the first commit that added a result file to the folder, both by committer time and by ancestry. A result file is
anything in the folder except `run.py` and `test_*.py`. The output is `protocol_pairs.json`.

| Pair | Protocol commit, named in report | Committed (PT) | `run.py` added | First result commit | Committed (PT) | Pass |
|---|---|---|---|---|---|---|
| D49 `d49-h28-other-rivals` | fb468311 | 2026-12-24 20:08:51 | e14aca26, 20:11:25 | 2ffed6ba (`results.json`, `run.log`) | 2026-12-24 20:11:49 | yes |
| D50 `d50-h28-pair-influence` | e1da2892 | 2026-12-24 20:27:31 | 4ff45df7, 12-25 01:19:19 | 3f485c71 (`lopo.csv`, `results.json`, `run.log`) | 2026-12-25 06:26:30 | yes |
| D51 `d51-h28-pair-collapsed` | 63a1934e | 2026-12-25 11:39:05 | 77ead20f, 11:40:39 | aa63d33e (report, results, log) | 2026-12-25 11:48:30 | yes |
| D52 `d52-h28-seed-count` | 273598c3 | 2026-12-25 16:32:28 | ac88ed2a, 16:33:58 | 4930e044 (report, results, log) | 2026-12-25 16:39:30 | yes |
| D53 `d53-h28-run-count` | 4e1aa9bb | 2026-12-25 21:35:16 | 001d3851, 21:36:59 | 2cc220d7 (report, results, log) | 2026-12-25 21:41:56 | yes |
| D54 `d54-h28-size-null` | 2e25a8c4 | 2026-12-26 07:58:08 | caf31513, 07:59:39 | da0e3923 (report, results, log) | 2026-12-26 08:01:21 | yes |

**None fails.** Each protocol commit changes only its own `protocol.md` ("committed alone", as each report says). Each also
comes before its `run.py`, and no protocol file was changed after its first commit. `protocol_pairs.py` was checked on a
planted fault: with every protocol commit's time moved one day later, all six pairs fail.

T2's text check (`results/h21/test-health-20261224-t2/protocol_order.py`) was also rerun over the 150 reports other than this
one. It finds 89 protocol commits named in 75 reports, and 87 pass. The two that fail are the same dangling hash, d8603e27: once in
`results/h21/small-axis-displacement/report.md`, which T2 already found, and once in T2's own report, which quotes it. The
other 34 commits named near the word "protocol" are all on `main` before their report. Every folder that keeps its own
`protocol.md` passes (53 of 53). Of the 13 hash-like strings that are not commits, 2 are in
new check reports: `0150089`, a piece of D50's BCa acceleration -0.0150089, and `0507912f`, D54's protocol SHA-256 prefix. The
other 11 are T2's 8 and the 3 of them that T2's report quotes.

## What should be fixed

None of these changes a result. Nothing owned by Chris was found broken. The 8 folders under `docs/research/experiments/`
whose git log shows only his commits, `f2d-dev-simlingo/sprint_score.py` and `f2d-unpooled/view_score.py` had no commit since
T2, and their tests (`tests/test_sprint_tools.py`, `test_view_score.py`, `test_view_score_order.py`) pass.

1. **Jerry: run the `results/h21` tests at landing, one file per process (open since T2).** The checks D50 to D54 put their
   tests in `tests/`, as T2 asked, so the full suite now runs them. But the code audits r41 to r46 still add their recount
   tests under `results/h21/`, so the files outside the suite grew from 22 to 29. One file per process runs all 198 in about
   14 s: `for f in $(git ls-files 'results/**/test_*.py'); do python -m pytest -q "$f" || echo "FAIL $f"; done`.
2. **Loop workers: name `small-axis-displacement`'s reachable protocol hash first (open since T2).** Its `report.md:10` still
   gives d8603e27, which is on no branch, before its cherry-pick 34035699, which is on `main`.
3. **Loop workers, minor: print the whole command.** D50 to D53 name their command but leave out `nice` and
   `OMP_NUM_THREADS`. This rerun shows neither changes a number, so this only saves the next reader a guess.
4. **Optional, Jerry: the three sandbox failures (unchanged).** They pass outside the sandbox. T2 and the check before it left
   them as they are, because a skip when `bind` or `/tmp` is refused could hide a real port fault elsewhere. This check does
   the same.
5. **Still open from T2:** the 8 start-lock tests have still not run on Linux with a real `flock`
   (`python -m pytest -q tests/test_savio_runtime.py tests/test_slow_watchdog.py` on Savio).

No real regression was found, so no code was changed.

## Proposed line for `docs/STATUS.md` (not edited here)

> Health check T3 (2026-12-26, `results/h21/test-health-20261226-t3/report.md`, measured): at 7cd3d34d the suite has no real
> failure (1488 passed, the same 3 sandbox-only failures, which pass outside it); the 29 test files under `results/h21/`
> (198 tests) pass one file per process; D49 to D53 rerun with none of their 10,706 stored numbers moved; the D49 to D54
> protocols each come before their first result. Open: the `results/h21` tests are still outside `testpaths`.

## Not verified

Nothing here ran on Linux. The report check in section 3 finds report numbers with no source, not numbers tied to the wrong
one (one such false match is named there). D51's `report.md:132` cites two numbers from code audit r44 that this check did
not rerun. `protocol_pairs.py` covers only protocols under `docs/research/experiments/` whose folder name equals the
`results/h21/` folder name; all six new ones do. The protocol order shows what git records. It cannot show that no number
was looked at before a protocol was committed.

## Commands

```
PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -rfEsx --durations=15 -p no:cacheprovider
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q -p no:cacheprovider <the 3 failures>      # outside the sandbox
for f in $(git ls-files 'results/**/test_*.py'); do PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -p no:cacheprovider "$f"; done
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest --co -q -p no:cacheprovider
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
git grep -l "gaps/sealed" -- '*.py' '*.sh' '*.sbatch'
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/test-health-20261224-t2/rerun.py results/h21/<d>/run.py <scratch>/<d> > <scratch>/<d>/run.log 2> <scratch>/<d>/stderr.log
/opt/miniconda3/bin/python results/h21/test-health-20261224-t2/diff_numbers.py results/h21/<d> <scratch>/<d>
cmp results/h21/d50-h28-pair-influence/lopo.csv <scratch>/d50-h28-pair-influence/lopo.csv
shasum -a 256 docs/research/experiments/<d>/protocol.md
/opt/miniconda3/bin/python results/h21/test-health-20261226-t3/protocol_pairs.py 16ef150a > results/h21/test-health-20261226-t3/protocol_pairs.json
/opt/miniconda3/bin/python results/h21/test-health-20261224-t2/protocol_order.py > <scratch>/protocol_order.json
```
