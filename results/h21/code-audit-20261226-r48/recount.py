"""Code audit r48: an independent recount of D54 (size-matched relabelling null on H28's caption row, pool P5).

Written from docs/research/experiments/d54-h28-size-null/protocol.md and H28's committed scorer (read.py, which loads
score_views and chance). D54's run.py, D46's and D52's code are not imported. Every score goes through
score_views.model_row_scores; a second, separate count of the same scores from label tallies checks it on every draw.

    OMP_NUM_THREADS=2 PYTHONPATH=src python results/h21/code-audit-20261226-r48/recount.py --seed 48 --draws 10000
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("h28_read", REPO / "docs/research/experiments/h28-fresh-captions/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
h27 = read.h27
views = vars(sys.modules["score_views"])  # the scorer module read.py loaded

RES = REPO / "results/savio/f2d-h27/res-s27-31all"
CAPTION = REPO / "results/h28/axes-s27-31.json"
BEHAVIOUR = REPO / "results/savio/f2d-h27/axes-s27-31all/b3_behaviour.json"
H28_READ = REPO / "results/h28/read-s27-31.json"
H28_ORDER_FREE = REPO / "results/h28/order-free-s27-31.json"
SEEDS = (27, 28, 29, 30, 31)
GATE_TOL = 1e-4
QUANTILES = (0.5, 2.5, 5, 25, 50, 75, 95, 97.5, 99.5)
METRICS = ("rank_averaged", "top10")
BUDGET = 10


def load_p5():
    full = h27.load_model("h28", RES / "manifest.json", RES / "routes.jsonl", None)
    described = {m["route"] for m in json.loads((REPO / "results/h28/mapping.json").read_text())["mapping"].values()}
    missing = {r["id"] for r in full.routes if r["failed"]} - described
    model = type(full)(full.name, [r for r in full.routes if r["id"] not in missing])
    units = h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]
    return model, units, sorted(missing)


def structure(model, runs) -> dict:
    failing = [r for r in model.routes if r["failed"]]
    failing_ids = {r["id"] for r in failing}
    out = {"routes": len(model.ids), "failing": len(failing),
           "failing_by_seed": {s: sum(r["seed"] == s for r in failing) for s in SEEDS}, "runs": []}
    for run in runs:
        members = [m for g in run for m in g]
        out["runs"].append({"groups": len(run), "sizes": [len(g) for g in run],
                            "disjoint": len(members) == len(set(members)),
                            "only_failing": set(members) <= failing_ids,
                            "left_out": len(failing_ids - set(members))})
    return out


class Relabeller:
    """Per run, a label on every failing route of P5 (its group's place, or -1); shuffled within each seed."""

    def __init__(self, model, runs):
        self.failing = [r["id"] for r in model.routes if r["failed"]]
        seed_of = {r["id"]: r["seed"] for r in model.routes}
        self.by_seed = [np.array([i for i, rid in enumerate(self.failing) if seed_of[rid] == s]) for s in SEEDS]
        self.labels = []
        for run in runs:
            place = {rid: g for g, group in enumerate(run) for rid in group}
            self.labels.append(np.array([place.get(rid, -1) for rid in self.failing]))
        self.n_groups = [len(run) for run in runs]

    def draw(self, rng: np.random.Generator | None) -> list[np.ndarray]:
        out = []
        for labels in self.labels:
            new = labels.copy()
            if rng is not None:
                for positions in self.by_seed:
                    new[positions] = rng.permutation(labels[positions])
            out.append(new)
        return out

    def as_runs(self, labelled: list[np.ndarray]) -> list[list[list[str]]]:
        ids = np.array(self.failing)
        return [[ids[labels == g].tolist() for g in range(n)] for labels, n in zip(labelled, self.n_groups)]


def scorer_points(model, runs, units) -> dict[str, np.ndarray]:
    """(runs, units) point scores per metric, through the locked scorer at weight 1 on every route."""
    scores = views["model_row_scores"](model, np.ones((1, len(model.ids))), runs, units)
    return {m: scores[m]["per_run_point"] for m in METRICS}


class TallyScorer:
    """The same point scores from label tallies: Jaccard = shared / (group size + unit size - shared)."""

    def __init__(self, model, relabeller: Relabeller, units):
        failing = relabeller.failing
        slices = [model.failing_slice(u) for u in units]
        self.in_unit = np.array([[rid in s for rid in failing] for s in slices])
        self.unit_size = self.in_unit.sum(axis=1)

    def points(self, labelled: list[np.ndarray], n_groups: list[int]) -> dict[str, np.ndarray]:
        out = {m: [] for m in METRICS}
        for labels, n in zip(labelled, n_groups):
            sizes = np.bincount(labels[labels >= 0], minlength=n)
            shared = np.stack([np.bincount(labels[row & (labels >= 0)], minlength=n) for row in self.in_unit])
            jac = shared / (sizes[None, :] + self.unit_size[:, None] - shared)
            running = np.maximum.accumulate(jac[:, :BUDGET], axis=1)
            padded = np.concatenate([running, np.repeat(running[:, -1:], BUDGET - running.shape[1], axis=1)], axis=1)
            out["rank_averaged"].append(padded.mean(axis=1))
            out["top10"].append(padded[:, -1])
        return {m: np.stack(v) for m, v in out.items()}


def median_run_split(points: np.ndarray) -> np.ndarray:
    """(runs, units) -> (units,): the unit scores of the median run by mean over units (two middle runs averaged)."""
    order = np.argsort(points.mean(axis=1), kind="stable")
    n = len(order)
    return points[[order[(n - 1) // 2], order[n // 2]]].mean(axis=0)


def row(points: np.ndarray) -> float:
    return float(np.median(points.mean(axis=1)))


def gate(model, units, relabeller: Relabeller, runs) -> dict:
    committed = json.loads(H28_READ.read_text())
    order_free = json.loads(H28_ORDER_FREE.read_text())
    same = relabeller.as_runs(relabeller.draw(None))
    identical = all([frozenset(g) for g in a] == [frozenset(g) for g in b] for a, b in zip(same, runs))
    caption = scorer_points(model, same, units)
    (behaviour_run,) = views["read_axes"](BEHAVIOUR)
    behaviour = scorer_points(model, [behaviour_run], units)
    pool = h27.build_pool({"h28": model}, h27.DRAWS, 0)
    weights = pool.weights["h28"]
    cap_draws = views["model_row_scores"](model, weights, same, units)["rank_averaged"]["score"]
    beh_draws = views["model_row_scores"](model, weights, [behaviour_run], units)["rank_averaged"]["score"]
    lead = views["contrast"](cap_draws, beh_draws)
    failing_gaps = h27.real_pool(model, units)["failing_gaps"]
    b1 = {m: h27.method_free_floor(failing_gaps, h27.DRAWS, 0, metric=m)["best_size_mean"] for m in METRICS}
    rows = committed["rows"]
    checks = {
        "caption rank_averaged": (row(caption["rank_averaged"]), rows["caption"]["rank_averaged"]),
        "caption top10": (row(caption["top10"]), rows["caption"]["top10"]),
        "B3_behaviour rank_averaged": (row(behaviour["rank_averaged"]), rows["B3_behaviour"]["rank_averaged"]),
        "B3_behaviour top10": (row(behaviour["top10"]), rows["B3_behaviour"]["top10"]),
        "lead delta": (lead["delta"], rows["caption"]["minus_B3_behaviour"]["delta"]),
        "lead low": (lead["interval"][0], rows["caption"]["minus_B3_behaviour"]["interval"][0]),
        "lead high": (lead["interval"][1], rows["caption"]["minus_B3_behaviour"]["interval"][1]),
        "B1 rank_averaged": (b1["rank_averaged"], committed["floor"]),
        "B1 top10": (b1["top10"], order_free["top10"]["floor"]),
    }
    diffs = {k: abs(a - b) for k, (a, b) in checks.items()}
    passed = identical and max(diffs.values()) < GATE_TOL and units == committed["primary_units"]
    return {"passed": passed, "identity_returns_stored_groups": identical, "largest_difference": max(diffs.values()),
            "by_check": {k: {"recount": a, "committed": b, "difference": diffs[k]} for k, (a, b) in checks.items()},
            "values": {"caption": {m: row(caption[m]) for m in METRICS},
                       "B3_behaviour": {m: row(behaviour[m]) for m in METRICS}, "B1_random": b1, "lead": lead},
            "caption_points": caption}


def place_word(p: float) -> str:
    if p == 0:
        return "above every null draw"
    if p < 0.025:
        return "in the null's top tail"
    return "inside the null" if p <= 0.975 else "below the null"


def beat_word(s: float) -> str:
    if s < 0.025:
        return "sizes alone almost never beat behaviour"
    return "sizes alone beat behaviour in a minority of draws" if s < 0.5 else "sizes alone beat behaviour in most draws"


def answer(p: float, s: float) -> str:
    if p < 0.025:
        return "the lead does not come from the sizes" if s < 0.5 else \
            "sizes alone beat behaviour, and the members add more"
    return "the lead comes from the sizes" if s >= 0.5 else \
        "the caption row is not told apart from its size-matched null, which mostly scores below behaviour"


def mc_error(null: np.ndarray, rng: np.random.Generator, resamples: int = 1000) -> dict[str, float]:
    """Bootstrap standard error of each reported quantile of the null, from the null draws themselves."""
    picks = rng.integers(0, len(null), size=(resamples, len(null)))
    boot = np.percentile(null[picks], QUANTILES, axis=1)
    return {str(q): float(sd) for q, sd in zip(QUANTILES, boot.std(axis=1, ddof=1))}


def summarise(null: np.ndarray, values: dict[str, float], behaviour: float, rng) -> dict:
    places = {}
    for name, value in values.items():
        at = int(np.sum(null >= value))
        places[name] = {"value": value, "at_or_above": at, "strictly_above": int(np.sum(null > value)),
                        "share_at_or_above": at / len(null), "word": place_word(at / len(null))}
    beat = int(np.sum(null > behaviour))
    return {"mean": float(null.mean()), "sd": float(null.std(ddof=1)), "min": float(null.min()),
            "max": float(null.max()), "quantiles": {str(q): float(np.percentile(null, q)) for q in QUANTILES},
            "quantile_mc_se": mc_error(null, rng), "places": places,
            "beat_behaviour": {"count": beat, "share": beat / len(null), "word": beat_word(beat / len(null))}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=48)
    parser.add_argument("--draws", type=int, default=10000)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    start = time.time()
    model, units, missing = load_p5()
    runs = views["read_axes"](CAPTION)
    relabeller = Relabeller(model, runs)
    tally = TallyScorer(model, relabeller, units)
    g = gate(model, units, relabeller, runs)
    print(f"gate {'passed' if g['passed'] else 'FAILED'}: largest difference {g['largest_difference']:.2e}")
    if not g["passed"]:
        raise SystemExit(json.dumps(g["by_check"], indent=1))

    rng = np.random.default_rng(args.seed)
    per_run = {m: np.empty((args.draws, len(runs), len(units))) for m in METRICS}
    worst_tally, kept_sizes = 0.0, True
    stored_sizes = [[np.bincount(lab[pos][lab[pos] >= 0], minlength=n) for pos in relabeller.by_seed]
                    for lab, n in zip(relabeller.labels, relabeller.n_groups)]
    for d in range(args.draws):
        labelled = relabeller.draw(rng)
        points = scorer_points(model, relabeller.as_runs(labelled), units)
        check = tally.points(labelled, relabeller.n_groups)
        for m in METRICS:
            per_run[m][d] = points[m]
            worst_tally = max(worst_tally, float(np.abs(points[m] - check[m]).max()))
        if d < 50:
            kept_sizes &= all(np.array_equal(np.bincount(lab[pos][lab[pos] >= 0], minlength=n), s)
                              for lab, n, sizes in zip(labelled, relabeller.n_groups, stored_sizes)
                              for pos, s in zip(relabeller.by_seed, sizes))

    se_rng = np.random.default_rng(args.seed + 1)
    readings, by_run, by_unit = {}, {}, {}
    for m in METRICS:
        null = np.median(per_run[m].mean(axis=2), axis=1)
        values = {"caption": g["values"]["caption"][m], "B3_behaviour": g["values"]["B3_behaviour"][m],
                  "B1_random": g["values"]["B1_random"][m]}
        readings[m] = summarise(null, values, values["B3_behaviour"], se_rng)
        med = readings[m]["quantiles"]["50"]
        readings[m]["members_part"] = values["caption"] - med
        readings[m]["sizes_part"] = med - values["B3_behaviour"]
        readings[m]["null_median_over_B1"] = med / values["B1_random"]
        readings[m]["caption_over_B1"] = values["caption"] / values["B1_random"]
        runs_null = per_run[m].mean(axis=2)
        real_runs = g["caption_points"][m].mean(axis=1)
        by_run[m] = [{"run": i, "real": float(real_runs[i]), "at_or_above": int(np.sum(runs_null[:, i] >= real_runs[i])),
                      "null": {q: float(np.percentile(runs_null[:, i], float(q))) for q in ("2.5", "50", "97.5")}}
                     for i in range(len(runs))]
    real_units = median_run_split(g["caption_points"]["rank_averaged"])
    null_units = np.stack([median_run_split(p) for p in per_run["rank_averaged"]])
    split_error = float(np.abs(null_units.mean(axis=1) - np.median(per_run["rank_averaged"].mean(axis=2), axis=1)).max())
    by_unit = {u: {"real": float(real_units[i]), "null_mean": float(null_units[:, i].mean())} for i, u in enumerate(units)}
    ra = readings["rank_averaged"]
    out = {"audit": "code audit r48 of D54", "protocol": "docs/research/experiments/d54-h28-size-null/protocol.md",
           "seed": args.seed, "draws": args.draws, "units": units, "failing_without_frames": missing,
           "structure": structure(model, runs), "gate": {k: v for k, v in g.items() if k != "caption_points"},
           "tally_check_largest_difference": worst_tally, "sizes_kept_first_50_draws": bool(kept_sizes),
           "unit_split_sum_error": split_error, "readings": readings, "per_run": by_run, "per_unit": by_unit,
           "answer": answer(ra["places"]["caption"]["share_at_or_above"], ra["beat_behaviour"]["share"]),
           "seconds": round(time.time() - start, 1)}
    path = args.output or HERE / f"recount-seed{args.seed}.json"
    path.write_text(json.dumps(out, indent=1, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else x) + "\n")
    for m in METRICS:
        r = readings[m]
        q = r["quantiles"]
        print(f"{m}: null median {q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}] sd {r['sd']:.4f} max {r['max']:.4f}; "
              + "; ".join(f"{k} {v['value']:.4f} {v['at_or_above']}/{args.draws} {v['word']}" for k, v in r["places"].items())
              + f"; beat B3 {r['beat_behaviour']['count']}")
    print(f"tally check {worst_tally:.1e}; sizes kept {kept_sizes}; answer: {out['answer']}; seconds {out['seconds']}")


if __name__ == "__main__":
    main()
