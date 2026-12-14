"""Recount results.json's fold numbers with plain sets, without run.py, inflation.py or score_views.py.

    python results/h21/h27-selection-inflation/check.py
"""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOL = 1e-9


def load_pool(folder: Path) -> list[dict]:
    outcome = {}
    for line in (folder / "routes.jsonl").read_text().splitlines():
        record = json.loads(line)
        if "success" in record:
            outcome[record["id"]] = not record["success"]
    routes = []
    for entry in json.loads((folder / "manifest.json").read_text()):
        if entry["id"] in outcome:
            match = re.search(r"-s(\d+)$", entry["base_id"])
            routes.append({**entry, "failed": outcome[entry["id"]], "seed": match.group(1) if match else "24"})
    return routes


def primary_units(routes: list[dict]) -> list[str]:
    counts: dict[str, list[int]] = {}
    for r in routes:
        is_slice = r["role"] == "pilot_slice"
        for gap in r["practice_gaps"] if is_slice else r["neighbourhood_of"]:
            cell = counts.setdefault(gap, [0, 0, 0, 0])
            cell[0 if is_slice else 2] += r["failed"]
            cell[1 if is_slice else 3] += 1
    return sorted(g for g, (fs, ns, ft, nt) in counts.items()
                  if g != "F2D_Wall" and fs >= 5 and nt > 0 and 2 * fs * nt >= 3 * ft * ns)


def axes_of(path: Path) -> list[list[str]]:
    return [axis["rollouts"] for axis in json.loads(path.read_text())["axes"]]


def score(routes: list[dict], seeds: set[str], units: list[str], axes: list[list[str]]) -> float:
    ids = {r["id"] for r in routes if r["seed"] in seeds}
    kept: list[frozenset] = []
    for axis in axes:
        members = frozenset(a for a in axis if a in ids)
        if members and members not in kept:
            kept.append(members)
        if len(kept) == 10:
            break
    per_unit = []
    for unit in units:
        gap = {r["id"] for r in routes if r["id"] in ids and r["failed"] and r["role"] == "pilot_slice"
               and unit in r["practice_gaps"]}
        if not gap:
            continue
        best, total = 0.0, 0.0
        for k in range(10):
            if k < len(kept):
                best = max(best, len(kept[k] & gap) / len(kept[k] | gap))
            total += best
        per_unit.append(total / 10)
    return sum(per_unit) / len(per_unit)


def recount(routes: list[dict], units: list[str], rows: dict[str, list[list[str]]], seeds: tuple[str, ...]) -> list:
    folds = []
    for held in seeds:
        inside = set(seeds) - {held}
        scores = {n: (score(routes, inside, units, a), score(routes, {held}, units, a)) for n, a in rows.items()}
        top = max(s for s, _ in scores.values())
        winner = sorted(n for n, (s, _) in scores.items() if s == top)[0]
        shrink = {n: s_in - s_out for n, (s_in, s_out) in scores.items()}
        folds.append((winner, scores[winner][0], scores[winner][1], shrink[winner] - statistics.median(shrink.values())))
    return folds


def distinct(paths: dict[str, Path], routes: list[dict], seeds: tuple[str, ...]) -> dict[str, list[list[str]]]:
    seed_of = {r["id"]: r["seed"] for r in routes if r["failed"]}
    rows, seen = {}, []
    for name, path in paths.items():
        axes = axes_of(path)
        if axes in seen or {seed_of[a] for axis in axes for a in axis if a in seed_of} != set(seeds):
            continue
        seen.append(axes)
        rows[name] = axes
    return rows


def compare(label: str, saved: dict, folds: list) -> None:
    assert [f["winner"] for f in saved["folds"]] == [f[0] for f in folds], (label, folds)
    for f, (_, s_in, s_out, infl) in zip(saved["folds"], folds):
        assert abs(f["winner_in"] - s_in) < TOL and abs(f["winner_out"] - s_out) < TOL, (label, f, s_in, s_out)
        assert abs(f["selection_inflation"] - infl) < TOL, (label, f["selection_inflation"], infl)
    print(f"{label:18s} " + "  ".join(f"{w} {i:+.4f}" for w, _, _, i in folds) + "  matched")


def main() -> None:
    saved = json.loads((HERE / "results.json").read_text())
    h27 = load_pool(REPO / "results/savio/f2d-h27/res3")
    assert (len(h27), sum(r["failed"] for r in h27)) == (589, 188)
    units = primary_units(h27)
    assert units == json.loads((REPO / "results/h27/read3.json").read_text())["primary_units"] == \
        saved["rows"]["h27_primary"]["units"], units
    folder = REPO / "results/h27/axes3"
    rows = distinct({p.stem: p for p in sorted(folder.glob("*.json")) if not p.name.startswith("b3_")},
                    h27, ("27", "28", "29"))
    assert list(rows) == saved["rows"]["h27_primary"]["candidates"], list(rows)
    seeds27 = ("27", "28", "29")
    primary = recount(h27, units, rows, seeds27)
    compare("h27_primary", saved["rows"]["h27_primary"], primary)
    reports = ["F2D_CustomObstacles", "F2D_PedestriansOnRoad", "F2D_Wall"]
    compare("h27_reports_units", saved["rows"]["h27_reports_units"], recount(h27, reports, rows, seeds27))
    h21b = load_pool(REPO / "results/h21/h21b")
    refit = {"query-mean", "img-mean-allseq"}
    paths = {n: REPO / ("results/h21/top10-secondary" if n in refit else "results/h21/h21b/axes") / f"{n}.json"
             for n in rows}
    rows21 = distinct(paths, h21b, ("24", "25", "26"))
    compare("h21b_matched", saved["rows"]["h21b_matched"],
            recount(h21b, primary_units(h21b), rows21, ("24", "25", "26")))
    values = [f[3] for f in primary]
    call = ("disagrees" if all(v > 0.02 for v in values) else
            "agrees" if any(v <= 0 for v in values) or all(abs(v) <= 0.02 for v in values) else "unclear")
    assert call == saved["agreement"], call
    print(f"agreement {call}: check passed")


if __name__ == "__main__":
    main()
