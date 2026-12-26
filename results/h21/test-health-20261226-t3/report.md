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
