"""Where m15-source's lead over m23 sits on the three-seed H27 pool. Post hoc, descriptive; protocol.md came first.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/h27-m15-vs-m23/run.py > results/h21/h27-m15-vs-m23/run.log
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/selection-inflation"))
import inflation  # noqa: E402  (also puts score_views on the path)
from score_views import (AXIS_BUDGET, Model, jaccard, load_model, pair_key, rank_averaged_best_match,  # noqa: E402
                         read_axes, unit_sets, units_rule)

RES = REPO / "results/savio/f2d-h27/res3"
AXES = REPO / "results/h27/axes3"
READ3 = REPO / "results/h27/read3.json"
D19 = REPO / "results/h21/h27-selection-inflation/results.json"
SEEDS = ("27", "28", "29")
SOURCES = ("m15-source", "route-L8")
BAR = 0.02
DUPLICATE_JACCARD = 0.8
TERMS = ("dropped", "delay", "route_L8")


def replay(sources: dict[str, list[frozenset]]) -> tuple[list[tuple[frozenset, str, int]], dict[tuple[str, int], str]]:
    """pool_axes.py's round robin, with each kept axis labelled (source, 1-based rank) and each skipped one named."""
    kept: list[tuple[frozenset, str, int]] = []
    fate: dict[tuple[str, int], str] = {}
    for rank in range(max(len(axes) for axes in sources.values())):
        for name, axes in sources.items():
            if rank >= len(axes):
                continue
            axis = axes[rank]
            if len(kept) >= AXIS_BUDGET:
                fate[(name, rank + 1)] = "budget"
            elif any(jaccard(axis, k[0]) >= DUPLICATE_JACCARD for k in kept):
                fate[(name, rank + 1)] = "duplicate"
            else:
                kept.append((axis, name, rank + 1))
                fate[(name, rank + 1)] = "kept"
    return kept, fate


def restrict(labelled: list[tuple[frozenset, str, int]], ids: set[str]) -> list[tuple[frozenset, str, int]]:
    """inflation.score's restriction: drop routes outside the pool, drop empty axes, keep the first of equal axes."""
    out: list[tuple[frozenset, str, int]] = []
    for axis, name, rank in labelled:
        part = frozenset(r for r in axis if r in ids)
        if part and part not in [a for a, _, _ in out]:
            out.append((part, name, rank))
        if len(out) == AXIS_BUDGET:
            break
    return out


def top10(axes: list[frozenset], gap: frozenset) -> float:
    return max((jaccard(a, gap) for a in axes[:AXIS_BUDGET]), default=0.0)


def views(src: list, m23: list) -> dict[str, list[frozenset]]:
    return {"src": [a for a, _, _ in src],
            "kept": [a for a, name, _ in m23 if name == "m15-source"],
            "slots": [a if name == "m15-source" else frozenset() for a, name, _ in m23],
            "m23": [a for a, _, _ in m23]}


def terms(s: dict[str, float]) -> dict[str, float]:
    return {"S_src": s["src"], "S_kept": s["kept"], "S_slots": s["slots"], "S_m23": s["m23"],
            "G": s["src"] - s["m23"], "dropped": s["src"] - s["kept"], "delay": s["kept"] - s["slots"],
            "route_L8": s["slots"] - s["m23"]}


def best(labelled: list, gap: frozenset) -> dict:
    scores = [jaccard(a, gap) for a, _, _ in labelled]
    i = max(range(len(scores)), key=lambda j: (scores[j], -j))
    axis, name, rank = labelled[i]
    return {"position": i + 1, "source": name, "source_rank": rank, "size": len(axis),
            "holds": len(axis & gap), "unit_failing": len(gap), "jaccard": scores[i]}


def pool_report(model: Model, units: list[str], sources: dict, m23_labelled: list, fate: dict) -> dict:
    ids = set(model.ids)
    src = restrict([(a, "m15-source", i + 1) for i, a in enumerate(sources["m15-source"])], ids)
    m23 = restrict(m23_labelled, ids)
    v = views(src, m23)
    kept_ranks = {rank for _, name, rank in m23 if name == "m15-source"}
    per_unit = {}
    for unit in units:
        gap = model.failing_slice(unit)
        if not gap:
            continue
        ra = {k: rank_averaged_best_match(axes, gap) for k, axes in v.items()}
        t10 = {k: top10(axes, gap) for k, axes in v.items()}
        b15 = best(src, gap)
        b15["in_m23"] = b15["source_rank"] in kept_ranks
        b15["fate"] = fate[("m15-source", b15["source_rank"])] if not b15["in_m23"] else "kept"
        per_unit[unit] = {"failing": len(gap), "rank_averaged": terms(ra), "top10": terms(t10),
                          "m15_best": b15, "m23_best": best(m23, gap)}
    row = {metric: {key: sum(u[metric][key] for u in per_unit.values()) / len(per_unit)
                    for key in next(iter(per_unit.values()))[metric]} for metric in ("rank_averaged", "top10")}
    dropped = [{"rank": i + 1, "size": len(a), "fate": fate[("m15-source", i + 1)]}
               for i, a in enumerate(sources["m15-source"]) if fate[("m15-source", i + 1)] != "kept"]
    return {"routes": len(ids), "failing": sum(r["failed"] for r in model.routes), "units": list(per_unit),
            "row": row, "per_unit": per_unit, "m15_dropped_from_m23": dropped,
            "m23_order": [f"{name} #{rank} ({len(a)})" for a, name, rank in m23]}


def leading_term(t: dict) -> str:
    return max(TERMS, key=lambda k: t[k])


def reading(full: dict, seeds: dict) -> dict:
    t = full["row"]["rank_averaged"]
    n = len(full["units"])
    parts = {u: d["rank_averaged"]["G"] / n for u, d in full["per_unit"].items()}
    lead_unit = max(parts, key=parts.get)
    out = {"G": t["G"], "lead": t["G"] > BAR, "leading_term": leading_term(t),
           "leading_term_share": t[leading_term(t)] / t["G"] if t["G"] else None,
           "unit_parts": parts, "leading_unit": lead_unit, "leading_unit_share": parts[lead_unit] / t["G"]}
    out["mechanism"] = (({"dropped": "dropped axes", "delay": "delay", "route_L8": "route-L8"}[out["leading_term"]]
                         if out["leading_term_share"] >= 0.5 else "mixed") if out["lead"] else "no lead to explain")
    out["unit"] = "one unit" if out["leading_unit_share"] >= 0.5 else "spread"
    per_seed = {s: {"G": r["row"]["rank_averaged"]["G"], "leading_term": leading_term(r["row"]["rank_averaged"]),
                    "counted": r["row"]["rank_averaged"]["G"] > BAR} for s, r in seeds.items()}
    counted = [v["leading_term"] for v in per_seed.values() if v["counted"]]
    out["per_seed"] = per_seed
    out["seeds"] = "same on every seed" if counted and all(x == out["leading_term"] for x in counted) else "not the same"
    out["clear"] = out["lead"] and out["mechanism"] not in ("mixed", "no lead to explain")
    return out


def unit_routes(model: Model, unit: str, sources: dict, m23_labelled: list, full: dict) -> list[dict]:
    gap = model.failing_slice(unit)
    b15 = sources["m15-source"][full["per_unit"][unit]["m15_best"]["source_rank"] - 1]
    b23 = m23_labelled[full["per_unit"][unit]["m23_best"]["position"] - 1][0]
    by_id = {r["id"]: r for r in model.routes}
    return [{"id": r, "seed": inflation.seed_of(by_id[r]), "pair": pair_key(by_id[r]),
             "in_m15_best": r in b15, "in_m23_best": r in b23} for r in sorted(gap)]


def gates(model, units, sources, m23_labelled, stored_m23, full, seeds) -> dict:
    assert [a for a, _, _ in m23_labelled] == stored_m23, "round robin does not give the stored m23"
    recorded = json.loads(READ3.read_text())
    assert units == recorded["primary_units"], (units, recorded["primary_units"])
    want = recorded["scores"]["rows"]["m23"]["rank_averaged"]
    assert abs(full["row"]["rank_averaged"]["S_m23"] - want) < 1e-9, (full["row"]["rank_averaged"]["S_m23"], want)
    d19 = {f["held_out_seed"]: f["scores"] for f in json.loads(D19.read_text())["rows"]["h27_primary"]["folds"]}
    for s, rep in seeds.items():
        for key, name in (("S_src", "m15-source"), ("S_m23", "m23")):
            assert abs(rep["row"]["rank_averaged"][key] - d19[s][name]["out"]) < 1e-9, (s, name)
    for label, rep, part in [("full", full, model)] + [(s, seeds[s], inflation.subset(model, (s,))) for s in seeds]:
        for key, run in (("S_src", sources["m15-source"]), ("S_m23", stored_m23)):
            got = inflation.score(part, units, [sorted(a) for a in run])
            assert abs(got - rep["row"]["rank_averaged"][key]) < 1e-12, (label, key)
        for unit, d in rep["per_unit"].items():
            for metric in ("rank_averaged", "top10"):
                t = d[metric]
                assert abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]) < 1e-12, (label, unit, metric)
    return {"round_robin_equals_stored_m23": True, "primary_units_equal_read3": True,
            "m23_full_pool": want, "single_seed_scores_equal_d19": True, "terms_sum_to_G": True}


def main() -> None:
    model = load_model("h27", RES / "manifest.json", RES / "routes.jsonl", None)
    units = unit_sets(units_rule(model)["admitted"], [])["primary"]
    sources = {name: [frozenset(a) for a in read_axes(AXES / f"{name}.json")[0]] for name in SOURCES}
    stored_m23 = [frozenset(a) for a in read_axes(AXES / "m23.json")[0]]
    m23_labelled, fate = replay(sources)
    full = pool_report(model, units, sources, m23_labelled, fate)
    seeds = {s: pool_report(inflation.subset(model, (s,)), units, sources, m23_labelled, fate) for s in SEEDS}
    out = {"label": "post hoc, descriptive; protocol.md committed before this ran", "bar": BAR,
           "gates": gates(model, units, sources, m23_labelled, stored_m23, full, seeds),
           "full_pool": full, "single_seed": seeds}
    out["reading"] = reading(full, seeds)
    lead = out["reading"]["leading_unit"]
    rows = unit_routes(model, lead, sources, m23_labelled, full)
    out["leading_unit_routes"] = {"unit": lead, "routes": rows,
                                  "by_seed": dict(Counter(r["seed"] for r in rows)),
                                  "by_pair": dict(Counter(r["pair"] for r in rows).most_common())}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print("m23 order:", ", ".join(full["m23_order"]))
    print("m15-source axes not in m23:", full["m15_dropped_from_m23"])
    for label, rep in [("full", full)] + [(f"seed {s}", r) for s, r in seeds.items()]:
        for metric in ("rank_averaged", "top10"):
            t = rep["row"][metric]
            print(f"{label:8s} {metric:13s} src {t['S_src']:.4f} m23 {t['S_m23']:.4f} G {t['G']:+.4f} "
                  f"dropped {t['dropped']:+.4f} delay {t['delay']:+.4f} route-L8 {t['route_L8']:+.4f}")
        for unit, d in rep["per_unit"].items():
            t, b, c = d["rank_averaged"], d["m15_best"], d["m23_best"]
            print(f"   {unit:28s} n {d['failing']:2d} G {t['G']:+.3f} (dropped {t['dropped']:+.3f} delay "
                  f"{t['delay']:+.3f} L8 {t['route_L8']:+.3f})  m15 best #{b['source_rank']} size {b['size']} "
                  f"holds {b['holds']} J {b['jaccard']:.3f} {b['fate']}; m23 best pos {c['position']} "
                  f"{c['source']} #{c['source_rank']} size {c['size']} holds {c['holds']} J {c['jaccard']:.3f}")
    print(json.dumps(out["reading"], indent=1))
    print(json.dumps({k: v for k, v in out["leading_unit_routes"].items() if k != "routes"}))


if __name__ == "__main__":
    main()
