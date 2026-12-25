"""Code audit r40: score.json (the independent scorer) against D48's results.json, decision table, statements and report.

Reads D48's outputs and H28's stored read files as data; imports no D48, H28 or scorer code.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261224-r40/compare.py \
        > results/h21/code-audit-20261224-r40/compare.log
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D48 = REPO / "results/h21/d48-h28-metric-interval"
H28 = REPO / "results/h28"
R37 = REPO / "results/h21/code-audit-20261224-r37/score.json"
STEMS = {"P5": "s27-31", "P3": "s27-29", "P2": "s30-31"}
METRICS = ("rank_averaged", "top1", "top5", "top10")
METRIC_NAME = {"rank_averaged": "rank-averaged", "top1": "top-1", "top5": "top-5", "top10": "top-10"}
METHODS = ("percentile", "bca", "pair_and_seed", "two_stage")
TIES = {"locked": "caption", "reversed": "caption_reversed"}
RIVALS = ("B3_behaviour", "B3_infraction", "m23")
SEEDS = range(6)
TOL = 1e-9


def side(interval: list[float]) -> str:
    if interval[0] > 0:
        return "above 0"
    return "below 0" if interval[1] < 0 else "includes 0"


def rests_on(found: str) -> list[int]:
    return {"above 0": [0], "below 0": [1], "includes 0": [0, 1]}[found]


# ---------- my numbers in D48's layout ----------

def as_cell(c: dict) -> dict:
    intervals = {"percentile": c["seed0"], "bca": c["bca"]["interval"], "pair_and_seed": c["pair_and_seed"],
                 "two_stage": c["two_stage"]}
    out = {m: {"delta": c["delta"], "interval": iv, "side": c["sides"][m], "word": c["words"][m]}
           for m, iv in intervals.items()}
    b = c["bca"]
    out["bca"] |= {"z0": b["z0"], "acceleration": b["acceleration"], "levels": b["levels"], "unstable": b["unstable"],
                   "rests_on_unstable": any(b["unstable"][i] for i in rests_on(c["sides"]["bca"]))}
    out["monte_carlo"] = {"intervals": {str(s): c[f"seed{s}"] for s in SEEDS}, "range": c["mc_range"],
                          "sd_seeds_1_5": c["mc_sd_1_5"], "sides": sorted({side(c[f"seed{s}"]) for s in SEEDS}),
                          "words": c["mc_words"]}
    out["beyond_monte_carlo"] = c["beyond_mc"]
    return out


def as_pool(p: dict, stored_word: str) -> dict:
    keep = ("routes", "failing", "units", "pairs", "pair_and_seed_clusters", "points", "per_unit")
    return {k: p[k] for k in keep} | {"stored_word": stored_word, "contrasts": {
        tie: {r: {m: as_cell(p["contrasts"][tie][r][m]) for m in METRICS} for r in RIVALS} for tie in TIES}}


def is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def leaf_diff(mine, theirs, path: str, found: dict) -> None:
    """Every leaf: numbers within TOL, everything else equal. found collects counts, worst numbers and mismatches."""
    if isinstance(theirs, dict) and isinstance(mine, dict):
        if set(mine) != set(theirs):
            found["mismatch"].append((path, sorted(mine), sorted(theirs)))
        for k in sorted(set(mine) & set(theirs)):
            leaf_diff(mine[k], theirs[k], f"{path}/{k}", found)
    elif isinstance(theirs, list) and isinstance(mine, list) and len(mine) == len(theirs) and theirs:
        for i, (a, b) in enumerate(zip(mine, theirs)):
            leaf_diff(a, b, f"{path}/{i}", found)
    elif is_number(theirs) and is_number(mine):
        kind = next(k for k in reversed(path.split("/")) if not k.isdigit())
        found["numbers"] += 1
        found["worst"][kind] = max(found["worst"].get(kind, 0.0), abs(mine - theirs))
        if abs(mine - theirs) > TOL:
            found["mismatch"].append((path, mine, theirs))
    else:
        found["other"] += 1
        if mine != theirs:
            found["mismatch"].append((path, mine, theirs))


# ---------- own gate against H28's stored files ----------

def own_gate(name: str, p: dict) -> dict:
    stored = json.loads((H28 / f"read-{STEMS[name]}.json").read_text())
    free = json.loads((H28 / f"order-free-{STEMS[name]}.json").read_text())["top10"]["rows"]["caption"]
    diffs = []
    for row in ("caption", *RIVALS):
        diffs += [abs(p["points"][m][row] - stored["rows"][row][m]) for m in ("rank_averaged", "top10")]
        diffs += [abs(v - stored["rows"][row]["per_unit"][f"h28:{u}"]) for u, v in p["per_unit_median"][row].items()]
    for rival in RIVALS:
        c, want = p["contrasts"]["locked"][rival]["rank_averaged"], stored["caption_minus"][rival]
        diffs += [abs(a - b) for a, b in zip([c["delta"], *c["seed0"]], [want["delta"], *want["interval"]])]
    diffs.append(abs(p["points"]["top10"]["caption"] - free["score"]))
    for rival in ("B3_behaviour", "m23"):
        c, want = p["contrasts"]["locked"][rival]["top10"], free[f"minus_{rival}"]
        diffs += [abs(a - b) for a, b in zip([c["delta"], *c["seed0"]], [want["delta"], *want["interval"]])]
    r37 = json.loads(R37.read_text())["h27"][STEMS[name]]["r1_ties_reversed"]
    rev = p["contrasts"]["reversed"]["B3_behaviour"]["rank_averaged"]
    top10_same = all(p["contrasts"]["locked"][r]["top10"][k] == p["contrasts"]["reversed"][r]["top10"][k]
                     for r in RIVALS for k in ("delta", "seed0", "bca", "pair_and_seed", "two_stage",
                                               *[f"seed{s}" for s in SEEDS]))
    units_match = p["units"] == stored["primary_units"] and p["admitted"] == stored["units_rule"]["admitted"]
    return {"values": len(diffs), "largest": max(diffs), "word": p["contrasts"]["locked"]["B3_behaviour"]["rank_averaged"]
            ["words"]["percentile"], "stored_word": stored["result"], "units_match_stored": units_match,
            "r37_reversed": max(abs(a - b) for a, b in zip([rev["delta"], *rev["seed0"]], [r37["delta"], *r37["interval"]])),
            "top10_cells_identical_under_reversed_ties": top10_same, "split_sum_error": p["split_sum_error"],
            "median_run_ties": sorted(k for k, v in p["median_run_tie"].items() if v)}


# ---------- decision table and statements, rebuilt ----------

def decision_table(cells: dict, stored: dict) -> list[dict]:
    rows = []
    for name in STEMS:
        for tie in TIES:
            for m in METRICS:
                cell = cells[name]["contrasts"][tie]["B3_behaviour"][m]
                for method in METHODS:
                    c = cell[method]
                    rows.append({"pool": name, "tie": tie, "metric": m, "method": method, "delta": c["delta"],
                                 "interval": c["interval"], "side": c["side"], "word": c["word"],
                                 "stored_word": stored[name], "differs": c["word"] != stored[name],
                                 "rests_on_unstable": c.get("rests_on_unstable"),
                                 "beyond_monte_carlo": cell["beyond_monte_carlo"][method]})
    return rows


def statements(cells: dict) -> dict:
    out = {}
    for name in STEMS:
        c = {tie: cells[name]["contrasts"][tie]["B3_behaviour"] for tie in TIES}
        found = {"metric": {f"{t}/{me}": {m: c[t][m][me]["side"] for m in METRICS} for t in TIES for me in METHODS},
                 "method": {f"{t}/{m}": {me: c[t][m][me]["side"] for me in METHODS} for t in TIES for m in METRICS},
                 "tie": {f"{m}/{me}": {t: c[t][m][me]["side"] for t in TIES} for m in METRICS for me in METHODS},
                 "seed": {f"{t}/{m}": c[t][m]["monte_carlo"]["words"] for t in TIES for m in METRICS}}
        out[name] = {kind: {k: {"found": v, "stable": len(set(v if kind == "seed" else v.values())) == 1}
                            for k, v in group.items()} for kind, group in found.items()}
    return out


# ---------- own draws: Monte Carlo agreement only ----------

def own_draws(mine: dict, theirs: dict) -> dict:
    """Own multinomial draws (other seeds) and the other 3a key order, against D48's ends in units of its MC range."""
    pairs = {"percentile": ("own", "percentile"), "bca": ("bca_own", "bca"), "pair_and_seed": ("own_pair_and_seed",
             "pair_and_seed"), "two_stage": ("own_two_stage", "two_stage"),
             "3a tuple key order": ("pair_and_seed_tuple_order", "pair_and_seed")}
    out = {}
    for label, (mine_key, their_key) in pairs.items():
        ratios, words = [], []
        for name in STEMS:
            n_routes, n_units = mine[name]["routes"], len(mine[name]["units"])
            for tie in TIES:
                for r in RIVALS:
                    for m in METRICS:
                        c, t = mine[name]["contrasts"][tie][r][m], theirs[name]["contrasts"][tie][r][m]
                        iv = c[mine_key]["interval"] if mine_key == "bca_own" else c[mine_key]
                        spread = np.maximum(t["monte_carlo"]["range"], 1e-12)
                        ratios += list(np.abs(np.array(iv) - t[their_key]["interval"]) / spread)
                        if word(n_routes, n_units, iv) != t[their_key]["word"]:
                            words.append(f"{name}/{tie}/{r}/{m}: {t[their_key]['word']} -> {word(n_routes, n_units, iv)}"
                                         f" {np.round(iv, 4).tolist()}")
        ratios = np.array(ratios)
        out[label] = {"ends": ratios.size, "within_1x_mc_range": int((ratios <= 1).sum()),
                      "within_2x": int((ratios <= 2).sum()), "largest_ratio": round(float(ratios.max()), 2),
                      "word_changes": words}
    strict = max(abs(a - b) for name in STEMS for tie in TIES for r in RIVALS for m in METRICS
                 for a, b in zip(mine[name]["contrasts"][tie][r][m]["bca"]["interval"],
                                 mine[name]["contrasts"][tie][r][m]["bca_strict_share"]["interval"]))
    out["bca: strict share (book) vs mid-rank share, largest end difference"] = strict
    return out


def word(routes: int, units: int, interval: list[float]) -> str:
    if routes < 300 or units < 2:
        return "untested"
    return {"above 0": "replicates", "below 0": "reversed", "includes 0": "not_shown"}[side(interval)]


# ---------- the report's tables, rendered from my numbers ----------

def iv(v: list[float]) -> str:
    return f"[{v[0]:+.3f}, {v[1]:+.3f}]"


def flags(beyond: list[bool]) -> str:
    return {(False, False): "", (True, False): " (lo)", (False, True): " (hi)", (True, True): " (lo/hi)"}[tuple(beyond)]


def method_row(name: str, m: str, cell: dict, extra: bool) -> str:
    b = cell["beyond_monte_carlo"]
    parts = [f"{cell['percentile']['delta']:+.3f} {iv(cell['percentile']['interval'])}",
             *[iv(cell[me]["interval"]) + flags(b[me]) for me in METHODS[1:]],
             "{:.4f} / {:.4f}".format(*cell["monte_carlo"]["range"])]
    if extra:
        parts += ["{:.4f} / {:.4f}".format(*cell["monte_carlo"]["sd_seeds_1_5"]),
                  f"{cell['bca']['z0']:+.3f} / {cell['bca']['acceleration']:+.3f}"]
    return f"| {name} | {METRIC_NAME[m]} | " + " | ".join(parts) + " |"


def rendered(cells: dict, stored: dict) -> dict[str, set[str]]:
    """Section -> lines. Unit rows are keyed by pool, since unit names repeat."""
    out = {"points": set(), "contrasts": set(), "methods": set(), "ties": set(), "decision": set()}
    for name in STEMS:
        p = cells[name]
        for m in METRICS:
            pts = p["points"][m]
            out["points"].add(f"| {name} | {METRIC_NAME[m]} | " + " | ".join(
                f"{pts[r]:.3f}" for r in ("caption", "caption_reversed", *RIVALS)) + " |")
            lk = p["contrasts"]["locked"]
            out["contrasts"].add(f"| {name} | {METRIC_NAME[m]} | " + " | ".join(
                f"{lk[r][m]['percentile']['delta']:+.3f} {iv(lk[r][m]['percentile']['interval'])}" for r in RIVALS) + " |")
            out["methods"].add(method_row(name, m, lk["B3_behaviour"][m], True))
            out["ties"].add(method_row(name, m, p["contrasts"]["reversed"]["B3_behaviour"][m], False))
            for tie in TIES:
                cell = p["contrasts"][tie]["B3_behaviour"][m]
                words = [f"{cell[me]['side'].split()[0]}, " + (f"**{cell[me]['word']}**" if cell[me]["word"] != stored[name]
                                                             else cell[me]["word"]) for me in METHODS]
                out["decision"].add(f"| {name} ({stored[name]}) | {tie} | {METRIC_NAME[m]} | " + " | ".join(words) + " |")
        out[f"units {name}"] = {f"| {u[4:]} | " + " | ".join(f"{p['per_unit'][m]['caption'][u]:.3f} / "
                                                            f"{p['per_unit'][m]['B3_behaviour'][u]:.3f}" for m in METRICS)
                                + " |" for u in p["units"]}
    return out


def report_rows(text: str) -> list[tuple[int, str, str]]:
    """(line number, section, row) for every data row of the report's tables."""
    section, pool, rows = None, None, []
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("| Pool | Metric | Caption |"):
            section = "points"
        elif line.startswith("| Pool | Metric | minus B3-behaviour"):
            section = "contrasts"
        elif line.startswith("| Unit |"):
            section = f"units {pool}"
        elif line.startswith("| Pool | Metric | Percentile (locked) | BCa | 3a pair-and-seed | 3b two-stage | MC range lower / upper | MC SD"):
            section = "methods"
        elif line.startswith("| Pool | Metric | Percentile (locked) | BCa |"):
            section = "ties"
        elif line.startswith("| Pool (stored word)"):
            section = "decision"
        elif line.strip() in STEMS:
            pool = line.strip()
        elif line.startswith("| ") and not line.startswith("|---") and section:
            rows.append((n, section, line.rstrip()))
        elif not line.startswith("|"):
            section = None if not line.strip() == "" else section
    return rows


# ---------- own Monte Carlo of the variant methods ----------

def variant_streams(mine: dict, stored: dict) -> dict:
    """Per method, the cells whose word changes over six streams (seed 0 = D48's draws, seeds 1-5 own), and the
    count of lead cells whose word differs from the stored word in each stream."""
    changes, per_stream = {me: [] for me in METHODS}, [0] * len(SEEDS)
    for n in STEMS:
        for t in TIES:
            for r in RIVALS:
                for m in METRICS:
                    streams = mine[n]["contrasts"][t][r][m]["streams"]
                    for me in METHODS:
                        st = streams[me]
                        if len(st["words"]) > 1:
                            changes[me].append(f"{n}/{t}/{r}/{m}: {st['words']}, ends by stream "
                                               f"{[[round(e, 4) for e in v] for v in st['intervals']]}")
                        if r == "B3_behaviour":
                            for k, v in enumerate(st["intervals"]):
                                per_stream[k] += word(mine[n]["routes"], len(mine[n]["units"]), v) != stored[n]
    flags = {me: [0, 0] for me in METHODS[1:]}
    for n in STEMS:
        for t in TIES:
            for m in METRICS:
                c = mine[n]["contrasts"][t]["B3_behaviour"][m]
                for me in flags:
                    move = np.abs(np.subtract(c["streams"][me]["intervals"][0], c["seed0"]))
                    flags[me][0] += int((move > np.array(c["mc_range"])).sum())
                    flags[me][1] += int((move > np.add(c["mc_range"], c["streams"][me]["range"])).sum())
    return {"cells whose word changes over the six streams": changes, "lead cells differing from the stored word,"
            " by stream": per_stream, "lead 'beyond Monte Carlo' flags [D48 ruler: percentile range; ruler plus the"
            " variant's own six-stream range]": flags}


# ---------- the report's worded claims ----------

def lead_cells(cells: dict) -> list[tuple[str, str, str, dict]]:
    return [(n, t, m, cells[n]["contrasts"][t]["B3_behaviour"][m]) for n in STEMS for t in TIES for m in METRICS]


def all_cells(cells: dict) -> list[tuple[str, str, str, str, dict]]:
    return [(n, t, r, m, cells[n]["contrasts"][t][r][m]) for n in STEMS for t in TIES for r in RIVALS for m in METRICS]


def width(v: list[float]) -> float:
    return v[1] - v[0]


def gate_and_tie_claims(cells: dict, d48: dict) -> list[tuple]:
    gates = [d48["pools"][n]["gate"] for n in STEMS]
    n_points = sum(len(d48["pools"][n]["points"][m]) for n in STEMS for m in METRICS)
    moves = {n: cells[n]["points"]["rank_averaged"]["caption_reversed"] - cells[n]["points"]["rank_averaged"]["caption"]
             for n in STEMS}
    other = max(abs(cells[n]["points"][m]["caption_reversed"] - cells[n]["points"][m]["caption"])
                for n in STEMS for m in METRICS[1:])
    ends = {(n, m): np.round(np.abs(np.subtract(cells[n]["contrasts"]["reversed"]["B3_behaviour"][m]["percentile"]["interval"],
                                                cells[n]["contrasts"]["locked"]["B3_behaviour"][m]["percentile"]["interval"])), 4)
            for n in STEMS for m in METRICS[1:]}
    moved = {k: v.tolist() for k, v in ends.items() if v.any()}
    p3 = cells["P3"]["contrasts"]
    p3_top5 = {me: np.round(np.abs(np.subtract(p3["reversed"]["B3_behaviour"]["top5"][me]["interval"],
                                               p3["locked"]["B3_behaviour"]["top5"][me]["interval"])), 4).tolist()
               for me in METHODS}
    animals = [round(cells["P2"]["per_unit"]["rank_averaged"][c]["F2D_Animals"], 3) for c in ("caption", "caption_reversed")]
    return [
        ("report.md:11", "gate: 140 values, largest difference 6e-17",
         f"{sum(g['values_checked'] for g in gates)}, {max(g['largest_difference'] for g in gates):.1e}",
         sum(g["values_checked"] for g in gates) == 140),
        ("report.md:18, check.py:118", "check.py matches all 72 point scores (3 pools, 6 rows, 4 metrics)",
         f"results.json holds {n_points} point scores: 3 pools x 5 rows x 4 metrics", n_points == 72),
        ("report.md:42", "tie order moves the caption's rank-averaged score by -0.005, -0.004, -0.011",
         {n: round(v, 4) for n, v in moves.items()}, [round(v, 3) for v in moves.values()] == [-0.005, -0.004, -0.011]),
        ("report.md:43", "top-1, top-5 and top-10 points do not change on any pool", f"largest change {other}", other == 0),
        ("report.md:43", "only the P3 top-5 percentile ends move (0.002 and 0.004)", moved,
         list(moved) == [("P3", "top5")] and np.round(moved[("P3", "top5")], 3).tolist() == [0.002, 0.004]),
        ("report.md:162", "on P3 top-5 the ends move by at most 0.004 (section 3 covers all four methods)", p3_top5,
         max(max(v) for v in p3_top5.values()) < 0.0045),
        ("report.md:173", "P2 caption Animals 0.287 -> 0.230 with reversed ties", animals, animals == [0.287, 0.23]),
    ]


def interval_claims(cells: dict) -> list[tuple]:
    every, lead = all_cells(cells), lead_cells(cells)
    levels = [lv for *_, c in every for lv in c["bca"]["levels"]]
    z0 = [c["bca"]["z0"] for *_, c in every]
    narrower = sum(width(c["pair_and_seed"]["interval"]) < width(c["percentile"]["interval"]) for *_, c in lead)
    both = sum(all(c["beyond_monte_carlo"]["pair_and_seed"]) for *_, c in lead)
    wider = [(n, t, m) for n, t, m, c in lead if width(c["two_stage"]["interval"]) <= width(c["percentile"]["interval"])]
    upper = sum(c["beyond_monte_carlo"]["two_stage"][1] for *_, c in lead)
    ranges = sorted(((c["monte_carlo"]["range"][e], n, t, r, m, "lower upper".split()[e]) for n, t, r, m, c in every
                     for e in (0, 1)), reverse=True)
    lead_ranges = sorted(((c["monte_carlo"]["range"][e], n, t, m, e) for n, t, m, c in lead for e in (0, 1)), reverse=True)
    p3 = [x for x in lead_ranges if x[1] == "P3" and x[4] == 0 and x[3] in ("rank_averaged", "top5", "top10")]
    p5_mc = {m: [round(v, 4) for v in cells["P5"]["contrasts"]["locked"]["B3_behaviour"][m]["monte_carlo"]["range"]]
             for m in METRICS}
    p3_3a = [all(c["beyond_monte_carlo"]["pair_and_seed"]) for n, t, m, c in lead if n == "P3"]
    p2 = {(t, m): (round(c["bca"]["z0"], 3), [round(a - b, 4) for a, b in zip(c["bca"]["interval"], c["percentile"]["interval"])])
          for n, t, m, c in lead if n == "P2" and m in ("rank_averaged", "top10")}
    return [
        ("report.md:37, 149", "no BCa end is unstable; every level lies between 0.006 and 0.994",
         f"levels {min(levels):.4f} to {max(levels):.4f}, unstable {sum(any(c['bca']['unstable']) for *_, c in every)}",
         round(min(levels), 3) >= 0.006 and round(max(levels), 3) <= 0.994),
        ("report.md:150", "z0 runs from -0.18 to +0.25", f"{min(z0):+.3f} to {max(z0):+.3f}",
         (round(min(z0), 2), round(max(z0), 2)) == (-0.18, 0.25)),
        ("report.md:150", "P2 rank-averaged and top-10 (z0 -0.17 to -0.18): BCa pulls both ends down",
         {f"{t}/{m}": v for (t, m), v in p2.items()}, all(max(v[1]) < 0 for v in p2.values())),
        ("report.md:38-39", "on P3, 3a's ends move beyond Monte Carlo error in every cell", f"{sum(p3_3a)} of {len(p3_3a)}",
         all(p3_3a)),
        ("report.md:40-41", "the locked P5 ends move by at most 0.006 (lower) and 0.004 (upper) over seeds 0 to 5",
         p5_mc, p5_mc["rank_averaged"][0] <= 0.006 and p5_mc["rank_averaged"][1] <= 0.004),
        ("report.md:40-41", "same sentence read over all four P5 metrics", p5_mc,
         all(v[0] <= 0.0065 and v[1] <= 0.0045 for v in p5_mc.values())),
        ("report.md:151", "3a is narrower than the locked interval in every lead cell", f"{narrower} of {len(lead)}",
         narrower == len(lead)),
        ("report.md:151", "both 3a ends beyond Monte Carlo error in 16 of 24 lead cells", f"{both} of {len(lead)}", both == 16),
        ("report.md:153", "3b wider in 18 of 24 lead cells, not P3 rank-averaged, top-5, top-10",
         f"{len(lead) - len(wider)} of {len(lead)}; not wider: {wider}", len(wider) == 6 and
         {(n, m) for n, _, m in wider} == {("P3", "rank_averaged"), ("P3", "top5"), ("P3", "top10")}),
        ("report.md:154", "3b's upper end beyond Monte Carlo error in 19 of 24", f"{upper} of {len(lead)}", upper == 19),
        ("report.md:155", "largest MC range of any locked end is 0.041 (P3 lead, top-5 lower, reversed ties)",
         ranges[0], round(ranges[0][0], 3) == 0.041 and ranges[0][1:] == ("P3", "reversed", "B3_behaviour", "top5", "lower")),
        ("report.md:156", "P3's lead lower ends on rank-averaged, top-5, top-10 are the noisiest (0.022 to 0.041)",
         f"{[round(x[0], 4) for x in p3]}; six largest lead ends {[(round(x[0], 4), x[1], x[3], x[4]) for x in lead_ranges[:6]]}",
         set(lead_ranges[:6]) == set(p3)),
    ]


def unit_and_secondary_claims(cells: dict, mine: dict) -> list[tuple]:
    pu = {n: cells[n]["per_unit"]["top1"] for n in STEMS}
    leads = all(pu[n]["caption"][u] > pu[n]["B3_behaviour"][u] for n in STEMS for u in ("F2D_CustomObstacles", "F2D_FullyBlocked"))
    zero_units = ("F2D_Animals", "F2D_BadParking", "F2D_PedestriansOnRoad")
    runs5 = mine["P5"]["per_run"]["caption"]
    first_zero = {u[4:]: sum(v[u]["top1"] == 0 for v in runs5.values()) for u in zero_units}
    split_zero = all(pu["P5"]["caption"][u] == 0 for u in zero_units)
    b3_first = [round(pu["P5"]["B3_behaviour"][u], 3) for u in zero_units]
    late = {n: {u[4:]: sum(v[u]["top10"] > v[u]["top5"] for v in mine[n]["per_run"]["caption"].values())
                for u in ("F2D_Animals", "F2D_PedestriansOnRoad")} for n in ("P5", "P2")}
    every = all_cells(cells)
    locked_side = {(n, r): cells[n]["contrasts"]["locked"][r]["rank_averaged"]["percentile"]["side"] for n in STEMS for r in RIVALS}
    rank_moves = [f"{n}/{t}/{r}/{me} {np.round(c[me]['interval'], 3).tolist()}" for n, t, r, m, c in every
                  if m == "rank_averaged" and r != "B3_behaviour" for me in METHODS if c[me]["side"] != locked_side[(n, r)]]
    below5 = {(n, r) for n, t, r, m, c in every if m == "top5" and r != "B3_behaviour" for me in METHODS
              if c[me]["side"] == "below 0"}
    named = {("P5", "B3_infraction"), ("P2", "B3_infraction"), ("P5", "m23")}
    all_below = all(c[me]["side"] == "below 0" for n, t, r, m, c in every if m == "top5" and (n, r) in named for me in METHODS)
    top1_not_above = [f"{n}/{t}/{me} {np.round(c[me]['interval'], 4).tolist()}" for n, t, r, m, c in every
                      if m == "top1" and r == "B3_infraction" for me in METHODS if c[me]["side"] != "above 0"]
    return [
        ("report.md:124", "the caption leads at top-1 on CustomObstacles and FullyBlocked on every pool", leads, leads),
        ("report.md:125", "on P5 its first group matches nothing in Animals, BadParking, PedestriansOnRoad (0.000)",
         f"median-run split 0.000: {split_zero}; runs (of 6) whose first group scores 0: {first_zero}",
         split_zero and all(v == 6 for v in first_zero.values())),
        ("report.md:125", "where B3-behaviour's first group does (0.051 to 0.076)", b3_first,
         (min(b3_first), max(b3_first)) == (0.051, 0.076)),
        ("report.md:33-34", "best Animals and PedestriansOnRoad match in groups 6-10 in four of six P5 runs, all six on P2",
         late, late == {"P5": {"Animals": 4, "PedestriansOnRoad": 4}, "P2": {"Animals": 6, "PedestriansOnRoad": 6}}),
        ("report.md:215-217", "rank-averaged secondary sides differ from H28's only for P5 minus m23 under 3a",
         rank_moves, len(rank_moves) == 2 and all(x.startswith("P5/") and "/m23/pair_and_seed" in x for x in rank_moves)),
        ("report.md:217", "top-5 below B3-infraction on P5 and P2 and below m23 on P5, under every method",
         f"below in some cell: {sorted(below5)}; below in every method and tie: {all_below}", below5 == named and all_below),
        ("report.md:217-218", "top-1 above B3-infraction on all pools except 3b on P5 (lower end -0.0002)", top1_not_above,
         len(top1_not_above) == 2 and all(x.startswith("P5/") and "/two_stage" in x for x in top1_not_above)),
    ]


def statement_claims(cells: dict) -> list[tuple]:
    st = statements(cells)
    unstable = {n: {kind: sorted(k for k, v in st[n][kind].items() if not v["stable"]) for kind in st[n]} for n in STEMS}
    want = {"P5": {"metric": sorted(f"{t}/{me}" for t in TIES for me in METHODS), "method": [], "tie": [], "seed": []},
            "P3": {"metric": ["locked/pair_and_seed", "reversed/pair_and_seed"],
                   "method": sorted(f"{t}/{m}" for t in TIES for m in ("rank_averaged", "top1", "top5")), "tie": [], "seed": []},
            "P2": {"metric": sorted(f"{t}/{me}" for t in TIES for me in METHODS), "method": ["reversed/rank_averaged"],
                   "tie": ["rank_averaged/bca", "rank_averaged/two_stage"], "seed": []}}
    return [(f"report.md:209-212", f"{n}: the dependent (not stable) statements", unstable[n], unstable[n] == want[n])
            for n in STEMS]


def main() -> None:
    mine = json.loads((HERE / "score.json").read_text())["pools"]
    d48 = json.loads((D48 / "results.json").read_text())
    stored = {n: json.loads((H28 / f"read-{s}.json").read_text())["result"] for n, s in STEMS.items()}
    cells = {n: as_pool(mine[n], stored[n]) for n in STEMS}

    print("== 1. every leaf of results.json pools (gate block excluded; see 2), numbers within 1e-9")
    found = {"numbers": 0, "other": 0, "worst": {}, "mismatch": []}
    for n in STEMS:
        theirs = {k: v for k, v in d48["pools"][n].items() if k != "gate"}
        leaf_diff(cells[n], theirs, n, found)
    print(f"numbers compared {found['numbers']}, other leaves {found['other']}, mismatches {len(found['mismatch'])}")
    for kind, worst in sorted(found["worst"].items()):
        print(f"  largest |difference| {kind:16s} {worst:.2e}")
    for m in found["mismatch"][:40]:
        print("  MISMATCH", m)

    print("\n== 2. my own gate against H28's stored read-*.json, order-free-*.json and r37 (D48 gate block beside it)")
    for n in STEMS:
        g, theirs = own_gate(n, mine[n]), d48["pools"][n]["gate"]
        print(f"{n} mine {g}")
        print(f"{n} D48  {theirs}")

    print("\n== 3. decision table and statements, rebuilt from my cells")
    table = decision_table(cells, stored)
    found = {"numbers": 0, "other": 0, "worst": {}, "mismatch": []}
    leaf_diff(table, d48["decision_table"], "decision_table", found)
    print(f"decision rows {len(table)} (D48 {len(d48['decision_table'])}); leaf mismatches {len(found['mismatch'])}")
    differs = [r for r in table if r["differs"]]
    print(f"cells whose word differs from the stored word: {len(differs)} of {len(table)}")
    for n in STEMS:
        mine_n = [r for r in differs if r["pool"] == n]
        print(f"  {n} {len(mine_n)}: " + "; ".join(sorted({f"{r['tie']}/{r['metric']}/{r['method']}->{r['word']}"
                                                         for r in mine_n})))
    found = {"numbers": 0, "other": 0, "worst": {}, "mismatch": []}
    leaf_diff(statements(cells), d48["statements"], "statements", found)
    print(f"statements: leaf mismatches {len(found['mismatch'])}")
    for m in found["mismatch"]:
        print("  MISMATCH", m)

    print("\n== 4. own draws and the other 3a key order: Monte Carlo agreement (72 cells x 2 ends per method)")
    for label, v in own_draws(mine, d48["pools"]).items():
        print(f"{label}: {v}")

    print("\n== 5. report.md table rows against rows rendered from my numbers")
    mine_rows = rendered(cells, stored)
    rows = report_rows((D48 / "report.md").read_text())
    missing = [(n, s, line) for n, s, line in rows if line not in mine_rows.get(s, set())]
    print(f"table rows read {len(rows)}; not reproduced {len(missing)}")
    for n, s, line in missing:
        print(f"  report.md:{n} [{s}] {line}")
    print("reversed-tie lead rows that differ from the locked ones (section 3 lists only these):")
    for n in STEMS:
        for m in METRICS:
            c = cells[n]["contrasts"]
            row = method_row(n, m, c["reversed"]["B3_behaviour"][m], False)
            if row != method_row(n, m, c["locked"]["B3_behaviour"][m], False):
                print("  " + row)

    print("\n== 6. own Monte Carlo of BCa, 3a and 3b: seed 0 (D48's draws) and seeds 1-5 (own streams)")
    for label, v in variant_streams(mine, stored).items():
        print(f"{label}:")
        for item in (v.items() if isinstance(v, dict) else [("", v)]):
            print(f"  {item[0]} {item[1]}" if not isinstance(item[1], list) or not item[1] or isinstance(item[1][0], int)
                  else f"  {item[0]} ({len(item[1])})\n" + "\n".join(f"    {x}" for x in item[1]))

    print("\n== 7. the report's worded claims, checked against my numbers")
    rows = (gate_and_tie_claims(cells, d48) + interval_claims(cells) + unit_and_secondary_claims(cells, mine)
            + statement_claims(cells))
    for where, text, found, ok in rows:
        print(f"{'ok ' if ok else 'NO '} {where}: {text}\n      found {found}")
    print(f"claims checked {len(rows)}, not borne out {sum(not r[3] for r in rows)}")

if __name__ == "__main__":
    main()
