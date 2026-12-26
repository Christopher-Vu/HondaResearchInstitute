"""D55 (post hoc, descriptive): H28's rival rows on P5 against random relabellings of their own groups, sizes and overlaps kept.

Protocol docs/research/experiments/d55-h28-rival-size-null/protocol.md (83e6b9a6), committed before this file. D54's run.py is
imported: its relabel, applied to each row's membership classes, is the rule; loading, the point weights, B1 random and the place
words are its own. Scoring is score_views.model_row_scores, the locked scorer. Nothing is refit, and nothing here can change
H28's locked not_shown.

    OMP_NUM_THREADS=2 PYTHONPATH=src nice -n 10 /opt/miniconda3/bin/python results/h21/d55-h28-rival-size-null/run.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

_spec = importlib.util.spec_from_file_location("d54_h28_size_null", REPO / "results/h21/d54-h28-size-null/run.py")
d54 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d54
_spec.loader.exec_module(d54)
d46, views = d54.d46, d54.views

PROTOCOL = REPO / "docs/research/experiments/d55-h28-rival-size-null/protocol.md"
PROTOCOL_COMMIT = "83e6b9a6"
LABEL = "post hoc, descriptive; cannot change H28's locked not_shown; not a significance test; look 20 under code audit r47"
D49 = REPO / "results/h21/d49-h28-other-rivals/results.json"
D54_RESULTS = REPO / "results/h21/d54-h28-size-null/results.json"
D54_COMMIT = "2e25a8c4"
RIVALS = ("B3_behaviour", "B3_infraction")
METRICS = d54.METRICS
NULL_DRAWS, GENERATOR_SEED = 10_000, 55
TOL, BAND = d54.TOL, 0.01


def classes(run: list) -> tuple[list[tuple[int, ...]], list[list[str]]]:
    """The run's membership classes: each pattern (sorted group places holding a route) and its routes, patterns ascending."""
    pattern: dict[str, list[int]] = {}
    for g, axis in enumerate(run):
        for r in axis:
            pattern.setdefault(r, []).append(g)
    keys = sorted({tuple(p) for p in pattern.values()})
    index = {k: i for i, k in enumerate(keys)}
    members = [[] for _ in keys]
    for r, p in pattern.items():
        members[index[tuple(p)]].append(r)
    return keys, members


def relabel(run: list, model, rng: np.random.Generator | None = None) -> list[list[str]]:
    """D54's relabel on the run's classes, then each group rebuilt as the union of its classes; rng None shuffles nothing."""
    keys, members = classes(run)
    [moved] = d54.relabel([members], model, rng)
    groups = [[] for _ in run]
    for key, routes in zip(keys, moved):
        for g in key:
            groups[g].extend(routes)
    return groups


def scored_point(model, run: list, units: list[str]) -> dict:
    """At the point, per metric: the one-run row's score and its seven per-unit scores."""
    scored = views.model_row_scores(model, d54.point(model), [run], units)
    return {m: {"row": float(scored[m]["score"][0]), "units": scored[m]["per_run_point"][0]} for m in METRICS}


def gate(model, runs: dict, units: list[str]) -> dict:
    """The protocol's gate, on the unshuffled rows, D49's and H28's committed points, D54's committed caption, and B1 random."""
    read = json.loads((d46.H28 / "read-s27-31.json").read_text())
    order_free = json.loads((d46.H28 / "order-free-s27-31.json").read_text())
    d49_units = json.loads(D49.read_text())["q1_shares"]["P5"]["B3_infraction"]
    d54_out = json.loads(D54_RESULTS.read_text())
    for row in RIVALS:
        kept = relabel(runs[row][0], model)
        if [set(a) for a in kept] != [set(a) for a in runs[row][0]]:
            raise SystemExit(f"gate failed, nothing reported: unshuffled {row} does not rebuild its stored groups")
    if d54_out["protocol_commit"] != D54_COMMIT:
        raise SystemExit(f"gate failed, nothing reported: D54 results name protocol {d54_out['protocol_commit']}")
    real = {row: scored_point(model, relabel(runs[row][0], model), units) for row in RIVALS}
    stored = read["rows"]
    checks = {f"B3_behaviour {m}": (real["B3_behaviour"][m]["row"], stored["B3_behaviour"][m]) for m in METRICS}
    checks |= {f"B3_behaviour unit {u}": (float(real["B3_behaviour"]["rank_averaged"]["units"][i]),
                                          stored["B3_behaviour"]["per_unit"][f"h28:{u}"]) for i, u in enumerate(units)}
    checks |= {f"B3_infraction unit {u} (D49)": (float(real["B3_infraction"]["rank_averaged"]["units"][i]),
                                                 d49_units[u]["rival_on_unit"]) for i, u in enumerate(units)}
    checks["B3_infraction rank_averaged (D49 mean)"] = (real["B3_infraction"]["rank_averaged"]["row"],
                                                        float(np.mean([d49_units[u]["rival_on_unit"] for u in units])))
    checks["B3_infraction top10 (H28)"] = (real["B3_infraction"]["top10"]["row"], stored["B3_infraction"]["top10"])
    checks |= {f"D54 caption {m}": (d54_out["readings"][m]["places"]["caption"]["value"], stored["caption"][m])
               for m in METRICS}
    floors = d54.b1_random(model, units)
    checks |= {"B1 rank_averaged": (floors["rank_averaged"], read["floor"]),
               "B1 top10": (floors["top10"], order_free["top10"]["floor"])}
    by_check = {name: abs(a - b) for name, (a, b) in checks.items()}
    failed = [name for name, d in by_check.items() if d > TOL]
    if failed:
        raise SystemExit(f"gate failed, nothing reported: {failed} {by_check}")
    return {"largest_difference": max(by_check.values()), "values_checked": len(by_check), "by_check": by_check,
            "rows": {row: {m: real[row][m]["row"] for m in METRICS} for row in RIVALS}, "B1_random": floors,
            "real_units": {row: real[row]["rank_averaged"]["units"].tolist() for row in RIVALS}}


def null_draws(model, runs: dict, units: list[str]) -> dict:
    rng = np.random.default_rng(GENERATOR_SEED)
    out = {row: {m: {"row": np.empty(NULL_DRAWS), "units": np.empty((NULL_DRAWS, len(units)))} for m in METRICS}
           for row in RIVALS}
    for d in range(NULL_DRAWS):
        for row in RIVALS:
            scored = scored_point(model, relabel(runs[row][0], model, rng), units)
            for m in METRICS:
                out[row][m]["row"][d] = scored[m]["row"]
                out[row][m]["units"][d] = scored[m]["units"]
    return out


def answer(p: float) -> str:
    return "the row scores above its own group sizes" if p < 0.025 else "the row is not told apart from its own group sizes"


def margin_word(d: float) -> str:
    if abs(d) < BAND:
        return "about the same margin"
    return "the caption row's margin is the larger" if d > 0 else "the rival's margin is the larger"


def reading(real: float, null: np.ndarray, b1: float) -> dict:
    median = float(np.median(null))
    here = d54.place(null, real)
    return {"null": d54.distribution(null), "real": here, "B1_random": d54.place(null, b1),
            "margin": real - median, "times_null": real / median, "answer": answer(here["share_at_or_above"])}


def compared(rival: dict, caption: dict, caption_real: float, rival_real: float) -> dict:
    """Output 4: d, its word, and the lead split into d and the gap between the two null medians."""
    d = caption["members_part"] - rival["margin"]
    caption_median = caption["null"]["quantiles"]["50"]
    rival_median = rival["null"]["quantiles"]["50"]
    lead, medians = caption_real - rival_real, caption_median - rival_median
    assert abs(lead - (d + medians)) < 1e-12, "lead does not split into d and the null-median gap"
    return {"caption_margin": caption["members_part"], "rival_margin": rival["margin"], "difference": d,
            "word": margin_word(d), "caption_minus_rival": lead, "null_median_gap": medians,
            "caption_null_median": caption_median, "rival_null_median": rival_median}


def per_unit(real_units: list[float], null_units: np.ndarray, units: list[str]) -> dict:
    return {u: {"real": real_units[i], "null_mean": float(null_units[:, i].mean()),
                "real_minus_null_mean": real_units[i] - float(null_units[:, i].mean())} for i, u in enumerate(units)}


def structure(model, runs: dict) -> dict:
    seed_of = {r["id"]: r["seed"] for r in model.routes}
    out = {}
    for row in RIVALS:
        run = runs[row][0]
        keys, members = classes(run)
        out[row] = {"groups": len(run), "sizes": [len(a) for a in run], "memberships": sum(len(a) for a in run),
                    "classes": len(keys),
                    "routes_in_two_or_more": sum(len(m) for k, m in zip(keys, members) if len(k) > 1),
                    "sizes_by_seed": [{str(s): sum(seed_of[r] == s for r in a) for s in d46.POOLS["P5"]["seeds"]}
                                      for a in run]}
    return out


def main() -> None:
    start = time.time()
    model, runs, units = d54.d52.load_pool()
    checked = gate(model, runs, units)
    print(f"gate passed: largest difference {checked['largest_difference']:.2e} over {checked['values_checked']} values",
          flush=True)
    null = null_draws(model, runs, units)
    d54_out = json.loads(D54_RESULTS.read_text())
    readings = {row: {m: reading(checked["rows"][row][m], null[row][m]["row"], checked["B1_random"][m]) for m in METRICS}
                for row in RIVALS}
    caption = {m: d54_out["readings"][m] for m in METRICS}
    comparison = {row: {m: compared(readings[row][m], caption[m], caption[m]["places"]["caption"]["value"],
                                    checked["rows"][row][m]) for m in METRICS} for row in RIVALS}
    out = {"protocol": str(PROTOCOL.relative_to(REPO)), "protocol_commit": PROTOCOL_COMMIT,
           "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(), "label": LABEL,
           "null_draws": NULL_DRAWS, "generator": f"numpy.random.default_rng({GENERATOR_SEED})",
           "routes": len(model.ids), "failing": int(sum(r["failed"] for r in model.routes)), "units": units,
           "structure": structure(model, runs), "gate": checked, "readings": readings,
           "caption_from_d54": {m: {"real": caption[m]["places"]["caption"]["value"],
                                    "null_median": caption[m]["null"]["quantiles"]["50"],
                                    "margin": caption[m]["members_part"]} for m in METRICS},
           "comparison": comparison,
           "per_unit": {row: per_unit(checked["real_units"][row], null[row]["rank_averaged"]["units"], units)
                        for row in RIVALS},
           "seconds": round(time.time() - start, 1)}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for row in RIVALS:
        for m in METRICS:
            r, c = readings[row][m], comparison[row][m]
            q = r["null"]["quantiles"]
            print(f"{row} {m}: real {r['real']['value']:.4f}; null median {q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}] "
                  f"max {r['null']['max']:.4f}; p {r['real']['share_at_or_above']:.4f} {r['real']['word']}; margin "
                  f"{r['margin']:+.4f}; caption margin {c['caption_margin']:+.4f}; d {c['difference']:+.4f} {c['word']}")
        print(f"{row} answer: {readings[row]['rank_averaged']['answer']}")
    print(f"seconds {out['seconds']}")


if __name__ == "__main__":
    main()
