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

Round 2 (plan v2 3.3) adds two classes, used by the spec kinds of the same names. The expert sees vehicles and
walkers, and static props only when a scenario registers them, so both use vehicles and register nothing:
  AuthoredRoadBlock (road_block): one parked vehicle per driving lane of the road, both directions, `distance` metres
    after the trigger, each turned `yaw` degrees from its lane (less if it would not fit), so no lane is free. The
    expert stops behind it; 8 s after the car comes within 15 m the vehicles are removed and the route goes on.
    Parameters: distance, blueprints (';'-separated, drawn per lane in order), yaw.
  AuthoredSlowLead (slow_lead): a vehicle `distance` metres ahead in the car's lane drives at `speed` km/h for
    `drive` metres and is then removed. The expert follows it (it overtakes only registered scenario types).
    Parameters: distance, blueprint, speed, drive.
"""
import math

import carla
import py_trees

from srunner.scenariomanager.carla_data_provider import CarlaDataProvider
from srunner.scenariomanager.scenarioatomics.atomic_behaviors import (ActorDestroy, BasicAgentBehavior,
                                                                      HandBrakeVehicle, Idle, ScenarioTimeout,
                                                                      WaitForever)
from srunner.scenariomanager.scenarioatomics.atomic_criteria import CollisionTest, ScenarioTimeoutTest
from srunner.scenariomanager.scenarioatomics.atomic_trigger_conditions import (InTriggerDistanceToLocation,
                                                                               InTriggerDistanceToVehicle)
from srunner.scenarios.basic_scenario import BasicScenario
from srunner.scenarios.route_obstacles import ParkedObstacle, ParkedObstacleTwoWays, get_value_parameter
from srunner.tools.background_manager import ChangeOppositeBehavior, LeaveSpaceInFront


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


class AuthoredRoadBlock(BasicScenario):
    def __init__(self, world, ego_vehicles, config, randomize=False, debug_mode=False, criteria_enable=True,
                 timeout=180):
        self._world, self._map, self.timeout = world, CarlaDataProvider.get_map(), timeout
        self._distance = get_value_parameter(config, 'distance', float, 60)
        self._blueprints = get_value_parameter(config, 'blueprints', str, 'vehicle.carlamotors.firetruck').split(';')
        self._yaw = get_value_parameter(config, 'yaw', float, 90)
        self._trigger_distance, self._stop_time, self._scenario_timeout = 15, 8, 240
        super().__init__("AuthoredRoadBlock", ego_vehicles, config, world, debug_mode, criteria_enable=criteria_enable)

    def _lanes(self, wp):
        """Every driving lane of the road at wp, the car's own lane first."""
        lanes, seen = [wp], {wp.lane_id}
        for step in ('get_left_lane', 'get_right_lane'):
            nxt = getattr(wp, step)()
            while nxt is not None and nxt.lane_type == carla.LaneType.Driving and nxt.lane_id not in seen:
                lanes.append(nxt)
                seen.add(nxt.lane_id)
                # past the centre line, 'left' and 'right' swap: keep walking away from the car's lane
                nxt = getattr(nxt, step)() if nxt.lane_id * wp.lane_id > 0 else \
                    getattr(nxt, 'get_right_lane' if step == 'get_left_lane' else 'get_left_lane')()
        return lanes

    def _initialize_actors(self, config):
        start = self._map.get_waypoint(config.trigger_points[0].location)
        wp = start.next(self._distance)[0]
        for k, lane in enumerate(self._lanes(wp)):
            bp = self._blueprints[k % len(self._blueprints)]
            # Spawn along the lane first (a vehicle turned across overlaps the next lane and blocks its spawn; smoke
            # job 43150357), retrying 1 m further on as _Cluster does, then turn it as far as its own lane allows.
            actor = None
            for _ in range(10):
                actor = CarlaDataProvider.request_new_actor(bp, carla.Transform(
                    lane.transform.location + carla.Location(z=0.3), lane.transform.rotation),
                    rolename='scenario no lights')
                if actor is not None:
                    break
                lane = lane.next(1.0)[0]
            if actor is None:
                for a in self.other_actors:
                    CarlaDataProvider.remove_actor_by_id(a.id)
                raise ValueError(f"couldn't spawn {bp} in lane {lane.lane_id}")
            ext, yaw = actor.bounding_box.extent, abs(self._yaw)
            across = lambda a: 2 * (ext.x * abs(math.sin(math.radians(a))) + ext.y * abs(math.cos(math.radians(a))))
            while yaw > 0 and across(yaw) > lane.lane_width - 0.2:
                yaw = max(0.0, yaw - 5)
            actor.set_transform(carla.Transform(lane.transform.location + carla.Location(z=0.3), carla.Rotation(
                yaw=lane.transform.rotation.yaw + math.copysign(yaw, self._yaw))))
            actor.apply_control(carla.VehicleControl(hand_brake=True))
            self.other_actors.append(actor)

    def _create_behavior(self):
        root = py_trees.composites.Sequence(name="AuthoredRoadBlock")
        if self.route_mode:
            root.add_child(LeaveSpaceInFront(self._distance + 10))
            root.add_child(ChangeOppositeBehavior(active=False))
        main = py_trees.composites.Parallel(policy=py_trees.common.ParallelPolicy.SUCCESS_ON_ONE)
        main.add_child(ScenarioTimeout(self._scenario_timeout, self.config.name))
        wait = py_trees.composites.Sequence(name="Approach and wait")
        wait.add_child(InTriggerDistanceToVehicle(self.other_actors[0], self.ego_vehicles[0], self._trigger_distance))
        wait.add_child(Idle(self._stop_time))
        main.add_child(wait)
        root.add_child(main)
        for actor in self.other_actors:
            root.add_child(ActorDestroy(actor))
        if self.route_mode:
            root.add_child(ChangeOppositeBehavior(active=True))
        return root

    def _create_test_criteria(self):
        criteria = [ScenarioTimeoutTest(self.ego_vehicles[0], self.config.name)]
        if not self.route_mode:
            criteria.append(CollisionTest(self.ego_vehicles[0]))
        return criteria

    def __del__(self):
        self.remove_all_actors()


class AuthoredSlowLead(BasicScenario):
    def __init__(self, world, ego_vehicles, config, randomize=False, debug_mode=False, criteria_enable=True,
                 timeout=180):
        self._world, self._map, self.timeout = world, CarlaDataProvider.get_map(), timeout
        self._distance = get_value_parameter(config, 'distance', float, 40)
        self._blueprint = get_value_parameter(config, 'blueprint', str, 'vehicle.lincoln.mkz_2020')
        self._speed = get_value_parameter(config, 'speed', float, 15)
        self._drive = get_value_parameter(config, 'drive', float, 120)
        self._scenario_timeout = 240
        super().__init__("AuthoredSlowLead", ego_vehicles, config, world, debug_mode, criteria_enable=criteria_enable)

    def _initialize_actors(self, config):
        start = self._map.get_waypoint(config.trigger_points[0].location)
        wp = start.next(self._distance)[0]
        actor = CarlaDataProvider.request_new_actor(self._blueprint, carla.Transform(
            wp.transform.location + carla.Location(z=0.3), wp.transform.rotation))
        if actor is None:
            raise ValueError(f"couldn't spawn {self._blueprint}")
        self.other_actors.append(actor)
        self._target = wp.next(self._drive)[0].transform.location

    def _create_behavior(self):
        root = py_trees.composites.Sequence(name="AuthoredSlowLead")
        if self.route_mode:
            root.add_child(LeaveSpaceInFront(self._distance + 10))
        main = py_trees.composites.Parallel(policy=py_trees.common.ParallelPolicy.SUCCESS_ON_ONE)
        main.add_child(ScenarioTimeout(self._scenario_timeout, self.config.name))
        # As the stock HazardAtSideLane: the driving branch never ends by itself (BasicAgentBehavior's terminate
        # touches the actor, so it must be stopped while the actor exists; smoke job 43150357), and the scenario
        # ends when the vehicle reaches its target.
        drive = py_trees.composites.Sequence(name="Slow drive")
        drive.add_child(BasicAgentBehavior(self.other_actors[0], self._target, target_speed=self._speed))
        drive.add_child(HandBrakeVehicle(self.other_actors[0], 1))
        drive.add_child(WaitForever())
        main.add_child(drive)
        main.add_child(InTriggerDistanceToLocation(self.other_actors[0], self._target, 5))
        root.add_child(main)
        root.add_child(ActorDestroy(self.other_actors[0]))
        return root

    def _create_test_criteria(self):
        criteria = [ScenarioTimeoutTest(self.ego_vehicles[0], self.config.name)]
        if not self.route_mode:
            criteria.append(CollisionTest(self.ego_vehicles[0]))
        return criteria

    def __del__(self):
        self.remove_all_actors()
