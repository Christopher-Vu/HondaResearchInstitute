"""Independent rescore of the views comparison table, written from docs/prereg-views.md and its record after the tag.

Not derived from f2d-unpooled/view_score.py or units_rule.py, which were not read. Rules implemented:

- Scored routes: a manifest entry whose routes.jsonl record carries an outcome (`success`). `--keep` limits a
  model to the listed route ids (the caption row's coverage, e.g. TF++'s reproduced pairs). Audit r33: the test is
  the key's presence, so a record with `"success": null` would count as failing (harness.efficacy skips it); no
  local pool has one.
- Units, per model, on its own scored routes: a Fail2Drive type is admitted when at least 5 of its generalisation
  (slice) routes fail and their failure rate is at least 1.5x that of its base twins, tested in integers as
  2 * fail_slice * n_twin >= 3 * fail_twin * n_slice. Types sitting exactly on either edge are listed.
  Unit sets: all = rule units plus the model's named gaps; primary = all minus Wall; named = the named gaps.
- Metric: for each unit, the best Jaccard between its failing slice routes and any of a method's first k distinct
  axes, averaged over k = 1..10 (rank-averaged best match); top-10 best match is the k = 10 term. A row's score is
  the fixed mean over units (over all models' units when pooled). jaccard(empty, empty) = 0.
- Caption rows (several grouping runs): per model and per draw, the median over that model's own runs of the run's
  mean over the model's units; pooled, the unit-weighted mean of those medians (reaudit N1).
- Intervals: 2,000 bootstrap draws resampling Fail2Drive pairs (the manifest pair with any -sNN suffix stripped),
  jointly across models; a drawn pair brings all its routes with weight = times drawn. Row minus rival, 95%
  percentile interval. Axes and units stay as on the full pool in every draw (no refit, no re-admission); a unit
  none of whose failing slice routes is drawn scores 0 for every row in that draw (audit r33).

    python score_views.py --model simlingo MANIFEST ROUTES --named simlingo=F2D_PedestriansOnRoad,F2D_FullyBlocked \\
        --row B3_infraction simlingo=axes.json --rival B3_behaviour --output score.json
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

AXIS_BUDGET = 10
DRAWS = 2000
MIN_FAILING = 5
CEILING_CONTROL = "F2D_Wall"
SEED_SUFFIX = re.compile(r"-s\d+$")


def jaccard(a: frozenset, b: frozenset) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def rank_averaged_best_match(axes: list[frozenset], gap: frozenset, budget: int = AXIS_BUDGET) -> float:
    """Unweighted form, for checking by hand: mean over k = 1..budget of the best Jaccard among the first k axes."""
    best, total = 0.0, 0.0
    for k in range(budget):
        if k < len(axes):
            best = max(best, jaccard(axes[k], gap))
        total += best
    return total / budget


def first_distinct(axes: list[frozenset], budget: int = AXIS_BUDGET) -> list[frozenset]:
    kept: list[frozenset] = []
    for axis in axes:
        if axis not in kept:
            kept.append(axis)
        if len(kept) == budget:
            break
    return kept


def pair_key(entry: dict) -> str:
    return SEED_SUFFIX.sub("", entry["pair"])


@dataclass
class Model:
    name: str
    routes: list[dict]
    named: list[str] = field(default_factory=list)

    @property
    def ids(self) -> list[str]:
        return [r["id"] for r in self.routes]

    def failing_slice(self, gap: str) -> frozenset:
        return frozenset(r["id"] for r in self.routes
                         if r["failed"] and r["role"] == "pilot_slice" and gap in r["practice_gaps"])


def load_model(name: str, manifest: Path, routes: Path, keep_list: Path | None) -> Model:
    outcomes = {}
    for line in routes.read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcomes[record["id"]] = not record["success"]
    keep = set(keep_list.read_text().split()) if keep_list else None
    scored = [{**entry, "failed": outcomes[entry["id"]]} for entry in json.loads(manifest.read_text())
              if entry["id"] in outcomes and (keep is None or entry["id"] in keep)]
    return Model(name, scored)


def type_counts(model: Model) -> dict[str, list[int]]:
    """gap -> [failing slice, slice, failing twin, twin]."""
    counts: dict[str, list[int]] = {}
    for route in model.routes:
        is_slice = route["role"] == "pilot_slice"
        for gap in route["practice_gaps"] if is_slice else route["neighbourhood_of"]:
            cell = counts.setdefault(gap, [0, 0, 0, 0])
            offset = 0 if is_slice else 2
            cell[offset] += route["failed"]
            cell[offset + 1] += 1
    return counts


def admits(fail_slice: int, n_slice: int, fail_twin: int, n_twin: int) -> bool:
    if fail_slice < MIN_FAILING or n_twin == 0:
        return False
    return 2 * fail_slice * n_twin >= 3 * fail_twin * n_slice


def units_rule(model: Model) -> dict:
    counts = type_counts(model)
    admitted = sorted(g for g, c in counts.items() if admits(*c))
    ratio_edge = sorted(g for g, (fs, ns, ft, nt) in counts.items()
                        if fs >= MIN_FAILING and 2 * fs * nt == 3 * ft * ns)
    count_edge = sorted(g for g, (fs, *_rest) in counts.items() if fs == MIN_FAILING)
    return {"admitted": admitted, "ratio_edge": ratio_edge, "count_edge": count_edge,
            "counts": {g: dict(zip(("fail_slice", "slice", "fail_twin", "twin"), c)) for g, c in sorted(counts.items())}}


def unit_sets(rule: list[str], named: list[str]) -> dict[str, list[str]]:
    everything = sorted(set(rule) | set(named))
    return {"primary": [g for g in everything if g != CEILING_CONTROL], "all_rule": everything,
            "named": sorted(named)}


def read_axes(path: Path) -> list[list[list[str]]]:
    """A list of runs, each a list of axes (route-id lists). Non-caption rows have one run."""
    data = json.loads(path.read_text())
    data = data.get("directive", data)  # emit_directives.py wraps a Directive
    if "axes" in data:
        return [[axis_members(a) for a in data["axes"]]]
    (runs,) = data.values()
    return [run["axes"] for run in runs]


def axis_members(axis: dict) -> list[str]:
    if "rollouts" in axis:
        return axis["rollouts"]
    return [e["episode_id"] for e in axis["supporting_episodes"]]


def membership(sets: list[frozenset], index: dict[str, int]) -> np.ndarray:
    matrix = np.zeros((len(sets), len(index)), dtype=bool)
    for row, members in enumerate(sets):
        matrix[row, [index[r] for r in members if r in index]] = True
    return matrix


def weighted_jaccard(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """(axes, gaps, draws) Jaccard, each route counted with its draw weight; empty union gives 0."""
    axes, gaps = axes.astype(float), gaps.astype(float)
    inter = np.einsum("ar,gr,dr->agd", axes, gaps, weights, optimize=True)
    union = (axes @ weights.T)[:, None, :] + (gaps @ weights.T)[None] - inter
    return np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)


def run_unit_scores(axes: np.ndarray, gaps: np.ndarray, weights: np.ndarray) -> dict[str, np.ndarray]:
    """Per unit and draw: rank-averaged and top-10 best match. Shapes (gaps, draws)."""
    n_draws = weights.shape[0]
    if len(axes) == 0:
        zero = np.zeros((len(gaps), n_draws))
        return {"rank_averaged": zero, "top10": zero}
    running = np.maximum.accumulate(weighted_jaccard(axes, gaps, weights), axis=0)
    padded = np.concatenate([running, np.repeat(running[-1:], AXIS_BUDGET - len(axes), axis=0)])
    return {"rank_averaged": padded.mean(axis=0), "top10": padded[-1]}


@dataclass
class Pool:
    models: dict[str, Model]
    weights: dict[str, np.ndarray]
    n_pairs: int


def build_pool(models: dict[str, Model], draws: int, seed: int) -> Pool:
    pairs = sorted({pair_key(r) for m in models.values() for r in m.routes})
    position = {p: i for i, p in enumerate(pairs)}
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, len(pairs), size=(draws, len(pairs)))
    counts = np.stack([np.bincount(row, minlength=len(pairs)) for row in picks]).astype(float)
    counts = np.vstack([np.ones(len(pairs)), counts])
    weights = {name: counts[:, [position[pair_key(r)] for r in m.routes]] for name, m in models.items()}
    return Pool(models, weights, len(pairs))


def model_row_scores(model: Model, weights: np.ndarray, runs: list[list[list[str]]], gaps: list[str]) -> dict:
    """Per draw: the model's score (median over runs of the mean over units), per-unit medians, and the point
    estimate of every run on every unit (runs, units)."""
    index = {r: i for i, r in enumerate(model.ids)}
    gap_matrix = membership([model.failing_slice(g) for g in gaps], index)
    out = {}
    for metric in ("rank_averaged", "top10"):
        per_run = []
        for run in runs:
            distinct = first_distinct([frozenset(r for r in axis if r in index) for axis in run])
            per_run.append(run_unit_scores(membership(distinct, index), gap_matrix, weights)[metric])
        stacked = np.stack(per_run)
        out[metric] = {"score": np.median(stacked.mean(axis=1), axis=0),
                       "per_unit": dict(zip(gaps, np.median(stacked, axis=0)[:, 0].tolist())),
                       "per_run_point": stacked[:, :, 0]}
    return out


def table_run(per_run_point: dict[str, np.ndarray]) -> dict[str, int]:
    """The run whose per-unit numbers the comparison table prints (view_score.py): the lower middle by the mean
    over units, chosen once over all models when they have the same number of runs, else per model."""
    def lower_middle(unit_sums: np.ndarray) -> int:
        return int(np.argsort(unit_sums, kind="stable")[(len(unit_sums) - 1) // 2])

    sums = {m: point.sum(axis=1) for m, point in per_run_point.items()}
    if len({len(s) for s in sums.values()}) == 1:
        return dict.fromkeys(sums, lower_middle(sum(sums.values())))
    return {m: lower_middle(s) for m, s in sums.items()}


def pooled_row(pool: Pool, row_paths: dict[str, Path], units: dict[str, list[str]]) -> dict:
    """Unit-weighted mean over models of each model's per-draw score."""
    missing = [m for m, u in units.items() if u and m not in row_paths]
    if missing:
        raise ValueError(f"row has no axes for {missing}, which have units")
    total = sum(len(units[m]) for m in row_paths)
    n_draws = next(iter(pool.weights.values())).shape[0]
    result = {"rank_averaged": np.zeros(n_draws), "top10": np.zeros(n_draws), "per_unit": {}, "per_unit_table_run": {}}
    per_run_point = {}
    for name, path in row_paths.items():
        if not units[name]:
            continue
        scores = model_row_scores(pool.models[name], pool.weights[name], read_axes(path), units[name])
        for metric in ("rank_averaged", "top10"):
            result[metric] = result[metric] + scores[metric]["score"] * len(units[name]) / total
        result["per_unit"].update({f"{name}:{g}": v for g, v in scores["rank_averaged"]["per_unit"].items()})
        per_run_point[name] = scores["rank_averaged"]["per_run_point"]
    for name, run in table_run(per_run_point).items():
        result["per_unit_table_run"].update(
            {f"{name}:{g}": float(v) for g, v in zip(units[name], per_run_point[name][run])})
    return result


def contrast(row: np.ndarray, rival: np.ndarray) -> dict:
    delta = row - rival
    return {"delta": float(delta[0]), "interval": [float(np.percentile(delta[1:], 2.5)),
                                                    float(np.percentile(delta[1:], 97.5))]}


def score_unit_set(pool: Pool, rows: dict[str, dict[str, Path]], units: dict[str, list[str]], rival: str | None):
    scored = {name: pooled_row(pool, paths, units) for name, paths in rows.items()}
    table = {}
    for name, s in scored.items():
        cell = {"rank_averaged": float(s["rank_averaged"][0]), "top10": float(s["top10"][0]),
                "per_unit": s["per_unit"], "per_unit_table_run": s["per_unit_table_run"]}
        if rival in scored and name != rival:
            cell["minus_" + rival] = contrast(s["rank_averaged"], scored[rival]["rank_averaged"])
        table[name] = cell
    return {"units": units, "n_units": sum(len(u) for u in units.values()), "rows": table}


def parse_mapping(specs: list[str]) -> dict[str, Path]:
    return {model: Path(path) for model, path in (s.split("=", 1) for s in specs)}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", nargs=3, action="append", required=True, metavar=("NAME", "MANIFEST", "ROUTES"))
    parser.add_argument("--keep", action="append", default=[], metavar="MODEL=ROUTE_IDS.txt",
                        help="score only the listed routes of that model")
    parser.add_argument("--named", action="append", default=[], metavar="MODEL=GAP,GAP")
    parser.add_argument("--row", nargs="+", action="append", default=[], metavar="NAME MODEL=AXES.json")
    parser.add_argument("--rival", default="B3_behaviour")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path)
    return parser.parse_args(argv)


def score(args) -> dict:
    keep = parse_mapping(args.keep)
    models = {n: load_model(n, Path(m), Path(r), keep.get(n)) for n, m, r in args.model}
    rules = {n: units_rule(m) for n, m in models.items()}
    named_spec = dict(s.split("=", 1) for s in args.named)
    sets = {n: unit_sets(rules[n]["admitted"], [g for g in named_spec.get(n, "").split(",") if g]) for n in models}
    pool = build_pool(models, args.draws, args.seed)
    rows = {spec[0]: parse_mapping(spec[1:]) for spec in args.row}
    report = {
        "coverage": {n: {"routes": len(m.routes), "failing": sum(r["failed"] for r in m.routes)}
                     for n, m in models.items()},
        "pairs_resampled": pool.n_pairs, "draws": args.draws, "seed": args.seed,
        "units_rule": rules,
        "unit_sets": {}}
    for set_name in ("primary", "all_rule", "named"):
        units = {n: sets[n][set_name] for n in models}
        report["unit_sets"][set_name] = score_unit_set(pool, rows, units, args.rival)
    return report


def main(argv=None) -> None:
    args = parse_args(argv)
    text = json.dumps(score(args), indent=1)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
