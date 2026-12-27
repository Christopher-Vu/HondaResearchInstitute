"""Code audit r49: an independent recount of D55 (size-matched relabelling null for H28's rival rows on pool P5).

Written from docs/research/experiments/d55-h28-rival-size-null/protocol.md and H28's committed scorer (read.py, which
loads score_views and chance). D55's run.py and D54's relabel are not imported; neither are D46's or D52's loaders.
Every score goes through score_views.model_row_scores; a separate count from class tallies checks it on every draw.

    OMP_NUM_THREADS=2 PYTHONPATH=src python results/h21/code-audit-20261226-r49/recount.py --seed 49 --draws 10000
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("h28_read", REPO / "docs/research/experiments/h28-fresh-captions/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)
h27 = read.h27
views = vars(sys.modules["score_views"])  # the scorer module read.py loaded

RES = REPO / "results/savio/f2d-h27/res-s27-31all"
AXES = REPO / "results/savio/f2d-h27/axes-s27-31all"
RIVALS = {"B3_behaviour": AXES / "b3_behaviour.json", "B3_infraction": AXES / "b3_infraction.json"}
H28_READ = REPO / "results/h28/read-s27-31.json"
H28_ORDER_FREE = REPO / "results/h28/order-free-s27-31.json"
D49 = REPO / "results/h21/d49-h28-other-rivals/results.json"
D54 = REPO / "results/h21/d54-h28-size-null/results.json"
D55 = REPO / "results/h21/d55-h28-rival-size-null/results.json"
SEEDS = (27, 28, 29, 30, 31)
METRICS = ("rank_averaged", "top10")
QUANTILES = (0.5, 2.5, 5, 25, 50, 75, 95, 97.5, 99.5)
GATE_TOL = 1e-4
BUDGET = 10
OVERLAP_DRAWS = 100


def load_p5():
    full = h27.load_model("h28", RES / "manifest.json", RES / "routes.jsonl", None)
    described = {m["route"] for m in json.loads((REPO / "results/h28/mapping.json").read_text())["mapping"].values()}
    missing = {r["id"] for r in full.routes if r["failed"]} - described
    model = type(full)(full.name, [r for r in full.routes if r["id"] not in missing])
    units = h27.unit_sets(h27.units_rule(model)["admitted"], [])["primary"]
    return model, units, sorted(missing)


class Classes:
    """A row's membership classes over P5's failing routes: pattern = sorted tuple of the group places holding a route."""

    def __init__(self, model, run):
        self.failing = [r["id"] for r in model.routes if r["failed"]]
        seed_of = {r["id"]: r["seed"] for r in model.routes}
        self.positions = [np.array([i for i, rid in enumerate(self.failing) if seed_of[rid] == s]) for s in SEEDS]
        self.n_groups = len(run)
        sets = [set(g) for g in run]
        pattern = [tuple(g for g in range(self.n_groups) if rid in sets[g]) for rid in self.failing]
        self.patterns = sorted(set(pattern))
        code = {p: c for c, p in enumerate(self.patterns)}
        self.labels = np.array([code[p] for p in pattern])
        self.holds = np.zeros((len(self.patterns), self.n_groups), dtype=bool)  # class x group place
        for c, p in enumerate(self.patterns):
            self.holds[c, list(p)] = True
        failing_set = set(self.failing)
        self.outside = [rid for g in run for rid in g if rid not in failing_set]

    def draw(self, rng: np.random.Generator | None) -> np.ndarray:
        new = self.labels.copy()
        if rng is not None:
            for pos in self.positions:
                new[pos] = rng.permutation(self.labels[pos])
        return new

    def membership(self, labels: np.ndarray) -> np.ndarray:
        """(groups, failing) bool."""
        return self.holds[labels].T

    def as_run(self, labels: np.ndarray) -> list[list[str]]:
        ids = np.array(self.failing)
        return [ids[row].tolist() for row in self.membership(labels)]


def scorer_points(model, run, units) -> dict[str, np.ndarray]:
    scores = views["model_row_scores"](model, np.ones((1, len(model.ids))), [run], units)
    return {m: scores[m]["per_run_point"][0] for m in METRICS}


def tally_points(member: np.ndarray, in_unit: np.ndarray) -> dict[str, np.ndarray]:
    """Same scores from counts: Jaccard = shared / (group + unit - shared); the groups are distinct, so no dedup."""
    shared = in_unit.astype(int) @ member.T.astype(int)
    jac = shared / (member.sum(axis=1)[None, :] + in_unit.sum(axis=1)[:, None] - shared)
    running = np.maximum.accumulate(jac[:, :BUDGET], axis=1)
    padded = np.concatenate([running, np.repeat(running[:, -1:], BUDGET - running.shape[1], axis=1)], axis=1)
    return {"rank_averaged": padded.mean(axis=1), "top10": padded[:, -1]}


def overlap_profile(member: np.ndarray, positions: list[np.ndarray]) -> dict:
    """Per seed: each group's count, the count of routes in every intersection of a set of groups, the count held
    by no group, the count per exact pattern (recomputed from the groups), and whether the groups are distinct."""
    n = member.shape[0]
    bits = (member.T.astype(np.int64) << np.arange(n)).sum(axis=1)  # one bitmask per failing route
    subsets = np.arange(1, 1 << n)
    out = {"sizes": [], "intersections": [], "none": [], "patterns": []}
    for pos in positions:
        b = bits[pos]
        out["sizes"].append(member[:, pos].sum(axis=1))
        out["intersections"].append(((b[None, :] & subsets[:, None]) == subsets[:, None]).sum(axis=1))
        out["none"].append(int((b == 0).sum()))
        out["patterns"].append(np.bincount(b, minlength=1 << n))
    rows = [frozenset(np.flatnonzero(r)) for r in member]
    out["distinct"] = len(set(rows)) == n
    return out


def profiles_equal(a: dict, b: dict) -> bool:
    return all(np.array_equal(x, y) for k in ("sizes", "intersections", "patterns") for x, y in zip(a[k], b[k])) \
        and a["none"] == b["none"] and a["distinct"] and b["distinct"]


def negative_control(cl: Classes, stored: dict, rng: np.random.Generator) -> dict:
    """Shuffle each group's members on its own within seed (sizes kept, overlaps not): the overlap check must fail."""
    member = cl.membership(cl.labels)
    sizes_kept = overlaps_kept = 0
    for _ in range(OVERLAP_DRAWS):
        new = member.copy()
        for row in new:
            for pos in cl.positions:
                row[pos] = rng.permutation(row[pos])
        prof = overlap_profile(new, cl.positions)
        sizes_kept += all(np.array_equal(a, b) for a, b in zip(prof["sizes"], stored["sizes"]))
        overlaps_kept += profiles_equal(prof, stored)
    return {"draws": OVERLAP_DRAWS, "sizes_kept": sizes_kept, "overlaps_kept": overlaps_kept}


def place_word(p: float) -> str:
    if p == 0:
        return "above every null draw"
    if p < 0.025:
        return "in the null's top tail"
    return "inside the null" if p <= 0.975 else "below the null"


def answer_word(p: float) -> str:
    return "the row scores above its own group sizes" if p < 0.025 else \
        "the row is not told apart from its own group sizes"


def margin_word(d: float) -> str:
    if abs(d) < 0.01:
        return "about the same margin"
    return "the caption row's margin is the larger" if d >= 0.01 else "the rival's margin is the larger"


def gate(model, units, classes: dict[str, Classes], runs: dict[str, list]) -> dict:
    committed = json.loads(H28_READ.read_text())
    d49 = json.loads(D49.read_text())["q1_shares"]["P5"]["B3_infraction"]
    d54 = json.loads(D54.read_text())
    order_free = json.loads(H28_ORDER_FREE.read_text())
    rows = committed["rows"]
    identity, real = {}, {}
    for name, cl in classes.items():
        rebuilt = cl.as_run(cl.draw(None))
        identity[name] = [frozenset(g) for g in rebuilt] == [frozenset(g) for g in runs[name]]
        real[name] = scorer_points(model, rebuilt, units)
    failing_gaps = h27.real_pool(model, units)["failing_gaps"]
    b1 = {m: h27.method_free_floor(failing_gaps, h27.DRAWS, 0, metric=m)["best_size_mean"] for m in METRICS}
    beh, inf = real["B3_behaviour"], real["B3_infraction"]
    checks = {"B3_behaviour rank_averaged": (beh["rank_averaged"].mean(), rows["B3_behaviour"]["rank_averaged"]),
              "B3_behaviour top10": (beh["top10"].mean(), rows["B3_behaviour"]["top10"])}
    for i, u in enumerate(units):
        checks[f"B3_behaviour {u}"] = (beh["rank_averaged"][i], rows["B3_behaviour"]["per_unit"][f"h28:{u}"])
        checks[f"B3_infraction {u} (D49)"] = (inf["rank_averaged"][i], d49[u]["rival_on_unit"])
    checks["B3_infraction rank_averaged (D49 mean)"] = (inf["rank_averaged"].mean(),
                                                         float(np.mean([d49[u]["rival_on_unit"] for u in units])))
    checks["B3_infraction rank_averaged (H28)"] = (inf["rank_averaged"].mean(), rows["B3_infraction"]["rank_averaged"])
    checks["B3_infraction top10 (H28)"] = (inf["top10"].mean(), rows["B3_infraction"]["top10"])
    for m in METRICS:
        checks[f"D54 caption {m}"] = (d54["readings"][m]["places"]["caption"]["value"], rows["caption"][m])
        checks[f"B1 {m}"] = (b1[m], committed["floor"] if m == "rank_averaged" else order_free["top10"]["floor"])
    diffs = {k: abs(float(a) - float(b)) for k, (a, b) in checks.items()}
    passed = all(identity.values()) and max(diffs.values()) < GATE_TOL and d54["protocol_commit"] == "2e25a8c4" \
        and units == committed["primary_units"]
    return {"passed": bool(passed), "identity_returns_stored_groups": identity, "d54_protocol": d54["protocol_commit"],
            "largest_difference": max(diffs.values()), "values_checked": len(diffs), "by_check": diffs,
            "real": {n: {m: float(v[m].mean()) for m in METRICS} for n, v in real.items()},
            "real_units": {n: v["rank_averaged"].tolist() for n, v in real.items()}, "B1_random": b1,
            "caption": {m: {"real": d54["readings"][m]["places"]["caption"]["value"], "null_median": d54["readings"][m]["null"]["quantiles"]["50"],
                            "margin": d54["readings"][m]["members_part"]} for m in METRICS}}


def structure(classes: Classes, run) -> dict:
    member = classes.membership(classes.labels)
    counts = member.sum(axis=0)
    return {"groups": classes.n_groups, "sizes": [len(g) for g in run], "memberships": int(member.sum()),
            "classes": len(classes.patterns), "routes_in_two_or_more": int((counts >= 2).sum()),
            "routes_in_none": int((counts == 0).sum()), "ids_outside_failing": len(classes.outside),
            "distinct": len({frozenset(g) for g in run}) == len(run),
            "class_sizes": {"-".join(map(str, p)): int((classes.labels == c).sum()) for c, p in enumerate(classes.patterns)}}


def mc_se(null: np.ndarray, rng: np.random.Generator, resamples: int = 1000) -> dict[str, float]:
    picks = rng.integers(0, len(null), size=(resamples, len(null)))
    boot = np.percentile(null[picks], QUANTILES, axis=1)
    return {str(q): float(s) for q, s in zip(QUANTILES, boot.std(axis=1, ddof=1))}


def summarise(null: np.ndarray, real: float, b1: float, caption: dict, se_rng) -> dict:
    n = len(null)
    q = {str(x): float(np.percentile(null, x)) for x in QUANTILES}
    places = {}
    for name, value in (("real", real), ("B1_random", b1)):
        at = int(np.sum(null >= value))
        places[name] = {"value": value, "at_or_above": at, "strictly_above": int(np.sum(null > value)),
                        "share": at / n, "binomial_se": float(np.sqrt(at / n * (1 - at / n) / n)),
                        "word": place_word(at / n)}
    margin = real - q["50"]
    d = caption["margin"] - margin
    return {"mean": float(null.mean()), "sd_ddof0": float(null.std()), "sd_ddof1": float(null.std(ddof=1)),
            "min": float(null.min()), "max": float(null.max()), "quantiles": q, "quantile_mc_se": mc_se(null, se_rng),
            "places": places, "answer": answer_word(places["real"]["share"]), "margin": margin,
            "real_over_median": real / q["50"], "d": d, "d_word": margin_word(d),
            "caption_minus_rival": caption["real"] - real, "null_median_gap": caption["null_median"] - q["50"],
            "identity_error": abs((caption["real"] - real) - (d + caption["null_median"] - q["50"]))}


def against_d55(readings: dict, per_unit: dict, gate_out: dict) -> dict:
    """Recount minus D55's results.json, field by field; z = difference / (sqrt(2) * bootstrap SE) for a new stream."""
    d55 = json.loads(D55.read_text())
    out = {}
    for name in RIVALS:
        for m in METRICS:
            mine, theirs = readings[name][m], d55["readings"][name][m]
            cell = {"real": mine["places"]["real"]["value"] - theirs["real"]["value"],
                    "mean": mine["mean"] - theirs["null"]["mean"], "sd": mine["sd_ddof0"] - theirs["null"]["sd"],
                    "min": mine["min"] - theirs["null"]["min"], "max": mine["max"] - theirs["null"]["max"],
                    "at_or_above_real": mine["places"]["real"]["at_or_above"] - theirs["real"]["at_or_above_count"],
                    "at_or_above_B1": mine["places"]["B1_random"]["at_or_above"] - theirs["B1_random"]["at_or_above_count"],
                    "B1_share_z": (mine["places"]["B1_random"]["share"] - theirs["B1_random"]["share_at_or_above"])
                    / max(1e-12, np.sqrt(2) * mine["places"]["B1_random"]["binomial_se"]),
                    "d": mine["d"] - d55["comparison"][name][m]["difference"],
                    "words_equal": [mine["places"]["real"]["word"] == theirs["real"]["word"],
                                    mine["places"]["B1_random"]["word"] == theirs["B1_random"]["word"],
                                    mine["answer"] == theirs["answer"],
                                    mine["d_word"] == d55["comparison"][name][m]["word"]]}
            cell["quantiles"] = {k: v - theirs["null"]["quantiles"][k] for k, v in mine["quantiles"].items()}
            cell["quantile_z"] = {k: cell["quantiles"][k] / max(1e-12, np.sqrt(2) * mine["quantile_mc_se"][k])
                                  for k in mine["quantiles"]}
            out[f"{name} {m}"] = cell
        out[f"{name} per_unit null_mean"] = {u: per_unit[name][u]["null_mean"] - d55["per_unit"][name][u]["null_mean"]
                                             for u in per_unit[name]}
        out[f"{name} per_unit real"] = {u: per_unit[name][u]["real"] - d55["per_unit"][name][u]["real"]
                                        for u in per_unit[name]}
    out["B1_random"] = {m: gate_out["B1_random"][m] - d55["gate"]["B1_random"][m] for m in METRICS}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=49)
    parser.add_argument("--draws", type=int, default=10000)
    args = parser.parse_args()
    start = time.time()
    model, units, missing = load_p5()
    runs = {}
    for name, path in RIVALS.items():
        (runs[name],) = views["read_axes"](path)
    classes = {name: Classes(model, run) for name, run in runs.items()}
    g = gate(model, units, classes, runs)
    print(f"gate {'passed' if g['passed'] else 'FAILED'}: largest difference {g['largest_difference']:.2e} "
          f"over {g['values_checked']} values")
    if not g["passed"]:
        raise SystemExit(json.dumps(g, indent=1, default=str))

    failing = classes["B3_behaviour"].failing
    in_unit = np.array([[rid in model.failing_slice(u) for rid in failing] for u in units])
    stored = {n: overlap_profile(c.membership(c.labels), c.positions) for n, c in classes.items()}
    rng = np.random.default_rng(args.seed)
    points = {n: {m: np.empty((args.draws, len(units))) for m in METRICS} for n in RIVALS}
    tally_err, overlap = 0.0, {n: {"draws_checked": 0, "kept": 0, "moved": 0, "subsets_per_seed": (1 << c.n_groups) - 1}
                               for n, c in classes.items()}
    for d in range(args.draws):
        for name in RIVALS:  # inside a draw: B3-behaviour, then B3-infraction; seed 27 to 31 inside each
            cl = classes[name]
            labels = cl.draw(rng)
            member = cl.membership(labels)
            run = cl.as_run(labels)
            got = scorer_points(model, run, units)
            check = tally_points(member, in_unit)
            for m in METRICS:
                points[name][m][d] = got[m]
                tally_err = max(tally_err, float(np.abs(got[m] - check[m]).max()))
            if d < OVERLAP_DRAWS:
                o = overlap[name]
                o["draws_checked"] += 1
                o["kept"] += profiles_equal(overlap_profile(member, cl.positions), stored[name])
                o["moved"] += [set(x) for x in run] != [set(x) for x in runs[name]]

    control_rng = np.random.default_rng(args.seed + 2000)
    for name in RIVALS:
        overlap[name]["negative_control"] = negative_control(classes[name], stored[name], control_rng)
    se_rng = np.random.default_rng(args.seed + 1000)
    readings, per_unit = {}, {}
    for name in RIVALS:
        readings[name] = {}
        for m in METRICS:
            null = points[name][m].mean(axis=1)
            readings[name][m] = summarise(null, g["real"][name][m], g["B1_random"][m], g["caption"][m], se_rng)
        real_u = g["real_units"][name]
        unit_null = points[name]["rank_averaged"]
        per_unit[name] = {u: {"real": real_u[i], "null_mean": float(unit_null[:, i].mean()),
                              "real_minus_null_mean": real_u[i] - float(unit_null[:, i].mean()),
                              "null_97.5": float(np.percentile(unit_null[:, i], 97.5)),
                              "at_or_above_real": int(np.sum(unit_null[:, i] >= real_u[i]))}
                          for i, u in enumerate(units)}
    out = {"audit": "code audit r49 of D55", "protocol": "docs/research/experiments/d55-h28-rival-size-null/protocol.md",
           "seed": args.seed, "draws": args.draws, "units": units, "routes": len(model.ids),
           "failing": len(failing), "failing_without_frames": missing,
           "failing_by_seed": [len(p) for p in classes["B3_behaviour"].positions],
           "structure": {n: structure(classes[n], runs[n]) for n in RIVALS}, "gate": g,
           "tally_check_largest_difference": tally_err, "overlap_check": overlap,
           "readings": readings, "per_unit": per_unit, "against_d55": against_d55(readings, per_unit, g),
           "seconds": round(time.time() - start, 1)}
    (HERE / f"recount-seed{args.seed}.json").write_text(
        json.dumps(out, indent=1, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else int(x)) + "\n")
    for name in RIVALS:
        for m in METRICS:
            r = readings[name][m]
            q = r["quantiles"]
            print(f"{name} {m}: null median {q['50']:.4f} [{q['2.5']:.4f}, {q['97.5']:.4f}] max {r['max']:.4f}; "
                  f"real {r['places']['real']['value']:.4f} {r['places']['real']['at_or_above']}/{args.draws} "
                  f"{r['places']['real']['word']}; B1 {r['places']['B1_random']['at_or_above']}; margin {r['margin']:+.4f};"
                  f" d {r['d']:+.4f} {r['d_word']}; gap {r['null_median_gap']:+.4f}")
        print(f"{name} answer: {readings[name]['rank_averaged']['answer']}; overlaps kept "
              f"{overlap[name]['kept']}/{overlap[name]['draws_checked']}, moved {overlap[name]['moved']}; "
              f"control {overlap[name]['negative_control']}")
    print(f"tally check {tally_err:.1e}; seconds {out['seconds']}")


if __name__ == "__main__":
    main()
