"""Code audit r44: an independent recount of D51 (H28's caption row against its rivals when a pair's seed copies count
once, on P5).

Written from D51's protocol (63a1934e) and the texts it cites, not from D51's run.py, D26's collapse code, D46's or
D48's run.py or score_views.py; none of them is imported. Rules as the texts give them:
- Pool P5: manifest entries of res-s27-31all whose routes.jsonl record has an outcome ("success"); failing routes that
  results/h28/mapping.json does not describe are dropped (H28's protocol; none are).
- Units: read-s27-31.json's seven primary units, fixed. The admission rule (at least 5 failing slice routes, slice
  failure rate at least 1.5 times the twins', exact fractions, Wall left out) is recomputed only to check them.
- Pair key: the manifest pair with any -sNN stripped (prereg A1).
- Items (D51 protocol "Collapse"): route level, the route id; any-copy and majority, (pair key, role); role-merged, the
  pair key. Any-copy: a unit or group holds an item if it holds any scored copy. Majority: strictly more than half of
  the item's scored copies. A unit holds failing pilot_slice routes of that unit only.
- Groups: each stored group is cut to scored routes, mapped to items in stored order, empty groups dropped, then the
  first 10 distinct kept (prereg A2).
- Metric: for a unit, the best weighted Jaccard between the unit and any of the first k kept groups, averaged over
  k = 1..10 (rank-averaged; fewer than 10 groups keep the last best), or its value at k = 10 (top-10). An empty union
  gives 0. A run's score is the mean over units; the caption row's is the median over its 6 runs, in every draw.
- Draws: 2,000 pair-bootstrap draws plus the point (all weights 1). Each item weighs its pair's draw count. The layout
  (pairs in string order, numpy default_rng(0).integers(0, pairs, (draws, pairs)), a pair drawn m times weighs m) is
  not in the texts; it is H27's, taken as code audits r38, r41 and r42 took it, so streams compare at full precision.
- Interval: 2.5th and 97.5th percentiles over draws 1..2000, by linear interpolation between order statistics
  (written here, not numpy's). Change: per draw, pair-level contrast minus route-level contrast.
- Scale (protocol "Description scale"): side words, "position kept" / "sign flips" / "side changes", the cell
  headline, h, Kendall's tau-b (written here), bands, ranks with ties within 1e-12 sharing the lower number.
- Per unit: rivals' own per-unit scores; the caption's is the mean of its two middle runs by run mean at the point
  (ties to the earlier run; D46's split as its protocol words it); a unit's term is the per-unit difference over 7.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r44/recount_r44.py \
        --output results/h21/code-audit-20261225-r44/score.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RES = REPO / "results/savio/f2d-h27/res-s27-31all"
AXES = REPO / "results/savio/f2d-h27/axes-s27-31all"
H28 = REPO / "results/h28"
STORED = H28 / "read-s27-31.json"
PROTOCOL = REPO / "docs/research/experiments/d51-h28-pair-collapsed/protocol.md"
ROW_FILES = {"caption": H28 / "axes-s27-31.json", "m23": AXES / "m23.json", "m40": AXES / "m40.json",
             "j09": AXES / "j09.json", "B3_behaviour": AXES / "b3_behaviour.json",
             "B3_infraction": AXES / "b3_infraction.json", "query-mean": AXES / "query-mean.json",
             "img-mean-allseq": AXES / "img-mean-allseq.json"}
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
QUESTION = ("caption", *RIVALS)
RULES = ("route", "any", "majority", "merged")
METRICS = ("rank_averaged", "top10")
PRIMARY = "any/rank_averaged"
FOCUS = "F2D_FullyBlocked"
BUDGET, DRAWS, SEED, TIE = 10, 2000, 0, 1e-12
SUFFIX = re.compile(r"-s\d+$")


# ---------- loading ----------

def pair_of(route: dict) -> str:
    return SUFFIX.sub("", route["pair"])


def load_routes() -> list[dict]:
    outcome = {}
    for line in (RES / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    routes = [dict(e, failed=outcome[e["id"]]) for e in json.loads((RES / "manifest.json").read_text())
              if e["id"] in outcome]
    return [r for r in routes if not r["failed"] or r["id"] in described]


def admitted_units(routes: list[dict]) -> list[str]:
    types = sorted({t for r in routes for t in r["practice_gaps"] + r["neighbourhood_of"]})
    out = []
    for t in types:
        slice_ = [r["failed"] for r in routes if r["role"] == "pilot_slice" and t in r["practice_gaps"]]
        twin = [r["failed"] for r in routes if r["role"] == "pilot_neighbourhood" and t in r["neighbourhood_of"]]
        if sum(slice_) >= 5 and twin and \
                Fraction(sum(slice_), len(slice_)) >= Fraction(3, 2) * Fraction(sum(twin), len(twin)):
            out.append(t)
    return [t for t in out if t != "F2D_Wall"]


def read_runs(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    if "H25_caption_cluster" in data:
        return [run["axes"] for run in data["H25_caption_cluster"]]
    return [[a["rollouts"] for a in data["axes"]]]


# ---------- items ----------

def item_of(route: dict, rule: str):
    if rule == "route":
        return route["id"]
    if rule == "merged":
        return pair_of(route)
    return pair_of(route), route["role"]


class Items:
    """One rule's items: route id -> item, item -> scored copies, and the mapping of a route set to items."""

    def __init__(self, routes: list[dict], rule: str):
        self.rule = rule
        self.of = {r["id"]: item_of(r, rule) for r in routes}
        self.copies: dict = {}
        for item in self.of.values():
            self.copies[item] = self.copies.get(item, 0) + 1
        self.pair = {self.of[r["id"]]: pair_of(r) for r in routes}

    def map(self, route_ids) -> frozenset:
        hits: dict = {}
        for r in set(route_ids):
            if r in self.of:
                hits[self.of[r]] = hits.get(self.of[r], 0) + 1
        if self.rule == "majority":
            return frozenset(i for i, n in hits.items() if 2 * n > self.copies[i])
        return frozenset(hits)

    def kept(self, run: list[list[str]]) -> list[frozenset]:
        out: list[frozenset] = []
        for group in run:
            g = self.map(group)
            if g and g not in out:
                out.append(g)
            if len(out) == BUDGET:
                break
        return out


# ---------- draws and scores ----------

def pair_counts(routes: list[dict]) -> tuple[list[str], np.ndarray]:
    """(draws + 1, pairs): row 0 all ones, then how often each pair is drawn."""
    pairs = sorted({pair_of(r) for r in routes})
    picks = np.random.default_rng(SEED).integers(0, len(pairs), size=(DRAWS, len(pairs)))
    counts = np.zeros((DRAWS + 1, len(pairs)))
    counts[0] = 1
    for d in range(DRAWS):
        for p in picks[d]:
            counts[d + 1, p] += 1
    return pairs, counts


def weighted_jaccard(a: frozenset, b: frozenset, weight: dict) -> np.ndarray:
    inter = sum((weight[i] for i in a & b), np.zeros(DRAWS + 1))
    union = sum((weight[i] for i in a | b), np.zeros(DRAWS + 1))
    return np.divide(inter, union, out=np.zeros(DRAWS + 1), where=union > 0)


def run_scores(groups: list[frozenset], units: list[frozenset], weight: dict) -> dict[str, np.ndarray]:
    """metric -> (units, draws) for one run."""
    out = {m: np.zeros((len(units), DRAWS + 1)) for m in METRICS}
    for u, unit in enumerate(units):
        best, total = np.zeros(DRAWS + 1), np.zeros(DRAWS + 1)
        for k in range(BUDGET):
            if k < len(groups):
                best = np.maximum(best, weighted_jaccard(groups[k], unit, weight))
            total = total + best
        out["rank_averaged"][u] = total / BUDGET
        out["top10"][u] = best
    return out


def percentile(x: np.ndarray, q: float) -> float:
    s = sorted(float(v) for v in x)
    pos = q / 100 * (len(s) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def interval(x: np.ndarray) -> list[float]:
    return [percentile(x[1:], 2.5), percentile(x[1:], 97.5)]


def side(iv: list[float]) -> str:
    return "above 0" if iv[0] > 0 else "below 0" if iv[1] < 0 else "includes 0"


def sign(x: float) -> int:
    return (x > 0) - (x < 0)


def tau_b(x: list[float], y: list[float]) -> float:
    concordant = discordant = tied_x = tied_y = 0
    n = len(x)
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = sign(x[i] - x[j]), sign(y[i] - y[j])
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tied_x += 1
            elif dy == 0:
                tied_y += 1
            elif dx == dy:
                concordant += 1
            else:
                discordant += 1
    return (concordant - discordant) / math.sqrt((concordant + discordant + tied_x) * (concordant + discordant + tied_y))


def band(t: float) -> str:
    return "order kept" if t >= 0.8 else "order partly changed" if t >= 0.5 else "order changed"


def ranks(points: dict[str, float]) -> dict[str, int]:
    return {row: 1 + sum(1 for other in points.values() if other > p + TIE) for row, p in points.items()}


def middle_runs(run_means: list[float]) -> tuple[int, int]:
    order = sorted(range(len(run_means)), key=lambda i: (run_means[i], i))
    n = len(order)
    return order[(n - 1) // 2], order[n // 2]


# ---------- one rule ----------

class Rule:
    def __init__(self, routes, units, runs, rule, pairs, counts):
        self.items = Items(routes, rule)
        self.unit_names = units
        failing = {u: [r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and u in r["practice_gaps"]]
                   for u in units}
        self.units = [self.items.map(failing[u]) for u in units]
        column = {p: i for i, p in enumerate(pairs)}
        self.weight = {item: counts[:, column[pair]] for item, pair in self.items.pair.items()}
        self.groups = {row: [self.items.kept(run) for run in rr] for row, rr in runs.items()}
        self.scores = {row: [run_scores(g, self.units, self.weight) for g in gs] for row, gs in self.groups.items()}

    def row_draws(self, row: str, metric: str) -> np.ndarray:
        means = np.stack([s[metric].mean(axis=0) for s in self.scores[row]])
        return np.median(means, axis=0)

    def per_unit(self, row: str, metric: str) -> list[float]:
        stack = [s[metric][:, 0] for s in self.scores[row]]
        a, b = middle_runs([float(s.mean()) for s in stack])
        return [float((stack[a][u] + stack[b][u]) / 2) for u in range(len(self.unit_names))]


def cell(rule: Rule, metric: str) -> tuple[dict, dict]:
    draws = {row: rule.row_draws(row, metric) for row in rule.scores}
    points = {row: float(d[0]) for row, d in draws.items()}
    per_unit = {row: dict(zip(rule.unit_names, rule.per_unit(row, metric))) for row in rule.scores}
    n = len(rule.unit_names)
    contrasts = {}
    for name in RIVALS:
        diff = draws["caption"] - draws[name]
        iv = interval(diff)
        contrasts[name] = {"delta": float(diff[0]), "interval": iv, "side": side(iv),
                           "unit_terms": {u: (per_unit["caption"][u] - per_unit[name][u]) / n for u in rule.unit_names}}
    rank = ranks(points)
    rows = {row: {"score": points[row], "rank": rank[row], "per_unit": per_unit[row]} for row in rule.scores}
    return {"rows": rows, "contrasts": contrasts}, draws


def reading(route_cell, route_draws, pair_cell, pair_draws) -> dict:
    out = {}
    for name in RIVALS:
        r, p = route_cell["contrasts"][name], pair_cell["contrasts"][name]
        change = (pair_draws["caption"] - pair_draws[name]) - (route_draws["caption"] - route_draws[name])
        h = (r["interval"][1] - r["interval"][0]) / 2
        if r["side"] != p["side"]:
            words = "side changes"
        elif sign(r["delta"]) != sign(p["delta"]):
            words = "sign flips"
        else:
            words = "position kept"
        out[name] = {"route": [r["delta"], *r["interval"], r["side"]], "pair": [p["delta"], *p["interval"], p["side"]],
                     "change": {"delta": float(change[0]), "interval": interval(change)}, "h": h,
                     "size_over_h": float(change[0]) / h, "description": words}
    descriptions = [c["description"] for c in out.values()]
    head = ("position kept" if all(d == "position kept" for d in descriptions)
            else "side changes" if "side changes" in descriptions else "sign flips")
    rows = list(route_cell["rows"])
    all_tau = tau_b([route_cell["rows"][r]["score"] for r in rows], [pair_cell["rows"][r]["score"] for r in rows])
    q_tau = tau_b([route_cell["rows"][r]["score"] for r in QUESTION], [pair_cell["rows"][r]["score"] for r in QUESTION])
    return {"contrasts": out, "headline": head, "tau_b": all_tau, "order": band(all_tau), "tau_b_question_rows": q_tau,
            "caption_rank": [route_cell["rows"]["caption"]["rank"], pair_cell["rows"]["caption"]["rank"]]}


def item_text(item) -> str:
    return str(item)


def focus(rule: Rule) -> dict:
    unit = rule.units[rule.unit_names.index(FOCUS)]
    rows = {}
    for row in ("caption", "B3_behaviour"):
        rows[row] = [[[len(g), len(g & unit) / len(g | unit) if g | unit else 0.0] for g in run]
                     for run in rule.groups[row]]
    return {"unit_items": sorted(map(item_text, unit)), "rows": rows}


# ---------- main ----------

def recount() -> dict:
    routes = load_routes()
    stored = json.loads(STORED.read_text())
    units = stored["primary_units"]
    runs = {row: read_runs(path) for row, path in ROW_FILES.items()}
    pairs, counts = pair_counts(routes)
    rules = {rule: Rule(routes, units, runs, rule, pairs, counts) for rule in RULES}
    cells, draws = {}, {}
    for name, rule in rules.items():
        cells[name], draws[name] = {}, {}
        for m in METRICS:
            cells[name][m], draws[name][m] = cell(rule, m)
    readings = {f"{rule}/{m}": reading(cells["route"][m], draws["route"][m], cells[rule][m], draws[rule][m])
                for rule in RULES[1:] for m in METRICS}
    primary = readings[PRIMARY]

    ids = {r["id"] for r in routes}
    route_ra = cells["route"]["rank_averaged"]
    row_diffs = {f"{row}/{m}": abs(cells["route"][m]["rows"][row]["score"] - stored["rows"][row][m])
                 for row in ROW_FILES for m in METRICS}
    contrast_diffs = {}
    for name in RIVALS:
        mine, theirs = route_ra["contrasts"][name], stored["caption_minus"][name]
        contrast_diffs[name] = max(abs(a - b) for a, b in zip([mine["delta"], *mine["interval"]],
                                                              [theirs["delta"], *theirs["interval"]]))
    lead = route_ra["contrasts"]["B3_behaviour"]["delta"]
    want = stored["caption_minus"]["B3_behaviour"]["delta"]
    layout = {"pairs": len(pairs), "routes": len(routes), "failing": sum(r["failed"] for r in routes)}
    empty_groups = {row: sum(1 for run in rr for g in run if not set(g) & ids) for row, rr in runs.items()}
    out = {
        "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
        "draws": DRAWS, "seed": SEED,
        "pool": {"res": str(RES.relative_to(REPO)), **layout, "units": units,
                 "items": {name: len(rule.items.copies) for name, rule in rules.items()},
                 "failing_items_per_unit": {name: dict(zip(units, map(len, rule.units))) for name, rule in rules.items()}},
        "gate": {"lead": lead, "committed_lead": want, "lead_difference": abs(lead - want), "layout": layout,
                 "rows_and_contrasts_largest_difference": max([*row_diffs.values(), *contrast_diffs.values()])},
        "cells": cells, "readings": readings,
        "answer": {"cell": PRIMARY, "headline": primary["headline"],
                   "contrasts": {n: c["description"] for n, c in primary["contrasts"].items()},
                   "other_cells_differing": {k: r["headline"] for k, r in readings.items()
                                             if r["headline"] != primary["headline"]}},
        "focus_groups": {FOCUS: {name: focus(rule) for name, rule in rules.items()}},
        "checks": {"units_rule_equals_stored": admitted_units(routes) == units,
                   "stored_groups_without_scored_route": empty_groups,
                   "caption_runs": len(runs["caption"]),
                   "max_copies": {name: max(rule.items.copies.values()) for name, rule in rules.items()},
                   "route_rows_differences": row_diffs, "route_contrast_differences": contrast_diffs},
        "extras": extras(rules, cells, draws, routes),
    }
    return out


def extras(rules: dict, cells: dict, draws: dict, routes: list[dict]) -> dict:
    """Numbers the report's prose quotes that results.json does not store, recounted for part 3."""
    out: dict = {}
    widths = {}
    for rule in RULES:
        for m in METRICS:
            for name in RIVALS:
                iv = cells[rule][m]["contrasts"][name]["interval"]
                widths[f"{rule}/{m}/{name}"] = iv[1] - iv[0]
    out["interval_widths"] = widths
    out["narrower_at_pair_level"] = [k for k, w in widths.items() if not k.startswith("route/")
                                     and w <= widths["route/" + k.split("/", 1)[1]]]
    any_rule, majority = rules["any"], rules["majority"]
    b3_route = rules["route"].groups["B3_behaviour"][0]
    out["b3_behaviour_route_group_sizes"] = [len(g) for g in b3_route]
    out["b3_behaviour_majority_groups"] = [sorted(map(item_text, g)) for g in majority.groups["B3_behaviour"][0]]
    stored_b3 = read_runs(ROW_FILES["B3_behaviour"])[0]
    out["b3_behaviour_majority_mapping"] = [sorted(map(item_text, majority.items.map(g))) for g in stored_b3]
    slice30 = ("f2d-30", "pilot_slice")
    fb = [r for r in routes if pair_of(r) == "f2d-30" and r["role"] == "pilot_slice"]
    out["f2d30_slice"] = {"scored_copies": len(fb), "failing": sum(r["failed"] for r in fb),
                          "failing_seeds": sorted(r["seed"] for r in fb if r["failed"]),
                          "majority_fails_fullyblocked": slice30 in majority.units[majority.unit_names.index(FOCUS)]}
    unit = any_rule.units[any_rule.unit_names.index(FOCUS)]
    b3_groups = any_rule.groups["B3_behaviour"][0]
    out["any_b3_fullyblocked_running_best"] = running_best(b3_groups, unit)
    without = [g for g in b3_groups if g != frozenset({slice30})]
    out["any_b3_fullyblocked_without_f2d30_group"] = sum(running_best(without, unit)) / BUDGET
    caption_best = {}
    for rule in ("route", "any"):
        u = rules[rule].units[rules[rule].unit_names.index(FOCUS)]
        best = []
        for groups in rules[rule].groups["caption"]:
            jac = [len(g & u) / len(g | u) for g in groups]
            k = max(range(len(jac)), key=lambda i: (jac[i], -i))
            best.append({"jaccard": jac[k], "size": len(groups[k]), "group": k + 1})
        caption_best[rule] = best
    out["caption_best_fullyblocked"] = caption_best
    # FullyBlocked term split into the caption's fall and B3-behaviour's rise (any-copy, rank-averaged)
    r, p = cells["route"]["rank_averaged"]["rows"], cells["any"]["rank_averaged"]["rows"]
    out["fullyblocked_term_change_parts"] = {
        "caption": (p["caption"]["per_unit"][FOCUS] - r["caption"]["per_unit"][FOCUS]) / 7,
        "B3_behaviour": -(p["B3_behaviour"]["per_unit"][FOCUS] - r["B3_behaviour"]["per_unit"][FOCUS]) / 7}
    out["caption_middle_runs"] = {}
    for rule in RULES:
        stack = [s["rank_averaged"][:, 0] for s in rules[rule].scores["caption"]]
        out["caption_middle_runs"][rule] = [i + 1 for i in middle_runs([float(s.mean()) for s in stack])]
    out["caption_run_fullyblocked"] = {
        rule: [float(s["rank_averaged"][rules[rule].unit_names.index(FOCUS), 0]) for s in rules[rule].scores["caption"]]
        for rule in RULES}
    out["unit_item_range"] = {rule: [min(map(len, rules[rule].units)), max(map(len, rules[rule].units))]
                              for rule in RULES}
    out["route_middle_runs_kept"] = route_middle_kept(rules, cells)
    return out


def route_middle_kept(rules: dict, cells: dict) -> dict:
    """The caption's any-copy per-unit split if the route level's two middle runs were kept, and the B3-behaviour terms
    it gives, next to every run's point score on the two named units."""
    a, b = middle_runs([float(s["rank_averaged"][:, 0].mean()) for s in rules["route"].scores["caption"]])
    names = rules["any"].unit_names
    out = {"runs": [a + 1, b + 1], "units": {}}
    for unit in ("F2D_CustomObstacles", FOCUS):
        i = names.index(unit)
        per_run = {rule: [float(s["rank_averaged"][i, 0]) for s in rules[rule].scores["caption"]] for rule in ("route", "any")}
        split = (per_run["any"][a] + per_run["any"][b]) / 2
        rival = cells["any"]["rank_averaged"]["rows"]["B3_behaviour"]["per_unit"][unit]
        out["units"][unit] = {"per_run": per_run, "caption_split": split, "term": (split - rival) / len(names)}
    return out


def running_best(groups: list[frozenset], unit: frozenset) -> list[float]:
    best, out = 0.0, []
    for k in range(BUDGET):
        if k < len(groups):
            g = groups[k]
            best = max(best, len(g & unit) / len(g | unit) if g | unit else 0.0)
        out.append(best)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(recount(), indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
