"""Independent recount of h27-pool-size (no code from run.py): plan, per-draw cuts and units from the raw routes,
gates against the stored references, every summary, reading and verdict in summary.json, and a fresh refit of a fixed
sample of draws the gates do not cover (two per pool; own cut, then axes.sh and read.py unchanged).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-pool-size/check.py
"""
from __future__ import annotations

import json
import re
import statistics
import subprocess
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SUFFIX = re.compile(r"-s(\d+)$")
DEV = {"no24": {25, 26}, "no25": {24, 26}, "no26": {24, 25}}
ALL_POOLS = ("h27", "no24", "no25", "no26", "h21b3")
READ_ROWS = ("m23", "m40", "query-mean", "img-mean-allseq", "B3_behaviour", "B3_infraction")
EPS = 1e-12
H27_DIR = REPO / "docs/research/experiments/h27-fresh-seeds"
PY = "/opt/miniconda3/bin/python"
SAMPLE_PER_POOL = 2
problems: list[str] = []


def expect(ok: bool, what: str) -> None:
    if not ok:
        problems.append(what)


def close(a, b, tol=EPS) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= tol


def pair_and_seed(entry: dict) -> tuple[str, int]:
    found = SUFFIX.search(entry["base_id"])
    return SUFFIX.sub("", entry["base_id"]), int(found.group(1)) if found else 24


def scored(manifest: Path, routes: Path, seeds: set[int] | None) -> list[dict]:
    outcome = {}
    for line in routes.read_text().splitlines():
        if line.strip():
            record = json.loads(line)
            if "success" in record:
                outcome[record["id"]] = not record["success"]
    out = []
    for e in json.loads(manifest.read_text()):
        pair, seed = pair_and_seed(e)
        if e["id"] in outcome and (seeds is None or seed in seeds):
            out.append({**e, "pair_": pair, "failed_": outcome[e["id"]]})
    return out


def primary_units(routes: list[dict]) -> list[str]:
    tally: dict[str, list[int]] = {}
    for r in routes:
        slice_route = r["role"] == "pilot_slice"
        for gap in r["practice_gaps"] if slice_route else r["neighbourhood_of"]:
            t = tally.setdefault(gap, [0, 0, 0, 0])
            t[0 if slice_route else 2] += r["failed_"]
            t[1 if slice_route else 3] += 1
    return sorted(g for g, (fs, ns, ft, nt) in tally.items()
                  if g != "F2D_Wall" and fs >= 5 and nt > 0 and 2 * fs * nt >= 3 * ft * ns)


def regenerate_plan(pairs: list[str]) -> dict[str, list[str]]:
    plan = {}
    for seed in (0, 1):
        rng = np.random.default_rng(seed)
        for size in (34, 50, 67):
            for k in range(10):
                plan[f"n{size}-d{10 * seed + k}"] = sorted(rng.choice(pairs, size=size, replace=False).tolist())
    plan["n100-full"] = pairs
    return plan


def recount_cells(draws: list[dict]) -> dict[str, dict]:
    cells = {}
    for size in (34, 50, 67, 100):
        group = [d for d in draws if d["pairs"] == size]
        valid = [d for d in group if d["ratios"]]
        untested = 2 * (len(group) - len(valid)) > len(group)
        cells[str(size)] = {
            "draws": len(group), "left_out_no_units": len(group) - len(valid), "untested": untested,
            "failing": statistics.median(d["failing"] for d in group),
            "units": statistics.median(len(d["units"]) for d in group),
            "floor": statistics.median(d["floor"] for d in valid) if valid else None,
            "rows": None if untested else {row: {"median": statistics.median(d["ratios"][row] for d in valid),
                                                 "min": min(d["ratios"][row] for d in valid),
                                                 "max": max(d["ratios"][row] for d in valid)} for row in READ_ROWS}}
    return cells


def compare_cells(pool: str, mine: dict, theirs: dict) -> None:
    for size, cell in mine.items():
        other = theirs[size]
        for key in ("draws", "left_out_no_units", "untested"):
            expect(cell[key] == other[key], f"{pool} n{size} {key}")
        for key in ("failing", "units", "floor"):
            expect(close(cell[key], other[key]), f"{pool} n{size} {key}")
        expect((cell["rows"] is None) == (other["rows"] is None), f"{pool} n{size} rows presence")
        for row, stats in (cell["rows"] or {}).items():
            for key, value in stats.items():
                expect(close(value, other["rows"][row][key]), f"{pool} n{size} {row} {key}")


def med(cells: dict, size: int, row: str):
    cell = cells[str(size)]
    return None if cell["untested"] else cell["rows"][row]["median"]


def band(x) -> str:
    if x is None or 0.3 <= x <= 0.5:
        return "no_conclusion"
    return "size_dependent" if x > 0.5 else "not_size_dependent"


def sources(pool: str) -> tuple[Path, Path, Path, set[int] | None]:
    """Pooled inputs, manifest, routes and seed filter, as each pool was built for the run."""
    if pool == "h27":
        res = REPO / "results/savio/f2d-h27/res"
        return REPO / "results/savio/f2d-h27/pooled", res / "manifest.json", res / "routes.jsonl", None
    manifest = "results/h21/h21b/manifest.json" if pool == "h21b3" else "results/h21/robust-h21b/manifest.json"
    return (REPO / "results/savio/f2d-h21b/pooled", REPO / manifest, REPO / "results/h21/h21b/routes.jsonl",
            DEV.get(pool))


def refit(pool: str, pairs: set[str], work: Path) -> dict:
    inputs, manifest_path, routes_path, seeds = sources(pool)
    with np.load(inputs / "cache.npz") as cache:
        ids = [str(x) for x in cache["route_id"]]
    entries = {e["id"]: e for e in json.loads(manifest_path.read_text())}
    wanted = {i for i in ids if pair_and_seed(entries[i])[0] in pairs
              and (seeds is None or pair_and_seed(entries[i])[1] in seeds)}
    keep = np.array([i in wanted for i in ids])
    for sub in ("pool", "res", "axes"):
        (work / sub).mkdir(parents=True)
    for name in ("cache.npz", "cache-w50.npz", "frames.npz"):
        with np.load(inputs / name) as archive:
            n = len(archive["route_id"])
            np.savez(work / "pool" / name, **{k: archive[k][keep] if archive[k].ndim and archive[k].shape[0] == n
                                              else archive[k] for k in archive.files})
    kept_entries = [e for e in entries.values() if pair_and_seed(e)[0] in pairs
                    and (seeds is None or e["id"] in wanted)]
    (work / "res/manifest.json").write_text(json.dumps(kept_entries))
    lines = [ln for ln in routes_path.read_text().splitlines() if ln.strip() and json.loads(ln)["id"] in wanted]
    (work / "res/routes.jsonl").write_text("\n".join(lines) + "\n")
    subprocess.run(["bash", str(H27_DIR / "axes.sh"), str(work / "pool"), str(work / "axes")], cwd=REPO, check=True,
                   capture_output=True, env={"PY": PY, "PATH": "/usr/bin:/bin"})
    subprocess.run([PY, str(H27_DIR / "read.py"), "--res", str(work / "res"), "--axes", str(work / "axes"),
                    "--output", str(work / "read.json")], cwd=REPO, check=True, capture_output=True)
    return json.loads((work / "read.json").read_text())


def refit_sample(draws: list[dict], plan: dict[str, list[str]]) -> list[str]:
    """Two draws per pool, drawn with seed 0 from those with units that no gate compares, refit from scratch."""
    gated = {("h21b3", f"n{s}-d{k}") for s in (34, 50, 67) for k in range(10)}
    rng = np.random.default_rng(0)
    picked = []
    for pool in ALL_POOLS:
        candidates = [d for d in draws if d["pool"] == pool and d["ratios"] and d["draw"] != "n100-full"
                      and (pool, d["draw"]) not in gated]
        picked += [candidates[i] for i in sorted(rng.choice(len(candidates), SAMPLE_PER_POOL, replace=False))]
    with tempfile.TemporaryDirectory() as tmp:
        for d in picked:
            r = refit(d["pool"], set(plan[d["draw"]]), Path(tmp) / f"{d['pool']}-{d['draw']}")
            label = f"refit {d['pool']} {d['draw']}"
            expect((r["routes"], r["failing"], r["primary_units"]) == (d["routes"], d["failing"], d["units"]),
                   f"{label} counts")
            expect(close(r["floor"]["best_size_mean"], d["floor"], 1e-9), f"{label} floor")
            expect(r["ratios"].keys() == d["ratios"].keys()
                   and all(close(v, d["ratios"][k], 1e-9) for k, v in r["ratios"].items()), f"{label} ratios")
    return [f"{d['pool']} {d['draw']}" for d in picked]


def main() -> None:
    draws_file = json.loads((HERE / "draws.json").read_text())
    summary = json.loads((HERE / "summary.json").read_text())
    plan, draws = draws_file["plan"], draws_file["draws"]

    pairs = sorted({pair_and_seed(e)[0] for e in json.loads((REPO / "results/h21/robust-h21b/manifest.json").read_text())})
    expect(len(pairs) == 100, "100 pairs")
    expect(regenerate_plan(pairs) == plan, "plan regenerates")

    h21b = (REPO / "results/h21/robust-h21b/manifest.json", REPO / "results/h21/h21b/routes.jsonl")
    h27 = (REPO / "results/savio/f2d-h27/res/manifest.json", REPO / "results/savio/f2d-h27/res/routes.jsonl")
    raw = {"h27": scored(*h27, None), "h21b3": scored(*h21b, None)} | {p: scored(*h21b, s) for p, s in DEV.items()}
    expect({pair_and_seed(e)[0] for e in raw["h27"]} == set(pairs), "h27 holds the same 100 pairs")
    expect(len(draws) == 5 * 61 and len({(d["pool"], d["draw"]) for d in draws}) == 305, "305 distinct draws")
    for d in draws:
        cut = [r for r in raw[d["pool"]] if r["pair_"] in set(plan[d["draw"]])]
        expect(d["pairs"] == len(plan[d["draw"]]), f"{d['pool']} {d['draw']} pair count")
        expect(d["routes"] == len(cut), f"{d['pool']} {d['draw']} routes {d['routes']} vs {len(cut)}")
        expect(d["failing"] == sum(r["failed_"] for r in cut), f"{d['pool']} {d['draw']} failing")
        expect(sorted(d["units"]) == primary_units(cut), f"{d['pool']} {d['draw']} units")
        expect((d["ratios"] is None) == (not d["units"]), f"{d['pool']} {d['draw']} ratio iff units")

    by = {p: {d["draw"]: d for d in draws if d["pool"] == p} for p in ALL_POOLS}
    read = json.loads((REPO / "results/h27/read.json").read_text())
    full = by["h27"]["n100-full"]
    expect(full["units"] == read["primary_units"] and full["failing"] == read["failing"], "gate h27 counts")
    expect(all(abs(full["ratios"][k] - v) <= 1e-6 for k, v in read["ratios"].items()), "gate h27 ratios")
    two = json.loads((REPO / "results/h21/two-seed-floor/ratios.json").read_text())["pools"]
    for p in DEV:
        f, ref = by[p]["n100-full"], two[p]
        expect(f["units"] == ref["primary_units"] and f["routes"] == ref["routes"], f"gate {p} counts")
        expect(abs(f["floor"] - ref["floor"]["point"]) <= 1e-6, f"gate {p} floor")
        expect(all(abs(f["ratios"][k] - c["point"]) <= 1e-6 for k, c in ref["ratios"].items()), f"gate {p} ratios")
    old = json.loads((REPO / "results/h21/pool-size/draws.json").read_text())
    expect(len(old) == 31, "pool-size has 31 draws")
    expect(all(abs(by["h21b3"][o["draw"]]["ratios"][k] - v) <= 1e-9 for o in old for k, v in o["ratios"].items()),
           "gate h21b3 against pool-size")
    expect(summary["gate"]["passed"], "summary says the gate passed")

    cells = {p: recount_cells(list(by[p].values())) for p in ALL_POOLS}
    for p in ALL_POOLS:
        compare_cells(p, cells[p], summary["cells"][p])

    a = summary["a"]
    verdicts = {}
    for p in ALL_POOLS:
        rises = {row: None if med(cells[p], 34, row) is None or med(cells[p], 100, row) is None
                 else med(cells[p], 100, row) - med(cells[p], 34, row) for row in READ_ROWS}
        for row in READ_ROWS:
            expect(close(rises[row], a["rise_34_to_100"][p][row]), f"rise {p} {row}")
            expect(band(rises[row]) == a["reading"][p][row], f"reading {p} {row}")
        m23, inf = band(rises["m23"]), band(rises["B3_infraction"])
        verdicts[p] = ("replicates" if m23 == "size_dependent" and inf == "not_size_dependent"
                       else "does_not_replicate" if m23 == "not_size_dependent" else "no_conclusion")
        expect(verdicts[p] == a["refit_verdict"][p], f"verdict {p}")
    dev_yes = sum(verdicts[p] == "replicates" for p in DEV)
    answer = {"replicates": "replicates_on_fresh_seeds", "no_conclusion": "no_conclusion"}.get(
        verdicts["h27"], "fresh_seeds_differ_from_two_seed_dev" if dev_yes >= 2 else "not_seen_at_two_seeds_per_pair")
    expect(answer == a["answer"], f"answer a {answer} vs {a['answer']}")

    b = summary["b"]
    for row in ("m23", "m40", "B3_infraction"):
        for size in (34, 50, 67, 100):
            values = [med(cells[p], size, row) for p in ("h27", *DEV)]
            gap = None if None in values else values[0] - min(values[1:])
            flag = "untested" if gap is None else "lower" if gap < 0 else "not_lower"
            expect(close(gap, b["h27_minus_lowest_two_seed"][row][str(size)]), f"margin {row} {size}")
            expect(flag == b["lower"][row][str(size)], f"flag {row} {size}")
    flags = {s: b["lower"]["m23"][str(s)] for s in (34, 50, 67, 100)}
    lower = [s for s, f in flags.items() if f == "lower"]
    verdict = "all_sizes" if len(lower) == 4 else "only_at_100" if lower == [100] else "partial"
    expect(verdict == b["answer"]["verdict"] and lower == b["answer"]["lower_at"], "answer b")
    fragile = []
    for size in (34, 50, 67):
        names = [n for n in plan if n.startswith(f"n{size}-")]
        usable = [n for n in names if all(by[p][n]["ratios"] for p in ("h27", *DEV))]
        below = sum(by["h27"][n]["ratios"]["m23"] < sum(by[p][n]["ratios"]["m23"] for p in DEV) / 3 for n in usable)
        mine = {"usable": len(usable), "dropped": len(names) - len(usable), "h27_below_two_seed_mean": below}
        expect(mine == b["paired_m23"][str(size)], f"paired {size}: {mine}")
        if (flags[size] == "lower" and below <= len(usable) / 2) or (
                flags[size] == "not_lower" and below >= 0.75 * len(usable)):
            fragile.append(size)
    expect(fragile == b["fragile_sizes"], f"fragile {fragile}")

    refitted = refit_sample(draws, plan)
    if problems:
        raise SystemExit("CHECK FAILED:\n" + "\n".join(problems))
    print(f"check passed: {len(draws)} draws recut from raw routes, gates, cells, readings and verdicts agree; "
          f"refit from scratch and equal within 1e-9: {', '.join(refitted)}; "
          f"answer a {a['answer']}, answer b {b['answer']['verdict']} at {b['answer']['lower_at']}")


if __name__ == "__main__":
    main()
