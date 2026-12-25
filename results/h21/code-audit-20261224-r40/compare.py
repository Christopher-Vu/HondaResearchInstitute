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

if __name__ == "__main__":
    main()
