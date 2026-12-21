"""D42: double (nested) bootstrap coverage of the percentile, basic and BCa intervals on the paired H21b-minus-three-seed
floor-ratio gap at the full 100-pair size (protocol.md, committed first). Post hoc, descriptive; no method is chosen or
tuned, no stored axis changes. Scoring, refit lines, intervals, coverage counts and D39's reading are imported from
D39's and D41's run.py (and through them interval-calibration's and the size test's); this file adds the outer pools
drawn with replacement, their weights and jackknife with repeated pairs, and the fixed 100-pair rule.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py shard $i 5 2700 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/paired-gap-double-bootstrap/run.py merge 5

A shard stops before an outer pool it cannot finish in its time budget (seconds). The run is not extended (protocol).
"""
from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d41 = load("paired_gap_coverage_size", REPO / "results/h21/paired-gap-coverage-size/run.py")
d39 = d41.d39
size_test, ic, d34, frc = d39.size_test, d39.ic, d39.d34, d39.d38.frc
ROWS, METHODS, ARMS, POOL_NAMES = d39.ROWS, d39.METHODS, d39.ARMS, d39.POOL_NAMES
N_PAIRS, OUTER, INNER = 100, 200, 500
SEED, KEY_SEED = 20261220, 20261221
IDENTITY_TOLERANCE = 0.05
TOLERANCE = d39.TOLERANCE
GATE3_FIELDS = ("median", "sd", "undefined_draws", "percentile", "bca_acceleration")
SHARDS = HERE / "shards"
GATE = SHARDS / "gate.json"
LABEL = ("post hoc, descriptive; protocol results/h21/paired-gap-double-bootstrap/protocol.md; rescore, not a try; "
         "ends are raw (c = 1), so each summary's 'rescaled' block equals its 'raw' block")
CASE_TEXT = {1: "D39's reading of D34 holds at 30, 50, 70 and, in the bootstrap world, 100 pairs",
             3: "D39's reading of D34 rests on real sub-pools of 30 to 70 pairs and is not repeated at 100 pairs in the "
                "bootstrap world; it is not reversed either, since case 3 supports no method's reading"}


# Outer pools, weights and jackknife ----------------------------------------------------------------------------------

def outer_slots(count: int = OUTER, pairs: int = N_PAIRS, seed: int = SEED) -> np.ndarray:
    """Outer pool j's pair slots: `pairs` pair indices drawn with replacement, sorted."""
    return np.sort(np.random.default_rng(seed).integers(0, pairs, size=(count, pairs)), axis=1)


def weights_for(slots: np.ndarray, data: dict, rng: np.random.Generator, draws: int) -> np.ndarray:
    """Route weights: row 0 the outer pool (each route weighted by the times its pair was drawn), rows 1..draws its
    slots resampled with replacement (the size test's counts_for, whose row 0 would count a repeated pair once)."""
    weights = size_test.counts_for(slots, data, rng, draws)
    weights[0] = np.bincount(slots, minlength=len(data["pairs"]))[data["route_pair"]]
    return weights


def jackknife_weights(slots: np.ndarray, data: dict) -> np.ndarray:
    """Route weights with slot i left out, one row per slot: that slot's pair weighs one less."""
    counts = np.bincount(slots, minlength=len(data["pairs"])).astype(float)
    return (counts - np.eye(len(data["pairs"]))[slots])[:, data["route_pair"]]


def ratios(data: dict, weights: np.ndarray, floors: np.ndarray, axes: Path) -> dict[str, np.ndarray]:
    pool = d39.Pool({"p": data["model"]}, {"p": weights}, len(data["pairs"]))
    scores = ic.ci.row_scores(pool, data["units"], axes)
    with np.errstate(invalid="ignore", divide="ignore"):
        return {row: scores[row] / floors for row in ROWS}


def refit(data: dict, counts: np.ndarray, work: Path) -> Path:
    """axes.sh's lines on the pool's caches cut to the outer pool, each route repeated as often as its pair was drawn
    (floor-ratio-ci's resampled_rows). The cut caches are deleted before returning; the axes folder stays in `work`."""
    d = Path(tempfile.mkdtemp(dir=work))
    route_weights = counts[data["route_pair"]]
    for name in ("cache.npz", "cache-w50.npz"):
        with np.load(data["inputs"] / name) as archive:
            rows = frc.resampled_rows([str(r) for r in archive["route_id"]], data["model"], route_weights)
        d39.pool_size.cut_npz(data["inputs"] / name, d / name, rows)
    axes = d / "axes"
    axes.mkdir()
    for line in d39.LINES:
        d39.d38.run_main(d39.SCRIPTS[line[0]], [a.format(**{"in": d, "ax": axes}) for a in line[1:]])
    for name in ("cache.npz", "cache-w50.npz"):
        (d / name).unlink()
    return axes


# One outer pool -------------------------------------------------------------------------------------------------------

def pool_arms(data: dict, j: int, slots: np.ndarray, refit_axes: Path, draws: int, seed: tuple,
              key_seed: tuple) -> dict:
    """One pool's draws and jackknife per arm. Row 0 is the outer point, its floor weighted like every draw's."""
    weights = weights_for(slots, data, np.random.default_rng((*seed, j)), draws)
    failing = weights[:, data["failing"]]
    floors = np.array([ic.ci.weighted_floor(data["failing_gaps"], failing[b], np.random.default_rng((*seed, j, b)))
                       for b in range(draws + 1)])
    jack = jackknife_weights(slots, data)
    keys = np.random.default_rng((*key_seed, j)).random((ic.ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    jack_floors = np.array([ic.bca_floor.common_keys_floor(data["failing_gaps"], w[data["failing"]], keys)
                            for w in jack])
    arms = {arm: (ratios(data, weights, floors, axes), ratios(data, jack, jack_floors, axes))
            for arm, axes in (("fixed", data["axes"]), ("refit", refit_axes))}
    return {"floor": float(floors[0]), "routes": float(weights[0].sum()), "failing": float(failing[0].sum())} | arms


def cells(draws: dict, jack: dict, truth: dict) -> dict:
    """interval-calibration's intervals per row, plus u, the share of defined draws at or below the truth."""
    out = {}
    for row in ROWS:
        defined = draws[row][1:][np.isfinite(draws[row][1:])]
        out[row] = ic.intervals(draws[row], jack[row]) | {"truth_share": float(np.mean(defined <= truth[row]))}
    return out


def outer_pool(data: dict, truths: dict, j: int, slots: np.ndarray, work: Path, draws: int = INNER,
               seed: tuple = (SEED,), key_seed: tuple = (KEY_SEED,)) -> dict:
    counts = np.bincount(slots, minlength=N_PAIRS)
    per_pool = {}
    for name in POOL_NAMES:
        axes = refit(data[name], counts, work)
        per_pool[name] = pool_arms(data[name], j, slots, axes, draws, seed, key_seed)
        shutil.rmtree(axes.parent)
    arms = {}
    for arm in ARMS:
        (h_draws, h_jack), (t_draws, t_jack) = per_pool["h21b"][arm], per_pool["three_seed"][arm]
        arms[arm] = {"gap": cells(d34.gap(h_draws, t_draws), d34.gap(h_jack, t_jack), truths["gap"])} | {
            name: cells(*per_pool[name][arm], truths[name]) for name in POOL_NAMES}
        undefined = [row for row in ROWS if not np.isfinite(arms[arm]["gap"][row]["point"])]
        if undefined:
            raise SystemExit(f"outer pool {j}: undefined point in the {arm} arm for {undefined} (protocol: stop)")
    return {"j": j, "slots": slots.tolist(), "distinct_pairs": int((counts > 0).sum()),
            **{key: {name: per_pool[name][key] for name in POOL_NAMES} for key in ("routes", "failing", "floor")},
            "arms": arms}


# Gates ----------------------------------------------------------------------------------------------------------------

def refit_checks(data: dict, work: Path) -> tuple[dict, dict]:
    """Gate 1 per pool (uncut and repeated-rows refits against the stored axes) and gate 4's identity-pool points."""
    checks, points, ones = {}, {}, np.ones(N_PAIRS, dtype=int)
    for name in POOL_NAMES:
        d = data[name]
        stored = d39.POOLS[name]["axes"]
        uncut, repeated = d39.refit(d, None, work), refit(d, ones, work)
        for how, axes in (("uncut", uncut), ("repeated rows", repeated)):
            checks |= {f"{name} {how} {stem}": d39.d38.axis_sets(axes / f"{stem}.json") ==
                       d39.d38.axis_sets(stored / f"{stem}.json") for stem in ROWS.values()}
        weights = np.ones((1, len(d["model"].routes)))
        floor = ic.ci.weighted_floor(d["failing_gaps"], weights[0, d["failing"]],
                                     np.random.default_rng((SEED, OUTER, 0)))
        points[name] = {arm: ratios(d, weights, np.array([floor]), axes)
                        for arm, axes in (("fixed", d["axes"]), ("refit", repeated))}
        shutil.rmtree(uncut.parent)
        shutil.rmtree(repeated.parent)
    return checks, points


def gate() -> None:
    data = d39.pools()
    recorded = json.loads((d39.HERE / "results.json").read_text())
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        g1, points = refit_checks(data, Path(tmp))
        if not all(g1.values()):
            raise SystemExit(f"gate 1 failed: {g1}")
        print(f"gate 1 passed: {len(g1)} refit axis lists equal the stored ones", flush=True)
        full = {name: ic.ratio_draws(data[name], np.ones((1, len(data[name]["model"].routes))), None)
                for name in POOL_NAMES}
        truth = {row: float(full["h21b"][row][0] - full["three_seed"][row][0]) for row in ROWS}
        checks = [(f"gap {row}", truth[row], recorded["truth"][row]) for row in ROWS]
        checks += [(f"{name} {row}", float(full[name][row][0]), recorded["gate"]["full_pool_ratios"][name][row])
                   for name in POOL_NAMES for row in ROWS]
        misses = [f"{what}: {a} vs {b}" for what, a, b in checks if not abs(a - b) <= TOLERANCE]
        if misses or round(truth["m23"], 2) != -0.67:
            raise SystemExit("gate 2 failed:\n" + "\n".join(misses))
        print(f"gate 2 passed: {len(checks)} values equal D39's ({', '.join(f'{r} {v:+.4f}' for r, v in truth.items())})",
              flush=True)
        identity = {arm: {row: float(points["h21b"][arm][row][0] - points["three_seed"][arm][row][0] - truth[row])
                          for row in ROWS} for arm in ARMS}
        if any(abs(v) > IDENTITY_TOLERANCE for per_arm in identity.values() for v in per_arm.values()):
            raise SystemExit(f"gate 4 failed: identity-pool gap minus truth {identity}")
        print(f"gate 4 passed: identity-pool gap minus truth {identity}", flush=True)
        truths = {"gap": truth} | {name: {row: float(full[name][row][0]) for row in ROWS} for name in POOL_NAMES}
        start = time.monotonic()
        chosen = ic.subpool_pairs(data["h21b"]["pairs"])[0]
        record = outer_pool(data, truths, 0, chosen, Path(tmp), ic.DRAWS, (ic.SEED,), (ic.KEY_SEED,))
        seconds = time.monotonic() - start
    want = recorded["records"][0]["arms"]
    misses = [f"{arm} {part} {row} {m}" for arm in ARMS for part in ("gap", *POOL_NAMES) for row in ROWS
              for m in size_test.differences({f: record["arms"][arm][part][row][f] for f in GATE3_FIELDS},
                                             {f: want[arm][part][row][f] for f in GATE3_FIELDS})]
    if misses:
        raise SystemExit("gate 3 failed:\n" + "\n".join(misses[:20]))
    fields = len(ARMS) * (1 + len(POOL_NAMES)) * len(ROWS) * (len(GATE3_FIELDS) + 1)
    print(f"gate 3 passed: D39's sub-pool 0 reproduced, {fields} point-free values within {TOLERANCE} "
          f"({seconds:.0f} s)", flush=True)
    slots = outer_slots()
    if slots.shape != (OUTER, N_PAIRS) or slots.min() < 0 or slots.max() >= N_PAIRS or \
            not (np.diff(slots, axis=1) >= 0).all():
        raise SystemExit("gate 5 failed: outer slots malformed")
    print(f"gate 5 passed: {OUTER} outer pools of {N_PAIRS} sorted slots; mean distinct pairs "
          f"{np.mean([np.unique(s).size for s in slots]):.1f}", flush=True)
    SHARDS.mkdir(exist_ok=True)
    GATE.write_text(json.dumps({"gate1_axis_lists": len(g1), "gate2_values": len(checks), "truth": truth,
                                "truths": truths, "identity_gap_minus_truth": identity, "gate3_fields": fields,
                                "gate3_seconds": seconds, "gate5_outer_pools": OUTER}) + "\n")


# Shards ---------------------------------------------------------------------------------------------------------------

def shard(index: int, count: int, budget: float) -> None:
    if not GATE.exists():
        raise SystemExit("run the gate first")
    truths = json.loads(GATE.read_text())["truths"]
    data, slots = d39.pools(), outer_slots()
    out = SHARDS / f"shard-{index}.json"
    done = {r["j"]: r for r in json.loads(out.read_text())} if out.exists() else {}
    deadline, longest = time.monotonic() + budget, 0.0
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for j in range(index, OUTER, count):
            if j in done:
                continue
            if time.monotonic() + longest > deadline:
                print(f"shard {index}: stopped for time before outer pool {j} with {len(done)} done", flush=True)
                return
            start = time.monotonic()
            done[j] = outer_pool(data, truths, j, slots[j], Path(tmp))
            out.write_text(json.dumps([done[k] for k in sorted(done)]) + "\n")
            longest = max(longest, time.monotonic() - start)
            print(f"shard {index}: outer pool {j} done ({len(done)}, {time.monotonic() - start:.0f} s)", flush=True)
    print(f"shard {index}: finished with {len(done)} done", flush=True)


# Readings -------------------------------------------------------------------------------------------------------------

def complete_count(done: set[int]) -> int:
    """J': the largest count with every outer pool j < J' done."""
    n = 0
    while n < OUTER and n in done:
        n += 1
    return n


def summarise(records: list[dict], truth: dict) -> dict:
    """The size test's summary with no rescaling (f = 0, so c = 1), mean BCa z0 over defined intervals, and the level
    check: the 2.5th and 97.5th percentiles over outer pools of u, the share of inner draws at or below the truth."""
    out = size_test.summarise(records, truth, 0.0)
    for row in ROWS:
        z0 = [r["rows"][row]["bca_z0"] for r in records if r["rows"][row]["bca_z0"] is not None]
        shares = np.array([r["rows"][row]["truth_share"] for r in records])
        out["shift"][row] |= {"bca_z0_mean": float(np.mean(z0)) if z0 else None,
                              "truth_share_levels": [float(np.percentile(shares, 2.5)),
                                                     float(np.percentile(shares, 97.5))]}
    return out


def calibrated_at_100(calls: dict) -> dict:
    """The protocol's rule on one arm's end calls: a cell is calibrated at 100 pairs if neither end is shown off; a
    method is calibrated at 100 pairs if its cell is calibrated in all three rows."""
    cells_ok = {m: {row: c["lower"] == c["upper"] == "not shown off" for row, c in calls[m].items()} for m in METHODS}
    return {"cells": cells_ok, "methods": [m for m in METHODS if all(cells_ok[m].values())],
            "m23": [m for m in METHODS if cells_ok[m]["m23"]]}


def trend(summary: dict) -> dict:
    """m23's refit-arm miss shares per method and end: 30 and 70 pairs (D41) and 50 (D39), recorded on rescaled and raw
    ends, and 100 pairs (this test, raw ends)."""
    earlier = json.loads((d41.HERE / "results.json").read_text())["sizes"]
    sources = {"30": earlier["0.3"]["summary"]["refit"], "70": earlier["0.7"]["summary"]["refit"],
               "50": json.loads((d39.HERE / "results.json").read_text())["summary"]["refit"]}

    def shares(s: dict, scaling: str) -> dict:
        return {m: {end: s[scaling][m]["rows"]["m23"][f"{end}_miss"]["share"] for end in ("lower", "upper")}
                for m in METHODS}

    out = {n: {scaling: shares(sources[n], scaling) for scaling in ("rescaled", "raw")} for n in ("30", "50", "70")}
    return out | {"100": {"raw": shares(summary, "raw")}}


def merge(count: int) -> None:
    gate_record = json.loads(GATE.read_text())
    records = [r for i in range(count) if (SHARDS / f"shard-{i}.json").exists()
               for r in json.loads((SHARDS / f"shard-{i}.json").read_text())]
    n = complete_count({r["j"] for r in records})
    if n == 0:
        raise SystemExit("no outer pool is done")
    mine = sorted((r for r in records if r["j"] < n), key=lambda r: r["j"])
    truth = gate_record["truth"]
    summaries = {arm: summarise(d41.gap_records(mine, arm), truth) for arm in ARMS}
    readings = {arm: d39.reading(summaries[arm]) for arm in ARMS}
    rules = {arm: calibrated_at_100(readings[arm]["calls"]["raw"]) for arm in ARMS}
    out = {"label": LABEL, "protocol": "results/h21/paired-gap-double-bootstrap/protocol.md",
           "target": "H21b floor ratio minus three-seed H27 floor ratio", "rows": list(ROWS),
           "outer_planned": OUTER, "outer_read": n, "inner_draws": INNER, "floor_draws": ic.ci.FLOOR_DRAWS,
           "seeds": {"outer": SEED, "jackknife_keys": KEY_SEED}, "bonferroni_level": ic.BONFERRONI_LEVEL,
           "gate": gate_record, "truth": truth, "rule": rules["refit"], "fixed_axes_rule": rules["fixed"],
           "reading": readings["refit"], "fixed_axes_reading": readings["fixed"],
           "case_text": CASE_TEXT[readings["refit"]["case"]], "summary": summaries, "trend": trend(summaries["refit"]),
           "records": mine}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"outer_read": n, "rule": rules["refit"], "case": readings["refit"]["case"],
                      "m23_upper_miss": readings["refit"]["m23_upper_miss_raw"],
                      "control": readings["refit"]["control"]}, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("gate", "shard", "merge"))
    parser.add_argument("numbers", type=float, nargs="*")
    args = parser.parse_args()
    if args.step == "gate":
        gate()
    elif args.step == "shard":
        index, count, budget = args.numbers
        shard(int(index), int(count), budget)
    else:
        merge(int(*args.numbers))


if __name__ == "__main__":
    main()
