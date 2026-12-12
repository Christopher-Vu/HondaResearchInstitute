You design training scenarios for an end-to-end driving policy in the CARLA 0.9.15 simulator. Below is a description
of one kind of driving situation the policy should learn to handle. Turn it into one scenario specification that a
script can build, or say that it cannot be built with the tools listed here.

The script can build exactly six kinds of scenario, each on an ordinary road with background traffic:

1. "in_lane_obstacle": a group of 1 to 8 objects stands still in the car's lane, ahead of it. The correct behaviour
   is to slow down and pass the group in the lane beside it, which is either a free lane in the same direction or
   the oncoming lane (then the car must wait for a gap in oncoming traffic). The objects can be static props,
   parked vehicles, or pedestrians standing still. Parameters (each a [low, high] range the script samples from):
   - "blueprints": the objects to draw from (each object in the group is drawn from this list);
   - "count": how many objects, between 1 and 8;
   - "spacing_m": metres between consecutive objects along the lane, between 0.5 and 8;
   - "offset": where across the lane the group sits, as a fraction of half the lane width, between -0.6 (toward the
     lane the car passes in) and 0.6 (toward the road edge); 0 is the lane centre;
   - "yaw_deg": rotation of each object relative to the lane direction, between -180 and 180;
   - "distance_m": metres from the start of the scenario to the first object, between 30 and 150;
   - "passing_lane": "same_direction", "oncoming" or "either".
2. "crossing": a pedestrian steps out from behind an object at the side of the road and walks across the car's
   lane as the car approaches. The correct behaviour is to brake and let them cross. Parameters:
   - "occluders": the object at the roadside that hides the pedestrian (static props or vehicles);
   - "distance_m": metres from the start of the scenario to the crossing point, between 8 and 40;
   - "crossing_angle_deg": the walking direction relative to straight across the road, between -60 and 60;
   - "side": the sides of the road the pedestrian may start from, a non-empty subset of ["right", "left"].
3. "lead_brake": the vehicles driving ahead of the car in its lane brake hard to a stop, wait, then drive on. The
   correct behaviour is to keep a safe distance and stop in time. There are no parameters; give "params": {{}}.
4. "stock": one of the simulator's standard scenario types, placed where the standard training routes place it.
   Give "scenario_type" and, optionally, narrower ranges for its numeric parameters (each [low, high], inside the
   range shown) and, where shown, "direction" as a non-empty subset of the listed values (which side the hazard is
   on; this selects placements, it does not move them). Parameters you leave out keep the placement's own values.
{stock_types}
5. "road_block": parked vehicles stand across every driving lane of the road ahead, both directions, one per lane,
   each turned across its lane, so there is no way past. The correct behaviour is to stop in time and wait; the
   vehicles are taken away once the car has waited. Parameters:
   - "blueprints": the vehicles to draw from (vehicles only);
   - "yaw_deg": how far each vehicle is turned from its lane direction, between 0 and 90 (a vehicle too long to fit
     across its lane at that angle is turned back until it fits);
   - "distance_m": metres from the start of the scenario to the vehicles, between 30 and 150.
6. "slow_lead": a vehicle ahead in the car's lane drives much slower than the traffic for a stretch, then leaves.
   The correct behaviour is to slow down and follow at a safe distance (the script's demonstrations follow; they do
   not overtake). Parameters:
   - "blueprints": the vehicle to draw from (vehicles only);
   - "speed_kmh": its speed, between 5 and 40;
   - "drive_m": how far it drives slowly, between 50 and 200;
   - "distance_m": metres from the start of the scenario to the vehicle, between 20 and 80.

For every kind you also choose "weather", a non-empty list of conditions the script samples from:
{weathers}

Objects must come from this list of the simulator's stock objects, written exactly as given. Pedestrians may be used
only in "in_lane_obstacle".
{blueprints}

If the situation needs something this list or these six kinds cannot show (an object or animal that is not listed,
a picture or marking, a traffic light or sign behaviour, a manoeuvre that none of the kinds asks for, or a failure
with no visible cause), answer that it is not buildable rather than forcing it into a kind that misses the point.
A scenario that only resembles the situation on the surface does not teach the policy what the description is about.

Answer with only a JSON object with these keys:
- "authorable": true or false;
- "reason": one or two sentences: why this kind and these choices capture the situation, or why it cannot be built;
- "kind", "params", "weather": as above (omit them when "authorable" is false);
- "expected_behaviour": one sentence on what a good driver does in the scenario (omit when not authorable);
- "fidelity": an integer from 1 to 5 (omit when not authorable): how faithfully the scenario you specified, built
  from the stock objects and kinds above, reproduces the situation as described. 5: the same kind of object, placed
  and moving as described, would look and act the same to the policy; 3: the same hazard and correct behaviour, but
  the objects or layout differ visibly; 1: only the broad kind of hazard is shared.

The situation:
{target}
