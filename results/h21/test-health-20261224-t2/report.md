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

## 3. D45 to D48 rerun (measured)

Each `run.py` (and D48's `check.py`) was rerun at 16ef150a into a scratch folder with `rerun.py`, which imports the script and
points its output folder at the scratch folder. The scripts write nothing else and read nothing else from their own folder, so
the committed files were not touched (`git status` was clean after the runs). D45, D46 and D47 do not print their command; all
four used D48's (`OMP_NUM_THREADS=2 PYTHONPATH=src`). Then `diff_numbers.py` compared every number in the two `results.json`
files, and checked each decimal printed in `report.md` against the rerun's numbers.

| Check | Run time, committed → rerun | `run.log` | `results.json` numbers compared | Moved by more than 0.0005 | Report decimals | Not found in the rerun's JSON |
|---|---|---|---|---|---|---|
| D45 `unit-reliance` | 78 s (report) → 57 s | identical | 995 | 0 | 170 | 4 |
| D46 `d46-h28-seeds-units` | 13.8 s → 11.9 s | run time only | 699 | 0 | 435 | 4 |
| D47 `d47-customobstacles-share` | 38.4 s → 10.7 s | run time only | 3,819 | 0 | 835 | 0 |
| D48 `d48-h28-metric-interval` | 4.2 s → 1.3 s | run time only | 3,027 | 0 | 606 | 3 |
| D48 `check.py` | | `check.log` identical | | | | |

**No number moved.** D45's `results.json` is byte for byte the same. The other three differ only in `seconds`. So D47's
failed gate check G3 also reproduces: its record in `results.json` is unchanged.

The 11 report decimals with no equal in the rerun's JSON were each traced:

| Report line | Printed | Source | Reproduced |
|---|---|---|---|
| D45 `report.md:36` | 0.48, 1.46 | The smallest and largest drop of m23 without PedestriansOnRoad on the fresh pools: ratio minus `without.F2D_PedestriansOnRoad`, 0.477 (27 + 31) and 1.457 (28 + 29). The dev range 0.09 to 0.33 is 0.086 to 0.330. | yes |
| D45 `report.md:49` | 0.01 | A rounding estimate ("about 0.01"), not a stored value | not a number to reproduce |
| D45 `report.md:54` | 2.1848 | The value from a run the gate stopped, before the `base_id` fix; recorded as a slip | not in any output; cannot be rerun at main |
| D46 `report.md:121-122` | 3.14, 2.78, 1.50, 2.18 | D45's m23 ratios (27 to 31, 27 to 29, 30 + 31), cited by D46. Equal to D45's rerun. | yes |
| D48 `report.md:126-127` | 0.298, 0.414, 0.302 | Per-run best matches on P5, which `results.json` does not store. Recomputed with `run.py`'s own `unit_scores` at draw 0: Animals top-5 0.068, 0.066, 0.067, 0.067, 0.298, 0.298 and top-10 0.636 (four runs), 0.298, 0.298; PedestriansOnRoad top-5 0.016, 0.021, 0.014, 0.018, 0.302, 0.302 and top-10 0.448, 0.448, 0.448, 0.414, 0.302, 0.302. | yes |

The report check is weak on its own: a decimal counts as found when any number in the JSON rounds to it, so a number tied to
the wrong source could still pass. It finds numbers with no source. It does not prove that each number is the one its
sentence names.

`diff_numbers.py` was checked on a planted change: a copy of D45's JSON with one ratio raised by 0.001 and the floor by 0.0004
gives exactly one difference, the ratio.

## 4. Protocol commits come before their reports (measured)

`protocol_order.py` reads every `results/h21/*/report.md` (136) and takes each hash written within 100 characters after the
word "protocol", in the same sentence. A hash counts as a protocol commit when its subject names a protocol or
preregistration or it changes such a file. Each protocol commit must be on `main`, must be an ancestor of the commit that
first added the report, and must have an earlier `%ci` date. Separately, it checks every folder that has its own
`protocol.md` from git alone: that file's first commit must come before the report's first commit.

| Check | Count | Pass | Fail |
|---|---|---|---|
| Protocol commits named in reports | 70, in 66 reports | 69 | 1 |
| Folders with their own `protocol.md` | 53 | 53 | 0 |

**The one failure is a dangling hash, not a late protocol.** `results/h21/small-axis-displacement/report.md` names its
protocol as "d8603e2, cherry-picked here as 3403569". d8603e27 (2026-12-10 22:20 PT) is still in this clone's object store but
on no branch, so a fresh clone of `main` cannot show it. Its cherry-pick 34035699 (2026-12-11 02:59 PT) is on `main` and comes
before the report (7c17be17, 03:09 PT). So the order holds, but the first hash a reader tries does not resolve.

The other 27 hashes near the word "protocol" are not protocol commits. 19 are commits named in passing (a run script, a
reader, results or a review round, mostly in the consistency reports), and all 19 are on `main` before their report. 8 are
not commits at all: the two ends of D48's protocol checksum (`b311deb8...cb9099c`, which the rerun recomputed unchanged), a
date written as 20261220 in `h27-three-seed-bca`, and five decimals in a table of `findings-ledger-20261221`. One folder report, `top10-secondary`, has a
`protocol.md` committed first (1fa0f5a6, 18:09 PT, before b23e6500, 23:14 PT) but names no hash for it.

The four newest checks pass: D45 2f6f0760 (00:54 PT) before its report (00:59 PT), D46 5d733478 (05:28) before 05:37, D47
0e5bb005 (10:07) before 15:15, D48 ff9cc553 (10:10) before 15:11, all on 2026-12-24.

## What should be fixed

None of these changes a result. Nothing owned by Chris was found broken: the tests of his H28 and H29 code
(`tests/test_h28_fresh_captions.py`, `tests/test_h29_fresh_tfpp_captions.py`) pass.

1. **Jerry: run the `results/h21` tests at landing, one file per process.** Measured ways to run all 22 files: in one default
   pytest run, 20 collection errors; with `--import-mode=importlib`, 2 collection errors, and with those two files left out,
   13 failures (10 in `metric-admission-sensitivity`, 3 in `unit-reliance`), because the files load different scripts under
   the same module name `run`. With `--import-mode=importlib`, `tests/` itself stops at collection on
   `tests/test_h15_dry_run.py:17`, which imports `test_residualize` as a neighbour (the run stopped there, so no other file
   was tried). One file per process passes all 156 in about 14 s:
   `for f in $(git ls-files 'results/**/test_*.py'); do python -m pytest -q "$f" || echo "FAIL $f"; done`.
   For new checks, put the tests in `tests/`, as D48 did (`tests/test_d48_h28_metric_interval.py`), so the full suite runs them.
2. **Loop workers: name the command in each report.** D45, D46 and D47 do not say how their `run.py` was run; D48 does
   (`report.md:254-256`). Without it a rerun has to guess the environment.
3. **Loop workers: name the reachable hash first in `small-axis-displacement/report.md`** (34035699, with d8603e27 as the
   original), so the protocol can be shown from a clean clone.
4. **Optional, Jerry: the three sandbox failures.** They are the same three the last check named, and they pass outside the
   sandbox. A skip when `bind` or `/tmp` is refused would make a sandboxed run read 0 failures, but it could also hide a real
   port bug on a machine with a broken network setup, so the last check left them as they are. This check does the same.
5. **Still open from the last check:** the 8 start-lock tests have still not run on Linux with a real `flock`
   (`python -m pytest -q tests/test_savio_runtime.py tests/test_slow_watchdog.py` on Savio).

## Proposed lines (not edited here)

For `docs/STATUS.md`:

> Health check T2 (2026-12-24, `results/h21/test-health-20261224-t2/report.md`, measured): at 16ef150a the suite has no real
> failure (1463 passed, 3 sandbox-only failures that pass outside it); D45 to D48 rerun with no number moved; 69 of 70 named
> protocol commits pass the order check, and the 70th is a dangling hash with a reachable cherry-pick. Open: the 156 tests
> in `results/h21/*/` are outside `testpaths`, so nothing runs them after landing.

For `docs/JOURNAL.md`:

> ## 2026-12-24 — Health check T2: does main still pass and reproduce?
>
> The orchestrator now runs only the tests each worker names, and 130 commits (24 of them merges) had landed since the last
> full check, so this session ran everything again at 16ef150a. The full suite passes apart from three tests that need ports and `/tmp`,
> which the laptop sandbox refuses; they pass outside it. The four newest post hoc checks, D45 to D48, were rerun into a
> scratch folder, and none of their 8,540 stored numbers moved. Every named protocol commit comes before its report. The one
> real gap is that 22 test files under `results/h21/` (156 tests) are outside the folder pytest collects, so nothing runs them
> once they land; they all pass when run one file at a time. No code or result was changed. Details:
> `results/h21/test-health-20261224-t2/report.md`.

## Not verified

Nothing here ran on Linux. The report check in step 3 finds report numbers with no source, not numbers tied to the wrong one.
The protocol check reads hashes by a text rule, so a report that names its protocol commit more than 100 characters after the
word "protocol", or in another sentence, is not checked by text; the folder check covers the 53 folders with their own
`protocol.md`, but not protocols kept under `docs/research/experiments/`.

## Commands

```
PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python -m pytest -q -rfEsx --durations=15 -p no:cacheprovider
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q <the 3 failures>          # outside the sandbox
for f in $(git ls-files 'results/**/test_*.py'); do PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q "$f"; done
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q --import-mode=importlib <the 22 files, then 20 of them, then tests/>
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py
OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/test-health-20261224-t2/rerun.py results/h21/<d>/run.py <scratch>/<d> > <scratch>/<d>/run.log
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/test-health-20261224-t2/rerun.py results/h21/d48-h28-metric-interval/check.py <scratch>/d48-h28-metric-interval > <scratch>/d48-h28-metric-interval/check.log
/opt/miniconda3/bin/python results/h21/test-health-20261224-t2/diff_numbers.py results/h21/<d> <scratch>/<d>
/opt/miniconda3/bin/python results/h21/test-health-20261224-t2/protocol_order.py > protocol_order.json
```
