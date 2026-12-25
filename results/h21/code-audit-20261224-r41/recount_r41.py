"""Code audit r41: an independent recount of D47 from the protocol texts.

Nothing from D47's run.py, D46's run.py, H28's read.py or the repo scorer is imported. Loading, units, groups, the
first-distinct rule, the weighted Jaccard, the pair draws, the median run, shares, credits, the pair subsets, the
reverse tie order and round 2 are written here from docs/research/experiments/d47-customobstacles-share/protocol.md,
the D46 and H28 protocols and the scorer's docstrings. Every removal is scored two ways: with the pool's groups kept
(weight 0, the protocol's definition) and with the groups taken again from the routes that remain (the rebuilt pool).

    PYTHONPATH=src nice python results/h21/code-audit-20261224-r41/recount_r41.py --output .../score.json
"""
from __future__ import annotations

import argparse
import json
import re
import time
from itertools import combinations
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
F2D = REPO / "results/savio/f2d-h27"
H28 = REPO / "results/h28"
POOLS = {"P5": (F2D / "res-s27-31all", F2D / "axes-s27-31all", "s27-31"),
         "P3": (F2D / "res3", REPO / "results/h27/axes3", "s27-29"),
         "P2": (F2D / "res-s30-31", F2D / "axes-s30-31", "s30-31")}
ROUNDS = {"round1": H28, "round2": H28 / "round2"}
UNIT, BUDGET, DRAWS, WALL = "F2D_CustomObstacles", 10, 2000, "F2D_Wall"
SUFFIX = re.compile(r"-s\d+$")


def pair_of(route: dict) -> str:
    return SUFFIX.sub("", route["pair"])


def load_routes(res: Path) -> list[dict]:
    """Scored routes in manifest order; a failing route with no described frames is dropped."""
    failed = {}
    for line in (res / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            failed[record["id"]] = not record["success"]
    routes = [{**e, "failed": failed[e["id"]]} for e in json.loads((res / "manifest.json").read_text()) if e["id"] in failed]
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    return [r for r in routes if not (r["failed"] and r["id"] not in described)]


def failing_slice(routes: list[dict], unit: str) -> frozenset:
    return frozenset(r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice" and unit in r["practice_gaps"])


def admitted_units(routes: list[dict]) -> list[str]:
    """H27's rule as its protocol states it: at least 5 failing slice routes, a twin set, and a slice failure rate at
    least 1.5 times the twin rate; Wall is the ceiling control and leaves the primary set."""
    count: dict[str, list[int]] = {}
    for r in routes:
        slice_route = r["role"] == "pilot_slice"
        for unit in r["practice_gaps"] if slice_route else r["neighbourhood_of"]:
            cell = count.setdefault(unit, [0, 0, 0, 0])
            cell[0 if slice_route else 2] += r["failed"]
            cell[1 if slice_route else 3] += 1
    return sorted(u for u, (fs, ns, ft, nt) in count.items()
                  if u != WALL and fs >= 5 and nt > 0 and fs * nt * 2 >= 3 * ft * ns)


def named_runs(path: Path) -> list[list[tuple[str, list[str]]]]:
    data = json.loads(path.read_text())
    if "H25_caption_cluster" in data:
        return [list(zip(run["names"], run["axes"])) for run in data["H25_caption_cluster"]]
    return [[(a["name"], a["rollouts"]) for a in data["axes"]]]


def reverse_ties(runs):
    """Largest first, equal sizes in reverse name order (r37's sensitivity order); groups unchanged."""
    return [sorted(sorted(run, key=lambda g: g[0], reverse=True), key=lambda g: -len(g[1])) for run in runs]


def distinct_groups(run, keep: set[str]) -> list[dict]:
    """The first 10 distinct groups after restricting each group to the routes in `keep` (the scorer's rule)."""
    seen, out = [], []
    for rank, (name, routes) in enumerate(run, start=1):
        group = frozenset(r for r in routes if r in keep)
        if group in seen:
            continue
        seen.append(group)
        out.append({"name": name, "file_rank": rank, "routes": group})
        if len(out) == BUDGET:
            break
    return out


class Pool:
    def __init__(self, routes: list[dict], units: list[str]):
        self.routes, self.units = routes, units
        self.ids = [r["id"] for r in routes]
        self.col = {r: i for i, r in enumerate(self.ids)}
        self.pairs = sorted({pair_of(r) for r in routes})
        self.route_pair = np.array([self.pairs.index(pair_of(r)) for r in routes])
        self.gaps = [failing_slice(routes, u) for u in units]
        self.gap_matrix = self.indicator(self.gaps)

    def indicator(self, sets) -> np.ndarray:
        m = np.zeros((len(sets), len(self.ids)))
        for i, s in enumerate(sets):
            m[i, [self.col[r] for r in s if r in self.col]] = 1.0
        return m

    def draws(self, removed: frozenset = frozenset(), n: int = DRAWS, seed: int = 0) -> np.ndarray:
        """Row 0 is the point (every remaining pair once); rows 1..n resample the remaining pairs with replacement,
        laid out as H27's draws: n x pairs integer picks from default_rng(seed), counted per pair."""
        left = [p for p in self.pairs if p not in removed]
        picks = np.random.default_rng(seed).integers(0, len(left), size=(n, len(left)))
        counts = np.vstack([np.ones(len(left)), np.stack([np.bincount(row, minlength=len(left)) for row in picks])])
        per_pair = np.zeros((n + 1, len(self.pairs)))
        per_pair[:, [self.pairs.index(p) for p in left]] = counts
        return per_pair[:, self.route_pair]

    def point(self, removed_sets) -> np.ndarray:
        """One point row per removal set: weight 1, or 0 for the routes of a removed pair."""
        out = np.ones((len(removed_sets), len(self.ids)))
        for i, removed in enumerate(removed_sets):
            out[i, np.isin(self.route_pair, [self.pairs.index(p) for p in removed])] = 0.0
        return out

    def run_scores(self, groups: list[dict], weights: np.ndarray) -> np.ndarray:
        """(units, draws) rank-averaged score: mean over k = 1..10 of the best weighted Jaccard among the first k groups."""
        units, n = len(self.units), weights.shape[0]
        if not groups:
            return np.zeros((units, n))
        a = self.indicator([g["routes"] for g in groups])
        both = (a[:, None, :] * self.gap_matrix[None]).reshape(-1, a.shape[1])
        inter = (both @ weights.T).reshape(len(groups), units, n)
        union = (a @ weights.T)[:, None, :] + (self.gap_matrix @ weights.T)[None] - inter
        jac = np.where(union > 0, inter / np.where(union > 0, union, 1), 0.0)
        best, total = np.zeros((units, n)), np.zeros((units, n))
        for k in range(BUDGET):
            if k < len(groups):
                best = np.maximum(best, jac[k])
            total += best
        return total / BUDGET


def row_scores(pool: Pool, runs, weights: np.ndarray, keep_from=None) -> np.ndarray:
    """(runs, units, draws). Groups are taken from the routes of `keep_from` (default: the whole pool)."""
    keep = set(pool.ids if keep_from is None else keep_from)
    return np.stack([pool.run_scores(distinct_groups(run, keep), weights) for run in runs])


def middle_pair(run_means: np.ndarray) -> np.ndarray:
    """(runs, draws) -> (2, draws) indices of the two middle runs by mean over units (stable on ties)."""
    order = np.argsort(run_means, axis=0, kind="stable")
    n = run_means.shape[0]
    return order[[(n - 1) // 2, n // 2]]


def caption_by_unit(stack: np.ndarray) -> np.ndarray:
    """(runs, units, draws) -> (units, draws): the two middle runs' per-unit scores, averaged."""
    mid = middle_pair(stack.mean(axis=1))
    return 0.5 * (np.take_along_axis(stack, mid[0][None, None, :].repeat(stack.shape[1], 1), 0)[0]
                  + np.take_along_axis(stack, mid[1][None, None, :].repeat(stack.shape[1], 1), 0)[0])


def interval(values: np.ndarray) -> list[float]:
    return [float(np.percentile(values[1:], 2.5)), float(np.percentile(values[1:], 97.5))]


def word(iv: list[float]) -> str:
    return "above 0" if iv[0] > 0 else ("below 0" if iv[1] < 0 else "includes 0")


def lead_of(cap: np.ndarray, b3: np.ndarray, keep_units: list[int]) -> np.ndarray:
    """Caption (median over runs of the mean over the kept units) minus B3-behaviour, per draw."""
    return np.median(cap[:, keep_units].mean(axis=1), axis=0) - b3[0, keep_units].mean(axis=0)


def cell(values: np.ndarray) -> dict:
    iv = interval(values)
    return {"point": float(values[0]), "interval": iv, "word": word(iv)}


def scored(pool: Pool, cap_runs, b3_runs, weights: np.ndarray, keep_from=None) -> dict:
    cap, b3 = row_scores(pool, cap_runs, weights, keep_from), row_scores(pool, b3_runs, weights, keep_from)
    u = pool.units.index(UNIT)
    shares = (caption_by_unit(cap) - b3[0]) / len(pool.units)
    lead = lead_of(cap, b3, list(range(len(pool.units))))
    return {"cap": cap, "b3": b3, "shares": shares, "lead": lead, "share": shares[u],
            "sum_error": float(np.abs(shares.sum(axis=0) - lead).max())}


# ---------- Question 1: credits ----------

def credits(jac: list[float]) -> list[float]:
    """At each k = 1..10 the best of the first k is held by the earliest group that reaches it."""
    out = [0.0] * len(jac)
    for k in range(1, BUDGET + 1):
        seen = jac[:min(k, len(jac))]
        if not seen:
            continue
        best = max(seen)
        holder = seen.index(best)
        out[holder] += jac[holder] / BUDGET
    return out


def jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def describe(groups: list[dict], gap: frozenset, others: frozenset, all_labels: frozenset) -> dict:
    jac = [jaccard(g["routes"], gap) for g in groups]
    part = credits(jac)
    table = [{"rank": i + 1, "file_rank": g["file_rank"], "name": g["name"], "size": len(g["routes"]), "jaccard": jac[i],
              "credit": part[i], "unit_failing": len(g["routes"] & gap), "other_units_failing": len(g["routes"] & (others - gap)),
              "other": len(g["routes"] - gap - others),
              "other_labels_failing": len(g["routes"] & (all_labels - gap))} for i, g in enumerate(groups)]
    best = jac.index(max(jac)) if jac else None
    top = max(part, default=0.0)
    lead = part.index(top) if top > 0 else None
    return {"score": sum(part), "best_jaccard": max(jac, default=0.0), "groups": [t for t in table if t["credit"] > 0],
            "best_match": table[best] if best is not None else None, "lead_group": table[lead] if lead is not None else None,
            "lead_routes": sorted(groups[lead]["routes"]) if lead is not None else []}


def question1(pool: Pool, cap_runs, b3_runs, base: dict) -> dict:
    keep = set(pool.ids)
    gap = pool.gaps[pool.units.index(UNIT)]
    others = frozenset().union(*[g for unit, g in zip(pool.units, pool.gaps) if unit != UNIT])
    labels = frozenset(r["id"] for r in pool.routes if r["failed"] and r["role"] == "pilot_slice"
                       and any(x != UNIT for x in r["practice_gaps"]))
    cap = [describe(distinct_groups(run, keep), gap, others, labels) for run in cap_runs]
    b3 = describe(distinct_groups(b3_runs[0], keep), gap, others, labels)
    u, units = pool.units.index(UNIT), len(pool.units)
    g2 = max([abs(c["score"] - s) for c, s in zip(cap, base["cap"][:, u, 0])] + [abs(b3["score"] - base["b3"][0, u, 0])])
    run_means = base["cap"][:, :, 0].mean(axis=1)
    middle = sorted(int(i) for i in middle_pair(run_means[:, None])[:, 0])
    on_unit = float(np.mean([cap[i]["score"] for i in middle]))
    share = (on_unit - b3["score"]) / units
    parts = [{"row": "caption", "run": i, "rank": g["rank"], "name": g["name"], "part": g["credit"] / 2 / units}
             for i in middle for g in cap[i]["groups"]]
    parts += [{"row": "B3_behaviour", "rank": g["rank"], "name": g["name"], "part": -g["credit"] / units} for g in b3["groups"]]
    match = (np.mean([cap[i]["best_jaccard"] for i in middle]) - b3["best_jaccard"]) / units
    ordered = np.sort(run_means)
    return {"caption_runs": cap, "B3_behaviour": b3, "middle_runs": middle, "caption_on_unit": on_unit, "share": share,
            "split": parts, "split_sum_error": abs(sum(p["part"] for p in parts) - share),
            "match_part": float(match), "order_part": float(share - match),
            "word": None if share <= 0 else ("from a better match" if match >= share - match else "from an earlier match"),
            "T1": all(cap[i]["lead_group"]["credit"] >= cap[i]["score"] / 2 for i in middle),
            "G2_credit_vs_score": g2, "run_means": run_means.tolist(),
            "middle_boundary_gap": float(min(ordered[3] - ordered[2], ordered[2] - ordered[1], ordered[4] - ordered[3]))}


# ---------- Question 2: pairs ----------

def unit_pairs(pool: Pool) -> list[str]:
    gap = pool.gaps[pool.units.index(UNIT)]
    return sorted({pair_of(r) for r in pool.routes if r["id"] in gap})


def subset_points(pool: Pool, cap_runs, b3_runs, subsets: list[frozenset], rebuilt: bool) -> tuple[dict, dict]:
    """Share and lead at the point for every subset of removed pairs. rebuilt=False keeps the pool's groups (weight 0);
    rebuilt=True takes the groups again from the routes that remain."""
    weights = pool.point(subsets)
    u = pool.units.index(UNIT)
    if not rebuilt:
        s = scored(pool, cap_runs, b3_runs, weights)
        return dict(zip(subsets, s["share"].tolist())), dict(zip(subsets, s["lead"].tolist()))
    share, lead = {}, {}
    for i, removed in enumerate(subsets):
        left = [r for r, p in zip(pool.ids, pool.route_pair) if pool.pairs[p] not in removed]
        s = scored(pool, cap_runs, b3_runs, weights[i:i + 1], keep_from=left)
        share[removed], lead[removed] = float(s["share"][0]), float(s["lead"][0])
    return share, lead


def minimum_count(share: dict, lead: dict, pairs: list[str]) -> dict:
    for size in range(len(pairs) + 1):
        of_size = [s for s in share if len(s) == size]
        hits = [s for s in of_size if share[s] <= 0]
        if hits:
            k = size
            word_k = ("one or two pairs" if k <= 2 else
                      "spread over the unit's pairs" if k >= -(-len(pairs) // 2) else "a few pairs")
            return {"k": k, "word": word_k, "hits": len(hits), "of": len(of_size),
                    "subsets": [sorted(s) for s in hits], "lead_range": [min(lead[s] for s in hits), max(lead[s] for s in hits)],
                    "by_size": {n: sum(1 for s in share if len(s) == n and share[s] <= 0) for n in range(len(pairs) + 1)}}
    raise ValueError("no subset reaches 0")


def greedy(share: dict, pairs: list[str]) -> list[dict]:
    removed, path = frozenset(), []
    while share[removed] > 0:
        options = [p for p in sorted(pairs) if p not in removed]
        values = [share[removed | {p}] for p in options]
        removed = removed | {options[values.index(min(values))]}
        path.append({"pair": options[values.index(min(values))], "share": share[removed]})
    return path


def literal_subpool(pool: Pool, removed: str) -> Pool:
    """The pool rebuilt from scratch without one pair: routes gone, units as locked."""
    return Pool([r for r in pool.routes if pair_of(r) != removed], pool.units)


def question2(pool: Pool, cap_runs, b3_runs, base: dict) -> dict:
    pairs = unit_pairs(pool)
    subsets = [frozenset(c) for n in range(len(pairs) + 1) for c in combinations(pairs, n)]
    out = {"pairs": pairs, "share_point": float(base["share"][0]), "lead_point": float(base["lead"][0])}
    for reading in ("weight_0", "rebuilt"):
        share, lead = subset_points(pool, cap_runs, b3_runs, subsets, reading == "rebuilt")
        out[reading] = {"min": minimum_count(share, lead, pairs), "greedy": greedy(share, pairs),
                        "subset_share": {",".join(sorted(s)): v for s, v in share.items()},
                        "subset_lead": {",".join(sorted(s)): v for s, v in lead.items()}}
    differ = [k for k in out["weight_0"]["subset_share"]
              if max(abs(out["weight_0"]["subset_share"][k] - out["rebuilt"]["subset_share"][k]),
                     abs(out["weight_0"]["subset_lead"][k] - out["rebuilt"]["subset_lead"][k])) > 1e-12]
    out["subsets_where_readings_differ"] = differ
    singles = {}
    gap = pool.gaps[pool.units.index(UNIT)]
    for p in pairs:
        w = pool.draws(frozenset([p]))
        fixed = scored(pool, cap_runs, b3_runs, w)
        left = [r for r, q in zip(pool.ids, pool.route_pair) if pool.pairs[q] != p]
        rebuilt = scored(pool, cap_runs, b3_runs, w, keep_from=left)
        sub = literal_subpool(pool, p)
        scratch = scored(sub, cap_runs, b3_runs, sub.draws())
        singles[p] = {"unit_failing": sorted(r["id"] for r in pool.routes if r["id"] in gap and pair_of(r) == p),
                      "routes_left": len(sub.ids), "failing_left": int(sum(r["failed"] for r in sub.routes)),
                      "weight_0": {"share": cell(fixed["share"]), "lead": cell(fixed["lead"]),
                                   "share_change": float(fixed["share"][0] - base["share"][0]),
                                   "lead_change": float(fixed["lead"][0] - base["lead"][0])},
                      "rebuilt": {"share": cell(scratch["share"]), "lead": cell(scratch["lead"]),
                                  "share_change": float(scratch["share"][0] - base["share"][0]),
                                  "lead_change": float(scratch["lead"][0] - base["lead"][0])},
                      "G3_share_difference": float(abs(scratch["share"][0] - fixed["share"][0])),
                      "G3_lead_difference": float(abs(scratch["lead"][0] - fixed["lead"][0])),
                      "G3_interval_difference": float(max(np.abs(np.array(interval(scratch["lead"])) - interval(fixed["lead"])).max(),
                                                          np.abs(np.array(interval(scratch["share"])) - interval(fixed["share"])).max())),
                      "scratch_vs_rederived_groups": float(max(np.abs(scratch["lead"] - rebuilt["lead"]).max(),
                                                               np.abs(scratch["share"] - rebuilt["share"]).max())),
                      "subset_point_vs_draw_point": float(abs(fixed["share"][0] - out["weight_0"]["subset_share"][p]))}
        singles[p]["B3_groups"] = {"kept": len(distinct_groups(b3_runs[0], set(pool.ids))),
                                   "rebuilt": len(distinct_groups(b3_runs[0], set(sub.ids))),
                                   "dropped": [g["name"] for g in distinct_groups(b3_runs[0], set(pool.ids))
                                               if g["name"] not in {h["name"] for h in distinct_groups(b3_runs[0], set(sub.ids))}]}
        singles[p]["caption_groups_change"] = sum(
            [g["name"] for g in distinct_groups(run, set(pool.ids))] != [g["name"] for g in distinct_groups(run, set(sub.ids))]
            for run in cap_runs)
    out["without_pair"] = singles
    for reading in ("weight_0", "rebuilt"):
        for what in ("share", "lead"):
            change = {p: c[reading][f"{what}_change"] for p, c in singles.items()}
            out[reading][f"{what}_largest_drop"] = min(change, key=change.get)
            out[reading][f"{what}_largest_lift"] = max(change, key=change.get)
    return out


# ---------- Questions 3 and 4, and the gate ----------

def without_units(pool: Pool, s: dict) -> dict:
    n = len(pool.units)
    return {u: cell(lead_of(s["cap"], s["b3"], [j for j in range(n) if j != i])) for i, u in enumerate(pool.units)}


def one_round(pool: Pool, cap_runs, b3_runs) -> dict:
    w = pool.draws()
    base = scored(pool, cap_runs, b3_runs, w)
    q1 = question1(pool, cap_runs, b3_runs, base)
    without = without_units(pool, base)
    lowest = min(without, key=lambda u: without[u]["point"])
    flipped_runs = reverse_ties(cap_runs)
    flip = scored(pool, flipped_runs, b3_runs, w)
    q1_flip = question1(pool, flipped_runs, b3_runs, flip)
    moved = []
    for i, (a, b) in enumerate(zip(q1["caption_runs"], q1_flip["caption_runs"])):
        before, after = a["lead_group"], b["lead_group"]
        moved.append({"run": i, "before": [before["name"], before["rank"]], "after": [after["name"], after["rank"]],
                      "same_routes": a["lead_routes"] == b["lead_routes"], "rank_changed": before["rank"] != after["rank"]})
    return {"lead": cell(base["lead"]), "share": cell(base["share"]), "sum_error": base["sum_error"],
            "all_shares": {u: cell(base["shares"][i]) for i, u in enumerate(pool.units)},
            "without_unit": without, "carrier": lowest if without[lowest]["point"] < base["lead"][0] else None,
            "q1": q1, "q2": question2(pool, cap_runs, b3_runs, base),
            "q3": {"share": cell(flip["share"]), "share_change": float(flip["share"][0] - base["share"][0]),
                   "lead": cell(flip["lead"]), "middle_runs": q1_flip["middle_runs"], "lead_group_by_run": moved,
                   "caption_on_unit": q1_flip["caption_on_unit"],
                   "run_scores_on_unit": [c["score"] for c in q1_flip["caption_runs"]],
                   "locked_run_scores_on_unit": [c["score"] for c in q1["caption_runs"]]},
            "share_alternative_tie_break": alternative_tie_break(base, pool),
            "share_alternative_tie_break_interval": cell((caption_by_unit(base["cap"][::-1])[pool.units.index(UNIT)]
                                                          - base["b3"][0, pool.units.index(UNIT)]) / len(pool.units))}


def alternative_tie_break(s: dict, pool: Pool) -> float:
    """Largest change in any unit's share if tied run means were broken by the last run instead of the first."""
    cap = s["cap"][::-1]
    shares = (caption_by_unit(cap) - s["b3"][0]) / len(pool.units)
    return float(np.abs(shares - s["shares"]).max())


def same_groups(r1: dict, r2: dict) -> dict:
    a = [frozenset(c["lead_routes"]) for c in r1["q1"]["caption_runs"]]
    b = [frozenset(c["lead_routes"]) for c in r2["q1"]["caption_runs"]]
    values = [jaccard(x, y) for x in a for y in b]
    return {"median": float(np.median(values)), "min": min(values), "max": max(values), "n": len(values),
            "holds": bool(np.median(values) >= 0.5)}


def near_copies(run, routes: list[dict]) -> list[dict]:
    """Pairs of nested groups that differ by at most 3 routes, with the route pairs whose removal makes them copies."""
    keep = {r["id"] for r in routes}
    sets = [(name, frozenset(g) & keep) for name, g in run]
    out = []
    for i, (n1, a) in enumerate(sets):
        for n2, b in sets[i + 1:]:
            if (a < b or b < a) and len(a ^ b) <= 3:
                out.append({"groups": [n1, n2], "pairs": sorted({pair_of(r) for r in routes if r["id"] in a ^ b})})
    return out


def nested(run) -> bool:
    sets = [frozenset(g) for _, g in run]
    return all(not (a & b) or a <= b or b <= a for a, b in combinations(sets, 2))


def stored_order_is_locked(runs) -> bool:
    """The stored caption order: largest first, equal sizes in name order."""
    return all([g[0] for g in run] == [g[0] for g in sorted(sorted(run, key=lambda g: g[0]), key=lambda g: -len(g[1]))]
               for run in runs)


def gate(results: dict) -> dict:
    d46 = json.loads((REPO / "results/h21/d46-h28-seeds-units/results.json").read_text())["q3_units"]
    r37 = json.loads((REPO / "results/h21/code-audit-20261224-r37/score.json").read_text())["h27"]
    g1, g4, g5, g3 = [], [], [], []
    for name, (_, _, stem) in POOLS.items():
        mine, theirs = results[name]["round1"], d46[name]["shares"]["by_unit"][UNIT]
        g1 += [abs(a - b) for a, b in zip([mine["share"]["point"], *mine["share"]["interval"]], [theirs["point"], *theirs["interval"]])]
        g1.append(abs(mine["q1"]["caption_on_unit"] - theirs["caption_on_unit"]))
        theirs4 = r37[stem]["r1_ties_reversed"]
        g4 += [abs(a - b) for a, b in zip([mine["q3"]["lead"]["point"], *mine["q3"]["lead"]["interval"]],
                                          [theirs4["delta"], *theirs4["interval"]])]
        for round_name, folder in ROUNDS.items():
            stored = json.loads((folder / f"read-{stem}.json").read_text())
            r = results[name][round_name]
            lead = stored["caption_minus"]["B3_behaviour"]
            g5 += [abs(a - b) for a, b in zip([r["lead"]["point"], *r["lead"]["interval"]], [lead["delta"], *lead["interval"]])]
            for unit, c in stored["without_unit"].items():
                w = r["without_unit"][unit]
                g5 += [abs(a - b) for a, b in zip([w["point"], *w["interval"]], [c["delta"], *c["interval"]])]
            g3.append(abs(r["q2"]["lead_point"] - lead["delta"]))
            for pair, c in r["q2"]["without_pair"].items():
                g3.append(max(c["G3_share_difference"], c["G3_lead_difference"]))
    single = [(n, rn, p, max(c["G3_share_difference"], c["G3_lead_difference"]))
              for n in POOLS for rn in ROUNDS for p, c in results[n][rn]["q2"]["without_pair"].items()]
    missed = [s for s in single if s[3] >= 1e-12]
    return {"G1": max(g1), "G4": max(g4), "G5": max(g5),
            "G2": max(results[n][rn]["q1"]["G2_credit_vs_score"] for n in POOLS for rn in ROUNDS),
            "G3_base_lead_vs_read": max(abs(results[n][rn]["q2"]["lead_point"] - json.loads(
                (ROUNDS[rn] / f"read-{POOLS[n][2]}.json").read_text())["caption_minus"]["B3_behaviour"]["delta"])
                for n in POOLS for rn in ROUNDS),
            "G3_removals": len(single), "G3_held": len(single) - len(missed),
            "G3_largest_held": max((s[3] for s in single if s[3] < 1e-12), default=0.0),
            "G3_missed": [{"pool": a, "round": b, "pair": c, "difference": d} for a, b, c, d in missed]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start = time.time()
    results = {}
    for name, (res, axes, stem) in POOLS.items():
        routes = load_routes(res)
        locked = json.loads((H28 / f"read-{stem}.json").read_text())
        units = locked["primary_units"]
        pool = Pool(routes, units)
        b3_runs = named_runs(axes / "b3_behaviour.json")
        results[name] = {"routes": len(routes), "failing": int(sum(r["failed"] for r in routes)),
                         "locked_routes": locked["routes"], "units": units, "own_units_rule": admitted_units(routes),
                         "unit_failing": len(pool.gaps[units.index(UNIT)]), "pairs_in_pool": len(pool.pairs),
                         "B3_nested": nested(b3_runs[0]), "B3_near_copies": near_copies(b3_runs[0], routes),
                         "B3_sizes_in_pool": [len(g["routes"]) for g in distinct_groups(b3_runs[0], set(pool.ids))]}
        for round_name, folder in ROUNDS.items():
            cap_runs = named_runs(folder / f"axes-{stem}.json")
            results[name][f"{round_name}_stored_order_locked"] = stored_order_is_locked(cap_runs)
            results[name][f"{round_name}_caption_routes_outside_pool"] = sum(
                r not in pool.col for run in cap_runs for _, g in run for r in g)
            results[name][round_name] = one_round(pool, cap_runs, b3_runs)
        results[name]["R1"] = results[name]["round2"]["carrier"] == UNIT
        results[name]["R2"] = same_groups(results[name]["round1"], results[name]["round2"])
    out = {"audit": "code audit r41 of D47", "draws": DRAWS, "seed": 0, "gate": gate(results), "pools": results,
           "seconds": round(time.time() - start, 1)}
    args.output.write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({"gate": out["gate"], "seconds": out["seconds"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
