"""H28's captioner: the caption row's prompts (f2d-views-caption/api.py) sent through `claude -p` with no tools.

    python caption.py blank OUT                      # the contamination run on flat grey frames, before any real frame
    python caption.py describe FRAMES OUT POOL       # one call per FRAMES/POOL/<id>/, writes OUT/POOL/<id>.json
    python caption.py group OUT POOL                 # 6 calls, OUT/POOL/group-input-<r>.txt -> OUT/POOL/group-<r>.json
Finished answers are kept, so a rerun sends only what is missing. A call that fails or returns no JSON is sent again with
the same request, at most TRIES times in all; every attempt is counted in OUT/POOL-records/<kind>.json with the frames' hashes.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import subprocess
import sys
import types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "f2d-views-caption"))
sys.modules.setdefault("anthropic", types.ModuleType("anthropic"))  # api.py's client is not used here, only its prompts
from api import DESCRIBE, EFFORT, GROUP, MODEL  # noqa: E402

SYSTEM = "You are a helpful assistant."
CWD = Path.home() / "autoresearch-local/caption-cwd"  # empty, so no project notes load
TRIES, WORKERS = 3, 8
COMMAND = ["claude", "-p", "--model", MODEL, "--effort", EFFORT, "--tools", "", "--setting-sources", "",
           "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--system-prompt", SYSTEM,
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
KEYS = {"describe": {"scene", "reason", "mode"}, "group": {"modes"}}


def ask(content: list) -> tuple[dict, dict]:
    message = json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n"
    run = subprocess.run(COMMAND, input=message, capture_output=True, text=True, cwd=CWD, timeout=1800)
    events = [json.loads(line) for line in run.stdout.splitlines() if line.startswith("{")]
    init = next((e for e in events if e.get("subtype") == "init"), {})
    result = next((e for e in events if e.get("type") == "result"), {})
    note = {"tools": init.get("tools"), "mcp": init.get("mcp_servers"), "models": sorted(result.get("modelUsage", {})),
            "output_tokens": result.get("usage", {}).get("output_tokens"), "error": result.get("is_error", True)}
    found = re.search(r"\{.*\}", result.get("result") or "", flags=re.S)
    if note["error"] or not found:
        return {}, {**note, "message": (result.get("result") or run.stderr)[:300]}
    try:
        return json.loads(found.group(0)), note
    except json.JSONDecodeError:
        return {}, {**note, "message": "no json"}


def answer(name: str, content: list, target: Path, kind: str) -> dict:
    notes = []
    for _ in range(TRIES):
        body, note = ask(content)
        notes.append(note)
        if KEYS[kind] <= body.keys():
            target.write_text(json.dumps({**body, "model": ",".join(note["models"])}, indent=1) + "\n")
            return {"id": name, "ok": True, "attempts": notes}
    return {"id": name, "ok": False, "attempts": notes}


def run_all(jobs: list, out: Path, pool: str, kind: str, prompt: str) -> None:
    records = out / f"{pool}-records"
    records.mkdir(parents=True, exist_ok=True)
    log = records / f"{kind}.json"
    old = json.loads(log.read_text())["requests"] if log.exists() else []
    with ThreadPoolExecutor(WORKERS) as workers:
        done = list(workers.map(lambda job: {**answer(job[0], job[1], job[2], kind), **job[3]}, jobs))
    log.write_text(json.dumps({"model": MODEL, "effort": EFFORT, "system": SYSTEM, "prompt": prompt,
                               "requests": old + done}, indent=1) + "\n")
    failed = [d["id"] for d in done if not d["ok"]]
    print(f"{kind} {pool}: {len(done)} sent, {len(failed)} failed {failed[:5]}, "
          f"{sum(len(d['attempts']) - 1 for d in done)} repeats")


def image(data: bytes) -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                        "data": base64.standard_b64encode(data).decode()}}


def describe(frames: Path, out: Path, pool: str) -> None:
    (out / pool).mkdir(parents=True, exist_ok=True)
    jobs = []
    for folder in sorted(p for p in (frames / pool).iterdir() if p.is_dir()):
        target = out / pool / f"{folder.name}.json"
        if target.exists():
            continue
        data = [p.read_bytes() for p in sorted(folder.glob("f*.png"), key=lambda p: int(p.stem[1:]))]
        content = [image(d) for d in data] + [{"type": "text", "text": DESCRIBE.format(n=len(data))}]
        jobs.append((folder.name, content, target, {"frames": [hashlib.sha256(d).hexdigest() for d in data]}))
    run_all(jobs, out, pool, "describe", DESCRIBE)


def group(out: Path, pool: str) -> None:
    jobs = []
    for run in range(6):
        target = out / pool / f"group-{run}.json"
        if target.exists():
            continue
        text = (out / pool / f"group-input-{run}.txt").read_text().strip()
        content = [{"type": "text", "text": GROUP.format(k=len(text.splitlines()), lines=text)}]
        jobs.append((f"group-{run}", content, target, {"sha256": hashlib.sha256(text.encode()).hexdigest()}))
    run_all(jobs, out, pool, "group", GROUP)


def blank(out: Path) -> None:
    from PIL import Image
    buffer = io.BytesIO()
    Image.new("RGB", (640, 360), (128, 128, 128)).save(buffer, "PNG")
    folder = out / "blank-frames/blank/000000000000"
    folder.mkdir(parents=True, exist_ok=True)
    for index in range(4):
        (folder / f"f{index}.png").write_bytes(buffer.getvalue())
    describe(out / "blank-frames", out, "blank")
    print((out / "blank/000000000000.json").read_text())


if __name__ == "__main__":
    command, *rest = sys.argv[1:]
    if command == "blank":
        blank(Path(rest[0]))
    elif command == "describe":
        describe(Path(rest[0]), Path(rest[1]), rest[2])
    else:
        group(Path(rest[0]), rest[1])
