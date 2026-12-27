"""D56 (post hoc, descriptive, dev data, not evidence): the H21b rows against random relabellings of their own groups.

Protocol docs/research/experiments/d56-h21b-size-null/protocol.md (e9a2ef46), committed before this file. D55's run.py is
imported: its relabel (D54's relabel on membership classes), scored_point, reading and per_unit are the rule and the readings;
D54's b1_random and point come with it. Scoring is score_views.model_row_scores from results/h21/rescore-final, the scorer that
wrote H21b's committed per-row points. Nothing is refit or chosen. H21b chose m23, so a large m23 margin here is expected.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d56-h21b-size-null/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

_spec = importlib.util.spec_from_file_location("d55_h28_rival_size_null", REPO / "results/h21/d55-h28-rival-size-null/run.py")
d55 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d55
_spec.loader.exec_module(d55)
d54, views = d55.d54, d55.views
assert Path(views.__file__).resolve() == REPO / "results/h21/rescore-final/score_views.py", views.__file__

PROTOCOL = REPO / "docs/research/experiments/d56-h21b-size-null/protocol.md"
PROTOCOL_COMMIT = "e9a2ef46"
LABEL = ("post hoc, descriptive, dev data, not evidence; H21b was used to choose m23; not a significance test; "
         "changes no tagged row, VARIANTS.md or the method count (325)")
H21B = REPO / "results/h21/h21b"
SCORE_SEED0 = REPO / "results/h21/rescore-final/h21b-check/score-seed0.json"
CHANCE = REPO / "results/h21/chance-floor/chance.json"
TOP10 = REPO / "results/h21/top10-secondary/top10.json"
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
REPORTS = {"m23": "report-m23.json", "m40": "report-m40.json", "j09": "report-j09.json",
           "B3_behaviour": "report-B3-behaviour.json"}
UNIT_SETS = ("primary", "named")
METRICS = d54.METRICS
SEEDS = (24, 25, 26)
NULL_DRAWS, GENERATOR_SEED = 10_000, 56
DRAWS, POOL_SEED, TOL, BAND = d54.DRAWS, d54.POOL_SEED, d54.TOL, d55.BAND
SEED_SUFFIX = re.compile(r"-s(\d+)$")


def seed_of(entry: dict) -> int:
    """selection-inflation's rule: the -sNN suffix of base_id, else seed 24."""
    match = SEED_SUFFIX.search(entry["base_id"])
    return int(match.group(1)) if match else 24


def load():
    """H21b as the committed rescore loads it, each route given its seed; the two unit sets; the five rows' stored runs."""
    loaded = views.load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    routes = []
    for r in loaded.routes:
        seed = seed_of(r)
        assert r.get("seed") in (None, seed), f"{r['id']}: manifest seed {r.get('seed')} against suffix seed {seed}"
        routes.append({**r, "seed": seed})
    model = views.Model("h21b", routes)
    named = json.loads((H21B / "report-m23.json").read_text())["gaps"]
    sets = views.unit_sets(views.units_rule(model)["admitted"], list(named))
    units = {name: sets[name] for name in UNIT_SETS}
    runs = {row: views.read_axes(H21B / "axes" / f"{stem}.json") for row, stem in ROWS.items()}
    return model, runs, units


def report_mean_best(row: str) -> float:
    """The named top-10 point in the committed H21b reports (sprint_score.py's mean_best)."""
    if row == "B3_infraction":
        return json.loads((H21B / REPORTS["m23"]).read_text())["rows"]["B3_infraction"]["mean_best"]
    rows = json.loads((H21B / REPORTS[row]).read_text())["rows"].values()
    [method] = [r for r in rows if r["role"] == "method"]
    return method["mean_best"]


def fail(message: str):
    raise SystemExit(f"gate failed, nothing reported: {message}")


def lead_checks(model, runs: dict, units: dict, stored: dict) -> dict:
    """m23 minus B3-behaviour with build_pool's pair draws, against score-seed0.json, per unit set."""
    pool = views.build_pool({"h21b": model}, DRAWS, POOL_SEED)
    if pool.n_pairs != json.loads(SCORE_SEED0.read_text())["pairs_resampled"]:
        fail(f"{pool.n_pairs} pairs")
    weights = pool.weights["h21b"]
    checks = {}
    for name in UNIT_SETS:
        scores = {row: views.model_row_scores(model, weights, [d55.relabel(runs[row][0], model)], units[name])
                  for row in ("m23", "B3_behaviour")}
        lead = views.contrast(scores["m23"]["rank_averaged"]["score"], scores["B3_behaviour"]["rank_averaged"]["score"])
        want = stored[name]["rows"]["m23"]["minus_B3_behaviour"]
        checks |= {f"m23 minus B3_behaviour {name} {k}": (a, b) for k, a, b in
                   zip(("delta", "low", "high"), [lead["delta"], *lead["interval"]], [want["delta"], *want["interval"]])}
    return checks


def gate(model, runs: dict, units: dict) -> dict:
    """The protocol's gate: unshuffled rebuilds, every committed point, the committed lead intervals and B1 random."""
    stored = json.loads(SCORE_SEED0.read_text())["unit_sets"]
    for name in UNIT_SETS:
        if units[name] != stored[name]["units"]["h21b"]:
            fail(f"{name} units {units[name]}")
    for row, run in runs.items():
        if [set(a) for a in d55.relabel(run[0], model)] != [set(a) for a in run[0]]:
            fail(f"unshuffled {row} does not rebuild its stored groups")
    real = {row: {name: d55.scored_point(model, d55.relabel(runs[row][0], model), units[name]) for name in UNIT_SETS}
            for row in ROWS}
    checks = {}
    for row in ROWS:
        for name in UNIT_SETS:
            cell = stored[name]["rows"][row]
            checks |= {f"{row} {name} {m}": (real[row][name][m]["row"], cell[m]) for m in METRICS}
            checks |= {f"{row} {name} unit {u}": (float(real[row][name]["rank_averaged"]["units"][i]),
                                                  cell["per_unit"][f"h21b:{u}"]) for i, u in enumerate(units[name])}
        checks[f"{row} named top10 (H21b report)"] = (real[row]["named"]["top10"]["row"], report_mean_best(row))
    checks |= lead_checks(model, runs, units, stored)
    floors = {name: d54.b1_random(model, units[name]) for name in UNIT_SETS}
    chance = json.loads(CHANCE.read_text())["h21b"]["unit_sets"]
    top10 = json.loads(TOP10.read_text())["h21b"]["floor"]
    checks |= {"B1 primary rank_averaged (chance.json)": (floors["primary"]["rank_averaged"],
                                                          chance["rescore_primary"]["null2"]["best_size_mean"]),
               "B1 primary rank_averaged (top10.json)": (floors["primary"]["rank_averaged"],
                                                         top10["rank_averaged"]["best_size_mean"]),
               "B1 primary top10 (top10.json)": (floors["primary"]["top10"], top10["top10"]["best_size_mean"]),
               "B1 named rank_averaged (chance.json)": (floors["named"]["rank_averaged"],
                                                        chance["reports"]["null2"]["best_size_mean"])}
    by_check = {name: abs(a - b) for name, (a, b) in checks.items()}
    failed = [name for name, d in by_check.items() if d > TOL]
    if failed:
        fail(f"{failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check), "by_check": by_check,
            "rows": {row: {name: {m: real[row][name][m]["row"] for m in METRICS} for name in UNIT_SETS} for row in ROWS},
            "real_units": {row: {name: real[row][name]["rank_averaged"]["units"].tolist() for name in UNIT_SETS}
                           for row in ROWS},
            "B1_random": floors, "B1_named_top10_gated": False}


def null_draws(model, runs: dict, units: dict) -> dict:
    rng = np.random.default_rng(GENERATOR_SEED)
    out = {row: {name: {m: {"row": np.empty(NULL_DRAWS), "units": np.empty((NULL_DRAWS, len(units[name])))}
                        for m in METRICS} for name in UNIT_SETS} for row in ROWS}
    for d in range(NULL_DRAWS):
        for row in ROWS:
            groups = d55.relabel(runs[row][0], model, rng)
            for name in UNIT_SETS:
                scored = d55.scored_point(model, groups, units[name])
                for m in METRICS:
                    out[row][name][m]["row"][d] = scored[m]["row"]
                    out[row][name][m]["units"][d] = scored[m]["units"]
    return out


def margin_word(d: float) -> str:
    if abs(d) < BAND:
        return "about the same margin"
    return "m23's margin is the larger" if d > 0 else "B3-behaviour's margin is the larger"


def compared(m23: dict, behaviour: dict) -> dict:
    """Output 4: d, its word, and m23 minus B3-behaviour split into d and the gap between the two null medians."""
    d = m23["margin"] - behaviour["margin"]
    m23_median, behaviour_median = m23["null"]["quantiles"]["50"], behaviour["null"]["quantiles"]["50"]
    lead, gap = m23["real"]["value"] - behaviour["real"]["value"], m23_median - behaviour_median
    assert abs(lead - (d + gap)) < 1e-12, "lead does not split into d and the null-median gap"
    return {"m23_margin": m23["margin"], "B3_behaviour_margin": behaviour["margin"], "difference": d,
            "word": margin_word(d), "m23_minus_B3_behaviour": lead, "null_median_gap": gap,
            "m23_null_median": m23_median, "B3_behaviour_null_median": behaviour_median}


def structure(model, runs: dict) -> dict:
    seed_of_id = {r["id"]: r["seed"] for r in model.routes}
    out = {}
    for row in ROWS:
        run = runs[row][0]
        keys, members = d55.classes(run)
        out[row] = {"groups": len(run), "sizes": [len(a) for a in run], "memberships": sum(len(a) for a in run),
                    "classes": len(keys),
                    "routes_in_two_or_more": sum(len(m) for k, m in zip(keys, members) if len(k) > 1),
                    "sizes_by_seed": [{str(s): sum(seed_of_id[r] == s for r in a) for s in SEEDS} for a in run]}
    return out


def inputs() -> dict:
    files = [H21B / "manifest.json", H21B / "routes.jsonl", *(H21B / "axes" / f"{s}.json" for s in ROWS.values()),
             *(H21B / f for f in REPORTS.values()), SCORE_SEED0, CHANCE, TOP10]
    return {str(f.relative_to(REPO)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def main() -> None:
    start = time.time()
    model, runs, units = load()
    checked = gate(model, runs, units)
    print(f"gate passed: largest difference {checked['largest_difference']:.2e} over {checked['values_checked']} values",
          flush=True)
    null = null_draws(model, runs, units)
    readings = {row: {name: {m: d55.reading(checked["rows"][row][name][m], null[row][name][m]["row"],
                                            checked["B1_random"][name][m]) for m in METRICS}
                      for name in UNIT_SETS} for row in ROWS}
    comparison = {name: {m: compared(readings["m23"][name][m], readings["B3_behaviour"][name][m]) for m in METRICS}
                  for name in UNIT_SETS}
    failing = [r for r in model.routes if r["failed"]]
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
           "routes": len(model.ids), "failing": len(failing),
           "failing_by_seed": {str(s): c for s, c in sorted(Counter(r["seed"] for r in failing).items())},
           "units": units, "inputs_sha256": inputs(), "structure": structure(model, runs), "gate": checked,
           "readings": readings, "comparison": comparison,
           "answers": {"per_row": {row: readings[row]["primary"]["rank_averaged"]["answer"] for row in ROWS},
                       "margins": comparison["primary"]["rank_averaged"]["word"],
                       "task_cell_named_top10": comparison["named"]["top10"]["word"]},
           "per_unit": {row: {name: d55.per_unit(checked["real_units"][row][name],
                                                 null[row][name]["rank_averaged"]["units"], units[name])
                              for name in UNIT_SETS} for row in ROWS},
           "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for name in UNIT_SETS:
        for m in METRICS:
            for row in ROWS:
                r = readings[row][name][m]
                q = r["null"]["quantiles"]
                print(f"{name} {m} {row}: real {r['real']['value']:.4f}; null median {q['50']:.4f} "
                      f"[{q['2.5']:.4f}, {q['97.5']:.4f}] max {r['null']['max']:.4f}; p {r['real']['share_at_or_above']:.4f} "
                      f"{r['real']['word']}; margin {r['margin']:+.4f}; B1 {r['B1_random']['value']:.4f} p "
                      f"{r['B1_random']['share_at_or_above']:.4f}")
            c = comparison[name][m]
            print(f"{name} {m} m23 vs B3_behaviour: lead {c['m23_minus_B3_behaviour']:+.4f} = d {c['difference']:+.4f} "
                  f"+ null-median gap {c['null_median_gap']:+.4f}; {c['word']}")
    print(f"answers: {json.dumps(out['answers'])}  seconds {out['seconds']}")


if __name__ == "__main__":
    main()
