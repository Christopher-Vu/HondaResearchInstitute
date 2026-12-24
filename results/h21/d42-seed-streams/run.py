"""D43: D42's double bootstrap rerun with one independent random stream per purpose (protocol.md, committed first).
Post hoc, descriptive. Everything but the seeding is imported from D42's run.py and D39's; D42's files are read only.

    PYTHONPATH=src nice -n 15 /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py gate
    for i in 0 1 2 3 4; do PYTHONPATH=src nice -n 15 /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py shard $i 5 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d42-seed-streams/run.py merge 5

A shard saves after every outer pool; rerun it to continue.
"""
from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D42_DIR = REPO / "results/h21/paired-gap-double-bootstrap"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d42 = load("d42_for_seed_streams", D42_DIR / "run.py")
ic, ROWS, METHODS = d42.ic, d42.ROWS, d42.METHODS
D42_POOL_ARMS = d42.pool_arms
# This private copy of D42's module writes to D43's folder.
d42.HERE, d42.SHARDS, d42.GATE = HERE, HERE / "shards", HERE / "shards/gate.json"

BASE = 20261243
ENDS = ("lower", "upper")
MAIN_ARMS = ("refit", "fixed")
TWIN = {arm: f"{arm}_shared" for arm in MAIN_ARMS}
GATE_POOL = 7
LABEL = ("post hoc, descriptive; protocol results/h21/d42-seed-streams/protocol.md; D42 rerun with independent "
         "streams; rescore, not a try; ends are raw")


# Streams --------------------------------------------------------------------------------------------------------------

def d43_seed(purpose: str, j: int = 0, b: int = 0) -> tuple:
    """A non-zero tag per purpose and a non-zero last entry, so no seed is another one plus trailing zeros."""
    return {"slots": (BASE, 1), "counts": (BASE, 2, j + 1), "point_floor": (BASE, 3, j + 1),
            "inner_floor": (BASE, 4, j + 1, b), "keys": (BASE, 5, j + 1)}[purpose]


def d42_seed(purpose: str, j: int = 0, b: int = 0) -> tuple:
    return {"slots": (d42.SEED,), "counts": (d42.SEED, j), "point_floor": (d42.SEED, j, 0),
            "inner_floor": (d42.SEED, j, b), "keys": (d42.KEY_SEED, j)}[purpose]


def run_seeds(outer: int = d42.OUTER, inner: int = d42.INNER) -> list[tuple]:
    """Every seed the run uses."""
    per_pool = [d43_seed(p, j) for j in range(outer) for p in ("counts", "point_floor", "keys")]
    return [d43_seed("slots")] + per_pool + [d43_seed("inner_floor", j, b) for j in range(outer)
                                             for b in range(1, inner + 1)]


def first_draws(seed: tuple) -> tuple:
    return tuple(np.random.default_rng(seed).integers(0, 2**64, size=4, dtype=np.uint64).tolist())


def outer_slots() -> np.ndarray:
    raw = np.random.default_rng(d43_seed("slots")).integers(0, d42.N_PAIRS, size=(d42.OUTER, d42.N_PAIRS))
    return np.sort(raw, axis=1)


# One pool -------------------------------------------------------------------------------------------------------------

def with_point_floor(draws: dict, old_floor: float, new_floor: float) -> dict:
    """The same draws with the outer point (row 0) divided by another floor."""
    out = {row: values.copy() for row, values in draws.items()}
    for values in out.values():
        values[0] *= old_floor / new_floor
    return out


def pool_arms(data: dict, j: int, slots: np.ndarray, refit_axes: Path, draws: int, seed_of) -> dict:
    """D42's pool_arms with every seed taken from `seed_of`, plus each arm's shared twin (protocol, Secondary)."""
    def rng(purpose: str, b: int = 0) -> np.random.Generator:
        return np.random.default_rng(seed_of(purpose, j, b))

    weights = d42.weights_for(slots, data, rng("counts"), draws)
    failing = weights[:, data["failing"]]

    def floor(b: int, stream: np.random.Generator) -> float:
        return ic.ci.weighted_floor(data["failing_gaps"], failing[b], stream)

    floors = np.array([floor(0, rng("point_floor"))] + [floor(b, rng("inner_floor", b)) for b in range(1, draws + 1)])
    shared_floor = floor(0, rng("counts"))
    jack = d42.jackknife_weights(slots, data)
    keys = rng("keys").random((ic.ci.FLOOR_DRAWS, data["failing_gaps"].shape[1]))
    jack_floors = np.array([ic.bca_floor.common_keys_floor(data["failing_gaps"], w[data["failing"]], keys)
                            for w in jack])
    out = {"floor": float(floors[0]), "routes": float(weights[0].sum()), "failing": float(failing[0].sum())}
    for arm, axes in (("fixed", data["axes"]), ("refit", refit_axes)):
        values, jack_values = d42.ratios(data, weights, floors, axes), d42.ratios(data, jack, jack_floors, axes)
        out[arm] = (values, jack_values)
        out[TWIN[arm]] = (with_point_floor(values, floors[0], shared_floor), jack_values)
    return out


def use_streams(seed_of) -> None:
    """Point this private copy of D42's outer_pool at pool_arms with `seed_of`, and at the twin arms."""
    d42.pool_arms = lambda data, j, slots, axes, draws, _seed, _key_seed: pool_arms(data, j, slots, axes, draws, seed_of)
    d42.ARMS = (*MAIN_ARMS, *TWIN.values())


# Gates ----------------------------------------------------------------------------------------------------------------

def same_path_misses(work: Path) -> list[str]:
    """Gate 2: D42's stored outer pool through this file's pool_arms and D42's seeds."""
    stored = json.loads((D42_DIR / "results.json").read_text())
    want = stored["records"][GATE_POOL]
    use_streams(d42_seed)
    got = d42.outer_pool(d42.d39.pools(), stored["gate"]["truths"], GATE_POOL, np.array(want["slots"]), work)
    got["arms"] = {arm: got["arms"][arm] for arm in want["arms"]}
    return d42.size_test.differences(got, want)


def gate() -> None:
    if d42.pool_arms is not D42_POOL_ARMS:
        raise SystemExit("gate 1 needs D42's own pool_arms")
    d42.gate()
    print("D43 gate 1 passed: D42's gates 1 to 5 pass on this clone", flush=True)
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        misses = same_path_misses(Path(tmp))
    if misses:
        raise SystemExit("D43 gate 2 failed:\n" + "\n".join(misses[:20]))
    print(f"D43 gate 2 passed: D42's outer pool {GATE_POOL} reproduced in every field", flush=True)
    seeds = run_seeds()
    distinct = len({first_draws(s) for s in seeds})
    old_pair_same = first_draws(d42_seed("counts", 7)) == first_draws(d42_seed("point_floor", 7))
    if distinct != len(seeds) or not old_pair_same:
        raise SystemExit(f"D43 gate 3 failed: {distinct} distinct of {len(seeds)}; old pair same: {old_pair_same}")
    print(f"D43 gate 3 passed: {len(seeds)} streams pairwise distinct; D42's old pair identical", flush=True)
    slots = outer_slots()
    if slots.shape != (200, 100) or slots.min() < 0 or slots.max() > 99 or (np.diff(slots, axis=1) < 0).any():
        raise SystemExit("D43 gate 4 failed: outer slots malformed")
    print(f"D43 gate 4 passed: 200 outer pools; mean distinct pairs {np.mean([np.unique(s).size for s in slots]):.1f}",
          flush=True)
    record = json.loads(d42.GATE.read_text())
    d42.GATE.write_text(json.dumps(record | {"d43": {"same_path_pool": GATE_POOL, "distinct_streams": distinct}}) + "\n")


def shard(index: int, count: int) -> None:
    if not d42.GATE.exists() or "d43" not in json.loads(d42.GATE.read_text()):
        raise SystemExit("run the gate first")
    use_streams(d43_seed)
    d42.outer_slots = outer_slots
    d42.shard(index, count, math.inf)


# Reading --------------------------------------------------------------------------------------------------------------

def miss_counts(summary: dict) -> dict:
    return {row: {m: {end: summary["raw"][m]["rows"][row][f"{end}_miss"]["hits"] for end in ENDS} for m in METHODS}
            for row in ROWS}


def outside(new: dict, old_summary: dict, n: int) -> list[str]:
    """Rule part (b): the cells whose new miss share lies outside D42's stored Bonferroni interval."""
    out = []
    for row, m, end in ((r, m, e) for r in ROWS for m in METHODS for e in ENDS):
        low, high = old_summary["raw"][m]["rows"][row][f"{end}_miss"]["ci_bonferroni"]
        if not low <= new[row][m][end] / n <= high:
            out.append(f"{row} {m} {end}")
    return out


def verdict(case: int, cells_outside: list[str], d42_case: int = 3) -> dict:
    parts = {"a_case_unchanged": case == d42_case, "b_counts_inside": not cells_outside}
    return parts | {"cells_outside": cells_outside, "d42_call_holds": all(parts.values())}


def missed(interval: list | None, end: str, truth: float) -> bool:
    if interval is None:
        return False
    return truth < interval[0] if end == "lower" else truth > interval[1]


def changed_pools(records: list[dict], arm: str, truth: dict) -> dict:
    """Outer pools whose miss status differs between an arm and its shared twin."""
    def status(record: dict, name: str, row: str, m: str, end: str) -> bool:
        return missed(record["arms"][name]["gap"][row][m], end, truth[row])

    return {row: {m: {end: [r["j"] for r in records if status(r, arm, row, m, end) != status(r, TWIN[arm], row, m, end)]
                      for end in ENDS} for m in METHODS} for row in ROWS}


def merge(count: int) -> None:
    done = {r["j"] for i in range(count) for r in json.loads((d42.SHARDS / f"shard-{i}.json").read_text())}
    if done != set(range(d42.OUTER)):
        raise SystemExit(f"have {len(done)} of {d42.OUTER} outer pools; a partial count is not read (protocol)")
    use_streams(d43_seed)
    d42.merge(count)
    out = json.loads((HERE / "results.json").read_text())
    old = json.loads((D42_DIR / "results.json").read_text())
    if out["truth"] != old["truth"]:
        raise SystemExit("the truth differs from D42's")
    counts = {arm: miss_counts(s) for arm, s in out["summary"].items()}
    cases = {arm: d42.d39.reading(s)["case_raw"] for arm, s in out["summary"].items()}
    comparison = {
        "d42_counts": {arm: miss_counts(old["summary"][arm]) for arm in MAIN_ARMS}, "d43_counts": counts,
        "d42_case": old["reading"]["case_raw"], "d43_cases": cases,
        "rule": verdict(cases["refit"], outside(counts["refit"], old["summary"]["refit"], d42.OUTER)),
        "fixed_arm_cells_outside": outside(counts["fixed"], old["summary"]["fixed"], d42.OUTER),
        "twin_changed_pools": {arm: changed_pools(out["records"], arm, out["truth"]) for arm in MAIN_ARMS}}
    out |= {"label": LABEL, "protocol": "results/h21/d42-seed-streams/protocol.md",
            "seeds": {"base": BASE, "tags": {"slots": 1, "counts": 2, "point_floor": 3, "inner_floor": 4, "keys": 5}}}
    (HERE / "results.json").write_text(json.dumps({"comparison": comparison} | out, indent=1) + "\n")
    print(json.dumps(comparison, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("gate", "shard", "merge"))
    parser.add_argument("numbers", type=int, nargs="*")
    args = parser.parse_args()
    {"gate": gate, "shard": shard, "merge": merge}[args.step](*args.numbers)


if __name__ == "__main__":
    main()
