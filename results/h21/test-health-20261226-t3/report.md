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
