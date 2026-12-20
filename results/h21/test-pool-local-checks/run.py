"""D40: r40's open items on the SimLingo test pool and TF++, as far as local data allow (protocol.md, committed
first). Post hoc, descriptive: it scores nothing, replaces no locked result and changes no stored axis.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/test-pool-local-checks/run.py

Exact PCA (item i) and everything on TF++ need inputs that are not local; I0 checks they are still absent. What runs:
the "none" axis of B3-infraction on the SimLingo test pool, from routes.jsonl through the frozen b3_infractions.py
(as rescore-final built it), and the short-window counts on the dev pools beside the only timing field the test pool
has locally, the whole route's game time.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LABEL = "post hoc, descriptive; protocol results/h21/test-pool-local-checks/protocol.md"

_spec = importlib.util.spec_from_file_location("pca_solver_sensitivity",
                                               REPO / "results/h21/pca-solver-sensitivity/run.py")
d38 = importlib.util.module_from_spec(_spec)
sys.modules["pca_solver_sensitivity"] = d38
_spec.loader.exec_module(d38)
b3_infractions = d38.load("b3_infractions", d38.METHODS / "b3_infractions.py")

TEST_ROUTES = REPO / "results/savio/f2d-test-simlingo/routes.jsonl"
STORED_B3I = REPO / "results/h21/rescore-final/simlingo/b3_infraction.json"
COVERAGE = {"scored": 1185, "failing": 357}
NONE_AXIS = "infraction: no_recorded_infraction"
WINDOW = 50
FRAME_SECONDS = 0.25
R32_SHORT = {"h21b": 26, "h27": 18, "h27x3": 29}
# The inputs the frozen build scripts read for each pool (batch4.sh, a2_rescore.sh, heldout.sh).
SAVIO = REPO / "results/savio"
ABSENT = {
    "simlingo_test": [SAVIO / "f2d-test-simlingo/shards", SAVIO / "f2d-dev/simlingo/cache.npz",
                      SAVIO / "f2d-dev/simlingo/cache-w50.npz", SAVIO / "f2d-dev/simlingo/frames.npz",
                      SAVIO / "f2d-dev/simlingo/sprint/batch4/m23.json",
                      SAVIO / "f2d-dev/simlingo/sprint/batch4/pools/m40.json"],
    "tfpp": [SAVIO / "f2d-test-tfpp/shards", SAVIO / "f2d-test-tfpp/routes.jsonl",
             SAVIO / "f2d-heldout/tfpp/cache-w50.npz", SAVIO / "f2d-heldout/tfpp/m23.json",
             SAVIO / "f2d-heldout/tfpp/m40.json", SAVIO / "f2d-heldout/tfpp/b3_infraction.json"],
}


def present(paths: list[Path]) -> list[str]:
    """I0: the listed inputs that exist (the protocol's scope assumes none does)."""
    return [str(p.relative_to(REPO)) for p in paths if p.exists()]


# None axis ------------------------------------------------------------------------------------------------------------

def scored_records(path: Path) -> list[dict]:
    """Route records that carry an outcome, as rescore-final and score_views read them."""
    return [r for r in map(json.loads, path.read_text().splitlines()) if "success" in r]


def b3_infraction_axes(records: list[dict]) -> list[dict]:
    """The frozen b3_infractions.py on an outcome-only cache (route_id and meta), built as rescore-final built it."""
    with tempfile.TemporaryDirectory() as work:
        cache, out = Path(work) / "outcomes.npz", Path(work) / "b3_infraction.json"
        np.savez(cache, route_id=np.array([r["id"] for r in records]),
                 meta=np.array([json.dumps({"success": r["success"], "infractions": r["infractions"]})
                                for r in records]))
        d38.run_main(b3_infractions, [str(cache), "--output", str(out)])
        return json.loads(out.read_text())["axes"]


def failing_without_infraction(records: list[dict]) -> list[str]:
    """Failing routes with no infraction count above 0, counted straight from the records."""
    return sorted(r["id"] for r in records if not r["success"] and not any(r["infractions"].values()))


def none_axis_members(axes: list[dict]) -> list[str]:
    return next((sorted(a["rollouts"]) for a in axes if a["name"] == NONE_AXIS), [])


# Short window ---------------------------------------------------------------------------------------------------------

def whole_route_short(duration_s: np.ndarray) -> np.ndarray:
    """Routes whose whole game time cannot hold WINDOW frames."""
    return duration_s < WINDOW * FRAME_SECONDS


def durations(routes: Path, ids: list[str]) -> np.ndarray:
    by_id = {r["id"]: r["duration_game"] for r in map(json.loads, routes.read_text().splitlines())}
    return np.array([by_id[i] for i in ids], dtype=float)


def dev_window(name: str) -> dict:
    """Exact short-window count (fewer than WINDOW frames before the failure or the end) and the proxy beside it."""
    paths = d38.POOLS[name]
    with np.load(paths["inputs"] / "frames.npz") as frames:
        ids, n_frames = frames["route_id"].tolist(), frames["n_frames"]
        failing = np.array([not json.loads(m)["success"] for m in frames["meta"]])
    short = n_frames < WINDOW
    game = durations(paths["res"] / "routes.jsonl", ids)
    flagged = whole_route_short(game)
    return {"routes": len(ids), "short_window": int(short.sum()), "short_window_failing": int((short & failing).sum()),
            "proxy_flagged": int(flagged.sum()), "proxy_flagged_short": int((flagged & short).sum()),
            "proxy_flagged_not_short": int((flagged & ~short).sum()),
            "shortest_duration_of_short_routes_s": float(game[short].min()) if short.any() else None,
            "shortest_duration_s": float(game.min())}


def simlingo_test_window(records: list[dict]) -> dict:
    game = np.array([r["duration_game"] for r in records], dtype=float)
    failing = np.array([not r["success"] for r in records])
    flagged = whole_route_short(game)
    return {"routes": len(records), "proxy_flagged": int(flagged.sum()),
            "proxy_flagged_failing": int((flagged & failing).sum()), "shortest_duration_s": float(game.min()),
            "shortest_failing_duration_s": float(game[failing].min()), "count": "open"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()

    found = {pool: present(paths) for pool, paths in ABSENT.items()}
    if any(found.values()):
        raise SystemExit(f"I0 failed, inputs now local: {found}; write a new protocol")

    records = scored_records(TEST_ROUTES)
    coverage = {"scored": len(records), "failing": sum(not r["success"] for r in records)}
    if coverage != COVERAGE:
        raise SystemExit(f"N1 failed: {coverage}")
    axes = b3_infraction_axes(records)
    stored = json.loads(STORED_B3I.read_text())["axes"]
    n2 = [(a["name"], frozenset(a["rollouts"])) for a in axes] == [(a["name"], frozenset(a["rollouts"])) for a in stored]
    if not n2:
        raise SystemExit("N2 failed: rebuilt B3-infraction axes differ from rescore-final's")
    members, direct = none_axis_members(axes), failing_without_infraction(records)
    if members != direct:
        raise SystemExit(f"none counts disagree: axis {members}, records {direct}")
    none = {"failing_without_infraction": len(direct), "routes": direct,
            "axes": {a["name"]: len(a["rollouts"]) for a in axes},
            "reading": ("the 'none' axis is empty on the SimLingo test pool" if not direct else
                        f"the 'none' axis has {len(direct)} routes on the SimLingo test pool")}
    print("none", json.dumps({k: none[k] for k in ("failing_without_infraction", "reading")}), flush=True)

    dev = {name: dev_window(name) for name in R32_SHORT}
    w1 = {name: dev[name]["short_window"] == want for name, want in R32_SHORT.items()}
    if not all(w1.values()):
        raise SystemExit(f"W1 failed: {dev}")
    window = {"dev": dev, "test_pool": simlingo_test_window(records)}
    print("window", json.dumps(window), flush=True)

    out = {"label": LABEL, "gates": {"I0": found, "N1": coverage, "N2": n2, "W1": w1},
           "none_axis_simlingo_test": none, "window": window,
           "open": {"exact_pca": ["simlingo_test", "tfpp", "uniad"], "none_axis": ["tfpp", "uniad"],
                    "short_window": ["simlingo_test", "tfpp", "uniad"]}}
    args.output.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
