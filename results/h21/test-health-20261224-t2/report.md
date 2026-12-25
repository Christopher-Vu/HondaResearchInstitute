# Repository health T2: the suite still passes on main, and 156 tests sit outside it

At `main` (16ef150a) the full suite has 3 failures in the laptop sandbox and none outside it. All three are the sandbox
failures that the last check (`results/h21/test-health-20261221/report.md`) already named: two tests cannot open a port and
one cannot write the script's `/tmp` stage. No test fails because of a code change. But 22 test files (156 tests) live in
`results/h21/*/`, and `pytest.ini` collects only `tests/`, so the full suite never runs them. They all pass when named.

Interpreter: `/opt/miniconda3/bin/python`, Python 3.12.1, pytest 9.1.1, numpy 2.4.6, scipy 1.18.0, scikit-learn 1.9.0,
torch 2.13.0. Machine: macOS (Darwin 25.5.0, arm64), `/bin/bash` 3.2.57. Other workers shared the laptop, so the times are
rough. Since the last check (6cedd2ea, 2026-12-23 16:34 PT) main has 130 commits, 24 of them merges.

## 1. Full suite (measured)

| Run | Commit | Passed | Failed | Errors | Skipped | Expected failures | Seconds |
|---|---|---|---|---|---|---|---|
| Last check, after its fixes | 0edf9b72 | 1392 | 0 | 0 | 51 | 1 | 249.67 |
| This check, in the sandbox | 16ef150a | 1463 | 3 | 0 | 51 | 1 | 196.97 |
| The 3 failures alone, outside the sandbox | 16ef150a | 3 | 0 | 0 | 0 | 0 | 0.05 |

Passed rose by 71: the new files `tests/test_code_audit_r36.py`, `test_d42_seed_streams.py`, `test_d48_h28_metric_interval.py`,
`test_h28_fresh_captions.py` and `test_h29_fresh_tfpp_captions.py`, and the changed `test_h27b_read.py`. The 51 skips are the same
51 as last time: 43 need the pinned routes file, the Bench2Drive source or checkout, the evaluator, the long routes or the `carla`
package, and 8 start-lock tests need bash 4.1 and `flock`. The expected failure is still
`tests/test_final_read_rules.py::test_units_rule_admits_exactly_one_and_a_half_times` (a recorded rounding fault in a read rule).

### Failures

| Test id | Cause | Proof | Known or real |
|---|---|---|---|
| `tests/test_savio_runtime.py::test_occupied_port_moves_the_whole_carla_block` | The sandbox refuses every `bind`. `hold_port_below` (`tests/test_savio_runtime.py:13-23`) tries ports 30001 to 58999 and raises `no free port to hold`. | Passes outside the sandbox. | Known (sandbox) |
| `tests/test_savio_runtime.py::test_two_slots_of_one_job_get_disjoint_ports` | Same: `job_ports` calls `free_port_block` (`adapters/simlingo/run_savio.py:54-58`), which finds no port it may bind and raises. | Passes outside the sandbox. | Known (sandbox) |
| `tests/test_savio_runtime.py::test_route_sample_refuses_a_tar_without_the_server_at_its_top_level` | `scripts/route_sample.sbatch:36` runs `mktemp -d "/tmp/route-local-$SLURM_JOB_ID.XXXXXX"`; stderr is `mkdtemp failed on /tmp/route-local-pytest-82228.GVseia: Operation not permitted`, so the script exits 1 before it checks the tar (the test expects 2). | Passes outside the sandbox, with bash 3.2: the script exits 2 before it reaches the bash 4.1 line. No `/tmp/route-local-*` was left behind. | Known (sandbox) |

No real regression was found, so no code was changed. `nice` was refused by the sandbox (`setpriority: Operation not
permitted`), so the run was not lowered in priority.

### Tests the suite never runs

`pytest.ini` says `testpaths = tests`. These 22 tracked files are outside it, so `python -m pytest -q` skips them without a
word, and since the orchestrator runs only the tests a worker names, nothing runs them after they land. Four were added since
the last check (r38, D45, D46, D47). Each was run alone (measured):

| File | Passed |
|---|---|
| `results/h21/best-of-n-null/test_run.py` | 12 |
| `results/h21/code-audit-20261224-r38/test_score_r38.py` | 2 |
| `results/h21/d46-h28-seeds-units/test_run.py` | 5 |
| `results/h21/d47-customobstacles-share/test_run.py` | 7 |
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

All 156 pass. They cannot simply be added to `testpaths`: 21 of them share the name `test_run.py`, so one pytest run of all 22
gives 20 collection errors (duplicate module names). With `--import-mode=importlib` only 2 errors remain, because
`results/h21/code-audit-20261224-r38/test_score_r38.py:4` and `results/h21/d46-h28-seeds-units/test_run.py:4` use a plain
`import score_r38` and `import run`, which works only when pytest puts the test's own folder on `sys.path`. The other 20 load
their script by path.

## 2. Guards (measured)

Both exit 0 and give the same counts as the last check.

```
$ python scripts/check_sealed_imports.py
ok: 45 file(s) clean in src/discovery, src/baselines, src/gate
$ python scripts/check_configs.py
89 config(s), 0 unresolved placeholder(s).
```

The sealed guard reads only those three source folders. Outside them, `git grep "gaps/sealed"` over the tracked `.py`, `.sh`
and `.sbatch` files finds the guard itself, the sealing code (`src/harness/seal.py`), two tests of the guard
(`tests/test_sealed_guard.py`, `tests/test_h15_dry_run.py`) and two `results/h21` scripts
(`factcheck-mock-body-20261220/recount.py:577`, `factcheck-side-20261224/recount.py:13`), which name the folder only to
exclude it. This was a name search, not a read of what each file opens.
