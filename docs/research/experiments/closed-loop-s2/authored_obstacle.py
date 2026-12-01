"""Authored in-lane obstacle for closed-loop S2 (chris-plans EXECUTION-PLAN S2), written in our repo.

A cluster of 1-N stock CARLA 0.9.15 actors (static props, parked vehicles, or walkers standing still) blocks the
ego's lane `distance` metres after the trigger point. It runs inside a job-local copy of the stock autopilot
scenario_runner tree (srunner/scenarios/ is globbed for classes), and it subclasses the stock ParkedObstacle so the
behaviour tree, timeout and background-traffic handling are the stock ones. Only the actors differ.

The expert (PDM-Lite) changes lane only for scenario types it finds by name in CarlaDataProvider.active_scenarios,
so the cluster registers as 'ParkedObstacle' (free same-direction lane beside it) or 'ParkedObstacleTwoWays'
(oncoming lane beside it), with the first and last actor along the lane so the expert's shift covers all of them.

Route XML parameters (all from the compiler, which samples them from a spec's ranges):
  distance        metres from the trigger to the first actor
  direction       'right' or 'left': the side of the lane the cluster sits on; the expert passes on the other side
  blueprints      ';'-separated blueprint ids, one per actor, in order along the lane
  spacing         metres of gap between consecutive actors' bounding boxes
  offset          lateral position as a fraction of half the lane width, toward `direction` (0 = lane centre)
  yaw             degrees added to the lane heading for every actor, reduced per actor (5-degree steps) until the
                  actor's width across the lane fits in the lane
  frequency       (TwoWays only) oncoming flow interval, as in the stock class
"""
import math

import carla

from srunner.scenariomanager.carla_data_provider import CarlaDataProvider
from srunner.scenarios.route_obstacles import ParkedObstacle, ParkedObstacleTwoWays, get_value_parameter


class _Cluster:
    def _read_cluster(self, config):
        self._blueprints = get_value_parameter(config, 'blueprints', str, 'static.prop.trafficwarning').split(';')
        self._spacing = get_value_parameter(config, 'spacing', float, 2.0)
        self._offset = max(-0.6, min(0.6, get_value_parameter(config, 'offset', float, 0.0)))
        self._yaw = get_value_parameter(config, 'yaw', float, 0.0)

    def _transform(self, wp, yaw):
        side = wp.transform.get_right_vector()
        if self._direction == 'left':
            side *= -1
        shift = self._offset * wp.lane_width / 2
        return carla.Transform(wp.transform.location + carla.Location(x=shift * side.x, y=shift * side.y, z=0.3),
                               carla.Rotation(pitch=0, yaw=wp.transform.rotation.yaw + yaw, roll=0))

    def _place(self, wp, blueprint):
        """(actor, waypoint it stands on, its half-length along the lane), or None if nothing spawns within 10 m.
        A blocked spot (the previous actor, a kerb) is retried 1 m further on."""
        for _ in range(10):
            actor = CarlaDataProvider.request_new_actor(blueprint, self._transform(wp, self._yaw),
                                                        rolename='scenario no lights')
            if actor is not None:
                break
            wp = self._move_waypoint_forward(wp, 1.0)
        else:
            return None
        if blueprint.startswith('vehicle.'):
            actor.apply_control(carla.VehicleControl(hand_brake=True))
        else:
            actor.set_simulate_physics(False)
        # Turn the actor toward the lane heading until its width across the lane fits in the lane: a container or
        # truck at 85 degrees closes the road and no expert can pass it (solvability job 42418560, route 13).
        ext, yaw = actor.bounding_box.extent, abs(self._yaw)
        across = lambda a: ext.x * abs(math.sin(math.radians(a))) + ext.y * abs(math.cos(math.radians(a)))
        while yaw > 0 and across(yaw) > wp.lane_width / 2:
            yaw = max(0.0, yaw - 5)
        yaw = math.copysign(yaw, self._yaw)
        if yaw != self._yaw:
            actor.set_transform(self._transform(wp, yaw))
        along = ext.x * abs(math.cos(math.radians(yaw))) + ext.y * abs(math.sin(math.radians(yaw)))
        return actor, wp, along

    def _initialize_actors(self, config):
        self._starting_wp = self._map.get_waypoint(config.trigger_points[0].location)
        wp = self._move_waypoint_forward(self._starting_wp, self._distance)
        actors, ahead = [], 0.0
        for k, blueprint in enumerate(self._blueprints):
            if k:  # spacing is the gap between bounding boxes; 1 m stands in for this actor's half-length
                wp = self._move_waypoint_forward(wp, ahead + self._spacing + 1.0)
            placed = self._place(wp, blueprint)
            if placed is None:
                # Leave no unregistered actor behind: the expert would not pass it (job 42418560, route 9).
                for actor in actors:
                    CarlaDataProvider.remove_actor_by_id(actor.id)
                raise ValueError(f"couldn't spawn {blueprint}")
            actor, wp, ahead = placed
            actors.append(actor)
            if not k:
                self._vehicle_wp = wp
        self.other_actors.extend(actors)
        self._end_wp = self._move_waypoint_forward(wp, self._end_distance)

        side_lane_wp = self._vehicle_wp.get_left_lane() if self._direction == 'right' else self._vehicle_wp.get_right_lane()
        if side_lane_wp is None:
            raise ValueError("no lane beside the obstacle to pass in")
        two_ways = side_lane_wp.lane_id * self._vehicle_wp.lane_id < 0
        if two_ways != isinstance(self, ParkedObstacleTwoWays):
            raise ValueError(f"{type(self).__name__} placed where the passing lane is "
                             f"{'oncoming' if two_ways else 'same-direction'}")
        name = 'ParkedObstacleTwoWays' if two_ways else 'ParkedObstacle'
        CarlaDataProvider.active_scenarios.append(
            (name, [actors[0], actors[-1], self._direction, False, 1e9, 1e9, False]))


class AuthoredObstacle(_Cluster, ParkedObstacle):
    def __init__(self, world, ego_vehicles, config, randomize=False, debug_mode=False, criteria_enable=True,
                 timeout=180):
        self._read_cluster(config)
        super().__init__(world, ego_vehicles, config, randomize, debug_mode, criteria_enable, timeout)


class AuthoredObstacleTwoWays(_Cluster, ParkedObstacleTwoWays):
    def __init__(self, world, ego_vehicles, config, randomize=False, debug_mode=False, criteria_enable=True,
                 timeout=180):
        self._read_cluster(config)
        super().__init__(world, ego_vehicles, config, randomize, debug_mode, criteria_enable, timeout)
