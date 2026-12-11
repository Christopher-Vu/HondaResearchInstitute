"""Do the j40-j77 pools lose to m23 because small route-L8 axes are displaced? (protocol.md, committed before this file:
d8603e2, cherry-picked as 3403569.) Post hoc, exploratory, descriptive: rescores of 38 stored H21b rows; nothing is
refit, nothing is selected, VARIANTS.md's count does not change, H27 is not read.

One command, from the repo root (writes displacement.json only if the four-part gate holds):

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/small-axis-displacement/run.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from itertools import zip_longest
from pathlib import Path

import numpy as np

from harness.scoring import jaccard

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXPERIMENTS = REPO / "docs/research/experiments/f2d-dev-simlingo"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


score_views = _load("score_views", REPO / "results/h21/rescore-final/score_views.py")
sprint_score = _load("sprint_score", EXPERIMENTS / "sprint_score.py")

LABEL = "post hoc, exploratory, descriptive; protocol results/h21/small-axis-displacement/protocol.md (d8603e2)"
H21B = REPO / "results/h21/h21b"
ROUTE_L8 = H21B / "axes/route-L8.json"
PAIR_FIXED = REPO / "results/h21/j18/manifest-pair-fixed.json"
OUTPUT = HERE / "displacement.json"
UNITS = ("F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall")  # also the protocol's tie order for U1
FAMILIES = {"j40": ("j40", "j41"), "j42": ("j42", "j43", "j44"), "j45": ("j45", "j46", "j47"),
            "j48": ("j48", "j49", "j50"), "j51": ("j51", "j52"), "j53": ("j53", "j54", "j55"),
            "j56": ("j56", "j57", "j58"), "j59": ("j59", "j60", "j61"), "j62": ("j62", "j63", "j64"),
            "j65": ("j65", "j66"), "j67": ("j67", "j68"), "j69": ("j69", "j70"), "j71": ("j71", "j73"),
            "j74": ("j74", "j75"), "j76": ("j76", "j77")}
ROUTE_FIRST_ROWS = {"j40", "j41"}
ABLATIONS = ("stored", "source_alone", "source_first", "route_first", "uncapped")
METRICS = ("top", "rank_averaged")
DRAWS, SEED = 2000, 0
CAP, UNCAPPED_K = 10, 20
DROP_AT = 0.8
SMALL = 12
TIE = 1e-12
TOL = 1e-9
QUORUM = 24
SUPPORTED, NOT_SUPPORTED, MIXED = "SUPPORTED", "NOT SUPPORTED", "MIXED"


# ---------- pooling and provenance (tested in test_run.py) ----------

def pool(sources: list[tuple[str, list[frozenset]]], cap: int | None = CAP) -> tuple[list[dict], list[dict]]:
    """pool_axes.py's rule with provenance: round-robin over the sources in order (each one's first axis, then each
    one's second, ...); an axis whose Jaccard with any axis already kept is >= 0.8 is dropped; stop at the cap.
    Each entry carries its origin and rank there; a drop also carries the first blocking axis's pool rank and the
    pool's size when it was dropped."""
    kept: list[dict] = []
    dropped: list[dict] = []
    for depth, layer in enumerate(zip_longest(*(axes for _, axes in sources))):
        for (origin, _), axis in zip(sources, layer):
            if not axis or (cap is not None and len(kept) >= cap):
                continue
            entry = {"axis": axis, "origin": origin, "origin_rank": depth + 1}
            blocker = next((i for i, k in enumerate(kept) if jaccard(axis, k["axis"]) >= DROP_AT), None)
            if blocker is None:
                kept.append(entry)
            else:
                dropped.append({**entry, "blocked_by": blocker + 1, "pool_size": len(kept)})
    return kept, dropped


def origin_of(axis: frozenset, sources: dict[str, list[frozenset]]) -> dict:
    """`both` when the same route set is in both sources' first 10, with its rank inside each origin."""
    ranks = {name: axes.index(axis) + 1 for name, axes in sources.items() if axis in axes}
    return {"origin": "both" if len(ranks) > 1 else next(iter(ranks), "neither"), "origin_ranks": ranks}


def route_fates(uncapped: list[dict], dropped: list[dict], route_l8: list[frozenset],
                sources: dict[str, list[frozenset]]) -> list[dict]:
    """Measurement (b): each route-L8 axis is kept (its route set at pool rank <= 10), pushed (rank 11-20) or dropped
    (blocked by an earlier kept axis; whether the pool held fewer than 10 axes then)."""
    position = {k["axis"]: i + 1 for i, k in enumerate(uncapped)}
    fates = []
    for rank, axis in enumerate(route_l8, 1):
        entry = {"route_l8_rank": rank, "size": len(axis)}
        if axis in position:
            entry.update(fate="kept" if position[axis] <= CAP else "pushed", pool_rank=position[axis])
        else:
            drop = next(d for d in dropped if d["axis"] == axis and d["origin"] == "route-L8")
            blocker = uncapped[drop["blocked_by"] - 1]["axis"]
            entry.update(fate="dropped", blocked_by_rank=drop["blocked_by"],
                         blocked_by_origin=origin_of(blocker, sources)["origin"],
                         before_pool_held_10=drop["pool_size"] < CAP)
        fates.append(entry)
    return fates


def fate_counts(fates: list[dict]) -> dict:
    count = lambda keep: {f: sum(e["fate"] == f for e in fates if keep(e)) for f in ("kept", "pushed", "dropped")}  # noqa: E731
    return {"all": count(lambda e: True), "small": count(lambda e: e["size"] <= SMALL)}


# ---------- scores ----------

def jaccard_table(model, weights: np.ndarray, axes: list[frozenset]) -> dict[frozenset, np.ndarray]:
    """Each distinct axis's weighted Jaccard with each unit on every draw, (units, draws), via score_views."""
    index = {r: i for i, r in enumerate(model.ids)}
    gaps = score_views.membership([model.failing_slice(u) for u in UNITS], index)
    distinct = list(dict.fromkeys(axes))
    return dict(zip(distinct, score_views.weighted_jaccard(score_views.membership(distinct, index), gaps, weights)))


def unit_scores(table: dict[frozenset, np.ndarray], axes: list[frozenset], k: int) -> dict[str, np.ndarray]:
    """Per unit and draw: top-k best match, and rank-averaged best match over 1..k with a missing rank repeating the
    last value (score_views.run_unit_scores with budget k)."""
    running = np.maximum.accumulate(np.stack([table[a] for a in axes[:k]]), axis=0)
    padded = np.concatenate([running, np.repeat(running[-1:], k - len(running), axis=0)])
    return {"top": padded[-1], "rank_averaged": padded.mean(axis=0)}


def interval(values: np.ndarray) -> list[float]:
    return [float(np.percentile(values[1:], 2.5)), float(np.percentile(values[1:], 97.5))]


def estimate(values: np.ndarray) -> dict:
    """Draw 0 is the point estimate; the interval is over the 2,000 resampled draws."""
    return {"point": float(values[0]), "interval": interval(values)}


def cell(scores: dict, m23: dict, own: dict | None, k: int) -> dict:
    """Measurement (c) for one ablation. A K = 20 rank-averaged score is not compared with any K = 10 score."""
    out = {"k": k}
    for metric in METRICS:
        row = scores[metric].mean(axis=0)
        entry = {**estimate(row), "per_unit": dict(zip(UNITS, scores[metric][:, 0].tolist()))}
        if k == CAP or metric == "top":
            entry["minus_m23_stored"] = estimate(row - m23[metric].mean(axis=0))
            if own is not None:
                entry["minus_own_stored"] = estimate(row - own[metric].mean(axis=0))
        out[metric] = entry
    return out


def best_match(table: dict, axes: list[frozenset], unit: str, sources: dict[str, list[frozenset]]) -> dict:
    """Measurement (a): the best point Jaccard for a unit and every axis reaching it (ties within 1e-12)."""
    u = UNITS.index(unit)
    values = [float(table[a][u, 0]) for a in axes]
    top = max(values)
    return {"jaccard": top, "axes": [{"rank": i + 1, "size": len(a), **origin_of(a, sources)}
                                     for i, (a, v) in enumerate(zip(axes, values)) if v >= top - TIE]}


# ---------- summary over R and the reading rule (tested in test_run.py) ----------

def first_unit(deficits: dict[str, float]) -> tuple[str, list[str]]:
    """U1: the unit with the largest mean deficit; ties within 1e-12 go to the first in UNITS order."""
    top = max(deficits.values())
    tied = [u for u in UNITS if deficits[u] >= top - TIE]
    return tied[0], tied


def read_rule(deficit_interval: list[float], carriers: int, lost: int | None, recovery: dict[str, tuple]) -> dict:
    """recovery maps a name to (recovered fraction at the point, interval of the matching D)."""
    best = max(f for f, _ in recovery.values())
    conditions = {"1_deficit_interval_above_0": deficit_interval[0] > 0,
                  "2_carrier_set_nonempty": carriers > 0,
                  "3_carrier_lost_in_24_of_35": lost is not None and lost >= QUORUM,
                  "4_half_recovered_and_D_above_0": any(f == best and f >= 0.5 and iv[0] > 0
                                                         for f, iv in recovery.values())}
    if all(conditions.values()):
        reading = SUPPORTED
    elif not conditions["1_deficit_interval_above_0"] or best < 0.25:
        reading = NOT_SUPPORTED
    else:
        reading = MIXED
    return {"reading": reading, "conditions": conditions, "max_recovered_fraction": best}


def cause(reading: str, carriers: int, best_origins: list[str], contrast_interval: list[float]) -> str:
    if reading == SUPPORTED:
        return "displacement"
    if not carriers and best_origins and all(o == "source" for o in best_origins) and contrast_interval[0] > 0:
        return "source content"
    return "not identified"


def summarise(rows: dict, scores: dict, table: dict, r_rows: list[str], metric: str) -> dict:
    mean_r = lambda fn: np.mean([fn(r) for r in r_rows], axis=0)  # noqa: E731
    total = lambda r, ablation, m=metric: scores[r][ablation][m].mean(axis=0)  # noqa: E731
    m23 = scores["m23"]["stored"][metric]
    deficit = mean_r(lambda r: total("m23", "stored") - total(r, "stored"))
    recoveries = {"route_first": mean_r(lambda r: total(r, "route_first") - total(r, "stored"))}
    if metric == "top":
        recoveries["uncapped"] = mean_r(lambda r: total(r, "uncapped") - total(r, "stored"))
    unit_deficits = {u: float(mean_r(lambda r: m23[i, 0] - scores[r]["stored"][metric][i, 0]))
                     for i, u in enumerate(UNITS)}
    u1, tied = first_unit(unit_deficits)
    reach = best_match(table, rows["m23"]["lists"]["stored"], u1, rows["m23"]["sources"])
    stored_m23 = rows["m23"]["lists"]["stored"]
    carriers = [stored_m23[a["rank"] - 1] for a in reach["axes"]
                if a["origin"] in ("route-L8", "both") and a["size"] <= SMALL]
    lost = [r for r in r_rows if not any(c in rows[r]["lists"]["stored"] for c in carriers)] if carriers else []
    route_l8 = rows["m23"]["sources"]["route-L8"]
    i = UNITS.index(u1)
    contrast = mean_r(lambda r: scores["m23"]["source_alone"][metric][i] - scores[r]["source_alone"][metric][i])
    fractions = {n: float(d[0] / deficit[0]) for n, d in recoveries.items()}
    rule = read_rule(interval(deficit), len(carriers), len(lost) if carriers else None,
                     {n: (fractions[n], interval(d)) for n, d in recoveries.items()})
    return {"rows_in_R": len(r_rows), "deficit_G": estimate(deficit),
            "recovery_D": {n: estimate(d) for n, d in recoveries.items()}, "recovered_fraction_F": fractions,
            "unit_deficits": unit_deficits, "U1": u1, "U1_tied": tied, "m23_best_for_U1": reach,
            "carrier_set_C": [{"route_l8_rank": route_l8.index(c) + 1 if c in route_l8 else None, "size": len(c),
                               "routes": sorted(c)} for c in carriers],
            "carrier_loss": {"count": len(lost) if carriers else None, "rows": lost,
                             "fates": {r: [f for f in rows[r]["fates"] if route_l8[f["route_l8_rank"] - 1] in carriers]
                                       for r in lost}},
            "source_contrast_U1": estimate(contrast), **rule,
            "cause": cause(rule["reading"], len(carriers), [a["origin"] for a in reach["axes"]], interval(contrast))}


# ---------- the gate ----------

def raw_axes(path: Path) -> list[frozenset]:
    return [frozenset(map(str, a["rollouts"])) for a in json.loads(path.read_text())["axes"]]


def read_source(path: Path) -> list[frozenset]:
    return [frozenset(a) for a in sprint_score.read_method(str(path))[1]]


def row_specs() -> dict[str, dict]:
    specs = {"m23": {"family": "h21b", "source": H21B / "axes/m15-source.json", "pooled": H21B / "axes/m23.json",
                     "report": H21B / "report-m23.json", "rankavg": None}}
    for family, names in FAMILIES.items():
        folder = REPO / "results/h21" / family
        for name in names:
            specs[name] = {"family": family, "source": folder / f"axes/{name}-source.json",
                           "pooled": folder / f"axes/{name}.json", "report": folder / f"report-{name}.json",
                           "rankavg": folder / f"rankavg-{name}-vs-m23.json"}
    return specs


def stored_order(spec: dict) -> str:
    recorded = json.loads(spec["pooled"].read_text())["sources"]
    source_first = [spec["source"].relative_to(REPO).as_posix(), f"results/h21/{spec['family']}/axes/route-L8.json"]
    if recorded == source_first:
        return "source_first"
    if recorded == source_first[::-1]:
        return "route_first"
    raise ValueError(f"{spec['pooled']}: unexpected sources {recorded}")


def build_row(spec: dict, route_l8: list[frozenset]) -> dict:
    source = read_source(spec["source"])
    order = stored_order(spec)
    first = [("source", source), ("route-L8", route_l8)]
    stored_order_sources = first if order == "source_first" else first[::-1]
    uncapped, dropped = pool(stored_order_sources, cap=None)
    sources = {"source": source, "route-L8": route_l8}
    return {"order": order, "sources": sources, "uncapped": uncapped,
            "fates": route_fates(uncapped, dropped, route_l8, sources),
            "lists": {"stored": read_source(spec["pooled"]), "source_alone": source,
                      "source_first": [k["axis"] for k in pool(first)[0]],
                      "route_first": [k["axis"] for k in pool(first[::-1])[0]],
                      "uncapped": [k["axis"] for k in uncapped]}}


def gate_pooling(specs: dict, rows: dict) -> list[str]:
    """Parts 1 and 2: re-pooling in stored order gives the stored file; pool_axes.py gives run.py's reversed pool."""
    failures = []
    env = {**os.environ, "PYTHONPATH": str(REPO / "src")}
    with tempfile.TemporaryDirectory() as tmp:
        for name, spec in specs.items():
            order = rows[name]["order"]
            if raw_axes(spec["pooled"]) != rows[name]["lists"][order]:
                failures.append(f"gate 1: {name} re-pooled in stored order differs from {spec['pooled']}")
            reversed_order = "route_first" if order == "source_first" else "source_first"
            paths = [spec["source"], ROUTE_L8] if reversed_order == "source_first" else [ROUTE_L8, spec["source"]]
            out = Path(tmp) / f"{name}.json"
            subprocess.run([sys.executable, str(EXPERIMENTS / "pool_axes.py"), "--name", f"{name}-{reversed_order}",
                            "--source", str(paths[0]), "--source", str(paths[1]), "--output", str(out)],
                           check=True, capture_output=True, env=env, cwd=REPO)
            if raw_axes(out) != rows[name]["lists"][reversed_order]:
                failures.append(f"gate 2: pool_axes.py {name} {reversed_order} differs from run.py")
    route_first = {n for n, r in rows.items() if r["order"] == "route_first"}
    if route_first != ROUTE_FIRST_ROWS:
        failures.append(f"gate 1: route-first rows {sorted(route_first)}, protocol says j40 and j41")
    return failures


def gate_scores(specs: dict, scores: dict) -> tuple[list[str], float]:
    """Part 3: `stored` reproduces every recorded top-10 and rank-averaged number within 1e-9."""
    failures, worst = [], [0.0]

    def same(label: str, mine: float, recorded: float) -> None:
        worst[0] = max(worst[0], abs(mine - recorded))
        if abs(mine - recorded) > TOL:
            failures.append(f"gate 3: {label} {mine!r} vs recorded {recorded!r}")

    def point(name: str, metric: str) -> tuple[float, dict]:
        s = scores[name]["stored"][metric]
        return float(s.mean(axis=0)[0]), dict(zip(UNITS, s[:, 0].tolist()))

    for name, spec in specs.items():
        report = json.loads(spec["report"].read_text())["rows"]
        method = [r for r in report.values() if r["role"] == "method"]
        for label, recorded, who in ((name, method[0], name), (f"{name} file m23", report.get("m23"), "m23")):
            if recorded is None:
                continue
            mean, per_unit = point(who, "top")
            same(f"{label} top-10", mean, recorded["mean_best"])
            for u in UNITS:
                same(f"{label} top-10 {u}", per_unit[u], recorded["per_gap"][u])
        if spec["rankavg"] is None:
            continue
        named = json.loads(spec["rankavg"].read_text())["unit_sets"]["named"]["rows"]
        for who in (name, "m23"):
            same(f"{name} rankavg {who} top-10", point(who, "top")[0], named[who]["top10"])
            mean, per_unit = point(who, "rank_averaged")
            same(f"{name} rankavg {who} rank-averaged", mean, named[who]["rank_averaged"])
            for u in UNITS:
                same(f"{name} rankavg {who} rank-averaged {u}", per_unit[u], named[who]["per_unit"][f"h21b:{u}"])
        delta = estimate(scores[name]["stored"]["rank_averaged"].mean(axis=0)
                         - scores["m23"]["stored"]["rank_averaged"].mean(axis=0))
        recorded = named[name]["minus_m23"]
        same(f"{name} rank-averaged minus m23", delta["point"], recorded["delta"])
        for end in (0, 1):
            same(f"{name} rank-averaged minus m23 interval[{end}]", delta["interval"][end], recorded["interval"][end])
    return failures, worst[0]


def gate_inputs() -> tuple[list[str], list[str]]:
    """Part 4: stripped pairs equal the manifest the sprint reports used; every route-L8 copy is byte-identical."""
    fixed = {str(e["id"]): e["pair"] for e in json.loads(PAIR_FIXED.read_text())}
    manifest = json.loads((H21B / "manifest.json").read_text())
    failures = [f"gate 4: {e['id']} pair {score_views.pair_key(e)} vs {fixed.get(str(e['id']))}"
                for e in manifest if fixed.get(str(e["id"])) != score_views.pair_key(e)]
    if len(fixed) != len(manifest):
        failures.append(f"gate 4: {len(fixed)} routes in {PAIR_FIXED.name}, {len(manifest)} in the manifest")
    copies = {f: REPO / f"results/h21/{f}/axes/route-L8.json" for f in FAMILIES}
    failures += [f"gate 4: {p} differs from {ROUTE_L8}" for p in copies.values()
                 if p.is_file() and p.read_bytes() != ROUTE_L8.read_bytes()]
    return failures, sorted(f for f, p in copies.items() if not p.is_file())


# ---------- run ----------

def main() -> None:
    specs = row_specs()
    model = score_views.load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    weights = score_views.build_pool({"h21b": model}, DRAWS, SEED).weights["h21b"]
    route_l8 = read_source(ROUTE_L8)
    rows = {name: build_row(spec, route_l8) for name, spec in specs.items()}
    table = jaccard_table(model, weights, route_l8 + [a for r in rows.values() for lst in r["lists"].values()
                                                        for a in lst])
    k_of = lambda ablation: UNCAPPED_K if ablation == "uncapped" else CAP  # noqa: E731
    scores = {name: {a: unit_scores(table, r["lists"][a], k_of(a)) for a in ABLATIONS} for name, r in rows.items()}

    pooling_failures = gate_pooling(specs, rows)
    score_failures, worst = gate_scores(specs, scores)
    input_failures, missing_copies = gate_inputs()
    failures = pooling_failures + score_failures + input_failures
    if failures:
        print("\n".join(failures))
        sys.exit("gate failed: nothing written")

    m23 = scores["m23"]["stored"]
    r_rows = [n for n in specs if n != "m23" and rows[n]["order"] == "source_first"]
    reference = unit_scores(table, route_l8, CAP)
    out_rows = {}
    for name, r in rows.items():
        own = scores[name]["stored"]
        out_rows[name] = {
            "family": specs[name]["family"], "stored_order": r["order"], "in_R": name in r_rows,
            "best_match": {a: {u: best_match(table, r["lists"][a], u, r["sources"]) for u in UNITS}
                           for a in ("stored", "uncapped")},
            "route_l8_fates": r["fates"], "route_l8_fate_counts": fate_counts(r["fates"]),
            "ablations": {a: {"axis_sizes": [len(x) for x in r["lists"][a][:k_of(a)]],
                              **cell(scores[name][a], m23, own, k_of(a))} for a in ABLATIONS}}
    summary = {"top10": summarise(rows, scores, table, r_rows, "top"),
               "rank_averaged": summarise(rows, scores, table, r_rows, "rank_averaged")}
    readings = {m: summary[m]["reading"] for m in summary}
    result = {
        "label": LABEL, "pool": {"routes": len(model.ids), "failing": sum(r["failed"] for r in model.routes),
                                 "pairs_resampled": len({score_views.pair_key(r) for r in model.routes}),
                                 "draws": DRAWS, "seed": SEED},
        "units": {u: len(model.failing_slice(u)) for u in UNITS},
        "gate": {"passed": True, "rows": len(specs), "largest_score_difference": worst, "limit": TOL,
                 "route_l8_copy_missing": missing_copies,
                 "parts": ["stored order re-pools to every stored file", "pool_axes.py matches every reversed pool",
                           "stored reproduces every recorded top-10 and rank-averaged number",
                           "pairs match manifest-pair-fixed.json; route-L8 copies byte-identical"]},
        "R": r_rows,
        "reference_route_l8_alone": {"axis_sizes": [len(a) for a in route_l8], **cell(reference, m23, None, CAP)},
        "m23_uncapped_yardstick": out_rows["m23"]["ablations"]["uncapped"]["top"]["minus_own_stored"],
        "rows": out_rows, "summary": summary, "readings": readings,
        "findings_bullet": readings["top10"] in (SUPPORTED, NOT_SUPPORTED) and readings["rank_averaged"] == readings["top10"],
    }
    OUTPUT.write_text(json.dumps(result, indent=1) + "\n")
    print(f"gate passed: {len(specs)} rows, largest recorded-score difference {worst:.2e}; "
          f"route-L8 copy missing for {missing_copies}")
    for metric, s in summary.items():
        print(f"{metric}: G {s['deficit_G']['point']:+.4f} {s['deficit_G']['interval']}, "
              + ", ".join(f"D_{n} {d['point']:+.4f} {d['interval']} F {s['recovered_fraction_F'][n]:.3f}"
                          for n, d in s["recovery_D"].items())
              + f"; U1 {s['U1']} (tied {s['U1_tied']}); C {len(s['carrier_set_C'])} axes "
              f"{[c['size'] for c in s['carrier_set_C']]}; carrier loss {s['carrier_loss']['count']}; "
              f"source contrast {s['source_contrast_U1']['point']:+.4f} {s['source_contrast_U1']['interval']}; "
              f"{s['reading']} {s['conditions']}; cause {s['cause']}")
    print(f"findings bullet: {result['findings_bullet']}")


if __name__ == "__main__":
    main()
