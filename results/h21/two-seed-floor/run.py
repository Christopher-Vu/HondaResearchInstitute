"""Floor-ratio intervals on H21b's two-seed pools (protocol.md, committed first). Post hoc, descriptive.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/two-seed-floor/run.py

Each pool is cut and its axes built as robust-h21b/commands.sh built in-sample-reference.json's pools; the bootstrap
is floor-ratio-ci Part 1, imported. Stops if any point misses in-sample-reference.json by more than 1e-6.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("floor_ratio_ci", REPO / "results/h21/floor-ratio-ci/run.py")
floor_ratio_ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(floor_ratio_ci)
from score_views import pair_key  # noqa: E402  (on sys.path through floor_ratio_ci)

# floor_ratio_ci.row_scores reads its module-level ROWS; the five rows of read.py that in-sample-reference.json holds.
ROWS = {"m23": "m23", "m40": "m40", "j09": "j09", "B3_behaviour": "b3_behaviour", "B3_infraction": "b3_infraction"}
floor_ratio_ci.ROWS = ROWS
POOLS = {"no24": [25, 26], "no25": [24, 26], "no26": [24, 25]}
SEED24_POOLS = ("no25", "no26")
TOLERANCE = 1e-6
INPUTS = REPO / "results/savio/f2d-h21b/pooled"
ROUTES = REPO / "results/h21/h21b/routes.jsonl"
MANIFEST = REPO / "results/h21/robust-h21b/manifest.json"
COMMITTED_AXES = REPO / "results/h21/robust-h21b"
REFERENCE = REPO / "docs/research/experiments/h27-fresh-seeds/in-sample-reference.json"
# H27, fixed axes, from results/h21/floor-ratio-ci/report.md (Part 1); not recomputed.
H27_M23 = {"point": 1.27, "median": 1.08, "interval": [0.80, 1.41]}
PY = "/opt/miniconda3/bin/python"


def build_inputs(seeds: list[int], d: Path) -> Path:
    """pool_inputs.py subset, then axes.sh, as robust-h21b/commands.sh subset_and_run does."""
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "src", "PY": PY, "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    subprocess.run([PY, "results/h21/robust-h21b/pool_inputs.py", "subset", str(INPUTS), str(ROUTES), str(MANIFEST),
                    "--seeds", *map(str, seeds), "--out", str(d)], cwd=REPO, check=True, env=env)
    subprocess.run(["bash", "docs/research/experiments/h27-fresh-seeds/axes.sh", str(d), str(d / "axes")], cwd=REPO,
                   check=True, env=env, capture_output=True)
    return d / "axes"


def axes_match_committed(name: str, axes: Path) -> dict[str, bool]:
    """Whether each rebuilt row's axes equal the ones robust-h21b committed for this pool."""
    def groups(path: Path) -> list[list[str]]:
        return [sorted(a["rollouts"]) for a in json.loads(path.read_text())["axes"]]
    return {row: groups(axes / f"{stem}.json") == groups(COMMITTED_AXES / name / "axes" / f"{stem}.json")
            for row, stem in ROWS.items()}


def reproduction_gaps(out: dict, reference: dict) -> list[str]:
    """Every way the full-pool point misses in-sample-reference.json."""
    misses = [f"{key}: {out[key]} vs {reference[key]}" for key in ("routes", "failing", "primary_units")
              if out[key] != reference[key]]
    if abs(out["floor"]["point"] - reference["floor"]) > TOLERANCE:
        misses.append(f"floor: {out['floor']['point']} vs {reference['floor']}")
    misses += [f"{row}: {out['ratios'][row]['point']} vs {reference['ratios'][row]}" for row in ROWS
               if abs(out["ratios"][row]["point"] - reference["ratios"][row]) > TOLERANCE]
    return misses


def paired_difference(a: np.ndarray, b: np.ndarray) -> dict:
    diff = a - b
    return {"point": float(diff[0]), "median": float(np.median(diff[1:])),
            "interval": [float(np.percentile(diff[1:], q)) for q in (2.5, 97.5)]}


def readings(summaries: dict, paired: dict) -> dict:
    """The protocol's rules. Q1 on m23; Q2 on every row, as the controls require."""
    low = summaries["no24"]["ratios"]["m23"]["interval"][0]
    q2 = {}
    for row in ROWS:
        point = summaries["no24"]["ratios"][row]["point"]
        q2[row] = {"primary_above_both_97.5": all(point > summaries[p]["ratios"][row]["interval"][1]
                                                  for p in SEED24_POOLS),
                   "paired_both_intervals_above_0": all(paired[f"no24-{p}"][row]["interval"][0] > 0
                                                        for p in SEED24_POOLS)}
    return {"q1_primary_h27_point_below_no24_2.5": H27_M23["point"] < low,
            "q1_bias_matched_h27_median_below_no24_2.5": H27_M23["median"] < low,
            "no24_m23_2.5": low, "q2": q2}


def main() -> None:
    reference = json.loads(REFERENCE.read_text())["pools"]
    summaries, draws, pairs, axes_check = {}, {}, {}, {}
    with tempfile.TemporaryDirectory() as work:
        for name, seeds in POOLS.items():
            d = Path(work) / name
            axes = build_inputs(seeds, d)
            axes_check[name] = axes_match_committed(name, axes)
            summaries[name], draws[name] = floor_ratio_ci.bootstrap({"res": d, "axes": axes})
            pairs[name] = sorted({pair_key(r) for r in draws[name]["model"].routes})
            misses = reproduction_gaps(summaries[name], reference[name])
            if misses:
                raise SystemExit(f"{name} does not reproduce in-sample-reference.json: {misses}")
            print(name, json.dumps(summaries[name]["ratios"]), flush=True)
    if not pairs["no24"] == pairs["no25"] == pairs["no26"]:
        raise SystemExit("pools hold different pairs, so their draws are not paired")
    paired = {f"no24-{p}": {row: paired_difference(draws["no24"]["ratios"][row], draws[p]["ratios"][row])
                            for row in ROWS} for p in SEED24_POOLS}
    out = {"label": "post hoc, descriptive; rescore of logged rows, not a try",
           "protocol": "results/h21/two-seed-floor/protocol.md", "draws": floor_ratio_ci.DRAWS,
           "floor_draws": floor_ratio_ci.FLOOR_DRAWS, "pairs": len(pairs["no24"]), "axes_equal_committed": axes_check,
           "reproduced_in_sample_reference": True, "pools": summaries, "paired_differences": paired,
           "h27_m23_from_floor_ratio_ci_report": H27_M23, "readings": readings(summaries, paired)}
    (HERE / "ratios.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("axes_equal_committed", "paired_differences", "readings")}, indent=1))


if __name__ == "__main__":
    main()
