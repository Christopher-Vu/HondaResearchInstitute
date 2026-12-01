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
  spacing         metres between consecutive actors
  offset          lateral position as a fraction of half the lane width, toward `direction` (0 = lane centre)
  yaw             degrees added to the lane heading for every actor
  frequency       (TwoWays only) oncoming flow interval, as in the stock class
"""
import carla

from srunner.scenariomanager.carla_data_provider import CarlaDataProvider
from srunner.scenarios.route_obstacles import ParkedObstacle, ParkedObstacleTwoWays, get_value_parameter


class _Cluster:
    def _read_cluster(self, config):
        self._blueprints = get_value_parameter(config, 'blueprints', str, 'static.prop.trafficwarning').split(';')
        self._spacing = get_value_parameter(config, 'spacing', float, 2.0)
        self._offset = max(-0.6, min(0.6, get_value_parameter(config, 'offset', float, 0.0)))
        self._yaw = get_value_parameter(config, 'yaw', float, 0.0)

    def _place(self, wp, blueprint):
        side = wp.transform.get_right_vector()
        if self._direction == 'left':
            side *= -1
        shift = self._offset * wp.lane_width / 2
        transform = carla.Transform(
            wp.transform.location + carla.Location(x=shift * side.x, y=shift * side.y, z=0.3),
            carla.Rotation(pitch=0, yaw=wp.transform.rotation.yaw + self._yaw, roll=0))
        actor = CarlaDataProvider.request_new_actor(blueprint, transform, rolename='scenario no lights')
        if actor is None:
            raise ValueError(f"couldn't spawn {blueprint}")
        if blueprint.startswith('vehicle.'):
            actor.apply_control(carla.VehicleControl(hand_brake=True))
        else:
            actor.set_simulate_physics(False)
        return actor

    def _initialize_actors(self, config):
        self._starting_wp = self._map.get_waypoint(config.trigger_points[0].location)
        self._vehicle_wp = self._move_waypoint_forward(self._starting_wp, self._distance)
        wp, actors = self._vehicle_wp, []
        for k, blueprint in enumerate(self._blueprints):
            if k:
                wp = self._move_waypoint_forward(wp, self._spacing)
            actors.append(self._place(wp, blueprint))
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
