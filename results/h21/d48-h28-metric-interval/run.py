"""D48 (post hoc, descriptive): H28's caption read under three other metrics, three other interval methods and the reverse tie order.

Protocol docs/research/experiments/d48-h28-metric-interval/protocol.md (ff9cc553), committed before this file. Loading, units and the
scorer are H28's read.py through D46's run.py; BCa is bca-floor's; the reverse tie order is code audit r37's. Nothing is refit, and
nothing here can change H28's locked not_shown.

    OMP_NUM_THREADS=2 PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d48-h28-metric-interval/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d46 = load("d46_h28_seeds_units", REPO / "results/h21/d46-h28-seeds-units/run.py")
read, h27, views = d46.read, d46.h27, d46.views
bca_floor = load("bca_floor", REPO / "results/h21/bca-floor/run.py")
r37 = load("score_r37", REPO / "results/h21/code-audit-20261224-r37/score_r37.py")

PROTOCOL = REPO / "docs/research/experiments/d48-h28-metric-interval/protocol.md"
PROTOCOL_COMMIT = "ff9cc553"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown; no variant is a read"
H28 = d46.H28
POOLS = d46.POOLS
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
TOP = {"top1": 1, "top5": 5}
METRICS = ("rank_averaged", "top1", "top5", "top10")
TIES = ("locked", "reversed")
CAPTION = {"locked": "caption", "reversed": "caption_reversed"}
METHODS = ("percentile", "bca", "pair_and_seed", "two_stage")
MC_SEEDS = (1, 2, 3, 4, 5)
STAGE2 = 48
DRAWS = h27.DRAWS
GATE_TOL, R37_TOL, SUM_TOL = 1e-9, 1e-6, 1e-12


def unit_scores(model, weights: np.ndarray, runs: list, units: list[str]) -> dict[str, np.ndarray]:
    """(runs, units, draws) per metric, from the scorer's own functions: rank-averaged and top-10 over the first 10 distinct
    groups; top-k as run_unit_scores' best match over the first k distinct groups only."""
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = views.membership([model.failing_slice(g) for g in units], index)
    out = {metric: [] for metric in METRICS}
    for run in runs:
        kept = [frozenset(r for r in axis if r in index) for axis in run]
        full = views.run_unit_scores(views.membership(views.first_distinct(kept), index), gaps, weights)
        out["rank_averaged"].append(full["rank_averaged"])
        out["top10"].append(full["top10"])
        for metric, k in TOP.items():
            cut = views.membership(views.first_distinct(kept, k), index)
            out[metric].append(views.run_unit_scores(cut, gaps, weights)["top10"])
    return {metric: np.stack(v) for metric, v in out.items()}


def row_score(stacked: np.ndarray) -> np.ndarray:
    """The locked row score per draw: median over runs of the run's mean over units (score_views.model_row_scores)."""
    return np.median(stacked.mean(axis=1), axis=0)


def pair_and_seed(route: dict) -> str:
    """Cluster key for method 3a: one pair on one seed."""
    return f"{views.pair_key(route)}|{route['seed']}"


def cluster_keyed(model, key):
    """The same routes with build_pool's resampling key (the manifest pair) replaced by key(route)."""
    return type(model)(model.name, [{**r, "pair": key(r)} for r in model.routes])


def two_stage_weights(model, first: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Method 3b: stage 1 is `first` (build_pool weights: row 0 the full pool, each route weighted by its pair's count c);
    within a pair drawn c times its s seed copies are drawn c x s times with equal shares. Pairs sorted, copies by seed."""
    pairs = [views.pair_key(r) for r in model.routes]
    copies = [(p, r["seed"]) for p, r in zip(pairs, model.routes)]
    out = first.copy()
    for pair in sorted(set(pairs)):
        columns = [i for i, p in enumerate(pairs) if p == pair]
        count = first[1:, columns[0]]
        assert (first[:, columns] == first[:, [columns[0]]]).all(), f"pair {pair} has unequal stage-1 weights"
        members = sorted({copies[i] for i in columns}, key=lambda c: c[1])
        drawn = rng.multinomial(count.astype(np.int64) * len(members), np.full(len(members), 1 / len(members)))
        for j, copy in enumerate(members):
            out[1:, [i for i in columns if copies[i] == copy]] = drawn[:, [j]]
    return out


def leave_one_pair_out(model) -> np.ndarray:
    """(pairs, routes) jackknife weights: row i drops pair i with all its seeds, as bca_floor.jackknife builds them."""
    pairs = [views.pair_key(r) for r in model.routes]
    return np.array([[float(p != removed) for p in pairs] for removed in sorted(set(pairs))])


def rests_on(side: str) -> list[int]:
    """The interval ends (0 lower, 1 upper) that decide a side of zero."""
    return {"above 0": [0], "below 0": [1], "includes 0": [0, 1]}[side]


def schemes(model, pool_index: int) -> dict[str, np.ndarray]:
    """Every weight matrix the pool is scored on. All rows of the pool share them, so every contrast is paired."""
    out = {f"seed{s}": h27.build_pool({"h28": model}, DRAWS, s).weights["h28"] for s in (0, *MC_SEEDS)}
    out["pair_and_seed"] = h27.build_pool({"h28": cluster_keyed(model, pair_and_seed)}, DRAWS, 0).weights["h28"]
    out["two_stage"] = two_stage_weights(model, out["seed0"], np.random.default_rng([STAGE2, pool_index]))
    out["jackknife"] = leave_one_pair_out(model)
    return out


def row_runs(pool: dict) -> dict[str, list]:
    caption = H28 / f"axes-{pool['stem']}.json"
    runs = {"caption": views.read_axes(caption), "caption_reversed": r37.flip_ties(caption)}
    return runs | {row: views.read_axes(pool["axes"] / f"{stem}.json") for row, stem in RIVALS.items()}


def score_rows(model, weights: np.ndarray, runs: dict, units: list[str]) -> dict[str, dict[str, np.ndarray]]:
    return {row: unit_scores(model, weights, r, units) for row, r in runs.items()}


def contrast_cells(scored: dict, rival: str, caption: str, metric: str) -> dict:
    """Caption minus rival on one metric under every method; percentile ends at seeds 0 to 5 for the Monte Carlo spread."""
    pair = {k: (row_score(s[caption][metric]), row_score(s[rival][metric])) for k, s in scored.items()}
    out = {"percentile": views.contrast(*pair["seed0"])}
    diff, jack = pair["seed0"][0] - pair["seed0"][1], pair["jackknife"][0] - pair["jackknife"][1]
    b = bca_floor.bca(float(diff[0]), diff[1:], jack)
    out["bca"] = {"delta": float(diff[0]), "interval": b["interval"], "z0": b["z0"],
                  "acceleration": b["acceleration"], "levels": b["levels"], "unstable": b["unstable"]}
    for method in ("pair_and_seed", "two_stage"):
        out[method] = views.contrast(*pair[method])
    for cell in out.values():
        cell["side"] = "undefined" if cell["interval"] is None else d46.word(cell["interval"])
    bc = out["bca"]
    bc["rests_on_unstable"] = None if bc["interval"] is None else any(bc["unstable"][i] for i in rests_on(bc["side"]))
    ends = np.array([views.contrast(*pair[f"seed{s}"])["interval"] for s in (0, *MC_SEEDS)])
    out["monte_carlo"] = {"intervals": {str(s): e.tolist() for s, e in zip((0, *MC_SEEDS), ends)},
                          "range": [float(np.ptp(ends[:, 0])), float(np.ptp(ends[:, 1]))],
                          "sd_seeds_1_5": [float(ends[1:, 0].std(ddof=1)), float(ends[1:, 1].std(ddof=1))],
                          "sides": sorted({d46.word(list(e)) for e in ends})}
    out["beyond_monte_carlo"] = beyond_monte_carlo(out)
    return out


def beyond_monte_carlo(cell: dict) -> dict[str, list[bool] | None]:
    """Per method, whether each end moves from the locked (seed-0 percentile) end by more than that end's range over seeds 0-5."""
    base, spread = cell["percentile"]["interval"], cell["monte_carlo"]["range"]
    return {m: None if cell[m]["interval"] is None else
            [abs(cell[m]["interval"][i] - base[i]) > spread[i] for i in (0, 1)] for m in METHODS}


def gate(model, units: list[str], scored0: dict, stored: dict, order_free: dict, r37_cell: dict) -> dict:
    """Protocol gate on seed 0 and the locked tie order, checked before any variant is computed."""
    diffs, sums = [], []
    for row in ("caption", *RIVALS):
        cell = stored["rows"][row]
        for metric in ("rank_averaged", "top10"):
            diffs.append(abs(row_score(scored0[row][metric])[0] - cell[metric]))
        medians = np.median(scored0[row]["rank_averaged"], axis=0)[:, 0]
        diffs += [abs(m - cell["per_unit"][f"h28:{u}"]) for u, m in zip(units, medians)]
    for row in scored0:
        for metric in METRICS:
            stacked = scored0[row][metric]
            sums.append(float(np.abs(d46.median_run_unit_scores(stacked).mean(axis=0) - row_score(stacked)).max()))
    for rival in RIVALS:
        mine = views.contrast(row_score(scored0["caption"]["rank_averaged"]), row_score(scored0[rival]["rank_averaged"]))
        want = stored["caption_minus"][rival]
        diffs += [abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [want["delta"], *want["interval"]])]
    free = order_free["top10"]["rows"]["caption"]
    diffs.append(abs(row_score(scored0["caption"]["top10"])[0] - free["score"]))
    for rival in ("B3_behaviour", "m23"):
        mine = views.contrast(row_score(scored0["caption"]["top10"]), row_score(scored0[rival]["top10"]))
        want = free[f"minus_{rival}"]
        diffs += [abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [want["delta"], *want["interval"]])]
    primary = views.contrast(row_score(scored0["caption"]["rank_averaged"]), row_score(scored0["B3_behaviour"]["rank_averaged"]))
    word = read.decide(len(model.ids), len(units), 0.0, primary["interval"])
    flipped = views.contrast(row_score(scored0["caption_reversed"]["rank_averaged"]),
                             row_score(scored0["B3_behaviour"]["rank_averaged"]))
    r37_diff = max(abs(a - b) for a, b in zip([flipped["delta"], *flipped["interval"]],
                                               [r37_cell["delta"], *r37_cell["interval"]]))
    top10_tie = float(np.abs(row_score(scored0["caption_reversed"]["top10"]) - row_score(scored0["caption"]["top10"])).max())
    out = {"largest_difference": max(diffs), "values_checked": len(diffs), "largest_sum_error": max(sums),
           "word": word, "stored_word": stored["result"], "r37_reversed_difference": r37_diff,
           "top10_tie_change": top10_tie}
    assert out["largest_difference"] < GATE_TOL, out
    assert out["largest_sum_error"] < SUM_TOL, out
    assert word == stored["result"], out
    assert r37_diff < R37_TOL, out
    assert top10_tie < SUM_TOL, out
    return out


def per_unit_means(scored0: dict, units: list[str]) -> dict:
    """Point per-unit scores behind each row score: D46's median-run split for the caption rows, the run itself otherwise."""
    return {metric: {row: dict(zip(units, d46.median_run_unit_scores(s[metric])[:, 0].tolist())) for row, s in scored0.items()}
            for metric in METRICS}


def pool_result(name: str, pool: dict, pool_index: int, r37_cells: dict) -> dict:
    model = d46.load(pool)
    stored = json.loads((H28 / f"read-{pool['stem']}.json").read_text())
    assert stored["failing_without_frames"] == [], "a failing route lacks frames; worst_missing would not be 0"
    units = stored["primary_units"]
    runs = row_runs(pool)
    weights = schemes(model, pool_index)
    scored = {"seed0": score_rows(model, weights["seed0"], runs, units)}
    order_free = json.loads((H28 / f"order-free-{pool['stem']}.json").read_text())
    checked = gate(model, units, scored["seed0"], stored, order_free, r37_cells[pool["stem"]]["r1_ties_reversed"])
    print(f"{name}: gate passed {checked}", flush=True)
    scored |= {k: score_rows(model, w, runs, units) for k, w in weights.items() if k != "seed0"}
    out = {"routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)), "units": units,
           "pairs": int(weights["jackknife"].shape[0]),
           "pair_and_seed_clusters": len({pair_and_seed(r) for r in model.routes}),
           "stored_word": stored["result"], "gate": checked,
           "points": {m: {row: float(row_score(s[m])[0]) for row, s in scored["seed0"].items()} for m in METRICS},
           "per_unit": per_unit_means(scored["seed0"], units), "contrasts": {}}
    for tie in TIES:
        out["contrasts"][tie] = {}
        for rival in RIVALS:
            cells = {m: contrast_cells(scored, rival, CAPTION[tie], m) for m in METRICS}
            for cell in cells.values():
                for method in METHODS:
                    if cell[method]["interval"] is not None:
                        cell[method]["word"] = read.decide(out["routes"], len(units), 0.0, cell[method]["interval"])
                cell["monte_carlo"]["words"] = sorted({read.decide(out["routes"], len(units), 0.0, e)
                                                       for e in cell["monte_carlo"]["intervals"].values()})
            out["contrasts"][tie][rival] = cells
    return out


def statements(pools: dict) -> dict:
    """The protocol's fixed descriptions for caption minus B3-behaviour."""
    out = {}
    for name, p in pools.items():
        c = {tie: p["contrasts"][tie]["B3_behaviour"] for tie in TIES}
        out[name] = {
            "metric": {f"{tie}/{method}": {m: c[tie][m][method]["side"] for m in METRICS} for tie in TIES for method in METHODS},
            "method": {f"{tie}/{m}": {method: c[tie][m][method]["side"] for method in METHODS} for tie in TIES for m in METRICS},
            "tie": {f"{m}/{method}": {tie: c[tie][m][method]["side"] for tie in TIES} for m in METRICS for method in METHODS},
            "seed": {f"{tie}/{m}": c[tie][m]["monte_carlo"]["words"] for tie in TIES for m in METRICS}}
        for kind, cells in out[name].items():
            for key, found in list(cells.items()):
                values = found if kind == "seed" else list(found.values())
                cells[key] = {"found": found, "stable": len(set(values)) == 1}
    return out


def decision_table(pools: dict) -> list[dict]:
    rows = []
    for name, p in pools.items():
        for tie in TIES:
            for m in METRICS:
                cell = p["contrasts"][tie]["B3_behaviour"][m]
                for method in METHODS:
                    c = cell[method]
                    rows.append({"pool": name, "tie": tie, "metric": m, "method": method, "delta": c["delta"],
                                 "interval": c["interval"], "side": c["side"], "word": c.get("word"),
                                 "stored_word": p["stored_word"],
                                 "differs": None if c["interval"] is None else c["word"] != p["stored_word"],
                                 "rests_on_unstable": c.get("rests_on_unstable"),
                                 "beyond_monte_carlo": cell["beyond_monte_carlo"][method]})
    return rows


def fmt(cell: dict) -> str:
    if cell["interval"] is None:
        return "undefined"
    low, high = cell["interval"]
    return f"{cell['delta']:+.3f} [{low:+.3f}, {high:+.3f}]"


def main() -> None:
    start = time.time()
    r37_cells = json.loads((REPO / "results/h21/code-audit-20261224-r37/score.json").read_text())["h27"]
    pools = {name: pool_result(name, pool, i, r37_cells) for i, (name, pool) in enumerate(POOLS.items())}
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "draws": DRAWS, "bootstrap_seeds": {"locked": 0, "monte_carlo": list(MC_SEEDS), "stage2": [STAGE2, "pool index"]},
           "pools": pools, "statements": statements(pools), "decision_table": decision_table(pools)}
    out["seconds"] = round(time.time() - start, 1)
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for row in out["decision_table"]:
        flag = " DIFFERS" if row["differs"] else ""
        print(f"{row['pool']} {row['tie']:8s} {row['metric']:13s} {row['method']:13s} {fmt(row):28s} {row['side']:10s} "
              f"{row['word']}{flag}{' unstable' if row['rests_on_unstable'] else ''} mc {row['beyond_monte_carlo']}")
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
