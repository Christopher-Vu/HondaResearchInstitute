"""Code audit r46: an independent recount of D53 (H28's caption lead by grouping run), from its protocol text.

Written from docs/research/experiments/d53-h28-run-count/protocol.md and the scoring rules it names. It imports numpy
and the standard library only: nothing from D53's, D46's, D48's or D52's run.py, score_views.py, or H27's or H28's
read.py. Jaccard is summed pair by pair (routes counted per pair, then weighted by the pair's draw count), not route by
route. The draw layout (pairs in string order, default_rng(0).integers, draw 0 as the point) is H27's, taken as code
audits r38 to r45 took it.

    /opt/miniconda3/bin/python results/h21/code-audit-20261226-r46/recount_r46.py --output results/h21/code-audit-20261226-r46/score.json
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
RES = REPO / "results/savio/f2d-h27/res-s27-31all"
AXES = REPO / "results/savio/f2d-h27/axes-s27-31all"
H28 = REPO / "results/h28"
D52_RESULTS = REPO / "results/h21/d52-h28-seed-count/results.json"
RIVALS = {"B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction", "m23": "m23"}
METRICS = ("rank_averaged", "top10")
BUDGET, DRAWS, SEED, GATE_TOL, CENTRE_BAND = 10, 2000, 0, 1e-4, 0.01
SEED_SUFFIX = re.compile(r"-s\d+$")


def pair_of(route: dict) -> str:
    return SEED_SUFFIX.sub("", route["pair"])


def load_routes() -> list[dict]:
    """Scored routes of P5: a manifest entry whose routes.jsonl record has a `success` key; failing routes with no
    described frames (results/h28/mapping.json) are dropped."""
    outcome = {}
    for line in (RES / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    described = {entry["route"] for entry in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    kept = []
    for entry in json.loads((RES / "manifest.json").read_text()):
        if entry["id"] in outcome and not (outcome[entry["id"]] and entry["id"] not in described):
            kept.append({**entry, "failed": outcome[entry["id"]]})
    return kept


def caption_runs() -> list[dict]:
    return json.loads((H28 / "axes-s27-31.json").read_text())["H25_caption_cluster"]


def rival_groups(stem: str) -> list[list[str]]:
    return [axis["rollouts"] for axis in json.loads((AXES / f"{stem}.json").read_text())["axes"]]


def draw_counts(pairs: list[str]) -> np.ndarray:
    """(draws + 1, pairs): row 0 is the point (every pair once), rows 1.. are the pair bootstrap's counts."""
    picks = np.random.default_rng(SEED).integers(0, len(pairs), size=(DRAWS, len(pairs)))
    counts = np.zeros((DRAWS + 1, len(pairs)))
    counts[0] = 1.0
    for d in range(DRAWS):
        np.add.at(counts[d + 1], picks[d], 1.0)
    return counts


def kept_groups(groups: list[list[str]], scored: set) -> list[frozenset]:
    """Each group restricted to scored routes; the first BUDGET distinct ones, in stored order."""
    kept: list[frozenset] = []
    for group in groups:
        restricted = frozenset(r for r in group if r in scored)
        if restricted not in kept:
            kept.append(restricted)
        if len(kept) == BUDGET:
            break
    return kept


def per_pair(routes: set, pair_index: dict, n_pairs: int) -> np.ndarray:
    vector = np.zeros(n_pairs)
    for r in routes:
        vector[pair_index[r]] += 1.0
    return vector


def run_scores(groups: list[frozenset], units: list[frozenset], pair_index: dict, counts: np.ndarray) -> dict:
    """Per metric, (units, draws + 1): rank-averaged best match over k = 1..10 and the best match at k = 10."""
    n_pairs = counts.shape[1]
    out = {m: np.zeros((len(units), counts.shape[0])) for m in METRICS}
    for u, unit in enumerate(units):
        best = np.zeros(counts.shape[0])
        total = np.zeros(counts.shape[0])
        for k in range(BUDGET):
            if k < len(groups):
                inter = counts @ per_pair(groups[k] & unit, pair_index, n_pairs)
                union = counts @ per_pair(groups[k] | unit, pair_index, n_pairs)
                jac = np.where(union > 0, inter / np.where(union > 0, union, 1.0), 0.0)
                best = np.maximum(best, jac)
            total = total + best
        out["rank_averaged"][u] = total / BUDGET
        out["top10"][u] = best
    return out


def middle(stacked: np.ndarray) -> np.ndarray:
    """Per draw, the median over rows: the middle row of the sorted rows, or the mean of the two middle ones."""
    ordered = np.sort(stacked, axis=0)
    n = ordered.shape[0]
    return ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2


def percentile(values: np.ndarray, q: float) -> float:
    ordered = np.sort(values)
    position = q / 100 * (len(ordered) - 1)
    low = math.floor(position)
    high = min(low + 1, len(ordered) - 1)
    return float(ordered[low] + (position - low) * (ordered[high] - ordered[low]))


def word(low: float, high: float) -> str:
    if low > 0:
        return "above 0"
    return "below 0" if high < 0 else "includes 0"


def contrast(row: np.ndarray, rival: np.ndarray) -> dict:
    delta = row - rival
    low, high = percentile(delta[1:], 2.5), percentile(delta[1:], 97.5)
    return {"delta": float(delta[0]), "interval": [low, high], "width": high - low, "word": word(low, high)}


def sd(values) -> float:
    values = list(values)
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))


def name(runs) -> str:
    return "+".join(str(r) for r in runs)


def spread_word(q: float) -> str:
    if q < 0.25:
        return "small against the interval"
    if q < 1:
        return "a sizeable part of the interval"
    return "as wide as the interval or wider"


def place(point: float, low: float, high: float) -> str:
    if low <= point <= high:
        return "inside the spread"
    return "below" if point < low else "above"


def centre(mean: float, six: float) -> str:
    gap = mean - six
    if abs(gap) <= CENTRE_BAND:
        return "centred on the six-run point"
    return f"{'above' if gap > 0 else 'below'} by {abs(gap):.4f}"


def carried_word(six: float, left: list[float]) -> str | None:
    if six <= 0:
        return None
    if any(v <= 0 for v in left):
        return "carried by one run"
    if any(abs(v - six) > six / 2 for v in left):
        return "leans on one run"
    return "not carried by one run"


def score() -> dict:
    routes = load_routes()
    scored = {r["id"] for r in routes}
    units = json.loads((H28 / "read-s27-31.json").read_text())["primary_units"]
    unit_sets = [frozenset(r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"])
                 for u in units]
    pairs = sorted({pair_of(r) for r in routes})
    position = {p: i for i, p in enumerate(pairs)}
    pair_index = {r["id"]: position[pair_of(r)] for r in routes}
    counts = draw_counts(pairs)

    entries = caption_runs()
    run_ids = [e["run"] for e in entries]
    by_run = {e["run"]: run_scores(kept_groups(e["axes"], scored), unit_sets, pair_index, counts) for e in entries}
    rivals = {rival: run_scores(kept_groups(rival_groups(stem), scored), unit_sets, pair_index, counts)
              for rival, stem in RIVALS.items()}
    run_mean = {m: {r: by_run[r][m].mean(axis=0) for r in run_ids} for m in METRICS}
    rival_row = {m: {rival: rivals[rival][m].mean(axis=0) for rival in RIVALS} for m in METRICS}

    subsets = [s for n in range(1, len(run_ids) + 1) for s in itertools.combinations(run_ids, n)]
    cells, caption_draws = {}, {}
    for m in METRICS:
        cells[m] = {}
        for s in subsets:
            row = middle(np.stack([run_mean[m][r] for r in s]))
            caption_draws[(m, s)] = row
            cells[m][name(s)] = {"runs": list(s), "size": len(s), "caption": float(row[0]),
                                 "minus": {rival: contrast(row, rival_row[m][rival]) for rival in RIVALS}}
    six = tuple(run_ids)

    read = json.loads((H28 / "read-s27-31.json").read_text())["caption_minus"]
    order_free = json.loads((H28 / "order-free-s27-31.json").read_text())["top10"]["rows"]["caption"]
    checks = {f"minus {rival}": (cells["rank_averaged"][name(six)]["minus"][rival], read[rival]) for rival in RIVALS}
    checks["top-10 minus B3_behaviour"] = (cells["top10"][name(six)]["minus"]["B3_behaviour"], order_free["minus_B3_behaviour"])
    by_check = {k: max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]], [ref["delta"], *ref["interval"]]))
                for k, (mine, ref) in checks.items()}
    if max(by_check.values()) > GATE_TOL:
        raise SystemExit(f"recount gate failed: {by_check}")

    primary = {r: cells["rank_averaged"][str(r)]["minus"]["B3_behaviour"]["delta"] for r in run_ids}
    ranked = sorted(run_ids, key=lambda r: primary[r], reverse=True)
    per_run = {str(r): {"groups": len(entries[i]["axes"]), "place_primary": ranked.index(r) + 1,
                        "per_unit_point": {m: by_run[r][m][:, 0].tolist() for m in METRICS},
                        **{m: {"caption": cells[m][str(r)]["caption"], "minus": cells[m][str(r)]["minus"]} for m in METRICS}}
               for i, r in enumerate(run_ids)}

    readings = {}
    for m, rival in itertools.product(METRICS, RIVALS):
        singles = [cells[m][str(r)]["minus"][rival] for r in run_ids]
        points = [c["delta"] for c in singles]
        full = cells[m][name(six)]["minus"][rival]
        boot = (caption_draws[(m, six)] - rival_row[m][rival])[1:]
        q = (max(points) - min(points)) / full["width"]
        spread = {"points": points, "range": max(points) - min(points), "sd": sd(points), "six_run_width": full["width"],
                  "mean_single_width": sum(c["width"] for c in singles) / len(singles), "q": q, "word": spread_word(q),
                  "sd_over_bootstrap_sd": sd(points) / sd(boot)}
        by_size = {}
        for n in range(1, len(run_ids) + 1):
            group = [cells[m][name(s)]["minus"][rival] for s in subsets if len(s) == n]
            pts, widths = [g["delta"] for g in group], [g["width"] for g in group]
            words = {}
            for g in group:
                words[g["word"]] = words.get(g["word"], 0) + 1
            entry = {"subsets": len(group), "mean_point": sum(pts) / len(pts), "min": min(pts), "max": max(pts),
                     "range": max(pts) - min(pts), "sd": sd(pts), "mean_width": sum(widths) / len(widths),
                     "min_width": min(widths), "max_width": max(widths), "words": words}
            if n < len(run_ids):
                entry |= {"place": place(full["delta"], min(pts), max(pts)),
                          "points_below_six": sum(p < full["delta"] for p in pts),
                          "centre": centre(sum(pts) / len(pts), full["delta"])}
            by_size[str(n)] = entry
        left = {str(r): cells[m][name(tuple(x for x in run_ids if x != r))]["minus"][rival] for r in run_ids}
        readings[f"{m}:{rival}"] = {
            "spread": spread,
            "per_size": {"six_run_point": full["delta"], "by_size": by_size},
            "leave_one_run_out": {"six_run_point": full["delta"],
                                  "without_run": {r: {**c, "change": c["delta"] - full["delta"]} for r, c in left.items()},
                                  "word": carried_word(full["delta"], [c["delta"] for c in left.values()])}}

    d52 = json.loads(D52_RESULTS.read_text())["subsets"]
    seeds = [k for k, c in d52.items() if c["size"] == 1]
    (five,) = [k for k, c in d52.items() if c["size"] == 5]
    d52_reference = {}
    for m, rival in itertools.product(METRICS, RIVALS):
        one = [d52[k]["scorer"][m]["minus"][rival] for k in seeds]
        pts = [c["delta"] for c in one]
        width5 = d52[five]["scorer"][m]["minus"][rival]["width"]
        d52_reference[f"{m}:{rival}"] = {"single_seed_range": max(pts) - min(pts), "single_seed_sd": sd(pts),
                                         "single_seed_mean_width": sum(c["width"] for c in one) / len(one),
                                         "five_seed_width": width5, "q": (max(pts) - min(pts)) / width5}

    return {"draws": DRAWS, "seed": SEED, "routes": len(routes), "failing": sum(r["failed"] for r in routes), "units": units,
            "rival_scores": {rival: {m: float(rival_row[m][rival][0]) for m in METRICS} for rival in RIVALS},
            "gate": {"largest_difference": max(by_check.values()), "values_checked": 3 * len(by_check), "by_check": by_check,
                     "lead": cells["rank_averaged"][name(six)]["minus"]["B3_behaviour"]["delta"]},
            "per_run": per_run, "subsets": cells, "readings": readings, "d52_reference": d52_reference,
            "extra": extra_facts(cells, readings, caption_draws, rival_row, run_ids, entries, scored, units, unit_sets)}


def extra_facts(cells, readings, caption_draws, rival_row, run_ids, entries, scored, units, unit_sets) -> dict:
    """Facts the audit adds (not in D53's results.json): the SD ratio under other divisors, the gap between the two
    middle runs, how often the middle runs change between draws, and each run's best group per unit at the point."""
    six = tuple(run_ids)
    out = {"sd_ratio_variants": {}, "middle_gap": {}, "middle_pair_share": {}}
    for m, rival in itertools.product(METRICS, RIVALS):
        pts = readings[f"{m}:{rival}"]["spread"]["points"]
        boot = (caption_draws[(m, six)] - rival_row[m][rival])
        out["sd_ratio_variants"][f"{m}:{rival}"] = {
            "ddof0_draws_1_to_2000": float(np.std(pts) / np.std(boot[1:])),
            "ddof1_both": float(np.std(pts, ddof=1) / np.std(boot[1:], ddof=1)),
            "ddof0_with_point_draw": float(np.std(pts) / np.std(boot))}
    for m in METRICS:
        stacked = np.stack([caption_draws[(m, (r,))] for r in run_ids])
        ordered = np.sort(stacked[:, 0])
        out["middle_gap"][m] = float(ordered[3] - ordered[2])
        order = np.argsort(stacked[:, 1:], axis=0, kind="stable")
        pair_at_point = sorted(np.argsort(stacked[:, 0], kind="stable")[2:4].tolist())
        same = np.all(np.sort(order[2:4], axis=0) == np.array(pair_at_point)[:, None], axis=0)
        out["middle_pair_share"][m] = {"pair_at_point": pair_at_point, "share_of_draws_with_that_pair": float(same.mean())}
    best_group = {}
    for e in entries:
        kept = kept_groups(e["axes"], scored)
        restricted = [frozenset(r for r in axis if r in scored) for axis in e["axes"]]
        best_group[str(e["run"])] = {}
        for u, s in zip(units, unit_sets):
            jac = [len(g & s) / len(g | s) if g | s else 0.0 for g in kept]
            k = int(np.argmax(jac))
            stored = restricted.index(kept[k])
            best_group[str(e["run"])][u] = {"place": k + 1, "stored_place": stored + 1, "jaccard": jac[k],
                                            "name": e["names"][stored], "routes": len(kept[k])}
        best_group[str(e["run"])]["distinct_kept"] = len(kept)
    out["best_group_at_point"] = best_group
    out["top10_above_0_counts"] = {rival: sum(c["minus"][rival]["word"] == "above 0" for c in cells["top10"].values())
                                   for rival in RIVALS}
    out["rank_averaged_include_0_counts"] = {rival: sum(c["minus"][rival]["word"] == "includes 0"
                                                        for c in cells["rank_averaged"].values()) for rival in RIVALS}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(score(), indent=1) + "\n")


if __name__ == "__main__":
    main()
