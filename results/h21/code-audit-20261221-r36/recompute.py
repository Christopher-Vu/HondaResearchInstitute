"""Code audit r36, part 2: 46 of D42's outer pools rerun from scratch without D42's code, compared record by record.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261221-r36/recompute.py gate
    for i in 0 1 2; do PYTHONPATH=src nice -n 15 /opt/miniconda3/bin/python results/h21/code-audit-20261221-r36/recompute.py shard $i 3 & done; wait
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261221-r36/recompute.py merge 3

The outer pools: "first" is j = 0 to 29, taken in order; "targeted" is every later pool whose stored m23 refit BCa upper
end lies below the truth plus 0.05, that is all of D42's 12 upper-end misses and the near ones. The targeted set is
picked on the outcome, so its counts check the code and say nothing about the miss rate.

Shared with D42 by necessity: the protocol's seeds, the pool files, and the frozen method scripts (cache_methods.py,
b3_behaviour.py, pool_axes.py, run on axes.sh lines 10-13, 15, 17 and 18). Written here, or taken from r35's
audit_ref.py and r34's bca_ref.py (which import none of the study's code): the outer slots, the cache cut with
repeated rows, the pair counts, the jackknife weights, the scorer, both floors, the gap, the intervals and the sides.
Two extra measurements per outer pool, both descriptive: a refit with each drawn pair once ("collapsed"), to show
whether repeated rows change the axes; and the outer point with its floor drawn from ALT independent streams, to see
what the outer-point floor stream being the inner pair-count stream (numpy pads seed tuples with zeros) can do.
"""
from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import contextlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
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


ref = load("audit_ref", REPO / "results/h21/code-audit-20261220-r35/audit_ref.py")
bca_ref = ref.bca_ref
METHODS_DIR = REPO / "docs/research/experiments/f2d-dev-simlingo"
POOLS = {
    "h21b": {"res": REPO / "results/h21/h21b", "inputs": REPO / "results/savio/f2d-h21b/pooled",
             "axes": REPO / "results/h21/h21b/axes"},
    "three_seed": {"res": REPO / "results/savio/f2d-h27/res3", "inputs": REPO / "results/savio/f2d-h27/pooled3",
                   "axes": REPO / "results/h27/axes3"},
}
# docs/research/experiments/h27-fresh-seeds/axes.sh lines 10, 11, 12, 13, 15, 17, 18
LINES = [
    ("cache_methods", ["{in}/cache-w50.npz", "--method", "m03", "--layer", "8", "--name", "m15-source",
                       "--output", "{ax}/m15-source.json"]),
    ("cache_methods", ["{in}/cache.npz", "--method", "m03", "--summary", "route", "--layer", "8", "--name",
                       "route-L8", "--output", "{ax}/route-L8.json"]),
    ("cache_methods", ["{in}/cache-w50.npz", "--method", "m03", "--layer", "8", "--dims", "64", "--name",
                       "m39-source", "--output", "{ax}/m39-source.json"]),
    ("cache_methods", ["{in}/cache.npz", "--method", "m03", "--summary", "route", "--layer", "20", "--name",
                       "route-L20", "--output", "{ax}/route-L20.json"]),
    ("b3_behaviour", ["{in}/cache.npz", "--output", "{ax}/b3_behaviour.json"]),
    ("pool_axes", ["--name", "m23-w50L8+routeL8", "--source", "{ax}/m15-source.json", "--source",
                   "{ax}/route-L8.json", "--output", "{ax}/m23.json"]),
    ("pool_axes", ["--name", "m40-w50L8pca64+routeL20", "--source", "{ax}/m39-source.json", "--source",
                   "{ax}/route-L20.json", "--output", "{ax}/m40.json"]),
]
ROWS = {"m23": "m23", "m40": "m40", "B3_behaviour": "b3_behaviour"}
SEED, KEY_SEED = 20261220, 20261221
OUTER, PAIRS, INNER = 200, 100, 500
D42 = REPO / "results/h21/paired-gap-double-bootstrap/results.json"
OUT = HERE / "recompute"
TOLERANCE = 1e-9
FIRST, NEAR, ALT = 30, 0.05, 20
_scripts: dict = {}


def script(name: str):
    if name not in _scripts:
        _scripts[name] = load(f"frozen_{name}", METHODS_DIR / f"{name}.py")
    return _scripts[name]


def pools() -> dict:
    out = {}
    for name, paths in POOLS.items():
        p = ref.load_pool(paths["res"])
        keys = sorted(set(p["pair"]))
        units = ref.primary_units(p)
        out[name] = p | {"keys": keys, "pair_idx": np.array([keys.index(k) for k in p["pair"]]),
                         "units": units, "unit_matrix": ref.unit_matrix(p, units), "paths": paths,
                         "pair_by_id": {e["id"]: ref.strip_seed(e["pair"])
                                        for e in json.loads((paths["res"] / "manifest.json").read_text())}}
    if out["h21b"]["keys"] != out["three_seed"]["keys"] or len(out["h21b"]["keys"]) != PAIRS:
        raise SystemExit("pools differ in pair keys")
    return out


def outer_slots() -> np.ndarray:
    return np.sort(np.random.default_rng(SEED).integers(0, PAIRS, size=(OUTER, PAIRS)), axis=1)


def refit(pool: dict, pair_copies: np.ndarray | None, work: Path) -> Path:
    """The frozen lines on the pool's caches with each route repeated as often as its pair's entry in pair_copies
    (copies adjacent, cache order kept); None leaves the caches uncut."""
    d = Path(tempfile.mkdtemp(dir=work))
    inputs = pool["paths"]["inputs"]
    if pair_copies is not None:
        keys = pool["keys"]
        for name in ("cache.npz", "cache-w50.npz"):
            with np.load(inputs / name) as archive:
                ids = archive["route_id"]
                copies = [int(pair_copies[keys.index(pool["pair_by_id"][str(r)])]) for r in ids]
                rows = np.concatenate([np.full(c, i) for i, c in enumerate(copies)]).astype(int)
                np.savez(d / name, **{k: archive[k][rows] if archive[k].ndim and archive[k].shape[0] == ids.shape[0]
                                      else archive[k] for k in archive.files})
        inputs = d
    axes = d / "axes"
    axes.mkdir()
    for module, args in LINES:
        saved, sys.argv = sys.argv, [module, *[a.format(**{"in": inputs, "ax": axes}) for a in args]]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                script(module).main()
        finally:
            sys.argv = saved
    for name in ("cache.npz", "cache-w50.npz"):
        (d / name).unlink(missing_ok=True)
    return axes


def axis_lists(axes: Path, stem: str) -> list[list[str]]:
    return [sorted(a["rollouts"]) for a in json.loads((axes / f"{stem}.json").read_text())["axes"]]


def scores(pool: dict, axes: Path, weights: np.ndarray) -> dict[str, np.ndarray]:
    return {row: ref.rank_averaged(ref.axes_matrix(axes / f"{stem}.json", pool["ids"]), pool["unit_matrix"], weights)
            for row, stem in ROWS.items()}


def cell(values: np.ndarray, jack: np.ndarray, truth: float) -> dict:
    point, draws = float(values[0]), values[1:][np.isfinite(values[1:])]
    out = {"point": point, "median": float(np.median(draws)), "sd": float(draws.std(ddof=1)),
           "undefined_draws": int(values.size - 1 - draws.size),
           "percentile": bca_ref.percentile(draws), "basic": bca_ref.basic(point, draws),
           "truth_share": float(np.mean(draws <= truth))}
    for rule in ("midrank", "strict"):
        b = bca_ref.bca(point, draws, jack, z0_rule=rule, quantile_rule="linear")
        out[f"bca_{rule}"] = {"interval": b["interval"], "z0": b["z0"], "acceleration": b["acceleration"],
                              "levels": b["levels"]}
    return out


def outer_pool(data: dict, j: int, slots: np.ndarray, truth: dict, work: Path) -> dict:
    counts = np.bincount(slots, minlength=PAIRS)
    picks = slots[np.random.default_rng((SEED, j)).integers(0, PAIRS, size=(INNER, PAIRS))]
    pair_w = np.zeros((INNER + 1, PAIRS))
    pair_w[0] = counts
    for b in range(INNER):
        np.add.at(pair_w[b + 1], picks[b], 1)
    pair_jack = np.array([counts - (np.arange(PAIRS) == s) for s in slots], dtype=float)
    per_pool, extra = {}, {}
    for name, pool in data.items():
        w, jw = pair_w[:, pool["pair_idx"]], pair_jack[:, pool["pair_idx"]]
        fu, fail = pool["unit_matrix"][:, pool["failed"]], pool["failed"]
        floors = np.array([ref.weighted_floor(fu, w[b, fail], np.random.default_rng((SEED, j, b)))
                           for b in range(INNER + 1)])
        alt_floors = np.array([ref.weighted_floor(fu, w[0, fail], np.random.default_rng((SEED, j, 0, 99 + k)))
                               for k in range(ALT)])
        keys = np.random.default_rng((KEY_SEED, j)).random((ref.FLOOR_DRAWS, int(fail.sum())))
        jack_floors = np.array([ref.keyed_floor(fu, row[fail], keys) for row in jw])
        refit_axes = refit(pool, counts, work)
        collapsed_axes = refit(pool, (counts > 0).astype(int), work)
        arms = {}
        for arm, axes in (("refit", refit_axes), ("fixed", pool["paths"]["axes"])):
            s, sj = scores(pool, axes, w), scores(pool, axes, jw)
            with np.errstate(invalid="ignore", divide="ignore"):
                arms[arm] = ({r: s[r] / floors for r in ROWS}, {r: sj[r] / jack_floors for r in ROWS},
                             {r: s[r][0] / alt_floors for r in ROWS})
        c0 = scores(pool, collapsed_axes, w[:1])
        extra[name] = {"axes_shared_with_collapsed": {
            row: sum(a in axis_lists(collapsed_axes, stem) for a in axis_lists(refit_axes, stem))
            for row, stem in ROWS.items()},
            "collapsed_point": {r: float(c0[r][0] / floors[0]) for r in ROWS},
            "floor": float(floors[0]), "alt_floors": alt_floors.tolist()}
        shutil.rmtree(refit_axes.parent)
        shutil.rmtree(collapsed_axes.parent)
        per_pool[name] = arms
    out = {"j": j, "slots": slots.tolist(), "distinct_pairs": int((counts > 0).sum()), "pools": extra, "arms": {}}
    for arm in ("refit", "fixed"):
        (hd, hj, ha), (td, tj, ta) = per_pool["h21b"][arm], per_pool["three_seed"][arm]
        out["arms"][arm] = {row: cell(hd[row] - td[row], hj[row] - tj[row], truth[row]) |
                            {"alt_points": (ha[row] - ta[row]).tolist(),
                             "collapsed_point": extra["h21b"]["collapsed_point"][row] -
                             extra["three_seed"]["collapsed_point"][row] if arm == "refit" else None,
                             "pool_points": {"h21b": float(hd[row][0]), "three_seed": float(td[row][0])}}
                            for row in ROWS}
        for row in ROWS:
            c = out["arms"][arm][row]
            draws = hd[row][1:] - td[row][1:]
            draws = draws[np.isfinite(draws)]
            c["alt_bca"] = [bca_ref.bca(p, draws, hj[row] - tj[row], z0_rule="midrank")["interval"]
                            for p in c["alt_points"]]
            c["alt_basic"] = [bca_ref.basic(p, draws) for p in c["alt_points"]]
    return out


def gate() -> None:
    data = pools()
    d42 = json.loads(D42.read_text())
    out = {"truth": {}, "full_refit_equals_stored": {}}
    full = {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for name, pool in data.items():
            for how, copies in (("uncut", None), ("repeated rows, every pair once", np.ones(PAIRS, dtype=int))):
                axes = refit(pool, copies, Path(tmp))
                for row, stem in ROWS.items():
                    out["full_refit_equals_stored"][f"{name} {how} {row}"] = (
                        axis_lists(axes, stem) == axis_lists(pool["paths"]["axes"], stem))
                shutil.rmtree(axes.parent)
            s = scores(pool, pool["paths"]["axes"], np.ones((1, len(pool["ids"]))))
            floor = ref.point_floor(pool["unit_matrix"][:, pool["failed"]])
            full[name] = {row: float(s[row][0] / floor) for row in ROWS}
    for row in ROWS:
        mine = full["h21b"][row] - full["three_seed"][row]
        out["truth"][row] = {"mine": mine, "stored": d42["truth"][row], "diff": mine - d42["truth"][row]}
    out["units"] = {name: p["units"] for name, p in data.items()}
    out["passed"] = (all(out["full_refit_equals_stored"].values()) and
                     all(abs(t["diff"]) <= TOLERANCE for t in out["truth"].values()))
    OUT.mkdir(exist_ok=True)
    (OUT / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if not out["passed"]:
        raise SystemExit("gate failed")


def jobs() -> list[int]:
    d = json.loads(D42.read_text())
    near = [r["j"] for r in d["records"] if r["arms"]["refit"]["gap"]["m23"]["bca"][1] < d["truth"]["m23"] + NEAR]
    return [*range(FIRST), *(j for j in near if j >= FIRST)]


def shard(index: int, count: int) -> None:
    gate_out = json.loads((OUT / "gate.json").read_text())
    if not gate_out["passed"]:
        raise SystemExit("run the gate first")
    data, slots = pools(), outer_slots()
    truth = {row: t["stored"] for row, t in gate_out["truth"].items()}
    path = OUT / f"shard-{index}.json"
    done = {r["j"]: r for r in json.loads(path.read_text())} if path.exists() else {}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for j in jobs()[index::count]:
            if j in done:
                continue
            start = time.monotonic()
            done[j] = outer_pool(data, j, slots[j], truth, Path(tmp)) | {"seconds": time.monotonic() - start}
            path.write_text(json.dumps([done[k] for k in sorted(done)]) + "\n")
            print(f"shard {index}: outer pool {j} done in {time.monotonic() - start:.0f} s", flush=True)


def differences(mine: dict, stored: dict) -> dict[str, float]:
    b = mine["bca_midrank"]
    pairs = [("point", mine["point"], stored["point"]), ("median", mine["median"], stored["median"]),
             ("sd", mine["sd"], stored["sd"]), ("truth_share", mine["truth_share"], stored["truth_share"]),
             ("z0", b["z0"], stored["bca_z0"]), ("acceleration", b["acceleration"], stored["bca_acceleration"])]
    pairs += [(f"{m} {i}", got[i], stored[m][i]) for m, got in
              (("percentile", mine["percentile"]), ("basic", mine["basic"]), ("bca", b["interval"])) for i in (0, 1)]
    return {name: abs(x - y) for name, x, y in pairs}


def tally_sides(mine: list[dict], stored: dict, truth: dict) -> dict:
    """Per arm, row and method: my miss counts, D42's stored counts on the same outer pools, and the disagreements."""
    out = {}
    for arm in ("refit", "fixed"):
        for row in ROWS:
            for method, key in (("percentile", None), ("basic", None), ("bca", "bca_midrank"), ("bca", "bca_strict")):
                got = [ref.side(truth[row], r["arms"][arm][row][key]["interval"] if key else r["arms"][arm][row][method])
                       for r in mine]
                want = [ref.side(truth[row], stored[r["j"]]["arms"][arm]["gap"][row][method]) for r in mine]
                out[f"{arm} {row} {key or method}"] = {
                    "mine_below": got.count("below"), "mine_above": got.count("above"),
                    "stored_below": want.count("below"), "stored_above": want.count("above"),
                    "disagreements": sum(a != b for a, b in zip(got, want))}
    return out


def independent_floor_effect(mine: list[dict], truth: dict) -> dict:
    """What ALT outer-point floors from streams that share nothing with the pair counts do to the point and the ends."""
    out = {}
    for arm in ("refit", "fixed"):
        for row in ROWS:
            cells = [r["arms"][arm][row] for r in mine]
            shift = np.array([[p - c["point"] for p in c["alt_points"]] for c in cells])
            per_pool = shift.mean(axis=1)
            entry = {"point_shift_mean": float(per_pool.mean()), "point_shift_se": float(per_pool.std(ddof=1) / len(mine) ** 0.5),
                     "point_shift_mean_abs": float(np.abs(shift).mean()), "point_shift_max_abs": float(np.abs(shift).max())}
            for method, base, alt in (("bca", lambda c: c["bca_midrank"]["interval"], "alt_bca"),
                                      ("basic", lambda c: c["basic"], "alt_basic")):
                now = [ref.side(truth[row], base(c)) for c in cells]
                then = [[ref.side(truth[row], c[alt][k]) for c in cells] for k in range(ALT)]
                moved = [sum(a != b for a, b in zip(now, t)) for t in then]
                entry[method] = {"below_now": now.count("below"), "above_now": now.count("above"),
                                 "below_per_stream": [t.count("below") for t in then],
                                 "above_per_stream": [t.count("above") for t in then],
                                 "sides_moved_per_stream": moved, "comparisons": ALT * len(mine),
                                 "largest_upper_end_move": float(max(abs(c[alt][k][1] - base(c)[1])
                                                                     for c in cells for k in range(ALT))),
                                 "pools_that_move": {mine[i]["j"]: sum(t[i] != now[i] for t in then)
                                                     for i in range(len(mine)) if any(t[i] != now[i] for t in then)}}
            out[f"{arm} {row}"] = entry
    return out


def averaged_floor(mine: list[dict], stored: dict, truth: float) -> dict:
    """m23, refit arm: BCa's upper end if the outer point's floors were the mean over the ALT streams (ALT x 2,000 floor
    draws), read off the end's values at the ALT + 1 points computed for that pool (the end rises with the point). Every
    outer pool not rerun is a stored non-miss, so the misses counted here are a floor for the count of 200."""
    rows = []
    for r in mine:
        c, pools_ = r["arms"]["refit"]["m23"], r["pools"]
        point = {n: c["pool_points"][n] * pools_[n]["floor"] / np.mean(pools_[n]["alt_floors"]) for n in POOLS}
        points = np.array([*c["alt_points"], c["point"]])
        ends = np.array([*(b[1] for b in c["alt_bca"]), c["bca_midrank"]["interval"][1]]) - truth
        order = np.argsort(points)
        rows.append({"j": r["j"], "stored": float(ends[-1]), "lowest": float(ends.min()), "highest": float(ends.max()),
                     "at_averaged_floor": float(np.interp(point["h21b"] - point["three_seed"], points[order], ends[order])),
                     "end_rises_with_point": bool((np.diff(ends[order]) >= -1e-12).all())})
    rerun = {r["j"] for r in mine}
    return {"upper_misses_at_averaged_floor": sum(x["at_averaged_floor"] < 0 for x in rows),
            "stored_upper_misses_among_pools_not_rerun": sum(s["arms"]["refit"]["gap"]["m23"]["bca"][1] < truth
                                                             for j, s in stored.items() if j not in rerun),
            "all_ends_rise_with_point": all(x["end_rises_with_point"] for x in rows),
            "point_sd_from_one_floor_draw": float(np.mean([np.std(r["arms"]["refit"]["m23"]["alt_points"], ddof=1)
                                                           for r in mine])),
            "upper_end_minus_truth": rows}


def repeated_rows_effect(first: list[dict], truth: dict) -> dict:
    out = {}
    for row in ROWS:
        def about(key: str, arm: str = "refit") -> dict:
            v = np.array([r["arms"][arm][row][key] for r in first]) - truth[row]
            return {"shift": float(v.mean()), "sd": float(v.std(ddof=1))}

        gap = np.array([r["arms"]["refit"][row]["collapsed_point"] - r["arms"]["refit"][row]["point"] for r in first])
        out[row] = {"repeated rows (D42 refit)": about("point"), "each drawn pair once": about("collapsed_point"),
                    "stored axes (fixed)": about("point", "fixed"),
                    "collapsed_minus_repeated": {"mean": float(gap.mean()), "se": float(gap.std(ddof=1) / len(gap) ** 0.5),
                                                 "mean_abs": float(np.abs(gap).mean()), "max_abs": float(np.abs(gap).max())},
                    "axes_of_10_shared_with_collapsed_refit": {
                        n: {"mean": float(np.mean(v)), "min": int(min(v)), "max": int(max(v))} for n in POOLS
                        for v in [[r["pools"][n]["axes_shared_with_collapsed"][row] for r in first]]}}
    return out


def merge(count: int) -> None:
    gate_out = json.loads((OUT / "gate.json").read_text())
    truth = {row: t["stored"] for row, t in gate_out["truth"].items()}
    stored = {r["j"]: r for r in json.loads(D42.read_text())["records"]}
    mine = sorted((r for i in range(count) for r in json.loads((OUT / f"shard-{i}.json").read_text())),
                  key=lambda r: r["j"])
    if [r["j"] for r in mine] != sorted(jobs()):
        raise SystemExit(f"have {len(mine)} of {len(jobs())}")
    first, targeted = [r for r in mine if r["j"] < FIRST], [r for r in mine if r["j"] >= FIRST]
    cells = [(r, stored[r["j"]], arm, row) for r in mine for arm in ("refit", "fixed") for row in ROWS]
    out = {"label": "code audit r36, 46 of D42's outer pools rerun from scratch without D42's code",
           "outer_pools": {"first": [r["j"] for r in first], "targeted": [r["j"] for r in targeted]},
           "gate": gate_out,
           "slots_equal": all(r["slots"] == stored[r["j"]]["slots"] for r in mine),
           "distinct_equal": all(r["distinct_pairs"] == stored[r["j"]]["distinct_pairs"] for r in mine),
           "undefined_equal": all(r["arms"][a][row]["undefined_draws"] == s["arms"][a]["gap"][row]["undefined_draws"]
                                  for r, s, a, row in cells),
           "largest_floor_diff": max(abs(r["pools"][n]["floor"] - stored[r["j"]]["floor"][n]) for r in mine for n in POOLS),
           "largest_pool_point_diff": max(abs(r["arms"][a][row]["pool_points"][n] - s["arms"][a][n][row]["point"])
                                          for r, s, a, row in cells for n in POOLS),
           "largest_gap_cell_diff": max(max(differences(r["arms"][a][row], s["arms"][a]["gap"][row]).values())
                                        for r, s, a, row in cells),
           "gap_values_compared": sum(len(differences(r["arms"][a][row], s["arms"][a]["gap"][row])) for r, s, a, row in cells),
           "sides_first": tally_sides(first, stored, truth), "sides_targeted": tally_sides(targeted, stored, truth),
           "independent_floor": {"streams": ALT, "first": independent_floor_effect(first, truth),
                                 "all_rerun_pools": independent_floor_effect(mine, truth),
                                 "m23_refit_bca_upper": averaged_floor(mine, stored, truth["m23"])},
           "repeated_rows_first": repeated_rows_effect(first, truth), "seconds": [r["seconds"] for r in mine]}
    out["side_disagreements"] = sum(v["disagreements"] for part in ("sides_first", "sides_targeted")
                                    for v in out[part].values())
    (HERE / "recompute.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("gate", "seconds")}, indent=1))


def main() -> None:
    step, *numbers = sys.argv[1:]
    if step == "gate":
        gate()
    elif step == "shard":
        shard(*map(int, numbers))
    elif step == "merge":
        merge(*map(int, numbers))
    elif step == "one":
        j = int(numbers[0])
        gate_out = json.loads((OUT / "gate.json").read_text())
        truth = {row: t["stored"] for row, t in gate_out["truth"].items()}
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            start = time.monotonic()
            r = outer_pool(pools(), j, outer_slots()[j], truth, Path(tmp))
        s = {x["j"]: x for x in json.loads(D42.read_text())["records"]}[j]
        print({f"{a} {row}": max(differences(r["arms"][a][row], s["arms"][a]["gap"][row]).values())
               for a in ("refit", "fixed") for row in ROWS}, f"{time.monotonic() - start:.0f} s")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
