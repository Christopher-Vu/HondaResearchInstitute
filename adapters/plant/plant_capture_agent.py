"""PlanT 2.0 (its repo's `PlanT/PlanT_agent.py`, unchanged) with the records the closed-loop Lane P discovery pool
needs (chris-plans EXECUTION-PLAN S0/S1):

- a front RGB camera that PlanT never reads (PlanT drives on object boxes), saved every HRI_FRAME_EVERY steps
  (default 20, one a second at 20 Hz) as a 640-px-wide PNG, `frames/<step>.png`, for the caption pipeline;
- `controls.jsonl`: one row per step with the ego's x, y, speed and the controls, so a failing rollout's failure
  step can be timed as `harness/failure_time.py` does (nearest approach to a located infraction);
- `collisions.json`: every collision with the step it happened after.

Everything is written under $HRI_OUT. The camera matches PlanT's own visualisation camera (the garage config's
position and field of view, 1024x512) and is downscaled to 640x320 before saving.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import carla
import numpy as np
from PIL import Image
from PlanT_agent import PlanTAgent
from srunner.scenariomanager.carla_data_provider import CarlaDataProvider

EVERY = int(os.environ.get("HRI_FRAME_EVERY", "20"))
SIZE = (640, 320)


def get_entry_point() -> str:
    return "PlanTCaptureAgent"


class PlanTCaptureAgent(PlanTAgent):
    def setup(self, path_to_conf_file: str, route_index: Any = None, traffic_manager: Any = None) -> None:
        super().setup(path_to_conf_file, route_index, traffic_manager)
        self.hri_out = Path(os.environ["HRI_OUT"])
        (self.hri_out / "frames").mkdir(parents=True, exist_ok=True)
        self.hri_trace = (self.hri_out / "controls.jsonl").open("w")
        self.hri_step = 0
        self.hri_collisions: list[dict[str, Any]] = []
        self.hri_collision_sensor = None

    def sensors(self) -> list[dict[str, Any]]:
        if EVERY == 0:  # no frames: no camera, so CARLA can run -nullrhi (evaluation, where only outcomes count)
            return super().sensors()
        c = self.config
        return super().sensors() + [{
            "type": "sensor.camera.rgb", "x": c.camera_pos[0], "y": c.camera_pos[1], "z": c.camera_pos[2],
            "roll": c.camera_rot_0[0], "pitch": c.camera_rot_0[1], "yaw": c.camera_rot_0[2],
            "width": 1024, "height": 512, "fov": c.camera_fov, "id": "hri_front"}]

    def run_step(self, input_data: Any, timestamp: float, sensors: Any = None) -> Any:
        control = super().run_step(input_data, timestamp, sensors)
        hero = CarlaDataProvider.get_hero_actor()
        if self.hri_collision_sensor is None and hero is not None:
            world = CarlaDataProvider.get_world()
            blueprint = world.get_blueprint_library().find("sensor.other.collision")
            self.hri_collision_sensor = world.spawn_actor(blueprint, carla.Transform(), attach_to=hero)
            self.hri_collision_sensor.listen(self._hri_collision)
        location = hero.get_location() if hero is not None else None
        row = {"step": self.hri_step, "simulation_seconds": timestamp,
               "x": None if location is None else location.x, "y": None if location is None else location.y,
               "speed_metres_per_second": float(input_data["speed"][1]["speed"]),
               "throttle": float(control.throttle), "steer": float(control.steer), "brake": float(control.brake)}
        self.hri_trace.write(json.dumps(row) + "\n")
        self.hri_trace.flush()  # the pool job may kill a hung evaluator; keep every step written so far
        if EVERY and self.hri_step % EVERY == 0 and "hri_front" in input_data:
            try:
                bgra = np.asarray(input_data["hri_front"][1])
                Image.fromarray(np.ascontiguousarray(bgra[:, :, 2::-1])).resize(SIZE, Image.BILINEAR).save(
                    self.hri_out / "frames" / f"{self.hri_step:06d}.png")
            except Exception as error:  # a frame fault is logged and never ends the drive
                print(f"frame save failed at step {self.hri_step}: {type(error).__name__}: {error}", flush=True)
        self.hri_step += 1
        return control

    def _hri_collision(self, event: Any) -> None:
        self.hri_collisions.append({"step": self.hri_step, "frame": event.frame, "other": event.other_actor.type_id})

    def destroy(self, results: Any = None) -> None:
        if self.hri_collision_sensor is not None and self.hri_collision_sensor.is_alive:
            self.hri_collision_sensor.stop()
            self.hri_collision_sensor.destroy()
        (self.hri_out / "collisions.json").write_text(json.dumps(self.hri_collisions))
        self.hri_trace.close()
        super().destroy(results)
