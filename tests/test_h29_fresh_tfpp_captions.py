"""H29's code: the drives, the export, the read's words, limits and refusals, the tie average, the power check.

Made-up pools use the real manifests' ids with made-up outcomes. The stand-in tests need H28's SimLingo pool, else they skip.
"""
import hashlib
import importlib.util
import itertools
import json
import os
import shutil
import subprocess
import sys
import threading
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
HERE = REPO / "docs/research/experiments/h29-fresh-tfpp-captions"
FRESH = REPO / "configs/rollout/f2d-h29.manifest.json"
TEST_MANIFEST = REPO / "configs/rollout/f2d-test-simlingo.manifest.json"
H27 = next((d for d in (REPO / "results/savio/f2d-h27", Path.home() / "autoresearch-local/data/results/savio/f2d-h27")
            if d.is_dir()), None)
UNITS = ["F2D_Animals", "F2D_BadParking", "F2D_CustomObstacles"]
needs_h27 = pytest.mark.skipif(H27 is None, reason="H28's SimLingo pool is not on this machine")


def load(path):
    spec = importlib.util.spec_from_file_location(f"h29_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


route_ids, read, power = (load(HERE / f"{name}.py") for name in ("route_ids", "read", "power"))


def generalisation(manifest, kind, pairs, among=lambda pair: True):
    """All six seeds of the first `pairs` generalisation routes of one type."""
    entries = [e for e in json.loads(manifest.read_text()) if e["practice_gaps"] == [kind] and among(e["pair"])]
    first = sorted({e["pair"] for e in entries})[:pairs]
    return [e["id"] for e in entries if e["pair"] in first]


def alternating(groups):
    """Two groups that cut across every type."""
    ids = sorted(r for g in groups for r in g)
    return [ids[::2], ids[1::2]]


def axes(folder, name, groups, runs=6):
    path = folder / name
    path.write_text(json.dumps({"made_up": [{"run": r, "axes": groups} for r in range(runs)]}))
    return path


def write_requests(folder, described):
    """Six grouping inputs that hold every description, and caption.py's log of having sent them."""
    text = "\n".join(f"{i}: scene: s" for i in described)
    (folder / "h29").mkdir(exist_ok=True)
    (folder / "h29-records").mkdir(exist_ok=True)
    for run in range(6):
        (folder / f"h29/group-input-{run}.txt").write_text(text + "\n")
    (folder / "h29-records/group.json").write_text(json.dumps({"requests": [
        {"id": f"group-{run}", "ok": True, "sha256": hashlib.sha256(text.encode()).hexdigest()} for run in range(6)]}))


def write_pool(folder, groups, behaviour=None, without_frames=(), no_outcome=()):
    failing = {r for g in groups for r in g}
    ids = [e["id"] for e in json.loads(FRESH.read_text())]
    shutil.copy(FRESH, folder / "manifest.json")
    (folder / "routes.jsonl").write_text("".join(
        json.dumps({"id": i, "success": None if i in no_outcome else i not in failing}) + "\n" for i in ids))
    described = sorted(failing - set(without_frames) - set(no_outcome))
    (folder / "mapping.json").write_text(json.dumps({"mapping": {f"x{i}": {"route": r} for i, r in enumerate(described)}}))
    write_requests(folder, [f"x{i}" for i in range(len(described))])
    for name in ("b3_behaviour.json", "b3_infraction.json"):
        axes(folder, name, behaviour or alternating(groups), runs=1)
    return folder


def run_read(monkeypatch, capsys, pool, caption, *flags):
    output = pool / "read.json"
    monkeypatch.setattr(sys, "argv", ["read.py", "--pool", str(pool), "--caption", str(caption), "--output", str(output),
                                      *map(str, flags)])
    read.main()
    return json.loads(output.read_text()), capsys.readouterr().out


def without_seed(entry):
    return {key: value for key, value in entry.items() if key not in ("id", "base_id", "seed")} | {"route": int(entry["id"]) % 100_000}


def test_the_drives_are_the_test_pools_routes_under_six_seeds_that_no_other_config_uses():
    manifest = json.loads(FRESH.read_text())
    ids = {seed: route_ids.route_ids(seed) for seed in range(113, 119)}
    assert [len(set(found)) for found in ids.values()] == [200] * 6
    assert set().union(*ids.values()) == {e["id"] for e in manifest} and len(manifest) == 1200
    assert all(int(route) // 100_000 == seed for seed, found in ids.items() for route in found)
    role = {e["id"]: e["role"] for e in manifest}
    assert Counter(role[i] for i in ids[113]) == {"pilot_slice": 100, "pilot_neighbourhood": 100}
    test_pool = [without_seed(e) for e in json.loads(TEST_MANIFEST.read_text())]
    assert sorted(map(str, map(without_seed, manifest))) == sorted(map(str, test_pool))
    configs = {path.stem: yaml.safe_load(path.read_text()) for path in (REPO / "configs/rollout").glob("*.yaml")}
    seeds = {name: (config.get("route") or {}).get("seed") for name, config in configs.items()}
    assert {name for name, seed in seeds.items() if seed in ids} == {f"f2d-h29-tfpp-s{seed}" for seed in ids}
    test_config = configs["f2d-test-tfpp-s101"]
    for seed in ids:
        config = configs[f"f2d-h29-tfpp-s{seed}"]
        assert all(config[key] == test_config[key] for key in ("policy", "simulator", "capture_every"))
        assert config["route"]["seed"] == seed and REPO / config["route"]["manifest"] == FRESH


def test_the_route_file_holds_the_test_pools_routes_unchanged_under_the_manifests_ids():
    parsed = {name: list(ElementTree.parse(REPO / f"configs/rollout/{name}.xml").getroot().iter("route"))
              for name in ("f2d-h29", "f2d-test-simlingo")}
    assert [route.get("id") for route in parsed["f2d-h29"]] == [entry["id"] for entry in json.loads(FRESH.read_text())]
    def routes(name):
        found = Counter()
        for route in parsed[name]:
            route.set("id", str(int(route.get("id")) % 100_000))
            found[ElementTree.canonicalize(ElementTree.tostring(route, encoding="unicode"), strip_text=True)] += 1
        return found
    assert routes("f2d-h29") == routes("f2d-test-simlingo") and sum(routes("f2d-h29").values()) == 1200


@pytest.mark.parametrize("units,pairs,missing,interval,expected", [
    (6, 14, 0.0, [0.001, 0.1], "replicates"), (6, 14, 0.0, [-0.1, -0.001], "reversed"),
    (6, 14, 0.0, [0.0, 0.1], "not_shown"), (6, 14, 0.2, [0.001, 0.1], "replicates"),
    (1, 14, 0.0, [0.1, 0.2], "untested"), (6, 3, 0.0, [0.1, 0.2], "untested"), (6, 14, 0.21, [0.1, 0.2], "untested"),
    (0, 0, 0.0, None, "untested")])
def test_decide(units, pairs, missing, interval, expected):
    assert read.decide(units, pairs, missing, interval) == expected


def test_a_pool_whose_captions_follow_the_types_replicates_and_the_swapped_rows_reverse(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    pool = write_pool(tmp_path, groups)
    good, mixed = axes(tmp_path, "good.json", groups), axes(tmp_path, "mixed.json", alternating(groups))
    out, _ = run_read(monkeypatch, capsys, pool, good)
    assert out["result"] == "replicates" and "beats B3-behaviour again" in out["sentence"]
    assert "`claude -p`" in out["sentence"] and "on 100 of the test pool's" in out["sentence"]
    assert out["limits"] == {"primary_units": 3, "failing_pairs_behind_them": 9, "worst_unit_share_without_frames": 0.0}
    out, _ = run_read(monkeypatch, capsys, pool, mixed)
    assert out["result"] == "not_shown" and out["primary"]["interval"] == [0.0, 0.0]
    axes(tmp_path, "b3_behaviour.json", groups, runs=1)
    assert run_read(monkeypatch, capsys, pool, mixed)[0]["result"] == "reversed"


@pytest.mark.parametrize("kinds,pairs,failures,units", [(1, 5, 30, 1), (2, 1, 6, 2), (1, 1, 4, 0)])
def test_too_few_units_or_failing_pairs_is_untested(tmp_path, monkeypatch, capsys, kinds, pairs, failures, units):
    groups = [generalisation(FRESH, kind, pairs)[:failures] for kind in UNITS[:kinds]]
    out, _ = run_read(monkeypatch, capsys, write_pool(tmp_path, groups), axes(tmp_path, "c.json", groups))
    assert out["result"] == "untested" and out["limits"]["primary_units"] == units


def test_units_are_admitted_before_routes_without_frames_are_dropped(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS[:2]] + [generalisation(FRESH, UNITS[2], 1)]
    pool = write_pool(tmp_path, groups, without_frames=groups[2][:2])
    described = [*groups[:2], groups[2][2:]]  # 4 of the third type's 6 failures: counted after the drop, it is no unit
    out, _ = run_read(monkeypatch, capsys, pool, axes(tmp_path, "c.json", described))
    assert out["limits"]["primary_units"] == 3 and out["coverage"]["failing_without_frames"] == 2
    assert out["limits"]["worst_unit_share_without_frames"] == pytest.approx(1 / 3) and out["result"] == "untested"


def test_a_route_without_a_valid_outcome_is_neither_failing_nor_scored(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    lost = groups[0][:2]
    kept = [groups[0][2:], *groups[1:]]
    pool = write_pool(tmp_path, groups, behaviour=alternating(kept), no_outcome=lost)
    out, _ = run_read(monkeypatch, capsys, pool, axes(tmp_path, "c.json", kept))
    assert out["coverage"]["scored"] == 1198 and out["coverage"]["failing"] == 52
    assert out["coverage"]["failing_without_frames"] == 0


def test_the_read_stops_when_the_rows_were_not_fit_on_this_pools_failures(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    pool = write_pool(tmp_path, groups, behaviour=alternating(groups[:2]))
    with pytest.raises(SystemExit, match="fit without some failing routes"):
        run_read(monkeypatch, capsys, pool, axes(tmp_path, "c.json", groups))
    pool = write_pool(tmp_path, groups)
    with pytest.raises(SystemExit, match="caption groups 6 routes that are not failing"):
        run_read(monkeypatch, capsys, pool, axes(tmp_path, "c.json", [*groups, generalisation(FRESH, "F2D_FullyBlocked", 1)]))


@pytest.mark.parametrize("undriven,part", [
    (lambda e, hit: hit and e["seed"] != 113, "seed 118, the 27 pairs': '0 of 54"),
    (lambda e, hit: hit and e["role"] == "pilot_neighbourhood", "seed 113, the 27 pairs': '27 of 54"),
    (lambda e, hit: not hit and e["seed"] == 116 and e["role"] == "pilot_slice", "seed 116, the 73 pairs': '73 of 146")])
def test_no_word_is_read_on_an_unfinished_pool(tmp_path, monkeypatch, capsys, undriven, part):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    targeted = route_ids.targeted_pairs()
    lost = [e["id"] for e in json.loads(FRESH.read_text()) if undriven(e, e["pair"] in targeted)]
    pool = write_pool(tmp_path, groups, no_outcome=lost)
    with pytest.raises(SystemExit, match=f"not completed.*{part}"):
        run_read(monkeypatch, capsys, pool, axes(tmp_path, "c.json", groups))
    assert not (tmp_path / "read.json").exists()


def test_the_read_stops_on_a_missing_or_empty_grouping_run_and_counts_ungrouped_routes(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    pool, good = write_pool(tmp_path, groups), axes(tmp_path, "good.json", groups)
    half = [group[:9] for group in groups]
    def runs(*made):
        path = tmp_path / "c.json"
        path.write_text(json.dumps({"made_up": [{"run": r, "axes": made_axes} for r, made_axes in enumerate(made)]}))
        return path
    for made, reason in (([groups], "1 of 1 grouping runs"), ([groups] * 5 + [[]], "5 of 6 grouping runs")):
        with pytest.raises(SystemExit, match=reason):
            run_read(monkeypatch, capsys, pool, runs(*made))
        with pytest.raises(SystemExit, match=f"second: {reason}"):
            run_read(monkeypatch, capsys, pool, good, "--second", runs(*made))
    out, printed = run_read(monkeypatch, capsys, pool, runs(half, *[groups] * 5))
    assert out["coverage"]["failing_in_no_group"] == {"caption": {"each_run": [27, 0, 0, 0, 0, 0], "every_run": 0}}
    assert '{"each_run": [27, 0, 0, 0, 0, 0], "every_run": 0}' in printed


def test_the_73_pairs_alone_say_how_many_units_and_failing_pairs_they_rest_on(tmp_path, monkeypatch, capsys):
    targeted = route_ids.targeted_pairs()  # none of them is an Animals pair
    groups = [generalisation(FRESH, "F2D_Animals", 3),
              *(generalisation(FRESH, kind, 2, targeted.__contains__) for kind in ("F2D_BadParking", "F2D_FullyBlocked"))]
    out, printed = run_read(monkeypatch, capsys, write_pool(tmp_path, groups), axes(tmp_path, "c.json", groups))
    alone = out["secondary"]["the 73 pairs of round 2 alone, units by rule"]
    assert (out["primary"]["units"], out["primary"]["failing_pairs"]) == (3, 7) and out["limits"]["primary_units"] == 3
    assert (alone["units"], alone["failing_pairs"]) == (1, 3)
    line = next(line for line in printed.splitlines() if "the 73 pairs" in line)
    assert line.endswith("(units 1, failing pairs 3)")


def test_no_type_is_named_without_the_flag_and_every_secondary_is_labelled(tmp_path, monkeypatch, capsys):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    pool, caption = write_pool(tmp_path, groups), axes(tmp_path, "c.json", groups)
    out, printed = run_read(monkeypatch, capsys, pool, caption, "--second", caption)
    text = json.dumps(out)
    assert "F2D_" not in printed + text and out["per_type"].startswith("withheld")
    assert not any(route in text + printed for g in groups for route in g)
    assert set(out["secondary"]) == {
        "minus B3-infraction", "equal-size groups averaged over their orders", "order-free top 10",
        "the test pool's six units, held fixed", "the 73 pairs of round 2 alone, units by rule", "second set of descriptions"}
    labels = [cell["label"] for cell in [*filter(None, out["secondary"].values()), out["each_unit_left_out"]]]
    assert set(labels) == {read.NO_BEARING}
    assert printed.count(read.NO_BEARING) == len(out["secondary"]) + 1
    out, printed = run_read(monkeypatch, capsys, pool, caption, "--per-type")
    row = out["per_type"]["types"]["F2D_Animals"]
    assert "F2D_Animals: 18/" in printed and row["admitted"] and row["caption"] > row["B3_behaviour"]
    assert out["per_type"]["label"] == read.NO_BEARING


def test_the_tie_average_is_the_mean_over_every_order_of_equal_size_groups():
    sizes = [5, 3, 3, 3, 1, 1]
    match = np.random.default_rng(0).random((6, 2, 4))
    def ranked(order):
        best = np.maximum.accumulate(match[list(order)], axis=0)
        return (best.sum(axis=0) + (10 - len(sizes)) * best[-1]) / 10
    orders = [(0, *middle, *last) for middle in itertools.permutations((1, 2, 3)) for last in itertools.permutations((4, 5))]
    assert np.allclose(read.mean_over_tied_orders(match, sizes), np.mean([ranked(o) for o in orders], axis=0))


def test_reordering_ties_moves_the_primary_score_but_not_the_tie_average(tmp_path):
    groups = [generalisation(FRESH, kind, 3) for kind in UNITS]
    write_pool(tmp_path, groups)
    model = read.load_pool(tmp_path / "manifest.json", tmp_path / "routes.jsonl")
    pool = read.weighted(model, 50)
    orders, rival = (groups, groups[::-1]), [alternating(groups)]
    forward, backward = (read.lead(pool, [order], rival, UNITS[:1]) for order in orders)
    tied = [read.lead(pool, [order], rival, UNITS[:1], average_ties=True) for order in orders]
    assert forward["caption"] == pytest.approx(1.0) and backward["caption"] == pytest.approx(0.8)
    assert tied[0] == tied[1] and tied[0]["caption"] == pytest.approx(0.9)


@pytest.fixture
def h28_pool(tmp_path):
    for source in (H27 / "res-s27-31all/manifest.json", H27 / "res-s27-31all/routes.jsonl",
                   H27 / "axes-s27-31all/b3_behaviour.json", H27 / "axes-s27-31all/b3_infraction.json",
                   REPO / "results/h28/mapping.json", REPO / "results/h28/axes-s27-31.json"):
        shutil.copy(source, tmp_path)
    shutil.copy(REPO / "results/h28/round2/axes-s27-31.json", tmp_path / "second.json")
    write_requests(tmp_path, json.loads((tmp_path / "mapping.json").read_text())["mapping"])
    return tmp_path


@needs_h27
def test_on_h28s_own_pool_the_read_gives_h28s_published_number(h28_pool, monkeypatch, capsys):
    out, printed = run_read(monkeypatch, capsys, h28_pool, h28_pool / "axes-s27-31.json", "--second", h28_pool / "second.json")
    published = json.loads((REPO / "results/h28/read-s27-31.json").read_text())["rows"]["caption"]["minus_B3_behaviour"]
    assert out["primary"]["delta"] == pytest.approx(published["delta"])
    assert out["primary"]["interval"] == pytest.approx(published["interval"])
    assert "+0.0208 [-0.0270, 0.0618]" in printed and out["result"] == "not_shown"


@needs_h27
def test_the_power_check_starts_from_the_published_lead_and_shrinks_it_to_zero(h28_pool, monkeypatch, capsys):
    routes = h28_pool / "routes.jsonl"
    keep, output = h28_pool / "keep.txt", h28_pool / "power.json"
    keep.write_text("\n".join(json.loads(line)["id"] for line in routes.read_text().splitlines()))
    monkeypatch.setattr(sys, "argv", [
        "power.py", "--caption", str(REPO / "results/h28/axes-s27-31.json"), "--behaviour", str(h28_pool / "b3_behaviour.json"),
        "--routes", str(routes), "--keep", str(keep), "--manifest", str(h28_pool / "manifest.json"), "--reps", "8",
        "--output", str(output)])
    power.main()
    out = json.loads(output.read_text())
    assert round(out["measured"]["test pool"]["lead"]["delta"], 4) == 0.0208
    cells = [out["estimated"][name] for name in ("full", "half", "zero")]
    assert [sum(cell["chance"].values()) for cell in cells] == pytest.approx([1.0] * 3)
    shares = [cell["swapped_share"] for cell in cells]
    assert shares == sorted(shares) and shares[0] < shares[2]
    assert "F2D_" not in capsys.readouterr().out + output.read_text()


def power_of(folder, monkeypatch, capsys, caption_groups, groups):
    failing = {r for g in groups for r in g}
    ids = [e["id"] for e in json.loads(TEST_MANIFEST.read_text())]
    (folder / "routes.jsonl").write_text("".join(json.dumps({"id": i, "success": i not in failing}) + "\n" for i in ids))
    (folder / "keep.txt").write_text("\n".join(ids))
    monkeypatch.setattr(sys, "argv", [
        "power.py", "--caption", str(axes(folder, "c.json", caption_groups)), "--behaviour",
        str(axes(folder, "b.json", alternating(groups), runs=1)), "--routes", str(folder / "routes.jsonl"), "--keep",
        str(folder / "keep.txt"), "--reps", "20", "--output", str(folder / "power.json")])
    power.main()
    return json.loads((folder / "power.json").read_text())["estimated"], capsys.readouterr().out


def test_the_gate_opens_for_a_strong_lead_and_stops_without_one(tmp_path, monkeypatch, capsys):
    groups = [generalisation(TEST_MANIFEST, kind, 3) for kind in UNITS]
    strong, printed = power_of(tmp_path, monkeypatch, capsys, groups, groups)
    assert strong["full"]["chance"]["replicates"] > 0.9 and strong["zero"]["chance"]["replicates"] < 0.3
    assert strong["full"]["mean_lead"] > strong["half"]["mean_lead"] > strong["zero"]["mean_lead"]
    assert "gate: go on" in printed
    none, printed = power_of(tmp_path, monkeypatch, capsys, alternating(groups), groups)
    assert none["full"]["chance"]["replicates"] < 0.5 and "gate: STOP and ask Jerry" in printed


def finished_drive(torch, job, route, failed=False, status=None, activations=True, frames=True, log="", seed=None):
    """A folder as route_run.py and tfpp_agent.py leave it: result, activations each 10th step, and the camera image."""
    folder = job / f"route-{route}"
    (folder / "capture/inputs").mkdir(parents=True)
    rng = np.random.default_rng(int(route))
    steps = range(0, 80, 10)
    state = {"ego_speed": float(rng.random() * 8), "ego_x": 0.0, "ego_y": 0.0}
    if activations:
        torch.save({"capture_every": 10, "token_layers": [], "dtype": "torch.float32", "device": "cuda",
                    "collisions": [{"step": 65, "frame": 1, "other": "car", "intensity": 1.0}] if failed else [],
                    "records": [{"step": s, "layer_mean": torch.rand(6, 256), "layer_driving_mean": torch.rand(6, 256),
                                 "vision_bridge_mean": torch.rand(256), "state": state} for s in steps]},
                   folder / "capture/steps.pt")
    for s in steps if frames else ():
        torch.save({"kwargs": {"rgb": torch.full((1, 3, 38, 102), float(s))}}, folder / f"capture/inputs/{s}.pt")
    (folder / "evaluator.log").write_text(log)
    if seed:
        (folder / "readiness.json").write_text(json.dumps({"config": {"route": {"id": route, "seed": seed}}}))
    (folder / "result.json").write_text(json.dumps({"_checkpoint": {"records": [{
        "route_id": f"RouteScenario_{route}_rep0", "status": status or "Completed", "town_name": "Town13",
        "infractions": {"collisions_vehicle": ["hit"]} if failed else {},
        "scores": {"score_route": 100, "score_penalty": 1.0, "score_composed": 100.0},
        "meta": {"duration_game": 12.0, "duration_system": 30.0}}]}}))


def run_export(out, frames, *jobs, python=Path(sys.executable).parent):
    return subprocess.run(["bash", str(HERE / "export.sh"), *map(str, (out, frames, *jobs))], cwd=REPO, capture_output=True,
                          text=True, env={**os.environ, "PATH": f"{python}:{os.environ['PATH']}"})


@pytest.fixture(scope="module")
def exported(tmp_path_factory):
    """Two job folders outside the clone and their export: 24 failing routes of two types, 12 twins, and the odd cases."""
    torch = pytest.importorskip("torch")
    folder = tmp_path_factory.mktemp("h29")
    groups = [generalisation(FRESH, kind, 2) for kind in UNITS[:2]]
    failing = [r for g in groups for r in g]
    twins = [[e["id"] for e in json.loads(FRESH.read_text()) if e["neighbourhood_of"] == [kind]][:6] for kind in UNITS[:2]]
    (crashed, skipped, *_), (blind, bare, redriven, finished, *_) = twins[0], failing
    first, second = folder / "900", folder / "1000"  # 900 comes first by number, not by name
    for route in [*failing, *twins[0], *twins[1]]:
        finished_drive(torch, first, route, failed=route in failing, activations=route != bare,
                       frames=route not in (blind, bare),
                       status="Failed - Agent crashed" if route in (crashed, redriven) else None,
                       log="Skipping scenario" if route == skipped else "")
    finished_drive(torch, second, redriven, failed=True, seed=int(redriven) // 100_000)
    for route in (finished, skipped):  # a second drive of a finished route must not count, nor of a skipped scenario
        finished_drive(torch, second, route, failed=False)
    done = run_export(folder / "pool", folder / "frames", second, first)
    assert done.returncode == 0, done.stderr
    return {"folder": folder, "printed": done.stdout, "failing": failing, "crashed": crashed, "skipped": skipped,
            "blind": blind, "bare": bare, "redriven": redriven, "kind": {r: k for k, g in zip(UNITS, groups) for r in g}}


def test_the_export_counts_every_route_once_and_names_the_gaps(exported):
    summary = json.loads((exported["folder"] / "pool/summary.json").read_text())
    without_frames = sorted([exported["blind"], exported["bare"]])
    manifest = {e["id"]: e for e in json.loads(FRESH.read_text())}
    drives = json.loads(f"[{','.join((exported['folder'] / 'pool/routes.jsonl').read_text().split(chr(10))[:-1])}]")
    scored = {r["id"]: r["success"] for r in drives if r["success"] is not None}
    assert summary["scored_by_role"] == {"pilot_slice": 24, "pilot_neighbourhood": 10}
    assert summary["failing_by_role"] == {"pilot_slice": 24}
    assert summary["scenario_skipped"] == [exported["skipped"]] and exported["skipped"] not in scored
    rerun = {route: seed for seed in range(113, 119) for route in summary[f"rerun_seed_{seed}"]}
    assert rerun == {i: manifest[i]["seed"] for i in manifest.keys() - scored.keys() - {exported["skipped"]}}
    assert exported["crashed"] in rerun and len(rerun) == 1200 - 35
    assert summary["below_the_floor"]["seed 113, the 27 pairs"].endswith(" of 54") and len(summary["below_the_floor"]) == 12
    assert summary["scored_without_activations"] == [exported["bare"]]
    assert summary["failing_without_frames"] == without_frames
    assert f"failing_without_frames: 2 {' '.join(without_frames)}" in exported["printed"]


def test_the_export_lists_the_last_frame_of_the_first_two_failures_per_type_for_the_marker_check(exported):
    pool = exported["folder"] / "pool"
    names = {kind: [] for kind in UNITS[:2]}
    for name, cell in sorted(json.loads((pool / "mapping.json").read_text())["mapping"].items()):
        names[exported["kind"][cell["route"]]].append(name)
    listed = json.loads((pool / "summary.json").read_text())["marker_check"]
    assert listed == sorted(f"{name}/f3.png" for found in names.values() for name in found[:2]) and len(listed) == 4
    assert all((exported["folder"] / "frames/h29" / frame).is_file() for frame in listed)


def test_the_export_fits_the_rival_on_this_pool_and_takes_the_first_valid_drive(exported):
    pool, redriven = exported["folder"] / "pool", exported["redriven"]
    for name in ("b3_behaviour.json", "b3_infraction.json"):
        fit = {r for axis in json.loads((pool / name).read_text())["axes"] for r in axis["rollouts"]}
        assert fit == set(exported["failing"]) - {exported["bare"]}
    source = json.loads((pool / "shards" / f"{redriven}.json").read_text())["source"]
    assert source == str(exported["folder"] / f"1000/route-{redriven}")
    assert all(cell["steps"] == [0, 20, 40, 60] for cell in json.loads((pool / "mapping.json").read_text())["mapping"].values())


class Captions:
    """Step 4 on the export: caption.py and agents.py as they are, with a stand-in for `claude -p` that uses the made-up types."""

    def __init__(self, exported, folder, monkeypatch, ungrouped=()):
        self.frames, self.folder, self.pool = exported["folder"] / "frames", folder, exported["folder"] / "pool"
        self.mapping = json.loads((self.pool / "mapping.json").read_text())["mapping"]
        self.caption = load(REPO / "docs/research/experiments/h28-fresh-captions/caption.py")
        self.agents = load(REPO / "docs/research/experiments/f2d-views-caption/agents.py")
        kind = {i: exported["kind"][m["route"]] for i, m in self.mapping.items() if i not in ungrouped}
        monkeypatch.setattr(self.caption, "answer", answer_from(kind))
        monkeypatch.setattr(sys.modules["route_ids"], "FLOOR", 0)  # this made-up export holds 34 of the 1,200 routes

    def describe(self):
        self.caption.describe(self.frames, self.folder, "h29")
        self.agents.inputs(self.folder, "h29")

    def axes(self):
        self.caption.group(self.folder, "h29")
        self.agents.groups(self.folder, "h29")
        subprocess.run([sys.executable, REPO / "docs/research/experiments/h25-caption-cluster/to_axes.py",
                        self.folder / "h29/groups.json", self.pool / "mapping.json", "--pool", "h29", "--output",
                        self.folder / "axes.json"], check=True, capture_output=True)
        return self.folder / "axes.json"


    def clear_groups(self, runs="?"):
        for path in (self.folder / "h29").glob(f"group-{runs}.json"):
            path.unlink()


def answer_from(kind):
    """A frame folder's caption and group are its route's made-up type; a folder without a type is put in no group."""
    def answer(name, content, target, step):
        body = {"scene": "s", "reason": "r", "mode": kind.get(name)}
        if step == "group":
            sent = {line.split(":")[0] for line in content[0]["text"].splitlines()}
            body = {"modes": [{"name": k, "members": [i for i in kind if kind[i] == k and i in sent]}
                              for k in sorted(set(kind.values()))]}
        target.write_text(json.dumps(body))
        return {"id": name, "ok": True, "attempts": [{}]}
    return answer


def test_the_caption_steps_and_the_read_run_on_the_export(exported, tmp_path, monkeypatch, capsys):
    steps = Captions(exported, tmp_path, monkeypatch)
    steps.describe()
    found, _ = run_read(monkeypatch, capsys, steps.pool, steps.axes())
    assert found["primary"]["caption"] == pytest.approx(0.95) and found["result"] == "replicates"
    assert found["coverage"] == {"planned": 1200, "scored": 34, "failing": 24, "failing_without_frames": 2,
                                 "failing_in_no_group": {"caption": {"each_run": [0] * 6, "every_run": 0}},
                                 "test_pool_units_without_a_failure": 4}
    assert found["limits"]["worst_unit_share_without_frames"] == pytest.approx(2 / 12)


def test_a_described_route_that_no_run_placed_counts_against_the_caption_row(exported, tmp_path, monkeypatch, capsys):
    left_out = sorted(json.loads((exported["folder"] / "pool/mapping.json").read_text())["mapping"])[0]
    steps = Captions(exported, tmp_path, monkeypatch, ungrouped=[left_out])
    steps.describe()
    found, _ = run_read(monkeypatch, capsys, steps.pool, steps.axes())
    assert found["coverage"]["failing_in_no_group"] == {"caption": {"each_run": [1] * 6, "every_run": 1}}
    assert found["primary"]["caption"] < 0.94 and found["result"] != "untested"


def too_early(steps):
    """Six groupings without the last description. Two are made again after it has come."""
    late = steps.folder / f"h29/{sorted(steps.mapping)[0]}.json"
    steps.describe()
    late.unlink()
    steps.agents.inputs(steps.folder, "h29")
    steps.caption.group(steps.folder, "h29")
    steps.clear_groups("[45]")
    steps.describe()


def never_described(steps):
    steps.describe()
    (steps.folder / f"h29/{sorted(steps.mapping)[0]}.json").unlink()
    steps.agents.inputs(steps.folder, "h29")


def timed_out(steps):
    """One call passes caption.py's limit. The other five answers stay, but the log of that pass is lost."""
    answer, answered = steps.caption.answer, threading.Semaphore(0)
    def slow(name, *rest):
        if name == "group-3":
            assert all(answered.acquire(timeout=60) for _ in range(5))  # a crash cancels the calls that have not started
            raise subprocess.TimeoutExpired("claude", 1800)
        note = answer(name, *rest)
        answered.release()
        return note
    steps.describe()
    steps.caption.answer = slow
    with pytest.raises(subprocess.TimeoutExpired):
        steps.caption.group(steps.folder, "h29")
    steps.caption.answer = answer


@pytest.mark.parametrize("cause,void", [(too_early, "0, 1, 2, 3"), (never_described, "0, 1, 2, 3, 4, 5"),
                                        (timed_out, "0, 1, 2, 4, 5")])
def test_the_read_stops_on_a_void_grouping_until_all_six_are_made_again(exported, tmp_path, monkeypatch, capsys, cause, void):
    steps = Captions(exported, tmp_path, monkeypatch)
    cause(steps)
    with pytest.raises(SystemExit, match=rf"caption: grouping runs \[{void}\] are void"):
        run_read(monkeypatch, capsys, steps.pool, steps.axes())
    steps.describe()
    steps.clear_groups()
    assert run_read(monkeypatch, capsys, steps.pool, steps.axes())[0]["result"] == "replicates"


def test_the_export_stops_when_a_route_ran_under_another_seeds_config(tmp_path):
    torch = pytest.importorskip("torch")
    right, wrong = route_ids.route_ids(114)[:2]
    finished_drive(torch, tmp_path / "900", right, seed=114)
    finished_drive(torch, tmp_path / "900", wrong, seed=113)
    done = run_export(tmp_path / "pool", tmp_path / "frames", tmp_path / "900")
    assert done.returncode != 0 and "1 drives ran under the traffic seed of another config" in done.stderr
    assert f"route-{wrong}" in done.stderr and f"route-{right}" not in done.stderr
    assert not (tmp_path / "pool/shards").exists()


def test_the_export_checks_the_venv_before_it_makes_a_folder(tmp_path):
    (tmp_path / "900").mkdir()
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin/python").write_text("#!/bin/sh\nexit 1\n")
    (tmp_path / "bin/python").chmod(0o755)
    assert run_export(tmp_path / "pool", tmp_path / "frames", tmp_path / "900", python=tmp_path / "bin").returncode != 0
    assert not (tmp_path / "pool").exists()


def test_export_refuses_an_old_output_folder_and_a_missing_job_folder(tmp_path):
    (tmp_path / "old").mkdir()
    for out, reason in (("old", "is already there"), ("new", "no job folder")):
        done = run_export(tmp_path / out, tmp_path / "frames", tmp_path / "77")
        assert done.returncode == 2 and reason in done.stderr
    assert not (tmp_path / "new").exists()
