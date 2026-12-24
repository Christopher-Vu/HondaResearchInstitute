"""The slow-simulation watchdog: a crawling route is stopped and listed for rerun, never scored."""
import json
import os
import subprocess
import sys
import time

import pytest

import route_run
import score_routes
from route_run import (SLOW_STOP_REASON, SlowGuard, latest_simulation_seconds, run_evaluator, too_slow)


def test_never_stops_before_the_check_time():
    assert too_slow(0.0, 599.9) is False


def test_stops_below_the_minimum_factor_from_the_check_time():
    assert too_slow(5.9, 600) is True
    assert too_slow(100, 6000) is False  # exactly 0.01 is allowed
    assert too_slow(6.1, 600) is False


def test_route_still_loading_is_not_judged():
    assert too_slow(None, 5000) is False


def write_controls(path, *lines):
    path.write_text("".join(lines))


def test_latest_simulation_seconds_reads_the_last_complete_line(tmp_path):
    controls = tmp_path / "controls.jsonl"
    assert latest_simulation_seconds(controls) is None
    write_controls(controls)
    assert latest_simulation_seconds(controls) is None
    write_controls(controls, '{"simulation_seconds": 1.5}\n', '{"simulation_seconds": 3.0}\n')
    assert latest_simulation_seconds(controls) == 3.0


def test_partial_last_line_falls_back_to_the_previous_one(tmp_path):
    controls = tmp_path / "controls.jsonl"
    write_controls(controls, '{"simulation_seconds": 1.5}\n', '{"simulation_sec')
    assert latest_simulation_seconds(controls) == 1.5
    write_controls(controls, '{"step": 1}\n')
    assert latest_simulation_seconds(controls) is None


def test_guard_trips_on_a_slow_controls_file_using_an_injected_clock(tmp_path):
    controls = tmp_path / "controls.jsonl"
    write_controls(controls, '{"simulation_seconds": 2.0}\n')
    now = [0.0]
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
    guard = SlowGuard(process, controls, check_after=600, every=3600, clock=lambda: now[0])
    try:
        assert guard.check() is False
        now[0] = 600
        assert guard.check() is True
        write_controls(controls, '{"simulation_seconds": 300.0}\n')
        assert guard.check() is False
    finally:
        guard.close()
        route_run.stop_process_group(process)


def test_guard_does_not_count_loading_time_as_slow_simulation(tmp_path):
    controls = tmp_path / "controls.jsonl"
    now = [0.0]
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
    guard = SlowGuard(process, controls, check_after=600, every=3600, clock=lambda: now[0])
    try:
        now[0] = 900
        assert guard.check() is False
        write_controls(controls, '{"simulation_seconds": 0.05}\n')
        assert guard.check() is False
        now[0] = 1499
        assert guard.check() is False
        now[0] = 1500
        assert guard.check() is True
    finally:
        guard.close()
        route_run.stop_process_group(process)


SLOW_EVALUATOR = (
    "import json, time\n"
    "open('controls.jsonl', 'w').write(json.dumps({'simulation_seconds': 0.01}) + '\\n')\n"
    "print('started', flush=True)\n"
    "while True:\n    print('tick', flush=True); time.sleep(0.2)\n")


def test_slow_stop_records_a_reason_and_the_route_goes_to_rerun(tmp_path, monkeypatch):
    output = tmp_path / "job" / "route-7"
    output.mkdir(parents=True)
    script = output / "slow.py"
    script.write_text(SLOW_EVALUATOR.replace("'controls.jsonl'", repr(str(output / "controls.jsonl"))))
    with pytest.raises(RuntimeError, match=SLOW_STOP_REASON):
        run_evaluator(output, [sys.executable, str(script)], {}, silence_limit_seconds=60,
                      slow_check_after_seconds=0.5, slow_check_every_seconds=0.2)
    marker = json.loads((output / "stop-reason.json").read_text())
    assert marker["reason"] == SLOW_STOP_REASON and marker["simulated_seconds"] == 0.01
    assert score_routes.stop_reason_of(output) == SLOW_STOP_REASON
    assert score_routes.chosen_attempt([output]) is None


@pytest.mark.skipif(sys.platform == "win32", reason="process groups are POSIX")
def test_stopping_an_exited_but_unreaped_leader_reaps_it():
    """macOS refuses to signal a group of zombies with EPERM, where Linux succeeds (WHAT_BROKE 2026-12-23)."""
    process = subprocess.Popen([sys.executable, "-c", "print('done')"], stdout=subprocess.PIPE, start_new_session=True)
    process.stdout.read()
    time.sleep(0.5)
    route_run.stop_process_group(process, grace_seconds=2)
    assert process.returncode == 0


@pytest.mark.skipif(sys.platform == "win32", reason="process groups are POSIX")
def test_a_user_stop_ends_the_run_without_an_error(tmp_path):
    (tmp_path / "user-stop.json").write_text("{}")
    command = [sys.executable, "-c", "print('tick', flush=True); import time; time.sleep(60)"]
    assert run_evaluator(tmp_path, command, {}) is False


@pytest.mark.skipif(sys.platform == "win32", reason="process groups are POSIX")
def test_stopping_a_group_kills_children_its_exited_leader_left_behind(tmp_path):
    """A leader that exits leaving a child must not leave the child running: on Savio such children kept their GPU
    memory and later routes in the same task ran out of it (2026-11-09)."""
    child = tmp_path / "child.pid"
    process = subprocess.Popen(["bash", "-c", f"sleep 60 & echo $! > {child}"], start_new_session=True)
    process.wait()
    pid = int(child.read_text())
    route_run.stop_process_group(process, grace_seconds=2)
    time.sleep(0.2)
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)
