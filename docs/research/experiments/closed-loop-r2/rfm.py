#!/usr/bin/env python3
"""Repairable failure mass, RFM (chris-plans round 2 plan v2 §2; CONFLICTS C53).

    python rfm.py rate ARMS.json ARM OUTDIR    # blind rater: every discovery failure's scene vs ARM's scenario list
    python rfm.py score ARMS.json OUTDIR       # RFM per arm from the rater answers -> OUTDIR/rfm.json

RFM of an arm = sum over its scenarios s of (fidelity_s / 5) * min(n_s / N, b_s): n_s of the N discovery-pool
failures are matched to s (each failure to its best-ranked match only), b_s is the share of the arm's frame budget s
gets. Equivalently, each matched failure counts fidelity/5, scaled down when s gets less budget than its failure
share. Fidelity is the spec writer's rating; a stock scenario drawn as itself (A4-rand) is rebuilt exactly, so 5.

The rater (spec.py's model and effort) sees only the failure's scene caption (not the failure text) and the arm's
scenarios as the simulator builds them (kind and parameters; not the spec's reasoning, which mentions failures),
under shuffled anonymous ids, 25 failures per call. A4-rand is rated once against the whole stock pool; its RFM is
the mean over 10,000 seeded draws of `draw` types (each failure goes to its best-ranked drawn type), and the arm's
own draw is the first. Answers are cached per call in OUTDIR/ARM/, so a rerun only asks what is missing.

ARMS.json: {"captions": DIR, "s1": S1.json, "arms": {name: {"specs": DIR, "budget": {spec_id: weight}} or
{"stock": true, "draw": k, "seed": n} or {"budget": {}}}}. Captions and specs stay off git; rfm.json holds numbers
and ids only.
"""
from __future__ import annotations

import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "closed-loop-s2"))
import spec  # noqa: E402

CHUNK = 25
DRAWS = 10_000
KIND_TEXT = {
    "in_lane_obstacle": "a group of objects stands still in the car's lane ahead (static props, parked vehicles or "
                        "pedestrians standing, as listed in blueprints); the car must slow and pass it in the lane "
                        "beside it, which is a free same-direction lane or the oncoming lane (passing_lane)",
    "crossing": "a pedestrian steps out from behind an object at the roadside (occluders) and walks across the car's "
                "lane as it approaches; the car must brake and let them cross",
    "lead_brake": "the vehicles ahead of the car in its lane brake hard to a stop, wait, then drive on; the car must "
                  "keep a safe distance and stop in time",
    "road_block": "parked vehicles stand across every lane of the road ahead (blueprints), turned across their "
                  "lanes, so there is no way past; the car must stop in time and wait",
    "slow_lead": "a vehicle ahead in the car's lane drives much slower than the traffic for a stretch (blueprints, "
                 "speed in km/h); the car must slow down and follow at a safe distance",
}
PROMPT = """You are matching driving situations to simulator training scenarios.

Each situation below describes what a camera on a car saw in the seconds before something went wrong. Each scenario
in the list is described by what the simulator builds.

For each situation, give the ids of the scenarios that rebuild the same situation: the same kind of hazard (what it
is and what it does), in the same kind of road setting, calling for the same response from the car, so that
practising that scenario is practising this situation. A scenario with a different hazard, or with the same hazard
but needing a different response, does not count. Rank matches best first, and give an empty list when none match.

Scenarios:
{items}

Situations:
{situations}

Answer with only a JSON object mapping every situation id to its list of scenario ids."""


def items(arm: dict) -> dict[str, dict]:
    """Scenario id -> {"text", "fidelity"} as the simulator builds it."""
    if arm.get("stock"):
        out = {}
        for kind, entry in spec.stock_table().items():
            ranges = {k: v.get("range", v.get("choices")) for k, v in entry["params"].items()
                      if k in spec.STOCK_SETTABLE}
            out[kind] = {"text": f"{spec.STOCK_DESCRIPTIONS[kind]}. Parameters: {json.dumps(ranges)}", "fidelity": 5}
        return out
    out = {}
    for sid in arm["budget"]:
        s = json.loads((Path(arm["specs"]) / f"{sid}.json").read_text())["spec"]
        params = {k: v for k, v in s["params"].items() if k != "scenario_type"}
        what = spec.STOCK_DESCRIPTIONS[s["params"]["scenario_type"]] if s["kind"] == "stock" else KIND_TEXT[s["kind"]]
        out[sid] = {"text": f"{what}. Parameters: {json.dumps(params)}", "fidelity": s["fidelity"]}
    return out


def failures(cfg: dict) -> list[str]:
    s1 = json.loads(Path(cfg["s1"]).read_text())
    return sorted(r for m in s1["modes"] for r in m["members"])


def rate(cfg: dict, name: str, outdir: Path) -> None:
    its, routes = items(cfg["arms"][name]), failures(cfg)
    scenes = {r: json.loads((Path(cfg["captions"]) / f"{r}.json").read_text())["scene"] for r in routes}
    (outdir / name).mkdir(parents=True, exist_ok=True)
    api = spec.client()

    def one(i: int) -> None:
        path = outdir / name / f"chunk{i:02d}.json"
        if path.exists():
            return
        chunk = routes[i * CHUNK:(i + 1) * CHUNK]
        ids = list(its)
        random.Random(f"{name}-{i}").shuffle(ids)
        anon = {f"S{j + 1}": sid for j, sid in enumerate(ids)}
        text = PROMPT.format(items="\n".join(f"- {a}: {its[s]['text']}" for a, s in anon.items()),
                             situations="\n".join(f"- {r}: {scenes[r]}" for r in chunk))
        for _ in range(3):  # an answer that skips or renames a situation is asked again from scratch
            answer, raw, msg = spec.ask(api, [{"role": "user", "content": text}])
            if answer is not None and set(answer) == set(chunk):
                break
        else:
            raise RuntimeError(f"{name} chunk {i}: answer does not cover the chunk")
        ranked = {r: [anon[a] for a in answer[r] if a in anon] for r in chunk}
        path.write_text(json.dumps({"model": msg.model, "ranked": ranked}, indent=1))

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, range((len(routes) + CHUNK - 1) // CHUNK)))


def rfm(ranked: dict[str, list[str]], fidelity: dict[str, float], budget: dict[str, float], n: int) -> dict:
    """RFM and plain coverage of one fixed scenario list."""
    total = sum(budget.values())
    counts = {s: 0 for s in budget}
    for matches in ranked.values():
        best = next((m for m in matches if m in budget), None)
        if best is not None:
            counts[best] += 1
    value = sum(fidelity[s] / 5 * min(counts[s] / n, budget[s] / total) for s in budget) if total else 0.0
    return {"rfm": value, "coverage": sum(counts.values()) / n, "matched": counts}


def score(cfg: dict, outdir: Path) -> None:
    n, out = len(failures(cfg)), {}
    for name, arm in cfg["arms"].items():
        if not arm.get("stock") and not arm["budget"]:
            out[name] = {"rfm": 0.0, "coverage": 0.0, "matched": {}}
            continue
        ranked = {}
        for f in sorted((outdir / name).glob("chunk*.json")):
            ranked.update(json.loads(f.read_text())["ranked"])
        assert len(ranked) == n, f"{name}: {len(ranked)} of {n} failures rated"
        fid = {s: v["fidelity"] for s, v in items(arm).items()}
        if not arm.get("stock"):
            out[name] = rfm(ranked, fid, arm["budget"], n)
            continue
        rng, pool, draws = random.Random(arm["seed"]), sorted(fid), []
        for _ in range(DRAWS):
            drawn = rng.sample(pool, arm["draw"])
            draws.append((drawn, rfm(ranked, fid, {s: 1 for s in drawn}, n)))
        out[name] = {"rfm": sum(d["rfm"] for _, d in draws) / DRAWS,
                     "coverage": sum(d["coverage"] for _, d in draws) / DRAWS,
                     "own_draw": {"types": sorted(draws[0][0]), **draws[0][1]}}
    (outdir / "rfm.json").write_text(json.dumps({"n": n, "arms": out}, indent=1))
    for name, r in out.items():
        print(f"{name:8s} rfm {r['rfm']:.3f}  coverage {r['coverage']:.3f}")


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[2]).read_text())
    if sys.argv[1] == "rate":
        rate(cfg, sys.argv[3], Path(sys.argv[4]))
    else:
        score(cfg, Path(sys.argv[3]))
