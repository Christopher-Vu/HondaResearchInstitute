# Repository health T4: main still passes, and D54 to D60 reproduce

At `main` (eb670361) the full suite has 3 failures in the laptop sandbox and none outside it. They are the same three
sandbox failures that T2 and T3 (`results/h21/test-health-20261226-t3/report.md`) named: two tests cannot open a port and
one cannot write the script's `/tmp` stage. No test fails because of a code change. D54 to D60 were rerun in full from their
committed `run.py` with their own seeds, and none of their 11,680 stored numbers moved: the largest absolute difference is
0 in every file. Each of the seven protocols was committed alone, before its `run.py` and its first result, and each
report's protocol commit and SHA-256 match the file.

This is a check. It changes no committed `results.json`, locked word, tagged row, `VARIANTS.md` or the method count (325).

Interpreter: `/opt/miniconda3/bin/python`, Python 3.12.1, pytest 9.1.1, numpy 2.4.6, scipy 1.18.0, scikit-learn 1.9.0,
torch 2.13.0. Machine: macOS (Darwin 25.5.0, arm64), `/bin/bash` 3.2.57. Since T3's commit (7cd3d34d, 2026-12-26 08:12 PT)
main has 160 commits, 34 of them merges. None of them changes `src/`, `adapters/`, `scripts/`, `configs/` or `pytest.ini`,
and none changes a test file under `results/`. They add ten test files to `tests/`. Other workers shared the laptop (load
average near 9), so the times are rough. The sandbox refused `nice` (`nice: setpriority: Operation not permitted`), so every
run here went at normal priority with `OMP_NUM_THREADS=2`.

## 1. Full suite (measured)

The suite was run in six parts, by the first letter of each test file's name, one process per part. The parts cover all
181 files in `tests/` once.

| Part | Files | Passed | Failed | Skipped | Expected failures | Seconds |
|---|---|---|---|---|---|---|
| A: `test_[abc]*` | 25 | 232 | 0 | 0 | 0 | 13.0 |
| B: `test_[def]*` | 25 | 193 | 0 | 16 | 1 | 35.6 |
| C: `test_[hi]*` | 24 | 334 | 0 | 1 | 0 | 35.8 |
| D: `test_j*` | 65 | 334 | 0 | 0 | 0 | 162.7 |
| E: `test_[lmpr]*` | 21 | 266 | 0 | 20 | 0 | 16.8 |
| F: `test_[stuv]*` | 21 | 186 | 3 | 14 | 0 | 23.6 |
| **Total** | **181** | **1545** | **3** | **51** | **1** | **287.5** |
| The 3 failures alone, outside the sandbox | 1 | 3 | 0 | 0 | 0 | 0.06 |

T3 counted 1488 passed of 1543 collected. Today 1600 are collected (1545 + 3 + 51 + 1), 57 more. The ten new files hold
exactly 57: `tests/test_code_audit_r50.py` (4), `r51` (4), `r52` (3), `r53` (5), `test_d55_h28_rival_size_null.py` (4),
`test_d56_h21b_size_null.py` (7), `test_d57_h27_size_null.py` (8), `test_d58_size_null_per_unit.py` (4),
`test_d59_collapsed_size_null.py` (8) and `test_d60_margin_d_interval.py` (10). All 57 pass.

The 51 skips are the same 51 as in T3. 43 need the pinned routes file (35), the Bench2Drive source (3) or checkout (1), the
evaluator (2), the long routes (1) or the `carla` package (1). The other 8 are start-lock tests in
`tests/test_savio_runtime.py` that need bash 4.1 and `flock`. The expected failure is still
`tests/test_final_read_rules.py::test_units_rule_admits_exactly_one_and_a_half_times`, a recorded rounding fault in a read
rule. The slowest tests are the hidden Markov model tests in part D (27, 25 and 19 seconds).

### Failures

All three are in part F and are known sandbox failures. No commit since T3 touches `tests/test_savio_runtime.py`,
`adapters/simlingo/run_savio.py` or `scripts/route_sample.sbatch`. `tests/test_slow_watchdog.py` passed in full.

| Test id | Last lines of the traceback | Known or real |
|---|---|---|
| `tests/test_savio_runtime.py::test_occupied_port_moves_the_whole_carla_block` | `raise RuntimeError("no free port to hold")` / `E RuntimeError: no free port to hold` / `tests/test_savio_runtime.py:23: RuntimeError` | Known (sandbox refuses `bind`). Passes outside the sandbox. |
| `tests/test_savio_runtime.py::test_two_slots_of_one_job_get_disjoint_ports` | `raise RuntimeError("No free port block for CARLA on this node")` / `E RuntimeError: No free port block for CARLA on this node` / `adapters/simlingo/run_savio.py:58: RuntimeError` | Known (sandbox refuses `bind`). Passes outside the sandbox. |
| `tests/test_savio_runtime.py::test_route_sample_refuses_a_tar_without_the_server_at_its_top_level` | `E AssertionError: assert (1 == 2)`, with `stderr='mktemp: mkdtemp failed on /tmp/route-local-pytest-82936.DiDn1E: Operation not permitted'` / `tests/test_savio_runtime.py:353: AssertionError` | Known (sandbox refuses the `/tmp` stage at `scripts/route_sample.sbatch:36`, so the script exits 1 before it checks the tar). Passes outside the sandbox; no `/tmp/route-local-*` was there before or left after. |

No real failure was found, so no fix is proposed and no code was changed.

### Tests the suite never runs

`pytest.ini` still says `testpaths = tests`. The 29 tracked test files under `results/h21/` are the same 29 as in T3 (none
added or changed since). Run one file per process, all 198 tests pass (measured; the per-file counts equal T3's table and
are in `suite/results-h21-files.txt`).

## 2. Guards (measured)

Both exit 0, with the same counts as T3: `ok: 45 file(s) clean in src/discovery, src/baselines, src/gate` and
`95 config(s), 0 unresolved placeholder(s).`

Outside those three folders, `git grep "gaps/sealed"` over tracked `.py`, `.sh` and `.sbatch` files finds 21 files, 4 more
than T3's 17. Three name the folder only in a docstring to say they open nothing under it
(`factcheck-f10/recount.py:17`, `factcheck-mock-20261226-f8/recount.py:13`, `factcheck-mock-20261226-f9/recount.py:12`). The
fourth, `code-audit-20261227-r53/h28_trace.py:41`, uses the string to flag any opened path that names it. As in T3, this was
a name search, not a read of what each file opens.

## 3. D54 to D60 rerun (measured)

Each `run.py` was rerun at eb670361 in full, at its committed seed, into a scratch folder with T2's
`results/h21/test-health-20261224-t2/rerun.py`. That helper imports the script and points its output folder (`HERE`) at the
scratch folder. All seven scripts write only `results.json` to `HERE`. They read other folders' committed files (D55 reads
D54's, D60 reads D59's and D26's), never their own. So no committed file was touched; `git status` was clean before and
after. Each report's command line was followed: `OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python
results/h21/<d>/run.py`. The seeds are fixed in each `run.py` (`numpy.random.default_rng` seeds 54 to 60; D60 also its
outer bootstrap seed 0).

D60's committed run took 1,331.4 seconds; its rerun took 263.4 seconds, so it was well under the 90-minute limit and was
rerun in full, not gate-only. No other run came near the limit.

`compare.py` (in this folder; it reuses T2's `diff_numbers.py`) compared every number of the two `results.json` files and
wrote `comparison.json`.

| Check | Protocol commit | Numbers compared | Max absolute difference | Byte-identical in full | Byte-identical without `seconds` | Run time, committed → rerun (s) | Protocol order ok | Protocol hash ok |
|---|---|---|---|---|---|---|---|---|
| D54 `d54-h28-size-null` | 2e25a8c4 | 210 | 0 | no | yes | 19.3 → 22.1 | yes | yes |
| D55 `d55-h28-rival-size-null` | 83e6b9a6 | 337 | 0 | no | yes | 12.5 → 13.9 | yes | yes |
| D56 `d56-h21b-size-null` | e9a2ef46 | 992 | 0 | no | yes | 49.4 → 38.1 | yes | yes |
| D57 `d57-h27-size-null` | 390d39b3 | 1,805 | 0 | no | yes | 52.1 → 59.6 | yes | yes |
| D58 `d58-size-null-per-unit` | 953c276e | 3,324 | 0 | no | yes | 141.1 → 143.4 | yes | yes |
| D59 `d59-collapsed-size-null` | 666146c8 | 3,268 | 0 | no | yes | 275.5 → 71.8 | yes | yes |
| D60 `d60-margin-d-interval` | 88d22a58 | 1,744 | 0 | no | yes | 1,331.4 → 263.4 | yes | yes |
| **Total** | | **11,680** | **0** | | **7 of 7** | | **7 of 7** | **7 of 7** |

**No number moved.** "Byte-identical in full" is no only because each file stores its run time; with the `seconds` line
removed, every file is byte for byte the same. No text field changed and no key was added or lost. So every gate record
stored in these files passes again, and each rerun printed the same gate lines as its committed `run.log`. The `run.log` files differ only in run times (D58 also prints
per-pool times) and, for D55, D56 and D58, in the committed log's first line `nice: setpriority: Operation not permitted`,
which those runs sent into the log and this rerun sent to a separate file.

Run times move a lot with the laptop's load. D59's own report gives 1,066.4 seconds in the sandbox and 275.5 outside it;
this rerun took 71.8 in the sandbox. So the times above say nothing about the code.

### Report decimals

As in T3, every decimal printed in each `report.md` was looked up in the rerun's `results.json` at the printed precision:
2,413 decimals, of which 90 have no equal in their own folder's JSON. None of the 90 is a number that the run should have
produced and did not:

- **13 run times** (seconds), which the JSON stores only for the run being compared, or which describe an earlier run.
- **32 percentile labels** (2.5, 97.5, 99.5, 0.5), which are column headers, not results.
- **27 numbers cited from another file**, each found in the rerun of the file the report names: D55's caption column from
  D54 (lines 73-74, 107-113, 116, 128), H28's locked interval -0.0270 and 0.0618 (D55 line 6, in
  `results/h28/read-s27-31.json` and D54) and its width 0.0888 (D55 lines 35, 134); H21b's locked interval -0.0043 and
  +0.1349 (D56 line 151, in `rescore-final/h21b-check/score-seed0.json`); H27's +0.0385 (D57 line 115, D59 line 170); D56's
  +0.043 (D57 line 173); and D59's committed d values -0.0362, +0.0670 and +0.2390 (lines 48, 161-164, from D56 and D57) and
  route-level part +0.033 (line 182, in D58).
- **18 derived numbers.** Eleven were recomputed from the reruns' stored values: D55's 2.30 (D54's 0.167498 / 0.072692) and
  0.00402 (0.073286 - 0.069266); D56's Monte Carlo standard error 0.0014 (share 0.0214 over 10,000 draws) and its "5.6e-17"
  (stored 5.55e-17); D57's standard errors 0.0005 and 0.0009 (shares 0.0027 and 0.0076) and its thresholds 0.0017 and 0.0183
  (the 0.01 band minus and plus the 0.0083 lead); D58's 0.00037, the largest |mu - mu_D| over its 54 split cells (0.000366,
  `splits/H27/m40/top10`); and D59's standard error 0.0017 (share 0.0283) and ratio 0.68 (0.0215 / 0.0316). The other seven
  (D54's 0.001 median gap, D55's 0.004 and two 0.0040 spans, D56's 0.025 line and 0.069 range, D59's 0.0013) were matched by
  the pooled lookup only, not tied to their sentences one by one.

As T2 and T3 said, this report check is weak on its own: a decimal counts as found when any number rounds to it. It finds
numbers with no source. It does not prove that each number is the one its sentence names.

## 4. Protocol commits come before their results (measured)

T3's `results/h21/test-health-20261226-t3/protocol_pairs.py` was run with base 7dd4cda4, the parent of D54's protocol
commit. It finds exactly seven protocols added since, D54 to D60, each with a `results/h21/` folder of the same name; its
output is `protocol_pairs.json`. A protocol passes when the commit the report names is the commit that added the protocol
file, is on `main`, and comes before the first commit that added a result file to the folder, both by committer time and by
ancestry.

| Pair | Protocol commit, named in report | Committed (PT) | `run.py` added | First result commit | Committed (PT) | Pass |
|---|---|---|---|---|---|---|
| D54 | 2e25a8c4 | 2026-12-26 07:58:08 | caf31513, 07:59:39 | da0e3923 | 2026-12-26 08:01:21 | yes |
| D55 | 83e6b9a6 | 2026-12-26 12:58:17 | 9411f8fd, 12:59:21 | edca56ed | 2026-12-26 13:04:43 | yes |
| D56 | e9a2ef46 | 2026-12-26 13:28:28 | add6a387, 13:30:04 | 18e84a25 | 2026-12-26 18:12:25 | yes |
| D57 | 390d39b3 | 2026-12-26 18:30:27 | 835f9e0e, 18:32:23 | f67121cc | 2026-12-26 18:36:08 | yes |
| D58 | 953c276e | 2026-12-26 23:15:09 | 895257b4, 23:18:43 | 9cb0266f | 2026-12-26 23:21:42 | yes |
| D59 | 666146c8 | 2026-12-27 05:23:53 | f126d202, 05:41:46 | ecc0daa7 | 2026-12-27 06:05:04 | yes |
| D60 | 88d22a58 | 2026-12-27 10:27:22 | 6a6749b0, 11:00:30 | b9672bb6 | 2026-12-27 11:23:13 | yes |

**None fails.** Each protocol commit changes only its own `protocol.md`, each comes before its `run.py`, and no protocol file
was changed after its first commit. Each `results.json` stores the protocol's SHA-256, and each equals today's file
(`comparison.json`). Six reports also print its first eight characters (D54 `0507912f`, D55 `916ff305`, D56 `fd2da668`, D57
`3acf62b8`, D59 `d3cfb3c8`, D60 `0a09405d`); D58's report prints only the commit, 953c276e, which is correct.

T2's text check (`results/h21/test-health-20261224-t2/protocol_order.py`) was also rerun over the 162 reports other than this
one. It finds 110 protocol commits named in 85 reports, and 107 pass. The three that fail are the same dangling hash,
d8603e27: in `results/h21/small-axis-displacement/report.md`, and quoted in T2's and T3's reports. The other 58 commits named
near the word "protocol" are all on `main` before their report. Every folder that keeps its
own `protocol.md` passes (53 of 53). Of the 24 hash-like strings near "protocol" that are not commits, 11 are new since T3:
the SHA-256 prefixes printed by D55 to D57, D59 and D60; five strings in T3's own report (three SHA-256 prefixes and two
folder dates); and a GitHub comment id, 8044684355, in `factcheck-f10/report.md:125`.

## What should be fixed

None of these changes a result.

1. **Jerry: run the `results/h21` tests at landing, one file per process (open since T2).** The 29 files (198 tests) are
   still outside `testpaths`. They all pass. The new checks D55 to D60 and code audits r50 to r53 put their tests in `tests/`,
   so the gap did not grow.
2. **Loop workers: name `small-axis-displacement`'s reachable protocol hash first (open since T2).** Its `report.md:10` still
   gives d8603e27, which is on no branch, before its cherry-pick 34035699, which is on `main`.
3. **Optional, Jerry: the three sandbox failures (unchanged).** They pass outside the sandbox. T2 and T3 left them as they
   are, because a skip when `bind` or `/tmp` is refused could hide a real port fault elsewhere. This check does the same.
4. **Still open from T2:** the 8 start-lock tests have not run on Linux with a real `flock`
   (`python -m pytest -q tests/test_savio_runtime.py tests/test_slow_watchdog.py` on Savio).

T3's item 3 (print the whole command, with `nice` and `OMP_NUM_THREADS`) is done: D54 to D60 all print it.

## Proposed line for `docs/STATUS.md` (not edited here)

> Health check T4 (2026-12-27, `results/h21/test-health-20261227-t4/report.md`, measured): at eb670361 the suite has no real
> failure (1545 passed, the same 3 sandbox-only failures, which pass outside it); the 29 test files under `results/h21/`
> (198 tests) pass one file per process; D54 to D60 rerun in full with none of their 11,680 stored numbers moved; the D54 to
> D60 protocols each come before their first result. Open: the `results/h21` tests are still outside `testpaths`.

## Not verified

Nothing here ran on Linux. The report check in section 3 finds report numbers with no source, not numbers tied to the wrong
one; 7 of the 90 were matched only by the pooled lookup. The protocol order shows what git records. It cannot show that no
number was looked at before a protocol was committed. Code audit r54 recounts D60 with separate code in parallel; this check
only reran the committed `run.py`, so it shows that D60 is reproducible, not that it is correct.

## Commands

```
for part in A:abc B:def C:hi D:j E:lmpr F:stuv; do name=${part%%:*}; letters=${part#*:}; files=( tests/test_[$letters]*.py )
  OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -rfEsx -p no:cacheprovider --durations=5 \
    --junitxml=<scratch>/part-$name.xml "${files[@]}" > results/h21/test-health-20261227-t4/suite/part-$name.log 2>&1; done
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q -p no:cacheprovider <the 3 failures>      # outside the sandbox
for f in $(git ls-files 'results/**/test_*.py'); do OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -p no:cacheprovider "$f"; done
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest --co -q -p no:cacheprovider
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
git grep -l "gaps/sealed" -- '*.py' '*.sh' '*.sbatch'
OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/test-health-20261224-t2/rerun.py results/h21/<d>/run.py <scratch>/<d> > <scratch>/<d>/run.log 2> <scratch>/<d>/stderr.log
/opt/miniconda3/bin/python results/h21/test-health-20261227-t4/compare.py <scratch> d54-h28-size-null d55-h28-rival-size-null d56-h21b-size-null d57-h27-size-null d58-size-null-per-unit d59-collapsed-size-null d60-margin-d-interval > results/h21/test-health-20261227-t4/comparison.json
diff results/h21/<d>/run.log <scratch>/<d>/run.log
/opt/miniconda3/bin/python results/h21/test-health-20261226-t3/protocol_pairs.py 7dd4cda4 > results/h21/test-health-20261227-t4/protocol_pairs.json
/opt/miniconda3/bin/python results/h21/test-health-20261224-t2/protocol_order.py > <scratch>/protocol_order.json
```

The scratch reruns are in `results/h21/test-health-20261227-t4/rerun/` on the laptop and are not committed. A first attempt
at the suite collected no tests because zsh did not split the file list; it was rerun with an array.
