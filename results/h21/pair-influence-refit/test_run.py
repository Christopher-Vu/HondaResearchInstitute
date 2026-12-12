"""Locked labels, top-k order, the two restated recipes and seed-copy removal, on synthetic inputs."""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pair_influence_refit_run", HERE / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


@pytest.mark.parametrize("d_refit, label", [(0.375, "persists"), (0.8, "persists"), (0.3749, "attenuated"),
                                            (0.125, "attenuated"), (0.1249, "rebuilt"), (-0.05, "rebuilt")])
def test_retention_labels(d_refit, label):
    assert run.retention(0.5, d_refit, noise=0.01)["label"] == label


def test_retention_without_fixed_leverage_and_noise_tag():
    assert run.retention(0.0, 0.3, noise=0.01)["label"] == "no fixed leverage"
    assert run.retention(-0.1, 0.3, noise=0.01)["r"] is None
    assert run.retention(0.1, 0.05, noise=0.05)["within_noise"]
    assert not run.retention(0.1, 0.051, noise=0.05)["within_noise"]


def drops(l3, s24, s25, s26):
    return {(24,): s24, (25,): s25, (26,): s26, (24, 25): 0.0, (24, 26): 0.0, (25, 26): 0.0, (24, 25, 26): l3}


@pytest.mark.parametrize("cell, label", [
    (drops(1.0, 0.5, 0.1, 0.2), "one rollout (s24)"),
    (drops(1.0, 0.2, 0.1, 0.6), "one rollout (s26)"),
    (drops(1.0, 0.5, 0.5, 0.1), "any single copy"),
    (drops(1.0, 0.49, 0.3, 0.2), "copies together"),
    (drops(0.0, 0.5, 0.5, 0.5), "no leverage"),
    (drops(-0.1, 0.5, 0.5, 0.5), "no leverage"),
])
def test_seed_labels(cell, label):
    assert run.seed_label(cell)["label"] == label


def test_shared_label():
    assert run.shared_label({"V1": "persists", "V2": "persists"}) == "persists"
    assert run.shared_label({"V1": "one rollout (s24)", "V2": "one rollout (s25)"}) == "mixed"


def test_topk_order_ties_go_to_smaller_pair_number():
    deltas = {"f2d-10": 0.2, "f2d-2": 0.2 + 1e-15, "f2d-3": 0.5, "f2d-1": -0.1}
    assert run.order(deltas, largest=True) == ["f2d-3", "f2d-2", "f2d-10", "f2d-1"]
    assert run.band({1: 0.49, 2: 0.3, 3: 0.5}) == "few-pair"


def script(name, *args):
    env = {**os.environ, "PYTHONPATH": str(run.REPO / "src")}
    subprocess.run([sys.executable, str(run.METHODS / name), *map(str, args)], check=True, env=env,
                   capture_output=True, cwd=run.REPO)


def write_axes(path, axes):
    path.write_text(json.dumps({"method": path.stem, "axes": [{"name": str(i), "rollouts": sorted(a)}
                                                              for i, a in enumerate(axes)]}))


def test_pooling_restatement_matches_pool_axes(tmp_path):
    a = [{"1", "2", "3", "4"}, {"5"}, {"1", "2", "3", "4"}, set(), {"6"}]
    b = [{"1", "2", "3", "4", "8"}, {"5", "9"}, {"10"}, {"11"}, {"12"}, {"13"}, {"14"}, {"15"}, {"16"}]
    write_axes(tmp_path / "a.json", a)
    write_axes(tmp_path / "b.json", b)
    script("pool_axes.py", "--name", "p", "--source", tmp_path / "a.json", "--source", tmp_path / "b.json",
           "--output", tmp_path / "p.json")
    stored = [frozenset(x["rollouts"]) for x in json.loads((tmp_path / "p.json").read_text())["axes"]]
    mine = run.pool_round_robin([[frozenset(x) for x in a], [frozenset(x) for x in b]])
    assert mine == stored and len(mine) == 10
    assert frozenset({"1", "2", "3", "4", "8"}) not in mine and frozenset() not in mine  # Jaccard 0.8; empty


def test_b3_infraction_restatement_matches_script(tmp_path):
    ids = [str(i) for i in range(8)]
    kinds = [{}, {"collisions_vehicle": 1}, {"collisions_vehicle": 2, "route_dev": 1}, {"route_dev": 0},
             {"route_dev": 1}, {"vehicle_blocked": 1}, {"collisions_vehicle": 1}, {}]
    meta = [{"success": i in (0, 6), "infractions": k} for i, k in enumerate(kinds)]
    np.savez(tmp_path / "cache.npz", route_id=np.array(ids), meta=np.array([json.dumps(m) for m in meta]))
    script("b3_infractions.py", tmp_path / "cache.npz", "--output", tmp_path / "b3i.json")
    stored = [frozenset(x["rollouts"]) for x in json.loads((tmp_path / "b3i.json").read_text())["axes"]]
    assert run.b3_infraction_axes(ids, meta) == stored
    # sizes tie at 2, so name order; a zero count is no infraction; passing route 6 is not grouped
    assert stored[:3] == [{"1", "2"}, {"3", "7"}, {"2", "4"}]


def test_seed_copy_removal_takes_one_seeds_slice_and_twin():
    pool = run.Pool.__new__(run.Pool)
    entries = [{"id": i, "pair": p} for i, p in [("86", "f2d-86"), ("1086", "f2d-86"), ("2500086", "f2d-86-s25"),
                                                  ("2501086", "f2d-86-s25"), ("2600086", "f2d-86-s26"),
                                                  ("2601086", "f2d-86-s26"), ("2500085", "f2d-85-s25")]]
    pool.route_pair = {e["id"]: run.pair_key(e) for e in entries}
    pool.route_seed = {e["id"]: run.route_seed(e) or run.BASE_SEED for e in entries}
    assert pool.seed_routes("f2d-86", (25,)) == {"2500086", "2501086"}
    assert pool.seed_routes("f2d-86", (24, 26)) == {"86", "1086", "2600086", "2601086"}
    assert pool.seed_routes("f2d-86", run.SEEDS) == pool.pair_routes(["f2d-86"])
