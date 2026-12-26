"""D52 (post hoc, descriptive): H28's caption lead on every non-empty subset of its five seeds.

Protocol docs/research/experiments/d52-h28-seed-count/protocol.md (273598c3), committed before this file. Loading and the subset
rule are D46's (imported); scoring is score_views.model_row_scores, the locked scorer. Nothing is refit, and nothing here can
change H28's locked not_shown.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d52-h28-seed-count/run.py
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


d46 = load_module("d46_h28_seeds_units", REPO / "results/h21/d46-h28-seeds-units/run.py")
h27, views = d46.h27, d46.views

PROTOCOL = "docs/research/experiments/d52-h28-seed-count/protocol.md"
PROTOCOL_COMMIT = "273598c3"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown"
POOL = d46.POOLS["P5"]
SEEDS = POOL["seeds"]
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
METRICS = ("rank_averaged", "top10")
RULES = ("scorer", "empty_dropped")
DRAWS, SEED, TOL = h27.DRAWS, 0, 1e-4
SUBSETS = [s for n in range(1, len(SEEDS) + 1) for s in itertools.combinations(SEEDS, n)]
GATE_SUBSETS = [SEEDS, *[tuple(s for s in SEEDS if s != seed) for seed in SEEDS], *[(seed,) for seed in SEEDS]]


def load_pool():
    """P5 as H28's read.py loads it (D46's load), its stored groups and its seven primary units."""
    model = d46.load(POOL)
    units = json.loads((d46.H28 / "read-s27-31.json").read_text())["primary_units"]
    runs = {"caption": views.read_axes(d46.H28 / "axes-s27-31.json")}
    runs |= {row: views.read_axes(POOL["axes"] / f"{stem}.json") for row, stem in RIVALS.items()}
    return model, runs, units


def key(seeds) -> str:
    return "+".join(map(str, seeds))


def drop_empty(runs: list, ids: set) -> list:
    """The secondary rule: groups with no route in the subset are removed before first_distinct."""
    return [[axis for axis in run if any(r in ids for r in axis)] for run in runs]


def emptied(runs: list, ids: set) -> int:
    """Runs whose first 10 distinct groups under the scorer's rule hold an emptied group."""
    return sum(frozenset() in views.first_distinct([frozenset(r for r in axis if r in ids) for axis in run]) for run in runs)


def contrast(row: np.ndarray, rival: np.ndarray) -> dict:
    cell = views.contrast(row, rival)
    return {**cell, "width": cell["interval"][1] - cell["interval"][0], "word": d46.word(cell["interval"])}


def score_subset(model, runs: dict, units: list[str], seeds: tuple) -> dict:
    part = d46.subset(model, seeds)
    ids = set(part.ids)
    weights = h27.build_pool({"h28": part}, DRAWS, SEED).weights["h28"]
    cell = {"seeds": list(seeds), "size": len(seeds), "routes": len(ids),
            "failing": int(sum(r["failed"] for r in part.routes)), "pairs": len({views.pair_key(r) for r in part.routes}),
            "emptied_runs": {row: emptied(r, ids) for row, r in runs.items()}}
    for rule in RULES:
        scored = {row: views.model_row_scores(part, weights, r if rule == "scorer" else drop_empty(r, ids), units)
                  for row, r in runs.items()}
        cell[rule] = {metric: {"points": {row: float(s[metric]["score"][0]) for row, s in scored.items()},
                               "minus": {rival: contrast(scored["caption"][metric]["score"], scored[rival][metric]["score"])
                                         for rival in RIVALS}}
                      for metric in METRICS}
    return cell


def gate(cells: dict) -> dict:
    """The protocol's gate: P5 against H28's committed read, sizes 4 and 1 against D46's committed values."""
    read = json.loads((d46.H28 / "read-s27-31.json").read_text())["caption_minus"]
    order_free = json.loads((d46.H28 / "order-free-s27-31.json").read_text())["top10"]["rows"]["caption"]
    stored46 = json.loads((REPO / "results/h21/d46-h28-seeds-units/results.json").read_text())
    full = cells[key(SEEDS)]["scorer"]
    checks = [(f"P5 minus {rival}", full["rank_averaged"]["minus"][rival], read[rival]) for rival in RIVALS]
    checks.append(("P5 top-10 minus B3_behaviour", full["top10"]["minus"]["B3_behaviour"], order_free["minus_B3_behaviour"]))
    for seed in SEEDS:
        rest = key(s for s in SEEDS if s != seed)
        checks.append((f"without {seed}", cells[rest]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"],
                       stored46["q1_leave_one_seed_out"]["P5"]["without_seed"][str(seed)]["round1"]))
        checks.append((f"seed {seed} alone", cells[str(seed)]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"],
                       stored46["q2_single_seeds"]["P5 groups"]["by_seed"][str(seed)]["round1"]))
    by_check = {name: max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [ref["delta"], *ref["interval"]]))
                for name, mine, ref in checks}
    failed = [name for name, d in by_check.items() if d > TOL]
    if failed:
        raise SystemExit(f"gate failed, nothing reported: {failed}")
    return {"largest_difference": max(by_check.values()), "values_checked": 3 * len(checks), "by_check": by_check,
            "lead": full["rank_averaged"]["minus"]["B3_behaviour"]["delta"]}


def summarise(cells: dict, rule: str, metric: str, rival: str) -> dict:
    out = {}
    for n in range(1, len(SEEDS) + 1):
        group = [c[rule][metric]["minus"][rival] for c in cells.values() if c["size"] == n]
        points, widths = np.array([g["delta"] for g in group]), np.array([g["width"] for g in group])
        out[str(n)] = {"subsets": len(group), "mean_point": float(points.mean()), "min": float(points.min()),
                       "max": float(points.max()), "sd": float(points.std()), "mean_width": float(widths.mean()),
                       "min_width": float(widths.min()), "max_width": float(widths.max()),
                       "words": dict(Counter(g["word"] for g in group))}
    return out


def width_word(b: float) -> str:
    if b < -0.65:
        return "shrinks faster than 1/sqrt(seeds)"
    if b <= -0.35:
        return "about 1/sqrt(seeds)"
    return "shrinks slower than 1/sqrt(seeds)" if b <= -0.10 else "about flat"


def fit(sizes, widths) -> dict:
    slope, intercept = np.polyfit(np.log(sizes), np.log(widths), 1)
    return {"slope": float(slope), "intercept": float(intercept), "word": width_word(float(slope))}


def widths_against_size(cells: dict, summary: dict, rule: str, metric: str, rival: str) -> dict:
    sizes = range(1, len(SEEDS) + 1)
    primary = fit(list(sizes), [summary[str(n)]["mean_width"] for n in sizes])
    check = fit([c["size"] for c in cells.values()], [c[rule][metric]["minus"][rival]["width"] for c in cells.values()])
    ratio = summary[str(len(SEEDS))]["mean_width"] / summary["1"]["mean_width"]
    return {"primary_per_size_means": primary, "check_all_subsets": check, "words_agree": primary["word"] == check["word"],
            "five_over_one": ratio, "five_over_one_if_root": len(SEEDS) ** -0.5}


def place(point: float, low: float, high: float) -> str:
    if point < low:
        return "below"
    return "above" if point > high else "inside the spread"


def centre(mean: float, five: float) -> str:
    gap = mean - five
    if abs(gap) <= 0.01:
        return "centred on the five-seed point"
    return f"{'above' if gap > 0 else 'below'} by {abs(gap):.4f}"


def against_five(cells: dict, summary: dict, rule: str, metric: str, rival: str) -> dict:
    five = cells[key(SEEDS)][rule][metric]["minus"][rival]["delta"]
    out = {}
    for n in range(1, len(SEEDS)):
        s = summary[str(n)]
        points = [c[rule][metric]["minus"][rival]["delta"] for c in cells.values() if c["size"] == n]
        out[str(n)] = {"place": place(five, s["min"], s["max"]), "points_below_five": sum(p < five for p in points),
                       "subsets": len(points), "centre": centre(s["mean_point"], five)}
    return {"five_seed_point": five, "by_size": out}


def rule_dependence(cells: dict) -> dict:
    out = {}
    for metric, rival in itertools.product(METRICS, RIVALS):
        pairs = [(k, c["scorer"][metric]["minus"][rival], c["empty_dropped"][metric]["minus"][rival]) for k, c in cells.items()]
        out[f"{metric}:{rival}"] = {"largest_delta_difference": max(abs(a["delta"] - b["delta"]) for _, a, b in pairs),
                                    "word_changes": [k for k, a, b in pairs if a["word"] != b["word"]]}
    return out


def main() -> None:
    start = time.time()
    model, runs, units = load_pool()
    cells = {key(s): score_subset(model, runs, units, s) for s in SUBSETS}
    checked = gate(cells)
    readings = {}
    for rule, metric, rival in itertools.product(RULES, METRICS, RIVALS):
        summary = summarise(cells, rule, metric, rival)
        readings[f"{rule}:{metric}:{rival}"] = {"per_size": summary,
                                                "width_fit": widths_against_size(cells, summary, rule, metric, rival),
                                                "against_five": against_five(cells, summary, rule, metric, rival)}
    out = {"protocol": PROTOCOL, "protocol_commit": PROTOCOL_COMMIT, "label": LABEL, "draws": DRAWS, "seed": SEED,
           "units": units, "gate": checked, "subsets": cells, "readings": readings, "rule_dependence": rule_dependence(cells),
           "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    primary = readings["scorer:rank_averaged:B3_behaviour"]
    print(json.dumps({"gate": {k: checked[k] for k in ("largest_difference", "values_checked", "lead")},
                      "width_fit": primary["width_fit"], "against_five": primary["against_five"],
                      "seconds": out["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
