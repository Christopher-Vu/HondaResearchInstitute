"""D31 (results/h21/h27-three-seed-resample-key/run.py): cluster keys on the real manifests, the gates on hand
numbers, the cell families and the survival labels."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "results/h21/h27-three-seed-resample-key/run.py"
spec = importlib.util.spec_from_file_location("h27_three_seed_resample_key", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["h27_three_seed_resample_key"] = run
spec.loader.exec_module(run)
from score_views import contrast  # noqa: E402  (on sys.path once run.py is loaded)

summary = run.rk.summary


@pytest.fixture(scope="module")
def real():
    if not all((REPO / "results" / d / "routes.jsonl").exists() for d in ("h21/h21b", "savio/f2d-h27/res3")):
        pytest.skip("H21b or three-seed H27 dev data not present")
    models = {name: run.load_pool(name)[0] for name in run.POOLS}
    return models, {name: run.draws(model) for name, model in models.items()}


def test_cluster_keys_on_the_real_pools(real):
    models, drawn = real
    assert run.structure_gate(models, drawn) == dict.fromkeys(run.structure_gate(models, drawn), True)
    three = models[run.POOL]
    assert drawn[run.POOL]["route"]["labels"] == [r["id"] for r in three.routes]
    assert len(drawn["h21b"]["route"]["clusters"]) == 593
    scenario = run.rk.slice_scenarios(three)
    assert drawn[run.POOL]["scenario"]["labels"] == [scenario[run.rk.pair_key(r)] for r in three.routes]
    sizes = run.Counter(scenario.values()).values()
    assert (min(sizes), max(sizes), sum(sizes)) == (1, 10, 100)


@pytest.mark.parametrize("key", ["pair", "scenario"])
def test_joint_draws_give_a_cluster_the_same_count_in_both_pools(real, key):
    _, drawn = real
    counts = {}
    for name in run.POOLS:
        d = drawn[name][key]
        first = {c: d["labels"].index(c) for c in d["clusters"]}
        counts[name] = d["weights"][:, [first[c] for c in d["clusters"]]]
    assert np.array_equal(counts[run.POOL], counts["h21b"])
    assert np.all(counts[run.POOL].sum(axis=1) == len(drawn[run.POOL][key]["clusters"]))


def fake_pool(rng, rows, n=41):
    by_key = {}
    for key in run.KEYS:
        floors = rng.uniform(0.08, 0.12, n)
        scores = {row: {m: rng.uniform(0.1, 0.3, n) for m in run.METRICS} for row in rows}
        by_key[key] = {"clusters": list(range(5)), "floors": floors, "scores": scores,
                       "ratios": {row: scores[row]["rank_averaged"] / floors for row in rows}}
    return by_key


def fake_d27(three, h21b, units):
    t, h = three["pair"], h21b["pair"]
    rows = {row: {m: {"score": float(t["scores"][row][m][0]),
                      **({"minus_B3_behaviour": contrast(t["scores"][row][m], t["scores"][run.RIVAL][m])}
                         if row != run.RIVAL else {})} for m in run.METRICS} for row in run.ROWS}
    pairs = []
    for a, b in run.PAIRS:
        cells = {m: contrast(t["scores"][a][m], t["scores"][b][m]) for m in run.METRICS}
        pairs.append({"a": a, "b": b, **{m: {**c, "separated": run.top10.separated(c["interval"])}
                                         for m, c in cells.items()}})
    return {"A": {"three_seed": {"floor": summary(t["floors"]),
                                 "ratios": {r: summary(t["ratios"][r]) for r in run.FLOOR_ROWS}},
                  "h21b": {"floor": summary(h["floors"]), "ratios": {r: summary(h["ratios"][r]) for r in run.FLOOR_ROWS}},
                  "rows": {r: {"three_minus_h21b": summary(t["ratios"][r] - h["ratios"][r])} for r in run.FLOOR_ROWS}},
            "B": {"three_seed": {"units": units, "rows": rows, "pairs": pairs}}}


def fake_resample_key(h21b):
    by_key, statements = {}, []
    for key, s in h21b.items():
        by_key[key] = {"clusters": len(s["clusters"]), "floor": summary(s["floors"]),
                       "ratios": {row: summary(r) for row, r in s["ratios"].items()}}
        for sid, rival in (("D1", "B3_behaviour"), ("D2", "B3_infraction")):
            c = summary(s["scores"]["m23"]["rank_averaged"] - s["scores"][rival]["rank_averaged"])
            statements.append({"id": sid, "key": key, "point": c["point"], "median": c["median"],
                               "lower": c["interval"][0], "upper": c["interval"][1]})
    return {"by_key": {"h21b": by_key}, "statements": statements}


def all_pass(checks):
    return all(checks.values())


def test_d27_gate_passes_its_own_numbers_and_fails_a_perturbed_one():
    rng = np.random.default_rng(3)
    three, h21b = fake_pool(rng, run.ROWS), fake_pool(rng, run.rk.ROWS)
    recorded = fake_d27(three, h21b, ["U1", "U2"])
    assert all_pass(run.d27_gate(three, h21b, ["U1", "U2"], recorded))
    recorded["A"]["rows"]["m23"]["three_minus_h21b"]["interval"][0] += 1e-12
    assert all_pass(run.d27_gate(three, h21b, ["U1", "U2"], recorded))
    recorded["B"]["three_seed"]["pairs"][6]["top10"]["interval"][1] += 1e-6
    failed = [c for c, ok in run.d27_gate(three, h21b, ["U1", "U2"], recorded).items() if not ok]
    assert failed == ["B m40 - j09 top10"]
    assert not all_pass(run.d27_gate(three, h21b, ["U2", "U1"], fake_d27(three, h21b, ["U1", "U2"])))


def test_resample_key_gate_checks_every_key():
    rng = np.random.default_rng(4)
    h21b = fake_pool(rng, run.rk.ROWS)
    recorded = fake_resample_key(h21b)
    assert all_pass(run.resample_key_gate(h21b, recorded))
    (d2,) = [c for c in recorded["statements"] if c["id"] == "D2" and c["key"] == "scenario"]
    d2["median"] += 1e-6
    recorded["by_key"]["h21b"]["route"]["clusters"] += 1
    failed = [c for c, ok in run.resample_key_gate(h21b, recorded).items() if not ok]
    assert failed == ["route clusters", "scenario D2"]


def test_key_free_gate_catches_a_point_that_moves_with_the_key():
    rng = np.random.default_rng(5)
    pool = fake_pool(rng, ("m23",))
    for key in run.KEYS:
        pool[key]["floors"][0] = 0.1
        for m in run.METRICS:
            pool[key]["scores"]["m23"][m][0] = 0.2
    assert all_pass(run.key_free_gate({"p": pool}))
    pool["scenario"]["scores"]["m23"]["top10"][0] += 1e-6
    assert [c for c, ok in run.key_free_gate({"p": pool}).items() if not ok] == ["p scenario"]


def test_families_hold_every_cell_once_per_key_with_key_free_ids():
    rng = np.random.default_rng(6)
    fams = run.families(fake_pool(rng, run.ROWS), fake_pool(rng, run.rk.ROWS))
    assert {f: len(c) for f, c in fams.items()} == {"A": 36, "B": 126, "C": 24}
    for cells in fams.values():
        ids = {key: [c["id"] for c in cells if c["key"] == key] for key in run.KEYS}
        assert ids["route"] == ids["pair"] == ids["scenario"]
    by_text = {(c["statement"], c["key"]): c for c in fams["B"]}
    for a in fams["A"]:
        flipped = a["a"] == "B3_infraction"
        b = by_text[(f"B3_behaviour - B3_infraction [{a['metric']}]" if flipped else a["statement"], a["key"])]
        assert a["point"] == pytest.approx(-b["point"] if flipped else b["point"])
    assert {c["id"]: c["null"] for c in fams["C"] if c["key"] == "pair"} == {
        "C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 0.0, "C6": 0.0, "C7": 0.0, "C8": 0.0}
    assert run.readings(fams)["overall"]["both"]["statements"] == 50


def cell(key, statement, lower, upper, metric="rank_averaged"):
    return {"key": key, "statement": statement, "metric": metric, "class": run.rk.interval_class(lower, upper, 0.0),
            "point": 0.0, "median": 0.0, "lower": lower, "upper": upper}


def test_survival_labels():
    cells = [cell("pair", "kept", 0.1, 0.3), cell("scenario", "kept", 0.05, 0.4),
             cell("pair", "lost", 0.01, 0.2), cell("scenario", "lost", -0.01, 0.2),
             cell("pair", "flipped", 0.01, 0.2, "top10"), cell("scenario", "flipped", -0.3, -0.01, "top10"),
             cell("pair", "new", -0.1, 0.2), cell("scenario", "new", -0.3, -0.02),
             cell("pair", "tie", -0.1, 0.2), cell("scenario", "tie", -0.2, 0.1)]
    cells += [{**c, "key": "route"} for c in cells if c["key"] == "pair"]
    out = run.survival(cells)
    assert [(r["statement"], r["status"]) for r in out["scenario"]["cells"]] == [
        ("kept", "kept"), ("lost", "lost"), ("flipped", "flipped"), ("new", "new")]
    assert out["scenario"]["counts"]["top10"] == {"kept": 0, "lost": 0, "flipped": 1, "new": 0}
    assert out["route"]["counts"]["rank_averaged"] == {"kept": 2, "lost": 0, "flipped": 0, "new": 0}


def test_an_undefined_ratio_draw_is_dropped_and_bounded():
    values = np.array([1.5, *np.linspace(0.5, 2.5, 40), np.nan])
    cell = run.ratio_cell("C1", "x floor ratio", run.POOL, 1.0, "scenario", values)
    assert cell["undefined_draws"] == 1
    assert cell["point"] == 1.5 and not np.isnan(cell["lower"]) and not np.isnan(cell["upper"])
    assert cell["lower"] == summary(values[:-1])["interval"][0]
    assert cell["class_if_undefined_at_ends"] == ["includes", "includes"]
    with pytest.raises(AssertionError):
        run.defined(np.array([np.nan, 1.0]))
