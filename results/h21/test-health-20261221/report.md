# Test-suite health: why the suite fails on the Mac, and what was fixed

At `origin/main` (abd1aac3) the full suite had 20 failures on this Mac. After the fixes it has none. Eleven failures
were one stale test fixture, two were a real bug in the code that stops a route's processes, and seven need a newer
`bash` and `flock`, which macOS does not have. Those seven now skip by name. One more test passed on the Mac for the
wrong reason and skips with them. No scoring rule, frozen method, stored result or protocol changed.

Interpreter: `/opt/miniconda3/bin/python`, Python 3.12.1, pytest 9.1.1, numpy 2.4.6, scipy 1.18.0, scikit-learn 1.9.0,
torch 2.13.0. Machine: macOS (Darwin 25.5.0, arm64), `/bin/bash` 3.2.57. Two other workers shared the laptop, so the
times are rough.

## Counts (measured)

| Run | Commit | Passed | Failed | Errors | Skipped | Expected failures | Seconds |
|---|---|---|---|---|---|---|---|
| Before | abd1aac3 (`origin/main`, without a959a0e6) | 1378 | 20 | 0 | 43 | 1 | 270.33 |
| After | 0edf9b72 | 1392 | 0 | 0 | 51 | 1 | 249.67 |

The difference adds up. Passed: 1378, plus 11 export tests, plus 2 watchdog tests, plus 2 new tests, less 1 test that
passed for the wrong reason, is 1392. Skipped: 43 plus the 8 start-lock tests is 51.

## Failures on `origin/main`

Classes: (a) environment, (b) bug in code, (c) stale test, (d) flake.

| Test id | Class | Cause | Action | Before | After |
|---|---|---|---|---|---|
| `tests/test_export_activations.py`, 11 tests (listed below) | c | `KeyError: 'score_composed'` at `adapters/simlingo/sweep_local.py:146`. Commit 2c33d3fb (2026-12-10) made `route_outcome` read `score_composed`, and the fixture (`tests/test_export_activations.py:40`) wrote only `score_route`. The file passes 13 of 13 at 2c33d3fb's parent and 2 of 13 at 2c33d3fb. | Fixture given the full scores block that `result.json` has (a959a0e6) | fail | pass |
| `tests/test_slow_watchdog.py::test_guard_trips_on_a_slow_controls_file_using_an_injected_clock` | b | `PermissionError` from `os.killpg` in `stop_process_group` (`adapters/simlingo/route_run.py:310`). See "The process bug". | Code fixed (797b5a63) | fail | pass |
| `tests/test_slow_watchdog.py::test_guard_does_not_count_loading_time_as_slow_simulation` | b | Same | Same | fail | pass |
| `tests/test_savio_runtime.py::test_route_sample_runs_the_stock_server_unless_given_a_tar` | a | `scripts/route_sample.sbatch:89` uses `exec {LOCK}>file`, which needs bash 4.1, and line 90 uses `flock`. macOS has neither. | Skips when either is missing, naming what is missing (d505c578) | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_stages_the_tar_for_the_route_and_removes_it_afterwards` | a | Same | Same | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_runs_the_route_with_the_staged_python_when_given_its_tar` | a | Same | Same | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_ignores_an_inherited_server_path` | a | Same | Same | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_removes_a_stage_it_cannot_write_to` | a | Same | Same | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_removes_the_stage_when_the_job_is_cancelled` | a | Same. Its cleanup then raised the `PermissionError` above and hid the first error. | Same | fail | skip |
| `tests/test_savio_runtime.py::test_route_sample_rounds_queue_each_slots_routes_and_overlap_the_slots` | a, and d once the tools exist | Same. It also has a race; see "Two weak tests". | Same, and the race fixed (6b659819) | fail | skip |

The 11 export tests: `test_only_steps_divisible_by_the_stride_are_kept_but_means_cover_every_step`,
`test_vision_bridge_is_exported_when_every_record_has_it`, `test_older_captures_without_state_give_nan_arrays`,
`test_state_values_traffic_light_and_errors_map_to_floats_and_nan`, `test_green_yellow_and_no_light_are_not_red`,
`test_outcome_manifest_and_first_collision_land_in_the_sidecar`,
`test_infraction_locations_and_ego_position_are_exported_for_timing`, `test_the_export_meets_the_shard_contract`,
`test_export_all_finds_routes_under_a_parent_and_the_sweep_loads_the_shards`,
`test_driving_query_tokens_are_exported_when_the_capture_recorded_them`,
`test_captures_without_tokens_export_no_token_array`.

## The process bug

A process that has ended but whose parent has not yet collected its exit code is called a zombie. When a process group
holds only zombies, Linux accepts a signal to it, but macOS answers `EPERM` ("not permitted"; measured with a small
script on this Mac). `stop_process_group` handled only "no such process", so on the Mac it raised right after the
process it had just stopped died. This reaches real runs: `run_local.py` calls `run_evaluator`, so a user who stopped
a Mac run got a `PermissionError` instead of a clean stop. The new test
`test_a_user_stop_ends_the_run_without_an_error` shows it. The fix, for macOS only, collects the ended leader and
treats the group as gone. If the leader is still alive the code still raises. Linux takes the same path as before.
All 11 tests in the file passed in 5 of 5 runs; without the fix 4 of the 11 fail.

## How the start-lock cause was checked

A scratch copy of `route_sample.sbatch` used a fixed descriptor (9) in place of `{LOCK}`, plus a small Python stand-in
for `flock`. With the descriptor changed and no `flock`, the same 7 tests still failed, now on `flock`. With both, all
but the overlap test passed, and with the race fixed all 9 `route_sample` tests passed. So these two tools are the
whole cause. `route_sample.sbatch` itself was not changed: it is the cluster's script.

## Two weak tests (6b659819)

- **Overlap test.** The script looks for a ready server every 5 s, but the fake route lasted 1 s, so the first route
  could end before slot 1 was allowed to start. In the scratch copy it passed 3 of 5 runs. With a route of 8 s it
  passed 5 of 5. The assertion is unchanged.
- **`test_route_sample_removes_the_stage_when_a_route_fails`.** It expects exit code 1, which the missing `bash`
  feature also gives, so it passed on the Mac without running the route. It now also checks that the script reported
  `route 7: failed`, and it skips with the others.

## Failures that only some earlier sessions saw

Reviews r23 and r24 counted 35 failures, because their shells differed. They do not fail in the "before" run here.

| Test id | Class | Cause | Action |
|---|---|---|---|
| `tests/test_submit.py`, all 6 | a | `scripts/submit.sh:29` reads its config with the first `python3` on `PATH`. If that one has no PyYAML (`/usr/bin/python3` here) the script exits 1. Reproduced: 6 of 6 fail with `/usr/bin` first. | The tests supply their own interpreter as `python3` (da9d155b); 6 of 6 pass with `/usr/bin` first |
| `tests/test_j10_hmmfisher.py`, 6 | a | The test wrote its measurements to a fixed `/tmp/ar-j10/` (line 144), which a sandboxed shell may not write. Cause taken from r23's error text and a refused write to that file; the six failures were not rerun. | It writes to the temp folder that `TMPDIR` names (0edf9b72); 10 of 10 pass in the sandbox |
| `tests/test_savio_runtime.py`, 3 | a | In the sandbox, `test_occupied_port_moves_the_whole_carla_block` and `test_two_slots_of_one_job_get_disjoint_ports` cannot open ports, and `test_route_sample_refuses_a_tar_without_the_server_at_its_top_level` cannot write the script's `/tmp` stage. | Left as they are: run the suite outside the sandbox. They still fail inside it |

## Left in place

- `tests/test_final_read_rules.py::test_units_rule_admits_exactly_one_and_a_half_times` is a strict expected failure
  that records a rounding fault in a read rule (`rs >= 1.5 * rt` rejects an exact 1.5). Fixing it would change a rule.
- 43 tests skipped before and still skip, because the pinned Bench2Drive routes file, the Bench2Drive source, the
  evaluator, the long routes or the `carla` package is not installed here.
- A cancelled `route_sample.sbatch` job leaves an empty `/tmp/route-start-<job>.*` file on its node, because the lock
  file is removed only at the normal end (seen in the scratch copy). It is harmless, and the cluster script was not touched.

## Not verified

Nothing here ran on Linux. The eight start-lock tests have not run against the real script with a real `flock` after
these edits, and the overlap race was measured only in the scratch copy. Run
`python -m pytest -q tests/test_savio_runtime.py tests/test_slow_watchdog.py` on Savio to close both.

## Checks

`scripts/check_sealed_imports.py`: 45 files clean. `scripts/check_configs.py`: 89 configs, 0 unresolved.

```
PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -rfEsx --durations=15 --timeout=600
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
/opt/miniconda3/bin/python scripts/check_configs.py
```
