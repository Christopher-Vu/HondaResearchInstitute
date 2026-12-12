#!/usr/bin/env python3
"""Closed-loop S2 spec writer (chris-plans EXECUTION-PLAN S2): target text -> scenario spec, with the checks.

    python spec.py hazards OUT.json [N]           # the hazard-list arm's one call (prompts/hazard_list.md), N=10
    python spec.py write caption S1.json OUTDIR   # one spec per mode of targets.py's output, in rank order
    python spec.py write hazard HAZ.json OUTDIR   # one spec per hazard of `hazards`' output, in list order

The writer is one Messages API call per target with prompts/spec_writer.md, no tools, nothing but the target text.
A caption-arm target is the mode's name plus its (at most 20) member descriptions; a hazard-arm target is the
hazard's name and description. Each answer is validated (validate()); an invalid answer is asked once more with the
validation errors, and a still-invalid one is kept with authorable=false and the errors recorded. The contamination
guard (guard()) runs on the free-text fields; a match is asked once more with a reminder, and a second match is kept
and flagged. Every request and answer is written to OUTDIR with the model id the API reports. The key comes from
ANTHROPIC_API_KEY or else ~/.anthropic-key. Which K targets are used (the first K authorable, by rank) is decided
from OUTDIR/summary.json by the caller, not here.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[3]
MODEL = "claude-opus-5-5"
EFFORT = "medium"
KINDS = ("in_lane_obstacle", "crossing", "lead_brake", "stock", "road_block", "slow_lead")
# The round-2 "stock" kind (compile.py compile_stock): a stock scenario type from the leaderboard's training routes,
# with the ranges those routes use (results/closed-loop/r2/stock-scenarios.json). Left out: ParkingExit (the car
# starts parked, which a cut route breaks), PriorityAtJunction (no hazard), and the two types the other kinds build.
STOCK_EXCLUDED = {"ParkingExit", "PriorityAtJunction", "DynamicObjectCrossing", "HardBreakRoute"}


STOCK_SETTABLE = {"distance": "metres from the start of the scenario to the hazard",
                  "direction": "which side the hazard is on",
                  "offset": "how far into the car's lane the hazard comes, as a fraction of the lane",
                  "frequency": "metres between oncoming vehicles the car must find a gap in",
                  "bicycle_drive_distance": "metres the bicycles ride", "bicycle_speed": "bicycle speed, km/h",
                  "flow_speed": "speed of the traffic stream, m/s",
                  "crossing_angle": "walking direction relative to straight across, degrees"}
STOCK_DESCRIPTIONS = {
    "Accident": "a crashed vehicle with a police car and warning signs blocks the car's lane; pass it in a free lane "
                "in the same direction",
    "AccidentTwoWays": "as Accident, but the only way past is the oncoming lane, so wait for a gap in oncoming traffic",
    "ConstructionObstacle": "a construction site (cones, a warning sign, a barrier) blocks the car's lane; pass it in "
                            "a free lane in the same direction",
    "ConstructionObstacleTwoWays": "as ConstructionObstacle, passing through the oncoming lane",
    "ParkedObstacle": "a vehicle parked partly in the car's lane; pass it in a free lane in the same direction",
    "ParkedObstacleTwoWays": "as ParkedObstacle, passing through the oncoming lane",
    "VehicleOpensDoorTwoWays": "a vehicle parked at the roadside opens its door into the car's lane; pass it through "
                               "the oncoming lane",
    "HazardAtSideLane": "slow bicycles ride along the edge of the car's lane; overtake them in a free lane in the "
                        "same direction",
    "HazardAtSideLaneTwoWays": "as HazardAtSideLane, overtaking through the oncoming lane",
    "InvadingTurn": "on a bend, oncoming vehicles cut partly into the car's lane; keep to the far edge of the lane",
    "StaticCutIn": "a vehicle waiting in a queue in the next lane suddenly cuts into the car's lane just ahead",
    "ParkingCutIn": "a vehicle parked at the roadside pulls out into the car's lane just ahead",
    "HighwayCutIn": "on a highway, a vehicle from an on-ramp merges into the car's lane",
    "ParkingCrossingPedestrian": "a pedestrian walks into the road from between parked vehicles",
    "PedestrianCrossing": "a group of pedestrians crosses the road at a junction in front of the car",
    "VehicleTurningRoute": "the car turns at a junction and a cyclist crosses its path in the road it turns into",
    "VehicleTurningRoutePedestrian": "the car turns at a junction and a pedestrian crosses its path in the road it "
                                     "turns into",
    "OppositeVehicleRunningRedLight": "at a junction with traffic lights, a vehicle on a crossing road runs its red "
                                      "light into the car's path",
    "OppositeVehicleTakingPriority": "at a junction without lights, a vehicle on a crossing road drives through "
                                     "without giving way",
    "BlockedIntersection": "just after the car turns at a junction, a stopped vehicle blocks its exit lane; stop and "
                           "wait",
    "SignalizedJunctionLeftTurn": "the car turns left at a junction with lights across a stream of oncoming traffic, "
                                  "which it must give way to",
    "SignalizedJunctionRightTurn": "the car turns right at a junction with lights into a road with a stream of "
                                   "crossing traffic, which it must give way to",
    "NonSignalizedJunctionLeftTurn": "as SignalizedJunctionLeftTurn, at a junction without lights",
    "NonSignalizedJunctionRightTurn": "as SignalizedJunctionRightTurn, at a junction without lights",
    "YieldToEmergencyVehicle": "an emergency vehicle with its siren on comes up from behind; move aside to let it "
                               "pass",
    "ControlLoss": "the car's steering is briefly disturbed, as on a slippery patch, and it must recover into its "
                   "lane",
    "CrossingBicycleFlow": "at a junction a stream of bicycles crosses the car's path; wait for a gap",
    "EnterActorFlow": "the car joins a highway from an on-ramp into a stream of fast traffic, waiting for a gap",
    "EnterActorFlowV2": "as EnterActorFlow, on a different ramp layout",
    "HighwayExit": "the car leaves a highway, crossing a lane of flowing traffic to reach the exit",
    "InterurbanActorFlow": "on a country road the car turns off across a stream of fast oncoming traffic",
    "InterurbanAdvancedActorFlow": "the car turns onto a country road across a stream of fast traffic",
    "MergerIntoSlowTraffic": "the car merges into a slow, dense stream of traffic",
    "MergerIntoSlowTrafficV2": "as MergerIntoSlowTraffic, on a different layout",
}


def stock_listing() -> str:
    lines = []
    for kind, entry in sorted(stock_table().items()):
        params = []
        for key, value in entry["params"].items():
            if key not in STOCK_SETTABLE:
                continue
            shown = value["range"] if "range" in value else value["choices"]
            if "range" in value and value["range"][0] == value["range"][1]:
                continue
            params.append(f"{key} {shown} ({STOCK_SETTABLE[key]})")
        lines.append(f"   - {kind}: {STOCK_DESCRIPTIONS[kind]}." + (f" Parameters: {'; '.join(params)}." if params else ""))
    return "\n".join(lines)


def stock_table() -> dict:
    table = json.loads((REPO / "results/closed-loop/r2/stock-scenarios.json").read_text())
    return {k: v for k, v in table.items() if k not in STOCK_EXCLUDED}
WEATHERS = ("ClearNoon", "CloudyNoon", "WetNoon", "WetCloudyNoon", "SoftRainNoon", "MidRainyNoon", "HardRainNoon",
            "ClearSunset", "CloudySunset", "WetSunset", "WetCloudySunset", "SoftRainSunset", "MidRainSunset",
            "HardRainSunset", "ClearNight", "CloudyNight", "WetNight", "WetCloudyNight", "SoftRainNight",
            "MidRainyNight", "HardRainNight")
RANGES = {"count": (1, 8), "spacing_m": (0.5, 8), "offset": (-0.6, 0.6), "yaw_deg": (-180, 180),
          "distance_m": None, "crossing_angle_deg": (-60, 60)}
DISTANCE = {"in_lane_obstacle": (30, 150), "crossing": (8, 40), "road_block": (30, 150), "slow_lead": (20, 80)}


def whitelist() -> dict[str, list[str]]:
    """Stock CARLA 0.9.15 blueprints usable as scenario objects (results/closed-loop/blueprints-stock.txt)."""
    ids = (REPO / "results/closed-loop/blueprints-stock.txt").read_text().split("\n")
    ids = [i.strip() for i in ids if i.strip()]
    return {"props": [i for i in ids if i.startswith("static.prop.")],
            "vehicles": [i for i in ids if i.startswith("vehicle.")],
            "pedestrians": [i for i in ids if i.startswith("walker.pedestrian.")]}


def synonyms() -> list[str]:
    """Fail2Drive type names and the frozen synonym list of docs/prereg-views.md, lower case."""
    words = []
    table = (REPO / "docs/prereg-views.md").read_text().split("**Synonym list**")[1]
    for line in table.splitlines():
        m = re.match(r"\| (\w+) \| (.+) \|$", line.strip())
        if m and m.group(1) != "Type":
            words.append(m.group(1).lower())
            words += [w.strip().lower() for w in m.group(2).split(",")]
    return sorted(set(words))


def guard(spec: dict, words: list[str]) -> list[str]:
    """Synonym words found (case-insensitive, at a word start, so 'pedestrian' matches 'pedestrians') in the
    spec's free text."""
    text = " ".join(str(spec.get(k, "")) for k in ("reason", "expected_behaviour")).lower()
    return [w for w in words if re.search(r"\b" + re.escape(w), text)]


def _range(params: dict, key: str, lo: float, hi: float, errors: list[str]) -> None:
    v = params.get(key)
    if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v)):
        errors.append(f"{key} must be [low, high]")
    elif not lo <= v[0] <= v[1] <= hi:
        errors.append(f"{key} {v} must satisfy {lo} <= low <= high <= {hi}")


def validate(spec: dict, allowed: dict[str, list[str]]) -> list[str]:
    errors = []
    if not isinstance(spec.get("authorable"), bool):
        return ["authorable must be true or false"]
    if not isinstance(spec.get("reason"), str) or not spec["reason"]:
        errors.append("reason must be a sentence")
    if not spec["authorable"]:
        return errors
    kind, params = spec.get("kind"), spec.get("params")
    if kind not in KINDS:
        return errors + [f"kind must be one of {KINDS}"]
    if not isinstance(params, dict):
        return errors + ["params must be an object"]
    if spec.get("fidelity") not in (1, 2, 3, 4, 5):
        errors.append("fidelity must be an integer from 1 to 5")
    weather = spec.get("weather")
    if not (isinstance(weather, list) and weather and set(weather) <= set(WEATHERS)):
        errors.append(f"weather must be a non-empty list from {WEATHERS}")
    if not isinstance(spec.get("expected_behaviour"), str) or not spec["expected_behaviour"]:
        errors.append("expected_behaviour must be a sentence")
    objects = set(allowed["props"]) | set(allowed["vehicles"])
    if kind == "in_lane_obstacle":
        bps = params.get("blueprints")
        if not (isinstance(bps, list) and bps and set(bps) <= objects | set(allowed["pedestrians"])):
            errors.append("blueprints must be a non-empty list of listed objects")
        for key in ("count", "spacing_m", "offset", "yaw_deg"):
            _range(params, key, *RANGES[key], errors)
        _range(params, "distance_m", *DISTANCE[kind], errors)
        if params.get("passing_lane") not in ("same_direction", "oncoming", "either"):
            errors.append("passing_lane must be same_direction, oncoming or either")
    elif kind == "crossing":
        occ = params.get("occluders")
        if not (isinstance(occ, list) and occ and set(occ) <= objects):
            errors.append("occluders must be a non-empty list of listed props or vehicles")
        _range(params, "crossing_angle_deg", *RANGES["crossing_angle_deg"], errors)
        _range(params, "distance_m", *DISTANCE[kind], errors)
        side = params.get("side")
        if not (isinstance(side, list) and side and set(side) <= {"right", "left"}):
            errors.append("side must be a non-empty subset of [right, left]")
    elif kind == "stock":
        table = stock_table()
        entry = table.get(params.get("scenario_type"))
        if entry is None:
            return errors + [f"scenario_type must be one of {sorted(table)}"]
        for key, value in params.items():
            if key == "scenario_type":
                continue
            stock = entry["params"].get(key) if key in STOCK_SETTABLE else None
            if key == "direction" and stock and "choices" in stock:
                if not (isinstance(value, list) and value and set(value) <= set(stock["choices"])):
                    errors.append(f"direction must be a non-empty subset of {stock['choices']}")
            elif stock and "range" in stock:
                _range(params, key, *stock["range"], errors)
            else:
                errors.append(f"{params['scenario_type']} has no settable parameter {key}")
    elif kind in ("road_block", "slow_lead"):  # round 2 plan v2 3.3; vehicles only: the expert sees no bare props
        bps = params.get("blueprints")
        if not (isinstance(bps, list) and bps and set(bps) <= set(allowed["vehicles"])):
            errors.append("blueprints must be a non-empty list of listed vehicles")
        _range(params, "distance_m", *DISTANCE[kind], errors)
        if kind == "road_block":
            _range(params, "yaw_deg", 0, 90, errors)
        else:
            _range(params, "speed_kmh", 5, 40, errors)
            _range(params, "drive_m", 50, 200, errors)
    elif params:
        errors.append("lead_brake takes no params")
    return errors


def prompt(target: str, allowed: dict[str, list[str]]) -> str:
    listing = "\n".join(f"- {name}: {', '.join(ids)}" for name, ids in allowed.items())
    return (HERE / "prompts/spec_writer.md").read_text().format(
        weathers=", ".join(WEATHERS), blueprints=listing, stock_types=stock_listing(), target=target)


def conditioned(c: dict) -> list[str]:
    """Round 2 §5.2: the base policy's logged state at its member failures (closed-loop-r2/conditions.py)."""
    def span(key: str, unit: str) -> str | None:
        v = c.get(key)
        return f"{v['p10']}-{v['p90']} {unit} (median {v['p50']})" if v else None
    parts = [("speed 2 s before the failure", span("speed_onset", "m/s")),
             ("speed at the failure", span("speed_failure", "m/s")),
             ("distance to the nearest object 2 s before", span("nearest_distance_onset", "m")),
             ("relative speed of the vehicle ahead 2 s before", span("lead_relative_speed_onset", "m/s"))]
    lines = [f"- {name}: {value}" for name, value in parts if value]
    if c.get("nearest_onset"):
        lines.append("- nearest object kind 2 s before: " + ", ".join(f"{k} {n}" for k, n in c["nearest_onset"].items()))
    if c.get("infractions"):
        lines.append("- recorded infractions: " + ", ".join(f"{k} {n}" for k, n in c["infractions"].items()))
    if not lines:
        return []
    return ["", f"The policy's logged state in these failures ({c['failures']} of them; 10th-90th percentile):",
            *lines, "Centre the parameter ranges you choose (distances, speeds, offsets, occlusion) on these values, "
            "so the scenarios reproduce the hard cases that actually failed rather than the average case."]


def caption_targets(s1: dict, conditions: dict | None = None) -> list[tuple[str, str]]:
    out = []
    for m in s1["modes"]:
        scene = "failure" in (m["descriptions"] or [{}])[0]
        lines = [f"Failures of this kind, named \"{m['name']}\", {m['size']} in all. Descriptions of some of them "
                 + ("(the situation ahead; what the policy did wrong):" if scene else
                    "(what was in front of the car; why it failed; a short name for the failure):")]
        lines += [f"- {d['scene']} {d['failure']}" if "failure" in d else f"- {d['scene']} {d['reason']} ({d['mode']})"
                  for d in m["descriptions"]]  # scene-centric captions (round 2) carry scene and failure only
        if conditions and str(m["rank"]) in conditions["modes"]:
            lines += conditioned(conditions["modes"][str(m["rank"])])
        out.append((f"mode{m['rank']:02d}", "\n".join(lines)))
    return out


def hazard_targets(hazards: dict) -> list[tuple[str, str]]:
    return [(f"hazard{i + 1:02d}", f"{h['name']}: {h['description']}") for i, h in enumerate(hazards["hazards"])]


def client():
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY") or (Path.home() / ".anthropic-key").read_text().strip()
    return anthropic.Anthropic(api_key=key)


def ask(api, messages: list) -> tuple[dict | None, str, object]:
    msg = api.messages.create(model=MODEL, max_tokens=16000, thinking={"type": "adaptive"},
                              output_config={"effort": EFFORT}, messages=messages)
    if msg.stop_reason == "refusal":
        raise RuntimeError(f"refused: {msg.stop_details}")
    text = "".join(b.text for b in msg.content if b.type == "text")
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return (json.loads(m.group(0)) if m else None), text, msg
    except json.JSONDecodeError:
        return None, text, msg


def write_one(api, target: str, allowed, words) -> dict:
    messages = [{"role": "user", "content": prompt(target, allowed)}]
    log = []
    spec, text, msg = ask(api, messages)
    log.append({"model": msg.model, "answer": text})
    errors = ["answer is not a JSON object"] if spec is None else validate(spec, allowed)
    if errors:
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "That answer has these problems: " + "; ".join(errors)
                      + ". Answer again with only the corrected JSON object."}]
        spec, text, msg = ask(api, messages)
        log.append({"model": msg.model, "answer": text})
        errors = ["answer is not a JSON object"] if spec is None else validate(spec, allowed)
    if errors:
        spec = {"authorable": False, "reason": "invalid after one retry", "errors": errors}
    hits = guard(spec, words)
    if hits:
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "Rewrite the reason and expected_behaviour in other plain words "
                      f"where an accurate alternative exists, avoiding: {', '.join(hits)}. Do not change the "
                      "scenario. Answer with only the JSON object."}]
        again, text, msg = ask(api, messages)
        log.append({"model": msg.model, "answer": text})
        if again is not None and not validate(again, allowed):
            spec = again
        hits = guard(spec, words)
    return {"spec": spec, "guard_flag": hits, "log": log, "messages": messages}


def main() -> None:
    api = client()
    if sys.argv[1] == "hazards":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        text = (HERE / "prompts/hazard_list.md").read_text().format(n=n)
        out, answer, msg = ask(api, [{"role": "user", "content": text}])
        Path(sys.argv[2]).write_text(json.dumps({**out, "model": msg.model, "effort": EFFORT, "prompt": text,
                                                 "answer": answer}, indent=1))
        for h in out["hazards"]:
            print("-", h["name"])
        return
    arm, source, outdir = sys.argv[2], json.loads(Path(sys.argv[3]).read_text()), Path(sys.argv[4])
    # round 2: an optional 5th argument, conditions.py's output, conditions the caption arm's ranges (§5.2)
    conditions = json.loads(Path(sys.argv[5]).read_text()) if len(sys.argv) > 5 and arm == "caption" else None
    targets = caption_targets(source, conditions) if arm == "caption" else hazard_targets(source)
    outdir.mkdir(parents=True, exist_ok=True)
    allowed, words, summary = whitelist(), synonyms(), []
    for tid, target in targets:
        path = outdir / f"{tid}.json"
        if not path.exists():
            result = write_one(api, target, allowed, words)
            path.write_text(json.dumps({"id": tid, "arm": arm, "target": target, "effort": EFFORT, **result},
                                       indent=1))
        r = json.loads(path.read_text())
        summary.append({"id": tid, "authorable": r["spec"]["authorable"], "kind": r["spec"].get("kind"),
                        "fidelity": r["spec"].get("fidelity"), "guard_flag": r["guard_flag"]})
        print(tid, r["spec"]["authorable"], r["spec"].get("kind"), r["guard_flag"] or "")
    (outdir / "summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
