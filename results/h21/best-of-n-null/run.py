"""Best-of-N null for the H21b method search (protocol.md, committed first as 27c8cc5). Post hoc, descriptive.

Null A relabels m15's cut schedule at random; null B runs Ward on random projections of m15's space. Each draw is
pooled source first with whole-route L8, as the j rows are, and scored with j123's rank-averaged units.

    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/best-of-n-null/run.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from itertools import zip_longest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "results/h21/rescore-final"))
from score_views import build_pool, first_distinct, load_model, membership, pair_key, pooled_row, read_axes  # noqa: E402

from harness.scoring import jaccard  # noqa: E402


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DEV = REPO / "docs/research/experiments/f2d-dev-simlingo"
cache_methods = _load("cache_methods", DEV / "cache_methods.py")
sprint_score = _load("sprint_score", DEV / "sprint_score.py")

H21B = REPO / "results/h21/h21b"
CACHE_W50 = REPO / "results/savio/f2d-h21b/pool/cache-w50.npz"
VARIANTS = DEV / "VARIANTS.md"
UNITS = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
BUDGET, POOL_OVERLAP = 10, 0.8
NS = (1, 5, 53, 300)
QUANTILES = (0.5, 0.9, 0.95)
SINGLE_DRAWS, RESAMPLES, MC_RESAMPLES, PAIR_DRAWS = 20_000, 100_000, 1_000, 2_000
PROJECTION_DIMS = (2, 4, 8, 16, 32)
NULL_IDS = {"A": 1, "B": 2}
CHUNK = 100
FIXED_ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
RECORDED_RANK_AVERAGED = {"m23": 0.2884, "m40": 0.1992, "j09": 0.1871, "B3_behaviour": 0.1157, "B3_infraction": 0.2523}
FAMILY_HEADER = re.compile(r"^### Exploratory, H21b pool, laptop j(\d+)\+ \((\d{4}-\d\d-\d\d)\)(.*)$")
ROWS_WRITTEN = "rows written before any score"
VARIANT_ROW = re.compile(r"^\| (j\d+) \|")
PRINTED_TOP10 = re.compile(r"\| ([0-9.]+) \([0-9.]+ / [0-9.]+ / [0-9.]+\)")
PRINTED_RANK_AVERAGED = re.compile(r"rank-averaged ([0-9.]+)")
TOL, RECORDED_TOL, PRINTED_TOL = 1e-9, 5e-5, 5e-4


def log(*parts) -> None:
    print(*parts, flush=True)


def axis_sets(path: Path) -> list[set[str]]:
    return [set(map(str, axis["rollouts"])) for axis in json.loads(path.read_text())["axes"]]


def pool_source_first(source: list[set[str]], second: list[set[str]]) -> list[set[str]]:
    """pool_axes.py's round-robin on sprint_score's distinct top 10 of each source, the source first."""
    kept: list[set[str]] = []
    for layer in zip_longest(sprint_score.distinct(source), sprint_score.distinct(second)):
        for axis in layer:
            if axis and len(kept) < BUDGET and all(jaccard(axis, k) < POOL_OVERLAP for k in kept):
                kept.append(axis)
    return kept


def relabel(axes: list[set[str]], failing_ids: list[str], permutation: np.ndarray) -> list[set[str]]:
    mapping = {old: failing_ids[new] for old, new in zip(failing_ids, permutation)}
    return [{mapping[r] for r in axis} for axis in axes]


class Space:
    """m15's points (cache_methods m03, layer 8, window summary), the failing mask and route ids in cache order."""

    def __init__(self, cache_path: Path):
        with np.load(cache_path) as cache:
            self.ids = cache["route_id"].tolist()
            meta = [json.loads(m) for m in cache["meta"]]
            self.failing = np.array([not m["success"] for m in meta])
            x = cache_methods.activations(cache, "driving_queries", [8], "window")
        self.points = cache_methods.standardise(cache_methods.embed("m03", x, self.failing, 32, 16, 0))

    def ward_axes(self, points: np.ndarray) -> list[set[str]]:
        axes = cache_methods.axes_from(points, self.failing, self.ids, "null-B")[:BUDGET]
        return [set(a["rollouts"]) for a in axes]


class Nulls:
    def __init__(self, m15_source: list[set[str]], route_l8: list[set[str]], failing_ids: list[str], space: Space | None):
        self.m15_source, self.route_l8 = m15_source, route_l8
        self.failing_ids, self.space = failing_ids, space

    def draw_a(self, d: int) -> list[set[str]]:
        permutation = np.random.default_rng([NULL_IDS["A"], d]).permutation(len(self.failing_ids))
        return pool_source_first(relabel(self.m15_source, self.failing_ids, permutation), self.route_l8)

    def projection(self, d: int) -> tuple[int, np.ndarray]:
        rng = np.random.default_rng([NULL_IDS["B"], d])
        k = int(rng.choice(PROJECTION_DIMS))
        return k, rng.standard_normal((self.space.points.shape[1], k))

    def draw_b(self, d: int) -> list[set[str]]:
        _, matrix = self.projection(d)
        return pool_source_first(self.space.ward_axes(self.space.points @ matrix), self.route_l8)


class PairScorer:
    """score_views' weighted rank-averaged and top-10 best match, vectorised over many axis sets at once.

    Route weights are pair counts, so every Jaccard term is a sum over the 100 pairs."""

    def __init__(self, model, units: list[str], route_weights: np.ndarray):
        self.index = {r: i for i, r in enumerate(model.ids)}
        pairs = sorted({pair_key(r) for r in model.routes})
        position = {p: i for i, p in enumerate(pairs)}
        self.onehot = np.zeros((len(model.ids), len(pairs)))
        self.onehot[np.arange(len(model.ids)), [position[pair_key(r)] for r in model.routes]] = 1.0
        first_route = self.onehot.argmax(axis=0)
        self.counts = route_weights[:, first_route]
        assert np.array_equal(self.counts @ self.onehot.T, route_weights), "route weights are not pair counts"
        self.gaps = membership([model.failing_slice(g) for g in units], self.index)
        self.gap_sizes = (self.gaps.astype(float) @ self.onehot) @ self.counts.T

    def matrix(self, axes: list[set[str]]) -> np.ndarray:
        distinct = first_distinct([frozenset(r for r in axis if r in self.index) for axis in axes])
        padded = np.zeros((BUDGET, len(self.index)), dtype=bool)
        padded[:len(distinct)] = membership(distinct, self.index)
        return padded

    def score(self, matrices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """matrices (sets, 10, routes) -> rank-averaged and top-10, each (sets, draws)."""
        n, n_gaps = len(matrices), len(self.gaps)
        sizes = (matrices.reshape(n * BUDGET, -1).astype(float) @ self.onehot) @ self.counts.T
        both = (matrices[:, :, None, :] & self.gaps[None, None]).reshape(n * BUDGET * n_gaps, -1).astype(float)
        inter = ((both @ self.onehot) @ self.counts.T).reshape(n, BUDGET, n_gaps, -1)
        union = sizes.reshape(n, BUDGET, 1, -1) + self.gap_sizes[None, None] - inter
        running = np.maximum.accumulate(np.divide(inter, union, out=np.zeros_like(inter), where=union > 0), axis=1)
        return running.mean(axis=1).mean(axis=1), running[:, -1].mean(axis=1)

    def score_axes(self, axes_list: list[list[set[str]]]) -> tuple[np.ndarray, np.ndarray]:
        return self.score(np.stack([self.matrix(a) for a in axes_list]))


def closed_form_tail(single: np.ndarray, score: float, n: int) -> float:
    return float(1.0 - (1.0 - np.mean(single >= score)) ** n)


def closed_form_quantile(single: np.ndarray, q: float, n: int, axis: int | None = None):
    return np.quantile(single, q ** (1.0 / n), method="inverted_cdf", axis=axis)


def resampled_maxima(single: np.ndarray, n: int, resamples: int, seed: list[int], chunk: int = 10_000) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.concatenate([single[rng.integers(0, len(single), size=(min(chunk, resamples - s), n))].max(axis=1)
                           for s in range(0, resamples, chunk)])


def monte_carlo_intervals(single: np.ndarray, seed: list[int]) -> dict:
    rng = np.random.default_rng(seed)
    levels = [(n, q) for n in NS for q in QUANTILES]
    single_levels = np.array([q ** (1.0 / n) for n, q in levels])
    values = np.array([np.quantile(single[rng.integers(0, len(single), len(single))], single_levels,
                                   method="inverted_cdf") for _ in range(MC_RESAMPLES)])
    low, high = np.percentile(values, [2.5, 97.5], axis=0)
    return {(n, q): [float(lo), float(hi)] for (n, q), lo, hi in zip(levels, low, high)}


def best_of_n(single: np.ndarray, null_id: int, rows: dict[str, float]) -> dict:
    """Resampled best-of-N quantiles and row tail shares, with the closed form beside them."""
    out = {}
    for n in NS:
        maxima = resampled_maxima(single, n, RESAMPLES, [3, null_id, n])
        out[n] = {"quantiles": {q: float(np.quantile(maxima, q, method="inverted_cdf")) for q in QUANTILES},
                  "quantiles_closed_form": {q: float(closed_form_quantile(single, q, n)) for q in QUANTILES},
                  "mean": float(maxima.mean()),
                  "tail": {row: float(np.mean(maxima >= s)) for row, s in rows.items()},
                  "tail_closed_form": {row: closed_form_tail(single, s, n) for row, s in rows.items()}}
    return out


def reading(score: float, nulls: dict[str, dict], n: int) -> str:
    """The locked rule: unusual above hi(q95) under both nulls, ordinary below lo(q50) under either."""
    if any(score < v["mc"][(n, 0.5)][0] for v in nulls.values()):
        return "ordinary"
    if all(score > v["mc"][(n, 0.95)][1] for v in nulls.values()):
        return "unusual"
    return "inconclusive"


def pair_bootstrap(null_boot: np.ndarray, row_boot: dict[str, np.ndarray]) -> dict:
    """Per bootstrap draw, the closed-form best-of-N median and 95th percentile; each row minus them."""
    levels = np.array([q ** (1.0 / n) for n in NS for q in (0.5, 0.95)])
    per_level = np.quantile(null_boot, levels, method="inverted_cdf", axis=0).reshape(len(NS), 2, -1)
    out = {}
    for n, (q50, q95) in zip(NS, per_level):
        cell = {}
        for row, values in row_boot.items():
            cell[row] = {name: {"interval": np.percentile(values - q, [2.5, 97.5]).tolist(),
                                "share_above": float(np.mean(values > q))}
                         for name, q in (("minus_q50", q50), ("minus_q95", q95))}
        out[n] = cell
    return out


def score_cell(line: str) -> str | None:
    """The table cell that starts with the printed top-10 score, up to the next unescaped pipe."""
    top = PRINTED_TOP10.search(line)
    if not top:
        return None
    end = re.search(r"(?<!\\)\|", line[top.end():])
    return line[top.start():top.end() + (end.start() if end else len(line))]


def family_bests(text: str) -> list[dict]:
    """The best printed rank-averaged row of each 'laptop jNN+' section from j40 on (ties to the lower id)."""
    families, current = [], None
    for number, line in enumerate(text.splitlines(), 1):
        header = FAMILY_HEADER.match(line)
        if line.startswith("### "):
            current = None
            if header and int(header.group(1)) >= 40:
                title = header.group(3).replace(ROWS_WRITTEN, "").strip(", ")
                current = {"family": f"j{header.group(1)}+", "title": title, "line": number, "rows": []}
                families.append(current)
            continue
        row, cell = VARIANT_ROW.match(line), score_cell(line)
        ra = PRINTED_RANK_AVERAGED.search(cell) if cell else None
        if current and row and ra:
            current["rows"].append({"id": row.group(1), "line": number, "rank_averaged": float(ra.group(1)),
                                    "top10": float(PRINTED_TOP10.search(cell).group(1))})
    return [{**{k: f[k] for k in ("family", "title", "line")}, "tried": [r["id"] for r in f["rows"]],
             "best": max(f["rows"], key=lambda r: (r["rank_averaged"], -int(r["id"][1:])))} for f in families]


def axes_path(row_id: str) -> Path:
    (path,) = sorted(REPO.glob(f"results/h21/j*/axes/{row_id}.json"))
    return path


def gate_pooling(nulls: Nulls) -> None:
    identity = pool_source_first(nulls.m15_source, nulls.route_l8)
    assert identity == axis_sets(H21B / "axes/m23.json"), "G1: identity relabelling does not give m23"
    log("G1 pass: identity relabelling of m15-source pooled with route-L8 gives m23.json exactly")


def gate_ward(space: Space, m15_source: list[set[str]]) -> None:
    assert space.ward_axes(space.points) == m15_source, "G2: Ward on m15's points does not give m15-source"
    log("G2 pass: Ward on m15's unprojected points gives m15-source.json exactly")


def gate_scorer(scorer: PairScorer, pool, paths: dict[str, Path]) -> dict[str, np.ndarray]:
    """G3: the vectorised scorer equals score_views.pooled_row on every draw; returns each row's per-draw scores."""
    boot = {}
    for row, path in paths.items():
        reference = pooled_row(pool, {"h21b": path}, {"h21b": UNITS})
        (run,) = read_axes(path)
        ra, top = scorer.score_axes([[set(a) for a in run]])
        assert np.max(np.abs(ra[0] - reference["rank_averaged"])) < TOL, f"G3: {row} rank-averaged"
        assert np.max(np.abs(top[0] - reference["top10"])) < TOL, f"G3: {row} top-10"
        boot[row] = (ra[0], top[0])
    for row, recorded in RECORDED_RANK_AVERAGED.items():
        assert abs(boot[row][0][0] - recorded) < RECORDED_TOL, f"G3: {row} point {boot[row][0][0]} vs {recorded}"
    log(f"G3 pass: vectorised scorer equals score_views on {len(paths)} rows x {pool.weights['h21b'].shape[0]} draws")
    return boot


def gate_printed(families: list[dict], boot: dict[str, tuple]) -> list[str]:
    flagged = []
    for f in families:
        best = f["best"]
        ra, top = boot[best["id"]][0][0], boot[best["id"]][1][0]
        if abs(ra - best["rank_averaged"]) > PRINTED_TOL or abs(top - best["top10"]) > PRINTED_TOL:
            flagged.append(best["id"])
            log(f"G4 MISS {best['id']}: rescored {ra:.4f}/{top:.4f} vs printed {best['rank_averaged']}/{best['top10']}")
    log(f"G4: {len(families) - len(flagged)} of {len(families)} family-best rows match VARIANTS.md; flagged {flagged}")
    return flagged


def run_null(name: str, draw, scorer: PairScorer, draws: int) -> tuple[np.ndarray, np.ndarray]:
    """Every single draw scored on every pair-bootstrap draw (rank-averaged) and on the full pool (top-10)."""
    boot, top_point = [], []
    for start in range(0, draws, CHUNK):
        ra, top = scorer.score_axes([draw(d) for d in range(start, min(start + CHUNK, draws))])
        boot.append(ra)
        top_point.append(top[:, 0])
        if (start // CHUNK) % 20 == 0:
            log(f"null {name}: {start + len(ra)} of {draws} draws")
    return np.concatenate(boot), np.concatenate(top_point)


def summarise_null(name: str, boot: np.ndarray, top_point: np.ndarray, row_points: dict, row_boot: dict) -> dict:
    null_id = NULL_IDS[name]
    out = {}
    for metric, single, rows in (("rank_averaged", boot[:, 0], row_points["rank_averaged"]),
                                 ("top10", top_point, row_points["top10"])):
        out[metric] = {"single": {"mean": float(single.mean()), "sd": float(single.std()),
                                  "max": float(single.max()),
                                  "quantiles": {q: float(np.quantile(single, q, method="inverted_cdf"))
                                                for q in (0.5, 0.9, 0.95, 0.99)}},
                       "best_of_n": best_of_n(single, null_id, rows),
                       "mc": monte_carlo_intervals(single, [4, null_id, 0 if metric == "rank_averaged" else 1])}
    out["pair_bootstrap"] = pair_bootstrap(boot[:, 1:], {r: v[1:] for r, v in row_boot.items()})
    return out


def jsonable(value):
    if isinstance(value, dict):
        return {(f"N{k[0]}_q{k[1]}" if isinstance(k, tuple) else str(k)): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def readings(summaries: dict, row_points: dict) -> dict:
    out = {}
    for metric, rows in row_points.items():
        nulls = {name: s[metric] for name, s in summaries.items()}
        out[metric] = {row: {n: reading(score, nulls, n) for n in NS} for row, score in rows.items()}
    return out


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draws", type=int, default=SINGLE_DRAWS)
    parser.add_argument("--pair-draws", type=int, default=PAIR_DRAWS)
    parser.add_argument("--output", type=Path, default=HERE / "null.json")
    return parser.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    model = load_model("h21b", H21B / "manifest.json", H21B / "routes.jsonl", None)
    pool = build_pool({"h21b": model}, args.pair_draws, 0)
    scorer = PairScorer(model, UNITS, pool.weights["h21b"])
    failing_ids = sorted(r["id"] for r in model.routes if r["failed"])
    space = Space(CACHE_W50)
    assert sorted(np.array(space.ids)[space.failing]) == failing_ids, "cache and routes disagree on failing routes"
    m15_source = axis_sets(H21B / "axes/m15-source.json")
    nulls = Nulls(m15_source, axis_sets(H21B / "axes/route-L8.json"), failing_ids, space)
    gate_pooling(nulls)
    gate_ward(space, m15_source)
    families = family_bests(VARIANTS.read_text())
    paths = {row: H21B / f"axes/{stem}.json" for row, stem in FIXED_ROWS.items()}
    paths |= {f["best"]["id"]: axes_path(f["best"]["id"]) for f in families}
    row_scores = gate_scorer(scorer, pool, paths)
    flagged = gate_printed(families, row_scores)
    row_points = {"rank_averaged": {r: float(v[0][0]) for r, v in row_scores.items()},
                  "top10": {r: float(v[1][0]) for r, v in row_scores.items()}}
    row_boot = {r: v[0] for r, v in row_scores.items()}
    summaries, saved = {}, {}
    for name, draw in (("A", nulls.draw_a), ("B", nulls.draw_b)):
        boot, top_point = run_null(name, draw, scorer, args.draws)
        summaries[name] = summarise_null(name, boot, top_point, row_points, row_boot)
        saved[f"{name}_rank_averaged"], saved[f"{name}_top10"] = boot[:, 0], top_point
        del boot
    saved["B_k"] = np.array([nulls.projection(d)[0] for d in range(args.draws)])
    by_k = {int(k): float(np.median(saved["B_rank_averaged"][saved["B_k"] == k])) for k in PROJECTION_DIMS}
    out = {"label": "post hoc, descriptive; protocol results/h21/best-of-n-null/protocol.md (27c8cc5)",
           "settings": {"single_draws": args.draws, "pair_draws": args.pair_draws, "resamples": RESAMPLES,
                        "mc_resamples": MC_RESAMPLES, "ns": NS, "quantiles": QUANTILES, "units": UNITS,
                        "projection_dims": PROJECTION_DIMS,
                        "seeds": {"null_A_draw_d": "default_rng([1, d])", "null_B_draw_d": "default_rng([2, d])",
                                  "best_of_n": "default_rng([3, null, N])",
                                  "monte_carlo": "default_rng([4, null, metric])", "pair_bootstrap": "build_pool seed 0"}},
           "gates": {"G1": "pass", "G2": "pass", "G3": "pass", "G4_flagged": flagged},
           "rows": row_points, "families": families, "null_B_median_rank_averaged_by_k": by_k,
           "nulls": summaries, "readings": readings(summaries, row_points)}
    args.output.write_text(json.dumps(jsonable(out), indent=1) + "\n")
    np.savez_compressed(args.output.with_name("draws.npz"), **saved)
    log(json.dumps(jsonable(out["readings"]["rank_averaged"]["m23"])))


if __name__ == "__main__":
    main()
