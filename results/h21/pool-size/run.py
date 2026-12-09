"""Pool-size dependence of floor ratios (protocol.md, committed first). Post hoc, exploratory.

    python results/h21/pool-size/run.py --data ~/autoresearch-local/data --work DIR
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
H27 = REPO / "docs/research/experiments/h27-fresh-seeds"
SIZES = (34, 50, 67)
DRAWS = 10
SEED_SUFFIX = re.compile(r"-s\d+$")
INPUTS = ("cache.npz", "cache-w50.npz", "frames.npz")


def cut_npz(src: Path, dst: Path, keep: np.ndarray) -> None:
    with np.load(src) as archive:
        n = archive["route_id"].shape[0]
        out = {k: (archive[k][keep] if archive[k].ndim >= 1 and archive[k].shape[0] == n else archive[k])
               for k in archive.files}
    np.savez(dst, **out)


def one_draw(name: str, pairs: set[str], pool: Path, res: Path, work: Path, py: str) -> dict:
    manifest = json.loads((res / "manifest.json").read_text())
    pair_of = {e["id"]: SEED_SUFFIX.sub("", e["base_id"]) for e in manifest}
    d = work / name
    (d / "pool").mkdir(parents=True, exist_ok=True)
    with np.load(pool / "cache.npz") as c:
        ids = [str(x) for x in c["route_id"]]
    keep = np.array([pair_of[i] in pairs for i in ids])
    for f in INPUTS:
        cut_npz(pool / f, d / "pool" / f, keep)
    (d / "res").mkdir(exist_ok=True)
    (d / "res/manifest.json").write_text(json.dumps([e for e in manifest if pair_of[e["id"]] in pairs]))
    lines = [line for line in (res / "routes.jsonl").read_text().splitlines()
             if line.strip() and pair_of.get(json.loads(line)["id"]) in pairs]
    (d / "res/routes.jsonl").write_text("\n".join(lines) + "\n")
    subprocess.run(["bash", str(H27 / "axes.sh"), str(d / "pool"), str(d / "axes")], cwd=REPO, check=True,
                   capture_output=True, env={"PY": py, "PATH": "/usr/bin:/bin"})
    subprocess.run([py, str(H27 / "read.py"), "--res", str(d / "res"), "--axes", str(d / "axes"),
                    "--output", str(d / "read.json")], cwd=REPO, check=True, capture_output=True)
    r = json.loads((d / "read.json").read_text())
    shutil.rmtree(d / "pool")
    return {"draw": name, "pairs": len(pairs), "routes": r["routes"], "failing": r["failing"],
            "units": r["primary_units"], "floor": r["floor"]["best_size_mean"], "ratios": r["ratios"]}


def draw_plan(manifest: Path) -> list[tuple[str, set[str]]]:
    """The draws' pair sets: rng seed 0, ten per size in SIZES order, then the full pool."""
    all_pairs = sorted({SEED_SUFFIX.sub("", e["base_id"]) for e in json.loads(manifest.read_text())})
    rng = np.random.default_rng(0)
    return [(f"n{size}-d{k}", set(rng.choice(all_pairs, size=size, replace=False).tolist()))
            for size in SIZES for k in range(DRAWS)] + [("n100-full", set(all_pairs))]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--python", default="/opt/miniconda3/bin/python")
    args = parser.parse_args()
    pool = args.data / "results/savio/f2d-h21b/pooled"
    res = args.data / "results/h21/h21b"
    plan = draw_plan(res / "manifest.json")
    out_path = HERE / "draws.json"
    done = json.loads(out_path.read_text()) if out_path.exists() else []
    finished = {d["draw"] for d in done}
    for name, pairs in plan:
        if name in finished:
            continue
        done.append(one_draw(name, pairs, pool, res, args.work, args.python))
        out_path.write_text(json.dumps(done, indent=1) + "\n")
        print(name, done[-1]["failing"], {k: round(v, 2) for k, v in done[-1]["ratios"].items()}, flush=True)


if __name__ == "__main__":
    main()
