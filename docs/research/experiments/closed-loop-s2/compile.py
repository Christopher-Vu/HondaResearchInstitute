#!/usr/bin/env python3
"""Closed-loop S2 compiler (chris-plans EXECUTION-PLAN S2): one scenario spec -> N leaderboard 2.0 route files.

    python compile.py SPEC.json OUT_DIR N SEED TOWN [TOWN ...]
    python compile.py STOCK_SPEC.json OUT_DIR N SEED train|dev      # the round-2 "stock" kind (compile_stock)

Runs with no simulator: the maps are read from the stock CARLA build's OpenDRIVE files ($CARLA_ROOT, the carla
module on PYTHONPATH). Each variant draws, from Random(SEED*100003 + i): a town, the spec's parameters, a weather
preset, and a place on that town's roads where the scenario fits:
  - in_lane_obstacle: a driving lane with no junction over the obstacle's whole length plus 60 m, and a driving
    lane on its left the expert passes in (same direction or oncoming, as the spec allows); class AuthoredObstacle
    or AuthoredObstacleTwoWays (authored_obstacle.py), direction 'right' (passing on the left).
  - crossing: a lane with no junction for the crossing distance plus 20 m and a sidewalk on the chosen side; the
    stock DynamicObjectCrossing with the occluder as blocker_model.
  - lead_brake: a lane with no junction for 120 m; the stock HardBreakRoute (stops the traffic in front).
  - road_block: a lane with no junction for the distance plus 40 m; AuthoredRoadBlock, one vehicle per driving lane.
  - slow_lead: a lane with no junction for the distance plus the drive plus 20 m; AuthoredSlowLead.
The route starts 60-120 m before the trigger (it may cross junctions to get there), passes the trigger and the
scenario's end point, and ends 40 m later. Each file holds one route, numbered 0, named <OUT_DIR name>_v<variant>.xml; OUT_DIR/
variants.json records every draw. Town13 is refused (Fail2Drive's town, EXECUTION-PLAN S2).
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path
from xml.sax.saxutils import quoteattr

import carla

WEATHER_KEYS = ("cloudiness", "precipitation", "precipitation_deposits", "wind_intensity", "sun_azimuth_angle",
                "sun_altitude_angle", "fog_density", "fog_distance", "fog_falloff", "wetness")
_maps: dict = {}


def town_map(town: str):
    if town == "Town13":
        raise SystemExit("Town13 is Fail2Drive's town: never author there")
    if town not in _maps:
        root = Path(os.environ["CARLA_ROOT"]) / "CarlaUE4/Content/Carla/Maps"
        xodr = next(p for p in root.rglob(f"{town}.xodr"))
        m = carla.Map(town, xodr.read_text())
        lanes = [w for w in m.generate_waypoints(4.0) if w.lane_type == carla.LaneType.Driving and not w.is_junction]
        _maps[town] = (m, lanes)
    return _maps[town]


def clear_ahead(wp, length: float):
    """The waypoint `length` metres ahead along the same lane, or None if a junction or a fork comes first."""
    step, done = 2.0, 0.0
    while done < length:
        nxt = wp.next(step)
        if len(nxt) != 1 or nxt[0].is_junction:
            return None
        wp, done = nxt[0], done + step
    return wp


def walk(wp, length: float, forward: bool):
    """`length` metres along the lane, through junctions (first branch), for the route's ends."""
    for _ in range(int(length // 5)):
        nxt = wp.next(5.0) if forward else wp.previous(5.0)
        if not nxt:
            break
        wp = nxt[0]
    return wp


def passing_lane(wp):
    """'same_direction' or 'oncoming' for a driving lane on the left of wp, else None."""
    left = wp.get_left_lane()
    if left is None or left.lane_type != carla.LaneType.Driving:
        return None
    return "same_direction" if left.lane_id * wp.lane_id > 0 else "oncoming"


def has_sidewalk(wp, side: str) -> bool:
    for _ in range(6):
        wp = wp.get_right_lane() if side == "right" else wp.get_left_lane()
        if wp is None:
            return False
        if wp.lane_type == carla.LaneType.Sidewalk:
            return True
    return False


def _side_lanes(wp):
    """The other driving lanes of the road at wp, as authored_obstacle.AuthoredRoadBlock walks them."""
    seen = {wp.lane_id}
    for step in ("get_left_lane", "get_right_lane"):
        nxt = getattr(wp, step)()
        while nxt is not None and nxt.lane_type == carla.LaneType.Driving and nxt.lane_id not in seen:
            seen.add(nxt.lane_id)
            yield nxt
            nxt = getattr(nxt, step)() if nxt.lane_id * wp.lane_id > 0 else \
                getattr(nxt, "get_right_lane" if step == "get_left_lane" else "get_left_lane")()


def draw(rng: random.Random, lo_hi, integer=False):
    lo, hi = lo_hi
    return rng.randint(int(lo), int(hi)) if integer else round(rng.uniform(lo, hi), 2)


def place(spec: dict, rng: random.Random, lanes: list, tries: int = 4000):
    """(trigger waypoint, scenario type, parameters, metres from trigger to the scenario's end) or None."""
    kind, p = spec["kind"], spec["params"]
    for _ in range(tries):
        wp = rng.choice(lanes)
        if kind == "in_lane_obstacle":
            count = draw(rng, p["count"], integer=True)
            spacing, distance = draw(rng, p["spacing_m"]), draw(rng, p["distance_m"])
            length = distance + (count - 1) * spacing
            end = clear_ahead(wp, length + 60)
            if end is None:
                continue
            first = clear_ahead(wp, distance)
            lane = passing_lane(first)
            if lane is None or p["passing_lane"] not in ("either", lane) or passing_lane(end) != lane:
                continue
            params = {"distance": distance, "direction": "right", "spacing": spacing,
                      "blueprints": ";".join(rng.choice(p["blueprints"]) for _ in range(count)),
                      "offset": draw(rng, p["offset"]), "yaw": draw(rng, p["yaw_deg"])}
            return wp, "AuthoredObstacleTwoWays" if lane == "oncoming" else "AuthoredObstacle", params, length + 60
        if kind == "crossing":
            distance, side = draw(rng, p["distance_m"]), rng.choice(p["side"])
            if clear_ahead(wp, distance + 20) is None or not has_sidewalk(clear_ahead(wp, distance), side):
                continue
            angle = draw(rng, p["crossing_angle_deg"])
            return wp, "DynamicObjectCrossing", {"distance": distance, "direction": side, "crossing_angle": angle,
                                                 "blocker_model": rng.choice(p["occluders"])}, distance + 20
        if kind == "lead_brake":
            if clear_ahead(wp, 120) is not None:
                return wp, "HardBreakRoute", {}, 120
        if kind == "road_block":
            distance = draw(rng, p["distance_m"])
            if clear_ahead(wp, distance + 40) is None:
                continue
            lanes = 1 + sum(1 for _ in _side_lanes(clear_ahead(wp, distance)))
            return wp, "AuthoredRoadBlock", {"distance": distance, "yaw": draw(rng, p["yaw_deg"]),
                                             "blueprints": ";".join(rng.choice(p["blueprints"]) for _ in range(lanes))
                                             }, distance + 40
        if kind == "slow_lead":
            distance, drive = draw(rng, p["distance_m"]), draw(rng, p["drive_m"])
            if clear_ahead(wp, distance + drive + 20) is None:
                continue
            return wp, "AuthoredSlowLead", {"distance": distance, "drive": drive, "speed": draw(rng, p["speed_kmh"]),
                                            "blueprint": rng.choice(p["blueprints"])}, distance + drive + 20
    return None


def stock_placements(kind: str, split: str) -> list:
    """(long route, scenario) for every placement of `kind` in the leaderboard's training routes outside Town13 (all
    in Town12), on the split's roads: every 5th long route in file order (18 of 90) is "dev", the rest "train", so
    dev variants drive roads no training variant uses. STOCK_ROUTES names the file (default: SimLingo's leaderboard
    copy, routes_training.xml)."""
    import xml.etree.ElementTree as ET
    path = Path(os.environ.get("STOCK_ROUTES", Path(__file__).resolve().parents[4]
                               / ".runtime/simlingo/leaderboard/data/routes_training.xml"))
    routes = [r for r in ET.parse(path).getroot().iter("route") if r.get("town") != "Town13"]
    return [(route, s) for i, route in enumerate(routes) if (i % 5 == 0) == (split == "dev")
            for s in route.iter("scenario") if s.get("type") == kind]


def compile_stock(spec: dict, out: Path, n: int, seed: int, split: str) -> list[dict]:
    """The round-2 "stock" kind (round-2 brief §5.3): variant i takes a random stock placement of the spec's type
    (optionally only those whose direction is in the spec's list), redraws each numeric parameter the spec gives
    within its range, keeps every other element of the placement, draws the weather, and cuts the long route from
    the last waypoint at least 60-120 m before the trigger to the first one at least 40 m past the hazard."""
    import copy
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "adapters/simlingo"))
    from cut_routes import cut_bounds, cut_route, required_tail_m, trigger_of
    from pilot_routes import waypoints
    p = dict(spec["params"])
    kind, directions = p.pop("scenario_type"), p.pop("direction", None)
    pool = [(r, s) for r, s in stock_placements(kind, split)
            if directions is None or (s.find("direction") is not None and s.find("direction").get("value") in directions)]
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for i in range(n):
        rng = random.Random(seed * 100003 + i)
        for _ in range(50):
            route, scenario = rng.choice(pool)
            scenario = copy.deepcopy(scenario)
            drawn = {key: draw(rng, lo_hi) for key, lo_hi in p.items()}
            for key, value in drawn.items():
                element = scenario.find(key)
                if element is None:
                    element = ET.SubElement(scenario, key)
                element.set("value", str(value))
            points = waypoints(route)
            bounds = cut_bounds(points, trigger_of(scenario), rng.uniform(60, 120), required_tail_m(scenario, 40))
            if bounds is not None:
                break
        else:
            records.append({"variant": i, "placed": False})
            continue
        cut = cut_route(route, scenario, bounds, 0)
        weather = rng.choice(spec["weather"])
        holder = cut.find("weathers")
        if holder is not None:
            cut.remove(holder)
        cut.insert(0, ET.fromstring(f"<weathers>{weather_xml(weather)}</weathers>"))
        name = f"{out.name}_v{i:04d}"
        (out / f"{name}.xml").write_text(f"<routes>{ET.tostring(cut, encoding='unicode')}</routes>\n")
        records.append({"variant": i, "town": route.get("town"), "placed": True, "file": f"{name}.xml",
                        "type": kind, "source_route": route.get("id"), "weather": weather, "params": drawn})
    (out / "variants.json").write_text(json.dumps(records, indent=1))
    return records


def weather_xml(name: str) -> str:
    w = getattr(carla.WeatherParameters, name)
    attrs = " ".join(f'{k}="{getattr(w, k):.1f}"' for k in WEATHER_KEYS)
    return "".join(f'<weather route_percentage="{pct}" {attrs} />' for pct in ("0", "100"))


def route_xml(town: str, weather: str, points: list, trigger, stype: str, params: dict) -> str:
    pos = "".join(f'<position x="{q.x:.1f}" y="{q.y:.1f}" z="{q.z:.1f}" />' for q in points)
    t = trigger.transform
    extra = "".join(f"<{k} value={quoteattr(str(v))} />" for k, v in params.items())
    return (f'<routes><route id="0" town="{town}"><weathers>{weather_xml(weather)}</weathers>'
            f"<waypoints>{pos}</waypoints><scenarios><scenario name=\"{stype}_1\" type=\"{stype}\">"
            f'<trigger_point x="{t.location.x:.1f}" y="{t.location.y:.1f}" z="{t.location.z:.1f}" '
            f'yaw="{t.rotation.yaw:.1f}" />{extra}</scenario></scenarios></route></routes>\n')


def compile_spec(spec: dict, out: Path, n: int, seed: int, towns: list[str]) -> list[dict]:
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for i in range(n):
        rng = random.Random(seed * 100003 + i)
        town = rng.choice(towns)
        m, lanes = town_map(town)
        found = place(spec, rng, lanes)
        if found is None:
            records.append({"variant": i, "town": town, "placed": False})
            continue
        trigger, stype, params, span = found
        weather = rng.choice(spec["weather"])
        start = walk(trigger, rng.uniform(60, 120), forward=False)
        after = clear_ahead(trigger, span)
        end = walk(after, 40, forward=True)
        points = [w.transform.location for w in (start, trigger, after, end)]
        name = f"{out.name}_v{i:04d}"  # unique stems: collectors name route folders and logs by it
        (out / f"{name}.xml").write_text(route_xml(town, weather, points, trigger, stype, params))
        records.append({"variant": i, "town": town, "placed": True, "file": f"{name}.xml", "type": stype,
                        "weather": weather, "params": params,
                        "route_m": round(sum(a.distance(b) for a, b in zip(points, points[1:])), 1)})
    (out / "variants.json").write_text(json.dumps(records, indent=1))
    return records


if __name__ == "__main__":
    spec_file, out_dir, n, seed, towns = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), \
        sys.argv[5:]
    spec = json.loads(Path(spec_file).read_text())
    spec = spec.get("spec", spec)
    if not spec.get("authorable"):
        raise SystemExit(f"{spec_file} is not authorable")
    if spec["kind"] == "stock":  # the stock routes are all Town12; the one TOWN argument is the split, train or dev
        if towns not in (["train"], ["dev"]):
            raise SystemExit("a stock spec takes one split argument, train or dev, in place of towns")
        recs = compile_stock(spec, out_dir, n, seed, towns[0])
        print(f"{sum(r['placed'] for r in recs)}/{n} placed")
    else:
        recs = compile_spec(spec, out_dir, n, seed, towns)
        print(f"{sum(r['placed'] for r in recs)}/{n} placed;", {t: sum(r['town'] == t for r in recs) for t in towns})
