"""Code audit r43: an independent recount of D50 (H28's caption lead by single Fail2Drive pairs on P5).

Written from texts, not from D50's run.py, D48's or D46's scorer, or score_views.py, none of which is imported:
- the locked metric (prereg A2 and the unpooled protocol): for a unit, the mean over k = 1..10 of the best Jaccard
  between its failing slice routes and any of the row's first k distinct groups; a row's score is the mean over units;
  the caption row is the median over its 6 grouping runs of each run's score; jaccard(empty, empty) = 0;
- the units rule (prereg-views): at least 5 failing slice routes, slice failure rate at least 1.5x the twins' rate,
  Wall left out; failing routes without frames dropped (H28's protocol);
- the pair key (prereg A1): the manifest pair with any -sNN suffix stripped; removing a pair removes all its routes;
- D50's protocol for the two readings, the greedy search, D30's labels and the CustomObstacles pairs.
Route sets are Python int bitmasks. Only the standard library is used.

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r43/recount_r43.py --output results/h21/code-audit-20261225-r43/score.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RES = REPO / "results/savio/f2d-h27/res-s27-31all"
AXES = REPO / "results/savio/f2d-h27/axes-s27-31all"
H28 = REPO / "results/h28"
PROTOCOL = REPO / "docs/research/experiments/d50-h28-pair-influence/protocol.md"
D48_RESULTS = REPO / "results/h21/d48-h28-metric-interval/results.json"
ROWS = {"caption": H28 / "axes-s27-31.json", "B3_behaviour": AXES / "b3_behaviour.json",
        "B3_infraction": AXES / "b3_infraction.json"}
RIVAL = {"Q_b": "B3_behaviour", "Q_i": "B3_infraction"}
READINGS = ("keep", "restrict")
EXTRA_READING = "restrict_literal"
BUDGET = 10
SUFFIX = re.compile(r"-s\d+$")
CARRIER = "F2D_CustomObstacles"


# ---------- loading ----------

def pair_of(entry: dict) -> str:
    return SUFFIX.sub("", entry["pair"])


def number(pair: str) -> int:
    return int(pair.split("-")[1])


def load_routes() -> list[dict]:
    """Scored routes (a routes.jsonl record with an outcome), failing routes without frames dropped."""
    outcome = {}
    for line in (RES / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    described = {m["route"] for m in json.loads((H28 / "mapping.json").read_text())["mapping"].values()}
    routes = [{**e, "failed": outcome[e["id"]]} for e in json.loads((RES / "manifest.json").read_text())
              if e["id"] in outcome]
    return [r for r in routes if not r["failed"] or r["id"] in described]


def units_by_rule(routes: list[dict]) -> list[str]:
    counts: dict[str, list[int]] = {}
    for r in routes:
        is_slice = r["role"] == "pilot_slice"
        for gap in (r["practice_gaps"] if is_slice else r["neighbourhood_of"]):
            cell = counts.setdefault(gap, [0, 0, 0, 0])
            cell[0 if is_slice else 2] += r["failed"]
            cell[1 if is_slice else 3] += 1
    ok = [g for g, (fs, ns, ft, nt) in counts.items()
          if fs >= 5 and nt > 0 and Fraction(fs, ns) >= Fraction(3, 2) * Fraction(ft, nt)]
    return sorted(g for g in ok if g != "F2D_Wall")


def read_runs(path: Path) -> list[list[list[str]]]:
    data = json.loads(path.read_text())
    if "axes" in data:
        return [[a["rollouts"] for a in data["axes"]]]
    (runs,) = data.values()
    return [run["axes"] for run in runs]


# ---------- the pool as bitmasks ----------

class Pool:
    def __init__(self, routes: list[dict], units: list[str], runs: dict[str, list]):
        self.routes, self.units = routes, units
        self.bit = {r["id"]: 1 << i for i, r in enumerate(routes)}
        self.all = (1 << len(routes)) - 1
        self.pairs = sorted({pair_of(r) for r in routes}, key=number)
        self.pair_mask = {p: 0 for p in self.pairs}
        for r in routes:
            self.pair_mask[pair_of(r)] |= self.bit[r["id"]]
        self.gaps = [self.mask(r["id"] for r in routes if r["failed"] and r["role"] == "pilot_slice"
                               and u in r["practice_gaps"]) for u in units]
        self.runs = {row: [[self.mask(a) for a in run] for run in rr] for row, rr in runs.items()}

    def mask(self, ids) -> int:
        out = 0
        for i in ids:
            out |= self.bit.get(i, 0)
        return out

    def left(self, removed) -> int:
        out = self.all
        for p in removed:
            out &= ~self.pair_mask[p]
        return out


def first_distinct(groups: list[int], skip_empty: bool = False) -> list[int]:
    kept: list[int] = []
    for g in groups:
        if (skip_empty and g == 0) or g in kept:
            continue
        kept.append(g)
        if len(kept) == BUDGET:
            break
    return kept


def groups_for(run: list[int], left: int, reading: str) -> list[int]:
    """keep: the full pool's first 10 distinct groups, then cut; restrict: cut, then the first 10 distinct (the first
    emptied group stays, later ones are copies of it); restrict_literal: cut, drop every emptied group, then distinct."""
    if reading == "keep":
        return [g & left for g in first_distinct(run)]
    return first_distinct([g & left for g in run], skip_empty=reading == EXTRA_READING)


def jaccard(a: int, b: int) -> float:
    union = (a | b).bit_count()
    return (a & b).bit_count() / union if union else 0.0


def unit_score(groups: list[int], gap: int) -> float:
    best, total = 0.0, 0.0
    for k in range(BUDGET):
        if k < len(groups):
            best = max(best, jaccard(groups[k], gap))
        total += best
    return total / BUDGET


def run_units(pool: Pool, run: list[int], left: int, reading: str) -> list[float]:
    groups = groups_for(run, left, reading)
    return [unit_score(groups, gap & left) for gap in pool.gaps]


def row_scores(pool: Pool, removed, reading: str) -> dict[str, float]:
    left = pool.left(removed)
    return {row: statistics.median(sum(run_units(pool, run, left, reading)) / len(pool.units) for run in runs)
            for row, runs in pool.runs.items()}


def values(pool: Pool, removed, reading: str) -> dict[str, float]:
    rows = row_scores(pool, removed, reading)
    return {**{q: rows["caption"] - rows[rival] for q, rival in RIVAL.items()},
            **{f"score:{row}": v for row, v in rows.items()}}


def unit_split(pool: Pool, removed, reading: str) -> dict:
    """Per-unit point scores. The caption's: the two middle runs by run mean (stable order), averaged per unit (D46's
    split, whose mean over units is the row score); also the per-unit median over runs, for comparison."""
    left = pool.left(removed)
    out, median = {}, {}
    for row, runs in pool.runs.items():
        per_run = [run_units(pool, run, left, reading) for run in runs]
        order = sorted(range(len(per_run)), key=lambda i: sum(per_run[i]) / len(pool.units))
        middle = [order[(len(order) - 1) // 2], order[len(order) // 2]]
        out[row] = {u: (per_run[middle[0]][j] + per_run[middle[1]][j]) / 2 for j, u in enumerate(pool.units)}
        median[row] = {u: statistics.median(r[j] for r in per_run) for j, u in enumerate(pool.units)}
    return {"split": out, "median_per_unit": median}


# ---------- D50's analyses ----------

def ranked(delta: dict[str, float], largest: bool) -> list[str]:
    """Ties: equal to 12 decimals, then the smaller N (D50 protocol)."""
    sign = -1 if largest else 1
    return sorted(delta, key=lambda p: (sign * round(delta[p], 12), number(p)))


def failing_pairs(pool: Pool) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in pool.routes:
        if r["failed"]:
            cell = out.setdefault(pair_of(r), {"failing": 0, "failing_slice_units": {}})
            cell["failing"] += 1
            if r["role"] == "pilot_slice":
                for u in (g for g in r["practice_gaps"] if g in pool.units):
                    cell["failing_slice_units"][u] = cell["failing_slice_units"].get(u, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: number(kv[0])))


def greedy(pool: Pool, reading: str, q: str, full: float, lower: bool) -> dict:
    removed, steps, value = [], [], full
    while (value > 0 if lower else value <= 0) and len(removed) < len(pool.pairs):
        cands = {p: values(pool, [*removed, p], reading) for p in pool.pairs if p not in removed}
        order = sorted(cands, key=lambda p: ((1 if lower else -1) * round(cands[p][q], 12), number(p)))
        best = order[0]
        removed.append(best)
        value = cands[best][q]
        steps.append({"pair": best, "value": value,
                      "rows": {k: v for k, v in cands[best].items() if k.startswith("score:")},
                      "runner_up": order[1], "margin": abs(cands[order[1]][q] - value)})
    return {"direction": "to zero or below" if lower else "above zero", "set": removed, "size": len(removed),
            "steps": steps, "reached": value <= 0 if lower else value > 0}


def labels(full: float, drops: dict[int, float], h: float) -> dict:
    if full <= 0:
        return {"half_width": "no lead", "share_band": "no lead", "d30_code_differs": False}
    shares = {k: drops[k] / full for k in (1, 2, 3)}
    rule = "one pair" if drops[1] > h else "two or three pairs" if drops[3] > h else "spread"
    band = ("single-pair" if shares[1] >= 0.5 else "few-pair" if max(shares[2], shares[3]) >= 0.5
            else "distributed")
    return {"half_width": rule, "share_band": band, "shares": {str(k): v for k, v in shares.items()},
            "d30_code_differs": drops[1] <= h < drops[2] and drops[3] <= h}


def cell(p: str, delta: dict, lopo: dict, q: str, failing: dict) -> dict:
    rows = {row: lopo["full"][f"score:{row}"] - lopo["without"][p][f"score:{row}"] for row in ("caption", RIVAL[q])}
    facts = failing.get(p, {"failing": 0, "failing_slice_units": {}})
    return {"pair": p, "delta": delta[p], "without": lopo["without"][p][q], "row_shifts": rows, **facts}


def quantity(pool: Pool, reading: str, q: str, lopo: dict, h: float, failing: dict) -> dict:
    full = lopo["full"][q]
    without = {p: lopo["without"][p][q] for p in pool.pairs}
    delta = {p: full - w for p, w in without.items()}
    top, low = ranked(delta, True), ranked(delta, False)
    joint = [values(pool, top[:k], reading)[q] for k in (1, 2, 3)]
    drops = {k: full - joint[k - 1] for k in (1, 2, 3)}
    out = {"full": full,
           "top": [cell(p, delta, lopo, q, failing) for p in top[:5]],
           "bottom": [cell(p, delta, lopo, q, failing) for p in low[:5]],
           "without_spread": {"min": min(without.values()), "median": statistics.median(without.values()),
                              "max": max(without.values()), "min_pair": top[0], "max_pair": low[0]},
           "moves": sum(abs(d) > 1e-12 for d in delta.values()),
           "single_at_or_below_zero": sorted((p for p, w in without.items() if w <= 0), key=number),
           "single_above_zero": sum(w > 0 for w in without.values()),
           "rank": {p: i + 1 for i, p in enumerate(top)}, "delta": delta,
           "top_k": {"h": h, "sets": {str(k): {"pairs": top[:k], "without": joint[k - 1], "drop": drops[k]}
                                      for k in (1, 2, 3)}, **labels(full, drops, h)},
           "greedy": greedy(pool, reading, q, full, lower=True)}
    if full <= 0:
        out["greedy_mirror"] = greedy(pool, reading, q, full, lower=False)
    for key in ("greedy", "greedy_mirror"):
        if key in out and out[key]["set"]:
            out[key]["unit_scores"] = {"full": unit_split(pool, (), reading)["split"],
                                       "without_set": unit_split(pool, out[key]["set"], reading)["split"]}
    size = out["greedy"]["size"]
    out["outcome"] = ("no lead" if full <= 0 else "rests on one pair" if size == 1
                      else "rests on a few pairs" if size <= 3 else "spread")
    return out


def carrier_pairs(pool: Pool, reading: str, quantities: dict, failing: dict) -> dict:
    pairs = [p for p, c in failing.items() if CARRIER in c["failing_slice_units"]]
    full, joint = values(pool, (), reading), values(pool, pairs, reading)
    return {"pairs": {p: {**failing[p], **{q: {"delta": s["delta"][p], "rank": s["rank"][p]}
                                             for q, s in quantities.items()}} for p in pairs},
            "joint_removal": {k: {"full": full[k], "without": joint[k]} for k in full}}


def acceleration(jack: list[float]) -> float:
    mean = sum(jack) / len(jack)
    d = [mean - x for x in jack]
    return sum(x ** 3 for x in d) / (6 * sum(x ** 2 for x in d) ** 1.5)


def gate(pool: Pool, lopo: dict, stored: dict) -> dict:
    want = {**{q: stored["caption_minus"][rival]["delta"] for q, rival in RIVAL.items()},
            **{f"score:{row}": stored["rows"][row]["rank_averaged"] for row in ROWS}}
    full = lopo["keep"]["full"]
    diffs = {k: abs(full[k] - v) for k, v in want.items()}
    d48 = json.loads(D48_RESULTS.read_text())["pools"]["P5"]["contrasts"]["locked"]
    acc = {}
    for q, rival in RIVAL.items():
        mine = acceleration([lopo["keep"]["without"][p][q] for p in sorted(pool.pairs)])
        theirs = d48[rival]["rank_averaged"]["bca"]["acceleration"]
        acc[q] = {"recomputed": mine, "d48": theirs, "difference": abs(mine - theirs)}
    return {"layout": {"pairs": len(pool.pairs), "routes": len(pool.routes),
                       "failing": sum(r["failed"] for r in pool.routes)},
            "full": full, "stored": want, "differences": diffs, "largest_difference": max(diffs.values()),
            "readings_largest_difference": max(abs(lopo[r]["full"][k] - full[k]) for r in READINGS for k in full),
            "d48_acceleration": acc}


# ---------- facts the report states ----------

def describe(pool: Pool, m: int) -> list[dict]:
    by_bit = {pool.bit[r["id"]]: r for r in pool.routes}
    return [{"id": by_bit[b]["id"], "pair": pair_of(by_bit[b]), "seed": by_bit[b]["seed"], "failed": by_bit[b]["failed"],
             "role": by_bit[b]["role"], "gaps": by_bit[b]["practice_gaps"]}
            for b in (1 << i for i in range(len(pool.routes))) if m & b]


def facts(pool: Pool, lopo: dict, readings: dict) -> dict:
    b3 = pool.runs["B3_behaviour"][0]
    keep_b, restrict_b = (readings[r]["quantities"]["Q_b"] for r in READINGS)
    differ = {p: {"keep": keep_b["delta"][p], "restrict": restrict_b["delta"][p],
                  "B3_restrict_minus_keep": lopo["restrict"]["without"][p]["score:B3_behaviour"]
                  - lopo["keep"]["without"][p]["score:B3_behaviour"]}
              for p in pool.pairs if abs(keep_b["delta"][p] - restrict_b["delta"][p]) > 1e-12}
    fb = pool.units.index("F2D_FullyBlocked")
    gset = keep_b["greedy"]["set"]
    left = pool.left(gset)
    out = {"b3_behaviour_group_sizes": [g.bit_count() for g in b3],
           "b3_behaviour_small_groups": {str(i + 1): describe(pool, g) for i, g in enumerate(b3) if g.bit_count() <= 2},
           "b3_group2_minus_group3": describe(pool, b3[1] & ~b3[2]), "b3_group3_minus_group2": describe(pool, b3[2] & ~b3[1]),
           "b3_groups_only_failing": all(r["failed"] for g in b3 for r in describe(pool, g)),
           "q_b_readings_differ": differ,
           "fullyblocked_failing_slice_by_pair": {p: (pool.gaps[fb] & pool.pair_mask[p]).bit_count()
                                                  for p in pool.pairs if pool.gaps[fb] & pool.pair_mask[p]},
           "fullyblocked_after_greedy_left": describe(pool, pool.gaps[fb] & left),
           "b3_fullyblocked_jaccard_by_group_after_greedy": [jaccard(g & left, pool.gaps[fb] & left)
                                                             for g in groups_for(b3, left, "keep")]}
    for reading in READINGS:
        q = readings[reading]["quantities"]
        out[f"{reading}_q_b_up_down"] = [sum(d > 1e-12 for d in q["Q_b"]["delta"].values()),
                                         sum(d < -1e-12 for d in q["Q_b"]["delta"].values())]
        out[f"{reading}_q_i_up_down"] = [sum(d > 1e-12 for d in q["Q_i"]["delta"].values()),
                                         sum(d < -1e-12 for d in q["Q_i"]["delta"].values())]
        out[f"{reading}_q_i_moves"] = q["Q_i"]["moves"]
        split = q["Q_b"]["greedy"]["unit_scores"]
        out[f"{reading}_greedy_other_units_largest_move"] = max(
            abs(split["without_set"][row][u] - split["full"][row][u]) for row in split["full"] for u in pool.units
            if u != "F2D_FullyBlocked")
        out[f"{reading}_greedy_caption_median_per_unit"] = {
            "full": unit_split(pool, (), reading)["median_per_unit"]["caption"],
            "without_set": unit_split(pool, gset, reading)["median_per_unit"]["caption"]}
    four = ranked(keep_b["delta"], True)[:4]
    out["keep_top_four_by_shift"] = {"set": four, "Q_b": values(pool, four, "keep")["Q_b"]}
    out["q_i_readings_largest_difference"] = max(
        abs(lopo["keep"]["without"][p]["Q_i"] - lopo["restrict"]["without"][p]["Q_i"]) for p in pool.pairs)
    return out


def literal(pool: Pool, lopo: dict, readings: dict) -> dict:
    """The protocol's literal restrict wording (every emptied group skipped), against the scorer's restrict."""
    out = {}
    for q in RIVAL:
        full = lopo[EXTRA_READING]["full"][q]
        delta = {p: full - lopo[EXTRA_READING]["without"][p][q] for p in pool.pairs}
        base = readings["restrict"]["quantities"][q]["delta"]
        g = greedy(pool, EXTRA_READING, q, full, lower=True)
        out[q] = {"full": full, "top_pair": ranked(delta, True)[0],
                  "differ_from_restrict": {p: [base[p], delta[p]] for p in pool.pairs if abs(base[p] - delta[p]) > 1e-12},
                  "greedy_set": g["set"], "greedy_values": [s["value"] for s in g["steps"]]}
    return out


def exhaustive(pool: Pool, failing: dict, reading: str, largest: int = 3) -> dict:
    """Every set of 1 to `largest` pairs with a failing route (a pair without one is in no group or unit, so it never
    moves a score). Per size: the sets that take Q_b to zero or below (all of them up to size 3, a summary at size 4),
    and the lowest Q_b, overall and among sets that leave at least two of FullyBlocked's pairs in the pool."""
    from itertools import combinations
    pairs = list(failing)
    fb = {p for p, c in failing.items() if "F2D_FullyBlocked" in c["failing_slice_units"]}
    out = {}
    for size in range(1, largest + 1):
        hits, tried, low, low_fb2 = [], 0, (float("inf"), None), (float("inf"), None)
        for combo in combinations(pairs, size):
            tried += 1
            q = values(pool, combo, reading)["Q_b"]
            low = min(low, (q, list(combo)))
            if len(fb & set(combo)) <= 2:
                low_fb2 = min(low_fb2, (q, list(combo)))
            if q <= 0:
                hits.append(list(combo))
        out[str(size)] = {"sets_tried": tried, "at_or_below_zero": len(hits),
                          "with_three_fullyblocked": sum(len(fb & set(h)) >= 3 for h in hits),
                          "with_f2d31_and_f2d32": sum({"f2d-31", "f2d-32"} <= set(h) for h in hits),
                          "without_f2d31_or_f2d32": [h for h in hits if not {"f2d-31", "f2d-32"} <= set(h)][:20],
                          "lowest": {"set": low[1], "Q_b": low[0]},
                          "lowest_with_at_most_two_fullyblocked_removed": {"set": low_fb2[1], "Q_b": low_fb2[0]}}
        if size <= 3:
            out[str(size)]["sets"] = hits
    return out


def caption_runs(pool: Pool, removed) -> dict:
    """Each caption run's mean and its CustomObstacles and FullyBlocked scores, and which two runs are the middle."""
    left = pool.left(removed)
    per_run = [run_units(pool, run, left, "keep") for run in pool.runs["caption"]]
    means = [sum(r) / len(pool.units) for r in per_run]
    order = sorted(range(len(means)), key=lambda i: means[i])
    co, fb = pool.units.index(CARRIER), pool.units.index("F2D_FullyBlocked")
    return {"means": means, "middle": sorted(order[2:4]), "CustomObstacles": [r[co] for r in per_run],
            "FullyBlocked": [r[fb] for r in per_run]}


def run() -> dict:
    routes = load_routes()
    stored = json.loads((H28 / "read-s27-31.json").read_text())
    units = units_by_rule(routes)
    assert units == stored["primary_units"], (units, stored["primary_units"])
    pool = Pool(routes, units, {row: read_runs(path) for row, path in ROWS.items()})
    failing = failing_pairs(pool)
    h = {q: (stored["caption_minus"][rival]["interval"][1] - stored["caption_minus"][rival]["interval"][0]) / 2
         for q, rival in RIVAL.items()}
    lopo = {reading: {"full": values(pool, (), reading),
                      "without": {p: values(pool, [p], reading) for p in pool.pairs}}
            for reading in (*READINGS, EXTRA_READING)}
    readings = {}
    for reading in READINGS:
        qs = {q: quantity(pool, reading, q, lopo[reading], h[q], failing) for q in RIVAL}
        readings[reading] = {"quantities": qs, "customobstacles": carrier_pairs(pool, reading, qs, failing)}
    agree = {}
    for q in RIVAL:
        k, r = (readings[x]["quantities"][q] for x in READINGS)
        same = {"outcome": k["outcome"] == r["outcome"], "top_pair": k["top"][0]["pair"] == r["top"][0]["pair"],
                "greedy_size": k["greedy"]["size"] == r["greedy"]["size"]}
        agree[q] = {**same, "agree": same["outcome"] and same["top_pair"], "greedy_set": k["greedy"]["set"] == r["greedy"]["set"]}
    manifest = json.loads((RES / "manifest.json").read_text())
    return {"protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
            "pool": {"res": str(RES.relative_to(REPO)), "pairs": len(pool.pairs), "routes": len(routes),
                     "failing": sum(r["failed"] for r in routes), "units": units, "pairs_with_failing_route": len(failing),
                     "manifest_entries": len(manifest),
                     "manifest_pairs_with_seed_suffix": sum(bool(SUFFIX.search(e["pair"])) for e in manifest),
                     "raw_pairs": len({e["pair"] for e in manifest})},
            "half_widths": h, "gate": gate(pool, lopo, stored), "failing_pairs": failing, "readings": readings,
            "agreement": agree, "facts": facts(pool, lopo, readings), "restrict_literal": literal(pool, lopo, readings),
            "exhaustive": {"keep": exhaustive(pool, failing, "keep", largest=4),
                           "restrict": exhaustive(pool, failing, "restrict")},
            "caption_runs": {"full": caption_runs(pool, ()),
                             "without_greedy_set": caption_runs(pool, readings["keep"]["quantities"]["Q_b"]["greedy"]["set"])},
            "after_customobstacles_removal": unit_split(pool, [p for p, c in failing.items()
                                                               if CARRIER in c["failing_slice_units"]], "keep")["split"],
            "lopo": [[reading, k, p, lopo[reading]["full"][k], lopo[reading]["without"][p][k],
                      lopo[reading]["full"][k] - lopo[reading]["without"][p][k]]
                     for reading in READINGS for k in lopo[reading]["full"] for p in pool.pairs]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = run()
    args.output.write_text(json.dumps(out, indent=1) + "\n")
    q = out["readings"]["keep"]["quantities"]["Q_b"]
    print(f"Q_b full {q['full']:+.6f}; greedy {q['greedy']['set']} {[round(s['value'], 6) for s in q['greedy']['steps']]}")


if __name__ == "__main__":
    main()
