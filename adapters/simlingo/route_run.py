"""Run one Bench2Drive route with SimLingo against an already running CARLA server.

Shared by the Mac launcher (`run_local.py`) and the Savio launcher (`run_savio.py`).
Both use the same repository layout under `.runtime/` and `checkpoints/`.
"""
from __future__ import annotations

import json
import os
import random
import re
import signal
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from artifacts import ROOT, load_manifest, sha256

SOURCE = ROOT / ".runtime/simlingo"
BASE_MODEL = ROOT / ".runtime/InternVL2-1B"
CHECKPOINT = ROOT / "checkpoints/simlingo/checkpoints/epoch=013.ckpt/pytorch_model.pt"
ROUTES = SOURCE / "leaderboard/data/bench2drive220.xml"
# 0.9.15 and its patch builds, such as Fail2Drive's "0.9.15.2-dirty"; the version is recorded with each run.
CARLA_0915 = re.compile(r"^0\.9\.15(\.\d+)?(-[\w.]+)?$")
AGENT = ROOT / "adapters/simlingo/visible_agent.py"
VALID_OUTCOMES = {"Completed", "Perfect", "Failed - Agent timed out",
                  "Failed - Agent deviated from the route", "Failed - Agent got blocked"}
RUN_ORDER_SEED = 0
# Every run before simulator.debug_level existed used 2, which draws route markers into the camera (WHAT_BROKE 2026-11-03).
DEFAULT_DEBUG_LEVEL = 2
NO_SCENARIO = "none"
# Leaderboard and scenario-runner trees a config can name in simulator.benchmark. Fail2Drive's ships its 17 unseen
# scenarios and connects to a running server itself, so it takes no --external-server patch; fail2drive-compat.patch
# drops its pkg_resources version check, as SimLingo's Bench2Drive copy does.
BENCHMARKS = {"bench2drive": SOURCE / "Bench2Drive", "fail2drive": ROOT / ".runtime/fail2drive-src"}
FAIL2DRIVE_REVISION = "bceb18afb7d62e06e990739e013e750d92ad7a88"
FAIL2DRIVE_PATCH = ROOT / "adapters/simlingo/patches/fail2drive-compat.patch"
# The Fail2Drive track's second policy (docs/prd-fail2drive.md, F6): Fail2Drive's own TransFuser++ code, run under
# Fail2Drive's benchmark only, from the checkpoint its README names (huggingface.co/SimonGer/TFv5, all_towns).
POLICIES = ("simlingo", "tfpp", "uniad")
TFPP_AGENT = ROOT / "adapters/tfpp/tfpp_agent.py"
TFPP_CHECKPOINT = ROOT / ".runtime/tfpp-ckpt"
TFPP_WEIGHTS = "model_0030_0.pth"
# The third policy (docs/prd-discovery-sprint.md §7): Bench2DriveZoo's UniAD-Base, also under Fail2Drive's benchmark.
# Its agent imports itself as the package `Bench2DriveZoo`, so the clone's parent goes on the path.
UNIAD_AGENT = ROOT / "adapters/uniad/uniad_agent.py"
UNIAD_ZOO_PARENT = ROOT / ".runtime"
UNIAD_CONFIG = UNIAD_ZOO_PARENT / "Bench2DriveZoo/adzoo/uniad/configs/stage2_e2e/base_e2e_b2d.py"
UNIAD_WEIGHTS = ROOT / ".runtime/uniad-ckpt/uniad_base_b2d.pth"
POLICY_WEIGHTS = {"tfpp": TFPP_CHECKPOINT / TFPP_WEIGHTS, "uniad": UNIAD_WEIGHTS}


@dataclass(frozen=True)
class Ports:
    rpc: int
    traffic_manager: int


def routes_file(config: dict[str, Any] | None = None) -> Path:
    """The routes file the config's `route.routes_file` names, else the pinned Bench2Drive-220 file."""
    configured = ((config or {}).get("route") or {}).get("routes_file")
    return ROOT / configured if configured else ROUTES


def configured_route_ids(config: dict[str, Any]) -> list[str]:
    """The config's `routes`, else every id in the manifest its `route.manifest` names."""
    if "routes" in config:
        return list(config["routes"])
    manifest = json.loads((ROOT / config["route"]["manifest"]).read_text())
    return [entry["id"] for entry in manifest]


def run_order(route_ids: list[str]) -> list[str]:
    """Route ids in a fixed shuffled order, so a route's role never lines up with array task, start time or node."""
    shuffled = list(route_ids)
    random.Random(RUN_ORDER_SEED).shuffle(shuffled)
    return shuffled


def route_from_xml(route_id: str, config: dict[str, Any] | None = None) -> dict[str, str]:
    path = routes_file(config)
    selected = ET.parse(path).find(f".//route[@id='{route_id}']")
    if selected is None:
        raise ValueError(f"Route {route_id} is not in {'the pinned routes file' if path == ROUTES else path}")
    return {"id": route_id, "town": str(selected.get("town")), "scenario": scenario_type(selected)}


def scenario_type(route: ET.Element) -> str:
    """The route's first authored scenario; NO_SCENARIO for a road with none, such as a Fail2Drive base twin."""
    scenario = route.find("scenarios/scenario")
    return NO_SCENARIO if scenario is None else str(scenario.get("type"))


def check_route(config: dict[str, Any]) -> None:
    selected = ET.parse(routes_file(config)).find(f".//route[@id='{config['route']['id']}']")
    if selected is None or selected.get("town") != config["route"]["town"]:
        raise ValueError("The configured route is missing or its town differs from the routes file")
    if scenario_type(selected) != config["route"]["scenario"]:
        raise ValueError("The authored scenario does not match the config")


def check_external_server_patch() -> None:
    patch = ROOT / load_manifest()["source"]["benchmark_patch"]
    subprocess.run(["git", "-C", str(SOURCE), "apply", "--reverse", "--check", str(patch)], check=True)


def wait_for_server(port: int, seconds: float = 90,
                    server: subprocess.Popen[Any] | None = None) -> dict[str, str]:
    import carla

    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if server is not None and server.poll() is not None:
            raise RuntimeError(f"CARLA exited with code {server.returncode} before accepting clients; "
                               "inspect server.log")
        try:
            client = carla.Client("localhost", port)
            client.set_timeout(2)
            version = client.get_server_version()
            client.get_world().get_map()
            if not CARLA_0915.match(version):
                raise ValueError(f"Expected CARLA 0.9.15; server reports {version}")
            return {"server": version, "client": client.get_client_version()}
        except RuntimeError:
            time.sleep(1)
    raise TimeoutError(f"CARLA did not become ready within {seconds:.0f} seconds; inspect server.log")


def benchmark_root(simulator: dict[str, Any]) -> Path:
    """The tree `simulator.benchmark` names (default Bench2Drive); Fail2Drive's must sit at its pinned revision."""
    name = simulator.get("benchmark", "bench2drive")
    if name not in BENCHMARKS:
        raise ValueError(f"simulator.benchmark must be one of {sorted(BENCHMARKS)}, not {name!r}")
    return BENCHMARKS[name]


def check_benchmark(simulator: dict[str, Any]) -> None:
    root = benchmark_root(simulator)
    if root == BENCHMARKS["fail2drive"]:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True,
                              text=True).stdout.strip()
        if head != FAIL2DRIVE_REVISION:
            raise RuntimeError(f"{root} is at {head}, expected {FAIL2DRIVE_REVISION}")
        subprocess.run(["git", "-C", str(root), "apply", "--reverse", "--check", str(FAIL2DRIVE_PATCH)], check=True)


def policy_name(config: dict[str, Any]) -> str:
    name = (config.get("policy") or {}).get("name", "simlingo")
    if name not in POLICIES:
        raise ValueError(f"Unknown policy {name!r}; expected one of {POLICIES}")
    if name != "simlingo" and (config.get("simulator") or {}).get("benchmark") != "fail2drive":
        raise ValueError(f"{name} runs under Fail2Drive's leaderboard only, so it needs simulator.benchmark: fail2drive")
    return name


def verify_weights(config: dict[str, Any]) -> dict[str, Any]:
    """A non-SimLingo checkpoint's hash must match the config's `policy.ckpt_sha256`, as SimLingo's does its manifest."""
    policy = policy_name(config)
    weights = POLICY_WEIGHTS[policy]
    found = sha256(weights)
    if found != config["policy"]["ckpt_sha256"]:
        raise RuntimeError(f"{weights} has sha256 {found}, and the config names {config['policy']['ckpt_sha256']}")
    return {"policy": policy, "weights": str(weights), "sha256": found}


def policy_environment(output: Path, device: str, carla_pythonapi: Path,
                       visible: bool, extra: dict[str, str], benchmark: Path = BENCHMARKS["bench2drive"],
                       policy: str = "simlingo") -> dict[str, str]:
    values = os.environ.copy()
    if policy == "tfpp":
        # Its team_code shares module names (config, model, data) with SimLingo's, so SimLingo's tree stays off the
        # path; adapters/simlingo supplies world_state. Without SAVE_PATH its agent writes no debug logs.
        values.pop("SAVE_PATH", None)
        paths = [benchmark / "team_code", ROOT / "adapters/simlingo", benchmark / "leaderboard",
                 benchmark / "scenario_runner", carla_pythonapi]
        values.update({"SIMLINGO_EVIDENCE": str(output), "PYGAME_HIDE_SUPPORT_PROMPT": "1", "WORK_DIR": str(benchmark),
                       "SCENARIO_RUNNER_ROOT": str(benchmark / "scenario_runner"),
                       "PYTHONPATH": os.pathsep.join(map(str, paths))})
        values.update(extra)
        return values
    if policy == "uniad":
        values.pop("SAVE_PATH", None)
        paths = [UNIAD_ZOO_PARENT, ROOT / "adapters/simlingo", benchmark / "leaderboard", benchmark / "scenario_runner",
                 carla_pythonapi]
        values.update({"SIMLINGO_EVIDENCE": str(output), "UNIAD_ZOO_PARENT": str(UNIAD_ZOO_PARENT),
                       "PYGAME_HIDE_SUPPORT_PROMPT": "1", "WORK_DIR": str(benchmark),
                       "SCENARIO_RUNNER_ROOT": str(benchmark / "scenario_runner"),
                       "PYTHONPATH": os.pathsep.join(map(str, paths))})
        values.update(extra)
        return values
    paths = [SOURCE, SOURCE / "team_code", benchmark / "leaderboard", benchmark / "scenario_runner", carla_pythonapi]
    values.update({
        "HF_HUB_OFFLINE": "1", "SIMLINGO_DEVICE": device,
        "SIMLINGO_BASE_MODEL": str(BASE_MODEL), "SIMLINGO_EVIDENCE": str(output),
        "SIMLINGO_VISIBLE": "1" if visible else "0", "PYGAME_HIDE_SUPPORT_PROMPT": "1",
        "WORK_DIR": str(SOURCE), "SCENARIO_RUNNER_ROOT": str(benchmark / "scenario_runner"),
        "SAVE_PATH": str(output) + "/", "PYTHONPATH": os.pathsep.join(map(str, paths)),
    })
    values.update(extra)
    return values


def agent_and_capture_environment(capture_every: int | None, token_layers: list[int] | None = None,
                                  policy: str = "simlingo") -> tuple[Path, dict[str, str]]:
    """The capture agent records Step 3 activations each step and replay inputs every Nth step, plus every
    driving-query token at `token_layers` (PRD 12.2's per-token SAE input). TransFuser++'s agent always captures,
    with no tokens or replay inputs."""
    if policy == "tfpp":
        if token_layers:
            raise ValueError("The TransFuser++ agent captures no per-token activations; drop capture_token_layers")
        return TFPP_AGENT, {"SIMLINGO_CAPTURE_EVERY": str(capture_every or 0)}
    if policy == "uniad":
        if token_layers:
            raise ValueError("The UniAD agent captures no per-token activations; drop capture_token_layers")
        return UNIAD_AGENT, {"SIMLINGO_CAPTURE_EVERY": str(capture_every or 0)}
    if not capture_every:
        return AGENT, {}
    environment = {"SIMLINGO_CAPTURE_EVERY": str(capture_every)}
    if token_layers:
        environment["SIMLINGO_TOKEN_LAYERS"] = ",".join(map(str, token_layers))
    return AGENT.with_name("capture_agent.py"), environment


def route_environment(config: dict[str, Any]) -> dict[str, str]:
    """The configured route's own agent settings: a layer knock-out and a chase camera from the config, if it
    names them, and a camera fault from its manifest entry, if it has one."""
    knockout = {"SIMLINGO_ABLATE": json.dumps(config["ablate"])} if config.get("ablate") else {}
    if config.get("chase_every"):
        knockout["SIMLINGO_CHASE_EVERY"] = str(config["chase_every"])
    if config.get("profile"):
        knockout["SIMLINGO_PROFILE"] = "1"
    manifest = (config.get("route") or {}).get("manifest")
    if not manifest:
        return knockout
    route_id = str(config["route"]["id"])
    entry = next((entry for entry in json.loads((ROOT / manifest).read_text()) if str(entry["id"]) == route_id), {})
    fault = (entry.get("sensor") or {}).get("camera_fault")
    return knockout | ({"SIMLINGO_CAMERA_FAULT": json.dumps(fault)} if fault else {})


def debug_level(simulator: dict[str, Any]) -> int:
    """Above 0 the evaluator draws route markers that the policy's camera sees, so the setting must not fail silently."""
    if "debug" in simulator:
        raise ValueError("simulator.debug is not read; the key is simulator.debug_level")
    return simulator.get("debug_level", DEFAULT_DEBUG_LEVEL)


def agent_config(policy: str) -> str:
    """What the evaluator hands the agent's setup(): UniAD's agent splits `<model config>+<weights>` on the '+'."""
    if policy == "tfpp":
        return str(TFPP_CHECKPOINT)
    if policy == "uniad":
        return f"{UNIAD_CONFIG}+{UNIAD_WEIGHTS}"
    return str(CHECKPOINT) + "+agent"


def evaluator_command(output: Path, config: dict[str, Any], ports: Ports, cpu_threads: int,
                      agent: Path = AGENT) -> list[str]:
    root = benchmark_root(config["simulator"])
    evaluator = root / "leaderboard/leaderboard/leaderboard_evaluator.py"
    server = ["--external-server"] if root == BENCHMARKS["bench2drive"] else []
    bootstrap = ("import runpy,torch; "
                 f"torch.set_num_threads({cpu_threads}); "
                 f"runpy.run_path({str(evaluator)!r},run_name='__main__')")
    return [sys.executable, "-u", "-c", bootstrap, *server,
            "--host", "localhost", "--port", str(ports.rpc),
            "--traffic-manager-port", str(ports.traffic_manager),
            "--traffic-manager-seed", str(config["route"]["seed"]),
            "--timeout", str(config["simulator"]["timeout_seconds"]),
            "--debug", str(debug_level(config["simulator"])),
            "--routes", str(routes_file(config)), "--routes-subset", config["route"]["id"],
            "--agent", str(agent),
            "--agent-config", agent_config(policy_name(config)),
            "--checkpoint", str(output / "result.json"),
            "--debug-checkpoint", str(output / "live.txt")]


def expert_environment(output: Path, carla_pythonapi: Path) -> dict[str, str]:
    """PDM-Lite runs from its own leaderboard and scenario runner, which expose the scenario state it reads."""
    values = policy_environment(output, "cpu", carla_pythonapi, False, {"DATAGEN": "0"})
    values.pop("SAVE_PATH")  # the expert would otherwise write a data-collection folder
    trees = [SOURCE, SOURCE / "team_code", SOURCE / "leaderboard_autopilot", SOURCE / "scenario_runner_autopilot",
             carla_pythonapi]
    values.update({"PYTHONPATH": os.pathsep.join(map(str, trees)),
                   "SCENARIO_RUNNER_ROOT": str(SOURCE / "scenario_runner_autopilot"),
                   "LEADERBOARD_ROOT": str(SOURCE / "leaderboard_autopilot")})
    return values


def expert_command(output: Path, config: dict[str, Any], ports: Ports) -> list[str]:
    return [sys.executable, "-u", str(SOURCE / "leaderboard_autopilot/leaderboard/leaderboard_evaluator_local.py"),
            "--host", "localhost", "--port", str(ports.rpc),
            "--traffic-manager-seed", str(config["route"]["seed"]),
            "--timeout", str(config["simulator"]["timeout_seconds"]), "--debug", "0", "--track", "MAP",
            "--routes", str(routes_file(config)), "--routes-subset", config["route"]["id"],
            "--agent", str(SOURCE / "team_code/autopilot.py"), "--agent-config", str(routes_file(config)),
            "--checkpoint", str(output.resolve() / "result.json"), "--debug-checkpoint", str(output.resolve() / "live.txt")]


def stop_process_group(process: subprocess.Popen[Any], grace_seconds: float = 10) -> None:
    """Stop the whole group, even when its leader has already exited: children it left behind kept their GPU memory
    and made later routes in the same array task run out of it (docs/WHAT_BROKE.md, 2026-11-09)."""
    def signal_group(number: int) -> bool:
        try:
            os.killpg(process.pid, number)
            return True
        except ProcessLookupError:
            return False
        except PermissionError:
            # macOS answers EPERM, not success, for a group whose only members are zombies; reap the leader.
            if sys.platform != "darwin":
                raise
            process.wait(timeout=1)
            return False
    if not signal_group(signal.SIGTERM):
        process.poll()
        return
    deadline = time.monotonic() + grace_seconds
    while time.monotonic() < deadline and signal_group(0):
        process.poll()
        time.sleep(0.2)
    signal_group(signal.SIGKILL)
    process.wait()


class SilenceGuard:
    """Stops a process that has printed nothing for `limit` seconds.

    The evaluator prints every simulation step, even while the car stands still, so long silence
    means CARLA hung. On Savio one such route held its GPU idle for an hour (2026-10-08).
    """

    def __init__(self, process: subprocess.Popen[Any], limit: float) -> None:
        self.process, self.limit = process, limit
        self.last_output = time.monotonic()
        self.tripped = False
        self._done = threading.Event()
        self._thread = threading.Thread(target=self._watch, daemon=True)
        self._thread.start()

    def heard(self) -> None:
        self.last_output = time.monotonic()

    def _watch(self) -> None:
        while not self._done.wait(min(30.0, self.limit / 4)):
            if time.monotonic() - self.last_output > self.limit:
                self.tripped = True
                stop_process_group(self.process)
                return

    def close(self) -> None:
        self._done.set()
        self._thread.join(timeout=5)


SLOW_CHECK_AFTER_SECONDS = 600
SLOW_CHECK_EVERY_SECONDS = 60
MIN_REAL_TIME_FACTOR = 0.01
SLOW_STOP_REASON = "slow simulation"
STOP_REASON_FILE = "stop-reason.json"
TAIL_BYTES = 4096


def latest_simulation_seconds(controls: Path) -> float | None:
    """Simulated time of the newest complete line of `controls.jsonl`, or None when there is none yet."""
    try:
        with controls.open("rb") as handle:
            handle.seek(0, os.SEEK_END)
            handle.seek(max(0, handle.tell() - TAIL_BYTES))
            tail = handle.read().decode(errors="replace")
    except OSError:
        return None
    for line in reversed(tail.splitlines()):
        try:
            return float(json.loads(line)["simulation_seconds"])
        except (ValueError, KeyError, TypeError):
            continue
    return None


def too_slow(simulation_seconds: float | None, wall_seconds: float,
             check_after: float = SLOW_CHECK_AFTER_SECONDS, minimum: float = MIN_REAL_TIME_FACTOR) -> bool:
    """True when the route has run long enough to judge and simulates slower than `minimum` times real time.

    No `controls.jsonl` yet means the route is still loading, which the silence guard covers.
    """
    if simulation_seconds is None or wall_seconds < check_after:
        return False
    return simulation_seconds / wall_seconds < minimum


class SlowGuard:
    """Stops an evaluator whose simulation crawls: a route below `minimum` real-time factor after `check_after`.

    A crawling route is not silent, so the silence guard never fires; on Savio such routes held a GPU for the
    whole 3 h limit (`docs/infra/left-crossing-stall.md`). `clock` is injectable so tests need no real minutes.
    """

    def __init__(self, process: subprocess.Popen[Any], controls: Path, check_after: float = SLOW_CHECK_AFTER_SECONDS,
                 every: float = SLOW_CHECK_EVERY_SECONDS, minimum: float = MIN_REAL_TIME_FACTOR,
                 clock: Any = time.monotonic) -> None:
        self.process, self.controls = process, controls
        self.check_after, self.minimum, self.clock = check_after, minimum, clock
        self.first_control_at: float | None = None
        self.tripped = False
        self._done = threading.Event()
        self._thread = threading.Thread(target=self._watch, args=(every,), daemon=True)
        self._thread.start()

    def check(self) -> bool:
        """The clock starts at the first control row: a slow disk stretches loading, not simulation (WHAT_BROKE 2026-11-03)."""
        simulated = latest_simulation_seconds(self.controls)
        if simulated is None:
            return False
        if self.first_control_at is None:
            self.first_control_at = self.clock()
        return too_slow(simulated, self.clock() - self.first_control_at, self.check_after, self.minimum)

    def _watch(self, every: float) -> None:
        while not self._done.wait(every):
            if self.check():
                self.tripped = True
                stop_process_group(self.process)
                return

    def close(self) -> None:
        self._done.set()
        self._thread.join(timeout=5)


def record_slow_stop(output: Path, check_after: float, minimum: float) -> str:
    """Write the stop reason where the scorer and a reader can see it, and return the error message."""
    simulated = latest_simulation_seconds(output / "controls.jsonl")
    message = (f"Stopped for {SLOW_STOP_REASON}: under {minimum} real-time factor after {check_after:.0f} s "
               f"({simulated} simulated seconds); the route is listed for rerun, not scored")
    (output / STOP_REASON_FILE).write_text(json.dumps(
        {"reason": SLOW_STOP_REASON, "simulated_seconds": simulated, "minimum_real_time_factor": minimum,
         "checked_after_wall_seconds": check_after}, indent=2) + "\n")
    return message


def run_evaluator(output: Path, command: list[str], environment: dict[str, str],
                  silence_limit_seconds: float = 900, slow_check_after_seconds: float = SLOW_CHECK_AFTER_SECONDS,
                  slow_check_every_seconds: float = SLOW_CHECK_EVERY_SECONDS, cwd: Path = ROOT) -> bool:
    """Return False when the user stopped the run; raise when the evaluator failed, went silent or crawled."""
    process = subprocess.Popen(command, cwd=cwd, env=environment, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, start_new_session=True)
    guard = SilenceGuard(process, silence_limit_seconds)
    slow_guard = SlowGuard(process, output / "controls.jsonl", slow_check_after_seconds, slow_check_every_seconds)
    try:
        assert process.stdout is not None
        with (output / "evaluator.log").open("w") as log:
            for line in process.stdout:
                guard.heard()
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
                if (output / "user-stop.json").is_file():
                    return False
        exit_code = process.wait()
        if (output / "user-stop.json").is_file():
            return False
        if slow_guard.tripped:
            raise RuntimeError(record_slow_stop(output, slow_check_after_seconds, MIN_REAL_TIME_FACTOR))
        if guard.tripped:
            raise RuntimeError(f"The evaluator printed nothing for {silence_limit_seconds:.0f} s and was stopped; "
                               "inspect evaluator.log")
        if exit_code != 0:
            raise RuntimeError("The evaluator exited unsuccessfully; inspect evaluator.log")
        return True
    finally:
        guard.close()
        slow_guard.close()
        stop_process_group(process)


def summarize(output: Path, config: dict[str, Any], versions: dict[str, str],
              extra: dict[str, Any] | None = None) -> dict[str, Any]:
    result = json.loads((output / "result.json").read_text())
    records = result["_checkpoint"]["records"]
    if "Skipping scenario" in (output / "evaluator.log").read_text():
        raise RuntimeError("The authored scenario was skipped; this run is invalid")
    if result["entry_status"] != "Finished" or len(records) != 1:
        raise RuntimeError("Bench2Drive did not finish one valid route")
    status = records[0]["status"]
    if status not in VALID_OUTCOMES:
        raise RuntimeError(f"The route did not produce a valid driving outcome: {status}")
    controls = [json.loads(line) for line in (output / "controls.jsonl").read_text().splitlines()]
    if not any(row["model_inference"] and row["throttle"] > 0 for row in controls):
        raise RuntimeError("No model-driven throttle was recorded")
    meta = records[0]["meta"]
    report = {
        "scope": config["scope"], "config": config, "versions": versions,
        "integration_verified": True, "route_completed": status in {"Completed", "Perfect"},
        "model_steps": sum(row["model_inference"] for row in controls),
        "wall_seconds": meta["duration_system"], "simulated_seconds": meta["duration_game"],
        "real_time_factor": meta["duration_game"] / meta["duration_system"],
        "whole_stack_peak_vram": None, "infractions": records[0]["infractions"],
        "savio_verified": False, "fail2drive_custom_build_verified": False,
    }
    report.update(extra or {})
    (output / "readiness.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
