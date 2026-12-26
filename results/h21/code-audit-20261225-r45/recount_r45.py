"""Code audit r45: an independent recount of D52 (H28's caption lead on every subset of its five seeds).

Written from docs/research/experiments/d52-h28-seed-count/protocol.md (273598c3) and the scoring rules it names. It does not
import D52's run.py, D46's or D48's run.py, score_views.py, or H27's or H28's read.py. It reads only stored data files: the P5
pool, H28's mapping, axes and read, and the committed values the protocol's gate names. numpy and the standard library only.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r45/recount_r45.py --output results/h21/code-audit-20261225-r45/score.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import re
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
POOL_DIR = REPO / "results/savio/f2d-h27/res-s27-31all"
RIVAL_DIR = REPO / "results/savio/f2d-h27/axes-s27-31all"
H28 = REPO / "results/h28"
D46_RESULTS = REPO / "results/h21/d46-h28-seeds-units/results.json"

SEEDS = (27, 28, 29, 30, 31)
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
ROWS = ("caption", *RIVALS)
METRICS = ("rank_averaged", "top10")
RULES = ("scorer", "empty_dropped")
BUDGET, N_DRAWS, DRAW_SEED, GATE_TOL = 10, 2000, 0, 1e-4


# ---------- loading ----------

def load_routes() -> list[dict]:
    """Scored routes of P5: a manifest entry whose routes.jsonl record has an outcome; failing routes with no frames dropped."""
    outcome = {}
    for line in (POOL_DIR / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            assert isinstance(record["success"], bool), record["id"]
            outcome[record["id"]] = not record["success"]
    manifest = json.loads((POOL_DIR / "manifest.json").read_text())
    routes = [{**entry, "failed": outcome[entry["id"]]} for entry in manifest if entry["id"] in outcome]
    with_frames = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    return [r for r in routes if not (r["failed"] and r["id"] not in with_frames)]


def load_runs() -> dict[str, list[list[list[str]]]]:
    """Each row as a list of runs, each run a list of groups (route-id lists) in stored order."""
    caption = json.loads((H28 / "axes-s27-31.json").read_text())
    (caption_runs,) = caption.values()
    runs = {"caption": [run["axes"] for run in caption_runs]}
    for row, stem in RIVALS.items():
        data = json.loads((RIVAL_DIR / f"{stem}.json").read_text())
        runs[row] = [[axis["rollouts"] for axis in data["axes"]]]
    return runs


def pair_of(route: dict) -> str:
    return re.sub(r"-s\d+$", "", route["pair"])


# ---------- groups under the two empty-group rules ----------

def kept_groups(run: list[list[str]], ids: set, rule: str) -> list[frozenset]:
    """Restrict each group to the subset; under 'empty_dropped' remove empty ones; keep the first 10 distinct."""
    kept: list[frozenset] = []
    for axis in run:
        group = frozenset(r for r in axis if r in ids)
        if rule == "empty_dropped" and not group:
            continue
        if group not in kept:
            kept.append(group)
        if len(kept) == BUDGET:
            break
    return kept


# ---------- draws ----------

def draw_weights(routes: list[dict]) -> np.ndarray:
    """(1 + draws, routes): row 0 is the point (every pair once); a drawn pair brings all its routes, weight = times drawn."""
    pairs = sorted({pair_of(r) for r in routes})
    rng = np.random.default_rng(DRAW_SEED)
    picks = rng.integers(0, len(pairs), size=(N_DRAWS, len(pairs)))
    counts = np.zeros((N_DRAWS + 1, len(pairs)))
    counts[0] = 1.0
    for d in range(N_DRAWS):
        for p in picks[d]:
            counts[d + 1, p] += 1.0
    column = {p: i for i, p in enumerate(pairs)}
    return counts[:, [column[pair_of(r)] for r in routes]]


# ---------- the metric ----------

def indicator(members: frozenset, position: dict) -> np.ndarray:
    vector = np.zeros(len(position))
    for r in members:
        vector[position[r]] = 1.0
    return vector


def run_scores(groups: list[frozenset], units: list[frozenset], position: dict, weights: np.ndarray) -> dict:
    """Per draw, the run's mean over units of the rank-averaged best match (k = 1..10) and of the top-10 best match."""
    n_draws = weights.shape[0]
    rank_total, top_total = np.zeros(n_draws), np.zeros(n_draws)
    group_vectors = [indicator(g, position) for g in groups]
    for unit in units:
        u = indicator(unit, position)
        u_mass = weights @ u
        best = np.zeros(n_draws)
        running_sum = np.zeros(n_draws)
        for k in range(BUDGET):
            if k < len(group_vectors):
                g = group_vectors[k]
                both = weights @ (g * u)
                either = weights @ g + u_mass - both
                jac = np.where(either > 0, both / np.where(either > 0, either, 1.0), 0.0)
                best = np.maximum(best, jac)
            running_sum = running_sum + best
        rank_total += running_sum / BUDGET
        top_total += best
    return {"rank_averaged": rank_total / len(units), "top10": top_total / len(units)}


def median_over_runs(per_run: list[np.ndarray]) -> np.ndarray:
    stacked = np.sort(np.stack(per_run), axis=0)
    n = len(per_run)
    return stacked[n // 2] if n % 2 else (stacked[n // 2 - 1] + stacked[n // 2]) / 2


# ---------- intervals and words ----------

def percentile(values: np.ndarray, q: float) -> float:
    """Linear interpolation between order statistics at rank q/100 * (n - 1)."""
    ordered = np.sort(values)
    h = (len(ordered) - 1) * q / 100
    low = math.floor(h)
    high = min(low + 1, len(ordered) - 1)
    return float(ordered[low] + (h - low) * (ordered[high] - ordered[low]))


def interval_word(interval: list[float]) -> str:
    if interval[0] > 0:
        return "above 0"
    return "below 0" if interval[1] < 0 else "includes 0"


def contrast(row: np.ndarray, rival: np.ndarray) -> dict:
    delta = row - rival
    interval = [percentile(delta[1:], 2.5), percentile(delta[1:], 97.5)]
    return {"delta": float(delta[0]), "interval": interval, "width": interval[1] - interval[0], "word": interval_word(interval)}


# ---------- one subset ----------

def score_subset(routes: list[dict], runs: dict, unit_names: list[str], seeds: tuple) -> dict:
    part = [r for r in routes if r["seed"] in seeds]
    ids = {r["id"] for r in part}
    position = {r["id"]: i for i, r in enumerate(part)}
    weights = draw_weights(part)
    units = [frozenset(r["id"] for r in part if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"])
             for u in unit_names]
    cell = {"seeds": list(seeds), "size": len(seeds), "routes": len(part), "failing": sum(r["failed"] for r in part),
            "pairs": len({pair_of(r) for r in part}),
            "emptied_runs": {row: sum(frozenset() in kept_groups(run, ids, "scorer") for run in row_runs)
                             for row, row_runs in runs.items()}}
    extra = {"unit_failing_routes": dict(zip(unit_names, map(len, units))),
             "kept_group_sizes": {}}
    for rule in RULES:
        series = {}
        for row, row_runs in runs.items():
            per_run = [run_scores(kept_groups(run, ids, rule), units, position, weights) for run in row_runs]
            series[row] = {m: median_over_runs([p[m] for p in per_run]) for m in METRICS}
            extra["kept_group_sizes"][f"{rule}:{row}"] = [[len(g) for g in kept_groups(run, ids, rule)] for run in row_runs]
        cell[rule] = {m: {"points": {row: float(series[row][m][0]) for row in ROWS},
                          "minus": {rival: contrast(series["caption"][m], series[rival][m]) for rival in RIVALS}}
                      for m in METRICS}
    return cell, extra


def key(seeds) -> str:
    return "+".join(map(str, seeds))


# ---------- the gate ----------

def gate(cells: dict) -> dict:
    read = json.loads((H28 / "read-s27-31.json").read_text())["caption_minus"]
    order_free = json.loads((H28 / "order-free-s27-31.json").read_text())["top10"]["rows"]["caption"]["minus_B3_behaviour"]
    d46 = json.loads(D46_RESULTS.read_text())
    full = cells[key(SEEDS)]["scorer"]
    checks = [(f"P5 minus {rival}", full["rank_averaged"]["minus"][rival], read[rival]) for rival in RIVALS]
    checks.append(("P5 top-10 minus B3_behaviour", full["top10"]["minus"]["B3_behaviour"], order_free))
    for seed in SEEDS:
        rest = key(tuple(s for s in SEEDS if s != seed))
        checks.append((f"without {seed}", cells[rest]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"],
                       d46["q1_leave_one_seed_out"]["P5"]["without_seed"][str(seed)]["round1"]))
        checks.append((f"seed {seed} alone", cells[str(seed)]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"],
                       d46["q2_single_seeds"]["P5 groups"]["by_seed"][str(seed)]["round1"]))
    by_check = {name: max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [ref["delta"], *ref["interval"]]))
                for name, mine, ref in checks}
    assert max(by_check.values()) <= GATE_TOL, by_check
    return {"largest_difference": max(by_check.values()), "values_checked": 3 * len(checks), "by_check": by_check,
            "lead": full["rank_averaged"]["minus"]["B3_behaviour"]["delta"]}


# ---------- readings ----------

def ols(x: list[float], y: list[float]) -> tuple[float, float]:
    mx, my = sum(x) / len(x), sum(y) / len(y)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return slope, my - slope * mx


def width_word(b: float) -> str:
    if b < -0.65:
        return "shrinks faster than 1/sqrt(seeds)"
    if -0.65 <= b <= -0.35:
        return "about 1/sqrt(seeds)"
    if -0.35 < b <= -0.10:
        return "shrinks slower than 1/sqrt(seeds)"
    return "about flat"


def per_size(cells: dict, rule: str, metric: str, rival: str) -> dict:
    out = {}
    for n in range(1, len(SEEDS) + 1):
        group = [c[rule][metric]["minus"][rival] for c in cells.values() if c["size"] == n]
        points = [g["delta"] for g in group]
        widths = [g["width"] for g in group]
        mean = sum(points) / len(points)
        words: dict[str, int] = {}
        for g in group:
            words[g["word"]] = words.get(g["word"], 0) + 1
        out[str(n)] = {"subsets": len(group), "mean_point": mean, "min": min(points), "max": max(points),
                       "sd": math.sqrt(sum((p - mean) ** 2 for p in points) / len(points)),
                       "mean_width": sum(widths) / len(widths), "min_width": min(widths), "max_width": max(widths),
                       "words": words}
    return out


def width_fit(cells: dict, summary: dict, rule: str, metric: str, rival: str) -> dict:
    sizes = range(1, len(SEEDS) + 1)
    slope, intercept = ols([math.log(n) for n in sizes], [math.log(summary[str(n)]["mean_width"]) for n in sizes])
    c_slope, c_intercept = ols([math.log(c["size"]) for c in cells.values()],
                               [math.log(c[rule][metric]["minus"][rival]["width"]) for c in cells.values()])
    primary = {"slope": slope, "intercept": intercept, "word": width_word(slope)}
    check = {"slope": c_slope, "intercept": c_intercept, "word": width_word(c_slope)}
    return {"primary_per_size_means": primary, "check_all_subsets": check, "words_agree": primary["word"] == check["word"],
            "five_over_one": summary["5"]["mean_width"] / summary["1"]["mean_width"], "five_over_one_if_root": 1 / math.sqrt(5)}


def against_five(cells: dict, summary: dict, rule: str, metric: str, rival: str) -> dict:
    five = cells[key(SEEDS)][rule][metric]["minus"][rival]["delta"]
    out = {}
    for n in range(1, len(SEEDS)):
        s = summary[str(n)]
        points = [c[rule][metric]["minus"][rival]["delta"] for c in cells.values() if c["size"] == n]
        place = "inside the spread" if s["min"] <= five <= s["max"] else ("above" if five > s["max"] else "below")
        gap = s["mean_point"] - five
        centre = "centred on the five-seed point" if abs(gap) <= 0.01 else f"{'above' if gap > 0 else 'below'} by {abs(gap):.4f}"
        out[str(n)] = {"place": place, "points_below_five": sum(p < five for p in points), "subsets": len(points),
                       "centre": centre}
    return {"five_seed_point": five, "by_size": out}


def rule_dependence(cells: dict) -> dict:
    out = {}
    for metric, rival in itertools.product(METRICS, RIVALS):
        a = {k: c["scorer"][metric]["minus"][rival] for k, c in cells.items()}
        b = {k: c["empty_dropped"][metric]["minus"][rival] for k, c in cells.items()}
        out[f"{metric}:{rival}"] = {"largest_delta_difference": max(abs(a[k]["delta"] - b[k]["delta"]) for k in cells),
                                    "word_changes": [k for k in cells if a[k]["word"] != b[k]["word"]]}
    return out


# ---------- facts the audit adds ----------

def first_emptied(run: list[list[str]], ids: set) -> dict:
    """Where the first group with no route in the subset sits: its stored place and its place among the kept groups."""
    kept: list[frozenset] = []
    for place, axis in enumerate(run, start=1):
        group = frozenset(r for r in axis if r in ids)
        if group not in kept:
            kept.append(group)
            if not group:
                return {"stored_place": place, "kept_place": len(kept), "stored_size": len(axis),
                        "moved_up_if_dropped": len(kept_groups(run, ids, "scorer")) - len(kept)}
        if len(kept) == BUDGET:
            break
    return {}


def audit_facts(routes: list[dict], runs: dict, cells: dict, extras: dict) -> dict:
    by_id = {r["id"]: r for r in routes}
    all_pairs = {pair_of(r) for r in routes}
    facts = {"pool": {"routes": len(routes), "failing": sum(r["failed"] for r in routes),
                      "lost_per_seed": {s: 200 - sum(r["seed"] == s for r in routes) for s in SEEDS}},
             "groups_per_run": {row: [len(run) for run in row_runs] for row, row_runs in runs.items()},
             "missing_pairs": {k: sorted(all_pairs - {pair_of(by_id[r]) for r in by_id if by_id[r]["seed"] in c["seeds"]})
                               for k, c in cells.items() if c["pairs"] < len(all_pairs)},
             "b3_behaviour_first_emptied": {}, "lead_change_dropped_minus_scorer": {}, "sd_ddof1_primary": {},
             "min_unit_failing_routes": {k: min(e["unit_failing_routes"].values()) for k, e in extras.items()},
             "b3_behaviour_kept_sizes_seed27": {rule: extras["27"]["kept_group_sizes"][f"{rule}:B3_behaviour"][0] for rule in RULES}}
    behaviour = runs["B3_behaviour"][0]
    facts["b3_behaviour_stored_sizes"] = [len(a) for a in behaviour]
    facts["b3_behaviour_group4"] = [{"id": r, "seed": by_id[r]["seed"] if r in by_id else None,
                                     "pair": pair_of(by_id[r]) if r in by_id else None} for r in behaviour[3]]
    for k, c in cells.items():
        ids = {r["id"] for r in routes if r["seed"] in c["seeds"]}
        facts["b3_behaviour_first_emptied"][k] = first_emptied(behaviour, ids)
        facts["lead_change_dropped_minus_scorer"][k] = (c["empty_dropped"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"]
                                                         - c["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"])
    for n in range(1, len(SEEDS)):
        points = [c["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"] for c in cells.values() if c["size"] == n]
        mean = sum(points) / len(points)
        facts["sd_ddof1_primary"][str(n)] = math.sqrt(sum((p - mean) ** 2 for p in points) / (len(points) - 1))
    return facts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    routes, runs = load_routes(), load_runs()
    unit_names = json.loads((H28 / "read-s27-31.json").read_text())["primary_units"]
    subsets = [s for n in range(1, len(SEEDS) + 1) for s in itertools.combinations(SEEDS, n)]
    cells, extras = {}, {}
    for s in subsets:
        cells[key(s)], extras[key(s)] = score_subset(routes, runs, unit_names, s)
    readings = {}
    for rule, metric, rival in itertools.product(RULES, METRICS, RIVALS):
        summary = per_size(cells, rule, metric, rival)
        readings[f"{rule}:{metric}:{rival}"] = {"per_size": summary,
                                                "width_fit": width_fit(cells, summary, rule, metric, rival),
                                                "against_five": against_five(cells, summary, rule, metric, rival)}
    out = {"draws": N_DRAWS, "seed": DRAW_SEED, "units": unit_names, "gate": gate(cells), "subsets": cells,
           "readings": readings, "rule_dependence": rule_dependence(cells),
           "audit_facts": audit_facts(routes, runs, cells, extras)}
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
