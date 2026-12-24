"""Audit r37, items (c) and (d): H28's caption pipeline rebuilt from its raw files, not from read.py or check.py.

    python results/h21/code-audit-20261224-r37/pipeline.py --raw ~/autoresearch-local/captions28 \
        --raw2 ~/autoresearch-local/captions28-r2 --groups ~/autoresearch-local/data/results/h28-captions \
        --output results/h21/code-audit-20261224-r37/pipeline.json

Read-only on every input. The fixed run orders and the synonym list are taken from agents.py, because the protocol names them.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EXP = REPO / "docs/research/experiments"
H28 = REPO / "results/h28"
RES = REPO / "results/savio/f2d-h27/res-s27-31all"
POOLS = {"f": ("s27-31", {27, 28, 29, 30, 31}), "g": ("s27-29", {27, 28, 29}), "h": ("s30-31", {30, 31})}
ROUTE_ID = re.compile(r"\b(?:2[7-9]|3[01])\d{5}\b")
TYPE_WORD = re.compile(r"F2D_|PedestriansOnRoad|CustomObstacles|FullyBlocked|BadParking|RightConstruction|PedestrianCrowd")


def module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def failing_routes() -> set[str]:
    rows = [json.loads(line) for line in (RES / "routes.jsonl").read_text().splitlines()]
    return {r["id"] for r in rows if "success" in r and not r["success"]}


def check_mapping(mapping: dict, raw: Path) -> dict:
    entries = mapping["mapping"]
    routes = [e["route"] for e in entries.values()]
    frames_root = raw / "frames/f"
    folders = sorted(p.name for p in frames_root.iterdir())
    files = sorted({q.name for p in frames_root.iterdir() for q in p.iterdir()})
    return {"ids": len(entries), "ids_12_hex": all(re.fullmatch(r"[0-9a-f]{12}", k) for k in entries),
            "routes_unique": len(set(routes)) == len(routes), "four_frames": all(e["frames"] == 4 for e in entries.values()),
            "routes_equal_failing": set(routes) == failing_routes(), "missing_frames": mapping["missing_frames"],
            "frame_folders_equal_ids": folders == sorted(entries), "file_names_in_folders": files,
            "raw_mapping_equal": json.loads((raw / "in/mapping.json").read_text()) == mapping,
            "mapping_outside_frames": not (raw / "frames").joinpath("mapping.json").exists()}


def check_frames(raw: Path, records: list[Path]) -> dict:
    from PIL import Image
    hashes, widths = {}, set()
    for folder in sorted((raw / "frames/f").iterdir()):
        pngs = sorted(folder.glob("f*.png"), key=lambda p: int(p.stem[1:]))
        hashes[folder.name] = [hashlib.sha256(p.read_bytes()).hexdigest() for p in pngs]
        widths |= {Image.open(p).size[0] for p in pngs}
    out = {"frame_sets": len(hashes), "frames": sum(map(len, hashes.values())), "widths": sorted(widths)}
    for path in records:
        log = json.loads(path.read_text())
        requests = log["requests"]
        out[str(path.relative_to(REPO))] = {
            "requests": len(requests), "hashes_equal": {q["id"]: q["frames"] for q in requests} == hashes,
            "sent_in_id_order": [q["id"] for q in requests] == sorted(hashes)}
    return out


def check_records(api) -> dict:
    out = {}
    for path in sorted(H28.glob("records/*.json")) + sorted(H28.glob("round2/records/*.json")):
        log = json.loads(path.read_text())
        if "requests" not in log:
            continue
        prompt = api.DESCRIBE if path.stem == "describe" else api.GROUP
        attempts = [a for q in log["requests"] for a in q["attempts"]]
        out[str(path.relative_to(REPO))] = {
            "prompt_is_api": log["prompt"] == prompt, "model": log["model"], "effort": log["effort"], "system": log["system"],
            "ok": sum(q["ok"] for q in log["requests"]), "requests": len(log["requests"]), "attempts": len(attempts),
            "resent": sum(len(q["attempts"]) > 1 for q in log["requests"]),
            "failed_attempts": [a.get("message", "json without the asked-for keys")
                                for q in log["requests"] for a in q["attempts"][:-1]],
            "max_attempts": max(len(q["attempts"]) for q in log["requests"]),
            "tools_all_empty": all(a["tools"] == [] for a in attempts), "mcp_all_empty": all(a["mcp"] == [] for a in attempts),
            "models": sorted({m for a in attempts for m in a["models"]})}
    return out


def check_captions(raw: Path, groups_dir: Path, mapping: dict) -> dict:
    seed = {k: int(v["route"]) // 100000 for k, v in mapping["mapping"].items()}
    out = {}
    for tag, store in (("round1", groups_dir), ("round2", groups_dir / "round2")):
        base = {c["id"]: c for c in json.loads((store / "groups-f.json").read_text())["f"]["captions"]}
        raw_dir = raw if tag == "round1" else raw.parent / (raw.name + "-r2")
        disk = {p.stem: json.loads(p.read_text()) for p in (raw_dir / "f").glob("*.json") if not p.stem.startswith("group")}
        cell = {"f_equals_raw_answers": {k: {kk: vv for kk, vv in v.items() if kk != "id"} for k, v in base.items()} == disk,
                "keys": sorted({k for c in base.values() for k in c})}
        for pool, (_, seeds) in POOLS.items():
            caps = {c["id"]: c for c in json.loads((store / f"groups-{pool}.json").read_text())[pool]["captions"]}
            cell[pool] = {"captions": len(caps), "ids_are_pool_seeds": set(caps) == {k for k, s in seed.items() if s in seeds},
                          "text_equals_pool_f": all(caps[k] == base[k] for k in caps)}
        out[tag] = cell
    return out


def check_inputs(raw: Path, groups_dir: Path, agents) -> dict:
    out = {}
    for tag, store, raw_dir in (("round1", groups_dir, raw), ("round2", groups_dir / "round2", raw.parent / (raw.name + "-r2"))):
        for pool in POOLS:
            caps = sorted(json.loads((store / f"groups-{pool}.json").read_text())[pool]["captions"], key=lambda c: c["id"])
            log = json.loads((H28 / ("records" if tag == "round1" else "round2/records") / f"group-{pool}.json").read_text())
            sent = {q["id"]: q["sha256"] for q in log["requests"]}
            cell = {}
            for run in range(6):
                lines = [f"{c['id']}: scene: {agents.flat(c['scene'])} | reason: {agents.flat(c['reason'])} | "
                         f"mode: {agents.flat(c['mode'])}" for c in agents.order(caps, run)]
                text = "\n".join(lines)
                stored = (raw_dir / pool / f"group-input-{run}.txt").read_text().strip()
                cell[run] = {"rebuilt_equals_file": text == stored,
                             "sha_equals_record": hashlib.sha256(text.encode()).hexdigest() == sent[f"group-{run}"],
                             "route_ids_in_text": len(ROUTE_ID.findall(text)), "type_names_in_text": len(TYPE_WORD.findall(text))}
            out[f"{tag}:{pool}"] = cell
    return out


def rebuild_axes(raw_run: dict | None, known: set[str], mapping: dict) -> dict:
    """The rule as the prereg and to_axes.py's docstring state it: drop ids that do not exist, keep a repeated id in its
    first mode, rank modes largest first, keep 10, translate ids to routes."""
    placed, modes, invented = set(), [], 0
    listed = (raw_run or {}).get("modes", [])
    for mode in listed[:10]:
        members = []
        for m in mode["members"]:
            if m not in known:
                invented += 1
            elif m not in placed:
                placed.add(m)
                members.append(m)
        modes.append((re.sub(r"\s+", " ", str(mode["name"])).strip(), members))
    sizes = [len(m) for _, m in modes]
    ranked = sorted(modes, key=lambda nm: (-len(nm[1]), nm[0]))[:10]
    return {"axes": [sorted(mapping[m]["route"] for m in members) for _, members in ranked if members],
            "names": [n for n, _ in ranked], "listed": len(listed), "invented": invented, "unassigned": len(known - placed),
            "size_ties": len(sizes) - len(set(sizes))}


def check_axes(raw: Path, mapping: dict) -> dict:
    out = {}
    for tag, raw_dir, folder in (("round1", raw, H28), ("round2", raw.parent / (raw.name + "-r2"), H28 / "round2")):
        both = []
        for pool, (stem, _) in POOLS.items():
            known = {p.stem for p in (raw_dir / pool).glob("*.json") if not p.stem.startswith("group")}
            runs = []
            for run in range(6):
                path = raw_dir / pool / f"group-{run}.json"
                runs.append(rebuild_axes(json.loads(path.read_text()) if path.exists() else None, known, mapping["mapping"]))
            stored = json.loads((folder / f"axes-{stem}.json").read_text())["H25_caption_cluster"]
            out[f"{tag}:{pool}"] = {
                "axes_equal": [r["axes"] for r in runs] == [s["axes"] for s in stored],
                "names_equal": [r["names"] for r in runs] == [s["names"] for s in stored],
                "modes": sum(len(r["names"]) for r in runs), "listed_over_10": sum(r["listed"] > 10 for r in runs),
                "invented": [r["invented"] for r in runs], "unassigned": [r["unassigned"] for r in runs],
                "size_ties": [r["size_ties"] for r in runs]}
            if pool == "f":
                both = stored
        if tag == "round2":
            r1 = json.loads((H28 / "axes-s27-31.json").read_text())["H25_caption_cluster"]
            combined = json.loads((H28 / "round2/axes-both-s27-31.json").read_text())["H25_caption_cluster"]
            out["both_is_round1_then_round2"] = [c["axes"] for c in combined] == [s["axes"] for s in r1 + both]
    return out


def check_flags(raw: Path, groups_dir: Path, agents) -> dict:
    out = {}
    for pool in POOLS:
        stored = json.loads((H28 / f"flags-{pool}.json").read_text())
        modes = stored["modes"]
        groups = json.loads((groups_dir / f"groups-{pool}.json").read_text())
        names = [m["name"] for run in groups[pool]["runs"] for m in run["modes"]]
        table = agents.synonyms()
        regenerated = []
        for run in groups[pool]["runs"]:
            for mode in run["modes"]:
                words = agents.stems(mode["name"])
                hit = sorted({t for t, phrases in table.items() for p in phrases
                              if any(words[i:i + len(p)] == p for i in range(len(words)))})
                regenerated.append({"run": run["run"], "name": mode["name"], "size": len(mode["members"]), "types": hit})
        second = json.loads((groups_dir / "round2" / f"groups-{pool}.json").read_text())[pool]["runs"]
        second_names = [agents.stems(m["name"]) for run in second for m in run["modes"]]
        second_flagged = sum(any(words[i:i + len(p)] == p for phrases in table.values() for p in phrases
                                 for i in range(len(words))) for words in second_names)
        out[pool] = {"modes": len(modes), "flagged": sum(bool(m["types"]) for m in modes),
                     "names_equal_groups": [m["name"] for m in modes] == names, "regenerated_equal": regenerated == modes,
                     "raw_file_equal": json.loads((raw / f"{pool}-flags.json").read_text()) == stored,
                     "types_in_list": stored["types_in_list"], "synonym_rows_now": len(table),
                     "round2_modes": len(second_names), "round2_flagged": second_flagged}
    return out


def static_reads() -> dict:
    """Which files the two method steps open, by reading their source text."""
    caption = (EXP / "h28-fresh-captions/caption.py").read_text()
    agents = (EXP / "f2d-views-caption/agents.py").read_text()
    words = ("routes.jsonl", "manifest", "mapping", "practice_gaps", "scenario", "route")
    return {"caption.py": {w: w in caption for w in words}, "agents.py": {w: w in agents for w in words}}


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("--raw", "--raw2", "--groups", "--output"):
        parser.add_argument(name, type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(EXP / "f2d-views-caption"))
    sys.modules.setdefault("anthropic", types.ModuleType("anthropic"))
    api = module("api_r37", EXP / "f2d-views-caption/api.py")
    agents = module("agents_r37", EXP / "f2d-views-caption/agents.py")
    mapping = json.loads((H28 / "mapping.json").read_text())
    report = {"mapping": check_mapping(mapping, args.raw),
              "frames": check_frames(args.raw, [H28 / "records/describe.json", H28 / "round2/records/describe.json"]),
              "records": check_records(api), "captions": check_captions(args.raw, args.groups, mapping),
              "inputs": check_inputs(args.raw, args.groups, agents), "axes": check_axes(args.raw, mapping),
              "flags": check_flags(args.raw, args.groups, agents), "static_reads": static_reads(),
              "blank": json.loads((H28 / "records/blank.json").read_text())}
    args.output.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
